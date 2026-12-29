"""Guiyang (贵阳) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Huaguoyuan Twin Towers (贵阳花果园双子塔) — soaring twin crystalline silver-blue
                faceted diamond-crown skyscrapers (z = 0..5.45) rising above a dramatic karst-green
                terraced rock podium with glowing cyan/gold night LED spines (Mat_CBD_LED_Cyan,
                Mat_CBD_LED_Gold, Mat_CBD_LED_Magenta)
  - Back-Right: Jiaxiu Pavilion (甲秀楼) — iconic Ming-dynasty 3-story upturned green-and-gold-eaved
                timber tower on a white stone river pier over emerald Nanming River water with a
                miniature stone arched Fuyu Bridge (z = 0..3.15, y_max <= 2.45)
  - Front-Ctr:  Qingyun / Minsheng Road Guizhou Siwawa & Changwang Noodle House (贵阳丝娃娃肠旺面青瓦铺) —
                Guizhou dark-wood & grey-tile 2-story stilted street house with glowing warm noodle
                window, Miao silver-blue accent trim, outdoor stools & steaming bowls (y >= -1.12),
                crisp Chinese signs (肠旺面/丝娃娃/爽爽贵阳/青云市集/贵阳), 360° back facade & 4 red
                silk lanterns (Anim_Lantern_0..3)
  - Elevated:   Guiyang Metro emerald-green stripe 3-car train + golden osmanthus & azalea planters
  - Street:     Green '筑轨' metro totem, emerald-and-wood shelter on RIGHT (3.44, 1.08), lush evergreen
                osmanthus & camphor trees, vibrant mint-green & white Guiyang taxi (Anim_Car_Taxi) +
                bright purple-white karst shuttle (Anim_Car_KeiVan)

Outputs:
  models/guiyang.blend, models/guiyang.glb, models/guiyang_preview.png
"""

from pathlib import Path
import math
import random
import sys

import bpy
import bmesh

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
    build_tree_generic,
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
# Procedural Textures & Native CoreText Guiyang Signage
# ---------------------------------------------------------------------------
def generate_guiyang_textures():
    textures = generate_common_textures(seed=851, sidewalk_tint=(0.79, 0.81, 0.80))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 肠旺面
    textures["gy_main_sign"] = make_cjk_sign_image(
        "Tex_GY_Main_Sign",
        "肠旺面",
        bg_hex="#9c1c18",
        fg_hex="#ffe68a",
        border_hex="#f0b83a",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 丝娃娃
    textures["gy_vert_sign"] = make_cjk_sign_image(
        "Tex_GY_Vert_Sign",
        "丝娃娃",
        bg_hex="#18476e",
        fg_hex="#f5f8fc",
        border_hex="#7fd4ec",
        width=192,
        height=448,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Projecting Sign (Mat_Neon_Cyan): 爽爽贵阳
    textures["gy_cyan_sign"] = make_cjk_sign_image(
        "Tex_GY_Cyan_Sign",
        "爽爽贵阳",
        bg_hex="#0d4a3c",
        fg_hex="#76ffda",
        border_hex="#2de0a8",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 青云市集
    textures["gy_side_sign"] = make_cjk_sign_image(
        "Tex_GY_Side_Sign",
        "青云市集",
        bg_hex="#5c163e",
        fg_hex="#ffe89c",
        border_hex="#ff7cb8",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 贵阳
    textures["gy_back_sign"] = make_cjk_sign_image(
        "Tex_GY_Back_Sign",
        "贵阳",
        bg_hex="#2c245c",
        fg_hex="#f5e9ff",
        border_hex="#9c86ff",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Guiyang Metro Emerald Green '筑轨' Emblem (Mat_Metro_Logo)
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_GY_Metro",
        "筑轨",
        bg_hex="#14965e",
        fg_hex="#ffffff",
        border_hex="#e6faf0",
    )
    return textures


def create_guiyang_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#9e7a56", soil_dark_hex="#4e4b46", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.18

    # Crystalline silver-blue faceted curtain glass for Huaguoyuan Twin Towers
    for k in ("pa_glass", "bamboo_glass", "pa_steel"):
        if k in M and M[k] is not None:
            bpy.data.materials.remove(M[k], do_unlink=True)
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#2a6a9c"),
        roughness=0.11,
        metallic=0.32,
        specular=0.86,
        coat=0.64,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#549cc4"),
        roughness=0.12,
        metallic=0.30,
        specular=0.86,
        coat=0.62,
    )
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#eef4f8"),
        roughness=0.22,
        metallic=0.66,
        specular=0.74,
    )

    M.update({
        # Karst Green Base & Nanming River Water
        "gy_karst_rock": make_mat("Mat_GY_Karst_Rock", hex_col("#6c7470"), roughness=0.82, specular=0.16),
        "gy_karst_moss": make_mat("Mat_GY_Karst_Moss", hex_col("#2a854c"), roughness=0.68, specular=0.14),
        "gy_karst_lush": make_mat("Mat_GY_Karst_Lush", hex_col("#46a658"), roughness=0.64, specular=0.16),
        "gy_nanming_water": make_mat("Mat_GY_Nanming_Water", hex_col("#19947c"), roughness=0.10, metallic=0.10, specular=0.84, coat=0.68),

        # Jiaxiu Pavilion (Ming White Stone Pier + Upturned Emerald-Green Glazed Tile + Gold + Vermilion)
        "gy_white_stone": make_mat("Mat_GY_White_Stone", hex_col("#edeae2"), roughness=0.56, specular=0.22),
        "gy_stone_trim": make_mat("Mat_GY_Stone_Trim", hex_col("#c8c6be"), roughness=0.66, specular=0.18),
        "gy_jade_tile": make_mat("Mat_GY_Jade_Tile", hex_col("#167a4e"), roughness=0.28, metallic=0.18, specular=0.56, coat=0.40),
        "gy_vermilion": make_mat("Mat_GY_Vermilion", hex_col("#b52820"), roughness=0.44, specular=0.26),
        "gy_gold": make_mat("Mat_GY_Gold", hex_col("#f0be38"), roughness=0.26, metallic=0.74),

        # Guizhou Dark-Wood, Grey-Tile & Miao Silver-Blue Street House
        "gy_grey_tile": make_mat("Mat_GY_Grey_Tile", hex_col("#424a56"), roughness=0.56, specular=0.24),
        "gy_dark_wood": make_mat("Mat_GY_Dark_Wood", hex_col("#4c2e1e"), roughness=0.58),
        "gy_warm_plaster": make_mat("Mat_GY_Warm_Plaster", hex_col("#ece6d8"), roughness=0.66, specular=0.16),
        "gy_miao_blue": make_mat("Mat_GY_Miao_Blue", hex_col("#2e72a4"), roughness=0.44, specular=0.28),
        "gy_miao_silver": make_mat("Mat_GY_Miao_Silver", hex_col("#d4e2ec"), roughness=0.24, metallic=0.72, specular=0.70),
        "gy_chili_broth": make_mat("Mat_GY_Chili_Broth", hex_col("#d4381c"), roughness=0.26),
        "gy_bamboo_tray": make_mat("Mat_GY_Bamboo_Tray", hex_col("#d8ae62"), roughness=0.62),

        # Signage (matching WebGL emissive contract!)
        "gy_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#9c1c18"), roughness=0.24, emission_strength=em_sign, image=textures["gy_main_sign"], image_emission=True),
        "gy_vert_sign": make_mat("Mat_PA_Sign", hex_col("#18476e"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["gy_vert_sign"], image_emission=True),
        "gy_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#0d4a3c"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["gy_cyan_sign"], image_emission=True),
        "gy_side_sign": make_mat("Mat_Neon_Pink", hex_col("#5c163e"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["gy_side_sign"], image_emission=True),
        "gy_back_sign": make_mat("Mat_Neon_Purple", hex_col("#2c245c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["gy_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#14965e"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Guiyang Metro & Vehicles
        "gy_metro_emerald": make_mat("Mat_GY_Metro_Emerald", hex_col("#169c64"), roughness=0.24, metallic=0.18, coat=0.48),
        "gy_metro_dark": make_mat("Mat_GY_Metro_Dark", hex_col("#0d5c3e"), roughness=0.36, metallic=0.34),
        "gy_taxi_mint": make_mat("Mat_GY_Taxi_Mint", hex_col("#24c68c"), roughness=0.22, coat=0.58),
        "gy_shuttle_purple": make_mat("Mat_GY_Shuttle_Purple", hex_col("#7638b8"), roughness=0.24, coat=0.54),

        # Evergreen Osmanthus & Camphor Trees + Karst Flora
        "osmanthus_deep": make_mat("Mat_GY_Osmanthus_Deep", hex_col("#1e6b3a"), roughness=0.60),
        "osmanthus_bright": make_mat("Mat_GY_Osmanthus_Bright", hex_col("#349652"), roughness=0.58),
        "osmanthus_gold": make_mat("Mat_GY_Osmanthus_Gold", hex_col("#f5c438"), roughness=0.50),
        "azalea_pink": make_mat("Mat_GY_Azalea_Pink", hex_col("#eb4e88"), roughness=0.50),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Huaguoyuan Twin Towers (贵阳花果园双子塔)
# ---------------------------------------------------------------------------
def build_crystal_diamond_tower(name, loc_xy, z_base, z_top, half_w, M, parent, seed=1):
    """Build one Huaguoyuan Twin Tower: faceted silver-blue crystalline shaft + multi-plane diamond crown."""
    tg = make_empty(name, location=(loc_xy[0], loc_xy[1], 0.0), parent=parent)
    h_total = z_top - z_base
    z_crown_start = z_base + h_total * 0.78

    # 1. Faceted Chamfered Crystalline Shaft (bmesh octagonal diamond profile with gentle upward taper)
    bm = bmesh.new()
    shaft_sections = [
        (0.00, 1.00, 0.24),
        (0.28, 0.96, 0.26),
        (0.56, 0.90, 0.28),
        (0.78, 0.82, 0.30),
    ]
    rings = []
    for zf, sc, ch in shaft_sections:
        z = z_base + h_total * zf
        a = half_w * sc
        b = a * (1.0 - ch)
        pts = [
            (-b, -a), ( b, -a),
            ( a, -b), ( a,  b),
            ( b,  a), (-b,  a),
            (-a,  b), (-a, -b),
        ]
        rings.append([bm.verts.new((px, py, z)) for (px, py) in pts])
    bm.verts.ensure_lookup_table()
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(8):
            jn = (j + 1) % 8
            bm.faces.new([r0[j], r0[jn], r1[jn], r1[j]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_Shaft", bm, M["pa_glass"], parent=tg, smooth=False)

    # 2. Iconic Multi-Plane Faceted Crystal Diamond Crown (rotated 22.5° crystal facets rising to sharp apex!)
    bm_c = bmesh.new()
    a_c0 = half_w * 0.82
    b_c0 = a_c0 * 0.70
    r_base = [
        (-b_c0, -a_c0), ( b_c0, -a_c0),
        ( a_c0, -b_c0), ( a_c0,  b_c0),
        ( b_c0,  a_c0), (-b_c0,  a_c0),
        (-a_c0,  b_c0), (-a_c0, -b_c0),
    ]
    z_mid_c = z_crown_start + (z_top - z_crown_start) * 0.48
    r_mid_rad = half_w * 0.62
    r_mid = []
    for k in range(8):
        ang = math.radians(-67.5 + k * 45.0)
        r_mid.append((math.cos(ang) * r_mid_rad, math.sin(ang) * r_mid_rad))
    z_upper_c = z_crown_start + (z_top - z_crown_start) * 0.84
    r_up_rad = half_w * 0.24
    r_up = []
    for k in range(8):
        ang = math.radians(-90.0 + k * 45.0)
        r_up.append((math.cos(ang) * r_up_rad, math.sin(ang) * r_up_rad))

    v_b = [bm_c.verts.new((px, py, z_crown_start)) for (px, py) in r_base]
    v_m = [bm_c.verts.new((px, py, z_mid_c)) for (px, py) in r_mid]
    v_u = [bm_c.verts.new((px, py, z_upper_c)) for (px, py) in r_up]
    v_tip = bm_c.verts.new((0.0, 0.0, z_top))
    bm_c.verts.ensure_lookup_table()
    for k in range(8):
        kn = (k + 1) % 8
        # Triangular crystal facets between base -> mid -> upper -> tip!
        bm_c.faces.new([v_b[k], v_b[kn], v_m[k]])
        bm_c.faces.new([v_b[kn], v_m[kn], v_m[k]])
        bm_c.faces.new([v_m[k], v_m[kn], v_u[kn]])
        bm_c.faces.new([v_m[k], v_u[kn], v_u[k]])
        bm_c.faces.new([v_u[k], v_u[kn], v_tip])
    bm_c.faces.new(list(reversed(v_b)))
    bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
    create_mesh_object(f"{name}_DiamondCrown", bm_c, M["bamboo_glass"], parent=tg, smooth=False)

    # 3. Crisp Silver Metallic Curtain-Wall Belt Bands & Glowing Office Window Strips
    rng = random.Random(seed)
    n_belts = 9
    for bi in range(1, n_belts + 1):
        zf = (bi / (n_belts + 1)) * 0.76
        z = z_base + h_total * zf
        sc = 1.00 - 0.23 * zf
        a = half_w * sc * 1.022
        b = a * (1.0 - (0.24 + 0.07 * zf))
        ring_pts = [
            (-b, -a, z), ( b, -a, z), ( a, -b, z), ( a,  b, z),
            ( b,  a, z), (-b,  a, z), (-a,  b, z), (-a, -b, z), (-b, -a, z),
        ]
        tube_curve(f"{name}_Belt_{bi}", ring_pts, 0.014, M["pa_steel"], parent=tg, bevel_res=3)

        # Warm glowing office windows inset flush along all 4 main faces
        zw = z - 0.16
        aw = half_w * (1.00 - 0.23 * (zf - 0.02)) * 1.008
        for side_i, (wx, wy, sx, sy) in enumerate((
            (0.0, -aw, aw * 1.15, 0.022),
            (0.0,  aw, aw * 1.15, 0.022),
            ( aw, 0.0, 0.022, aw * 1.15),
            (-aw, 0.0, 0.022, aw * 1.15),
        )):
            if rng.random() < 0.72:
                wmat = M["window_lit_warm"] if (bi + side_i) % 3 != 0 else M["window_lit_soft"]
                box_obj(f"{name}_Win_{bi}_{side_i}", (wx, wy, zw), (sx, sy, 0.072), wmat, bevel=0.004, parent=tg)

    # 4. Glowing Vertical Cyan & Gold Night LED Spines up the Chamfered Corners & Crystal Crown Ribs!
    for ci, (sx_s, sy_s, led_mat) in enumerate((
        (-1, -1, M["cbd_led_cyan"]),
        ( 1, -1, M["cbd_led_gold"]),
        ( 1,  1, M["cbd_led_cyan"]),
        (-1,  1, M["cbd_led_gold"]),
    )):
        spine_pts = []
        for zf, sc, ch in shaft_sections:
            z = z_base + h_total * zf
            a = half_w * sc * 1.028
            b = a * (1.0 - ch)
            spine_pts.append((sx_s * (a + b) * 0.50, sy_s * (a + b) * 0.50, z))
        # Continue spine diagonally up the diamond crystal crown to the apex!
        ang_c = math.atan2(sy_s, sx_s)
        spine_pts.append((math.cos(ang_c) * r_mid_rad * 1.04, math.sin(ang_c) * r_mid_rad * 1.04, z_mid_c))
        spine_pts.append((math.cos(ang_c) * r_up_rad * 1.05,  math.sin(ang_c) * r_up_rad * 1.05,  z_upper_c))
        spine_pts.append((0.0, 0.0, z_top + 0.02))
        tube_curve(f"{name}_LEDSpine_{ci}", spine_pts, 0.017, led_mat, parent=tg, bevel_res=3)

    # Glowing Crown Collar Ring + Diamond Spire Finial
    collar_pts = [(px * 1.03, py * 1.03, z_crown_start) for (px, py) in r_base] + [(r_base[0][0] * 1.03, r_base[0][1] * 1.03, z_crown_start)]
    tube_curve(f"{name}_CrownCollar", collar_pts, 0.020, M["cbd_led_cyan"], parent=tg, bevel_res=3)
    mid_ring_pts = [(px * 1.03, py * 1.03, z_mid_c) for (px, py) in r_mid] + [(r_mid[0][0] * 1.03, r_mid[0][1] * 1.03, z_mid_c)]
    tube_curve(f"{name}_CrownMidRing", mid_ring_pts, 0.016, M["cbd_led_gold"], parent=tg, bevel_res=3)
    cyl_obj(f"{name}_FinialPin", (0.0, 0.0, z_top + 0.14), 0.018, 0.28, M["pa_steel"], vertices=10, radius2=0.005, parent=tg)
    sphere_obj(f"{name}_Beacon", (0.0, 0.0, z_top + 0.28), 0.032, M["bamboo_crown"], subdivisions=2, parent=tg)

    return tg


def build_huaguoyuan_twin_towers(root, M):
    hg = make_empty("Landmark_Huaguoyuan_Twins", location=(-2.38, 1.18, 0.0), parent=root)

    # 1. Dramatic Karst-Green Terraced Limestone Base & Illuminated Podium Gallery
    box_obj("HGY_Karst_Plinth", (0.0, 0.0, 0.10), (2.14, 1.62, 0.20), M["gy_karst_rock"], bevel=0.040, parent=hg)
    box_obj("HGY_Karst_Lawn",   (0.0, 0.0, 0.22), (2.02, 1.50, 0.08), M["gy_karst_moss"], bevel=0.024, parent=hg)
    # Sculpted karst limestone outcrops & lush moss terraces hugging the twin-tower plaza (bold on visible left flank!)
    karst_mounds = [
        (-0.98, -0.58, 0.30, 0.32, 0.24, 0.26, M["gy_karst_rock"]),
        (-0.90, -0.46, 0.46, 0.26, 0.20, 0.18, M["gy_karst_lush"]),
        (-1.02,  0.02, 0.32, 0.26, 0.30, 0.24, M["gy_karst_rock"]),
        (-0.96,  0.08, 0.48, 0.22, 0.24, 0.16, M["gy_karst_moss"]),
        ( 0.88, -0.54, 0.28, 0.24, 0.20, 0.20, M["gy_karst_rock"]),
        ( 0.80, -0.46, 0.38, 0.19, 0.16, 0.13, M["gy_karst_moss"]),
        (-0.88,  0.56, 0.32, 0.28, 0.24, 0.26, M["gy_karst_rock"]),
        (-0.80,  0.52, 0.46, 0.22, 0.20, 0.16, M["gy_karst_lush"]),
        ( 0.86,  0.54, 0.28, 0.25, 0.20, 0.22, M["gy_karst_rock"]),
        ( 0.00, -0.62, 0.26, 0.34, 0.16, 0.14, M["gy_karst_lush"]),
    ]
    for ki, (kx, ky, kz, sx, sy, sz, kmat) in enumerate(karst_mounds):
        sphere_obj(f"HGY_KarstMound_{ki}", (kx, ky, kz), (sx, sy, sz), kmat, subdivisions=2, parent=hg)

    # Glass-walled shopping & transit sky-podium linking both twin towers
    box_obj("HGY_Podium_Glass", (0.0, 0.0, 0.44), (1.76, 1.10, 0.38), M["podium_glass"], bevel=0.022, parent=hg)
    box_obj("HGY_Podium_Roof",  (0.0, 0.0, 0.65), (1.84, 1.18, 0.065), M["pa_steel"], bevel=0.016, parent=hg)
    # Magenta + Cyan horizontal podium light-show accent bands (ensures Mat_CBD_LED_Magenta exported!)
    box_obj("HGY_Podium_LED_Mag", (0.0, 0.0, 0.69), (1.86, 1.20, 0.024), M["cbd_led_magenta"], bevel=0.004, parent=hg)
    box_obj("HGY_Podium_LED_Cyn", (0.0, 0.0, 0.27), (1.82, 1.16, 0.022), M["cbd_led_cyan"], bevel=0.004, parent=hg)

    # 2. Soaring Twin Crystalline Diamond-Crown Skyscrapers (z_top = 5.18 + 0.28 finial = 5.46!)
    # Offset diagonally slightly so both twin silhouettes read unmistakably in the hero isometric angle
    build_crystal_diamond_tower("HGY_WestTower", (-0.48,  0.10), 0.62, 5.18, 0.38, M, hg, seed=8511)
    build_crystal_diamond_tower("HGY_EastTower", ( 0.48, -0.10), 0.62, 5.16, 0.38, M, hg, seed=8512)

    return hg


# ---------------------------------------------------------------------------
# Landmark #2: Jiaxiu Pavilion (甲秀楼 — Ming 3-Story Upturned Green-Eave Tower over Nanming River)
# ---------------------------------------------------------------------------
def build_upturned_green_roof(name, z_base, w_eave, d_eave, h_roof, M, parent, is_top=False):
    """Build sweeping Ming-dynasty upturned emerald-green glazed tiled eaves with golden ridge trims."""
    rg = make_empty(name, parent=parent)
    bm = bmesh.new()

    hw, hd = w_eave / 2.0, d_eave / 2.0
    tw = hw * (0.14 if is_top else 0.56)
    td = hd * (0.14 if is_top else 0.56)
    lift = 0.088 if is_top else 0.072

    # 8-point lower perimeter with dramatic lifted flying corners (飞檐起翘)
    bot_pts = [
        (-hw * 1.07, -hd * 1.07, z_base + lift),
        ( 0.0,       -hd,        z_base),
        ( hw * 1.07, -hd * 1.07, z_base + lift),
        ( hw,         0.0,       z_base),
        ( hw * 1.07,  hd * 1.07, z_base + lift),
        ( 0.0,        hd,        z_base),
        (-hw * 1.07,  hd * 1.07, z_base + lift),
        (-hw,         0.0,       z_base),
    ]
    mid_pts = [
        (-hw * 0.72, -hd * 0.72, z_base + h_roof * 0.46),
        ( 0.0,       -hd * 0.70, z_base + h_roof * 0.40),
        ( hw * 0.72, -hd * 0.72, z_base + h_roof * 0.46),
        ( hw * 0.70,  0.0,       z_base + h_roof * 0.40),
        ( hw * 0.72,  hd * 0.72, z_base + h_roof * 0.46),
        ( 0.0,        hd * 0.70, z_base + h_roof * 0.40),
        (-hw * 0.72,  hd * 0.72, z_base + h_roof * 0.46),
        (-hw * 0.70,  0.0,       z_base + h_roof * 0.40),
    ]
    top_pts = [
        (-tw, -td, z_base + h_roof),
        ( 0.0, -td, z_base + h_roof),
        ( tw, -td, z_base + h_roof),
        ( tw,  0.0, z_base + h_roof),
        ( tw,  td, z_base + h_roof),
        ( 0.0, td, z_base + h_roof),
        (-tw,  td, z_base + h_roof),
        (-tw,  0.0, z_base + h_roof),
    ]

    vb = [bm.verts.new(p) for p in bot_pts]
    vm = [bm.verts.new(p) for p in mid_pts]
    vt = [bm.verts.new(p) for p in top_pts]
    bm.verts.ensure_lookup_table()
    for i in range(8):
        j = (i + 1) % 8
        bm.faces.new([vb[i], vb[j], vm[j], vm[i]])
        bm.faces.new([vm[i], vm[j], vt[j], vt[i]])
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_GreenTile", bm, M["gy_jade_tile"], parent=rg, smooth=False)

    # 4 Sweeping Golden Hip Ridges (金色戗脊) curving out to the upturned corners!
    for ci, idx in enumerate((0, 2, 4, 6)):
        p_top = top_pts[idx]
        p_mid = mid_pts[idx]
        p_bot = bot_pts[idx]
        pts = [
            (p_top[0], p_top[1], p_top[2] + 0.014),
            (p_mid[0], p_mid[1], p_mid[2] + 0.016),
            (p_bot[0] * 1.02, p_bot[1] * 1.02, p_bot[2] + 0.030),
        ]
        tube_curve(f"{name}_GoldRidge_{ci}", pts, 0.016, M["gy_gold"], parent=rg, bevel_res=3)

    # Golden under-eave LED accent cornice
    box_obj(f"{name}_GoldTrim", (0.0, 0.0, z_base - 0.016), (w_eave * 0.80, d_eave * 0.80, 0.026), M["cbd_led_gold"], bevel=0.004, parent=rg)

    if is_top:
        # Gilded main crest ridge + iconic golden gourd finial (鎏金宝顶)
        box_obj(f"{name}_MainRidge", (0.0, 0.0, z_base + h_roof + 0.025), (tw * 2.1, 0.048, 0.055), M["gy_gold"], bevel=0.010, parent=rg)
        cyl_obj(f"{name}_FinialBase", (0.0, 0.0, z_base + h_roof + 0.085), 0.068, 0.075, M["gy_gold"], vertices=14, radius2=0.042, parent=rg)
        sphere_obj(f"{name}_FinialOrb", (0.0, 0.0, z_base + h_roof + 0.165), 0.052, M["gy_gold"], subdivisions=2, parent=rg)
        cyl_obj(f"{name}_FinialTip", (0.0, 0.0, z_base + h_roof + 0.275), 0.022, 0.18, M["gy_gold"], vertices=10, radius2=0.004, parent=rg)

    return rg


def build_jiaxiu_pavilion(root, M):
    # Centered at (0.24, 1.54, 0.0); basin half-depth = 0.82 -> y_max = 1.54 + 0.82 = 2.36 <= 2.45!
    jg = make_empty("Landmark_Jiaxiu_Pavilion", location=(0.24, 1.54, 0.0), parent=root)

    # 1. Emerald Nanming River Basin framed by White Stone Embankments (y_local in [-0.82, +0.82])
    box_obj("JXL_River_Curb", (0.0, 0.0, 0.055), (1.76, 1.64, 0.11), M["gy_white_stone"], bevel=0.018, parent=jg)
    box_obj("JXL_Nanming_Water", (0.0, 0.0, 0.095), (1.60, 1.48, 0.055), M["gy_nanming_water"], bevel=0.008, parent=jg)
    # Miniature lush green river-edge reeds/moss along corners
    for ri, (rx, ry, r) in enumerate(((-0.68, 0.62, 0.11), (0.68, 0.60, 0.10), (0.68, -0.58, 0.11))):
        sphere_obj(f"JXL_BankFoliage_{ri}", (rx, ry, 0.15), (r * 1.1, r * 1.0, r * 0.72), M["gy_karst_lush"], subdivisions=2, parent=jg)

    # 2. Iconic Miniature White-Stone Arched Fuyu Bridge (浮玉桥) spanning visibly across front-right Nanming River!
    brg = make_empty("JXL_Fuyu_Bridge", location=(0.34, -0.56, 0.0), parent=jg)
    brg.rotation_euler = (0.0, 0.0, math.radians(-24.0))
    # Bridge piers in water
    for px in (-0.36, 0.0, 0.36):
        box_obj(f"JXL_BridgePier_{px:.2f}", (px, 0.0, 0.15), (0.09, 0.26, 0.18), M["gy_white_stone"], bevel=0.010, parent=brg)
    # Gently arched bridge deck & white stone parapets
    box_obj("JXL_BridgeDeckL", (-0.18, 0.0, 0.24), (0.40, 0.26, 0.055), M["gy_white_stone"], bevel=0.010, rotation=(0, math.radians(-10), 0), parent=brg)
    box_obj("JXL_BridgeDeckR", ( 0.18, 0.0, 0.24), (0.40, 0.26, 0.055), M["gy_white_stone"], bevel=0.010, rotation=(0, math.radians( 10), 0), parent=brg)
    for sy in (-0.115, 0.115):
        box_obj(f"JXL_BridgeRailL_{sy:.3f}", (-0.18, sy, 0.305), (0.38, 0.028, 0.075), M["gy_white_stone"], bevel=0.006, rotation=(0, math.radians(-10), 0), parent=brg)
        box_obj(f"JXL_BridgeRailR_{sy:.3f}", ( 0.18, sy, 0.305), (0.38, 0.028, 0.075), M["gy_white_stone"], bevel=0.006, rotation=(0, math.radians( 10), 0), parent=brg)
    # Arched openings underneath bridge
    for ax in (-0.18, 0.18):
        cyl_obj(f"JXL_BridgeArch_{ax:.2f}", (ax, 0.0, 0.155), 0.11, 0.28, M["gy_nanming_water"], vertices=14, rotation=(math.radians(90), 0, 0), parent=brg)

    # 3. White Stone River Pier (浮玉矶) rising solidly from the emerald water (z = 0.08..0.72)
    ox, oy = -0.02, 0.10
    box_obj("JXL_Pier_Rock",  (ox, oy, 0.22), (1.06, 0.94, 0.28), M["gy_karst_rock"], bevel=0.032, parent=jg)
    box_obj("JXL_Pier_Stone", (ox, oy, 0.50), (0.98, 0.86, 0.36), M["gy_white_stone"], bevel=0.022, parent=jg)
    box_obj("JXL_Pier_Deck",  (ox, oy, 0.70), (1.06, 0.94, 0.065), M["gy_white_stone"], bevel=0.014, parent=jg)
    # Carved white marble terrace balustrade around pier deck
    for sy in (-0.43, 0.43):
        box_obj(f"JXL_PierRailY_{sy:.2f}", (ox, oy + sy, 0.79), (1.02, 0.038, 0.11), M["gy_white_stone"], bevel=0.008, parent=jg)
    for sx in (-0.49, 0.49):
        box_obj(f"JXL_PierRailX_{sx:.2f}", (ox + sx, oy, 0.79), (0.038, 0.90, 0.11), M["gy_white_stone"], bevel=0.008, parent=jg)

    # 4. Ming-Dynasty 3-Story Upturned Green-and-Gold-Eaved Timber Tower (z = 0.72..3.15)
    tower_g = make_empty("JXL_Timber_Tower", location=(ox, oy, 0.0), parent=jg)
    tiers = [
        # (name, z_bot, w_body, d_body, h_body, w_eave, d_eave, h_roof, is_top)
        ("JXL_T1", 0.72, 0.74, 0.66, 0.52, 1.18, 1.08, 0.28, False),
        ("JXL_T2", 1.50, 0.58, 0.52, 0.44, 0.98, 0.90, 0.26, False),
        ("JXL_T3", 2.18, 0.42, 0.38, 0.36, 0.80, 0.74, 0.34, True),
    ]
    for tname, zb, wb, db, hb, we, de, hr, is_top in tiers:
        zc = zb + hb / 2.0
        # Glowing warm interior core & vermilion wall frames
        box_obj(f"{tname}_Core", (0.0, 0.0, zc), (wb, db, hb), M["gy_vermilion"], bevel=0.012, parent=tower_g)
        box_obj(f"{tname}_WinY", (0.0, 0.0, zc + 0.01), (wb * 0.72, db + 0.016, hb * 0.66), M["window_lit_warm"], bevel=0.006, parent=tower_g)
        box_obj(f"{tname}_WinX", (0.0, 0.0, zc + 0.01), (wb + 0.016, db * 0.72, hb * 0.66), M["window_lit_soft"], bevel=0.006, parent=tower_g)
        # Signature Ming vermilion timber columns around perimeter
        for cx in (-wb * 0.54, 0.0, wb * 0.54):
            for cy in (-db * 0.54, db * 0.54):
                cyl_obj(f"{tname}_Col_{cx:.2f}_{cy:.2f}", (cx, cy, zc), 0.024, hb, M["gy_vermilion"], vertices=10, parent=tower_g)
        # Wrap-around gallery white balustrade on upper tiers
        if not is_top or tname == "JXL_T3":
            rw, rd = wb * 0.62, db * 0.62
            for sy in (-rd, rd):
                box_obj(f"{tname}_BalY_{sy:.2f}", (0.0, sy, zb + 0.08), (rw * 2.02, 0.024, 0.09), M["gy_white_stone"], bevel=0.005, parent=tower_g)
            for sx in (-rw, rw):
                box_obj(f"{tname}_BalX_{sx:.2f}", (sx, 0.0, zb + 0.08), (0.024, rd * 2.02, 0.09), M["gy_white_stone"], bevel=0.005, parent=tower_g)
        # Upturned green-and-gold Ming flying eave roof
        build_upturned_green_roof(f"{tname}_Roof", zb + hb - 0.02, we, de, hr, M, tower_g, is_top=is_top)

    return jg


# ---------------------------------------------------------------------------
# Hero Street Building: Qingyun / Minsheng Road Siwawa & Changwang Noodle House
# ---------------------------------------------------------------------------
def build_guiyang_noodle_house(root, M):
    # Centered at (-0.36, -0.20, 0.0), W = 2.10, D = 1.08 -> front wall y = -0.74, back wall y = +0.34
    # Eaves, tables & lanterns stay strictly inside y >= -1.12 (road curb y = -1.18)!
    ng = make_empty("Hero_Guiyang_NoodleHouse", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.10, 1.08
    H_g, H_u = 0.78, 0.86

    # 1. Ground Floor: Guizhou Dark-Timber Stilted Shophouse with Glowing Changwang Noodle Window
    box_obj("GY_Ground_Core", (0.0, 0.12, H_g / 2.0), (W - 0.14, D - 0.24, H_g), M["gy_warm_plaster"], bevel=0.018, parent=ng)
    box_obj("GY_Stone_Base",  (0.0, 0.12, 0.09), (W - 0.10, D - 0.20, 0.18), M["gy_stone_trim"], bevel=0.012, parent=ng)
    # Warm glowing front noodle kitchen & Siwawa platter display windows
    box_obj("GY_Shop_WinL", (-0.54, -0.29, 0.42), (0.64, 0.042, 0.48), M["shop_interior"], bevel=0.008, parent=ng)
    box_obj("GY_Shop_WinR", ( 0.54, -0.29, 0.42), (0.64, 0.042, 0.48), M["podium_glass"], bevel=0.008, parent=ng)
    for wx in (-0.54, 0.54):
        box_obj(f"GY_WinLatH_{wx:.2f}", (wx, -0.314, 0.42), (0.64, 0.016, 0.022), M["gy_dark_wood"], bevel=0.003, parent=ng)
        for dx in (-0.16, 0.0, 0.16):
            box_obj(f"GY_WinLatV_{wx:.2f}_{dx:.2f}", (wx + dx, -0.314, 0.42), (0.020, 0.016, 0.48), M["gy_dark_wood"], bevel=0.003, parent=ng)
    box_obj("GY_Shop_Door",   (0.0, -0.30, 0.36), (0.30, 0.045, 0.62), M["gy_dark_wood"], bevel=0.008, parent=ng)
    box_obj("GY_Shop_DoorGl", (0.0, -0.318, 0.42), (0.22, 0.022, 0.40), M["shop_interior"], bevel=0.004, parent=ng)

    # 4 Carved Dark-Timber Stilted Pillars + Miao Silver-Blue Bracket Accents + Sloped Grey-Tile Front Eave
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        cyl_obj(f"GY_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0 + 0.02), 0.048, H_g - 0.04, M["gy_dark_wood"], vertices=12, parent=ng)
        cyl_obj(f"GY_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.055), 0.080, 0.11, M["gy_stone_trim"], vertices=12, parent=ng)
        box_obj(f"GY_MiaoBracket_{idx}", (px, -D / 2.0 + 0.08, H_g - 0.08), (0.14, 0.14, 0.055), M["gy_miao_blue"], bevel=0.008, parent=ng)
    box_obj("GY_LowerEave", (0.0, -D / 2.0 - 0.08, H_g - 0.03), (W + 0.12, 0.24, 0.052), M["gy_grey_tile"], bevel=0.010, rotation=(math.radians(22), 0, 0), parent=ng)
    # Miao silver-blue decorative trim band along fascia edge
    box_obj("GY_MiaoTrimF", (0.0, -D / 2.0 - 0.18, H_g - 0.072), (W + 0.10, 0.028, 0.034), M["gy_miao_silver"], bevel=0.005, parent=ng)

    # Cozy Outdoor Guizhou Noodle Tables with Red-Oil Changwang Bowls & Siwawa Platter Trays (y_world = -0.87 >= -1.12!)
    for idx, tx in enumerate((-0.64, 0.44)):
        ty = -D / 2.0 - 0.13
        box_obj(f"GY_TableTop_{idx}", (tx, ty, 0.195), (0.21, 0.18, 0.024), M["gy_dark_wood"], bevel=0.006, parent=ng)
        cyl_obj(f"GY_TableLeg_{idx}", (tx, ty, 0.098), 0.020, 0.18, M["gy_dark_wood"], vertices=10, parent=ng)
        # Red-oil Changwang noodle bowl + bamboo Siwawa vegetable platter
        cyl_obj(f"GY_NoodleBowl_{idx}", (tx - 0.042, ty, 0.222), 0.036, 0.032, M["gy_white_stone"], vertices=12, radius2=0.024, parent=ng)
        cyl_obj(f"GY_ChiliOil_{idx}",   (tx - 0.042, ty, 0.238), 0.030, 0.008, M["gy_chili_broth"], vertices=12, parent=ng)
        cyl_obj(f"GY_SiwawaTray_{idx}", (tx + 0.044, ty, 0.214), 0.042, 0.016, M["gy_bamboo_tray"], vertices=12, parent=ng)
        for dx, smat in ((-0.135, M["stool_red"]), (0.135, M["gy_miao_blue"])):
            cyl_obj(f"GY_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=ng)

    # 2. Upper Floor: Dark-Wood Stilted Gallery with Miao Silver-Blue Trim & Warm Lattice Windows
    z_u = H_g + H_u / 2.0
    box_obj("GY_Upper_Core", (0.0, 0.06, z_u), (W - 0.04, D - 0.10, H_u), M["gy_dark_wood"], bevel=0.018, parent=ng)
    box_obj("GY_Mid_Band",   (0.0, 0.02, H_g + 0.02), (W + 0.04, D + 0.02, 0.056), M["gy_miao_blue"], bevel=0.010, parent=ng)
    box_obj("GY_Silver_Line",(0.0, -D / 2.0 + 0.01, H_g + 0.02), (W + 0.05, 0.024, 0.022), M["gy_miao_silver"], bevel=0.004, parent=ng)

    # Cantilevered Guizhou wooden balcony rail with Miao blue & silver motifs
    box_obj("GY_Balc_Floor", (0.0, -D / 2.0 - 0.02, H_g + 0.055), (W - 0.08, 0.16, 0.038), M["gy_dark_wood"], bevel=0.008, parent=ng)
    box_obj("GY_Balc_Rail",  (0.0, -D / 2.0 - 0.08, H_g + 0.24),  (W - 0.08, 0.032, 0.034), M["gy_miao_blue"], bevel=0.006, parent=ng)
    for bi in range(11):
        bx = -0.90 + bi * 0.18
        box_obj(f"GY_BalcPost_{bi}", (bx, -D / 2.0 - 0.08, H_g + 0.15), (0.024, 0.024, 0.16), M["gy_miao_silver"] if bi % 2 == 0 else M["gy_dark_wood"], bevel=0.004, parent=ng)

    for bi, bx in enumerate((-0.64, 0.0, 0.64)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"GY_UpWinFrame_{bi}", (bx, -D / 2.0 + 0.06, z_u + 0.08), (0.42, 0.040, 0.46), M["gy_miao_blue"], bevel=0.008, parent=ng)
        box_obj(f"GY_UpWinGl_{bi}",    (bx, -D / 2.0 + 0.042, z_u + 0.08), (0.32, 0.022, 0.36), wmat, bevel=0.004, parent=ng)
        box_obj(f"GY_UpWinMull_{bi}",  (bx, -D / 2.0 + 0.032, z_u + 0.08), (0.020, 0.016, 0.36), M["gy_dark_wood"], bevel=0.003, parent=ng)

    # Right Side Elevation (facing Road B): Carved dark-wood & Miao-blue windows
    box_obj("GY_SideWin_U", (W / 2.0 - 0.01, 0.06, z_u + 0.06), (0.040, 0.42, 0.44), M["gy_miao_blue"], bevel=0.008, parent=ng)
    box_obj("GY_SideGl_U",  (W / 2.0 + 0.002, 0.06, z_u + 0.06), (0.022, 0.32, 0.34), M["window_lit_warm"], bevel=0.004, parent=ng)
    box_obj("GY_SideWin_G", (W / 2.0 - 0.05, 0.12, 0.40), (0.04, 0.42, 0.46), M["podium_glass"], bevel=0.008, parent=ng)

    # 3. Sweeping Guizhou Dark Grey-Tile Pitched Roof with Upturned Wooden Gables & Miao Silver Crest!
    z_r = H_g + H_u + 0.03
    box_obj("GY_Roof_Front", (0.0, -0.22, z_r + 0.16), (W + 0.24, 0.72, 0.070), M["gy_grey_tile"], bevel=0.014, rotation=(math.radians(24), 0, 0), parent=ng)
    box_obj("GY_Roof_Back",  (0.0,  0.28, z_r + 0.16), (W + 0.24, 0.72, 0.070), M["gy_grey_tile"], bevel=0.014, rotation=(math.radians(-24), 0, 0), parent=ng)
    box_obj("GY_Roof_Ridge", (0.0,  0.03, z_r + 0.32), (W + 0.28, 0.095, 0.085), M["gy_grey_tile"], bevel=0.012, parent=ng)
    box_obj("GY_Ridge_Silver", (0.0, 0.03, z_r + 0.375), (W + 0.20, 0.042, 0.032), M["gy_miao_silver"], bevel=0.006, parent=ng)
    # Upturned Guizhou gable end horn finials (牛角脊饰)
    for sx in (-W / 2.0 - 0.14, W / 2.0 + 0.14):
        box_obj(f"GY_RidgeHorn_{sx:.2f}", (sx, 0.03, z_r + 0.38), (0.06, 0.09, 0.14), M["gy_miao_silver"], bevel=0.010, rotation=(0, math.radians(-22 if sx < 0 else 22), 0), parent=ng)
        box_obj(f"GY_GableWall_{sx:.2f}", (sx * 0.86, 0.03, z_r + 0.14), (0.08, D - 0.14, 0.24), M["gy_dark_wood"], bevel=0.010, parent=ng)

    # 4. Crisp Native CoreText Chinese Signboards via sign_box!
    sign_box("Sign_GY_Main", (0.0, -D / 2.0 - 0.065, H_g + 0.07), (1.16, 0.07, 0.34), M["gy_main_sign"], M["gy_gold"], face_axis="y", parent=ng)
    sign_box("Sign_GY_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.48), (0.28, 0.08, 0.72), M["gy_vert_sign"], M["gy_miao_silver"], face_axis="y", parent=ng)
    for bz in (H_g + 0.26, H_g + 0.70):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=ng)
    sign_box("Sign_GY_Cyan", (W / 2.0 + 0.36, -0.44, H_g + 0.78), (0.60, 0.072, 0.25), M["gy_cyan_sign"], M["metal_dark"], face_axis="y", parent=ng)
    for bz in (H_g + 0.70, H_g + 0.86):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.44, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=ng)
    sign_box("Sign_GY_Side", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.64, 0.26), M["gy_side_sign"], M["gy_gold"], face_axis="x", parent=ng)

    # 5. Back Elevation 360° Craft (Windows, Timber Door, AC Units & 贵阳 Courtyard Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"GY_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.05), (0.28, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=ng)
        box_obj(f"GY_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.34, 0.06, 0.036), M["gy_miao_blue"], bevel=0.006, parent=ng)
    box_obj("GY_Back_Door",     (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["gy_dark_wood"], bevel=0.008, parent=ng)
    box_obj("GY_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["gy_stone_trim"], bevel=0.006, parent=ng)
    sign_box("Sign_GY_Back", (0.28, D / 2.0 + 0.06, 0.80), (0.56, 0.065, 0.25), M["gy_back_sign"], M["gy_miao_silver"], face_axis="y", parent=ng)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"GY_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=ng)
        cyl_obj(f"GY_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=ng)

    # 6. Four Swaying Red Silk Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.13, H_g - 0.07), parent=ng)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["gy_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["gy_gold"], vertices=10, parent=lg)

    return ng


# ---------------------------------------------------------------------------
# Guiyang Street Features: Emerald-and-Wood RIGHT Shelter (3.44, 1.08), '筑轨' Totem & Osmanthus Trees
# ---------------------------------------------------------------------------
def build_guiyang_street_features(root, M):
    fg = make_empty("Guiyang_Street_Features", parent=root)

    # 1. Emerald-and-Wood Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    shg = make_empty("GY_EmeraldWood_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["gy_dark_wood"], vertices=12, parent=shg)
    # Emerald-green pitched canopy with warm timber beam fascia
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.90), (1.42, 0.34, 0.052), M["gy_metro_emerald"], bevel=0.014, rotation=(math.radians(16), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.12, 0.90), (1.42, 0.34, 0.052), M["gy_metro_emerald"], bevel=0.014, rotation=(math.radians(-16), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.01, 0.97), (1.46, 0.075, 0.055), M["gy_dark_wood"], bevel=0.010, parent=shg)
    # Illuminated Transit Map Box
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["gy_metro_dark"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Warm timber bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["gy_dark_wood"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["gy_metro_dark"], bevel=0.005, parent=shg)

    # 2. Green Guiyang Metro Emblem Totem ('筑轨') at (-2.12, -0.94)
    mg = make_empty("GY_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["gy_metro_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["gy_metro_emerald"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["gy_metro_emerald"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked cleanly at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["gy_warm_plaster"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["gy_metro_emerald"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Evergreen Osmanthus & Camphor Trees — zero streetlamp/pedestrian collisions!
    tree_mats = [M["osmanthus_deep"], M["osmanthus_bright"], M["gy_karst_moss"]]
    build_tree_generic("Tree_GY_Osmanthus_Boulevard",  (-2.55, -3.35, 0.0), 0.98, M["tree_bark"], tree_mats, M, fg, bloom_mat=M["osmanthus_gold"], seed=8511, style="round")
    build_tree_generic("Tree_GY_Camphor_LeftPlaza",    (-3.36, -0.18, 0.0), 0.94, M["tree_bark"], tree_mats, M, fg, bloom_mat=M["osmanthus_gold"], seed=8512, style="round")
    build_tree_generic("Tree_GY_Osmanthus_RightFront", ( 3.44, -3.32, 0.0), 0.82, M["tree_bark"], tree_mats, M, fg, bloom_mat=M["osmanthus_gold"], seed=8513, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_guiyang_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_guiyang_textures()
    M = create_guiyang_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=851, bush_accent_mat=M["azalea_pink"])
    build_huaguoyuan_twin_towers(root, M)
    build_jiaxiu_pavilion(root, M)
    build_guiyang_noodle_house(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["gy_metro_emerald"],
        portal_accent_mat=M["gy_metro_emerald"],
        flower_mats=[M["osmanthus_gold"], M["azalea_pink"], M["gy_white_stone"]],
        seed=852,
    )
    build_guiyang_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["gy_metro_dark"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.12, 2.48, 0.0)

    # Signature Guiyang Vehicles:
    #   - Vibrant Mint-Green & White Guiyang Taxi (贵阳薄荷绿白出租车)
    #   - Bright Purple-White Karst Shuttle (贵阳紫白林城接驳巴士)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["gy_taxi_mint"],      M["car_white"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["gy_shuttle_purple"], M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.16, 2.05, 6.20), loc2=(1.60, 2.55, 4.55))

    setup_studio_and_export(
        root,
        city_slug="guiyang",
        opts=opts,
        sky_top="#6eb8e6",
        sky_mid="#cce8f2",
        sky_bot="#eef0e6",
        ortho_scale=13.6,
        target_z=1.80,
    )


if __name__ == "__main__":
    build_guiyang_diorama()
