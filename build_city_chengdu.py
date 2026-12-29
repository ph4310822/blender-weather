"""Chengdu (成都) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Tianfu Panda Tower / West Pearl TV Tower (天府熊猫塔) — sleek white-silver multi-shaft broadcast
                tower with curved lotus-shaped golden-cyan observation pod (z ≈ 3.5), glass dome, rainbow/cyan LED
                rings & soaring broadcast needle spire (z ≈ 6.0)
  - Back-Right: Chengdu IFS Climbing Giant Panda Building (成都 IFS 爬墙熊猫大厦) — sleek modern faceted champagne-
                stone & sapphire-glass luxury tower WITH an adorable, unmistakable 3D Giant Panda sculpture clinging
                playfully over the top roof parapet edge!
  - Front-Ctr:  Kuanzhai Alley / Taikoo Li Bamboo-Courtyard Teahouse (宽窄巷子盖碗茶馆) — Western Sichuan grey-brick
                & warm cedar wood eaves, bamboo-screen ground showcase, outdoor bamboo tea tables with gaiwan tea
                sets, 4 swaying lanterns, crisp CoreText signs (成都茶馆 / 宽窄巷 / 太古里 / 锦里街) & 360° back wall
  - Elevated:   Chengdu Metro (white + vibrant cyan-blue stripe) + hibiscus & bamboo viaduct planters
  - Street:     Chengdu Mint-Green & White Taxi + blue-white electric shuttle, Chengdu Metro blue-white 'CD' totem,
                cedar-timber Sichuan bus shelter on RIGHT sidewalk (3.44, 1.08), lush Green Bamboo Groves + pink
                hibiscus accents, warm Sichuan red-basin earth soil base

Outputs:
  models/chengdu.blend, models/chengdu.glb, models/chengdu_preview.png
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


def generate_chengdu_textures():
    textures = generate_common_textures(seed=3099, sidewalk_tint=(0.81, 0.80, 0.77))

    textures["cd_main_sign"] = make_cjk_sign_image(
        "Tex_CD_Main_Sign",
        "成都茶馆",
        bg_hex="#184734",
        fg_hex="#ffe88a",
        border_hex="#d9b24c",
        width=576,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["cd_vert_sign"] = make_cjk_sign_image(
        "Tex_CD_Vert_Sign",
        "宽窄巷",
        bg_hex="#472a1c",
        fg_hex="#fff0bf",
        border_hex="#d9a646",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    textures["cd_side_sign"] = make_cjk_sign_image(
        "Tex_CD_Side_Sign",
        "太古里",
        bg_hex="#1f3b4d",
        fg_hex="#f7f4e8",
        border_hex="#45c8e6",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    textures["cd_back_sign"] = make_cjk_sign_image(
        "Tex_CD_Back_Sign",
        "锦里街",
        bg_hex="#731b22",
        fg_hex="#ffe68c",
        border_hex="#f0b83a",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_CD_Metro_Logo",
        "CD",
        bg_hex="#1278c9",
        fg_hex="#ffffff",
        border_hex="#69d2ff",
    )
    return textures


def create_chengdu_materials(textures, night_mode=False):
    M = create_base_materials(
        textures,
        soil_mid_hex="#c46d49",
        soil_dark_hex="#694238",
        night_mode=night_mode,
    )
    em_sign = 2.6 if night_mode else 0.18

    M.update({
        # Tianfu Panda Tower & IFS Luxury Tower
        "tower_white": make_mat("Mat_CD_Tower_White", hex_col("#eef2f6"), roughness=0.28, metallic=0.42, specular=0.62),
        "tower_silver": make_mat("Mat_CD_Tower_Silver", hex_col("#c8d2de"), roughness=0.32, metallic=0.58),
        "ifs_champagne": make_mat("Mat_CD_IFS_Champagne", hex_col("#dfd3be"), roughness=0.36, metallic=0.24, specular=0.48),
        "ifs_trim": make_mat("Mat_CD_IFS_Trim", hex_col("#b09a76"), roughness=0.34, metallic=0.44),

        # Iconic IFS Giant Panda Sculpture Materials!
        "panda_white": make_mat("Mat_CD_Panda_White", hex_col("#fafaf7"), roughness=0.52, specular=0.20),
        "panda_black": make_mat("Mat_CD_Panda_Black", hex_col("#1a1c22"), roughness=0.54, specular=0.22),

        # Western Sichuan Kuanzhai Alley Architecture
        "chuan_brick": make_mat("Mat_CD_Chuan_Brick", hex_col("#767a80"), roughness=0.76, specular=0.18),
        "chuan_plaster": make_mat("Mat_CD_Chuan_Plaster", hex_col("#ede7da"), roughness=0.66),
        "chuan_cedar": make_mat("Mat_CD_Chuan_Cedar", hex_col("#7d4827"), roughness=0.52),
        "chuan_tile": make_mat("Mat_CD_Chuan_Tile", hex_col("#373d47"), roughness=0.54),
        "bamboo_screen": make_mat("Mat_CD_Bamboo_Screen", hex_col("#c7a663"), roughness=0.58),
        "bamboo_culm": make_mat("Mat_CD_Bamboo_Culm", hex_col("#4c9e44"), roughness=0.46),
        "bamboo_leaf_deep": make_mat("Mat_CD_Bamboo_Deep", hex_col("#247837"), roughness=0.58),
        "bamboo_leaf_light": make_mat("Mat_CD_Bamboo_Light", hex_col("#54b84b"), roughness=0.56),
        "hibiscus_pink": make_mat("Mat_CD_Hibiscus_Pink", hex_col("#f2558d"), roughness=0.46),
        "hibiscus_peach": make_mat("Mat_CD_Hibiscus_Peach", hex_col("#ff91a8"), roughness=0.48),
        "gaiwan_jade": make_mat("Mat_CD_Gaiwan_Jade", hex_col("#84d4b6"), roughness=0.22, coat=0.5),

        # Signs (WebGL contract names!)
        "cd_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#184734"), roughness=0.26, emission_strength=em_sign, image=textures["cd_main_sign"], image_emission=True),
        "cd_vert_sign": make_mat("Mat_PA_Sign", hex_col("#472a1c"), roughness=0.26, emission_strength=em_sign, image=textures["cd_vert_sign"], image_emission=True),
        "cd_side_sign": make_mat("Mat_Neon_Pink", hex_col("#1f3b4d"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["cd_side_sign"], image_emission=True),
        "cd_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#731b22"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["cd_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#1278c9"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "metro_cyan": make_mat("Mat_CD_Metro_Cyan", hex_col("#16a6e0"), roughness=0.24, metallic=0.20, coat=0.50),
        "taxi_mint": make_mat("Mat_CD_Taxi_Mint", hex_col("#28b88a"), roughness=0.22, coat=0.58),
        "shuttle_blue": make_mat("Mat_CD_Shuttle_Blue", hex_col("#2274c4"), roughness=0.26, coat=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Tianfu Panda Tower / West Pearl TV Tower (天府熊猫塔)
# ---------------------------------------------------------------------------
def build_tianfu_panda_tower(root, M):
    tg = make_empty("Landmark_Tianfu_Panda_Tower", location=(-2.35, 1.26, 0.0), parent=root)

    # 1. Terraced Circular Riverfront Base & Atrium Plinth (r = 0.88, y_max = 2.14 <= 2.42!)
    cyl_obj("TP_Base_Stone", (0.0, 0.0, 0.08), 0.90, 0.16, M["planter_stone"], vertices=28, bevel=0.014, parent=tg)
    cyl_obj("TP_Base_Glass", (0.0, 0.0, 0.28), 0.74, 0.28, M["podium_glass"], vertices=28, bevel=0.012, parent=tg)
    cyl_obj("TP_Base_Ring",  (0.0, 0.0, 0.43), 0.78, 0.06, M["tower_white"], vertices=28, bevel=0.010, parent=tg)
    cyl_obj("TP_Base_LED",   (0.0, 0.0, 0.46), 0.80, 0.024, M["cbd_led_cyan"], vertices=28, parent=tg)

    # 2. Sleek Multi-Shaft Concrete & Silver Tower Trunk (central core + 4 graceful flared buttress legs!)
    cyl_obj("TP_Core_Shaft", (0.0, 0.0, 1.98), 0.22, 3.16, M["tower_white"], vertices=20, radius2=0.17, parent=tg)
    for k in range(4):
        th = (k / 4.0) * 2.0 * math.pi + math.radians(45.0)
        ca, sa = math.cos(th), math.sin(th)
        pts = [
            (ca * 0.64, sa * 0.64, 0.36),
            (ca * 0.44, sa * 0.44, 1.10),
            (ca * 0.28, sa * 0.28, 2.20),
            (ca * 0.24, sa * 0.24, 3.32),
        ]
        tube_curve(f"TP_Buttress_{k}", pts, 0.072, M["tower_white"], parent=tg, bevel_res=3, radii=[1.25, 1.05, 0.85, 0.75])
        # Vertical Cyan/Magenta LED Spine along each exterior buttress!
        led_pts = [(p[0] * 1.12, p[1] * 1.12, p[2]) for p in pts]
        tube_curve(f"TP_ShaftLED_{k}", led_pts, 0.018, M["cbd_led_cyan"] if k % 2 == 0 else M["cbd_led_magenta"], parent=tg, bevel_res=2)

    # Horizontal Steel Structural Collar Rings on the Shaft
    for idx, (rz, rr) in enumerate(((1.12, 0.47), (1.92, 0.33), (2.74, 0.27))):
        cyl_obj(f"TP_Collar_{idx}", (0.0, 0.0, rz), rr, 0.065, M["tower_silver"], vertices=24, parent=tg)
        cyl_obj(f"TP_CollarLED_{idx}", (0.0, 0.0, rz + 0.04), rr + 0.015, 0.022, M["cbd_led_gold"], vertices=24, parent=tg)

    # 3. Iconic Curved Lotus-Shaped Golden-Cyan Observation Pod (z ≈ 3.30 .. 4.18)!
    cyl_obj("TP_Pod_BowlLow",  (0.0, 0.0, 3.44), 0.24, 0.28, M["tower_white"], vertices=28, radius2=0.60, parent=tg)
    cyl_obj("TP_Pod_LED_Bot",  (0.0, 0.0, 3.58), 0.63, 0.032, M["cbd_led_cyan"], vertices=28, parent=tg)
    # Main panoramic sapphire-glass observation deck + warm interior ring!
    cyl_obj("TP_Pod_Glass",    (0.0, 0.0, 3.74), 0.62, 0.28, M["pa_glass"], vertices=28, radius2=0.66, parent=tg)
    cyl_obj("TP_Pod_WarmGlow", (0.0, 0.0, 3.74), 0.642, 0.14, M["window_lit_warm"], vertices=28, parent=tg)
    # Vertical silver mullions around the lotus pod
    for k in range(12):
        th = (k / 12.0) * 2.0 * math.pi
        box_obj(
            f"TP_PodMullion_{k}",
            (math.cos(th) * 0.65, math.sin(th) * 0.65, 3.74),
            (0.025, 0.036, 0.30),
            M["tower_white"],
            bevel=0.004,
            rotation=(0, 0, th),
            parent=tg,
        )
    # Upper Lotus Crown Rim + Rainbow Magenta/Cyan LED Rings + Glass Dome Cap!
    cyl_obj("TP_Pod_Rim",      (0.0, 0.0, 3.92), 0.68, 0.08, M["tower_white"], vertices=28, radius2=0.58, parent=tg)
    cyl_obj("TP_Pod_LED_Top",  (0.0, 0.0, 3.96), 0.69, 0.032, M["cbd_led_magenta"], vertices=28, parent=tg)
    cyl_obj("TP_Pod_Dome",     (0.0, 0.0, 4.10), 0.52, 0.26, M["bamboo_glass"], vertices=24, radius2=0.22, parent=tg)
    cyl_obj("TP_Pod_CrownLED", (0.0, 0.0, 4.24), 0.24, 0.036, M["bamboo_crown"], vertices=24, parent=tg)

    # 4. Soaring Broadcast Needle Spire (up to z = 6.02!)
    cyl_obj("TP_Spire_Low",  (0.0, 0.0, 4.60), 0.14, 0.74, M["tower_white"], vertices=16, radius2=0.085, parent=tg)
    cyl_obj("TP_Spire_Ring1",(0.0, 0.0, 4.84), 0.13, 0.06, M["cbd_led_cyan"], vertices=16, parent=tg)
    cyl_obj("TP_Spire_Mid",  (0.0, 0.0, 5.22), 0.075, 0.58, M["tower_silver"], vertices=14, radius2=0.035, parent=tg)
    cyl_obj("TP_Spire_Ring2",(0.0, 0.0, 5.42), 0.070, 0.05, M["cbd_led_magenta"], vertices=14, parent=tg)
    cyl_obj("TP_Spire_Tip",  (0.0, 0.0, 5.74), 0.028, 0.56, M["tower_white"], vertices=12, radius2=0.007, parent=tg)
    sphere_obj("TP_Spire_Beacon", (0.0, 0.0, 6.03), 0.038, M["bamboo_crown"], subdivisions=2, parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Landmark #2: Chengdu IFS Climbing Giant Panda Building (成都 IFS 爬墙熊猫大厦)
# ---------------------------------------------------------------------------
def build_ifs_panda_building(root, M):
    # Back-right: x in [-0.52, 1.00], y in [0.80, 2.26] -> y_max = 2.26 <= 2.42!
    ig = make_empty("Landmark_Chengdu_IFS", location=(0.24, 1.52, 0.0), parent=root)
    W, D, H = 1.48, 1.38, 3.12

    # 1. Luxury Glass Retail Podium Base (z = 0.0 .. 0.72)
    box_obj("IFS_Podium_Glass", (0.0, 0.0, 0.34), (W + 0.08, D + 0.06, 0.68), M["podium_glass"], bevel=0.020, parent=ig)
    box_obj("IFS_Podium_Frame", (0.0, 0.0, 0.70), (W + 0.12, D + 0.10, 0.07), M["ifs_champagne"], bevel=0.014, parent=ig)
    box_obj("IFS_Podium_LED",   (0.0, -D / 2.0 - 0.05, 0.70), (W + 0.08, 0.028, 0.028), M["cbd_led_gold"], bevel=0.005, parent=ig)

    # 2. Faceted Champagne-Stone & Sapphire-Glass Main Luxury Tower (z = 0.70 .. 3.12)
    z_m = 0.70 + (H - 0.70) * 0.5
    h_m = H - 0.70
    box_obj("IFS_Tower_Glass", (0.0, 0.0, z_m), (W, D, h_m), M["bamboo_glass"], bevel=0.032, parent=ig)
    # Sleek champagne stone vertical fins & setback crown framing!
    for sx in (-W * 0.48, -W * 0.16, W * 0.16, W * 0.48):
        box_obj(f"IFS_FinF_{sx:.2f}", (sx, -D / 2.0 - 0.015, z_m), (0.075, 0.055, h_m + 0.04), M["ifs_champagne"], bevel=0.008, parent=ig)
        box_obj(f"IFS_FinB_{sx:.2f}", (sx,  D / 2.0 + 0.015, z_m), (0.075, 0.055, h_m + 0.04), M["ifs_champagne"], bevel=0.008, parent=ig)
    for sy in (-D * 0.44, 0.0, D * 0.44):
        box_obj(f"IFS_FinR_{sy:.2f}", ( W / 2.0 + 0.015, sy, z_m), (0.055, 0.075, h_m + 0.04), M["ifs_champagne"], bevel=0.008, parent=ig)
        box_obj(f"IFS_FinL_{sy:.2f}", (-W / 2.0 - 0.015, sy, z_m), (0.055, 0.075, h_m + 0.04), M["ifs_champagne"], bevel=0.008, parent=ig)

    # Horizontal Champagne Bands + Warm Lit Luxury Boutique & Office Windows on ALL 4 Sides
    rng = random.Random(409)
    for fi in range(1, 7):
        zf = 0.70 + fi * (h_m / 6.5)
        box_obj(f"IFS_Band_{fi}", (0.0, 0.0, zf), (W + 0.04, D + 0.04, 0.042), M["ifs_trim"], bevel=0.006, parent=ig)
        zw = zf - 0.18
        for bx in (-0.34, 0.0, 0.34):
            if rng.random() < 0.70:
                wmat = M["window_lit_warm"] if (fi + int(bx * 10)) % 2 == 0 else M["window_lit_soft"]
                box_obj(f"IFS_WinF_{fi}_{bx:.2f}", (bx, -D / 2.0 - 0.008, zw), (0.22, 0.024, 0.12), wmat, bevel=0.004, parent=ig)
            if rng.random() < 0.65:
                box_obj(f"IFS_WinB_{fi}_{bx:.2f}", (bx,  D / 2.0 + 0.008, zw), (0.22, 0.024, 0.12), M["window_lit_soft"], bevel=0.004, parent=ig)
        for by in (-0.28, 0.28):
            if rng.random() < 0.70:
                box_obj(f"IFS_WinR_{fi}_{by:.2f}", ( W / 2.0 + 0.008, by, zw), (0.024, 0.24, 0.12), M["window_lit_warm"], bevel=0.004, parent=ig)
                box_obj(f"IFS_WinL_{fi}_{by:.2f}", (-W / 2.0 - 0.008, by, zw), (0.024, 0.24, 0.12), M["window_lit_soft"], bevel=0.004, parent=ig)

    # Rooftop Sculpture Garden Parapet & Glowing Crown Rim
    box_obj("IFS_Roof_Parapet", (0.0, 0.0, H + 0.06), (W + 0.08, D + 0.08, 0.14), M["ifs_champagne"], bevel=0.018, parent=ig)
    box_obj("IFS_Roof_LED",     (0.0, 0.0, H + 0.135), (W + 0.10, D + 0.10, 0.032), M["cbd_led_gold"], bevel=0.006, parent=ig)
    # Recessed rooftop penthouse cube (pushed to back-left corner so the Climbing Panda steals the spotlight!)
    box_obj("IFS_Penthouse", (-0.24, 0.22, H + 0.34), (0.72, 0.62, 0.42), M["ifs_champagne"], bevel=0.022, parent=ig)
    box_obj("IFS_PenthouseGlass", (-0.24, -0.09, H + 0.34), (0.58, 0.03, 0.26), M["window_lit_warm"], bevel=0.006, parent=ig)

    # 3. ADORABLE, UNMISTAKABLE 3D CLIMBING GIANT PANDA SCULPTURE ("爬墙熊猫"!)
    # Clinging playfully over the front-right (-Y, +X) roof parapet edge facing right toward the hero camera!!
    pg = make_empty("IFS_Climbing_Panda", location=(0.46, -D / 2.0 + 0.04, H + 0.04), parent=ig)
    pg.rotation_euler = (0.0, 0.0, math.radians(32.0))

    # Plump white lower belly/butt clinging to the facade below the parapet
    sphere_obj("Panda_Body",      (0.0, -0.22, -0.22), (0.28, 0.25, 0.30), M["panda_white"], subdivisions=3, parent=pg)
    # Iconic black shoulder saddle across upper back/chest
    sphere_obj("Panda_Saddle",    (0.0, -0.18,  0.02), (0.27, 0.23, 0.14), M["panda_black"], subdivisions=3, parent=pg)
    # Cute little white round tail on rear!
    sphere_obj("Panda_Tail",      (0.0, -0.45, -0.34), (0.075, 0.075, 0.075), M["panda_white"], subdivisions=2, parent=pg)

    # Big adorable round white head peeking happily OVER the top roof parapet edge!
    sphere_obj("Panda_Head",      (0.0,  0.02,  0.26), (0.25, 0.23, 0.22), M["panda_white"], subdivisions=3, parent=pg)
    # Round black ears!
    for sx in (-1.0, 1.0):
        sphere_obj(f"Panda_Ear_{sx:.0f}", (sx * 0.19,  0.03,  0.44), (0.082, 0.062, 0.082), M["panda_black"], subdivisions=2, parent=pg)
    # Iconic black eye patches + tiny shiny snout! (facing slightly outward/sideways so face is visible from hero & side!)
    for sx in (-1.0, 1.0):
        sphere_obj(f"Panda_EyePatch_{sx:.0f}", (sx * 0.105, -0.17,  0.28), (0.068, 0.045, 0.056), M["panda_black"], subdivisions=2, rotation=(0, 0, math.radians(sx * -18)), parent=pg)
        sphere_obj(f"Panda_EyeHighlight_{sx:.0f}", (sx * 0.105, -0.21,  0.29), (0.020, 0.016, 0.020), M["panda_white"], subdivisions=2, parent=pg)
    sphere_obj("Panda_Nose", (0.0, -0.21, 0.20), (0.042, 0.032, 0.028), M["panda_black"], subdivisions=2, parent=pg)

    # Two chubby black front arms gripping right over the top parapet ledge!
    for sx in (-1.0, 1.0):
        sphere_obj(f"Panda_Arm_{sx:.0f}",  (sx * 0.25,  0.06,  0.10), (0.105, 0.17, 0.095), M["panda_black"], subdivisions=2, rotation=(math.radians(-18), 0, math.radians(sx * -16)), parent=pg)
        sphere_obj(f"Panda_PawF_{sx:.0f}", (sx * 0.22,  0.20,  0.12), (0.092, 0.092, 0.068), M["panda_black"], subdivisions=2, parent=pg)
    # Two cute black hind legs braced against the glass facade!
    for sx in (-1.0, 1.0):
        sphere_obj(f"Panda_Leg_{sx:.0f}",  (sx * 0.21, -0.24, -0.46), (0.105, 0.125, 0.145), M["panda_black"], subdivisions=2, rotation=(math.radians(22), 0, 0), parent=pg)

    return ig


# ---------------------------------------------------------------------------
# Hero Street Building: Kuanzhai Alley / Taikoo Li Bamboo-Courtyard Teahouse
# ---------------------------------------------------------------------------
def build_kuanzhai_teahouse(root, M):
    qg = make_empty("Hero_Kuanzhai_Teahouse", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.16, 1.12
    H_g, H_u = 0.78, 0.84

    # 1. Ground Floor Western Sichuan Grey-Brick & Warm Cedar Bamboo-Screen Teahouse
    box_obj("KZ_Stone_Base",  (0.0, 0.0, 0.055), (W + 0.06, D + 0.04, 0.11), M["planter_stone"], bevel=0.012, parent=qg)
    box_obj("KZ_Ground_Core", (0.0, 0.04, H_g / 2.0), (W, D - 0.08, H_g), M["chuan_brick"], bevel=0.018, parent=qg)
    # Warm glowing teahouse showcase + bamboo-screen vertical slats!
    box_obj("KZ_Shop_Glow", (0.0, -D / 2.0 + 0.01, 0.40), (W - 0.30, 0.05, 0.54), M["shop_interior"], bevel=0.008, parent=qg)
    for k in range(11):
        sx = -0.82 + k * 0.164
        cyl_obj(f"KZ_BambooSlat_{k}", (sx, -D / 2.0 - 0.014, 0.40), 0.014, 0.54, M["bamboo_screen"], vertices=8, parent=qg)
    # Cedar columns framing the teahouse front
    for px in (-0.98, -0.34, 0.34, 0.98):
        cyl_obj(f"KZ_Col_{px:.2f}", (px, -D / 2.0 - 0.02, H_g / 2.0), 0.042, H_g, M["chuan_cedar"], vertices=12, parent=qg)

    # Sweeping Western Sichuan Cedar & Grey-Tile Mid-Eave (strictly inside y >= -0.94!)
    box_obj("KZ_Mid_Eave", (0.0, -D / 2.0 - 0.11, H_g + 0.01), (W + 0.16, 0.30, 0.052), M["chuan_tile"], bevel=0.012, rotation=(math.radians(16), 0, 0), parent=qg)

    # Outdoor Bamboo Tea Tables & Gaiwan (盖碗茶) Porcelain Teacups! (clear of Anim_Pedestrian_2!)
    for idx, tx in enumerate((-0.60, 0.34)):
        ty = -D / 2.0 - 0.15
        box_obj(f"KZ_TeaTable_{idx}", (tx, ty, 0.20), (0.22, 0.18, 0.024), M["bamboo_screen"], bevel=0.006, parent=qg)
        for lx in (-0.08, 0.08):
            cyl_obj(f"KZ_TeaLeg_{idx}_{lx:.2f}", (tx + lx, ty, 0.10), 0.014, 0.18, M["bamboo_screen"], vertices=8, parent=qg)
        # Cute jade-celadon Gaiwan covered teacups!
        cyl_obj(f"KZ_Gaiwan1_{idx}", (tx - 0.048, ty, 0.228), 0.028, 0.032, M["gaiwan_jade"], vertices=12, parent=qg)
        cyl_obj(f"KZ_Gaiwan2_{idx}", (tx + 0.048, ty, 0.228), 0.028, 0.032, M["gaiwan_jade"], vertices=12, parent=qg)
        for dx in (-0.14, 0.14):
            box_obj(f"KZ_Chair_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), (0.068, 0.11, 0.12), M["bamboo_screen"], bevel=0.008, parent=qg)

    # 2. Second Floor: Warm Plaster + Cedar Timber Framework + Carved Sichuan Lattice Windows
    z_u = H_g + H_u / 2.0
    box_obj("KZ_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["chuan_plaster"], bevel=0.020, parent=qg)
    for px in (-1.04, -0.35, 0.35, 1.04):
        box_obj(f"KZ_UpCol_{px:.2f}", (px, -D / 2.0 - 0.01, z_u), (0.070, 0.042, H_u), M["chuan_cedar"], bevel=0.008, parent=qg)
    box_obj("KZ_UpBeam", (0.0, 0.0, H_g + 0.02), (W + 0.05, D + 0.05, 0.055), M["chuan_cedar"], bevel=0.008, parent=qg)

    for bi, bx in enumerate((-0.70, 0.0, 0.70)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"KZ_UpWin_{bi}",    (bx, -D / 2.0 - 0.012, z_u + 0.04), (0.44, 0.032, 0.44), wmat, bevel=0.006, parent=qg)
        box_obj(f"KZ_UpBarH_{bi}",   (bx, -D / 2.0 - 0.024, z_u + 0.04), (0.46, 0.020, 0.026), M["chuan_cedar"], bevel=0.004, parent=qg)
        box_obj(f"KZ_UpBarV_{bi}",   (bx, -D / 2.0 - 0.024, z_u + 0.04), (0.026, 0.020, 0.44), M["chuan_cedar"], bevel=0.004, parent=qg)
        box_obj(f"KZ_UpRail_{bi}",   (bx, -D / 2.0 - 0.042, z_u - 0.21), (0.48, 0.050, 0.10), M["chuan_cedar"], bevel=0.006, parent=qg)

    # Side-Right Elevation facing Road B
    box_obj("KZ_SideWin_U", (W / 2.0 + 0.012, 0.06, z_u + 0.04), (0.032, 0.46, 0.44), M["window_lit_warm"], bevel=0.006, parent=qg)
    box_obj("KZ_SideWin_G", (W / 2.0 - 0.01, 0.12, 0.40), (0.04, 0.44, 0.46), M["shop_interior"], bevel=0.008, parent=qg)

    # 3. Taikoo Li / Western Sichuan Wide-Overhang Grey-Tile Pitched Roof + Exposed Cedar Rafters!
    z_r = H_g + H_u + 0.02
    box_obj("KZ_Roof_Core",   (0.0, 0.0, z_r + 0.08), (W - 0.14, D - 0.30, 0.15), M["chuan_plaster"], bevel=0.010, parent=qg)
    box_obj("KZ_Roof_SlopeF", (0.0, -D * 0.28, z_r + 0.21), (W + 0.24, D * 0.68, 0.068), M["chuan_tile"], bevel=0.014, rotation=(math.radians(24), 0, 0), parent=qg)
    box_obj("KZ_Roof_SlopeB", (0.0,  D * 0.28, z_r + 0.21), (W + 0.24, D * 0.68, 0.068), M["chuan_tile"], bevel=0.014, rotation=(math.radians(-24), 0, 0), parent=qg)
    box_obj("KZ_Roof_Ridge",  (0.0, 0.0, z_r + 0.39), (W + 0.22, 0.10, 0.075), M["chuan_cedar"], bevel=0.012, parent=qg)
    # Warm cedar underside rafter beams peeking under front overhang
    for rx in (-0.96, -0.48, 0.0, 0.48, 0.96):
        box_obj(f"KZ_Rafter_{rx:.2f}", (rx, -D / 2.0 - 0.06, z_r + 0.01), (0.045, 0.16, 0.045), M["chuan_cedar"], bevel=0.005, parent=qg)

    # 4. Crisp CoreText Chinese Signs (sign_box!)
    sign_box("Sign_CD_Main", (0.0, -D / 2.0 - 0.10, H_g + 0.12), (1.32, 0.07, 0.34), M["cd_main_sign"], M["chuan_cedar"], face_axis="y", parent=qg)
    sign_box("Sign_CD_Vert", (-W / 2.0 - 0.20, -D / 2.0 + 0.02, H_g + 0.42), (0.28, 0.08, 0.70), M["cd_vert_sign"], M["chuan_cedar"], face_axis="y", parent=qg)
    for bz in (H_g + 0.22, H_g + 0.62):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.03, -D / 2.0 + 0.02, bz), (0.14, 0.036, 0.036), M["chuan_cedar"], bevel=0.005, parent=qg)
    sign_box("Sign_CD_Side", (W / 2.0 + 0.05, 0.10, H_g + 0.06), (0.07, 0.72, 0.25), M["cd_side_sign"], M["ifs_trim"], face_axis="x", parent=qg)

    # 5. Back Elevation 360° Craft (Windows, Cedar Back Courtyard Gate, AC Units & 锦里街 Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"KZ_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.032, 0.36), M["window_lit_soft"], bevel=0.006, parent=qg)
        box_obj(f"KZ_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.03, z_u - 0.15), (0.36, 0.055, 0.034), M["chuan_cedar"], bevel=0.006, parent=qg)
    box_obj("KZ_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.38, 0.042, 0.58), M["chuan_cedar"], bevel=0.008, parent=qg)
    sign_box("Sign_CD_Back", (0.0, D / 2.0 + 0.06, 0.76), (0.72, 0.065, 0.25), M["cd_back_sign"], M["chuan_cedar"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"KZ_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"KZ_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. 4 Swaying Sichuan Teahouse Lanterns (Anim_Lantern_0..3) strictly inside y >= -0.96
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.15, H_g - 0.04), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.086), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.034, 0.020, M["chuan_cedar"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.030, 0.020, M["chuan_cedar"], vertices=10, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Chengdu Street DNA: Cedar Sichuan Shelter (RIGHT), CD Totem & Lush Bamboo Groves!
# ---------------------------------------------------------------------------
def build_chengdu_street_features(root, M):
    fg = make_empty("Chengdu_Street_Features", parent=root)

    # 1. Cedar-Timber Sichuan Bus Shelter on RIGHT sidewalk (3.44, 1.08)
    shg = make_empty("Sichuan_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["chuan_cedar"], vertices=12, parent=shg)
    # Sweeping Taikoo-Li style dark-tile & warm-cedar roof
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.90), (1.44, 0.36, 0.052), M["chuan_tile"], bevel=0.014, rotation=(math.radians(17), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.14, 0.90), (1.44, 0.36, 0.052), M["chuan_tile"], bevel=0.014, rotation=(math.radians(-17), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.02, 0.97), (1.46, 0.075, 0.055), M["chuan_cedar"], bevel=0.012, parent=shg)
    # Transit Map Lightbox
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["chuan_cedar"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Bamboo-slat bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["bamboo_screen"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["chuan_cedar"], bevel=0.005, parent=shg)

    # 2. Chengdu Metro Blue-White 'CD' Emblem Totem
    mg = make_empty("Chengdu_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metro_cyan"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["tower_white"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked at x=3.56, y=-0.92 facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["chuan_plaster"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["metro_cyan"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Green Bamboo Groves + Blooming Pink Hibiscus Tree (市花芙蓉花)!
    b_mats = [M["bamboo_leaf_deep"], M["bamboo_leaf_light"]]
    build_tree_generic("Tree_CD_Bamboo_Left",    (-2.55, -3.35, 0.0), 1.00, M["bamboo_culm"], b_mats, M, fg, seed=81, style="bamboo")
    build_tree_generic("Tree_CD_Bamboo_Plaza",   (-3.36, -0.15, 0.0), 0.98, M["bamboo_culm"], b_mats, M, fg, seed=82, style="bamboo")
    build_tree_generic("Tree_CD_Hibiscus_Right", ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"],   b_mats, M, fg, bloom_mat=M["hibiscus_pink"], seed=83, style="round")
    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_chengdu_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_chengdu_textures()
    M = create_chengdu_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=3099, bush_accent_mat=M["hibiscus_pink"])
    build_tianfu_panda_tower(root, M)
    build_ifs_panda_building(root, M)
    build_kuanzhai_teahouse(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["metro_cyan"],
        portal_accent_mat=M["metro_cyan"],
        flower_mats=[M["hibiscus_pink"], M["hibiscus_peach"], M["bamboo_leaf_light"]],
        seed=3100,
    )
    build_chengdu_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["chuan_cedar"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Chengdu Mint-Green & White Taxi + Blue-White Electric Shuttle
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_mint"],    M["car_white"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["shuttle_blue"], M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.05, 1.95, 5.80), loc2=(1.60, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="chengdu",
        opts=opts,
        sky_top="#7eb8eb",
        sky_mid="#d7eaf8",
        sky_bot="#f4eee3",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_chengdu_diorama()
