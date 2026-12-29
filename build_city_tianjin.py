"""Tianjin (天津) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Tianjin CTF Finance Centre "Jingubang" (天津周大福金融中心「津沽棒」) — sculptural undulating/fluted
                tapering crystal tower (z = 0..5.35) with 8 vertical silver curved ribs & rounded crown dome
  - Back-Right: Tianjin Eye Ferris Wheel on Yongle Bridge (天津之眼摩天轮) — unmistakable giant white-silver circular
                Ferris wheel (r = 1.10, z_center = 2.45) oriented facing front-right camera with radial spokes & 16
                colorful glowing passenger gondolas on an A-frame steel arch bridge plinth over Haihe water (y_max <= 2.42)
  - Front-Ctr:  Five Avenues European Red-Brick Villa & Jinmen Teahouse (五大道小洋楼·津门茶点) — European red-brick
                + cream stone arches, verdigris green copper mansard roof, warm café windows (y >= -1.12),
                crisp signs (津门五大道/天津眼/煎饼果子/海河畔) & 4 swaying lanterns
  - Elevated:   Tianjin Metro white + ocean-blue stripe train + Haihe riverside flower planters
  - Street:     Tianjin Metro crimson 'TJ' totem, European wrought-iron bus shelter on RIGHT sidewalk (3.44, 1.08),
                Haihe River Weeping Willows & Golden Ash Trees, Tianjin classic mint-blue & silver taxi

Outputs:
  models/tianjin.blend, models/tianjin.glb, models/tianjin_preview.png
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


def generate_tianjin_textures():
    textures = generate_common_textures(seed=1201, sidewalk_tint=(0.82, 0.80, 0.76))
    textures["tj_main_sign"] = make_cjk_sign_image(
        "Tex_TJ_Main_Sign",
        "津门五大道",
        bg_hex="#6b1d28",
        fg_hex="#ffe28a",
        border_hex="#d9a944",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["tj_vert_sign"] = make_cjk_sign_image(
        "Tex_TJ_Vert_Sign",
        "天津眼",
        bg_hex="#163459",
        fg_hex="#9ef0ff",
        border_hex="#e8be4a",
        width=192,
        height=480,
        vertical=True,
        font_style="sans",
    )
    textures["tj_side_sign"] = make_cjk_sign_image(
        "Tex_TJ_Side_Sign",
        "煎饼果子",
        bg_hex="#a8321c",
        fg_hex="#fff2cc",
        border_hex="#f0c040",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["tj_back_sign"] = make_cjk_sign_image(
        "Tex_TJ_Back_Sign",
        "海河畔",
        bg_hex="#1d524e",
        fg_hex="#f5f0dc",
        border_hex="#d4b054",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_TJ_Metro_Logo",
        "TJ",
        bg_hex="#c61e2e",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_tianjin_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c49a62", soil_dark_hex="#685644", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18
    em_gond = 1.9 if night_mode else 0.14

    M.update({
        # Tianjin Eye & Yongle Bridge
        "wheel_white": make_mat("Mat_TJ_Wheel_White", hex_col("#f0f4f8"), roughness=0.26, metallic=0.42, specular=0.66),
        "wheel_steel": make_mat("Mat_TJ_Wheel_Steel", hex_col("#c8d4e0"), roughness=0.30, metallic=0.58),
        "haihe_water": make_mat("Mat_TJ_Haihe_Water", hex_col("#247a96"), roughness=0.14, specular=0.72, coat=0.65),
        "bridge_stone": make_mat("Mat_TJ_Bridge_Stone", hex_col("#dcd5c9"), roughness=0.66),
        "gondola_cyan": make_mat("Mat_TJ_Gondola_Cyan", hex_col("#29c5e8"), roughness=0.22, emission_color=hex_col("#33dcff"), emission_strength=em_gond),
        "gondola_coral": make_mat("Mat_TJ_Gondola_Coral", hex_col("#f05468"), roughness=0.22, emission_color=hex_col("#ff5e73"), emission_strength=em_gond),
        "gondola_gold": make_mat("Mat_TJ_Gondola_Gold", hex_col("#f5c23b"), roughness=0.22, emission_color=hex_col("#ffd24d"), emission_strength=em_gond),
        "gondola_mint": make_mat("Mat_TJ_Gondola_Mint", hex_col("#29c98e"), roughness=0.22, emission_color=hex_col("#3be8a8"), emission_strength=em_gond),

        # Five Avenues European Red-Brick Villa & Verdigris Green Copper Mansard Roof
        "villa_brick": make_mat("Mat_TJ_Villa_Brick", hex_col("#b54534"), roughness=0.70, specular=0.18),
        "villa_cream": make_mat("Mat_TJ_Villa_Cream", hex_col("#f2e8d5"), roughness=0.60, specular=0.24),
        "copper_green": make_mat("Mat_TJ_Copper_Green", hex_col("#3d8575"), roughness=0.40, metallic=0.35, specular=0.50),
        "copper_dark": make_mat("Mat_TJ_Copper_Dark", hex_col("#28594f"), roughness=0.44, metallic=0.35),
        "wrought_iron": make_mat("Mat_TJ_Wrought_Iron", hex_col("#263038"), roughness=0.38, metallic=0.58),
        "brass_gold": make_mat("Mat_TJ_Brass_Gold", hex_col("#e0b248"), roughness=0.26, metallic=0.72),

        # Signs (WebGL contract names!)
        "tj_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#6b1d28"), roughness=0.26, emission_strength=em_sign, image=textures["tj_main_sign"], image_emission=True),
        "tj_vert_sign": make_mat("Mat_PA_Sign", hex_col("#163459"), roughness=0.26, emission_strength=em_sign, image=textures["tj_vert_sign"], image_emission=True),
        "tj_side_sign": make_mat("Mat_Neon_Pink", hex_col("#a8321c"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["tj_side_sign"], image_emission=True),
        "tj_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#1d524e"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["tj_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#c61e2e"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "metro_ocean": make_mat("Mat_TJ_Metro_Ocean", hex_col("#1870c4"), roughness=0.24, metallic=0.20, coat=0.50),
        "taxi_mint": make_mat("Mat_TJ_Taxi_MintBlue", hex_col("#36b2c2"), roughness=0.24, coat=0.56),
        "taxi_silver": make_mat("Mat_TJ_Taxi_Silver", hex_col("#dce3eb"), roughness=0.26, metallic=0.38, coat=0.45),
        "bus_burgundy": make_mat("Mat_TJ_Bus_Burgundy", hex_col("#8f2436"), roughness=0.26, coat=0.48),

        # Haihe Weeping Willows & Golden Ash Trees
        "willow_bark": make_mat("Mat_TJ_Willow_Bark", hex_col("#665341"), roughness=0.84),
        "willow_light": make_mat("Mat_TJ_Willow_Light", hex_col("#6dbd4f"), roughness=0.62),
        "willow_deep": make_mat("Mat_TJ_Willow_Deep", hex_col("#3b8a42"), roughness=0.64),
        "ash_gold": make_mat("Mat_TJ_Ash_Gold", hex_col("#e6b635"), roughness=0.58),
        "ash_amber": make_mat("Mat_TJ_Ash_Amber", hex_col("#d98c2b"), roughness=0.60),
        "flower_gold": make_mat("Mat_TJ_Flower_Gold", hex_col("#f5c838"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Tianjin CTF Finance Centre "Jingubang" (天津周大福金融中心「津沽棒」)
# ---------------------------------------------------------------------------
def _ctf_ring(r, f, n_pts=32):
    """Sculptural 8-fluted gently undulating profile of SOM's Tianjin CTF 'Jingubang'."""
    pts = []
    # Subtle 4-fold rounded-square base morphing into an 8-fluted crystal spire!
    sq_w = 0.065 * (1.0 - f * 0.75)
    flute_w = 0.048 * (1.0 - 0.35 * f)
    for i in range(n_pts):
        t = (i / n_pts) * 2.0 * math.pi
        rad = r * (1.0 + sq_w * math.cos(4.0 * t + math.pi / 4.0) + flute_w * math.cos(8.0 * t))
        pts.append((math.cos(t) * rad, math.sin(t) * rad))
    return pts


def build_tianjin_ctf(root, M):
    cg = make_empty("Landmark_Tianjin_CTF", location=(-2.35, 1.25, 0.0), parent=root)

    # 1. Sculpted Podium Base (r = 0.86, clear of viaduct & Tianjin Eye)
    cyl_obj("CTF_Podium_Base", (0.0, 0.0, 0.16), 0.86, 0.32, M["podium_glass"], vertices=32, bevel=0.014, parent=cg)
    cyl_obj("CTF_Podium_Cap",  (0.0, 0.0, 0.34), 0.90, 0.06, M["pa_steel"], vertices=32, bevel=0.014, parent=cg)

    # 2. Undulating 8-Fluted Tapered Crystal Shaft + Rounded Crown Dome (z = 0.34 .. 5.34)
    z0, z1 = 0.34, 5.34
    n_rings = 26
    n_pts = 32

    def ctf_radius(f):
        # Iconic subtle undulating 'Jingubang' curve: wide anchor -> gentle inward pinch -> slight harmonic swell -> sleek rounded dome!
        wave = 0.045 * math.sin(f * math.pi * 2.4)
        base = 0.74 * (1.0 - 0.44 * (f ** 1.12)) + wave
        if f > 0.84:
            u = (f - 0.84) / 0.16
            base *= math.cos(u * math.pi * 0.48)
        return max(0.06, base)

    bm = bmesh.new()
    rings_v = []
    for ri in range(n_rings + 1):
        f = ri / n_rings
        z = z0 + f * (z1 - z0)
        r = ctf_radius(f)
        pts2 = _ctf_ring(r, f, n_pts=n_pts)
        rings_v.append([bm.verts.new((x, y, z)) for (x, y) in pts2])
    bm.verts.ensure_lookup_table()
    for ri in range(n_rings):
        for i in range(n_pts):
            j = (i + 1) % n_pts
            bm.faces.new([rings_v[ri][i], rings_v[ri][j], rings_v[ri + 1][j], rings_v[ri + 1][i]])
    bm.faces.new(list(reversed(rings_v[0])))
    bm.faces.new(rings_v[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("CTF_Glass_Body", bm, M["pa_glass"], parent=cg, smooth=True)

    # 3. 8 Signature Vertical Silver Curved Architectural Ribs tracing every flute crest to the dome apex!
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi
        pts_rib = []
        for ri in range(n_rings + 1):
            f = ri / n_rings
            z = z0 + f * (z1 - z0)
            sq_w = 0.065 * (1.0 - f * 0.75)
            flute_w = 0.048 * (1.0 - 0.35 * f)
            r = ctf_radius(f) * (1.0 + sq_w * math.cos(4.0 * ang + math.pi / 4.0) + flute_w) * 1.022
            pts_rib.append((math.cos(ang) * r, math.sin(ang) * r, z))
        tube_curve(f"CTF_SilverRib_{k}", pts_rib, 0.020, M["pa_steel"], parent=cg, bevel_res=3)
        if k % 2 == 0:
            led_pts = [(p[0] * 1.022, p[1] * 1.022, p[2]) for p in pts_rib[3:-1]]
            tube_curve(f"CTF_RibLED_{k}", led_pts, 0.013, M["cbd_led_cyan"] if k % 4 == 0 else M["cbd_led_gold"], parent=cg, bevel_res=2)

    # 4. Horizontal Structural Floor Rings & Warm Glowing Office Windows
    rng = random.Random(1202)
    for zi in range(1, 11):
        f = zi / 11.0
        z = z0 + f * (z1 - z0)
        r = ctf_radius(f) * 1.015
        is_belt = zi in (3, 6, 9)
        pts2 = _ctf_ring(r, f, n_pts=32)
        pts3 = [(x, y, z) for (x, y) in pts2] + [(pts2[0][0], pts2[0][1], z)]
        tube_curve(f"CTF_Ring_{zi}", pts3, 0.024 if is_belt else 0.013, M["pa_steel"] if is_belt else M["pa_steel_dark"], parent=cg, bevel_res=2)

        if zi < 10:
            zw = z - 0.22
            fw = max(0.0, f - 0.04)
            rw = ctf_radius(fw) * 1.005
            wpts = _ctf_ring(rw, fw, n_pts=32)
            for wi in range(0, 32, 4):
                if rng.random() < 0.70:
                    wx, wy = wpts[wi]
                    nx_p, ny_p = wpts[(wi + 1) % 32]
                    px_p, py_p = wpts[(wi - 1) % 32]
                    tang = math.atan2(ny_p - py_p, nx_p - px_p)
                    wmat = M["window_lit_warm"] if (zi + wi) % 2 == 0 else M["window_lit_soft"]
                    box_obj(f"CTF_Win_{zi}_{wi}", (wx, wy, zw), (0.17, 0.022, 0.085), wmat, bevel=0.004, rotation=(0, 0, tang), parent=cg)

    # 5. Rounded Crystal Crown Dome Collar + Beacon (z = 5.35)
    for ci, (cf, cmat) in enumerate(((0.88, M["cbd_led_cyan"]), (0.94, M["bamboo_crown"]))):
        cz = z0 + cf * (z1 - z0)
        cr = ctf_radius(cf) * 1.04
        cpts2 = _ctf_ring(cr, cf, n_pts=24)
        cpts3 = [(x, y, cz) for (x, y) in cpts2] + [(cpts2[0][0], cpts2[0][1], cz)]
        tube_curve(f"CTF_CrownLED_{ci}", cpts3, 0.022, cmat, parent=cg, bevel_res=3)
    sphere_obj("CTF_Dome_Crown", (0.0, 0.0, z1 - 0.04), (0.14, 0.14, 0.10), M["bamboo_crown"], subdivisions=3, parent=cg)

    return cg


# ---------------------------------------------------------------------------
# Landmark #2: Tianjin Eye Ferris Wheel on Yongle Bridge (天津之眼摩天轮!!)
# ---------------------------------------------------------------------------
def build_tianjin_eye(root, M):
    """Unmistakable giant circular white-silver Ferris wheel on Yongle Bridge over Haihe River!"""
    # Centered at (0.24, 1.48), yaw +34 deg so the wheel face turns dramatically toward hero isometric camera (+14.4, -14.4, +12.2)!
    # Horizontal extent: dx <= 0.94, dy <= 0.68 -> y_max = 1.48 + 0.72 = 2.20 <= 2.42, x_max = 1.18 < 1.30 (Road B)!
    eg = make_empty("Landmark_Tianjin_Eye", location=(0.24, 1.48, 0.0), parent=root)
    eg.rotation_euler = (0.0, 0.0, math.radians(34.0))

    # 1. Haihe River Plinth & Yongle Steel Arch Bridge Deck!
    box_obj("TE_River_Basin", (0.0, 0.0, 0.07), (1.76, 1.02, 0.14), M["bridge_stone"], bevel=0.015, parent=eg)
    box_obj("TE_Haihe_Water", (0.0, 0.0, 0.125), (1.62, 0.86, 0.05), M["haihe_water"], bevel=0.008, parent=eg)
    # Twin Stone Bridge Piers standing in Haihe River
    for sx_s in (-0.64, 0.64):
        box_obj(f"TE_Pier_{sx_s:.2f}", (sx_s, 0.0, 0.34), (0.24, 0.76, 0.56), M["bridge_stone"], bevel=0.016, parent=eg)
    # Curved Yongle Bridge Deck spanning between piers at z = 0.64
    deck_pts = [(-0.88, 0.0, 0.54), (-0.42, 0.0, 0.64), (0.0, 0.0, 0.68), (0.42, 0.0, 0.64), (0.88, 0.0, 0.54)]
    tube_curve("TE_Bridge_Deck", deck_pts, 0.16, M["wheel_steel"], parent=eg, bevel_res=3)
    # Bridge glowing cyan architectural edge rails
    for ry in (-0.28, 0.28):
        box_obj(f"TE_BridgeRail_{ry:.2f}", (0.0, ry, 0.72), (1.68, 0.035, 0.08), M["wheel_white"], bevel=0.008, parent=eg)
        box_obj(f"TE_BridgeLED_{ry:.2f}",  (0.0, ry, 0.65), (1.64, 0.025, 0.025), M["cbd_led_cyan"], bevel=0.004, parent=eg)

    # 2. Iconic Twin A-Frame Steel Support Legs rising from bridge piers to central hub at z = 2.44!
    z_hub = 2.44
    R_out = 1.08
    R_in = 0.94
    for y_side, tag in ((-0.22, "F"), (0.22, "B")):
        # Left & right inclined A-frame legs
        tube_curve(f"TE_ALegL_{tag}", [(-0.62, y_side * 1.15, 0.58), (-0.04, y_side * 0.72, z_hub)], 0.046, M["wheel_white"], parent=eg, bevel_res=3)
        tube_curve(f"TE_ALegR_{tag}", [( 0.62, y_side * 1.15, 0.58), ( 0.04, y_side * 0.72, z_hub)], 0.046, M["wheel_white"], parent=eg, bevel_res=3)
    # Horizontal cross-braces between A-frame legs + Central Axle Hub!
    for zb, xs in ((1.15, 0.44), (1.78, 0.24)):
        cyl_obj(f"TE_CrossL_{zb:.2f}", (-xs, 0.0, zb), 0.024, 0.48, M["wheel_steel"], vertices=10, rotation=(math.radians(90), 0, 0), parent=eg)
        cyl_obj(f"TE_CrossR_{zb:.2f}", ( xs, 0.0, zb), 0.024, 0.48, M["wheel_steel"], vertices=10, rotation=(math.radians(90), 0, 0), parent=eg)

    cyl_obj("TE_Axle_Hub", (0.0, 0.0, z_hub), 0.14, 0.42, M["wheel_white"], vertices=20, rotation=(math.radians(90), 0, 0), parent=eg)
    cyl_obj("TE_Hub_GlowF", (0.0, -0.215, z_hub), 0.095, 0.025, M["cbd_led_magenta"], vertices=18, rotation=(math.radians(90), 0, 0), parent=eg)
    cyl_obj("TE_Hub_GlowB", (0.0,  0.215, z_hub), 0.095, 0.025, M["cbd_led_magenta"], vertices=18, rotation=(math.radians(90), 0, 0), parent=eg)

    # 3. Giant Circular Double-Rim Truss Wheel (X-Z plane, depth along Y = ±0.085)!
    n_seg = 40
    for y_off, tag in ((-0.085, "F"), (0.085, "B")):
        out_pts = [(math.cos(k / n_seg * 2 * math.pi) * R_out, y_off, z_hub + math.sin(k / n_seg * 2 * math.pi) * R_out) for k in range(n_seg + 1)]
        in_pts  = [(math.cos(k / n_seg * 2 * math.pi) * R_in,  y_off, z_hub + math.sin(k / n_seg * 2 * math.pi) * R_in)  for k in range(n_seg + 1)]
        tube_curve(f"TE_OuterRim_{tag}", out_pts, 0.028, M["wheel_white"], parent=eg, bevel_res=3)
        tube_curve(f"TE_InnerRim_{tag}", in_pts,  0.020, M["wheel_steel"], parent=eg, bevel_res=2)

    # Glowing Tianjin Eye Night Light-Show Rim Ring!
    led_out = [(math.cos(k / n_seg * 2 * math.pi) * (R_out + 0.024), 0.0, z_hub + math.sin(k / n_seg * 2 * math.pi) * (R_out + 0.024)) for k in range(n_seg + 1)]
    tube_curve("TE_Rim_LED_Cyan", led_out, 0.018, M["cbd_led_cyan"], parent=eg, bevel_res=3)
    led_in = [(math.cos(k / n_seg * 2 * math.pi) * (R_in - 0.020), 0.0, z_hub + math.sin(k / n_seg * 2 * math.pi) * (R_in - 0.020)) for k in range(n_seg + 1)]
    tube_curve("TE_Rim_LED_Gold", led_in, 0.014, M["cbd_led_gold"], parent=eg, bevel_res=2)

    # 4. 16 Crisp Radial Spokes + Rim Cross-Struts + 16 Colorful Glowing Passenger Gondolas!
    n_gond = 16
    gond_mats = [M["gondola_cyan"], M["gondola_coral"], M["gondola_gold"], M["gondola_mint"]]
    for k in range(n_gond):
        ang = (k / n_gond) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        # Paired tension spokes from hub to outer rim
        for y_off, tag in ((-0.085, "F"), (0.085, "B")):
            p0 = (ca * 0.12, y_off * 1.4, z_hub + sa * 0.12)
            p1 = (ca * R_out, y_off, z_hub + sa * R_out)
            tube_curve(f"TE_Spoke_{tag}_{k}", [p0, p1], 0.011, M["wheel_white"], parent=eg, bevel_res=2)
        # Rim cross-bar connecting front & back rims
        px, pz = ca * R_out, z_hub + sa * R_out
        cyl_obj(f"TE_RimBar_{k}", (px, 0.0, pz), 0.016, 0.22, M["wheel_steel"], vertices=8, rotation=(math.radians(90), 0, 0), parent=eg)

        # Glowing Passenger Capsule Gondola hanging cleanly outward/vertical at each station!
        gx = ca * (R_out + 0.09)
        gz = z_hub + sa * (R_out + 0.09)
        gmat = gond_mats[k % len(gond_mats)]
        # Capsule shell + glowing cabin band
        sphere_obj(f"TE_Gondola_{k}", (gx, 0.0, gz), (0.072, 0.085, 0.082), gmat, subdivisions=2, parent=eg)
        cyl_obj(f"TE_GondCap_{k}", (gx, 0.0, gz + 0.068), 0.048, 0.025, M["wheel_white"], vertices=10, parent=eg)

    return eg


# ---------------------------------------------------------------------------
# Hero Street Building: Five Avenues European Red-Brick Villa & Jinmen Teahouse
# ---------------------------------------------------------------------------
def build_five_avenues_villa(root, M):
    vg = make_empty("Hero_Five_Avenues_Villa", location=(-0.34, -0.20, 0.0), parent=root)
    W, D = 2.14, 1.12
    H_g, H_u = 0.78, 0.88

    # 1. Ground Floor: Cream Stone European Arched Arcade + Warm Café & Teahouse Windows
    box_obj("FA_Ground_Core", (0.0, 0.06, H_g / 2.0), (W - 0.08, D - 0.14, H_g), M["villa_cream"], bevel=0.020, parent=vg)
    box_obj("FA_Shop_Glow",   (0.0, -D / 2.0 + 0.10, 0.39), (W - 0.36, 0.05, 0.54), M["shop_interior"], bevel=0.008, parent=vg)

    # 4 Cream-Stone & Red-Brick European Arcade Columns + Arched Keystones
    for idx, px in enumerate((-0.96, -0.32, 0.32, 0.96)):
        box_obj(f"FA_Pillar_{idx}", (px, -D / 2.0 + 0.06, H_g / 2.0), (0.14, 0.14, H_g), M["villa_brick"], bevel=0.014, parent=vg)
        box_obj(f"FA_PillarBase_{idx}", (px, -D / 2.0 + 0.06, 0.08), (0.19, 0.19, 0.16), M["villa_cream"], bevel=0.014, parent=vg)
        box_obj(f"FA_PillarCap_{idx}", (px, -D / 2.0 + 0.06, H_g - 0.05), (0.19, 0.19, 0.08), M["villa_cream"], bevel=0.012, parent=vg)
    box_obj("FA_Arcade_Lintel", (0.0, -D / 2.0 + 0.06, H_g - 0.06), (W + 0.04, 0.18, 0.12), M["villa_cream"], bevel=0.014, parent=vg)
    # Wrought-iron café window mullions
    for mx in (-0.64, 0.0, 0.64):
        box_obj(f"FA_ArchKey_{mx:.2f}", (mx, -D / 2.0 - 0.01, H_g - 0.06), (0.11, 0.05, 0.14), M["villa_cream"], bevel=0.010, parent=vg)
        box_obj(f"FA_Mullion_{mx:.2f}", (mx, -D / 2.0 + 0.07, 0.39), (0.026, 0.03, 0.54), M["wrought_iron"], bevel=0.004, parent=vg)

    # Five Avenues Outdoor Teahouse Bistro Tables (y = -0.92, strictly inside sidewalk y >= -1.12!)
    for idx, tx in enumerate((-0.62, 0.02)):
        cyl_obj(f"FA_Table_{idx}", (tx, -D / 2.0 - 0.14, 0.19), 0.10, 0.024, M["villa_cream"], vertices=16, parent=vg)
        cyl_obj(f"FA_TableLeg_{idx}", (tx, -D / 2.0 - 0.14, 0.095), 0.018, 0.18, M["wrought_iron"], vertices=10, parent=vg)
        cyl_obj(f"FA_TeaSet_{idx}", (tx + 0.01, -D / 2.0 - 0.14, 0.224), 0.034, 0.040, M["brass_gold"], vertices=12, parent=vg)
        for dx in (-0.13, 0.13):
            cyl_obj(f"FA_Chair_{idx}_{dx:.2f}", (tx + dx, -D / 2.0 - 0.14, 0.10), 0.040, 0.11, M["stool_red"], vertices=12, parent=vg)

    # 2. Second Floor: European Red-Brick Masonry + Cream Stone Quoins & Arched French Windows
    z_u = H_g + H_u / 2.0
    box_obj("FA_Upper_Brick", (0.0, 0.0, z_u), (W, D, H_u), M["villa_brick"], bevel=0.022, parent=vg)
    box_obj("FA_Mid_Cornice", (0.0, 0.0, H_g + 0.02), (W + 0.10, D + 0.10, 0.075), M["villa_cream"], bevel=0.016, parent=vg)
    box_obj("FA_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.02), (W + 0.14, D + 0.14, 0.09), M["villa_cream"], bevel=0.018, parent=vg)

    # Cream corner quoins
    for sx_s in (-1, 1):
        for qz in (H_g + 0.20, H_g + 0.44, H_g + 0.68):
            box_obj(f"FA_Quoin_{sx_s}_{qz:.2f}", (sx_s * (W / 2.0 - 0.04), -D / 2.0 - 0.01, qz), (0.14, 0.04, 0.12), M["villa_cream"], bevel=0.008, parent=vg)

    # 3 European French Windows + Wrought-Iron Balcony Railings
    for bi, bx in enumerate((-0.68, 0.0, 0.68)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"FA_UpWin_{bi}", (bx, -D / 2.0 - 0.012, z_u + 0.02), (0.40, 0.04, 0.50), wmat, bevel=0.008, parent=vg)
        box_obj(f"FA_UpMullV_{bi}", (bx, -D / 2.0 - 0.026, z_u + 0.02), (0.024, 0.022, 0.50), M["villa_cream"], bevel=0.004, parent=vg)
        box_obj(f"FA_UpMullH_{bi}", (bx, -D / 2.0 - 0.026, z_u + 0.08), (0.40, 0.022, 0.024), M["villa_cream"], bevel=0.004, parent=vg)
        box_obj(f"FA_UpPed_{bi}",   (bx, -D / 2.0 - 0.026, z_u + 0.30), (0.46, 0.06, 0.065), M["villa_cream"], bevel=0.010, parent=vg)
        box_obj(f"FA_UpSill_{bi}",  (bx, -D / 2.0 - 0.042, z_u - 0.24), (0.48, 0.08, 0.045), M["villa_cream"], bevel=0.008, parent=vg)
        box_obj(f"FA_UpRail_{bi}",  (bx, -D / 2.0 - 0.065, z_u - 0.15), (0.44, 0.018, 0.020), M["wrought_iron"], bevel=0.004, parent=vg)

    # Side-Right Elevation (facing Road B) with matching cream mullions & header
    box_obj("FA_SideWin_U", (W / 2.0 + 0.01, 0.06, z_u + 0.02), (0.04, 0.44, 0.48), M["window_lit_warm"], bevel=0.008, parent=vg)
    box_obj("FA_SideMullV_U", (W / 2.0 + 0.026, 0.06, z_u + 0.02), (0.022, 0.024, 0.48), M["villa_cream"], bevel=0.004, parent=vg)
    box_obj("FA_SideMullH_U", (W / 2.0 + 0.026, 0.06, z_u + 0.08), (0.022, 0.44, 0.024), M["villa_cream"], bevel=0.004, parent=vg)
    box_obj("FA_SidePed_U",  (W / 2.0 + 0.026, 0.06, z_u + 0.29), (0.06, 0.50, 0.060), M["villa_cream"], bevel=0.010, parent=vg)
    box_obj("FA_SideSill_U", (W / 2.0 + 0.03, 0.06, z_u - 0.23), (0.08, 0.50, 0.045), M["villa_cream"], bevel=0.008, parent=vg)
    box_obj("FA_SideWin_G", (W / 2.0 - 0.03, 0.12, 0.39), (0.04, 0.44, 0.46), M["shop_interior"], bevel=0.008, parent=vg)

    # 3. Signature Verdigris Green Copper Mansard Roof + European Dormers & Brass Finial Cresting!
    z_r = H_g + H_u + 0.06
    # Tapered mansard loft
    bm = bmesh.new()
    hx0, hy0 = W * 0.50, D * 0.50
    hx1, hy1 = W * 0.39, D * 0.36
    zb, zt = z_r, z_r + 0.42
    vb = [bm.verts.new(p) for p in ((-hx0, -hy0, zb), (hx0, -hy0, zb), (hx0, hy0, zb), (-hx0, hy0, zb))]
    vt = [bm.verts.new(p) for p in ((-hx1, -hy1, zt), (hx1, -hy1, zt), (hx1, hy1, zt), (-hx1, hy1, zt))]
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("FA_Copper_Mansard", bm, M["copper_green"], parent=vg, smooth=False)
    box_obj("FA_Mansard_Crest", (0.0, 0.0, zt + 0.04), (hx1 * 2.0 + 0.04, hy1 * 2.0 + 0.04, 0.065), M["copper_dark"], bevel=0.014, parent=vg)
    # Brass roof ridge cresting & finials
    box_obj("FA_Roof_Rail", (0.0, -hy1 + 0.02, zt + 0.10), (hx1 * 1.9, 0.025, 0.06), M["brass_gold"], bevel=0.005, parent=vg)
    for fx in (-hx1 + 0.06, 0.0, hx1 - 0.06):
        sphere_obj(f"FA_RoofFinial_{fx:.2f}", (fx, -hy1 + 0.02, zt + 0.16), 0.045, M["brass_gold"], subdivisions=2, parent=vg)
    # Twin European Front Dormer Windows
    for dx in (-0.56, 0.56):
        box_obj(f"FA_DormerBody_{dx:.2f}", (dx, -D / 2.0 + 0.16, z_r + 0.20), (0.30, 0.22, 0.26), M["villa_cream"], bevel=0.014, parent=vg)
        box_obj(f"FA_DormerWin_{dx:.2f}",  (dx, -D / 2.0 + 0.045, z_r + 0.20), (0.18, 0.03, 0.16), M["window_lit_soft"], bevel=0.005, parent=vg)
        box_obj(f"FA_DormerCap_{dx:.2f}",  (dx, -D / 2.0 + 0.16, z_r + 0.35), (0.35, 0.26, 0.055), M["copper_dark"], bevel=0.012, parent=vg)

    # 4. Crisp Native Chinese Signs via sign_box!
    # Main Fascia: 津门五大道
    sign_box("Sign_TJ_Main", (0.0, -D / 2.0 - 0.065, H_g + 0.03), (1.28, 0.07, 0.36), M["tj_main_sign"], M["brass_gold"], face_axis="y", parent=vg)
    # Left Vertical Sign: 天津眼
    sign_box("Sign_TJ_Vert", (-W / 2.0 - 0.18, -D / 2.0 + 0.02, H_g + 0.44), (0.28, 0.08, 0.72), M["tj_vert_sign"], M["brass_gold"], face_axis="y", parent=vg)
    for bz in (H_g + 0.24, H_g + 0.64):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.01, -D / 2.0 + 0.02, bz), (0.14, 0.036, 0.036), M["wrought_iron"], bevel=0.005, parent=vg)
    # Side Plaque facing Road B: 煎饼果子
    sign_box("Sign_TJ_Side", (W / 2.0 + 0.045, 0.12, H_g + 0.03), (0.07, 0.66, 0.26), M["tj_side_sign"], M["brass_gold"], face_axis="x", parent=vg)

    # 5. Rich 360° Back Elevation (Windows, Back Courtyard Door, AC Units & 海河畔 Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"FA_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.01, z_u + 0.04), (0.30, 0.036, 0.34), M["window_lit_soft"], bevel=0.008, parent=vg)
        box_obj(f"FA_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.03, z_u - 0.14), (0.36, 0.06, 0.036), M["villa_cream"], bevel=0.006, parent=vg)
    box_obj("FA_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.38, 0.04, 0.62), M["copper_dark"], bevel=0.008, parent=vg)
    sign_box("Sign_TJ_Back", (0.0, D / 2.0 + 0.06, 0.78), (0.64, 0.065, 0.25), M["tj_back_sign"], M["copper_green"], face_axis="y", parent=vg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"FA_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=vg)
        cyl_obj(f"FA_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=vg)

    # 6. 4 Swaying Red Lanterns (Anim_Lantern_0..3) strictly inside sidewalk (y = -0.20 - 0.68 = -0.88)
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lan = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=vg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lan)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lan)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.035, 0.020, M["brass_gold"], vertices=10, parent=lan)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.031, 0.020, M["brass_gold"], vertices=10, parent=lan)

    return vg


# ---------------------------------------------------------------------------
# Tianjin Street DNA: European Iron Shelter (RIGHT), TJ Totem, Willows & Ash Trees
# ---------------------------------------------------------------------------
def build_tianjin_street_features(root, M):
    fg = make_empty("Tianjin_Street_Features", parent=root)

    # 1. European Wrought-Iron & Verdigris-Copper Bus Shelter on RIGHT sidewalk (3.44, 1.08)
    shg = make_empty("Euro_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["bridge_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["wrought_iron"], vertices=12, parent=shg)
    box_obj("Shelter_RoofBase", (0.0, -0.02, 0.88), (1.42, 0.58, 0.065), M["copper_green"], bevel=0.022, parent=shg)
    box_obj("Shelter_RoofCrest", (0.0, -0.02, 0.935), (1.18, 0.34, 0.050), M["brass_gold"], bevel=0.016, parent=shg)
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["wrought_iron"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["wood_dark"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["wrought_iron"], bevel=0.005, parent=shg)

    # 2. Tianjin Metro Crimson 'TJ' Totem on main plaza
    mg = make_empty("Tianjin_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["wrought_iron"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["brass_gold"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked cleanly at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["villa_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["metro_ocean"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Haihe River Weeping Willows (style="willow") & Golden Ash Trees (style="round")!
    willow_mats = [M["willow_light"], M["willow_deep"]]
    ash_mats = [M["ash_gold"], M["ash_amber"], M["willow_light"]]
    build_tree_generic("Tree_Willow_Boulevard", (-2.55, -3.35, 0.0), 1.00, M["willow_bark"], willow_mats, M, fg, seed=61, style="willow")
    build_tree_generic("Tree_Ash_BackPlaza",    (-3.36, -0.15, 0.0), 0.96, M["willow_bark"], ash_mats,    M, fg, seed=62, style="round")
    build_tree_generic("Tree_Willow_RightFront",( 3.44, -3.32, 0.0), 0.80, M["willow_bark"], willow_mats, M, fg, seed=63, style="willow")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_tianjin_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_tianjin_textures()
    M = create_tianjin_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=1201, bush_accent_mat=M["flower_gold"])
    build_tianjin_ctf(root, M)
    build_tianjin_eye(root, M)
    build_five_avenues_villa(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["metro_ocean"],
        portal_accent_mat=M["metro_ocean"],
        flower_mats=[M["flower_gold"], M["willow_light"], M["gondola_coral"]],
        seed=1203,
    )
    build_tianjin_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["wrought_iron"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Tianjin Classic Mint-Blue & Silver Taxi + Five Avenues Burgundy-Cream Shuttle Van
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_mint"], M["taxi_silver"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["bus_burgundy"], M["villa_cream"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.05, 1.95, 5.80), loc2=(1.60, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="tianjin",
        opts=opts,
        sky_top="#7eb4e6",
        sky_mid="#d4e6f6",
        sky_bot="#f2ece0",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_tianjin_diorama()
