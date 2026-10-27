"""studio/scene_kit/shade_pergola.py: Parametric Biophilic Shade Pergola.

Modular 4.8m x 3.6m glulam timber pergola supporting climbing wisteria/jasmine vines.
Creates a natural microclimate transition between the open plaza and market concourse.
Units: metres, Z-up. Real-world structural joinery and botanical representation.
"""
import math
import random
from .geometry import MeshBuilder


def biophilic_pergola(name, collection, materials, anchor=(0, 0, 0),
                      length=4.8, width=3.6, height=3.2, seed=42):
    """Modular timber pergola with bronze pillar shoes, cross rafters, and vines.

    Materials:
      0: FSC Glulam Chestnut Timber (Pillars & Beams)
      1: Cast Bronze Shoes & Hardware
      2: Climbing Vine Stems (Woody Lianas)
      3: Translucent Foliage (Wisteria / Jasmine leaves)
      4: Flowering Clusters (Lilac / White Racemes)
    """
    m = MeshBuilder()
    ax, ay, az = anchor
    rng = random.Random(seed)

    post_w = 0.14
    dx, dy = length / 2 - post_w / 2, width / 2 - post_w / 2

    # 1. Four Main Glulam Columns with Cast Bronze Base Shoes
    corners = [(ax - dx, ay - dy), (ax + dx, ay - dy),
               (ax - dx, ay + dy), (ax + dx, ay + dy)]
    for cx, cy in corners:
        m.box((cx, cy, az + height / 2), (post_w, post_w, height), material=0)
        # Bronze shoe to prevent water capillary intake
        m.box((cx, cy, az + 0.09), (post_w + 0.025, post_w + 0.025, 0.18), material=1)

    # 2. Longitudinal Primary Beams (0.12m x 0.22m)
    beam_h = 0.22
    beam_w = 0.12
    for by in [ay - dy, ay + dy]:
        m.box((ax, by, az + height - beam_h / 2), (length + 0.6, beam_w, beam_h), material=0)

    # 3. Transverse Shading Rafters (0.08m x 0.16m at 0.6m pitch)
    rafter_count = int(round(length / 0.6)) + 1
    rafter_h = 0.16
    rafter_w = 0.08
    for i in range(rafter_count):
        rx = (ax - length / 2) + i * (length / max(1, rafter_count - 1))
        m.box((rx, ay, az + height + rafter_h / 2), (rafter_w, width + 0.8, rafter_h), material=0)

    # 4. Climbing Lianas (Twisting woody vine stems wrapping around columns)
    for cx, cy in corners[:2]:  # Grow up the two southern pillars
        vine_pts = []
        steps = 24
        for s in range(steps + 1):
            t = s / steps
            z = az + t * (height + 0.1)
            angle = t * math.tau * 3.5 + rng.uniform(-0.15, 0.15)
            r = (post_w / 2) * 1.3
            vx = cx + r * math.cos(angle)
            vy = cy + r * math.sin(angle)
            vine_pts.append((vx, vy, z))
        radii = [0.018 - 0.008 * (s / steps) for s in range(steps + 1)]
        m.tube(vine_pts, radii, material=2, sides=6)

    # 5. Canopy Foliage Clusters & Flowering Racemes
    leaf_clusters = 48
    for _ in range(leaf_clusters):
        lx = rng.uniform(ax - length / 2, ax + length / 2)
        ly = rng.uniform(ay - width / 2, ay + width / 2)
        lz = az + height + rng.uniform(0.05, 0.45)
        # Cluster of 4 leaf diamond quads
        for _ in range(4):
            yaw = rng.uniform(0, math.tau)
            pitch = rng.uniform(-0.4, 0.4)
            size = rng.uniform(0.12, 0.22)
            c_y, s_y = math.cos(yaw), math.sin(yaw)
            p0 = (lx, ly, lz)
            p1 = (lx + c_y * size, ly + s_y * size, lz + pitch * size)
            p2 = (lx + c_y * size * 1.6, ly + s_y * size * 1.6, lz + pitch * size * 1.2)
            p3 = (lx + c_y * size * 0.8 - s_y * size * 0.5, ly + s_y * size * 0.8 + c_y * size * 0.5, lz + pitch * size)
            m.face([p0, p1, p2, p3], material=3)

        # Hanging flowering raceme (Wisteria drop)
        if rng.random() > 0.45:
            raceme_len = rng.uniform(0.25, 0.55)
            pts = [(lx, ly, lz), (lx + rng.uniform(-0.04, 0.04), ly + rng.uniform(-0.04, 0.04), lz - raceme_len)]
            m.tube(pts, [0.035, 0.008], material=4, sides=6)

    obj = m.object(name, collection, materials, smooth=True)
    obj['asset_role'] = 'biophilic_pergola'
    obj['dimensions_m'] = [length, width, height + rafter_h]
    obj['solar_shading_factor'] = 0.68  # 68% direct daylight reduction
    return obj
