"""studio/scene_kit/paving.py: Permeable Civic Paving & Drainage Module.

Modular large-format Montjuïc-style stone pavers with 4mm porous gravel joints
and embedded Catalan glazed ceramic (trencadís) rainwater guidance gutters.
"""
from .geometry import MeshBuilder


def permeable_paving_module(name, collection, materials, anchor=(0, 0, 0),
                            length_m=4.8, width_m=2.4, tile_module=(1.196, 0.596, 0.06)):
    """Modular permeable plaza paving assembly.

    Materials:
      0: Montjuïc Limestone Paver
      1: Porous Permeable Gravel Joint
      2: Glazed Ceramic Trencadís Gutter
    """
    m = MeshBuilder()
    ax, ay, az = anchor
    tw, td, th = tile_module
    joint = 0.004

    cols = int(round(length_m / (tw + joint)))
    rows = int(round(width_m / (td + joint)))

    # Base permeable bedding gravel slab
    m.box((ax, ay, az - th / 2), (length_m, width_m, th * 0.8), material=1)

    # Flagstone array with 4mm joints
    x_start = ax - (cols * (tw + joint)) / 2 + tw / 2 + joint / 2
    y_start = ay - (rows * (td + joint)) / 2 + td / 2 + joint / 2

    for c in range(cols):
        for r in range(rows):
            px = x_start + c * (tw + joint)
            py = y_start + r * (td + joint)
            m.box((px, py, az + th / 2), (tw, td, th), material=0)

    # Central recessed Catalan trencadís drainage micro-gutter (0.18m wide, 0.02m deep)
    gutter_y = ay
    m.box((ax, gutter_y, az + th - 0.01), (length_m, 0.18, 0.02), material=2)

    obj = m.object(name, collection, materials, smooth=False)
    obj['asset_role'] = 'permeable_paving'
    obj['dimensions_m'] = [length_m, width_m, th]
    obj['tile_module_m'] = tile_module
    obj['joint_width_m'] = joint
    return obj
