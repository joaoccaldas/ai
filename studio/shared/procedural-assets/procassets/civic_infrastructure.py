"""Procasset generators for modular civic market bays and permeable paving.

Units: metres, Z-up. Real-world architectural proportions.
Materials for market_bay:
  0: Timber (structure and counters)
  1: Canvas (shading awning)
  2: Terracotta (produce bins)
  3: Steel (wash basin, waste receptacles)
  4: Brass (shoes and hardware)

Materials for permeable_paving:
  0: Stone (limestone flagstones)
  1: Concrete (permeable gravel joint)
  2: Ceramic (trencadís drainage channel)
"""
import bmesh
from .geom import box, cyl


def market_bay_bm(w=3.0, d=2.8, h=2.8):
    bm = bmesh.new()
    pw = 0.11

    # 1. 4 Corner Timber Posts
    corners = [
        (-w / 2 + pw / 2, -d / 2 + pw / 2),
        (w / 2 - pw / 2, -d / 2 + pw / 2),
        (-w / 2 + pw / 2, d / 2 - pw / 2),
        (w / 2 - pw / 2, d / 2 - pw / 2)
    ]
    for px, py in corners:
        box(bm, (px, py, h / 2), (pw, pw, h), 0, 0)
        # Bronze shoe
        box(bm, (px, py, 0.075), (pw + 0.02, pw + 0.02, 0.15), 0, 4)

    # 2. Beams & Incline Canopy Supports
    box(bm, (0, -d / 2 + pw / 2, h - 0.07), (w, pw, 0.14), 0, 0)
    box(bm, (0, d / 2 - pw / 2, h - 0.25), (w, pw, 0.14), 0, 0)
    for rx in [-w / 2 + 0.2, 0.0, w / 2 - 0.2]:
        cyl(bm, (rx, d / 2, h - 0.25), (rx, -d / 2 - 0.35, h - 0.02), 0.026, 0.026, 8, 0)

    # 3. Canvas Awning Membrane
    # Single angled quad panel
    v1 = bm.verts.new((-w / 2, d / 2 - 0.1, h - 0.24))
    v2 = bm.verts.new((w / 2, d / 2 - 0.1, h - 0.24))
    v3 = bm.verts.new((w / 2, -d / 2 - 0.4, h))
    v4 = bm.verts.new((-w / 2, -d / 2 - 0.4, h))
    face = bm.faces.new([v1, v2, v3, v4])
    face.material_index = 1
    face.smooth = True

    # 4. Front Customer Display Counter
    front_y = -0.45
    box(bm, (0, front_y, 0.43), (w - 0.35, 0.85, 0.86), 0, 0)

    # 4 Terracotta produce trays
    bin_w = (w - 0.5) / 4.0
    for b in range(4):
        bx = -(w - 0.5) / 2 + bin_w * (b + 0.5)
        box(bm, (bx, front_y, 0.93), (bin_w - 0.04, 0.78, 0.13), 0, 2)

    # 5. Service Core (Wash sink & waste receptacles)
    back_y = 0.85
    box(bm, (0, back_y, 0.45), (w - 0.35, 0.65, 0.90), 0, 0)
    # Prep sink
    box(bm, (0.75, back_y, 0.92), (0.42, 0.42, 0.14), 0, 3)
    # 3 Waste compartments
    for wx in [-0.75, -0.38, 0.0]:
        box(bm, (wx, back_y, 0.36), (0.30, 0.45, 0.68), 0, 3)

    return bm


def permeable_paving_bm(w=2.4, d=1.2, h=0.06):
    bm = bmesh.new()
    tw, td = 1.196, 0.596
    joint = 0.004

    # Bedding layer
    box(bm, (0, 0, -h * 0.4), (w, d, h * 0.8), 0, 1)

    # 4 Stone flagstones (2x2 grid)
    for c, cx in enumerate([-tw / 2 - joint / 2, tw / 2 + joint / 2]):
        for r, cy in enumerate([-td / 2 - joint / 2, td / 2 + joint / 2]):
            box(bm, (cx, cy, h / 2), (tw, td, h), 0, 0)

    # Central glazed ceramic trencadís drainage channel
    box(bm, (0, 0, h - 0.01), (w, 0.14, 0.02), 0, 2)

    return bm
