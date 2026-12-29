"""Linyi (临沂) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Linyi Broadcast & TV Tower / Yimeng Pearl Tower (临沂广播电视塔·沂蒙明珠) —
                unmistakable slender pale-silver & sapphire-glass tapering broadcast tower (z = 0..5.56)
                with 4 sweeping silver buttress legs, gleaming golden-ringed double-sphere observation deck
                (Mat_PA_Glass, Mat_CBD_LED_Gold, Mat_CBD_LED_Cyan, Mat_CBD_LED_Magenta) & tall broadcast spire
  - Back-Right: Wang Xizhi Former Residence Calligraphy Sage Pavilion (王羲之故居书圣阁) —
                elegant Eastern Jin / classical dark-grey upturned-eave 3-story timber pavilion (z ≈ 3.16)
                with white plaster walls, vermilion columns, '书圣阁' plaque & ink-wash lotus pond terrace
                (y_max <= 2.24 <= 2.45)
  - Front-Ctr:  Langya Ancient Street Stir-Fried Chicken & Pancake Shop (琅琊古城临沂炒鸡煎饼铺) —
                warm grey-brick & honey-cedar timber 2-story corner tavern with calligraphy scroll banner,
                warm glowing kitchen (Mat_Ramen_Shoji), outdoor stools (y >= -1.12),
                crisp signs (临沂炒鸡/书圣/琅琊/煎饼/沂河街), 360° back facade & 4 crimson lanterns (Anim_Lantern_0..3)
  - Elevated:   Linyi Yihe riverside emerald-and-gold stripe elevated train + lotus-and-willow viaduct planters
  - Street:     Emerald '琅琊' metro totem, classical grey-tile bus shelter on RIGHT sidewalk (3.44, 1.08),
                lush weeping willow & golden ginkgo trees, vibrant cyan-and-white Linyi taxi (Anim_Car_Taxi),
                and warm terracotta logistics-hub mini-van (Anim_Car_KeiVan)

Outputs:
  models/linyi.blend, models/linyi.glb, models/linyi_preview.png
"""

from pathlib import Path
import math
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
# Procedural Textures & Native CoreText Linyi Signage
# ---------------------------------------------------------------------------
def generate_linyi_textures():
    textures = generate_common_textures(seed=539, sidewalk_tint=(0.80, 0.82, 0.80))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 临沂炒鸡
    textures["ly_main_sign"] = make_cjk_sign_image(
        "Tex_LY_Main_Sign",
        "临沂炒鸡",
        bg_hex="#7a1b16",
        fg_hex="#ffe484",
        border_hex="#e6b03e",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Vertical Calligraphy Scroll Banner (Mat_PA_Sign): 书圣
    textures["ly_scroll_sign"] = make_cjk_sign_image(
        "Tex_LY_Scroll_Sign",
        "书圣",
        bg_hex="#f4ecd8",
        fg_hex="#1c1e24",
        border_hex="#b52822",
        width=180,
        height=440,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Projecting Sign (Mat_Neon_Cyan): 琅琊
    textures["ly_cyan_sign"] = make_cjk_sign_image(
        "Tex_LY_Cyan_Sign",
        "琅琊",
        bg_hex="#0e3a3e",
        fg_hex="#82f7dc",
        border_hex="#e8be4a",
        width=320,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Side Plaque facing Road B (Mat_Neon_Pink): 煎饼
    textures["ly_side_sign"] = make_cjk_sign_image(
        "Tex_LY_Side_Sign",
        "煎饼",
        bg_hex="#9e4522",
        fg_hex="#fff2cf",
        border_hex="#f0b848",
        width=320,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 沂河街
    textures["ly_back_sign"] = make_cjk_sign_image(
        "Tex_LY_Back_Sign",
        "沂河街",
        bg_hex="#183d38",
        fg_hex="#ffeaa8",
        border_hex="#6ccca8",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Wang Xizhi Pavilion Plaque: 书圣阁
    textures["ly_pavilion_sign"] = make_cjk_sign_image(
        "Tex_LY_Pavilion_Sign",
        "书圣阁",
        bg_hex="#1d222c",
        fg_hex="#f7d56a",
        border_hex="#c49438",
        width=340,
        height=140,
        vertical=False,
        font_style="serif",
    )
    # 7. Linyi Emerald Metro Totem (Mat_Metro_Logo): 琅琊
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_LY_Metro",
        "琅琊",
        bg_hex="#167c5e",
        fg_hex="#ffffff",
        border_hex="#f0d478",
    )
    return textures


def create_linyi_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#ba8250", soil_dark_hex="#584b44", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.18

    # Sleek pale-silver broadcast tower glass & metallic finish (preserve exact contract names!)
    for k in ("pa_glass", "pa_steel"):
        if k in M:
            bpy.data.materials.remove(M[k], do_unlink=True)
    M["pa_glass"] = make_mat("Mat_PA_Glass", hex_col("#24608c"), roughness=0.12, metallic=0.30, specular=0.84, coat=0.60)
    M["pa_steel"] = make_mat("Mat_PA_Steel", hex_col("#e4eaf2"), roughness=0.24, metallic=0.64, specular=0.72)

    M.update({
        # Yimeng Pearl TV Tower Gold & Silver
        "ly_tower_silver": make_mat("Mat_LY_Tower_Silver", hex_col("#dce3ec"), roughness=0.26, metallic=0.58, specular=0.70),
        "ly_tower_gold": make_mat("Mat_LY_Tower_Gold", hex_col("#f0ba3c"), roughness=0.22, metallic=0.82, specular=0.86, coat=0.42),
        "ly_marble_white": make_mat("Mat_LY_Marble_White", hex_col("#f0ece2"), roughness=0.54, specular=0.26),

        # Wang Xizhi Calligraphy Pavilion & Ink-Wash Lotus Pond
        "ly_tile_grey": make_mat("Mat_LY_Tile_Grey", hex_col("#3a424d"), roughness=0.62, specular=0.28),
        "ly_tile_ridge": make_mat("Mat_LY_Tile_Ridge", hex_col("#545f6e"), roughness=0.54, specular=0.32),
        "ly_vermilion": make_mat("Mat_LY_Vermilion", hex_col("#b52822"), roughness=0.44, coat=0.25),
        "ly_wall_white": make_mat("Mat_LY_Wall_White", hex_col("#f4efe4"), roughness=0.66),
        "ly_pond_ink": make_mat("Mat_LY_Pond_Ink", hex_col("#1f6e6e"), roughness=0.12, metallic=0.10, specular=0.84, coat=0.65),
        "ly_lotus_pink": make_mat("Mat_LY_Lotus_Pink", hex_col("#ee6a9c"), roughness=0.44),
        "ly_lotus_leaf": make_mat("Mat_LY_Lotus_Leaf", hex_col("#2d8a56"), roughness=0.58),

        # Langya Ancient Street Tavern (Grey Brick & Warm Honey Cedar Timber)
        "ly_grey_brick": make_mat("Mat_LY_Grey_Brick", hex_col("#767d85"), roughness=0.76, specular=0.16),
        "ly_cedar_wood": make_mat("Mat_LY_Cedar_Wood", hex_col("#a66334"), roughness=0.56, specular=0.22),
        "ly_cedar_dark": make_mat("Mat_LY_Cedar_Dark", hex_col("#6b3c1e"), roughness=0.62),
        "ly_claypot": make_mat("Mat_LY_Claypot", hex_col("#9c4428"), roughness=0.60),

        # Signage (exact WebGL emissive contract!)
        "ly_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#7a1b16"), roughness=0.24, emission_strength=em_sign, image=textures["ly_main_sign"], image_emission=True),
        "ly_scroll_sign": make_mat("Mat_PA_Sign", hex_col("#f4ecd8"), roughness=0.28, emission_strength=em_sign * 0.95, image=textures["ly_scroll_sign"], image_emission=True),
        "ly_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#0e3a3e"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["ly_cyan_sign"], image_emission=True),
        "ly_side_sign": make_mat("Mat_Neon_Pink", hex_col("#9e4522"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["ly_side_sign"], image_emission=True),
        "ly_back_sign": make_mat("Mat_Neon_Purple", hex_col("#183d38"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["ly_back_sign"], image_emission=True),
        "ly_pavilion_sign": make_mat("Mat_LY_Pavilion_Sign", hex_col("#1d222c"), roughness=0.24, emission_strength=1.4 if night_mode else 0.14, image=textures["ly_pavilion_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#167c5e"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Linyi Yihe Transit & Vehicles
        "ly_yihe_emerald": make_mat("Mat_LY_Yihe_Emerald", hex_col("#188a68"), roughness=0.24, metallic=0.18, coat=0.46),
        "ly_yihe_gold": make_mat("Mat_LY_Yihe_Gold", hex_col("#ebb838"), roughness=0.26, metallic=0.40, coat=0.40),
        "ly_taxi_cyan": make_mat("Mat_LY_Taxi_Cyan", hex_col("#1ca6cc"), roughness=0.22, coat=0.58),
        "ly_van_terracotta": make_mat("Mat_LY_Van_Terracotta", hex_col("#d45f32"), roughness=0.24, coat=0.52),
        "ly_van_cream": make_mat("Mat_LY_Van_Cream", hex_col("#f5efe2"), roughness=0.28, coat=0.44),

        # Weeping Willow & Golden Ginkgo Trees
        "ly_willow_bright": make_mat("Mat_LY_Willow_Bright", hex_col("#5ab854"), roughness=0.56),
        "ly_willow_deep": make_mat("Mat_LY_Willow_Deep", hex_col("#2d8242"), roughness=0.60),
        "ly_ginkgo_gold": make_mat("Mat_LY_Ginkgo_Gold", hex_col("#ebb426"), roughness=0.48),
        "ly_ginkgo_amber": make_mat("Mat_LY_Ginkgo_Amber", hex_col("#d98e1e"), roughness=0.52),
    })
    return M


# ---------------------------------------------------------------------------
# Geometry Helpers: Classical Concave Sweeping Upturned-Eave Pagoda Roof
# ---------------------------------------------------------------------------
def build_upturned_square_roof(name, center_z, w_bot, w_top, height, flare, mat, parent, segments=4):
    """Build an authentic Eastern Jin / Classical Chinese concave sweeping roof with upturned corners!"""
    bm = bmesh.new()
    rings = []
    # 4 vertical profile steps creating graceful concave swoop + dramatic upturned eaves at bottom corners
    steps = [
        (0.00, 1.00, flare),
        (0.28, 0.78, flare * 0.25),
        (0.66, 0.44, 0.0),
        (1.00, w_top / max(w_bot, 1e-4), 0.0),
    ]
    for frac_z, frac_w, lift in steps:
        hw = w_bot * 0.5 * frac_w
        z_base = center_z + frac_z * height
        ring = []
        # 8 vertices per square ring (4 corners + 4 edge midpoints) so corners lift higher than edges!
        pts = [
            (-hw, -hw, z_base + lift),
            ( 0.0, -hw * 0.94, z_base),
            ( hw, -hw, z_base + lift),
            ( hw * 0.94, 0.0, z_base),
            ( hw,  hw, z_base + lift),
            ( 0.0,  hw * 0.94, z_base),
            (-hw,  hw, z_base + lift),
            (-hw * 0.94, 0.0, z_base),
        ]
        for pt in pts:
            ring.append(bm.verts.new(pt))
        rings.append(ring)

    bm.verts.ensure_lookup_table()
    # Bottom cap (closes underside cleanly)
    bm.faces.new(list(reversed(rings[0])))
    # Side sloping roof panels
    for r_i in range(len(rings) - 1):
        r0, r1 = rings[r_i], rings[r_i + 1]
        n = len(r0)
        for k in range(n):
            kn = (k + 1) % n
            bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
    # Top cap
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


# ---------------------------------------------------------------------------
# Landmark #1: Linyi Broadcast & TV Tower / Yimeng Pearl Tower (z ≈ 5.56)
# ---------------------------------------------------------------------------
def build_yimeng_pearl_tower(root, M):
    # Centered at (-2.38, 1.12, 0.0); footprint diameter <= 1.56 -> y_max = 1.90 <= 2.42
    tg = make_empty("Landmark_Yimeng_Pearl_Tower", location=(-2.38, 1.12, 0.0), parent=root)

    # 1. Circular Riverside Marble & Glass Podium Base (z = 0..0.46)
    cyl_obj("YM_Base_Step",   (0.0, 0.0, 0.06), 0.78, 0.12, M["ly_marble_white"], vertices=24, bevel=0.015, parent=tg)
    cyl_obj("YM_Base_Hall",   (0.0, 0.0, 0.25), 0.64, 0.28, M["bamboo_glass"], vertices=24, parent=tg)
    cyl_obj("YM_Base_Ring",   (0.0, 0.0, 0.41), 0.69, 0.07, M["ly_tower_silver"], vertices=24, bevel=0.012, parent=tg)
    cyl_obj("YM_Base_GoldRim",(0.0, 0.0, 0.45), 0.70, 0.025, M["cbd_led_gold"], vertices=24, parent=tg)
    # 8 silver vertical podium fins around the glass lobby
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi
        px, py = math.cos(ang) * 0.65, math.sin(ang) * 0.65
        box_obj(f"YM_PodFin_{k}", (px, py, 0.26), (0.045, 0.075, 0.30), M["ly_tower_silver"], bevel=0.006, rotation=(0, 0, ang), parent=tg)

    # 2. Four Sweeping Sculptural Silver Buttress Legs + Slender Tapering Broadcast Shaft (z = 0.40..3.45)
    for k in range(4):
        ang = (k / 4.0) * 2.0 * math.pi + math.pi * 0.25
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [
            (ca * 0.60, sa * 0.60, 0.18),
            (ca * 0.44, sa * 0.44, 0.72),
            (ca * 0.28, sa * 0.28, 1.32),
            (ca * 0.18, sa * 0.18, 1.92),
        ]
        tube_curve(f"YM_Leg_{k}", pts, 0.078, M["ly_tower_silver"], parent=tg, bevel_res=4, radii=[1.15, 1.0, 0.85, 0.65])
        # Glowing cyan light stripe racing up each sweeping leg!
        pts_led = [(p[0] * 1.08, p[1] * 1.08, p[2]) for p in pts]
        tube_curve(f"YM_LegLED_{k}", pts_led, 0.018, M["cbd_led_cyan"], parent=tg, bevel_res=3)

    # Central slender tapering pale-silver & glass fluted broadcast shaft
    cyl_obj("YM_Shaft_Lower", (0.0, 0.0, 1.88), 0.23, 2.95, M["ly_tower_silver"], vertices=16, radius2=0.145, parent=tg)
    # Four recessed vertical sapphire-glass panoramic elevator strips (Mat_PA_Glass) + cyan LED ribs
    for k in range(4):
        ang = (k / 4.0) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        tube_curve(
            f"YM_GlassStrip_{k}",
            [(ca * 0.21, sa * 0.21, 0.46), (ca * 0.145, sa * 0.145, 3.25)],
            0.038,
            M["pa_glass"],
            parent=tg,
            bevel_res=3,
        )
        tube_curve(
            f"YM_ShaftCyan_{k}",
            [(ca * 0.235, sa * 0.235, 0.48), (ca * 0.165, sa * 0.165, 3.22)],
            0.014,
            M["cbd_led_cyan"],
            parent=tg,
            bevel_res=2,
        )
    # Mid-shaft structural silver & golden collar rings
    for rz, rr in ((1.52, 0.25), (2.28, 0.21), (2.90, 0.19)):
        cyl_obj(f"YM_ShaftRing_{rz:.2f}", (0.0, 0.0, rz), rr, 0.055, M["ly_tower_silver"], vertices=18, parent=tg)
        cyl_obj(f"YM_ShaftGold_{rz:.2f}", (0.0, 0.0, rz + 0.036), rr + 0.014, 0.022, M["cbd_led_gold"], vertices=18, parent=tg)

    # 3. Unmistakable Gleaming Golden-Ringed Double-Sphere Observation Deck (z = 3.05..4.58)!
    # --- Lower Main Observation Pearl (z = 3.52, radius = 0.50) ---
    z_s1 = 3.52
    # Sculpted flaring neck under main sphere
    cyl_obj("YM_Neck_Low", (0.0, 0.0, 3.08), 0.16, 0.22, M["ly_tower_silver"], vertices=20, radius2=0.34, parent=tg)
    # Main sapphire-glass sphere (Mat_PA_Glass)
    sphere_obj("YM_Pearl_Lower", (0.0, 0.0, z_s1), (0.49, 0.49, 0.43), M["pa_glass"], subdivisions=3, parent=tg)
    # Warm glowing panoramic observation window gallery band around equator!
    cyl_obj("YM_ObsBand_Glow", (0.0, 0.0, z_s1), 0.495, 0.14, M["window_lit_warm"], vertices=24, parent=tg)
    # 12 crisp silver vertical mullions dividing the panoramic viewing gallery
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        box_obj(f"YM_ObsMull_{k}", (math.cos(ang) * 0.498, math.sin(ang) * 0.498, z_s1), (0.024, 0.026, 0.18), M["ly_tower_silver"], bevel=0.004, rotation=(0, 0, ang), parent=tg)
    # Twin bold GLEAMING GOLDEN EQUATORIAL RINGS framing the lower pearl (unmistakable Yimeng Pearl signature!)
    cyl_obj("YM_GoldRing_LowBot", (0.0, 0.0, z_s1 - 0.11), 0.545, 0.048, M["ly_tower_gold"], vertices=28, parent=tg)
    cyl_obj("YM_GoldRing_LowTop", (0.0, 0.0, z_s1 + 0.11), 0.545, 0.048, M["ly_tower_gold"], vertices=28, parent=tg)
    cyl_obj("YM_GoldLED_LowMid",  (0.0, 0.0, z_s1 - 0.145), 0.556, 0.024, M["cbd_led_gold"], vertices=28, parent=tg)
    cyl_obj("YM_CyanLED_LowTop",  (0.0, 0.0, z_s1 + 0.145), 0.556, 0.024, M["cbd_led_cyan"], vertices=28, parent=tg)
    # Subtle magenta accent rim under the lower pearl
    cyl_obj("YM_MagLED_Low",      (0.0, 0.0, z_s1 - 0.25), 0.42, 0.026, M["cbd_led_magenta"], vertices=24, parent=tg)

    # Connecting slender glass-and-silver throat between the two spheres
    cyl_obj("YM_Inter_Neck", (0.0, 0.0, 3.98), 0.15, 0.34, M["ly_tower_silver"], vertices=16, radius2=0.13, parent=tg)

    # --- Upper Sky-Lounge Pearl (z = 4.28, radius = 0.30) ---
    z_s2 = 4.28
    sphere_obj("YM_Pearl_Upper", (0.0, 0.0, z_s2), (0.30, 0.30, 0.27), M["pa_glass"], subdivisions=3, parent=tg)
    cyl_obj("YM_SkyBand_Glow",   (0.0, 0.0, z_s2), 0.304, 0.095, M["window_lit_soft"], vertices=20, parent=tg)
    cyl_obj("YM_GoldRing_Up1",   (0.0, 0.0, z_s2 - 0.068), 0.345, 0.036, M["ly_tower_gold"], vertices=24, parent=tg)
    cyl_obj("YM_GoldRing_Up2",   (0.0, 0.0, z_s2 + 0.068), 0.345, 0.036, M["cbd_led_gold"], vertices=24, parent=tg)
    cyl_obj("YM_CyanCrown_Up",   (0.0, 0.0, z_s2 + 0.17),  0.22,  0.032, M["cbd_led_cyan"], vertices=20, parent=tg)

    # 4. Tall Tapering Broadcast Spire reaching z ≈ 5.56!
    cyl_obj("YM_Spire_Base",  (0.0, 0.0, 4.66), 0.095, 0.34, M["ly_tower_silver"], vertices=14, radius2=0.058, parent=tg)
    cyl_obj("YM_Spire_Dish1", (0.0, 0.0, 4.78), 0.155, 0.032, M["ly_tower_gold"], vertices=18, parent=tg)
    cyl_obj("YM_Spire_Mid",   (0.0, 0.0, 5.02), 0.052, 0.44, M["ly_tower_silver"], vertices=12, radius2=0.026, parent=tg)
    cyl_obj("YM_Spire_Dish2", (0.0, 0.0, 5.10), 0.110, 0.026, M["cbd_led_cyan"], vertices=16, parent=tg)
    cyl_obj("YM_Spire_Tip",   (0.0, 0.0, 5.38), 0.024, 0.34, M["ly_tower_silver"], vertices=10, radius2=0.008, parent=tg)
    sphere_obj("YM_Spire_Beacon", (0.0, 0.0, 5.56), 0.036, M["cbd_led_gold"], subdivisions=2, parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Landmark #2: Wang Xizhi Former Residence Calligraphy Sage Pavilion (z ≈ 3.16)
# ---------------------------------------------------------------------------
def build_shusheng_pavilion(root, M):
    # Centered at (0.26, 1.52, 0.0); footprint 1.48 x 1.40 -> y_max = 2.22 <= 2.45 (strict viaduct clearance!)
    pg = make_empty("Landmark_Shusheng_Pavilion", location=(0.26, 1.52, 0.0), parent=root)

    # 1. Elevated Ink-Wash Lotus Pond Terrace (鹅池 / 洗砚池)
    box_obj("SS_Terrace_Base", (0.0, 0.0, 0.06), (1.48, 1.40, 0.12), M["ly_marble_white"], bevel=0.018, parent=pg)
    # Recessed tranquil ink-wash jade pond wrapping front & right of the pavilion
    box_obj("SS_Pond_Curb",    (0.06, -0.06, 0.122), (1.28, 1.22, 0.042), M["ly_grey_brick"], bevel=0.010, parent=pg)
    box_obj("SS_Pond_Water",   (0.08, -0.08, 0.136), (1.18, 1.12, 0.024), M["ly_pond_ink"], bevel=0.004, parent=pg)

    # Stylized emerald lotus pads & delicate pink lotus blossoms floating on the ink-wash pond!
    lotus_spots = [(-0.46, -0.52), (-0.18, -0.56), (0.36, -0.50), (0.54, -0.18), (0.54, 0.24)]
    for li, (lx, ly) in enumerate(lotus_spots):
        cyl_obj(f"SS_LotusPad_{li}", (lx, ly, 0.152), 0.075, 0.012, M["ly_lotus_leaf"], vertices=14, parent=pg)
        if li in (0, 2, 3):
            sphere_obj(f"SS_LotusBloom_{li}", (lx + 0.015, ly - 0.01, 0.172), (0.036, 0.036, 0.026), M["ly_lotus_pink"], subdivisions=2, parent=pg)

    # Classical white-stone balustrade corner posts & miniature stepped entrance bridge on front (-Y)
    for bx, by in ((-0.64, -0.62), (0.64, -0.62), (0.64, 0.60), (-0.64, 0.60)):
        box_obj(f"SS_Post_{bx:.2f}_{by:.2f}", (bx, by, 0.20), (0.065, 0.065, 0.16), M["ly_marble_white"], bevel=0.008, parent=pg)
    box_obj("SS_Bridge_Deck", (0.0, -0.54, 0.175), (0.28, 0.30, 0.045), M["ly_marble_white"], bevel=0.008, parent=pg)

    # Raised pavilion stone podium inside the lotus pond
    box_obj("SS_Podium", (0.0, 0.0, 0.22), (0.96, 0.96, 0.18), M["ly_marble_white"], bevel=0.016, parent=pg)

    # 2. Three-Story Eastern Jin / Classical Upturned-Eave Timber Pavilion (z = 0.31..3.16)!
    tier_specs = [
        # (idx, z_floor, body_w, body_h, roof_w_bot, roof_w_top, roof_h, flare)
        (0, 0.31, 0.78, 0.66, 1.18, 0.70, 0.28, 0.085),
        (1, 1.18, 0.64, 0.56, 1.00, 0.56, 0.26, 0.080),
        (2, 1.94, 0.50, 0.48, 0.84, 0.12, 0.38, 0.095),
    ]
    for ti, zf, bw, bh, rw_b, rw_t, rh, flare in tier_specs:
        # White plaster core wall
        box_obj(f"SS_Core_{ti}", (0.0, 0.0, zf + bh * 0.5), (bw, bw, bh), M["ly_wall_white"], bevel=0.012, parent=pg)
        # 4 bold vermilion corner columns + 4 mid-edge columns (8 classical columns per tier!)
        col_r = 0.032 - ti * 0.003
        half_c = bw * 0.5 + 0.012
        col_pts = [
            (-half_c, -half_c), (half_c, -half_c), (half_c, half_c), (-half_c, half_c),
            (0.0, -half_c), (0.0, half_c), (-half_c, 0.0), (half_c, 0.0),
        ]
        for ci, (cx, cy) in enumerate(col_pts):
            if ti == 2 and ci >= 4:
                continue  # Top tier keeps 4 crisp corner columns
            cyl_obj(f"SS_Col_{ti}_{ci}", (cx, cy, zf + bh * 0.5), col_r, bh, M["ly_vermilion"], vertices=10, parent=pg)
            cyl_obj(f"SS_ColBase_{ti}_{ci}", (cx, cy, zf + 0.025), col_r * 1.35, 0.045, M["ly_marble_white"], vertices=10, parent=pg)
        # Vermilion lintel & bracket beam band (dougong) under each eave
        box_obj(f"SS_Beam_{ti}", (0.0, 0.0, zf + bh - 0.03), (bw + 0.09, bw + 0.09, 0.068), M["ly_vermilion"], bevel=0.008, parent=pg)
        box_obj(f"SS_GoldTrim_{ti}", (0.0, 0.0, zf + bh + 0.01), (bw + 0.11, bw + 0.11, 0.026), M["cbd_led_gold"], bevel=0.004, parent=pg)

        # Warm glowing classical timber-lattice windows on all 4 sides!
        win_w = bw * 0.48
        win_h = bh * 0.56
        wmat = M["window_lit_warm"] if ti != 1 else M["window_lit_soft"]
        for s_tag, loc, dims in (
            ("F", (0.0, -bw / 2.0 - 0.006, zf + bh * 0.46), (win_w, 0.026, win_h)),
            ("B", (0.0,  bw / 2.0 + 0.006, zf + bh * 0.46), (win_w, 0.026, win_h)),
            ("R", ( bw / 2.0 + 0.006, 0.0, zf + bh * 0.46), (0.026, win_w, win_h)),
            ("L", (-bw / 2.0 - 0.006, 0.0, zf + bh * 0.46), (0.026, win_w, win_h)),
        ):
            box_obj(f"SS_WinFrame_{ti}_{s_tag}", loc, dims, M["ly_cedar_dark"], bevel=0.004, parent=pg)
            inner_d = (dims[0] * 0.80, dims[1] + 0.01, dims[2] * 0.80) if s_tag in ("F", "B") else (dims[0] + 0.01, dims[1] * 0.80, dims[2] * 0.80)
            box_obj(f"SS_WinGlow_{ti}_{s_tag}", loc, inner_d, wmat, bevel=0.003, parent=pg)

        # Carved vermilion wooden veranda railings on upper stories (ti = 1, 2)
        if ti > 0:
            balc_w = bw + 0.16
            box_obj(f"SS_BalcFloor_{ti}", (0.0, 0.0, zf - 0.01), (balc_w + 0.04, balc_w + 0.04, 0.04), M["ly_cedar_dark"], bevel=0.008, parent=pg)
            box_obj(f"SS_BalcRailF_{ti}", (0.0, -balc_w * 0.5, zf + 0.08), (balc_w, 0.024, 0.12), M["ly_vermilion"], bevel=0.004, parent=pg)
            box_obj(f"SS_BalcRailB_{ti}", (0.0,  balc_w * 0.5, zf + 0.08), (balc_w, 0.024, 0.12), M["ly_vermilion"], bevel=0.004, parent=pg)
            box_obj(f"SS_BalcRailR_{ti}", ( balc_w * 0.5, 0.0, zf + 0.08), (0.024, balc_w, 0.12), M["ly_vermilion"], bevel=0.004, parent=pg)
            box_obj(f"SS_BalcRailL_{ti}", (-balc_w * 0.5, 0.0, zf + 0.08), (0.024, balc_w, 0.12), M["ly_vermilion"], bevel=0.004, parent=pg)

        # Sweeping dark-grey upturned-eave roof!
        roof_z = zf + bh + 0.01
        build_upturned_square_roof(f"SS_Roof_{ti}", roof_z, rw_b, rw_t, rh, flare, M["ly_tile_grey"], pg)
        # Crisp diagonal corner ridge ribs accentuating the upturned eaves!
        for cx in (-1.0, 1.0):
            for cy in (-1.0, 1.0):
                p0 = (cx * rw_b * 0.49, cy * rw_b * 0.49, roof_z + flare + 0.01)
                p1 = (cx * rw_t * 0.48, cy * rw_t * 0.48, roof_z + rh + 0.01)
                tube_curve(f"SS_Ridge_{ti}_{cx:.0f}_{cy:.0f}", [p0, p1], 0.016, M["ly_tile_ridge"], parent=pg, bevel_res=2)

    # '书圣阁' Classical Inscribed Plaque hanging proudly on Tier 2 front facade
    sign_box("Sign_SS_Plaque", (0.0, -0.37, 1.66), (0.34, 0.045, 0.14), M["ly_pavilion_sign"], M["ly_tower_gold"], face_axis="y", parent=pg)

    # Gilded Calligraphy Finial Spire crowning the top upturned roof (z = 2.80..3.16)!
    cyl_obj("SS_Finial_Base", (0.0, 0.0, 2.84), 0.085, 0.08, M["ly_tower_gold"], vertices=12, radius2=0.055, parent=pg)
    sphere_obj("SS_Finial_Orb1", (0.0, 0.0, 2.93), 0.058, M["ly_tower_gold"], subdivisions=2, parent=pg)
    cyl_obj("SS_Finial_Spire", (0.0, 0.0, 3.06), 0.022, 0.20, M["cbd_led_gold"], vertices=10, radius2=0.006, parent=pg)
    sphere_obj("SS_Finial_Tip", (0.0, 0.0, 3.16), 0.024, M["cbd_led_gold"], subdivisions=2, parent=pg)

    return pg


# ---------------------------------------------------------------------------
# Hero Street Building: Langya Ancient Street Stir-Fried Chicken & Pancake Tavern
# ---------------------------------------------------------------------------
def build_langya_tavern(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # All awnings, outdoor stools & lanterns strictly inside y >= -1.12 & clear of Ped_2 (0.56, -1.06)!
    hg = make_empty("Hero_Langya_Tavern", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.84

    # 1. Ground Floor: Warm Grey-Brick & Cedar Timber Open-Kitchen Tavern
    box_obj("LY_Ground_Core", (0.0, 0.10, H_g / 2.0), (W - 0.14, D - 0.24, H_g), M["ly_grey_brick"], bevel=0.018, parent=hg)
    # Warm glowing stir-fried chicken kitchen window (Mat_Ramen_Shoji!) & pancake counter (Mat_Konbini_Glass)
    box_obj("LY_Kitchen_WinL", (-0.52, -0.28, 0.40), (0.66, 0.045, 0.54), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("LY_Pancake_WinR", ( 0.52, -0.28, 0.40), (0.66, 0.045, 0.54), M["podium_glass"], bevel=0.008, parent=hg)
    # Cedar timber door & kitchen counter mullions
    box_obj("LY_Tavern_Door",  ( 0.00, -0.29, 0.36), (0.30, 0.048, 0.62), M["ly_cedar_dark"], bevel=0.008, parent=hg)
    box_obj("LY_Tavern_DoorG", ( 0.00, -0.308, 0.40), (0.22, 0.025, 0.44), M["shop_interior"], bevel=0.004, parent=hg)

    # 4 Front Honey-Cedar Arcade Columns on stone plinths
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        cyl_obj(f"LY_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), 0.062, H_g, M["ly_cedar_wood"], vertices=12, parent=hg)
        box_obj(f"LY_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.06), (0.16, 0.16, 0.12), M["ly_marble_white"], bevel=0.010, parent=hg)

    # Traditional dark-grey tiled sloping timber eave awning (outer edge y_world = -0.94 >= -1.12!)
    box_obj("LY_Eave_Awning", (0.0, -D / 2.0 - 0.09, H_g - 0.08), (W + 0.08, 0.24, 0.048), M["ly_tile_grey"], bevel=0.008, rotation=(math.radians(20), 0, 0), parent=hg)
    box_obj("LY_Eave_Beam",   (0.0, -D / 2.0 + 0.02, H_g - 0.05), (W + 0.06, 0.08, 0.075), M["ly_cedar_dark"], bevel=0.008, parent=hg)

    # Outdoor Timber Tables, Low Stools & Steaming Stir-Fried Chicken Clay-Pots (y_world = -0.90 >= -1.12, clear of Ped_2!)
    for idx, tx in enumerate((-0.64, 0.34)):
        ty = -D / 2.0 - 0.14  # y_world = -0.90
        box_obj(f"LY_TableTop_{idx}", (tx, ty, 0.195), (0.24, 0.18, 0.026), M["ly_cedar_wood"], bevel=0.006, parent=hg)
        for lx in (-0.09, 0.09):
            box_obj(f"LY_TableLeg_{idx}_{lx:.2f}", (tx + lx, ty, 0.095), (0.026, 0.14, 0.18), M["ly_cedar_dark"], bevel=0.004, parent=hg)
        # Signature Linyi Stir-Fried Chicken Clay-Pot & Rolled Pancake Plate
        cyl_obj(f"LY_ClayPot_{idx}", (tx - 0.035, ty, 0.228), 0.044, 0.040, M["ly_claypot"], vertices=12, parent=hg)
        cyl_obj(f"LY_Pancake_{idx}", (tx + 0.055, ty + 0.01, 0.218), 0.034, 0.016, M["ly_ginkgo_gold"], vertices=12, parent=hg)
        # Traditional red-lacquered & cedar low stools
        for dx, smat in ((-0.165, M["stool_red"]), (0.165, M["ly_cedar_wood"])):
            cyl_obj(f"LY_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.095), 0.040, 0.11, smat, vertices=12, parent=hg)

    # 2. Upper Floor: Warm Grey-Brick & Cedar Timber Gallery with Lattice Windows
    z_u = H_g + H_u / 2.0
    box_obj("LY_Upper_Core", (0.0, 0.04, z_u), (W, D - 0.08, H_u), M["ly_grey_brick"], bevel=0.020, parent=hg)
    # Cedar timber post-and-beam frame wrapping the upper facade
    for px in (-1.00, -0.34, 0.34, 1.00):
        box_obj(f"LY_UpPost_{px:.2f}", (px, -D / 2.0 + 0.01, z_u), (0.085, 0.085, H_u), M["ly_cedar_wood"], bevel=0.008, parent=hg)
    box_obj("LY_UpBeam_Bot", (0.0, -D / 2.0 + 0.01, H_g + 0.04), (W + 0.06, 0.10, 0.075), M["ly_cedar_dark"], bevel=0.008, parent=hg)
    box_obj("LY_UpBeam_Top", (0.0, -D / 2.0 + 0.01, H_g + H_u - 0.02), (W + 0.08, 0.10, 0.080), M["ly_cedar_dark"], bevel=0.008, parent=hg)

    # 3 Warm Glowing Classical Wood-Lattice Windows + Carved Cedar Balcony Railings
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"LY_UpWinFrame_{bi}", (bx, -D / 2.0 + 0.02, z_u + 0.04), (0.46, 0.040, 0.50), M["ly_cedar_dark"], bevel=0.006, parent=hg)
        box_obj(f"LY_UpWinGlass_{bi}", (bx, -D / 2.0 + 0.006, z_u + 0.04), (0.38, 0.022, 0.42), wmat, bevel=0.003, parent=hg)
        # Traditional wooden lattice crossbars
        box_obj(f"LY_WinLatV_{bi}", (bx, -D / 2.0 - 0.004, z_u + 0.04), (0.020, 0.014, 0.42), M["ly_cedar_dark"], bevel=0.002, parent=hg)
        box_obj(f"LY_WinLatH_{bi}", (bx, -D / 2.0 - 0.004, z_u + 0.06), (0.38, 0.014, 0.020), M["ly_cedar_dark"], bevel=0.002, parent=hg)
        # Low wooden railing rail
        box_obj(f"LY_UpRail_{bi}",  (bx, -D / 2.0 - 0.025, H_g + 0.18), (0.50, 0.028, 0.14), M["ly_cedar_wood"], bevel=0.005, parent=hg)

    # Right Side Elevation (facing Road B): Classical wood-framed window & ground showcase
    box_obj("LY_SideWin_U", (W / 2.0 + 0.008, 0.04, z_u + 0.04), (0.036, 0.44, 0.46), M["ly_cedar_dark"], bevel=0.006, parent=hg)
    box_obj("LY_SideGl_U",  (W / 2.0 + 0.018, 0.04, z_u + 0.04), (0.022, 0.34, 0.36), M["window_lit_warm"], bevel=0.003, parent=hg)
    box_obj("LY_SideWin_G", (W / 2.0 - 0.05, 0.10, 0.40), (0.04, 0.44, 0.46), M["podium_glass"], bevel=0.008, parent=hg)

    # 3. Classical Langya Dark-Grey Pitched Tiled Roof with Upturned Gables!
    z_r = H_g + H_u + 0.02
    # Sloped front & back dark-grey tiled roof planes
    box_obj("LY_Roof_Front", (0.0, -0.26, z_r + 0.16), (W + 0.24, 0.68, 0.065), M["ly_tile_grey"], bevel=0.012, rotation=(math.radians(26), 0, 0), parent=hg)
    box_obj("LY_Roof_Back",  (0.0,  0.34, z_r + 0.16), (W + 0.24, 0.68, 0.065), M["ly_tile_grey"], bevel=0.012, rotation=(math.radians(-26), 0, 0), parent=hg)
    # Main roof ridge beam & upturned end finials
    box_obj("LY_Roof_Ridge", (0.0, 0.04, z_r + 0.33), (W + 0.28, 0.095, 0.085), M["ly_tile_ridge"], bevel=0.012, parent=hg)
    for rx in (-W / 2.0 - 0.12, W / 2.0 + 0.12):
        box_obj(f"LY_RidgeTip_{rx:.2f}", (rx, 0.04, z_r + 0.38), (0.075, 0.11, 0.11), M["ly_tower_gold"], bevel=0.010, parent=hg)
    # Triangular brick gable infills closing left & right roof ends
    for gx in (-W / 2.0 + 0.03, W / 2.0 - 0.03):
        box_obj(f"LY_GableWall_{gx:.2f}", (gx, 0.04, z_r + 0.14), (0.07, 0.66, 0.26), M["ly_grey_brick"], bevel=0.008, parent=hg)

    # 4. Crisp Linyi Chinese Signage & Hanging Calligraphy Scroll Banner (ALL via sign_box!)
    # (a) Main Fascia: 临沂炒鸡
    sign_box("Sign_LY_Main",   (0.0, -D / 2.0 - 0.062, H_g + 0.05), (1.18, 0.072, 0.34), M["ly_main_sign"], M["ly_tower_gold"], face_axis="y", parent=hg)
    # (b) Left Hanging Calligraphy Scroll Banner: 书圣 (rice-paper ivory with crimson border & cedar scroll rollers!)
    sign_box("Sign_LY_Scroll", (-W / 2.0 - 0.21, -D / 2.0 - 0.01, H_g + 0.40), (0.27, 0.062, 0.66), M["ly_scroll_sign"], M["ly_cedar_dark"], face_axis="y", parent=hg)
    for rz in (H_g + 0.75, H_g + 0.05):
        cyl_obj(f"LY_ScrollRoller_{rz:.2f}", (-W / 2.0 - 0.21, -D / 2.0 - 0.01, rz), 0.024, 0.33, M["ly_cedar_dark"], vertices=10, rotation=(0, math.radians(90), 0), parent=hg)
    box_obj("LY_ScrollBar", (-W / 2.0 - 0.04, -D / 2.0 - 0.01, H_g + 0.75), (0.18, 0.028, 0.028), M["ly_cedar_dark"], bevel=0.004, parent=hg)
    # (c) Upper Right Projecting Sign: 琅琊
    sign_box("Sign_LY_Cyan",   (W / 2.0 + 0.30, -0.46, H_g + 0.68), (0.50, 0.070, 0.25), M["ly_cyan_sign"], M["ly_cedar_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.60, H_g + 0.76):
        box_obj(f"Sign_LY_CyanBrk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.024, 0.024), M["ly_cedar_dark"], bevel=0.004, parent=hg)
    # (d) Side Plaque facing Road B: 煎饼
    sign_box("Sign_LY_Side",   (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.56, 0.25), M["ly_side_sign"], M["ly_tower_gold"], face_axis="x", parent=hg)

    # 5. Back Elevation 360° Complete Detail (Lattice Windows, Timber Door, AC Units & 沂河街 Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"LY_BackWin_{bx:.2f}",  (bx, D / 2.0 + 0.012, z_u + 0.02), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=hg)
        box_obj(f"LY_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.16), (0.36, 0.06, 0.036), M["ly_cedar_wood"], bevel=0.006, parent=hg)
    box_obj("LY_Back_Door",     (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["ly_cedar_dark"], bevel=0.008, parent=hg)
    box_obj("LY_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["ly_marble_white"], bevel=0.006, parent=hg)
    sign_box("Sign_LY_Back",    (0.28, D / 2.0 + 0.06, 0.78), (0.64, 0.065, 0.25), M["ly_back_sign"], M["ly_tower_gold"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"LY_Back_AC_{idx}",    (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=hg)
        cyl_obj(f"LY_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Swaying Crimson Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["ly_tower_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["ly_tower_gold"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Linyi Street Features: Right Classical Grey-Tile Shelter, Emerald '琅琊' Totem & Willow/Ginkgo Trees
# ---------------------------------------------------------------------------
def build_linyi_street_features(root, M):
    fg = make_empty("Linyi_Street_Features", parent=root)

    # 1. Classical Grey-Tile & Cedar Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    shg = make_empty("LY_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.16, 0.44), 0.034, 0.86, M["ly_vermilion"], vertices=12, parent=shg)
        box_obj(f"Shelter_PostBase_{px:.2f}", (px, -0.16, 0.06), (0.10, 0.10, 0.08), M["ly_marble_white"], bevel=0.008, parent=shg)
    # Classical pitched grey-tile bus shelter roof with ridge beam!
    box_obj("Shelter_RoofF", (0.0,  0.14, 0.93), (1.46, 0.36, 0.048), M["ly_tile_grey"], bevel=0.010, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.16, 0.93), (1.46, 0.36, 0.048), M["ly_tile_grey"], bevel=0.010, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.01, 1.00), (1.50, 0.075, 0.065), M["ly_tile_ridge"], bevel=0.010, parent=shg)
    # Illuminated Transit Map Box facing Road B
    box_obj("Shelter_BackFrame",   (0.0, -0.18, 0.46), (1.00, 0.064, 0.58), M["ly_cedar_dark"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.142, 0.47), (0.88, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.218, 0.47), (0.88, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    # Cedar bench
    box_obj("Shelter_BenchSeat",   (0.0, 0.06, 0.17), (0.86, 0.18, 0.036), M["ly_cedar_wood"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.06, 0.09), (0.04, 0.14, 0.15), M["ly_cedar_dark"], bevel=0.005, parent=shg)

    # 2. Emerald '琅琊' Metro Totem at (-2.12, -0.94)
    mg = make_empty("LY_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["ly_tower_silver"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["ly_yihe_emerald"], face_axis="y", parent=mg)

    # 3. Beverage Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["ly_van_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["ly_yihe_emerald"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Yihe Weeping Willow & Golden Ginkgo Trees (clear of Ped_0, Ped_1, shelter & streetlamps!)
    willow_mats = [M["ly_willow_bright"], M["ly_willow_deep"]]
    ginkgo_mats = [M["ly_ginkgo_gold"], M["ly_ginkgo_amber"]]
    build_tree_generic("Tree_Willow_Boulevard",  (-2.55, -3.35, 0.0), 0.96, M["tree_bark"], willow_mats, M, fg, seed=5391, style="willow")
    build_tree_generic("Tree_Willow_WestPlaza",  (-3.36, -0.22, 0.0), 0.94, M["tree_bark"], willow_mats, M, fg, seed=5392, style="willow")
    build_tree_generic("Tree_Ginkgo_RightFront", ( 3.44, -3.32, 0.0), 0.82, M["tree_bark"], ginkgo_mats, M, fg, bloom_mat=M["ly_ginkgo_gold"], seed=5393, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_linyi_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_linyi_textures()
    M = create_linyi_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=539, bush_accent_mat=M["ly_lotus_pink"])
    build_yimeng_pearl_tower(root, M)
    build_shusheng_pavilion(root, M)
    build_langya_tavern(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["ly_yihe_emerald"],
        portal_accent_mat=M["ly_yihe_gold"],
        flower_mats=[M["ly_lotus_pink"], M["ly_ginkgo_gold"], M["ly_willow_bright"]],
        seed=540,
    )
    build_linyi_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["ly_yihe_emerald"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Linyi Signature Vehicles:
    #   - Vibrant cyan-and-white Linyi taxi (Anim_Car_Taxi)
    #   - Warm terracotta logistics-hub mini-van (Anim_Car_KeiVan)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["ly_taxi_cyan"],      M["car_white"],    M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["ly_van_terracotta"], M["ly_van_cream"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.18, 1.98, 6.08), loc2=(1.65, 2.52, 4.65))

    setup_studio_and_export(
        root,
        city_slug="linyi",
        opts=opts,
        sky_top="#76b4ea",
        sky_mid="#cce5f8",
        sky_bot="#f2eee4",
        ortho_scale=13.6,
        target_z=1.82,
    )


if __name__ == "__main__":
    build_linyi_diorama()
