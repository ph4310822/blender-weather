"""Shaoxing (绍兴) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Dashan Pagoda (绍兴大善塔) — iconic 7-story hexagonal Ming/Liang warm ochre-and-grey brick
                ancient pagoda (z = 0..5.36) rising above a carved Jiangnan bluestone canal terrace with
                upturned dark-slate hexagonal eaves, recessed glowing arched niches, and bronze-gilded finial
  - Back-Right: Yuewangtai Pavilion & Canal Wupeng Boat Bridge (越王台与水乡石拱桥乌篷船) — classical Song-style
                white-wall dark-tile water-town pavilion (z ≈ 3.12, y_max <= 2.45) beside a sculpted semicircular
                stone moon-arch canal bridge with a miniature black-canopy Wupeng wooden boat (乌篷船) floating
                on jade canal water
  - Front-Ctr:  Lu Xun Native Place Xianheng Tavern (咸亨酒店黄酒茴香豆水乡铺) — white-wall stepped horse-head
                gable (马头墙) & dark-timber Jiangnan corner tavern with stacked clay Shaoxing Huadiao yellow-wine
                jars (花雕酒坛), warm glowing counter, wooden stools & wine bowls (y >= -1.12), crisp Chinese signs
                (咸亨酒店 / 绍兴黄酒 / 鲁迅故里 / 会稽 / 三味书屋), 360° back facade & 4 red silk lanterns
  - Elevated:   Shaoxing Metro crimson-and-silver stripe elevated train + osmanthus & plum viaduct planters
  - Street:     Shaoxing Metro crimson '越轨' totem, Jiangnan white-wall dark-tile shelter on LEFT (-2.25, -3.25),
                weeping Jiangnan Willow & fragrant Osmanthus trees, turquoise-and-silver Shaoxing taxi & warm
                amber yellow-wine delivery van

Outputs:
  models/shaoxing.blend, models/shaoxing.glb, models/shaoxing_preview.png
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
# Procedural Textures & Native CoreText Shaoxing Signage
# ---------------------------------------------------------------------------
def generate_shaoxing_textures():
    textures = generate_common_textures(seed=575, sidewalk_tint=(0.79, 0.80, 0.81))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 咸亨酒店
    textures["sx_main_sign"] = make_cjk_sign_image(
        "Tex_SX_Main_Sign",
        "咸亨酒店",
        bg_hex="#231918",
        fg_hex="#f7d87c",
        border_hex="#c89438",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Vertical Sign (Mat_PA_Sign): 绍兴黄酒
    textures["sx_vert_sign"] = make_cjk_sign_image(
        "Tex_SX_Vert_Sign",
        "绍兴黄酒",
        bg_hex="#821820",
        fg_hex="#ffe38a",
        border_hex="#e6b042",
        width=192,
        height=512,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Corner Sign (Mat_Neon_Cyan): 会稽
    textures["sx_cyan_sign"] = make_cjk_sign_image(
        "Tex_SX_Cyan_Sign",
        "会稽",
        bg_hex="#18474c",
        fg_hex="#ffe89c",
        border_hex="#58c2c4",
        width=320,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 鲁迅故里
    textures["sx_side_sign"] = make_cjk_sign_image(
        "Tex_SX_Side_Sign",
        "鲁迅故里",
        bg_hex="#283546",
        fg_hex="#f7efd8",
        border_hex="#c49c54",
        width=480,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 三味书屋
    textures["sx_back_sign"] = make_cjk_sign_image(
        "Tex_SX_Back_Sign",
        "三味书屋",
        bg_hex="#3c2638",
        fg_hex="#f7e8c6",
        border_hex="#c89b56",
        width=480,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Yuewangtai Pavilion Plaque: 越王台
    textures["sx_pavilion_sign"] = make_cjk_sign_image(
        "Tex_SX_Pavilion_Sign",
        "越王台",
        bg_hex="#222a34",
        fg_hex="#f7d678",
        border_hex="#d4a038",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 7. Shaoxing Metro Crimson Totem (Mat_Metro_Logo): 越轨
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_SX_Metro",
        "越轨",
        bg_hex="#a61c28",
        fg_hex="#ffffff",
        border_hex="#f5f5f7",
    )
    return textures


def create_shaoxing_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#b58c64", soil_dark_hex="#524a44", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.16

    M.update({
        # Jiangnan Water-Town Architectural Palette
        "sx_white_wall": make_mat("Mat_SX_White_Wall", hex_col("#f4f1ea"), roughness=0.66, specular=0.16),
        "sx_bluestone": make_mat("Mat_SX_Bluestone", hex_col("#8a9199"), roughness=0.72, specular=0.18),
        "sx_bluestone_dark": make_mat("Mat_SX_Bluestone_Dark", hex_col("#5a626b"), roughness=0.76, specular=0.16),
        "sx_slate_tile": make_mat("Mat_SX_Slate_Tile", hex_col("#2f3742"), roughness=0.58, specular=0.24),
        "sx_timber": make_mat("Mat_SX_Timber", hex_col("#4b2e20"), roughness=0.64, specular=0.18),
        "sx_timber_warm": make_mat("Mat_SX_Timber_Warm", hex_col("#6e4328"), roughness=0.58, specular=0.20),
        "sx_pagoda_ochre": make_mat("Mat_SX_Pagoda_Ochre", hex_col("#cfa573"), roughness=0.70, specular=0.16),
        "sx_pagoda_brick": make_mat("Mat_SX_Pagoda_Brick", hex_col("#6e7278"), roughness=0.76, specular=0.14),
        "sx_bronze": make_mat("Mat_SX_Bronze", hex_col("#9c7834"), roughness=0.34, metallic=0.62),

        # Canal Water & Wupeng Boat
        "sx_canal_water": make_mat("Mat_SX_Canal_Water", hex_col("#2a8f82"), roughness=0.12, metallic=0.08, specular=0.82, coat=0.62),
        "sx_wupeng_black": make_mat("Mat_SX_Wupeng_Black", hex_col("#1d2026"), roughness=0.62, specular=0.22),
        "sx_boat_wood": make_mat("Mat_SX_Boat_Wood", hex_col("#754828"), roughness=0.58),

        # Yellow Wine Jars & Fennel Beans
        "sx_wine_clay": make_mat("Mat_SX_Wine_Clay", hex_col("#9c5832"), roughness=0.64),
        "sx_wine_seal": make_mat("Mat_SX_Wine_Seal", hex_col("#b8222a"), roughness=0.46),
        "sx_gold_trim": make_mat("Mat_SX_Gold_Trim", hex_col("#e0b246"), roughness=0.36, metallic=0.48),
        "sx_fennel_green": make_mat("Mat_SX_Fennel_Green", hex_col("#6da042"), roughness=0.56),

        # Signage (WebGL emissive contract)
        "sx_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#231918"), roughness=0.24, emission_strength=em_sign, image=textures["sx_main_sign"], image_emission=True),
        "sx_vert_sign": make_mat("Mat_PA_Sign", hex_col("#821820"), roughness=0.24, emission_strength=em_sign * 1.05, image=textures["sx_vert_sign"], image_emission=True),
        "sx_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#18474c"), roughness=0.24, emission_strength=em_sign * 1.05, image=textures["sx_cyan_sign"], image_emission=True),
        "sx_side_sign": make_mat("Mat_Neon_Pink", hex_col("#283546"), roughness=0.24, emission_strength=em_sign, image=textures["sx_side_sign"], image_emission=True),
        "sx_back_sign": make_mat("Mat_Neon_Purple", hex_col("#3c2638"), roughness=0.24, emission_strength=em_sign, image=textures["sx_back_sign"], image_emission=True),
        "sx_pavilion_sign": make_mat("Mat_SX_Pavilion_Sign", hex_col("#222a34"), roughness=0.26, emission_strength=em_sign * 0.85, image=textures["sx_pavilion_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#a61c28"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Shaoxing Transit & Vehicles
        "sx_metro_crimson": make_mat("Mat_SX_Metro_Crimson", hex_col("#a81c28"), roughness=0.24, metallic=0.16, coat=0.46),
        "sx_taxi_teal": make_mat("Mat_SX_Taxi_Teal", hex_col("#189a9c"), roughness=0.22, coat=0.56),
        "sx_taxi_silver": make_mat("Mat_SX_Taxi_Silver", hex_col("#e4e9ef"), roughness=0.24, metallic=0.42, coat=0.50),
        "sx_van_amber": make_mat("Mat_SX_Van_Amber", hex_col("#d48224"), roughness=0.26, coat=0.48),
        "sx_van_cream": make_mat("Mat_SX_Van_Cream", hex_col("#f5ead6"), roughness=0.30, coat=0.40),

        # Jiangnan Flora: Weeping Willow & Fragrant Osmanthus
        "willow_light": make_mat("Mat_SX_Willow_Light", hex_col("#5eb854"), roughness=0.62),
        "willow_deep": make_mat("Mat_SX_Willow_Deep", hex_col("#3a8f42"), roughness=0.64),
        "osmanthus_gold": make_mat("Mat_SX_Osmanthus_Gold", hex_col("#f2b632"), roughness=0.48),
        "plum_blossom": make_mat("Mat_SX_Plum_Blossom", hex_col("#e6688a"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Geometry Helper: Sculpted Hexagonal Upturned Eave Roof Tier
# ---------------------------------------------------------------------------
def build_hex_eave_tier(name, z_base, r_inner, r_outer, height, mat, parent, sides=6, flip_tip=0.055):
    """Build a sculpted hexagonal upturned-eave pagoda roof tier with crisp corner ridges."""
    bm = bmesh.new()
    v_top = []
    v_mid = []
    v_bot = []
    r_mid = r_inner + (r_outer - r_inner) * 0.62
    for k in range(sides):
        ang = (k / sides) * 2.0 * math.pi + math.pi / sides
        ca, sa = math.cos(ang), math.sin(ang)
        v_top.append(bm.verts.new((ca * r_inner, sa * r_inner, z_base + height)))
        v_mid.append(bm.verts.new((ca * r_mid, sa * r_mid, z_base + height * 0.24)))
        v_bot.append(bm.verts.new((ca * r_outer, sa * r_outer, z_base + flip_tip)))
    bm.verts.ensure_lookup_table()
    # Top cap & bottom skirt
    bm.faces.new(v_top)
    bm.faces.new(list(reversed(v_bot)))
    for k in range(sides):
        k2 = (k + 1) % sides
        bm.faces.new([v_top[k], v_mid[k], v_mid[k2], v_top[k2]])
        bm.faces.new([v_mid[k], v_bot[k], v_bot[k2], v_mid[k2]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


# ---------------------------------------------------------------------------
# Landmark #1: Dashan Pagoda (绍兴大善塔 — 7-Story Hexagonal Ancient Pagoda)
# ---------------------------------------------------------------------------
def build_dashan_pagoda(root, M):
    # Centered at (-2.42, 1.05, 0.0), base 1.66 x 1.66 -> y_max = 1.88 <= 2.45!
    pg = make_empty("Landmark_Dashan_Pagoda", location=(-2.42, 1.05, 0.0), parent=root)

    # 1. Carved Jiangnan Bluestone Canal Terrace & Reflection Strip (z = 0..0.38)
    box_obj("DS_Terrace_Bot", (0.0, 0.0, 0.09), (1.66, 1.66, 0.18), M["sx_bluestone_dark"], bevel=0.020, parent=pg)
    box_obj("DS_Terrace_Top", (0.0, 0.0, 0.26), (1.52, 1.52, 0.18), M["sx_bluestone"], bevel=0.018, parent=pg)
    box_obj("DS_Terrace_Rim", (0.0, 0.0, 0.36), (1.58, 1.58, 0.04), M["sx_white_wall"], bevel=0.010, parent=pg)
    # Recessed jade water edge strip on the front-south terrace side
    box_obj("DS_Canal_Strip", (0.0, -0.71, 0.19), (1.16, 0.18, 0.03), M["sx_canal_water"], bevel=0.004, parent=pg)
    # Front stone ceremonial stairs
    for si in range(3):
        box_obj(f"DS_Step_{si}", (0.0, -0.76 - si * 0.06, 0.26 - si * 0.08), (0.44, 0.10, 0.08), M["sx_bluestone"], bevel=0.008, parent=pg)
    # Bluestone corner balustrade posts & rails around terrace
    for cx in (-0.70, 0.70):
        for cy in (-0.70, 0.70):
            box_obj(f"DS_Post_{cx:.2f}_{cy:.2f}", (cx, cy, 0.46), (0.085, 0.085, 0.20), M["sx_bluestone"], bevel=0.010, parent=pg)
            sphere_obj(f"DS_PostCap_{cx:.2f}_{cy:.2f}", (cx, cy, 0.58), 0.048, M["sx_white_wall"], subdivisions=2, parent=pg)
    for ry in (-0.70, 0.70):
        box_obj(f"DS_RailY_{ry:.2f}", (0.0, ry, 0.45), (1.32, 0.045, 0.065), M["sx_bluestone"], bevel=0.008, parent=pg)
    for rx in (-0.70, 0.70):
        box_obj(f"DS_RailX_{rx:.2f}", (rx, 0.0, 0.45), (0.045, 1.32, 0.065), M["sx_bluestone"], bevel=0.008, parent=pg)

    # 2. Hexagonal Carved Stone Plinth (z = 0.36..0.64)
    cyl_obj("DS_Hex_Plinth0", (0.0, 0.0, 0.44), 0.72, 0.16, M["sx_bluestone_dark"], vertices=6, rotation=(0, 0, math.pi / 6), parent=pg)
    cyl_obj("DS_Hex_Plinth1", (0.0, 0.0, 0.56), 0.65, 0.12, M["sx_bluestone"], vertices=6, rotation=(0, 0, math.pi / 6), parent=pg)

    # 3. Iconic 7-Story Hexagonal Ming/Liang Ochre-and-Grey Brick Pagoda (z = 0.62 .. 4.66)!
    tier_specs = [
        # (z_bot, height, r_wall, r_eave)
        (0.62, 0.64, 0.58, 0.78),
        (1.26, 0.60, 0.53, 0.72),
        (1.86, 0.57, 0.48, 0.66),
        (2.43, 0.54, 0.44, 0.61),
        (2.97, 0.51, 0.40, 0.56),
        (3.48, 0.48, 0.36, 0.51),
        (3.96, 0.46, 0.32, 0.47),
    ]
    for ti, (zb, th, rw, re) in enumerate(tier_specs):
        # Alternating warm ochre plaster core & grey brick masonry cornice/base bands
        cyl_obj(f"DS_TierBrickBase_{ti}", (0.0, 0.0, zb + 0.055), rw + 0.014, 0.11, M["sx_pagoda_brick"], vertices=6, rotation=(0, 0, math.pi / 6), parent=pg)
        cyl_obj(f"DS_TierCore_{ti}",      (0.0, 0.0, zb + th * 0.50), rw, th - 0.10, M["sx_pagoda_ochre"], vertices=6, rotation=(0, 0, math.pi / 6), parent=pg)
        cyl_obj(f"DS_TierDougong_{ti}",   (0.0, 0.0, zb + th - 0.13), rw + 0.032, 0.085, M["sx_pagoda_brick"], vertices=6, rotation=(0, 0, math.pi / 6), parent=pg)

        # Crisp grey-brick corner pilasters along all 6 hexagon vertices
        for k in range(6):
            ang = (k / 6.0) * 2.0 * math.pi + math.pi / 6.0
            px, py = math.cos(ang) * rw, math.sin(ang) * rw
            cyl_obj(f"DS_Pilaster_{ti}_{k}", (px, py, zb + th * 0.46), 0.028, th * 0.76, M["sx_pagoda_brick"], vertices=8, parent=pg)

        # Arched pagoda niches / windows on all 6 faces (alternating glowing warm & glazed PA glass!)
        face_dist = rw * math.cos(math.pi / 6.0) + 0.008
        for k in range(6):
            ang = (k / 6.0) * 2.0 * math.pi
            fx, fy = math.cos(ang) * face_dist, math.sin(ang) * face_dist
            w_w = rw * 0.28
            w_h = th * 0.42
            # Frame in antique grey brick + glowing arched interior
            if (ti + k) % 3 == 0:
                wmat = M["window_lit_warm"]
            elif (ti + k) % 3 == 1:
                wmat = M["window_lit_soft"]
            else:
                wmat = M["pa_glass"]
            box_obj(f"DS_ArchFrame_{ti}_{k}", (fx, fy, zb + th * 0.44), (0.024, w_w + 0.04, w_h + 0.04), M["sx_pagoda_brick"], bevel=0.006, rotation=(0, 0, ang), parent=pg)
            box_obj(f"DS_ArchWin_{ti}_{k}",   (fx * 1.015, fy * 1.015, zb + th * 0.44), (0.020, w_w, w_h), wmat, bevel=0.004, rotation=(0, 0, ang), parent=pg)

        # Upturned dark-slate hexagonal eaves!
        eave_z = zb + th - 0.10
        build_hex_eave_tier(f"DS_Eave_{ti}", eave_z, rw * 0.90, re, 0.165, M["sx_slate_tile"], pg, sides=6, flip_tip=0.048)

        # Subtle night heritage uplight ring tucked under eaves (gold / cyan / magenta contract!)
        led_mat = M["cbd_led_gold"] if ti % 3 == 0 else (M["cbd_led_cyan"] if ti % 3 == 1 else M["cbd_led_magenta"])
        cyl_obj(f"DS_EaveLED_{ti}", (0.0, 0.0, eave_z - 0.008), rw + 0.045, 0.020, led_mat, vertices=6, rotation=(0, 0, math.pi / 6), parent=pg)

        # Delicate upturned corner ridge horns & bronze eave wind-bells on all 6 corners
        for k in range(6):
            ang = (k / 6.0) * 2.0 * math.pi + math.pi / 6.0
            ex, ey = math.cos(ang) * re, math.sin(ang) * re
            sphere_obj(f"DS_CornerTip_{ti}_{k}", (ex, ey, eave_z + 0.056), 0.022, M["sx_slate_tile"], subdivisions=2, parent=pg)
            cyl_obj(f"DS_Bell_{ti}_{k}", (ex * 0.96, ey * 0.96, eave_z + 0.012), 0.013, 0.036, M["sx_bronze"], vertices=8, radius2=0.007, parent=pg)

    # 4. Summit Hexagonal Spire Roof & Bronze-Gilded Finial (z = 4.42 .. 5.36)
    build_hex_eave_tier("DS_Summit_Roof", 4.42, 0.07, 0.42, 0.36, M["sx_slate_tile"], pg, sides=6, flip_tip=0.042)
    cyl_obj("DS_Spire_Base",  (0.0, 0.0, 4.82), 0.11, 0.10, M["sx_bronze"], vertices=12, radius2=0.06, parent=pg)
    cyl_obj("DS_Spire_Shaft", (0.0, 0.0, 5.06), 0.034, 0.42, M["cbd_led_gold"], vertices=12, radius2=0.012, parent=pg)
    for ri, rz in enumerate((4.92, 5.00, 5.08, 5.16)):
        cyl_obj(f"DS_SpireRing_{ri}", (0.0, 0.0, rz), 0.068 - ri * 0.009, 0.024, M["cbd_led_gold"], vertices=14, parent=pg)
    sphere_obj("DS_Spire_Jewel", (0.0, 0.0, 5.31), 0.042, M["bamboo_crown"], subdivisions=2, parent=pg)
    cyl_obj("DS_Spire_Needle", (0.0, 0.0, 5.37), 0.010, 0.08, M["cbd_led_gold"], vertices=8, radius2=0.003, parent=pg)

    return pg


# ---------------------------------------------------------------------------
# Landmark #2: Yuewangtai Pavilion & Canal Wupeng Boat Bridge (越王台与乌篷船石桥)
# ---------------------------------------------------------------------------
def build_yuewangtai_and_canal_bridge(root, M):
    # Centered at (0.24, 1.52, 0.0), footprint 1.56 x 1.48 -> y_max = 2.26 <= 2.45!
    yg = make_empty("Landmark_Yuewangtai_Canal", location=(0.24, 1.52, 0.0), parent=root)

    # 1. Jade Water-Town Canal Basin & Bluestone Quay Embankment
    box_obj("YW_Base_Frame", (0.0, 0.0, 0.055), (1.56, 1.48, 0.11), M["sx_bluestone"], bevel=0.016, parent=yg)
    # Recessed jade canal water covering the front & right half of the plot
    box_obj("YW_Canal_Water", (0.12, -0.14, 0.108), (1.30, 1.14, 0.028), M["sx_canal_water"], bevel=0.004, parent=yg)
    # Quayside bluestone borders around canal
    box_obj("YW_Quay_Front", (0.0, -0.71, 0.115), (1.56, 0.08, 0.11), M["sx_bluestone"], bevel=0.012, parent=yg)
    box_obj("YW_Quay_Right", (0.74, 0.0, 0.115), (0.08, 1.48, 0.11), M["sx_bluestone"], bevel=0.012, parent=yg)
    box_obj("YW_Quay_Back",  (0.0,  0.70, 0.115), (1.56, 0.09, 0.11), M["sx_bluestone"], bevel=0.012, parent=yg)

    # 2. Yuewangtai Classical Song-Style Pavilion on Back-Left Stone Terrace (x_local = -0.22, y_local = +0.20)
    px, py = -0.22, 0.20
    # Stepped Song stone platform (z = 0.08..0.64)
    box_obj("YW_Terrace_L1", (px, py, 0.24), (1.02, 0.96, 0.34), M["sx_bluestone_dark"], bevel=0.016, parent=yg)
    box_obj("YW_Terrace_L2", (px, py, 0.50), (0.94, 0.88, 0.22), M["sx_bluestone"], bevel=0.014, parent=yg)
    box_obj("YW_Terrace_Cap", (px, py, 0.625), (0.98, 0.92, 0.045), M["sx_white_wall"], bevel=0.010, parent=yg)
    # Stone balustrade posts along front & right terrace edge
    for b_i, (bx, by) in enumerate((
        (px - 0.44, py - 0.41), (px - 0.15, py - 0.41), (px + 0.15, py - 0.41), (px + 0.44, py - 0.41),
        (px + 0.44, py - 0.12), (px + 0.44, py + 0.16), (px + 0.44, py + 0.41),
    )):
        box_obj(f"YW_BalPost_{b_i}", (bx, by, 0.72), (0.048, 0.048, 0.15), M["sx_white_wall"], bevel=0.006, parent=yg)
    box_obj("YW_BalRailF", (px, py - 0.41, 0.73), (0.88, 0.032, 0.042), M["sx_bluestone"], bevel=0.006, parent=yg)
    box_obj("YW_BalRailR", (px + 0.44, py, 0.73), (0.032, 0.82, 0.042), M["sx_bluestone"], bevel=0.006, parent=yg)

    # First story white-wall & timber pavilion hall (z = 0.65..1.52)
    box_obj("YW_Hall_L1", (px, py, 1.08), (0.76, 0.68, 0.86), M["sx_white_wall"], bevel=0.016, parent=yg)
    # Dark-timber corner & front veranda pillars
    for cx in (-0.37, -0.14, 0.14, 0.37):
        for cy in (-0.33, 0.33):
            cyl_obj(f"YW_Col1_{cx:.2f}_{cy:.2f}", (px + cx, py + cy, 1.08), 0.028, 0.86, M["sx_timber"], vertices=10, parent=yg)
    # Glowing Song lattice doorway (front -Y) & glazed moon window (right +X using Mat_Bamboo_Glass!)
    box_obj("YW_Door1_Frame", (px, py - 0.345, 1.02), (0.34, 0.032, 0.56), M["sx_timber"], bevel=0.006, parent=yg)
    box_obj("YW_Door1_Glow",  (px, py - 0.356, 1.02), (0.26, 0.020, 0.46), M["window_lit_warm"], bevel=0.004, parent=yg)
    box_obj("YW_Back1_Glow",  (px, py + 0.350, 1.06), (0.36, 0.024, 0.40), M["window_lit_soft"], bevel=0.004, parent=yg)
    cyl_obj("YW_MoonRim",   (px + 0.386, py, 1.08), 0.16, 0.032, M["sx_timber"], vertices=20, rotation=(0, math.radians(90), 0), parent=yg)
    cyl_obj("YW_MoonGlass", (px + 0.394, py, 1.08), 0.13, 0.026, M["bamboo_glass"], vertices=20, rotation=(0, math.radians(90), 0), parent=yg)

    # Lower Song upturned dark-slate eave skirt (z = 1.50..1.78)
    build_hex_eave_tier("YW_Eave_L1", 1.50, 0.46, 0.70, 0.24, M["sx_slate_tile"], yg, sides=4, flip_tip=0.060)
    # Reposition the 4-sided eave over (px, py)
    bpy.data.objects["YW_Eave_L1"].location = (px, py, 0.0)
    # Classic plaque: 越王台 (shifted slightly forward & down for crisp sunlit legibility)
    sign_box("Sign_Yuewangtai", (px, py - 0.45, 1.44), (0.40, 0.048, 0.16), M["sx_pavilion_sign"], M["sx_gold_trim"], face_axis="y", parent=yg)

    # Upper pavilion belvedere chamber (z = 1.74..2.34)
    box_obj("YW_Hall_L2", (px, py, 2.04), (0.58, 0.52, 0.58), M["sx_white_wall"], bevel=0.014, parent=yg)
    for tag, loc, dims in (
        ("F", (px, py - 0.265, 2.06), (0.36, 0.026, 0.34)),
        ("B", (px, py + 0.265, 2.06), (0.36, 0.026, 0.34)),
        ("R", (px + 0.295, py, 2.06), (0.026, 0.32, 0.34)),
        ("L", (px - 0.295, py, 2.06), (0.026, 0.32, 0.34)),
    ):
        box_obj(f"YW_Win2F_{tag}", loc, dims, M["sx_timber"], bevel=0.005, parent=yg)
        in_d = (dims[0] * 0.78, dims[1] + 0.01, dims[2] * 0.76) if tag in ("F", "B") else (dims[0] + 0.01, dims[1] * 0.78, dims[2] * 0.76)
        box_obj(f"YW_Win2G_{tag}", loc, in_d, M["window_lit_warm"] if tag in ("F", "R") else M["window_lit_soft"], bevel=0.003, parent=yg)

    # Grand Upper Double-Eave Song Hip-and-Gable Roof (z = 2.30 .. 3.12)
    e2 = build_hex_eave_tier("YW_Eave_L2", 2.30, 0.34, 0.62, 0.32, M["sx_slate_tile"], yg, sides=4, flip_tip=0.068)
    e2.location = (px, py, 0.0)
    # Upper gabled dark-slate pitched roof + white plaster ridge & upturned corner horns
    box_obj("YW_Roof_SlopeF", (px, py - 0.14, 2.74), (0.64, 0.32, 0.065), M["sx_slate_tile"], bevel=0.012, rotation=(math.radians(34), 0, 0), parent=yg)
    box_obj("YW_Roof_SlopeB", (px, py + 0.14, 2.74), (0.64, 0.32, 0.065), M["sx_slate_tile"], bevel=0.012, rotation=(math.radians(-34), 0, 0), parent=yg)
    box_obj("YW_Roof_GableCore", (px, py, 2.70), (0.52, 0.24, 0.22), M["sx_white_wall"], bevel=0.010, parent=yg)
    box_obj("YW_Roof_Ridge", (px, py, 2.88), (0.68, 0.075, 0.085), M["sx_white_wall"], bevel=0.012, parent=yg)
    box_obj("YW_Roof_RidgeCap", (px, py, 2.93), (0.72, 0.055, 0.032), M["sx_slate_tile"], bevel=0.006, parent=yg)
    for sx in (-0.34, 0.34):
        box_obj(f"YW_RidgeHorn_{sx:.2f}", (px + sx, py, 2.98), (0.065, 0.065, 0.11), M["sx_gold_trim"], bevel=0.008, parent=yg)
    cyl_obj("YW_Roof_Finial", (px, py, 3.04), 0.032, 0.14, M["cbd_led_gold"], vertices=10, radius2=0.012, parent=yg)

    # 3. Sculpted Semicircular Stone Moon-Arch Canal Bridge (水乡石拱桥) spanning right-front canal!
    # Placed at x_local = +0.36, y_local = -0.10 so BOTH the stone moon-arch bridge AND the floating
    # black-canopy Wupeng boat in the front-right jade canal are 100% visible from the hero iso view!
    bx_br = 0.36
    by_mid = -0.06
    br_span = 0.78
    br_w = 0.30
    arch_r = 0.20
    z_water = 0.12
    # Sculpted stone arch deck with parabolic bridge profile + voussoir arch ring
    n_seg = 11
    for si in range(n_seg):
        t = (si / (n_seg - 1)) * 2.0 - 1.0  # -1..+1
        sy = by_mid + t * (br_span * 0.48)
        arch_z = z_water + 0.06 + (1.0 - t * t) * 0.25
        # Bridge ramp steps/deck segments
        slope = -2.0 * t * 0.25 / (br_span * 0.48)
        rot_x = math.atan(slope)
        box_obj(f"YW_BridgeDeck_{si}", (bx_br, sy, arch_z), (br_w, 0.100, 0.055), M["sx_bluestone"], bevel=0.008, rotation=(rot_x, 0, 0), parent=yg)
        # Side stone bridge parapets on left & right of walkway
        for sx_off in (-br_w * 0.44, br_w * 0.44):
            box_obj(f"YW_BridgeRail_{si}_{sx_off:.2f}", (bx_br + sx_off, sy, arch_z + 0.070), (0.040, 0.100, 0.092), M["sx_white_wall"], bevel=0.006, rotation=(rot_x, 0, 0), parent=yg)
        # Solid masonry spandrel fill at the two ends outside the central semicircular opening
        if abs(t) > 0.56:
            fill_h = max(0.06, arch_z - z_water)
            box_obj(f"YW_BridgePier_{si}", (bx_br, sy, z_water + fill_h * 0.5), (br_w - 0.02, 0.100, fill_h), M["sx_bluestone_dark"], bevel=0.006, parent=yg)
    # Crisp carved semicircular voussoir arch ring stones facing both sides!
    for ai in range(9):
        ang = math.radians(15.0 + ai * (150.0 / 8.0))
        ay = by_mid + math.cos(ang) * arch_r
        az = z_water + 0.04 + math.sin(ang) * (arch_r * 1.15)
        box_obj(f"YW_ArchStone_{ai}", (bx_br, ay, az), (br_w + 0.018, 0.062, 0.044), M["sx_white_wall"], bevel=0.006, rotation=(ang - math.pi / 2, 0, 0), parent=yg)

    # 4. Miniature Black-Canopy Wupeng Wooden Boat (乌篷船) floating proudly in open front-right jade canal!
    bg_boat = make_empty("YW_Wupeng_Boat", location=(0.46, -0.56, 0.135), parent=yg)
    bg_boat.rotation_euler = (0.0, 0.0, math.radians(18.0))
    # Curved dark-teak boat hull (sleek tapered ends with upturned bow & stern)
    box_obj("Wupeng_HullMid", (0.0, 0.0, 0.024), (0.38, 0.155, 0.052), M["sx_boat_wood"], bevel=0.014, parent=bg_boat)
    box_obj("Wupeng_Bow",   ( 0.22, 0.0, 0.046), (0.15, 0.112, 0.044), M["sx_boat_wood"], bevel=0.012, rotation=(0, math.radians(-22), 0), parent=bg_boat)
    box_obj("Wupeng_Stern", (-0.22, 0.0, 0.046), (0.15, 0.112, 0.044), M["sx_boat_wood"], bevel=0.012, rotation=(0, math.radians(22), 0), parent=bg_boat)
    # Iconic arched ribbed matte-black bamboo-weave canopy (乌篷!)
    bm_can = bmesh.new()
    segs = 10
    r_can = 0.078
    l_can = 0.25
    for ci, x_pos in enumerate((-l_can * 0.5, 0.0, l_can * 0.5)):
        ring = []
        for k in range(segs + 1):
            a = (k / segs) * math.pi
            ring.append(bm_can.verts.new((x_pos, math.cos(a) * r_can, 0.046 + math.sin(a) * (r_can * 1.08))))
        if ci > 0:
            for k in range(segs):
                bm_can.faces.new([prev_ring[k], prev_ring[k + 1], ring[k + 1], ring[k]])
        prev_ring = ring
    bmesh.ops.recalc_face_normals(bm_can, faces=bm_can.faces)
    create_mesh_object("Wupeng_BlackCanopy", bm_can, M["sx_wupeng_black"], parent=bg_boat, smooth=True)
    # Subtle bamboo arch ribs on canopy + tiny warm glowing bow lantern + sculling oar
    for rx in (-0.095, 0.0, 0.095):
        cyl_obj(f"Wupeng_Rib_{rx:.2f}", (rx, 0.0, 0.060), 0.080, 0.018, M["sx_timber_warm"], vertices=14, rotation=(0, math.radians(90), 0), parent=bg_boat)
    sphere_obj("Wupeng_BowLantern", (0.26, 0.0, 0.095), 0.025, M["lantern_red"], subdivisions=2, parent=bg_boat)
    tube_curve("Wupeng_Oar", [(-0.15, 0.05, 0.070), (-0.32, 0.12, 0.012)], 0.009, M["sx_timber_warm"], parent=bg_boat, bevel_res=2)

    return yg


# ---------------------------------------------------------------------------
# Hero Street Building: Xianheng Tavern (咸亨酒店黄酒茴香豆水乡铺)
# ---------------------------------------------------------------------------
def build_xianheng_tavern(root, M):
    # Centered at (-0.32, -0.20, 0.0), W = 2.12, D = 1.08 -> front wall y = -0.74, back wall y = +0.34
    # Strictly keeps all awnings, jars, tables, stools & lanterns at y_world >= -1.08 (>= -1.12)!
    hg = make_empty("Hero_Xianheng_Tavern", location=(-0.32, -0.20, 0.0), parent=root)
    W, D = 2.12, 1.08
    H_g, H_u = 0.78, 0.88

    # 1. Ground Floor: Jiangnan Timber & White-Plaster Tavern Counter + Glowing Interiors
    box_obj("SX_Ground_Wall", (0.0, 0.08, H_g / 2.0), (W - 0.08, D - 0.16, H_g), M["sx_white_wall"], bevel=0.018, parent=hg)
    box_obj("SX_Base_Plinth", (0.0, 0.0, 0.075), (W + 0.04, D + 0.04, 0.15), M["sx_bluestone_dark"], bevel=0.014, parent=hg)
    # Dark timber storefront beam & vertical pillars
    for idx, px in enumerate((-0.98, -0.34, 0.34, 0.98)):
        box_obj(f"SX_TimberCol_{idx}", (px, -D / 2.0 + 0.04, H_g / 2.0), (0.10, 0.11, H_g), M["sx_timber"], bevel=0.012, parent=hg)
    # Warm glowing Shaoxing tavern open counter & lattice folding doors
    box_obj("SX_Counter_GlowL", (-0.66, -D / 2.0 + 0.09, 0.44), (0.54, 0.036, 0.48), M["shop_interior"], bevel=0.006, parent=hg)
    box_obj("SX_Counter_GlowC", ( 0.00, -D / 2.0 + 0.09, 0.38), (0.52, 0.036, 0.60), M["podium_glass"], bevel=0.006, parent=hg)
    box_obj("SX_Counter_GlowR", ( 0.66, -D / 2.0 + 0.09, 0.44), (0.54, 0.036, 0.48), M["shop_interior"], bevel=0.006, parent=hg)
    # Iconic Xianheng curved wooden bar counter (曲尺形柜台)
    box_obj("SX_Wood_Counter", (-0.66, -D / 2.0 - 0.01, 0.20), (0.56, 0.16, 0.24), M["sx_timber_warm"], bevel=0.010, parent=hg)
    box_obj("SX_Wood_CounterTop", (-0.66, -D / 2.0 - 0.01, 0.325), (0.60, 0.19, 0.028), M["sx_timber"], bevel=0.006, parent=hg)

    # Classic Jiangnan dark-slate overhanging front eave awning (y_world outer = -0.94 >= -1.12!)
    box_obj("SX_Front_Eave", (0.0, -D / 2.0 - 0.09, H_g - 0.03), (W + 0.08, 0.24, 0.052), M["sx_slate_tile"], bevel=0.010, rotation=(math.radians(20), 0, 0), parent=hg)
    box_obj("SX_Front_Beam", (0.0, -D / 2.0 - 0.02, H_g - 0.07), (W + 0.04, 0.08, 0.065), M["sx_timber"], bevel=0.008, parent=hg)

    # Stacked Clay Shaoxing Huadiao Yellow-Wine Jars (花雕酒坛) at front-left & front-right!
    jar_positions = [
        (-0.88, -D / 2.0 - 0.12, 0.09), (-0.74, -D / 2.0 - 0.12, 0.09), (-0.81, -D / 2.0 - 0.12, 0.24),
        ( 0.84, -D / 2.0 - 0.11, 0.09), ( 0.96, -D / 2.0 - 0.11, 0.09),
    ]
    for ji, (jx, jy, jz) in enumerate(jar_positions):
        sphere_obj(f"SX_WineJar_{ji}", (jx, jy, jz), (0.064, 0.064, 0.078), M["sx_wine_clay"], subdivisions=2, parent=hg)
        cyl_obj(f"SX_WineNeck_{ji}",   (jx, jy, jz + 0.074), 0.034, 0.024, M["sx_wine_seal"], vertices=12, parent=hg)
        cyl_obj(f"SX_WineBand_{ji}",   (jx, jy, jz + 0.056), 0.040, 0.012, M["sx_gold_trim"], vertices=12, parent=hg)

    # Outdoor Wooden Tavern Tables, Yellow-Wine Bowls, Fennel Beans (茴香豆) & Benches (y_world = -0.90 >= -1.12!)
    for idx, tx in enumerate((-0.24, 0.40)):
        ty = -D / 2.0 - 0.16  # y_local = -0.70 -> y_world = -0.90 (clear of curb & Ped_2!)
        box_obj(f"SX_TableTop_{idx}", (tx, ty, 0.205), (0.24, 0.18, 0.026), M["sx_timber_warm"], bevel=0.006, parent=hg)
        for lx in (-0.09, 0.09):
            for ly in (-0.06, 0.06):
                box_obj(f"SX_TableLeg_{idx}_{lx:.2f}_{ly:.2f}", (tx + lx, ty + ly, 0.10), (0.024, 0.024, 0.19), M["sx_timber"], bevel=0.004, parent=hg)
        # Yellow-wine porcelain bowl + tiny saucer of green fennel beans
        cyl_obj(f"SX_WineBowl_{idx}", (tx - 0.045, ty, 0.232), 0.026, 0.030, M["sx_white_wall"], vertices=12, parent=hg)
        cyl_obj(f"SX_BeanPlate_{idx}", (tx + 0.045, ty + 0.01, 0.224), 0.030, 0.012, M["sx_bluestone"], vertices=12, parent=hg)
        sphere_obj(f"SX_Beans_{idx}", (tx + 0.045, ty + 0.01, 0.236), (0.022, 0.022, 0.014), M["sx_fennel_green"], subdivisions=2, parent=hg)
        # Long wooden stools flanking each table
        for dx in (-0.165, 0.165):
            box_obj(f"SX_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.105), (0.065, 0.15, 0.024), M["sx_timber_warm"], bevel=0.005, parent=hg)
            box_obj(f"SX_StoolLeg_{idx}_{dx:.2f}", (tx + dx, ty, 0.052), (0.045, 0.11, 0.095), M["sx_timber"], bevel=0.004, parent=hg)

    # 2. Upper Floor: Jiangnan White-Wall & Dark-Timber Lattice Windows
    z_u = H_g + H_u / 2.0
    box_obj("SX_Upper_Wall", (0.0, 0.04, z_u), (W, D - 0.08, H_u), M["sx_white_wall"], bevel=0.018, parent=hg)
    box_obj("SX_Belt_Beam",  (0.0, 0.0, H_g + 0.03), (W + 0.04, D + 0.02, 0.065), M["sx_timber"], bevel=0.010, parent=hg)
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"SX_UpWinF_{bi}", (bx, -D / 2.0 + 0.015, z_u + 0.04), (0.48, 0.042, 0.50), M["sx_timber"], bevel=0.008, parent=hg)
        box_obj(f"SX_UpWinG_{bi}", (bx, -D / 2.0 + 0.002, z_u + 0.04), (0.40, 0.024, 0.42), wmat, bevel=0.004, parent=hg)
        # Traditional Jiangnan carved wooden window lattice mullions
        box_obj(f"SX_MullV_{bi}", (bx, -D / 2.0 - 0.008, z_u + 0.04), (0.020, 0.014, 0.42), M["sx_timber"], bevel=0.003, parent=hg)
        box_obj(f"SX_MullH_{bi}", (bx, -D / 2.0 - 0.008, z_u + 0.06), (0.40, 0.014, 0.020), M["sx_timber"], bevel=0.003, parent=hg)
        # Low dark-wood balcony railing beneath upper windows
        box_obj(f"SX_Rail_{bi}", (bx, -D / 2.0 - 0.03, H_g + 0.16), (0.50, 0.035, 0.14), M["sx_timber_warm"], bevel=0.006, parent=hg)

    # Right Side Elevation (facing Road B): Carved octagonal window + warm glowing ground bay
    box_obj("SX_SideWin_U", (W / 2.0 + 0.010, 0.04, z_u + 0.04), (0.036, 0.44, 0.46), M["sx_timber"], bevel=0.006, parent=hg)
    box_obj("SX_SideGl_U",  (W / 2.0 + 0.018, 0.04, z_u + 0.04), (0.022, 0.34, 0.36), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("SX_SideWin_G", (W / 2.0 - 0.03, 0.08, 0.40), (0.04, 0.44, 0.44), M["podium_glass"], bevel=0.006, parent=hg)

    # 3. Unmistakable Jiangnan Stepped Horse-Head Gables (马头墙) & Pitched Dark-Slate Roof!
    z_r = H_g + H_u
    box_obj("SX_Roof_SlopeF", (0.0, -0.26, z_r + 0.24), (W - 0.08, 0.66, 0.075), M["sx_slate_tile"], bevel=0.014, rotation=(math.radians(32), 0, 0), parent=hg)
    box_obj("SX_Roof_SlopeB", (0.0,  0.26, z_r + 0.24), (W - 0.08, 0.66, 0.075), M["sx_slate_tile"], bevel=0.014, rotation=(math.radians(-32), 0, 0), parent=hg)
    box_obj("SX_Roof_Core",   (0.0,  0.00, z_r + 0.18), (W - 0.18, 0.56, 0.30), M["sx_white_wall"], bevel=0.010, parent=hg)
    box_obj("SX_Roof_Ridge",  (0.0,  0.00, z_r + 0.42), (W - 0.04, 0.085, 0.09), M["sx_white_wall"], bevel=0.012, parent=hg)
    box_obj("SX_Ridge_Tile",  (0.0,  0.00, z_r + 0.47), (W - 0.02, 0.070, 0.035), M["sx_slate_tile"], bevel=0.006, parent=hg)

    # Iconic 3-step Horse-Head Gables (马头墙) capping BOTH left and right ends!
    for side_sign, stag in ((-1.0, "L"), (1.0, "R")):
        gx = side_sign * (W / 2.0 + 0.015)
        # Center tall step
        box_obj(f"SX_MatouC_{stag}",    (gx, 0.0, z_r + 0.34), (0.095, 0.44, 0.68), M["sx_white_wall"], bevel=0.012, parent=hg)
        box_obj(f"SX_MatouCapC_{stag}", (gx, 0.0, z_r + 0.70), (0.145, 0.49, 0.048), M["sx_slate_tile"], bevel=0.008, parent=hg)
        # Front & back mid steps
        for y_sign, ytag in ((-1.0, "F"), (1.0, "B")):
            box_obj(f"SX_MatouM_{stag}_{ytag}",    (gx, y_sign * 0.34, z_r + 0.22), (0.095, 0.30, 0.48), M["sx_white_wall"], bevel=0.012, parent=hg)
            box_obj(f"SX_MatouCapM_{stag}_{ytag}", (gx, y_sign * 0.34, z_r + 0.48), (0.145, 0.34, 0.045), M["sx_slate_tile"], bevel=0.008, parent=hg)
            # Outer low steps
            box_obj(f"SX_MatouO_{stag}_{ytag}",    (gx, y_sign * 0.50, z_r + 0.12), (0.095, 0.16, 0.30), M["sx_white_wall"], bevel=0.010, parent=hg)
            box_obj(f"SX_MatouCapO_{stag}_{ytag}", (gx, y_sign * 0.50, z_r + 0.29), (0.145, 0.20, 0.042), M["sx_slate_tile"], bevel=0.008, parent=hg)

    # 4. Crisp Non-Mirrored Chinese Signboards (ALL via sign_box!)
    # (a) Main Fascia: 咸亨酒店
    sign_box("Sign_SX_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.08), (1.16, 0.068, 0.32), M["sx_main_sign"], M["sx_gold_trim"], face_axis="y", parent=hg)
    # (b) Left Projecting Vertical Sign: 绍兴黄酒
    sign_box("Sign_SX_Vert", (-W / 2.0 - 0.20, -D / 2.0 + 0.06, H_g + 0.44), (0.28, 0.075, 0.72), M["sx_vert_sign"], M["sx_timber"], face_axis="y", parent=hg)
    for bz in (H_g + 0.22, H_g + 0.66):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.03, -D / 2.0 + 0.06, bz), (0.14, 0.030, 0.030), M["sx_timber"], bevel=0.004, parent=hg)
    # (c) Upper Right Corner Plaque: 会稽
    sign_box("Sign_SX_Cyan", (W / 2.0 + 0.32, -0.44, H_g + 0.68), (0.48, 0.068, 0.24), M["sx_cyan_sign"], M["sx_timber"], face_axis="y", parent=hg)
    for bz in (H_g + 0.61, H_g + 0.75):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.05, -0.44, bz), (0.12, 0.026, 0.026), M["sx_timber"], bevel=0.004, parent=hg)
    # (d) Side Street Plaque facing Road B: 鲁迅故里
    sign_box("Sign_SX_Side", (W / 2.0 + 0.068, 0.14, H_g + 0.06), (0.068, 0.68, 0.25), M["sx_side_sign"], M["sx_gold_trim"], face_axis="x", parent=hg)

    # 5. Complete 360° Back Elevation (Lattice Windows, Timber Back Door, Courtyard Plaque 三味书屋, AC Units & Wine Vat)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"SX_BackWinF_{bx:.2f}", (bx, D / 2.0 + 0.010, z_u + 0.05), (0.34, 0.036, 0.38), M["sx_timber"], bevel=0.006, parent=hg)
        box_obj(f"SX_BackWinG_{bx:.2f}", (bx, D / 2.0 + 0.020, z_u + 0.05), (0.26, 0.022, 0.30), M["window_lit_soft"], bevel=0.004, parent=hg)
    box_obj("SX_Back_Door", (0.0, D / 2.0 + 0.02, 0.36), (0.38, 0.04, 0.62), M["sx_timber"], bevel=0.008, parent=hg)
    sign_box("Sign_SX_Back", (0.28, D / 2.0 + 0.06, 0.80), (0.68, 0.064, 0.24), M["sx_back_sign"], M["sx_gold_trim"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"SX_Back_AC_{idx}", (ax, D / 2.0 + 0.09, 0.44), (0.24, 0.15, 0.18), M["ac_white"], bevel=0.014, parent=hg)
        cyl_obj(f"SX_Back_ACFan_{idx}", (ax, D / 2.0 + 0.17, 0.44), 0.060, 0.02, M["metal_dark"], vertices=12, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Swaying Red Silk Lanterns (Anim_Lantern_0..3) at y_world = -0.88 (>= -1.12!)
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.068, 0.068, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["sx_gold_trim"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["sx_gold_trim"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Shaoxing Street Features: Left Jiangnan Bus Shelter, '越轨' Totem, Vending & Willow/Osmanthus Trees
# ---------------------------------------------------------------------------
def build_shaoxing_street_features(root, M):
    fg = make_empty("Shaoxing_Street_Features", parent=root)

    # 1. Jiangnan White-Wall Dark-Tile Bus Shelter on LEFT sidewalk (-2.25, -3.25)
    #    Clear of Greenbelt (y_max=-3.51), Ped_0 (-3.45,-3.52), Ped_1 (-0.92,-3.22), Streetlamp_Left (-3.68,-2.96)!
    shg = make_empty("SX_Bus_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.12, 0.48, 0.04), M["sx_bluestone"], bevel=0.010, parent=shg)
    for px in (-0.48, 0.48):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.16, 0.44), 0.028, 0.86, M["sx_timber"], vertices=12, parent=shg)
    # White-wall Jiangnan side cheek panels with horse-head tile caps!
    for sx in (-0.52, 0.52):
        box_obj(f"Shelter_Wall_{sx:.2f}", (sx, -0.04, 0.48), (0.055, 0.34, 0.88), M["sx_white_wall"], bevel=0.010, parent=shg)
        box_obj(f"Shelter_WallCap_{sx:.2f}", (sx, -0.04, 0.94), (0.088, 0.38, 0.042), M["sx_slate_tile"], bevel=0.008, parent=shg)
    # Pitched dark-slate Jiangnan shelter roof
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.90), (1.22, 0.32, 0.048), M["sx_slate_tile"], bevel=0.012, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.12, 0.90), (1.22, 0.32, 0.048), M["sx_slate_tile"], bevel=0.012, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.01, 0.96), (1.24, 0.072, 0.050), M["sx_white_wall"], bevel=0.010, parent=shg)
    # Illuminated Transit Map Box + subtle PA glass side glazing
    box_obj("Shelter_BackFrame",   (0.0, -0.18, 0.46), (0.88, 0.060, 0.56), M["sx_timber"], bevel=0.012, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.145, 0.47), (0.78, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.215, 0.47), (0.78, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    # Dark-timber Jiangnan bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.76, 0.16, 0.034), M["sx_timber_warm"], bevel=0.008, parent=shg)
    for lx in (-0.28, 0.28):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.13, 0.15), M["sx_bluestone_dark"], bevel=0.005, parent=shg)

    # 2. Shaoxing Metro Crimson Totem ('越轨') at (-2.12, -0.94)
    mg = make_empty("SX_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["sx_bluestone_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metal_light"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["sx_metro_crimson"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["sx_white_wall"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["sx_metro_crimson"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Weeping Jiangnan Willow Trees & Fragrant Osmanthus Tree!
    willow_mats = [M["willow_light"], M["willow_deep"]]
    osmanthus_mats = [M["foliage_green"], M["foliage_light"]]
    build_tree_generic("Tree_SX_Willow_Right",     ( 3.46,  1.12, 0.0), 0.96, M["tree_bark"], willow_mats,    M, fg, seed=5751, style="willow")
    build_tree_generic("Tree_SX_Willow_WestPlaza", (-3.48, -0.45, 0.0), 0.92, M["tree_bark"], willow_mats,    M, fg, seed=5752, style="willow")
    build_tree_generic("Tree_SX_Osmanthus_FrontR", ( 3.44, -3.32, 0.0), 0.84, M["tree_bark"], osmanthus_mats, M, fg, bloom_mat=M["osmanthus_gold"], seed=5753, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_shaoxing_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_shaoxing_textures()
    M = create_shaoxing_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=575, bush_accent_mat=M["osmanthus_gold"])
    build_dashan_pagoda(root, M)
    build_yuewangtai_and_canal_bridge(root, M)
    build_xianheng_tavern(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["sx_metro_crimson"],
        portal_accent_mat=M["sx_metro_crimson"],
        flower_mats=[M["osmanthus_gold"], M["plum_blossom"], M["sx_white_wall"]],
        seed=576,
    )
    build_shaoxing_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["sx_slate_tile"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Shaoxing Vehicles:
    #   - Turquoise-and-Silver Shaoxing Taxi
    #   - Warm Amber Shaoxing Yellow-Wine Delivery Van
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["sx_taxi_teal"],  M["sx_taxi_silver"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["sx_van_amber"],  M["sx_van_cream"],   M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.02, 5.95), loc2=(1.55, 2.48, 4.48))

    setup_studio_and_export(
        root,
        city_slug="shaoxing",
        opts=opts,
        sky_top="#84b8e6",
        sky_mid="#d2e8f6",
        sky_bot="#f3efe7",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_shaoxing_diorama()
