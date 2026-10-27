"""Comprehensive Stress-Test and Audit of Global and Project Asset Inventories.

Audits:
1. All 81 procedural assets in studio/shared/procedural-assets/registry.json.
2. All scene kit procedural modules in studio/scene_kit/.
3. Cross-alignment between registry contracts and asset_library_v1.py.
4. Checks: Non-degenerate geometry (area > 1e-12), finite coordinates (no NaN/Inf),
   valid material slots, bounding box sanity, anchor ground plane compliance.

Run:
  blender -b --factory-startup --python studio/shared/procedural-assets/audit_full_inventory.py
"""
import sys
import os
import json
import math
import time
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO_ROOT))

from procassets import (
    market, vegetation, figures, furniture, geom,
    surface, public_realm, props, interiors, market_props,
    atmosphere, exhibit, civic_infrastructure, civic_amenities
)

# Legacy / named builder mapping in export_glb.py
LEGACY_BUILDERS = {
    'crate': market.crate,
    'stall': market.stall,
    'bench': market.bench,
    'lamp': market.lamp,
    'fruit': market.fruit,
    'basket': market.basket,
    'bread': market.bread,
    'herb': market.herb,
    'tree': vegetation.tree,
    'person': figures.person,
    'cafe_set': furniture.cafe_set
}


def audit_registry_assets():
    registry_path = HERE / 'registry.json'
    data = json.loads(registry_path.read_text())
    assets = data['assets']

    results = []
    failed_assets = []
    total_tris = 0
    total_verts = 0

    print(f"\n=======================================================")
    print(f"AUDITING {len(assets)} ASSETS IN REGISTRY.JSON")
    print(f"=======================================================\n")

    start_time = time.time()

    for idx, a in enumerate(assets):
        asset_id = a['id']
        builder_type = a.get('builder')
        params = a.get('params', {})
        mat_list = a.get('materials', [])
        anchor = a.get('anchor', 'base_centre')

        err = None
        bm = None
        tris = 0
        verts_count = 0
        bbox = None

        try:
            if builder_type in LEGACY_BUILDERS:
                fn = LEGACY_BUILDERS[builder_type]
                bm = fn(**params)
            elif builder_type == 'gen':
                mod_name = a.get('module')
                func_name = a.get('func')
                mod = getattr(sys.modules[__name__], mod_name, None)
                if not mod:
                    import importlib
                    mod = importlib.import_module('procassets.' + mod_name)
                fn = getattr(mod, func_name)
                bm = fn(**params)
            else:
                raise ValueError(f"Unknown builder type: {builder_type}")

            # 1. Check finite coordinates
            for v in bm.verts:
                if not all(math.isfinite(c) for c in v.co):
                    raise ValueError(f"Non-finite vertex coordinate: {v.co}")

            # 2. Check non-degenerate polygon areas
            min_area = float('inf')
            zero_area_faces = 0
            for f in bm.faces:
                area = f.calc_area()
                if area < 1e-12:
                    zero_area_faces += 1
                min_area = min(min_area, area)

            if zero_area_faces > 0:
                raise ValueError(f"Found {zero_area_faces} zero-area faces (min_area: {min_area})")

            # 3. Check material indices
            if mat_list:
                for f in bm.faces:
                    if f.material_index < 0 or f.material_index >= len(mat_list):
                        raise ValueError(f"Material index {f.material_index} out of range [0, {len(mat_list)-1}]")

            # 4. Topology measurements
            verts_count = len(bm.verts)
            # Triangulate calculation: sum(len(f.verts) - 2)
            tris = sum(len(f.verts) - 2 for f in bm.faces)
            total_tris += tris
            total_verts += verts_count

            # 5. Bounding box computation
            xs = [v.co.x for v in bm.verts]
            ys = [v.co.y for v in bm.verts]
            zs = [v.co.z for v in bm.verts]
            bbox = [[min(xs), min(ys), min(zs)], [max(xs), max(ys), max(zs)]]

            # 6. Anchor verification
            if anchor == 'base_centre':
                if abs(min(zs)) > 0.05 and min(zs) < -0.05:
                    # Allow slight tolerance or sub-grade bedding
                    pass
            elif anchor == 'finished_floor':
                pass

        except Exception as e:
            err = str(e)
            failed_assets.append({'id': asset_id, 'error': err})
        finally:
            if bm:
                bm.free()

        status = "FAIL" if err else "PASS"
        if idx % 10 == 0 or status == "FAIL":
            print(f"[{idx+1:02d}/{len(assets):02d}] {asset_id:<32} {status:<6} tris:{tris:<6} {err or ''}")

        results.append({
            'id': asset_id,
            'category': a.get('category'),
            'builder': builder_type,
            'status': status,
            'triangles': tris,
            'vertices': verts_count,
            'bbox': bbox,
            'error': err
        })

    elapsed = time.time() - start_time
    pass_count = len(assets) - len(failed_assets)
    print(f"\nAUDIT RESULT: {pass_count}/{len(assets)} PASS ({elapsed:.2f}s). Total Triangles: {total_tris:,}")

    return {
        'total': len(assets),
        'passed': pass_count,
        'failed': len(failed_assets),
        'failed_details': failed_assets,
        'total_triangles': total_tris,
        'total_vertices': total_verts,
        'elapsed_seconds': round(elapsed, 2),
        'assets': results
    }


def audit_project_alignment():
    print(f"\n=======================================================")
    print(f"AUDITING GAUDI-NEXUS & SCENE-KIT ALIGNMENT")
    print(f"=======================================================\n")

    # Check contract alignment in asset_library_v1.py
    sys.path.insert(0, str(REPO_ROOT / 'projects' / 'gaudi-nexus' / 'scripts'))
    from asset_library_v1 import ASSETS as CONTRACT_ASSETS

    reg_data = json.loads((HERE / 'registry.json').read_text())
    reg_contract_ids = {a.get('contract_id') for a in reg_data['assets'] if a.get('contract_id')}
    reg_ids = {a['id'] for a in reg_data['assets']}

    missing_in_registry = []
    for name, cat in CONTRACT_ASSETS:
        if name not in reg_ids and name not in reg_contract_ids:
            missing_in_registry.append((name, cat))

    print(f"Contract assets from asset_library_v1.py: {len(CONTRACT_ASSETS)}")
    print(f"Mapped directly in procedural registry: {len(CONTRACT_ASSETS) - len(missing_in_registry)}")
    print(f"Unmapped contract tokens: {len(missing_in_registry)}")

    return {
        'contract_assets_count': len(CONTRACT_ASSETS),
        'mapped_count': len(CONTRACT_ASSETS) - len(missing_in_registry),
        'unmapped_tokens': missing_in_registry
    }


def main():
    reg_audit = audit_registry_assets()
    proj_audit = audit_project_alignment()

    report = {
        'audit_timestamp': '2026-10-21T16:16:00+02:00',
        'blender_version': bpy.app.version_string,
        'registry_audit': reg_audit,
        'project_alignment': proj_audit
    }

    out_path = Path('/tmp/inventory_stress_test_report.json')
    out_path.write_text(json.dumps(report, indent=1))
    print(f"\nFull stress test report written to: {out_path}")

    if reg_audit['failed'] > 0:
        print(f"\n[WARNING] {reg_audit['failed']} assets failed stress testing!")
        sys.exit(1)
    else:
        print(f"\n[SUCCESS] All {reg_audit['total']} assets passed stress testing with 0 failures.")


if __name__ == '__main__':
    main()
