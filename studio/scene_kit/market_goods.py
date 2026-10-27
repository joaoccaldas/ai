"""studio/scene_kit/market_goods.py: Authentic Catalan Market Artisan Inserts.

Replaces generic cloned grocery boxes with culturally authentic vendors:
1. 'bread_display_crate': Slatted chestnut crate with scored Catalan round loaves (pa de pagès).
2. 'charcuterie_rack': Suspended curing bar with brass S-hooks, cured Iberian hams and sausages (fuet).
3. 'olive_oil_degustation': Terracotta oil amphorae and glazed tasting bowls.
Units: metres, Z-up. Real-world proportions and lightweight mesh budgets.
"""
import math
import random
from .geometry import MeshBuilder


def bread_display_crate(name, collection, materials, anchor=(0, 0, 0), seed=101):
    """Chestnut timber crate with 4 scored sourdough loaves (Pa de Pagès).

    Materials:
      0: FSC Chestnut Timber Crate
      1: Linen Baker's Cloth
      2: Golden-Brown Baked Crust (Crumb & Scoring)
    """
    m = MeshBuilder()
    ax, ay, az = anchor
    w, d, h = 0.65, 0.45, 0.24

    # 1. Slatted Timber Crate
    t = 0.014
    # Bottom planks
    m.box((ax, ay, az + t / 2), (w, d, t), material=0)
    # Side slats (2 tiers)
    for z_off in [az + 0.06, az + 0.16]:
        m.box((ax - w / 2 + t / 2, ay, z_off), (t, d, 0.07), material=0)
        m.box((ax + w / 2 - t / 2, ay, z_off), (t, d, 0.07), material=0)
        m.box((ax, ay - d / 2 + t / 2, z_off), (w, t, 0.07), material=0)
        m.box((ax, ay + d / 2 - t / 2, z_off), (w, t, 0.07), material=0)

    # 2. Linen Baker's Flour Cloth
    m.box((ax, ay, az + 0.08), (w - 0.04, d - 0.04, 0.02), material=1)

    # 3. Four Artisan Sourdough Loaves (Pa de Pagès)
    offsets = [(-w * 0.24, -d * 0.22), (w * 0.24, -d * 0.22),
               (-w * 0.24, d * 0.22), (w * 0.24, d * 0.22)]
    for bx, by in offsets:
        # Ellipsoid dome
        m.ellipsoid((ax + bx, ay + by, az + 0.12), (0.11, 0.09, 0.065), material=2, rings=6, sides=8)

    obj = m.object(name, collection, materials, smooth=True)
    obj['asset_role'] = 'artisan_produce'
    obj['typology'] = 'Catalan Bread Display (Pa de Pagès)'
    return obj


def charcuterie_rack(name, collection, materials, anchor=(0, 0, 0), length=1.2, hams=3):
    """Suspended brass curing rail with hanging hams (pernils) and fuet loops.

    Materials:
      0: Burnished Brass Suspension Rail & S-Hooks
      1: Cured Iberian Ham (Dark Mahogany & Gold Fat)
      2: Cured Sausage Strings (White Mold Casing)
    """
    m = MeshBuilder()
    ax, ay, az = anchor

    # 1. Main Suspension Rail
    m.tube([(ax - length / 2, ay, az), (ax + length / 2, ay, az)], [0.014, 0.014], material=0, sides=8)
    # Suspension drops to ceiling
    m.tube([(ax - length / 3, ay, az), (ax - length / 3, ay, az + 0.85)], [0.006, 0.006], material=0, sides=4)
    m.tube([(ax + length / 3, ay, az), (ax + length / 3, ay, az + 0.85)], [0.006, 0.006], material=0, sides=4)

    # 2. Hanging Cured Iberian Hams (Pernils)
    pitch = length / (hams + 1)
    for i in range(hams):
        hx = ax - length / 2 + (i + 1) * pitch
        # Brass S-Hook
        m.tube([(hx, ay, az), (hx, ay, az - 0.08)], [0.004, 0.004], material=0, sides=4)
        # Ham shank bone
        m.tube([(hx, ay, az - 0.08), (hx, ay, az - 0.24)], [0.016, 0.024], material=1, sides=6)
        # Ham muscular bulb
        m.ellipsoid((hx, ay, az - 0.42), (0.075, 0.11, 0.20), material=1, rings=7, sides=8)

    # 3. Loops of Fuet / Llonganissa
    for fx in [ax - length * 0.38, ax + length * 0.38]:
        m.tube([(fx, ay, az), (fx, ay, az - 0.06)], [0.003, 0.003], material=0, sides=4)
        # Hanging teardrop loop of sausage
        loop_pts = [
            (fx, ay, az - 0.06),
            (fx - 0.04, ay, az - 0.22),
            (fx, ay, az - 0.36),
            (fx + 0.04, ay, az - 0.22),
            (fx, ay, az - 0.06)
        ]
        m.tube(loop_pts, [0.012] * len(loop_pts), material=2, sides=6)

    obj = m.object(name, collection, materials, smooth=True)
    obj['asset_role'] = 'artisan_produce'
    obj['typology'] = 'Catalan Charcuterie (Xarcuteria)'
    return obj
