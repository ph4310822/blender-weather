"""Wuhan (武汉) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Wuhan Greenland Center (武汉绿地中心) — sleek aerodynamic tapered 3-petal glass supertall (z = 0..5.25)
                with softly chamfered tripod corners, silver sky-bands, warm office windows & Yangtze cyan-gold LED crown
  - Back-Right: Yellow Crane Tower (黄鹤楼) — iconic 5-story soaring gleaming golden-yellow glazed-tile upturned flying eaves
                over crimson lacquered galleries & white marble balustrade terrace (y_max <= 2.42)
  - Front-Ctr:  Hubu Alley Hot-Dry-Noodle & Jianghan Red-Brick House (户部巷热干面老楼) — Hankou warm red-brick & cream
                stone arcade, glowing noodle counter (y >= -1.12), crisp signs (武汉热干面/黄鹤楼/户部巷/江汉路) & 4 lanterns
  - Elevated:   Wuhan Metro white + cherry-blossom pink/crimson stripe train + sakura viaduct planters
  - Street:     Wuhan Metro blue 'WH' totem, Hankou classic bus shelter on RIGHT sidewalk (3.44, 1.08),
                blooming Wuhan University Cherry Blossom Trees (武大樱花树), Wuhan turquoise-blue & silver taxi

Outputs:
  models/wuhan.blend, models/wuhan.glb, models/wuhan_preview.png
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


def generate_wuhan_textures():
    textures = generate_common_textures(seed=4201, sidewalk_tint=(0.82, 0.80, 0.78))
    textures["wh_main_sign"] = make_cjk_sign_image(
        "Tex_WH_Main_Sign",
        "武汉热干面",
        bg_hex="#7a151b",
        fg_hex="#ffdf66",
        border_hex="#f0b830",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["wh_vert_sign"] = make_cjk_sign_image(
        "Tex_WH_Vert_Sign",
        "黄鹤楼",
        bg_hex="#8a1c1c",
        fg_hex="#ffe270",
        border_hex="#f2bc38",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    textures["wh_side_sign"] = make_cjk_sign_image(
        "Tex_WH_Side_Sign",
        "户部巷",
        bg_hex="#144a3f",
        fg_hex="#fff0c8",
        border_hex="#e8b848",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["wh_back_sign"] = make_cjk_sign_image(
        "Tex_WH_Back_Sign",
        "江汉路",
        bg_hex="#16365e",
        fg_hex="#ffe0ec",
        border_hex="#68d2ea",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_WH_Metro_Logo",
        "WH",
        bg_hex="#1565c0",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_wuhan_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#b88458", soil_dark_hex="#5c4a3e", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    M.update({
        # Yellow Crane Tower Materials (Gleaming Imperial Golden-Yellow Glazed Tiles + Crimson Lacquer + Marble)
        "crane_gold_tile": make_mat("Mat_WH_Crane_GoldTile", hex_col("#f0b524"), roughness=0.22, metallic=0.18, specular=0.72, coat=0.62),
        "crane_gold_rib": make_mat("Mat_WH_Crane_GoldRib", hex_col("#ffcf4a"), roughness=0.24, metallic=0.35, coat=0.45),
        "crane_crimson": make_mat("Mat_WH_Crane_Crimson", hex_col("#a61d22"), roughness=0.38, coat=0.28),
        "crane_marble": make_mat("Mat_WH_Crane_Marble", hex_col("#f2ede4"), roughness=0.58, specular=0.28),
        "crane_eave_green": make_mat("Mat_WH_Crane_EaveGreen", hex_col("#197358"), roughness=0.45),
        "crane_bronze_gold": make_mat("Mat_WH_Crane_Finial", hex_col("#f7c836"), roughness=0.22, metallic=0.82, specular=0.75),

        # Hankou Historic Red-Brick & Cream Stone Architecture (Hubu Alley / Jianghan Road)
        "hankou_brick": make_mat("Mat_WH_Hankou_Brick", hex_col("#b54836"), roughness=0.72, specular=0.18),
        "hankou_cream": make_mat("Mat_WH_Hankou_Cream", hex_col("#efe4cf"), roughness=0.62, specular=0.22),
        "hankou_roof": make_mat("Mat_WH_Hankou_Roof", hex_col("#4d3834"), roughness=0.58),
        "hankou_wood": make_mat("Mat_WH_Hankou_Wood", hex_col("#5e2e1e"), roughness=0.54),
        "hankou_iron": make_mat("Mat_WH_Hankou_Iron", hex_col("#273542"), roughness=0.38, metallic=0.52),
        "noodle_bowl": make_mat("Mat_WH_Noodle_Bowl", hex_col("#f7f4eb"), roughness=0.30, coat=0.35),
        "noodle_sesame": make_mat("Mat_WH_Noodle_Sesame", hex_col("#c8863c"), roughness=0.64),

        # Signs (WebGL contract names!)
        "wh_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#7a151b"), roughness=0.26, emission_strength=em_sign, image=textures["wh_main_sign"], image_emission=True),
        "wh_vert_sign": make_mat("Mat_PA_Sign", hex_col("#8a1c1c"), roughness=0.26, emission_strength=em_sign, image=textures["wh_vert_sign"], image_emission=True),
        "wh_side_sign": make_mat("Mat_Neon_Pink", hex_col("#144a3f"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["wh_side_sign"], image_emission=True),
        "wh_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#16365e"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["wh_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#1565c0"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "metro_sakura": make_mat("Mat_WH_Metro_Sakura", hex_col("#e84a7f"), roughness=0.24, metallic=0.18, coat=0.50),
        "taxi_turq": make_mat("Mat_WH_Taxi_Turquoise", hex_col("#1ba8b8"), roughness=0.24, coat=0.56),
        "taxi_silver": make_mat("Mat_WH_Taxi_Silver", hex_col("#dfe6ee"), roughness=0.26, metallic=0.38, coat=0.45),
        "bus_yangtze": make_mat("Mat_WH_Bus_Blue", hex_col("#2468b8"), roughness=0.26, coat=0.48),

        # Wuhan University Cherry Blossoms (武大樱花)
        "sakura_bark": make_mat("Mat_WH_Sakura_Bark", hex_col("#5e4338"), roughness=0.82),
        "sakura_pink": make_mat("Mat_WH_Sakura_Pink", hex_col("#f7a8c4"), roughness=0.54),
        "sakura_blush": make_mat("Mat_WH_Sakura_Blush", hex_col("#ffd4e3"), roughness=0.52),
        "sakura_white": make_mat("Mat_WH_Sakura_White", hex_col("#fff2f6"), roughness=0.50),
        "sakura_deep": make_mat("Mat_WH_Sakura_Deep", hex_col("#eb6e9c"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Wuhan Greenland Center (武汉绿地中心 — 3-Petal Aerodynamic Supertall)
# ---------------------------------------------------------------------------
def _greenland_ring(r, n_pts=30, phase=math.radians(30.0)):
    """Smooth aerodynamic 3-petal tripod cross-section with softly chamfered lobes."""
    pts = []
    for i in range(n_pts):
        t = (i / n_pts) * 2.0 * math.pi + phase
        # 3-petal aerodynamic contour aligned strictly with `phase` so ribs hug every crest flush!
        u = t - phase
        rad = r * (1.0 + 0.16 * math.cos(3.0 * u) - 0.025 * math.cos(6.0 * u))
        pts.append((math.cos(t) * rad, math.sin(t) * rad))
    return pts


def build_wuhan_greenland_center(root, M):
    gg = make_empty("Landmark_Wuhan_Greenland", location=(-2.35, 1.25, 0.0), parent=root)

    # 1. Yangtze Riverfront Podium Base (cleanly clear of viaduct y_min = 2.63 -> y_max = 1.25 + 0.88 = 2.13)
    cyl_obj("GL_Podium_Base", (0.0, 0.0, 0.16), 0.88, 0.32, M["podium_glass"], vertices=30, bevel=0.014, parent=gg)
    cyl_obj("GL_Podium_Cap",  (0.0, 0.0, 0.34), 0.92, 0.06, M["pa_steel"], vertices=30, bevel=0.014, parent=gg)
    cyl_obj("GL_Podium_LED",  (0.0, 0.0, 0.375), 0.93, 0.022, M["cbd_led_cyan"], vertices=30, parent=gg)

    # 2. Lofted Tapered 3-Petal Aerodynamic Glass Shaft (z = 0.34 .. 5.22)
    z0, z1 = 0.34, 5.22
    n_rings = 24
    n_pts = 30
    phase = math.radians(30.0)

    def gl_radius(f):
        # Wide anchored tripod base -> smooth aerodynamic taper -> soft bullet-dome crown above f = 0.86
        base_r = 0.76 * (1.0 - 0.42 * (f ** 1.15))
        if f > 0.84:
            u = (f - 0.84) / 0.16
            base_r *= math.cos(u * math.pi * 0.46)
        return max(0.08, base_r)

    bm = bmesh.new()
    rings_v = []
    for ri in range(n_rings + 1):
        f = ri / n_rings
        z = z0 + f * (z1 - z0)
        r = gl_radius(f)
        pts2 = _greenland_ring(r, n_pts=n_pts, phase=phase)
        rings_v.append([bm.verts.new((x, y, z)) for (x, y) in pts2])
    bm.verts.ensure_lookup_table()
    for ri in range(n_rings):
        for i in range(n_pts):
            j = (i + 1) % n_pts
            bm.faces.new([rings_v[ri][i], rings_v[ri][j], rings_v[ri + 1][j], rings_v[ri + 1][i]])
    bm.faces.new(list(reversed(rings_v[0])))
    bm.faces.new(rings_v[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("GL_Glass_Body", bm, M["pa_glass"], parent=gg, smooth=True)

    # 3. Sculpted Silver Chamfered Tripod Corner Ribs + Secondary Petal Mullions
    for k in range(6):
        ang = phase + (k / 6.0) * 2.0 * math.pi
        is_prow = (k % 2 == 0)
        pts_rib = []
        for ri in range(n_rings + 1):
            f = ri / n_rings
            z = z0 + f * (z1 - z0)
            r = gl_radius(f) * (1.0 + 0.16 * math.cos(3.0 * (ang - phase)) - 0.025 * math.cos(6.0 * (ang - phase))) * 1.02
            pts_rib.append((math.cos(ang) * r, math.sin(ang) * r, z))
        tube_curve(f"GL_Rib_{k}", pts_rib, 0.024 if is_prow else 0.015, M["pa_steel"], parent=gg, bevel_res=3)
        if is_prow:
            # Yangtze Riverfront Cyan/Gold Vertical LED Light Strip tracing each tripod prow!
            led_pts = [(p[0] * 1.025, p[1] * 1.025, p[2]) for p in pts_rib[2:-1]]
            led_mat = M["cbd_led_cyan"] if k != 2 else M["cbd_led_gold"]
            tube_curve(f"GL_ProwLED_{k}", led_pts, 0.015, led_mat, parent=gg, bevel_res=2)

    # 4. Glowing Silver Horizontal Sky-Bands (Wind-Slot Mechanical Floors) + Warm Office Windows
    rng = random.Random(4202)
    for zi in range(1, 11):
        f = zi / 11.0
        z = z0 + f * (z1 - z0)
        r = gl_radius(f) * 1.015
        is_skyband = zi in (3, 6, 9)
        pts2 = _greenland_ring(r, n_pts=30, phase=phase)
        pts3 = [(x, y, z) for (x, y) in pts2] + [(pts2[0][0], pts2[0][1], z)]
        tube_curve(f"GL_Band_{zi}", pts3, 0.030 if is_skyband else 0.014, M["pa_steel"] if is_skyband else M["pa_steel_dark"], parent=gg, bevel_res=2)
        if is_skyband:
            led3 = [(x * 1.02, y * 1.02, z + 0.022) for (x, y) in pts2] + [(pts2[0][0] * 1.02, pts2[0][1] * 1.02, z + 0.022)]
            tube_curve(f"GL_SkyBandLED_{zi}", led3, 0.014, M["cbd_led_gold"] if zi == 9 else M["cbd_led_cyan"], parent=gg, bevel_res=2)

        # Warm glowing office window bands between sky-bands
        if zi < 10:
            zw = z - 0.21
            rw = gl_radius(max(0.0, f - 0.04)) * 1.005
            wpts = _greenland_ring(rw, n_pts=30, phase=phase)
            for wi in range(0, 30, 3):
                if rng.random() < 0.68:
                    wx, wy = wpts[wi]
                    nx_p, ny_p = wpts[(wi + 1) % 30]
                    px_p, py_p = wpts[(wi - 1) % 30]
                    tang = math.atan2(ny_p - py_p, nx_p - px_p)
                    wmat = M["window_lit_warm"] if (zi + wi) % 2 == 0 else M["window_lit_soft"]
                    box_obj(f"GL_Win_{zi}_{wi}", (wx, wy, zw), (0.18, 0.024, 0.085), wmat, bevel=0.004, rotation=(0, 0, tang), parent=gg)

    # 5. Aerodynamic Yangtze Cyan-Gold LED Crown Cap (reaches z = 5.25)
    for ci, (cf, cmat) in enumerate(((0.91, M["cbd_led_cyan"]), (0.96, M["bamboo_crown"]))):
        cz = z0 + cf * (z1 - z0)
        cr = gl_radius(cf) * 1.05
        cpts2 = _greenland_ring(cr, n_pts=24, phase=phase)
        cpts3 = [(x, y, cz) for (x, y) in cpts2] + [(cpts2[0][0], cpts2[0][1], cz)]
        tube_curve(f"GL_CrownRing_{ci}", cpts3, 0.024, cmat, parent=gg, bevel_res=3)
    sphere_obj("GL_Crown_Apex", (0.0, 0.0, z1 + 0.02), (0.11, 0.11, 0.09), M["bamboo_crown"], subdivisions=3, parent=gg)

    return gg


# ---------------------------------------------------------------------------
# Landmark #2: Yellow Crane Tower (黄鹤楼 — 5-Story Golden-Tile Flying Eaves!)
# ---------------------------------------------------------------------------
def build_pagoda_eave_roof(name, z_base, r_bot, r_top, height, n_sides, flare_up, mat_tile, mat_rib, parent, rot_deg=45.0):
    """Build a crisp Chinese upturned flying-eave pagoda roof (飞檐翘角) with curved concave slopes & ridges."""
    n_rings = 6
    bm = bmesh.new()
    rings = []
    phase = math.radians(rot_deg)
    for ri in range(n_rings + 1):
        u = ri / n_rings  # 0 at eave tip, 1 at top collar
        # Concave pagoda sweep: steep near top, sweeping gently outward & curling UP at eave tips!
        rad = r_bot + (r_top - r_bot) * (u ** 0.72)
        z_curve = z_base + height * (u ** 1.28)
        v_ring = []
        for k in range(n_sides):
            ang = phase + (k / n_sides) * 2.0 * math.pi
            # Extra corner flare outward & upward at eave corners!
            corner_boost = (1.0 - u) ** 2.2
            r_k = rad * (1.0 + 0.10 * corner_boost)
            z_k = z_curve + flare_up * corner_boost
            v_ring.append(bm.verts.new((math.cos(ang) * r_k, math.sin(ang) * r_k, z_k)))
        rings.append(v_ring)
    bm.verts.ensure_lookup_table()
    for ri in range(n_rings):
        for k in range(n_sides):
            k2 = (k + 1) % n_sides
            bm.faces.new([rings[ri][k], rings[ri][k2], rings[ri + 1][k2], rings[ri + 1][k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_object(name, bm, mat_tile, parent=parent, smooth=False)

    # Crisp golden corner sweeping ridges along each flying eave!
    for k in range(n_sides):
        ang = phase + (k / n_sides) * 2.0 * math.pi
        pts = []
        for ri in range(n_rings + 1):
            u = ri / n_rings
            rad = r_bot + (r_top - r_bot) * (u ** 0.72)
            z_curve = z_base + height * (u ** 1.28)
            corner_boost = (1.0 - u) ** 2.2
            r_k = rad * (1.0 + 0.115 * corner_boost)
            z_k = z_curve + flare_up * corner_boost + 0.016
            pts.append((math.cos(ang) * r_k, math.sin(ang) * r_k, z_k))
        tube_curve(f"{name}_Ridge_{k}", pts, 0.015, mat_rib, parent=parent, bevel_res=2)
    return obj


def build_yellow_crane_tower(root, M):
    """Iconic 5-story Yellow Crane Tower (黄鹤楼) with gleaming golden flying eaves over crimson galleries!"""
    yg = make_empty("Landmark_Yellow_Crane_Tower", location=(0.22, 1.44, 0.0), parent=root)

    # 1. Two-Tier Carved White Marble Terrace Base (half-size 0.80 -> y_max = 1.44 + 0.80 = 2.24 <= 2.42!)
    box_obj("YCT_Base_Low",  (0.0, 0.0, 0.11), (1.58, 1.54, 0.22), M["crane_marble"], bevel=0.018, parent=yg)
    box_obj("YCT_Base_High", (0.0, 0.0, 0.29), (1.36, 1.32, 0.16), M["crane_marble"], bevel=0.016, parent=yg)
    # Marble balustrade rails & corner posts around upper terrace
    for sx_s in (-1, 1):
        box_obj(f"YCT_BalY_{sx_s}", (sx_s * 0.64, 0.0, 0.42), (0.04, 1.28, 0.09), M["crane_marble"], bevel=0.008, parent=yg)
    for sy_s in (-1, 1):
        box_obj(f"YCT_BalX_{sy_s}", (0.0, sy_s * 0.62, 0.42), (1.32, 0.04, 0.09), M["crane_marble"], bevel=0.008, parent=yg)
    for px in (-0.64, 0.0, 0.64):
        for py in (-0.62, 0.62):
            box_obj(f"YCT_Post_{px:.1f}_{py:.1f}", (px, py, 0.45), (0.07, 0.07, 0.14), M["crane_marble"], bevel=0.010, parent=yg)
    # Front imperial stone staircase (-Y)
    box_obj("YCT_Stairs", (0.0, -0.78, 0.18), (0.36, 0.34, 0.34), M["crane_marble"], bevel=0.012, rotation=(math.radians(26), 0, 0), parent=yg)

    # 2. Five Soaring Stacked Stories: Crimson Lacquer Galleries + Glowing Windows + Gleaming Golden Flying Eaves!
    # (z_floor, story_h, core_r, roof_r_bot, roof_r_top, roof_h, n_sides, flare_up, rot_deg)
    tier_specs = [
        (0.37, 0.46, 0.54, 0.86, 0.46, 0.28, 8, 0.075, 22.5),
        (0.95, 0.42, 0.46, 0.76, 0.40, 0.26, 8, 0.072, 22.5),
        (1.49, 0.40, 0.40, 0.67, 0.34, 0.25, 8, 0.070, 22.5),
        (2.01, 0.38, 0.34, 0.58, 0.28, 0.24, 8, 0.068, 22.5),
        (2.51, 0.38, 0.28, 0.52, 0.06, 0.44, 8, 0.085, 22.5),
    ]

    for ti, (zf, sh, cr, rb, rt, rh, ns, fl, rdeg) in enumerate(tier_specs):
        # Crimson lacquered octagonal gallery core
        cyl_obj(f"YCT_Core_{ti}", (0.0, 0.0, zf + sh * 0.5), cr, sh, M["crane_crimson"], vertices=ns, rotation=(0, 0, math.radians(rdeg)), parent=yg)
        # Warm glowing golden lattice doors/windows around each floor
        for k in range(ns):
            ang = math.radians(rdeg) + ((k + 0.5) / ns) * 2.0 * math.pi
            dist = cr * math.cos(math.pi / ns) + 0.008
            w_w = cr * 0.44
            wmat = M["window_lit_warm"] if (ti + k) % 2 == 0 else M["shop_interior"]
            box_obj(
                f"YCT_Win_{ti}_{k}",
                (math.cos(ang) * dist, math.sin(ang) * dist, zf + sh * 0.48),
                (0.025, w_w, sh * 0.58),
                wmat,
                bevel=0.004,
                rotation=(0, 0, ang),
                parent=yg,
            )
            # Crimson veranda corner pillars outside core
            pang = math.radians(rdeg) + (k / ns) * 2.0 * math.pi
            pr = cr * 1.12
            cyl_obj(f"YCT_Pillar_{ti}_{k}", (math.cos(pang) * pr, math.sin(pang) * pr, zf + sh * 0.5), 0.022, sh, M["crane_crimson"], vertices=8, parent=yg)

        # Balcony crimson rail ring
        rail_pts = [
            (math.cos(math.radians(rdeg) + (k / ns) * 2.0 * math.pi) * cr * 1.14,
             math.sin(math.radians(rdeg) + (k / ns) * 2.0 * math.pi) * cr * 1.14,
             zf + 0.10)
            for k in range(ns + 1)
        ]
        tube_curve(f"YCT_Rail_{ti}", rail_pts, 0.015, M["crane_crimson"], parent=yg, bevel_res=2)

        # Green-and-gold dougong eave band directly below each golden roof
        z_eave = zf + sh - 0.02
        cyl_obj(f"YCT_Dougong_{ti}", (0.0, 0.0, z_eave - 0.02), cr * 1.14, 0.065, M["crane_eave_green"], vertices=ns, rotation=(0, 0, math.radians(rdeg)), parent=yg)
        # Subtle golden night LED accent under eave for luminous Wuhan night skyline!
        led_pts = [
            (math.cos(math.radians(rdeg) + (k / ns) * 2.0 * math.pi) * cr * 1.17,
             math.sin(math.radians(rdeg) + (k / ns) * 2.0 * math.pi) * cr * 1.17,
             z_eave + 0.01)
            for k in range(ns + 1)
        ]
        tube_curve(f"YCT_EaveLED_{ti}", led_pts, 0.013, M["cbd_led_gold"], parent=yg, bevel_res=2)

        # Gleaming Golden-Yellow Glazed-Tile Upturned Flying Eave Roof!
        build_pagoda_eave_roof(
            f"YCT_Roof_{ti}",
            z_eave,
            rb,
            rt,
            rh,
            ns,
            fl,
            M["crane_gold_tile"],
            M["crane_gold_rib"],
            yg,
            rot_deg=rdeg,
        )

    # 3. Gleaming Gilded Gourd Pinnacle Finial (鎏金宝顶) at z ≈ 3.31 .. 3.84
    z_top = 2.51 + 0.38 - 0.02 + 0.44
    cyl_obj("YCT_Finial_Base", (0.0, 0.0, z_top + 0.05), 0.095, 0.10, M["crane_bronze_gold"], vertices=16, parent=yg)
    sphere_obj("YCT_Finial_LowOrb", (0.0, 0.0, z_top + 0.16), (0.082, 0.082, 0.095), M["crane_bronze_gold"], subdivisions=3, parent=yg)
    sphere_obj("YCT_Finial_UpOrb",  (0.0, 0.0, z_top + 0.29), (0.056, 0.056, 0.065), M["crane_bronze_gold"], subdivisions=3, parent=yg)
    cyl_obj("YCT_Finial_Spire", (0.0, 0.0, z_top + 0.42), 0.026, 0.22, M["cbd_led_gold"], vertices=12, radius2=0.006, parent=yg)

    return yg


# ---------------------------------------------------------------------------
# Hero Street Building: Hubu Alley Hot-Dry-Noodle & Jianghan Red-Brick House
# ---------------------------------------------------------------------------
def build_hubu_alley_house(root, M):
    # Centered at (-0.34, -0.20), D = 1.12 -> front facade at y = -0.76, awnings/tables/lanterns strictly y >= -1.06!
    hg = make_empty("Hero_Hubu_Alley_House", location=(-0.34, -0.20, 0.0), parent=root)
    W, D = 2.14, 1.12
    H_g, H_u = 0.78, 0.88

    # 1. Ground Floor: Hankou Cream-Stone & Red-Brick Arcade + Warm Glowing Hot-Dry-Noodle Counter
    box_obj("HB_Ground_Core", (0.0, 0.12, H_g / 2.0), (W - 0.12, D - 0.26, H_g), M["hankou_cream"], bevel=0.020, parent=hg)
    # Recessed warm glowing hot-dry-noodle counter & window
    box_obj("HB_Shop_Glow",   (0.0, -0.27, 0.39), (W - 0.34, 0.05, 0.56), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("HB_Counter_Top", (0.0, -0.32, 0.26), (1.30, 0.14, 0.045), M["hankou_wood"], bevel=0.008, parent=hg)
    # Noodle counter mullions
    for mx in (-0.52, 0.0, 0.52):
        box_obj(f"HB_CounterPost_{mx:.2f}", (mx, -0.29, 0.44), (0.032, 0.036, 0.40), M["hankou_wood"], bevel=0.004, parent=hg)

    # 4 Front Hankou Historic Red-Brick & Cream Stone Arcade Pillars
    for idx, px in enumerate((-0.96, -0.32, 0.32, 0.96)):
        box_obj(f"HB_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["hankou_brick"], bevel=0.014, parent=hg)
        box_obj(f"HB_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.08), (0.19, 0.19, 0.16), M["hankou_cream"], bevel=0.014, parent=hg)
        box_obj(f"HB_PillarCap_{idx}", (px, -D / 2.0 + 0.08, H_g - 0.05), (0.18, 0.18, 0.08), M["hankou_cream"], bevel=0.012, parent=hg)
    # Cream arched lintel frieze beam
    box_obj("HB_Arcade_Beam", (0.0, -D / 2.0 + 0.08, H_g - 0.06), (W, 0.18, 0.12), M["hankou_cream"], bevel=0.014, parent=hg)

    # Sidewalk Hot-Dry-Noodle Tables & Bowls (strictly y = -0.20 - 0.72 = -0.92, well clear of curb & Ped_2!)
    for idx, tx in enumerate((-0.64, 0.02)):
        cyl_obj(f"HB_Table_{idx}", (tx, -D / 2.0 - 0.14, 0.19), 0.10, 0.025, M["hankou_wood"], vertices=16, parent=hg)
        cyl_obj(f"HB_TableLeg_{idx}", (tx, -D / 2.0 - 0.14, 0.095), 0.018, 0.18, M["hankou_iron"], vertices=10, parent=hg)
        # Steaming porcelain bowl of Wuhan Hot-Dry-Noodles (热干面碗)!
        cyl_obj(f"HB_Bowl_{idx}", (tx + 0.01, -D / 2.0 - 0.14, 0.222), 0.044, 0.036, M["noodle_bowl"], vertices=14, radius2=0.052, parent=hg)
        sphere_obj(f"HB_Noodles_{idx}", (tx + 0.01, -D / 2.0 - 0.14, 0.242), (0.042, 0.042, 0.016), M["noodle_sesame"], subdivisions=2, parent=hg)
        for dx in (-0.13, 0.13):
            cyl_obj(f"HB_Stool_{idx}_{dx:.2f}", (tx + dx, -D / 2.0 - 0.14, 0.10), 0.040, 0.11, M["stool_red"], vertices=12, parent=hg)

    # 2. Second Floor: Warm Hankou Red-Brick Masonry + Cream Stone Quoins & Arched Windows
    z_u = H_g + H_u / 2.0
    box_obj("HB_Upper_Brick", (0.0, 0.0, z_u), (W, D, H_u), M["hankou_brick"], bevel=0.022, parent=hg)
    box_obj("HB_Mid_Cornice", (0.0, 0.0, H_g + 0.02), (W + 0.10, D + 0.10, 0.075), M["hankou_cream"], bevel=0.016, parent=hg)
    box_obj("HB_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.02), (W + 0.12, D + 0.12, 0.085), M["hankou_cream"], bevel=0.018, parent=hg)

    # Cream stone vertical pilasters & corner quoins
    for px in (-1.04, -0.35, 0.35, 1.04):
        box_obj(f"HB_Pilaster_{px:.2f}", (px, -D / 2.0 - 0.01, z_u), (0.09, 0.05, H_u), M["hankou_cream"], bevel=0.010, parent=hg)

    # 3 Warm Illuminated Hankou Second-Floor Windows + Cream Arched Headers & Iron Railings
    for bi, bx in enumerate((-0.70, 0.0, 0.70)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"HB_UpWin_{bi}", (bx, -D / 2.0 - 0.012, z_u + 0.03), (0.42, 0.04, 0.50), wmat, bevel=0.008, parent=hg)
        box_obj(f"HB_UpFrameV_{bi}", (bx, -D / 2.0 - 0.026, z_u + 0.03), (0.026, 0.022, 0.50), M["hankou_wood"], bevel=0.004, parent=hg)
        box_obj(f"HB_UpFrameH_{bi}", (bx, -D / 2.0 - 0.026, z_u + 0.08), (0.42, 0.022, 0.026), M["hankou_wood"], bevel=0.004, parent=hg)
        box_obj(f"HB_UpHeader_{bi}", (bx, -D / 2.0 - 0.025, z_u + 0.31), (0.48, 0.06, 0.065), M["hankou_cream"], bevel=0.010, parent=hg)
        box_obj(f"HB_UpSill_{bi}",   (bx, -D / 2.0 - 0.040, z_u - 0.24), (0.48, 0.08, 0.045), M["hankou_cream"], bevel=0.008, parent=hg)
        box_obj(f"HB_UpRail_{bi}",   (bx, -D / 2.0 - 0.062, z_u - 0.16), (0.44, 0.016, 0.018), M["hankou_iron"], bevel=0.004, parent=hg)

    # Side-Right Elevation (facing Road B): Windows with mullions & ground showcase
    box_obj("HB_SideWin_U", (W / 2.0 + 0.01, 0.06, z_u + 0.03), (0.04, 0.44, 0.48), M["window_lit_warm"], bevel=0.008, parent=hg)
    box_obj("HB_SideFrameV_U", (W / 2.0 + 0.026, 0.06, z_u + 0.03), (0.022, 0.026, 0.48), M["hankou_wood"], bevel=0.004, parent=hg)
    box_obj("HB_SideFrameH_U", (W / 2.0 + 0.026, 0.06, z_u + 0.08), (0.022, 0.44, 0.026), M["hankou_wood"], bevel=0.004, parent=hg)
    box_obj("HB_SideHeader_U", (W / 2.0 + 0.025, 0.06, z_u + 0.30), (0.06, 0.50, 0.060), M["hankou_cream"], bevel=0.010, parent=hg)
    box_obj("HB_SideSill_U", (W / 2.0 + 0.03, 0.06, z_u - 0.23), (0.08, 0.50, 0.045), M["hankou_cream"], bevel=0.008, parent=hg)
    box_obj("HB_SideWin_G", (W / 2.0 - 0.05, 0.12, 0.39), (0.04, 0.44, 0.46), M["shop_interior"], bevel=0.008, parent=hg)

    # 3. Pitched Hankou Dark-Tile Roof + Jianghan Stepped Cream Pediment & Dormer
    z_r = H_g + H_u + 0.06
    box_obj("HB_Roof_Body",  (0.0, 0.04, z_r + 0.14), (W - 0.06, D - 0.10, 0.26), M["hankou_roof"], bevel=0.035, parent=hg)
    box_obj("HB_Roof_Ridge", (0.0, 0.04, z_r + 0.29), (W - 0.12, 0.16, 0.075), M["hankou_cream"], bevel=0.018, parent=hg)
    # Stepped Hankou Front Pediment
    box_obj("HB_Ped_Low", (0.0, -D / 2.0 + 0.04, z_r + 0.11), (W + 0.02, 0.11, 0.20), M["hankou_brick"], bevel=0.016, parent=hg)
    box_obj("HB_Ped_Mid", (0.0, -D / 2.0 + 0.04, z_r + 0.25), (1.10, 0.12, 0.16), M["hankou_cream"], bevel=0.016, parent=hg)
    box_obj("HB_Ped_Top", (0.0, -D / 2.0 + 0.04, z_r + 0.37), (0.56, 0.13, 0.12), M["hankou_brick"], bevel=0.016, parent=hg)
    sphere_obj("HB_Ped_Finial", (0.0, -D / 2.0 + 0.04, z_r + 0.47), 0.058, M["crane_bronze_gold"], subdivisions=2, parent=hg)
    for fx in (-0.98, 0.98):
        box_obj(f"HB_ParapetPost_{fx:.2f}", (fx, -D / 2.0 + 0.04, z_r + 0.25), (0.14, 0.14, 0.14), M["hankou_cream"], bevel=0.014, parent=hg)

    # 4. Crisp Native Chinese Signs via sign_box!
    # Main Fascia: 武汉热干面
    sign_box("Sign_WH_Main", (0.0, -D / 2.0 - 0.065, H_g + 0.03), (1.28, 0.07, 0.36), M["wh_main_sign"], M["crane_bronze_gold"], face_axis="y", parent=hg)
    # Left Vertical Projecting Sign: 黄鹤楼
    sign_box("Sign_WH_Vert", (-W / 2.0 - 0.18, -D / 2.0 + 0.02, H_g + 0.44), (0.28, 0.08, 0.72), M["wh_vert_sign"], M["crane_bronze_gold"], face_axis="y", parent=hg)
    for bz in (H_g + 0.24, H_g + 0.64):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.01, -D / 2.0 + 0.02, bz), (0.14, 0.036, 0.036), M["hankou_iron"], bevel=0.005, parent=hg)
    # Side Plaque facing Road B: 户部巷
    sign_box("Sign_WH_Side", (W / 2.0 + 0.045, 0.12, H_g + 0.03), (0.07, 0.66, 0.26), M["wh_side_sign"], M["crane_bronze_gold"], face_axis="x", parent=hg)

    # 5. Rich 360° Back Elevation (Windows, Back Courtyard Door, AC Units & 江汉路 Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"HB_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.01, z_u + 0.04), (0.30, 0.036, 0.34), M["window_lit_soft"], bevel=0.008, parent=hg)
        box_obj(f"HB_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.03, z_u - 0.14), (0.36, 0.06, 0.036), M["hankou_cream"], bevel=0.006, parent=hg)
    box_obj("HB_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["hankou_wood"], bevel=0.008, parent=hg)
    sign_box("Sign_WH_Back", (0.0, D / 2.0 + 0.06, 0.78), (0.64, 0.065, 0.25), M["wh_back_sign"], M["hankou_iron"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"HB_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=hg)
        cyl_obj(f"HB_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. 4 Swaying Red Lanterns (Anim_Lantern_0..3) strictly inside sidewalk (y = -0.20 - 0.68 = -0.88)
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.068, 0.068, 0.086), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["crane_bronze_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["crane_bronze_gold"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Wuhan Street DNA: Hankou Bus Shelter (RIGHT), WH Metro Totem & Cherry Blossoms
# ---------------------------------------------------------------------------
def build_wuhan_street_features(root, M):
    fg = make_empty("Wuhan_Street_Features", parent=root)

    # 1. Classic Hankou Red-Brick & Iron Bus Shelter on RIGHT sidewalk (3.44, 1.08)
    shg = make_empty("Hankou_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["hankou_iron"], vertices=12, parent=shg)
    box_obj("Shelter_Roof_Base", (0.0, -0.02, 0.88), (1.42, 0.58, 0.065), M["hankou_brick"], bevel=0.018, parent=shg)
    box_obj("Shelter_Roof_Trim", (0.0, -0.02, 0.93), (1.32, 0.46, 0.045), M["hankou_cream"], bevel=0.014, parent=shg)
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["hankou_iron"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["hankou_wood"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["hankou_iron"], bevel=0.005, parent=shg)

    # 2. Wuhan Metro Blue 'WH' Totem on main plaza
    mg = make_empty("Wuhan_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metal_light"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["bus_yangtze"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked cleanly at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["hankou_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["metro_sakura"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blooming Wuhan University Cherry Blossom Trees (武大樱花树 — lush soft-pink & white sakura canopies!)
    sakura_mats = [M["sakura_pink"], M["sakura_blush"], M["sakura_white"]]
    build_tree_generic("Tree_Sakura_Boulevard",  (-2.55, -3.35, 0.0), 1.00, M["sakura_bark"], sakura_mats, M, fg, bloom_mat=M["sakura_deep"], seed=41, style="round")
    build_tree_generic("Tree_Sakura_BackPlaza",  (-3.36, -0.15, 0.0), 0.96, M["sakura_bark"], sakura_mats, M, fg, bloom_mat=M["sakura_deep"], seed=42, style="round")
    build_tree_generic("Tree_Sakura_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["sakura_bark"], sakura_mats, M, fg, bloom_mat=M["sakura_deep"], seed=43, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_wuhan_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_wuhan_textures()
    M = create_wuhan_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=4201, bush_accent_mat=M["sakura_pink"])
    build_wuhan_greenland_center(root, M)
    build_yellow_crane_tower(root, M)
    build_hubu_alley_house(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["metro_sakura"],
        portal_accent_mat=M["metro_sakura"],
        flower_mats=[M["sakura_pink"], M["sakura_white"], M["sakura_deep"]],
        seed=4203,
    )
    build_wuhan_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["hankou_iron"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Wuhan Turquoise-Blue & Silver Taxi + Yangtze Blue-White Shuttle Van
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_turq"], M["taxi_silver"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["bus_yangtze"], M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.05, 1.95, 5.80), loc2=(1.60, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="wuhan",
        opts=opts,
        sky_top="#82b4e8",
        sky_mid="#d9e8f8",
        sky_bot="#f7ecf0",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_wuhan_diorama()
