"""Rome (罗马) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  St. Peter's Basilica Dome & Facade (圣彼得大教堂穹顶) — monumental warm Roman travertine
                Maderno Renaissance facade with 6 colossal Corinthian columns, triangular pediment, attic
                apostle balustrade, tall cylindrical drum with 8 paired Corinthian buttress columns & glowing
                clerestory windows, tall double-shell ribbed lead-blue cupola (`Mat_PA_Glass` + 16 travertine
                meridian ribs), golden lantern drum, orb & papal cross spire (z ≈ 4.98), with warm architectural
                gold uplighting (`Mat_CBD_LED_Gold`)!
  - Back-Right: Colosseum (罗马斗兽场) — unmistakable warm travertine elliptical amphitheater (z ≈ 2.72,
                y_max <= 2.45) with 3 tiered arched arcades + attic wall, dramatic stepped ruin silhouette
                with Valadier buttress wedges, visible stepped arena cavea & hypogeum walls, and warm amber
                interior gallery glow (`Mat_Window_Lit_Warm`)!
  - Front-Ctr:  Trastevere Warm Ochre Italian Trattoria & Gelateria (`TRATTORIA` / `GELATO` / `ROMA` /
                `TRASTEVERE`) — sun-baked ochre-terracotta plaster walls, pitched terracotta barrel-tile roof,
                forest-green louvered shutters with geranium boxes, espresso-red & cream striped awning
                (`y >= -1.12`), checkered outdoor bistro tables with gelato & espresso, parked mini red Vespa
                scooter on sidewalk (`y >= -1.12`), complete 360° back courtyard detail & 4 vintage wrought-iron
                Roman lanterns (`Anim_Lantern_0..3`).
  - Elevated:   Rome Metro white-with-orange/blue stripe elevated train + oleander & geranium viaduct planters.
  - Street:     Red-and-white `M` Roma Metro totem, crisp white Rome Taxi (`Anim_Car_Taxi`), vintage mint-cream
                Italian Fiat-style delivery van (`Anim_Car_KeiVan`), sculptural Italian Umbrella Pines (罗马伞松),
                and travertine-and-bronze Roman bus shelter on RIGHT sidewalk `(3.44, 1.08)`.

Outputs:
  models/rome.blend, models/rome.glb, models/rome_preview.png
"""

from pathlib import Path
import math
import random
import sys

import bpy
import bmesh
import numpy as np

PROJECT_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from city_diorama_core import (
    hex_col,
    parse_args,
    clear_scene,
    make_empty,
    create_mesh_object,
    box_obj,
    sign_box,
    cyl_obj,
    sphere_obj,
    tube_curve,
    make_cjk_sign_image,
    make_metro_logo_image,
    make_mat,
    generate_common_textures,
    create_base_materials,
    build_standard_base_and_roads,
    build_elevated_metro,
    build_city_car,
    build_standard_street_hardware,
    build_standard_pedestrians,
    build_standard_clouds,
    setup_studio_and_export,
)


# ---------------------------------------------------------------------------
# Procedural Textures & Crisp Roman Signage
# ---------------------------------------------------------------------------
def generate_rome_textures():
    textures = generate_common_textures(seed=39, sidewalk_tint=(0.83, 0.79, 0.73))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): TRATTORIA
    textures["trattoria_sign"] = make_cjk_sign_image(
        "Tex_Rome_Trattoria",
        "TRATTORIA",
        bg_hex="#6e1a1a",
        fg_hex="#fff0c4",
        border_hex="#e6bc5c",
        width=512,
        height=144,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Sign (Mat_PA_Sign): GELATO
    textures["gelato_sign"] = make_cjk_sign_image(
        "Tex_Rome_Gelato",
        "GELATO",
        bg_hex="#1f5c3a",
        fg_hex="#fff5d2",
        border_hex="#f0c869",
        width=384,
        height=150,
        vertical=False,
        font_style="serif",
    )
    # 3. Side Street Plaque facing Road B (Mat_Neon_Pink): ROMA
    textures["roma_side_sign"] = make_cjk_sign_image(
        "Tex_Rome_Side",
        "ROMA",
        bg_hex="#8a1c24",
        fg_hex="#ffe89c",
        border_hex="#e0b248",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Purple): TRASTEVERE
    textures["rome_back_sign"] = make_cjk_sign_image(
        "Tex_Rome_Back",
        "TRASTEVERE",
        bg_hex="#f3ebd8",
        fg_hex="#3b261d",
        border_hex="#8c6d4f",
        width=512,
        height=144,
        vertical=False,
        font_style="serif",
    )
    # 5. Rome Metro Red-and-White 'M' Totem (Mat_Metro_Logo)
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_Rome_Metro_M",
        "M",
        bg_hex="#d41e28",
        fg_hex="#ffffff",
        border_hex="#ffffff",
    )
    return textures


def create_rome_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c47e4c", soil_dark_hex="#634d42", night_mode=night_mode)
    em_sign = 2.4 if night_mode else 0.16

    def replace_mat(key, name, *args, **kwargs):
        old = M.get(key)
        if old is not None:
            bpy.data.materials.remove(old, do_unlink=True)
        M[key] = make_mat(name, *args, **kwargs)

    # Lead-blue St. Peter's dome sheen (Mat_PA_Glass) & shelter/skylight glass (Mat_Bamboo_Glass)
    replace_mat(
        "pa_glass",
        "Mat_PA_Glass",
        hex_col("#546f87"),
        roughness=0.22,
        metallic=0.32,
        specular=0.72,
        coat=0.40,
    )
    replace_mat(
        "bamboo_glass",
        "Mat_Bamboo_Glass",
        hex_col("#5a8ea4"),
        roughness=0.14,
        metallic=0.18,
        specular=0.78,
        coat=0.50,
    )
    # Warm golden Roman lantern glow (Mat_Lantern_Red)
    replace_mat(
        "lantern_red",
        "Mat_Lantern_Red",
        hex_col("#ffbc48"),
        roughness=0.26,
        emission_color=hex_col("#ffa62b"),
        emission_strength=3.0 if night_mode else 0.42,
    )

    M.update({
        # Roman Travertine & Ancient Stone Palette
        "travertine_light": make_mat("Mat_Rome_Travertine_Light", hex_col("#efe4cc"), roughness=0.64, specular=0.22),
        "travertine_warm": make_mat("Mat_Rome_Travertine_Warm", hex_col("#dcc8a4"), roughness=0.68, specular=0.20),
        "travertine_deep": make_mat("Mat_Rome_Travertine_Deep", hex_col("#baa27e"), roughness=0.74, specular=0.16),
        "roman_brick": make_mat("Mat_Rome_Ancient_Brick", hex_col("#b56445"), roughness=0.76, specular=0.16),
        "arena_sand": make_mat("Mat_Rome_Arena_Sand", hex_col("#d9b98c"), roughness=0.84, specular=0.12),
        "papal_gold": make_mat("Mat_Rome_Papal_Gold", hex_col("#e8b842"), roughness=0.26, metallic=0.76, specular=0.75),
        "roman_bronze": make_mat("Mat_Rome_Bronze", hex_col("#5e4835"), roughness=0.38, metallic=0.58),

        # Trastevere Trattoria & Gelateria Palette
        "trast_ochre": make_mat("Mat_Rome_Trast_Ochre", hex_col("#e09848"), roughness=0.64, specular=0.18),
        "trast_sienna": make_mat("Mat_Rome_Trast_Sienna", hex_col("#c96b3b"), roughness=0.66, specular=0.18),
        "terracotta_roof": make_mat("Mat_Rome_Terracotta_Roof", hex_col("#b84b2e"), roughness=0.62, specular=0.20),
        "terracotta_light": make_mat("Mat_Rome_Terracotta_Light", hex_col("#cf613e"), roughness=0.60, specular=0.20),
        "shutter_green": make_mat("Mat_Rome_Shutter_Green", hex_col("#245739"), roughness=0.52, specular=0.22),
        "espresso_red": make_mat("Mat_Rome_Espresso_Red", hex_col("#8c1e22"), roughness=0.50, specular=0.24),
        "linen_cream": make_mat("Mat_Rome_Linen_Cream", hex_col("#faf3e0"), roughness=0.58, specular=0.18),
        "vespa_red": make_mat("Mat_Rome_Vespa_Red", hex_col("#d92329"), roughness=0.20, coat=0.65),
        "vespa_seat": make_mat("Mat_Rome_Vespa_Seat", hex_col("#6e3e22"), roughness=0.56),
        "gelato_pistachio": make_mat("Mat_Rome_Gelato_Pistachio", hex_col("#8fd478"), roughness=0.42),
        "gelato_berry": make_mat("Mat_Rome_Gelato_Berry", hex_col("#e8587a"), roughness=0.42),

        # Rome Transit & Vehicles
        "rome_metro_orange": make_mat("Mat_Rome_Metro_Orange", hex_col("#eb5a1e"), roughness=0.26, metallic=0.16, coat=0.44),
        "rome_metro_blue": make_mat("Mat_Rome_Metro_Blue", hex_col("#1d549e"), roughness=0.28, metallic=0.20, coat=0.42),
        "rome_metro_red": make_mat("Mat_Rome_Metro_Red", hex_col("#d41e28"), roughness=0.26, coat=0.44),
        "fiat_mint": make_mat("Mat_Rome_Fiat_Mint", hex_col("#9ad4bd"), roughness=0.24, coat=0.52),
        "fiat_cream": make_mat("Mat_Rome_Fiat_Cream", hex_col("#faf4e3"), roughness=0.26, coat=0.48),

        # Flora: Italian Umbrella Pines & Roman Geraniums/Oleanders
        "pine_bark": make_mat("Mat_Rome_Pine_Bark", hex_col("#7d4e34"), roughness=0.84, specular=0.14),
        "pine_deep": make_mat("Mat_Rome_Pine_Deep", hex_col("#245e36"), roughness=0.68),
        "pine_mid": make_mat("Mat_Rome_Pine_Mid", hex_col("#367d46"), roughness=0.66),
        "pine_sun": make_mat("Mat_Rome_Pine_Sun", hex_col("#509954"), roughness=0.64),
        "geranium_red": make_mat("Mat_Rome_Geranium_Red", hex_col("#e0343e"), roughness=0.46),
        "oleander_pink": make_mat("Mat_Rome_Oleander_Pink", hex_col("#eb6c94"), roughness=0.46),

        # Signage (exact WebGL emissive contract names!)
        "trattoria_sign": make_mat("Mat_Qilou_Sign", hex_col("#6e1a1a"), roughness=0.24, emission_strength=em_sign, image=textures["trattoria_sign"], image_emission=True),
        "gelato_sign": make_mat("Mat_PA_Sign", hex_col("#1f5c3a"), roughness=0.24, emission_strength=em_sign, image=textures["gelato_sign"], image_emission=True),
        "roma_side_sign": make_mat("Mat_Neon_Pink", hex_col("#8a1c24"), roughness=0.24, emission_strength=em_sign, image=textures["roma_side_sign"], image_emission=True),
        "rome_back_sign": make_mat("Mat_Neon_Purple", hex_col("#f3ebd8"), roughness=0.28, emission_strength=em_sign * 0.85, image=textures["rome_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#d41e28"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),
    })
    return M


# ---------------------------------------------------------------------------
# Custom Mesh Helpers: Ovoid Ribbed Dome & Elliptical Arched Colosseum
# ---------------------------------------------------------------------------
def build_dome_shell(name, center_z, radius_base, height, mat, parent, n_seg=32, n_rings=14, r_top=0.18):
    """Build Michelangelo's iconic pointed-ovoid Renaissance dome shell via bmesh revolution."""
    bm = bmesh.new()
    rings = []
    for ri in range(n_rings + 1):
        t = ri / float(n_rings)
        # Authentic raised pointed-ovoid profile (taller than a hemisphere)
        ang = t * (math.pi * 0.495)
        r = r_top + (radius_base - r_top) * (math.cos(ang) ** 0.88)
        z = center_z + height * (math.sin(ang) ** 1.06)
        ring_v = []
        for si in range(n_seg):
            theta = (si / float(n_seg)) * 2.0 * math.pi
            ring_v.append(bm.verts.new((math.cos(theta) * r, math.sin(theta) * r, z)))
        rings.append(ring_v)

    bm.verts.ensure_lookup_table()
    for ri in range(n_rings):
        for si in range(n_seg):
            sj = (si + 1) % n_seg
            bm.faces.new([rings[ri][si], rings[ri][sj], rings[ri + 1][sj], rings[ri + 1][si]])
    # Cap top and bottom cleanly
    bm.faces.new(rings[-1])
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=True)


def build_elliptical_ring(name, rx_out, ry_out, rx_in, ry_in, z0, z1, mat, parent, segs=36, idx_start=0, idx_end=None):
    """Build a crisp closed or partial elliptical stone cornice/ring slab."""
    if idx_end is None:
        idx_end = segs
    closed = (idx_start == 0 and idx_end == segs)
    bm = bmesh.new()
    count = segs if closed else (idx_end - idx_start + 1)

    ob, ot, ib, it = [], [], [], []
    for k in range(count):
        ang = ((idx_start + k) / float(segs)) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        ob.append(bm.verts.new((ca * rx_out, sa * ry_out, z0)))
        ot.append(bm.verts.new((ca * rx_out, sa * ry_out, z1)))
        ib.append(bm.verts.new((ca * rx_in,  sa * ry_in,  z0)))
        it.append(bm.verts.new((ca * rx_in,  sa * ry_in,  z1)))

    bm.verts.ensure_lookup_table()
    steps = segs if closed else (count - 1)
    for k in range(steps):
        kn = (k + 1) % count
        bm.faces.new([ob[k], ob[kn], ot[kn], ot[k]])
        bm.faces.new([ib[kn], ib[k], it[k], it[kn]])
        bm.faces.new([ot[k], ot[kn], it[kn], it[k]])
        bm.faces.new([ob[kn], ob[k], ib[k], ib[kn]])
    if not closed:
        bm.faces.new([ob[0], ot[0], it[0], ib[0]])
        bm.faces.new([ob[-1], ib[-1], it[-1], ot[-1]])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


# ---------------------------------------------------------------------------
# Landmark #1: St. Peter's Basilica Dome & Facade (圣彼得大教堂穹顶)
# ---------------------------------------------------------------------------
def build_st_peters_basilica(root, M):
    # Centered at (-2.38, 1.14, 0.0), footprint 1.72 x 1.56 -> y_max = 1.92 <= 2.45
    sg = make_empty("Landmark_St_Peters_Basilica", location=(-2.38, 1.14, 0.0), parent=root)

    # 1. Stepped Travertine Piazza Plinth (z = 0.0 .. 0.16)
    box_obj("StP_Steps_1", (0.0, -0.04, 0.040), (1.74, 1.58, 0.080), M["travertine_deep"], bevel=0.016, parent=sg)
    box_obj("StP_Steps_2", (0.0, -0.02, 0.115), (1.64, 1.48, 0.075), M["travertine_warm"], bevel=0.015, parent=sg)

    # 2. Monumental Maderno Renaissance Basilica Facade & Nave Block (z = 0.15 .. 1.48)
    W_b, D_b = 1.52, 1.32
    H_b = 1.16
    z_b0 = 0.15
    box_obj("StP_Nave_Core", (0.0, 0.04, z_b0 + H_b / 2.0), (W_b, D_b, H_b), M["travertine_light"], bevel=0.020, parent=sg)

    # Recessed front portico bays (-Y) with 3 glowing arched basilica portals + Benediction Loggia balcony
    box_obj("StP_Portico_Recess", (0.0, -D_b / 2.0 + 0.04, z_b0 + 0.42), (1.16, 0.12, 0.80), M["travertine_deep"], bevel=0.010, parent=sg)
    for pi, px in enumerate((-0.34, 0.0, 0.34)):
        ph = 0.48 if pi == 1 else 0.38
        pw = 0.22 if pi == 1 else 0.17
        box_obj(f"StP_PortalDoor_{pi}", (px, -D_b / 2.0 + 0.015, z_b0 + ph / 2.0), (pw, 0.04, ph), M["window_lit_warm"], bevel=0.006, parent=sg)
        cyl_obj(f"StP_PortalArch_{pi}", (px, -D_b / 2.0 + 0.015, z_b0 + ph), pw * 0.5, 0.04, M["window_lit_warm"], vertices=14, rotation=(math.radians(90), 0, 0), parent=sg)
        # Upper loggia glowing windows
        box_obj(f"StP_LoggiaWin_{pi}", (px, -D_b / 2.0 + 0.015, z_b0 + 0.78), (0.15, 0.04, 0.22), M["window_lit_soft"], bevel=0.005, parent=sg)

    # 6 Colossal Corinthian Columns across the front facade (-Y) with bases & gilded capitals!
    for ci, cx in enumerate((-0.66, -0.44, -0.17, 0.17, 0.44, 0.66)):
        cy = -D_b / 2.0 - 0.05
        box_obj(f"StP_ColBase_{ci}", (cx, cy, z_b0 + 0.06), (0.115, 0.115, 0.12), M["travertine_warm"], bevel=0.010, parent=sg)
        cyl_obj(f"StP_ColShaft_{ci}", (cx, cy, z_b0 + 0.56), 0.046, 0.90, M["travertine_light"], vertices=14, radius2=0.042, parent=sg)
        box_obj(f"StP_ColCap_{ci}", (cx, cy, z_b0 + 1.03), (0.112, 0.112, 0.075), M["papal_gold"], bevel=0.010, parent=sg)

    # Side (+X, -X) & Back (+Y) Classical Pilasters & Arched Windows for 360° polish!
    for sy in (-0.36, 0.0, 0.36):
        for sx_sign, tag in ((1.0, "R"), (-1.0, "L")):
            px = sx_sign * (W_b / 2.0 + 0.015)
            box_obj(f"StP_SidePil_{tag}_{sy:.2f}", (px, sy + 0.04, z_b0 + 0.56), (0.045, 0.095, 1.06), M["travertine_warm"], bevel=0.008, parent=sg)
        for sx_sign, tag in ((1.0, "R"), (-1.0, "L")):
            wx = sx_sign * (W_b / 2.0 + 0.012)
            box_obj(f"StP_SideWin_{tag}_{sy:.2f}", (wx, sy + 0.22 if sy < 0.3 else -0.18, z_b0 + 0.62), (0.030, 0.16, 0.34), M["window_lit_soft"], bevel=0.005, parent=sg)
    # Semicircular back apse (+Y) with 3 glowing sanctuary windows
    cyl_obj("StP_Back_Apse", (0.0, D_b / 2.0 + 0.02, z_b0 + 0.54), 0.44, 1.04, M["travertine_light"], vertices=18, parent=sg)
    cyl_obj("StP_Back_ApseCap", (0.0, D_b / 2.0 + 0.02, z_b0 + 1.10), 0.47, 0.08, M["travertine_warm"], vertices=18, parent=sg)
    for bx in (-0.24, 0.0, 0.24):
        box_obj(f"StP_ApseWin_{bx:.2f}", (bx, D_b / 2.0 + 0.43, z_b0 + 0.62), (0.11, 0.04, 0.32), M["window_lit_warm"], bevel=0.004, parent=sg)

    # Grand Entablature Cornice, Central Triangular Pediment, Attic & Apostle Statues!
    z_ent = z_b0 + H_b
    box_obj("StP_Main_Cornice", (0.0, 0.0, z_ent + 0.03), (W_b + 0.14, D_b + 0.18, 0.09), M["travertine_warm"], bevel=0.016, parent=sg)
    # Warm architectural gold uplight ledge along facade entablature!
    box_obj("StP_Facade_Uplight", (0.0, -D_b / 2.0 - 0.07, z_ent + 0.085), (1.36, 0.030, 0.025), M["cbd_led_gold"], bevel=0.005, parent=sg)
    box_obj("StP_Attic_Story", (0.0, -0.02, z_ent + 0.18), (W_b + 0.02, D_b + 0.02, 0.22), M["travertine_light"], bevel=0.014, parent=sg)
    box_obj("StP_Attic_Cap", (0.0, -0.02, z_ent + 0.31), (W_b + 0.08, D_b + 0.08, 0.055), M["travertine_warm"], bevel=0.010, parent=sg)

    # Iconic Central Triangular Renaissance Pediment on Front Facade (-Y)
    bm = bmesh.new()
    py0, py1 = -D_b / 2.0 - 0.11, -D_b / 2.0 + 0.05
    pz0, pzt = z_ent + 0.06, z_ent + 0.38
    pw_h = 0.56
    vf = [bm.verts.new((-pw_h, py0, pz0)), bm.verts.new((pw_h, py0, pz0)), bm.verts.new((0.0, py0, pzt))]
    vb = [bm.verts.new((-pw_h, py1, pz0)), bm.verts.new((pw_h, py1, pz0)), bm.verts.new((0.0, py1, pzt))]
    bm.verts.ensure_lookup_table()
    bm.faces.new(vf)
    bm.faces.new(list(reversed(vb)))
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new([vf[i], vb[i], vb[j], vf[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("StP_Front_Pediment", bm, M["travertine_warm"], parent=sg, smooth=False)

    # Miniature travertine Apostle Statues crowning the attic balustrade!
    for ai, ax in enumerate((-0.66, -0.44, -0.22, 0.0, 0.22, 0.44, 0.66)):
        sz = z_ent + 0.42 if ax != 0.0 else z_ent + 0.45
        cyl_obj(f"StP_Statue_{ai}", (ax, -D_b / 2.0 - 0.04, sz), 0.026, 0.14, M["travertine_light"], vertices=8, radius2=0.018, parent=sg)
        sphere_obj(f"StP_StatueHead_{ai}", (ax, -D_b / 2.0 - 0.04, sz + 0.08), 0.020, M["travertine_light"], subdivisions=2, parent=sg)

    # 3. Tall Cylindrical Renaissance Drum (Tamburo) with 8 Paired Corinthian Buttress Columns (z = 1.62 .. 2.74)
    z_drum0 = 1.62
    cyl_obj("StP_Drum_Podium", (0.0, 0.04, z_drum0 + 0.11), 0.72, 0.22, M["travertine_warm"], vertices=24, bevel=0.015, parent=sg)
    cyl_obj("StP_Drum_Core",   (0.0, 0.04, z_drum0 + 0.60), 0.60, 0.84, M["travertine_light"], vertices=28, parent=sg)

    # 8 Paired Corinthian Buttress Columns + 8 Alternating Arched Clerestory Windows around the Drum!
    n_bays = 8
    for bi in range(n_bays):
        ang = (bi / float(n_bays)) * 2.0 * math.pi
        # Buttress pier with paired Corinthian columns
        r_but = 0.65
        bx, by = math.cos(ang) * r_but, 0.04 + math.sin(ang) * r_but
        box_obj(f"StP_DrumPier_{bi}", (bx, by, z_drum0 + 0.58), (0.14, 0.14, 0.80), M["travertine_warm"], bevel=0.012, rotation=(0, 0, ang), parent=sg)
        for off in (-0.045, 0.045):
            tx, ty = -math.sin(ang) * off, math.cos(ang) * off
            cx = math.cos(ang) * (r_but + 0.055) + tx
            cy = 0.04 + math.sin(ang) * (r_but + 0.055) + ty
            cyl_obj(f"StP_DrumCol_{bi}_{off:+.3f}", (cx, cy, z_drum0 + 0.58), 0.028, 0.76, M["travertine_light"], vertices=10, parent=sg)
            cyl_obj(f"StP_DrumColCap_{bi}_{off:+.3f}", (cx, cy, z_drum0 + 0.96), 0.036, 0.05, M["papal_gold"], vertices=10, parent=sg)

        # Glowing clerestory window centered between piers
        ang_w = ang + (math.pi / float(n_bays))
        wx = math.cos(ang_w) * 0.605
        wy = 0.04 + math.sin(ang_w) * 0.605
        wmat = M["window_lit_warm"] if bi % 2 == 0 else M["window_lit_soft"]
        box_obj(f"StP_DrumWin_{bi}", (wx, wy, z_drum0 + 0.56), (0.045, 0.16, 0.38), wmat, bevel=0.006, rotation=(0, 0, ang_w), parent=sg)
        # Window pediment cap
        box_obj(f"StP_DrumWinCap_{bi}", (math.cos(ang_w) * 0.62, 0.04 + math.sin(ang_w) * 0.62, z_drum0 + 0.78), (0.075, 0.21, 0.048), M["travertine_warm"], bevel=0.008, rotation=(0, 0, ang_w), parent=sg)

    # Bold Projecting Drum Cornice Gallery + Attic Ribbon + Gold Night Uplight Ring!
    z_dome0 = z_drum0 + 1.08  # z = 2.70
    cyl_obj("StP_Drum_Cornice", (0.0, 0.04, z_dome0 - 0.04), 0.74, 0.095, M["travertine_warm"], vertices=28, bevel=0.015, parent=sg)
    cyl_obj("StP_Drum_Uplight", (0.0, 0.04, z_dome0 + 0.015), 0.69, 0.026, M["cbd_led_gold"], vertices=28, parent=sg)
    cyl_obj("StP_Drum_Attic",   (0.0, 0.04, z_dome0 + 0.08), 0.63, 0.14, M["travertine_light"], vertices=28, parent=sg)

    # 4. Iconic Tall Ribbed Lead-Blue Dome (Cupola) (z = 2.76 .. 4.10)
    dome_z0 = z_dome0 + 0.12  # 2.82
    dome_h = 1.28
    dome_r0 = 0.615
    dome_rt = 0.175
    dome_obj = build_dome_shell("StP_Main_Dome", dome_z0, dome_r0, dome_h, M["pa_glass"], sg, n_seg=32, n_rings=14, r_top=dome_rt)
    dome_obj.location = (0.0, 0.04, 0.0)

    # 16 Bold Sculpted Travertine Structural Ribs curving up the Dome!
    for ri in range(16):
        theta = (ri / 16.0) * 2.0 * math.pi
        pts = []
        for k in range(11):
            t = k / 10.0
            ang = t * (math.pi * 0.495)
            r = (dome_rt + (dome_r0 - dome_rt) * (math.cos(ang) ** 0.88)) + 0.018
            z = dome_z0 + dome_h * (math.sin(ang) ** 1.06)
            pts.append((math.cos(theta) * r, 0.04 + math.sin(theta) * r, z))
        tube_curve(f"StP_DomeRib_{ri}", pts, 0.020 if ri % 2 == 0 else 0.015, M["travertine_light"], parent=sg, bevel_res=3)

    # Delicate Dormer Oculi Windows encircling the lead-blue dome!
    for ring_t, r_sc in ((0.24, 0.036), (0.52, 0.028)):
        ang = ring_t * (math.pi * 0.495)
        rr = dome_rt + (dome_r0 - dome_rt) * (math.cos(ang) ** 0.88) + 0.010
        zz = dome_z0 + dome_h * (math.sin(ang) ** 1.06)
        for oi in range(8):
            th = (oi / 8.0) * 2.0 * math.pi + math.pi / 16.0
            sphere_obj(f"StP_Oculus_{ring_t:.2f}_{oi}", (math.cos(th) * rr, 0.04 + math.sin(th) * rr, zz), (r_sc, r_sc, r_sc * 1.15), M["travertine_warm"], subdivisions=2, parent=sg)

    # 5. Tall Classical Lantern Cupola, Golden Orb & Papal Cross Spire (z = 4.08 .. 4.98)!
    z_lan0 = dome_z0 + dome_h - 0.02  # 4.08
    cyl_obj("StP_Lantern_Base", (0.0, 0.04, z_lan0 + 0.04), 0.215, 0.08, M["travertine_warm"], vertices=20, bevel=0.010, parent=sg)
    cyl_obj("StP_Lantern_Glow", (0.0, 0.04, z_lan0 + 0.24), 0.145, 0.34, M["window_lit_warm"], vertices=16, parent=sg)
    for li in range(8):
        th = (li / 8.0) * 2.0 * math.pi
        lx, ly = math.cos(th) * 0.175, 0.04 + math.sin(th) * 0.175
        cyl_obj(f"StP_LanternCol_{li}", (lx, ly, z_lan0 + 0.24), 0.022, 0.34, M["travertine_light"], vertices=10, parent=sg)
    cyl_obj("StP_Lantern_Cornice", (0.0, 0.04, z_lan0 + 0.42), 0.215, 0.055, M["travertine_warm"], vertices=20, bevel=0.008, parent=sg)
    cyl_obj("StP_Lantern_Halo",    (0.0, 0.04, z_lan0 + 0.455), 0.185, 0.024, M["cbd_led_gold"], vertices=20, parent=sg)
    cyl_obj("StP_Lantern_Cap",     (0.0, 0.04, z_lan0 + 0.54), 0.18, 0.15, M["pa_glass"], vertices=18, radius2=0.045, parent=sg)
    # Gilded Orb (Palla) & Papal Cross Spire reaching z ≈ 4.98!
    sphere_obj("StP_Orb",          (0.0, 0.04, z_lan0 + 0.65), 0.054, M["papal_gold"], subdivisions=3, parent=sg)
    cyl_obj("StP_Cross_Vert",      (0.0, 0.04, z_lan0 + 0.80), 0.014, 0.22, M["cbd_led_gold"], vertices=10, parent=sg)
    box_obj("StP_Cross_Arm",       (0.0, 0.04, z_lan0 + 0.83), (0.14, 0.022, 0.024), M["cbd_led_gold"], bevel=0.004, parent=sg)

    return sg


# ---------------------------------------------------------------------------
# Landmark #2: Colosseum (罗马斗兽场 — Elliptical Stepped Travertine Amphitheater)
# ---------------------------------------------------------------------------
def build_colosseum(root, M):
    # Centered at (0.24, 1.50, 0.0), outer semi-axes (0.94, 0.78) -> y_max = 2.28 <= 2.45!
    cg = make_empty("Landmark_Colosseum", location=(0.24, 1.50, 0.0), parent=root)

    # 1. Stepped Elliptical Travertine Plinth & Arena Bowl Floor
    build_elliptical_ring("Col_Plinth_Outer", 0.94, 0.78, 0.02, 0.02, 0.00, 0.09, M["travertine_deep"], cg, segs=32)
    # Recessed terracotta-sand Arena Floor + miniature Roman Hypogeum maze walls!
    cyl_obj("Col_Arena_Sand", (0.0, 0.0, 0.095), 0.44, 0.04, M["arena_sand"], vertices=24, parent=cg)
    bpy.data.objects["Col_Arena_Sand"].scale = (1.18, 0.92, 1.0)
    # Hypogeum ancient brick walls inside the arena bowl
    for hi, (hx, hy, hw, hd) in enumerate((
        (0.0, 0.0, 0.62, 0.035), (0.0, 0.14, 0.48, 0.030), (0.0, -0.14, 0.48, 0.030),
        (-0.20, 0.0, 0.030, 0.34), (0.20, 0.0, 0.030, 0.34),
    )):
        box_obj(f"Col_Hypogeum_{hi}", (hx, hy, 0.14), (hw, hd, 0.08), M["roman_brick"], bevel=0.004, parent=cg)

    # Stepped inner marble/travertine Cavea seating rings rising inside the amphitheater!
    for si, (rxo, ryo, rxi, ryi, sz0, sz1) in enumerate((
        (0.68, 0.54, 0.50, 0.38, 0.09, 0.34),
        (0.73, 0.58, 0.58, 0.45, 0.34, 0.62),
        (0.77, 0.62, 0.64, 0.50, 0.62, 0.94),
    )):
        build_elliptical_ring(f"Col_Cavea_{si}", rxo, ryo, rxi, ryi, sz0, sz1, M["travertine_warm"] if si % 2 == 0 else M["roman_brick"], cg, segs=28)

    # 2. Inner Elliptical 3-Story Travertine Arcade Ring (Full 360° loop, z = 0.09 .. 1.86)
    #    Outer Tall 4-Story Attic Wall wraps the North/West/North-East arc (bays 2..16 out of 24),
    #    creating the unmistakable dramatic stepped ruin silhouette of the Colosseum with ZERO floating rings!
    n_bays = 24
    rx_m, ry_m = 0.85, 0.70
    tier_zs = [(0.09, 0.68), (0.68, 1.27), (1.27, 1.86)]

    # Continuous horizontal cornice rings for Tiers 1, 2, 3 (full 360° — supported by all 24 piers!)
    for ti, (z0, z1) in enumerate(tier_zs):
        build_elliptical_ring(f"Col_Cornice_T{ti}", rx_m + 0.048, ry_m + 0.048, rx_m - 0.125, ry_m - 0.125, z1 - 0.06, z1 + 0.02, M["travertine_light"], cg, segs=32)

    # Dramatic Attic 4th Story Wall on the iconic preserved high arc (bays 2..16)!
    # Faces hero camera (+X,-Y) with the soaring 4-story curved backdrop behind the 3-story front arcade!
    high_start, high_end = 2, 16
    build_elliptical_ring("Col_Attic_Wall", rx_m + 0.02, ry_m + 0.02, rx_m - 0.09, ry_m - 0.09, 1.86, 2.54, M["travertine_light"], cg, segs=n_bays, idx_start=high_start, idx_end=high_end)
    build_elliptical_ring("Col_Attic_MidBand", rx_m + 0.032, ry_m + 0.032, rx_m - 0.105, ry_m - 0.105, 2.18, 2.24, M["travertine_warm"], cg, segs=n_bays, idx_start=high_start, idx_end=high_end)
    build_elliptical_ring("Col_Attic_Crown", rx_m + 0.06, ry_m + 0.06, rx_m - 0.11, ry_m - 0.11, 2.52, 2.64, M["travertine_warm"], cg, segs=n_bays, idx_start=high_start, idx_end=high_end)
    # Warm golden architectural uplight strip tucked beneath the Colosseum's iconic attic crown!
    build_elliptical_ring("Col_Attic_GoldGlow", rx_m + 0.032, ry_m + 0.032, rx_m + 0.005, ry_m + 0.005, 2.48, 2.515, M["cbd_led_gold"], cg, segs=n_bays, idx_start=high_start, idx_end=high_end)

    # Authentic stepped ruin Valadier buttress transitions on both ends of the tall Attic wall!
    build_elliptical_ring("Col_RuinStep_A", rx_m + 0.02, ry_m + 0.02, rx_m - 0.09, ry_m - 0.09, 1.86, 2.24, M["roman_brick"], cg, segs=n_bays, idx_start=1, idx_end=2)
    build_elliptical_ring("Col_RuinStep_B", rx_m + 0.02, ry_m + 0.02, rx_m - 0.09, ry_m - 0.09, 1.86, 2.24, M["roman_brick"], cg, segs=n_bays, idx_start=16, idx_end=17)

    # Build the 24 radial travertine piers, engaged columns, arched lintels & warm glowing gallery backing!
    for bi in range(n_bays):
        ang = (bi / float(n_bays)) * 2.0 * math.pi
        ang_next = ((bi + 1) / float(n_bays)) * 2.0 * math.pi
        ang_mid = 0.5 * (ang + ang_next)

        # Pier position & outward tangent yaw
        px, py = math.cos(ang) * rx_m, math.sin(ang) * ry_m
        yaw = math.atan2(math.cos(ang) * ry_m, -math.sin(ang) * rx_m)

        # Full 3-story inner elliptical arcade all around (zero floating cornices!)
        for ti in range(3):
            z0, z1 = tier_zs[ti]
            zh = z1 - z0 - 0.06
            zc = z0 + zh / 2.0
            # Solid travertine pier with engaged classical half-column!
            box_obj(f"Col_Pier_{bi}_T{ti}", (px, py, zc), (0.072, 0.13, zh), M["travertine_light"], bevel=0.008, rotation=(0, 0, yaw + math.pi / 2.0), parent=cg)
            # Engaged column projecting slightly outward
            nx, ny = math.cos(ang) * (rx_m + 0.032), math.sin(ang) * (ry_m + 0.032)
            cyl_obj(f"Col_Col_{bi}_T{ti}", (nx, ny, zc), 0.024, zh * 0.94, M["travertine_warm"], vertices=8, parent=cg)

            # Arch lintel / spandrel + semicircular arch crown between this pier and the next pier
            mx, my = math.cos(ang_mid) * rx_m, math.sin(ang_mid) * ry_m
            yaw_m = math.atan2(math.cos(ang_mid) * ry_m, -math.sin(ang_mid) * rx_m)
            box_obj(f"Col_ArchTop_{bi}_T{ti}", (mx, my, z1 - 0.105), (0.175, 0.115, 0.10), M["travertine_warm"], bevel=0.008, rotation=(0, 0, yaw_m), parent=cg)
            # Recessed warm amber interior gallery glow inside every arcade arch!
            gx, gy = math.cos(ang_mid) * (rx_m - 0.075), math.sin(ang_mid) * (ry_m - 0.075)
            gmat = M["window_lit_warm"] if (bi + ti) % 2 == 0 else M["window_lit_soft"]
            box_obj(f"Col_Glow_{bi}_T{ti}", (gx, gy, zc - 0.02), (0.125, 0.025, zh * 0.68), gmat, bevel=0.004, rotation=(0, 0, yaw_m), parent=cg)

        # Attic Story Exterior & Interior Pilasters + Square Clerestory Windows on the tall preserved arc!
        if high_start <= bi < high_end:
            mx, my = math.cos(ang_mid) * (rx_m + 0.022), math.sin(ang_mid) * (ry_m + 0.022)
            imx, imy = math.cos(ang_mid) * (rx_m - 0.095), math.sin(ang_mid) * (ry_m - 0.095)
            yaw_m = math.atan2(math.cos(ang_mid) * ry_m, -math.sin(ang_mid) * rx_m)
            # Exterior & interior attic pilasters (gives rich classical detail inside the open bowl!)
            box_obj(f"Col_AtticPil_{bi}",   (px * 1.02, py * 1.02, 2.20), (0.055, 0.06, 0.62), M["travertine_warm"], bevel=0.006, rotation=(0, 0, yaw + math.pi / 2.0), parent=cg)
            box_obj(f"Col_AtticInPil_{bi}", (px * 0.89, py * 0.89, 2.20), (0.048, 0.055, 0.62), M["travertine_deep"], bevel=0.006, rotation=(0, 0, yaw + math.pi / 2.0), parent=cg)
            if bi % 2 == 0:
                box_obj(f"Col_AtticWin_{bi}",   (mx,  my,  2.34), (0.085, 0.028, 0.13), M["window_lit_warm"], bevel=0.004, rotation=(0, 0, yaw_m), parent=cg)
                box_obj(f"Col_AtticInWin_{bi}", (imx, imy, 2.34), (0.090, 0.026, 0.14), M["window_lit_warm"], bevel=0.004, rotation=(0, 0, yaw_m), parent=cg)
                box_obj(f"Col_AtticInArch_{bi}",(imx, imy, 2.02), (0.110, 0.026, 0.18), M["travertine_deep"], bevel=0.005, rotation=(0, 0, yaw_m), parent=cg)
            else:
                # Ancient bronze shield medallion / corbel bracket on alternating attic bays
                cyl_obj(f"Col_AtticShield_{bi}", (mx, my, 2.34), 0.042, 0.024, M["roman_bronze"], vertices=12, rotation=(math.radians(90), 0, yaw_m), parent=cg)
                box_obj(f"Col_AtticInNiche_{bi}",(imx, imy, 2.02), (0.100, 0.024, 0.18), M["window_lit_soft"], bevel=0.004, rotation=(0, 0, yaw_m), parent=cg)

    return cg


# ---------------------------------------------------------------------------
# Hero Street Building: Trastevere Warm Ochre Italian Trattoria & Gelateria
# ---------------------------------------------------------------------------
def build_trastevere_trattoria(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.06, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # All awnings, lanterns, tables & Vespa strictly at y >= -1.12 (curb at y = -1.18)!
    hg = make_empty("Hero_Trastevere_Trattoria", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.06, 1.08
    H_g, H_u = 0.78, 0.88

    # 1. Ground Floor: Warm Sienna-Travertine Rusticated Base + Arched Trattoria & Gelateria Front!
    box_obj("Trast_Ground_Core", (0.0, 0.04, H_g / 2.0), (W, D - 0.06, H_g), M["trast_sienna"], bevel=0.020, parent=hg)
    # Travertine rusticated stone corner quoins & plinth band
    box_obj("Trast_Plinth", (0.0, 0.02, 0.06), (W + 0.05, D - 0.02, 0.12), M["travertine_warm"], bevel=0.014, parent=hg)
    for cx in (-W / 2.0 + 0.04, W / 2.0 - 0.04):
        for cy in (-D / 2.0 + 0.06, D / 2.0 - 0.02):
            for qi in range(4):
                box_obj(f"Trast_Quoin_{cx:.2f}_{cy:.2f}_{qi}", (cx, cy, 0.18 + qi * 0.16), (0.14, 0.14, 0.10), M["travertine_light"], bevel=0.008, parent=hg)

    # 3 Arched Ground-Floor Front Bays: Left Gelateria Showcase, Center Trattoria Door, Right Wine/Pasta Window!
    for bi, (bx, bw, wmat) in enumerate((
        (-0.62, 0.46, M["podium_glass"]),
        ( 0.00, 0.34, M["shop_interior"]),
        ( 0.62, 0.46, M["shop_interior"]),
    )):
        fy = -D / 2.0 + 0.015
        box_obj(f"Trast_ArchFrame_{bi}", (bx, fy, 0.34), (bw + 0.09, 0.055, 0.56), M["travertine_light"], bevel=0.010, parent=hg)
        box_obj(f"Trast_ArchGlass_{bi}", (bx, fy - 0.015, 0.34), (bw, 0.032, 0.48), wmat, bevel=0.005, parent=hg)
        cyl_obj(f"Trast_ArchTop_{bi}",   (bx, fy - 0.012, 0.58), bw * 0.5, 0.036, wmat, vertices=16, rotation=(math.radians(90), 0, 0), parent=hg)
        cyl_obj(f"Trast_ArchRim_{bi}",   (bx, fy + 0.002, 0.58), bw * 0.5 + 0.042, 0.050, M["travertine_light"], vertices=16, rotation=(math.radians(90), 0, 0), parent=hg)
    # Colorful mini gelato display tubs visible inside left Gelateria window!
    for gi, (gx, gmat) in enumerate(((-0.74, M["gelato_pistachio"]), (-0.62, M["gelato_berry"]), (-0.50, M["linen_cream"]))):
        sphere_obj(f"Trast_GelatoTub_{gi}", (gx, -D / 2.0 - 0.008, 0.22), (0.048, 0.035, 0.038), gmat, subdivisions=2, parent=hg)

    # Espresso-Red & Cream Striped Italian Trattoria Awning (outer edge y_local = -0.74 -> y_world = -0.96 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["espresso_red"] if si % 2 == 0 else M["linen_cream"]
        box_obj(f"Trast_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.09), (0.27, 0.24, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # 2. Upper Floor: Sun-Baked Roman Ochre Plaster + Forest-Green Louvered Shutters + Geranium Flower Boxes!
    z_u = H_g + H_u / 2.0
    box_obj("Trast_Upper_Core", (0.0, 0.02, z_u), (W, D - 0.04, H_u), M["trast_ochre"], bevel=0.022, parent=hg)
    box_obj("Trast_Mid_Belt",   (0.0, 0.00, H_g + 0.025), (W + 0.09, D + 0.04, 0.068), M["travertine_light"], bevel=0.014, parent=hg)
    box_obj("Trast_Top_Eave",   (0.0, 0.00, H_g + H_u + 0.02), (W + 0.14, D + 0.12, 0.075), M["travertine_warm"], bevel=0.015, parent=hg)

    # 3 Classic Roman Upper Windows with Forest-Green Louvered Shutters & Terracotta Geranium Boxes!
    for wi, wx in enumerate((-0.64, 0.0, 0.64)):
        fy = -D / 2.0
        wmat = M["window_lit_warm"] if wi != 1 else M["window_lit_soft"]
        box_obj(f"Trast_WinFrame_{wi}", (wx, fy, z_u + 0.03), (0.34, 0.042, 0.48), M["travertine_light"], bevel=0.008, parent=hg)
        box_obj(f"Trast_WinGlass_{wi}", (wx, fy - 0.014, z_u + 0.03), (0.26, 0.024, 0.40), wmat, bevel=0.004, parent=hg)
        # Window cross-mullions
        box_obj(f"Trast_WinMulV_{wi}", (wx, fy - 0.024, z_u + 0.03), (0.018, 0.014, 0.40), M["linen_cream"], bevel=0.002, parent=hg)
        box_obj(f"Trast_WinMulH_{wi}", (wx, fy - 0.024, z_u + 0.05), (0.26, 0.014, 0.018), M["linen_cream"], bevel=0.002, parent=hg)
        # Paired Forest-Green Louvered Italian Shutters!
        for sx_off in (-0.215, 0.215):
            box_obj(f"Trast_Shutter_{wi}_{sx_off:+.2f}", (wx + sx_off, fy - 0.018, z_u + 0.03), (0.125, 0.028, 0.44), M["shutter_green"], bevel=0.006, parent=hg)
        # Terracotta windowsill flower box overflowing with red Roman geraniums!
        box_obj(f"Trast_FBox_{wi}", (wx, fy - 0.055, z_u - 0.21), (0.34, 0.085, 0.075), M["terracotta_light"], bevel=0.008, parent=hg)
        for fi, fx in enumerate((-0.10, 0.0, 0.10)):
            sphere_obj(f"Trast_Leaf_{wi}_{fi}", (wx + fx, fy - 0.06, z_u - 0.155), (0.055, 0.048, 0.042), M["pine_mid"], subdivisions=2, parent=hg)
            sphere_obj(f"Trast_Geran_{wi}_{fi}", (wx + fx, fy - 0.08, z_u - 0.135), (0.034, 0.032, 0.030), M["geranium_red"], subdivisions=2, parent=hg)

    # Right Side Elevation (+X, facing Road B): Shuttered upper window + ground arched trattoria window
    box_obj("Trast_SideWinF", (W / 2.0 + 0.005, 0.02, z_u + 0.03), (0.042, 0.34, 0.46), M["travertine_light"], bevel=0.008, parent=hg)
    box_obj("Trast_SideWinG", (W / 2.0 + 0.018, 0.02, z_u + 0.03), (0.024, 0.26, 0.38), M["window_lit_warm"], bevel=0.004, parent=hg)
    for sy_off in (-0.21, 0.21):
        box_obj(f"Trast_SideShut_{sy_off:+.2f}", (W / 2.0 + 0.018, 0.02 + sy_off, z_u + 0.03), (0.028, 0.12, 0.42), M["shutter_green"], bevel=0.006, parent=hg)
    box_obj("Trast_SideWinB", (W / 2.0 + 0.010, 0.04, 0.36), (0.036, 0.42, 0.44), M["podium_glass"], bevel=0.006, parent=hg)

    # 3. Pitched Terracotta Barrel-Tile Italian Roof!
    z_r0 = H_g + H_u + 0.055  # 1.715
    roof_h = 0.42
    rw, rd = W / 2.0 + 0.11, D / 2.0 + 0.11
    bm = bmesh.new()
    v_fl = bm.verts.new((-rw, -rd, z_r0))
    v_fr = bm.verts.new(( rw, -rd, z_r0))
    v_bl = bm.verts.new((-rw,  rd, z_r0))
    v_br = bm.verts.new(( rw,  rd, z_r0))
    v_rl = bm.verts.new((-rw + 0.24, 0.0, z_r0 + roof_h))
    v_rr = bm.verts.new(( rw - 0.24, 0.0, z_r0 + roof_h))
    bm.verts.ensure_lookup_table()
    bm.faces.new([v_fl, v_bl, v_br, v_fr])       # bottom
    bm.faces.new([v_fl, v_fr, v_rr, v_rl])       # front slope
    bm.faces.new([v_br, v_bl, v_rl, v_rr])       # back slope
    bm.faces.new([v_bl, v_fl, v_rl])             # left hip
    bm.faces.new([v_fr, v_br, v_rr])             # right hip
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("Trast_Terracotta_Roof", bm, M["terracotta_roof"], parent=hg, smooth=False)

    # Raised terracotta ridge beam & semicircular barrel-tile ribs lying 100% FLUSH along front & back slopes!
    cyl_obj("Trast_Roof_Ridge", (0.0, 0.0, z_r0 + roof_h + 0.016), 0.040, (rw - 0.24) * 2.02, M["terracotta_light"], vertices=12, rotation=(0, math.radians(90), 0), parent=hg)
    for ti in range(11):
        tx = -0.82 + ti * 0.164
        rmat = M["terracotta_light"] if ti % 2 == 0 else M["terracotta_roof"]
        # Exact slope-aligned terracotta barrel tile ribs via tube_curve (guaranteed flush with roof plane!)
        tube_curve(f"Trast_BarrelF_{ti}", [(tx, -0.02, z_r0 + roof_h + 0.012), (tx, -rd + 0.01, z_r0 + 0.012)], 0.024, rmat, parent=hg, bevel_res=3)
        tube_curve(f"Trast_BarrelB_{ti}", [(tx,  0.02, z_r0 + roof_h + 0.012), (tx,  rd - 0.01, z_r0 + 0.012)], 0.024, rmat, parent=hg, bevel_res=3)
    # Charming Roman terracotta chimney stack
    box_obj("Trast_Chimney", (-0.56, 0.18, z_r0 + roof_h + 0.06), (0.20, 0.18, 0.26), M["trast_ochre"], bevel=0.010, parent=hg)
    box_obj("Trast_ChimneyCap", (-0.56, 0.18, z_r0 + roof_h + 0.20), (0.25, 0.23, 0.04), M["terracotta_roof"], bevel=0.008, parent=hg)

    # 4. Outdoor Bistro Tables (Checkered Cloths + Gelato/Espresso) + Parked Mini Red Vespa Scooter!
    #    Strictly inside y_world >= -1.04 (curb at -1.18) and clear of Anim_Pedestrian_2 at (0.56, -1.06)!
    for idx, tx in enumerate((-0.72, -0.14)):
        ty = -D / 2.0 - 0.16  # y_local = -0.70 -> y_world = -0.92!
        cyl_obj(f"Trast_TableBase_{idx}", (tx, ty, 0.095), 0.018, 0.18, M["metal_dark"], vertices=10, parent=hg)
        cyl_obj(f"Trast_TableTop_{idx}",  (tx, ty, 0.195), 0.105, 0.026, M["linen_cream"], vertices=16, parent=hg)
        cyl_obj(f"Trast_TableCloth_{idx}",(tx, ty, 0.175), 0.108, 0.024, M["espresso_red"], vertices=16, parent=hg)
        # Gelato cup + espresso cup + Chianti bottle
        cyl_obj(f"Trast_Wine_{idx}",   (tx - 0.032, ty + 0.01, 0.245), 0.016, 0.075, M["shutter_green"], vertices=10, parent=hg)
        sphere_obj(f"Trast_Gelato_{idx}", (tx + 0.036, ty - 0.015, 0.232), 0.024, M["gelato_pistachio"] if idx == 0 else M["gelato_berry"], subdivisions=2, parent=hg)
        for dx in (-0.135, 0.135):
            cyl_obj(f"Trast_ChairSeat_{idx}_{dx:.2f}", (tx + dx, ty, 0.105), 0.038, 0.018, M["wood_dark"], vertices=12, parent=hg)
            cyl_obj(f"Trast_ChairLeg_{idx}_{dx:.2f}",  (tx + dx, ty, 0.052), 0.014, 0.10, M["metal_dark"], vertices=8, parent=hg)
            box_obj(f"Trast_ChairBack_{idx}_{dx:.2f}", (tx + dx + (0.032 if dx > 0 else -0.032), ty, 0.175), (0.014, 0.068, 0.12), M["metal_dark"], bevel=0.004, parent=hg)

    # Adorable Mini Red Italian Vespa Scooter parked prominently on the front sidewalk (x_world = +0.10, y_world = -0.90, 100% clear of Ped_2)!
    vg = make_empty("Trast_Mini_Vespa", location=(0.44, -D / 2.0 - 0.14, 0.0), parent=hg)
    vg.rotation_euler = (0.0, 0.0, math.radians(-28.0))
    # Rear & Front wheels
    cyl_obj("Vespa_WheelR", (-0.11, 0.0, 0.055), 0.055, 0.038, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=vg)
    cyl_obj("Vespa_WheelF", ( 0.12, 0.0, 0.055), 0.055, 0.038, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=vg)
    cyl_obj("Vespa_HubR",   (-0.11, 0.0, 0.055), 0.028, 0.044, M["metal_light"], vertices=10, rotation=(math.radians(90), 0, 0), parent=vg)
    cyl_obj("Vespa_HubF",   ( 0.12, 0.0, 0.055), 0.028, 0.044, M["metal_light"], vertices=10, rotation=(math.radians(90), 0, 0), parent=vg)
    # Iconic bulbous red Vespa rear cowling, floorboard, curved legshield & leather saddle!
    sphere_obj("Vespa_RearBody", (-0.09, 0.0, 0.125), (0.115, 0.072, 0.068), M["vespa_red"], subdivisions=3, parent=vg)
    box_obj("Vespa_Floor", (0.01, 0.0, 0.072), (0.16, 0.088, 0.026), M["vespa_red"], bevel=0.008, parent=vg)
    box_obj("Vespa_Legshield", (0.095, 0.0, 0.155), (0.045, 0.095, 0.165), M["vespa_red"], bevel=0.014, rotation=(0, math.radians(-14), 0), parent=vg)
    sphere_obj("Vespa_FenderF", (0.13, 0.0, 0.100), (0.060, 0.040, 0.034), M["vespa_red"], subdivisions=2, parent=vg)
    box_obj("Vespa_Seat", (-0.075, 0.0, 0.195), (0.14, 0.072, 0.042), M["vespa_seat"], bevel=0.015, parent=vg)
    cyl_obj("Vespa_Stem", (0.092, 0.0, 0.245), 0.018, 0.09, M["vespa_red"], vertices=10, parent=vg)
    cyl_obj("Vespa_Handlebar", (0.090, 0.0, 0.278), 0.012, 0.16, M["metal_light"], vertices=10, rotation=(math.radians(90), 0, 0), parent=vg)
    sphere_obj("Vespa_Headlight", (0.118, 0.0, 0.272), 0.024, M["car_headlight"], subdivisions=2, parent=vg)

    # 5. Crisp Legible Roman Signage (ALL via sign_box — sharp & non-mirrored!)
    sign_box("Sign_Rome_Main",   (0.0, -D / 2.0 - 0.055, H_g + 0.035), (1.28, 0.068, 0.28), M["trattoria_sign"], M["papal_gold"], face_axis="y", parent=hg)
    sign_box("Sign_Rome_Gelato", (-W / 2.0 - 0.23, -D / 2.0 - 0.02, H_g + 0.44), (0.42, 0.062, 0.20), M["gelato_sign"], M["papal_gold"], face_axis="y", parent=hg)
    box_obj("Sign_Gelato_Brk",   (-W / 2.0 - 0.08, -D / 2.0 - 0.02, H_g + 0.55), (0.24, 0.024, 0.024), M["roman_bronze"], bevel=0.004, parent=hg)
    sign_box("Sign_Rome_Side",   (W / 2.0 + 0.045, 0.04, H_g + 0.035), (0.068, 0.64, 0.26), M["roma_side_sign"], M["papal_gold"], face_axis="x", parent=hg)

    # 6. Complete 360° Back Elevation (Shuttered Roman Windows, Arched Courtyard Door, Planters & TRASTEVERE Plaque!)
    for bx in (-0.60, 0.0, 0.60):
        box_obj(f"Trast_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.008, z_u + 0.03), (0.28, 0.030, 0.40), M["window_lit_soft"], bevel=0.006, parent=hg)
        for sx_off in (-0.19, 0.19):
            box_obj(f"Trast_BackShut_{bx:.2f}_{sx_off:+.2f}", (bx + sx_off, D / 2.0 + 0.012, z_u + 0.03), (0.105, 0.026, 0.40), M["shutter_green"], bevel=0.005, parent=hg)
    box_obj("Trast_Back_Door", (0.0, D / 2.0 + 0.016, 0.34), (0.34, 0.040, 0.62), M["wood_dark"], bevel=0.008, parent=hg)
    box_obj("Trast_Back_DoorFrame", (0.0, D / 2.0 + 0.010, 0.35), (0.42, 0.030, 0.68), M["travertine_light"], bevel=0.006, parent=hg)
    sign_box("Sign_Rome_Back", (0.44, D / 2.0 + 0.055, 0.80), (0.68, 0.058, 0.21), M["rome_back_sign"], M["travertine_deep"], face_axis="y", parent=hg)
    box_obj("Trast_Back_AC", (-0.68, D / 2.0 + 0.09, 0.44), (0.24, 0.15, 0.18), M["ac_white"], bevel=0.012, parent=hg)
    # Terracotta courtyard pots flanking back door
    for px in (-0.34, 0.34):
        cyl_obj(f"Trast_BackPot_{px:.2f}", (px, D / 2.0 + 0.10, 0.08), 0.065, 0.14, M["terracotta_light"], vertices=12, radius2=0.082, parent=hg)
        sphere_obj(f"Trast_BackBush_{px:.2f}", (px, D / 2.0 + 0.10, 0.19), (0.085, 0.085, 0.080), M["pine_mid"], subdivisions=2, parent=hg)

    # 7. Four Vintage Wrought-Iron Roman Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.78, -0.26, 0.26, 0.78)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.07), parent=hg)
        cyl_obj(f"Lantern_Chain_{i}", (0.0, 0.0, -0.025), 0.008, 0.06, M["roman_bronze"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_Roof_{i}",  (0.0, 0.0, -0.058), 0.052, 0.028, M["roman_bronze"], vertices=6, radius2=0.014, parent=lg)
        cyl_obj(f"Lantern_Glass_{i}", (0.0, 0.0, -0.115), 0.044, 0.092, M["lantern_red"], vertices=6, radius2=0.036, parent=lg)
        cyl_obj(f"Lantern_Base_{i}",  (0.0, 0.0, -0.168), 0.028, 0.022, M["roman_bronze"], vertices=6, radius2=0.008, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Iconic Sculptural Italian Umbrella Pine (罗马伞松 / Pinus pinea)
# ---------------------------------------------------------------------------
def build_umbrella_pine(name, location, scale, M, parent, seed=1):
    """Build Rome's unmistakable tall curved-trunk flat-umbrella Italian Stone Pine!"""
    rng = random.Random(seed)
    tg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit",  (0.0, 0.0, 0.032), (0.50 * scale, 0.50 * scale, 0.064), M["travertine_warm"], bevel=0.012, parent=tg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.042), (0.38 * scale, 0.38 * scale, 0.056), M["soil_dark"], bevel=0.006, parent=tg)

    # Tall gracefully curving Roman pine trunk (characteristic high clear stem!)
    bend_x = rng.uniform(-0.07, 0.07) * scale
    bend_y = rng.uniform(-0.06, 0.06) * scale
    trunk_pts = [
        (0.0, 0.0, 0.05 * scale),
        (bend_x * 0.45, bend_y * 0.45, 0.48 * scale),
        (bend_x, bend_y, 0.94 * scale),
        (bend_x * 0.85, bend_y * 0.85, 1.24 * scale),
    ]
    tube_curve(f"{name}_Trunk", trunk_pts, 0.068 * scale, M["pine_bark"], parent=tg, bevel_res=4, radii=[1.15, 0.96, 0.80, 0.65])

    # Spreading sculptural upper branches fanning out beneath the flat umbrella crown
    top_x, top_y, top_z = bend_x * 0.85, bend_y * 0.85, 1.18 * scale
    for bi in range(5):
        ang = (bi / 5.0) * 2.0 * math.pi + rng.uniform(-0.15, 0.15)
        bx = top_x + math.cos(ang) * 0.30 * scale
        by = top_y + math.sin(ang) * 0.30 * scale
        pts = [(top_x, top_y, top_z), ((top_x + bx) * 0.5, (top_y + by) * 0.5, 1.32 * scale), (bx, by, 1.40 * scale)]
        tube_curve(f"{name}_Branch_{bi}", pts, 0.026 * scale, M["pine_bark"], parent=tg, bevel_res=3, radii=[1.0, 0.78, 0.52])

    # Iconic wide flat-bottomed, gently domed Roman Umbrella Canopy!
    canopy_mats = [M["pine_deep"], M["pine_mid"], M["pine_sun"]]
    puffs = [
        (0.00,  0.00, 1.54, 0.52, 0.48, 0.21),
        (0.32,  0.08, 1.47, 0.34, 0.30, 0.15),
        (-0.32, -0.06, 1.48, 0.34, 0.32, 0.15),
        (0.06,  0.30, 1.48, 0.32, 0.30, 0.15),
        (-0.08, -0.30, 1.47, 0.32, 0.28, 0.14),
        (0.24, -0.22, 1.45, 0.28, 0.26, 0.13),
        (-0.24,  0.22, 1.46, 0.28, 0.26, 0.13),
        (0.00,  0.02, 1.66, 0.38, 0.35, 0.14),
    ]
    for ci, (px, py, pz, rx, ry, rz) in enumerate(puffs):
        sphere_obj(
            f"{name}_Umbrella_{ci}",
            (top_x + px * scale, top_y + py * scale, pz * scale),
            (rx * scale, ry * scale, rz * scale),
            canopy_mats[ci % len(canopy_mats)],
            subdivisions=3,
            parent=tg,
        )
    return tg


# ---------------------------------------------------------------------------
# Rome Street Features: Right Travertine-Bronze Shelter, Metro 'M' Totem & Umbrella Pines
# ---------------------------------------------------------------------------
def build_rome_street_features(root, M):
    fg = make_empty("Rome_Street_Features", parent=root)

    # 1. Travertine-and-Bronze Roman Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B!
    #    (WebGL contract: shelter = "right")
    shg = make_empty("Rome_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["travertine_warm"], bevel=0.012, parent=shg)
    for px in (-0.56, 0.56):
        box_obj(f"Shelter_Plinth_{px:.2f}", (px, -0.18, 0.08), (0.09, 0.09, 0.10), M["travertine_light"], bevel=0.008, parent=shg)
        cyl_obj(f"Shelter_Post_{px:.2f}",   (px, -0.18, 0.47), 0.028, 0.78, M["roman_bronze"], vertices=12, parent=shg)
        box_obj(f"Shelter_Cap_{px:.2f}",    (px, -0.18, 0.85), (0.08, 0.08, 0.045), M["papal_gold"], bevel=0.008, parent=shg)
    # Bronze-framed travertine & tinted glass overhanging roof canopy (`Mat_Bamboo_Glass`)
    box_obj("Shelter_Canopy_Frame", (0.0, -0.01, 0.90), (1.44, 0.62, 0.056), M["roman_bronze"], bevel=0.016, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_Canopy_Glass", (0.0, -0.01, 0.925), (1.26, 0.42, 0.024), M["bamboo_glass"], bevel=0.006, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_TravTrim",     (0.0,  0.27, 0.89), (1.44, 0.055, 0.068), M["travertine_light"], bevel=0.010, parent=shg)
    # Illuminated ATAC Roma Transit Map Lightbox
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["roman_bronze"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Roman travertine stone bench on bronze legs
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.88, 0.18, 0.040), M["travertine_light"], bevel=0.010, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.045, 0.14, 0.15), M["roman_bronze"], bevel=0.006, parent=shg)

    # 2. Iconic Red-and-White 'M' Roma Metro Totem at (-2.14, -0.94, 0.0)
    mg = make_empty("Rome_Metro_Totem", location=(-2.14, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.088, 0.10, M["travertine_warm"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.56), 0.032, 1.02, M["roman_bronze"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.10), (0.36, 0.08, 0.36), M["metro_logo"], M["rome_metro_red"], face_axis="y", parent=mg)

    # 3. Street Vending / Espresso Kiosk tucked neatly at (3.56, -0.92) facing -Y (clear of right pedestrians!)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["linen_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["espresso_red"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["roman_bronze"], bevel=0.006, parent=vg)

    # 4. Iconic Sculptural Italian Umbrella Pines (罗马伞松) — clear of pedestrians, streetlamps & buildings!
    build_umbrella_pine("Tree_UmbrellaPine_Boulevard",  (-2.55, -3.36, 0.0), 1.02, M, fg, seed=391)
    build_umbrella_pine("Tree_UmbrellaPine_BackLeft",   (-3.36, -0.22, 0.0), 0.96, M, fg, seed=392)
    build_umbrella_pine("Tree_UmbrellaPine_RightFront", ( 3.44, -3.32, 0.0), 0.86, M, fg, seed=393)

    return fg


# ---------------------------------------------------------------------------
# Rome Vehicles: Crisp White Rome Taxi + Vintage Mint-Cream Italian Fiat Van
# ---------------------------------------------------------------------------
def build_rome_vehicles(root, M):
    # 1. Crisp White Rome Taxi with Roman crimson-gold crest stripe!
    taxi = build_city_car("Anim_Car_Taxi", (-1.95, -2.35, -0.04), 0.0, M["car_white"], M["car_white"], M, root, style="taxi")
    box_obj("Anim_Car_Taxi_CrestL", (0.02, -0.212, 0.185), (0.22, 0.012, 0.042), M["espresso_red"], bevel=0.003, parent=taxi)
    box_obj("Anim_Car_Taxi_CrestR", (0.02,  0.212, 0.185), (0.22, 0.012, 0.042), M["espresso_red"], bevel=0.003, parent=taxi)

    # 2. Vintage Mint-Cream Italian Fiat-Style Delivery Van with rooftop espresso/gelato crate!
    van = build_city_car("Anim_Car_KeiVan", (2.48, 1.25, -0.04), 90.0, M["fiat_mint"], M["fiat_cream"], M, root, style="van")
    box_obj("Anim_Car_KeiVan_Belt", (0.0, 0.0, 0.15), (0.752, 0.422, 0.048), M["fiat_cream"], bevel=0.008, parent=van)
    box_obj("Anim_Car_KeiVan_Rack", (-0.04, 0.0, 0.445), (0.38, 0.28, 0.020), M["roman_bronze"], bevel=0.005, parent=van)
    box_obj("Anim_Car_KeiVan_Crate", (-0.04, 0.0, 0.485), (0.24, 0.20, 0.070), M["trast_ochre"], bevel=0.008, parent=van)
    return taxi, van


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_rome_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_rome_textures()
    M = create_rome_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=39, bush_accent_mat=M["geranium_red"])
    build_st_peters_basilica(root, M)
    build_colosseum(root, M)
    build_trastevere_trattoria(root, M)
    vg, train_g = build_elevated_metro(
        root,
        M,
        stripe_mat=M["rome_metro_orange"],
        portal_accent_mat=M["rome_metro_blue"],
        flower_mats=[M["geranium_red"], M["oleander_pink"], M["linen_cream"]],
        seed=390,
    )
    # Add signature secondary Rome Metro blue lower pin-stripe & subtle night LED portal accents!
    for c_idx in range(3):
        car_g = bpy.data.objects.get(f"Train_Car_{c_idx}")
        if car_g is not None:
            box_obj(f"Train_BlueStripe_{c_idx}", (0.0, 0.0, 0.125), (1.57, 0.552, 0.036), M["rome_metro_blue"], bevel=0.006, parent=car_g)
    # Subtle contract LED accent nodes tucked cleanly on viaduct portal crests (day-neutral, gentle night accent)
    box_obj("Viaduct_LED_Cyan",    (-3.68, 3.06, 2.66), (0.045, 0.32, 0.018), M["cbd_led_cyan"], bevel=0.004, parent=vg)
    box_obj("Viaduct_LED_Magenta", ( 3.84, 3.06, 2.66), (0.045, 0.32, 0.018), M["cbd_led_magenta"], bevel=0.004, parent=vg)

    build_rome_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["roman_bronze"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    build_rome_vehicles(root, M)
    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 1.95, 5.65), loc2=(1.58, 2.50, 4.35))

    setup_studio_and_export(
        root,
        city_slug="rome",
        opts=opts,
        sky_top="#6aaee6",
        sky_mid="#cce2f5",
        sky_bot="#f5ecdf",
        ortho_scale=13.2,
        target_z=1.70,
    )


if __name__ == "__main__":
    build_rome_diorama()
