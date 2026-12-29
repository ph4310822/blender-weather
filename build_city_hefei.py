"""Hefei (合肥) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Hefei Swan Lake Broadcast & Twin Crystal Towers (合肥天鹅湖地标双子塔) — sleek silver-sapphire
                sculpted futuristic curved skyscraper pair (z = 0..5.25) with dynamic twisting diagonal glass
                ribbons, mid-air sky-portal arch & science-city cyan-magenta LED light strips
  - Back-Right: Lord Bao Park Qingfeng Pavilion (包公园清风阁) — stately 4-tier Song-style octagonal dark-slate
                upturned-eave heritage tower over vermilion columns & white stone courtyard plinth with emerald
                lotus moat
  - Front-Ctr:  Huizhou Ink-Wash Horse-Head Wall Tea & Dim-Sum House (徽韵马头墙庐州茶馆) — authentic Anhui
                Huizhou white-plaster walls, dramatic multi-step black-capped Horse-Head Firewalls (徽派马头墙),
                carved wood lattice windows, sidewalk tea tables, 4 swaying lanterns, crisp CoreText signs
                (科创合肥 / 徽韵茶 / 天鹅湖 / 包公园) & 360° back courtyard wall
  - Elevated:   Hefei Metro Line 1 (white + crimson-red stripe) + golden osmanthus & white lotus viaduct planters
  - Street:     Hefei Classic Teal-Green & White Taxi + Science-Blue shuttle, Hefei Metro red 'HF' totem,
                Huizhou horse-head eave bus shelter on RIGHT sidewalk (3.44, 1.08), Blooming Golden Osmanthus
                Trees (合肥市花桂花 — lush emerald canopy + fragrant golden-amber blossoms), warm Jianghuai earth base

Outputs:
  models/hefei.blend, models/hefei.glb, models/hefei_preview.png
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


def generate_hefei_textures():
    textures = generate_common_textures(seed=5301, sidewalk_tint=(0.82, 0.81, 0.79))

    textures["hf_main_sign"] = make_cjk_sign_image(
        "Tex_HF_Main_Sign",
        "科创合肥",
        bg_hex="#182a47",
        fg_hex="#ffe888",
        border_hex="#5ecbf0",
        width=576,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["hf_vert_sign"] = make_cjk_sign_image(
        "Tex_HF_Vert_Sign",
        "徽韵茶",
        bg_hex="#2b2d33",
        fg_hex="#f8f2e2",
        border_hex="#d9a848",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    textures["hf_side_sign"] = make_cjk_sign_image(
        "Tex_HF_Side_Sign",
        "天鹅湖",
        bg_hex="#143c54",
        fg_hex="#f2fbff",
        border_hex="#e673b8",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["hf_back_sign"] = make_cjk_sign_image(
        "Tex_HF_Back_Sign",
        "包公园",
        bg_hex="#1d3d36",
        fg_hex="#ffe896",
        border_hex="#76ccb2",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_HF_Metro_Logo",
        "HF",
        bg_hex="#d4222e",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_hefei_materials(textures, night_mode=False):
    M = create_base_materials(
        textures,
        soil_mid_hex="#bc8550",
        soil_dark_hex="#5e4a3d",
        night_mode=night_mode,
    )
    em_sign = 2.6 if night_mode else 0.18

    M.update({
        # Swan Lake Futuristic Silver-Sapphire Palette
        "swan_silver": make_mat("Mat_HF_Swan_Silver", hex_col("#dfe6f0"), roughness=0.25, metallic=0.64, specular=0.70),

        # Lord Bao Park Qingfeng Pavilion & Huizhou Ink-Wash Palette (粉墙黛瓦 + 朱红柱 + 翠绿荷池)
        "huizhou_white": make_mat("Mat_HF_Huizhou_White", hex_col("#f5f3ed"), roughness=0.62),
        "huizhou_slate": make_mat("Mat_HF_Huizhou_Slate", hex_col("#2d323b"), roughness=0.52),
        "huizhou_wood": make_mat("Mat_HF_Huizhou_Wood", hex_col("#523120"), roughness=0.54),
        "bao_crimson": make_mat("Mat_HF_Bao_Crimson", hex_col("#a32422"), roughness=0.44),
        "bao_stone": make_mat("Mat_HF_Bao_Stone", hex_col("#dedad2"), roughness=0.72),
        "bao_gold": make_mat("Mat_HF_Bao_Gold", hex_col("#e6b640"), roughness=0.28, metallic=0.72),
        "moat_emerald": make_mat("Mat_HF_Moat_Emerald", hex_col("#1b8775"), roughness=0.10, specular=0.86, coat=0.76),
        "lotus_pad": make_mat("Mat_HF_Lotus_Pad", hex_col("#2e8546"), roughness=0.52),
        "lotus_white": make_mat("Mat_HF_Lotus_White", hex_col("#fbf8f0"), roughness=0.42),

        # Signs (WebGL contract names!)
        "hf_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#182a47"), roughness=0.26, emission_strength=em_sign, image=textures["hf_main_sign"], image_emission=True),
        "hf_vert_sign": make_mat("Mat_PA_Sign", hex_col("#2b2d33"), roughness=0.26, emission_strength=em_sign, image=textures["hf_vert_sign"], image_emission=True),
        "hf_side_sign": make_mat("Mat_Neon_Pink", hex_col("#143c54"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["hf_side_sign"], image_emission=True),
        "hf_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#1d3d36"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["hf_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#d4222e"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "metro_red": make_mat("Mat_HF_Metro_Red", hex_col("#d4222e"), roughness=0.24, metallic=0.20, coat=0.52),
        "taxi_teal": make_mat("Mat_HF_Taxi_Teal", hex_col("#189c86"), roughness=0.22, coat=0.58),
        "shuttle_blue": make_mat("Mat_HF_Shuttle_Blue", hex_col("#2474cc"), roughness=0.26, coat=0.50),

        # Blooming Golden Osmanthus Trees (合肥市花桂花!)
        "osmanthus_dark": make_mat("Mat_HF_Osmanthus_Dark", hex_col("#246e34"), roughness=0.64),
        "osmanthus_mid": make_mat("Mat_HF_Osmanthus_Mid", hex_col("#3a8f44"), roughness=0.62),
        "osmanthus_gold": make_mat("Mat_HF_Osmanthus_Gold", hex_col("#f5b024"), roughness=0.44),
        "osmanthus_amber": make_mat("Mat_HF_Osmanthus_Amber", hex_col("#ffcf4a"), roughness=0.44),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Hefei Swan Lake Broadcast & Twin Crystal Towers (合肥天鹅湖地标双子塔)
# ---------------------------------------------------------------------------
def _crystal_twist_ring(cx, cy, rx, ry, twist_deg, f, n_pts=20):
    """Twisting elliptical-diamond crystal tower cross section."""
    pts = []
    th_off = math.radians(twist_deg * f)
    taper = 1.0 - 0.30 * (f ** 1.2)
    for i in range(n_pts):
        ang = (i / n_pts) * 2.0 * math.pi
        # Superellipse-like crisp crystal lobe
        ca, sa = math.cos(ang), math.sin(ang)
        lx = math.copysign(abs(ca) ** 0.82, ca) * rx * taper
        ly = math.copysign(abs(sa) ** 0.82, sa) * ry * taper
        # Rotate by twist
        ct, st = math.cos(th_off), math.sin(th_off)
        rx_p = lx * ct - ly * st
        ry_p = lx * st + ly * ct
        pts.append((cx + rx_p, cy + ry_p))
    return pts


def build_swan_lake_twin_towers(root, M):
    sg = make_empty("Landmark_Swan_Lake_Towers", location=(-2.34, 1.24, 0.0), parent=root)

    # 1. Futuristic Sculpted Podium Base (y_max = 1.24 + 0.90 = 2.14 <= 2.42)
    pts_pod = rounded_rect_points(-1.08, -0.82, 1.08, 0.86, 0.24, 0.24, 0.24, 0.24, arc_steps=8)
    extruded_rounded_poly("SL_Podium_Base", pts_pod, 0.0, 0.16, M["bao_stone"], parent=sg, bevel=0.016)
    pts_atr = rounded_rect_points(-0.98, -0.72, 0.98, 0.76, 0.20, 0.20, 0.20, 0.20, arc_steps=8)
    extruded_rounded_poly("SL_Podium_Atrium", pts_atr, 0.15, 0.44, M["podium_glass"], parent=sg, bevel=0.014)
    extruded_rounded_poly("SL_Podium_Cap", pts_atr, 0.43, 0.50, M["swan_silver"], parent=sg, bevel=0.012)
    box_obj("SL_Podium_LED", (0.0, -0.73, 0.46), (1.60, 0.03, 0.032), M["cbd_led_magenta"], bevel=0.005, parent=sg)

    # 2. Twin Sculpted Twisting Crystal Skyscrapers (Left 5.22, Right 4.65 — dynamic Hefei tech skyline!)
    rng = random.Random(5302)
    z0 = 0.46
    n_rings = 20
    n_pts = 20
    tower_specs = [
        ("TowerL", -0.58,  0.04, 0.34, 0.44,  52.0, 5.22, M["pa_glass"], M["cbd_led_cyan"], M["cbd_led_magenta"]),
        ("TowerR",  0.56, -0.04, 0.32, 0.42, -46.0, 4.68, M["bamboo_glass"], M["cbd_led_magenta"], M["cbd_led_cyan"]),
    ]

    for tag, cx, cy, rx, ry, twist_deg, z_top, gmat, led_a, led_b in tower_specs:
        bm = bmesh.new()
        rings_v = []
        for ri in range(n_rings + 1):
            f = ri / n_rings
            z = z0 + f * (z_top - z0)
            pts2 = _crystal_twist_ring(cx, cy, rx, ry, twist_deg, f, n_pts=n_pts)
            row = []
            for (px, py) in pts2:
                # Sweeping diagonal crystal crown cut on top
                z_cut = 0.0
                if f > 0.85:
                    kt = (f - 0.85) / 0.15
                    z_cut = kt * 0.24 * ((px - cx) / max(rx, 0.1))
                row.append(bm.verts.new((px, py, z + z_cut)))
            rings_v.append(row)
        bm.verts.ensure_lookup_table()
        for ri in range(n_rings):
            for i in range(n_pts):
                j = (i + 1) % n_pts
                bm.faces.new([rings_v[ri][i], rings_v[ri][j], rings_v[ri + 1][j], rings_v[ri + 1][i]])
        bm.faces.new(list(reversed(rings_v[0])))
        bm.faces.new(rings_v[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        create_mesh_object(f"SL_{tag}_Glass", bm, gmat, parent=sg, smooth=True)

        # Twisting Diagonal Silver-Steel Crystal Ribbons + Science-City Cyan/Magenta LED Strips!
        for k in range(4):
            idx_p = (k * (n_pts // 4)) % n_pts
            rib_pts = []
            for ri in range(n_rings + 1):
                f = ri / n_rings
                z = z0 + f * (z_top - z0)
                pts2 = _crystal_twist_ring(cx, cy, rx * 1.035, ry * 1.035, twist_deg, f, n_pts=n_pts)
                px, py = pts2[idx_p]
                z_cut = 0.0
                if f > 0.85:
                    kt = (f - 0.85) / 0.15
                    z_cut = kt * 0.24 * ((px - cx) / max(rx, 0.1))
                rib_pts.append((px, py, z + z_cut))
            rmat = led_a if k == 0 else (led_b if k == 2 else M["swan_silver"])
            tube_curve(f"SL_{tag}_Ribbon_{k}", rib_pts, 0.022 if k in (0, 2) else 0.017, rmat, parent=sg, bevel_res=3)

        # Horizontal floor rings + warm illuminated tech-office windows
        for zi in range(1, 10):
            f = zi / 10.0
            z = z0 + f * (z_top - 0.34 - z0)
            pts2 = _crystal_twist_ring(cx, cy, rx * 1.018, ry * 1.018, twist_deg, f, n_pts=n_pts)
            pts3 = [(px, py, z) for (px, py) in pts2] + [(pts2[0][0], pts2[0][1], z)]
            tube_curve(f"SL_{tag}_Ring_{zi}", pts3, 0.013, M["swan_silver"], parent=sg, bevel_res=2)

            for wi in (2, 7, 12, 17):
                if rng.random() < 0.64:
                    wx, wy = pts2[wi]
                    nx_p, ny_p = pts2[(wi + 1) % n_pts]
                    px_p, py_p = pts2[(wi - 1) % n_pts]
                    tang = math.atan2(ny_p - py_p, nx_p - px_p)
                    wmat = M["window_lit_warm"] if (zi + wi) % 2 == 0 else M["window_lit_soft"]
                    box_obj(f"SL_{tag}_Win_{zi}_{wi}", (wx, wy, z - 0.16), (0.14, 0.024, 0.075), wmat, bevel=0.004, rotation=(0, 0, tang), parent=sg)

        # Glowing Crystal Crown Rim + Broadcast Spire Mast
        top2 = _crystal_twist_ring(cx, cy, rx * 1.03, ry * 1.03, twist_deg, 1.0, n_pts=n_pts)
        top3 = [(px, py, z_top + 0.24 * ((px - cx) / max(rx, 0.1)) + 0.02) for (px, py) in top2]
        top3.append(top3[0])
        tube_curve(f"SL_{tag}_Crown", top3, 0.026, M["bamboo_crown"], parent=sg, bevel_res=3)
        cyl_obj(f"SL_{tag}_Spire", (cx, cy, z_top + 0.32), 0.024, 0.56, M["swan_silver"], vertices=12, radius2=0.007, parent=sg)
        sphere_obj(f"SL_{tag}_Beacon", (cx, cy, z_top + 0.61), 0.026, M["bamboo_crown"], subdivisions=2, parent=sg)

    # 3. Sculpted Sweeping Swan-Wing Sky-Arch Connecting Both Towers (clearly visible!)
    arch_pts = []
    for k in range(13):
        u = -1.0 + 2.0 * (k / 12.0)
        ax = u * 0.56
        az = 2.66 + 0.30 * (1.0 - u * u)
        arch_pts.append((ax, 0.0, az))
    tube_curve("SL_SkyArch_Top", arch_pts, 0.058, M["swan_silver"], parent=sg, bevel_res=4)
    arch_led = [(p[0], p[1] - 0.058, p[2]) for p in arch_pts]
    tube_curve("SL_SkyArch_LED", arch_led, 0.025, M["cbd_led_cyan"], parent=sg, bevel_res=3)
    box_obj("SL_SkyBridge_Deck", (0.0, 0.0, 2.58), (0.94, 0.32, 0.16), M["podium_glass"], bevel=0.014, parent=sg)

    return sg


# ---------------------------------------------------------------------------
# Landmark #2: Lord Bao Park Qingfeng Pavilion (包公园清风阁 — 4-Tier Song Octagonal Tower)
# ---------------------------------------------------------------------------
def build_qingfeng_pavilion(root, M):
    # Centered at (0.18, 1.42), moat radius 0.96 -> y_max = 1.42 + 0.96 = 2.38 <= 2.42!
    qg = make_empty("Landmark_Qingfeng_Pavilion", location=(0.18, 1.42, 0.0), parent=root)

    # 1. White Stone Courtyard Plinth Surrounded by Visible Emerald Lotus Moat!
    pts_outer = rounded_rect_points(-1.00, -0.92, 1.00, 0.92, 0.14, 0.14, 0.14, 0.14, arc_steps=8)
    extruded_rounded_poly("QF_Moat_Bed", pts_outer, 0.0, 0.09, M["bao_stone"], parent=qg, bevel=0.012)
    pts_water = rounded_rect_points(-0.92, -0.84, 0.92, 0.84, 0.10, 0.10, 0.10, 0.10, arc_steps=6)
    extruded_rounded_poly("QF_Moat_Water", pts_water, 0.07, 0.135, M["moat_emerald"], parent=qg, bevel=0.006)
    box_obj("QF_Curb_F", (0.0, -0.88, 0.115), (1.96, 0.09, 0.08), M["bao_stone"], bevel=0.010, parent=qg)
    box_obj("QF_Curb_B", (0.0,  0.88, 0.115), (1.96, 0.09, 0.08), M["bao_stone"], bevel=0.010, parent=qg)
    box_obj("QF_Curb_L", (-0.96, 0.0, 0.115), (0.09, 1.78, 0.08), M["bao_stone"], bevel=0.010, parent=qg)
    box_obj("QF_Curb_R", ( 0.96, 0.0, 0.115), (0.09, 1.78, 0.08), M["bao_stone"], bevel=0.010, parent=qg)
    for li, (lx, ly, lr) in enumerate((
        (-0.74, -0.66, 0.095), ( 0.74, -0.64, 0.098),
        (-0.74,  0.64, 0.090), ( 0.74,  0.64, 0.092),
        ( 0.44, -0.70, 0.082), (-0.44, -0.70, 0.082),
    )):
        cyl_obj(f"QF_LotusPad_{li}", (lx, ly, 0.145), lr, 0.014, M["lotus_pad"], vertices=14, parent=qg)
        sphere_obj(f"QF_LotusBloom_{li}", (lx, ly, 0.172), (0.042, 0.042, 0.032), M["lotus_white"], subdivisions=2, parent=qg)

    # Octagonal white stone plinth terrace + entry stone bridge
    cyl_obj("QF_Plinth_Base", (0.0, 0.0, 0.24), 0.76, 0.34, M["bao_stone"], vertices=8, rotation=(0, 0, math.radians(22.5)), smooth=False, bevel=0.015, parent=qg)
    cyl_obj("QF_Plinth_Cap",  (0.0, 0.0, 0.43), 0.80, 0.06, M["huizhou_white"], vertices=8, rotation=(0, 0, math.radians(22.5)), smooth=False, bevel=0.010, parent=qg)
    box_obj("QF_Bridge", (0.0, -0.76, 0.18), (0.34, 0.36, 0.12), M["bao_stone"], bevel=0.010, parent=qg)
    # White stone balustrade posts around terrace
    for k in range(8):
        ang = math.radians(22.5 + k * 45.0)
        px, py = math.cos(ang) * 0.74, math.sin(ang) * 0.74
        cyl_obj(f"QF_RailPost_{k}", (px, py, 0.51), 0.022, 0.12, M["huizhou_white"], vertices=8, parent=qg)

    # 2. Four Stately Song-Style Octagonal Dark-Slate Upturned-Eave Tiers over Crimson Columns!
    tiers = [
        (0.46, 0.58, 0.62, 0.88),
        (1.08, 0.50, 0.56, 0.78),
        (1.64, 0.42, 0.50, 0.68),
        (2.14, 0.34, 0.46, 0.58),
    ]
    for ti, (z0, r_c, h_c, r_e) in enumerate(tiers):
        # Warm lit interior Song lattice core
        cyl_obj(
            f"QF_CoreGlow_{ti}",
            (0.0, 0.0, z0 + h_c * 0.5),
            r_c * 0.82,
            h_c,
            M["shop_interior"] if ti % 2 == 0 else M["window_lit_warm"],
            vertices=8,
            rotation=(0, 0, math.radians(22.5)),
            smooth=False,
            bevel=0.008,
            parent=qg,
        )
        # 8 Vermilion Lacquered Columns around the octagonal veranda
        for k in range(8):
            ang = math.radians(22.5 + k * 45.0)
            px, py = math.cos(ang) * (r_c * 0.96), math.sin(ang) * (r_c * 0.96)
            cyl_obj(f"QF_Col_{ti}_{k}", (px, py, z0 + h_c * 0.5), 0.024, h_c, M["bao_crimson"], vertices=10, parent=qg)

        # White stone veranda balcony ring & dark-wood Dou-Gong collar + golden uplight ring
        cyl_obj(f"QF_Balc_{ti}", (0.0, 0.0, z0 + 0.08), r_c * 1.02, 0.11, M["huizhou_white"], vertices=8, rotation=(0, 0, math.radians(22.5)), smooth=False, parent=qg)
        cyl_obj(f"QF_Beam_{ti}", (0.0, 0.0, z0 + h_c - 0.04), r_c * 1.04, 0.075, M["bao_crimson"], vertices=8, rotation=(0, 0, math.radians(22.5)), smooth=False, parent=qg)
        cyl_obj(f"QF_LED_{ti}",  (0.0, 0.0, z0 + h_c - 0.082), r_c * 1.02, 0.024, M["cbd_led_gold"], vertices=8, rotation=(0, 0, math.radians(22.5)), smooth=False, parent=qg)

        # Sweeping Song-style dark-slate octagonal upturned eaves!
        z_e = z0 + h_c
        cyl_obj(
            f"QF_Eave_{ti}",
            (0.0, 0.0, z_e + 0.08),
            r_e,
            0.18,
            M["huizhou_slate"],
            vertices=8,
            radius2=r_c * 0.86,
            rotation=(0, 0, math.radians(22.5)),
            smooth=False,
            bevel=0.012,
            parent=qg,
        )
        for k in range(8):
            ang = math.radians(22.5 + k * 45.0)
            tx, ty = math.cos(ang) * (r_e * 0.99), math.sin(ang) * (r_e * 0.99)
            box_obj(
                f"QF_Tip_{ti}_{k}",
                (tx, ty, z_e + 0.03),
                (0.12 - ti * 0.010, 0.044, 0.034),
                M["huizhou_slate"],
                bevel=0.006,
                rotation=(0.0, math.radians(-24.0), ang),
                parent=qg,
            )

    # 3. Steep Song Octagonal Spire Roof & Gleaming Bronze-Gold Finial (z ≈ 3.74!)
    z_top = 2.74
    cyl_obj("QF_Roof_Spire", (0.0, 0.0, z_top + 0.26), 0.50, 0.44, M["huizhou_slate"], vertices=8, radius2=0.075, rotation=(0, 0, math.radians(22.5)), smooth=False, bevel=0.010, parent=qg)
    cyl_obj("QF_Finial_Base", (0.0, 0.0, z_top + 0.54), 0.095, 0.12, M["bao_gold"], vertices=14, radius2=0.06, parent=qg)
    sphere_obj("QF_Finial_Orb", (0.0, 0.0, z_top + 0.66), 0.072, M["bao_gold"], subdivisions=2, parent=qg)
    cyl_obj("QF_Finial_Pin", (0.0, 0.0, z_top + 0.82), 0.022, 0.24, M["bao_gold"], vertices=10, radius2=0.006, parent=qg)
    sphere_obj("QF_Finial_Tip", (0.0, 0.0, z_top + 0.95), 0.028, M["cbd_led_gold"], subdivisions=2, parent=qg)

    return qg


# ---------------------------------------------------------------------------
# Hero Street Building: Huizhou Ink-Wash Horse-Head Wall Tea House (徽韵马头墙庐州茶馆)
# ---------------------------------------------------------------------------
def _build_huizhou_horsehead_wall(name, x_pos, D, z_base, h_wall, M, parent):
    """Authentic Anhui Huizhou Multi-Step Black-Capped Horse-Head Firewall (徽派五叠马头墙)!"""
    # 5 crisp architectural steps rising from outer eaves toward the central ridge!
    steps = [
        (0.00, 0.28, h_wall + 0.44),
        (-0.26, 0.24, h_wall + 0.30),
        ( 0.26, 0.24, h_wall + 0.30),
        (-0.48, 0.24, h_wall + 0.16),
        ( 0.48, 0.24, h_wall + 0.16),
    ]
    # Solid lower white gable wall
    box_obj(f"{name}_BaseWall", (x_pos, 0.0, z_base + h_wall * 0.5), (0.11, D + 0.16, h_wall), M["huizhou_white"], bevel=0.012, parent=parent)
    # Stepped horse-head parapets + crisp black-slate tile overhang caps!
    for si, (sy, s_len, z_top) in enumerate(steps):
        sh = z_top - z_base - h_wall + 0.10
        box_obj(f"{name}_StepWall_{si}", (x_pos, sy, z_base + h_wall + sh * 0.5 - 0.05), (0.11, s_len, sh), M["huizhou_white"], bevel=0.010, parent=parent)
        # Signature overhanging black-slate Huizhou horse-head tile cap ("坐吻/鹊尾")!
        box_obj(f"{name}_StepCap_{si}", (x_pos, sy, z_top + 0.025), (0.19, s_len + 0.06, 0.048), M["huizhou_slate"], bevel=0.008, parent=parent)
        # Crisp dark-slate horizontal eave drip trim directly beneath cap
        box_obj(f"{name}_StepLip_{si}", (x_pos, sy, z_top - 0.015), (0.15, s_len + 0.03, 0.024), M["huizhou_slate"], bevel=0.004, parent=parent)


def build_huizhou_teahouse(root, M):
    qg = make_empty("Hero_Huizhou_Teahouse", location=(-0.34, -0.20, 0.0), parent=root)
    W, D = 2.12, 1.10
    H_g, H_u = 0.78, 0.80

    # 1. Ground Floor: Crisp Huizhou White-Plaster Walls + Dark Carved Cedar Colonnade & Warm Interior
    box_obj("HZ_Ground_Core", (0.0, 0.10, H_g * 0.5), (W - 0.10, D - 0.24, H_g), M["huizhou_white"], bevel=0.018, parent=qg)
    box_obj("HZ_Shop_Glow",   (0.0, -0.29, 0.39), (W - 0.34, 0.05, 0.54), M["shop_interior"], bevel=0.008, parent=qg)

    for px in (-0.94, -0.34, 0.34, 0.94):
        cyl_obj(f"HZ_Col_{px:.2f}", (px, -D * 0.5 + 0.06, H_g * 0.5), 0.046, H_g, M["huizhou_wood"], vertices=12, parent=qg)
        cyl_obj(f"HZ_ColBase_{px:.2f}", (px, -D * 0.5 + 0.06, 0.055), 0.068, 0.11, M["bao_stone"], vertices=12, parent=qg)
    box_obj("HZ_Front_Beam", (0.0, -D * 0.5 + 0.06, H_g - 0.05), (W - 0.02, 0.12, 0.10), M["huizhou_wood"], bevel=0.012, parent=qg)
    box_obj("HZ_Awning", (0.0, -D * 0.5 - 0.08, H_g + 0.01), (W - 0.04, 0.28, 0.045), M["huizhou_slate"], bevel=0.012, rotation=(math.radians(18), 0, 0), parent=qg)

    # Carved Huizhou wood lattice gate
    box_obj("HZ_DoorFrame", (0.0, -0.31, 0.38), (0.58, 0.048, 0.56), M["huizhou_wood"], bevel=0.008, parent=qg)
    for bar_x in (-0.15, 0.0, 0.15):
        box_obj(f"HZ_DoorBar_{bar_x:.2f}", (bar_x, -0.325, 0.38), (0.020, 0.022, 0.50), M["huizhou_wood"], bevel=0.003, parent=qg)

    # Sidewalk Luzhou Tea & Dim-Sum Tables strictly inside y >= -0.94!
    for idx, tx in enumerate((-0.64, 0.64)):
        cyl_obj(f"HZ_TableTop_{idx}", (tx, -D * 0.5 - 0.14, 0.19), 0.095, 0.024, M["huizhou_wood"], vertices=14, parent=qg)
        cyl_obj(f"HZ_TableLeg_{idx}", (tx, -D * 0.5 - 0.14, 0.095), 0.020, 0.18, M["huizhou_wood"], vertices=10, parent=qg)
        sphere_obj(f"HZ_Teapot_{idx}", (tx + 0.02, -D * 0.5 - 0.14, 0.222), 0.026, M["huizhou_slate"], subdivisions=2, parent=qg)
        cyl_obj(f"HZ_DimSum_{idx}", (tx - 0.03, -D * 0.5 - 0.12, 0.220), 0.032, 0.032, M["osmanthus_amber"], vertices=12, parent=qg)
        for dx in (-0.12, 0.12):
            cyl_obj(f"HZ_Stool_{idx}_{dx:.2f}", (tx + dx, -D * 0.5 - 0.14, 0.10), 0.038, 0.11, M["huizhou_wood"], vertices=10, parent=qg)

    # 2. Second Floor: White Ink-Wash Huizhou Facade + Carved Dark-Timber Lattice Windows
    z_u = H_g + H_u * 0.5
    box_obj("HZ_Upper_Body", (0.0, 0.0, z_u), (W - 0.08, D, H_u), M["huizhou_white"], bevel=0.018, parent=qg)
    box_obj("HZ_Mid_Belt", (0.0, 0.0, H_g + 0.03), (W - 0.02, D + 0.05, 0.06), M["huizhou_slate"], bevel=0.010, parent=qg)

    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        box_obj(f"HZ_WinFrame_{bi}", (bx, -D * 0.5 - 0.012, z_u + 0.02), (0.44, 0.042, 0.48), M["huizhou_wood"], bevel=0.007, parent=qg)
        box_obj(f"HZ_WinGlow_{bi}",  (bx, -D * 0.5 - 0.026, z_u + 0.02), (0.36, 0.022, 0.40), M["window_lit_warm"] if bi == 1 else M["window_lit_soft"], bevel=0.004, parent=qg)
        box_obj(f"HZ_WinBarV_{bi}",  (bx, -D * 0.5 - 0.036, z_u + 0.02), (0.020, 0.018, 0.40), M["huizhou_wood"], bevel=0.002, parent=qg)
        box_obj(f"HZ_WinBarH_{bi}",  (bx, -D * 0.5 - 0.036, z_u + 0.02), (0.36, 0.018, 0.020), M["huizhou_wood"], bevel=0.002, parent=qg)
        box_obj(f"HZ_WinSill_{bi}",  (bx, -D * 0.5 - 0.042, z_u - 0.22), (0.46, 0.055, 0.036), M["huizhou_slate"], bevel=0.006, parent=qg)

    # Side-Right Carved Lattice Window cleanly mounted on the outer face of the Horse-Head wall!
    box_obj("HZ_SideWinFrame", (W * 0.5 + 0.068, 0.06, z_u + 0.02), (0.036, 0.46, 0.46), M["huizhou_wood"], bevel=0.007, parent=qg)
    box_obj("HZ_SideWinGlow",  (W * 0.5 + 0.082, 0.06, z_u + 0.02), (0.020, 0.38, 0.38), M["window_lit_warm"], bevel=0.004, parent=qg)
    box_obj("HZ_SideWinBarV",  (W * 0.5 + 0.090, 0.06, z_u + 0.02), (0.014, 0.020, 0.38), M["huizhou_wood"], bevel=0.002, parent=qg)
    box_obj("HZ_SideWinBarH",  (W * 0.5 + 0.090, 0.06, z_u + 0.02), (0.014, 0.38, 0.020), M["huizhou_wood"], bevel=0.002, parent=qg)
    box_obj("HZ_SideWinG",     (W * 0.5 + 0.065, 0.12, 0.38), (0.036, 0.42, 0.44), M["shop_interior"], bevel=0.006, parent=qg)

    # 3. Dramatic Multi-Step Black-Capped Huizhou Horse-Head Firewalls (徽派马头墙!!) + Slate Pitched Roof!
    _build_huizhou_horsehead_wall("HZ_HorseHead_Left",  -W * 0.5 - 0.01, D, 0.0, H_g + H_u, M, qg)
    _build_huizhou_horsehead_wall("HZ_HorseHead_Right",  W * 0.5 + 0.01, D, 0.0, H_g + H_u, M, qg)

    z_r = H_g + H_u
    box_obj("HZ_Roof_Front", (0.0, -0.30, z_r + 0.14), (W - 0.06, 0.66, 0.068), M["huizhou_slate"], bevel=0.016, rotation=(math.radians(24), 0, 0), parent=qg)
    box_obj("HZ_Roof_Back",  (0.0,  0.30, z_r + 0.14), (W - 0.06, 0.66, 0.068), M["huizhou_slate"], bevel=0.016, rotation=(math.radians(-24), 0, 0), parent=qg)
    box_obj("HZ_Roof_Ridge", (0.0,  0.00, z_r + 0.28), (W - 0.06, 0.10, 0.075), M["huizhou_white"], bevel=0.014, parent=qg)
    # Front-facing central stepped Huizhou horse-head entryway crest!
    box_obj("HZ_FrontCrest_Low",  (0.0, -D * 0.5 - 0.01, z_r + 0.07), (0.94, 0.09, 0.14), M["huizhou_white"], bevel=0.010, parent=qg)
    box_obj("HZ_FrontCrest_CapL", (0.0, -D * 0.5 - 0.01, z_r + 0.16), (1.02, 0.14, 0.042), M["huizhou_slate"], bevel=0.006, parent=qg)
    box_obj("HZ_FrontCrest_Top",  (0.0, -D * 0.5 - 0.01, z_r + 0.24), (0.50, 0.09, 0.12), M["huizhou_white"], bevel=0.010, parent=qg)
    box_obj("HZ_FrontCrest_CapT", (0.0, -D * 0.5 - 0.01, z_r + 0.32), (0.58, 0.15, 0.045), M["huizhou_slate"], bevel=0.006, parent=qg)

    # 4. Crisp CoreText Chinese Signs (sign_box!)
    sign_box("Sign_HF_Main", (0.0, -D * 0.5 - 0.10, H_g + 0.10), (1.30, 0.07, 0.34), M["hf_main_sign"], M["bao_gold"], face_axis="y", parent=qg)
    sign_box("Sign_HF_Vert", (-W * 0.5 - 0.22, -D * 0.5 + 0.02, H_g + 0.42), (0.28, 0.08, 0.70), M["hf_vert_sign"], M["huizhou_slate"], face_axis="y", parent=qg)
    for bz in (H_g + 0.22, H_g + 0.62):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W * 0.5 - 0.06, -D * 0.5 + 0.02, bz), (0.14, 0.036, 0.036), M["huizhou_wood"], bevel=0.005, parent=qg)
    sign_box("Sign_HF_Side", (W * 0.5 + 0.10, 0.10, H_g + 0.04), (0.07, 0.70, 0.25), M["hf_side_sign"], M["bao_gold"], face_axis="x", parent=qg)

    # 5. Rich 360° Back Elevation (Windows, Back Timber Door, AC Units & 包公园 Plaque)
    for bx in (-0.62, 0.0, 0.62):
        box_obj(f"HZ_BackWin_{bx:.2f}", (bx, D * 0.5 + 0.012, z_u + 0.04), (0.30, 0.034, 0.34), M["window_lit_soft"], bevel=0.006, parent=qg)
        box_obj(f"HZ_BackSill_{bx:.2f}", (bx, D * 0.5 + 0.03, z_u - 0.14), (0.36, 0.055, 0.034), M["huizhou_slate"], bevel=0.006, parent=qg)
    box_obj("HZ_Back_Door", (0.0, D * 0.5 + 0.02, 0.34), (0.38, 0.042, 0.58), M["huizhou_wood"], bevel=0.008, parent=qg)
    sign_box("Sign_HF_Back", (0.0, D * 0.5 + 0.06, 0.76), (0.70, 0.065, 0.25), M["hf_back_sign"], M["huizhou_slate"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.68, 0.68)):
        box_obj(f"HZ_Back_AC_{idx}", (ax, D * 0.5 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"HZ_Back_ACFan_{idx}", (ax, D * 0.5 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. 4 Swaying Huizhou Silk Lanterns (Anim_Lantern_0..3) strictly inside y >= -0.92
    for i, lx in enumerate((-0.80, -0.27, 0.27, 0.80)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D * 0.5 - 0.15, H_g - 0.04), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.064, 0.064, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.034, 0.020, M["bao_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.030, 0.020, M["bao_gold"], vertices=10, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Hefei Street DNA: Huizhou Horse-Head Shelter (RIGHT), 'HF' Totem & Golden Osmanthus
# ---------------------------------------------------------------------------
def build_hefei_street_features(root, M):
    fg = make_empty("Hefei_Street_Features", parent=root)

    # 1. Huizhou Horse-Head Eave Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90°
    shg = make_empty("Huizhou_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["bao_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["huizhou_wood"], vertices=12, parent=shg)
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.90), (1.38, 0.36, 0.052), M["huizhou_slate"], bevel=0.014, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.14, 0.90), (1.38, 0.36, 0.052), M["huizhou_slate"], bevel=0.014, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.02, 0.97), (1.40, 0.075, 0.055), M["huizhou_white"], bevel=0.012, parent=shg)
    # Miniature stepped white & black-capped Huizhou horse-head side gables on shelter!
    for sx in (-0.70, 0.70):
        box_obj(f"Shelter_HH_Low_{sx:.2f}", (sx, -0.02, 0.92), (0.048, 0.54, 0.14), M["huizhou_white"], bevel=0.008, parent=shg)
        box_obj(f"Shelter_HH_CapL_{sx:.2f}", (sx, -0.02, 1.00), (0.080, 0.58, 0.032), M["huizhou_slate"], bevel=0.005, parent=shg)
        box_obj(f"Shelter_HH_Top_{sx:.2f}", (sx, -0.02, 1.05), (0.048, 0.28, 0.08), M["huizhou_white"], bevel=0.006, parent=shg)
        box_obj(f"Shelter_HH_CapT_{sx:.2f}", (sx, -0.02, 1.10), (0.082, 0.32, 0.032), M["huizhou_slate"], bevel=0.005, parent=shg)
    # Transit Map Lightbox
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["huizhou_slate"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["huizhou_wood"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["huizhou_slate"], bevel=0.005, parent=shg)

    # 2. Hefei Metro Crimson 'HF' Totem
    mg = make_empty("Hefei_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metro_red"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["huizhou_white"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["huizhou_white"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["metro_red"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blooming Golden Osmanthus Trees (合肥市花桂花 — lush emerald canopy + fragrant golden-amber blossoms!)
    o_mats = [M["osmanthus_dark"], M["osmanthus_mid"]]
    build_tree_generic("Tree_HF_Osmanthus_Blvd",  (-2.55, -3.35, 0.0), 0.98, M["tree_bark"], o_mats, M, fg, bloom_mat=M["osmanthus_gold"],  seed=71, style="round")
    build_tree_generic("Tree_HF_Osmanthus_Plaza", (-3.36, -0.15, 0.0), 0.94, M["tree_bark"], o_mats, M, fg, bloom_mat=M["osmanthus_amber"], seed=72, style="round")
    build_tree_generic("Tree_HF_Osmanthus_Right", ( 3.44, -3.32, 0.0), 0.78, M["tree_bark"], o_mats, M, fg, bloom_mat=M["osmanthus_gold"],  seed=73, style="round")
    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_hefei_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_hefei_textures()
    M = create_hefei_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=5301, bush_accent_mat=M["osmanthus_gold"])
    build_swan_lake_twin_towers(root, M)
    build_qingfeng_pavilion(root, M)
    build_huizhou_teahouse(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["metro_red"],
        portal_accent_mat=M["metro_red"],
        flower_mats=[M["osmanthus_gold"], M["osmanthus_amber"], M["lotus_white"]],
        seed=5302,
    )
    build_hefei_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["huizhou_slate"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Hefei Classic Teal-Green & White Taxi + Science-Blue Shuttle
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_teal"],    M["car_white"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["shuttle_blue"], M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.25, 2.05, 6.28), loc2=(1.62, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="hefei",
        opts=opts,
        sky_top="#7eb8eb",
        sky_mid="#d8eaf8",
        sky_bot="#f4eee2",
        ortho_scale=13.5,
        target_z=1.76,
    )


if __name__ == "__main__":
    build_hefei_diorama()
