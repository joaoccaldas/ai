"""Synthetic contract tests. Does NOT claim real site-truth or renderer acceptance."""
import json
import hashlib
import tempfile
import unittest
from pathlib import Path
from gaudi_release_gate import audit, REQUIRED, APPROVALS

class GaudiReleaseGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for relative in REQUIRED:
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("placeholder", encoding="utf-8")

    def put(self, value):
        (self.root / REQUIRED[0]).write_text(json.dumps(value), encoding="utf-8")

    def complete_fixture(self):
        # These bytes test identity plumbing only, not a valid Blender scene or approval.
        scene = self.root / "fixture.blend"
        scene.write_bytes(b"synthetic scene fixture")
        evidence = self.root / "review.txt"
        evidence.write_text("synthetic review evidence")
        self.scene_sha = hashlib.sha256(scene.read_bytes()).hexdigest()
        evidence_sha = hashlib.sha256(evidence.read_bytes()).hexdigest()
        record = {"approved": True, "reviewer": "synthetic fixture",
                  "evidence_path": "review.txt", "evidence_sha256": evidence_sha,
                  "scene_sha256": self.scene_sha}
        return {"current_3d": {"revision": 17, "status": "SITE_TRUTH_V1_APPROVED",
                "binary_identity_verified_utc": "2026-10-20T12:00:00Z",
                "binary_path": "fixture.blend", "binary_sha256": self.scene_sha,
                "new_hero_candidate": {"status": "VISUAL_APPROVED", **record},
                "promotion_blockers": []},
                "release_approvals": {key: dict(record) for key in APPROVALS}}

    def test_missing_site_truth_fails_closed(self):
        self.put({"current_3d": {"revision": 16}})
        result = audit(self.root)
        self.assertFalse(result["ready"])
        self.assertIn("SITE_TRUTH_NOT_APPROVED", {f["id"] for f in result["findings"]})

    def test_invalid_json_fails_closed(self):
        result = audit(self.root)
        self.assertIn("INVALID_WORLD_JSON", {f["id"] for f in result["findings"]})

    def test_explicit_complete_acceptance(self):
        self.put(self.complete_fixture())
        result = audit(self.root)
        self.assertTrue(result["ready"])
        self.assertEqual(result["integrity_checked_approvals"], 6)

    def test_strings_and_invented_hashes_cannot_replace_evidence_files(self):
        self.put({"current_3d": {"revision": 17, "status": "SITE_TRUTH_V1_APPROVED", "binary_identity_verified_utc": "2026-10-20", "new_hero_candidate": {"status": "VISUAL_APPROVED"}, "promotion_blockers": []}, "release_approvals": {key: {"approved": True, "reviewer": "fixture", "evidence_sha256": "a"*64} for key in APPROVALS}})
        result = audit(self.root)
        self.assertFalse(result["ready"])
        self.assertEqual(result["integrity_checked_approvals"], 0)

    def test_recorded_blockers_override_signoff(self):
        self.put({"current_3d": {"status": "SITE_TRUTH_V1_APPROVED", "binary_identity_verified_utc": "2026-10-20", "new_hero_candidate": {"status": "VISUAL_APPROVED"}, "promotion_blockers": ["context missing"]}, "release_approvals": {key: {"approved": True, "reviewer": "fixture", "evidence_sha256": "a"*64} for key in APPROVALS}})
        self.assertFalse(audit(self.root)["ready"])

    def test_changed_scene_invalidates_prior_reviews(self):
        self.put(self.complete_fixture())
        (self.root / "fixture.blend").write_bytes(b"changed synthetic geometry")
        result = audit(self.root)
        self.assertFalse(result["ready"])
        self.assertIn("BINARY_EVIDENCE_INVALID", {f["id"] for f in result["findings"]})
        self.assertEqual(result["integrity_checked_approvals"], 0)

    def test_changed_or_missing_review_bytes_cannot_pass(self):
        fixture = self.complete_fixture()
        self.put(fixture)
        for change in ["modified", "removed"]:
            with self.subTest(change=change):
                if change == "modified":
                    (self.root / "review.txt").write_text("changed review")
                else:
                    (self.root / "review.txt").unlink()
                result = audit(self.root)
                self.assertFalse(result["ready"])
                self.assertEqual(result["integrity_checked_approvals"], 0)
                self.assertIn("HERO_EVIDENCE_INVALID", {f["id"] for f in result["findings"]})

    def test_approvals_and_hero_cannot_be_reused_for_another_scene(self):
        for target in ["hero", "approval"]:
            with self.subTest(target=target):
                fixture = self.complete_fixture()
                record = fixture["current_3d"]["new_hero_candidate"] if target == "hero" else fixture["release_approvals"][APPROVALS[0]]
                record["scene_sha256"] = "b" * 64
                self.put(fixture)
                self.assertFalse(audit(self.root)["ready"])

    def test_path_traversal_links_and_urls_are_rejected(self):
        fixture = self.complete_fixture()
        linked = self.root / "linked.txt"
        linked.symlink_to(self.root / "review.txt")
        for name in ["../review.txt", "https://example.com/review.txt", "/review.txt", "linked.txt"]:
            with self.subTest(path=name):
                fixture["release_approvals"][APPROVALS[0]]["evidence_path"] = name
                self.put(fixture)
                result = audit(self.root)
                self.assertFalse(result["ready"])
                self.assertEqual(result["integrity_checked_approvals"], 5)

    def test_reviewer_identity_and_utc_timestamp_are_required(self):
        for field, value in [("reviewer", "   "), ("time", "not a date"), ("time", "2026-10-20")]:
            with self.subTest(field=field, value=value):
                fixture = self.complete_fixture()
                if field == "reviewer":
                    fixture["release_approvals"][APPROVALS[0]]["reviewer"] = value
                else:
                    fixture["current_3d"]["binary_identity_verified_utc"] = value
                self.put(fixture)
                self.assertFalse(audit(self.root)["ready"])

    def test_malformed_containers_fail_closed_without_crashing(self):
        for bad in [[], {"current_3d": []}, {"current_3d": {"promotion_blockers": True}}, {"release_approvals": []}]:
            with self.subTest(value=bad):
                self.put(bad)
                self.assertFalse(audit(self.root)["ready"])

    def test_linked_manifest_is_not_read_as_project_authority(self):
        self.put(self.complete_fixture())
        manifest = self.root / REQUIRED[0]
        fixture = self.root / "linked-world.json"
        manifest.rename(fixture)
        manifest.symlink_to(fixture)
        result = audit(self.root)
        self.assertFalse(result["ready"])
        self.assertNotIn(REQUIRED[0], result["evidence_file_hashes"])

if __name__ == "__main__":
    unittest.main()
