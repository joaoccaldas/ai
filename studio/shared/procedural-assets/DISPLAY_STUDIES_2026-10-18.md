# Display variants: 18 October 2026

Two new supporting-prop definitions reuse existing `interiors.py` generators:

| ID | Parameters | Source bounds, metres | Triangles | GLB bytes |
|---|---|---|---|---|
| plinth_display_low | w=.8, d=.6, h=.55 | .86 × .66 × .55 | 116 | 5076 |
| display_case_wide | w=.9, d=.5, h=1.25 | .9 × .5 × 1.25 | 132 | 10048 |

The original `plinth_display` and `display_case_glass` remain intact. These variants serve smaller grouped displays and wider exhibits; they add no new geometry library.

Run `check_display_studies.py` in a factory Blender background process with disabled autoexec and `--python-exit-code 1`. It never renders. Its two fixed recipe checks cover finite vertices, positive face areas, metre dimensions, base contact, centred X/Y bounds, material slots, repeat geometry, closed primitives and unit normals. This does not validate arbitrary parameter ranges or collision.

The existing Caldas `batch_assets.py` wrapper exported both with Blender 5.2.2 LTS; the first export took 2.723 seconds. A fresh second batch after tightening sidecar/recipe validation produced byte-identical GLBs in this same environment. Receipts pin actual source hashes, registry records and Blender version. Do not generalize this into cross-version determinism or mass-production capacity.

Both original candidates passed the existing `studio/scene_kit/validate_glb.cjs` using the Atlas's pinned gltf-validator dependency: zero errors and warnings. The case retains KHR_materials_transmission, factor 1. No external textures, image rendering or paid service was used. Existing export/manifests remain preserved in `projects/gaudi-nexus/output/interoperability-study-2026-10-18/candidate/` and `replay/`.

The two exact candidate paths/hashes were added to the existing private Atlas inventory and matched to their source definitions. Both open in its existing inspector. They remain candidates: the glass case has no top pane, locks or hinges; both are single meshes with material slots rather than independently selectable part objects. The plinth is simple and brightly lit in the inspector. Destination room placement, external-engine import, physical-device performance, intended-use rights and independent visual acceptance are pending.

The workflow audit found the batch helper checked hashes but did not enforce all sidecar recipe fields. Its owner now compares generator/parameters, axes/units, anchor, inspection direction, surface seed/UV settings and manifest measurements, and rejects linked/oversized sidecars. Negative fixtures cover metadata drift. This improves provenance checking, not artistic quality.
