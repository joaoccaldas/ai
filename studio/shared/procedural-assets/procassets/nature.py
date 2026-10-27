"""nature.py - ground-plane nature carriers (no external assets). See ../README.md

Water and paving are flat carriers for procedural surfaces: their value is the
material (surface.py), not silhouette. A runtime may rescale the water tile and
its texture repeat; record that adaptation with the consuming scene.
"""
import bmesh
import random


def water_surface(w=40.0, d=40.0, seg=1):   # mats: 0 water
    """Upward-facing water tile centred on the origin at z=0."""
    if not (w > 0 and d > 0 and 1 <= seg <= 64):
        raise ValueError('Water tile needs positive size and 1-64 segments')
    bm = bmesh.new()
    grid = [[bm.verts.new((-w / 2 + w * i / seg, -d / 2 + d * j / seg, 0.0)) for i in range(seg + 1)] for j in range(seg + 1)]
    for j in range(seg):
        for i in range(seg):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])).material_index = 0
    return bm


def paving_field(w=3.0, d=3.0, slab=0.6, joint=0.008, h=0.04, tilt=0.004, seed=5):   # mats: 0 stone, 1 joint bed
    """Square-slab paving on a joint bed. Each slab sinks/tilts by a few mm
    (seeded), so water would collect unevenly; the bed shows in the joints."""
    if not (w > 0 and d > 0 and 0.1 <= slab <= 2 and 0 < joint < slab / 4 and 0 < h <= 0.2 and 0 <= tilt <= 0.02):
        raise ValueError('Invalid paving parameters')
    rnd = random.Random(seed); bm = bmesh.new()
    nx, ny = max(1, round(w / slab)), max(1, round(d / slab)); sx, sy = w / nx, d / ny
    bed = [bm.verts.new(c) for c in ((-w / 2, -d / 2, h * .5), (w / 2, -d / 2, h * .5), (w / 2, d / 2, h * .5), (-w / 2, d / 2, h * .5))]
    bm.faces.new(bed).material_index = 1
    for j in range(ny):
        for i in range(nx):
            x0, y0 = -w / 2 + i * sx + joint / 2, -d / 2 + j * sy + joint / 2
            x1, y1 = x0 + sx - joint, y0 + sy - joint
            sink, ax, ay = rnd.uniform(-tilt, 0), rnd.uniform(-tilt, tilt), rnd.uniform(-tilt, tilt)
            top = lambda x, y: h + sink + ax * (x - (x0 + x1) / 2) / sx + ay * (y - (y0 + y1) / 2) / sy
            corners = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
            t = [bm.verts.new((x, y, top(x, y))) for x, y in corners]
            b = [bm.verts.new((x, y, h * .5)) for x, y in corners]
            bm.faces.new(t)
            for k in range(4):   # visible slab edges down to the bed
                bm.faces.new((b[k], b[(k + 1) % 4], t[(k + 1) % 4], t[k]))
    bm.normal_update()
    return bm
