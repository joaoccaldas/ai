"""studio/scene_kit/market_bay.py: Modular Biophilic Market Stall Unit.

Scalable 3.0 m x 3.0 m modular bay for local farmers and artisans.
Follows Gaudí Living Threshold competition brief: proximity market,
sustainable material palette, service integration, and accessibility.
"""
from .geometry import MeshBuilder


def modular_market_stall(name, collection, materials, anchor=(0, 0, 0),
                         orientation='SOUTH', show_hygiene_core=True):
    """3.0m x 3.0m modular timber market bay.

    Materials:
      0: FSC Chestnut Timber Frame
      1: Breathable Linen Canopy
      2: Terracotta Slotted Produce Trays
      3: Stainless Steel Wash Basin & Countertop
      4: Bronze Base Boots & Hardware
      5: Warm LED Emitter
    """
    m = MeshBuilder()
    ax, ay, az = anchor
    w, d, h = 3.0, 2.8, 2.85
    post_w = 0.11

    # 1. Four Main Structural Timber Posts (110mm x 110mm)
    corners = [
        (ax - w / 2 + post_w / 2, ay - d / 2 + post_w / 2),
        (ax + w / 2 - post_w / 2, ay - d / 2 + post_w / 2),
        (ax - w / 2 + post_w / 2, ay + d / 2 - post_w / 2),
        (ax + w / 2 - post_w / 2, ay + d / 2 - post_w / 2)
    ]
    for px, py in corners:
        m.box((px, py, az + h / 2), (post_w, post_w, h), material=0)
        # Cast bronze pillar shoe (wash-down hygiene protection)
        m.box((px, py, az + 0.075), (post_w + 0.02, post_w + 0.02, 0.15), material=4)

    # 2. Transverse Beams & Canopy Rafters
    m.box((ax, ay - d / 2 + post_w / 2, az + h - 0.07), (w, post_w, 0.14), material=0)
    m.box((ax, ay + d / 2 - post_w / 2, az + h - 0.25), (w, post_w, 0.14), material=0)
    for rx in [ax - w / 2 + 0.15, ax, ax + w / 2 - 0.15]:
        m.tube([(rx, ay + d / 2, az + h - 0.25),
                (rx, ay - d / 2 - 0.35, az + h - 0.02)], [0.028, 0.028], material=0, sides=8)

    # 3. Breathable Scalloped Linen Awning Membrane
    m.face([
        (ax - w / 2, ay + d / 2 - 0.1, az + h - 0.24),
        (ax + w / 2, ay + d / 2 - 0.1, az + h - 0.24),
        (ax + w / 2, ay - d / 2 - 0.4, az + h),
        (ax - w / 2, ay - d / 2 - 0.4, az + h)
    ], material=1)

    # 4. Front Customer Counter & Terracotta Produce Bins (0.86m height)
    front_y = ay - 0.45
    m.box((ax, front_y, az + 0.43), (w - 0.35, 0.85, 0.86), material=0)

    # Four tilted terracotta produce bins
    bin_w = (w - 0.5) / 4.0
    for b in range(4):
        bx = ax - (w - 0.5) / 2 + bin_w * (b + 0.5)
        m.box((bx, front_y, az + 0.93), (bin_w - 0.04, 0.78, 0.13), material=2)

    # 5. Integrated Hygiene & Service Core (Back Counter: 0.90m height)
    if show_hygiene_core:
        back_y = ay + 0.85
        m.box((ax, back_y, az + 0.45), (w - 0.35, 0.65, 0.90), material=0)
        # Stainless prep sink
        m.box((ax + 0.75, back_y, az + 0.92), (0.42, 0.42, 0.14), material=3)
        # Vertical faucet pipe
        m.tube([(ax + 0.75, back_y + 0.16, az + 0.92),
                (ax + 0.75, back_y + 0.16, az + 1.18)], [0.012, 0.012], material=4, sides=6)
        # Horizontal spout
        m.tube([(ax + 0.75, back_y + 0.04, az + 1.16),
                (ax + 0.75, back_y + 0.16, az + 1.16)], [0.010, 0.010], material=4, sides=6)
        # 3 Discrete waste/recycling receptacles (organic, paper, general)
        for idx, wx in enumerate([-0.75, -0.38, 0.0]):
            m.box((ax + wx, back_y, az + 0.36), (0.30, 0.45, 0.68), material=3)

    # 6. Integrated Glare-Free LED Luminaire Strip
    m.box((ax, front_y, az + h - 0.42), (w - 0.5, 0.04, 0.02), material=5)

    obj = m.object(name, collection, materials, smooth=True)
    obj['asset_role'] = 'market_stall'
    obj['module_dimension_m'] = [w, d, h]
    obj['orientation'] = orientation
    obj['hygiene_core'] = show_hygiene_core
    return obj
