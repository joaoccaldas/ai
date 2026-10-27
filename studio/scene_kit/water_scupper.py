"""studio/scene_kit/water_scupper.py: Parabolic Rainwater Scupper & Water Chain.

Directly expresses the proposal's 137.7 L/min dual-roof rainwater harvesting system.
Connects the parabolic roof eave (z = 8.3m to 3.6m) to ground bioswale collection basins.
Units: metres, Z-up. Real-world hydraulics and tectonic craft.
"""
import math
from .geometry import MeshBuilder


def parabolic_scupper_chain(name, collection, materials, anchor=(0, 0, 0),
                            eave_height=4.2, cup_count=14):
    """Cast bronze roof scupper with descending rain chain (kusaritoi) and stone splash basin.

    Materials:
      0: Cast Bronze Scupper & Hardware
      1: Bronze Cup Chain Links
      2: Turned Montjuïc Stone Splash Basin
      3: Washed River Gravel Infill
    """
    m = MeshBuilder()
    ax, ay, az = anchor

    # 1. Cast Bronze Roof Scupper Horn (Flared parabolic nozzle at roof eave)
    scupper_len = 0.65
    scupper_pts = [
        (ax, ay + scupper_len, az + eave_height + 0.12),
        (ax, ay + scupper_len * 0.4, az + eave_height + 0.04),
        (ax, ay, az + eave_height)
    ]
    radii = [0.08, 0.065, 0.05]
    m.tube(scupper_pts, radii, material=0, sides=8)

    # Scupper mounting plate & wall bracket
    m.box((ax, ay + scupper_len + 0.02, az + eave_height + 0.12), (0.24, 0.04, 0.28), material=0)

    # 2. Descending Rain Chain Cups (Kusaritoi: petal-shaped funnels guiding laminar flow)
    drop_h = eave_height - 0.35  # Distance down to splash basin top
    pitch = drop_h / max(1, cup_count)

    for i in range(cup_count):
        cz = az + eave_height - (i + 0.5) * pitch
        # Truncated cone cup: wider at top, narrower at bottom
        cup_pts = [(ax, ay, cz - pitch * 0.35), (ax, ay, cz + pitch * 0.35)]
        m.tube(cup_pts, [0.025, 0.048], material=1, sides=6)
        # Connecting link rod between cups
        m.tube([(ax, ay, cz - pitch * 0.5), (ax, ay, cz + pitch * 0.5)], [0.004, 0.004], material=1, sides=4)

    # 3. Turned Montjuïc Stone Splash Basin (Ground-level bio-retention receiver)
    basin_r = 0.45
    basin_h = 0.28
    m.tube([(ax, ay, az), (ax, ay, az + basin_h)], [basin_r, basin_r], material=2, sides=16)

    # Basin interior recessed gravel collector
    m.tube([(ax, ay, az + basin_h - 0.06), (ax, ay, az + basin_h - 0.01)],
           [basin_r - 0.08, basin_r - 0.08], material=3, sides=12)

    # Ground overflow drainage slit leading to bioswale swale
    m.box((ax, ay - basin_r, az + basin_h * 0.6), (0.12, 0.18, 0.05), material=0)

    obj = m.object(name, collection, materials, smooth=True)
    obj['asset_role'] = 'rainwater_scupper'
    obj['eave_height_m'] = eave_height
    obj['drainage_flow_capacity_l_min'] = 150.0
    return obj
