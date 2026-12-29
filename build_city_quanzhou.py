"""Quanzhou (泉州) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Kaiyuan Temple East & West Twin Stone Pagodas (泉州开元寺东西双塔·镇国塔/仁寿塔) — China's highest
                Song-dynasty octagonal 5-story carved pale silver-grey granite twin pagodas rising side-by-side
                (z ≈ 5.30 & 4.86) on a shared carved stone temple courtyard terrace with upturned stone eaves,
                warm recessed niches, incense burner, and bronze-gold finial spires (Mat_CBD_LED_Gold)
  - Back-Right: Quanzhou Bell Tower (泉州钟楼) — unmistakable 1934 crisp ivory-white European-Minnan fusion 4-story
                square clock tower (z ≈ 3.42, y_max <= 2.18) with circular flower roundabout, arched classical base,
                4 crisp round glowing 10:10 clock faces, arched open belfry & green-bronze cupola dome
  - Front-Ctr:  West Street Minnan Red-Brick Swallowtail-Roof Noodle-Paste Arcade (西街闽南红砖燕尾脊面线糊) —
                authentic Minnan terracotta red-brick + white granite striped wall (出砖入石) qilou topped by
                graceful upturned forked swallowtail roof ridges (燕尾脊), outdoor noodle-paste tables & stools
                (y >= -1.12), crisp Chinese signs (面线糊/西街/簪花/鲤城), 360° back courtyard & 4 crimson lanterns
  - Elevated:   Quanzhou Maritime Silk Road crimson-and-gold elevated train + Citong blossom viaduct planters
  - Street:     Crimson '刺桐' metro totem, Minnan red-brick swallowtail bus shelter on RIGHT (3.44, 1.08),
                iconic crisp white & sky-blue Little White Bus / Xiaobai (泉州小白观光车, Anim_Car_KeiVan),
                vibrant yellow-blue Quanzhou taxi (Anim_Car_Taxi), blazing crimson Erythrina / Citong (刺桐花) trees

Outputs:
  models/quanzhou.blend, models/quanzhou.glb, models/quanzhou_preview.png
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
    numpy_to_blender_image,
    draw_circle,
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
# Procedural Clock Dial & Native CoreText Quanzhou Signage
# ---------------------------------------------------------------------------
def make_qz_clock_face_image(name="Tex_QZ_Clock_Face"):
    """Crisp 1934 Quanzhou Bell Tower white-ivory clock face with 12 dark hour markers & 10:10 hands."""
    w, h = 256, 256
    img = np.zeros((h, w, 4), dtype=np.float32)
    img[..., :3] = (0.18, 0.24, 0.22)
    img[..., 3] = 1.0
    draw_circle(img, 0.50, 0.50, 0.49, (0.24, 0.52, 0.44))
    draw_circle(img, 0.50, 0.50, 0.44, (0.99, 0.98, 0.94))
    draw_circle(img, 0.50, 0.50, 0.40, (0.90, 0.92, 0.89))
    draw_circle(img, 0.50, 0.50, 0.38, (0.99, 0.98, 0.95))

    dark = (0.10, 0.14, 0.18)
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        cx = 0.50 + math.cos(ang) * 0.32
        cy = 0.50 + math.sin(ang) * 0.32
        rad = 0.036 if k % 3 == 0 else 0.022
        draw_circle(img, cx, cy, rad, dark)

    yy, xx = np.mgrid[0:h, 0:w]
    nx = xx / float(w)
    ny = yy / float(h)

    def draw_seg(x0, y0, x1, y1, half_w, col):
        vx, vy = x1 - x0, y1 - y0
        l2 = vx * vx + vy * vy
        t = np.clip(((nx - x0) * vx + (ny - y0) * vy) / max(l2, 1e-6), 0.0, 1.0)
        dx = nx - (x0 + t * vx)
        dy = ny - (y0 + t * vy)
        dist = np.sqrt(dx * dx + dy * dy) - half_w
        alpha = np.clip(0.5 - dist * w * 0.85, 0.0, 1.0)
        for c in range(3):
            img[..., c] = img[..., c] * (1.0 - alpha) + col[c] * alpha

    draw_seg(0.50, 0.50, 0.50 - 0.18, 0.50 + 0.12, 0.024, dark)
    draw_seg(0.50, 0.50, 0.50 + 0.25, 0.50 + 0.14, 0.017, dark)
    draw_circle(img, 0.50, 0.50, 0.044, (0.78, 0.56, 0.22))
    return numpy_to_blender_image(name, img)


def generate_quanzhou_textures():
    textures = generate_common_textures(seed=595, sidewalk_tint=(0.82, 0.80, 0.78))
    textures["qz_clock"] = make_qz_clock_face_image("Tex_QZ_Clock_Face")

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 面线糊
    textures["qz_main_sign"] = make_cjk_sign_image(
        "Tex_QZ_Main_Sign",
        "面线糊",
        bg_hex="#9c221c",
        fg_hex="#fff0ba",
        border_hex="#ebb542",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 西街
    textures["qz_vert_sign"] = make_cjk_sign_image(
        "Tex_QZ_Vert_Sign",
        "西街",
        bg_hex="#5c1f16",
        fg_hex="#ffe27a",
        border_hex="#df5034",
        width=192,
        height=420,
        vertical=True,
        font_style="serif",
    )
    # 3. Right Side Street Plaque facing Road B (Mat_Neon_Pink): 簪花
    textures["qz_side_sign"] = make_cjk_sign_image(
        "Tex_QZ_Side_Sign",
        "簪花",
        bg_hex="#c22e3c",
        fg_hex="#fff6e0",
        border_hex="#ff9098",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Purple): 鲤城
    textures["qz_back_sign"] = make_cjk_sign_image(
        "Tex_QZ_Back_Sign",
        "鲤城",
        bg_hex="#1c3658",
        fg_hex="#ffe9a6",
        border_hex="#58b8e6",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Quanzhou Citong Crimson Emblem Totem (Mat_Metro_Logo): 刺桐
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_QZ_Citong",
        "刺桐",
        bg_hex="#c83226",
        fg_hex="#ffffff",
        border_hex="#f7d26a",
    )
    return textures


def create_quanzhou_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c66a42", soil_dark_hex="#61463c", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.16

    M.update({
        # Kaiyuan Temple Song-Dynasty Carved Silver-Grey Granite Pagodas
        "qz_granite_light": make_mat("Mat_QZ_Granite_Light", hex_col("#d5d4ce"), roughness=0.66, specular=0.22),
        "qz_granite_mid": make_mat("Mat_QZ_Granite_Mid", hex_col("#b5b4ae"), roughness=0.70, specular=0.20),
        "qz_granite_dark": make_mat("Mat_QZ_Granite_Dark", hex_col("#848582"), roughness=0.74, specular=0.18),
        "qz_bronze": make_mat("Mat_QZ_Bronze", hex_col("#9c722c"), roughness=0.32, metallic=0.72, specular=0.62),

        # Quanzhou Bell Tower (Crisp White European-Minnan Fusion + Verdigris Green-Bronze Cupola)
        "qz_bell_white": make_mat("Mat_QZ_Bell_White", hex_col("#f5f2ea"), roughness=0.52, specular=0.24),
        "qz_bell_cream": make_mat("Mat_QZ_Bell_Cream", hex_col("#e6dfd0"), roughness=0.58, specular=0.20),
        "qz_copper_green": make_mat("Mat_QZ_Copper_Green", hex_col("#339178"), roughness=0.36, metallic=0.38, specular=0.52),
        "qz_shutter_green": make_mat("Mat_QZ_Shutter_Green", hex_col("#1f644f"), roughness=0.50),
        "qz_clock_face": make_mat(
            "Mat_QZ_Clock_Face",
            hex_col("#faf7ee"),
            roughness=0.22,
            emission_strength=1.9 if night_mode else 0.16,
            image=textures["qz_clock"],
            image_emission=True,
        ),

        # Minnan Red-Brick + White Granite Striped Wall (出砖入石) & Swallowtail Roof (燕尾脊)
        "minnan_red_brick": make_mat("Mat_QZ_Minnan_RedBrick", hex_col("#c4432e"), roughness=0.68, specular=0.18),
        "minnan_red_tile": make_mat("Mat_QZ_Minnan_RedTile", hex_col("#b53724"), roughness=0.56, specular=0.26),
        "minnan_white_stone": make_mat("Mat_QZ_Minnan_WhiteStone", hex_col("#eee7d9"), roughness=0.62, specular=0.20),
        "minnan_wood": make_mat("Mat_QZ_Minnan_Wood", hex_col("#613522"), roughness=0.60),
        "minnan_gold": make_mat("Mat_QZ_Minnan_Gold", hex_col("#e2ad3b"), roughness=0.32, metallic=0.66),
        "noodle_bowl": make_mat("Mat_QZ_Noodle_Bowl", hex_col("#f6f2e8"), roughness=0.28, coat=0.30),
        "youtiao_gold": make_mat("Mat_QZ_Youtiao_Gold", hex_col("#e0982e"), roughness=0.54),

        # Signage (WebGL emissive contract!)
        "qz_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#9c221c"), roughness=0.24, emission_strength=em_sign, image=textures["qz_main_sign"], image_emission=True),
        "qz_vert_sign": make_mat("Mat_PA_Sign", hex_col("#5c1f16"), roughness=0.24, emission_strength=em_sign, image=textures["qz_vert_sign"], image_emission=True),
        "qz_side_sign": make_mat("Mat_Neon_Pink", hex_col("#c22e3c"), roughness=0.24, emission_strength=em_sign, image=textures["qz_side_sign"], image_emission=True),
        "qz_back_sign": make_mat("Mat_Neon_Purple", hex_col("#1c3658"), roughness=0.24, emission_strength=em_sign, image=textures["qz_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#c83226"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Quanzhou Transit, Little White Bus (小白) & Yellow-Blue Taxi
        "silk_crimson": make_mat("Mat_QZ_Silk_Crimson", hex_col("#c83226"), roughness=0.24, metallic=0.16, coat=0.48),
        "xiaobai_white": make_mat("Mat_QZ_Xiaobai_White", hex_col("#f7f9fc"), roughness=0.22, coat=0.58),
        "xiaobai_blue": make_mat("Mat_QZ_Xiaobai_Blue", hex_col("#2ea8e0"), roughness=0.22, coat=0.56),
        "taxi_yellow": make_mat("Mat_QZ_Taxi_Yellow", hex_col("#f4c428"), roughness=0.22, coat=0.56),
        "taxi_blue": make_mat("Mat_QZ_Taxi_Blue", hex_col("#1c6ec4"), roughness=0.24, coat=0.52),

        # Blazing Crimson Erythrina / Citong (刺桐花) City Flower
        "citong_crimson": make_mat("Mat_QZ_Citong_Crimson", hex_col("#e82b24"), roughness=0.46),
        "citong_scarlet": make_mat("Mat_QZ_Citong_Scarlet", hex_col("#ff4e2e"), roughness=0.48),
        "citong_coral": make_mat("Mat_QZ_Citong_Coral", hex_col("#c91d28"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Geometry Helpers: Circular Clock Disc & Song Octagonal Pagoda Eaves
# ---------------------------------------------------------------------------
def build_round_clock_disc(name, center, radius, face_dir, mat, parent, segments=28):
    bm = bmesh.new()
    cx, cy, cz = center
    verts = []
    for k in range(segments):
        ang = (k / segments) * 2.0 * math.pi
        ca, sa = math.cos(ang) * radius, math.sin(ang) * radius
        if face_dir == "-y":
            verts.append(bm.verts.new((cx + ca, cy, cz + sa)))
        elif face_dir == "+y":
            verts.append(bm.verts.new((cx - ca, cy, cz + sa)))
        elif face_dir == "+x":
            verts.append(bm.verts.new((cx, cy + ca, cz + sa)))
        else:
            verts.append(bm.verts.new((cx, cy - ca, cz + sa)))
    bm.verts.ensure_lookup_table()
    face = bm.faces.new(verts)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for k, loop in enumerate(face.loops):
        ang = (k / segments) * 2.0 * math.pi
        loop[uv_layer].uv = (0.5 + 0.5 * math.cos(ang), 0.5 + 0.5 * math.sin(ang))
    expected = {"-y": (0, -1, 0), "+y": (0, 1, 0), "+x": (1, 0, 0), "-x": (-1, 0, 0)}[face_dir]
    face.normal_update()
    if face.normal.x * expected[0] + face.normal.y * expected[1] + face.normal.z * expected[2] < 0:
        bmesh.ops.reverse_faces(bm, faces=[face])
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_song_stone_pagoda(name, loc_xy, z_base, height_scale, width_scale, M, parent):
    """Build a sculpted Song-dynasty octagonal 5-story carved granite pagoda (镇国塔 / 仁寿塔)."""
    pg = make_empty(name, location=(loc_xy[0], loc_xy[1], z_base), parent=parent)

    # 1. Carved Octagonal Sumeru Granite Pedestal (须弥座)
    cyl_obj(f"{name}_BaseStep1", (0.0, 0.0, 0.08 * height_scale), 0.46 * width_scale, 0.16 * height_scale, M["qz_granite_dark"], vertices=8, smooth=False, bevel=0.010, parent=pg)
    cyl_obj(f"{name}_BaseWaist", (0.0, 0.0, 0.22 * height_scale), 0.39 * width_scale, 0.14 * height_scale, M["qz_granite_mid"], vertices=8, smooth=False, bevel=0.008, parent=pg)
    cyl_obj(f"{name}_BaseCap",   (0.0, 0.0, 0.32 * height_scale), 0.44 * width_scale, 0.08 * height_scale, M["qz_granite_light"], vertices=8, smooth=False, bevel=0.010, parent=pg)

    # 2. Five Tapering Octagonal Carved Granite Stories with Upturned Stone Eaves!
    z_cur = 0.36 * height_scale
    story_specs = [
        # (core_r, eave_r, story_h)
        (0.35, 0.50, 0.72),
        (0.31, 0.45, 0.66),
        (0.27, 0.40, 0.60),
        (0.23, 0.35, 0.54),
        (0.19, 0.30, 0.48),
    ]
    top_eave_z = z_cur
    top_eave_r = 0.30 * width_scale

    for si, (r_core, r_eave, sh) in enumerate(story_specs):
        rc = r_core * width_scale
        re = r_eave * width_scale
        h_s = sh * height_scale
        # Octagonal stone gallery balustrade at story base
        if si > 0:
            cyl_obj(f"{name}_Balc_{si}", (0.0, 0.0, z_cur + 0.045 * height_scale), rc * 1.15, 0.08 * height_scale, M["qz_granite_light"], vertices=8, smooth=False, bevel=0.006, parent=pg)
        # Main carved granite octagonal shaft
        cyl_obj(f"{name}_Shaft_{si}", (0.0, 0.0, z_cur + h_s * 0.45), rc, h_s * 0.78, M["qz_granite_light"] if si % 2 == 0 else M["qz_granite_mid"], vertices=8, smooth=False, bevel=0.008, parent=pg)
        # Carved Song stone niches / glowing temple doorways on 4 cardinal faces (alternating orientation!)
        ang_off = 0.0 if si % 2 == 0 else math.pi / 4.0
        for fi in range(4):
            ang = fi * (math.pi * 0.5) + ang_off
            nx = math.cos(ang) * (rc * 0.94)
            ny = math.sin(ang) * (rc * 0.94)
            nmat = M["window_lit_warm"] if (si + fi) % 2 == 0 else M["window_lit_soft"]
            box_obj(
                f"{name}_Niche_{si}_{fi}",
                (nx, ny, z_cur + h_s * 0.42),
                (0.036, rc * 0.46, h_s * 0.44),
                nmat,
                bevel=0.004,
                rotation=(0.0, 0.0, ang),
                parent=pg,
            )
        # Stepped stone Dougong corbel collar under eaves
        cyl_obj(f"{name}_Corbel_{si}", (0.0, 0.0, z_cur + h_s * 0.84), rc * 1.10, 0.07 * height_scale, M["qz_granite_dark"], vertices=8, smooth=False, parent=pg)
        # Dramatic Octagonal Carved Granite Eave Skirt + 8 Upturned Corner Spurs (翘角)!
        eave_z = z_cur + h_s * 0.95
        cyl_obj(f"{name}_Eave_{si}", (0.0, 0.0, eave_z), re, 0.16 * height_scale, M["qz_granite_mid"], vertices=8, radius2=rc * 0.88, smooth=False, bevel=0.006, parent=pg)
        for ci in range(8):
            ang = (ci / 8.0) * 2.0 * math.pi + math.pi / 8.0
            p0 = (math.cos(ang) * rc * 0.90, math.sin(ang) * rc * 0.90, eave_z + 0.06 * height_scale)
            p1 = (math.cos(ang) * re * 1.01, math.sin(ang) * re * 1.01, eave_z - 0.03 * height_scale)
            p2 = (math.cos(ang) * re * 1.10, math.sin(ang) * re * 1.10, eave_z + 0.04 * height_scale)
            tube_curve(f"{name}_Ridge_{si}_{ci}", [p0, p1, p2], 0.014 * width_scale, M["qz_granite_light"], parent=pg, bevel_res=2)

        top_eave_z = eave_z + 0.06 * height_scale
        top_eave_r = re
        z_cur += h_s

    # 3. Conical Octagonal Granite Roof Cap + Gleaming Bronze-Gold Finial Spire (塔刹) + Stay Chains!
    cyl_obj(f"{name}_TopCap", (0.0, 0.0, top_eave_z + 0.16 * height_scale), top_eave_r * 0.72, 0.28 * height_scale, M["qz_granite_mid"], vertices=8, radius2=0.06 * width_scale, smooth=False, parent=pg)
    spire_base_z = top_eave_z + 0.30 * height_scale
    # Bronze lotus base + 7-ring gilded finial + golden gourd orb (Mat_CBD_LED_Gold!)
    cyl_obj(f"{name}_FinialBase", (0.0, 0.0, spire_base_z + 0.08 * height_scale), 0.085 * width_scale, 0.14 * height_scale, M["qz_bronze"], vertices=12, radius2=0.055 * width_scale, parent=pg)
    cyl_obj(f"{name}_SpireShaft", (0.0, 0.0, spire_base_z + 0.44 * height_scale), 0.026 * width_scale, 0.74 * height_scale, M["cbd_led_gold"], vertices=10, radius2=0.008 * width_scale, parent=pg)
    for ri in range(4):
        rz = spire_base_z + (0.22 + ri * 0.11) * height_scale
        rr = (0.068 - ri * 0.010) * width_scale
        cyl_obj(f"{name}_Ring_{ri}", (0.0, 0.0, rz), rr, 0.024 * height_scale, M["qz_bronze"], vertices=12, parent=pg)
    sphere_obj(f"{name}_SpireGourd", (0.0, 0.0, spire_base_z + 0.68 * height_scale), 0.044 * width_scale, M["cbd_led_gold"], subdivisions=2, parent=pg)
    sphere_obj(f"{name}_SpireTip",   (0.0, 0.0, spire_base_z + 0.84 * height_scale), 0.026 * width_scale, M["cbd_led_gold"], subdivisions=2, parent=pg)

    # Signature Kaiyuan Pagoda 4 diagonal bronze stay chains from finial spire to top roof corners!
    for ci in range(4):
        ang = ci * (math.pi * 0.5) + math.pi / 4.0
        p_top = (math.cos(ang) * 0.03 * width_scale, math.sin(ang) * 0.03 * width_scale, spire_base_z + 0.62 * height_scale)
        p_mid = (math.cos(ang) * top_eave_r * 0.56, math.sin(ang) * top_eave_r * 0.56, spire_base_z + 0.16 * height_scale)
        p_bot = (math.cos(ang) * top_eave_r * 1.02, math.sin(ang) * top_eave_r * 1.02, top_eave_z - 0.02 * height_scale)
        tube_curve(f"{name}_Chain_{ci}", [p_top, p_mid, p_bot], 0.006, M["qz_bronze"], parent=pg, bevel_res=1)

    return pg


# ---------------------------------------------------------------------------
# Landmark #1: Kaiyuan Temple East & West Twin Stone Pagodas (开元寺东西双塔)
# ---------------------------------------------------------------------------
def build_kaiyuan_twin_pagodas(root, M):
    # Centered at (-2.34, 1.18, 0.0); courtyard plinth 1.92 x 1.38 -> y_max = 1.87 <= 2.45!
    kg = make_empty("Landmark_Kaiyuan_Twin_Pagodas", location=(-2.34, 1.18, 0.0), parent=root)

    # 1. Shared Carved Granite Kaiyuan Temple Courtyard Terrace (z = 0..0.34)
    box_obj("KY_Terrace_Foot", (0.0, 0.0, 0.07), (1.92, 1.38, 0.14), M["qz_granite_dark"], bevel=0.018, parent=kg)
    box_obj("KY_Terrace_Main", (0.0, 0.0, 0.22), (1.78, 1.24, 0.20), M["qz_granite_light"], bevel=0.018, parent=kg)
    # Stone courtyard balustrade posts around perimeter + front temple stone steps
    for bx in (-0.84, -0.42, 0.42, 0.84):
        box_obj(f"KY_RailPostF_{bx:.2f}", (bx, -0.58, 0.37), (0.07, 0.07, 0.14), M["qz_granite_light"], bevel=0.006, parent=kg)
        box_obj(f"KY_RailPostB_{bx:.2f}", (bx,  0.58, 0.37), (0.07, 0.07, 0.14), M["qz_granite_light"], bevel=0.006, parent=kg)
    box_obj("KY_RailBarB", (0.0, 0.58, 0.38), (1.68, 0.04, 0.05), M["qz_granite_mid"], bevel=0.005, parent=kg)
    for si in range(3):
        box_obj(f"KY_Step_{si}", (0.0, -0.66 - si * 0.06, 0.22 - si * 0.07), (0.44, 0.08, 0.07), M["qz_granite_light"], bevel=0.006, parent=kg)
    # Subtle warm Citong-magenta & Maritime-cyan temple uplight strips tucked cleanly under terrace lip
    box_obj("KY_Terrace_LED_F", (0.0, -0.625, 0.29), (1.40, 0.016, 0.020), M["cbd_led_magenta"], bevel=0.003, parent=kg)
    box_obj("KY_Terrace_LED_R", (0.895, 0.0, 0.29), (0.016, 1.00, 0.020), M["cbd_led_cyan"], bevel=0.003, parent=kg)
    # Miniature carved bronze temple incense burner (香炉) centered between the twin pagodas!
    cyl_obj("KY_Incense_Base", (0.0, -0.34, 0.38), 0.085, 0.10, M["qz_granite_dark"], vertices=8, smooth=False, parent=kg)
    cyl_obj("KY_Incense_Bowl", (0.0, -0.34, 0.46), 0.105, 0.10, M["qz_bronze"], vertices=12, radius2=0.085, parent=kg)
    sphere_obj("KY_Incense_Glow", (0.0, -0.34, 0.52), (0.06, 0.06, 0.03), M["window_lit_warm"], subdivisions=2, parent=kg)

    # 2. East Pagoda (镇国塔 — slightly taller & grander, summit z ≈ 5.30!)
    build_song_stone_pagoda("Pagoda_East_Zhenguo", (-0.48, 0.12), 0.32, height_scale=1.105, width_scale=0.96, M=M, parent=kg)
    # 3. West Pagoda (仁寿塔 — gracefully paired sister pagoda, summit z ≈ 4.86!)
    build_song_stone_pagoda("Pagoda_West_Renshou", ( 0.48, -0.06), 0.32, height_scale=1.005, width_scale=0.88, M=M, parent=kg)

    return kg


# ---------------------------------------------------------------------------
# Landmark #2: Quanzhou Bell Tower (泉州钟楼 — Crisp White 4-Story Clock Tower)
# ---------------------------------------------------------------------------
def build_quanzhou_bell_tower(root, M):
    # Centered at (0.30, 1.48, 0.0), footprint 1.32 x 1.32 -> y_max = 2.14 <= 2.45!
    bg = make_empty("Landmark_Quanzhou_Bell_Tower", location=(0.30, 1.48, 0.0), parent=root)

    # 1. Iconic Circular Intersection Roundabout & Citong Flower Bed Ring (z = 0..0.28)
    cyl_obj("BT_Roundabout_Base", (0.0, 0.0, 0.06), 0.66, 0.12, M["qz_granite_light"], vertices=24, bevel=0.014, parent=bg)
    cyl_obj("BT_FlowerBed_Lawn",  (0.0, 0.0, 0.13), 0.56, 0.05, M["lawn_green"], vertices=24, parent=bg)
    for fi in range(12):
        ang = (fi / 12.0) * 2.0 * math.pi
        fx, fy = math.cos(ang) * 0.48, math.sin(ang) * 0.48
        sphere_obj(f"BT_Flower_{fi}", (fx, fy, 0.18), (0.072, 0.072, 0.055), M["citong_crimson"] if fi % 2 == 0 else M["citong_scarlet"], subdivisions=2, parent=bg)
    box_obj("BT_Plinth_Sq", (0.0, 0.0, 0.21), (0.82, 0.82, 0.18), M["qz_bell_cream"], bevel=0.016, parent=bg)

    # 2. Story 1: Classical European-Minnan Arched White Base (z = 0.30..1.04)
    w1 = 0.72
    box_obj("BT_Story1_Core", (0.0, 0.0, 0.66), (w1, w1, 0.72), M["qz_bell_white"], bevel=0.016, parent=bg)
    for cx in (-0.33, 0.33):
        for cy in (-0.33, 0.33):
            box_obj(f"BT_S1Pil_{cx:.2f}_{cy:.2f}", (cx, cy, 0.66), (0.14, 0.14, 0.74), M["qz_bell_white"], bevel=0.010, parent=bg)
    for tag, loc, dims in (
        ("F", (0.0, -w1 / 2.0 - 0.008, 0.60), (0.28, 0.036, 0.46)),
        ("B", (0.0,  w1 / 2.0 + 0.008, 0.60), (0.28, 0.036, 0.46)),
        ("R", ( w1 / 2.0 + 0.008, 0.0, 0.60), (0.036, 0.28, 0.46)),
        ("L", (-w1 / 2.0 - 0.008, 0.0, 0.60), (0.036, 0.28, 0.46)),
    ):
        box_obj(f"BT_ArchFrame_{tag}", loc, dims, M["qz_bell_cream"], bevel=0.008, parent=bg)
        in_d = (0.20, 0.044, 0.36) if tag in ("F", "B") else (0.044, 0.20, 0.36)
        box_obj(f"BT_ArchGlow_{tag}", loc, in_d, M["window_lit_warm"], bevel=0.004, parent=bg)
    box_obj("BT_Cornice1", (0.0, 0.0, 1.04), (0.86, 0.86, 0.08), M["qz_bell_white"], bevel=0.016, parent=bg)

    # 3. Stories 2 & 3: Crisp White Stepped Shaft with Glazed Arched Windows (z = 1.08..2.02)
    w2 = 0.60
    box_obj("BT_Story23_Core", (0.0, 0.0, 1.55), (w2, w2, 0.94), M["qz_bell_white"], bevel=0.016, parent=bg)
    box_obj("BT_MidBelt", (0.0, 0.0, 1.54), (w2 + 0.10, w2 + 0.10, 0.065), M["qz_bell_cream"], bevel=0.012, parent=bg)
    # Recessed glazed arched windows using Mat_PA_Glass & warm glowing panes on all 4 faces!
    for wz in (1.30, 1.78):
        for tag, loc, dims in (
            ("F", (0.0, -w2 / 2.0 - 0.008, wz), (0.20, 0.032, 0.30)),
            ("B", (0.0,  w2 / 2.0 + 0.008, wz), (0.20, 0.032, 0.30)),
            ("R", ( w2 / 2.0 + 0.008, 0.0, wz), (0.032, 0.20, 0.30)),
            ("L", (-w2 / 2.0 - 0.008, 0.0, wz), (0.032, 0.20, 0.30)),
        ):
            box_obj(f"BT_WinFrame_{tag}_{wz:.2f}", loc, dims, M["qz_shutter_green"], bevel=0.005, parent=bg)
            in_d = (0.14, 0.038, 0.22) if tag in ("F", "B") else (0.038, 0.14, 0.22)
            wmat = M["pa_glass"] if wz < 1.5 else M["window_lit_soft"]
            box_obj(f"BT_WinPane_{tag}_{wz:.2f}", loc, in_d, wmat, bevel=0.004, parent=bg)

    # 4. Story 4: Projecting Balcony & 4-Sided Illuminated Clock Chamber (z = 2.02..2.70)
    box_obj("BT_Balc_Slab", (0.0, 0.0, 2.04), (0.84, 0.84, 0.08), M["qz_bell_white"], bevel=0.016, parent=bg)
    box_obj("BT_Balc_Rail", (0.0, 0.0, 2.12), (0.80, 0.80, 0.075), M["qz_bell_cream"], bevel=0.012, parent=bg)
    box_obj("BT_Balc_LED",  (0.0, -0.422, 2.04), (0.78, 0.016, 0.020), M["cbd_led_cyan"], bevel=0.003, parent=bg)

    cw = 0.62
    box_obj("BT_Clock_Box", (0.0, 0.0, 2.38), (cw, cw, 0.58), M["qz_bell_white"], bevel=0.014, parent=bg)
    for cx in (-0.28, 0.28):
        for cy in (-0.28, 0.28):
            box_obj(f"BT_ClkCorner_{cx:.2f}_{cy:.2f}", (cx, cy, 2.38), (0.10, 0.10, 0.60), M["qz_bell_cream"], bevel=0.010, parent=bg)

    # 4 Round Glowing 10:10 Clock Faces on -Y, +Y, +X, -X!
    clk_z, clk_r = 2.40, 0.185
    for face_dir, pos, ring_rot in (
        ("-y", (0.0, -cw / 2.0 - 0.018, clk_z), (math.radians(90), 0.0, 0.0)),
        ("+y", (0.0,  cw / 2.0 + 0.018, clk_z), (math.radians(90), 0.0, 0.0)),
        ("+x", ( cw / 2.0 + 0.018, 0.0, clk_z), (0.0, math.radians(90), 0.0)),
        ("-x", (-cw / 2.0 - 0.018, 0.0, clk_z), (0.0, math.radians(90), 0.0)),
    ):
        cyl_obj(f"BT_ClkBezelW_{face_dir}", pos, clk_r + 0.032, 0.034, M["qz_bell_white"], vertices=24, rotation=ring_rot, parent=bg)
        cyl_obj(f"BT_ClkBezelG_{face_dir}", pos, clk_r + 0.012, 0.040, M["qz_copper_green"], vertices=24, rotation=ring_rot, parent=bg)
        out_off = {"-y": (0, -0.023, 0), "+y": (0, 0.023, 0), "+x": (0.023, 0, 0), "-x": (-0.023, 0, 0)}[face_dir]
        build_round_clock_disc(f"BT_ClockDial_{face_dir}", (pos[0] + out_off[0], pos[1] + out_off[1], pos[2] + out_off[2]), clk_r, face_dir, M["qz_clock_face"], bg, segments=28)

    box_obj("BT_Top_Cornice", (0.0, 0.0, 2.70), (0.76, 0.76, 0.075), M["qz_bell_white"], bevel=0.016, parent=bg)

    # 5. Open Arched Top Belfry & Oxidized Green-Bronze Cupola Dome (z = 2.74..3.42)!
    for cx in (-0.21, 0.21):
        for cy in (-0.21, 0.21):
            box_obj(f"BT_BelfryPier_{cx:.2f}_{cy:.2f}", (cx, cy, 2.88), (0.10, 0.10, 0.28), M["qz_bell_white"], bevel=0.008, parent=bg)
    # Warm glowing belfry chamber + hanging bronze bell inside!
    cyl_obj("BT_Belfry_Glow", (0.0, 0.0, 2.88), 0.14, 0.22, M["window_lit_warm"], vertices=12, parent=bg)
    cyl_obj("BT_Bronze_Bell", (0.0, 0.0, 2.87), 0.085, 0.13, M["qz_bronze"], vertices=14, radius2=0.045, parent=bg)
    cyl_obj("BT_Cupola_Drum", (0.0, 0.0, 3.04), 0.28, 0.06, M["qz_bell_white"], vertices=8, bevel=0.008, parent=bg)
    # Sculpted Verdigris Green-Bronze Cupola Dome
    cyl_obj("BT_Cupola_L1", (0.0, 0.0, 3.12), 0.26, 0.10, M["qz_copper_green"], vertices=8, radius2=0.20, parent=bg)
    cyl_obj("BT_Cupola_L2", (0.0, 0.0, 3.20), 0.20, 0.08, M["qz_copper_green"], vertices=8, radius2=0.10, parent=bg)
    cyl_obj("BT_Cupola_L3", (0.0, 0.0, 3.26), 0.10, 0.05, M["qz_copper_green"], vertices=8, radius2=0.03, parent=bg)
    # Gilded cupola spire (summit z ≈ 3.42)
    sphere_obj("BT_Spire_Orb", (0.0, 0.0, 3.31), 0.038, M["qz_bronze"], subdivisions=2, parent=bg)
    cyl_obj("BT_Spire_Rod", (0.0, 0.0, 3.38), 0.015, 0.14, M["cbd_led_gold"], vertices=10, radius2=0.005, parent=bg)

    return bg


# ---------------------------------------------------------------------------
# Hero Street Building: West Street Minnan Red-Brick Swallowtail Arcade (西街面线糊)
# ---------------------------------------------------------------------------
def build_swallowtail_ridge(name, z_ridge, half_span, y_off, tile_mat, trim_mat, parent, scale=1.0):
    """Build iconic sweeping Minnan upturned forked Swallowtail Roof Ridge (燕尾脊)."""
    # Sweeping main concave terracotta-red ridge with crisp white-stone upper crest
    pts_main = []
    for k in range(13):
        t = -1.0 + 2.0 * (k / 12.0)
        x = t * half_span
        # Classic graceful Minnan saddle curve!
        dz = (0.14 * (t ** 4) + 0.04 * (t ** 2)) * scale
        pts_main.append((x, y_off, z_ridge + dz))
    tube_curve(f"{name}_MainCurve", pts_main, 0.036 * scale, tile_mat, parent=parent, bevel_res=3)
    pts_crest = [(p[0], p[1], p[2] + 0.022 * scale) for p in pts_main]
    tube_curve(f"{name}_CrestTrim", pts_crest, 0.018 * scale, trim_mat, parent=parent, bevel_res=2)

    # Iconic forked swallowtail twin tips (燕尾分叉) curling gracefully upward at both ends!
    for side, sfx in ((-1.0, "L"), (1.0, "R")):
        x_end = side * half_span
        z_end = z_ridge + 0.18 * scale
        fork_a = [
            (x_end, y_off, z_end),
            (x_end + side * 0.08 * scale, y_off - 0.022 * scale, z_end + 0.065 * scale),
            (x_end + side * 0.14 * scale, y_off - 0.036 * scale, z_end + 0.135 * scale),
        ]
        fork_b = [
            (x_end, y_off, z_end),
            (x_end + side * 0.08 * scale, y_off + 0.022 * scale, z_end + 0.065 * scale),
            (x_end + side * 0.14 * scale, y_off + 0.036 * scale, z_end + 0.135 * scale),
        ]
        tube_curve(f"{name}_ForkA_{sfx}", fork_a, 0.019 * scale, tile_mat, parent=parent, bevel_res=2, radii=[1.1, 0.82, 0.35])
        tube_curve(f"{name}_ForkB_{sfx}", fork_b, 0.019 * scale, tile_mat, parent=parent, bevel_res=2, radii=[1.1, 0.82, 0.35])
        # Crisp white ceramic highlight along upper swallowtail edge
        fork_ta = [(p[0], p[1], p[2] + 0.014 * scale) for p in fork_a]
        fork_tb = [(p[0], p[1], p[2] + 0.014 * scale) for p in fork_b]
        tube_curve(f"{name}_ForkTrimA_{sfx}", fork_ta, 0.009 * scale, trim_mat, parent=parent, bevel_res=2, radii=[1.0, 0.75, 0.3])
        tube_curve(f"{name}_ForkTrimB_{sfx}", fork_tb, 0.009 * scale, trim_mat, parent=parent, bevel_res=2, radii=[1.0, 0.75, 0.3])


def build_west_street_arcade(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.06 -> front y = -0.75, back y = +0.31
    # All awnings, tables, stools & lanterns strictly inside y >= -1.06 (curb at y = -1.18)!
    wg = make_empty("Hero_WestStreet_Minnan_Arcade", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.06
    H_g, H_u = 0.78, 0.86

    # 1. Ground Floor: Minnan Red-Brick & White Granite Striped Qilou Arcade (出砖入石)
    box_obj("WS_Ground_Core", (0.0, 0.10, H_g / 2.0), (W - 0.12, D - 0.24, H_g), M["minnan_red_brick"], bevel=0.018, parent=wg)
    # Warm glowing noodle-paste (面线糊) shop window & timber doorway
    box_obj("WS_Shop_WinL", (-0.52, -0.29, 0.40), (0.66, 0.045, 0.52), M["shop_interior"], bevel=0.008, parent=wg)
    box_obj("WS_Shop_WinR", ( 0.52, -0.29, 0.40), (0.66, 0.045, 0.52), M["podium_glass"], bevel=0.008, parent=wg)
    box_obj("WS_Shop_Door", ( 0.00, -0.30, 0.36), (0.32, 0.045, 0.62), M["minnan_wood"], bevel=0.008, parent=wg)
    box_obj("WS_Shop_DoorGl", (0.00, -0.315, 0.40), (0.22, 0.025, 0.46), M["shop_interior"], bevel=0.004, parent=wg)

    # 4 Authentic Minnan "Chuzhuan Rushi" (出砖入石) Alternating Red-Brick & White Granite Qilou Columns!
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        box_obj(f"WS_ColBase_{idx}", (px, -D / 2.0 + 0.08, 0.12), (0.17, 0.17, 0.24), M["minnan_white_stone"], bevel=0.010, parent=wg)
        box_obj(f"WS_ColRed1_{idx}", (px, -D / 2.0 + 0.08, 0.34), (0.14, 0.14, 0.20), M["minnan_red_brick"], bevel=0.010, parent=wg)
        box_obj(f"WS_ColWht1_{idx}", (px, -D / 2.0 + 0.08, 0.50), (0.15, 0.15, 0.12), M["minnan_white_stone"], bevel=0.008, parent=wg)
        box_obj(f"WS_ColRed2_{idx}", (px, -D / 2.0 + 0.08, 0.67), (0.14, 0.14, 0.22), M["minnan_red_brick"], bevel=0.010, parent=wg)

    # Striped Minnan red & cream canvas awning (outer edge y_world = -0.94 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["minnan_red_tile"] if si % 2 == 0 else M["minnan_white_stone"]
        box_obj(f"WS_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.10), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=wg)

    # Outdoor West Street Sidewalk Tables & Crimson Stools with Noodle-Paste Bowls (面线糊 + 油条)!
    # Strictly at y_local = -0.68 -> y_world = -0.90 >= -1.12!
    for idx, tx in enumerate((-0.62, 0.44)):
        ty = -D / 2.0 - 0.15
        cyl_obj(f"WS_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["minnan_wood"], vertices=16, parent=wg)
        cyl_obj(f"WS_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["minnan_wood"], vertices=10, parent=wg)
        # White porcelain bowl of 面线糊 + crispy golden 油条
        cyl_obj(f"WS_NoodleBowl_{idx}", (tx - 0.024, ty, 0.225), 0.036, 0.032, M["noodle_bowl"], vertices=12, radius2=0.044, parent=wg)
        box_obj(f"WS_Youtiao_{idx}", (tx + 0.036, ty + 0.01, 0.220), (0.048, 0.018, 0.016), M["youtiao_gold"], bevel=0.005, rotation=(0, 0, math.radians(24)), parent=wg)
        for dx, smat in ((-0.132, M["stool_red"]), (0.132, M["stool_red"])):
            cyl_obj(f"WS_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=wg)

    # 2. Upper Floor: Iconic Minnan Red-Brick + White Granite Striped Wall (出砖入石)!
    z_u = H_g + H_u / 2.0
    box_obj("WS_Upper_Core", (0.0, 0.05, z_u), (W, D - 0.10, H_u), M["minnan_red_brick"], bevel=0.020, parent=wg)
    # Crisp horizontal white granite stringcourses & alternating corner quoins ("出砖入石" signature!)
    box_obj("WS_Granite_Belt1", (0.0, 0.02, H_g + 0.025), (W + 0.08, D + 0.04, 0.070), M["minnan_white_stone"], bevel=0.012, parent=wg)
    box_obj("WS_Granite_Belt2", (0.0, 0.02, H_g + 0.34),  (W + 0.03, D - 0.06, 0.062), M["minnan_white_stone"], bevel=0.008, parent=wg)
    box_obj("WS_Granite_Belt3", (0.0, 0.02, H_g + 0.68),  (W + 0.03, D - 0.06, 0.062), M["minnan_white_stone"], bevel=0.008, parent=wg)
    box_obj("WS_Granite_Cornice", (0.0, 0.02, H_g + H_u + 0.02), (W + 0.10, D + 0.06, 0.070), M["minnan_white_stone"], bevel=0.012, parent=wg)
    # Alternating white granite corner quoins on all 4 upper corners
    for qi in range(4):
        qz = H_g + 0.16 + qi * 0.19
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                box_obj(f"WS_Quoin_{qi}_{sx:.0f}_{sy:.0f}", (sx * (W / 2.0 - 0.04), sy * ((D - 0.10) / 2.0 - 0.02) + 0.05, qz), (0.14, 0.10, 0.09), M["minnan_white_stone"], bevel=0.008, parent=wg)

    # 3 Arched Minnan Upper Windows with Dark-Green Shutters + Clerestory Transoms (uses Mat_Bamboo_Glass!)
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"WS_UWinFrame_{bi}", (bx, -D / 2.0 + 0.03, z_u + 0.04), (0.42, 0.04, 0.48), M["minnan_white_stone"], bevel=0.008, parent=wg)
        box_obj(f"WS_UWinGlass_{bi}", (bx, -D / 2.0 + 0.015, z_u + 0.01), (0.32, 0.022, 0.34), wmat, bevel=0.004, parent=wg)
        # Glazed upper clerestory transom (Mat_Bamboo_Glass)
        box_obj(f"WS_UWinTrans_{bi}", (bx, -D / 2.0 + 0.014, z_u + 0.22), (0.32, 0.020, 0.08), M["bamboo_glass"], bevel=0.003, parent=wg)
        # Classic Minnan dark-green louvered wooden side shutters
        for side in (-1.0, 1.0):
            box_obj(f"WS_Shutter_{bi}_{side:.0f}", (bx + side * 0.22, -D / 2.0 + 0.01, z_u + 0.04), (0.08, 0.024, 0.44), M["qz_shutter_green"], bevel=0.004, parent=wg)

    # Right Side Elevation (facing Road B): White-stone framed lit window + ground window
    box_obj("WS_SideWin_Frame", (W / 2.0 + 0.010, 0.05, z_u + 0.04), (0.036, 0.42, 0.46), M["minnan_white_stone"], bevel=0.008, parent=wg)
    box_obj("WS_SideWin_Glass", (W / 2.0 + 0.020, 0.05, z_u + 0.04), (0.022, 0.32, 0.36), M["window_lit_warm"], bevel=0.004, parent=wg)
    box_obj("WS_SideWin_G",     (W / 2.0 - 0.04, 0.10, 0.40), (0.04, 0.40, 0.44), M["podium_glass"], bevel=0.008, parent=wg)

    # 3. Iconic Minnan Terracotta Red-Tile Roof with Sweeping Forked Swallowtail Ridges (燕尾脊)!
    z_r = H_g + H_u + 0.04
    box_obj("WS_Roof_Front", (0.0, -0.27, z_r + 0.16), (W + 0.16, 0.66, 0.062), M["minnan_red_tile"], bevel=0.012, rotation=(math.radians(22), 0, 0), parent=wg)
    box_obj("WS_Roof_Back",  (0.0,  0.27, z_r + 0.16), (W + 0.16, 0.66, 0.062), M["minnan_red_tile"], bevel=0.012, rotation=(math.radians(-22), 0, 0), parent=wg)
    box_obj("WS_Roof_CoreL", (0.0,  0.00, z_r + 0.06), (W - 0.06, D - 0.24, 0.14), M["minnan_red_brick"], bevel=0.008, parent=wg)
    box_obj("WS_Roof_CoreU", (0.0,  0.00, z_r + 0.17), (W - 0.06, 0.44, 0.12), M["minnan_red_brick"], bevel=0.008, parent=wg)
    # Sweeping upturned forked Swallowtail Ridge (燕尾脊) crowning the roof!
    build_swallowtail_ridge("WS_Swallowtail", z_r + 0.30, half_span=W * 0.50, y_off=0.0, tile_mat=M["minnan_red_tile"], trim_mat=M["minnan_white_stone"], parent=wg, scale=1.0)
    # Ornamental center ceramic pearl on swallowtail saddle
    sphere_obj("WS_Ridge_Pearl", (0.0, 0.0, z_r + 0.37), 0.042, M["minnan_gold"], subdivisions=2, parent=wg)

    # 4. Crisp Chinese Signboards (ALL via sign_box — non-mirrored!)
    # (a) Main Fascia: 面线糊
    sign_box("Sign_QZ_Main", (0.0, -D / 2.0 - 0.06, H_g + 0.05), (1.16, 0.07, 0.33), M["qz_main_sign"], M["minnan_gold"], face_axis="y", parent=wg)
    # (b) Left Projecting Vertical: 西街
    sign_box("Sign_QZ_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.44), (0.27, 0.08, 0.64), M["qz_vert_sign"], M["minnan_wood"], face_axis="y", parent=wg)
    for bz in (H_g + 0.24, H_g + 0.62):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=wg)
    # (c) Right Side Street Plaque facing Road B: 簪花
    sign_box("Sign_QZ_Side", (W / 2.0 + 0.048, 0.12, H_g + 0.04), (0.07, 0.62, 0.26), M["qz_side_sign"], M["minnan_gold"], face_axis="x", parent=wg)

    # 5. Complete 360° Back Courtyard Elevation
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"WS_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=wg)
        box_obj(f"WS_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.36, 0.055, 0.034), M["minnan_white_stone"], bevel=0.006, parent=wg)
    box_obj("WS_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.042, 0.60), M["minnan_wood"], bevel=0.008, parent=wg)
    box_obj("WS_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.030, 0.64), M["minnan_white_stone"], bevel=0.006, parent=wg)
    sign_box("Sign_QZ_Back", (0.28, D / 2.0 + 0.06, 0.80), (0.64, 0.065, 0.25), M["qz_back_sign"], M["minnan_gold"], face_axis="y", parent=wg)
    for idx, ax in enumerate((-0.68, 0.68)):
        box_obj(f"WS_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=wg)
        cyl_obj(f"WS_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=wg)

    # 6. Four Swaying Crimson Minnan Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.06!
    for i, lx in enumerate((-0.80, -0.27, 0.27, 0.80)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.13, H_g - 0.08), parent=wg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["minnan_gold"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.068, 0.068, 0.086), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["minnan_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["minnan_gold"], vertices=10, parent=lg)

    return wg


# ---------------------------------------------------------------------------
# Quanzhou Street DNA: Minnan Swallowtail Shelter (RIGHT), '刺桐' Totem & Citong Trees
# ---------------------------------------------------------------------------
def build_quanzhou_street_features(root, M):
    fg = make_empty("Quanzhou_Street_Features", parent=root)

    # 1. Minnan Red-Brick Swallowtail Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B!
    shg = make_empty("Minnan_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.54, 0.04), M["minnan_white_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        box_obj(f"Shelter_PostBase_{px:.2f}", (px, -0.18, 0.14), (0.095, 0.095, 0.24), M["minnan_white_stone"], bevel=0.008, parent=shg)
        box_obj(f"Shelter_PostRed_{px:.2f}",  (px, -0.18, 0.56), (0.080, 0.080, 0.62), M["minnan_red_brick"], bevel=0.008, parent=shg)
    # Minnan red-tile pitched shelter roof crowned with miniature Swallowtail Ridge (燕尾脊)!
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.90), (1.42, 0.36, 0.050), M["minnan_red_tile"], bevel=0.012, rotation=(math.radians(17), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.14, 0.90), (1.42, 0.36, 0.050), M["minnan_red_tile"], bevel=0.012, rotation=(math.radians(-17), 0, 0), parent=shg)
    build_swallowtail_ridge("Shelter_Swallowtail", 0.96, half_span=0.64, y_off=-0.02, tile_mat=M["minnan_red_tile"], trim_mat=M["minnan_white_stone"], parent=shg, scale=0.72)
    # Illuminated Transit Map Box facing Road B
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.00, 0.065, 0.58), M["minnan_red_brick"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.88, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.88, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat",   (0.0,  0.04, 0.17), (0.84, 0.18, 0.036), M["minnan_wood"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.045, 0.14, 0.15), M["minnan_white_stone"], bevel=0.005, parent=shg)

    # 2. Quanzhou Crimson '刺桐' Metro Totem at (-2.12, -0.94)
    mg = make_empty("Quanzhou_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["silk_crimson"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["minnan_gold"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["minnan_white_stone"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["silk_crimson"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blazing Crimson Erythrina / Citong (刺桐花) Blooming Trees — Quanzhou's legendary City Flower!
    citong_canopy = [M["citong_crimson"], M["foliage_green"], M["citong_scarlet"], M["foliage_light"]]
    build_tree_generic("Tree_Citong_Boulevard",  (-2.55, -3.35, 0.0), 0.96, M["tree_bark"], citong_canopy, M, fg, bloom_mat=M["citong_crimson"], seed=5951, style="round")
    build_tree_generic("Tree_Citong_BackPlaza",  (-3.36, -0.15, 0.0), 0.92, M["tree_bark"], citong_canopy, M, fg, bloom_mat=M["citong_scarlet"], seed=5952, style="round")
    build_tree_generic("Tree_Citong_RightFront", ( 3.44, -3.32, 0.0), 0.78, M["tree_bark"], citong_canopy, M, fg, bloom_mat=M["citong_crimson"], seed=5953, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_quanzhou_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_quanzhou_textures()
    M = create_quanzhou_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=595, bush_accent_mat=M["citong_crimson"])
    build_kaiyuan_twin_pagodas(root, M)
    build_quanzhou_bell_tower(root, M)
    build_west_street_arcade(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["silk_crimson"],
        portal_accent_mat=M["minnan_gold"],
        flower_mats=[M["citong_crimson"], M["citong_scarlet"], M["citong_coral"]],
        seed=596,
    )
    build_quanzhou_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["qz_shutter_green"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Quanzhou Vehicles:
    #   - Vibrant Yellow-Blue Quanzhou Taxi (泉州黄蓝出租车)
    #   - Iconic Little White Bus / Xiaobai (泉州小白观光车 — crisp white & sky-blue!)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["taxi_yellow"],   M["taxi_blue"],    M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["xiaobai_white"], M["xiaobai_blue"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.22, 2.05, 6.08), loc2=(1.60, 2.55, 4.70))

    setup_studio_and_export(
        root,
        city_slug="quanzhou",
        opts=opts,
        sky_top="#6eb0ea",
        sky_mid="#cce6f8",
        sky_bot="#f6efe2",
        ortho_scale=13.6,
        target_z=1.80,
    )


if __name__ == "__main__":
    build_quanzhou_diorama()
