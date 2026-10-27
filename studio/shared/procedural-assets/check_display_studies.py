"""No-render checks for the two fixed display-study recipes, not all variants."""
import hashlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from procassets.interiors import display_case_glass, plinth_display

registry = json.loads(Path(__file__).with_name('registry.json').read_text())
rows = {row['id']: row for row in registry['assets']}
results = []
for identity, builder, expected, material_ids in (
    ('plinth_display_low', plinth_display, (.86, .66, .55), {0, 1}),
    ('display_case_wide', display_case_glass, (.9, .5, 1.25), {0, 1, 2}),
):
    row = rows[identity]
    mesh = builder(**row['params'])
    again = builder(**row['params'])
    assert mesh.verts and mesh.faces
    assert all(math.isfinite(c) for v in mesh.verts for c in v.co)
    assert all(face.calc_area() > 1e-12 for face in mesh.faces)
    low = [min(v.co[k] for v in mesh.verts) for k in range(3)]
    high = [max(v.co[k] for v in mesh.verts) for k in range(3)]
    assert abs(low[2]) < 1e-6, (identity, 'base contact', low[2])
    assert all(abs(high[k]-low[k]-expected[k]) < 1e-6 for k in range(3))
    assert all(abs(high[k]+low[k]) < 1e-6 for k in (0, 1))
    assert {face.material_index for face in mesh.faces} == material_ids
    assert len(mesh.verts) == len(again.verts)
    assert all((a.co-b.co).length < 1e-8 for a, b in zip(mesh.verts, again.verts))
    mesh.normal_update()
    # Both are assemblies of closed primitives; this does not test collision.
    assert all(edge.is_manifold for edge in mesh.edges)
    assert all(face.normal.length > .999 for face in mesh.faces)
    results.append({'id': identity, 'boundsSourceZUpMetres': [low, high],
                    'faces': len(mesh.faces), 'vertices': len(mesh.verts),
                    'checks': ['finite', 'positive_face_area', 'base_contact',
                               'expected_dimensions', 'material_slots',
                               'repeat_geometry', 'closed_primitives', 'unit_normals']})
    mesh.free()
    again.free()

result = {'schemaVersion': 1, 'rendered': False, 'productionAccepted': False,
          'registrySha256': hashlib.sha256(Path(__file__).with_name('registry.json').read_bytes()).hexdigest(),
          'assets': results}
if '--' in sys.argv:
    output = Path(sys.argv[sys.argv.index('--')+1])
    with output.open('x') as stream:
        json.dump(result, stream, indent=2)
print(json.dumps(result))
