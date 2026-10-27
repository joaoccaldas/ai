# Shared procedural assets

Parametric 3D asset generators (Blender 4/5, Python) shared by Gaudí Nexus and the `studio/` rooms.
The inspected generators build their geometry in code; the new decoration studies use no downloaded meshes or image textures. Dependencies and intended-use rights still need review before delivery.

## What is here
| Module | Generators |
|---|---|
| `procassets/market.py` | fruit (orange, tomato, apple, lemon, aubergine, pear), planked crate, woven basket, scored bread, herb tuft, open steel stall frame, hanger rods |
| `procassets/vegetation.py` | Barcelona plane tree (*Platanus*): branch hierarchy, mottled bark, translucent leaves |
| `procassets/furniture.py` | bistro chair + round table (`cafe_set`), civic bench, street lamp |
| `procassets/figures.py` | articulated figure generator (walk/stand/photograph poses, adult/child, builds, clothing, hair) and a placement helper |
| `procassets/public_realm.py` | Gaudí contract assets: public bin, bike rack (5), bollard, drinking fountain, tree grate, low planter, community table, queue rail, tactile tile, floor drain channel, wayfinding totem, market sign blade, handwash station, waste-sorting station |
| `procassets/props.py` | potted olive, vase with flowers, coffee cup + saucer, wine glass, wine bottle, plate setting, pendant lamp, bar stool |
| `procassets/interiors.py` | sofa, armchair, round rug, book stack, picture frame, potted monstera, flower bucket, dumbbell pair, kettlebell, rolled yoga mat, display plinth, glass display case |
| `procassets/geom.py` | shared helpers: box, frustum, lathe (revolve), arc tube, moulding sweep with true mitres (`frame_sweep`, `smooth_profile`), rectangle/arch outlines, bevelled panels |
| `procassets/interiors.py` (2026-10-17) | moulded wall mirror (ogee profile, bevelled 6 mm glass, backing), arched floor mirror leaning on a strut |
| `procassets/public_realm.py` (2026-10-17) | turned stone reflecting basin, round or octagonal (`seg=8`); its water surface is a separate material so a runtime can swap in a live reflector or water shader |
| `procassets/atmosphere.py` (2026-10-17) | seeded stylised cumulus for distant sky layers. Not photoreal: realistic skies and clouds belong to shaders |
| `procassets/surface.py` (2026-10-17) | opt-in procedural surfaces: metre-scaled box UVs and tileable NumPy textures (stone, oak, gilt, water ripples) as colour + tangent-space normal maps; no renderer, no third-party images |
| `procassets/fabric.py` | supported membrane sag in world gravity, fixed edges and metre-scale displacement; visual approximation |
| `procassets/contacts.py` | bounded footprint fitting on horizontal counters and static vertex contact against evaluated support meshes |
| `registry.json` | asset id -> generator + parameters + intended reuse. `contract_id` maps to `projects/gaudi-nexus/scripts/asset_library_v1.py` |
| `export_glb.py` | headless GLB exporter with a manifest (triangles, bbox, SHA-256) |

`replace_*` / `populate` functions are **Gaudí scene adapters** (they swap primitives in that scene for these assets); the other functions are scene-independent.

## Use
76 definitions in the inspected 18 October registry; a definition is not an accepted output. `--sheet` renders a contact sheet for visual QA:
```
blender -b --factory-startup --python export_glb.py -- /tmp/sheet --sheet
```
```
blender -b --factory-startup --python export_glb.py -- /tmp/glb            # all assets
blender -b --factory-startup --python export_glb.py -- /tmp/glb person_walker tree_platane
```
Units are metres, Z-up (glTF export converts to Y-up). Each registry entry declares its anchor: base centre for most assets, geometry centre for fruit, ceiling attachment for pendants, wall attachment centre for wall props, finished-floor level for drains. The GLB extras preserve the asset ID, anchor, generator and provenance. GLBs are not committed; regenerate on demand.
In a Blender scene: `from procassets.market import fruit_mesh, to_obj` etc.

## Scaling
- **Instance, don't clone.** Build one mesh per variant and link many objects to it (see `replace_market_assets`: 4 variants per fruit kind shared across ~190 objects). Per-object colour/roughness jitter comes from the material's Object-Info random, not from mesh copies.
- **Budgets (measured, triangles):** public-realm props 50–1,450 (bike rack and tactile tile are the heaviest: lower `n`/segments for web); lifestyle props 500–2,450 (potted olive heaviest); fruit ~800, crate ~360, basket ~450, bread ~950, herb ~560, stall ~460, bench ~340, lamp ~200, cafe set ~940, person ~1,140, plane tree ~13,300 (6,000 leaves; lower `leaves` for distance/web use).
- **Web (`studio/` Three.js rooms):** export GLB, load with `GLTFLoader`, use `InstancedMesh` for repeated props; drop tree `leaves` to ~1,500 and fruit segments for mobile budgets.

## Reuse map
`registry.json` -> `reuse` lists intended consumers: `studio/cafe` (cafe_set, crates, fruit, bread, herbs), `studio/florist` (herbs, baskets), `studio/hall` / `studio/museum` / `studio/hotel` (people, bench, lamp, trees).
Not reusable (brand/IP, wrong context): Kona/Speedmax/Cervélo bikes, Nike/Breitling items, WYLD athlete figures and cartoon characters.

## Known issues
- `--sheet` contact sheet is a rough QA aid: layout/camera are approximate, and the `sofa_two_seat` slot renders as an unexplained white block there (its GLB dimensions are correct, 1.8 x 0.88 x 0.8 m); inspect the GLB directly before relying on that asset.

## Limits (be honest in captions)
Figures have procedural faces and fingers; they remain illustrative and need visual review before foreground use. Fruit and crates are modelled, not scanned.

## Shared scene standards

Use this registry for generic market, furniture and lifestyle assets. Extend existing generators rather than adding another prop library. [`studio/scene_kit`](../../scene_kit/README.md) supplies the shared scene contract, material helpers, collision proxies, oak variants and validation. Keep render meshes separate from collision meshes; collider friction/restitution are proposed values until tested in the consuming runtime. Frame-rate targets are budgets, not measured results.

`check_geometry.py` checks outward cap normals, fixed fabric edges, world gravity, sag in metres and original mesh preservation. It never renders. Khronos validation is provided by `studio/scene_kit/validate_glb.cjs`.

For Gaudí, `render/build.py --prepare-only --save-blend ...` builds one derived scene. The remote pilot renders every view from that same saved scene and hash. **Mac rendering is disabled in the Gaudí rendering entry points by user request. Do not use `--sheet` on this device.**

## Procedural surfaces (opt-in)
A registry entry may add `"surfaces": {"Stone": "stone", "Water": "water"}` and `"uv_metres": 0.6`. The exporter then adds box UVs, triangulates n-gons (tangents cannot be computed on them), copies each named material to `S_<Material>_<kind>` and wires a generated colour map and normal map; tangents are exported. Untextured assets sharing the base material stay flat. Textures are 1024 px PNGs embedded in the GLB (about 1.3–2 MB per textured asset). Two Blender pitfalls are handled in `surface.py`: set a generated image's colour space before writing pixels (changing it afterwards blanks the image), and save the image to a real PNG before packing (otherwise the blank original is packed).

Evidence for the first textured set (2026-10-17): all six GLBs pass Khronos glTF validation with 0 errors and 0 warnings; `check_geometry.py` still passes with 0 render invocations; WebGL review shots (headless Chrome, not Blender) sit next to the exports in `projects/gaudi-nexus/output/environment-kit-2026-10-17/`. These are candidates, not production acceptance: rights are original-procedural; quality still needs review in each consuming room and device.

## Per-asset build metadata
`export_glb.py` now writes `<id>.build-meta.json` next to each GLB: `representation` (`geometry-study`), provenance, generator + params, units/axes, triangles, bbox, semantic parts, materials, bytes, sha256. Mobile budget gating is not applied yet; the fields exist so a Konam-side intake can apply its own.
## Detail study and fixes — 18 October 2026

See [the three environment studies](DETAIL_STUDIES_2026-10-18.md) for new mirror, basin and vessel variants, fixed-camera evidence, texture-seed identity, the zero-bevel slab fix, authored inspection directions and measured limits. Run `check_environment.py` for the bounded source geometry checks. Source recipes and historical exports remain preserved; new candidates still need consuming-room and device acceptance.

## Decoration batch — 18 October 2026

`planter_ribbed` and `lantern_louvred` add original supporting-prop studies. `vase_fluted_display` reuses the vessel with 32 flutes, 192 radial segments and two profile samples rather than 48/288/four. It is a deliberate visual variant, not automatically selected LOD. See [the measured review](DECORATION_AND_DISPLAY_2026-10-18.md). Eight bounded source checks cover this and the prior environment studies. Run geometry checks before export; bevel thin parts in their local frame before placement. No image rendering or production promotion occurs in this workflow.

## Display interoperability trial — 18 October 2026

`plinth_display_low` and `display_case_wide` reuse existing display generators with explicit dimensions. See [trial and limitations](DISPLAY_STUDIES_2026-10-18.md). `check_display_studies.py` adds bounded no-render geometry checks. Both GLBs pass Khronos validation and open in the existing Atlas; no external-engine or production acceptance is implied.

## Nature assets (E03), 18 October 2026

- `procassets/nature.py` adds `water_surface` and `paving_field`. Both are flat carriers for procedural surfaces.
- `surface.py` adds `stone_wet`, which is the same stone and seed with a puddle roughness map. Existing `stone` pixels are unchanged.
- The `tree` builder now reads optional `seed`, `leaf_scale` and `portable` params. Defaults reproduce `tree_platane`. `portable: true` replaces the bark and leaf shaders, which do not export, with glTF materials. Without it, the bark exports white.
- New entries: `platane_s{7,19,31}_lod{0,1,2}`, `water_surface_tile` and `paving_field_{dry,wet}`.
- Measured results: `projects/gaudi-nexus/output/nature-assets-2026-10-18/experiment-receipt.json`.
  - Adopted: tree LOD set with instancing.
  - Rejected: water plane for geo worlds.
  - Rejected: puddle mask, because it repeats on every slab.
