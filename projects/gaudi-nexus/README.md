# Gaudí Nexus

Evidence-driven computational architecture entry for the 2026 AI × Gaudí competition.

## Current visual study — 23 October 2026

The [latest review](docs/CIVIC_VISUAL_REVIEW.md#23-october-closeout-garden-detail-and-real-portfolio-evidence)
adds source-checked backed seating and stone aprons, three rebuilt supporting
props with corrected glTF inspection directions, native identity readback and a
private evidence handoff. Visual and competition acceptance remain open. The
older visual work below remains preserved.

The [completion audit](docs/COMPETITION_COMPLETION_AUDIT.md) maps 111 asset,
material, analysis, motion, interaction and delivery families to the brief,
existing sources and remaining work. Gaudí is not finalized. The new civic
landscape study adds four gardens and checked approaches; source-bound render
comparisons and the foliage experiment are documented below.

The existing two-level municipal-context candidate now has a reviewed visual study on
`polish/gaudi-civic-visual-20261021`: metre-scale materials, removable stall
identity/shade components, a quieter foreground, proposed soffit baffles and a
physical load/inversion exhibit. All original context geometry and baseline
cameras are preserved. See `docs/CIVIC_VISUAL_REVIEW.md` for exact sources,
comparisons, validation and unresolved quality decisions. No candidate is
competition-approved from a build or pixel-health check alone.

The current [organizer FAQ](https://archademy.ai/faq/) permits a flat site and
excludes planning/building-code/subsurface constraints from this conceptual
competition. Survey work is therefore optional reference, not a prerequisite for
visual development. Actual construction claims remain separate. A1 file limits
conflict (FAQ 10 MB; homepage/earlier brief 15 MB); the working delivery cap is
10 MB, retaining both source statements for final verification. The homepage
currently gives 16 December, 23:59 GMT-7. No registration or submission was made.

## Evidence integrity and scene authority — 26 October 2026

Remote readback confirms that `gaudi-nexus` at `2a97f314` still declares Rev16;
`gaudi-nexus-site-truth-v1` at `e9613fd9` declares the earlier provisional Rev14.
The current local market/board study is a derivative of the unpromoted Rev18
scene, not an update to either canonical declaration. Its prepared scene SHA-256
is `9a4835304914fbd8a61f53df190ea2214aa8b10cd86e25e022c63674b5066c4b`.
The browser GLB and working board are separate derivatives. Do not transfer
their evidence to Rev16 or silently promote a scene because it looks newer.

The read-only `gaudi_release_gate.py` now verifies declared file bytes. The
previous implementation could return ready from approval strings and invented
hashes without a scene or review file; a synthetic regression reproduces that
failure and confirms rejection. Twelve contract tests pass. The real source
declaration remains blocked: 18 findings, zero integrity-checked approvals.
The extra finding is missing binary evidence, not a deterioration of the design.

For a future reviewed release, `current_3d` needs `binary_path`,
`binary_sha256` and a timezone-qualified UTC `binary_identity_verified_utc`.
Stage the checksum-verified binary through the existing artifact route under
the project root; do not commit scene binaries just to satisfy this check.
The hero and each approval need `evidence_path`, `evidence_sha256` and
`scene_sha256` matching that exact scene. All evidence paths must be ordinary
project-relative files, without traversal, URLs or symlinks. Changed or absent
bytes, stale scene bindings and empty reviewer names fail closed.

These checks establish declared local evidence integrity. They do not
authenticate the reviewer, evaluate visual quality, certify engineering,
clear rights or establish competition acceptance. Internal engineering and
annual-environmental ambitions must not be described as organizer requirements:
the conceptual competition explicitly permits a flat site and does not request
detailed structural calculations. Original promotion blockers remain visible.

## Historical status — 2026-10-06

**Primary scheme:** Living Threshold A+  
**Live 3D Jutsu scene:** Rev 16 — 1,601 objects / 1,500 meshes  
**Authoritative-context comparison:** Rev 17 — aligned and diagnostically verified, not yet promoted  
**Canonical repository:** `joaoccaldas/ai` → `gaudi-nexus` → `projects/gaudi-nexus/`

### Important source-of-truth warning

The live Rev16 scene contains the selected `A_HERO_MUNICIPAL_F3` camera but **does not contain the authoritative municipal context collection** used in the Rev17 comparison.

Rev16 must therefore **not** be described as `SITE_TRUTH_V1` or used as final competition context until the municipal lineage is integrated/promoted and the remaining site-truth gates close.

See `docs/STATUS_2026-10-06_TRUTH_SYNC.md`.

## What is already strong

- official competition brief audited into machine-readable requirements;
- exact 100-point jury rubric;
- evidence/provenance ledger and fail-closed promotion rules;
- Barcelona municipal Sagrada Família 3D source converted, checksum-pinned, cropped and aligned;
- EPSG:25831 / metre site-data contract;
- Living Threshold selected after explicit concept divergence and rejection;
- 1,500–2,000 m² program contract with the official 45/25/15/15 split;
- ~20-stall market and service metabolism;
- two teaching kitchens and eight admin workstations scene-backed;
- repeatable 5 m structural bay and 9 m span logic;
- structural, solar, acoustic and rainwater proxy evidence;
- F3 human-eye hero geometry candidate at 1.56 m / 32 mm;
- material/atmosphere pipeline with provenance-aware PBR inputs, trencadís/relief work, fabric physics, lighting and procedural market detail;
- optional A4 Threshold Stall 01;
- submission auditor and final-format controls.

## Winning readiness

Current project-management estimate:

- **brief-compliance readiness:** ~70–78%;
- **winning readiness:** ~50–58%.

These are not jury scores. The unfinished portion contains the most important final work.

## Current critical path

1. **Unify site truth**
   - integrate/promote authoritative municipal context into the canonical production lineage;
   - add/cross-check topography, levels, trees and street furniture;
   - recompute Passion-façade sightline and shadow evidence;
   - retire proxy context from competition-facing output;
   - checksum-pin the resulting canonical Blender/GLB pair.

2. **Create a fast hero-review loop**
   - preserve F3 unless site truth invalidates it;
   - make 640–960 px photoreal previews practical;
   - lock Barcelona daylight, exposure, materials and foreground choreography;
   - visually inspect pixels and pass the >=9/10 hero gate.

3. **Build the A1 alpha early**
   - one dominant hero;
   - authoritative plan;
   - decisive section;
   - Gaudí + AI system/axon;
   - compact evidence strip;
   - one buildability/detail proof.

4. **Close jury-relevant physics**
   - structural load path/form-finding and support reactions;
   - one resolved connection;
   - annual solar/daylight;
   - ventilation method;
   - rainwater basis;
   - acoustic strategy.

5. **Finish optional A4 and hostile release audit.**

## Core rule

**Truth → architecture → physics → emotion → representation.**

No competition-facing claim becomes authoritative unless the brief, evidence, spatial model and final board agree.

## Primary design hierarchy

- **A / Living Threshold:** architecture and civic topology.
- **C / Cerdà Mutation:** rule-based geometric method.
- **E / Market Organism:** service/metabolism subsystem.

## Do not duplicate

- no second Gaudí repository;
- no competition work merged to `main`;
- old revisions remain historical;
- no live revision becomes canonical merely because it is newer;
- municipal context enters the canonical lineage only after explicit reconciliation and promotion;
- no more decorative asset-count chasing while site truth, hero and A1 remain open.

## Key files

- `config/requirements.json`
- `config/WIN_SCORECARD.json`
- `config/current_world.json`
- `config/authoritative_sources_v0_1.json`
- `config/requirement_matrix_v0_1.json`
- `docs/STATUS_2026-10-06_TRUTH_SYNC.md`
- `docs/OFFICIAL_BRIEF_AUDIT_2026-10-04.md`
- `visuals/A1_STORYBOARD.md`

Current realism, weather and hybrid presentation research: [21 October analysis](docs/REALISM_AND_WEATHER_RESEARCH_2026-10-21.md). Includes the rejected material finish, physical assumptions and remaining design priorities.
