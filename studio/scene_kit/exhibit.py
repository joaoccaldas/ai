"""studio/scene_kit/exhibit.py: Structural Interpretation & Cultural Exhibits.

Gaudí tension and funicular force exhibits for the Digital Culture Centre.
All coordinates in metres, Z-up. Real-world physical dimensions.
"""
import math
from .geometry import MeshBuilder


def catenary_point(span, sag, x):
    """Exact hyperbolic cosine catenary curve: y = a * cosh(x/a) - a."""
    a = (span ** 2) / (8.0 * max(0.01, sag))
    return a * (math.cosh(x / a) - 1.0)


def funicular_model_exhibit(name, collection, materials, anchor=(0, 0, 0), span=3.6, height=2.6):
    """Gaudí funicular hanging-chain equilibrium model with base inversion mirror.

    Materials:
      0: Smoked Walnut Plinth
      1: Burnished Brass Gantry Frame & Weights
      2: Mirror Glass Inversion Well
      3: Steel Tension Wires
      4: Tactile Brass Handrail
    """
    m = MeshBuilder()
    ax, ay, az = anchor

    # 1. Exhibition Plinth Base (0.85m viewing height with recessed mirror tray)
    plinth_w, plinth_d, plinth_h = span + 0.5, 2.0, 0.85
    m.box((ax, ay, az + plinth_h / 2), (plinth_w, plinth_d, plinth_h), material=0)

    # 2. Planar Reflection Mirror Well (Allows viewing inverted catenary compression arches)
    mirror_margin = 0.18
    m.box((ax, ay, az + plinth_h + 0.005),
          (plinth_w - mirror_margin * 2, plinth_d - mirror_margin * 2, 0.01), material=2)

    # 3. Slender Brass Gantry Frame (Supporting hanging suspension chains)
    col_r = 0.022
    col_h = height
    corners = [
        (ax - span / 2, ay - 0.75), (ax + span / 2, ay - 0.75),
        (ax - span / 2, ay + 0.75), (ax + span / 2, ay + 0.75)
    ]
    for cx, cy in corners:
        m.tube([(cx, cy, az + plinth_h), (cx, cy, az + plinth_h + col_h)],
               [col_r, col_r], material=1, sides=8)

    # Top gantry rails
    m.tube([(ax - span / 2, ay - 0.75, az + plinth_h + col_h),
            (ax + span / 2, ay - 0.75, az + plinth_h + col_h)], [0.018, 0.018], material=1)
    m.tube([(ax - span / 2, ay + 0.75, az + plinth_h + col_h),
            (ax + span / 2, ay + 0.75, az + plinth_h + col_h)], [0.018, 0.018], material=1)

    # Cross spreaders
    for sx in [-span / 4, 0.0, span / 4]:
        m.tube([(ax + sx, ay - 0.75, az + plinth_h + col_h),
                (ax + sx, ay + 0.75, az + plinth_h + col_h)], [0.012, 0.012], material=1)

    # 4. Inverted Catenary Chains with Suspended Brass Balancing Weights
    ribs = 7
    sag_profile = [0.75, 1.15, 1.45, 1.65, 1.45, 1.15, 0.75]
    for r in range(ribs):
        y_pos = ay - 0.55 + (1.10 / max(1, ribs - 1)) * r
        sag = sag_profile[r]
        steps = 18
        pts = []
        for s in range(steps + 1):
            t = -1.0 + 2.0 * s / steps
            x = ax + (span / 2) * t
            z = az + plinth_h + col_h - catenary_point(span, sag, (span / 2) * t)
            pts.append((x, y_pos, z))
        m.tube(pts, [0.0035] * len(pts), material=3, sides=6)

        # Suspended lead/brass weight pendants
        for drop_idx in [4, 9, 14]:
            wx, wy, wz = pts[drop_idx]
            m.tube([(wx, wy, wz - 0.12), (wx, wy, wz)], [0.003, 0.003], material=3, sides=6)
            m.box((wx, wy, wz - 0.15), (0.028, 0.028, 0.055), material=1)

    # 5. Protective Perimeter Tactile Rail (1.0m height, offset for accessibility)
    rail_w, rail_d = plinth_w + 0.35, plinth_d + 0.35
    rail_pts = [
        (ax - rail_w / 2, ay - rail_d / 2, az + 0.95),
        (ax + rail_w / 2, ay - rail_d / 2, az + 0.95),
        (ax + rail_w / 2, ay + rail_d / 2, az + 0.95),
        (ax - rail_w / 2, ay + rail_d / 2, az + 0.95),
        (ax - rail_w / 2, ay - rail_d / 2, az + 0.95)
    ]
    m.tube(rail_pts, [0.016] * len(rail_pts), material=4, sides=8)

    # Rail stanchions
    for rx, ry in [
        (ax - rail_w / 2, ay - rail_d / 2), (ax + rail_w / 2, ay - rail_d / 2),
        (ax + rail_w / 2, ay + rail_d / 2), (ax - rail_w / 2, ay + rail_d / 2),
        (ax, ay - rail_d / 2), (ax, ay + rail_d / 2)
    ]:
        m.tube([(rx, ry, az), (rx, ry, az + 0.95)], [0.014, 0.014], material=4, sides=6)

    obj = m.object(name, collection, materials, smooth=True)
    obj['asset_role'] = 'cultural_exhibit'
    obj['competition_program'] = 'Digital Culture Centre: Gaudí Structural Equilibrium'
    obj['interactive_mechanism'] = 'Planar Inversion Mirror'
    obj['funicular_span_m'] = span
    obj['funicular_max_sag_m'] = max(sag_profile)
    return obj
