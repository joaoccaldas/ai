"""Procasset generator for Gaudí structural funicular catenary exhibit.

Units: metres, Z-up. Real-world architectural proportions.
Materials:
  0: Timber (base plinth)
  1: Mirror (reflection well)
  2: Brass (gantry structure and counterweights)
  3: Steel (hanging tension cables and protective rail)
"""
import math
import bmesh
from mathutils import Vector
from .geom import box, cyl


def funicular_catenary_bm(w=3.2, d=1.8, h=2.4):
    bm = bmesh.new()
    plinth_h = 0.85

    # 1. Base Exhibition Plinth
    box(bm, (0, 0, plinth_h / 2), (w, d, plinth_h), 0, 0)

    # 2. Inversion Mirror Recess
    box(bm, (0, 0, plinth_h + 0.005), (w - 0.3, d - 0.3, 0.01), 0, 1)

    # 3. Slender Brass Gantry Frame
    col_r = 0.02
    frame_h = h - plinth_h
    for cx in (-w / 2 + 0.2, w / 2 - 0.2):
        for cy in (-d / 2 + 0.2, d / 2 - 0.2):
            cyl(bm, (cx, cy, plinth_h), (cx, cy, plinth_h + frame_h), col_r, col_r, 8, 2)

    # Top Gantry Beams
    cyl(bm, (-w / 2 + 0.2, -d / 2 + 0.2, plinth_h + frame_h),
        (w / 2 - 0.2, -d / 2 + 0.2, plinth_h + frame_h), 0.016, 0.016, 8, 2)
    cyl(bm, (-w / 2 + 0.2, d / 2 - 0.2, plinth_h + frame_h),
        (w / 2 - 0.2, d / 2 - 0.2, plinth_h + frame_h), 0.016, 0.016, 8, 2)

    # 4. Inverted Catenary Ribs
    ribs = 5
    span = w - 0.6
    sag_profile = [0.55, 0.85, 1.15, 0.85, 0.55]
    for r in range(ribs):
        y = (-d / 2 + 0.4) + (d - 0.8) * r / max(1, ribs - 1)
        sag = sag_profile[r]
        steps = 14
        pts = []
        for s in range(steps + 1):
            t = -1.0 + 2.0 * s / steps
            x = (span / 2) * t
            # catenary curve: a * cosh(x/a) - a
            a = (span ** 2) / (8.0 * max(0.01, sag))
            z = plinth_h + frame_h - a * (math.cosh(x / a) - 1.0)
            pts.append(Vector((x, y, z)))
        for p1, p2 in zip(pts, pts[1:]):
            cyl(bm, p1, p2, 0.003, 0.003, 6, 3)

        # Suspended weights
        for mid_idx in [3, 7, 11]:
            mp = pts[mid_idx]
            cyl(bm, mp, (mp.x, mp.y, mp.z - 0.08), 0.002, 0.002, 4, 3)
            box(bm, (mp.x, mp.y, mp.z - 0.11), (0.025, 0.025, 0.05), 0, 2)

    # 5. Protective Brass Handrail
    rw, rd = w + 0.3, d + 0.3
    rail_z = 0.95
    for px, py in [(-rw/2, -rd/2), (rw/2, -rd/2), (rw/2, rd/2), (-rw/2, rd/2)]:
        cyl(bm, (px, py, 0), (px, py, rail_z), 0.014, 0.014, 6, 2)
    cyl(bm, (-rw/2, -rd/2, rail_z), (rw/2, -rd/2, rail_z), 0.016, 0.016, 8, 2)
    cyl(bm, (rw/2, -rd/2, rail_z), (rw/2, rd/2, rail_z), 0.016, 0.016, 8, 2)
    cyl(bm, (rw/2, rd/2, rail_z), (-rw/2, rd/2, rail_z), 0.016, 0.016, 8, 2)
    cyl(bm, (-rw/2, rd/2, rail_z), (-rw/2, -rd/2, rail_z), 0.016, 0.016, 8, 2)

    return bm
