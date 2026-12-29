"""Dongguan (东莞) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Minying International Trade Center T2 (民盈国贸中心T2主塔, 423m) — sleek tapering crystalline
                blue-silver glass supertall (z = 0..5.48) with bold diagonal diamond structural setbacks, warm
                golden-limestone & glass podium, vertical steel mullions, lit office bands & glowing cyan/gold/magenta
                crystalline crown LEDs
  - Back-Right: Humen Pearl River Suspension Bridge Tower (虎门大桥主塔) — iconic white-and-crimson twin-leg
                H-frame concrete bridge tower (z = 0..3.46, y_max <= 2.45) spanning a shimmering strip of
                Lingdingyang turquoise water with sweeping catenary suspension cables, vertical hangers & deck
  - Front-Ctr:  Lingnan Roast Goose & Rice Noodle Arcade (东莞烧鹅濑粉骑楼) — cream & sage-green Lingnan qilou
                shophouse with arched colonnade, warm glowing roast-goose kitchen window, sidewalk rice-noodle
                dining tables (y >= -1.12), crisp CoreText signs (东莞烧鹅/濑粉老铺/莞城/松山湖), 360° back facade
                & 4 swaying crimson silk lanterns
  - Elevated:   Dongguan Rail Transit crimson-red stripe elevated train + lychee-red viaduct planters
  - Street:     Dongguan Rail crimson '东轨' emblem totem, modern red-silver bus shelter on RIGHT sidewalk (3.44, 1.08),
                lush Lingnan lychee & banyan trees with red fruit accents, sky-blue & white Dongguan EV taxi,
                and green-white Dongguan bus mini-van

Outputs:
  models/dongguan.blend, models/dongguan.glb, models/dongguan_preview.png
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
    extruded_rounded_poly,
    rounded_rect_points,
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
# Procedural Textures & Native CoreText Dongguan Signage
# ---------------------------------------------------------------------------
def generate_dongguan_textures():
    textures = generate_common_textures(seed=769, sidewalk_tint=(0.81, 0.80, 0.78))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 东莞烧鹅
    textures["dg_main_sign"] = make_cjk_sign_image(
        "Tex_DG_Main_Sign",
        "东莞烧鹅",
        bg_hex="#8f1822",
        fg_hex="#ffe68a",
        border_hex="#ebae34",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 濑粉老铺
    textures["dg_vert_sign"] = make_cjk_sign_image(
        "Tex_DG_Vert_Sign",
        "濑粉老铺",
        bg_hex="#145946",
        fg_hex="#fff0b5",
        border_hex="#e6b84c",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    # 3. Side Street Plaque facing Road B (Mat_Neon_Pink): 莞城
    textures["dg_side_sign"] = make_cjk_sign_image(
        "Tex_DG_Side_Sign",
        "莞城",
        bg_hex="#b52432",
        fg_hex="#fff4d6",
        border_hex="#ff8c69",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Cyan): 松山湖
    textures["dg_back_sign"] = make_cjk_sign_image(
        "Tex_DG_Back_Sign",
        "松山湖",
        bg_hex="#0e3b5c",
        fg_hex="#7cf2ff",
        border_hex="#3ed4e8",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 5. Dongguan Rail Transit Crimson Emblem Totem (Mat_Metro_Logo): 东轨
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_DG_Metro",
        "东轨",
        bg_hex="#cc1c2c",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_dongguan_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c47846", soil_dark_hex="#634c42", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Replace base glass/steel materials cleanly (remove first so Blender keeps exact contract names!)
    for k in ("pa_glass", "bamboo_glass", "pa_steel"):
        bpy.data.materials.remove(M[k])
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#2c6896"),
        roughness=0.12,
        metallic=0.30,
        specular=0.84,
        coat=0.60,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#4a8ab5"),
        roughness=0.14,
        metallic=0.28,
        specular=0.82,
        coat=0.56,
    )
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#edf2f8"),
        roughness=0.24,
        metallic=0.62,
        specular=0.72,
    )

    M.update({
        # Minying T2 Podium & Warm Gold Stone
        "dg_gold_stone": make_mat("Mat_DG_Gold_Stone", hex_col("#dfc48e"), roughness=0.52, specular=0.28),
        "dg_champagne": make_mat("Mat_DG_Champagne", hex_col("#e6c46e"), roughness=0.26, metallic=0.68, specular=0.72),

        # Humen Bridge & Lingdingyang Pearl River Water
        "dg_bridge_white": make_mat("Mat_DG_Bridge_White", hex_col("#f2f4f7"), roughness=0.46, specular=0.26),
        "dg_bridge_red": make_mat("Mat_DG_Bridge_Red", hex_col("#d12432"), roughness=0.34, coat=0.38),
        "dg_bridge_cable": make_mat("Mat_DG_Bridge_Cable", hex_col("#c8d0dc"), roughness=0.30, metallic=0.65),
        "dg_water": make_mat("Mat_DG_Water", hex_col("#1e9aa8"), roughness=0.10, metallic=0.12, specular=0.86, coat=0.72),
        "dg_water_foam": make_mat("Mat_DG_Water_Foam", hex_col("#d6f5f7"), roughness=0.32),
        "dg_seawall": make_mat("Mat_DG_Seawall", hex_col("#b8bcc4"), roughness=0.70),

        # Lingnan Roast Goose Qilou Palette (Cream + Sage Green + Roast Goose Amber)
        "dg_cream": make_mat("Mat_DG_Cream", hex_col("#f5ebd6"), roughness=0.58, specular=0.20),
        "dg_sage": make_mat("Mat_DG_Sage", hex_col("#6ea88e"), roughness=0.56, specular=0.22),
        "dg_sage_dark": make_mat("Mat_DG_Sage_Dark", hex_col("#2c6b58"), roughness=0.48),
        "dg_tile_grey": make_mat("Mat_DG_Tile_Grey", hex_col("#49525e"), roughness=0.60),
        "dg_wood": make_mat("Mat_DG_Wood", hex_col("#6e361e"), roughness=0.54),
        "dg_goose_amber": make_mat("Mat_DG_Goose_Amber", hex_col("#b8561c"), roughness=0.32, coat=0.45),
        "dg_bowl_white": make_mat("Mat_DG_Bowl_White", hex_col("#f8f8f5"), roughness=0.28, coat=0.35),
        "dg_gold_trim": make_mat("Mat_DG_Gold_Trim", hex_col("#ebb842"), roughness=0.30, metallic=0.55),

        # Signs (WebGL contract names!)
        "dg_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#8f1822"), roughness=0.24, emission_strength=em_sign, image=textures["dg_main_sign"], image_emission=True),
        "dg_vert_sign": make_mat("Mat_PA_Sign", hex_col("#145946"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["dg_vert_sign"], image_emission=True),
        "dg_side_sign": make_mat("Mat_Neon_Pink", hex_col("#b52432"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["dg_side_sign"], image_emission=True),
        "dg_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#0e3b5c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["dg_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#cc1c2c"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Dongguan Transit & Vehicles
        "dg_rail_crimson": make_mat("Mat_DG_Rail_Crimson", hex_col("#cc1c2c"), roughness=0.24, metallic=0.20, coat=0.48),
        "dg_taxi_sky": make_mat("Mat_DG_Taxi_Sky", hex_col("#2ba8e6"), roughness=0.22, coat=0.58),
        "dg_bus_green": make_mat("Mat_DG_Bus_Green", hex_col("#249e58"), roughness=0.24, coat=0.52),

        # Lingnan Lychee (荔枝) & Banyan Foliage
        "dg_lychee_red": make_mat("Mat_DG_Lychee_Red", hex_col("#e02836"), roughness=0.42),
        "dg_lychee_coral": make_mat("Mat_DG_Lychee_Coral", hex_col("#f25c42"), roughness=0.46),
        "dg_banyan_deep": make_mat("Mat_DG_Banyan_Deep", hex_col("#236b32"), roughness=0.64),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Minying International Trade Center T2 (民盈国贸中心T2主塔, 423m)
# ---------------------------------------------------------------------------
def _chamfer_oct_pts(hw, ch):
    """Chamfered square (8-point octagonal crystalline footprint) centered at origin."""
    a = hw
    b = hw - ch
    return [
        (-b, -a), ( b, -a),
        ( a, -b), ( a,  b),
        ( b,  a), (-b,  a),
        (-a,  b), (-a, -b),
    ]


def build_minying_t2_tower(root, M):
    # Centered at (-2.36, 1.08, 0.0), podium 1.54 x 1.54 -> y_max = 1.85 <= 2.45 (generous viaduct clearance!)
    mg = make_empty("Landmark_Minying_T2", location=(-2.36, 1.08, 0.0), parent=root)

    # 1. Warm Golden-Limestone & Glass Commercial Podium (z = 0.0 .. 0.62)
    box_obj("MY_Plinth_Base",   (0.0, 0.0, 0.07), (1.56, 1.56, 0.14), M["dg_seawall"], bevel=0.018, parent=mg)
    box_obj("MY_Podium_Core",   (0.0, 0.0, 0.34), (1.42, 1.42, 0.44), M["dg_gold_stone"], bevel=0.020, parent=mg)
    box_obj("MY_Podium_Crown",  (0.0, 0.0, 0.58), (1.48, 1.48, 0.065), M["dg_champagne"], bevel=0.014, parent=mg)
    # Glowing podium glass bays on all 4 facades
    for s_i, (loc, dims) in enumerate((
        ((0.0, -0.715, 0.34), (0.98, 0.032, 0.34)),
        ((0.0,  0.715, 0.34), (0.98, 0.032, 0.34)),
        (( 0.715, 0.0, 0.34), (0.032, 0.98, 0.34)),
        ((-0.715, 0.0, 0.34), (0.032, 0.98, 0.34)),
    )):
        box_obj(f"MY_PodGlass_{s_i}", loc, dims, M["podium_glass"], bevel=0.006, parent=mg)
    # Golden podium entrance fins
    for fx in (-0.34, 0.0, 0.34):
        box_obj(f"MY_PodFinF_{fx:.2f}", (fx, -0.732, 0.34), (0.042, 0.045, 0.36), M["dg_champagne"], bevel=0.006, parent=mg)
        box_obj(f"MY_PodFinR_{fx:.2f}", (0.732, fx, 0.34), (0.045, 0.042, 0.36), M["dg_champagne"], bevel=0.006, parent=mg)
    # Subtle golden LED collar around podium top
    pod_led = rounded_rect_points(-0.75, -0.75, 0.75, 0.75, 0.06, 0.06, 0.06, 0.06, arc_steps=3)
    tube_curve("MY_Pod_LED", [(x, y, 0.615) for (x, y) in pod_led] + [(pod_led[0][0], pod_led[0][1], 0.615)], 0.014, M["cbd_led_gold"], parent=mg, bevel_res=2)

    # 2. Tapering Crystalline Glass Shaft with Diagonal Diamond Setbacks (z = 0.58 .. 4.78)
    #    4 sculpted crystalline tiers tapering smoothly with dramatic diagonal setbacks & faceted chamfers!
    tiers = [
        # (z0, z1, hw0, hw1, ch0, ch1)
        (0.58, 1.72, 0.60, 0.56, 0.14, 0.16),
        (1.70, 2.86, 0.54, 0.49, 0.16, 0.18),
        (2.84, 3.92, 0.47, 0.41, 0.17, 0.18),
        (3.90, 4.76, 0.39, 0.31, 0.16, 0.15),
    ]
    for ti, (z0, z1, hw0, hw1, ch0, ch1) in enumerate(tiers):
        bm = bmesh.new()
        p_bot = _chamfer_oct_pts(hw0, ch0)
        p_top = _chamfer_oct_pts(hw1, ch1)
        vb = [bm.verts.new((x, y, z0)) for (x, y) in p_bot]
        vt = [bm.verts.new((x, y, z1)) for (x, y) in p_top]
        bm.verts.ensure_lookup_table()
        bm.faces.new(list(reversed(vb)))
        bm.faces.new(vt)
        for k in range(8):
            k2 = (k + 1) % 8
            bm.faces.new([vb[k], vb[k2], vt[k2], vt[k]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        create_mesh_object(f"MY_Shaft_T{ti}", bm, M["pa_glass"], parent=mg, smooth=False)

        # Crystalline steel corner spine ribs along all 8 chamfer vertices
        for k in range(8):
            pb = (p_bot[k][0] * 1.015, p_bot[k][1] * 1.015, z0)
            pt = (p_top[k][0] * 1.015, p_top[k][1] * 1.015, z1)
            tube_curve(f"MY_CornerRib_T{ti}_{k}", [pb, pt], 0.017, M["pa_steel"], parent=mg, bevel_res=2)

        # Diagonal diamond X-bracing across the 4 main faces & chamfered facets!
        for k in range(0, 8, 2):
            k2 = (k + 1) % 8
            a0 = (p_bot[k][0] * 1.022, p_bot[k][1] * 1.022, z0)
            b0 = (p_bot[k2][0] * 1.022, p_bot[k2][1] * 1.022, z0)
            a1 = (p_top[k][0] * 1.022, p_top[k][1] * 1.022, z1)
            b1 = (p_top[k2][0] * 1.022, p_top[k2][1] * 1.022, z1)
            tube_curve(f"MY_DiagA_T{ti}_{k}", [a0, b1], 0.014, M["pa_steel"], parent=mg, bevel_res=2)
            tube_curve(f"MY_DiagB_T{ti}_{k}", [b0, a1], 0.014, M["pa_steel"], parent=mg, bevel_res=2)
            # Mid vertical silver fin bisecting each main facade
            m0 = ((a0[0] + b0[0]) * 0.5, (a0[1] + b0[1]) * 0.5, z0)
            m1 = ((a1[0] + b1[0]) * 0.5, (a1[1] + b1[1]) * 0.5, z1)
            tube_curve(f"MY_MidFin_T{ti}_{k}", [m0, m1], 0.013, M["pa_steel"], parent=mg, bevel_res=2)

        # Setback sky-terrace silver ledge + glowing cyan/gold LED belt at each tier transition!
        ring_pts = [(x * 1.035, y * 1.035, z1) for (x, y) in p_top]
        ring_pts.append(ring_pts[0])
        tube_curve(f"MY_SetbackLedge_{ti}", ring_pts, 0.024, M["pa_steel"], parent=mg, bevel_res=3)
        led_mat = M["cbd_led_cyan"] if ti % 2 == 0 else M["cbd_led_gold"]
        led_pts = [(x * 1.042, y * 1.042, z1 + 0.022) for (x, y) in p_top]
        led_pts.append(led_pts[0])
        tube_curve(f"MY_SetbackLED_{ti}", led_pts, 0.016, led_mat, parent=mg, bevel_res=2)

        # Contrasting crystalline chamfered corner glass inlays (Mat_Bamboo_Glass!)
        for k in (1, 3, 5, 7):
            k2 = (k + 1) % 8
            mx = 0.25 * (p_bot[k][0] + p_bot[k2][0] + p_top[k][0] + p_top[k2][0]) * 1.01
            my = 0.25 * (p_bot[k][1] + p_bot[k2][1] + p_top[k][1] + p_top[k2][1]) * 1.01
            ang = math.atan2(p_bot[k2][1] - p_bot[k][1], p_bot[k2][0] - p_bot[k][0])
            w_ch = math.hypot(p_top[k2][0] - p_top[k][0], p_top[k2][1] - p_top[k][1]) * 0.85
            box_obj(f"MY_ChamferGl_T{ti}_{k}", (mx, my, 0.5 * (z0 + z1)), (w_ch, 0.018, (z1 - z0) * 0.86), M["bamboo_glass"], bevel=0.004, rotation=(0, 0, ang), parent=mg)

    # 3. Lit Office Window Bands across all 4 tiers (recessed cleanly inside mullions!)
    rng = random.Random(7691)
    for ti, (z0, z1, hw0, hw1, ch0, ch1) in enumerate(tiers):
        n_rows = 4 if ti < 3 else 3
        for ri in range(n_rows):
            f = (ri + 0.5) / n_rows
            zw = z0 + f * (z1 - z0)
            hw = hw0 + f * (hw1 - hw0)
            ch = ch0 + f * (ch1 - ch0)
            span = (hw - ch) * 0.72
            for face_i, (fx, fy, rot_z) in enumerate((
                (0.0, -(hw + 0.003), 0.0),
                (0.0,  (hw + 0.003), 0.0),
                ( (hw + 0.003), 0.0, math.pi / 2.0),
                (-(hw + 0.003), 0.0, math.pi / 2.0),
            )):
                for seg_i, s_off in enumerate((-0.48, 0.48)):
                    if rng.random() < 0.64:
                        wmat = M["window_lit_warm"] if (ti + ri + seg_i) % 2 == 0 else M["window_lit_soft"]
                        if face_i < 2:
                            loc = (s_off * span, fy, zw)
                        else:
                            loc = (fx, s_off * span, zw)
                        box_obj(f"MY_Win_T{ti}_{ri}_{face_i}_{seg_i}", loc, (span * 0.72, 0.012, 0.072), wmat, bevel=0.002, rotation=(0, 0, rot_z), parent=mg)

    # 4. Sculpted Crystalline Crown Facets & Glowing Sky Spire (z = 4.74 .. 5.48)!
    bm_c = bmesh.new()
    p_c0 = _chamfer_oct_pts(0.31, 0.14)
    p_c1 = _chamfer_oct_pts(0.19, 0.09)
    vc0 = [bm_c.verts.new((x, y, 4.74)) for (x, y) in p_c0]
    vc1 = [bm_c.verts.new((x, y, 5.26)) for (x, y) in p_c1]
    bm_c.verts.ensure_lookup_table()
    bm_c.faces.new(list(reversed(vc0)))
    bm_c.faces.new(vc1)
    for k in range(8):
        k2 = (k + 1) % 8
        bm_c.faces.new([vc0[k], vc0[k2], vc1[k2], vc1[k]])
    bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
    create_mesh_object("MY_Crown_Prism", bm_c, M["bamboo_glass"], parent=mg, smooth=False)

    # Dramatic diagonal crown parapet & glowing cyan / gold / magenta LED crown outline!
    for k in range(8):
        lmat = M["cbd_led_cyan"] if k % 3 == 0 else (M["cbd_led_gold"] if k % 3 == 1 else M["cbd_led_magenta"])
        tube_curve(f"MY_CrownRib_{k}", [(p_c0[k][0] * 1.03, p_c0[k][1] * 1.03, 4.74), (p_c1[k][0] * 1.05, p_c1[k][1] * 1.05, 5.30)], 0.018, lmat, parent=mg, bevel_res=2)
    top_crown_pts = [(x * 1.05, y * 1.05, 5.29) for (x, y) in p_c1]
    top_crown_pts.append(top_crown_pts[0])
    tube_curve("MY_Crown_TopRing", top_crown_pts, 0.022, M["bamboo_crown"], parent=mg, bevel_res=3)
    # Crystalline apex spire needle
    cyl_obj("MY_Apex_Base", (0.0, 0.0, 5.33), 0.065, 0.14, M["pa_steel"], vertices=8, radius2=0.028, parent=mg)
    cyl_obj("MY_Apex_Tip",  (0.0, 0.0, 5.44), 0.024, 0.14, M["cbd_led_gold"], vertices=8, radius2=0.006, parent=mg)
    sphere_obj("MY_Apex_Beacon", (0.0, 0.0, 5.51), 0.024, M["bamboo_crown"], subdivisions=2, parent=mg)

    return mg


# ---------------------------------------------------------------------------
# Landmark #2: Humen Pearl River Suspension Bridge Tower (虎门大桥主塔)
# ---------------------------------------------------------------------------
def build_humen_bridge_tower(root, M):
    # Centered at (0.34, 1.50, 0.0), basin 1.52 x 1.32 -> y_max = 2.16 <= 2.45 (generous viaduct & qilou clearance!)
    hg = make_empty("Landmark_Humen_Bridge", location=(0.34, 1.50, 0.0), parent=root)

    # 1. Lingdingyang Pearl River Turquoise Water Strip & Granite Embankment Frame
    box_obj("HM_Seawall_Frame", (0.0, 0.0, 0.06), (1.58, 1.34, 0.12), M["dg_seawall"], bevel=0.018, parent=hg)
    box_obj("HM_Water_Basin",   (0.0, 0.0, 0.095), (1.44, 1.18, 0.07), M["dg_water"], bevel=0.006, parent=hg)
    # Subtle glistening Pearl River current wake strips
    for wi, (wx, wy, wl) in enumerate(((-0.34, -0.30, 0.34), (0.30, -0.18, 0.42), (-0.18, 0.24, 0.38), (0.36, 0.32, 0.28))):
        box_obj(f"HM_Wake_{wi}", (wx, wy, 0.132), (wl, 0.028, 0.008), M["dg_water_foam"], bevel=0.003, parent=hg)

    # Concrete submerged pier caps rising from the turquoise channel
    for side, ly in ((-1.0, -0.34), (1.0, 0.34)):
        box_obj(f"HM_PierFoot_{side:.0f}", (0.0, ly, 0.18), (0.34, 0.28, 0.22), M["viaduct_concrete"], bevel=0.016, parent=hg)
        box_obj(f"HM_PierCap_{side:.0f}",  (0.0, ly, 0.31), (0.28, 0.24, 0.08), M["dg_bridge_white"], bevel=0.012, parent=hg)

    # 2. Iconic White-and-Crimson Twin-Leg H-Frame Concrete Bridge Tower (z = 0.32 .. 3.44)!
    #    Legs lean gently inward from y = ±0.34 at base to y = ±0.26 at top like the real Humen Bridge pylon!
    leg_z0, leg_z1 = 0.32, 3.38
    for side, tag in ((-1.0, "Front"), (1.0, "Back")):
        y_b = side * 0.34
        y_t = side * 0.25
        # Sculpted tapered quadrilateral tower leg via bmesh
        bm = bmesh.new()
        w0x, w0y = 0.11, 0.095
        w1x, w1y = 0.075, 0.070
        vb = [
            bm.verts.new((-w0x, y_b - w0y, leg_z0)),
            bm.verts.new(( w0x, y_b - w0y, leg_z0)),
            bm.verts.new(( w0x, y_b + w0y, leg_z0)),
            bm.verts.new((-w0x, y_b + w0y, leg_z0)),
        ]
        vt = [
            bm.verts.new((-w1x, y_t - w1y, leg_z1)),
            bm.verts.new(( w1x, y_t - w1y, leg_z1)),
            bm.verts.new(( w1x, y_t + w1y, leg_z1)),
            bm.verts.new((-w1x, y_t + w1y, leg_z1)),
        ]
        bm.verts.ensure_lookup_table()
        bm.faces.new(list(reversed(vb)))
        bm.faces.new(vt)
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new([vb[k], vb[k2], vt[k2], vt[k]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        create_mesh_object(f"HM_Leg_{tag}", bm, M["dg_bridge_white"], parent=hg, smooth=False)

        # Bold crimson vertical accent inlay ribs up outer face of each leg
        p_rib0 = (0.0, y_b + side * (w0y + 0.008), leg_z0 + 0.10)
        p_rib1 = (0.0, y_t + side * (w1y + 0.008), leg_z1 - 0.06)
        tube_curve(f"HM_LegCrimson_{tag}", [p_rib0, p_rib1], 0.018, M["dg_bridge_red"], parent=hg, bevel_res=2)

        # Cable Saddle Crown Cap & Crimson Aviation Finial on top of each tower leg!
        box_obj(f"HM_SaddleBase_{tag}", (0.0, y_t, leg_z1 + 0.04), (0.18, 0.16, 0.09), M["dg_bridge_red"], bevel=0.014, parent=hg)
        box_obj(f"HM_SaddleTop_{tag}",  (0.0, y_t, leg_z1 + 0.10), (0.14, 0.12, 0.05), M["dg_bridge_white"], bevel=0.010, parent=hg)
        sphere_obj(f"HM_Beacon_{tag}",  (0.0, y_t, leg_z1 + 0.15), 0.026, M["cbd_led_gold"], subdivisions=2, parent=hg)

    # 3 Bold H-Frame Portal Cross-Beams (Lower Deck Support, Mid Strut, Upper Iconic Crimson Arch-Beam!)
    cross_specs = [
        ("Low",  0.94, 0.66, 0.15, 0.12, M["dg_bridge_white"], M["dg_bridge_red"]),
        ("Mid",  2.06, 0.58, 0.14, 0.13, M["dg_bridge_white"], M["dg_bridge_red"]),
        ("Top",  3.16, 0.52, 0.15, 0.15, M["dg_bridge_red"],   M["dg_gold_trim"]),
    ]
    for tag, cz, span_y, sx, sz, bmat, smat in cross_specs:
        box_obj(f"HM_Beam_{tag}",       (0.0, 0.0, cz), (sx, span_y, sz), bmat, bevel=0.014, parent=hg)
        box_obj(f"HM_BeamAccent_{tag}", (0.0, 0.0, cz), (sx + 0.016, span_y * 0.78, sz * 0.36), smat, bevel=0.006, parent=hg)
    # Glowing bridge-portal night accent strips
    box_obj("HM_Portal_LEDC", (0.0, 0.0, 3.24), (0.16, 0.44, 0.024), M["cbd_led_cyan"], bevel=0.004, parent=hg)
    box_obj("HM_Portal_LEDM", (0.0, 0.0, 2.13), (0.15, 0.50, 0.022), M["cbd_led_magenta"], bevel=0.004, parent=hg)

    # 3. Tiny Elevated Steel Suspension Bridge Deck Spanning East-West Across the Water (z = 1.04)
    deck_len = 1.50
    deck_w = 0.46
    deck_z = 1.04
    # End concrete abutments anchoring the bridge deck into the seawall
    for sx_end in (-0.72, 0.72):
        box_obj(f"HM_Abutment_{sx_end:.2f}", (sx_end, 0.0, 0.54), (0.16, 0.56, 0.96), M["viaduct_concrete"], bevel=0.016, parent=hg)
        box_obj(f"HM_AbutCap_{sx_end:.2f}",  (sx_end, 0.0, 1.02), (0.20, 0.60, 0.08), M["dg_bridge_white"], bevel=0.012, parent=hg)
    # Steel box-girder bridge deck + asphalt road + crisp dashed lane paint + silver guardrails
    box_obj("HM_Deck_Girder", (0.0, 0.0, deck_z - 0.025), (deck_len, deck_w, 0.085), M["pa_steel"], bevel=0.012, parent=hg)
    box_obj("HM_Deck_Trim",   (0.0, 0.0, deck_z - 0.025), (deck_len + 0.01, deck_w + 0.02, 0.028), M["dg_bridge_red"], bevel=0.005, parent=hg)
    box_obj("HM_Deck_Road",   (0.0, 0.0, deck_z + 0.022), (deck_len - 0.04, deck_w - 0.08, 0.016), M["road"], bevel=0.003, parent=hg)
    for di in range(5):
        dx = -0.52 + di * 0.26
        box_obj(f"HM_Deck_Dash_{di}", (dx, 0.0, deck_z + 0.032), (0.12, 0.022, 0.006), M["road_paint"], bevel=0.001, parent=hg)
    for ry in (-deck_w / 2.0 + 0.02, deck_w / 2.0 - 0.02):
        box_obj(f"HM_Deck_Rail_{ry:.2f}", (0.0, ry, deck_z + 0.065), (deck_len, 0.018, 0.055), M["guardrail_white"], bevel=0.004, parent=hg)
        # Sleek glass wind fairing strip along bridge deck (uses Mat_Bamboo_Glass!)
        box_obj(f"HM_Deck_Glass_{ry:.2f}", (0.0, ry * 0.94, deck_z + 0.060), (deck_len * 0.72, 0.012, 0.042), M["bamboo_glass"], bevel=0.003, parent=hg)

    # 4. Sweeping Steel Catenary Suspension Cables & Vertical Hangers!
    #    Curve smoothly from each tower saddle (x=0, y=±0.25, z=3.40) down to abutments (x=±0.73, y=±0.24, z=1.10)!
    for side, tag in ((-1.0, "F"), (1.0, "B")):
        y_sad = side * 0.25
        y_end = side * 0.23
        for dir_x, sfx in ((-1.0, "L"), (1.0, "R")):
            pts = []
            n_seg = 12
            for k in range(n_seg + 1):
                t = k / n_seg
                cx = dir_x * (0.73 * t)
                cy = y_sad + (y_end - y_sad) * t
                # Classic graceful suspension catenary curve (steep near tower, curving smoothly to deck)
                cz = 1.10 + (3.40 - 1.10) * ((1.0 - t) ** 1.85)
                pts.append((cx, cy, cz))
            tube_curve(f"HM_MainCable_{tag}_{sfx}", pts, 0.017, M["dg_bridge_cable"], parent=hg, bevel_res=3)
            # Subtle glowing night cable-tracer LED dots along main cable
            for hi in (2, 4, 6, 8, 10):
                px, py, pz = pts[hi]
                # Vertical steel suspender hanger cable down to bridge deck!
                tube_curve(
                    f"HM_Hanger_{tag}_{sfx}_{hi}",
                    [(px, py, pz), (px, py, deck_z + 0.04)],
                    0.007,
                    M["pa_steel"],
                    parent=hg,
                    bevel_res=2,
                )

    return hg


# ---------------------------------------------------------------------------
# Hero Street Building: Lingnan Roast Goose & Rice Noodle Arcade (东莞烧鹅濑粉骑楼)
# ---------------------------------------------------------------------------
def build_dongguan_qilou(root, M):
    # Centered at (-0.34, -0.20, 0.0), W = 2.08, D = 1.08 -> front wall y = -0.74, back wall y = +0.34
    # All awnings, dining tables & lanterns strictly inside y >= -1.12 (road curb at y = -1.18)!
    qg = make_empty("Hero_Dongguan_Qilou", location=(-0.34, -0.20, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.90

    # 1. Ground Floor: Arched Lingnan Colonnade + Warm Roast Goose Showcase Kitchen!
    box_obj("DG_Ground_Core", (0.0, 0.14, H_g / 2.0), (W - 0.14, D - 0.28, H_g), M["dg_cream"], bevel=0.018, parent=qg)
    # Warm glowing roast-goose window & open dining doorway
    box_obj("DG_Kitchen_WinL", (-0.48, -0.27, 0.41), (0.64, 0.045, 0.52), M["shop_interior"], bevel=0.008, parent=qg)
    box_obj("DG_Kitchen_WinR", ( 0.48, -0.27, 0.41), (0.64, 0.045, 0.52), M["podium_glass"], bevel=0.008, parent=qg)
    box_obj("DG_Shop_Door",    ( 0.00, -0.28, 0.36), (0.28, 0.045, 0.62), M["dg_wood"], bevel=0.008, parent=qg)
    box_obj("DG_Shop_DoorGl",  ( 0.00, -0.295, 0.40), (0.20, 0.025, 0.44), M["shop_interior"], bevel=0.004, parent=qg)
    # Signature hanging golden-brown roast goose silhouettes inside the glowing left showcase window!
    for gi, gx in enumerate((-0.62, -0.48, -0.34)):
        cyl_obj(f"DG_GooseHook_{gi}", (gx, -0.305, 0.58), 0.006, 0.07, M["metal_dark"], vertices=6, parent=qg)
        sphere_obj(f"DG_RoastGoose_{gi}", (gx, -0.305, 0.49), (0.036, 0.028, 0.058), M["dg_goose_amber"], subdivisions=2, parent=qg)

    # 4 Front Lingnan Sage & Cream Arcade Pillars + Arched Spandrel Beam
    for idx, px in enumerate((-0.92, -0.31, 0.31, 0.92)):
        box_obj(f"DG_Pillar_{idx}",     (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["dg_sage"], bevel=0.014, parent=qg)
        box_obj(f"DG_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.07), (0.18, 0.18, 0.14), M["dg_cream"], bevel=0.012, parent=qg)
        box_obj(f"DG_PillarCap_{idx}",  (px, -D / 2.0 + 0.08, H_g - 0.05), (0.18, 0.18, 0.08), M["dg_cream"], bevel=0.010, parent=qg)
    box_obj("DG_Arcade_Beam", (0.0, -D / 2.0 + 0.08, H_g - 0.06), (W, 0.18, 0.11), M["dg_sage_dark"], bevel=0.012, parent=qg)
    # Sculpted curved arch spandrel trims across the 3 arcade bays
    for bi, bx in enumerate((-0.615, 0.0, 0.615)):
        for side_s in (-1.0, 1.0):
            box_obj(
                f"DG_ArchBracket_{bi}_{side_s:.0f}",
                (bx + side_s * 0.20, -D / 2.0 + 0.08, H_g - 0.14),
                (0.12, 0.12, 0.10),
                M["dg_cream"],
                bevel=0.020,
                rotation=(0.0, side_s * math.radians(28), 0.0),
                parent=qg,
            )

    # Striped Sage & Cream Lingnan Awning (outer edge y_local = -0.74 -> y_world = -0.94 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["dg_sage_dark"] if si % 2 == 0 else M["dg_cream"]
        box_obj(f"DG_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.10), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=qg)

    # Outdoor Sidewalk Dining Tables with Dongguan Rice Noodle Bowls (烧鹅濑粉) — strictly y_world = -0.88 >= -1.12!
    for idx, tx in enumerate((-0.62, 0.44)):
        ty = -D / 2.0 - 0.14  # y_local = -0.68 -> y_world = -0.88
        cyl_obj(f"DG_TableTop_{idx}", (tx, ty, 0.195), 0.105, 0.022, M["dg_cream"], vertices=16, parent=qg)
        cyl_obj(f"DG_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["dg_wood"], vertices=10, parent=qg)
        # Steaming porcelain bowl of Lai Fen rice noodles + side dish of roast goose!
        cyl_obj(f"DG_NoodleBowl_{idx}", (tx - 0.032, ty - 0.01, 0.222), 0.036, 0.034, M["dg_bowl_white"], vertices=14, radius2=0.042, parent=qg)
        cyl_obj(f"DG_GoosePlate_{idx}", (tx + 0.038, ty + 0.012, 0.214), 0.034, 0.014, M["dg_goose_amber"], vertices=14, parent=qg)
        for dx, smat in ((-0.132, M["stool_red"]), (0.132, M["dg_sage"])):
            cyl_obj(f"DG_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=qg)

    # 2. Second Floor: Warm Cream & Sage Lingnan Plaster + Arched Heritage Windows
    z_u = H_g + H_u / 2.0
    box_obj("DG_Upper_Body",  (0.0, 0.0, z_u), (W, D, H_u), M["dg_cream"], bevel=0.022, parent=qg)
    box_obj("DG_Mid_Cornice", (0.0, 0.0, H_g + 0.025), (W + 0.09, D + 0.09, 0.075), M["dg_sage"], bevel=0.015, parent=qg)
    box_obj("DG_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.025), (W + 0.11, D + 0.11, 0.085), M["dg_sage"], bevel=0.016, parent=qg)

    # Vertical sage-green pilasters dividing 3 front bays
    for px in (-1.00, -0.34, 0.34, 1.00):
        box_obj(f"DG_Pilaster_{px:.2f}", (px, -D / 2.0 - 0.01, z_u), (0.085, 0.048, H_u), M["dg_sage"], bevel=0.010, parent=qg)

    # 3 Warm Glowing Lingnan Windows with Wood Shutters & Carved Balcony Railings
    for bi, bx in enumerate((-0.67, 0.0, 0.67)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"DG_WinFrame_{bi}", (bx, -D / 2.0 - 0.012, z_u + 0.04), (0.44, 0.042, 0.54), M["dg_wood"], bevel=0.008, parent=qg)
        box_obj(f"DG_WinGlass_{bi}", (bx, -D / 2.0 - 0.024, z_u + 0.04), (0.34, 0.022, 0.44), wmat, bevel=0.004, parent=qg)
        # Decorative sage louvered shutters flanking each window
        for side_s in (-1.0, 1.0):
            box_obj(f"DG_Shutter_{bi}_{side_s:.0f}", (bx + side_s * 0.24, -D / 2.0 - 0.022, z_u + 0.04), (0.055, 0.024, 0.46), M["dg_sage_dark"], bevel=0.005, parent=qg)
        box_obj(f"DG_WinMullV_{bi}", (bx, -D / 2.0 - 0.032, z_u + 0.04), (0.020, 0.014, 0.44), M["dg_wood"], bevel=0.002, parent=qg)
        box_obj(f"DG_WinMullH_{bi}", (bx, -D / 2.0 - 0.032, z_u + 0.08), (0.34, 0.014, 0.020), M["dg_wood"], bevel=0.002, parent=qg)
        box_obj(f"DG_BalcSill_{bi}", (bx, -D / 2.0 - 0.045, z_u - 0.26), (0.48, 0.08, 0.045), M["dg_sage"], bevel=0.008, parent=qg)

    # Right Side Elevation (facing Road B): Heritage Window + Ground Showcase
    box_obj("DG_SideWinF", (W / 2.0 + 0.01, 0.06, z_u + 0.04), (0.042, 0.46, 0.52), M["dg_wood"], bevel=0.008, parent=qg)
    box_obj("DG_SideWinG", (W / 2.0 + 0.022, 0.06, z_u + 0.04), (0.022, 0.36, 0.42), M["window_lit_warm"], bevel=0.004, parent=qg)
    box_obj("DG_SideGround", (W / 2.0 - 0.05, 0.14, 0.40), (0.04, 0.44, 0.46), M["podium_glass"], bevel=0.008, parent=qg)

    # 3. Lingnan Stepped Baroque Qilou Pediment + Grey-Tile Roof!
    z_r = H_g + H_u + 0.065
    box_obj("DG_Roof_Deck",  (0.0, 0.04, z_r + 0.11), (W - 0.08, D - 0.12, 0.22), M["dg_tile_grey"], bevel=0.028, parent=qg)
    box_obj("DG_Roof_Ridge", (0.0, 0.04, z_r + 0.24), (W - 0.14, 0.14, 0.08), M["dg_sage_dark"], bevel=0.016, parent=qg)
    box_obj("DG_Ped_Low",    (0.0, -D / 2.0 + 0.04, z_r + 0.10), (W + 0.02, 0.10, 0.18), M["dg_sage"], bevel=0.014, parent=qg)
    box_obj("DG_Ped_Mid",    (0.0, -D / 2.0 + 0.04, z_r + 0.24), (1.14, 0.11, 0.15), M["dg_cream"], bevel=0.014, parent=qg)
    box_obj("DG_Ped_Top",    (0.0, -D / 2.0 + 0.04, z_r + 0.35), (0.56, 0.12, 0.11), M["dg_sage_dark"], bevel=0.014, parent=qg)
    sphere_obj("DG_Ped_Orb", (0.0, -D / 2.0 + 0.04, z_r + 0.45), 0.058, M["dg_gold_trim"], subdivisions=2, parent=qg)
    for fx in (-0.95, 0.95):
        box_obj(f"DG_ParapetPost_{fx:.2f}", (fx, -D / 2.0 + 0.04, z_r + 0.23), (0.13, 0.13, 0.13), M["dg_cream"], bevel=0.012, parent=qg)

    # 4. Crisp Non-Mirrored CoreText Chinese Signs (sign_box!)
    # (a) Main Fascia: 东莞烧鹅
    sign_box("Sign_DG_Main", (0.0, -D / 2.0 - 0.06, H_g + 0.03), (1.18, 0.07, 0.34), M["dg_main_sign"], M["dg_gold_trim"], face_axis="y", parent=qg)
    # (b) Left Projecting Vertical Sign: 濑粉老铺
    sign_box("Sign_DG_Vert", (-W / 2.0 - 0.18, -D / 2.0 + 0.04, H_g + 0.46), (0.28, 0.08, 0.72), M["dg_vert_sign"], M["dg_gold_trim"], face_axis="y", parent=qg)
    for bz in (H_g + 0.24, H_g + 0.68):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.01, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["dg_wood"], bevel=0.005, parent=qg)
    # (c) Right Side Plaque facing Road B: 莞城
    sign_box("Sign_DG_Side", (W / 2.0 + 0.045, 0.12, H_g + 0.03), (0.07, 0.60, 0.25), M["dg_side_sign"], M["dg_gold_trim"], face_axis="x", parent=qg)

    # 5. Complete 360° Back Elevation (Windows, Door, AC Units & 松山湖 Plaque!)
    for bx in (-0.62, 0.0, 0.62):
        box_obj(f"DG_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=qg)
        box_obj(f"DG_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.36, 0.06, 0.036), M["dg_sage"], bevel=0.006, parent=qg)
    box_obj("DG_Back_Door",     (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["dg_wood"], bevel=0.008, parent=qg)
    box_obj("DG_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["dg_cream"], bevel=0.006, parent=qg)
    sign_box("Sign_DG_Back", (0.24, D / 2.0 + 0.06, 0.80), (0.64, 0.065, 0.25), M["dg_back_sign"], M["dg_cream"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.68, 0.68)):
        box_obj(f"DG_Back_AC_{idx}",    (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"DG_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. Four Swaying Crimson Silk Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.80, -0.27, 0.27, 0.80)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["dg_gold_trim"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["dg_gold_trim"], vertices=10, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Dongguan Street DNA: Right-Side Shelter, '东轨' Totem, Vending & Lychee Trees
# ---------------------------------------------------------------------------
def build_dongguan_street_features(root, M):
    fg = make_empty("Dongguan_Street_Features", parent=root)

    # 1. Modern Red-Silver Dongguan Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    #    (WebGL contract: shelterSide = "right")
    shg = make_empty("DG_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.010, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["metal_dark"], vertices=12, parent=shg)
    box_obj("Shelter_Canopy",  (0.0, -0.01, 0.89), (1.42, 0.60, 0.055), M["pa_steel"], bevel=0.016, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_RedBand", (0.0,  0.26, 0.88), (1.42, 0.06, 0.072), M["dg_rail_crimson"], bevel=0.010, parent=shg)
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["dg_rail_crimson"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat",   (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["metal_light"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Dongguan Rail Transit Crimson '东轨' Emblem Totem at (-2.12, -0.94)
    mg = make_empty("DG_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["pa_steel"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["dg_rail_crimson"], face_axis="y", parent=mg)

    # 3. Lingnan Herbal Tea & Cold Drink Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["dg_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["dg_rail_crimson"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Lingnan Lychee & Banyan Trees with Crimson Lychee Fruit Accents (clear of pedestrians & lamps!)
    canopy_mats = [M["dg_banyan_deep"], M["foliage_green"], M["foliage_light"]]
    build_tree_generic("Tree_Lychee_Boulevard",  (-2.55, -3.35, 0.0), 0.96, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["dg_lychee_red"],   seed=7691, style="round")
    build_tree_generic("Tree_Banyan_BackPlaza",  (-3.36, -0.15, 0.0), 0.94, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["dg_lychee_coral"], seed=7692, style="round")
    build_tree_generic("Tree_Lychee_RightFront", ( 3.44, -3.32, 0.0), 0.78, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["dg_lychee_red"],   seed=7693, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_dongguan_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_dongguan_textures()
    M = create_dongguan_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=769, bush_accent_mat=M["dg_lychee_red"])
    build_minying_t2_tower(root, M)
    build_humen_bridge_tower(root, M)
    build_dongguan_qilou(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["dg_rail_crimson"],
        portal_accent_mat=M["dg_rail_crimson"],
        flower_mats=[M["dg_lychee_red"], M["dg_lychee_coral"], M["dg_gold_trim"]],
        seed=770,
    )
    build_dongguan_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["dg_sage_dark"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Dongguan Signature Vehicles:
    #   - Sky-Blue & White Dongguan EV Taxi
    #   - Green & White Dongguan Bus Mini-Van
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["dg_taxi_sky"],  M["car_white"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["dg_bus_green"], M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.00, 5.95), loc2=(1.60, 2.55, 4.55))

    setup_studio_and_export(
        root,
        city_slug="dongguan",
        opts=opts,
        sky_top="#76b4ea",
        sky_mid="#cee6f8",
        sky_bot="#f3eee4",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_dongguan_diorama()
