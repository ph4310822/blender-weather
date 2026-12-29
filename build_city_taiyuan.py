"""Taiyuan (太原) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Yongzuo Temple Twin Pagodas / Shuangta (永祚寺凌霄双塔) — iconic Ming-dynasty twin
                slender 13-story octagonal warm terracotta-brick & carved-eave pagodas rising gracefully
                side-by-side (z ≈ 5.25 & 4.75) with emerald-glazed tile roofs & golden finials
                (Mat_CBD_LED_Gold) on a carved stone temple courtyard terrace
  - Back-Right: Shanxi Museum Inverted-Pyramid Dougong Pavilion (山西博物院斗拱倒金字塔) — modern
                monumental sandstone-and-bronze cantilevered stepped dougong pavilion (z ≈ 3.05) over a
                tranquil Fen River reflecting pool (y_max <= 2.45)
  - Front-Ctr:  Food Street Jin-Merchant Grey-Brick Knife-Cut Noodle Hall (食品街晋商刀削面) — classic
                Shanxi grey-brick courtyard storefront with carved wooden archway, deep crimson pillars,
                aged-vinegar ceramic jars (老陈醋坛), warm noodle tables (y >= -1.12), crisp signage
                (刀削面/老陈醋/并州/晋商/食品街), 360° back facade & 4 swaying crimson lanterns
  - Elevated:   Taiyuan Metro sapphire-blue stripe 3-car train + golden ginkgo & crimson peony planters
  - Street:     Sapphire-blue '并州' metro totem, Shanxi grey-brick & crimson timber bus shelter on RIGHT
                (3.44, 1.08), sturdy North-China Scholar Trees (国槐) & Golden Ginkgo (金黄银杏),
                signature cyan-blue BYD Taiyuan EV taxi (Anim_Car_Taxi) + warm amber-grey shuttle
                (Anim_Car_KeiVan)

Outputs:
  models/taiyuan.blend, models/taiyuan.glb, models/taiyuan_preview.png
"""

from pathlib import Path
import math
import random
import sys

import bpy

PROJECT_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from city_diorama_core import (
    hex_col,
    parse_args,
    clear_scene,
    make_empty,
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
# Procedural Textures & Native CoreText Taiyuan Signage
# ---------------------------------------------------------------------------
def generate_taiyuan_textures():
    textures = generate_common_textures(seed=351, sidewalk_tint=(0.78, 0.78, 0.77))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 刀削面
    textures["ty_main_sign"] = make_cjk_sign_image(
        "Tex_TY_Main_Sign",
        "刀削面",
        bg_hex="#7c1618",
        fg_hex="#ffe27a",
        border_hex="#e6b038",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 老陈醋
    textures["ty_vert_sign"] = make_cjk_sign_image(
        "Tex_TY_Vert_Sign",
        "老陈醋",
        bg_hex="#261812",
        fg_hex="#ffd966",
        border_hex="#d48c2c",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Projecting Sign (Mat_Neon_Cyan): 并州
    textures["ty_cyan_sign"] = make_cjk_sign_image(
        "Tex_TY_Cyan_Sign",
        "并州",
        bg_hex="#0e2a54",
        fg_hex="#7ceeff",
        border_hex="#34c8f5",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 晋商
    textures["ty_side_sign"] = make_cjk_sign_image(
        "Tex_TY_Side_Sign",
        "晋商",
        bg_hex="#8f1e26",
        fg_hex="#ffebad",
        border_hex="#f0b646",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 食品街
    textures["ty_back_sign"] = make_cjk_sign_image(
        "Tex_TY_Back_Sign",
        "食品街",
        bg_hex="#3a2852",
        fg_hex="#ffeaa0",
        border_hex="#c68aff",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Taiyuan Metro Sapphire-Blue '并州' Totem (Mat_Metro_Logo)
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_TY_Metro",
        "并州",
        bg_hex="#1854a8",
        fg_hex="#ffffff",
        border_hex="#e6eef8",
    )
    return textures


def create_taiyuan_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c89254", soil_dark_hex="#685644", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.18

    # Refine architectural glass for Shanxi Museum atrium & skylight
    for k in ("pa_glass", "bamboo_glass"):
        if k in M and M[k] is not None:
            bpy.data.materials.remove(M[k], do_unlink=True)
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#274d6e"),
        roughness=0.14,
        metallic=0.24,
        specular=0.80,
        coat=0.52,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#3c7a96"),
        roughness=0.12,
        metallic=0.20,
        specular=0.84,
        coat=0.58,
    )

    M.update({
        # Yongzuo Twin Pagodas (Ming Terracotta Brick + Emerald Glazed Tile + Carved Stone)
        "ty_pagoda_brick": make_mat("Mat_TY_Pagoda_Brick", hex_col("#ba5a3c"), roughness=0.72, specular=0.16),
        "ty_pagoda_trim": make_mat("Mat_TY_Pagoda_Trim", hex_col("#d9b48a"), roughness=0.68, specular=0.18),
        "ty_emerald_tile": make_mat("Mat_TY_Emerald_Tile", hex_col("#1f7d58"), roughness=0.34, metallic=0.16, specular=0.48, coat=0.32),
        "ty_temple_stone": make_mat("Mat_TY_Temple_Stone", hex_col("#bfb8ac"), roughness=0.70, specular=0.18),
        "ty_temple_red": make_mat("Mat_TY_Temple_Red", hex_col("#9e2620"), roughness=0.56, specular=0.20),
        "ty_gold_bronze": make_mat("Mat_TY_Gold_Bronze", hex_col("#dfb042"), roughness=0.30, metallic=0.68),

        # Shanxi Museum Inverted-Pyramid Dougong Pavilion (Warm Sandstone + Oxidized Bronze + Pool)
        "ty_sandstone": make_mat("Mat_TY_Sandstone", hex_col("#d8c29d"), roughness=0.62, specular=0.20),
        "ty_sandstone_dark": make_mat("Mat_TY_Sandstone_Dark", hex_col("#b59c76"), roughness=0.66, specular=0.18),
        "ty_bronze": make_mat("Mat_TY_Bronze", hex_col("#544335"), roughness=0.38, metallic=0.58, specular=0.46),
        "ty_pool_water": make_mat("Mat_TY_Pool_Water", hex_col("#2d8699"), roughness=0.12, metallic=0.10, specular=0.82, coat=0.65),

        # Food Street Jin-Merchant Grey-Brick Courtyard Hall
        "ty_grey_brick": make_mat("Mat_TY_Grey_Brick", hex_col("#7e848c"), roughness=0.76, specular=0.16),
        "ty_grey_tile": make_mat("Mat_TY_Grey_Tile", hex_col("#484f59"), roughness=0.62, specular=0.22),
        "ty_crimson_wood": make_mat("Mat_TY_Crimson_Wood", hex_col("#8a1e20"), roughness=0.46, specular=0.24),
        "ty_carved_wood": make_mat("Mat_TY_Carved_Wood", hex_col("#5e3622"), roughness=0.58),
        "ty_vinegar_jar": make_mat("Mat_TY_Vinegar_Jar", hex_col("#3a241c"), roughness=0.32, coat=0.38),
        "ty_noodle_cream": make_mat("Mat_TY_Noodle_Cream", hex_col("#f5e8cc"), roughness=0.48),

        # Signage (exact WebGL emissive contract names!)
        "ty_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#7c1618"), roughness=0.24, emission_strength=em_sign, image=textures["ty_main_sign"], image_emission=True),
        "ty_vert_sign": make_mat("Mat_PA_Sign", hex_col("#261812"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["ty_vert_sign"], image_emission=True),
        "ty_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#0e2a54"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["ty_cyan_sign"], image_emission=True),
        "ty_side_sign": make_mat("Mat_Neon_Pink", hex_col("#8f1e26"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["ty_side_sign"], image_emission=True),
        "ty_back_sign": make_mat("Mat_Neon_Purple", hex_col("#3a2852"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["ty_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#1854a8"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Taiyuan Metro & Signature Vehicles
        "ty_metro_blue": make_mat("Mat_TY_Metro_Blue", hex_col("#1858b2"), roughness=0.24, metallic=0.18, coat=0.48),
        "ty_byd_cyan": make_mat("Mat_TY_BYD_Cyan", hex_col("#1da8c8"), roughness=0.20, coat=0.60),
        "ty_van_amber": make_mat("Mat_TY_Van_Amber", hex_col("#d98b34"), roughness=0.26, coat=0.46),
        "ty_van_grey": make_mat("Mat_TY_Van_Grey", hex_col("#e0deda"), roughness=0.30, coat=0.42),

        # North-China Scholar Trees (国槐) & Luminous Golden Ginkgo (银杏)
        "scholar_deep": make_mat("Mat_TY_Scholar_Deep", hex_col("#276b34"), roughness=0.64),
        "scholar_mid": make_mat("Mat_TY_Scholar_Mid", hex_col("#3d8f44"), roughness=0.62),
        "ginkgo_gold": make_mat("Mat_TY_Ginkgo_Gold", hex_col("#f0ba24"), roughness=0.52),
        "ginkgo_amber": make_mat("Mat_TY_Ginkgo_Amber", hex_col("#e0901c"), roughness=0.54),
        "peony_crimson": make_mat("Mat_TY_Peony_Crimson", hex_col("#d92b42"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Yongzuo Temple Twin Pagodas (永祚寺凌霄双塔 — Twin 13-Story Ming Pagodas)
# ---------------------------------------------------------------------------
def build_single_yongzuo_pagoda(name, location, total_h, base_r, M, parent, seed=1):
    """Build a slender 13-story Ming-dynasty octagonal brick pagoda with emerald eaves & gold finial."""
    pg = make_empty(name, location=location, parent=parent)
    rot8 = (0.0, 0.0, math.pi / 8.0)

    # 1. Carved Octagonal Stone Sumeru Pedestal (须弥座)
    ped_h = 0.28
    cyl_obj(f"{name}_PedBot", (0.0, 0.0, 0.07), base_r * 1.18, 0.14, M["ty_temple_stone"], vertices=8, rotation=rot8, bevel=0.010, parent=pg)
    cyl_obj(f"{name}_PedWaist", (0.0, 0.0, 0.17), base_r * 1.06, 0.08, M["ty_pagoda_trim"], vertices=8, rotation=rot8, parent=pg)
    cyl_obj(f"{name}_PedTop", (0.0, 0.0, 0.24), base_r * 1.14, 0.08, M["ty_temple_stone"], vertices=8, rotation=rot8, bevel=0.008, parent=pg)

    # 2. 13 Gracefully Tapering Octagonal Brick Stories with Carved Cornices & Emerald-Glazed Eaves!
    n_tiers = 13
    shaft_h = total_h - ped_h - 0.72
    z_cur = ped_h

    # Story heights gently compress upward (authentic Ming Xuanwen/Sheli Pagoda rhythm!)
    weights = [1.45 if i == 0 else (1.08 - 0.032 * i) for i in range(n_tiers)]
    w_sum = sum(weights)

    for i in range(n_tiers):
        t = i / float(n_tiers - 1)
        tier_h = shaft_h * (weights[i] / w_sum)
        # Graceful entasis curve (classic Chinese brick pagoda gentle parabolic taper)
        r_body = base_r * (1.0 - 0.42 * (t ** 1.18))
        r_top = base_r * (1.0 - 0.42 * (((i + 0.85) / n_tiers) ** 1.18))
        body_h = tier_h * 0.72
        eave_h = tier_h * 0.28

        # Warm Ming terracotta brick octagonal wall
        cyl_obj(
            f"{name}_Body_{i}",
            (0.0, 0.0, z_cur + body_h / 2.0),
            r_body,
            body_h,
            M["ty_pagoda_brick"],
            vertices=8,
            radius2=r_top,
            rotation=rot8,
            smooth=False,
            parent=pg,
        )

        # Recessed arched brick window niches on alternating cardinal/diagonal faces!
        if i % 2 == 0 or i == 0:
            win_z = z_cur + body_h * 0.50
            win_h = max(body_h * 0.56, 0.085)
            win_w = max(r_body * 0.24, 0.048)
            for k in range(4):
                ang = (k * 0.5 * math.pi) + (0.0 if (i % 4 == 0) else (math.pi / 4.0))
                wx = math.cos(ang) * (r_body * 0.92)
                wy = math.sin(ang) * (r_body * 0.92)
                wmat = M["window_lit_warm"] if ((i + k + seed) % 3 != 0) else M["window_lit_soft"]
                box_obj(
                    f"{name}_Win_{i}_{k}",
                    (wx, wy, win_z),
                    (0.022, win_w, win_h),
                    wmat,
                    bevel=0.003,
                    rotation=(0, 0, ang),
                    parent=pg,
                )

        # Carved stepped sandstone brick dougong band beneath each emerald eave
        cyl_obj(
            f"{name}_Dougong_{i}",
            (0.0, 0.0, z_cur + body_h + eave_h * 0.20),
            r_top * 1.12,
            max(eave_h * 0.45, 0.028),
            M["ty_pagoda_trim"],
            vertices=8,
            radius2=r_top * 1.18,
            rotation=rot8,
            smooth=False,
            parent=pg,
        )

        # Flared emerald-glazed tile octagonal eave (distinctive Yongzuo Shuangta green glaze!)
        eave_r1 = r_top * (1.36 if i == 0 else 1.28)
        eave_r2 = r_top * 0.98
        cyl_obj(
            f"{name}_Eave_{i}",
            (0.0, 0.0, z_cur + body_h + eave_h * 0.68),
            eave_r1,
            max(eave_h * 0.72, 0.055),
            M["ty_emerald_tile"],
            vertices=8,
            radius2=eave_r2,
            rotation=rot8,
            smooth=False,
            parent=pg,
        )

        z_cur += tier_h

    # 3. Steep Octagonal Emerald-Glazed Roof Spire & Gilded Lotus Finial (塔刹, Mat_CBD_LED_Gold)!
    r_roof = base_r * 0.68
    cyl_obj(f"{name}_RoofCap", (0.0, 0.0, z_cur + 0.16), r_roof * 1.20, 0.32, M["ty_emerald_tile"], vertices=8, radius2=0.04, rotation=rot8, smooth=False, parent=pg)
    # Gilded bronze lotus base + triple sacred rings + golden finial spire!
    z_fin = z_cur + 0.32
    cyl_obj(f"{name}_FinialBase", (0.0, 0.0, z_fin + 0.04), 0.078, 0.07, M["ty_gold_bronze"], vertices=12, radius2=0.045, parent=pg)
    sphere_obj(f"{name}_FinialOrb1", (0.0, 0.0, z_fin + 0.11), 0.056, M["cbd_led_gold"], subdivisions=2, parent=pg)
    cyl_obj(f"{name}_FinialRing", (0.0, 0.0, z_fin + 0.19), 0.042, 0.05, M["ty_gold_bronze"], vertices=12, radius2=0.022, parent=pg)
    cyl_obj(f"{name}_FinialSpire", (0.0, 0.0, z_fin + 0.29), 0.018, 0.20, M["cbd_led_gold"], vertices=10, radius2=0.005, parent=pg)
    sphere_obj(f"{name}_FinialTip", (0.0, 0.0, z_fin + 0.39), 0.024, M["cbd_led_gold"], subdivisions=2, parent=pg)

    return pg


def build_yongzuo_twin_pagodas(root, M):
    # Centered at (-2.34, 1.20, 0.0), courtyard terrace 1.88 x 1.46 -> y_max = 1.93 <= 2.42!
    yg = make_empty("Landmark_Yongzuo_Twin_Pagodas", location=(-2.34, 1.20, 0.0), parent=root)

    # 1. Stepped Ming Temple Stone Courtyard Plinth & Low Crimson Enclosure Wall
    box_obj("Yongzuo_Terrace_Bot", (0.0, 0.0, 0.08), (1.88, 1.46, 0.16), M["ty_temple_stone"], bevel=0.020, parent=yg)
    box_obj("Yongzuo_Terrace_Top", (0.0, 0.0, 0.21), (1.72, 1.30, 0.14), M["ty_sandstone"], bevel=0.018, parent=yg)
    # Crimson Ming temple courtyard walls framing left, back & front sides with emerald coping tiles
    box_obj("Yongzuo_Wall_Back", (0.0,  0.62, 0.37), (1.68, 0.075, 0.20), M["ty_temple_red"], bevel=0.010, parent=yg)
    box_obj("Yongzuo_Cap_Back",  (0.0,  0.62, 0.49), (1.72, 0.115, 0.048), M["ty_emerald_tile"], bevel=0.008, parent=yg)
    box_obj("Yongzuo_Wall_Left", (-0.83, 0.0, 0.37), (0.075, 1.24, 0.20), M["ty_temple_red"], bevel=0.010, parent=yg)
    box_obj("Yongzuo_Cap_Left",  (-0.83, 0.0, 0.49), (0.115, 1.28, 0.048), M["ty_emerald_tile"], bevel=0.008, parent=yg)
    # Ceremonial front steps & carved bronze temple incense burner between the Twin Pagodas!
    for si, (sy, sz, sw) in enumerate(((-0.74, 0.06, 0.48), (-0.67, 0.14, 0.44), (-0.60, 0.22, 0.40))):
        box_obj(f"Yongzuo_Step_{si}", (0.0, sy, sz), (sw, 0.09, 0.08), M["ty_temple_stone"], bevel=0.008, parent=yg)
    # Temple bronze incense burner (香炉) in courtyard center
    cyl_obj("Yongzuo_Burner_Base", (0.0, -0.34, 0.33), 0.10, 0.10, M["ty_temple_stone"], vertices=8, parent=yg)
    cyl_obj("Yongzuo_Burner_Pot",  (0.0, -0.34, 0.44), 0.095, 0.12, M["ty_bronze"], vertices=12, radius2=0.11, parent=yg)
    cyl_obj("Yongzuo_Burner_Cap",  (0.0, -0.34, 0.54), 0.115, 0.08, M["ty_emerald_tile"], vertices=8, radius2=0.03, parent=yg)

    # 2. Iconic Twin Slender 13-Story Octagonal Pagodas rising side-by-side (z ≈ 5.25 & z ≈ 4.75)!
    #    Wenxuan Pagoda (West/Back-Left) at (-0.42, 0.12, 0.28), height 4.97 -> summit z = 5.25!
    #    Sheli Pagoda (East/Front-Right) at (+0.44, -0.10, 0.28), height 4.47 -> summit z = 4.75!
    build_single_yongzuo_pagoda("Yongzuo_Pagoda_West", (-0.42,  0.12, 0.28), 4.97, 0.36, M, yg, seed=1)
    build_single_yongzuo_pagoda("Yongzuo_Pagoda_East", ( 0.44, -0.10, 0.28), 4.47, 0.33, M, yg, seed=2)

    return yg


# ---------------------------------------------------------------------------
# Landmark #2: Shanxi Museum Inverted-Pyramid Dougong Pavilion (山西博物院斗拱倒金字塔)
# ---------------------------------------------------------------------------
def build_shanxi_museum(root, M):
    # Centered at (0.26, 1.48, 0.0), footprint 1.54 x 1.44 -> y_max = 2.20 <= 2.45!
    mg = make_empty("Landmark_Shanxi_Museum", location=(0.26, 1.48, 0.0), parent=root)

    # 1. Fen River Shallow Reflecting Pool & Sandstone Approach Terrace (z = 0.0 .. 0.24)
    box_obj("SXM_Base_Deck", (0.0, 0.0, 0.055), (1.54, 1.44, 0.11), M["ty_sandstone_dark"], bevel=0.018, parent=mg)
    box_obj("SXM_Pool_Water", (0.0, 0.0, 0.118), (1.40, 1.30, 0.026), M["ty_pool_water"], bevel=0.004, parent=mg)
    # Ceremonial sandstone bridge causeway crossing the front of the reflecting pool
    box_obj("SXM_Bridge_Deck", (0.0, -0.44, 0.145), (0.44, 0.56, 0.05), M["ty_sandstone"], bevel=0.008, parent=mg)
    for sx in (-0.21, 0.21):
        box_obj(f"SXM_BridgeRail_{sx:.2f}", (sx, -0.44, 0.21), (0.032, 0.54, 0.08), M["ty_bronze"], bevel=0.005, parent=mg)
    # Central museum stone podium island rising out of the reflecting pool
    box_obj("SXM_Island_Base", (0.0, 0.02, 0.20), (0.96, 0.92, 0.16), M["ty_sandstone"], bevel=0.016, parent=mg)

    # 2. Recessed Curtain-Glass Atrium Core supporting the Cantilevered Dougong Tiers (z = 0.28 .. 1.18)
    #    Uses Mat_PA_Glass & Mat_Konbini_Glass for sleek modern museum base + GLB contract!
    box_obj("SXM_Atrium_Glass", (0.0, 0.02, 0.72), (0.76, 0.72, 0.88), M["pa_glass"], bevel=0.016, parent=mg)
    # Warm glowing museum lobby glass panels around lower half
    box_obj("SXM_Lobby_F", (0.0, -0.35, 0.50), (0.58, 0.030, 0.40), M["podium_glass"], bevel=0.006, parent=mg)
    box_obj("SXM_Lobby_B", (0.0,  0.39, 0.50), (0.58, 0.030, 0.40), M["podium_glass"], bevel=0.006, parent=mg)
    box_obj("SXM_Lobby_R", ( 0.39, 0.02, 0.50), (0.030, 0.54, 0.40), M["podium_glass"], bevel=0.006, parent=mg)
    box_obj("SXM_Lobby_L", (-0.39, 0.02, 0.50), (0.030, 0.54, 0.40), M["podium_glass"], bevel=0.006, parent=mg)
    # 4 Bold structural oxidized-bronze corner piers bracing the cantilevered superstructure
    for cx in (-0.38, 0.38):
        for cy in (-0.34, 0.38):
            box_obj(f"SXM_Pier_{cx:.2f}_{cy:.2f}", (cx, cy, 0.72), (0.11, 0.11, 0.88), M["ty_bronze"], bevel=0.010, parent=mg)

    # 3. Iconic Upward-Flaring Inverted-Pyramid Dougong Superstructure (z = 1.16 .. 2.80)!
    #    5 progressively wider cantilevered sandstone & bronze bracket tiers ("如斗似拱")!
    tiers = [
        # (z_center, width_x, depth_y, height, has_fins, led_mat)
        (1.28, 0.90, 0.86, 0.24, False, M["cbd_led_cyan"]),
        (1.54, 1.04, 0.98, 0.26, True,  None),
        (1.82, 1.18, 1.10, 0.28, True,  M["cbd_led_magenta"]),
        (2.12, 1.32, 1.22, 0.30, True,  None),
        (2.44, 1.44, 1.32, 0.32, True,  M["cbd_led_gold"]),
    ]
    for ti, (tz, tw, td, th, has_fins, led_m) in enumerate(tiers):
        # Main sandstone cantilevered bracket volume
        box_obj(f"SXM_Tier_{ti}", (0.0, 0.02, tz), (tw, td, th * 0.76), M["ty_sandstone"], bevel=0.018, parent=mg)
        # Recessed bronze horizontal shadow band + glowing gallery strip window between tiers!
        box_obj(f"SXM_BronzeBand_{ti}", (0.0, 0.02, tz - th * 0.44), (tw - 0.06, td - 0.06, th * 0.26), M["ty_bronze"], bevel=0.010, parent=mg)
        wmat = M["window_lit_warm"] if ti % 2 == 0 else M["window_lit_soft"]
        box_obj(f"SXM_StripWinF_{ti}", (0.0, 0.02 - td / 2.0 + 0.01, tz - th * 0.44), (tw * 0.78, 0.036, th * 0.14), wmat, bevel=0.003, parent=mg)
        box_obj(f"SXM_StripWinB_{ti}", (0.0, 0.02 + td / 2.0 - 0.01, tz - th * 0.44), (tw * 0.78, 0.036, th * 0.14), wmat, bevel=0.003, parent=mg)
        box_obj(f"SXM_StripWinR_{ti}", ( tw / 2.0 - 0.01, 0.02, tz - th * 0.44), (0.036, td * 0.78, th * 0.14), wmat, bevel=0.003, parent=mg)
        box_obj(f"SXM_StripWinL_{ti}", (-tw / 2.0 + 0.01, 0.02, tz - th * 0.44), (0.036, td * 0.78, th * 0.14), wmat, bevel=0.003, parent=mg)

        # Subtle architectural floodlight hairline accent along select cantilevered cornices
        if led_m is not None:
            box_obj(f"SXM_LED_{ti}", (0.0, 0.02, tz + th * 0.39), (tw + 0.015, td + 0.015, 0.020), led_m, bevel=0.003, parent=mg)

        # Rhythmic vertical bronze dougong louver fins wrapping the flaring outer walls!
        if has_fins:
            n_f = 5 + ti
            for fi in range(n_f):
                frac = -0.42 + (fi / float(n_f - 1)) * 0.84
                fx = frac * tw
                fy = frac * td
                box_obj(f"SXM_FinF_{ti}_{fi}", (fx, 0.02 - td / 2.0 - 0.008, tz), (0.024, 0.032, th * 0.72), M["ty_bronze"], bevel=0.004, parent=mg)
                box_obj(f"SXM_FinB_{ti}_{fi}", (fx, 0.02 + td / 2.0 + 0.008, tz), (0.024, 0.032, th * 0.72), M["ty_bronze"], bevel=0.004, parent=mg)
                box_obj(f"SXM_FinR_{ti}_{fi}", ( tw / 2.0 + 0.008, 0.02 + fy, tz), (0.032, 0.024, th * 0.72), M["ty_bronze"], bevel=0.004, parent=mg)
                box_obj(f"SXM_FinL_{ti}_{fi}", (-tw / 2.0 - 0.008, 0.02 + fy, tz), (0.032, 0.024, th * 0.72), M["ty_bronze"], bevel=0.004, parent=mg)

    # 4. Sweeping Monumental Crown Cornice & Glazed Pyramid Skylight (z = 2.60 .. 3.06)!
    box_obj("SXM_Crown_Trim", (0.0, 0.02, 2.66), (1.50, 1.38, 0.11), M["ty_bronze"], bevel=0.018, parent=mg)
    box_obj("SXM_Crown_Cap",  (0.0, 0.02, 2.74), (1.42, 1.30, 0.06), M["ty_sandstone"], bevel=0.014, parent=mg)
    # Central glazed museum pyramid skylight (uses Mat_Bamboo_Glass & Mat_Bamboo_Crown!)
    cyl_obj("SXM_Skylight_Glass", (0.0, 0.02, 2.90), 0.44, 0.28, M["bamboo_glass"], vertices=4, radius2=0.05, rotation=(0, 0, math.pi / 4.0), smooth=False, parent=mg)
    cyl_obj("SXM_Skylight_Crown", (0.0, 0.02, 3.04), 0.10, 0.05, M["bamboo_crown"], vertices=4, radius2=0.02, rotation=(0, 0, math.pi / 4.0), smooth=False, parent=mg)

    return mg


# ---------------------------------------------------------------------------
# Hero Street Building: Food Street Jin-Merchant Knife-Cut Noodle Hall (食品街晋商刀削面)
# ---------------------------------------------------------------------------
def build_jinshang_noodle_hall(root, M):
    # Centered at (-0.36, -0.20, 0.0), W = 2.10, D = 1.08 -> front wall y = -0.74, back wall y = +0.34
    # Eaves, vinegar jars, lanterns & tables stay strictly at y >= -1.12 (road curb y = -1.18)!
    jg = make_empty("Hero_Jinshang_Noodle_Hall", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.10, 1.08
    H_g, H_u = 0.78, 0.88

    # 1. Ground Floor: Jin-Merchant Carved Timber Archway, Crimson Pillars & Steaming Noodle Kitchen
    box_obj("TY_Ground_Core", (0.0, 0.12, H_g / 2.0), (W - 0.10, D - 0.24, H_g), M["ty_grey_brick"], bevel=0.018, parent=jg)
    # Warm glowing Shanxi lattice windows & doorway
    box_obj("TY_Shop_WinL", (-0.54, -0.29, 0.42), (0.64, 0.042, 0.48), M["shop_interior"], bevel=0.008, parent=jg)
    box_obj("TY_Shop_WinR", ( 0.54, -0.29, 0.42), (0.64, 0.042, 0.48), M["podium_glass"], bevel=0.008, parent=jg)
    # Traditional Chinese wood window lattice muntins
    for wx in (-0.54, 0.54):
        box_obj(f"TY_LatH_{wx:.2f}", (wx, -0.315, 0.42), (0.64, 0.016, 0.022), M["ty_carved_wood"], bevel=0.003, parent=jg)
        for dx in (-0.16, 0.0, 0.16):
            box_obj(f"TY_LatV_{wx:.2f}_{dx:.2f}", (wx + dx, -0.315, 0.42), (0.022, 0.016, 0.48), M["ty_carved_wood"], bevel=0.003, parent=jg)
    box_obj("TY_Shop_Door", (0.0, -0.30, 0.36), (0.32, 0.045, 0.62), M["ty_crimson_wood"], bevel=0.008, parent=jg)
    box_obj("TY_Shop_DoorGl", (0.0, -0.318, 0.42), (0.22, 0.022, 0.40), M["shop_interior"], bevel=0.004, parent=jg)

    # 4 Deep Crimson Jin-Merchant Lacquered Pillars on Carved Stone Drum Bases
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        cyl_obj(f"TY_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0 + 0.03), 0.052, H_g - 0.06, M["ty_crimson_wood"], vertices=14, parent=jg)
        cyl_obj(f"TY_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.06), 0.082, 0.12, M["ty_temple_stone"], vertices=12, parent=jg)
    # Carved wooden Jin-style archway lintel beam & decorative dougong brackets
    box_obj("TY_ArchBeam", (0.0, -D / 2.0 + 0.08, H_g - 0.06), (W - 0.08, 0.14, 0.12), M["ty_carved_wood"], bevel=0.012, parent=jg)
    # Sloped traditional grey-tile lower arcade eave (outer edge y_local = -0.74 -> y_world = -0.94 >= -1.12!)
    box_obj("TY_LowerEave", (0.0, -D / 2.0 - 0.09, H_g - 0.03), (W + 0.16, 0.26, 0.055), M["ty_grey_tile"], bevel=0.010, rotation=(math.radians(22), 0, 0), parent=jg)
    box_obj("TY_LowerEaveTrim", (0.0, -D / 2.0 - 0.20, H_g - 0.08), (W + 0.18, 0.032, 0.042), M["ty_gold_bronze"], bevel=0.005, parent=jg)

    # Signature Shanxi Aged Vinegar Ceramic Jars (老陈醋坛子) with Crimson Cloth Caps beside doorway!
    for vi, (vx, vy, vr) in enumerate(((-0.22, -D / 2.0 - 0.04, 0.052), (-0.12, -D / 2.0 - 0.07, 0.044), (0.86, -D / 2.0 - 0.05, 0.050))):
        sphere_obj(f"TY_VinegarJar_{vi}", (vx, vy, vr * 1.15), (vr, vr, vr * 1.25), M["ty_vinegar_jar"], subdivisions=2, parent=jg)
        cyl_obj(f"TY_VinegarCap_{vi}", (vx, vy, vr * 2.25), vr * 0.65, 0.032, M["stool_red"], vertices=12, parent=jg)

    # Cozy Outdoor Shanxi Knife-Cut Noodle Tables (y_world = -0.87 >= -1.12, clear of pedestrians!)
    for idx, tx in enumerate((-0.66, 0.44)):
        ty = -D / 2.0 - 0.13
        box_obj(f"TY_TableTop_{idx}", (tx, ty, 0.195), (0.20, 0.18, 0.024), M["ty_carved_wood"], bevel=0.006, parent=jg)
        cyl_obj(f"TY_TableLeg_{idx}", (tx, ty, 0.098), 0.020, 0.18, M["ty_carved_wood"], vertices=10, parent=jg)
        # Steaming blue-and-white bowl of Dao Xiao Mian + tiny black vinegar cruet!
        cyl_obj(f"TY_Bowl_{idx}", (tx - 0.03, ty, 0.224), 0.038, 0.034, M["ty_noodle_cream"], vertices=12, radius2=0.026, parent=jg)
        cyl_obj(f"TY_Cruet_{idx}", (tx + 0.045, ty + 0.02, 0.226), 0.018, 0.040, M["ty_vinegar_jar"], vertices=10, parent=jg)
        for dx in (-0.135, 0.135):
            cyl_obj(f"TY_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, M["stool_red"], vertices=12, parent=jg)

    # 2. Upper Floor: Classic Shanxi Grey-Brick Courtyard Wall + Carved Timber Balcony!
    z_u = H_g + H_u / 2.0
    box_obj("TY_Upper_Core", (0.0, 0.04, z_u), (W, D - 0.08, H_u), M["ty_grey_brick"], bevel=0.020, parent=jg)
    box_obj("TY_Mid_Ledge", (0.0, 0.0, H_g + 0.02), (W + 0.08, D + 0.06, 0.065), M["ty_temple_stone"], bevel=0.012, parent=jg)
    # Carved crimson upper pillars & wooden balcony balustrade
    for px in (-0.98, -0.34, 0.34, 0.98):
        box_obj(f"TY_UpCol_{px:.2f}", (px, -D / 2.0 + 0.03, z_u), (0.09, 0.09, H_u), M["ty_crimson_wood"], bevel=0.010, parent=jg)
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"TY_UpWinFrame_{bi}", (bx, -D / 2.0 + 0.06, z_u + 0.06), (0.44, 0.040, 0.48), M["ty_carved_wood"], bevel=0.008, parent=jg)
        box_obj(f"TY_UpWinGl_{bi}", (bx, -D / 2.0 + 0.042, z_u + 0.06), (0.34, 0.022, 0.38), wmat, bevel=0.004, parent=jg)
        box_obj(f"TY_UpWinMull_{bi}", (bx, -D / 2.0 + 0.032, z_u + 0.06), (0.020, 0.016, 0.38), M["ty_carved_wood"], bevel=0.003, parent=jg)
        # Carved crimson balcony railing
        box_obj(f"TY_BalcTop_{bi}", (bx, -D / 2.0 - 0.01, H_g + 0.24), (0.54, 0.032, 0.032), M["ty_crimson_wood"], bevel=0.006, parent=jg)
        for ri in range(5):
            rx = bx - 0.20 + ri * 0.10
            box_obj(f"TY_BalcBar_{bi}_{ri}", (rx, -D / 2.0 - 0.01, H_g + 0.14), (0.022, 0.022, 0.18), M["ty_carved_wood"], bevel=0.003, parent=jg)

    # Right Side Elevation (facing Road B): Carved Shanxi brick window + ground glowing display
    box_obj("TY_SideWin_U", (W / 2.0 + 0.008, 0.04, z_u + 0.06), (0.038, 0.44, 0.46), M["ty_carved_wood"], bevel=0.008, parent=jg)
    box_obj("TY_SideGl_U",  (W / 2.0 + 0.018, 0.04, z_u + 0.06), (0.022, 0.34, 0.36), M["window_lit_warm"], bevel=0.004, parent=jg)
    box_obj("TY_SideWin_G", (W / 2.0 - 0.03, 0.12, 0.40), (0.04, 0.42, 0.46), M["podium_glass"], bevel=0.008, parent=jg)

    # 3. Sweeping Traditional Shanxi Double-Pitched Grey-Tile Roof (悬山顶) + Sculpted Ridge Ornaments!
    z_r = H_g + H_u + 0.04
    box_obj("TY_EaveFrieze", (0.0, 0.02, z_r - 0.02), (W + 0.12, D + 0.10, 0.07), M["ty_crimson_wood"], bevel=0.010, parent=jg)
    box_obj("TY_Roof_Front", (0.0, -0.26, z_r + 0.16), (W + 0.28, 0.72, 0.075), M["ty_grey_tile"], bevel=0.016, rotation=(math.radians(24), 0, 0), parent=jg)
    box_obj("TY_Roof_Back",  (0.0,  0.30, z_r + 0.16), (W + 0.28, 0.72, 0.075), M["ty_grey_tile"], bevel=0.016, rotation=(math.radians(-24), 0, 0), parent=jg)
    # Grey-brick gable end fill triangles
    for sx in (-W / 2.0 + 0.02, W / 2.0 - 0.02):
        box_obj(f"TY_GableFill_{sx:.2f}", (sx, 0.02, z_r + 0.13), (0.09, 0.74, 0.24), M["ty_grey_brick"], bevel=0.012, parent=jg)
    # Main sculpted Shanxi brick roof ridge + twin corner ridge finials (吻兽)
    box_obj("TY_Roof_Ridge", (0.0, 0.02, z_r + 0.34), (W + 0.26, 0.11, 0.10), M["ty_temple_stone"], bevel=0.014, parent=jg)
    for rx in (-W / 2.0 - 0.08, W / 2.0 + 0.08):
        box_obj(f"TY_RidgeFinial_{rx:.2f}", (rx, 0.02, z_r + 0.43), (0.10, 0.12, 0.14), M["ty_grey_tile"], bevel=0.012, parent=jg)

    # 4. Crisp Chinese Signboards via sign_box!
    sign_box("Sign_TY_Main", (0.0, -D / 2.0 - 0.075, H_g + 0.08), (1.16, 0.07, 0.34), M["ty_main_sign"], M["ty_gold_bronze"], face_axis="y", parent=jg)
    sign_box("Sign_TY_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.48), (0.28, 0.08, 0.72), M["ty_vert_sign"], M["ty_crimson_wood"], face_axis="y", parent=jg)
    for bz in (H_g + 0.26, H_g + 0.70):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=jg)
    sign_box("Sign_TY_Cyan", (W / 2.0 + 0.34, -0.44, H_g + 0.74), (0.52, 0.072, 0.25), M["ty_cyan_sign"], M["metal_dark"], face_axis="y", parent=jg)
    for bz in (H_g + 0.66, H_g + 0.82):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.44, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=jg)
    sign_box("Sign_TY_Side", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.58, 0.26), M["ty_side_sign"], M["ty_gold_bronze"], face_axis="x", parent=jg)

    # 5. Back Elevation 360° Craft (Windows, Carved Timber Door, AC Units & 食品街 Courtyard Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"TY_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.28, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=jg)
        box_obj(f"TY_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.34, 0.06, 0.036), M["ty_temple_stone"], bevel=0.006, parent=jg)
    box_obj("TY_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["ty_crimson_wood"], bevel=0.008, parent=jg)
    box_obj("TY_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["ty_temple_stone"], bevel=0.006, parent=jg)
    sign_box("Sign_TY_Back", (0.28, D / 2.0 + 0.06, 0.80), (0.62, 0.065, 0.25), M["ty_back_sign"], M["ty_gold_bronze"], face_axis="y", parent=jg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"TY_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=jg)
        cyl_obj(f"TY_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=jg)

    # 6. Four Glowing Swaying Red Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.07), parent=jg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["ty_gold_bronze"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["ty_gold_bronze"], vertices=10, parent=lg)

    return jg


# ---------------------------------------------------------------------------
# Taiyuan Street Features: Grey-Brick & Timber Shelter (RIGHT), '并州' Totem, Scholar & Ginkgo Trees
# ---------------------------------------------------------------------------
def build_taiyuan_street_features(root, M):
    fg = make_empty("Taiyuan_Street_Features", parent=root)

    # 1. Shanxi Grey-Brick & Crimson Timber Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90°
    shg = make_empty("TY_Jin_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["ty_temple_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.030, 0.86, M["ty_crimson_wood"], vertices=12, parent=shg)
    # Traditional Shanxi pitched grey-tile roof + carved ridge
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.90), (1.44, 0.36, 0.052), M["ty_grey_tile"], bevel=0.014, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.14, 0.90), (1.44, 0.36, 0.052), M["ty_grey_tile"], bevel=0.014, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.02, 0.97), (1.48, 0.08, 0.062), M["ty_temple_stone"], bevel=0.012, parent=shg)
    # Grey-brick side trim piers
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["ty_grey_brick"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Carved wood bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["ty_carved_wood"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["ty_grey_brick"], bevel=0.005, parent=shg)

    # 2. Taiyuan Metro Sapphire-Blue '并州' Totem at (-2.12, -0.94)
    mg = make_empty("TY_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["ty_metro_blue"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["ty_metro_blue"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["ty_van_grey"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["ty_metro_blue"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. North-China Scholar Trees (国槐) & Golden Ginkgo Trees (银杏) — clear of lamps & pedestrians!
    scholar_mats = [M["scholar_deep"], M["scholar_mid"]]
    ginkgo_mats = [M["ginkgo_gold"], M["ginkgo_amber"]]
    build_tree_generic("Tree_TY_Ginkgo_Boulevard",  (-2.55, -3.35, 0.0), 0.96, M["tree_bark"], ginkgo_mats,  M, fg, seed=3511, style="round")
    build_tree_generic("Tree_TY_Scholar_BackPlaza", (-3.36, -0.15, 0.0), 0.94, M["tree_bark"], scholar_mats, M, fg, seed=3512, style="round")
    build_tree_generic("Tree_TY_Ginkgo_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], ginkgo_mats,  M, fg, seed=3513, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_taiyuan_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_taiyuan_textures()
    M = create_taiyuan_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=351, bush_accent_mat=M["ginkgo_gold"])
    build_yongzuo_twin_pagodas(root, M)
    build_shanxi_museum(root, M)
    build_jinshang_noodle_hall(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["ty_metro_blue"],
        portal_accent_mat=M["ty_metro_blue"],
        flower_mats=[M["ginkgo_gold"], M["peony_crimson"], M["ginkgo_amber"]],
        seed=352,
    )
    build_taiyuan_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["ty_bronze"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Taiyuan Vehicles:
    #   - Signature Cyan-Blue BYD Taiyuan EV Taxi (太原纯电比亚迪青蓝出租车)
    #   - Warm Amber-Grey City Shuttle (太原公交小巴)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["ty_byd_cyan"],  M["car_white"],   M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["ty_van_amber"], M["ty_van_grey"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.18, 2.05, 6.02), loc2=(1.62, 2.55, 4.65))

    setup_studio_and_export(
        root,
        city_slug="taiyuan",
        opts=opts,
        sky_top="#78b0e6",
        sky_mid="#d2e4f5",
        sky_bot="#f3ece0",
        ortho_scale=13.5,
        target_z=1.74,
    )


if __name__ == "__main__":
    build_taiyuan_diorama()
