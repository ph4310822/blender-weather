"""Qingdao (青岛) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Qingdao Haitian Center (青岛海天中心) — sleek stepped hexagonal crystal ocean-wave supertall
                (z = 0..5.25) WITH the iconic fiery crimson spiral "May Wind" sculpture (五月的风) rising
                boldly on its front-left seafront plaza podium
  - Back-Right: Zhanqiao Huilan Octagonal Sea Pavilion (栈桥回澜阁) — 2-tier gleaming golden-amber
                glazed-tile octagonal seaside pavilion over crimson columns & white stone pier railings
                rising from a turquoise-blue wave-rimmed sea plinth
  - Front-Ctr:  Badaguan / Old Town German-Style Red-Tile Yellow-Wall Beer House (八大关红瓦绿树·青岛啤酒屋)
                — steep terracotta red-tile gable roof, corner turret dormer, warm mustard-cream walls,
                stone quoins, outdoor craft-beer tables, 4 swaying lanterns & crisp CoreText signs
                (青岛啤酒 / 五四广场 / 八大关 / 栈桥海)
  - Elevated:   Qingdao Metro white + ocean-cobalt blue stripe train + coastal floral viaduct planters
  - Street:     Qingdao Classic Emerald-Green & Silver Taxi + cobalt-white shuttle, blue 'QD' Metro totem,
                coastal navy-white bus shelter on RIGHT sidewalk (3.44, 1.08), layered coastal pines +
                cherry-red blossom accent tree, sandy coastal earth base

Outputs:
  models/qingdao.blend, models/qingdao.glb, models/qingdao_preview.png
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


def generate_qingdao_textures():
    textures = generate_common_textures(seed=5320, sidewalk_tint=(0.83, 0.82, 0.78))

    textures["qd_main_sign"] = make_cjk_sign_image(
        "Tex_QD_Main_Sign",
        "青岛啤酒",
        bg_hex="#0f5434",
        fg_hex="#ffe47a",
        border_hex="#e6b83c",
        width=576,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["qd_vert_sign"] = make_cjk_sign_image(
        "Tex_QD_Vert_Sign",
        "五四广场",
        bg_hex="#b51c22",
        fg_hex="#fff2d0",
        border_hex="#f2c44e",
        width=192,
        height=512,
        vertical=True,
        font_style="sans",
    )
    textures["qd_side_sign"] = make_cjk_sign_image(
        "Tex_QD_Side_Sign",
        "八大关",
        bg_hex="#15385c",
        fg_hex="#fff0cf",
        border_hex="#d97543",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["qd_back_sign"] = make_cjk_sign_image(
        "Tex_QD_Back_Sign",
        "栈桥海",
        bg_hex="#0e4a5e",
        fg_hex="#e6faff",
        border_hex="#5ecbe0",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_QD_Metro_Logo",
        "QD",
        bg_hex="#1462b8",
        fg_hex="#ffffff",
        border_hex="#f7f9fc",
    )
    return textures


def create_qingdao_materials(textures, night_mode=False):
    M = create_base_materials(
        textures,
        soil_mid_hex="#cf9b68",
        soil_dark_hex="#6e5a49",
        night_mode=night_mode,
    )
    em_sign = 2.6 if night_mode else 0.18

    M.update({
        # May Wind Sculpture & Coastal Stone
        "maywind_red": make_mat("Mat_QD_MayWind_Red", hex_col("#de1f26"), roughness=0.22, metallic=0.28, coat=0.65, emission_color=hex_col("#ff382e"), emission_strength=0.65 if night_mode else 0.04),
        "maywind_glow": make_mat("Mat_QD_MayWind_Glow", hex_col("#f53b2c"), roughness=0.20, metallic=0.20, emission_color=hex_col("#ff5233"), emission_strength=1.4 if night_mode else 0.06),
        "coastal_stone": make_mat("Mat_QD_Coastal_Stone", hex_col("#e6e0d4"), roughness=0.68),
        "granite_base": make_mat("Mat_QD_Granite_Base", hex_col("#9c9890"), roughness=0.78),
        "sea_water": make_mat("Mat_QD_Sea_Water", hex_col("#198ea6"), roughness=0.10, specular=0.86, coat=0.78),
        "sea_foam": make_mat("Mat_QD_Sea_Foam", hex_col("#e8f7fa"), roughness=0.42),

        # Zhanqiao Huilan Pavilion (Golden-Amber Glazed Tile & Crimson Columns)
        "huilan_gold_tile": make_mat("Mat_QD_Huilan_GoldTile", hex_col("#e89e22"), roughness=0.22, metallic=0.26, coat=0.68),
        "huilan_ridge_gold": make_mat("Mat_QD_Huilan_Ridge", hex_col("#f5c438"), roughness=0.24, metallic=0.58),
        "huilan_crimson": make_mat("Mat_QD_Huilan_Crimson", hex_col("#a61d22"), roughness=0.34, coat=0.38),
        "huilan_wall": make_mat("Mat_QD_Huilan_Wall", hex_col("#f5ebd6"), roughness=0.62),

        # Badaguan German-Style Red-Tile Yellow-Wall Beer House
        "badaguan_mustard": make_mat("Mat_QD_Badaguan_Mustard", hex_col("#ebb95e"), roughness=0.62),
        "badaguan_cream": make_mat("Mat_QD_Badaguan_Cream", hex_col("#f5ecda"), roughness=0.60),
        "badaguan_tile": make_mat("Mat_QD_Badaguan_RedTile", hex_col("#c4422b"), roughness=0.46, specular=0.32),
        "badaguan_timber": make_mat("Mat_QD_Badaguan_Timber", hex_col("#54311e"), roughness=0.56),
        "badaguan_navy": make_mat("Mat_QD_Coastal_Navy", hex_col("#1a4373"), roughness=0.36, coat=0.35),
        "beer_amber": make_mat("Mat_QD_Beer_Amber", hex_col("#e89a1e"), roughness=0.18, coat=0.60),

        # Signs (WebGL contract names!)
        "qd_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#0f5434"), roughness=0.26, emission_strength=em_sign, image=textures["qd_main_sign"], image_emission=True),
        "qd_vert_sign": make_mat("Mat_PA_Sign", hex_col("#b51c22"), roughness=0.26, emission_strength=em_sign, image=textures["qd_vert_sign"], image_emission=True),
        "qd_side_sign": make_mat("Mat_Neon_Pink", hex_col("#15385c"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["qd_side_sign"], image_emission=True),
        "qd_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#0e4a5e"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["qd_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#1462b8"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "metro_cobalt": make_mat("Mat_QD_Metro_Cobalt", hex_col("#1668c4"), roughness=0.24, metallic=0.20, coat=0.52),
        "taxi_emerald": make_mat("Mat_QD_Taxi_Emerald", hex_col("#14945a"), roughness=0.24, coat=0.56),
        "taxi_silver": make_mat("Mat_QD_Taxi_Silver", hex_col("#dce2e8"), roughness=0.26, metallic=0.38, coat=0.50),
        "shuttle_cobalt": make_mat("Mat_QD_Shuttle_Cobalt", hex_col("#1f72c9"), roughness=0.26, coat=0.48),

        # Coastal Pines & Cherry-Red Blossom Accent
        "pine_dark": make_mat("Mat_QD_Pine_Dark", hex_col("#1f613b"), roughness=0.66),
        "pine_mid": make_mat("Mat_QD_Pine_Mid", hex_col("#2d7d4b"), roughness=0.64),
        "pine_light": make_mat("Mat_QD_Pine_Light", hex_col("#43995d"), roughness=0.62),
        "cherry_red": make_mat("Mat_QD_Cherry_Red", hex_col("#e83d58"), roughness=0.46),
        "cherry_pink": make_mat("Mat_QD_Cherry_Pink", hex_col("#f5859e"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Qingdao Haitian Center (青岛海天中心) + May Wind Sculpture (五月的风)
# ---------------------------------------------------------------------------
def _hex_pts(rx, ry, rot_deg=15.0):
    pts = []
    for k in range(6):
        a = math.radians(rot_deg + k * 60.0)
        pts.append((math.cos(a) * rx, math.sin(a) * ry))
    return pts


def build_haitian_and_maywind(root, M):
    hg = make_empty("Landmark_Haitian_MayWind", location=(-2.34, 1.24, 0.0), parent=root)

    # 1. Seafront Granite Plaza Podium (keeps y_max <= 2.24, well clear of viaduct at 2.63)
    box_obj("HT_Plaza_Base", (-0.06, 0.0, 0.07), (2.06, 1.88, 0.14), M["coastal_stone"], bevel=0.022, parent=hg)
    box_obj("HT_Podium_Atrium", (0.14, 0.14, 0.30), (1.42, 1.26, 0.34), M["podium_glass"], bevel=0.022, parent=hg)
    box_obj("HT_Podium_Roof",   (0.14, 0.14, 0.49), (1.48, 1.32, 0.06), M["pa_steel"], bevel=0.015, parent=hg)
    box_obj("HT_Podium_LED",    (0.14, 0.14, 0.52), (1.50, 1.34, 0.024), M["cbd_led_cyan"], bevel=0.005, parent=hg)

    # 2. Haitian Center Stepped Hexagonal Crystal Ocean-Wave Supertall (z = 0.48..5.25)
    # Centered slightly back-right on its podium (x_local=+0.18, y_local=+0.18) so May Wind shines in front-left!
    tx, ty = 0.18, 0.18
    tiers = [
        (0.46, 2.38, 0.68, 0.58),
        (2.34, 3.86, 0.56, 0.48),
        (3.82, 5.02, 0.44, 0.38),
    ]
    rng = random.Random(532)
    for ti, (z0, z1, rx, ry) in enumerate(tiers):
        h_pts = [(tx + x, ty + y) for (x, y) in _hex_pts(rx, ry, rot_deg=15.0 + ti * 6.0)]
        extruded_rounded_poly(f"HT_Tier_Glass_{ti}", h_pts, z0, z1, M["pa_glass"], parent=hg, bevel=0.018, bevel_segments=2)

        # Crisp ocean-wave stepped balcony collar + glowing cyan LED ribbon at top of each tier
        collar_pts = [(tx + x * 1.055, ty + y * 1.055) for (x, y) in _hex_pts(rx, ry, rot_deg=15.0 + ti * 6.0)]
        extruded_rounded_poly(f"HT_Tier_Deck_{ti}", collar_pts, z1 - 0.055, z1 + 0.018, M["pa_steel"], parent=hg, bevel=0.010, bevel_segments=2)
        led_ring = [(p[0], p[1], z1 + 0.028) for p in collar_pts] + [(collar_pts[0][0], collar_pts[0][1], z1 + 0.028)]
        tube_curve(f"HT_Tier_LED_{ti}", led_ring, 0.018, M["cbd_led_cyan"] if ti != 1 else M["cbd_led_gold"], parent=hg, bevel_res=3)

        # 6 vertical silver architectural corner fins + mid-face wave mullions
        for k in range(6):
            p0 = h_pts[k]
            p1 = h_pts[(k + 1) % 6]
            tube_curve(f"HT_CornerFin_{ti}_{k}", [(p0[0], p0[1], z0), (p0[0], p0[1], z1 + 0.02)], 0.022, M["pa_steel"], parent=hg, bevel_res=2)
            mx, my = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5
            tube_curve(f"HT_MidFin_{ti}_{k}", [(mx, my, z0), (mx, my, z1)], 0.013, M["pa_steel"], parent=hg, bevel_res=2)

            # Warm lit office window ribbons recessed slightly along each hex face
            ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
            face_len = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            nx_out = math.sin(ang) * 0.016
            ny_out = -math.cos(ang) * 0.016
            n_floors = 5 if ti == 0 else (4 if ti == 1 else 3)
            for fi in range(n_floors):
                if rng.random() < 0.72:
                    fz = z0 + 0.24 + fi * ((z1 - z0 - 0.36) / max(n_floors - 1, 1))
                    wmat = M["window_lit_warm"] if (fi + k + ti) % 2 == 0 else M["window_lit_soft"]
                    box_obj(
                        f"HT_Win_{ti}_{k}_{fi}",
                        (mx + nx_out, my + ny_out, fz),
                        (face_len * 0.62, 0.022, 0.088),
                        wmat,
                        bevel=0.004,
                        rotation=(0, 0, ang),
                        parent=hg,
                    )

    # Diagonal Sculpted Ocean-Wave Crystal Crown (z = 5.02..5.34)
    crown_pts = [(tx + x, ty + y) for (x, y) in _hex_pts(0.36, 0.31, rot_deg=27.0)]
    extruded_rounded_poly("HT_Crown_Core", crown_pts, 4.98, 5.26, M["bamboo_crown"], parent=hg, bevel=0.015, bevel_segments=2)
    crown_rim = [(p[0] * 1.01, p[1] * 1.01, 5.28 + 0.06 * math.sin(i * 1.1)) for i, p in enumerate(crown_pts)]
    crown_rim.append(crown_rim[0])
    tube_curve("HT_Crown_LED", crown_rim, 0.024, M["cbd_led_cyan"], parent=hg, bevel_res=3)
    cyl_obj("HT_Spire", (tx, ty, 5.42), 0.024, 0.38, M["pa_steel"], vertices=12, radius2=0.008, parent=hg)
    sphere_obj("HT_Beacon", (tx, ty, 5.62), 0.032, M["bamboo_crown"], subdivisions=2, parent=hg)

    # 3. ICONIC "MAY WIND" SCULPTURE (五月的风) on Front-Left Seafront Plaza (clearly visible next to 五四广场!)
    mw = make_empty("Landmark_May_Wind", location=(-0.78, -0.82, 0.0), parent=hg)
    # Circular white-granite coastal plaza plinth steps grounded solidly on sidewalk
    cyl_obj("MW_Base_Low",  (0.0, 0.0, 0.06),  0.46, 0.12, M["coastal_stone"], vertices=24, bevel=0.012, parent=mw)
    cyl_obj("MW_Base_High", (0.0, 0.0, 0.145), 0.35, 0.07, M["granite_base"],  vertices=24, bevel=0.008, parent=mw)
    cyl_obj("MW_Base_Ring", (0.0, 0.0, 0.185), 0.36, 0.018, M["cbd_led_gold"], vertices=24, parent=mw)

    # Bold Ascending Fiery Crimson Spiral Tornado Vortex (3 dramatic intertwined flared spirals + stacked red rings!)
    for s_idx in range(3):
        phase = s_idx * (2.0 * math.pi / 3.0)
        pts = []
        rads = []
        n_steps = 28
        for k in range(n_steps + 1):
            f = k / n_steps
            z = 0.14 + f * 1.44
            # Characteristic May Wind silhouette: tapered bottom -> dramatic flaring wide upper vortex -> curled top crest!
            r_orbit = 0.06 + 0.25 * (f ** 0.85) * (1.0 - 0.15 * max(0.0, f - 0.82) / 0.18)
            ang = phase + f * 3.15 * math.pi
            pts.append((math.cos(ang) * r_orbit, math.sin(ang) * r_orbit, z))
            rads.append(0.75 + 0.65 * f)
        tube_curve(f"MW_SpiralRibbon_{s_idx}", pts, 0.044, M["maywind_red"], parent=mw, bevel_res=3, radii=rads)

    # Stacked flared sculptural scarlet wind-blade rings giving massive unmistakable silhouette weight!
    for ri, (rz, rr, tilt_x, tilt_y) in enumerate((
        (0.38, 0.14,  10.0,  -8.0),
        (0.64, 0.20, -12.0,  10.0),
        (0.92, 0.27,  14.0,  10.0),
        (1.22, 0.33, -11.0, -12.0),
        (1.48, 0.36,  10.0,  -9.0),
    )):
        ring_pts = []
        for k in range(21):
            th = (k / 20.0) * 2.0 * math.pi
            rx_p = math.cos(th) * rr
            ry_p = math.sin(th) * rr
            dz = math.sin(th) * rr * math.sin(math.radians(tilt_x)) + math.cos(th) * rr * math.sin(math.radians(tilt_y))
            ring_pts.append((rx_p, ry_p, rz + dz))
        tube_curve(f"MW_BladeRing_{ri}", ring_pts, 0.036 + ri * 0.004, M["maywind_glow"] if ri == 4 else M["maywind_red"], parent=mw, bevel_res=3)

    # Central sculptural crimson core column tying the vortex cleanly to the pedestal
    cyl_obj("MW_Core_Stem", (0.0, 0.0, 0.78), 0.065, 1.32, M["maywind_red"], vertices=14, radius2=0.14, parent=mw)

    return hg


# ---------------------------------------------------------------------------
# Landmark #2: Zhanqiao Huilan Octagonal Sea Pavilion (栈桥回澜阁)
# ---------------------------------------------------------------------------
def _oct_roof(name, z_eave, z_peak, r_eave, r_top, mat, parent, flare=0.065):
    """Build a crisp upturned octagonal Chinese pavilion roof with sweeping flying eaves."""
    bm = bmesh.new()
    n = 8
    r_mid = r_eave * 0.62 + r_top * 0.38
    z_mid = z_eave * 0.56 + z_peak * 0.44 - 0.045  # Graceful concave Chinese roof sag!

    v_bot = []
    v_mid = []
    v_top = []
    for k in range(n):
        a = (k / n) * 2.0 * math.pi + math.pi / 8.0
        ca, sa = math.cos(a), math.sin(a)
        v_bot.append(bm.verts.new((ca * (r_eave + flare), sa * (r_eave + flare), z_eave + 0.042)))
        v_mid.append(bm.verts.new((ca * r_mid, sa * r_mid, z_mid)))
        v_top.append(bm.verts.new((ca * r_top, sa * r_top, z_peak)))
    bm.verts.ensure_lookup_table()
    for k in range(n):
        k2 = (k + 1) % n
        bm.faces.new([v_bot[k], v_bot[k2], v_mid[k2], v_mid[k]])
        bm.faces.new([v_mid[k], v_mid[k2], v_top[k2], v_top[k]])
    bm.faces.new(list(reversed(v_bot)))
    bm.faces.new(v_top)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_zhanqiao_huilan(root, M):
    # Centered at (0.24, 1.48): footprint radius <= 0.86 => y_max = 2.34 <= 2.42 (clear of viaduct & beer house!)
    zg = make_empty("Landmark_Zhanqiao_Huilan", location=(0.24, 1.48, 0.0), parent=root)

    # 1. Turquoise-Blue Wave-Rimmed Yellow Sea Water Plinth
    box_obj("ZQ_Sea_Rim",   (0.0, 0.0, 0.065), (1.72, 1.66, 0.13), M["coastal_stone"], bevel=0.022, parent=zg)
    box_obj("ZQ_Sea_Water", (0.0, 0.0, 0.105), (1.56, 1.50, 0.08), M["sea_water"], bevel=0.012, parent=zg)
    # Crisp coastal foam wave ripples cleanly inside the turquoise sea basin
    for wi, wr in enumerate((0.68, 0.73)):
        wpts = []
        for k in range(25):
            a = (k / 24.0) * 2.0 * math.pi
            rr = wr + 0.018 * math.sin(a * 6.0 + wi)
            wpts.append((math.cos(a) * rr, math.sin(a) * rr, 0.148))
        tube_curve(f"ZQ_WaveFoam_{wi}", wpts, 0.012, M["sea_foam"], parent=zg, bevel_res=2)

    # Miniature Zhanqiao stone causeway bridge stub entering from front (-Y)
    box_obj("ZQ_Pier_Walk", (0.0, -0.66, 0.24), (0.46, 0.44, 0.18), M["coastal_stone"], bevel=0.014, parent=zg)
    for sx in (-0.21, 0.21):
        box_obj(f"ZQ_Pier_Rail_{sx:.2f}", (sx, -0.66, 0.40), (0.042, 0.42, 0.14), M["coastal_stone"], bevel=0.008, parent=zg)
        sphere_obj(f"ZQ_Pier_Lamp_{sx:.2f}", (sx, -0.82, 0.51), 0.032, M["lamp_glow"], subdivisions=2, parent=zg)

    # 2. Raised Octagonal White-Stone Sea-Pier Terrace + Balustrades
    cyl_obj("ZQ_Oct_Plinth", (0.0, 0.0, 0.24), 0.72, 0.24, M["coastal_stone"], vertices=8, rotation=(0, 0, math.pi / 8.0), smooth=False, bevel=0.012, parent=zg)
    for k in range(8):
        a = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        a2 = ((k + 1) / 8.0) * 2.0 * math.pi + math.pi / 8.0
        px, py = math.cos(a) * 0.67, math.sin(a) * 0.67
        box_obj(f"ZQ_Post_{k}", (px, py, 0.43), (0.055, 0.055, 0.16), M["coastal_stone"], bevel=0.008, parent=zg)
        if k != 5:  # Leave front entry open to Zhanqiao pier!
            mx = (math.cos(a) + math.cos(a2)) * 0.5 * 0.67
            my = (math.sin(a) + math.sin(a2)) * 0.5 * 0.67
            ang = math.atan2(math.sin(a2) - math.sin(a), math.cos(a2) - math.cos(a))
            box_obj(f"ZQ_Rail_{k}", (mx, my, 0.42), (0.48, 0.036, 0.11), M["coastal_stone"], bevel=0.006, rotation=(0, 0, ang), parent=zg)

    # 3. Tier 1 Octagonal Pavilion Body + 8 Crimson Columns + Golden-Amber Skirt Roof
    cyl_obj("ZQ_T1_Core", (0.0, 0.0, 0.78), 0.44, 0.84, M["huilan_wall"], vertices=8, rotation=(0, 0, math.pi / 8.0), smooth=False, parent=zg)
    for k in range(8):
        a = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        # Outer crimson gallery columns
        cyl_obj(f"ZQ_Col1_{k}", (math.cos(a) * 0.54, math.sin(a) * 0.54, 0.78), 0.032, 0.84, M["huilan_crimson"], vertices=12, parent=zg)
        cyl_obj(f"ZQ_Col1Base_{k}", (math.cos(a) * 0.54, math.sin(a) * 0.54, 0.39), 0.044, 0.06, M["coastal_stone"], vertices=12, parent=zg)
        # Warm lit lattice doors/windows on every octagonal face
        af = a + math.pi / 8.0
        box_obj(
            f"ZQ_Win1_{k}",
            (math.cos(af) * 0.415, math.sin(af) * 0.415, 0.76),
            (0.20, 0.036, 0.44),
            M["window_lit_warm"],
            bevel=0.005,
            rotation=(0, 0, af + math.pi / 2.0),
            parent=zg,
        )

    # Tier 1 Crimson Architrave + Gleaming Golden-Amber Glazed-Tile Skirt Roof
    cyl_obj("ZQ_T1_Beam", (0.0, 0.0, 1.22), 0.58, 0.10, M["huilan_crimson"], vertices=8, rotation=(0, 0, math.pi / 8.0), smooth=False, parent=zg)
    _oct_roof("ZQ_Roof_T1", 1.24, 1.72, 0.80, 0.46, M["huilan_gold_tile"], zg, flare=0.085)
    # 8 Golden Ridge Ribs + Eave Uplight Ring
    for k in range(8):
        a = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        pts = [
            (math.cos(a) * 0.46, math.sin(a) * 0.46, 1.72),
            (math.cos(a) * 0.68, math.sin(a) * 0.68, 1.42),
            (math.cos(a) * 0.90, math.sin(a) * 0.90, 1.30),
        ]
        tube_curve(f"ZQ_Ridge1_{k}", pts, 0.018, M["huilan_ridge_gold"], parent=zg, bevel_res=2)
    led1 = [(math.cos((k / 8.0) * 2 * math.pi + math.pi / 8.0) * 0.64, math.sin((k / 8.0) * 2 * math.pi + math.pi / 8.0) * 0.64, 1.24) for k in range(9)]
    tube_curve("ZQ_LED_T1", led1, 0.015, M["cbd_led_gold"], parent=zg, bevel_res=2)

    # 4. Tier 2 Octagonal Upper Pavilion + Steep Golden-Amber Glazed Spire Roof + Finial
    cyl_obj("ZQ_T2_Core", (0.0, 0.0, 2.02), 0.34, 0.64, M["huilan_wall"], vertices=8, rotation=(0, 0, math.pi / 8.0), smooth=False, parent=zg)
    for k in range(8):
        a = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        cyl_obj(f"ZQ_Col2_{k}", (math.cos(a) * 0.41, math.sin(a) * 0.41, 2.02), 0.025, 0.62, M["huilan_crimson"], vertices=10, parent=zg)
        af = a + math.pi / 8.0
        box_obj(
            f"ZQ_Win2_{k}",
            (math.cos(af) * 0.32, math.sin(af) * 0.32, 2.02),
            (0.16, 0.032, 0.34),
            M["window_lit_warm"],
            bevel=0.004,
            rotation=(0, 0, af + math.pi / 2.0),
            parent=zg,
        )
    cyl_obj("ZQ_T2_Beam", (0.0, 0.0, 2.34), 0.45, 0.09, M["huilan_crimson"], vertices=8, rotation=(0, 0, math.pi / 8.0), smooth=False, parent=zg)
    _oct_roof("ZQ_Roof_T2", 2.35, 3.04, 0.68, 0.07, M["huilan_gold_tile"], zg, flare=0.085)
    for k in range(8):
        a = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        pts = [
            (math.cos(a) * 0.07, math.sin(a) * 0.07, 3.04),
            (math.cos(a) * 0.44, math.sin(a) * 0.44, 2.58),
            (math.cos(a) * 0.78, math.sin(a) * 0.78, 2.41),
        ]
        tube_curve(f"ZQ_Ridge2_{k}", pts, 0.017, M["huilan_ridge_gold"], parent=zg, bevel_res=2)

    # Gleaming Golden Lotus Spire Finial
    cyl_obj("ZQ_Finial_Base", (0.0, 0.0, 3.08), 0.09, 0.08, M["huilan_ridge_gold"], vertices=14, parent=zg)
    sphere_obj("ZQ_Finial_Orb", (0.0, 0.0, 3.20), 0.068, M["cbd_led_gold"], subdivisions=2, parent=zg)
    cyl_obj("ZQ_Finial_Tip", (0.0, 0.0, 3.34), 0.025, 0.22, M["huilan_ridge_gold"], vertices=12, radius2=0.006, parent=zg)

    return zg


# ---------------------------------------------------------------------------
# Hero Street Building: Badaguan German-Style Red-Tile Yellow-Wall Beer House
# ---------------------------------------------------------------------------
def build_badaguan_beerhouse(root, M):
    # Centered at (-0.34, -0.18), D=1.12 => front wall at y = -0.74; tables & lanterns stay strictly >= -0.98!
    bg = make_empty("Hero_Badaguan_BeerHouse", location=(-0.34, -0.18, 0.0), parent=root)
    W, D = 2.16, 1.12
    H_g, H_u = 0.78, 0.86

    # 1. Rusticated Granite Stone Base + Warm Mustard-Cream Plaster Walls + Stone Corner Quoins
    box_obj("BG_Stone_Base", (0.0, 0.0, 0.11), (W + 0.04, D + 0.04, 0.22), M["granite_base"], bevel=0.016, parent=bg)
    box_obj("BG_Ground_Body", (0.0, 0.0, H_g / 2.0 + 0.04), (W, D, H_g - 0.06), M["badaguan_mustard"], bevel=0.022, parent=bg)
    box_obj("BG_Upper_Body",  (0.0, 0.0, H_g + H_u / 2.0), (W, D, H_u), M["badaguan_mustard"], bevel=0.022, parent=bg)
    box_obj("BG_Mid_Cornice", (0.0, 0.0, H_g + 0.02), (W + 0.09, D + 0.09, 0.065), M["badaguan_cream"], bevel=0.012, parent=bg)
    box_obj("BG_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.01), (W + 0.10, D + 0.10, 0.065), M["badaguan_cream"], bevel=0.012, parent=bg)

    # Alternating German-Renaissance Pale Stone Corner Quoins on all 4 vertical corners
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            for qi in range(7):
                qz = 0.28 + qi * 0.20
                qw = 0.13 if qi % 2 == 0 else 0.09
                box_obj(
                    f"BG_Quoin_{sx:.0f}_{sy:.0f}_{qi}",
                    (sx * (W / 2.0 - 0.01), sy * (D / 2.0 - 0.01), qz),
                    (qw, 0.09, 0.12),
                    M["badaguan_cream"],
                    bevel=0.008,
                    parent=bg,
                )

    # Ground-Floor Beer Hall Glowing Arched Windows & Oak Doorway
    box_obj("BG_Door_Frame", (0.0, -D / 2.0 - 0.015, 0.40), (0.52, 0.055, 0.62), M["badaguan_timber"], bevel=0.010, parent=bg)
    box_obj("BG_Door_Glow",  (0.0, -D / 2.0 - 0.024, 0.41), (0.40, 0.032, 0.50), M["shop_interior"], bevel=0.006, parent=bg)
    for wx in (-0.66, 0.66):
        box_obj(f"BG_GWin_Frame_{wx:.2f}", (wx, -D / 2.0 - 0.012, 0.44), (0.50, 0.048, 0.44), M["badaguan_cream"], bevel=0.008, parent=bg)
        box_obj(f"BG_GWin_Glow_{wx:.2f}",  (wx, -D / 2.0 - 0.022, 0.44), (0.40, 0.030, 0.34), M["shop_interior"], bevel=0.005, parent=bg)
        box_obj(f"BG_GWin_Mul_{wx:.2f}",   (wx, -D / 2.0 - 0.032, 0.44), (0.024, 0.018, 0.34), M["badaguan_timber"], bevel=0.003, parent=bg)

    # Crisp Coastal Striped Entrance Awning (stays strictly inside y_local >= -0.78 => world y >= -0.96)
    for si in range(7):
        ax = -0.90 + si * 0.30
        amat = M["badaguan_navy"] if si % 2 == 0 else M["badaguan_cream"]
        box_obj(f"BG_Awning_{si}", (ax, -D / 2.0 - 0.12, H_g - 0.05), (0.295, 0.24, 0.045), amat, bevel=0.008, rotation=(math.radians(20), 0, 0), parent=bg)

    # Craft-Beer Outdoor Wooden Terrace Tables + Amber Beer Mugs + Oak Keg (cleanly clear of Anim_Pedestrian_2!)
    for idx, tx in enumerate((-0.60, 0.48)):
        cyl_obj(f"BG_Table_{idx}", (tx, -D / 2.0 - 0.12, 0.20), 0.095, 0.026, M["badaguan_timber"], vertices=16, parent=bg)
        cyl_obj(f"BG_TableLeg_{idx}", (tx, -D / 2.0 - 0.12, 0.10), 0.020, 0.18, M["metal_dark"], vertices=10, parent=bg)
        # Cute Tsingtao amber beer mug with white foam cap!
        cyl_obj(f"BG_BeerMug_{idx}", (tx + 0.02, -D / 2.0 - 0.12, 0.238), 0.024, 0.050, M["beer_amber"], vertices=12, parent=bg)
        cyl_obj(f"BG_BeerFoam_{idx}", (tx + 0.02, -D / 2.0 - 0.12, 0.266), 0.026, 0.014, M["badaguan_cream"], vertices=12, parent=bg)
        for dx in (-0.12, 0.12):
            cyl_obj(f"BG_Stool_{idx}_{dx:.2f}", (tx + dx, -D / 2.0 - 0.12, 0.10), 0.038, 0.11, M["badaguan_timber"], vertices=12, parent=bg)
    # Iconic Oak Beer Barrel tucked beside doorway!
    cyl_obj("BG_BeerKeg", (-0.34, -D / 2.0 - 0.10, 0.13), 0.072, 0.22, M["badaguan_timber"], vertices=14, parent=bg)
    for kz in (0.08, 0.18):
        cyl_obj(f"BG_KegHoop_{kz:.2f}", (-0.34, -D / 2.0 - 0.10, kz), 0.076, 0.016, M["huilan_ridge_gold"], vertices=14, parent=bg)

    # 2. Second Floor: Half-Timbered Badaguan Trim + 3 Warm Windows + Cute Corner Turret Bay!
    z_u = H_g + H_u / 2.0
    for tx_b in (-0.98, -0.34, 0.34, 0.98):
        box_obj(f"BG_TimberV_{tx_b:.2f}", (tx_b, -D / 2.0 - 0.008, z_u), (0.055, 0.032, H_u - 0.04), M["badaguan_timber"], bevel=0.006, parent=bg)
    for bx in (-0.66, 0.0, 0.66):
        box_obj(f"BG_UWinFrame_{bx:.2f}", (bx, -D / 2.0 - 0.012, z_u + 0.04), (0.42, 0.042, 0.46), M["badaguan_cream"], bevel=0.008, parent=bg)
        box_obj(f"BG_UWinGlow_{bx:.2f}",  (bx, -D / 2.0 - 0.024, z_u + 0.04), (0.32, 0.025, 0.36), M["window_lit_warm"], bevel=0.004, parent=bg)
        box_obj(f"BG_UWinSill_{bx:.2f}",  (bx, -D / 2.0 - 0.035, z_u - 0.19), (0.46, 0.065, 0.040), M["badaguan_cream"], bevel=0.008, parent=bg)
        # Cute red terracotta window flower box
        box_obj(f"BG_FlowerBox_{bx:.2f}", (bx, -D / 2.0 - 0.055, z_u - 0.15), (0.34, 0.055, 0.055), M["badaguan_tile"], bevel=0.006, parent=bg)

    # Side-Right Wall (facing Road B)
    box_obj("BG_SideWinU", (W / 2.0 + 0.01, 0.04, z_u + 0.04), (0.042, 0.46, 0.46), M["badaguan_cream"], bevel=0.008, parent=bg)
    box_obj("BG_SideGlowU", (W / 2.0 + 0.024, 0.04, z_u + 0.04), (0.024, 0.36, 0.36), M["window_lit_soft"], bevel=0.004, parent=bg)
    box_obj("BG_SideGlowG", (W / 2.0 + 0.016, 0.04, 0.44), (0.030, 0.44, 0.40), M["shop_interior"], bevel=0.006, parent=bg)

    # 3. Steep Terracotta Red-Tile German Gable Roof + Central Half-Timbered Gable + Cute Corner Turret Dormer!
    z_r = H_g + H_u + 0.02
    # Solid pitched triangular prism core for roof
    bm = bmesh.new()
    hw, hd, rh = W * 0.5 + 0.02, D * 0.5 + 0.02, 0.62
    v_fl = bm.verts.new((-hw, -hd, z_r))
    v_fr = bm.verts.new(( hw, -hd, z_r))
    v_bl = bm.verts.new((-hw,  hd, z_r))
    v_br = bm.verts.new(( hw,  hd, z_r))
    v_rl = bm.verts.new((-hw, 0.0, z_r + rh))
    v_rr = bm.verts.new(( hw, 0.0, z_r + rh))
    bm.faces.new([v_fl, v_fr, v_rr, v_rl])
    bm.faces.new([v_br, v_bl, v_rl, v_rr])
    bm.faces.new([v_bl, v_fl, v_rl])
    bm.faces.new([v_fr, v_br, v_rr])
    bm.faces.new([v_fl, v_bl, v_br, v_fr])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("BG_Roof_GableCore", bm, M["badaguan_cream"], parent=bg, smooth=False)

    # Overhanging Steep Terracotta Red-Tile Roof Slopes
    slope_len = math.hypot(D * 0.5 + 0.12, rh + 0.08)
    slope_ang = math.atan2(rh + 0.06, D * 0.5 + 0.10)
    box_obj("BG_Roof_SlopeF", (0.0, -D * 0.27, z_r + rh * 0.47), (W + 0.22, slope_len, 0.075), M["badaguan_tile"], bevel=0.016, rotation=(slope_ang, 0, 0), parent=bg)
    box_obj("BG_Roof_SlopeB", (0.0,  D * 0.27, z_r + rh * 0.47), (W + 0.22, slope_len, 0.075), M["badaguan_tile"], bevel=0.016, rotation=(-slope_ang, 0, 0), parent=bg)
    box_obj("BG_Roof_Ridge",  (0.0, 0.0, z_r + rh + 0.04), (W + 0.24, 0.11, 0.085), M["badaguan_tile"], bevel=0.016, parent=bg)

    # Central Front German Half-Timbered Dormer Gable
    box_obj("BG_Dormer_Wall", (0.0, -D * 0.28, z_r + 0.24), (0.64, 0.42, 0.40), M["badaguan_cream"], bevel=0.012, parent=bg)
    box_obj("BG_Dormer_Win",  (0.0, -D * 0.49, z_r + 0.24), (0.26, 0.030, 0.26), M["window_lit_warm"], bevel=0.005, parent=bg)
    box_obj("BG_Dormer_RoofL", (-0.18, -D * 0.28, z_r + 0.50), (0.44, 0.52, 0.06), M["badaguan_tile"], bevel=0.012, rotation=(0, math.radians(-38), 0), parent=bg)
    box_obj("BG_Dormer_RoofR", ( 0.18, -D * 0.28, z_r + 0.50), (0.44, 0.52, 0.06), M["badaguan_tile"], bevel=0.012, rotation=(0, math.radians( 38), 0), parent=bg)

    # Iconic Badaguan Hexagonal Corner Witch-Hat Turret on Front-Right Roof Corner!
    cyl_obj("BG_Turret_Base", ( 0.78, -0.34, z_r + 0.18), 0.26, 0.44, M["badaguan_mustard"], vertices=8, smooth=False, parent=bg)
    cyl_obj("BG_Turret_Trim", ( 0.78, -0.34, z_r + 0.41), 0.29, 0.05, M["badaguan_cream"], vertices=8, smooth=False, parent=bg)
    cyl_obj("BG_Turret_Cone", ( 0.78, -0.34, z_r + 0.74), 0.34, 0.62, M["badaguan_tile"], vertices=8, radius2=0.025, smooth=False, parent=bg)
    cyl_obj("BG_Turret_Spire", (0.78, -0.34, z_r + 1.12), 0.014, 0.20, M["huilan_ridge_gold"], vertices=10, parent=bg)
    sphere_obj("BG_Turret_Orb", (0.78, -0.34, z_r + 1.18), 0.032, M["huilan_ridge_gold"], subdivisions=2, parent=bg)
    # Cozy Chimney on Left Roof
    box_obj("BG_Chimney", (-0.72, 0.18, z_r + 0.56), (0.18, 0.18, 0.44), M["badaguan_tile"], bevel=0.012, parent=bg)
    box_obj("BG_Chimney_Cap", (-0.72, 0.18, z_r + 0.79), (0.23, 0.23, 0.045), M["badaguan_cream"], bevel=0.008, parent=bg)

    # 4. Crisp CoreText Signs (sign_box!)
    sign_box("Sign_QD_Main", (0.0, -D / 2.0 - 0.07, H_g + 0.10), (1.32, 0.07, 0.34), M["qd_main_sign"], M["huilan_ridge_gold"], face_axis="y", parent=bg)
    sign_box("Sign_QD_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.02, H_g + 0.44), (0.28, 0.08, 0.72), M["qd_vert_sign"], M["huilan_ridge_gold"], face_axis="y", parent=bg)
    for bz in (H_g + 0.24, H_g + 0.64):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.02, bz), (0.14, 0.036, 0.036), M["badaguan_timber"], bevel=0.005, parent=bg)
    sign_box("Sign_QD_Side", (W / 2.0 + 0.045, 0.06, H_g + 0.04), (0.07, 0.70, 0.25), M["qd_side_sign"], M["badaguan_cream"], face_axis="x", parent=bg)

    # 5. Back Elevation 360° Craft (Windows, Timber Back Door, AC Units & 栈桥海 Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"BG_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.032, 0.36), M["window_lit_soft"], bevel=0.006, parent=bg)
        box_obj(f"BG_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.03, z_u - 0.15), (0.36, 0.055, 0.034), M["badaguan_cream"], bevel=0.006, parent=bg)
    box_obj("BG_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.38, 0.042, 0.58), M["badaguan_timber"], bevel=0.008, parent=bg)
    sign_box("Sign_QD_Back", (0.0, D / 2.0 + 0.06, 0.78), (0.72, 0.065, 0.25), M["qd_back_sign"], M["badaguan_cream"], face_axis="y", parent=bg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"BG_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=bg)
        cyl_obj(f"BG_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=bg)

    # 6. 4 Swaying Coastal Beer-House Lanterns (Anim_Lantern_0..3) strictly inside y >= -0.96
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.16, H_g - 0.10), parent=bg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.064, 0.064, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.034, 0.020, M["huilan_ridge_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.030, 0.020, M["huilan_ridge_gold"], vertices=10, parent=lg)

    return bg


# ---------------------------------------------------------------------------
# Qingdao Street DNA: Coastal Navy-White Shelter (RIGHT), 'QD' Totem & Pines
# ---------------------------------------------------------------------------
def build_qingdao_street_features(root, M):
    fg = make_empty("Qingdao_Street_Features", parent=root)

    # 1. Coastal Navy-White Bus Shelter on RIGHT sidewalk (3.44, 1.08)
    shg = make_empty("Coastal_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["coastal_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["badaguan_navy"], vertices=12, parent=shg)
    # Sleek arched coastal wave roof in navy + crisp white trim
    box_obj("Shelter_RoofMain", (0.0, -0.02, 0.90), (1.44, 0.62, 0.055), M["badaguan_navy"], bevel=0.018, rotation=(math.radians(8), 0, 0), parent=shg)
    box_obj("Shelter_RoofTrim", (0.0,  0.26, 0.92), (1.46, 0.06, 0.045), M["badaguan_cream"], bevel=0.010, parent=shg)
    box_obj("Shelter_RoofAccent", (0.0, -0.02, 0.94), (1.36, 0.14, 0.032), M["metro_cobalt"], bevel=0.008, parent=shg)
    # Transit Map Lightbox
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["badaguan_navy"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Timber Coastal Bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["badaguan_cream"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["badaguan_navy"], bevel=0.005, parent=shg)

    # 2. Qingdao Metro Ocean-Blue 'QD' Totem
    mg = make_empty("Qingdao_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metro_cobalt"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["badaguan_cream"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked at x=3.56, y=-0.92 facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["badaguan_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["metro_cobalt"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Coastal Layered Pine Trees + Cherry-Red Blossom Accent Tree!
    pine_mats = [M["pine_dark"], M["pine_mid"], M["pine_light"]]
    cherry_mats = [M["foliage_green"], M["foliage_light"]]
    build_tree_generic("Tree_QD_Pine_FrontLeft", (-2.55, -3.35, 0.0), 1.02, M["tree_bark"], pine_mats, M, fg, seed=531, style="pine")
    build_tree_generic("Tree_QD_Pine_BackLeft",  (-3.36, -0.15, 0.0), 0.96, M["tree_bark"], pine_mats, M, fg, seed=532, style="pine")
    build_tree_generic("Tree_QD_Cherry_Right",   ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], cherry_mats, M, fg, bloom_mat=M["cherry_red"], seed=533, style="round")
    return fg


def build_qingdao_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_qingdao_textures()
    M = create_qingdao_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=5320, bush_accent_mat=M["cherry_red"])
    build_haitian_and_maywind(root, M)
    build_zhanqiao_huilan(root, M)
    build_badaguan_beerhouse(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["metro_cobalt"],
        portal_accent_mat=M["metro_cobalt"],
        flower_mats=[M["cherry_red"], M["cherry_pink"], M["badaguan_cream"]],
        seed=5321,
    )
    build_qingdao_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["badaguan_navy"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Qingdao Classic Emerald-Green & Silver Taxi + Coastal Cobalt-White Shuttle
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_emerald"],   M["taxi_silver"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["shuttle_cobalt"], M["car_white"],   M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.08, 1.98, 5.85), loc2=(1.60, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="qingdao",
        opts=opts,
        sky_top="#6ab2eb",
        sky_mid="#cde6fa",
        sky_bot="#f4efe5",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_qingdao_diorama()
