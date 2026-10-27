#!/usr/bin/env python3
"""Read-only competition evidence gate; never renders, fabricates evidence, or changes source."""
import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REQUIRED = ("config/current_world.json", "docs/DECISIONS.md", "visuals/A1_STORYBOARD.md", "docs/REALISM_PLAYBOOK.md")
APPROVALS = ("visual_pixels_reviewed", "structural_evidence_reviewed", "environment_evidence_reviewed", "a1_board_reviewed", "rights_reviewed", "competition_rules_reviewed")

def evidence_file(root, name):
    """Only ordinary project-relative evidence; never follow a linked source."""
    if not isinstance(name, str) or not name or "\\" in name or ":" in name:
        raise ValueError("Project-relative evidence path required")
    relative = Path(name)
    if relative.is_absolute() or any(part in {"", ".", ".."} for part in name.split("/")):
        raise ValueError("Noncanonical evidence path")
    path = root / relative
    if any(part.is_symlink() for part in [path, *list(path.parents)[:len(relative.parts)-1]]):
        raise ValueError("Linked evidence is not accepted")
    if not path.is_file() or root not in path.resolve().parents:
        raise ValueError("Evidence file unavailable")
    return path

def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()

def check_evidence(root, path, expected):
    if not isinstance(expected, str) or not re.fullmatch(r"[a-f0-9]{64}", expected):
        return "Valid SHA-256 required"
    try:
        if digest(evidence_file(root, path)) != expected:
            return "Evidence bytes differ from the declared SHA-256"
    except (ValueError, OSError) as error:
        return str(error)
    return None

def verified_time(value):
    if not isinstance(value, str):
        return False
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return stamp.utcoffset() is not None and stamp.utcoffset().total_seconds() == 0
    except ValueError:
        return False

def audit(root=ROOT):
    root = Path(root).resolve()
    findings = []
    hashes = {}
    for name in REQUIRED:
        try:
            hashes[name] = digest(evidence_file(root, name))
        except (ValueError, OSError) as error:
            findings.append({"id": "MISSING_OR_UNSAFE_FILE", "path": name, "detail": str(error)})
    world = {}
    if REQUIRED[0] in hashes:
        try:
            world = json.loads((root / REQUIRED[0]).read_text(encoding="utf-8"))
        except (ValueError, UnicodeError) as exc:
            findings.append({"id": "INVALID_WORLD_JSON", "detail": str(exc)})
    if not isinstance(world, dict) or not isinstance(world.get("current_3d", {}), dict):
        findings.append({"id": "INVALID_WORLD_SCHEMA"})
        world = {}
    status = world.get("current_3d", {})
    if status.get("status") != "SITE_TRUTH_V1_APPROVED":
        findings.append({"id": "SITE_TRUTH_NOT_APPROVED", "observed": status.get("status", "unknown")})
    if not verified_time(status.get("binary_identity_verified_utc")):
        findings.append({"id": "BINARY_IDENTITY_UNVERIFIED"})
    scene_sha = status.get("binary_sha256")
    binary_error = check_evidence(root, status.get("binary_path"), scene_sha)
    if binary_error:
        findings.append({"id": "BINARY_EVIDENCE_INVALID", "detail": binary_error})
    blockers = status.get("promotion_blockers", [])
    if not isinstance(blockers, list):
        findings.append({"id": "INVALID_PROMOTION_BLOCKERS"})
        blockers = []
    for blocker in blockers:
        findings.append({"id": "SOURCE_RECORDED_BLOCKER", "detail": blocker})
    hero = status.get("new_hero_candidate", {})
    if not isinstance(hero, dict) or hero.get("status") != "VISUAL_APPROVED":
        findings.append({"id": "HERO_VISUAL_NOT_APPROVED"})
    elif hero.get("scene_sha256") != scene_sha or binary_error or check_evidence(root, hero.get("evidence_path"), hero.get("evidence_sha256")):
        findings.append({"id": "HERO_EVIDENCE_INVALID"})
    approvals = world.get("release_approvals", {})
    if not isinstance(approvals, dict):
        findings.append({"id": "INVALID_APPROVALS_SCHEMA"})
        approvals = {}
    integrity_checked_approvals = 0
    for name in APPROVALS:
        record = approvals.get(name)
        if not (isinstance(record, dict) and record.get("approved") is True and isinstance(record.get("reviewer"), str) and record["reviewer"].strip()):
            findings.append({"id": "APPROVAL_MISSING", "approval": name})
            continue
        error = check_evidence(root, record.get("evidence_path"), record.get("evidence_sha256"))
        if binary_error or record.get("scene_sha256") != scene_sha or error:
            findings.append({"id": "APPROVAL_EVIDENCE_INVALID", "approval": name,
                             "detail": error or "Approval is not bound to the verified scene"})
        else:
            integrity_checked_approvals += 1
    return {"schema": "caldas.gaudi.release-audit/v2", "ready": len(findings) == 0,
            "scope": "Declared local evidence integrity; does not authenticate reviewers or establish independent artistic, engineering, rights or competition acceptance.",
            "revision": status.get("revision"), "integrity_checked_approvals": integrity_checked_approvals,
            "evidence_file_hashes": hashes, "findings": findings}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = audit(args.root)
    data = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(data, encoding="utf-8")
    else:
        print(data, end="")
    return 0 if result["ready"] else 2

if __name__ == "__main__":
    raise SystemExit(main())
