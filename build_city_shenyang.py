"""Shenyang (沈阳) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Shenyang TV Tower / Liaoning Broadcast Tower (沈阳彩电塔, 305.5m) — unmistakable slender
                fluted pale-concrete shaft (z = 0..5.58) rising to a bold multi-tier cantilevered flying-saucer
                sky observation deck (Mat_PA_Glass, Mat_CBD_LED_Cyan, Mat_CBD_LED_Magenta, Mat_CBD_LED_Gold)
                crowned by a tall crimson-and-white striped broadcast spire
  - Back-Right: Shenyang Imperial Palace Dazheng Hall (沈阳故宫大政殿) — iconic Early-Qing octagonal
                double-eave imperial-yellow & emerald-trimmed glazed-tile pavilion (z = 0..3.18, y_max <= 2.45)
                on a carved white-marble terraced octagonal plinth with vermilion & dragon-gold columns and finial
  - Front-Ctr:  Zhongjie / Xita Heritage Brick Noodle & Chicken-Rack Shop (老沈阳抻面鸡架红砖铺) — warm Northeast
                red-brick & carved stone 2-story Manchurian-Republican facade, glowing steamed-noodle storefront,
                outdoor snack stools & tables (y >= -1.12), crisp CoreText signs (老四季/沈阳鸡架/中街/西塔),
                360° back brick facade & 4 swaying warm crimson lanterns
  - Elevated:   Shenyang Metro crimson-red stripe elevated train + golden ginkgo & crimson maple planters
  - Street:     Shenyang Metro crimson '盛京' emblem totem, brick-and-steel shelter on RIGHT sidewalk (3.44, 1.08),
                golden autumn Northeast ginkgo & evergreen pine trees, signature jade-green & silver Shenyang taxi,
                and dark-red Northeast tram/minibus

Outputs:
  models/shenyang.blend, models/shenyang.glb, models/shenyang_preview.png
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


# ---------------------------------------------------------------------------
# Procedural Textures & Native CoreText Shenyang Signage
# ---------------------------------------------------------------------------
def generate_shenyang_textures():
    textures = generate_common_textures(seed=240, sidewalk_tint=(0.80, 0.79, 0.77))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 老四季
    textures["sy_main_sign"] = make_cjk_sign_image(
        "Tex_SY_Main_Sign",
        "老四季",
        bg_hex="#8c161e",
        fg_hex="#ffe47a",
        border_hex="#eba830",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 沈阳鸡架
    textures["sy_vert_sign"] = make_cjk_sign_image(
        "Tex_SY_Vert_Sign",
        "沈阳鸡架",
        bg_hex="#2a1622",
        fg_hex="#ffde59",
        border_hex="#e64539",
        width=192,
        height=480,
        vertical=True,
        font_style="sans",
    )
    # 3. Side Street Plaque facing Road B (Mat_Neon_Pink): 中街
    textures["sy_side_sign"] = make_cjk_sign_image(
        "Tex_SY_Side_Sign",
        "中街",
        bg_hex="#a61e28",
        fg_hex="#fff4d4",
        border_hex="#f0b63a",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Cyan): 西塔
    textures["sy_back_sign"] = make_cjk_sign_image(
        "Tex_SY_Back_Sign",
        "西塔",
        bg_hex="#122b52",
        fg_hex="#7cf0ff",
        border_hex="#4ad4ff",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 5. Shenyang Metro Crimson Emblem Totem (Mat_Metro_Logo): 盛京
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_SY_Metro",
        "盛京",
        bg_hex="#c41e2a",
        fg_hex="#ffffff",
        border_hex="#f5d268",
    )
    return textures


def create_shenyang_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#bf8d52", soil_dark_hex="#5c4d44", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Replace base glass materials cleanly (remove first so Blender keeps exact contract names!)
    for k in ("pa_glass", "bamboo_glass"):
        bpy.data.materials.remove(M[k])
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#27628f"),
        roughness=0.13,
        metallic=0.28,
        specular=0.84,
        coat=0.58,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#437fa8"),
        roughness=0.14,
        metallic=0.26,
        specular=0.82,
        coat=0.54,
    )

    M.update({
        # Shenyang TV Tower Pale Concrete & Broadcast Spire
        "sy_concrete": make_mat("Mat_SY_Concrete", hex_col("#e4e2dc"), roughness=0.64, specular=0.20),
        "sy_concrete_mid": make_mat("Mat_SY_Concrete_Mid", hex_col("#c8c6c0"), roughness=0.68),
        "sy_spire_red": make_mat("Mat_SY_Spire_Red", hex_col("#d9262e"), roughness=0.34, coat=0.32),
        "sy_spire_white": make_mat("Mat_SY_Spire_White", hex_col("#f5f6f8"), roughness=0.34, coat=0.32),

        # Shenyang Imperial Palace Dazheng Hall (黄琉璃瓦绿剪边 + 汉白玉 + 朱红柱)
        "sy_marble": make_mat("Mat_SY_Marble", hex_col("#f0ece2"), roughness=0.52, specular=0.30),
        "sy_vermilion": make_mat("Mat_SY_Vermilion", hex_col("#ba2020"), roughness=0.44, coat=0.22),
        "sy_imperial_yellow": make_mat("Mat_SY_Imperial_Yellow", hex_col("#eba81e"), roughness=0.26, coat=0.54),
        "sy_emerald_trim": make_mat("Mat_SY_Emerald_Trim", hex_col("#167d54"), roughness=0.28, coat=0.48),
        "sy_gold": make_mat("Mat_SY_Gold", hex_col("#f2be38"), roughness=0.24, metallic=0.72, specular=0.72),

        # Zhongjie / Xita Northeast Red-Brick & Carved Stone Heritage Shop
        "sy_red_brick": make_mat("Mat_SY_Red_Brick", hex_col("#a63e32"), roughness=0.72, specular=0.16),
        "sy_brick_dark": make_mat("Mat_SY_Brick_Dark", hex_col("#7d2e26"), roughness=0.76),
        "sy_carved_stone": make_mat("Mat_SY_Carved_Stone", hex_col("#e6dcc8"), roughness=0.60, specular=0.22),
        "sy_awning_red": make_mat("Mat_SY_Awning_Red", hex_col("#b5222a"), roughness=0.56),
        "sy_awning_cream": make_mat("Mat_SY_Awning_Cream", hex_col("#f4ead6"), roughness=0.58),
        "sy_bowl_white": make_mat("Mat_SY_Bowl_White", hex_col("#f7f6f2"), roughness=0.26, coat=0.36),
        "sy_chicken_gold": make_mat("Mat_SY_Chicken_Gold", hex_col("#c86b24"), roughness=0.38, coat=0.35),

        # Signs (WebGL contract names!)
        "sy_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#8c161e"), roughness=0.24, emission_strength=em_sign, image=textures["sy_main_sign"], image_emission=True),
        "sy_vert_sign": make_mat("Mat_PA_Sign", hex_col("#2a1622"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["sy_vert_sign"], image_emission=True),
        "sy_side_sign": make_mat("Mat_Neon_Pink", hex_col("#a61e28"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["sy_side_sign"], image_emission=True),
        "sy_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#122b52"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["sy_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#c41e2a"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Shenyang Metro & Vehicles
        "sy_metro_crimson": make_mat("Mat_SY_Metro_Crimson", hex_col("#c91e2a"), roughness=0.24, metallic=0.18, coat=0.48),
        "sy_taxi_jade": make_mat("Mat_SY_Taxi_Jade", hex_col("#189c78"), roughness=0.22, coat=0.56),
        "sy_taxi_silver": make_mat("Mat_SY_Taxi_Silver", hex_col("#e4e8ee"), roughness=0.24, metallic=0.45, coat=0.52),
        "sy_tram_darkred": make_mat("Mat_SY_Tram_DarkRed", hex_col("#8f1c24"), roughness=0.24, coat=0.50),

        # Golden Autumn Northeast Ginkgo & Evergreen Pine
        "ginkgo_gold": make_mat("Mat_SY_Ginkgo_Gold", hex_col("#f5c22c"), roughness=0.60, specular=0.18),
        "ginkgo_bright": make_mat("Mat_SY_Ginkgo_Bright", hex_col("#ffda52"), roughness=0.58, specular=0.18),
        "ginkgo_amber": make_mat("Mat_SY_Ginkgo_Amber", hex_col("#de9418"), roughness=0.62, specular=0.16),
        "maple_crimson": make_mat("Mat_SY_Maple_Crimson", hex_col("#d93626"), roughness=0.58),
        "pine_deep": make_mat("Mat_SY_Pine_Deep", hex_col("#1e5932"), roughness=0.66),
        "pine_mid": make_mat("Mat_SY_Pine_Mid", hex_col("#2d7340"), roughness=0.64),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Shenyang TV Tower / Liaoning Broadcast Tower (沈阳彩电塔)
# ---------------------------------------------------------------------------
def build_shenyang_tv_tower(root, M):
    # Centered at (-2.38, 1.12, 0.0), circular plinth r = 0.84 -> y_max = 1.96 <= 2.45!
    tg = make_empty("Landmark_Shenyang_TV_Tower", location=(-2.38, 1.12, 0.0), parent=root)

    # 1. Stepped Circular Broadcast Plaza Plinth & Glowing Entrance Hall (z = 0.0 .. 0.44)
    cyl_obj("SYT_Plaza_Base", (0.0, 0.0, 0.07), 0.84, 0.14, M["sy_concrete_mid"], vertices=28, bevel=0.015, parent=tg)
    cyl_obj("SYT_Lobby_Ring", (0.0, 0.0, 0.24), 0.62, 0.24, M["podium_glass"], vertices=24, bevel=0.010, parent=tg)
    cyl_obj("SYT_Lobby_Cap",  (0.0, 0.0, 0.39), 0.68, 0.08, M["sy_concrete"], vertices=24, bevel=0.014, parent=tg)
    # 8 structural fins framing the glass lobby
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi
        box_obj(
            f"SYT_LobbyFin_{k}",
            (math.cos(ang) * 0.62, math.sin(ang) * 0.62, 0.24),
            (0.06, 0.04, 0.26),
            M["sy_concrete"],
            bevel=0.006,
            rotation=(0, 0, ang),
            parent=tg,
        )

    # 2. Slender Fluted Pale-Concrete Shaft (z = 0.38 .. 3.16)
    cyl_obj("SYT_Shaft_Low",  (0.0, 0.0, 1.06), 0.34, 1.36, M["sy_concrete"], vertices=24, radius2=0.24, parent=tg)
    cyl_obj("SYT_Shaft_Mid",  (0.0, 0.0, 2.44), 0.24, 1.44, M["sy_concrete"], vertices=24, radius2=0.19, parent=tg)
    # 6 sculptural vertical concrete buttress ribs tapering smoothly up the shaft
    for k in range(6):
        ang = (k / 6.0) * 2.0 * math.pi + math.pi / 6.0
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [
            (ca * 0.44, sa * 0.44, 0.38),
            (ca * 0.33, sa * 0.33, 1.10),
            (ca * 0.25, sa * 0.25, 2.10),
            (ca * 0.21, sa * 0.21, 3.16),
        ]
        tube_curve(f"SYT_Buttress_{k}", pts, 0.028, M["sy_concrete_mid"], parent=tg, bevel_res=3)
    # Sleek panoramic glass elevator shaft running up the front-right face (uses Mat_Bamboo_Glass!)
    box_obj("SYT_Elevator_Track", (0.14, -0.18, 1.76), (0.09, 0.09, 2.66), M["bamboo_glass"], bevel=0.012, rotation=(0, 0, math.radians(-38)), parent=tg)
    # Vertical night LED accent line along the elevator spine
    tube_curve("SYT_Shaft_LED", [(0.17, -0.22, 0.44), (0.15, -0.19, 3.12)], 0.014, M["cbd_led_cyan"], parent=tg, bevel_res=2)

    # 3. Iconic Multi-Tier Cantilevered Flying-Saucer Sky Observation Deck (z = 3.10 .. 4.06)!
    #    (a) Dramatic inverted-cone cantilevered concrete underbelly + radial structural ribs
    cyl_obj("SYT_Pod_ConeLow",  (0.0, 0.0, 3.24), 0.20, 0.28, M["sy_concrete_mid"], vertices=28, radius2=0.52, parent=tg)
    cyl_obj("SYT_Pod_ConeWide", (0.0, 0.0, 3.44), 0.52, 0.14, M["sy_concrete"], vertices=28, radius2=0.72, parent=tg)
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        tube_curve(f"SYT_PodFin_{k}", [(ca * 0.21, sa * 0.21, 3.10), (ca * 0.71, sa * 0.71, 3.49)], 0.015, M["sy_concrete"], parent=tg, bevel_res=2)

    #    (b) Wide Panoramic Glass Revolving Restaurant & Observation Pod (r = 0.73, Mat_PA_Glass!)
    cyl_obj("SYT_Pod_RimBot",  (0.0, 0.0, 3.51), 0.75, 0.055, M["sy_concrete"], vertices=32, bevel=0.010, parent=tg)
    cyl_obj("SYT_Pod_Glass1",  (0.0, 0.0, 3.63), 0.72, 0.21,  M["pa_glass"], vertices=32, radius2=0.74, parent=tg)
    cyl_obj("SYT_Pod_MidBelt", (0.0, 0.0, 3.74), 0.76, 0.055, M["sy_concrete"], vertices=32, bevel=0.010, parent=tg)
    # Warm glowing interior window panels ringing the revolving restaurant!
    for k in range(16):
        ang = (k / 16.0) * 2.0 * math.pi
        wmat = M["window_lit_warm"] if k % 2 == 0 else M["window_lit_soft"]
        box_obj(
            f"SYT_PodWin_{k}",
            (math.cos(ang) * 0.732, math.sin(ang) * 0.732, 3.63),
            (0.018, 0.18, 0.11),
            wmat,
            bevel=0.003,
            rotation=(0, 0, ang),
            parent=tg,
        )

    #    (c) Upper Cantilevered Flying-Saucer Sky Deck & Glowing Neon Rings!
    cyl_obj("SYT_Pod_Glass2",  (0.0, 0.0, 3.84), 0.62, 0.16, M["pa_glass"], vertices=28, radius2=0.58, parent=tg)
    cyl_obj("SYT_Pod_Cap",     (0.0, 0.0, 3.96), 0.64, 0.08, M["sy_concrete"], vertices=28, radius2=0.46, parent=tg)
    cyl_obj("SYT_Pod_Turret",  (0.0, 0.0, 4.05), 0.34, 0.12, M["sy_concrete_mid"], vertices=24, radius2=0.22, parent=tg)
    # Signature Shenyang TV Tower Neon Rings (Cyan, Magenta, Gold & Crown!)
    for tag, rz, rad, lmat in (
        ("Cyan",    3.51, 0.765, M["cbd_led_cyan"]),
        ("Magenta", 3.74, 0.775, M["cbd_led_magenta"]),
        ("Gold",    3.95, 0.645, M["cbd_led_gold"]),
        ("Crown",   4.09, 0.350, M["bamboo_crown"]),
    ):
        pts = [(math.cos((k % 32) / 32.0 * 2.0 * math.pi) * rad, math.sin((k % 32) / 32.0 * 2.0 * math.pi) * rad, rz) for k in range(33)]
        tube_curve(f"SYT_LED_{tag}", pts, 0.018, lmat, parent=tg, bevel_res=3)

    # 4. Tall Red-and-White Striped Broadcast Spire (z = 4.08 .. 5.58)!
    spire_segs = [
        (4.08, 4.38, 0.110, 0.088, M["sy_spire_white"]),
        (4.38, 4.66, 0.088, 0.068, M["sy_spire_red"]),
        (4.66, 4.94, 0.068, 0.050, M["sy_spire_white"]),
        (4.94, 5.20, 0.050, 0.034, M["sy_spire_red"]),
        (5.20, 5.42, 0.034, 0.018, M["sy_spire_white"]),
        (5.42, 5.58, 0.018, 0.007, M["sy_spire_red"]),
    ]
    for si, (z0, z1, r0, r1, smat) in enumerate(spire_segs):
        cyl_obj(f"SYT_Spire_{si}", (0.0, 0.0, 0.5 * (z0 + z1)), r0, z1 - z0, smat, vertices=14, radius2=r1, parent=tg)
    # Microwave antenna dish collars
    cyl_obj("SYT_DishRing1", (0.0, 0.0, 4.38), 0.16, 0.04, M["pa_steel"], vertices=16, parent=tg)
    cyl_obj("SYT_DishRing2", (0.0, 0.0, 4.94), 0.11, 0.035, M["pa_steel"], vertices=16, parent=tg)
    sphere_obj("SYT_Beacon", (0.0, 0.0, 5.60), 0.028, M["cbd_led_magenta"], subdivisions=2, parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Landmark #2: Shenyang Imperial Palace Dazheng Hall (沈阳故宫大政殿)
# ---------------------------------------------------------------------------
def build_dazheng_hall(root, M):
    # Centered at (0.24, 1.48, 0.0), white-marble octagonal plinth r = 0.76 -> y_max = 2.24 <= 2.45!
    dg = make_empty("Landmark_Dazheng_Hall", location=(0.24, 1.48, 0.0), parent=root)

    # 1. Two-Tier Carved White-Marble Octagonal Terraced Plinth (汉白玉八角须弥座, z = 0.0 .. 0.36)
    cyl_obj("DZ_Plinth_L1", (0.0, 0.0, 0.09), 0.76, 0.18, M["sy_marble"], vertices=8, bevel=0.012, smooth=False, parent=dg)
    cyl_obj("DZ_Plinth_L2", (0.0, 0.0, 0.26), 0.68, 0.18, M["sy_marble"], vertices=8, bevel=0.012, smooth=False, parent=dg)
    # Carved white-marble octagonal balustrade rail + corner posts!
    bal_pts = [(math.cos((k % 8) / 8.0 * 2.0 * math.pi + math.pi / 8.0) * 0.65, math.sin((k % 8) / 8.0 * 2.0 * math.pi + math.pi / 8.0) * 0.65, 0.40) for k in range(9)]
    tube_curve("DZ_Balustrade", bal_pts, 0.018, M["sy_marble"], parent=dg, bevel_res=2)
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        cyl_obj(f"DZ_BalPost_{k}", (math.cos(ang) * 0.65, math.sin(ang) * 0.65, 0.40), 0.022, 0.12, M["sy_marble"], vertices=8, parent=dg)
    # Front imperial carved stone stairs & center dragon ramp (-Y)
    box_obj("DZ_Front_Stairs", (0.0, -0.72, 0.18), (0.34, 0.24, 0.34), M["sy_marble"], bevel=0.010, rotation=(math.radians(24), 0, 0), parent=dg)
    box_obj("DZ_Dragon_Ramp",  (0.0, -0.74, 0.19), (0.12, 0.26, 0.35), M["sy_gold"], bevel=0.006, rotation=(math.radians(24), 0, 0), parent=dg)

    # 2. Octagonal Vermilion Imperial Hall Core & 8 Veranda Columns (z = 0.35 .. 1.44)
    z0 = 0.35
    H_low = 1.04
    cyl_obj("DZ_Hall_Core", (0.0, 0.0, z0 + H_low * 0.5), 0.48, H_low, M["sy_vermilion"], vertices=8, smooth=False, parent=dg)
    # Warm glowing imperial lattice doors on all 8 faces (360°!)
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi
        wmat = M["window_lit_warm"] if k % 2 == 0 else M["window_lit_soft"]
        box_obj(
            f"DZ_LatticeDoor_{k}",
            (math.cos(ang) * 0.455, math.sin(ang) * 0.455, z0 + 0.48),
            (0.028, 0.24, 0.64),
            wmat,
            bevel=0.004,
            rotation=(0, 0, ang),
            parent=dg,
        )
        # Vermilion lattice crossbars over each glowing door
        box_obj(
            f"DZ_DoorBar_{k}",
            (math.cos(ang) * 0.470, math.sin(ang) * 0.470, z0 + 0.48),
            (0.016, 0.25, 0.028),
            M["sy_vermilion"],
            bevel=0.003,
            rotation=(0, 0, ang),
            parent=dg,
        )

    # 8 Vermilion Veranda Columns (with two front dragon-coiled gold accents matching real Dazheng Hall!)
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        cx, cy = math.cos(ang) * 0.57, math.sin(ang) * 0.57
        cyl_obj(f"DZ_Col_{k}", (cx, cy, z0 + H_low * 0.49), 0.032, H_low * 0.98, M["sy_vermilion"], vertices=10, parent=dg)
        cyl_obj(f"DZ_ColBase_{k}", (cx, cy, z0 + 0.04), 0.044, 0.08, M["sy_marble"], vertices=10, parent=dg)
        # Iconic coiled golden dragons wrapping the two front (-Y) entrance columns!
        if cy < -0.40:
            for d_i in range(3):
                dz = z0 + 0.28 + d_i * 0.24
                cyl_obj(f"DZ_DragonRing_{k}_{d_i}", (cx, cy, dz), 0.042, 0.055, M["sy_gold"], vertices=12, parent=dg)

    # 3. Iconic Double-Eave Imperial Yellow Glazed Roof with Emerald-Green Border (黄琉璃瓦绿剪边)!
    def build_imperial_oct_roof(tag, zb, r1, r2, rh, is_top=False):
        # Emerald-and-gold painted dougong bracket band under eave
        cyl_obj(f"DZ_Dougong_{tag}", (0.0, 0.0, zb - 0.03), r1 * 0.84, 0.075, M["sy_emerald_trim"], vertices=8, smooth=False, parent=dg)
        cyl_obj(f"DZ_GoldEave_{tag}", (0.0, 0.0, zb + 0.005), r1 * 0.88, 0.028, M["sy_gold"], vertices=8, smooth=False, parent=dg)
        # Emerald-green glazed lower eave border skirt (绿剪边!)
        em_h = rh * 0.24
        r_mid = r1 + (r2 - r1) * 0.24
        cyl_obj(f"DZ_RoofBorder_{tag}", (0.0, 0.0, zb + em_h * 0.5), r1, em_h, M["sy_emerald_trim"], vertices=8, radius2=r_mid, smooth=False, parent=dg)
        # Main imperial yellow glazed roof slope (黄琉璃瓦!)
        cyl_obj(f"DZ_RoofYellow_{tag}", (0.0, 0.0, zb + em_h + (rh - em_h) * 0.5), r_mid, rh - em_h, M["sy_imperial_yellow"], vertices=8, radius2=r2, smooth=False, parent=dg)
        # 8 crisp upturned golden hip-ridges with flying corner eaves!
        for k in range(8):
            ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
            ca, sa = math.cos(ang), math.sin(ang)
            p0 = (ca * (r2 * 1.01), sa * (r2 * 1.01), zb + rh + 0.01)
            p1 = (ca * (r1 * 0.98), sa * (r1 * 0.98), zb + 0.02)
            p2 = (ca * (r1 * 1.09), sa * (r1 * 1.09), zb + 0.09)
            tube_curve(f"DZ_HipRidge_{tag}_{k}", [p0, p1, p2], 0.015, M["sy_gold"], parent=dg, bevel_res=2)
        if not is_top:
            # Warm subtle gold night cornice glow
            pts = [(math.cos((k % 8) / 8.0 * 2.0 * math.pi + math.pi / 8.0) * (r1 * 0.86), math.sin((k % 8) / 8.0 * 2.0 * math.pi + math.pi / 8.0) * (r1 * 0.86), zb - 0.05) for k in range(9)]
            tube_curve(f"DZ_CorniceLED_{tag}", pts, 0.012, M["cbd_led_gold"], parent=dg, bevel_res=2)

    # Lower octagonal double-eave roof (z = 1.38 .. 1.86)
    build_imperial_oct_roof("Low", 1.38, 0.78, 0.42, 0.46, is_top=False)
    # Upper octagonal vermilion clerestory drum (z = 1.80 .. 2.16)
    cyl_obj("DZ_Clerestory", (0.0, 0.0, 1.98), 0.38, 0.36, M["sy_vermilion"], vertices=8, smooth=False, parent=dg)
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi
        box_obj(f"DZ_UpperWin_{k}", (math.cos(ang) * 0.365, math.sin(ang) * 0.365, 1.98), (0.02, 0.16, 0.18), M["window_lit_warm"], bevel=0.003, rotation=(0, 0, ang), parent=dg)
    # Upper pyramidal imperial yellow & emerald-trimmed pavilion roof (z = 2.14 .. 2.86)
    build_imperial_oct_roof("Top", 2.14, 0.58, 0.055, 0.72, is_top=True)

    # 4. Sculpted Golden Imperial Lotus-Vase Finial (鎏金宝顶, z = 2.84 .. 3.18)!
    cyl_obj("DZ_Finial_Base", (0.0, 0.0, 2.90), 0.09, 0.10, M["sy_gold"], vertices=16, radius2=0.048, parent=dg)
    sphere_obj("DZ_Finial_Orb", (0.0, 0.0, 3.01), (0.064, 0.064, 0.082), M["sy_gold"], subdivisions=3, parent=dg)
    cyl_obj("DZ_Finial_Tip",  (0.0, 0.0, 3.12), 0.024, 0.14, M["cbd_led_gold"], vertices=10, radius2=0.006, parent=dg)

    return dg


# ---------------------------------------------------------------------------
# Hero Street Building: Zhongjie / Xita Heritage Brick Noodle Shop (老沈阳抻面鸡架红砖铺)
# ---------------------------------------------------------------------------
def build_shenyang_brick_shop(root, M):
    # Centered at (-0.34, -0.20, 0.0), W = 2.10, D = 1.10 -> front wall y = -0.75, awnings/tables/lanterns y >= -1.10 >= -1.12!
    sg = make_empty("Hero_Shenyang_BrickShop", location=(-0.34, -0.20, 0.0), parent=root)
    W, D = 2.10, 1.10
    H_g, H_u = 0.78, 0.90

    # 1. Ground Floor: Carved Beige-Limestone Base & Glowing Steamed-Noodle Storefront!
    box_obj("SY_Ground_Body", (0.0, 0.0, H_g / 2.0), (W, D, H_g), M["sy_carved_stone"], bevel=0.020, parent=sg)
    # Recessed warm glowing pulled-noodle (抻面) & smoked chicken-rack showcase windows
    box_obj("SY_Shop_WinL", (-0.54, -D / 2.0 - 0.004, 0.42), (0.66, 0.045, 0.50), M["shop_interior"], bevel=0.008, parent=sg)
    box_obj("SY_Shop_WinR", ( 0.54, -D / 2.0 - 0.004, 0.42), (0.66, 0.045, 0.50), M["podium_glass"], bevel=0.008, parent=sg)
    box_obj("SY_Shop_Door", ( 0.00, -D / 2.0 - 0.008, 0.36), (0.30, 0.045, 0.62), M["wood_dark"], bevel=0.008, parent=sg)
    box_obj("SY_Shop_DoorGl",(0.00, -D / 2.0 - 0.022, 0.40), (0.21, 0.024, 0.44), M["shop_interior"], bevel=0.004, parent=sg)
    # Rusticated carved-stone pilasters across front ground facade
    for px in (-0.98, -0.18, 0.18, 0.98):
        box_obj(f"SY_StonePil_{px:.2f}", (px, -D / 2.0 - 0.015, H_g / 2.0), (0.12, 0.06, H_g), M["sy_carved_stone"], bevel=0.012, parent=sg)
    # Dark wood window muntins over noodle showcase
    for wx in (-0.54, 0.54):
        box_obj(f"SY_WinMulV_{wx:.2f}", (wx, -D / 2.0 - 0.024, 0.42), (0.024, 0.018, 0.50), M["wood_dark"], bevel=0.003, parent=sg)
        box_obj(f"SY_WinMulH_{wx:.2f}", (wx, -D / 2.0 - 0.024, 0.44), (0.66, 0.018, 0.022), M["wood_dark"], bevel=0.003, parent=sg)

    # Classic Red & Cream Striped Zhongjie Canvas Awning (outer edge y_local = -0.74 -> y_world = -0.94 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["sy_awning_red"] if si % 2 == 0 else M["sy_awning_cream"]
        box_obj(f"SY_Awning_{si}", (sx, -D / 2.0 - 0.09, H_g - 0.10), (0.27, 0.24, 0.044), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=sg)

    # Outdoor Northeast Snack Stools & Tables with Pulled-Noodle Bowls & Smoked Chicken-Rack Plates (y_world = -0.89 >= -1.12!)
    for idx, tx in enumerate((-0.60, 0.44)):
        ty = -D / 2.0 - 0.14  # y_local = -0.69 -> y_world = -0.89
        cyl_obj(f"SY_TableTop_{idx}", (tx, ty, 0.195), 0.102, 0.024, M["wood_dark"], vertices=16, parent=sg)
        cyl_obj(f"SY_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["metal_dark"], vertices=10, parent=sg)
        # Classic Lao Siji pulled-noodle bowl + smoked golden chicken-rack plate!
        cyl_obj(f"SY_NoodleBowl_{idx}", (tx - 0.032, ty - 0.01, 0.222), 0.036, 0.034, M["sy_bowl_white"], vertices=14, radius2=0.042, parent=sg)
        sphere_obj(f"SY_ChickenRack_{idx}", (tx + 0.038, ty + 0.01, 0.222), (0.038, 0.032, 0.022), M["sy_chicken_gold"], subdivisions=2, parent=sg)
        for dx in (-0.132, 0.132):
            cyl_obj(f"SY_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, M["stool_red"], vertices=12, parent=sg)

    # 2. Second Floor: Warm Northeast Red-Brick & Carved-Stone Manchurian-Republican Facade!
    z_u = H_g + H_u / 2.0
    box_obj("SY_Upper_Brick", (0.0, 0.0, z_u), (W, D, H_u), M["sy_red_brick"], bevel=0.020, parent=sg)
    box_obj("SY_Mid_Belt",    (0.0, 0.0, H_g + 0.025), (W + 0.10, D + 0.10, 0.075), M["sy_carved_stone"], bevel=0.015, parent=sg)
    box_obj("SY_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.025), (W + 0.12, D + 0.12, 0.090), M["sy_carved_stone"], bevel=0.016, parent=sg)

    # Corner carved-stone quoins & brick pilasters
    for px in (-1.01, -0.35, 0.35, 1.01):
        pmat = M["sy_carved_stone"] if abs(px) > 0.8 else M["sy_brick_dark"]
        box_obj(f"SY_UpperPil_{px:.2f}", (px, -D / 2.0 - 0.012, z_u), (0.095, 0.048, H_u), pmat, bevel=0.010, parent=sg)

    # 3 Tall Republican Arched Carved-Stone Windows with Warm Glowing Interiors
    for bi, bx in enumerate((-0.68, 0.0, 0.68)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"SY_WinStoneF_{bi}", (bx, -D / 2.0 - 0.015, z_u + 0.03), (0.46, 0.045, 0.56), M["sy_carved_stone"], bevel=0.008, parent=sg)
        box_obj(f"SY_WinGlass_{bi}",  (bx, -D / 2.0 - 0.028, z_u + 0.03), (0.34, 0.022, 0.44), wmat, bevel=0.004, parent=sg)
        # Carved-stone keystone lintel & projecting sill
        box_obj(f"SY_WinKey_{bi}",  (bx, -D / 2.0 - 0.036, z_u + 0.31), (0.14, 0.04, 0.08), M["sy_carved_stone"], bevel=0.008, parent=sg)
        box_obj(f"SY_WinSill_{bi}", (bx, -D / 2.0 - 0.044, z_u - 0.25), (0.50, 0.075, 0.048), M["sy_carved_stone"], bevel=0.008, parent=sg)
        # Crisp dark-iron window muntins
        box_obj(f"SY_WinMullV_{bi}", (bx, -D / 2.0 - 0.036, z_u + 0.03), (0.020, 0.014, 0.44), M["metal_dark"], bevel=0.002, parent=sg)
        box_obj(f"SY_WinMullH_{bi}", (bx, -D / 2.0 - 0.036, z_u + 0.08), (0.34, 0.014, 0.020), M["metal_dark"], bevel=0.002, parent=sg)

    # Right Side Elevation (facing Road B): Carved-stone framed upper window + ground showcase
    box_obj("SY_SideWinF", (W / 2.0 + 0.012, 0.06, z_u + 0.03), (0.042, 0.46, 0.52), M["sy_carved_stone"], bevel=0.008, parent=sg)
    box_obj("SY_SideWinG", (W / 2.0 + 0.024, 0.06, z_u + 0.03), (0.022, 0.34, 0.40), M["window_lit_warm"], bevel=0.004, parent=sg)
    box_obj("SY_SideGround", (W / 2.0 + 0.004, 0.14, 0.40), (0.04, 0.44, 0.46), M["podium_glass"], bevel=0.008, parent=sg)

    # 3. Republican Stepped Red-Brick Parapet Crest & Stone Medallion Roof!
    z_r = H_g + H_u + 0.065
    box_obj("SY_Roof_Deck", (0.0, 0.0, z_r + 0.03), (W - 0.12, D - 0.12, 0.08), M["viaduct_dark"], bevel=0.012, parent=sg)
    # Brick perimeter parapet with carved stone coping
    box_obj("SY_Para_F", (0.0, -D / 2.0 + 0.04, z_r + 0.12), (W + 0.02, 0.10, 0.22), M["sy_red_brick"], bevel=0.014, parent=sg)
    box_obj("SY_Para_CapF", (0.0, -D / 2.0 + 0.04, z_r + 0.235), (W + 0.06, 0.13, 0.036), M["sy_carved_stone"], bevel=0.008, parent=sg)
    box_obj("SY_Para_B", (0.0,  D / 2.0 - 0.04, z_r + 0.09), (W + 0.02, 0.10, 0.16), M["sy_red_brick"], bevel=0.014, parent=sg)
    box_obj("SY_Para_L", (-W / 2.0 + 0.04, 0.0, z_r + 0.09), (0.10, D - 0.08, 0.16), M["sy_red_brick"], bevel=0.014, parent=sg)
    box_obj("SY_Para_R", ( W / 2.0 - 0.04, 0.0, z_r + 0.09), (0.10, D - 0.08, 0.16), M["sy_red_brick"], bevel=0.014, parent=sg)
    box_obj("SY_Para_CapR", ( W / 2.0 - 0.04, 0.0, z_r + 0.18), (0.13, D - 0.04, 0.032), M["sy_carved_stone"], bevel=0.008, parent=sg)
    # Classic Zhongjie Republican stepped gable pediment + stone medallion crest
    box_obj("SY_Ped_Mid", (0.0, -D / 2.0 + 0.04, z_r + 0.27), (1.16, 0.12, 0.14), M["sy_carved_stone"], bevel=0.014, parent=sg)
    box_obj("SY_Ped_Top", (0.0, -D / 2.0 + 0.04, z_r + 0.38), (0.58, 0.13, 0.12), M["sy_red_brick"], bevel=0.014, parent=sg)
    sphere_obj("SY_Ped_Orb", (0.0, -D / 2.0 + 0.04, z_r + 0.48), 0.058, M["sy_gold"], subdivisions=2, parent=sg)
    # Rooftop brick chimney & HVAC box
    box_obj("SY_Roof_Chimney", (-0.62, 0.18, z_r + 0.22), (0.26, 0.24, 0.34), M["sy_brick_dark"], bevel=0.014, parent=sg)
    box_obj("SY_Roof_ChimCap", (-0.62, 0.18, z_r + 0.40), (0.31, 0.29, 0.05), M["sy_carved_stone"], bevel=0.010, parent=sg)
    box_obj("SY_Roof_HVAC",    ( 0.46, 0.16, z_r + 0.12), (0.32, 0.24, 0.18), M["ac_white"], bevel=0.014, parent=sg)

    # 4. Crisp Non-Mirrored CoreText Chinese Signs (sign_box!)
    # (a) Main Fascia: 老四季
    sign_box("Sign_SY_Main", (0.0, -D / 2.0 - 0.06, H_g + 0.03), (1.16, 0.07, 0.34), M["sy_main_sign"], M["sy_gold"], face_axis="y", parent=sg)
    # (b) Left Projecting Vertical Sign: 沈阳鸡架
    sign_box("Sign_SY_Vert", (-W / 2.0 - 0.18, -D / 2.0 + 0.04, H_g + 0.46), (0.28, 0.08, 0.72), M["sy_vert_sign"], M["sy_gold"], face_axis="y", parent=sg)
    for bz in (H_g + 0.24, H_g + 0.68):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.01, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=sg)
    # (c) Right Side Plaque facing Road B: 中街
    sign_box("Sign_SY_Side", (W / 2.0 + 0.045, 0.12, H_g + 0.03), (0.07, 0.60, 0.25), M["sy_side_sign"], M["sy_gold"], face_axis="x", parent=sg)

    # 5. Complete 360° Back Red-Brick Elevation (Windows, Door, AC Units & 西塔 Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"SY_BackWin_{bx:.2f}",  (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=sg)
        box_obj(f"SY_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.36, 0.06, 0.036), M["sy_carved_stone"], bevel=0.006, parent=sg)
    box_obj("SY_Back_Door",     (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["metal_dark"], bevel=0.008, parent=sg)
    box_obj("SY_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["sy_carved_stone"], bevel=0.006, parent=sg)
    sign_box("Sign_SY_Back", (0.24, D / 2.0 + 0.06, 0.80), (0.60, 0.065, 0.24), M["sy_back_sign"], M["sy_carved_stone"], face_axis="y", parent=sg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"SY_Back_AC_{idx}",    (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=sg)
        cyl_obj(f"SY_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=sg)

    # 6. Four Swaying Warm Crimson Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.80, -0.27, 0.27, 0.80)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=sg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.068, 0.068, 0.086), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["sy_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["sy_gold"], vertices=10, parent=lg)

    return sg


# ---------------------------------------------------------------------------
# Shenyang Street DNA: Right-Side Brick-Steel Shelter, '盛京' Totem, Ginkgo & Pine
# ---------------------------------------------------------------------------
def build_shenyang_street_features(root, M):
    fg = make_empty("Shenyang_Street_Features", parent=root)

    # 1. Brick-and-Steel Shenyang Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    #    (WebGL contract: shelterSide = "right")
    shg = make_empty("SY_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.010, parent=shg)
    # Brick-and-steel side piers supporting dark steel canopy
    for px in (-0.56, 0.56):
        box_obj(f"Shelter_BrickPier_{px:.2f}", (px, -0.18, 0.24), (0.12, 0.12, 0.44), M["sy_red_brick"], bevel=0.010, parent=shg)
        cyl_obj(f"Shelter_SteelPost_{px:.2f}", (px, -0.18, 0.66), 0.026, 0.44, M["metal_dark"], vertices=12, parent=shg)
    box_obj("Shelter_Canopy",  (0.0, -0.01, 0.90), (1.44, 0.60, 0.060), M["metal_dark"], bevel=0.016, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_RedTrim", (0.0,  0.26, 0.89), (1.44, 0.055, 0.068), M["sy_metro_crimson"], bevel=0.010, parent=shg)
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["metal_dark"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat",   (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["sy_carved_stone"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Shenyang Metro Crimson '盛京' Emblem Totem at (-2.12, -0.94)
    mg = make_empty("SY_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metal_dark"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["sy_metro_crimson"], face_axis="y", parent=mg)

    # 3. Northeast Warm-Drink Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["sy_carved_stone"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["sy_metro_crimson"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Golden Autumn Northeast Ginkgo & Evergreen Pine Trees (zero collision with lamps & pedestrians!)
    ginkgo_mats = [M["ginkgo_gold"], M["ginkgo_bright"], M["ginkgo_amber"]]
    pine_mats = [M["pine_deep"], M["pine_mid"]]
    build_tree_generic("Tree_Ginkgo_Boulevard", (-2.55, -3.35, 0.0), 0.96, M["tree_bark"], ginkgo_mats, M, fg, bloom_mat=M["ginkgo_bright"], seed=2401, style="round")
    build_tree_generic("Tree_Ginkgo_BackPlaza", (-3.36, -0.15, 0.0), 0.94, M["tree_bark"], ginkgo_mats, M, fg, bloom_mat=M["maple_crimson"], seed=2402, style="round")
    build_tree_generic("Tree_Pine_RightFront",  ( 3.44, -3.32, 0.0), 0.88, M["tree_bark"], pine_mats,   M, fg, bloom_mat=None,               seed=2403, style="pine")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_shenyang_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_shenyang_textures()
    M = create_shenyang_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=240, bush_accent_mat=M["ginkgo_gold"])
    build_shenyang_tv_tower(root, M)
    build_dazheng_hall(root, M)
    build_shenyang_brick_shop(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["sy_metro_crimson"],
        portal_accent_mat=M["sy_metro_crimson"],
        flower_mats=[M["ginkgo_gold"], M["maple_crimson"], M["ginkgo_bright"]],
        seed=241,
    )
    build_shenyang_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["metal_dark"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Shenyang Signature Vehicles:
    #   - Signature Jade-Green & Silver Shenyang Taxi
    #   - Dark-Red & Cream Northeast Tram/Minibus
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["sy_taxi_jade"],    M["sy_taxi_silver"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["sy_tram_darkred"], M["sy_carved_stone"],M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.18, 2.02, 6.08), loc2=(1.60, 2.55, 4.55))

    setup_studio_and_export(
        root,
        city_slug="shenyang",
        opts=opts,
        sky_top="#78b2e8",
        sky_mid="#cde3f6",
        sky_bot="#f3ebe0",
        ortho_scale=13.6,
        target_z=1.80,
    )


if __name__ == "__main__":
    build_shenyang_diorama()
