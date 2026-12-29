"""Zhengzhou (郑州) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Greenland Plaza "Big Corn" Tower (郑东新区千玺广场「大玉米」) — unmistakable golden-
                champagne cylindrical ribbed supertall (z = 0..5.18) with horizontal Songyue louvers,
                vertical flutes & glowing golden-cyan lantern crown
  - Back-Right: Erqi Memorial Twin-Spire Pagoda Clock Tower (二七纪念塔) — twin linked octagonal
                pagoda towers with stacked jade-green glazed upturned Chinese roofs, white body walls,
                crisp glowing round clock faces on the upper gallery & bright crimson star finial
  - Front-Ctr:  Central Plains Old Huimian Noodle House (中原老烩面馆) — Henan grey-brick & warm
                ochre-beam courtyard facade with terracotta eaves, steaming Huimian noodle bowls on
                sidewalk tables, 4 swaying lanterns & crisp CoreText signs
                (郑州烩面 / 二七塔 / 郑东新 / 中原味)
  - Elevated:   Zhengzhou Metro white + vibrant imperial-red Line 1 stripe train + golden ginkgo planters
  - Street:     Zhengzhou Classic Emerald-Green & Yellow Taxi + imperial-red shuttle, crimson 'ZZ'
                Metro totem, Central-Plains eave bus shelter on LEFT sidewalk (-2.38, -3.26),
                Golden Paulownia / Autumn Ginkgo trees (中原梧桐与银杏), golden loess earth base

Outputs:
  models/zhengzhou.blend, models/zhengzhou.glb, models/zhengzhou_preview.png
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


def generate_zhengzhou_textures():
    textures = generate_common_textures(seed=3710, sidewalk_tint=(0.82, 0.80, 0.76))

    textures["zz_main_sign"] = make_cjk_sign_image(
        "Tex_ZZ_Main_Sign",
        "郑州烩面",
        bg_hex="#691c18",
        fg_hex="#ffe682",
        border_hex="#e6b03c",
        width=576,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["zz_vert_sign"] = make_cjk_sign_image(
        "Tex_ZZ_Vert_Sign",
        "二七塔",
        bg_hex="#145c44",
        fg_hex="#fff2d0",
        border_hex="#e6b83e",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    textures["zz_side_sign"] = make_cjk_sign_image(
        "Tex_ZZ_Side_Sign",
        "郑东新",
        bg_hex="#183054",
        fg_hex="#ffe278",
        border_hex="#6cc2e6",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    textures["zz_back_sign"] = make_cjk_sign_image(
        "Tex_ZZ_Back_Sign",
        "中原味",
        bg_hex="#6e2920",
        fg_hex="#fff0cf",
        border_hex="#e3a844",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_ZZ_Metro_Logo",
        "ZZ",
        bg_hex="#cc1d24",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_zhengzhou_materials(textures, night_mode=False):
    M = create_base_materials(
        textures,
        soil_mid_hex="#cf9e52",
        soil_dark_hex="#6e543a",
        night_mode=night_mode,
    )
    em_sign = 2.6 if night_mode else 0.18

    M.update({
        # Big Corn Tower (Golden Champagne Louvers & Flutes)
        "corn_gold": make_mat("Mat_ZZ_Corn_Gold", hex_col("#e8be66"), roughness=0.28, metallic=0.58, coat=0.35),
        "corn_cream": make_mat("Mat_ZZ_Corn_Cream", hex_col("#f5e8cc"), roughness=0.36, metallic=0.28),
        "plaza_stone": make_mat("Mat_ZZ_Plaza_Stone", hex_col("#dcd5c7"), roughness=0.72),

        # Erqi Memorial Tower (Crisp White Body, Jade-Green Glazed Tile Roofs, Crimson Star)
        "erqi_white": make_mat("Mat_ZZ_Erqi_White", hex_col("#f4f2eb"), roughness=0.56),
        "erqi_jade": make_mat("Mat_ZZ_Erqi_JadeTile", hex_col("#168c5e"), roughness=0.22, metallic=0.20, coat=0.68),
        "erqi_ridge": make_mat("Mat_ZZ_Erqi_Ridge", hex_col("#24ad78"), roughness=0.26, metallic=0.25),
        "erqi_star": make_mat("Mat_ZZ_Erqi_RedStar", hex_col("#eb1e24"), roughness=0.24, emission_color=hex_col("#ff2e2e"), emission_strength=2.6 if night_mode else 0.35),

        # Central Plains Old Huimian Noodle House (Henan Grey-Brick, Ochre Timber & Terracotta Roof)
        "henan_brick": make_mat("Mat_ZZ_GreyBrick", hex_col("#7e8287"), roughness=0.78),
        "henan_brick_light": make_mat("Mat_ZZ_GreyBrick_Lt", hex_col("#a8acb0"), roughness=0.74),
        "henan_ochre": make_mat("Mat_ZZ_OchreWood", hex_col("#8f4324"), roughness=0.52),
        "henan_beam_gold": make_mat("Mat_ZZ_Beam_Gold", hex_col("#d99c38"), roughness=0.40),
        "henan_terracotta": make_mat("Mat_ZZ_Terracotta", hex_col("#545b64"), roughness=0.54),
        "bowl_white": make_mat("Mat_ZZ_Bowl_White", hex_col("#f5f5f2"), roughness=0.24, coat=0.55),
        "broth_gold": make_mat("Mat_ZZ_Broth_Gold", hex_col("#f0d8a8"), roughness=0.32),

        # Signs (WebGL contract names!)
        "zz_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#691c18"), roughness=0.26, emission_strength=em_sign, image=textures["zz_main_sign"], image_emission=True),
        "zz_vert_sign": make_mat("Mat_PA_Sign", hex_col("#145c44"), roughness=0.26, emission_strength=em_sign, image=textures["zz_vert_sign"], image_emission=True),
        "zz_side_sign": make_mat("Mat_Neon_Pink", hex_col("#183054"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["zz_side_sign"], image_emission=True),
        "zz_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#6e2920"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["zz_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#cc1d24"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "metro_red": make_mat("Mat_ZZ_Metro_Red", hex_col("#cc1d24"), roughness=0.24, metallic=0.20, coat=0.52),
        "taxi_emerald": make_mat("Mat_ZZ_Taxi_Emerald", hex_col("#168f56"), roughness=0.24, coat=0.56),
        "taxi_yellow": make_mat("Mat_ZZ_Taxi_Yellow", hex_col("#f2c629"), roughness=0.26, coat=0.52),
        "shuttle_red": make_mat("Mat_ZZ_Shuttle_Red", hex_col("#c9242b"), roughness=0.26, coat=0.48),

        # Golden Paulownia / Autumn Ginkgo Trees (中原梧桐与银杏)
        "ginkgo_gold": make_mat("Mat_ZZ_Ginkgo_Gold", hex_col("#f2bc2e"), roughness=0.52),
        "ginkgo_amber": make_mat("Mat_ZZ_Ginkgo_Amber", hex_col("#e89a24"), roughness=0.54),
        "ginkgo_lemon": make_mat("Mat_ZZ_Ginkgo_Lemon", hex_col("#fae05c"), roughness=0.50),
        "peony_crimson": make_mat("Mat_ZZ_Peony_Red", hex_col("#d9324e"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Greenland Plaza "Big Corn" Tower (郑东新区千玺广场「大玉米」)
# ---------------------------------------------------------------------------
def build_big_corn_tower(root, M):
    bg = make_empty("Landmark_Big_Corn", location=(-2.34, 1.24, 0.0), parent=root)

    # 1. Ruyi Lake Circular CBD Podium Plinth (r = 0.90 => y_max = 2.14, well clear of viaduct)
    cyl_obj("BC_Plaza_Base",   (0.0, 0.0, 0.07), 0.92, 0.14, M["plaza_stone"], vertices=32, bevel=0.015, parent=bg)
    cyl_obj("BC_Podium_Glass", (0.0, 0.0, 0.25), 0.80, 0.26, M["podium_glass"], vertices=32, bevel=0.012, parent=bg)
    cyl_obj("BC_Podium_Cap",   (0.0, 0.0, 0.40), 0.84, 0.06, M["corn_gold"], vertices=32, bevel=0.010, parent=bg)
    cyl_obj("BC_Podium_LED",   (0.0, 0.0, 0.435), 0.85, 0.022, M["cbd_led_gold"], vertices=32, parent=bg)

    # 2. Parabolic-Tapered Cylindrical Glass Core inspired by Songyue Pagoda (z = 0.40..4.84)
    z0, z1 = 0.40, 4.84
    n_rings = 18
    n_pts = 24

    def corn_radius(f):
        # Iconic "Big Corn" gentle parabolic silhouette: fuller lower-mid barrel tapering smoothly to top!
        return 0.62 * (1.0 + 0.065 * math.sin(f * math.pi * 0.85) - 0.34 * (f ** 1.45))

    bm = bmesh.new()
    rings_v = []
    for ri in range(n_rings + 1):
        f = ri / n_rings
        z = z0 + f * (z1 - z0)
        r = corn_radius(f)
        v_r = []
        for k in range(n_pts):
            a = (k / n_pts) * 2.0 * math.pi
            v_r.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
        rings_v.append(v_r)
    bm.verts.ensure_lookup_table()
    for ri in range(n_rings):
        for k in range(n_pts):
            k2 = (k + 1) % n_pts
            bm.faces.new([rings_v[ri][k], rings_v[ri][k2], rings_v[ri + 1][k2], rings_v[ri + 1][k]])
    bm.faces.new(list(reversed(rings_v[0])))
    bm.faces.new(rings_v[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("BC_Glass_Core", bm, M["pa_glass"], parent=bg, smooth=True)

    # 3. 16 Vertical Golden-Champagne Architectural Flutes following the Parabolic Curve!
    for k in range(16):
        a = (k / 16.0) * 2.0 * math.pi
        pts = []
        for ri in range(n_rings + 1):
            f = ri / n_rings
            z = z0 + f * (z1 - z0)
            r = corn_radius(f) * 1.028
            pts.append((math.cos(a) * r, math.sin(a) * r, z))
        mat_f = M["corn_gold"] if k % 2 == 0 else M["corn_cream"]
        tube_curve(f"BC_Flute_{k}", pts, 0.017, mat_f, parent=bg, bevel_res=2)

    # 4. 16 Horizontal Golden-White Songyue Louver Rings + Warm "Corn-Kernel" Illuminated Windows!
    rng = random.Random(371)
    for li in range(1, 17):
        f = li / 17.0
        z = z0 + f * (z1 - z0)
        r = corn_radius(f) * 1.036
        ring_pts = [(math.cos((k / 24.0) * 2 * math.pi) * r, math.sin((k / 24.0) * 2 * math.pi) * r, z) for k in range(25)]
        rmat = M["corn_gold"] if li % 2 == 0 else M["corn_cream"]
        tube_curve(f"BC_Louver_{li}", ring_pts, 0.022, rmat, parent=bg, bevel_res=2)

        # Signature golden-cyan LED night light-show rings every 4th band
        if li in (4, 8, 12, 16):
            led_pts = [(p[0] * 1.015, p[1] * 1.015, p[2] + 0.024) for p in ring_pts]
            tube_curve(f"BC_LEDRing_{li}", led_pts, 0.018, M["cbd_led_gold"] if li != 12 else M["cbd_led_cyan"], parent=bg, bevel_res=2)

        # Warm glowing golden-amber window kernels tucked between flutes
        zw = z - 0.12
        rw = corn_radius(max(0.0, f - 0.03)) * 1.005
        for wi in range(0, 16, 2):
            if rng.random() < 0.72:
                a = ((wi + 0.5) / 16.0) * 2.0 * math.pi
                wmat = M["window_lit_warm"] if (li + wi) % 2 == 0 else M["window_lit_soft"]
                box_obj(
                    f"BC_Win_{li}_{wi}",
                    (math.cos(a) * rw, math.sin(a) * rw, zw),
                    (0.14, 0.024, 0.11),
                    wmat,
                    bevel=0.004,
                    rotation=(0, 0, a + math.pi / 2.0),
                    parent=bg,
                )

    # 5. Glowing Golden-Cyan Lantern Crown & Spire (z = 4.82..5.46)
    r_top = corn_radius(1.0)
    cyl_obj("BC_Crown_Lantern", (0.0, 0.0, 4.98), r_top * 0.94, 0.34, M["bamboo_crown"], vertices=24, radius2=r_top * 0.64, parent=bg)
    # Crown golden dome ribs
    for k in range(8):
        a = (k / 8.0) * 2.0 * math.pi
        pts = [
            (math.cos(a) * r_top * 0.98, math.sin(a) * r_top * 0.98, 4.82),
            (math.cos(a) * r_top * 0.76, math.sin(a) * r_top * 0.76, 5.10),
            (math.cos(a) * 0.06, math.sin(a) * 0.06, 5.26),
        ]
        tube_curve(f"BC_CrownRib_{k}", pts, 0.016, M["corn_gold"], parent=bg, bevel_res=2)
    cyl_obj("BC_Crown_Ring", (0.0, 0.0, 5.15), r_top * 0.66, 0.035, M["cbd_led_gold"], vertices=24, parent=bg)
    cyl_obj("BC_Spire", (0.0, 0.0, 5.36), 0.026, 0.36, M["corn_gold"], vertices=12, radius2=0.006, parent=bg)
    sphere_obj("BC_Beacon", (0.0, 0.0, 5.56), 0.035, M["cbd_led_gold"], subdivisions=2, parent=bg)

    return bg


# ---------------------------------------------------------------------------
# Landmark #2: Erqi Memorial Twin-Spire Pagoda Clock Tower (二七纪念塔)
# ---------------------------------------------------------------------------
def _erqi_oct_eave(name, cx, cy, z_eave, z_peak, r_eave, r_top, mat, parent, flare=0.048):
    bm = bmesh.new()
    n = 8
    r_mid = r_eave * 0.60 + r_top * 0.40
    z_mid = z_eave * 0.58 + z_peak * 0.42 - 0.024
    v_b, v_m, v_t = [], [], []
    for k in range(n):
        a = (k / n) * 2.0 * math.pi + math.pi / 8.0
        ca, sa = math.cos(a), math.sin(a)
        v_b.append(bm.verts.new((cx + ca * (r_eave + flare), cy + sa * (r_eave + flare), z_eave + 0.028)))
        v_m.append(bm.verts.new((cx + ca * r_mid, cy + sa * r_mid, z_mid)))
        v_t.append(bm.verts.new((cx + ca * r_top, cy + sa * r_top, z_peak)))
    bm.verts.ensure_lookup_table()
    for k in range(n):
        k2 = (k + 1) % n
        bm.faces.new([v_b[k], v_b[k2], v_m[k2], v_m[k]])
        bm.faces.new([v_m[k], v_m[k2], v_t[k2], v_t[k]])
    bm.faces.new(list(reversed(v_b)))
    bm.faces.new(v_t)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_erqi_tower(root, M):
    # Centered at (0.24, 1.46): plinth depth 1.48 => y_max = 2.20 <= 2.42!
    eg = make_empty("Landmark_Erqi_Tower", location=(0.24, 1.46, 0.0), parent=root)

    # 1. Erqi Square Ceremonial White-Granite Plinth + Front Steps
    box_obj("EQ_Plinth_Low",  (0.0, 0.0, 0.14), (1.68, 1.44, 0.28), M["plaza_stone"], bevel=0.020, parent=eg)
    box_obj("EQ_Plinth_Base", (0.0, 0.0, 0.36), (1.38, 1.06, 0.20), M["erqi_white"], bevel=0.016, parent=eg)
    # Entrance archway & grand front ceremonial steps
    box_obj("EQ_Entry_Door",  (0.0, -0.535, 0.36), (0.34, 0.04, 0.24), M["henan_ochre"], bevel=0.006, parent=eg)
    for si in range(3):
        box_obj(f"EQ_Step_{si}", (0.0, -0.60 - si * 0.075, 0.22 - si * 0.075), (0.56, 0.09, 0.08), M["plaza_stone"], bevel=0.006, parent=eg)

    # 2. Twin Linked Octagonal Pagoda Shafts (x_local = -0.32 & +0.32) with Stacked Jade-Green Upturned Eaves!
    # Unmistakable twin-spire Erqi silhouette: 4 main stacked pagoda tiers + tall clock belfry tier!
    z_cur = 0.46
    tier_h = 0.42
    for ti in range(4):
        br = 0.33 - ti * 0.014
        er = br + 0.14
        # Central linking gallery wall joining the two twin spires
        box_obj(f"EQ_Bridge_{ti}", (0.0, 0.0, z_cur + tier_h * 0.5), (0.64, br * 1.42, tier_h), M["erqi_white"], bevel=0.010, parent=eg)
        # Warm lit vertical gallery slit windows on front & back of bridge
        for sy in (-1.0, 1.0):
            box_obj(f"EQ_BridgeWin_{ti}_{sy:.0f}", (0.0, sy * (br * 0.72 + 0.006), z_cur + tier_h * 0.5), (0.14, 0.024, tier_h * 0.56), M["window_lit_warm"], bevel=0.004, parent=eg)

        # Twin Octagonal Bodies & Jade-Green Glazed Pagoda Roof Eaves!
        for sx in (-0.32, 0.32):
            cyl_obj(f"EQ_Body_{ti}_{sx:.2f}", (sx, 0.0, z_cur + tier_h * 0.5), br, tier_h, M["erqi_white"], vertices=8, rotation=(0, 0, math.pi / 8.0), smooth=False, parent=eg)
            # Warm lit pagoda windows around outer faces
            for ang_deg in (-90, 90, 0 if sx > 0 else 180):
                ar = math.radians(ang_deg)
                box_obj(
                    f"EQ_Win_{ti}_{sx:.2f}_{ang_deg}",
                    (sx + math.cos(ar) * (br * 0.94), math.sin(ar) * (br * 0.94), z_cur + tier_h * 0.50),
                    (0.11, 0.024, tier_h * 0.54),
                    M["window_lit_warm"],
                    bevel=0.004,
                    rotation=(0, 0, ar + math.pi / 2.0),
                    parent=eg,
                )
            _erqi_oct_eave(f"EQ_Eave_{ti}_{sx:.2f}", sx, 0.0, z_cur + tier_h - 0.02, z_cur + tier_h + 0.14, er, br * 0.98, M["erqi_jade"], eg, flare=0.045)

        # Connecting jade-green roof bridge between twin eaves
        box_obj(f"EQ_EaveBridge_{ti}", (0.0, 0.0, z_cur + tier_h + 0.045), (0.64, er * 1.48, 0.095), M["erqi_jade"], bevel=0.012, parent=eg)
        if ti in (1, 3):
            box_obj(f"EQ_LED_{ti}", (0.0, -er * 0.74, z_cur + tier_h - 0.01), (0.96, 0.022, 0.022), M["cbd_led_gold"], bevel=0.004, parent=eg)
        z_cur += tier_h + 0.07

    # 3. Upper Clock Belfry Gallery (z = 2.42..3.00) with CRISP GLOWING ROUND CLOCK FACES!
    z_clk = z_cur
    h_clk = 0.56
    box_obj("EQ_Clock_Bridge", (0.0, 0.0, z_clk + h_clk * 0.5), (0.58, 0.42, h_clk), M["erqi_white"], bevel=0.010, parent=eg)
    for sx in (-0.30, 0.30):
        cyl_obj(f"EQ_Clock_Body_{sx:.2f}", (sx, 0.0, z_clk + h_clk * 0.5), 0.27, h_clk, M["erqi_white"], vertices=8, rotation=(0, 0, math.pi / 8.0), smooth=False, parent=eg)

    # Crisp Round Glowing Clocks on Front (-Y), Back (+Y), Right (+X), and Left (-X)!
    clock_specs = [
        ("F", ( 0.0, -0.255, z_clk + 0.30), (math.radians(90), 0, 0), 0.19),
        ("B", ( 0.0,  0.255, z_clk + 0.30), (math.radians(90), 0, 0), 0.19),
        ("R", ( 0.565, 0.0,  z_clk + 0.30), (0, math.radians(90), 0), 0.17),
        ("L", (-0.565, 0.0,  z_clk + 0.30), (0, math.radians(90), 0), 0.17),
    ]
    for tag, loc, rot, rad in clock_specs:
        # Golden outer clock rim
        cyl_obj(f"EQ_ClockRim_{tag}",  loc, rad + 0.026, 0.036, M["corn_gold"], vertices=24, rotation=rot, parent=eg)
        # Bright glowing white-cream clock dial
        cyl_obj(f"EQ_ClockFace_{tag}", loc, rad, 0.044, M["window_lit_soft"], vertices=24, rotation=rot, parent=eg)
        # Crisp dark clock hands meeting cleanly at center pin (classic 10:10 V-shape!)
        cx, cy, cz = loc
        if tag in ("F", "B"):
            off = -0.026 if tag == "F" else 0.026
            box_obj(f"EQ_HandH_{tag}", (cx - 0.038, cy + off, cz + 0.026), (0.095, 0.014, 0.022), M["metal_dark"], bevel=0.002, rotation=(0, math.radians( 35), 0), parent=eg)
            box_obj(f"EQ_HandM_{tag}", (cx + 0.044, cy + off, cz + 0.038), (0.125, 0.014, 0.018), M["metal_dark"], bevel=0.002, rotation=(0, math.radians(-40), 0), parent=eg)
            sphere_obj(f"EQ_ClockPin_{tag}", (cx, cy + off, cz), 0.020, M["erqi_star"], subdivisions=1, parent=eg)
        else:
            off = 0.026 if tag == "R" else -0.026
            box_obj(f"EQ_HandH_{tag}", (cx + off, cy - 0.034, cz + 0.024), (0.014, 0.088, 0.020), M["metal_dark"], bevel=0.002, rotation=(math.radians(-35), 0, 0), parent=eg)
            box_obj(f"EQ_HandM_{tag}", (cx + off, cy + 0.040, cz + 0.036), (0.014, 0.115, 0.016), M["metal_dark"], bevel=0.002, rotation=(math.radians( 40), 0, 0), parent=eg)
            sphere_obj(f"EQ_ClockPin_{tag}", (cx + off, cy, cz), 0.018, M["erqi_star"], subdivisions=1, parent=eg)

    # 4. Steep Twin Upturned Jade-Green Pagoda Spire Roofs + Bright Crimson Red Star Finial!
    z_roof = z_clk + h_clk - 0.02
    for sx in (-0.30, 0.30):
        _erqi_oct_eave(f"EQ_TopRoof_{sx:.2f}", sx, 0.0, z_roof, z_roof + 0.56, 0.44, 0.06, M["erqi_jade"], eg, flare=0.065)
    # Central saddle ridge linking twin roofs & rising into the iconic Red Star pedestal
    box_obj("EQ_TopBridge", (0.0, 0.0, z_roof + 0.18), (0.60, 0.52, 0.14), M["erqi_jade"], bevel=0.016, parent=eg)
    cyl_obj("EQ_Star_Mast", (0.0, 0.0, z_roof + 0.56), 0.048, 0.52, M["erqi_white"], vertices=12, radius2=0.026, parent=eg)
    # Sculpted Bright Crimson 5-Pointed Star Finial (二七塔红五星!)
    bm = bmesh.new()
    star_pts = []
    for k in range(10):
        a = math.radians(90.0 + k * 36.0)
        r = 0.175 if k % 2 == 0 else 0.072
        star_pts.append((math.cos(a) * r, math.sin(a) * r))
    v_f = [bm.verts.new((x, -0.028, z_roof + 0.90 + z)) for (x, z) in star_pts]
    v_b = [bm.verts.new((x,  0.028, z_roof + 0.90 + z)) for (x, z) in star_pts]
    bm.verts.ensure_lookup_table()
    bm.faces.new(v_f)
    bm.faces.new(list(reversed(v_b)))
    for k in range(10):
        k2 = (k + 1) % 10
        bm.faces.new([v_f[k], v_f[k2], v_b[k2], v_b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("EQ_Red_Star", bm, M["erqi_star"], parent=eg, smooth=False)

    return eg


# ---------------------------------------------------------------------------
# Hero Street Building: Central Plains Old Huimian Noodle House (中原老烩面馆)
# ---------------------------------------------------------------------------
def build_zhengzhou_huimian_house(root, M):
    zg = make_empty("Hero_Zhengzhou_Huimian", location=(-0.34, -0.18, 0.0), parent=root)
    W, D = 2.16, 1.12
    H_g, H_u = 0.78, 0.86

    # 1. Ground Floor: Henan Grey-Brick Plinth & Warm Ochre-Beam Courtyard Storefront
    box_obj("ZZ_Stone_Base", (0.0, 0.0, 0.06), (W + 0.04, D + 0.04, 0.12), M["plaza_stone"], bevel=0.012, parent=zg)
    box_obj("ZZ_Ground_Core", (0.0, 0.08, H_g / 2.0 + 0.02), (W - 0.10, D - 0.18, H_g - 0.04), M["henan_brick"], bevel=0.018, parent=zg)
    box_obj("ZZ_Shop_Glow",   (0.0, -D / 2.0 + 0.09, 0.42), (W - 0.34, 0.05, 0.56), M["shop_interior"], bevel=0.008, parent=zg)

    # Warm ochre-lacquered Central Plains wooden storefront columns & carved beam
    for px in (-0.98, -0.34, 0.34, 0.98):
        cyl_obj(f"ZZ_ColG_{px:.2f}", (px, -D / 2.0 + 0.06, H_g / 2.0 + 0.02), 0.046, H_g - 0.04, M["henan_ochre"], vertices=12, parent=zg)
        cyl_obj(f"ZZ_ColBase_{px:.2f}", (px, -D / 2.0 + 0.06, 0.09), 0.066, 0.08, M["plaza_stone"], vertices=12, parent=zg)
    box_obj("ZZ_Front_Beam", (0.0, -D / 2.0 + 0.06, H_g - 0.06), (W + 0.04, 0.13, 0.12), M["henan_ochre"], bevel=0.012, parent=zg)
    box_obj("ZZ_Lower_Eave", (0.0, -D / 2.0 - 0.10, H_g - 0.01), (W + 0.18, 0.28, 0.046), M["henan_terracotta"], bevel=0.010, rotation=(math.radians(18), 0, 0), parent=zg)

    # Sidewalk Huimian Noodle Tables with Steaming White Ceramic Bowls (cleanly clear of Anim_Pedestrian_2!)
    for idx, tx in enumerate((-0.60, 0.46)):
        box_obj(f"ZZ_TableTop_{idx}", (tx, -D / 2.0 - 0.11, 0.20), (0.20, 0.18, 0.026), M["henan_ochre"], bevel=0.006, parent=zg)
        cyl_obj(f"ZZ_TableLeg_{idx}", (tx, -D / 2.0 - 0.11, 0.10), 0.020, 0.18, M["henan_ochre"], vertices=10, parent=zg)
        # Cute wide ceramic Huimian noodle bowl + golden-creamy mutton broth!
        cyl_obj(f"ZZ_Bowl_{idx}",  (tx, -D / 2.0 - 0.11, 0.232), 0.032, 0.036, M["bowl_white"], vertices=14, radius2=0.052, parent=zg)
        cyl_obj(f"ZZ_Broth_{idx}", (tx, -D / 2.0 - 0.11, 0.246), 0.046, 0.010, M["broth_gold"], vertices=14, parent=zg)
        for dx in (-0.12, 0.12):
            cyl_obj(f"ZZ_Stool_{idx}_{dx:.2f}", (tx + dx, -D / 2.0 - 0.11, 0.10), 0.036, 0.11, M["henan_ochre"], vertices=12, parent=zg)

    # 2. Second Floor: Henan Grey-Brick Courtyard Wall + Ochre Timber Trim & Warm Lattice Windows
    z_u = H_g + H_u / 2.0
    box_obj("ZZ_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["henan_brick"], bevel=0.018, parent=zg)
    box_obj("ZZ_Upper_Belt", (0.0, 0.0, H_g + 0.02), (W + 0.08, D + 0.08, 0.06), M["henan_brick_light"], bevel=0.010, parent=zg)
    for tx_v in (-1.02, -0.34, 0.34, 1.02):
        box_obj(f"ZZ_PilU_{tx_v:.2f}", (tx_v, -D / 2.0 - 0.008, z_u), (0.065, 0.038, H_u - 0.04), M["henan_ochre"], bevel=0.006, parent=zg)
    for bx in (-0.68, 0.0, 0.68):
        box_obj(f"ZZ_UWinFrame_{bx:.2f}", (bx, -D / 2.0 - 0.012, z_u + 0.04), (0.46, 0.042, 0.48), M["henan_ochre"], bevel=0.008, parent=zg)
        box_obj(f"ZZ_UWinGlow_{bx:.2f}",  (bx, -D / 2.0 - 0.024, z_u + 0.04), (0.36, 0.024, 0.38), M["window_lit_warm"], bevel=0.004, parent=zg)
        box_obj(f"ZZ_ULatH_{bx:.2f}",     (bx, -D / 2.0 - 0.034, z_u + 0.04), (0.36, 0.014, 0.020), M["henan_ochre"], bevel=0.002, parent=zg)
        box_obj(f"ZZ_USill_{bx:.2f}",     (bx, -D / 2.0 - 0.035, z_u - 0.21), (0.48, 0.065, 0.040), M["henan_brick_light"], bevel=0.006, parent=zg)

    # Side-Right Wall (facing Road B)
    box_obj("ZZ_SideWinU", (W / 2.0 + 0.01, 0.06, z_u + 0.04), (0.042, 0.46, 0.46), M["henan_ochre"], bevel=0.008, parent=zg)
    box_obj("ZZ_SideGlowU", (W / 2.0 + 0.024, 0.06, z_u + 0.04), (0.024, 0.36, 0.36), M["window_lit_soft"], bevel=0.004, parent=zg)
    box_obj("ZZ_SideGlowG", (W / 2.0 - 0.03, 0.08, 0.42), (0.04, 0.44, 0.44), M["shop_interior"], bevel=0.006, parent=zg)

    # 3. Sweeping Central-Plains Terracotta-Grey Tiled Courtyard Roof + Upturned Corner Eaves + Gold Ridge Finials
    z_r = H_g + H_u + 0.02
    box_obj("ZZ_Roof_Core",   (0.0, 0.0, z_r + 0.09), (W - 0.10, D - 0.26, 0.18), M["henan_brick_light"], bevel=0.010, parent=zg)
    box_obj("ZZ_Roof_Eave",   (0.0, 0.0, z_r + 0.01), (W + 0.26, D + 0.24, 0.052), M["henan_terracotta"], bevel=0.012, parent=zg)
    box_obj("ZZ_Roof_SlopeF", (0.0, -D * 0.27, z_r + 0.22), (W + 0.18, D * 0.68, 0.068), M["henan_terracotta"], bevel=0.014, rotation=(math.radians(24), 0, 0), parent=zg)
    box_obj("ZZ_Roof_SlopeB", (0.0,  D * 0.27, z_r + 0.22), (W + 0.18, D * 0.68, 0.068), M["henan_terracotta"], bevel=0.014, rotation=(math.radians(-24), 0, 0), parent=zg)
    box_obj("ZZ_Roof_Ridge",  (0.0, 0.0, z_r + 0.40), (W + 0.16, 0.10, 0.082), M["henan_beam_gold"], bevel=0.014, parent=zg)
    for sx in (-1.0, 1.0):
        box_obj(f"ZZ_RidgeEnd_{sx:.0f}", (sx * (W * 0.5 + 0.06), 0.0, z_r + 0.46), (0.10, 0.12, 0.12), M["henan_beam_gold"], bevel=0.012, parent=zg)
        for sy in (-1.0, 1.0):
            box_obj(
                f"ZZ_RoofTip_{sx:.0f}_{sy:.0f}",
                (sx * (W * 0.5 + 0.11), sy * (D * 0.5 + 0.09), z_r + 0.055),
                (0.15, 0.15, 0.044),
                M["henan_terracotta"],
                bevel=0.010,
                rotation=(math.radians(-sy * 20), math.radians(sx * 22), 0),
                parent=zg,
            )

    # 4. Crisp CoreText Signs (sign_box!)
    sign_box("Sign_ZZ_Main", (0.0, -D / 2.0 - 0.09, H_g + 0.12), (1.32, 0.07, 0.34), M["zz_main_sign"], M["henan_beam_gold"], face_axis="y", parent=zg)
    sign_box("Sign_ZZ_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.02, H_g + 0.42), (0.28, 0.08, 0.70), M["zz_vert_sign"], M["henan_beam_gold"], face_axis="y", parent=zg)
    for bz in (H_g + 0.22, H_g + 0.62):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.02, bz), (0.14, 0.036, 0.036), M["henan_ochre"], bevel=0.005, parent=zg)
    sign_box("Sign_ZZ_Side", (W / 2.0 + 0.05, 0.08, H_g + 0.06), (0.07, 0.70, 0.25), M["zz_side_sign"], M["henan_beam_gold"], face_axis="x", parent=zg)

    # 5. Back Elevation 360° Craft (Grey-Brick Windows, Timber Back Door, AC Units & 中原味 Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"ZZ_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.032, 0.36), M["window_lit_soft"], bevel=0.006, parent=zg)
        box_obj(f"ZZ_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.03, z_u - 0.15), (0.36, 0.055, 0.034), M["henan_ochre"], bevel=0.006, parent=zg)
    box_obj("ZZ_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.38, 0.042, 0.58), M["henan_ochre"], bevel=0.008, parent=zg)
    sign_box("Sign_ZZ_Back", (0.0, D / 2.0 + 0.06, 0.78), (0.72, 0.065, 0.25), M["zz_back_sign"], M["henan_beam_gold"], face_axis="y", parent=zg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"ZZ_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=zg)
        cyl_obj(f"ZZ_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=zg)

    # 6. 4 Swaying Central-Plains Red Lanterns (Anim_Lantern_0..3) strictly inside y >= -0.96
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.16, H_g - 0.08), parent=zg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.064, 0.064, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.034, 0.020, M["henan_beam_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.030, 0.020, M["henan_beam_gold"], vertices=10, parent=lg)

    return zg


# ---------------------------------------------------------------------------
# Zhengzhou Street DNA: Central-Plains Shelter (LEFT), 'ZZ' Totem & Golden Ginkgos
# ---------------------------------------------------------------------------
def build_zhengzhou_street_features(root, M):
    fg = make_empty("Zhengzhou_Street_Features", parent=root)

    # 1. Central-Plains Eave Bus Shelter on LEFT sidewalk (-2.38, -3.26) — clear of Greenbelt, Ped0 & Ped1!
    shg = make_empty("CentralPlains_Bus_Shelter", location=(-2.38, -3.26, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.12, 0.48, 0.04), M["plaza_stone"], bevel=0.01, parent=shg)
    for px in (-0.48, 0.48):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.16, 0.44), 0.028, 0.86, M["henan_ochre"], vertices=12, parent=shg)
    # Central-Plains upturned eave roof with ochre-gold ridge
    box_obj("Shelter_RoofF", (0.0,  0.09, 0.90), (1.24, 0.34, 0.050), M["henan_terracotta"], bevel=0.014, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.13, 0.90), (1.24, 0.34, 0.050), M["henan_terracotta"], bevel=0.014, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.02, 0.97), (1.26, 0.072, 0.052), M["henan_beam_gold"], bevel=0.012, parent=shg)
    # Transit Map Lightbox
    box_obj("Shelter_BackFrame", (0.0, -0.18, 0.46), (0.94, 0.065, 0.58), M["henan_ochre"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.142, 0.47), (0.84, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.218, 0.47), (0.84, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    # Bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.80, 0.16, 0.036), M["henan_ochre"], bevel=0.008, parent=shg)
    for lx in (-0.28, 0.28):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.13, 0.15), M["plaza_stone"], bevel=0.005, parent=shg)

    # 2. Zhengzhou Metro Crimson 'ZZ' Totem
    mg = make_empty("Zhengzhou_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metro_red"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["erqi_white"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked at x=3.56, y=-0.92 facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["erqi_white"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["metro_red"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Golden Paulownia / Autumn Ginkgo Trees (中原梧桐与银杏)!
    ginkgo_mats = [M["ginkgo_gold"], M["ginkgo_amber"], M["ginkgo_lemon"]]
    build_tree_generic("Tree_ZZ_Ginkgo_Left",  (-3.24, -0.18, 0.0), 0.98, M["tree_bark"], ginkgo_mats, M, fg, bloom_mat=M["ginkgo_lemon"], seed=371, style="round")
    build_tree_generic("Tree_ZZ_Ginkgo_Right", ( 3.46,  1.24, 0.0), 0.94, M["tree_bark"], ginkgo_mats, M, fg, bloom_mat=M["ginkgo_amber"], seed=372, style="round")
    build_tree_generic("Tree_ZZ_Ginkgo_Front", ( 3.44, -3.32, 0.0), 0.82, M["tree_bark"], ginkgo_mats, M, fg, bloom_mat=M["ginkgo_lemon"], seed=373, style="round")
    return fg


def build_zhengzhou_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_zhengzhou_textures()
    M = create_zhengzhou_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=3710, bush_accent_mat=M["ginkgo_gold"])
    build_big_corn_tower(root, M)
    build_erqi_tower(root, M)
    build_zhengzhou_huimian_house(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["metro_red"],
        portal_accent_mat=M["metro_red"],
        flower_mats=[M["ginkgo_gold"], M["peony_crimson"], M["ginkgo_lemon"]],
        seed=3711,
    )
    build_zhengzhou_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["henan_ochre"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Zhengzhou Classic Emerald-Green & Yellow Taxi + Imperial-Red Shuttle
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_emerald"], M["taxi_yellow"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["shuttle_red"],  M["car_white"],   M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.22, 1.85, 6.18), loc2=(1.60, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="zhengzhou",
        opts=opts,
        sky_top="#7eb6e8",
        sky_mid="#d9e8f5",
        sky_bot="#f7efe2",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_zhengzhou_diorama()
