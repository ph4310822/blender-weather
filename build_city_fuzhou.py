"""Fuzhou (福州) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Fuzhou Minjiang Twin-Sail CBD Tower (福州闽江双塔) — sleek soaring sapphire-silver twin curved
                sail-wing supertalls (z = 0..5.20) linked by a luminous mid-air skybridge with Minjiang
                cyan-emerald & gold LED spines
  - Back-Right: Fuzhou White Pagoda (福州白塔) — iconic whitewashed 5-tier octagonal Min-style heritage pagoda
                (z = 0..3.65) with upturned dark-grey tile eaves, vermilion brackets & golden lotus finial on a
                terraced granite stone plaza
  - Front-Ctr:  Three Lanes and Seven Alleys White-Wall Saddle-Gable Tea & Fishball House (三坊七巷马鞍墙鱼丸茉莉茶馆) —
                unmistakable sweeping curved white Fuzhou saddle-shaped gable firewalls (马鞍墙), dark-wood
                colonnade, vermilion-trimmed eaves, outdoor tea & fishball tables, 4 swaying lanterns, crisp
                CoreText signs (三坊七巷 / 福州鱼丸 / 茉莉花茶 / 榕城古巷) & 360° back courtyard wall
  - Elevated:   Fuzhou Metro (white + iconic "Happy Red" 幸福红 stripe) + white jasmine viaduct planters
  - Street:     Fuzhou Mint-Teal & White Taxi + Happy-Red shuttle, Fuzhou Metro crimson 'FZ' totem,
                Min-eave saddle-gable bus shelter on RIGHT sidewalk (3.44, 1.08), Ancient Rongcheng Giant Banyan
                Trees (榕城古榕树 — broad emerald umbrella canopy + cascading aerial roots + white jasmine blossoms),
                warm Minnan laterite earth base

Outputs:
  models/fuzhou.blend, models/fuzhou.glb, models/fuzhou_preview.png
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


def generate_fuzhou_textures():
    textures = generate_common_textures(seed=5101, sidewalk_tint=(0.82, 0.80, 0.77))

    textures["fz_main_sign"] = make_cjk_sign_image(
        "Tex_FZ_Main_Sign",
        "三坊七巷",
        bg_hex="#4a1d19",
        fg_hex="#ffe78c",
        border_hex="#d9a642",
        width=576,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["fz_vert_sign"] = make_cjk_sign_image(
        "Tex_FZ_Vert_Sign",
        "福州鱼丸",
        bg_hex="#b5222c",
        fg_hex="#fff6dc",
        border_hex="#f0c456",
        width=192,
        height=512,
        vertical=True,
        font_style="serif",
    )
    textures["fz_side_sign"] = make_cjk_sign_image(
        "Tex_FZ_Side_Sign",
        "茉莉花茶",
        bg_hex="#184d42",
        fg_hex="#fff8e0",
        border_hex="#82d6b8",
        width=480,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["fz_back_sign"] = make_cjk_sign_image(
        "Tex_FZ_Back_Sign",
        "榕城古巷",
        bg_hex="#213a4d",
        fg_hex="#ffe896",
        border_hex="#73c4bc",
        width=480,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_FZ_Metro_Logo",
        "FZ",
        bg_hex="#d42430",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_fuzhou_materials(textures, night_mode=False):
    M = create_base_materials(
        textures,
        soil_mid_hex="#c26b42",
        soil_dark_hex="#624338",
        night_mode=night_mode,
    )
    em_sign = 2.6 if night_mode else 0.18

    M.update({
        # Minjiang Twin-Sail & White Pagoda Palette
        "sail_silver": make_mat("Mat_FZ_Sail_Silver", hex_col("#dfe7f0"), roughness=0.26, metallic=0.62, specular=0.68),
        "pagoda_white": make_mat("Mat_FZ_Pagoda_White", hex_col("#f5f2ea"), roughness=0.60, specular=0.20),
        "pagoda_stone": make_mat("Mat_FZ_Pagoda_Stone", hex_col("#c8c3b8"), roughness=0.76),
        "pagoda_gold": make_mat("Mat_FZ_Pagoda_Gold", hex_col("#e6b840"), roughness=0.26, metallic=0.74),

        # Three Lanes & Seven Alleys Min-Style Architecture (马鞍墙素白 + 黛灰瓦 + 栗色木构 + 朱砂点缀)
        "min_wall": make_mat("Mat_FZ_Min_Wall", hex_col("#f4f0e6"), roughness=0.62),
        "min_tile": make_mat("Mat_FZ_Min_Tile", hex_col("#3a404a"), roughness=0.52),
        "min_wood": make_mat("Mat_FZ_Min_Wood", hex_col("#542d1e"), roughness=0.54),
        "min_vermilion": make_mat("Mat_FZ_Min_Vermilion", hex_col("#c4332a"), roughness=0.44),
        "min_jade": make_mat("Mat_FZ_Min_Jade", hex_col("#1b6e5c"), roughness=0.38),
        "porcelain_white": make_mat("Mat_FZ_Porcelain", hex_col("#f8f9fc"), roughness=0.22, coat=0.50),

        # Signs (WebGL contract names!)
        "fz_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#4a1d19"), roughness=0.26, emission_strength=em_sign, image=textures["fz_main_sign"], image_emission=True),
        "fz_vert_sign": make_mat("Mat_PA_Sign", hex_col("#b5222c"), roughness=0.26, emission_strength=em_sign, image=textures["fz_vert_sign"], image_emission=True),
        "fz_side_sign": make_mat("Mat_Neon_Pink", hex_col("#184d42"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["fz_side_sign"], image_emission=True),
        "fz_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#213a4d"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["fz_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#d42430"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "happy_red": make_mat("Mat_FZ_Happy_Red", hex_col("#d92632"), roughness=0.24, metallic=0.18, coat=0.52),
        "taxi_mint": make_mat("Mat_FZ_Taxi_Mint", hex_col("#24ad98"), roughness=0.22, coat=0.58),

        # Ancient Rongcheng Banyan & White Jasmine Flora
        "banyan_bark": make_mat("Mat_FZ_Banyan_Bark", hex_col("#665344"), roughness=0.86),
        "banyan_root": make_mat("Mat_FZ_Banyan_Root", hex_col("#7d634d"), roughness=0.82),
        "banyan_dark": make_mat("Mat_FZ_Banyan_Dark", hex_col("#1f6932"), roughness=0.64),
        "banyan_mid": make_mat("Mat_FZ_Banyan_Mid", hex_col("#338a42"), roughness=0.62),
        "banyan_light": make_mat("Mat_FZ_Banyan_Light", hex_col("#54ab52"), roughness=0.60),
        "jasmine_white": make_mat("Mat_FZ_Jasmine_White", hex_col("#fbfaf2"), roughness=0.42),
        "jasmine_cream": make_mat("Mat_FZ_Jasmine_Cream", hex_col("#f5efc8"), roughness=0.44),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Fuzhou Minjiang Twin-Sail CBD Tower (福州闽江双塔)
# ---------------------------------------------------------------------------
def _sail_wing_ring(cx, cy, rx, ry, lean_sign, f, n_pts=20):
    """Streamlined wind-filled sail-wing cross section curving gently inward with height."""
    pts = []
    # Gentle inward bow toward the twin gap
    shift_x = cx - lean_sign * 0.14 * math.sin(f * math.pi * 0.85)
    taper = 1.0 - 0.34 * (f ** 1.35)
    # Taper top sharper into a crisp sail blade
    for i in range(n_pts):
        ang = (i / n_pts) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        # Almond/sail airfoil shaping: outer edge fuller, inner edge sleeker
        px = ca * rx * taper
        py = sa * ry * taper
        # Subtle sail camber along Y
        px += lean_sign * 0.055 * taper * (1.0 - sa * sa)
        pts.append((shift_x + px, cy + py))
    return pts


def build_minjiang_twin_sails(root, M):
    tg = make_empty("Landmark_Minjiang_Twin_Sails", location=(-2.34, 1.24, 0.0), parent=root)

    # 1. Riverfront Terraced Podium (y_max = 1.24 + 0.94 = 2.18 <= 2.42)
    pts_pod = rounded_rect_points(-1.08, -0.82, 1.08, 0.88, 0.24, 0.24, 0.24, 0.24, arc_steps=8)
    extruded_rounded_poly("FZ_Podium_Base", pts_pod, 0.0, 0.18, M["pagoda_stone"], parent=tg, bevel=0.018)
    pts_atr = rounded_rect_points(-0.98, -0.72, 0.98, 0.78, 0.20, 0.20, 0.20, 0.20, arc_steps=8)
    extruded_rounded_poly("FZ_Podium_Atrium", pts_atr, 0.16, 0.44, M["podium_glass"], parent=tg, bevel=0.015)
    extruded_rounded_poly("FZ_Podium_Cap", pts_atr, 0.43, 0.50, M["sail_silver"], parent=tg, bevel=0.014)
    # Minjiang cyan LED skirt around podium rim
    box_obj("FZ_Podium_LED_F", (0.0, -0.73, 0.46), (1.60, 0.03, 0.03), M["cbd_led_cyan"], bevel=0.005, parent=tg)

    # 2. Twin Soaring Curved Sail-Wing Supertalls (separated cleanly so mid-air skybridge shines!)
    rng = random.Random(5102)
    tower_specs = [
        ("SailL", -0.58,  0.04, 0.34, 0.48, -1.0, 5.20, M["pa_glass"], M["cbd_led_cyan"]),
        ("SailR",  0.56, -0.04, 0.32, 0.46,  1.0, 4.78, M["bamboo_glass"], M["cbd_led_gold"]),
    ]
    z0 = 0.46
    n_rings = 18
    n_pts = 20

    for tag, cx, cy, rx, ry, lean_sign, z_top, glass_mat, spine_led in tower_specs:
        bm = bmesh.new()
        rings_v = []
        for ri in range(n_rings + 1):
            f = ri / n_rings
            z = z0 + f * (z_top - z0)
            # Slanted sail-crest top on final 2 rings
            pts2 = _sail_wing_ring(cx, cy, rx, ry, lean_sign, f, n_pts=n_pts)
            row = []
            for (px, py) in pts2:
                # Diagonal sail crest slope upward toward outer edge!
                z_slope = 0.0
                if f > 0.86:
                    k_top = (f - 0.86) / 0.14
                    z_slope = k_top * (0.28 * (-lean_sign * (px - cx) / max(rx, 0.1)) + 0.12 * ((py - cy) / max(ry, 0.1)))
                row.append(bm.verts.new((px, py, z + z_slope)))
            rings_v.append(row)
        bm.verts.ensure_lookup_table()
        for ri in range(n_rings):
            for i in range(n_pts):
                j = (i + 1) % n_pts
                bm.faces.new([rings_v[ri][i], rings_v[ri][j], rings_v[ri + 1][j], rings_v[ri + 1][i]])
        bm.faces.new(list(reversed(rings_v[0])))
        bm.faces.new(rings_v[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        create_mesh_object(f"FZ_{tag}_Glass", bm, glass_mat, parent=tg, smooth=True)

        # Sculpted Silver Steel Vertical Sail Ribs & Minjiang LED Spines!
        for rib_i, ang_deg in enumerate((0, 90, 180, 270)):
            ang = math.radians(ang_deg)
            rib_pts = []
            for ri in range(n_rings + 1):
                f = ri / n_rings
                z = z0 + f * (z_top - z0)
                pts2 = _sail_wing_ring(cx, cy, rx * 1.03, ry * 1.03, lean_sign, f, n_pts=n_pts)
                idx_p = int((ang_deg / 360.0) * n_pts) % n_pts
                px, py = pts2[idx_p]
                z_slope = 0.0
                if f > 0.86:
                    k_top = (f - 0.86) / 0.14
                    z_slope = k_top * (0.28 * (-lean_sign * (px - cx) / max(rx, 0.1)) + 0.12 * ((py - cy) / max(ry, 0.1)))
                rib_pts.append((px, py, z + z_slope))
            is_outer = (lean_sign < 0 and ang_deg == 180) or (lean_sign > 0 and ang_deg == 0)
            is_front = (ang_deg == 270)
            rmat = spine_led if (is_outer or is_front) else M["sail_silver"]
            tube_curve(f"FZ_{tag}_Rib_{rib_i}", rib_pts, 0.022 if is_outer else 0.017, rmat, parent=tg, bevel_res=3)

        # Horizontal floor bands & glowing warm office windows
        for zi in range(1, 10):
            f = zi / 10.0
            z = z0 + f * (z_top - 0.35 - z0)
            pts2 = _sail_wing_ring(cx, cy, rx * 1.02, ry * 1.02, lean_sign, f, n_pts=n_pts)
            pts3 = [(px, py, z) for (px, py) in pts2] + [(pts2[0][0], pts2[0][1], z)]
            tube_curve(f"FZ_{tag}_Floor_{zi}", pts3, 0.013, M["sail_silver"], parent=tg, bevel_res=2)

            # Lit office windows on front & sides
            for wi in (3, 7, 13, 15, 17):
                if rng.random() < 0.62:
                    wx, wy = pts2[wi]
                    nx_p, ny_p = pts2[(wi + 1) % n_pts]
                    px_p, py_p = pts2[(wi - 1) % n_pts]
                    tang = math.atan2(ny_p - py_p, nx_p - px_p)
                    wmat = M["window_lit_warm"] if (zi + wi) % 2 == 0 else M["window_lit_soft"]
                    box_obj(f"FZ_{tag}_Win_{zi}_{wi}", (wx, wy, z - 0.16), (0.14, 0.024, 0.075), wmat, bevel=0.004, rotation=(0, 0, tang), parent=tg)

        # Glowing Sail Crown Rim + Slender Spire Mast
        top_pts2 = _sail_wing_ring(cx, cy, rx * 1.04, ry * 1.04, lean_sign, 1.0, n_pts=n_pts)
        top_pts3 = []
        for (px, py) in top_pts2:
            z_s = 0.28 * (-lean_sign * (px - cx) / max(rx, 0.1)) + 0.12 * ((py - cy) / max(ry, 0.1))
            top_pts3.append((px, py, z_top + z_s + 0.02))
        top_pts3.append(top_pts3[0])
        tube_curve(f"FZ_{tag}_Crown", top_pts3, 0.026, M["bamboo_crown"], parent=tg, bevel_res=3)

        spire_x = cx - lean_sign * (rx * 0.32)
        cyl_obj(f"FZ_{tag}_Spire", (spire_x, cy, z_top + 0.34), 0.024, 0.56, M["sail_silver"], vertices=12, radius2=0.007, parent=tg)
        sphere_obj(f"FZ_{tag}_Beacon", (spire_x, cy, z_top + 0.63), 0.026, M["bamboo_crown"], subdivisions=2, parent=tg)

    # 3. Luminous Mid-Air Skybridge Linking the Twin Sails (clearly visible from hero & back angles!)
    box_obj("FZ_Skybridge_Floor", (0.0, 0.0, 2.74), (0.98, 0.42, 0.068), M["sail_silver"], bevel=0.012, parent=tg)
    box_obj("FZ_Skybridge_Roof",  (0.0, 0.0, 3.08), (0.98, 0.42, 0.064), M["sail_silver"], bevel=0.012, parent=tg)
    box_obj("FZ_Skybridge_Glass", (0.0, 0.0, 2.91), (0.92, 0.36, 0.28), M["podium_glass"], bevel=0.010, parent=tg)
    box_obj("FZ_Skybridge_LEDF",  (0.0, -0.215, 2.74), (0.92, 0.028, 0.040), M["cbd_led_cyan"], bevel=0.005, parent=tg)
    box_obj("FZ_Skybridge_LEDB",  (0.0,  0.215, 2.74), (0.92, 0.028, 0.040), M["cbd_led_magenta"], bevel=0.005, parent=tg)
    box_obj("FZ_Skybridge_LEDT",  (0.0, -0.215, 3.08), (0.92, 0.028, 0.036), M["cbd_led_gold"], bevel=0.005, parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Landmark #2: Fuzhou White Pagoda (福州白塔 — 5-Tier Octagonal Min Heritage Pagoda)
# ---------------------------------------------------------------------------
def build_fuzhou_white_pagoda(root, M):
    # Centered at (0.18, 1.44), radius <= 0.88 -> y_max = 2.32 <= 2.42 (clear of viaduct at y=2.63!)
    pg = make_empty("Landmark_Fuzhou_White_Pagoda", location=(0.18, 1.44, 0.0), parent=root)

    # 1. Terraced Granite Stone Plaza + White Balustrade
    cyl_obj("WP_Plaza_Base", (0.0, 0.0, 0.12), 0.88, 0.24, M["pagoda_stone"], vertices=8, rotation=(0, 0, math.radians(22.5)), bevel=0.016, smooth=False, parent=pg)
    cyl_obj("WP_Plaza_Step", (0.0, 0.0, 0.28), 0.76, 0.12, M["pagoda_white"], vertices=8, rotation=(0, 0, math.radians(22.5)), bevel=0.012, smooth=False, parent=pg)
    # Front stone stair steps facing -Y
    for si in range(3):
        box_obj(f"WP_Stair_{si}", (0.0, -0.78 - si * 0.065, 0.24 - si * 0.08), (0.34, 0.08, 0.075), M["pagoda_stone"], bevel=0.008, parent=pg)
    # 8 carved stone balustrade posts around terrace
    for k in range(8):
        ang = math.radians(22.5 + k * 45.0)
        px, py = math.cos(ang) * 0.72, math.sin(ang) * 0.72
        cyl_obj(f"WP_Post_{k}", (px, py, 0.39), 0.024, 0.12, M["pagoda_white"], vertices=8, parent=pg)
        sphere_obj(f"WP_PostBall_{k}", (px, py, 0.46), 0.026, M["pagoda_gold"], subdivisions=2, parent=pg)

    # 2. Five Whitewashed Octagonal Tiers with Dark-Grey Upturned Eaves & Golden Accent Uplights
    tiers = [
        (0.34, 0.56, 0.58, 0.82),
        (0.92, 0.49, 0.52, 0.73),
        (1.44, 0.42, 0.47, 0.64),
        (1.91, 0.36, 0.42, 0.55),
        (2.33, 0.30, 0.38, 0.47),
    ]
    for ti, (z_base, r_shaft, h_tier, r_eave) in enumerate(tiers):
        # Whitewashed octagonal pagoda shaft
        cyl_obj(
            f"WP_Shaft_{ti}",
            (0.0, 0.0, z_base + h_tier * 0.50),
            r_shaft,
            h_tier,
            M["pagoda_white"],
            vertices=8,
            radius2=r_shaft * 0.96,
            rotation=(0, 0, math.radians(22.5)),
            smooth=False,
            bevel=0.010,
            parent=pg,
        )
        # Vermilion structural corner pilasters & arched warm window niches on 4 cardinal faces
        for k in range(8):
            ang = math.radians(22.5 + k * 45.0)
            px, py = math.cos(ang) * (r_shaft * 0.99), math.sin(ang) * (r_shaft * 0.99)
            cyl_obj(f"WP_Col_{ti}_{k}", (px, py, z_base + h_tier * 0.46), 0.018, h_tier * 0.86, M["min_vermilion"], vertices=8, parent=pg)
        for fi, fang in enumerate((0, 90, 180, 270)):
            rad = math.radians(fang)
            dist = r_shaft * 0.92
            wx, wy = math.cos(rad) * dist, math.sin(rad) * dist
            # Dark timber frame + warm interior arched glow
            box_obj(
                f"WP_NicheFrame_{ti}_{fi}",
                (wx, wy, z_base + h_tier * 0.44),
                (0.035, 0.14 - ti * 0.012, h_tier * 0.52),
                M["min_wood"],
                bevel=0.005,
                rotation=(0, 0, rad),
                parent=pg,
            )
            box_obj(
                f"WP_NicheGlow_{ti}_{fi}",
                (math.cos(rad) * (dist + 0.010), math.sin(rad) * (dist + 0.010), z_base + h_tier * 0.44),
                (0.022, 0.09 - ti * 0.008, h_tier * 0.40),
                M["shop_interior"] if ti % 2 == 0 else M["window_lit_warm"],
                bevel=0.004,
                rotation=(0, 0, rad),
                parent=pg,
            )

        # Under-eave vermilion Dou-Gong collar + golden night uplight ring
        z_eave = z_base + h_tier
        cyl_obj(f"WP_Bracket_{ti}", (0.0, 0.0, z_eave - 0.04), r_shaft * 1.07, 0.075, M["min_vermilion"], vertices=8, rotation=(0, 0, math.radians(22.5)), smooth=False, parent=pg)
        cyl_obj(f"WP_LED_{ti}", (0.0, 0.0, z_eave - 0.075), r_shaft * 1.04, 0.022, M["cbd_led_gold"], vertices=8, rotation=(0, 0, math.radians(22.5)), smooth=False, parent=pg)

        # Sweeping dark-grey octagonal tile roof eave
        cyl_obj(
            f"WP_Eave_{ti}",
            (0.0, 0.0, z_eave + 0.06),
            r_eave,
            0.16,
            M["min_tile"],
            vertices=8,
            radius2=r_shaft * 0.88,
            rotation=(0, 0, math.radians(22.5)),
            smooth=False,
            bevel=0.012,
            parent=pg,
        )
        # 8 upturned Min-style flying eave corner tips!
        for k in range(8):
            ang = math.radians(22.5 + k * 45.0)
            tx, ty = math.cos(ang) * (r_eave * 0.99), math.sin(ang) * (r_eave * 0.99)
            box_obj(
                f"WP_Tip_{ti}_{k}",
                (tx, ty, z_eave + 0.02),
                (0.11 - ti * 0.008, 0.042, 0.032),
                M["min_tile"],
                bevel=0.006,
                rotation=(0.0, math.radians(-24.0), ang),
                parent=pg,
            )

    # 3. Steep Crown Roof & Gleaming Golden Lotus-Stupa Finial (total z ≈ 3.65!)
    z_top = 2.71
    cyl_obj("WP_Roof_Cap", (0.0, 0.0, z_top + 0.22), 0.44, 0.34, M["min_tile"], vertices=8, radius2=0.08, rotation=(0, 0, math.radians(22.5)), smooth=False, bevel=0.010, parent=pg)
    cyl_obj("WP_Finial_Lotus", (0.0, 0.0, z_top + 0.43), 0.11, 0.09, M["pagoda_gold"], vertices=14, radius2=0.075, parent=pg)
    sphere_obj("WP_Finial_Orb1", (0.0, 0.0, z_top + 0.54), 0.082, M["pagoda_gold"], subdivisions=2, parent=pg)
    cyl_obj("WP_Finial_Rings", (0.0, 0.0, z_top + 0.68), 0.046, 0.18, M["cbd_led_gold"], vertices=12, radius2=0.022, parent=pg)
    cyl_obj("WP_Finial_Spire", (0.0, 0.0, z_top + 0.84), 0.018, 0.20, M["pagoda_gold"], vertices=10, radius2=0.005, parent=pg)
    sphere_obj("WP_Finial_Tip", (0.0, 0.0, z_top + 0.95), 0.028, M["bamboo_crown"], subdivisions=2, parent=pg)

    return pg


# ---------------------------------------------------------------------------
# Hero Street Building: Three Lanes & Seven Alleys Saddle-Gable Tea & Fishball House
# ---------------------------------------------------------------------------
def _build_fuzhou_saddle_gable(name, x_pos, D, z_base, h_wall, M, parent):
    """Build Fuzhou's unmistakable sweeping curved Saddle-Shaped White Gable Firewall (马鞍墙)!"""
    # Profile in (Y, Z) extruded along X (thickness 0.11)
    half_d = D * 0.5 + 0.10
    n_arc = 16
    pts_yz = []
    # Base rectangle corners
    pts_yz.append((-half_d, z_base))
    pts_yz.append(( half_d, z_base))
    # Sweeping curved saddle crest: rises to high central arch, dips slightly, then flares upward at both tips!
    for i in range(n_arc + 1):
        u = 1.0 - 2.0 * (i / n_arc)  # +1 -> -1
        y = u * half_d
        # Classic Fuzhou Ma'an (horse-saddle) silhouette: central dome + gentle dip + flared upturned ends
        saddle = 0.28 * math.cos(u * math.pi * 0.5) + 0.14 * (u ** 4) + 0.06 * math.cos(u * math.pi * 1.5)
        z = z_base + h_wall + saddle
        pts_yz.append((y, z))

    # Build extruded mesh along X
    bm = bmesh.new()
    thick = 0.055
    v_l = [bm.verts.new((x_pos - thick, y, z)) for (y, z) in pts_yz]
    v_r = [bm.verts.new((x_pos + thick, y, z)) for (y, z) in pts_yz]
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(v_l)))
    bm.faces.new(v_r)
    n = len(pts_yz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([v_l[i], v_l[j], v_r[j], v_r[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_Wall", bm, M["min_wall"], parent=parent, smooth=False)

    # Dark charcoal grey-tile curved coping ridge along top of the saddle gable!
    crest_pts = [(x_pos, y, z + 0.025) for (y, z) in pts_yz[2:]]
    tube_curve(f"{name}_Coping", crest_pts, 0.044, M["min_tile"], parent=parent, bevel_res=3)
    # Vermilion-ochre decorative Min plaster trim stripe visible on BOTH outer & inner faces of the saddle curve!
    for side_dx, sfx in ((-0.052, "L"), (0.052, "R")):
        trim_pts = [(x_pos + side_dx, y, z - 0.075) for (y, z) in pts_yz[2:]]
        tube_curve(f"{name}_VermilionTrim_{sfx}", trim_pts, 0.016, M["min_vermilion"], parent=parent, bevel_res=2)


def build_sanfang_qixiang_house(root, M):
    qg = make_empty("Hero_Sanfang_Qixiang", location=(-0.34, -0.20, 0.0), parent=root)
    W, D = 2.12, 1.10
    H_g, H_u = 0.78, 0.82

    # 1. Ground Floor: Dark-Wood Colonnade, Vermilion Eaves & Warm Tea/Fishball Counter
    box_obj("SF_Ground_Core", (0.0, 0.10, H_g * 0.5), (W - 0.10, D - 0.24, H_g), M["min_wall"], bevel=0.018, parent=qg)
    box_obj("SF_Shop_Glow",   (0.0, -0.29, 0.39), (W - 0.34, 0.05, 0.54), M["shop_interior"], bevel=0.008, parent=qg)

    # Carved dark-timber storefront frame & lattice panes
    for px in (-0.96, -0.34, 0.34, 0.96):
        cyl_obj(f"SF_Col_{px:.2f}", (px, -D * 0.5 + 0.06, H_g * 0.5), 0.048, H_g, M["min_wood"], vertices=12, parent=qg)
        cyl_obj(f"SF_ColBase_{px:.2f}", (px, -D * 0.5 + 0.06, 0.055), 0.072, 0.11, M["pagoda_stone"], vertices=12, parent=qg)
    # Vermilion lintel beam + sloped dark-tile Min awning (strictly inside y >= -0.92!)
    box_obj("SF_Front_Beam", (0.0, -D * 0.5 + 0.06, H_g - 0.05), (W, 0.12, 0.10), M["min_vermilion"], bevel=0.012, parent=qg)
    box_obj("SF_Awning", (0.0, -D * 0.5 - 0.08, H_g + 0.01), (W + 0.04, 0.28, 0.045), M["min_tile"], bevel=0.012, rotation=(math.radians(18), 0, 0), parent=qg)

    # Carved wooden doorway + fishball serving counter window
    box_obj("SF_DoorFrame", (0.0, -0.31, 0.38), (0.60, 0.05, 0.56), M["min_wood"], bevel=0.008, parent=qg)
    for bar_x in (-0.16, 0.0, 0.16):
        box_obj(f"SF_DoorMullion_{bar_x:.2f}", (bar_x, -0.325, 0.38), (0.022, 0.024, 0.50), M["min_wood"], bevel=0.003, parent=qg)

    # Sidewalk Jasmine Tea & Fuzhou Fishball Tables (y = -0.20 - 0.72 = -0.92, strictly inside y >= -1.12!)
    for idx, tx in enumerate((-0.64, 0.64)):
        cyl_obj(f"SF_TableTop_{idx}", (tx, -D * 0.5 - 0.14, 0.19), 0.095, 0.024, M["min_wood"], vertices=14, parent=qg)
        cyl_obj(f"SF_TableLeg_{idx}", (tx, -D * 0.5 - 0.14, 0.095), 0.020, 0.18, M["min_wood"], vertices=10, parent=qg)
        # Steaming porcelain Fuzhou fishball bowl + jasmine teapot!
        cyl_obj(f"SF_Bowl_{idx}", (tx - 0.02, -D * 0.5 - 0.14, 0.222), 0.036, 0.034, M["porcelain_white"], vertices=12, radius2=0.042, parent=qg)
        sphere_obj(f"SF_Teapot_{idx}", (tx + 0.04, -D * 0.5 - 0.12, 0.222), 0.024, M["min_jade"], subdivisions=2, parent=qg)
        for dx in (-0.12, 0.12):
            cyl_obj(f"SF_Stool_{idx}_{dx:.2f}", (tx + dx, -D * 0.5 - 0.14, 0.10), 0.038, 0.11, M["min_vermilion"], vertices=10, parent=qg)

    # 2. Second Floor: Whitewashed Min Plaster + Carved Wood Lattice Windows
    z_u = H_g + H_u * 0.5
    box_obj("SF_Upper_Body", (0.0, 0.0, z_u), (W - 0.08, D, H_u), M["min_wall"], bevel=0.018, parent=qg)
    box_obj("SF_Mid_Trim", (0.0, 0.0, H_g + 0.03), (W + 0.02, D + 0.06, 0.065), M["min_wood"], bevel=0.010, parent=qg)

    # 3 Front Carved Timber Lattice Windows with Warm Glow
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        box_obj(f"SF_WinFrame_{bi}", (bx, -D * 0.5 - 0.012, z_u + 0.02), (0.44, 0.042, 0.48), M["min_wood"], bevel=0.007, parent=qg)
        box_obj(f"SF_WinGlow_{bi}",  (bx, -D * 0.5 - 0.026, z_u + 0.02), (0.36, 0.022, 0.40), M["window_lit_warm"] if bi == 1 else M["window_lit_soft"], bevel=0.004, parent=qg)
        # Delicate wooden lattice crossbars
        box_obj(f"SF_WinBarV_{bi}", (bx, -D * 0.5 - 0.036, z_u + 0.02), (0.020, 0.018, 0.40), M["min_wood"], bevel=0.002, parent=qg)
        box_obj(f"SF_WinBarH_{bi}", (bx, -D * 0.5 - 0.036, z_u + 0.02), (0.36, 0.018, 0.020), M["min_wood"], bevel=0.002, parent=qg)
        box_obj(f"SF_WinRail_{bi}", (bx, -D * 0.5 - 0.042, z_u - 0.22), (0.46, 0.055, 0.040), M["min_vermilion"], bevel=0.006, parent=qg)

    # Side-Right Window cleanly mounted on the outer face of the right saddle gable (facing Road B!)
    box_obj("SF_SideWinFrame", (W * 0.5 + 0.068, 0.06, z_u + 0.02), (0.036, 0.46, 0.46), M["min_wood"], bevel=0.007, parent=qg)
    box_obj("SF_SideWinGlow",  (W * 0.5 + 0.082, 0.06, z_u + 0.02), (0.020, 0.38, 0.38), M["window_lit_warm"], bevel=0.004, parent=qg)
    box_obj("SF_SideWinBarV",  (W * 0.5 + 0.090, 0.06, z_u + 0.02), (0.014, 0.020, 0.38), M["min_wood"], bevel=0.002, parent=qg)
    box_obj("SF_SideWinBarH",  (W * 0.5 + 0.090, 0.06, z_u + 0.02), (0.014, 0.38, 0.020), M["min_wood"], bevel=0.002, parent=qg)
    box_obj("SF_SideWinG",     (W * 0.5 + 0.065, 0.12, 0.38), (0.036, 0.42, 0.44), M["shop_interior"], bevel=0.006, parent=qg)

    # 3. Iconic Fuzhou Sweeping Curved Saddle-Shaped White Gable Firewalls (马鞍墙!!) + Pitched Grey-Tile Roof!
    _build_fuzhou_saddle_gable("SF_Saddle_Left",  -W * 0.5 - 0.01, D, 0.0, H_g + H_u + 0.04, M, qg)
    _build_fuzhou_saddle_gable("SF_Saddle_Right",  W * 0.5 + 0.01, D, 0.0, H_g + H_u + 0.04, M, qg)

    # Pitched dark-grey tile roof nestled cleanly between the twin saddle walls
    z_r = H_g + H_u
    box_obj("SF_Roof_Front", (0.0, -0.30, z_r + 0.14), (W - 0.06, 0.66, 0.068), M["min_tile"], bevel=0.016, rotation=(math.radians(24), 0, 0), parent=qg)
    box_obj("SF_Roof_Back",  (0.0,  0.30, z_r + 0.14), (W - 0.06, 0.66, 0.068), M["min_tile"], bevel=0.016, rotation=(math.radians(-24), 0, 0), parent=qg)
    box_obj("SF_Roof_Ridge", (0.0,  0.00, z_r + 0.28), (W - 0.06, 0.10, 0.075), M["min_vermilion"], bevel=0.014, parent=qg)
    # Front central decorative stepped white Min crest emblem
    box_obj("SF_Front_CrestBase", (0.0, -D * 0.5 - 0.02, z_r + 0.06), (0.76, 0.08, 0.14), M["min_wall"], bevel=0.014, parent=qg)
    box_obj("SF_Front_CrestCap",  (0.0, -D * 0.5 - 0.02, z_r + 0.15), (0.82, 0.10, 0.045), M["min_tile"], bevel=0.008, parent=qg)

    # 4. Crisp CoreText Chinese Signs (sign_box!)
    sign_box("Sign_FZ_Main", (0.0, -D * 0.5 - 0.10, H_g + 0.10), (1.30, 0.07, 0.34), M["fz_main_sign"], M["pagoda_gold"], face_axis="y", parent=qg)
    sign_box("Sign_FZ_Vert", (-W * 0.5 - 0.22, -D * 0.5 + 0.02, H_g + 0.42), (0.28, 0.08, 0.72), M["fz_vert_sign"], M["pagoda_gold"], face_axis="y", parent=qg)
    for bz in (H_g + 0.22, H_g + 0.62):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W * 0.5 - 0.06, -D * 0.5 + 0.02, bz), (0.14, 0.036, 0.036), M["min_wood"], bevel=0.005, parent=qg)
    sign_box("Sign_FZ_Side", (W * 0.5 + 0.09, 0.10, H_g + 0.04), (0.07, 0.72, 0.25), M["fz_side_sign"], M["min_jade"], face_axis="x", parent=qg)

    # 5. Rich 360° Back Elevation (Windows, Back Timber Door, AC Units & 榕城古巷 Plaque)
    for bx in (-0.62, 0.0, 0.62):
        box_obj(f"SF_BackWin_{bx:.2f}", (bx, D * 0.5 + 0.012, z_u + 0.04), (0.30, 0.034, 0.34), M["window_lit_soft"], bevel=0.006, parent=qg)
        box_obj(f"SF_BackSill_{bx:.2f}", (bx, D * 0.5 + 0.03, z_u - 0.14), (0.36, 0.055, 0.034), M["min_wood"], bevel=0.006, parent=qg)
    box_obj("SF_Back_Door", (0.0, D * 0.5 + 0.02, 0.34), (0.38, 0.042, 0.58), M["min_wood"], bevel=0.008, parent=qg)
    sign_box("Sign_FZ_Back", (0.0, D * 0.5 + 0.06, 0.76), (0.72, 0.065, 0.25), M["fz_back_sign"], M["min_jade"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.68, 0.68)):
        box_obj(f"SF_Back_AC_{idx}", (ax, D * 0.5 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"SF_Back_ACFan_{idx}", (ax, D * 0.5 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. 4 Swaying Min Silk Lanterns (Anim_Lantern_0..3) strictly inside y >= -0.92
    for i, lx in enumerate((-0.80, -0.27, 0.27, 0.80)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D * 0.5 - 0.15, H_g - 0.04), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.064, 0.064, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.034, 0.020, M["pagoda_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.030, 0.020, M["pagoda_gold"], vertices=10, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Fuzhou Street DNA: Ancient Rongcheng Giant Banyan Trees (古榕树), Min Shelter & 'FZ' Totem
# ---------------------------------------------------------------------------
def build_banyan_tree(name, location, scale, M, parent, seed=51):
    """Ancient Rongcheng Giant Banyan Tree (榕城古榕树): broad umbrella canopy + cascading aerial roots + jasmine blossoms!"""
    rng = random.Random(seed)
    tg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit",  (0.0, 0.0, 0.035), (0.54 * scale, 0.54 * scale, 0.07), M["planter_stone"], bevel=0.012, parent=tg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.045), (0.42 * scale, 0.42 * scale, 0.06), M["soil_dark"], bevel=0.008, parent=tg)

    # Thick gnarled banyan trunk + buttress root flares
    cyl_obj(f"{name}_Trunk", (0.0, 0.0, 0.40 * scale), 0.125 * scale, 0.80 * scale, M["banyan_bark"], vertices=12, radius2=0.082 * scale, parent=tg)
    branches = [
        [(0.0, 0.0, 0.68 * scale), ( 0.36 * scale, -0.12 * scale, 0.98 * scale)],
        [(0.0, 0.0, 0.72 * scale), (-0.36 * scale,  0.14 * scale, 1.02 * scale)],
        [(0.0, 0.0, 0.74 * scale), ( 0.06 * scale,  0.34 * scale, 1.00 * scale)],
        [(0.0, 0.0, 0.70 * scale), (-0.12 * scale, -0.32 * scale, 0.96 * scale)],
    ]
    for bi, pts in enumerate(branches):
        tube_curve(f"{name}_Branch_{bi}", pts, 0.044 * scale, M["banyan_bark"], parent=tg, bevel_res=3)

    # Cascading signature banyan aerial roots hanging gracefully from outstretched limbs!
    for ri in range(8):
        ang = (ri / 8.0) * 2.0 * math.pi + rng.uniform(-0.15, 0.15)
        rad = rng.uniform(0.22, 0.38) * scale
        rx, ry = math.cos(ang) * rad, math.sin(ang) * rad
        z_bot = rng.uniform(0.14, 0.42) * scale
        r_pts = [
            (rx * 0.92, ry * 0.92, 0.98 * scale),
            (rx * 1.03, ry * 1.03, (0.98 + z_bot) * 0.5 * scale),
            (rx * 0.98, ry * 0.98, z_bot),
        ]
        tube_curve(f"{name}_AerialRoot_{ri}", r_pts, 0.012 * scale, M["banyan_root"], parent=tg, bevel_res=2)

    # Broad lush layered emerald umbrella canopy!
    canopy = [
        ( 0.00,  0.00, 1.24, 0.48, M["banyan_dark"]),
        ( 0.38, -0.14, 1.08, 0.36, M["banyan_mid"]),
        (-0.38,  0.16, 1.12, 0.37, M["banyan_mid"]),
        ( 0.14,  0.34, 1.10, 0.34, M["banyan_dark"]),
        (-0.22, -0.30, 1.06, 0.33, M["banyan_mid"]),
        ( 0.04, -0.02, 1.44, 0.34, M["banyan_light"]),
        ( 0.24,  0.18, 1.28, 0.28, M["banyan_light"]),
    ]
    for ci, (cx, cy, cz, r, cmat) in enumerate(canopy):
        sphere_obj(
            f"{name}_Canopy_{ci}",
            (cx * scale, cy * scale, cz * scale),
            (r * scale * 1.24, r * scale * 1.18, r * scale * 0.68),
            cmat,
            subdivisions=2,
            parent=tg,
        )

    # Fragrant White Fuzhou Jasmine Blossom accents clearly crowning the outer umbrella canopy!
    for ji, (jx, jy, jz, jr) in enumerate((
        ( 0.44, -0.42, 1.24, 0.105), (-0.42, -0.38, 1.20, 0.100),
        ( 0.64, -0.10, 1.18, 0.105), (-0.60,  0.24, 1.22, 0.100),
        ( 0.06, -0.04, 1.66, 0.110), ( 0.28,  0.48, 1.24, 0.095),
        (-0.18, -0.44, 1.38, 0.095), ( 0.34,  0.22, 1.48, 0.095),
    )):
        sphere_obj(
            f"{name}_Jasmine_{ji}",
            (jx * scale, jy * scale, jz * scale),
            (jr * scale, jr * scale, jr * 0.80 * scale),
            M["jasmine_white"] if ji % 2 == 0 else M["jasmine_cream"],
            subdivisions=2,
            parent=tg,
        )
    return tg


def build_fuzhou_street_features(root, M):
    fg = make_empty("Fuzhou_Street_Features", parent=root)

    # 1. Min-Eave Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90°
    shg = make_empty("Min_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["pagoda_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["min_wood"], vertices=12, parent=shg)
    # Min-style curved grey-tile roof + vermilion ridge + mini white saddle side trim
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.90), (1.42, 0.36, 0.052), M["min_tile"], bevel=0.014, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.14, 0.90), (1.42, 0.36, 0.052), M["min_tile"], bevel=0.014, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.02, 0.97), (1.46, 0.08, 0.062), M["min_vermilion"], bevel=0.012, parent=shg)
    for sx in (-0.70, 0.70):
        box_obj(f"Shelter_SaddleTrim_{sx:.2f}", (sx, -0.02, 0.90), (0.045, 0.52, 0.14), M["min_wall"], bevel=0.010, parent=shg)
    # Transit Map Lightbox
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["min_wood"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Wood bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["min_wood"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Fuzhou Metro Crimson 'FZ' Totem
    mg = make_empty("Fuzhou_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["happy_red"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["min_wall"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["min_wall"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["happy_red"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Ancient Rongcheng Giant Banyan Trees (榕城古榕树 — zero streetlamp/pedestrian collisions!)
    build_banyan_tree("Tree_FZ_Banyan_Boulevard", (-2.55, -3.35, 0.0), 0.96, M, fg, seed=51)
    build_banyan_tree("Tree_FZ_Banyan_BackPlaza", (-3.36, -0.15, 0.0), 0.92, M, fg, seed=52)
    build_banyan_tree("Tree_FZ_Banyan_RightFront", ( 3.44, -3.32, 0.0), 0.78, M, fg, seed=53)
    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_fuzhou_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_fuzhou_textures()
    M = create_fuzhou_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=5101, bush_accent_mat=M["jasmine_white"])
    build_minjiang_twin_sails(root, M)
    build_fuzhou_white_pagoda(root, M)
    build_sanfang_qixiang_house(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["happy_red"],
        portal_accent_mat=M["happy_red"],
        flower_mats=[M["jasmine_white"], M["jasmine_cream"], M["happy_red"]],
        seed=5102,
    )
    build_fuzhou_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["min_jade"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Fuzhou Mint-Teal & White Taxi + Happy-Red & White Shuttle
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_mint"], M["car_white"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["happy_red"], M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.25, 2.05, 6.28), loc2=(1.62, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="fuzhou",
        opts=opts,
        sky_top="#7eb8eb",
        sky_mid="#d7eaf8",
        sky_bot="#f4eee3",
        ortho_scale=13.5,
        target_z=1.76,
    )


if __name__ == "__main__":
    build_fuzhou_diorama()
