"""Procasset generators for civic amenities: pergola, water scupper, and market goods.

Units: metres, Z-up. Real-world architectural joinery and botanical details.
Headless bmesh generators compatible with export_glb.py and procedural asset registry.

Materials for shade_pergola:
  0: Timber (FSC chestnut glulam columns & rafters)
  1: Brass (pillar shoes and hardware)
  2: Stem (climbing vine woody lianas)
  3: LeafSilver (wisteria/jasmine translucent leaves)
  4: Petal (flowering lilac/white racemes)

Materials for water_scupper:
  0: Brass (cast bronze flared roof scupper horn)
  1: Brass (kusaritoi chain cups & links)
  2: Stone (turned Montjuïc stone splash basin)
  3: Concrete (washed river gravel bedding)

Materials for market_goods_bread:
  0: Timber (chestnut display crate)
  1: Fabric (linen flour cloth)
  2: Bread (scored artisanal Pa de Pagès sourdough)

Materials for market_goods_charcuterie:
  0: CastIron (wrought iron hanging curing bar)
  1: Brass (suspension S-hooks and ferrules)
  2: HamDark (cured Jamón Ibérico legs)
  3: FuetWhite (aged cured fuet sausages)
"""
import bmesh
import math
from .geom import box, cyl, lathe, arc_tube, apply_contact_ambient_occlusion


def shade_pergola_bm(w=4.8, d=3.6, h=3.2, lod=0):
    bm = bmesh.new()
    post_w = 0.14
    dx = w / 2 - post_w / 2
    dy = d / 2 - post_w / 2

    # 1. 4 Glulam Timber Columns with Bronze Shoes
    corners = [(-dx, -dy), (dx, -dy), (-dx, dy), (dx, dy)]
    for cx, cy in corners:
        # Main Column
        box(bm, (cx, cy, h / 2), (post_w, post_w, h), 0, mi=0)
        # Cast Bronze Shoe (prevents ground rot)
        box(bm, (cx, cy, 0.09), (post_w + 0.025, post_w + 0.025, 0.18), 0, mi=1)

    # 2. Longitudinal Primary Beams (0.12m x 0.22m)
    beam_h = 0.22
    beam_w = 0.12
    box(bm, (0, -dy, h - beam_h / 2), (w + 0.6, beam_w, beam_h), 0, mi=0)
    box(bm, (0, dy, h - beam_h / 2), (w + 0.6, beam_w, beam_h), 0, mi=0)

    # 3. Transverse Cross Rafters
    rafter_count = 5 if lod >= 1 else 7
    rafter_h = 0.14
    rafter_w = 0.08
    for i in range(rafter_count):
        rx = -w / 2 + (w / (rafter_count - 1)) * i
        box(bm, (rx, 0, h + rafter_h / 2), (rafter_w, d + 0.7, rafter_h), 0, mi=0)

    # 4. Climbing Woody Lianas
    liana_cols = [corners[0]] if lod >= 1 else [corners[0], corners[3]]
    for col_idx, (cx, cy) in enumerate(liana_cols):
        z = 0.2
        rad = 0.11
        steps = 10 if lod >= 1 else 18
        while z < h - 0.2:
            ang = (z / h) * math.pi * 5.0
            p0 = (cx + math.cos(ang) * rad, cy + math.sin(ang) * rad, z)
            z_next = min(h - 0.2, z + (h / steps))
            ang_next = (z_next / h) * math.pi * 5.0
            p1 = (cx + math.cos(ang_next) * rad, cy + math.sin(ang_next) * rad, z_next)
            cyl(bm, p0, p1, 0.016, 0.014, 4 if lod >= 1 else 6, mi=2, caps=False)
            z = z_next

    # 5. Canopy Foliage Clusters with Stable-Subset sqrt(original/retained) Shading Compensation
    leaf_scale = 0.45 * (1.22 if lod >= 1 else 1.0)
    for rx_idx in range(rafter_count - 1):
        fx = -w / 2 + (w / (rafter_count - 1)) * (rx_idx + 0.5)
        fy_list = [-d / 4, d / 4] if lod >= 1 else [-d / 4, 0.0, d / 4]
        for fy_idx in fy_list:
            box(bm, (fx, fy_idx, h + rafter_h + 0.04), (leaf_scale, leaf_scale, 0.02), rotz=0.35, mi=3)

    # 6. Hanging Flower Clusters (Lilac/White Racemes) - Omitted at LOD1 as sub-pixel
    if lod == 0:
        for fx_raceme, fy_raceme in [(-1.2, -0.6), (0.4, 0.8), (1.6, -0.4), (-0.5, 0.5)]:
            p_top = (fx_raceme, fy_raceme, h)
            p_bot = (fx_raceme, fy_raceme, h - 0.32)
            cyl(bm, p_top, p_bot, 0.07, 0.01, 8, mi=4, caps=True)

    # Apply pre-computed vertex-color contact ambient occlusion
    apply_contact_ambient_occlusion(bm, ground_z=0.0, falloff=0.20, max_occlusion=0.40)

    return bm


def water_scupper_bm(eave_h=4.2, cup_count=14):
    bm = bmesh.new()

    # 1. Cast Bronze Roof Scupper Horn (Flared parabolic horn at roof edge)
    scupper_len = 0.65
    cyl(bm, (0, scupper_len, eave_h + 0.12), (0, 0, eave_h), 0.08, 0.05, 8, mi=0, caps=True)
    # Mounting plate
    box(bm, (0, scupper_len + 0.02, eave_h + 0.12), (0.24, 0.04, 0.28), 0, mi=0)

    # 2. Descending Rain Chain Cups (Kusaritoi)
    drop_h = eave_h - 0.35
    pitch = drop_h / max(1, cup_count)

    for i in range(cup_count):
        cup_top_z = eave_h - i * pitch
        cup_bot_z = cup_top_z - pitch * 0.65
        # Funnel cup: wide at top, tapered at bottom
        cyl(bm, (0, 0, cup_top_z), (0, 0, cup_bot_z), 0.05, 0.018, 8, mi=1, caps=False)
        # Connecting link down to next cup
        if i < cup_count - 1:
            next_top_z = cup_top_z - pitch
            cyl(bm, (0, 0, cup_bot_z), (0, 0, next_top_z), 0.004, 0.004, 4, mi=1, caps=False)

    # 3. Turned Montjuïc Stone Splash Basin
    basin_h = 0.35
    basin_r = 0.45
    profile = [
        (0.0, 0.0),
        (basin_r * 0.75, 0.0),
        (basin_r, basin_h * 0.45),
        (basin_r, basin_h),
        (basin_r - 0.07, basin_h),
        (basin_r - 0.09, basin_h * 0.35),
        (0.0, basin_h * 0.35)
    ]
    lathe(bm, profile, seg=16, mi=2, cap_bottom=True)

    # 4. Washed River Gravel Infill
    cyl(bm, (0, 0, basin_h * 0.35), (0, 0, basin_h * 0.55), basin_r - 0.09, basin_r - 0.08, 12, mi=3, caps=True)

    apply_contact_ambient_occlusion(bm, ground_z=0.0, falloff=0.15, max_occlusion=0.45)
    return bm


def market_goods_bread_bm():
    bm = bmesh.new()
    w, d, h = 0.65, 0.45, 0.24
    t = 0.014

    # 1. Slatted Timber Crate
    box(bm, (0, 0, t / 2), (w, d, t), 0, mi=0)
    # Side slats (2 tiers)
    for z_off in [0.06, 0.16]:
        box(bm, (-w / 2 + t / 2, 0, z_off), (t, d, 0.07), 0, mi=0)
        box(bm, (w / 2 - t / 2, 0, z_off), (t, d, 0.07), 0, mi=0)
        box(bm, (0, -d / 2 + t / 2, z_off), (w, t, 0.07), 0, mi=0)
        box(bm, (0, d / 2 - t / 2, z_off), (w, t, 0.07), 0, mi=0)

    # 2. Linen Baker's Flour Cloth
    box(bm, (0, 0, 0.08), (w - 0.04, d - 0.04, 0.02), 0, mi=1)

    # 3. Four Artisan Sourdough Loaves (Pa de Pagès)
    loaf_positions = [
        (-w / 4 + 0.02, -d / 4 + 0.01),
        (w / 4 - 0.02, -d / 4 + 0.02),
        (-w / 4 + 0.01, d / 4 - 0.01),
        (w / 4 - 0.01, d / 4 - 0.02)
    ]
    loaf_r = 0.11
    loaf_h = 0.09
    loaf_profile = [
        (0.0, 0.0),
        (loaf_r, 0.01),
        (loaf_r * 0.98, loaf_h * 0.45),
        (loaf_r * 0.75, loaf_h * 0.8),
        (0.0, loaf_h)
    ]
    for lx, ly in loaf_positions:
        lathe(bm, loaf_profile, seg=12, mi=2, cap_bottom=True, center=(lx, ly, 0.09))
        # Artisanal score cut relief
        box(bm, (lx, ly, 0.09 + loaf_h - 0.004), (loaf_r * 1.2, 0.012, 0.008), rotz=0.4, mi=2)

    apply_contact_ambient_occlusion(bm, ground_z=0.0, falloff=0.08, max_occlusion=0.35)
    return bm


def market_goods_charcuterie_bm():
    bm = bmesh.new()

    # 1. Wrought Iron Hanging Curing Bar & Wall Stanchions
    bar_len = 1.2
    cyl(bm, (-bar_len / 2, 0, 1.8), (bar_len / 2, 0, 1.8), 0.014, 0.014, 8, mi=0, caps=True)
    box(bm, (-bar_len / 2 + 0.05, 0.12, 1.8), (0.04, 0.24, 0.04), 0, mi=0)
    box(bm, (bar_len / 2 - 0.05, 0.12, 1.8), (0.04, 0.24, 0.04), 0, mi=0)

    # 2. Suspended Cured Jamón Ibérico Legs (2 hams)
    ham_profile = [
        (0.018, 0.0),       # Hock / trotter
        (0.022, -0.10),     # Shank
        (0.065, -0.26),     # Maza / main muscle belly
        (0.075, -0.42),     # Widest belly
        (0.045, -0.56),     # Tapering flank
        (0.0, -0.62)        # Tip
    ]
    for hx in [-0.32, 0.32]:
        # Brass S-hook & cord
        cyl(bm, (hx, 0, 1.8), (hx, 0, 1.72), 0.004, 0.004, 4, mi=1, caps=False)
        box(bm, (hx, 0, 1.72), (0.04, 0.04, 0.015), 0, mi=1)
        # Ham leg
        lathe(bm, ham_profile, seg=12, mi=2, cap_bottom=False, center=(hx, 0, 1.72))

    # 3. Hanging Fuet Sausages (4 traditional Catalan fuet sticks)
    fuet_x = [-0.52, -0.12, 0.12, 0.52]
    for fx in fuet_x:
        # String suspension
        cyl(bm, (fx, 0, 1.8), (fx, 0, 1.74), 0.002, 0.002, 4, mi=1, caps=False)
        # Curved fuet stick
        cyl(bm, (fx, 0, 1.74), (fx + 0.015, 0, 1.38), 0.016, 0.015, 6, mi=3, caps=True)

    return bm


def acoustic_baffle_bm(length=2.4, depth=0.04, height=0.18):
    """Linear acoustic ceiling baffle for market hall soffit.

    Materials:
      0: Timber (FSC chestnut baffle blade)
      1: Steel (concealed suspension threaded rods)
    """
    bm = bmesh.new()
    # Main acoustic blade
    box(bm, (0, 0, height / 2), (length, depth, height), 0, mi=0)
    # 2 vertical suspension rods
    rod_r = 0.004
    for rx in [-length * 0.38, length * 0.38]:
        cyl(bm, (rx, 0, height), (rx, 0, height + 0.35), rod_r, rod_r, 4, mi=1, caps=False)
    return bm


def service_cart_bm(w=0.9, d=0.55, h=0.95):
    """Mobile 2-tier logistics service cart for market stall restocking.

    Materials:
      0: Steel (tubular frame and handle)
      1: Timber (slatted chestnut storage shelves)
      2: Rubber (swivel caster wheels)
    """
    bm = bmesh.new()
    # 4 corner leg tubes
    dx, dy = w / 2 - 0.03, d / 2 - 0.03
    corners = [(-dx, -dy), (dx, -dy), (-dx, dy), (dx, dy)]
    leg_r = 0.012
    for cx, cy in corners:
        cyl(bm, (cx, cy, 0.10), (cx, cy, h - 0.05), leg_r, leg_r, 6, mi=0, caps=False)
        # Caster wheel
        cyl(bm, (cx, cy - 0.01, 0.05), (cx, cy + 0.01, 0.05), 0.04, 0.04, 8, mi=2, caps=True)
    # 2 Shelves (bottom and top)
    for sz in [0.18, 0.78]:
        box(bm, (0, 0, sz), (w - 0.02, d - 0.02, 0.025), 0, mi=1)
        # Perimeter steel lip
        box(bm, (0, -dy, sz + 0.02), (w, 0.015, 0.03), 0, mi=0)
        box(bm, (0, dy, sz + 0.02), (w, 0.015, 0.03), 0, mi=0)
        box(bm, (-dx, 0, sz + 0.02), (0.015, d, 0.03), 0, mi=0)
        box(bm, (dx, 0, sz + 0.02), (0.015, d, 0.03), 0, mi=0)
    # Push handle
    cyl(bm, (w / 2 - 0.03, -dy, h - 0.05), (w / 2 + 0.12, -dy, h), leg_r, leg_r, 6, mi=0, caps=False)
    cyl(bm, (w / 2 - 0.03, dy, h - 0.05), (w / 2 + 0.12, dy, h), leg_r, leg_r, 6, mi=0, caps=False)
    cyl(bm, (w / 2 + 0.12, -dy, h), (w / 2 + 0.12, dy, h), leg_r, leg_r, 6, mi=0, caps=True)

    apply_contact_ambient_occlusion(bm, ground_z=0.0, falloff=0.12, max_occlusion=0.45)
    return bm
