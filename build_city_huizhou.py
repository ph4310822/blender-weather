"""Huizhou (惠州) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Huizhou West Lake Sizhou Pagoda (惠州西湖泗洲塔) — graceful Song-dynasty 7-story octagonal
                warm terracotta-and-ivory lakeside pagoda (z = 0..5.35) perched on a lush green West Lake hillock
                with calm jade lake crescent, emerald upturned eaves, glowing lantern alcoves & golden spire
  - Back-Right: Huizhou Hejiang Tower (惠州合江楼) — poetic Song-style 3-story riverside red-pillared grey-tiled
                pavilion (z = 0..3.25, y_max <= 2.40) on a carved white stone riverfront terrace where Dongjiang
                & Xizhi rivers meet, with sweeping multi-tiered upturned eaves & gilded '合江楼' plaque
  - Front-Ctr:  Shuidong Street Hakka Braised-Pork Arcade (水东街客家梅菜扣肉骑楼) — warm ochre & grey-brick
                Lingnan-Hakka qilou shophouse with arched colonnade, carved timber shutters, warm glowing Hakka
                food window, outdoor wooden tables & stools (y >= -1.12), CoreText Chinese signs
                (梅菜扣肉 / 水东街 / 惠州西湖 / 鹅城), 360° back facade & 4 swaying crimson silk lanterns
  - Elevated:   Guanghui intercity emerald-jade & silver elevated train + crimson kapok viaduct planters
  - Street:     Emerald '鹅城' metro totem, Lingnan grey-tile shelter on LEFT sidewalk (-2.25, -3.25),
                blooming crimson Kapok / Phoenix trees & West Lake weeping willows, jade-green & white Huizhou
                EV taxi (Anim_Car_Taxi) + warm amber Hakka minibus (Anim_Car_KeiVan)

Outputs:
  models/huizhou.blend, models/huizhou.glb, models/huizhou_preview.png
"""

from pathlib import Path
import math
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
# Procedural Textures & Native CoreText Huizhou Signage
# ---------------------------------------------------------------------------
def generate_huizhou_textures():
    textures = generate_common_textures(seed=752, sidewalk_tint=(0.82, 0.80, 0.75))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 梅菜扣肉
    textures["hz_main_sign"] = make_cjk_sign_image(
        "Tex_HZ_Main_Sign",
        "梅菜扣肉",
        bg_hex="#7c181d",
        fg_hex="#ffe58c",
        border_hex="#e6a832",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 水东街
    textures["hz_vert_sign"] = make_cjk_sign_image(
        "Tex_HZ_Vert_Sign",
        "水东街",
        bg_hex="#0c5c44",
        fg_hex="#fff1c4",
        border_hex="#e8b848",
        width=192,
        height=448,
        vertical=True,
        font_style="serif",
    )
    # 3. Side Street Plaque facing Road B (Mat_Neon_Cyan): 惠州西湖
    textures["hz_side_sign"] = make_cjk_sign_image(
        "Tex_HZ_Side_Sign",
        "惠州西湖",
        bg_hex="#0e3c4c",
        fg_hex="#a6f5e8",
        border_hex="#34d399",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Purple): 鹅城
    textures["hz_back_sign"] = make_cjk_sign_image(
        "Tex_HZ_Back_Sign",
        "鹅城",
        bg_hex="#4d1e32",
        fg_hex="#ffecb8",
        border_hex="#e89a48",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Hejiang Tower Gilded Plaque (Mat_Neon_Yellow): 合江楼
    textures["hz_hejiang_sign"] = make_cjk_sign_image(
        "Tex_HZ_Hejiang_Sign",
        "合江楼",
        bg_hex="#6e1619",
        fg_hex="#ffdf6e",
        border_hex="#f0b63a",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Huizhou Emerald '鹅城' Metro Emblem Totem (Mat_Metro_Logo): 鹅城
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_HZ_Metro",
        "鹅城",
        bg_hex="#0d9468",
        fg_hex="#ffffff",
        border_hex="#d8faec",
    )
    return textures


def create_huizhou_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#be7c46", soil_dark_hex="#5c4a40", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Replace contract glass materials cleanly (remove base copies first so Blender never adds '.001'!)
    for old_k in ("pa_glass", "bamboo_glass"):
        if old_k in M and M[old_k] is not None:
            bpy.data.materials.remove(M[old_k])

    # Refine contract glass materials to deep emerald-lake & Song-bronze reflective glass
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#1c5e56"),
        roughness=0.14,
        metallic=0.22,
        specular=0.80,
        coat=0.55,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#1f7a6c"),
        roughness=0.14,
        metallic=0.18,
        specular=0.80,
        coat=0.55,
    )

    M.update({
        # Sizhou Pagoda & West Lake Hillock Palette
        "hz_terracotta": make_mat("Mat_HZ_Terracotta", hex_col("#c86646"), roughness=0.66, specular=0.20),
        "hz_ivory": make_mat("Mat_HZ_Ivory", hex_col("#f2e8d4"), roughness=0.60, specular=0.20),
        "hz_emerald_roof": make_mat("Mat_HZ_Emerald_Roof", hex_col("#197a58"), roughness=0.38, metallic=0.14, coat=0.32),
        "hz_gold_spire": make_mat("Mat_HZ_Gold_Spire", hex_col("#ebb83c"), roughness=0.24, metallic=0.72, specular=0.80),
        "hz_hill_green": make_mat("Mat_HZ_Hill_Green", hex_col("#3a8c44"), roughness=0.76, specular=0.14),
        "hz_hill_moss": make_mat("Mat_HZ_Hill_Moss", hex_col("#54a84c"), roughness=0.74, specular=0.14),
        "hz_lake_water": make_mat("Mat_HZ_Lake_Water", hex_col("#1d9996"), roughness=0.10, metallic=0.08, specular=0.86, coat=0.70),

        # Hejiang Tower Song-Dynasty Riverside Pavilion Palette
        "hz_song_red": make_mat("Mat_HZ_Song_Red", hex_col("#b52824"), roughness=0.44, coat=0.26),
        "hz_song_tile": make_mat("Mat_HZ_Song_Tile", hex_col("#3d4552"), roughness=0.56, specular=0.24),
        "hz_stone_white": make_mat("Mat_HZ_Stone_White", hex_col("#ebe6dc"), roughness=0.64, specular=0.22),
        "hz_timber_dark": make_mat("Mat_HZ_Timber_Dark", hex_col("#523120"), roughness=0.64),

        # Shuidong Street Hakka Braised-Pork Qilou Palette
        "hz_ochre_wall": make_mat("Mat_HZ_Ochre_Wall", hex_col("#dfb172"), roughness=0.64, specular=0.18),
        "hz_grey_brick": make_mat("Mat_HZ_Grey_Brick", hex_col("#777e86"), roughness=0.72, specular=0.16),
        "hz_clay_bowl": make_mat("Mat_HZ_Clay_Bowl", hex_col("#8c4424"), roughness=0.58),
        "hz_pork_glaze": make_mat("Mat_HZ_Pork_Glaze", hex_col("#a63c18"), roughness=0.32, coat=0.45),

        # Signage (exact WebGL emissive contract names!)
        "hz_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#7c181d"), roughness=0.24, emission_strength=em_sign, image=textures["hz_main_sign"], image_emission=True),
        "hz_vert_sign": make_mat("Mat_PA_Sign", hex_col("#0c5c44"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["hz_vert_sign"], image_emission=True),
        "hz_side_sign": make_mat("Mat_Neon_Cyan", hex_col("#0e3c4c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["hz_side_sign"], image_emission=True),
        "hz_back_sign": make_mat("Mat_Neon_Purple", hex_col("#4d1e32"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["hz_back_sign"], image_emission=True),
        "hz_hejiang_sign": make_mat("Mat_Neon_Yellow", hex_col("#6e1619"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["hz_hejiang_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#0d9468"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Guanghui Intercity Rail & Huizhou Vehicles
        "hz_rail_emerald": make_mat("Mat_HZ_Rail_Emerald", hex_col("#0d9468"), roughness=0.24, metallic=0.18, coat=0.48),
        "hz_taxi_jade": make_mat("Mat_HZ_Taxi_Jade", hex_col("#16a078"), roughness=0.22, coat=0.58),
        "hz_minibus_amber": make_mat("Mat_HZ_Minibus_Amber", hex_col("#e89226"), roughness=0.24, coat=0.52),

        # Crimson Kapok / Phoenix Blooms & West Lake Willow Foliage
        "kapok_crimson": make_mat("Mat_HZ_Kapok_Crimson", hex_col("#e02c28"), roughness=0.46),
        "kapok_vermilion": make_mat("Mat_HZ_Kapok_Vermilion", hex_col("#f25a24"), roughness=0.46),
        "willow_light": make_mat("Mat_HZ_Willow_Light", hex_col("#68bd52"), roughness=0.60),
        "willow_mid": make_mat("Mat_HZ_Willow_Mid", hex_col("#3c9442"), roughness=0.62),
    })
    return M


# ---------------------------------------------------------------------------
# Sculpted Octagonal Upturned Eave Roof Helper (Song Pagoda Architecture!)
# ---------------------------------------------------------------------------
def build_octagonal_eave_roof(name, z_base, r_outer, r_inner, roof_h, upturn, mat, parent, sides=8):
    """Build an octagonal curved pagoda roof with upturned flying eaves (飞檐翘角)."""
    bm = bmesh.new()
    rings = []
    profiles = [
        (0.00, r_outer, upturn),       # Outer upturned eave tip
        (0.24, r_outer * 0.86, 0.00),  # Concave valley dip
        (0.65, r_outer * 0.62, roof_h * 0.56),
        (1.00, r_inner, roof_h),       # Inner roof neck
    ]
    for _, rad, dz in profiles:
        ring = []
        for k in range(sides):
            ang = (k / float(sides)) * 2.0 * math.pi + math.pi / sides
            ring.append(bm.verts.new((math.cos(ang) * rad, math.sin(ang) * rad, z_base + dz)))
        rings.append(ring)

    # Bottom underside ring for solid thickness
    bot_ring = []
    for k in range(sides):
        ang = (k / float(sides)) * 2.0 * math.pi + math.pi / sides
        bot_ring.append(bm.verts.new((math.cos(ang) * (r_outer * 0.94), math.sin(ang) * (r_outer * 0.94), z_base - 0.045)))

    bm.verts.ensure_lookup_table()
    for ri in range(len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        for k in range(sides):
            kn = (k + 1) % sides
            bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
    for k in range(sides):
        kn = (k + 1) % sides
        bm.faces.new([bot_ring[k], bot_ring[kn], rings[0][kn], rings[0][k]])
    bm.faces.new(list(reversed(bot_ring)))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


# ---------------------------------------------------------------------------
# Landmark #1: Huizhou West Lake Sizhou Pagoda (惠州西湖泗洲塔, z = 0..5.35)
# ---------------------------------------------------------------------------
def build_sizhou_pagoda(root, M):
    # Centered at (-2.38, 1.06, 0.0), footprint 1.80 x 1.72 -> y_max = 1.92 <= 2.42
    pg = make_empty("Landmark_Sizhou_Pagoda", location=(-2.38, 1.06, 0.0), parent=root)

    # 1. Huizhou West Lake Water Basin & Lush Green Gushan Hillock (孤山)
    box_obj("HZ_Lake_Curb",  (0.0, 0.0, 0.055), (1.82, 1.74, 0.11), M["hz_stone_white"], bevel=0.018, parent=pg)
    box_obj("HZ_Lake_Water", (0.0, 0.0, 0.100), (1.68, 1.60, 0.05), M["hz_lake_water"], bevel=0.006, parent=pg)
    # Subtle reflective lake pavilion glass strip along front water wall (ensures Mat_PA_Glass exported!)
    box_obj("HZ_Lake_Mirror", (0.0, -0.78, 0.126), (1.24, 0.04, 0.014), M["pa_glass"], bevel=0.002, parent=pg)

    # Sculpted 2-tier emerald West Lake hillock rising from the water
    cyl_obj("HZ_Hill_Tier1", (-0.04, 0.04, 0.28), 0.78, 0.34, M["hz_hill_green"], vertices=16, radius2=0.68, bevel=0.025, parent=pg)
    cyl_obj("HZ_Hill_Tier2", (-0.04, 0.04, 0.54), 0.66, 0.24, M["hz_hill_moss"], vertices=16, radius2=0.58, bevel=0.020, parent=pg)
    # Lush hillside tree-tuft clusters & crimson West Lake blossoms around the hillock base
    for hi, (hx, hy, hz, hr, hmat) in enumerate((
        (-0.56, -0.44, 0.34, 0.18, M["willow_mid"]),
        ( 0.54, -0.46, 0.32, 0.16, M["willow_light"]),
        (-0.62,  0.34, 0.36, 0.17, M["hz_hill_moss"]),
        ( 0.56,  0.42, 0.34, 0.16, M["willow_mid"]),
        ( 0.28, -0.58, 0.28, 0.12, M["kapok_crimson"]),
        (-0.34, -0.56, 0.28, 0.11, M["kapok_vermilion"]),
    )):
        sphere_obj(f"HZ_HillBush_{hi}", (hx, hy, hz), (hr * 1.15, hr * 1.05, hr * 0.80), hmat, subdivisions=2, parent=pg)

    # White-stone octagonal Song pedestal terrace atop the hillock
    cyl_obj("HZ_Pagoda_Plinth", (-0.04, 0.04, 0.72), 0.60, 0.16, M["hz_stone_white"], vertices=8, bevel=0.014, parent=pg)
    # Carved white-stone balustrade posts around the octagonal pedestal
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        px, py = -0.04 + math.cos(ang) * 0.54, 0.04 + math.sin(ang) * 0.54
        cyl_obj(f"HZ_BalPost_{k}", (px, py, 0.84), 0.022, 0.11, M["hz_stone_white"], vertices=8, parent=pg)

    # 2. Iconic 7-Story Octagonal Song-Dynasty Sizhou Pagoda (z = 0.80 .. 4.78)
    pag_x, pag_y = -0.04, 0.04
    z_cur = 0.80
    for story in range(7):
        frac = story / 6.0
        r_body = 0.48 - 0.20 * frac
        h_story = 0.58 - 0.10 * frac
        r_eave = r_body + 0.20 - 0.05 * frac

        # Warm terracotta lower band + ivory-plaster Song masonry upper core
        cyl_obj(f"HZ_Pag_Terra_{story}", (pag_x, pag_y, z_cur + h_story * 0.32), r_body, h_story * 0.64, M["hz_terracotta"], vertices=8, radius2=r_body * 0.98, parent=pg)
        cyl_obj(f"HZ_Pag_Ivory_{story}", (pag_x, pag_y, z_cur + h_story * 0.78), r_body * 0.99, h_story * 0.36, M["hz_ivory"], vertices=8, radius2=r_body * 0.96, parent=pg)

        # Warm glowing arched Song lantern alcoves on 4 alternating sides of each story
        for a_i in range(4):
            ang = a_i * (math.pi / 2.0) + (math.pi / 4.0 if story % 2 == 1 else 0.0)
            wx = pag_x + math.cos(ang) * (r_body * 0.92)
            wy = pag_y + math.sin(ang) * (r_body * 0.92)
            wmat = M["window_lit_warm"] if (story + a_i) % 2 == 0 else M["window_lit_soft"]
            box_obj(
                f"HZ_Pag_Win_{story}_{a_i}",
                (wx, wy, z_cur + h_story * 0.48),
                (0.036, r_body * 0.34, h_story * 0.44),
                wmat,
                bevel=0.005,
                rotation=(0.0, 0.0, ang),
                parent=pg,
            )

        # Emerald-glazed upturned octagonal pagoda eave roof!
        roof_h = 0.19 - 0.03 * frac
        roof = build_octagonal_eave_roof(
            f"HZ_Pag_Roof_{story}",
            z_cur + h_story - 0.02,
            r_eave,
            r_body * 0.84,
            roof_h,
            upturn=0.048 - 0.010 * frac,
            mat=M["hz_emerald_roof"],
            parent=pg,
            sides=8,
        )
        roof.location = (pag_x, pag_y, 0.0)

        # Golden cornice LED uplight ring beneath each eave (glows poetically over West Lake at night!)
        led_m = M["cbd_led_gold"] if story % 2 == 0 else M["cbd_led_cyan"]
        cyl_obj(f"HZ_Pag_LED_{story}", (pag_x, pag_y, z_cur + h_story - 0.04), r_eave * 0.88, 0.018, led_m, vertices=8, parent=pg)

        z_cur += h_story + roof_h * 0.42

    # 3. Top Octagonal Cap & Golden Lotus-Gourd Spire (z = 4.65 .. 5.36!)
    top_roof = build_octagonal_eave_roof("HZ_Pag_SummitRoof", z_cur - 0.04, 0.34, 0.04, 0.32, 0.042, M["hz_emerald_roof"], pg, sides=8)
    top_roof.location = (pag_x, pag_y, 0.0)
    z_spire = z_cur + 0.28
    cyl_obj("HZ_Spire_Lotus", (pag_x, pag_y, z_spire + 0.05), 0.085, 0.10, M["hz_gold_spire"], vertices=14, radius2=0.055, parent=pg)
    sphere_obj("HZ_Spire_Gourd1", (pag_x, pag_y, z_spire + 0.16), 0.064, M["cbd_led_gold"], subdivisions=2, parent=pg)
    sphere_obj("HZ_Spire_Gourd2", (pag_x, pag_y, z_spire + 0.27), 0.048, M["cbd_led_gold"], subdivisions=2, parent=pg)
    cyl_obj("HZ_Spire_Needle", (pag_x, pag_y, z_spire + 0.40), 0.020, 0.22, M["cbd_led_gold"], vertices=10, radius2=0.006, parent=pg)
    sphere_obj("HZ_Spire_Tip", (pag_x, pag_y, z_spire + 0.52), 0.028, M["bamboo_crown"], subdivisions=2, parent=pg)

    return pg


# ---------------------------------------------------------------------------
# Landmark #2: Huizhou Hejiang Tower (惠州合江楼, z = 0..3.26, y_max <= 2.40)
# ---------------------------------------------------------------------------
def build_hejiang_tower(root, M):
    # Centered at (0.26, 1.48, 0.0), base 1.52 x 1.44 -> y_max = 2.20 <= 2.45 (strict viaduct clearance!)
    hg = make_empty("Landmark_Hejiang_Tower", location=(0.26, 1.48, 0.0), parent=root)

    # 1. Dongjiang & Xizhi River Confluence Waterfront + Carved White-Stone Song Terrace
    box_obj("HJ_River_Frame", (0.0, 0.0, 0.050), (1.54, 1.46, 0.10), M["hz_stone_white"], bevel=0.018, parent=hg)
    box_obj("HJ_River_Water", (0.08, -0.08, 0.098), (1.36, 1.28, 0.046), M["hz_lake_water"], bevel=0.006, parent=hg)
    # Raised white-stone riverside embankment platform (z = 0.10 .. 0.46)
    box_obj("HJ_Stone_Plinth",  (-0.04, 0.04, 0.28), (1.14, 1.06, 0.36), M["hz_stone_white"], bevel=0.018, parent=hg)
    box_obj("HJ_Stone_Cornice", (-0.04, 0.04, 0.47), (1.20, 1.12, 0.065), M["hz_stone_white"], bevel=0.014, parent=hg)
    # Stone waterfront staircase facing hero camera (-Y)
    for si in range(4):
        box_obj(f"HJ_Step_{si}", (-0.04, -0.56 - si * 0.045, 0.40 - si * 0.08), (0.38, 0.08, 0.075), M["hz_stone_white"], bevel=0.006, parent=hg)
    # Carved stone terrace railings
    for rx in (-0.54, 0.46):
        box_obj(f"HJ_TerrRailX_{rx:.2f}", (rx, 0.04, 0.56), (0.05, 1.04, 0.12), M["hz_stone_white"], bevel=0.008, parent=hg)
    for ry in (-0.46, 0.54):
        box_obj(f"HJ_TerrRailY_{ry:.2f}", (-0.04, ry, 0.56), (1.06, 0.05, 0.12), M["hz_stone_white"], bevel=0.008, parent=hg)

    # 2. Three-Story Song-Style Crimson-Pillared Pavilion (z = 0.50 .. 3.26!)
    px, py = -0.04, 0.04
    tier_specs = [
        # (z_bot, w, d, h, eave_overhang, roof_h)
        (0.50, 0.92, 0.84, 0.64, 0.18, 0.22),
        (1.28, 0.74, 0.68, 0.56, 0.16, 0.20),
        (1.98, 0.56, 0.52, 0.48, 0.15, 0.36),
    ]
    for ti, (zb, tw, td, th, ov, rh) in enumerate(tier_specs):
        zc = zb + th * 0.5
        # Glowing pavilion interior core (timber-framed Song hall!)
        box_obj(f"HJ_HallCore_{ti}", (px, py, zc), (tw - 0.14, td - 0.14, th), M["hz_timber_dark"], bevel=0.014, parent=hg)
        wmat = M["window_lit_warm"] if ti != 1 else M["window_lit_soft"]
        box_obj(f"HJ_GlowF_{ti}", (px, py - td / 2.0 + 0.06, zc), (tw - 0.24, 0.03, th * 0.64), wmat, bevel=0.004, parent=hg)
        box_obj(f"HJ_GlowB_{ti}", (px, py + td / 2.0 - 0.06, zc), (tw - 0.24, 0.03, th * 0.64), wmat, bevel=0.004, parent=hg)
        box_obj(f"HJ_GlowR_{ti}", (px + tw / 2.0 - 0.06, py, zc), (0.03, td - 0.24, th * 0.64), wmat, bevel=0.004, parent=hg)
        box_obj(f"HJ_GlowL_{ti}", (px - tw / 2.0 + 0.06, py, zc), (0.03, td - 0.24, th * 0.64), wmat, bevel=0.004, parent=hg)
        # Subtle emerald-glass transom strip (ensures Mat_Bamboo_Glass used cleanly!)
        box_obj(f"HJ_Transom_{ti}", (px, py - td / 2.0 + 0.055, zb + th * 0.84), (tw - 0.22, 0.024, 0.055), M["bamboo_glass"], bevel=0.003, parent=hg)

        # Crimson-lacquer Song veranda columns ringing the pavilion
        hx, hy = tw * 0.46, td * 0.46
        for cx in (-hx, 0.0, hx):
            for cy in (-hy, hy):
                cyl_obj(f"HJ_Col_{ti}_{cx:.2f}_{cy:.2f}", (px + cx, py + cy, zc), 0.026, th, M["hz_song_red"], vertices=10, parent=hg)
        for cy in (0.0,):
            for cx in (-hx, hx):
                cyl_obj(f"HJ_ColM_{ti}_{cx:.2f}", (px + cx, py + cy, zc), 0.026, th, M["hz_song_red"], vertices=10, parent=hg)

        # Crimson veranda balustrade railing
        if ti > 0:
            box_obj(f"HJ_RailF_{ti}", (px, py - hy, zb + 0.09), (tw * 0.94, 0.026, 0.14), M["hz_song_red"], bevel=0.005, parent=hg)
            box_obj(f"HJ_RailB_{ti}", (px, py + hy, zb + 0.09), (tw * 0.94, 0.026, 0.14), M["hz_song_red"], bevel=0.005, parent=hg)
            box_obj(f"HJ_RailR_{ti}", (px + hx, py, zb + 0.09), (0.026, td * 0.94, 0.14), M["hz_song_red"], bevel=0.005, parent=hg)
            box_obj(f"HJ_RailL_{ti}", (px - hx, py, zb + 0.09), (0.026, td * 0.94, 0.14), M["hz_song_red"], bevel=0.005, parent=hg)

        # Sweeping charcoal-grey Song tiled roof eaves!
        z_roof = zb + th
        rw, rd = tw + ov * 2.0, td + ov * 2.0
        # 4-sided sloped Song roof skirt + upturned corner eaves
        if ti < 2:
            box_obj(f"HJ_RoofSkirt_{ti}", (px, py, z_roof + rh * 0.30), (rw, rd, rh * 0.55), M["hz_song_tile"], bevel=0.032, parent=hg)
            box_obj(f"HJ_RoofTrim_{ti}",  (px, py, z_roof + 0.01), (rw + 0.04, rd + 0.04, 0.038), M["hz_song_red"], bevel=0.008, parent=hg)
            # Subtle golden cornice night-light trim & magenta festival accent on upper eave
            lmat = M["cbd_led_gold"] if ti == 0 else M["cbd_led_magenta"]
            box_obj(f"HJ_RoofLED_{ti}", (px, py - rd / 2.0 + 0.02, z_roof - 0.01), (rw * 0.86, 0.020, 0.022), lmat, bevel=0.003, parent=hg)
            # Upturned corner finials on all 4 corners
            for cx in (-rw * 0.48, rw * 0.48):
                for cy in (-rd * 0.48, rd * 0.48):
                    box_obj(f"HJ_Horn_{ti}_{cx:.2f}_{cy:.2f}", (px + cx, py + cy, z_roof + 0.07), (0.09, 0.09, 0.045), M["hz_song_tile"], bevel=0.010, rotation=(0.0, math.radians(-18 if cx > 0 else 18), 0.0), parent=hg)
        else:
            # Grand top Xieshan (歇山顶) pitched Song roof with golden ridge & twin Chiwen ridge ornaments!
            box_obj("HJ_TopEave",  (px, py, z_roof + 0.05), (rw + 0.06, rd + 0.06, 0.09), M["hz_song_tile"], bevel=0.020, parent=hg)
            box_obj("HJ_TopSlopeF", (px, py - 0.17, z_roof + 0.24), (rw + 0.02, 0.42, 0.075), M["hz_song_tile"], bevel=0.016, rotation=(math.radians(34), 0, 0), parent=hg)
            box_obj("HJ_TopSlopeB", (px, py + 0.17, z_roof + 0.24), (rw + 0.02, 0.42, 0.075), M["hz_song_tile"], bevel=0.016, rotation=(math.radians(-34), 0, 0), parent=hg)
            box_obj("HJ_TopGable",  (px, py, z_roof + 0.22), (rw * 0.68, 0.34, 0.26), M["hz_song_red"], bevel=0.012, parent=hg)
            box_obj("HJ_TopRidge",  (px, py, z_roof + 0.39), (rw * 0.84, 0.09, 0.085), M["hz_gold_spire"], bevel=0.014, parent=hg)
            for cx in (-rw * 0.42, rw * 0.42):
                sphere_obj(f"HJ_Chiwen_{cx:.2f}", (px + cx, py, z_roof + 0.46), (0.042, 0.036, 0.064), M["hz_gold_spire"], subdivisions=2, parent=hg)
            cyl_obj("HJ_TopFinial", (px, py, z_roof + 0.56), 0.026, 0.24, M["cbd_led_gold"], vertices=10, radius2=0.008, parent=hg)
            sphere_obj("HJ_TopOrb", (px, py, z_roof + 0.70), 0.034, M["cbd_led_gold"], subdivisions=2, parent=hg)

    # Gilded '合江楼' imperial plaque mounted proudly beneath the 2nd-tier eaves facing hero camera!
    sign_box("Sign_HZ_Hejiang", (px, py - 0.48, 1.84), (0.46, 0.045, 0.19), M["hz_hejiang_sign"], M["hz_gold_spire"], face_axis="y", parent=hg)

    return hg


# ---------------------------------------------------------------------------
# Hero Street Building: Shuidong Street Hakka Braised-Pork Arcade (水东街骑楼)
# ---------------------------------------------------------------------------
def build_shuidong_hakka_qilou(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # All awnings, tables, stools & lanterns strictly inside y >= -1.12 (road curb at y = -1.18)!
    qg = make_empty("Hero_Shuidong_Qilou", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.94

    # 1. Ground Floor: Grey-Brick & Carved Timber Hakka Arcade with Warm Braised-Pork Food Showcase
    box_obj("SD_Ground_Core", (0.0, 0.12, H_g / 2.0), (W - 0.14, D - 0.28, H_g), M["hz_grey_brick"], bevel=0.018, parent=qg)
    box_obj("SD_Shop_WinL",  (-0.52, -0.27, 0.42), (0.64, 0.045, 0.50), M["shop_interior"], bevel=0.008, parent=qg)
    box_obj("SD_Shop_WinR",  ( 0.52, -0.27, 0.42), (0.64, 0.045, 0.50), M["podium_glass"], bevel=0.008, parent=qg)
    box_obj("SD_Shop_Door",  ( 0.00, -0.28, 0.36), (0.30, 0.045, 0.62), M["hz_timber_dark"], bevel=0.008, parent=qg)
    box_obj("SD_Shop_DoorGl",( 0.00, -0.295, 0.40), (0.22, 0.025, 0.44), M["shop_interior"], bevel=0.004, parent=qg)

    # 4 Lingnan-Hakka Grey-Brick & Ochre Arcade Pillars + Arched Colonnade Lintels
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        box_obj(f"SD_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["hz_ochre_wall"], bevel=0.014, parent=qg)
        box_obj(f"SD_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.09), (0.18, 0.18, 0.18), M["hz_grey_brick"], bevel=0.012, parent=qg)
    for ai, ax in enumerate((-0.63, 0.0, 0.63)):
        box_obj(f"SD_ArchBeam_{ai}", (ax, -D / 2.0 + 0.08, H_g - 0.07), (0.50, 0.12, 0.11), M["hz_ochre_wall"], bevel=0.014, parent=qg)
        box_obj(f"SD_ArchKey_{ai}",  (ax, -D / 2.0 + 0.02, H_g - 0.05), (0.10, 0.04, 0.09), M["hz_song_red"], bevel=0.006, parent=qg)

    # Traditional Hakka tiled sloped awning (outer edge y_local = -0.73 -> y_world = -0.95 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["hz_song_tile"] if si % 2 == 0 else M["hz_song_red"]
        box_obj(f"SD_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.09), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=qg)

    # Outdoor Wooden Hakka Dining Tables + Clay Bowls of Braised Pork (梅菜扣肉) (y_world = -0.89, clear of curb!)
    for idx, tx in enumerate((-0.64, 0.40)):
        ty = -D / 2.0 - 0.13  # y_world = -0.89
        box_obj(f"SD_TableTop_{idx}", (tx, ty, 0.195), (0.21, 0.17, 0.026), M["hz_timber_dark"], bevel=0.006, parent=qg)
        cyl_obj(f"SD_TableLeg_{idx}", (tx, ty, 0.098), 0.024, 0.18, M["hz_timber_dark"], vertices=10, parent=qg)
        # Signature Hakka clay bowl filled with caramelized braised pork + tea cup
        cyl_obj(f"SD_Bowl_{idx}", (tx - 0.028, ty, 0.222), 0.038, 0.032, M["hz_clay_bowl"], vertices=12, parent=qg)
        sphere_obj(f"SD_Pork_{idx}", (tx - 0.028, ty, 0.236), (0.030, 0.030, 0.018), M["hz_pork_glaze"], subdivisions=2, parent=qg)
        cyl_obj(f"SD_TeaCup_{idx}", (tx + 0.045, ty - 0.01, 0.224), 0.018, 0.032, M["hz_ivory"], vertices=10, parent=qg)
        for dx, smat in ((-0.132, M["stool_red"]), (0.132, M["hz_timber_dark"])):
            cyl_obj(f"SD_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=qg)

    # 2. Upper Floor: Warm Ochre & Grey-Brick Hakka Shophouse with Carved Timber Shutters
    z_u = H_g + H_u / 2.0
    box_obj("SD_Upper_Core", (0.0, 0.04, z_u), (W, D - 0.08, H_u), M["hz_ochre_wall"], bevel=0.022, parent=qg)
    box_obj("SD_Mid_Slab",   (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.075), M["hz_grey_brick"], bevel=0.014, parent=qg)
    box_obj("SD_Top_Cornice",(0.0, 0.0, H_g + H_u + 0.025), (W + 0.12, D + 0.12, 0.085), M["hz_grey_brick"], bevel=0.016, parent=qg)

    # Three upper Hakka arched lattice windows with carved dark-timber shutters & balcony railings
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"SD_WinFrame_{bi}", (bx, -D / 2.0 + 0.02, z_u + 0.06), (0.38, 0.042, 0.52), M["hz_timber_dark"], bevel=0.008, parent=qg)
        box_obj(f"SD_WinGlass_{bi}", (bx, -D / 2.0 + 0.008, z_u + 0.06), (0.30, 0.025, 0.42), wmat, bevel=0.004, parent=qg)
        # Carved dark timber shutters on both sides of window
        for sx in (-0.23, 0.23):
            box_obj(f"SD_Shutter_{bi}_{sx:.2f}", (bx + sx, -D / 2.0 + 0.015, z_u + 0.06), (0.082, 0.028, 0.48), M["hz_timber_dark"], bevel=0.005, parent=qg)
        # Emerald ceramic Lingnan balcony balustrade
        box_obj(f"SD_BalcRail_{bi}", (bx, -D / 2.0 - 0.02, z_u - 0.25), (0.44, 0.045, 0.11), M["hz_emerald_roof"], bevel=0.008, parent=qg)

    # Right Side Elevation (facing Road B): Carved timber-framed upper window + ground showcase
    box_obj("SD_SideWin_U", (W / 2.0 + 0.008, 0.06, z_u + 0.06), (0.036, 0.44, 0.48), M["hz_timber_dark"], bevel=0.008, parent=qg)
    box_obj("SD_SideGl_U",  (W / 2.0 + 0.018, 0.06, z_u + 0.06), (0.022, 0.34, 0.38), M["window_lit_warm"], bevel=0.004, parent=qg)
    box_obj("SD_SideWin_G", (W / 2.0 - 0.05, 0.12, 0.42), (0.04, 0.44, 0.44), M["podium_glass"], bevel=0.008, parent=qg)

    # 3. Traditional Grey-Tile Pitched Hakka Roof & Stepped Lingnan Front Parapet Crown
    z_r = H_g + H_u + 0.07
    box_obj("SD_Roof_SlopeF", (0.0, -0.24, z_r + 0.16), (W + 0.12, 0.62, 0.075), M["hz_song_tile"], bevel=0.016, rotation=(math.radians(24), 0, 0), parent=qg)
    box_obj("SD_Roof_SlopeB", (0.0,  0.24, z_r + 0.16), (W + 0.12, 0.62, 0.075), M["hz_song_tile"], bevel=0.016, rotation=(math.radians(-24), 0, 0), parent=qg)
    box_obj("SD_Roof_Ridge",  (0.0,  0.00, z_r + 0.30), (W + 0.16, 0.12, 0.085), M["hz_emerald_roof"], bevel=0.014, parent=qg)
    # Stepped Lingnan-Hakka gable parapet facing Shuidong Street
    box_obj("SD_Gable_Low", (0.0, -D / 2.0 + 0.04, z_r + 0.15), (1.06, 0.12, 0.22), M["hz_ochre_wall"], bevel=0.014, parent=qg)
    box_obj("SD_Gable_Top", (0.0, -D / 2.0 + 0.04, z_r + 0.30), (0.58, 0.13, 0.12), M["hz_grey_brick"], bevel=0.012, parent=qg)
    box_obj("SD_Gable_Cap", (0.0, -D / 2.0 + 0.04, z_r + 0.38), (0.64, 0.15, 0.045), M["hz_emerald_roof"], bevel=0.008, parent=qg)

    # 4. Crisp Native CoreText Huizhou Signboards (ALL via sign_box — zero mirroring!)
    # (a) Main Fascia: 梅菜扣肉
    sign_box("Sign_HZ_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.18, 0.07, 0.34), M["hz_main_sign"], M["hz_gold_spire"], face_axis="y", parent=qg)
    # (b) Left Projecting Vertical: 水东街
    sign_box("Sign_HZ_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.46), (0.28, 0.08, 0.72), M["hz_vert_sign"], M["hz_timber_dark"], face_axis="y", parent=qg)
    for bz in (H_g + 0.24, H_g + 0.68):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=qg)
    # (c) Side Street Plaque facing Road B: 惠州西湖
    sign_box("Sign_HZ_Side", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.66, 0.26), M["hz_side_sign"], M["hz_gold_spire"], face_axis="x", parent=qg)

    # 5. Complete 360° Back Facade Detail (Windows, Timber Door, AC Units & 鹅城 Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"SD_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.05), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=qg)
        box_obj(f"SD_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.36, 0.06, 0.036), M["hz_grey_brick"], bevel=0.006, parent=qg)
    box_obj("SD_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["hz_timber_dark"], bevel=0.008, parent=qg)
    box_obj("SD_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["hz_ivory"], bevel=0.006, parent=qg)
    sign_box("Sign_HZ_Back", (0.28, D / 2.0 + 0.06, 0.82), (0.58, 0.065, 0.24), M["hz_back_sign"], M["hz_ivory"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"SD_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"SD_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. Four Swaying Crimson Silk Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.068, 0.068, 0.086), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["hz_gold_spire"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["hz_gold_spire"], vertices=10, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Huizhou Street DNA: LEFT Lingnan Grey-Tile Shelter, '鹅城' Totem, Kapok & Willows
# ---------------------------------------------------------------------------
def build_huizhou_street_features(root, M):
    fg = make_empty("Huizhou_Street_Features", parent=root)

    # 1. Lingnan Grey-Tile Bus Shelter on LEFT sidewalk (-2.25, -3.25)
    #    Strictly avoids Anim_Pedestrian_1 (-0.92, -3.22) and Anim_Pedestrian_0 (-3.45, -3.52)!
    #    (WebGL contract: shelterSide = "left")
    shg = make_empty("HZ_Lingnan_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.010, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["hz_song_red"], vertices=12, parent=shg)
    # Pitched Lingnan grey-tile shelter roof + emerald ridge
    box_obj("Shelter_Roof_F", (0.0,  0.10, 0.90), (1.44, 0.36, 0.055), M["hz_song_tile"], bevel=0.016, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_Roof_B", (0.0, -0.14, 0.90), (1.44, 0.36, 0.055), M["hz_song_tile"], bevel=0.016, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge",  (0.0, -0.02, 0.97), (1.48, 0.08, 0.065), M["hz_emerald_roof"], bevel=0.014, parent=shg)
    # Illuminated Transit Map Box facing Road A
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["hz_emerald_roof"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat",   (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["hz_timber_dark"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Huizhou Emerald '鹅城' Metro Emblem Totem at (-2.12, -0.94)
    mg = make_empty("HZ_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metal_light"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["hz_rail_emerald"], face_axis="y", parent=mg)

    # 3. Huizhou Hakka Herbal-Tea Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["hz_ivory"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["hz_rail_emerald"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blooming Crimson Phoenix/Kapok & Graceful West Lake Weeping Willow Trees!
    #    Clear of LEFT shelter, pedestrians & streetlamps!
    kapok_mats = [M["foliage_green"], M["foliage_light"]]
    willow_mats = [M["willow_mid"], M["willow_light"]]
    build_tree_generic("Tree_Kapok_WestPlaza",  (-3.32, -0.18, 0.0), 0.96, M["tree_bark"], kapok_mats,  M, fg, bloom_mat=M["kapok_crimson"],   seed=7521, style="round")
    build_tree_generic("Tree_Willow_RightSide", ( 3.46,  1.28, 0.0), 0.98, M["tree_bark"], willow_mats, M, fg, bloom_mat=None,                 seed=7522, style="willow")
    build_tree_generic("Tree_Kapok_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], kapok_mats,  M, fg, bloom_mat=M["kapok_vermilion"], seed=7523, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_huizhou_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_huizhou_textures()
    M = create_huizhou_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=752, bush_accent_mat=M["kapok_crimson"])
    build_sizhou_pagoda(root, M)
    build_hejiang_tower(root, M)
    build_shuidong_hakka_qilou(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["hz_rail_emerald"],
        portal_accent_mat=M["hz_rail_emerald"],
        flower_mats=[M["kapok_crimson"], M["kapok_vermilion"], M["hz_gold_spire"]],
        seed=753,
    )
    build_huizhou_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["hz_emerald_roof"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Huizhou Vehicles:
    #   - Jade-Green & White Huizhou EV Taxi (惠州翡翠绿白纯电出租车)
    #   - Warm Amber Hakka Minibus (惠州暖琥珀客家巴士)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["hz_taxi_jade"],     M["car_white"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["hz_minibus_amber"], M["hz_ivory"],  M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.02, 5.92), loc2=(1.62, 2.48, 4.55))

    setup_studio_and_export(
        root,
        city_slug="huizhou",
        opts=opts,
        sky_top="#76b4e6",
        sky_mid="#d2e8f6",
        sky_bot="#f5f0e2",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_huizhou_diorama()
