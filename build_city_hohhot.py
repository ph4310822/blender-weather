"""Hohhot (呼和浩特) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Wanbu Huayanjing White Pagoda (万部华严经塔·辽代白塔) — majestic Liao-dynasty 7-story octagonal
                gleaming ivory-white brick pagoda (z = 0..5.28) with sculpted lotus-petal tiers, upturned
                white-and-gold octagonal eaves, carved arch niches & gleaming golden spire
  - Back-Right: Dazhao Temple Golden-Roofed Hall (大召寺鎏金大殿) — Tibetan-Mongolian Buddhist vermilion-and-white
                palace hall (z ≈ 3.28, y_max <= 2.45) crowned by a gleaming gilded-gold double-eave upturned roof
                & golden Dharma Wheel finial
  - Front-Ctr:  Saishang Old Street Mongolian Shaomai & Milk-Tea House (塞上老街蒙式烧麦奶茶铺) — warm ochre-and-
                cobalt-blue Mongolian 2-story corner teahouse with cloud-scroll cornice bands, yurt-inspired arched
                doorway, outdoor wooden tables with shaomai steamers & milk-tea kettles (y >= -1.12), crisp Chinese
                signs (草原烧麦 / 塞上老街 / 青城 / 咸奶茶 / 大盛魁), 360° back facade & 4 crimson-gold lanterns
  - Elevated:   Hohhot Metro prairie-sky-blue & crimson stripe elevated train + steppe floral viaduct planters
  - Street:     Hohhot Metro sky-blue '青城' totem, Mongolian cloud-scroll blue-white shelter on RIGHT (3.44, 1.08),
                slender white-barked Grassland Birch (白桦) & autumn golden poplar trees, vibrant emerald-and-silver
                Hohhot taxi & crisp white-and-blue grassland milk-express van

Outputs:
  models/hohhot.blend, models/hohhot.glb, models/hohhot_preview.png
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
# Procedural Textures & Native CoreText Hohhot Signage
# ---------------------------------------------------------------------------
def generate_hohhot_textures():
    textures = generate_common_textures(seed=471, sidewalk_tint=(0.82, 0.80, 0.77))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 草原烧麦
    textures["hh_main_sign"] = make_cjk_sign_image(
        "Tex_HH_Main_Sign",
        "草原烧麦",
        bg_hex="#184a8c",
        fg_hex="#ffe482",
        border_hex="#ebbc42",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Vertical Sign (Mat_PA_Sign): 塞上老街
    textures["hh_vert_sign"] = make_cjk_sign_image(
        "Tex_HH_Vert_Sign",
        "塞上老街",
        bg_hex="#9e1e24",
        fg_hex="#ffe68c",
        border_hex="#f0be46",
        width=192,
        height=512,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Corner Sign (Mat_Neon_Cyan): 青城
    textures["hh_cyan_sign"] = make_cjk_sign_image(
        "Tex_HH_Cyan_Sign",
        "青城",
        bg_hex="#143a74",
        fg_hex="#7ceeff",
        border_hex="#46c8ff",
        width=320,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 咸奶茶
    textures["hh_side_sign"] = make_cjk_sign_image(
        "Tex_HH_Side_Sign",
        "咸奶茶",
        bg_hex="#8f301e",
        fg_hex="#fff0c8",
        border_hex="#ebae42",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 大盛魁
    textures["hh_back_sign"] = make_cjk_sign_image(
        "Tex_HH_Back_Sign",
        "大盛魁",
        bg_hex="#26285c",
        fg_hex="#ffdf84",
        border_hex="#d6a03e",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Dazhao Temple Plaque: 大召寺
    textures["hh_temple_sign"] = make_cjk_sign_image(
        "Tex_HH_Temple_Sign",
        "大召寺",
        bg_hex="#18326b",
        fg_hex="#ffe066",
        border_hex="#f2bd32",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 7. Hohhot Metro Prairie-Sky-Blue Totem (Mat_Metro_Logo): 青城
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_HH_Metro",
        "青城",
        bg_hex="#1d80d4",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_hohhot_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c49862", soil_dark_hex="#5c4e43", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.16

    M.update({
        # Wanbu Huayanjing White Pagoda Palette
        "hh_ivory_white": make_mat("Mat_HH_Ivory_White", hex_col("#f6f2e8"), roughness=0.58, specular=0.22),
        "hh_ivory_warm": make_mat("Mat_HH_Ivory_Warm", hex_col("#e5dccb"), roughness=0.64, specular=0.18),
        "hh_stone_grey": make_mat("Mat_HH_Stone_Grey", hex_col("#a8a39a"), roughness=0.72),

        # Dazhao Temple Tibetan-Mongolian Vermilion & Gilded Gold
        "hh_vermilion": make_mat("Mat_HH_Vermilion", hex_col("#b52822"), roughness=0.52, specular=0.24),
        "hh_gold_roof": make_mat("Mat_HH_Gold_Roof", hex_col("#eab632"), roughness=0.24, metallic=0.78, specular=0.72, coat=0.35),
        "hh_gold_bright": make_mat("Mat_HH_Gold_Bright", hex_col("#f7ce4a"), roughness=0.20, metallic=0.82, specular=0.78),
        "hh_cobalt": make_mat("Mat_HH_Cobalt", hex_col("#1c58a8"), roughness=0.46, specular=0.26),
        "hh_sky_blue": make_mat("Mat_HH_Sky_Blue", hex_col("#1e82d8"), roughness=0.28, metallic=0.18, coat=0.42),

        # Saishang Old Street Ochre Teahouse
        "hh_ochre_wall": make_mat("Mat_HH_Ochre_Wall", hex_col("#d9a25e"), roughness=0.62, specular=0.18),
        "hh_ochre_deep": make_mat("Mat_HH_Ochre_Deep", hex_col("#b67b3c"), roughness=0.64),
        "hh_slate_blue": make_mat("Mat_HH_Slate_Blue", hex_col("#3a4c62"), roughness=0.56, specular=0.22),
        "hh_copper": make_mat("Mat_HH_Copper", hex_col("#c87236"), roughness=0.32, metallic=0.68),
        "hh_bamboo_steamer": make_mat("Mat_HH_Steamer", hex_col("#d8b674"), roughness=0.66),

        # Signage (WebGL emissive contract)
        "hh_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#184a8c"), roughness=0.24, emission_strength=em_sign, image=textures["hh_main_sign"], image_emission=True),
        "hh_vert_sign": make_mat("Mat_PA_Sign", hex_col("#9e1e24"), roughness=0.24, emission_strength=em_sign * 1.05, image=textures["hh_vert_sign"], image_emission=True),
        "hh_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#143a74"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["hh_cyan_sign"], image_emission=True),
        "hh_side_sign": make_mat("Mat_Neon_Pink", hex_col("#8f301e"), roughness=0.24, emission_strength=em_sign, image=textures["hh_side_sign"], image_emission=True),
        "hh_back_sign": make_mat("Mat_Neon_Purple", hex_col("#26285c"), roughness=0.24, emission_strength=em_sign, image=textures["hh_back_sign"], image_emission=True),
        "hh_temple_sign": make_mat("Mat_HH_Temple_Sign", hex_col("#18326b"), roughness=0.24, emission_strength=em_sign * 0.9, image=textures["hh_temple_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#1d80d4"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Hohhot Transit & Vehicles
        "hh_metro_crimson": make_mat("Mat_HH_Metro_Crimson", hex_col("#c42232"), roughness=0.24, coat=0.45),
        "hh_taxi_emerald": make_mat("Mat_HH_Taxi_Emerald", hex_col("#189c58"), roughness=0.22, coat=0.56),
        "hh_taxi_silver": make_mat("Mat_HH_Taxi_Silver", hex_col("#e8edf2"), roughness=0.24, metallic=0.42, coat=0.50),
        "hh_van_white": make_mat("Mat_HH_Van_White", hex_col("#f4f7fb"), roughness=0.24, coat=0.50),
        "hh_van_blue": make_mat("Mat_HH_Van_Blue", hex_col("#1e78c8"), roughness=0.24, coat=0.50),

        # Steppe Flora: White Birch & Golden Poplar
        "birch_bark": make_mat("Mat_HH_Birch_Bark", hex_col("#f0ece2"), roughness=0.74, specular=0.14),
        "birch_ring": make_mat("Mat_HH_Birch_Ring", hex_col("#3a3836"), roughness=0.80),
        "poplar_gold": make_mat("Mat_HH_Poplar_Gold", hex_col("#e8aa2a"), roughness=0.58),
        "poplar_amber": make_mat("Mat_HH_Poplar_Amber", hex_col("#d47e24"), roughness=0.60),
        "birch_leaf": make_mat("Mat_HH_Birch_Leaf", hex_col("#76ba48"), roughness=0.62),
        "birch_leaf_gold": make_mat("Mat_HH_Birch_LeafGold", hex_col("#d9c23b"), roughness=0.60),
    })
    return M


# ---------------------------------------------------------------------------
# Geometry Helper: Octagonal Upturned Eave Roof Tier
# ---------------------------------------------------------------------------
def build_oct_eave_tier(name, z_base, r_inner, r_outer, height, mat, parent, sides=8, flip_tip=0.055):
    bm = bmesh.new()
    v_top, v_mid, v_bot = [], [], []
    r_mid = r_inner + (r_outer - r_inner) * 0.60
    for k in range(sides):
        ang = (k / sides) * 2.0 * math.pi + math.pi / sides
        ca, sa = math.cos(ang), math.sin(ang)
        v_top.append(bm.verts.new((ca * r_inner, sa * r_inner, z_base + height)))
        v_mid.append(bm.verts.new((ca * r_mid, sa * r_mid, z_base + height * 0.24)))
        v_bot.append(bm.verts.new((ca * r_outer, sa * r_outer, z_base + flip_tip)))
    bm.verts.ensure_lookup_table()
    bm.faces.new(v_top)
    bm.faces.new(list(reversed(v_bot)))
    for k in range(sides):
        k2 = (k + 1) % sides
        bm.faces.new([v_top[k], v_mid[k], v_mid[k2], v_top[k2]])
        bm.faces.new([v_mid[k], v_bot[k], v_bot[k2], v_mid[k2]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


# ---------------------------------------------------------------------------
# Landmark #1: Wanbu Huayanjing White Pagoda (万部华严经塔·辽代白塔)
# ---------------------------------------------------------------------------
def build_wanbu_white_pagoda(root, M):
    # Centered at (-2.42, 1.05, 0.0), footprint 1.64 x 1.64 -> y_max = 1.87 <= 2.45!
    pg = make_empty("Landmark_Wanbu_White_Pagoda", location=(-2.42, 1.05, 0.0), parent=root)

    # 1. Stepped Octagonal White-Stone Sumeru Terrace & Carved Lotus Base (z = 0..0.72)
    box_obj("WB_Base_Sq",   (0.0, 0.0, 0.08), (1.64, 1.64, 0.16), M["hh_stone_grey"], bevel=0.020, parent=pg)
    box_obj("WB_Base_Deck", (0.0, 0.0, 0.21), (1.50, 1.50, 0.12), M["hh_ivory_warm"], bevel=0.016, parent=pg)
    # Front ceremonial marble stairs
    for si in range(3):
        box_obj(f"WB_Step_{si}", (0.0, -0.74 - si * 0.055, 0.22 - si * 0.07), (0.44, 0.10, 0.075), M["hh_ivory_white"], bevel=0.008, parent=pg)
    # Octagonal Sumeru Pedestal (须弥座) with sculpted lotus-petal relief ring!
    cyl_obj("WB_Sumeru_Bot", (0.0, 0.0, 0.36), 0.72, 0.18, M["hh_ivory_warm"], vertices=8, rotation=(0, 0, math.pi / 8), parent=pg)
    cyl_obj("WB_Sumeru_Waist", (0.0, 0.0, 0.50), 0.62, 0.12, M["hh_ivory_white"], vertices=8, rotation=(0, 0, math.pi / 8), parent=pg)
    cyl_obj("WB_Sumeru_Top", (0.0, 0.0, 0.61), 0.70, 0.12, M["hh_ivory_white"], vertices=8, rotation=(0, 0, math.pi / 8), parent=pg)
    # 16 sculpted ivory lotus petals crowning the pedestal!
    for li in range(16):
        ang = (li / 16.0) * 2.0 * math.pi
        lx, ly = math.cos(ang) * 0.67, math.sin(ang) * 0.67
        sphere_obj(f"WB_LotusPetal_{li}", (lx, ly, 0.65), (0.068, 0.068, 0.105), M["hh_ivory_white"], subdivisions=2, parent=pg)

    # 2. Majestic 7-Story Octagonal Gleaming Ivory-White Brick Pagoda (z = 0.68 .. 4.48)!
    tier_specs = [
        (0.68, 0.62, 0.57, 0.76),
        (1.30, 0.57, 0.52, 0.70),
        (1.87, 0.54, 0.47, 0.64),
        (2.41, 0.52, 0.43, 0.59),
        (2.93, 0.49, 0.39, 0.54),
        (3.42, 0.46, 0.35, 0.49),
        (3.88, 0.44, 0.31, 0.45),
    ]
    for ti, (zb, th, rw, re) in enumerate(tier_specs):
        # Sculpted lotus-collar base + gleaming ivory-white octagonal shaft + warm carved frieze
        cyl_obj(f"WB_Collar_{ti}", (0.0, 0.0, zb + 0.045), rw + 0.022, 0.09, M["hh_ivory_warm"], vertices=8, rotation=(0, 0, math.pi / 8), parent=pg)
        cyl_obj(f"WB_Shaft_{ti}",  (0.0, 0.0, zb + th * 0.50), rw, th - 0.08, M["hh_ivory_white"], vertices=8, rotation=(0, 0, math.pi / 8), parent=pg)
        cyl_obj(f"WB_Dougong_{ti}", (0.0, 0.0, zb + th - 0.11), rw + 0.036, 0.075, M["hh_ivory_warm"], vertices=8, rotation=(0, 0, math.pi / 8), parent=pg)

        # Arched Liao-dynasty carved niches on 8 faces (alternating glowing warm & deep glazed PA glass!)
        face_dist = rw * math.cos(math.pi / 8.0) + 0.006
        for k in range(8):
            ang = (k / 8.0) * 2.0 * math.pi
            fx, fy = math.cos(ang) * face_dist, math.sin(ang) * face_dist
            w_w = rw * 0.24
            w_h = th * 0.40
            if (ti + k) % 3 == 0:
                wmat = M["window_lit_warm"]
            elif (ti + k) % 3 == 1:
                wmat = M["window_lit_soft"]
            else:
                wmat = M["pa_glass"]
            box_obj(f"WB_NicheFrame_{ti}_{k}", (fx, fy, zb + th * 0.45), (0.022, w_w + 0.036, w_h + 0.036), M["hh_ivory_warm"], bevel=0.005, rotation=(0, 0, ang), parent=pg)
            box_obj(f"WB_NicheWin_{ti}_{k}",   (fx * 1.015, fy * 1.015, zb + th * 0.45), (0.018, w_w, w_h), wmat, bevel=0.004, rotation=(0, 0, ang), parent=pg)

        # Upturned gleaming ivory-white eaves trimmed with golden ridge edge!
        eave_z = zb + th - 0.09
        build_oct_eave_tier(f"WB_EaveW_{ti}", eave_z, rw * 0.88, re, 0.145, M["hh_ivory_white"], pg, sides=8, flip_tip=0.048)
        build_oct_eave_tier(f"WB_EaveG_{ti}", eave_z + 0.018, rw * 0.90, re * 0.98, 0.032, M["hh_gold_roof"], pg, sides=8, flip_tip=0.045)

        # Subtle night uplight rings (Gold / Cyan / Magenta contract!)
        led_mat = M["cbd_led_gold"] if ti % 3 == 0 else (M["cbd_led_cyan"] if ti % 3 == 1 else M["cbd_led_magenta"])
        cyl_obj(f"WB_EaveLED_{ti}", (0.0, 0.0, eave_z - 0.010), rw + 0.042, 0.020, led_mat, vertices=8, rotation=(0, 0, math.pi / 8), parent=pg)

        # Golden corner bells hanging from octagonal upturned eave tips
        for k in range(8):
            ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
            ex, ey = math.cos(ang) * re, math.sin(ang) * re
            sphere_obj(f"WB_Tip_{ti}_{k}", (ex, ey, eave_z + 0.056), 0.020, M["hh_gold_bright"], subdivisions=2, parent=pg)

    # 3. Gleaming Golden Lotus Dome & Spire Finial (z = 4.32 .. 5.28)
    build_oct_eave_tier("WB_Summit_Roof", 4.32, 0.08, 0.40, 0.32, M["hh_gold_roof"], pg, sides=8, flip_tip=0.042)
    cyl_obj("WB_Spire_Lotus", (0.0, 0.0, 4.68), 0.14, 0.10, M["hh_gold_bright"], vertices=14, radius2=0.08, parent=pg)
    cyl_obj("WB_Spire_Rod",   (0.0, 0.0, 4.96), 0.036, 0.48, M["cbd_led_gold"], vertices=12, radius2=0.012, parent=pg)
    for ri, rz in enumerate((4.80, 4.89, 4.98, 5.07)):
        cyl_obj(f"WB_SpireRing_{ri}", (0.0, 0.0, rz), 0.075 - ri * 0.011, 0.026, M["cbd_led_gold"], vertices=14, parent=pg)
    sphere_obj("WB_Spire_Jewel", (0.0, 0.0, 5.22), 0.048, M["bamboo_crown"], subdivisions=2, parent=pg)
    cyl_obj("WB_Spire_Needle", (0.0, 0.0, 5.28), 0.010, 0.08, M["cbd_led_gold"], vertices=8, radius2=0.003, parent=pg)

    return pg


# ---------------------------------------------------------------------------
# Landmark #2: Dazhao Temple Golden-Roofed Hall (大召寺鎏金大殿)
# ---------------------------------------------------------------------------
def build_dazhao_temple_hall(root, M):
    # Centered at (0.26, 1.42, 0.0), footprint 1.54 x 1.46 -> y_max = 2.15 <= 2.45 (extra breathing room from viaduct!)
    tg = make_empty("Landmark_Dazhao_Temple", location=(0.26, 1.42, 0.0), parent=root)

    # 1. Stepped Tibetan-Mongolian Ceremonial Stone Terrace (z = 0..0.44)
    box_obj("DZ_Base_L1",  (0.0, 0.0, 0.08), (1.54, 1.46, 0.16), M["hh_stone_grey"], bevel=0.018, parent=tg)
    box_obj("DZ_Base_L2",  (0.0, 0.0, 0.26), (1.38, 1.30, 0.22), M["hh_ivory_white"], bevel=0.016, parent=tg)
    box_obj("DZ_Base_Trim", (0.0, 0.0, 0.39), (1.42, 1.34, 0.055), M["hh_vermilion"], bevel=0.010, parent=tg)
    # Front stone stairs with white balustrades
    for si in range(3):
        box_obj(f"DZ_Step_{si}", (0.0, -0.68 - si * 0.055, 0.30 - si * 0.08), (0.48, 0.095, 0.085), M["hh_ivory_white"], bevel=0.008, parent=tg)
    # Twin ceremonial gilded incense braziers flanking the stairs
    for sx in (-0.48, 0.48):
        cyl_obj(f"DZ_BrazierBase_{sx:.2f}", (sx, -0.58, 0.47), 0.058, 0.10, M["hh_stone_grey"], vertices=12, parent=tg)
        sphere_obj(f"DZ_BrazierPot_{sx:.2f}", (sx, -0.58, 0.56), (0.072, 0.072, 0.055), M["hh_gold_roof"], subdivisions=2, parent=tg)
        cyl_obj(f"DZ_BrazierTop_{sx:.2f}", (sx, -0.58, 0.62), 0.042, 0.045, M["cbd_led_gold"], vertices=10, parent=tg)

    # 2. Vermilion-and-White Tibetan-Mongolian Palace Hall (z = 0.42..1.66)
    # Lower vermilion sanctuary hall
    box_obj("DZ_Lower_Hall", (0.0, 0.02, 0.90), (1.16, 1.02, 0.96), M["hh_vermilion"], bevel=0.018, parent=tg)
    # Iconic whitewashed Tibetan upper frieze & cobalt-blue decorative band
    box_obj("DZ_White_Band",  (0.0, 0.02, 1.44), (1.18, 1.04, 0.24), M["hh_ivory_white"], bevel=0.014, parent=tg)
    box_obj("DZ_Cobalt_Band", (0.0, 0.02, 1.58), (1.22, 1.08, 0.11), M["hh_cobalt"], bevel=0.012, parent=tg)
    # Decorative gold studs along cobalt Tibetan frieze
    for gx in (-0.48, -0.24, 0.0, 0.24, 0.48):
        sphere_obj(f"DZ_StudF_{gx:.2f}", (gx, -0.535, 1.58), 0.024, M["hh_gold_bright"], subdivisions=2, parent=tg)
        sphere_obj(f"DZ_StudB_{gx:.2f}", (gx,  0.575, 1.58), 0.024, M["hh_gold_bright"], subdivisions=2, parent=tg)

    # Front vermilion colonnade pillars + glowing ceremonial hall portal + glazed clerestory windows
    for cx in (-0.52, -0.22, 0.22, 0.52):
        cyl_obj(f"DZ_ColF_{cx:.2f}", (cx, -0.54, 0.94), 0.036, 1.02, M["hh_vermilion"], vertices=12, parent=tg)
        cyl_obj(f"DZ_ColCap_{cx:.2f}", (cx, -0.54, 1.42), 0.052, 0.06, M["hh_gold_roof"], vertices=12, parent=tg)
    box_obj("DZ_Portal_Frame", (0.0, -0.495, 0.84), (0.36, 0.042, 0.68), M["hh_gold_roof"], bevel=0.008, parent=tg)
    box_obj("DZ_Portal_Glow",  (0.0, -0.510, 0.84), (0.28, 0.024, 0.56), M["window_lit_warm"], bevel=0.004, parent=tg)
    # Flanking temple lattice windows + side/back 360° windows (including Mat_Bamboo_Glass!)
    for wx in (-0.37, 0.37):
        box_obj(f"DZ_WinF_{wx:.2f}", (wx, -0.495, 0.96), (0.18, 0.036, 0.34), M["window_lit_soft"], bevel=0.006, parent=tg)
    for tag, loc, dims in (
        ("R1", ( 0.59, -0.18, 0.96), (0.032, 0.24, 0.34)),
        ("R2", ( 0.59,  0.22, 0.96), (0.032, 0.24, 0.34)),
        ("L1", (-0.59,  0.02, 0.96), (0.032, 0.32, 0.34)),
        ("B1", (-0.28,  0.54, 0.96), (0.24, 0.032, 0.34)),
        ("B2", ( 0.28,  0.54, 0.96), (0.24, 0.032, 0.34)),
    ):
        box_obj(f"DZ_SideWin_{tag}", loc, dims, M["window_lit_soft"] if tag != "R1" else M["bamboo_glass"], bevel=0.006, parent=tg)
    # Golden Temple Plaque: 大召寺
    sign_box("Sign_Dazhao", (0.0, -0.56, 1.38), (0.42, 0.052, 0.16), M["hh_temple_sign"], M["hh_gold_bright"], face_axis="y", parent=tg)

    # 3. Gleaming Gilded-Gold Double-Eave Upturned Roof & Golden Dharma Wheel Finial (z = 1.62 .. 3.28)!
    # Lower gilded eave tier
    e1 = build_oct_eave_tier("DZ_GoldEave_L1", 1.62, 0.62, 0.94, 0.30, M["hh_gold_roof"], tg, sides=4, flip_tip=0.075)
    e1.location = (0.0, 0.02, 0.0)
    # Upper white-and-vermilion lantern clerestory story (z = 1.90..2.42)
    box_obj("DZ_Upper_Story", (0.0, 0.02, 2.16), (0.82, 0.72, 0.50), M["hh_ivory_white"], bevel=0.014, parent=tg)
    box_obj("DZ_Upper_Trim",  (0.0, 0.02, 2.38), (0.86, 0.76, 0.09), M["hh_vermilion"], bevel=0.010, parent=tg)
    for tag, loc, dims in (
        ("F", (0.0, -0.35, 2.14), (0.50, 0.030, 0.28)),
        ("B", (0.0,  0.39, 2.14), (0.50, 0.030, 0.28)),
        ("R", ( 0.42, 0.02, 2.14), (0.030, 0.42, 0.28)),
        ("L", (-0.42, 0.02, 2.14), (0.030, 0.42, 0.28)),
    ):
        box_obj(f"DZ_Clerestory_{tag}", loc, dims, M["window_lit_warm"], bevel=0.004, parent=tg)

    # Upper gilded double-eave crown roof
    e2 = build_oct_eave_tier("DZ_GoldEave_L2", 2.40, 0.44, 0.78, 0.32, M["hh_gold_roof"], tg, sides=4, flip_tip=0.080)
    e2.location = (0.0, 0.02, 0.0)
    # Steep gleaming gilded hip-and-gable roof crest
    box_obj("DZ_RoofSlope_F", (0.0, -0.14, 2.82), (0.76, 0.38, 0.068), M["hh_gold_roof"], bevel=0.012, rotation=(math.radians(34), 0, 0), parent=tg)
    box_obj("DZ_RoofSlope_B", (0.0,  0.18, 2.82), (0.76, 0.38, 0.068), M["hh_gold_roof"], bevel=0.012, rotation=(math.radians(-34), 0, 0), parent=tg)
    box_obj("DZ_RoofCore",    (0.0,  0.02, 2.78), (0.62, 0.28, 0.24), M["hh_vermilion"], bevel=0.010, parent=tg)
    box_obj("DZ_GoldRidge",   (0.0,  0.02, 2.96), (0.82, 0.088, 0.095), M["hh_gold_bright"], bevel=0.014, parent=tg)
    # Ornate upturned gilded ridge finials at both ends
    for sx in (-0.40, 0.40):
        box_obj(f"DZ_RidgeDragon_{sx:.2f}", (sx, 0.02, 3.06), (0.075, 0.075, 0.14), M["cbd_led_gold"], bevel=0.010, parent=tg)

    # Iconic Gleaming Golden Dharma Wheel (法轮) + Twin Kneeling Deer Silhouettes on central ridge (z = 3.04..3.36)!
    cyl_obj("DZ_Wheel_Pedestal", (0.0, 0.02, 3.04), 0.075, 0.07, M["hh_vermilion"], vertices=12, parent=tg)
    # Sculpted open-ring golden Dharma Wheel facing hero camera (-Y)
    bm_w = bmesh.new()
    segs = 18
    r_maj, r_min = 0.130, 0.026
    rings = []
    for i in range(segs):
        a = (i / segs) * 2.0 * math.pi
        ring = []
        for j in range(8):
            b = (j / 8.0) * 2.0 * math.pi
            rr = r_maj + math.cos(b) * r_min
            ring.append(bm_w.verts.new((math.cos(a) * rr, 0.02 + math.sin(b) * r_min, 3.20 + math.sin(a) * rr)))
        rings.append(ring)
    for i in range(segs):
        i2 = (i + 1) % segs
        for j in range(8):
            j2 = (j + 1) % 8
            bm_w.faces.new([rings[i][j], rings[i2][j], rings[i2][j2], rings[i][j2]])
    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
    create_mesh_object("DZ_Dharma_Wheel", bm_w, M["hh_gold_bright"], parent=tg, smooth=True)
    # Wheel spokes & jewel hub
    for sp in range(4):
        cyl_obj(f"DZ_WheelSpoke_{sp}", (0.0, 0.02, 3.20), 0.012, 0.24, M["cbd_led_gold"], vertices=6, rotation=(0, sp * math.pi / 4.0, 0), parent=tg)
    sphere_obj("DZ_WheelHub", (0.0, 0.02, 3.20), 0.038, M["hh_vermilion"], subdivisions=2, parent=tg)
    # Twin kneeling golden deer flanking the Dharma Wheel
    for sx in (-0.23, 0.23):
        box_obj(f"DZ_DeerBody_{sx:.2f}", (sx, 0.02, 3.05), (0.095, 0.046, 0.060), M["hh_gold_bright"], bevel=0.012, parent=tg)
        cyl_obj(f"DZ_DeerNeck_{sx:.2f}", (sx - (0.032 if sx > 0 else -0.032), 0.02, 3.12), 0.018, 0.082, M["hh_gold_bright"], vertices=8, parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Hero Street Building: Saishang Old Street Shaomai & Milk-Tea House (塞上老街)
# ---------------------------------------------------------------------------
def build_saishang_teahouse(root, M):
    # Centered at (-0.32, -0.20, 0.0), W = 2.12, D = 1.08 -> front wall y = -0.74, back wall y = +0.34
    # Strictly keeps all outdoor tables, awnings, stools & lanterns at y_world >= -1.08 (>= -1.12)!
    hg = make_empty("Hero_Saishang_Teahouse", location=(-0.32, -0.20, 0.0), parent=root)
    W, D = 2.12, 1.08
    H_g, H_u = 0.78, 0.88

    # 1. Ground Floor: Warm Ochre Sandstone & Cobalt-Blue Mongolian Corner Teahouse
    box_obj("HH_Ground_Core", (0.0, 0.06, H_g / 2.0), (W - 0.08, D - 0.14, H_g), M["hh_ochre_wall"], bevel=0.018, parent=hg)
    box_obj("HH_Ground_Plinth", (0.0, 0.0, 0.08), (W + 0.04, D + 0.04, 0.16), M["hh_stone_grey"], bevel=0.014, parent=hg)
    # Cobalt-blue corner & front pilasters
    for idx, px in enumerate((-0.98, -0.34, 0.34, 0.98)):
        box_obj(f"HH_Pillar_{idx}", (px, -D / 2.0 + 0.04, H_g / 2.0), (0.11, 0.12, H_g), M["hh_cobalt"], bevel=0.012, parent=hg)
        box_obj(f"HH_PillarGold_{idx}", (px, -D / 2.0 + 0.02, H_g - 0.08), (0.13, 0.13, 0.06), M["hh_gold_roof"], bevel=0.008, parent=hg)

    # Yurt-inspired pointed arched central doorway + warm glowing flanking shop windows!
    box_obj("HH_Door_Frame", (0.0, -D / 2.0 + 0.05, 0.38), (0.44, 0.05, 0.64), M["hh_cobalt"], bevel=0.012, parent=hg)
    box_obj("HH_Door_ArchTop", (0.0, -D / 2.0 + 0.04, 0.68), (0.34, 0.06, 0.14), M["hh_gold_roof"], bevel=0.014, parent=hg)
    box_obj("HH_Door_Glow",  (0.0, -D / 2.0 + 0.035, 0.36), (0.32, 0.03, 0.56), M["podium_glass"], bevel=0.006, parent=hg)
    box_obj("HH_Win_L", (-0.66, -D / 2.0 + 0.06, 0.42), (0.50, 0.04, 0.48), M["shop_interior"], bevel=0.006, parent=hg)
    box_obj("HH_Win_R", ( 0.66, -D / 2.0 + 0.06, 0.42), (0.50, 0.04, 0.48), M["shop_interior"], bevel=0.006, parent=hg)

    # Cobalt-and-cream striped Mongolian teahouse awning (y_world outer = -0.94 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["hh_cobalt"] if si % 2 == 0 else M["hh_ivory_white"]
        box_obj(f"HH_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.08), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Outdoor Wooden Tables with Bamboo Shaomai Steamers & Copper Milk-Tea Kettles (y_world = -0.90 >= -1.12!)
    for idx, tx in enumerate((-0.62, 0.42)):
        ty = -D / 2.0 - 0.16  # y_local = -0.70 -> y_world = -0.90
        box_obj(f"HH_TableTop_{idx}", (tx, ty, 0.20), (0.24, 0.18, 0.026), M["hh_ochre_deep"], bevel=0.006, parent=hg)
        cyl_obj(f"HH_TablePed_{idx}", (tx, ty, 0.10), 0.032, 0.18, M["wood_dark"], vertices=10, parent=hg)
        # Bamboo shaomai steamer basket + gleaming copper Mongolian milk-tea kettle!
        cyl_obj(f"HH_Steamer_{idx}", (tx - 0.045, ty, 0.232), 0.040, 0.040, M["hh_bamboo_steamer"], vertices=14, parent=hg)
        cyl_obj(f"HH_Kettle_{idx}",  (tx + 0.050, ty, 0.238), 0.026, 0.054, M["hh_copper"], vertices=12, radius2=0.018, parent=hg)
        for dx, smat in ((-0.155, M["hh_cobalt"]), (0.155, M["hh_vermilion"])):
            cyl_obj(f"HH_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # 2. Upper Floor: Ochre-and-Cobalt Mongolian Cloud-Scroll Cornice & Glowing Windows
    z_u = H_g + H_u / 2.0
    box_obj("HH_Upper_Core", (0.0, 0.04, z_u), (W, D - 0.08, H_u), M["hh_ochre_wall"], bevel=0.018, parent=hg)
    # Bold cobalt-blue & ivory cloud-scroll cornice bands (回纹云纹!)
    box_obj("HH_Mid_Cornice",  (0.0, 0.0, H_g + 0.035), (W + 0.08, D + 0.06, 0.075), M["hh_cobalt"], bevel=0.012, parent=hg)
    box_obj("HH_Top_Cornice",  (0.0, 0.0, H_g + H_u + 0.03), (W + 0.10, D + 0.08, 0.095), M["hh_cobalt"], bevel=0.014, parent=hg)
    # Crisp ivory-white cloud-scroll blocks repeating along top cobalt fascia
    for ci in range(9):
        cx = -0.92 + ci * 0.23
        box_obj(f"HH_CloudF_{ci}", (cx, -D / 2.0 - 0.042, H_g + H_u + 0.03), (0.13, 0.026, 0.045), M["hh_ivory_white"], bevel=0.005, parent=hg)
        box_obj(f"HH_CloudB_{ci}", (cx,  D / 2.0 + 0.042, H_g + H_u + 0.03), (0.13, 0.026, 0.045), M["hh_ivory_white"], bevel=0.005, parent=hg)

    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"HH_UpWinF_{bi}", (bx, -D / 2.0 + 0.012, z_u + 0.03), (0.48, 0.042, 0.50), M["hh_cobalt"], bevel=0.008, parent=hg)
        box_obj(f"HH_UpWinG_{bi}", (bx, -D / 2.0 - 0.002, z_u + 0.03), (0.38, 0.024, 0.40), wmat, bevel=0.004, parent=hg)
        box_obj(f"HH_UpArch_{bi}", (bx, -D / 2.0 - 0.008, z_u + 0.24), (0.30, 0.032, 0.075), M["hh_gold_roof"], bevel=0.008, parent=hg)
        box_obj(f"HH_UpMullV_{bi}", (bx, -D / 2.0 - 0.012, z_u + 0.03), (0.020, 0.014, 0.40), M["hh_cobalt"], bevel=0.003, parent=hg)

    # Right Side Elevation (facing Road B)
    box_obj("HH_SideWin_U", (W / 2.0 + 0.010, 0.04, z_u + 0.03), (0.036, 0.46, 0.48), M["hh_cobalt"], bevel=0.008, parent=hg)
    box_obj("HH_SideGl_U",  (W / 2.0 + 0.018, 0.04, z_u + 0.03), (0.022, 0.36, 0.38), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("HH_SideWin_G", (W / 2.0 - 0.03, 0.06, 0.40), (0.04, 0.44, 0.46), M["podium_glass"], bevel=0.006, parent=hg)

    # 3. Pitched Steppe Slate-Blue Roof + Central Yurt-Crested Pediment Gable!
    z_r = H_g + H_u + 0.06
    box_obj("HH_Roof_SlopeF", (0.0, -0.25, z_r + 0.18), (W + 0.08, 0.62, 0.072), M["hh_slate_blue"], bevel=0.014, rotation=(math.radians(26), 0, 0), parent=hg)
    box_obj("HH_Roof_SlopeB", (0.0,  0.25, z_r + 0.18), (W + 0.08, 0.62, 0.072), M["hh_slate_blue"], bevel=0.014, rotation=(math.radians(-26), 0, 0), parent=hg)
    box_obj("HH_Roof_Core",   (0.0,  0.00, z_r + 0.14), (W - 0.10, 0.56, 0.24), M["hh_ochre_wall"], bevel=0.010, parent=hg)
    box_obj("HH_Roof_Ridge",  (0.0,  0.00, z_r + 0.33), (W + 0.08, 0.085, 0.080), M["hh_cobalt"], bevel=0.012, parent=hg)
    # Central decorative Mongolian crown parapet + golden yurt-finial orb
    box_obj("HH_Crest_Base",  (0.0, -D / 2.0 - 0.01, z_r + 0.16), (0.76, 0.095, 0.26), M["hh_ivory_white"], bevel=0.012, parent=hg)
    box_obj("HH_Crest_Blue",  (0.0, -D / 2.0 - 0.01, z_r + 0.28), (0.56, 0.105, 0.085), M["hh_cobalt"], bevel=0.010, parent=hg)
    sphere_obj("HH_Crest_Orb", (0.0, -D / 2.0 - 0.01, z_r + 0.38), 0.055, M["hh_gold_bright"], subdivisions=2, parent=hg)

    # 4. Crisp Non-Mirrored Chinese Signboards (ALL via sign_box!)
    # (a) Main Fascia: 草原烧麦
    sign_box("Sign_HH_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.06), (1.16, 0.068, 0.32), M["hh_main_sign"], M["hh_gold_roof"], face_axis="y", parent=hg)
    # (b) Left Vertical Sign: 塞上老街
    sign_box("Sign_HH_Vert", (-W / 2.0 - 0.20, -D / 2.0 + 0.06, H_g + 0.44), (0.28, 0.075, 0.72), M["hh_vert_sign"], M["hh_gold_roof"], face_axis="y", parent=hg)
    for bz in (H_g + 0.22, H_g + 0.66):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.03, -D / 2.0 + 0.06, bz), (0.14, 0.030, 0.030), M["hh_cobalt"], bevel=0.004, parent=hg)
    # (c) Upper Right Corner Plaque: 青城
    sign_box("Sign_HH_Cyan", (W / 2.0 + 0.32, -0.44, H_g + 0.68), (0.48, 0.068, 0.24), M["hh_cyan_sign"], M["hh_cobalt"], face_axis="y", parent=hg)
    for bz in (H_g + 0.61, H_g + 0.75):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.05, -0.44, bz), (0.12, 0.026, 0.026), M["hh_cobalt"], bevel=0.004, parent=hg)
    # (d) Side Street Plaque facing Road B: 咸奶茶
    sign_box("Sign_HH_Side", (W / 2.0 + 0.055, 0.14, H_g + 0.06), (0.068, 0.64, 0.25), M["hh_side_sign"], M["hh_gold_roof"], face_axis="x", parent=hg)

    # 5. Complete 360° Back Elevation (Windows, Arched Back Door, 大盛魁 Plaque & AC Units)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"HH_BackWinF_{bx:.2f}", (bx, D / 2.0 + 0.010, z_u + 0.04), (0.34, 0.036, 0.38), M["hh_cobalt"], bevel=0.006, parent=hg)
        box_obj(f"HH_BackWinG_{bx:.2f}", (bx, D / 2.0 + 0.020, z_u + 0.04), (0.26, 0.022, 0.30), M["window_lit_soft"], bevel=0.004, parent=hg)
    box_obj("HH_Back_Door", (0.0, D / 2.0 + 0.02, 0.36), (0.38, 0.04, 0.62), M["hh_cobalt"], bevel=0.008, parent=hg)
    sign_box("Sign_HH_Back", (0.28, D / 2.0 + 0.06, 0.80), (0.64, 0.064, 0.24), M["hh_back_sign"], M["hh_gold_roof"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"HH_Back_AC_{idx}", (ax, D / 2.0 + 0.09, 0.44), (0.24, 0.15, 0.18), M["ac_white"], bevel=0.014, parent=hg)
        cyl_obj(f"HH_Back_ACFan_{idx}", (ax, D / 2.0 + 0.17, 0.44), 0.060, 0.02, M["metal_dark"], vertices=12, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Swaying Crimson-Gold Lanterns (Anim_Lantern_0..3) at y_world = -0.88 (>= -1.12!)
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.068, 0.068, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.022, M["hh_gold_bright"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.022, M["hh_gold_bright"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Slender White-Barked Grassland Birch Tree (白桦树) Builder
# ---------------------------------------------------------------------------
def build_grassland_birch(name, location, scale, M, parent, seed=1):
    """Slender white-barked Inner Mongolian Birch (白桦) with charcoal lenticel bands & sunlit crown."""
    tg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit",  (0.0, 0.0, 0.032), (0.48 * scale, 0.48 * scale, 0.064), M["planter_stone"], bevel=0.012, parent=tg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.042), (0.36 * scale, 0.36 * scale, 0.052), M["soil_dark"], bevel=0.006, parent=tg)

    # Twin graceful slender white-barked trunks
    trunks = [
        ((0.0, 0.0), 1.18 * scale, 0.052 * scale, (0.05 * scale, -0.03 * scale)),
        ((-0.09 * scale, 0.06 * scale), 0.96 * scale, 0.038 * scale, (-0.15 * scale, 0.11 * scale)),
    ]
    for ti, ((bx, by), th, rad, (tx, ty)) in enumerate(trunks):
        pts = [(bx, by, 0.02), ((bx + tx) * 0.45, (by + ty) * 0.45, th * 0.50), (tx, ty, th)]
        tube_curve(f"{name}_Trunk_{ti}", pts, rad, M["birch_bark"], parent=tg, bevel_res=4, radii=[1.1, 0.9, 0.68])
        # Signature charcoal-black horizontal birch bark bands!
        for rk in (0.22, 0.42, 0.62, 0.80):
            rx = bx + (tx - bx) * rk
            ry = by + (ty - by) * rk
            cyl_obj(f"{name}_Ring_{ti}_{rk:.2f}", (rx, ry, th * rk), rad * 1.04, 0.022 * scale, M["birch_ring"], vertices=10, parent=tg)

    canopy_mats = [M["birch_leaf"], M["birch_leaf_gold"], M["poplar_gold"]]
    puffs = [
        ( 0.04, -0.02, 1.38, 0.34), (-0.22,  0.14, 1.18, 0.28), ( 0.26, -0.10, 1.24, 0.27),
        (-0.08, -0.18, 1.22, 0.25), ( 0.10,  0.22, 1.26, 0.26), ( 0.02,  0.02, 1.62, 0.26),
    ]
    for ci, (cx, cy, cz, r) in enumerate(puffs):
        sphere_obj(f"{name}_Canopy_{ci}", (cx * scale, cy * scale, cz * scale), (r * scale * 1.06, r * scale * 1.02, r * scale * 0.92), canopy_mats[ci % len(canopy_mats)], subdivisions=2, parent=tg)
    return tg


# ---------------------------------------------------------------------------
# Hohhot Street Features: Right Mongolian Shelter, '青城' Totem, Vending & Birch/Poplar Trees
# ---------------------------------------------------------------------------
def build_hohhot_street_features(root, M):
    fg = make_empty("Hohhot_Street_Features", parent=root)

    # 1. Mongolian Cloud-Scroll Blue-White Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B!
    shg = make_empty("HH_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.010, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["hh_cobalt"], vertices=12, parent=shg)
    # Upturned cobalt-blue & white Mongolian cloud-scroll canopy
    box_obj("Shelter_Canopy",    (0.0, -0.01, 0.89), (1.44, 0.62, 0.058), M["hh_cobalt"], bevel=0.016, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_WhiteBand", (0.0,  0.27, 0.89), (1.44, 0.055, 0.070), M["hh_ivory_white"], bevel=0.010, parent=shg)
    for ci in range(5):
        box_obj(f"Shelter_Scroll_{ci}", (-0.52 + ci * 0.26, 0.30, 0.89), (0.12, 0.022, 0.036), M["hh_gold_roof"], bevel=0.004, parent=shg)
    # Illuminated Transit Map Box
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["hh_cobalt"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Warm timber bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["hh_ochre_wall"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["hh_cobalt"], bevel=0.005, parent=shg)

    # 2. Hohhot Metro Prairie-Sky-Blue Totem ('青城') at (-2.12, -0.94)
    mg = make_empty("HH_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metal_light"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["hh_sky_blue"], face_axis="y", parent=mg)

    # 3. Street Dairy & Beverage Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["hh_ivory_white"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["hh_sky_blue"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Slender White-Barked Grassland Birch (白桦) & Autumn Golden Poplar Trees!
    build_grassland_birch("Tree_HH_Birch_Boulevard", (-2.55, -3.35, 0.0), 0.98, M, fg, seed=4711)
    build_grassland_birch("Tree_HH_Birch_WestPlaza", (-3.46, -0.45, 0.0), 0.94, M, fg, seed=4712)
    poplar_mats = [M["poplar_gold"], M["poplar_amber"], M["birch_leaf_gold"]]
    build_tree_generic("Tree_HH_Poplar_FrontR", (3.44, -3.32, 0.0), 0.84, M["tree_bark"], poplar_mats, M, fg, seed=4713, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_hohhot_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_hohhot_textures()
    M = create_hohhot_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=471, bush_accent_mat=M["poplar_gold"])
    build_wanbu_white_pagoda(root, M)
    build_dazhao_temple_hall(root, M)
    build_saishang_teahouse(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["hh_sky_blue"],
        portal_accent_mat=M["hh_metro_crimson"],
        flower_mats=[M["poplar_gold"], M["hh_sky_blue"], M["hh_ivory_white"]],
        seed=472,
    )
    # Add signature Hohhot crimson lower trim accent along train cars!
    train_root = bpy.data.objects.get("Anim_Train")
    if train_root is not None:
        for ci in range(3):
            car = bpy.data.objects.get(f"Train_Car_{ci}")
            if car is not None:
                box_obj(f"Train_CrimsonAccent_{ci}", (0.0, 0.0, 0.138), (1.572, 0.556, 0.032), M["hh_metro_crimson"], bevel=0.005, parent=car)

    build_hohhot_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["hh_cobalt"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Hohhot Vehicles:
    #   - Vibrant Emerald-and-Silver Hohhot Taxi
    #   - Crisp White-and-Blue Grassland Milk-Express Van
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["hh_taxi_emerald"], M["hh_taxi_silver"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["hh_van_white"],    M["hh_van_blue"],    M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.02, 5.90), loc2=(1.55, 2.48, 4.55))

    setup_studio_and_export(
        root,
        city_slug="hohhot",
        opts=opts,
        sky_top="#6aaee8",
        sky_mid="#c8e4f8",
        sky_bot="#f2eee6",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_hohhot_diorama()
