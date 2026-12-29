"""Jinan (济南) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Jinan Greenland Puli Center (济南绿地中心) — iconic tapering triangular-chamfered crystalline
                glass supertall (z = 0..5.25) with faceted step-back glass planes, champagne-silver structural
                mullions, warm lit office windows & spring-cyan glowing crown
  - Back-Right: Daming Lake Chaoran Pavilion (大明湖超然楼) — Jinan's iconic multi-tier soaring Ming-Qing
                golden-lit wooden pagoda tower (4 stacked upturned dark-copper/gold-trimmed eaves over crimson
                colonnades & glowing warm interior) rising from a turquoise Baotu Spring / Daming Lake lotus
                water plinth
  - Front-Ctr:  Qushuiting Street Baotu Spring Teahouse (曲水亭街趵突泉茶社) — Shandong grey-brick & warm cedar
                eaves, carved lattice windows, outdoor spring-water tea tables, 4 swaying lanterns, crisp
                CoreText signs (泉城济南 / 超然楼 / 趵突泉 / 大明湖) & 360° back courtyard wall
  - Elevated:   Jinan Metro (white + vibrant spring-blue stripe) + pink lotus viaduct planters
  - Street:     Jinan Classic Emerald-Green & Cream Taxi + Spring-Blue shuttle, Jinan Metro blue 'JN' totem,
                spring-pavilion bus shelter on LEFT sidewalk (-2.48, -3.32), Daming Lake Weeping Willows +
                pink lotus accents, North-China loess earth base

Outputs:
  models/jinan.blend, models/jinan.glb, models/jinan_preview.png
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


def generate_jinan_textures():
    textures = generate_common_textures(seed=5201, sidewalk_tint=(0.81, 0.80, 0.78))

    textures["jn_main_sign"] = make_cjk_sign_image(
        "Tex_JN_Main_Sign",
        "泉城济南",
        bg_hex="#143d59",
        fg_hex="#ffe88a",
        border_hex="#68c4e8",
        width=576,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["jn_vert_sign"] = make_cjk_sign_image(
        "Tex_JN_Vert_Sign",
        "超然楼",
        bg_hex="#7d1f1c",
        fg_hex="#ffdf70",
        border_hex="#e6b63e",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    textures["jn_side_sign"] = make_cjk_sign_image(
        "Tex_JN_Side_Sign",
        "趵突泉",
        bg_hex="#154d4f",
        fg_hex="#f2fcff",
        border_hex="#6ad6cf",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["jn_back_sign"] = make_cjk_sign_image(
        "Tex_JN_Back_Sign",
        "大明湖",
        bg_hex="#1f3b5c",
        fg_hex="#ffe89c",
        border_hex="#f08eb0",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_JN_Metro_Logo",
        "JN",
        bg_hex="#1878cc",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_jinan_materials(textures, night_mode=False):
    M = create_base_materials(
        textures,
        soil_mid_hex="#c29456",
        soil_dark_hex="#665341",
        night_mode=night_mode,
    )
    em_sign = 2.6 if night_mode else 0.18

    M.update({
        # Greenland Puli Center Champagne-Silver Mullions
        "puli_champagne": make_mat("Mat_JN_Puli_Champagne", hex_col("#dfd8c8"), roughness=0.28, metallic=0.62, specular=0.68),

        # Daming Lake Chaoran Pavilion Palette (超然楼：朱红柱廊 + 铜褐金边飞檐 + 碧绿泉水荷花)
        "chaoran_crimson": make_mat("Mat_JN_Chaoran_Crimson", hex_col("#a82422"), roughness=0.42),
        "chaoran_copper": make_mat("Mat_JN_Chaoran_Copper", hex_col("#46382f"), roughness=0.40, metallic=0.52),
        "chaoran_gold": make_mat("Mat_JN_Chaoran_Gold", hex_col("#ebb842"), roughness=0.26, metallic=0.72),
        "spring_stone": make_mat("Mat_JN_Spring_Stone", hex_col("#d9d5cc"), roughness=0.72),
        "spring_water": make_mat("Mat_JN_Spring_Water", hex_col("#1ba39c"), roughness=0.10, specular=0.88, coat=0.78),
        "lotus_pad": make_mat("Mat_JN_Lotus_Pad", hex_col("#2f8a48"), roughness=0.52),
        "lotus_pink": make_mat("Mat_JN_Lotus_Pink", hex_col("#f56e9c"), roughness=0.44),

        # Qushuiting Street Shandong Grey-Brick & Warm Cedar Palette
        "shandong_brick": make_mat("Mat_JN_Shandong_Brick", hex_col("#6c7480"), roughness=0.74),
        "shandong_plaster": make_mat("Mat_JN_Shandong_Plaster", hex_col("#eee8dc"), roughness=0.64),
        "shandong_cedar": make_mat("Mat_JN_Shandong_Cedar", hex_col("#6b3c22"), roughness=0.54),
        "shandong_tile": make_mat("Mat_JN_Shandong_Tile", hex_col("#3a404a"), roughness=0.54),

        # Signs (WebGL contract names!)
        "jn_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#143d59"), roughness=0.26, emission_strength=em_sign, image=textures["jn_main_sign"], image_emission=True),
        "jn_vert_sign": make_mat("Mat_PA_Sign", hex_col("#7d1f1c"), roughness=0.26, emission_strength=em_sign, image=textures["jn_vert_sign"], image_emission=True),
        "jn_side_sign": make_mat("Mat_Neon_Pink", hex_col("#154d4f"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["jn_side_sign"], image_emission=True),
        "jn_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#1f3b5c"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["jn_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#1878cc"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "spring_blue": make_mat("Mat_JN_Spring_Blue", hex_col("#1982d8"), roughness=0.24, metallic=0.20, coat=0.52),
        "taxi_emerald": make_mat("Mat_JN_Taxi_Emerald", hex_col("#1b9158"), roughness=0.24, coat=0.56),
        "taxi_cream": make_mat("Mat_JN_Taxi_Cream", hex_col("#f2ebd8"), roughness=0.26, coat=0.50),

        # Daming Lake Weeping Willows
        "willow_green": make_mat("Mat_JN_Willow_Green", hex_col("#489c46"), roughness=0.62),
        "willow_light": make_mat("Mat_JN_Willow_Light", hex_col("#74c259"), roughness=0.60),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Jinan Greenland Puli Center (济南绿地中心)
# ---------------------------------------------------------------------------
def _chamfered_tri_pts(r, chamfer=0.28, rot_deg=-30.0):
    """6-vertex chamfered equilateral triangle plan matching Greenland Puli Center's crystalline facets."""
    pts = []
    for k in range(3):
        a_mid = math.radians(rot_deg + k * 120.0)
        for sign in (-1.0, 1.0):
            a = a_mid + sign * math.radians(18.0 * chamfer / 0.28)
            pts.append((math.cos(a) * r, math.sin(a) * r))
    return pts


def build_greenland_puli_center(root, M):
    pg = make_empty("Landmark_Greenland_Puli_Center", location=(-2.34, 1.24, 0.0), parent=root)

    # 1. Crystalline Podium Base (radius 0.96 -> y_max = 2.20 <= 2.42)
    pts_p0 = _chamfered_tri_pts(1.02, chamfer=0.34)
    extruded_rounded_poly("GP_Podium_Plinth", pts_p0, 0.0, 0.16, M["spring_stone"], parent=pg, bevel=0.015)
    pts_p1 = _chamfered_tri_pts(0.92, chamfer=0.32)
    extruded_rounded_poly("GP_Podium_Atrium", pts_p1, 0.15, 0.46, M["podium_glass"], parent=pg, bevel=0.014)
    extruded_rounded_poly("GP_Podium_Cap", pts_p1, 0.45, 0.52, M["puli_champagne"], parent=pg, bevel=0.012)

    # 2. Iconic Stepped Tapering Triangular-Chamfered Crystalline Shafts (z = 0.48 .. 5.25!)
    # Greenland Puli has signature vertical crystalline setbacks stepping inward on alternating facets
    tiers = [
        (0.48, 2.05, 0.84, 0.74, 0.0),
        (2.02, 3.45, 0.72, 0.60, 10.0),
        (3.42, 4.55, 0.58, 0.44, 20.0),
        (4.52, 5.10, 0.42, 0.26, 30.0),
    ]
    rng = random.Random(5202)
    for ti, (z0, z1, r0, r1, rot_off) in enumerate(tiers):
        pts_b = _chamfered_tri_pts(r0, chamfer=0.30, rot_deg=-30.0 + rot_off)
        pts_t = _chamfered_tri_pts(r1, chamfer=0.30, rot_deg=-30.0 + rot_off)
        bm = bmesh.new()
        vb = [bm.verts.new((x, y, z0)) for (x, y) in pts_b]
        vt = [bm.verts.new((x, y, z1)) for (x, y) in pts_t]
        bm.verts.ensure_lookup_table()
        n = len(pts_b)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
        bm.faces.new(list(reversed(vb)))
        bm.faces.new(vt)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        create_mesh_object(f"GP_Glass_Tier_{ti}", bm, M["pa_glass"] if ti % 2 == 0 else M["bamboo_glass"], parent=pg, smooth=False)

        # Champagne-silver faceted structural corner mullions & glowing spring-cyan LED spines!
        for i in range(n):
            p_b = (pts_b[i][0] * 1.015, pts_b[i][1] * 1.015, z0)
            p_t = (pts_t[i][0] * 1.015, pts_t[i][1] * 1.015, z1)
            mull_mat = M["cbd_led_cyan"] if (i % 2 == 0) else M["puli_champagne"]
            tube_curve(f"GP_Mullion_{ti}_{i}", [p_b, p_t], 0.020 if i % 2 == 0 else 0.016, mull_mat, parent=pg, bevel_res=3)

        # Horizontal champagne-silver setback crown trim + LED accent ring
        rim_pts = [(x * 1.02, y * 1.02, z1) for (x, y) in pts_t] + [(pts_t[0][0] * 1.02, pts_t[0][1] * 1.02, z1)]
        tube_curve(f"GP_SetbackTrim_{ti}", rim_pts, 0.022, M["puli_champagne"], parent=pg, bevel_res=3)
        led_pts = [(x * 1.03, y * 1.03, z1 + 0.022) for (x, y) in pts_t] + [(pts_t[0][0] * 1.03, pts_t[0][1] * 1.03, z1 + 0.022)]
        tube_curve(f"GP_SetbackLED_{ti}", led_pts, 0.015, M["cbd_led_gold"] if ti % 2 == 1 else M["cbd_led_cyan"], parent=pg, bevel_res=2)

        # Warm glowing office window bands + sleek horizontal champagne spandrel mullions!
        n_floors = 4 if ti < 2 else 3
        for fi in range(n_floors):
            f = (fi + 0.5) / n_floors
            zf = z0 + f * (z1 - z0)
            rf = r0 + f * (r1 - r0)
            f_pts = _chamfered_tri_pts(rf * 1.008, chamfer=0.30, rot_deg=-30.0 + rot_off)
            spandrel_pts = [(x * 1.004, y * 1.004, zf - 0.09) for (x, y) in f_pts] + [(f_pts[0][0] * 1.004, f_pts[0][1] * 1.004, zf - 0.09)]
            tube_curve(f"GP_Spandrel_{ti}_{fi}", spandrel_pts, 0.009, M["puli_champagne"], parent=pg, bevel_res=2)
            for face_i in (1, 3, 5):  # the 3 broad triangular sides
                p1 = f_pts[face_i]
                p2 = f_pts[(face_i + 1) % 6]
                tang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
                seg_len = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
                for sub_i, frac in enumerate((0.32, 0.68)):
                    if rng.random() < 0.58:
                        mx = p1[0] + (p2[0] - p1[0]) * frac
                        my = p1[1] + (p2[1] - p1[1]) * frac
                        wmat = M["window_lit_warm"] if (ti + fi + face_i + sub_i) % 2 == 0 else M["window_lit_soft"]
                        box_obj(f"GP_Win_{ti}_{fi}_{face_i}_{sub_i}", (mx, my, zf), (seg_len * 0.24, 0.022, 0.072), wmat, bevel=0.004, rotation=(0, 0, tang), parent=pg)

    # 3. Luminous Faceted Crystalline Crown Cap & Spire (z = 5.10 .. 5.45)
    top_pts = _chamfered_tri_pts(0.27, chamfer=0.30, rot_deg=0.0)
    extruded_rounded_poly("GP_Crown_Lantern", top_pts, 5.06, 5.26, M["bamboo_crown"], parent=pg, bevel=0.012)
    cyl_obj("GP_Crown_Spire", (0.0, 0.0, 5.38), 0.022, 0.28, M["puli_champagne"], vertices=10, radius2=0.006, parent=pg)
    sphere_obj("GP_Crown_Beacon", (0.0, 0.0, 5.53), 0.026, M["bamboo_crown"], subdivisions=2, parent=pg)

    return pg


# ---------------------------------------------------------------------------
# Landmark #2: Daming Lake Chaoran Pavilion (大明湖超然楼!!)
# ---------------------------------------------------------------------------
def build_chaoran_pavilion(root, M):
    # Centered at (0.24, 1.48), basin half-depth 0.88 -> y_max = 1.48 + 0.88 = 2.36 <= 2.42!
    cg = make_empty("Landmark_Chaoran_Pavilion", location=(0.24, 1.48, 0.0), parent=root)

    # 1. Turquoise Baotu Spring / Daming Lake Lotus Water Plinth (clearly visible raised water surface!)
    pts_basin = rounded_rect_points(-0.98, -0.88, 0.98, 0.88, 0.14, 0.14, 0.14, 0.14, arc_steps=8)
    extruded_rounded_poly("CR_Basin_Bed", pts_basin, 0.0, 0.09, M["spring_stone"], parent=cg, bevel=0.012)
    # Visible shimmering turquoise Daming Lake water sitting cleanly ABOVE the basin bed!
    pts_water = rounded_rect_points(-0.90, -0.80, 0.90, 0.80, 0.10, 0.10, 0.10, 0.10, arc_steps=6)
    extruded_rounded_poly("CR_Lake_Water", pts_water, 0.07, 0.135, M["spring_water"], parent=cg, bevel=0.006)
    # 4 crisp white-stone basin curb walls framing the turquoise water!
    box_obj("CR_Curb_F", (0.0, -0.85, 0.115), (1.92, 0.09, 0.08), M["spring_stone"], bevel=0.010, parent=cg)
    box_obj("CR_Curb_B", (0.0,  0.85, 0.115), (1.92, 0.09, 0.08), M["spring_stone"], bevel=0.010, parent=cg)
    box_obj("CR_Curb_L", (-0.94, 0.0, 0.115), (0.09, 1.72, 0.08), M["spring_stone"], bevel=0.010, parent=cg)
    box_obj("CR_Curb_R", ( 0.94, 0.0, 0.115), (0.09, 1.72, 0.08), M["spring_stone"], bevel=0.010, parent=cg)
    # Floating emerald lotus pads & vibrant pink Daming Lake lotus blooms on top of water!
    for li, (lx, ly, lr) in enumerate((
        (-0.74, -0.64, 0.095), ( 0.72, -0.62, 0.105),
        (-0.74,  0.62, 0.090), ( 0.74,  0.62, 0.095),
        (-0.78, -0.06, 0.085), ( 0.78,  0.06, 0.088),
        ( 0.42, -0.68, 0.082), (-0.42, -0.68, 0.082),
    )):
        cyl_obj(f"CR_LotusPad_{li}", (lx, ly, 0.145), lr, 0.014, M["lotus_pad"], vertices=14, parent=cg)
        if li % 2 == 0:
            sphere_obj(f"CR_LotusBloom_{li}", (lx + 0.01, ly, 0.172), (0.044, 0.044, 0.034), M["lotus_pink"], subdivisions=2, parent=cg)

    # 2. Elevated White Stone Stepped Foundation Terrace & Front Bridge
    box_obj("CR_Terrace_Base", (0.0, 0.0, 0.25), (1.28, 1.12, 0.34), M["spring_stone"], bevel=0.018, parent=cg)
    box_obj("CR_Terrace_Cap",  (0.0, 0.0, 0.44), (1.34, 1.18, 0.06), M["spring_stone"], bevel=0.012, parent=cg)
    # Front stone entry bridge across the turquoise spring water
    box_obj("CR_Bridge", (0.0, -0.70, 0.175), (0.34, 0.34, 0.10), M["spring_stone"], bevel=0.010, parent=cg)
    # Carved white stone terrace balustrade posts
    for bx in (-0.60, -0.20, 0.20, 0.60):
        for by in (-0.53, 0.53):
            box_obj(f"CR_RailPost_{bx:.2f}_{by:.2f}", (bx, by, 0.52), (0.040, 0.040, 0.12), M["spring_stone"], bevel=0.005, parent=cg)
    box_obj("CR_RailF_L", (-0.40, -0.53, 0.54), (0.42, 0.030, 0.034), M["spring_stone"], bevel=0.005, parent=cg)
    box_obj("CR_RailF_R", ( 0.40, -0.53, 0.54), (0.42, 0.030, 0.034), M["spring_stone"], bevel=0.005, parent=cg)
    box_obj("CR_RailB",   ( 0.00,  0.53, 0.54), (1.22, 0.030, 0.034), M["spring_stone"], bevel=0.005, parent=cg)

    # 3. Four Soaring Stacked Ming-Qing Golden-Lit Pagoda Tiers (超然楼亮灯奇观!)
    tiers = [
        (0.47, 1.10, 0.92, 0.58, 1.48, 1.30),
        (1.05, 0.94, 0.78, 0.54, 1.30, 1.14),
        (1.59, 0.78, 0.64, 0.50, 1.12, 0.98),
        (2.09, 0.64, 0.52, 0.46, 0.96, 0.84),
    ]
    for ti, (z0, w_c, d_c, h_c, w_e, d_e) in enumerate(tiers):
        # Glowing golden wooden interior core (iconic warm golden Chaoran Pavilion night glow!)
        box_obj(f"CR_CoreGlow_{ti}", (0.0, 0.0, z0 + h_c * 0.5), (w_c * 0.84, d_c * 0.84, h_c), M["shop_interior"], bevel=0.012, parent=cg)
        # Perimeter vermilion lacquered colonnade columns!
        nx = 4 if ti < 2 else 3
        for ix in range(nx):
            cx = -w_c * 0.46 + ix * (w_c * 0.92 / max(nx - 1, 1))
            for sy in (-1.0, 1.0):
                cyl_obj(f"CR_ColFB_{ti}_{ix}_{sy:.0f}", (cx, sy * d_c * 0.46, z0 + h_c * 0.5), 0.026, h_c, M["chaoran_crimson"], vertices=10, parent=cg)
        for sx in (-1.0, 1.0):
            cyl_obj(f"CR_ColMid_{ti}_{sx:.0f}", (sx * w_c * 0.46, 0.0, z0 + h_c * 0.5), 0.026, h_c, M["chaoran_crimson"], vertices=10, parent=cg)

        # Crimson perimeter veranda balustrade + golden architrave beam
        box_obj(f"CR_BalcF_{ti}", (0.0, -d_c * 0.48, z0 + 0.09), (w_c, 0.032, 0.14), M["chaoran_crimson"], bevel=0.005, parent=cg)
        box_obj(f"CR_BalcB_{ti}", (0.0,  d_c * 0.48, z0 + 0.09), (w_c, 0.032, 0.14), M["chaoran_crimson"], bevel=0.005, parent=cg)
        box_obj(f"CR_Beam_{ti}",  (0.0, 0.0, z0 + h_c - 0.04), (w_c * 1.02, d_c * 1.02, 0.08), M["chaoran_crimson"], bevel=0.008, parent=cg)
        # Iconic Viral Chaoran Pavilion Golden Eave Uplight LED Band!!
        box_obj(f"CR_GoldLED_{ti}", (0.0, 0.0, z0 + h_c - 0.085), (w_c * 1.06, d_c * 1.06, 0.032), M["cbd_led_gold"], bevel=0.005, parent=cg)

        # Sweeping Dark-Copper & Gold-Trimmed Upturned Eave Roof (4-sided hipped slope)
        z_e = z0 + h_c
        bm = bmesh.new()
        wb, db = w_e * 0.5, d_e * 0.5
        wt, dt = w_c * 0.45, d_c * 0.45
        vb = [bm.verts.new((-wb, -db, z_e)), bm.verts.new((wb, -db, z_e)), bm.verts.new((wb, db, z_e)), bm.verts.new((-wb, db, z_e))]
        vt = [bm.verts.new((-wt, -dt, z_e + 0.19)), bm.verts.new((wt, -dt, z_e + 0.19)), bm.verts.new((wt, dt, z_e + 0.19)), bm.verts.new((-wt, dt, z_e + 0.19))]
        bm.verts.ensure_lookup_table()
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new([vb[k], vb[k2], vt[k2], vt[k]])
        bm.faces.new(list(reversed(vb)))
        bm.faces.new(vt)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        create_mesh_object(f"CR_EaveRoof_{ti}", bm, M["chaoran_copper"], parent=cg, smooth=False)

        # Gleaming golden upturned flying corner tips cleanly embedded into the dark-copper roof corners!
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                box_obj(
                    f"CR_CornerTip_{ti}_{sx:.0f}_{sy:.0f}",
                    (sx * (wb - 0.025), sy * (db - 0.025), z_e + 0.020),
                    (0.15, 0.15, 0.032),
                    M["chaoran_gold"],
                    bevel=0.007,
                    rotation=(math.radians(-sy * 18), math.radians(sx * 18), 0),
                    parent=cg,
                )

    # 4. Grand Top Hip-and-Gable Imperial Roof & Golden Spire Finial (z ≈ 3.72!)
    z_r = 2.75
    bm = bmesh.new()
    wb, db = 0.56, 0.48
    wt, dt = 0.24, 0.05
    vb = [bm.verts.new((-wb, -db, z_r)), bm.verts.new((wb, -db, z_r)), bm.verts.new((wb, db, z_r)), bm.verts.new((-wb, db, z_r))]
    vt = [bm.verts.new((-wt, -dt, z_r + 0.44)), bm.verts.new((wt, -dt, z_r + 0.44)), bm.verts.new((wt, dt, z_r + 0.44)), bm.verts.new((-wt, dt, z_r + 0.44))]
    bm.verts.ensure_lookup_table()
    for k in range(4):
        k2 = (k + 1) % 4
        bm.faces.new([vb[k], vb[k2], vt[k2], vt[k]])
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("CR_Top_Roof", bm, M["chaoran_copper"], parent=cg, smooth=False)

    box_obj("CR_Top_Ridge", (0.0, 0.0, z_r + 0.46), (0.56, 0.09, 0.075), M["chaoran_gold"], bevel=0.014, parent=cg)
    for sx in (-0.28, 0.28):
        box_obj(f"CR_Chiwen_{sx:.2f}", (sx, 0.0, z_r + 0.53), (0.08, 0.08, 0.12), M["chaoran_gold"], bevel=0.012, parent=cg)
    cyl_obj("CR_Finial_Spire", (0.0, 0.0, z_r + 0.68), 0.036, 0.34, M["chaoran_gold"], vertices=12, radius2=0.008, parent=cg)
    sphere_obj("CR_Finial_Pearl", (0.0, 0.0, z_r + 0.86), 0.042, M["cbd_led_gold"], subdivisions=2, parent=cg)

    return cg


# ---------------------------------------------------------------------------
# Hero Street Building: Qushuiting Street Baotu Spring Teahouse (曲水亭街趵突泉茶社)
# ---------------------------------------------------------------------------
def build_qushuiting_teahouse(root, M):
    qg = make_empty("Hero_Qushuiting_Teahouse", location=(-0.34, -0.20, 0.0), parent=root)
    W, D = 2.12, 1.10
    H_g, H_u = 0.78, 0.80

    # 1. Ground Floor: Shandong Grey-Brick Masonry + Warm Cedar Colonnade & Glowing Tea Interior
    box_obj("QS_Ground_Base", (0.0, 0.08, H_g * 0.5), (W, D - 0.18, H_g), M["shandong_brick"], bevel=0.020, parent=qg)
    box_obj("QS_Shop_Glow",   (0.0, -0.32, 0.39), (W - 0.34, 0.05, 0.54), M["shop_interior"], bevel=0.008, parent=qg)

    for px in (-0.96, -0.34, 0.34, 0.96):
        cyl_obj(f"QS_Col_{px:.2f}", (px, -D * 0.5 + 0.06, H_g * 0.5), 0.048, H_g, M["shandong_cedar"], vertices=12, parent=qg)
        cyl_obj(f"QS_ColBase_{px:.2f}", (px, -D * 0.5 + 0.06, 0.055), 0.070, 0.11, M["spring_stone"], vertices=12, parent=qg)
    box_obj("QS_Front_Beam", (0.0, -D * 0.5 + 0.06, H_g - 0.05), (W + 0.02, 0.12, 0.10), M["shandong_cedar"], bevel=0.012, parent=qg)
    box_obj("QS_Awning", (0.0, -D * 0.5 - 0.08, H_g + 0.01), (W + 0.08, 0.28, 0.048), M["shandong_tile"], bevel=0.012, rotation=(math.radians(18), 0, 0), parent=qg)

    # Carved wooden doorway
    box_obj("QS_DoorFrame", (0.0, -0.34, 0.38), (0.58, 0.048, 0.56), M["shandong_cedar"], bevel=0.008, parent=qg)
    for bar_x in (-0.15, 0.0, 0.15):
        box_obj(f"QS_DoorBar_{bar_x:.2f}", (bar_x, -0.355, 0.38), (0.020, 0.022, 0.50), M["shandong_cedar"], bevel=0.003, parent=qg)

    # Outdoor Baotu Spring-Water Tea Tables (strictly inside y >= -0.94, clear of curb y = -1.18!)
    for idx, tx in enumerate((-0.64, 0.64)):
        cyl_obj(f"QS_TableTop_{idx}", (tx, -D * 0.5 - 0.14, 0.19), 0.095, 0.024, M["shandong_cedar"], vertices=14, parent=qg)
        cyl_obj(f"QS_TableLeg_{idx}", (tx, -D * 0.5 - 0.14, 0.095), 0.020, 0.18, M["shandong_cedar"], vertices=10, parent=qg)
        sphere_obj(f"QS_Teapot_{idx}", (tx + 0.02, -D * 0.5 - 0.14, 0.222), 0.028, M["spring_water"], subdivisions=2, parent=qg)
        cyl_obj(f"QS_Teacup_{idx}", (tx - 0.04, -D * 0.5 - 0.12, 0.214), 0.016, 0.020, M["shandong_plaster"], vertices=10, parent=qg)
        for dx in (-0.12, 0.12):
            cyl_obj(f"QS_Stool_{idx}_{dx:.2f}", (tx + dx, -D * 0.5 - 0.14, 0.10), 0.038, 0.11, M["chaoran_crimson"], vertices=10, parent=qg)

    # 2. Second Floor: Grey-Brick & Cream-Plaster Upper Story with Carved Cedar Lattice Windows
    z_u = H_g + H_u * 0.5
    box_obj("QS_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["shandong_plaster"], bevel=0.020, parent=qg)
    # Grey-brick corner quoins & wainscoting band
    for sx in (-W * 0.5 + 0.05, W * 0.5 - 0.05):
        box_obj(f"QS_Quoin_{sx:.2f}", (sx, -D * 0.5 - 0.005, z_u), (0.12, 0.04, H_u), M["shandong_brick"], bevel=0.008, parent=qg)
    box_obj("QS_Mid_Band", (0.0, 0.0, H_g + 0.04), (W + 0.06, D + 0.06, 0.075), M["shandong_brick"], bevel=0.012, parent=qg)

    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        box_obj(f"QS_WinFrame_{bi}", (bx, -D * 0.5 - 0.012, z_u + 0.02), (0.44, 0.042, 0.48), M["shandong_cedar"], bevel=0.007, parent=qg)
        box_obj(f"QS_WinGlow_{bi}",  (bx, -D * 0.5 - 0.026, z_u + 0.02), (0.36, 0.022, 0.40), M["window_lit_warm"] if bi == 1 else M["window_lit_soft"], bevel=0.004, parent=qg)
        box_obj(f"QS_WinBarV_{bi}",  (bx, -D * 0.5 - 0.036, z_u + 0.02), (0.020, 0.018, 0.40), M["shandong_cedar"], bevel=0.002, parent=qg)
        box_obj(f"QS_WinBarH_{bi}",  (bx, -D * 0.5 - 0.036, z_u + 0.02), (0.36, 0.018, 0.020), M["shandong_cedar"], bevel=0.002, parent=qg)
        box_obj(f"QS_WinSill_{bi}",  (bx, -D * 0.5 - 0.042, z_u - 0.22), (0.46, 0.055, 0.038), M["shandong_brick"], bevel=0.006, parent=qg)

    # Side-Right Wall facing Road B
    box_obj("QS_SideWinFrame", (W * 0.5 + 0.01, 0.06, z_u + 0.02), (0.042, 0.46, 0.46), M["shandong_cedar"], bevel=0.007, parent=qg)
    box_obj("QS_SideWinGlow",  (W * 0.5 + 0.025, 0.06, z_u + 0.02), (0.022, 0.38, 0.38), M["window_lit_warm"], bevel=0.004, parent=qg)
    box_obj("QS_SideWinG",     (W * 0.5 - 0.02, 0.12, 0.38), (0.04, 0.42, 0.44), M["shop_interior"], bevel=0.006, parent=qg)

    # 3. Traditional Northern Shandong Sweeping Dark-Grey Tile Gable Roof + Upturned Eaves
    z_r = H_g + H_u
    box_obj("QS_Roof_Front", (0.0, -0.32, z_r + 0.18), (W + 0.24, 0.72, 0.070), M["shandong_tile"], bevel=0.016, rotation=(math.radians(24), 0, 0), parent=qg)
    box_obj("QS_Roof_Back",  (0.0,  0.32, z_r + 0.18), (W + 0.24, 0.72, 0.070), M["shandong_tile"], bevel=0.016, rotation=(math.radians(-24), 0, 0), parent=qg)
    box_obj("QS_Roof_Ridge", (0.0,  0.00, z_r + 0.34), (W + 0.26, 0.11, 0.080), M["shandong_brick"], bevel=0.014, parent=qg)
    # True triangular Shandong grey-brick gable fills cleanly tucked beneath the pitched roof!
    for gx in (-W * 0.5 + 0.03, W * 0.5 - 0.03):
        bm_g = bmesh.new()
        th = 0.035
        h_d = D * 0.48
        pts_tri = [(-h_d, z_r + 0.01), (h_d, z_r + 0.01), (0.0, z_r + 0.30)]
        vl = [bm_g.verts.new((gx - th, y, z)) for (y, z) in pts_tri]
        vr = [bm_g.verts.new((gx + th, y, z)) for (y, z) in pts_tri]
        bm_g.verts.ensure_lookup_table()
        bm_g.faces.new(list(reversed(vl)))
        bm_g.faces.new(vr)
        for k in range(3):
            k2 = (k + 1) % 3
            bm_g.faces.new([vl[k], vl[k2], vr[k2], vr[k]])
        bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
        create_mesh_object(f"QS_GableFill_{gx:.2f}", bm_g, M["shandong_brick"], parent=qg, smooth=False)
    for sx in (-1.0, 1.0):
        box_obj(f"QS_RidgeTip_{sx:.0f}", (sx * (W * 0.5 + 0.14), 0.0, z_r + 0.40), (0.09, 0.09, 0.11), M["chaoran_gold"], bevel=0.012, parent=qg)
        for sy in (-1.0, 1.0):
            box_obj(
                f"QS_EaveTip_{sx:.0f}_{sy:.0f}",
                (sx * (W * 0.5 + 0.06), sy * (D * 0.5 + 0.05), z_r + 0.04),
                (0.12, 0.12, 0.038),
                M["shandong_tile"],
                bevel=0.008,
                rotation=(math.radians(-sy * 16), math.radians(sx * 18), 0),
                parent=qg,
            )

    # 4. Crisp CoreText Chinese Signs (sign_box!)
    sign_box("Sign_JN_Main", (0.0, -D * 0.5 - 0.10, H_g + 0.10), (1.30, 0.07, 0.34), M["jn_main_sign"], M["chaoran_gold"], face_axis="y", parent=qg)
    sign_box("Sign_JN_Vert", (-W * 0.5 - 0.20, -D * 0.5 + 0.02, H_g + 0.42), (0.28, 0.08, 0.70), M["jn_vert_sign"], M["chaoran_gold"], face_axis="y", parent=qg)
    for bz in (H_g + 0.22, H_g + 0.62):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W * 0.5 - 0.04, -D * 0.5 + 0.02, bz), (0.14, 0.036, 0.036), M["shandong_cedar"], bevel=0.005, parent=qg)
    sign_box("Sign_JN_Side", (W * 0.5 + 0.05, 0.10, H_g + 0.04), (0.07, 0.70, 0.25), M["jn_side_sign"], M["spring_blue"], face_axis="x", parent=qg)

    # 5. Rich 360° Back Elevation (Windows, Back Door, AC Units & 大明湖 Plaque)
    for bx in (-0.62, 0.0, 0.62):
        box_obj(f"QS_BackWin_{bx:.2f}", (bx, D * 0.5 + 0.012, z_u + 0.04), (0.30, 0.034, 0.34), M["window_lit_soft"], bevel=0.006, parent=qg)
        box_obj(f"QS_BackSill_{bx:.2f}", (bx, D * 0.5 + 0.03, z_u - 0.14), (0.36, 0.055, 0.034), M["shandong_brick"], bevel=0.006, parent=qg)
    box_obj("QS_Back_Door", (0.0, D * 0.5 + 0.02, 0.34), (0.38, 0.042, 0.58), M["shandong_cedar"], bevel=0.008, parent=qg)
    sign_box("Sign_JN_Back", (0.0, D * 0.5 + 0.06, 0.76), (0.70, 0.065, 0.25), M["jn_back_sign"], M["spring_blue"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.68, 0.68)):
        box_obj(f"QS_Back_AC_{idx}", (ax, D * 0.5 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"QS_Back_ACFan_{idx}", (ax, D * 0.5 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. 4 Swaying Spring-City Silk Lanterns (Anim_Lantern_0..3) strictly inside y >= -0.92
    for i, lx in enumerate((-0.80, -0.27, 0.27, 0.80)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D * 0.5 - 0.15, H_g - 0.04), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.064, 0.064, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.034, 0.020, M["chaoran_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.030, 0.020, M["chaoran_gold"], vertices=10, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Jinan Street DNA: Spring-Pavilion Shelter (LEFT), 'JN' Totem & Daming Lake Willows
# ---------------------------------------------------------------------------
def build_jinan_street_features(root, M):
    fg = make_empty("Jinan_Street_Features", parent=root)

    # 1. Spring-Pavilion Bus Shelter on LEFT sidewalk (-2.48, -3.32) — clear of Greenbelt & Ped0!
    shg = make_empty("Spring_Bus_Shelter", location=(-2.48, -3.32, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.16, 0.54, 0.04), M["spring_stone"], bevel=0.01, parent=shg)
    for px in (-0.50, 0.50):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["chaoran_crimson"], vertices=12, parent=shg)
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.90), (1.28, 0.36, 0.052), M["chaoran_copper"], bevel=0.014, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.14, 0.90), (1.28, 0.36, 0.052), M["chaoran_copper"], bevel=0.014, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.02, 0.97), (1.32, 0.075, 0.058), M["chaoran_gold"], bevel=0.012, parent=shg)
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (0.96, 0.065, 0.58), M["shandong_cedar"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.86, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.86, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.82, 0.18, 0.036), M["shandong_cedar"], bevel=0.008, parent=shg)
    for lx in (-0.30, 0.30):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["spring_blue"], bevel=0.005, parent=shg)

    # 2. Jinan Metro Spring-Blue 'JN' Totem
    mg = make_empty("Jinan_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["spring_blue"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["shandong_plaster"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["shandong_plaster"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["spring_blue"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Daming Lake Weeping Willows ("四面荷花三面柳") + Pink Lotus Planter Accents!
    w_mats = [M["willow_green"], M["willow_light"]]
    build_tree_generic("Tree_JN_Willow_Left",  (-3.26, -0.20, 0.0), 0.98, M["tree_bark"], w_mats, M, fg, seed=61, style="willow")
    build_tree_generic("Tree_JN_Willow_Right", ( 3.46,  1.28, 0.0), 0.94, M["tree_bark"], w_mats, M, fg, seed=62, style="willow")
    build_tree_generic("Tree_JN_Willow_Front", ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], w_mats, M, fg, seed=63, style="willow")

    # Add pink lotus blossom clusters around willow planter rims for signature Jinan lotus charm!
    for ti, (tx, ty) in enumerate(((-3.26, -0.20), (3.46, 1.28), (3.44, -3.32))):
        for dx, dy in ((-0.16, -0.16), (0.16, -0.14), (0.14, 0.16)):
            sphere_obj(f"JN_PitLotus_{ti}_{dx:.2f}", (tx + dx, ty + dy, 0.11), (0.048, 0.048, 0.036), M["lotus_pink"], subdivisions=2, parent=fg)
    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_jinan_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_jinan_textures()
    M = create_jinan_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=5201, bush_accent_mat=M["lotus_pink"])
    build_greenland_puli_center(root, M)
    build_chaoran_pavilion(root, M)
    build_qushuiting_teahouse(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["spring_blue"],
        portal_accent_mat=M["spring_blue"],
        flower_mats=[M["lotus_pink"], M["shandong_plaster"], M["chaoran_gold"]],
        seed=5202,
    )
    build_jinan_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["spring_blue"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Jinan Classic Emerald-Green & Cream Taxi + Spring-Blue Shuttle
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_emerald"], M["taxi_cream"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["spring_blue"],  M["car_white"],  M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.22, 2.05, 6.24), loc2=(1.62, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="jinan",
        opts=opts,
        sky_top="#7eb8eb",
        sky_mid="#d8eaf8",
        sky_bot="#f4eee2",
        ortho_scale=13.5,
        target_z=1.76,
    )


if __name__ == "__main__":
    build_jinan_diorama()
