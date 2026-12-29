"""Suzhou (苏州) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Gate of the Orient (苏州东方之门「大秋裤」) — unmistakable twin-leg monumental arch skyscraper
                (z = 0..5.1) with sweeping inner pointed-arch void right through the center, sapphire curtain glass,
                silver horizontal steel ribs, warm lit windows & cyan/gold arch-rim LEDs
  - Back-Right: Suzhou Tiger Hill / Classical Garden Octagonal Pagoda (虎丘塔 / 苏式园林楼阁) — 5-tier whitewashed
                plaster & dark ink-grey upturned flying-eave pagoda perched on a turquoise lotus pond plinth with a
                miniature arched stone Jiangnan water-bridge
  - Front-Ctr:  Pingjiang Road White-Wall Ink-Tile Suzhou Noodle & Embroidery House (平江路粉墙黛瓦苏面馆) —
                crisp white plaster walls, stepped horse-head walls (马头墙), dark charcoal tile roof, wooden
                lattice windows, noodle tables, swaying warm lanterns, crisp CoreText signs
                (姑苏平江 / 苏式面 / 拙政园 / 园林茶) & 360° back courtyard wall with Jiangnan moon-gate window
  - Elevated:   Suzhou Rail Transit (white + crimson-rose stripe) + osmanthus & lotus viaduct planters
  - Street:     Suzhou Pale-Blue & White Taxi + celadon shuttle, Suzhou Metro crimson 'S' totem, white-wall ink-tile
                Jiangnan bus shelter on LEFT sidewalk (-2.26, -3.34), Weeping Willows & Golden Osmanthus trees,
                warm Jiangnan silt soil base

Outputs:
  models/suzhou.blend, models/suzhou.glb, models/suzhou_preview.png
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


def generate_suzhou_textures():
    textures = generate_common_textures(seed=2048, sidewalk_tint=(0.82, 0.82, 0.80))

    textures["sz_main_sign"] = make_cjk_sign_image(
        "Tex_SZ_Main_Sign",
        "姑苏平江",
        bg_hex="#1c222b",
        fg_hex="#ffe682",
        border_hex="#d6a742",
        width=576,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["sz_vert_sign"] = make_cjk_sign_image(
        "Tex_SZ_Vert_Sign",
        "苏式面",
        bg_hex="#692026",
        fg_hex="#fff5da",
        border_hex="#e6bc58",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    textures["sz_side_sign"] = make_cjk_sign_image(
        "Tex_SZ_Side_Sign",
        "拙政园",
        bg_hex="#1b3f3b",
        fg_hex="#ffe999",
        border_hex="#d4af4e",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["sz_back_sign"] = make_cjk_sign_image(
        "Tex_SZ_Back_Sign",
        "园林茶",
        bg_hex="#253240",
        fg_hex="#f2f7ec",
        border_hex="#73c2a8",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_SZ_Metro_Logo",
        "S",
        bg_hex="#cc1f43",
        fg_hex="#ffffff",
        border_hex="#f5f7fa",
    )
    return textures


def create_suzhou_materials(textures, night_mode=False):
    M = create_base_materials(
        textures,
        soil_mid_hex="#b88d5c",
        soil_dark_hex="#5e5246",
        night_mode=night_mode,
    )
    em_sign = 2.6 if night_mode else 0.18

    M.update({
        # Jiangnan White-Wall & Ink-Tile Palette (粉墙黛瓦)
        "sz_plaster": make_mat("Mat_SZ_Plaster", hex_col("#f5f3ec"), roughness=0.62, specular=0.18),
        "sz_plaster_warm": make_mat("Mat_SZ_Plaster_Warm", hex_col("#ece6d8"), roughness=0.66),
        "sz_ink_tile": make_mat("Mat_SZ_Ink_Tile", hex_col("#2d333d"), roughness=0.52),
        "sz_cedar": make_mat("Mat_SZ_Cedar", hex_col("#5e3422"), roughness=0.54),
        "sz_stone": make_mat("Mat_SZ_Garden_Stone", hex_col("#b5b7ba"), roughness=0.76),
        "sz_bronze": make_mat("Mat_SZ_Bronze", hex_col("#9e7a3c"), roughness=0.34, metallic=0.65),
        "sz_pond_water": make_mat("Mat_SZ_Pond_Water", hex_col("#1f8a88"), roughness=0.10, metallic=0.05, specular=0.85, coat=0.75),
        "sz_lotus_pink": make_mat("Mat_SZ_Lotus_Pink", hex_col("#f57ca8"), roughness=0.45),
        "sz_bowl_porcelain": make_mat("Mat_SZ_Bowl", hex_col("#f4f6fa"), roughness=0.22, coat=0.5),

        # Signs (WebGL contract names!)
        "sz_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#1c222b"), roughness=0.26, emission_strength=em_sign, image=textures["sz_main_sign"], image_emission=True),
        "sz_vert_sign": make_mat("Mat_PA_Sign", hex_col("#692026"), roughness=0.26, emission_strength=em_sign, image=textures["sz_vert_sign"], image_emission=True),
        "sz_side_sign": make_mat("Mat_Neon_Pink", hex_col("#1b3f3b"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["sz_side_sign"], image_emission=True),
        "sz_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#253240"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["sz_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#cc1f43"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "rail_crimson": make_mat("Mat_SZ_Rail_Crimson", hex_col("#cf274e"), roughness=0.24, metallic=0.20, coat=0.48),
        "taxi_pale_blue": make_mat("Mat_SZ_Taxi_Blue", hex_col("#5db7e8"), roughness=0.22, coat=0.58),
        "shuttle_celadon": make_mat("Mat_SZ_Shuttle_Celadon", hex_col("#2d9a82"), roughness=0.26, coat=0.48),

        # Flora (Weeping Willow & Golden Osmanthus)
        "willow_green": make_mat("Mat_SZ_Willow_Green", hex_col("#52a84b"), roughness=0.62),
        "willow_light": make_mat("Mat_SZ_Willow_Light", hex_col("#7cc75e"), roughness=0.60),
        "osmanthus_leaf": make_mat("Mat_SZ_Osmanthus_Leaf", hex_col("#2f6e39"), roughness=0.64),
        "osmanthus_gold": make_mat("Mat_SZ_Osmanthus_Gold", hex_col("#f5c22e"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Gate of the Orient (苏州东方之门「大秋裤」)
# ---------------------------------------------------------------------------
def _loft_closed_sections(name, sections, mat, parent):
    """Loft a list of 2D+z closed polygon rings (same vertex count) into a clean smooth mesh."""
    bm = bmesh.new()
    rings = [[bm.verts.new(pt) for pt in sec] for sec in sections]
    bm.verts.ensure_lookup_table()
    n_u = len(sections[0])
    for si in range(len(rings) - 1):
        for ui in range(n_u):
            uj = (ui + 1) % n_u
            bm.faces.new([rings[si][ui], rings[si][uj], rings[si + 1][uj], rings[si + 1][ui]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=True)


def _rounded_box_ring(cx, cy, half_x, half_y, z, n_u=16):
    pts = []
    for i in range(n_u):
        th = (i / n_u) * 2.0 * math.pi
        ca, sa = math.cos(th), math.sin(th)
        # Superellipse (n=4) for crisp rounded architectural glass silhouette!
        sx = math.copysign(abs(ca) ** 0.55, ca) * half_x
        sy = math.copysign(abs(sa) ** 0.55, sa) * half_y
        pts.append((cx + sx, cy + sy, z))
    return pts


def build_gate_of_the_orient(root, M):
    # Rotated +28° so the iconic twin-leg pointed arch opens broadside toward the hero isometric camera; y_max <= 2.22!
    gg = make_empty("Landmark_Gate_Of_Orient", location=(-2.38, 1.24, 0.0), parent=root)
    gg.rotation_euler = (0.0, 0.0, math.radians(28.0))

    # 1. Twin Flanking Jinji Lake Podium Wings (leaving the central arch promenade OPEN!)
    for sgn, tag in ((-1.0, "L"), (1.0, "R")):
        box_obj(f"GO_Podium_{tag}", (sgn * 0.72, 0.0, 0.21), (0.76, 0.84, 0.42), M["podium_glass"], bevel=0.018, parent=gg)
        box_obj(f"GO_PodiumCap_{tag}", (sgn * 0.72, 0.0, 0.44), (0.80, 0.88, 0.06), M["pa_steel"], bevel=0.012, parent=gg)
    # Stone plaza base slab across the whole footprint
    pod_pts = rounded_rect_points(-1.14, -0.50, 1.14, 0.50, 0.14, 0.14, 0.14, 0.14, arc_steps=6)
    extruded_rounded_poly("GO_Plaza_Slab", pod_pts, 0.0, 0.09, M["sz_stone"], parent=gg, bevel=0.012)

    # 2. Parametric Twin-Leg Arch Skyscraper Geometry (z = 0.09 .. 5.10)
    z_bot = 0.09
    z_arch_top = 3.55
    z_crown = 5.08

    def outer_half_x(z):
        # Sweeping monumental outer curve tapering gracefully from 1.04 at base to 0.72 at top
        f = max(0.0, min(1.0, (z - z_bot) / (z_crown - z_bot)))
        return 1.04 - 0.12 * math.sin(f * math.pi * 0.65) - 0.24 * (f ** 1.45)

    def inner_arch_x(z):
        # Sweeping Gothic / pointed arch opening from x = 0.40 at ground to 0.0 at z_arch_top!
        f = max(0.0, min(1.0, (z - z_bot) / (z_arch_top - z_bot)))
        return 0.41 * (max(0.0, 1.0 - f ** 1.65) ** 0.72)

    def depth_half_y(z):
        f = max(0.0, min(1.0, (z - z_bot) / (z_crown - z_bot)))
        return 0.36 - 0.09 * (f ** 1.2)

    # Left & Right Legs up to z_arch_top (16 vertical steps)
    n_leg = 16
    for sgn, tag in ((-1.0, "L"), (1.0, "R")):
        secs = []
        for i in range(n_leg + 1):
            z = z_bot + (z_arch_top - z_bot) * (i / n_leg)
            xo = outer_half_x(z)
            xi = max(0.03, inner_arch_x(z))
            cx = sgn * (xo + xi) * 0.5
            hx = max(0.12, (xo - xi) * 0.5)
            hy = depth_half_y(z)
            secs.append(_rounded_box_ring(cx, 0.0, hx, hy, z, n_u=16))
        _loft_closed_sections(f"GO_Leg_{tag}_Glass", secs, M["pa_glass"], gg)

    # Unified Upper Skybridge & Crown Block (z = 3.38 .. 5.08) seamlessly bridging both legs!
    n_top = 10
    top_secs = []
    for i in range(n_top + 1):
        z = 3.38 + (z_crown - 3.38) * (i / n_top)
        xo = outer_half_x(z)
        hy = depth_half_y(z)
        # Slight rounded crown shoulder bevel at the very top
        if i == n_top:
            xo *= 0.90
            hy *= 0.86
        top_secs.append(_rounded_box_ring(0.0, 0.0, xo, hy, z, n_u=20))
    _loft_closed_sections("GO_Crown_Glass", top_secs, M["pa_glass"], gg)

    # Rooftop Sky-Garden Terrace Recess + Twin Penthouse Glass Spires
    box_obj("GO_Crown_RoofRim", (0.0, 0.0, z_crown + 0.04), (1.30, 0.48, 0.08), M["pa_steel"], bevel=0.016, parent=gg)
    box_obj("GO_Crown_LED",     (0.0, 0.0, z_crown + 0.085), (1.34, 0.51, 0.032), M["bamboo_crown"], bevel=0.008, parent=gg)
    for sgn in (-1.0, 1.0):
        cyl_obj(f"GO_Spire_{sgn:.0f}", (sgn * 0.44, 0.0, z_crown + 0.28), 0.020, 0.44, M["pa_steel"], vertices=10, radius2=0.007, parent=gg)

    # 3. Horizontal Silver Steel Structural Ribs + Warm Lit Office Windows
    rng = random.Random(314)
    for fi in range(1, 13):
        z = z_bot + (z_crown - z_bot - 0.15) * (fi / 13.0)
        xo = outer_half_x(z)
        hy = depth_half_y(z)
        if z < z_arch_top - 0.14:
            xi = inner_arch_x(z)
            for sgn, tag in ((-1.0, "L"), (1.0, "R")):
                cx = sgn * (xo + xi) * 0.5
                hx = (xo - xi) * 0.5
                ring = _rounded_box_ring(cx, 0.0, hx * 1.03, hy * 1.03, z, n_u=16)
                tube_curve(f"GO_Rib_{fi}_{tag}", ring + [ring[0]], 0.014, M["pa_steel"], parent=gg, bevel_res=2)
                if rng.random() < 0.72:
                    wmat = M["window_lit_warm"] if (fi + (1 if sgn > 0 else 0)) % 2 == 0 else M["window_lit_soft"]
                    box_obj(f"GO_WinF_{fi}_{tag}", (cx, -hy - 0.01, z - 0.14), (hx * 1.25, 0.022, 0.085), wmat, bevel=0.004, parent=gg)
                    box_obj(f"GO_WinB_{fi}_{tag}", (cx,  hy + 0.01, z - 0.14), (hx * 1.15, 0.022, 0.085), M["window_lit_soft"], bevel=0.004, parent=gg)
        else:
            ring = _rounded_box_ring(0.0, 0.0, xo * 1.03, hy * 1.03, z, n_u=20)
            tube_curve(f"GO_TopRib_{fi}", ring + [ring[0]], 0.016, M["pa_steel"], parent=gg, bevel_res=2)
            for wx in (-0.42, 0.0, 0.42):
                wmat = M["window_lit_warm"] if fi % 2 == 0 else M["window_lit_soft"]
                box_obj(f"GO_TopWinF_{fi}_{wx:.1f}", (wx, -hy - 0.01, z - 0.14), (0.28, 0.022, 0.085), wmat, bevel=0.004, parent=gg)
                box_obj(f"GO_TopWinB_{fi}_{wx:.1f}", (wx,  hy + 0.01, z - 0.14), (0.26, 0.022, 0.085), M["window_lit_soft"], bevel=0.004, parent=gg)

    # 4. Iconic Glowing Inner Pointed-Arch LED Outline & Outer Shoulder Spines (Front & Back!)
    for y_sign, y_tag in ((-1.0, "F"), (1.0, "B")):
        # Continuous pointed arch LED curve from left ground -> apex -> right ground!
        arch_pts = []
        for i in range(15):
            z = z_bot + (z_arch_top - z_bot) * (i / 14.0)
            arch_pts.append((-inner_arch_x(z), y_sign * (depth_half_y(z) + 0.008), z))
        for i in range(1, 15):
            z = z_arch_top - (z_arch_top - z_bot) * (i / 14.0)
            arch_pts.append((inner_arch_x(z), y_sign * (depth_half_y(z) + 0.008), z))
        tube_curve(f"GO_ArchLED_{y_tag}", arch_pts, 0.020, M["cbd_led_gold"], parent=gg, bevel_res=3)

        # Outer sweeping cyan LED spines hugging both legs to the crown
        for sgn, tag in ((-1.0, "L"), (1.0, "R")):
            spine_pts = []
            for i in range(21):
                z = z_bot + (z_crown - z_bot) * (i / 20.0)
                spine_pts.append((sgn * (outer_half_x(z) + 0.006), y_sign * (depth_half_y(z) * 0.88), z))
            tube_curve(f"GO_OuterLED_{y_tag}_{tag}", spine_pts, 0.018, M["cbd_led_cyan"], parent=gg, bevel_res=3)

    return gg


# ---------------------------------------------------------------------------
# Landmark #2: Suzhou Classical Garden Octagonal Pagoda + Lotus Pond & Stone Bridge
# ---------------------------------------------------------------------------
def build_suzhou_garden_pagoda(root, M):
    # Back-right: x in [-0.62, 1.12], y in [0.76, 2.20] -> y_max = 2.20 <= 2.42!
    pg = make_empty("Landmark_Suzhou_Pagoda", location=(0.25, 1.48, 0.0), parent=root)

    # 1. Stone-Rimmed Turquoise Lotus Pond Plinth (1.72 x 1.42) — clear shimmering water surface!
    pond_pts = rounded_rect_points(-0.86, -0.71, 0.86, 0.71, 0.16, 0.16, 0.16, 0.16, arc_steps=6)
    extruded_rounded_poly("SZ_Pond_Base", pond_pts, 0.0, 0.09, M["sz_stone"], parent=pg, bevel=0.012)
    water_pts = rounded_rect_points(-0.77, -0.62, 0.77, 0.62, 0.12, 0.12, 0.12, 0.12, arc_steps=6)
    extruded_rounded_poly("SZ_Pond_Water", water_pts, 0.085, 0.128, M["sz_pond_water"], parent=pg, bevel=0.004)
    # Raised carved stone pond coping rails around all 4 edges (leaving the turquoise water wide open!)
    box_obj("SZ_Coping_F", (0.0, -0.665, 0.125), (1.56, 0.09, 0.075), M["sz_stone"], bevel=0.010, parent=pg)
    box_obj("SZ_Coping_B", (0.0,  0.665, 0.125), (1.56, 0.09, 0.075), M["sz_stone"], bevel=0.010, parent=pg)
    box_obj("SZ_Coping_L", (-0.815, 0.0, 0.125), (0.09, 1.26, 0.075), M["sz_stone"], bevel=0.010, parent=pg)
    box_obj("SZ_Coping_R", ( 0.815, 0.0, 0.125), (0.09, 1.26, 0.075), M["sz_stone"], bevel=0.010, parent=pg)

    # Floating Emerald Lotus Pads & Pink Blossoms around the pond!
    lotus_locs = [(-0.56, -0.34), (-0.48, 0.36), (0.54, -0.30), (0.48, 0.38), (-0.60, 0.08), (0.60, 0.06)]
    for li, (lx, ly) in enumerate(lotus_locs):
        cyl_obj(f"SZ_LotusPad_{li}", (lx, ly, 0.136), 0.085, 0.012, M["foliage_green"], vertices=14, parent=pg)
        if li % 2 == 0:
            sphere_obj(f"SZ_LotusBloom_{li}", (lx + 0.015, ly, 0.158), (0.042, 0.042, 0.030), M["sz_lotus_pink"], subdivisions=2, parent=pg)

    # 2. Miniature Arched Jiangnan Stone Water-Bridge ("小桥流水") over front edge of pond!
    bg = make_empty("SZ_Stone_Bridge", location=(0.0, -0.50, 0.12), parent=pg)
    for bi in range(7):
        u = -1.0 + 2.0 * (bi / 6.0)
        bx = u * 0.42
        bz = 0.03 + 0.11 * (1.0 - u ** 2)
        pitch = -math.atan2(-0.22 * u, 0.42) * 0.45
        box_obj(f"SZ_BridgeStep_{bi}", (bx, 0.0, bz), (0.14, 0.22, 0.042), M["sz_stone"], bevel=0.008, rotation=(0, pitch, 0), parent=bg)
    for sy in (-0.10, 0.10):
        rail_pts = [(-0.42 + i * 0.14, sy, 0.11 + 0.11 * (1.0 - ((-1.0 + i / 3.0) ** 2))) for i in range(7)]
        tube_curve(f"SZ_BridgeRail_{sy:.2f}", rail_pts, 0.015, M["sz_plaster"], parent=bg, bevel_res=2)
        for px in (-0.38, 0.0, 0.38):
            bz_p = 0.09 + 0.11 * (1.0 - ((px / 0.42) ** 2))
            box_obj(f"SZ_BridgePost_{sy:.2f}_{px:.2f}", (px, sy, bz_p), (0.032, 0.032, 0.10), M["sz_stone"], bevel=0.005, parent=bg)

    # 3. Octagonal Stone Pagoda Island Terrace (centered slightly back at y = +0.08)
    cy_p = 0.08
    cyl_obj("SZ_Pagoda_Plinth", (0.0, cy_p, 0.18), 0.56, 0.18, M["sz_stone"], vertices=8, bevel=0.012, parent=pg)
    cyl_obj("SZ_Pagoda_Rail",   (0.0, cy_p, 0.29), 0.53, 0.05, M["sz_plaster"], vertices=8, bevel=0.008, parent=pg)

    # 4. Five-Tier Tiger Hill / Suzhou Classical Octagonal Pagoda (white plaster + dark ink-grey upturned eaves!)
    tiers = [
        # (z_bot, height, body_r, eave_r, eave_h)
        (0.30, 0.62, 0.42, 0.64, 0.16),
        (0.98, 0.56, 0.37, 0.58, 0.15),
        (1.60, 0.50, 0.32, 0.51, 0.14),
        (2.16, 0.45, 0.27, 0.44, 0.13),
        (2.66, 0.40, 0.22, 0.38, 0.16),
    ]
    for ti, (zb, th, br, er, eh) in enumerate(tiers):
        zc = zb + th * 0.5
        # Crisp whitewashed octagonal plaster body
        cyl_obj(f"SZ_Pag_Wall_{ti}", (0.0, cy_p, zc), br, th, M["sz_plaster"], vertices=8, smooth=False, bevel=0.008, parent=pg)
        # 8 Dark-Cedar Corner Pillars at exact octagon vertices + Warm Lit Windows on the 8 flat faces!
        for k in range(8):
            th_a = (k / 8.0) * 2.0 * math.pi
            px = math.cos(th_a) * (br * 0.99)
            py = cy_p + math.sin(th_a) * (br * 0.99)
            cyl_obj(f"SZ_Pag_Col_{ti}_{k}", (px, py, zc), 0.016, th, M["sz_cedar"], vertices=8, parent=pg)

            # Flat face center (offset by pi/8 from octagon vertices)
            th_f = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
            wx = math.cos(th_f) * (br * 0.925)
            wy = cy_p + math.sin(th_f) * (br * 0.925)
            wmat = M["shop_interior"] if (k % 2 == 0) else M["bamboo_glass"]
            box_obj(
                f"SZ_Pag_Win_{ti}_{k}",
                (wx, wy, zc + 0.02),
                (0.026, br * 0.36, th * 0.52),
                wmat,
                bevel=0.004,
                rotation=(0, 0, th_f),
                parent=pg,
            )

        # Sweeping Dark Ink-Grey Octagonal Eave Skirt + 8 Seamlessly Welded Upturned Corner Tips!
        ze = zb + th + eh * 0.35
        cyl_obj(f"SZ_Pag_Eave_{ti}", (0.0, cy_p, ze), er, eh, M["sz_ink_tile"], vertices=8, radius2=br * 0.88, smooth=False, bevel=0.010, parent=pg)
        # Subtle warm golden underside eave accent ring
        cyl_obj(f"SZ_Pag_EaveLED_{ti}", (0.0, cy_p, zb + th + 0.01), er * 0.88, 0.020, M["cbd_led_gold"], vertices=8, smooth=False, parent=pg)
        for k in range(8):
            th_a = (k / 8.0) * 2.0 * math.pi
            tx = math.cos(th_a) * (er * 0.98)
            ty = cy_p + math.sin(th_a) * (er * 0.98)
            box_obj(
                f"SZ_Pag_Tip_{ti}_{k}",
                (tx, ty, zb + th + 0.032),
                (0.095, 0.044, 0.028),
                M["sz_ink_tile"],
                bevel=0.005,
                rotation=(0, math.radians(-24), th_a),
                parent=pg,
            )

    # Top Roof Cap + Bronze Pagoda Spire (z = 3.22 .. 3.92)
    cyl_obj("SZ_Pag_TopCap",   (0.0, cy_p, 3.30), 0.22, 0.22, M["sz_ink_tile"], vertices=8, radius2=0.05, smooth=False, parent=pg)
    cyl_obj("SZ_Pag_Spire",    (0.0, cy_p, 3.64), 0.026, 0.50, M["sz_bronze"], vertices=12, radius2=0.007, parent=pg)
    sphere_obj("SZ_Pag_Bead1", (0.0, cy_p, 3.48), 0.055, M["sz_bronze"], subdivisions=2, parent=pg)
    sphere_obj("SZ_Pag_Bead2", (0.0, cy_p, 3.88), 0.042, M["cbd_led_gold"], subdivisions=2, parent=pg)

    return pg


# ---------------------------------------------------------------------------
# Hero Street Building: Pingjiang Road White-Wall Ink-Tile Suzhou Noodle House
# ---------------------------------------------------------------------------
def build_pingjiang_noodle_house(root, M):
    qg = make_empty("Hero_Pingjiang_Suzhou", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.16, 1.12
    H_g, H_u = 0.76, 0.84

    # 1. Crisp White-Plaster Ground Floor + Dark Cedar Lattice Storefront
    box_obj("PJ_Stone_Plinth", (0.0, 0.0, 0.055), (W + 0.06, D + 0.04, 0.11), M["sz_stone"], bevel=0.012, parent=qg)
    box_obj("PJ_Ground_Core",  (0.0, 0.02, H_g / 2.0), (W, D - 0.04, H_g), M["sz_plaster"], bevel=0.018, parent=qg)
    # Warm glowing Suzhou noodle shopfront + carved wooden lattice panels
    box_obj("PJ_Shop_Glow", (0.0, -D / 2.0 + 0.01, 0.39), (W - 0.30, 0.05, 0.54), M["shop_interior"], bevel=0.008, parent=qg)
    for mx in (-0.72, -0.36, 0.0, 0.36, 0.72):
        box_obj(f"PJ_Mullion_{mx:.2f}", (mx, -D / 2.0 - 0.012, 0.39), (0.032, 0.036, 0.56), M["sz_cedar"], bevel=0.005, parent=qg)
    box_obj("PJ_ShopTransom", (0.0, -D / 2.0 - 0.012, 0.56), (W - 0.26, 0.036, 0.032), M["sz_cedar"], bevel=0.004, parent=qg)

    # Ink-Tile Ground Floor Eave Canopy (strictly inside y >= -0.94!)
    box_obj("PJ_Mid_Eave", (0.0, -D / 2.0 - 0.11, H_g + 0.01), (W + 0.08, 0.28, 0.050), M["sz_ink_tile"], bevel=0.012, rotation=(math.radians(16), 0, 0), parent=qg)

    # Sidewalk Jiangnan Wooden Noodle Tables & Steaming Suzhou Noodle Bowls (clear of Anim_Pedestrian_2!)
    for idx, tx in enumerate((-0.60, 0.34)):
        ty = -D / 2.0 - 0.15
        box_obj(f"PJ_TableTop_{idx}", (tx, ty, 0.20), (0.22, 0.18, 0.026), M["sz_cedar"], bevel=0.006, parent=qg)
        for lx in (-0.08, 0.08):
            box_obj(f"PJ_TableLeg_{idx}_{lx:.2f}", (tx + lx, ty, 0.10), (0.024, 0.14, 0.18), M["sz_cedar"], bevel=0.004, parent=qg)
        # Cute white porcelain Suzhou noodle bowls on table!
        cyl_obj(f"PJ_Bowl1_{idx}", (tx - 0.045, ty, 0.232), 0.034, 0.036, M["sz_bowl_porcelain"], vertices=14, radius2=0.020, parent=qg)
        cyl_obj(f"PJ_Bowl2_{idx}", (tx + 0.045, ty, 0.232), 0.034, 0.036, M["sz_bowl_porcelain"], vertices=14, radius2=0.020, parent=qg)
        for dx in (-0.15, 0.15):
            box_obj(f"PJ_Bench_{idx}_{dx:.2f}", (tx + dx, ty, 0.095), (0.065, 0.14, 0.11), M["sz_cedar"], bevel=0.008, parent=qg)

    # 2. Second Floor: Crisp White Plaster + Wooden Lattice Windows (花格窗)
    z_u = H_g + H_u / 2.0
    box_obj("PJ_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["sz_plaster"], bevel=0.020, parent=qg)
    box_obj("PJ_Timber_Band", (0.0, 0.0, H_g + 0.02), (W + 0.04, D + 0.04, 0.055), M["sz_cedar"], bevel=0.008, parent=qg)

    for bi, bx in enumerate((-0.68, 0.0, 0.68)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"PJ_UpWin_{bi}",   (bx, -D / 2.0 - 0.012, z_u + 0.03), (0.42, 0.032, 0.44), wmat, bevel=0.006, parent=qg)
        box_obj(f"PJ_UpFrameH_{bi}", (bx, -D / 2.0 - 0.024, z_u + 0.03), (0.44, 0.020, 0.026), M["sz_cedar"], bevel=0.004, parent=qg)
        box_obj(f"PJ_UpFrameV_{bi}", (bx, -D / 2.0 - 0.024, z_u + 0.03), (0.026, 0.020, 0.44), M["sz_cedar"], bevel=0.004, parent=qg)
        box_obj(f"PJ_UpSill_{bi}",   (bx, -D / 2.0 - 0.040, z_u - 0.21), (0.46, 0.060, 0.042), M["sz_cedar"], bevel=0.006, parent=qg)

    # Side-Right Elevation (facing Road B): wooden lattice window + ground showcase
    box_obj("PJ_SideWin_U", (W / 2.0 + 0.012, 0.06, z_u + 0.04), (0.032, 0.44, 0.42), M["window_lit_warm"], bevel=0.006, parent=qg)
    box_obj("PJ_SideWin_G", (W / 2.0 - 0.01, 0.12, 0.39), (0.04, 0.44, 0.46), M["shop_interior"], bevel=0.008, parent=qg)

    # 3. Signature Jiangnan Pitched Ink-Tile Roof + Stepped White Horse-Head Walls (马头墙)!
    z_r = H_g + H_u
    box_obj("PJ_Roof_SlopeF", (0.0, -D * 0.27, z_r + 0.21), (W - 0.04, D * 0.66, 0.070), M["sz_ink_tile"], bevel=0.014, rotation=(math.radians(26), 0, 0), parent=qg)
    box_obj("PJ_Roof_SlopeB", (0.0,  D * 0.27, z_r + 0.21), (W - 0.04, D * 0.66, 0.070), M["sz_ink_tile"], bevel=0.014, rotation=(math.radians(-26), 0, 0), parent=qg)
    box_obj("PJ_Roof_Core",   (0.0, 0.0, z_r + 0.10), (W - 0.14, D - 0.24, 0.18), M["sz_plaster"], bevel=0.010, parent=qg)
    box_obj("PJ_Roof_Ridge",  (0.0, 0.0, z_r + 0.38), (W - 0.04, 0.10, 0.08), M["sz_ink_tile"], bevel=0.012, parent=qg)

    # Iconic 3-Step Horse-Head Gable Walls (马头墙) capping BOTH left and right ends!
    for sgn, tag in ((-1.0, "L"), (1.0, "R")):
        gx = sgn * (W / 2.0 + 0.01)
        # Step 1 (outermost low step)
        box_obj(f"PJ_Matou1_{tag}", (gx, 0.0, z_r + 0.14), (0.09, D + 0.14, 0.28), M["sz_plaster"], bevel=0.010, parent=qg)
        box_obj(f"PJ_Matou1Cap_{tag}", (gx, 0.0, z_r + 0.29), (0.14, D + 0.20, 0.045), M["sz_ink_tile"], bevel=0.008, parent=qg)
        # Step 2 (middle step)
        box_obj(f"PJ_Matou2_{tag}", (gx, 0.0, z_r + 0.34), (0.09, D * 0.68, 0.22), M["sz_plaster"], bevel=0.010, parent=qg)
        box_obj(f"PJ_Matou2Cap_{tag}", (gx, 0.0, z_r + 0.46), (0.14, D * 0.74, 0.045), M["sz_ink_tile"], bevel=0.008, parent=qg)
        # Step 3 (center tall crest)
        box_obj(f"PJ_Matou3_{tag}", (gx, 0.0, z_r + 0.50), (0.09, D * 0.34, 0.18), M["sz_plaster"], bevel=0.010, parent=qg)
        box_obj(f"PJ_Matou3Cap_{tag}", (gx, 0.0, z_r + 0.60), (0.14, D * 0.40, 0.045), M["sz_ink_tile"], bevel=0.008, parent=qg)

    # 4. Crisp CoreText Chinese Signs (sign_box!)
    # Main Fascia Plaque: 姑苏平江
    sign_box("Sign_SZ_Main", (0.0, -D / 2.0 - 0.10, H_g + 0.12), (1.32, 0.07, 0.34), M["sz_main_sign"], M["sz_bronze"], face_axis="y", parent=qg)
    # Left Vertical Projecting Sign: 苏式面
    sign_box("Sign_SZ_Vert", (-W / 2.0 - 0.22, -D / 2.0 + 0.02, H_g + 0.42), (0.28, 0.08, 0.70), M["sz_vert_sign"], M["sz_cedar"], face_axis="y", parent=qg)
    for bz in (H_g + 0.22, H_g + 0.62):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.05, -D / 2.0 + 0.02, bz), (0.14, 0.036, 0.036), M["sz_cedar"], bevel=0.005, parent=qg)
    # Side Plaque facing Road B: 拙政园
    sign_box("Sign_SZ_Side", (W / 2.0 + 0.06, 0.10, H_g + 0.05), (0.07, 0.72, 0.25), M["sz_side_sign"], M["sz_bronze"], face_axis="x", parent=qg)

    # 5. Back Elevation 360° Craft (Jiangnan Moon-Gate Circular Window, Back Door, AC Units & 园林茶 Plaque)
    for bx in (-0.64, 0.64):
        box_obj(f"PJ_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.032, 0.34), M["window_lit_soft"], bevel=0.006, parent=qg)
        box_obj(f"PJ_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.03, z_u - 0.14), (0.36, 0.055, 0.034), M["sz_cedar"], bevel=0.006, parent=qg)
    # Iconic Round Suzhou Moon-Gate Lattice Window centered on upper back wall!
    cyl_obj("PJ_MoonWin_Rim",  (0.0, D / 2.0 + 0.018, z_u + 0.04), 0.20, 0.036, M["sz_cedar"], vertices=20, rotation=(math.radians(90), 0, 0), parent=qg)
    cyl_obj("PJ_MoonWin_Glow", (0.0, D / 2.0 + 0.024, z_u + 0.04), 0.16, 0.028, M["shop_interior"], vertices=20, rotation=(math.radians(90), 0, 0), parent=qg)
    box_obj("PJ_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.042, 0.58), M["sz_cedar"], bevel=0.008, parent=qg)
    sign_box("Sign_SZ_Back", (0.0, D / 2.0 + 0.06, 0.76), (0.72, 0.065, 0.25), M["sz_back_sign"], M["sz_cedar"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"PJ_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"PJ_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. 4 Swaying Warm Lanterns (Anim_Lantern_0..3) strictly inside y >= -0.96
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.15, H_g - 0.04), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.064, 0.064, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.034, 0.020, M["sz_bronze"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.030, 0.020, M["sz_bronze"], vertices=10, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Suzhou Street DNA: White-Wall Ink-Tile Bus Shelter (LEFT), 'S' Totem, Willows & Osmanthus
# ---------------------------------------------------------------------------
def build_suzhou_street_features(root, M):
    fg = make_empty("Suzhou_Street_Features", parent=root)

    # 1. White-Wall Ink-Tile Jiangnan Bus Shelter on LEFT sidewalk (-2.48, -3.32) — cleanly clear of Greenbelt & Ped0!
    shg = make_empty("Jiangnan_Bus_Shelter", location=(-2.48, -3.32, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.16, 0.54, 0.04), M["sz_stone"], bevel=0.01, parent=shg)
    # Miniature whitewashed horse-head side pillars & cedar posts
    for px in (-0.50, 0.50):
        box_obj(f"Shelter_Wall_{px:.2f}", (px, -0.16, 0.44), (0.09, 0.18, 0.86), M["sz_plaster"], bevel=0.010, parent=shg)
        box_obj(f"Shelter_WallCap_{px:.2f}", (px, -0.16, 0.90), (0.13, 0.24, 0.04), M["sz_ink_tile"], bevel=0.008, parent=shg)
    # Pitched dark ink-tile roof canopy
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.91), (1.28, 0.36, 0.052), M["sz_ink_tile"], bevel=0.014, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.14, 0.91), (1.28, 0.36, 0.052), M["sz_ink_tile"], bevel=0.014, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.02, 0.98), (1.30, 0.07, 0.055), M["sz_plaster"], bevel=0.010, parent=shg)
    # Back Transit Map Lightbox
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (0.96, 0.065, 0.58), M["sz_cedar"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.86, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.86, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    # Cedar bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.82, 0.18, 0.036), M["sz_cedar"], bevel=0.008, parent=shg)
    for lx in (-0.30, 0.30):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["sz_ink_tile"], bevel=0.005, parent=shg)

    # 2. Suzhou Rail Transit Crimson 'S' Emblem Totem
    mg = make_empty("Suzhou_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["rail_crimson"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["sz_plaster"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked at x=3.56, y=-0.92 facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["sz_plaster"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["rail_crimson"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Romantic Jiangnan Weeping Willows & Golden Osmanthus Tree (桂花树)!
    willow_mats = [M["willow_green"], M["willow_light"]]
    osmanthus_mats = [M["osmanthus_leaf"], M["foliage_light"]]
    build_tree_generic("Tree_SZ_Willow_Left",    (-3.20, -0.22, 0.0), 0.98, M["tree_bark"], willow_mats,    M, fg, seed=71, style="willow")
    build_tree_generic("Tree_SZ_Willow_Right",   ( 3.46,  1.28, 0.0), 0.94, M["tree_bark"], willow_mats,    M, fg, seed=72, style="willow")
    build_tree_generic("Tree_SZ_Osmanthus_Front",( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], osmanthus_mats, M, fg, bloom_mat=M["osmanthus_gold"], seed=73, style="round")
    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_suzhou_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_suzhou_textures()
    M = create_suzhou_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=2048, bush_accent_mat=M["osmanthus_gold"])
    build_gate_of_the_orient(root, M)
    build_suzhou_garden_pagoda(root, M)
    build_pingjiang_noodle_house(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["rail_crimson"],
        portal_accent_mat=M["rail_crimson"],
        flower_mats=[M["osmanthus_gold"], M["sz_lotus_pink"], M["sz_plaster"]],
        seed=2049,
    )
    build_suzhou_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["sz_ink_tile"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Suzhou Pale-Blue & White Taxi + Celadon-White Jiangnan Shuttle
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_pale_blue"],  M["car_white"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["shuttle_celadon"], M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.05, 1.95, 5.80), loc2=(1.60, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="suzhou",
        opts=opts,
        sky_top="#82bbea",
        sky_mid="#d8ebf8",
        sky_bot="#f2eee4",
        ortho_scale=13.4,
        target_z=1.74,
    )


if __name__ == "__main__":
    build_suzhou_diorama()
