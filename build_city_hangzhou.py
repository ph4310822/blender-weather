"""Hangzhou (杭州) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Hangzhou Gate "H" Twin-Wing Towers (杭州之门双翼地标) — iconic twin silver-sapphire curved wing
                towers linked by a sweeping catenary silver sky-arch ("H" silhouette, z = 0..5.2) with glowing
                cyan/magenta Olympic-CBD LED spines
  - Back-Right: West Lake Leifeng Pagoda (西湖雷峰塔) — majestic 5-tier octagonal bronze-gold & dark-copper
                upturned-eave pagoda rising from a terraced West Lake stone plinth with emerald lotus water rim
  - Front-Ctr:  Hefang Street Song-Dynasty Longjing Tea House (河坊街宋韵龙井茶楼) — Song dark-timber beams,
                cream plaster, celadon trim, upturned dark grey tiles, Longjing tea tables, 4 swaying lanterns,
                crisp CoreText signs (西湖龙井 / 河坊街 / 断桥雪 / 宋韵茶) & 360° back courtyard wall
  - Elevated:   Hangzhou Metro Line 1 (white + vibrant magenta-pink stripe) + pink lotus viaduct planters
  - Street:     Hangzhou Teal-Mint & Silver Taxi + magenta-white shuttle, Hangzhou Metro red 'm' totem,
                Song-eave bus shelter on LEFT sidewalk (-2.26, -3.34), West Lake Weeping Willows + pink peach-
                blossom accents, alluvial earth soil base

Outputs:
  models/hangzhou.blend, models/hangzhou.glb, models/hangzhou_preview.png
"""

from pathlib import Path
import math
import random
import sys

import bpy
import bmesh
from mathutils import Vector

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
    extruded_rounded_poly,
    rounded_rect_points,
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


def generate_hangzhou_textures():
    textures = generate_common_textures(seed=4096, sidewalk_tint=(0.81, 0.81, 0.79))

    textures["hz_main_sign"] = make_cjk_sign_image(
        "Tex_HZ_Main_Sign",
        "西湖龙井",
        bg_hex="#154540",
        fg_hex="#ffe688",
        border_hex="#d9b24c",
        width=576,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["hz_vert_sign"] = make_cjk_sign_image(
        "Tex_HZ_Vert_Sign",
        "河坊街",
        bg_hex="#4d261c",
        fg_hex="#fff4d4",
        border_hex="#d9a646",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    textures["hz_side_sign"] = make_cjk_sign_image(
        "Tex_HZ_Side_Sign",
        "断桥雪",
        bg_hex="#1c344f",
        fg_hex="#f2f8fa",
        border_hex="#7cc7bf",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["hz_back_sign"] = make_cjk_sign_image(
        "Tex_HZ_Back_Sign",
        "宋韵茶",
        bg_hex="#1b3b39",
        fg_hex="#ffe899",
        border_hex="#73bfb2",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_HZ_Metro_Logo",
        "m",
        bg_hex="#d61f2c",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_hangzhou_materials(textures, night_mode=False):
    M = create_base_materials(
        textures,
        soil_mid_hex="#b58356",
        soil_dark_hex="#5c4b40",
        night_mode=night_mode,
    )
    em_sign = 2.6 if night_mode else 0.18

    M.update({
        # Leifeng Pagoda Bronze-Gold & Dark-Copper Palette
        "leifeng_copper": make_mat("Mat_HZ_Leifeng_Copper", hex_col("#4b392b"), roughness=0.38, metallic=0.58),
        "leifeng_bronze": make_mat("Mat_HZ_Leifeng_Bronze", hex_col("#b8863c"), roughness=0.32, metallic=0.66),
        "leifeng_gold": make_mat("Mat_HZ_Leifeng_Gold", hex_col("#e8b948"), roughness=0.28, metallic=0.70),
        "westlake_stone": make_mat("Mat_HZ_Lake_Stone", hex_col("#c2bfb8"), roughness=0.76),
        "westlake_water": make_mat("Mat_HZ_Lake_Water", hex_col("#1d8a7a"), roughness=0.10, specular=0.86, coat=0.75),

        # Song-Dynasty Hefang Street Palette (宋韵青瓷 + 深木 + 素墙 + 黛瓦)
        "song_cream": make_mat("Mat_HZ_Song_Cream", hex_col("#f2eadc"), roughness=0.64),
        "song_timber": make_mat("Mat_HZ_Song_Timber", hex_col("#4a2d1f"), roughness=0.54),
        "song_tile": make_mat("Mat_HZ_Song_Tile", hex_col("#363d47"), roughness=0.52),
        "song_celadon": make_mat("Mat_HZ_Song_Celadon", hex_col("#6fb5aa"), roughness=0.34, coat=0.35),

        # Signs (WebGL contract names!)
        "hz_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#154540"), roughness=0.26, emission_strength=em_sign, image=textures["hz_main_sign"], image_emission=True),
        "hz_vert_sign": make_mat("Mat_PA_Sign", hex_col("#4d261c"), roughness=0.26, emission_strength=em_sign, image=textures["hz_vert_sign"], image_emission=True),
        "hz_side_sign": make_mat("Mat_Neon_Pink", hex_col("#1c344f"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["hz_side_sign"], image_emission=True),
        "hz_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#1b3b39"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["hz_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#d61f2c"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "metro_magenta": make_mat("Mat_HZ_Metro_Magenta", hex_col("#e62c7a"), roughness=0.24, metallic=0.20, coat=0.50),
        "taxi_teal": make_mat("Mat_HZ_Taxi_Teal", hex_col("#1ca69a"), roughness=0.22, coat=0.58),
        "taxi_silver": make_mat("Mat_HZ_Taxi_Silver", hex_col("#dce2e8"), roughness=0.26, metallic=0.38, coat=0.50),
        "shuttle_magenta": make_mat("Mat_HZ_Shuttle_Magenta", hex_col("#d93878"), roughness=0.26, coat=0.48),

        # West Lake Flora (Weeping Willows + Pink Lotus & Peach Blossom)
        "willow_green": make_mat("Mat_HZ_Willow_Green", hex_col("#4da348"), roughness=0.62),
        "willow_light": make_mat("Mat_HZ_Willow_Light", hex_col("#76c45a"), roughness=0.60),
        "peach_pink": make_mat("Mat_HZ_Peach_Pink", hex_col("#f782aa"), roughness=0.46),
        "lotus_rose": make_mat("Mat_HZ_Lotus_Rose", hex_col("#f0548b"), roughness=0.46),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Hangzhou Gate "H" Twin-Wing Towers (杭州之门双翼地标)
# ---------------------------------------------------------------------------
def _build_wing_tower(name, sgn, M, parent):
    """One curved silver-sapphire wing tower of Hangzhou Gate (z = 0.36 .. 5.20)."""
    n_seg = 20
    n_u = 18
    z0, z1 = 0.36, 5.20

    def wing_center(f):
        # Iconic sweeping "H" twin wings: bow gently inward at waist (f≈0.48), flare gracefully at crown!
        x = sgn * (0.64 - 0.11 * math.sin(f * math.pi) + 0.08 * (f ** 2.2))
        y = 0.0
        z = z0 + f * (z1 - z0)
        return x, y, z

    def wing_radii(f):
        # Aerodynamic wing section tapering sharply near the winged apex
        rx = 0.28 * (1.0 - 0.36 * (f ** 1.35))
        ry = 0.42 * (1.0 + 0.08 * math.sin(f * math.pi) - 0.30 * (f ** 1.4))
        return rx, ry

    bm = bmesh.new()
    rings = []
    for si in range(n_seg + 1):
        f = si / n_seg
        cx, cy, cz = wing_center(f)
        rx, ry = wing_radii(f)
        ring = []
        for ui in range(n_u):
            th = (ui / n_u) * 2.0 * math.pi
            # Wing teardrop-lens cross-section
            px = math.cos(th) * rx
            py = math.sin(th) * ry * (0.90 + 0.10 * abs(math.sin(th)))
            # Slanted architectural wing tip at top!
            z_mod = cz + (0.14 * sgn * (px / max(rx, 0.05)) * (f ** 4))
            ring.append(bm.verts.new((cx + px, cy + py, z_mod)))
        rings.append(ring)
    bm.verts.ensure_lookup_table()
    for si in range(n_seg):
        for ui in range(n_u):
            uj = (ui + 1) % n_u
            bm.faces.new([rings[si][ui], rings[si][uj], rings[si + 1][uj], rings[si + 1][ui]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_Glass", bm, M["pa_glass"], parent=parent, smooth=True)

    # Outer Wing Silver Structural Rib + Olympic CBD Cyan/Magenta LED Spine!
    outer_pts = []
    inner_pts = []
    front_pts = []
    for si in range(n_seg + 1):
        f = si / n_seg
        cx, cy, cz = wing_center(f)
        rx, ry = wing_radii(f)
        outer_pts.append((cx + sgn * (rx + 0.015), cy, cz + (0.14 * (f ** 4))))
        inner_pts.append((cx - sgn * (rx + 0.012), cy, cz - (0.12 * (f ** 4))))
        front_pts.append((cx, cy - ry - 0.012, cz))
    tube_curve(f"{name}_OuterSpine", outer_pts, 0.022, M["pa_steel"], parent=parent, bevel_res=3)
    tube_curve(f"{name}_InnerSpine", inner_pts, 0.018, M["pa_steel"], parent=parent, bevel_res=2)
    tube_curve(f"{name}_FrontLED",   front_pts, 0.020, M["cbd_led_cyan"] if sgn < 0 else M["cbd_led_magenta"], parent=parent, bevel_res=3)
    back_pts = [(p[0], -p[1], p[2]) for p in front_pts]
    tube_curve(f"{name}_BackLED",    back_pts,  0.018, M["cbd_led_magenta"] if sgn < 0 else M["cbd_led_cyan"], parent=parent, bevel_res=2)

    # Horizontal Silver Floor Ribs + Flush Lit Office Windows
    rng = random.Random(510 if sgn < 0 else 520)
    for fi in range(1, 10):
        f = fi / 10.2
        cx, cy, cz = wing_center(f)
        rx, ry = wing_radii(f)
        ring_pts = []
        for ui in range(n_u + 1):
            th = ((ui % n_u) / n_u) * 2.0 * math.pi
            px = math.cos(th) * rx * 1.03
            py = math.sin(th) * ry * 1.03 * (0.90 + 0.10 * abs(math.sin(th)))
            ring_pts.append((cx + px, cy + py, cz))
        tube_curve(f"{name}_Rib_{fi}", ring_pts, 0.011, M["pa_steel"], parent=parent, bevel_res=2)
        if rng.random() < 0.72:
            wmat = M["window_lit_warm"] if fi % 2 == 0 else M["window_lit_soft"]
            box_obj(f"{name}_WinF_{fi}", (cx, cy - ry * 0.90, cz - 0.16), (rx * 0.95, 0.022, 0.085), wmat, bevel=0.004, parent=parent)
            box_obj(f"{name}_WinB_{fi}", (cx, cy + ry * 0.90, cz - 0.16), (rx * 0.90, 0.022, 0.085), M["window_lit_soft"], bevel=0.004, parent=parent)

    # Glowing Crown Wing Rim
    cx, cy, cz = wing_center(1.0)
    rx, ry = wing_radii(1.0)
    crown_pts = []
    for ui in range(n_u + 1):
        th = ((ui % n_u) / n_u) * 2.0 * math.pi
        px = math.cos(th) * rx * 1.04
        py = math.sin(th) * ry * 1.04 * (0.90 + 0.10 * abs(math.sin(th)))
        crown_pts.append((cx + px, cy + py, cz + 0.14 * sgn * (px / max(rx, 0.05))))
    tube_curve(f"{name}_CrownLED", crown_pts, 0.022, M["bamboo_crown"], parent=parent, bevel_res=3)


def build_hangzhou_gate(root, M):
    # Rotated +26° to open the unmistakable "H" twin-wing & catenary arch broadside toward hero camera! y_max <= 2.25!
    hg = make_empty("Landmark_Hangzhou_Gate", location=(-2.38, 1.24, 0.0), parent=root)
    hg.rotation_euler = (0.0, 0.0, math.radians(26.0))

    # 1. Stepped Olympic CBD Plaza & Twin Glass Podiums
    pod_pts = rounded_rect_points(-1.10, -0.52, 1.10, 0.52, 0.18, 0.18, 0.18, 0.18, arc_steps=8)
    extruded_rounded_poly("HG_Plaza_Base", pod_pts, 0.0, 0.12, M["westlake_stone"], parent=hg, bevel=0.014)
    for sgn, tag in ((-1.0, "L"), (1.0, "R")):
        box_obj(f"HG_Podium_{tag}", (sgn * 0.64, 0.0, 0.24), (0.64, 0.84, 0.28), M["podium_glass"], bevel=0.016, parent=hg)
        box_obj(f"HG_PodiumCap_{tag}", (sgn * 0.64, 0.0, 0.39), (0.68, 0.88, 0.05), M["pa_steel"], bevel=0.010, parent=hg)

    # 2. Twin Curved Silver-Sapphire Wing Towers
    _build_wing_tower("HG_Wing_L", -1.0, M, hg)
    _build_wing_tower("HG_Wing_R",  1.0, M, hg)

    # 3. Iconic Sweeping Catenary Silver Sky-Arch ("H" Crossbar, z ≈ 2.22..2.80)!
    n_arc = 16
    bm = bmesh.new()
    arc_rings = []
    for i in range(n_arc + 1):
        u = -1.0 + 2.0 * (i / n_arc)
        ax = u * 0.60
        # Swooping catenary dip in the middle, rising gracefully into both wings!
        az_mid = 2.48 + 0.36 * (u ** 2)
        half_h = 0.18 + 0.16 * (u ** 2)
        half_y = 0.24 - 0.03 * (1.0 - u ** 2)
        ring = [
            bm.verts.new((ax, -half_y, az_mid - half_h)),
            bm.verts.new((ax,  half_y, az_mid - half_h)),
            bm.verts.new((ax,  half_y, az_mid + half_h)),
            bm.verts.new((ax, -half_y, az_mid + half_h)),
        ]
        arc_rings.append(ring)
    bm.verts.ensure_lookup_table()
    for i in range(n_arc):
        for j in range(4):
            jn = (j + 1) % 4
            bm.faces.new([arc_rings[i][j], arc_rings[i][jn], arc_rings[i + 1][jn], arc_rings[i + 1][j]])
    bm.faces.new(list(reversed(arc_rings[0])))
    bm.faces.new(arc_rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("HG_Catenary_Arch_Glass", bm, M["bamboo_glass"], parent=hg, smooth=False)

    # Glowing Catenary Silver Structural Ribs & Cyan/Magenta Arch LED Ribbons!
    for y_sign, y_tag in ((-1.0, "F"), (1.0, "B")):
        top_pts = []
        bot_pts = []
        for i in range(n_arc + 1):
            u = -1.0 + 2.0 * (i / n_arc)
            ax = u * 0.58
            az_mid = 2.48 + 0.36 * (u ** 2)
            half_h = 0.18 + 0.16 * (u ** 2)
            half_y = 0.24 - 0.03 * (1.0 - u ** 2)
            top_pts.append((ax, y_sign * (half_y + 0.018), az_mid + half_h))
            bot_pts.append((ax, y_sign * (half_y + 0.018), az_mid - half_h))
        tube_curve(f"HG_ArchTopLED_{y_tag}", top_pts, 0.020, M["cbd_led_cyan"], parent=hg, bevel_res=3)
        tube_curve(f"HG_ArchBotLED_{y_tag}", bot_pts, 0.022, M["cbd_led_magenta"], parent=hg, bevel_res=3)

    return hg


# ---------------------------------------------------------------------------
# Landmark #2: West Lake Leifeng Pagoda (西湖雷峰塔)
# ---------------------------------------------------------------------------
def build_leifeng_pagoda(root, M):
    # Back-right: x in [-0.60, 1.10], y in [0.77, 2.19] -> y_max = 2.19 <= 2.42!
    lg = make_empty("Landmark_Leifeng_Pagoda", location=(0.25, 1.48, 0.0), parent=root)

    # 1. Emerald West Lake Lotus Water Rim & Stone Curb (1.70 x 1.40) — clear gleaming emerald water!
    lake_pts = rounded_rect_points(-0.85, -0.70, 0.85, 0.70, 0.18, 0.18, 0.18, 0.18, arc_steps=8)
    extruded_rounded_poly("LF_Lake_Base",  lake_pts, 0.0, 0.085, M["westlake_stone"], parent=lg, bevel=0.012)
    w_pts = rounded_rect_points(-0.77, -0.62, 0.77, 0.62, 0.14, 0.14, 0.14, 0.14, arc_steps=8)
    extruded_rounded_poly("LF_Lake_Water", w_pts, 0.080, 0.126, M["westlake_water"], parent=lg, bevel=0.004)
    box_obj("LF_Coping_F", (0.0, -0.66, 0.122), (1.52, 0.085, 0.072), M["westlake_stone"], bevel=0.010, parent=lg)
    box_obj("LF_Coping_B", (0.0,  0.66, 0.122), (1.52, 0.085, 0.072), M["westlake_stone"], bevel=0.010, parent=lg)
    box_obj("LF_Coping_L", (-0.81, 0.0, 0.122), (0.085, 1.22, 0.072), M["westlake_stone"], bevel=0.010, parent=lg)
    box_obj("LF_Coping_R", ( 0.81, 0.0, 0.122), (0.085, 1.22, 0.072), M["westlake_stone"], bevel=0.010, parent=lg)

    # Floating West Lake Lotus Pads & Pink Blossoms around the emerald water rim!
    for li, (lx, ly) in enumerate(((-0.58, -0.42), (0.58, -0.40), (-0.60, 0.38), (0.58, 0.40), (-0.36, -0.50), (0.36, -0.50))):
        cyl_obj(f"LF_LotusPad_{li}", (lx, ly, 0.135), 0.082, 0.012, M["foliage_green"], vertices=14, parent=lg)
        if li % 2 == 0:
            sphere_obj(f"LF_LotusBloom_{li}", (lx, ly, 0.158), (0.042, 0.042, 0.030), M["lotus_rose"], subdivisions=2, parent=lg)

    # 2. Terraced Sunset-Hill (夕照山) Octagonal Stone Foundation Plinth (z = 0.12 .. 0.56)
    cyl_obj("LF_Plinth_Low",  (0.0, 0.02, 0.26), 0.66, 0.28, M["westlake_stone"], vertices=8, smooth=False, bevel=0.014, parent=lg)
    cyl_obj("LF_Plinth_High", (0.0, 0.02, 0.48), 0.56, 0.18, M["westlake_stone"], vertices=8, smooth=False, bevel=0.012, parent=lg)
    cyl_obj("LF_Plinth_Rail", (0.0, 0.02, 0.59), 0.54, 0.055, M["song_cream"],     vertices=8, smooth=False, bevel=0.008, parent=lg)
    # Front ceremonial stone staircase descending toward front plaza
    for si in range(3):
        box_obj(f"LF_Stair_{si}", (0.0, -0.46 - si * 0.06, 0.44 - si * 0.11), (0.28, 0.09, 0.10), M["westlake_stone"], bevel=0.006, parent=lg)

    # 3. Majestic 5-Tier Octagonal Bronze-Gold & Dark-Copper Upturned-Eave Pagoda (z = 0.58 .. 3.55)!
    tiers = [
        # (z_bot, height, body_r, eave_r, eave_h)
        (0.58, 0.56, 0.44, 0.68, 0.17),
        (1.20, 0.52, 0.39, 0.62, 0.16),
        (1.78, 0.48, 0.34, 0.55, 0.15),
        (2.32, 0.44, 0.29, 0.48, 0.14),
        (2.82, 0.40, 0.24, 0.42, 0.16),
    ]
    for ti, (zb, th, br, er, eh) in enumerate(tiers):
        zc = zb + th * 0.5
        # Bronze-gold octagonal pagoda core
        cyl_obj(f"LF_Core_{ti}", (0.0, 0.02, zc), br, th, M["leifeng_bronze"], vertices=8, smooth=False, bevel=0.008, parent=lg)
        # 8 Dark-Copper Corner Columns at exact octagon vertices + Warm-Golden Gallery Windows on the 8 flat faces!
        for k in range(8):
            th_a = (k / 8.0) * 2.0 * math.pi
            px = math.cos(th_a) * (br * 1.00)
            py = 0.02 + math.sin(th_a) * (br * 1.00)
            cyl_obj(f"LF_Col_{ti}_{k}", (px, py, zc), 0.017, th, M["leifeng_copper"], vertices=8, parent=lg)

            th_f = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
            wx = math.cos(th_f) * (br * 0.925)
            wy = 0.02 + math.sin(th_f) * (br * 0.925)
            wmat = M["shop_interior"] if (ti + k) % 2 == 0 else M["window_lit_warm"]
            box_obj(
                f"LF_Win_{ti}_{k}",
                (wx, wy, zc + 0.02),
                (0.026, br * 0.40, th * 0.58),
                wmat,
                bevel=0.004,
                rotation=(0, 0, th_f),
                parent=lg,
            )

        # Sweeping Dark-Copper Octagonal Eave Skirt + Seamlessly Welded Upturned Golden Flying Corners!
        ze = zb + th + eh * 0.35
        cyl_obj(f"LF_Eave_{ti}", (0.0, 0.02, ze), er, eh, M["leifeng_copper"], vertices=8, radius2=br * 0.88, smooth=False, bevel=0.010, parent=lg)
        # Signature Leifeng Sunset Golden LED Rim under every tier!
        cyl_obj(f"LF_EaveGoldLED_{ti}", (0.0, 0.02, zb + th + 0.01), er * 0.91, 0.024, M["cbd_led_gold"], vertices=8, smooth=False, parent=lg)
        for k in range(8):
            th_a = (k / 8.0) * 2.0 * math.pi
            tx = math.cos(th_a) * (er * 0.98)
            ty = 0.02 + math.sin(th_a) * (er * 0.98)
            box_obj(
                f"LF_Tip_{ti}_{k}",
                (tx, ty, zb + th + 0.032),
                (0.095, 0.044, 0.028),
                M["leifeng_gold"],
                bevel=0.005,
                rotation=(0, math.radians(-24), th_a),
                parent=lg,
            )

    # 4. Golden Octagonal Crown Cap & Tall Ornate Pagoda Spire (z = 3.38 .. 4.18)
    cyl_obj("LF_TopCap",   (0.0, 0.02, 3.46), 0.24, 0.24, M["leifeng_copper"], vertices=8, radius2=0.055, smooth=False, parent=lg)
    cyl_obj("LF_Spire",    (0.0, 0.02, 3.84), 0.032, 0.58, M["leifeng_gold"], vertices=14, radius2=0.008, parent=lg)
    sphere_obj("LF_Orb1",  (0.0, 0.02, 3.66), 0.062, M["leifeng_gold"], subdivisions=2, parent=lg)
    sphere_obj("LF_Orb2",  (0.0, 0.02, 3.92), 0.048, M["leifeng_gold"], subdivisions=2, parent=lg)
    sphere_obj("LF_TipLED",(0.0, 0.02, 4.14), 0.044, M["cbd_led_gold"], subdivisions=2, parent=lg)

    return lg


# ---------------------------------------------------------------------------
# Hero Street Building: Hefang Street Song-Dynasty Longjing Tea House
# ---------------------------------------------------------------------------
def build_hefang_teahouse(root, M):
    qg = make_empty("Hero_Hefang_Teahouse", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.16, 1.12
    H_g, H_u = 0.78, 0.84

    # 1. Ground Floor Song-Dynasty Dark Timber & Cream Plaster Storefront
    box_obj("HF_Stone_Base",  (0.0, 0.0, 0.055), (W + 0.06, D + 0.04, 0.11), M["westlake_stone"], bevel=0.012, parent=qg)
    box_obj("HF_Ground_Core", (0.0, 0.04, H_g / 2.0), (W, D - 0.08, H_g), M["song_cream"], bevel=0.018, parent=qg)
    # Warm glowing Longjing tea-house hall + wooden lattice doors
    box_obj("HF_Shop_Glow", (0.0, -D / 2.0 + 0.01, 0.40), (W - 0.30, 0.05, 0.54), M["shop_interior"], bevel=0.008, parent=qg)
    for mx in (-0.70, -0.35, 0.0, 0.35, 0.70):
        box_obj(f"HF_Mullion_{mx:.2f}", (mx, -D / 2.0 - 0.012, 0.40), (0.032, 0.036, 0.56), M["song_timber"], bevel=0.005, parent=qg)
    # Signature Song Celadon Fascia Accent Band above storefront!
    box_obj("HF_Celadon_Band", (0.0, -D / 2.0 - 0.015, H_g - 0.06), (W + 0.04, 0.045, 0.075), M["song_celadon"], bevel=0.006, parent=qg)
    for px in (-0.98, -0.34, 0.34, 0.98):
        cyl_obj(f"HF_Col_{px:.2f}", (px, -D / 2.0 - 0.02, H_g / 2.0), 0.042, H_g, M["song_timber"], vertices=12, parent=qg)

    # Song-Style Grey-Tile Ground Eave (strictly inside y >= -0.94!)
    box_obj("HF_Mid_Eave", (0.0, -D / 2.0 - 0.11, H_g + 0.01), (W + 0.16, 0.30, 0.050), M["song_tile"], bevel=0.012, rotation=(math.radians(16), 0, 0), parent=qg)

    # Sidewalk Song Wooden Tea Tables & Celadon Longjing Teapots (clear of Anim_Pedestrian_2!)
    for idx, tx in enumerate((-0.60, 0.34)):
        ty = -D / 2.0 - 0.15
        box_obj(f"HF_TeaTable_{idx}", (tx, ty, 0.20), (0.22, 0.18, 0.026), M["song_timber"], bevel=0.006, parent=qg)
        for lx in (-0.08, 0.08):
            box_obj(f"HF_TeaLeg_{idx}_{lx:.2f}", (tx + lx, ty, 0.10), (0.024, 0.14, 0.18), M["song_timber"], bevel=0.004, parent=qg)
        # Cute Song Celadon Teapot + Teacups!
        sphere_obj(f"HF_Teapot_{idx}", (tx - 0.02, ty, 0.236), (0.036, 0.036, 0.032), M["song_celadon"], subdivisions=2, parent=qg)
        cyl_obj(f"HF_Cup_{idx}",       (tx + 0.055, ty, 0.226), 0.020, 0.024, M["song_celadon"], vertices=12, parent=qg)
        for dx in (-0.14, 0.14):
            box_obj(f"HF_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.095), (0.068, 0.12, 0.11), M["song_timber"], bevel=0.008, parent=qg)

    # 2. Second Floor: Song Cream Plaster + Dark Timber Columns + Celadon Railings & Lattice Windows
    z_u = H_g + H_u / 2.0
    box_obj("HF_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["song_cream"], bevel=0.020, parent=qg)
    for px in (-1.04, -0.35, 0.35, 1.04):
        box_obj(f"HF_UpCol_{px:.2f}", (px, -D / 2.0 - 0.01, z_u), (0.072, 0.044, H_u), M["song_timber"], bevel=0.008, parent=qg)
    box_obj("HF_UpBeam_Top", (0.0, 0.0, H_g + H_u - 0.03), (W + 0.06, D + 0.06, 0.065), M["song_celadon"], bevel=0.008, parent=qg)

    for bi, bx in enumerate((-0.70, 0.0, 0.70)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"HF_UpWin_{bi}",   (bx, -D / 2.0 - 0.012, z_u + 0.04), (0.44, 0.032, 0.44), wmat, bevel=0.006, parent=qg)
        box_obj(f"HF_UpBarH_{bi}",  (bx, -D / 2.0 - 0.024, z_u + 0.04), (0.46, 0.020, 0.026), M["song_timber"], bevel=0.004, parent=qg)
        box_obj(f"HF_UpBarV_{bi}",  (bx, -D / 2.0 - 0.024, z_u + 0.04), (0.026, 0.020, 0.44), M["song_timber"], bevel=0.004, parent=qg)
        box_obj(f"HF_UpRail_{bi}",  (bx, -D / 2.0 - 0.046, z_u - 0.21), (0.48, 0.050, 0.11), M["song_celadon"], bevel=0.006, parent=qg)

    # Side-Right Elevation facing Road B
    box_obj("HF_SideWin_U", (W / 2.0 + 0.012, 0.06, z_u + 0.04), (0.032, 0.46, 0.44), M["window_lit_warm"], bevel=0.006, parent=qg)
    box_obj("HF_SideWin_G", (W / 2.0 - 0.01, 0.12, 0.40), (0.04, 0.44, 0.46), M["shop_interior"], bevel=0.008, parent=qg)

    # 3. Graceful Song-Dynasty Upturned Dark-Grey Tile Roof + Celadon Ridge Finials!
    z_r = H_g + H_u + 0.02
    box_obj("HF_Roof_Core",   (0.0, 0.0, z_r + 0.08), (W - 0.14, D - 0.30, 0.15), M["song_cream"], bevel=0.010, parent=qg)
    box_obj("HF_Roof_Eave",   (0.0, 0.0, z_r + 0.02), (W + 0.24, D + 0.22, 0.050), M["song_tile"], bevel=0.012, parent=qg)
    box_obj("HF_Roof_SlopeF", (0.0, -D * 0.27, z_r + 0.22), (W + 0.14, D * 0.66, 0.068), M["song_tile"], bevel=0.014, rotation=(math.radians(25), 0, 0), parent=qg)
    box_obj("HF_Roof_SlopeB", (0.0,  D * 0.27, z_r + 0.22), (W + 0.14, D * 0.66, 0.068), M["song_tile"], bevel=0.014, rotation=(math.radians(-25), 0, 0), parent=qg)
    box_obj("HF_Roof_Ridge",  (0.0, 0.0, z_r + 0.40), (W + 0.12, 0.10, 0.078), M["song_celadon"], bevel=0.012, parent=qg)
    # Seamlessly welded upturned Song flying eave corners
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            box_obj(
                f"HF_Roof_Tip_{sx:.0f}_{sy:.0f}",
                (sx * (W * 0.5 + 0.09), sy * (D * 0.5 + 0.08), z_r + 0.055),
                (0.14, 0.14, 0.042),
                M["song_tile"],
                bevel=0.010,
                rotation=(math.radians(-sy * 20), math.radians(sx * 22), 0),
                parent=qg,
            )

    # 4. Crisp CoreText Chinese Signs (sign_box!)
    sign_box("Sign_HZ_Main", (0.0, -D / 2.0 - 0.10, H_g + 0.12), (1.32, 0.07, 0.34), M["hz_main_sign"], M["leifeng_bronze"], face_axis="y", parent=qg)
    sign_box("Sign_HZ_Vert", (-W / 2.0 - 0.20, -D / 2.0 + 0.02, H_g + 0.42), (0.28, 0.08, 0.70), M["hz_vert_sign"], M["song_timber"], face_axis="y", parent=qg)
    for bz in (H_g + 0.22, H_g + 0.62):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.03, -D / 2.0 + 0.02, bz), (0.14, 0.036, 0.036), M["song_timber"], bevel=0.005, parent=qg)
    sign_box("Sign_HZ_Side", (W / 2.0 + 0.05, 0.10, H_g + 0.06), (0.07, 0.72, 0.25), M["hz_side_sign"], M["song_celadon"], face_axis="x", parent=qg)

    # 5. Back Elevation 360° Craft (Song Lattice Windows, Back Timber Door, AC Units & 宋韵茶 Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"HF_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.032, 0.36), M["window_lit_soft"], bevel=0.006, parent=qg)
        box_obj(f"HF_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.03, z_u - 0.15), (0.36, 0.055, 0.034), M["song_celadon"], bevel=0.006, parent=qg)
    box_obj("HF_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.38, 0.042, 0.58), M["song_timber"], bevel=0.008, parent=qg)
    sign_box("Sign_HZ_Back", (0.0, D / 2.0 + 0.06, 0.76), (0.72, 0.065, 0.25), M["hz_back_sign"], M["song_celadon"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"HF_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"HF_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. 4 Swaying Song Silk Lanterns (Anim_Lantern_0..3) strictly inside y >= -0.96
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.15, H_g - 0.04), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.064, 0.064, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.034, 0.020, M["leifeng_bronze"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.030, 0.020, M["leifeng_bronze"], vertices=10, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Hangzhou Street DNA: Song-Eave Bus Shelter (LEFT), 'm' Totem & West Lake Willows
# ---------------------------------------------------------------------------
def build_hangzhou_street_features(root, M):
    fg = make_empty("Hangzhou_Street_Features", parent=root)

    # 1. Song-Eave Bus Shelter on LEFT sidewalk (-2.48, -3.32) — cleanly clear of Greenbelt & Ped0!
    shg = make_empty("Song_Bus_Shelter", location=(-2.48, -3.32, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.16, 0.54, 0.04), M["westlake_stone"], bevel=0.01, parent=shg)
    for px in (-0.50, 0.50):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["song_timber"], vertices=12, parent=shg)
    # Song-eave dark-tile pitched roof + celadon ridge
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.90), (1.28, 0.36, 0.052), M["song_tile"], bevel=0.014, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.14, 0.90), (1.28, 0.36, 0.052), M["song_tile"], bevel=0.014, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.02, 0.97), (1.30, 0.075, 0.055), M["song_celadon"], bevel=0.012, parent=shg)
    # Transit Map Lightbox
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (0.96, 0.065, 0.58), M["song_timber"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.86, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.86, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    # Song wood bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.82, 0.18, 0.036), M["song_timber"], bevel=0.008, parent=shg)
    for lx in (-0.30, 0.30):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["song_celadon"], bevel=0.005, parent=shg)

    # 2. Hangzhou Metro Iconic Red 'm' Emblem Totem
    mg = make_empty("Hangzhou_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metro_magenta"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["song_cream"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked at x=3.56, y=-0.92 facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["song_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["metro_magenta"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. West Lake Weeping Willows + Blooming Peach-Blossom Tree ("桃红柳绿")!
    w_mats = [M["willow_green"], M["willow_light"]]
    p_mats = [M["foliage_green"], M["foliage_light"]]
    build_tree_generic("Tree_HZ_Willow_Left",  (-3.20, -0.22, 0.0), 0.98, M["tree_bark"], w_mats, M, fg, seed=91, style="willow")
    build_tree_generic("Tree_HZ_Willow_Right", ( 3.46,  1.28, 0.0), 0.94, M["tree_bark"], w_mats, M, fg, seed=92, style="willow")
    build_tree_generic("Tree_HZ_Peach_Front",  ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], p_mats, M, fg, bloom_mat=M["peach_pink"], seed=93, style="round")
    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_hangzhou_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_hangzhou_textures()
    M = create_hangzhou_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=4096, bush_accent_mat=M["peach_pink"])
    build_hangzhou_gate(root, M)
    build_leifeng_pagoda(root, M)
    build_hefang_teahouse(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["metro_magenta"],
        portal_accent_mat=M["metro_magenta"],
        flower_mats=[M["lotus_rose"], M["peach_pink"], M["song_cream"]],
        seed=4097,
    )
    build_hangzhou_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["song_celadon"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Hangzhou Teal-Mint & Silver Taxi + Magenta-White Shuttle
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_teal"],       M["taxi_silver"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["shuttle_magenta"], M["car_white"],   M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.05, 6.12), loc2=(1.60, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="hangzhou",
        opts=opts,
        sky_top="#80b8eb",
        sky_mid="#d8eaf8",
        sky_bot="#f3ede2",
        ortho_scale=13.5,
        target_z=1.76,
    )


if __name__ == "__main__":
    build_hangzhou_diorama()
