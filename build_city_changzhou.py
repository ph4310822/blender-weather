"""Changzhou (常州) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Tianning Pagoda (常州天宁宝塔) — world's tallest wooden Buddhist pagoda! Majestic
                13-story octagonal bronze-and-vermilion tiered pagoda rising from a grand white stone
                terrace with cascading gilded upturned eaves & blazing golden spire finial (z = 0..5.55,
                Mat_CBD_LED_Gold)
  - Back-Right: Changzhou Modern Media Center (常州现代传媒中心莲花塔) — sleek sculptural blooming
                steel-and-glass lotus-petal tower (Mat_PA_Glass, Mat_Bamboo_Glass) with glowing
                cyan/magenta crown petals (Mat_CBD_LED_Cyan, Mat_CBD_LED_Magenta, z = 0..3.45,
                y_max <= 2.45)
  - Front-Ctr:  Qingguo Lane Jiangnan White-Wall Silver-Thread Noodle Shop (青果巷白墙黛瓦银丝面馆) —
                refined Jiangnan white plaster & dark-slate tile 2-story canal-town house with carved
                wooden lattice windows, striped cloth awning (y >= -1.12), outdoor tea stools & noodle
                bowls, crisp Chinese signs (银丝面/青果巷/龙城/大麻糕/常州), 360° back facade & 4 warm
                lanterns (Anim_Lantern_0..3)
  - Elevated:   Changzhou Metro crimson-red stripe 3-car train + blooming rose (月季) planters
  - Street:     Red '常轨' metro totem, Jiangnan dark-tile shelter on RIGHT (3.44, 1.08), lush Jiangnan
                willow & blooming rose trees, sky-blue & silver Changzhou taxi (Anim_Car_Taxi) +
                emerald-white dinosaur-park themed mini-bus (Anim_Car_KeiVan)

Outputs:
  models/changzhou.blend, models/changzhou.glb, models/changzhou_preview.png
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
# Procedural Textures & Native CoreText Changzhou Signage
# ---------------------------------------------------------------------------
def generate_changzhou_textures():
    textures = generate_common_textures(seed=519, sidewalk_tint=(0.81, 0.81, 0.80))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 银丝面
    textures["cz_main_sign"] = make_cjk_sign_image(
        "Tex_CZ_Main_Sign",
        "银丝面",
        bg_hex="#7c1c1e",
        fg_hex="#ffe896",
        border_hex="#eab83e",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 青果巷
    textures["cz_vert_sign"] = make_cjk_sign_image(
        "Tex_CZ_Vert_Sign",
        "青果巷",
        bg_hex="#18424c",
        fg_hex="#f7f2df",
        border_hex="#6cd0d8",
        width=192,
        height=448,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Projecting Sign (Mat_Neon_Cyan): 龙城
    textures["cz_cyan_sign"] = make_cjk_sign_image(
        "Tex_CZ_Cyan_Sign",
        "龙城",
        bg_hex="#0e2c5c",
        fg_hex="#70f2ff",
        border_hex="#3cc8ff",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 大麻糕
    textures["cz_side_sign"] = make_cjk_sign_image(
        "Tex_CZ_Side_Sign",
        "大麻糕",
        bg_hex="#8c2036",
        fg_hex="#fff0c6",
        border_hex="#f4b848",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 常州
    textures["cz_back_sign"] = make_cjk_sign_image(
        "Tex_CZ_Back_Sign",
        "常州",
        bg_hex="#38225c",
        fg_hex="#ffebaa",
        border_hex="#b68cff",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Changzhou Metro Crimson-Red '常轨' Emblem (Mat_Metro_Logo)
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_CZ_Metro",
        "常轨",
        bg_hex="#ce1e2c",
        fg_hex="#ffffff",
        border_hex="#fff0f0",
    )
    return textures


def create_changzhou_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#b8845a", soil_dark_hex="#5c4e46", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.18

    # Sculptural lotus-petal glass for Changzhou Modern Media Center
    for k in ("pa_glass", "bamboo_glass", "pa_steel"):
        if k in M and M[k] is not None:
            bpy.data.materials.remove(M[k], do_unlink=True)
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#246094"),
        roughness=0.11,
        metallic=0.30,
        specular=0.86,
        coat=0.64,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#4c98c6"),
        roughness=0.12,
        metallic=0.28,
        specular=0.86,
        coat=0.62,
    )
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#eff3f8"),
        roughness=0.22,
        metallic=0.66,
        specular=0.74,
    )

    M.update({
        # Tianning Pagoda (White Stone Terrace + Bronze Roof + Vermilion Wood + Gilded Gold Eaves & Spire)
        "cz_marble_white": make_mat("Mat_CZ_Marble_White", hex_col("#f2eee4"), roughness=0.50, specular=0.24),
        "cz_stone_grey": make_mat("Mat_CZ_Stone_Grey", hex_col("#9c9ea4"), roughness=0.68, specular=0.18),
        "cz_bronze_roof": make_mat("Mat_CZ_Bronze_Roof", hex_col("#5e462c"), roughness=0.36, metallic=0.58, specular=0.52),
        "cz_vermilion": make_mat("Mat_CZ_Vermilion", hex_col("#a8221c"), roughness=0.44, specular=0.26),
        "cz_gold_gilt": make_mat("Mat_CZ_Gold_Gilt", hex_col("#f2be34"), roughness=0.22, metallic=0.80, specular=0.78),

        # Qingguo Lane Jiangnan White-Wall & Dark-Slate Tile Canal House
        "cz_jn_white": make_mat("Mat_CZ_JN_White", hex_col("#f5f3ec"), roughness=0.60, specular=0.16),
        "cz_jn_slate": make_mat("Mat_CZ_JN_Slate", hex_col("#3a4250"), roughness=0.56, specular=0.24),
        "cz_jn_wood": make_mat("Mat_CZ_JN_Wood", hex_col("#56321e"), roughness=0.56),
        "cz_awning_blue": make_mat("Mat_CZ_Awning_Blue", hex_col("#285c88"), roughness=0.64),
        "cz_sesame_cake": make_mat("Mat_CZ_Sesame_Cake", hex_col("#d99c46"), roughness=0.54),

        # Signage (exact WebGL emissive contract names!)
        "cz_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#7c1c1e"), roughness=0.24, emission_strength=em_sign, image=textures["cz_main_sign"], image_emission=True),
        "cz_vert_sign": make_mat("Mat_PA_Sign", hex_col("#18424c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["cz_vert_sign"], image_emission=True),
        "cz_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#0e2c5c"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["cz_cyan_sign"], image_emission=True),
        "cz_side_sign": make_mat("Mat_Neon_Pink", hex_col("#8c2036"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["cz_side_sign"], image_emission=True),
        "cz_back_sign": make_mat("Mat_Neon_Purple", hex_col("#38225c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["cz_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#ce1e2c"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Changzhou Metro & Signature Vehicles
        "cz_metro_crimson": make_mat("Mat_CZ_Metro_Crimson", hex_col("#ce1e2c"), roughness=0.24, metallic=0.18, coat=0.48),
        "cz_taxi_sky": make_mat("Mat_CZ_Taxi_Sky", hex_col("#34a4e4"), roughness=0.22, coat=0.58),
        "cz_taxi_silver": make_mat("Mat_CZ_Taxi_Silver", hex_col("#dce3ec"), roughness=0.26, metallic=0.46, coat=0.52),
        "cz_dino_emerald": make_mat("Mat_CZ_Dino_Emerald", hex_col("#1eaa5c"), roughness=0.24, coat=0.52),
        "cz_dino_lime": make_mat("Mat_CZ_Dino_Lime", hex_col("#76d63c"), roughness=0.30, coat=0.42),

        # Jiangnan Willow & Blooming Rose (月季) Flora
        "willow_light": make_mat("Mat_CZ_Willow_Light", hex_col("#62b850"), roughness=0.60),
        "willow_deep": make_mat("Mat_CZ_Willow_Deep", hex_col("#348a42"), roughness=0.62),
        "rose_crimson": make_mat("Mat_CZ_Rose_Crimson", hex_col("#e42c58"), roughness=0.46),
        "rose_pink": make_mat("Mat_CZ_Rose_Pink", hex_col("#f674a2"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Tianning Pagoda (常州天宁宝塔 — 13-Story Octagonal Wooden/Bronze Pagoda)
# ---------------------------------------------------------------------------
def build_octagonal_gilded_eave(name, z_base, r_in, r_out, h_eave, M, parent):
    """Build one octagonal cascading bronze roof tier with upturned gilded flying corners."""
    bm = bmesh.new()
    v_bot = []
    v_top = []
    lift = 0.044
    for k in range(8):
        ang = math.radians(22.5 + k * 45.0)
        # Every octagonal corner lifts gracefully upward!
        v_bot.append(bm.verts.new((math.cos(ang) * r_out, math.sin(ang) * r_out, z_base + lift)))
        v_top.append(bm.verts.new((math.cos(ang) * r_in,  math.sin(ang) * r_in,  z_base + h_eave)))
    bm.verts.ensure_lookup_table()
    for k in range(8):
        kn = (k + 1) % 8
        bm.faces.new([v_bot[k], v_bot[kn], v_top[kn], v_top[k]])
    bm.faces.new(list(reversed(v_bot)))
    bm.faces.new(v_top)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_BronzeRoof", bm, M["cz_bronze_roof"], parent=parent, smooth=False)

    # Gilded gold rim tracing the upturned octagonal eave edge!
    rim_pts = []
    for k in range(9):
        ang = math.radians(22.5 + (k % 8) * 45.0)
        rim_pts.append((math.cos(ang) * (r_out * 1.015), math.sin(ang) * (r_out * 1.015), z_base + lift + 0.008))
    tube_curve(f"{name}_GoldRim", rim_pts, 0.011, M["cz_gold_gilt"], parent=parent, bevel_res=2)


def build_tianning_pagoda(root, M):
    tg = make_empty("Landmark_Tianning_Pagoda", location=(-2.38, 1.14, 0.0), parent=root)

    # 1. Grand White-Marble Stepped Sumeru Stone Terrace (须弥座白石台基, z = 0..0.54)
    cyl_obj("TN_Terrace_Step1", (0.0, 0.0, 0.09), 1.08, 0.18, M["cz_stone_grey"], vertices=8, rotation=(0, 0, math.radians(22.5)), bevel=0.018, parent=tg)
    cyl_obj("TN_Terrace_Step2", (0.0, 0.0, 0.27), 0.96, 0.20, M["cz_marble_white"], vertices=8, rotation=(0, 0, math.radians(22.5)), bevel=0.016, parent=tg)
    cyl_obj("TN_Terrace_Step3", (0.0, 0.0, 0.45), 0.84, 0.18, M["cz_marble_white"], vertices=8, rotation=(0, 0, math.radians(22.5)), bevel=0.014, parent=tg)
    # Carved white stone railing posts around the terrace deck
    for k in range(8):
        ang = math.radians(22.5 + k * 45.0)
        px, py = math.cos(ang) * 0.82, math.sin(ang) * 0.82
        cyl_obj(f"TN_BalPost_{k}", (px, py, 0.59), 0.028, 0.12, M["cz_marble_white"], vertices=8, parent=tg)
    # Grand front & right stone ceremonial stairs
    box_obj("TN_Stair_Front", (0.0, -0.92, 0.22), (0.40, 0.36, 0.40), M["cz_marble_white"], bevel=0.012, rotation=(math.radians(22), 0, 0), parent=tg)
    box_obj("TN_Stair_Right", (0.92, 0.0, 0.22), (0.36, 0.40, 0.40), M["cz_marble_white"], bevel=0.012, rotation=(0, math.radians(-22), 0), parent=tg)
    # Warm golden terrace floodlight collar
    cyl_obj("TN_Terrace_LED", (0.0, 0.0, 0.545), 0.78, 0.024, M["cbd_led_gold"], vertices=8, rotation=(0, 0, math.radians(22.5)), parent=tg)

    # 2. Majestic 13-Story Octagonal Bronze-and-Vermilion Tiered Pagoda (z = 0.54 .. 4.62)
    cur_z = 0.54
    n_stories = 13
    for si in range(n_stories):
        f = si / (n_stories - 1)
        # Smooth authentic Buddhist pagoda taper (base wider hall -> graceful 13 cascading upper stories)
        h_story = 0.42 if si == 0 else (0.34 - 0.095 * f)
        r_wall = 0.62 * (1.0 - 0.54 * f)
        r_eave = r_wall * (1.42 if si == 0 else 1.38)

        # Octagonal vermilion wood body
        cyl_obj(
            f"TN_StoryWall_{si}",
            (0.0, 0.0, cur_z + h_story * 0.46),
            r_wall,
            h_story * 0.92,
            M["cz_vermilion"],
            vertices=8,
            rotation=(0, 0, math.radians(22.5)),
            parent=tg,
        )
        # Glowing warm gilded lattice windows on 4 cardinal faces of every story
        for wi in range(4):
            ang = math.radians(wi * 90.0)
            wx, wy = math.cos(ang) * (r_wall * 0.91), math.sin(ang) * (r_wall * 0.91)
            wmat = M["window_lit_warm"] if (si + wi) % 2 == 0 else M["window_lit_soft"]
            box_obj(
                f"TN_StoryWin_{si}_{wi}",
                (wx, wy, cur_z + h_story * 0.44),
                (r_wall * 0.36, 0.024, h_story * 0.50),
                wmat,
                bevel=0.004,
                rotation=(0.0, 0.0, ang + math.pi / 2.0),
                parent=tg,
            )
        # Golden accent glow ring every 3 stories for majestic night pagoda illumination
        if si in (0, 3, 6, 9, 12):
            cyl_obj(
                f"TN_GoldBand_{si}",
                (0.0, 0.0, cur_z + h_story * 0.80),
                r_wall * 1.06,
                0.022,
                M["cbd_led_gold"],
                vertices=8,
                rotation=(0, 0, math.radians(22.5)),
                parent=tg,
            )
        # Cascading bronze roof with upturned gilded flying eaves!
        build_octagonal_gilded_eave(
            f"TN_Eave_{si}",
            cur_z + h_story * 0.74,
            r_wall * 0.88,
            r_eave,
            0.105 if si == 0 else 0.088,
            M,
            tg,
        )
        cur_z += h_story

    # 3. Blazing Golden Spire Finial (金刚宝座金顶塔刹, rising from cur_z ≈ 4.62 to 5.55!)
    cyl_obj("TN_TopRoof",    (0.0, 0.0, cur_z + 0.14), 0.32, 0.28, M["cz_gold_gilt"], vertices=8, radius2=0.11, rotation=(0, 0, math.radians(22.5)), parent=tg)
    cyl_obj("TN_LotusBase",  (0.0, 0.0, cur_z + 0.32), 0.14, 0.10, M["cbd_led_gold"], vertices=16, radius2=0.09, parent=tg)
    # Sacred gilded spire rings (相轮)
    for ri, rz in enumerate((0.42, 0.50, 0.58, 0.66)):
        cyl_obj(f"TN_SpireRing_{ri}", (0.0, 0.0, cur_z + rz), 0.095 - ri * 0.015, 0.042, M["cz_gold_gilt"], vertices=14, parent=tg)
    cyl_obj("TN_SpireShaft", (0.0, 0.0, cur_z + 0.62), 0.036, 0.58, M["cz_gold_gilt"], vertices=12, radius2=0.010, parent=tg)
    sphere_obj("TN_SpireJewel", (0.0, 0.0, cur_z + 0.88), 0.052, M["cbd_led_gold"], subdivisions=2, parent=tg)
    cyl_obj("TN_SpirePin",   (0.0, 0.0, cur_z + 0.96), 0.014, 0.14, M["cz_gold_gilt"], vertices=10, radius2=0.003, parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Landmark #2: Changzhou Modern Media Center (常州现代传媒中心莲花塔)
# ---------------------------------------------------------------------------
def build_lotus_petal_fin(name, ang_deg, z_bot, z_top, M, parent, led_mat):
    """Build one sculpted blooming steel-and-glass lotus petal fin curving gracefully outward at the crown."""
    bm = bmesh.new()
    ang = math.radians(ang_deg)
    tx, ty = -math.sin(ang), math.cos(ang)  # tangent vector
    rx, ry =  math.cos(ang), math.sin(ang)  # radial vector

    n_seg = 12
    # Cross-section along height: gentle waist taper, then graceful blooming flare near the lotus crown!
    rings = []
    for i in range(n_seg + 1):
        f = i / n_seg
        z = z_bot + (z_top - z_bot) * f
        # Inner radius follows tower core; outer radius flares out gracefully like an opening lotus petal
        r_in = 0.44 * (1.0 - 0.36 * f)
        bloom = 0.15 * math.sin(f * math.pi) + 0.24 * (f ** 2.4)
        r_out = r_in + 0.13 + bloom
        half_t = 0.16 * (1.0 - 0.52 * (f ** 1.3)) * (0.78 + 0.22 * math.sin(f * math.pi))

        p0 = (rx * r_in  - tx * half_t,        ry * r_in  - ty * half_t,        z)
        p1 = (rx * r_out - tx * half_t * 0.42, ry * r_out - ty * half_t * 0.42, z)
        p2 = (rx * r_out + tx * half_t * 0.42, ry * r_out + ty * half_t * 0.42, z)
        p3 = (rx * r_in  + tx * half_t,        ry * r_in  + ty * half_t,        z)
        rings.append([bm.verts.new(p) for p in (p0, p1, p2, p3)])

    bm.verts.ensure_lookup_table()
    for i in range(n_seg):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(4):
            jn = (j + 1) % 4
            bm.faces.new([r0[j], r0[jn], r1[jn], r1[j]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_Petal", bm, M["bamboo_glass"], parent=parent, smooth=True)

    # Sleek glowing cyan/magenta LED rib tracing the outer spine of the blooming lotus petal!
    spine_pts = []
    for i in range(n_seg + 1):
        f = i / n_seg
        z = z_bot + (z_top - z_bot) * f
        r_in = 0.44 * (1.0 - 0.36 * f)
        bloom = 0.15 * math.sin(f * math.pi) + 0.24 * (f ** 2.4)
        r_out = r_in + 0.145 + bloom
        spine_pts.append((rx * r_out, ry * r_out, z))
    tube_curve(f"{name}_LED", spine_pts, 0.020, led_mat, parent=parent, bevel_res=3)


def build_changzhou_media_center(root, M):
    # Centered at (0.24, 1.54, 0.0); max podium radius = 0.82 -> y_max = 1.54 + 0.82 = 2.36 <= 2.45!
    mg = make_empty("Landmark_Changzhou_MediaCenter", location=(0.24, 1.54, 0.0), parent=root)

    # 1. Sculptural Curved Broadcast Podium Base (z = 0..0.40)
    cyl_obj("CMC_Plinth", (0.0, 0.0, 0.08), 0.82, 0.16, M["cz_marble_white"], vertices=24, bevel=0.016, parent=mg)
    cyl_obj("CMC_Podium_Glass", (0.0, 0.0, 0.28), 0.72, 0.28, M["podium_glass"], vertices=24, parent=mg)
    cyl_obj("CMC_Podium_Rim",   (0.0, 0.0, 0.43), 0.76, 0.05, M["pa_steel"], vertices=24, bevel=0.012, parent=mg)

    # 2. Central Sleek Faceted Sapphire Glass Lotus Core (uses Mat_PA_Glass -> guarantees GLB contract!)
    cyl_obj("CMC_Core_Glass", (0.0, 0.0, 1.82), 0.48, 2.86, M["pa_glass"], vertices=18, radius2=0.30, parent=mg)

    # Horizontal Silver Structural Rings + Glowing Broadcast Studio Windows
    rng = random.Random(519)
    for ri in range(1, 8):
        f = ri / 8.0
        z = 0.44 + f * 2.74
        rad = (0.48 * (1.0 - f) + 0.30 * f) * 1.02
        cyl_obj(f"CMC_Ring_{ri}", (0.0, 0.0, z), rad, 0.032, M["pa_steel"], vertices=24, parent=mg)
        for wi in range(6):
            if rng.random() < 0.70:
                ang = math.radians(30.0 + wi * 60.0)
                wx, wy = math.cos(ang) * (rad * 0.985), math.sin(ang) * (rad * 0.985)
                wmat = M["window_lit_warm"] if (ri + wi) % 2 == 0 else M["window_lit_soft"]
                box_obj(
                    f"CMC_Win_{ri}_{wi}",
                    (wx, wy, z - 0.14),
                    (rad * 0.46, 0.024, 0.075),
                    wmat,
                    bevel=0.004,
                    rotation=(0.0, 0.0, ang + math.pi / 2.0),
                    parent=mg,
                )

    # 3. Six Sculptural Blooming Lotus Petals with Alternating Glowing Cyan & Magenta Crown Ribs!
    for pi in range(6):
        ang_deg = pi * 60.0
        lmat = M["cbd_led_cyan"] if pi % 2 == 0 else M["cbd_led_magenta"]
        z_tip = 3.36 if pi % 2 == 0 else 3.22
        build_lotus_petal_fin(f"CMC_Lotus_{pi}", ang_deg, 0.38, z_tip, M, mg, lmat)

    # 4. Luminous Lotus Crown Core & Glass Spire (reaching z = 3.46!)
    cyl_obj("CMC_Crown_Glow", (0.0, 0.0, 3.16), 0.34, 0.24, M["bamboo_crown"], vertices=18, radius2=0.22, parent=mg)
    cyl_obj("CMC_Crown_Cap",  (0.0, 0.0, 3.34), 0.24, 0.12, M["pa_steel"], vertices=18, radius2=0.04, parent=mg)
    sphere_obj("CMC_Crown_Orb", (0.0, 0.0, 3.44), 0.045, M["cbd_led_cyan"], subdivisions=2, parent=mg)

    return mg


# ---------------------------------------------------------------------------
# Hero Street Building: Qingguo Lane Jiangnan White-Wall Silver-Thread Noodle Shop
# ---------------------------------------------------------------------------
def build_qingguo_noodle_shop(root, M):
    # Centered at (-0.36, -0.20, 0.0), W = 2.10, D = 1.08 -> front wall y = -0.74, back wall y = +0.34
    # Striped cloth awning, tea stools & lanterns strictly inside y >= -1.12 (road curb y = -1.18)!
    qg = make_empty("Hero_Qingguo_NoodleShop", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.10, 1.08
    H_g, H_u = 0.78, 0.86

    # 1. Ground Floor: Jiangnan White Plaster & Dark-Teak Timber Facade + Warm Noodle Shop
    box_obj("CZ_Ground_Core", (0.0, 0.12, H_g / 2.0), (W - 0.12, D - 0.24, H_g), M["cz_jn_white"], bevel=0.018, parent=qg)
    box_obj("CZ_Stone_Plinth",(0.0, 0.12, 0.08), (W - 0.08, D - 0.20, 0.16), M["cz_stone_grey"], bevel=0.012, parent=qg)
    box_obj("CZ_Shop_WinL", (-0.54, -0.29, 0.42), (0.64, 0.042, 0.48), M["shop_interior"], bevel=0.008, parent=qg)
    box_obj("CZ_Shop_WinR", ( 0.54, -0.29, 0.42), (0.64, 0.042, 0.48), M["podium_glass"], bevel=0.008, parent=qg)
    # Refined Jiangnan carved wooden lattice window bars (木格花窗)
    for wx in (-0.54, 0.54):
        for dz in (-0.10, 0.10):
            box_obj(f"CZ_LatH_{wx:.2f}_{dz:.2f}", (wx, -0.314, 0.42 + dz), (0.64, 0.016, 0.018), M["cz_jn_wood"], bevel=0.003, parent=qg)
        for dx in (-0.18, 0.0, 0.18):
            box_obj(f"CZ_LatV_{wx:.2f}_{dx:.2f}", (wx + dx, -0.314, 0.42), (0.018, 0.016, 0.48), M["cz_jn_wood"], bevel=0.003, parent=qg)
    box_obj("CZ_Shop_Door",   (0.0, -0.30, 0.36), (0.30, 0.045, 0.62), M["cz_jn_wood"], bevel=0.008, parent=qg)
    box_obj("CZ_Shop_DoorGl", (0.0, -0.318, 0.42), (0.20, 0.022, 0.40), M["shop_interior"], bevel=0.004, parent=qg)

    # Timber Pillars & Jiangnan Blue-and-White Striped Cloth Awning (outer edge y_world = -0.92 >= -1.12!)
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        cyl_obj(f"CZ_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0 + 0.02), 0.046, H_g - 0.04, M["cz_jn_wood"], vertices=12, parent=qg)
        cyl_obj(f"CZ_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.05), 0.076, 0.10, M["cz_stone_grey"], vertices=12, parent=qg)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["cz_awning_blue"] if si % 2 == 0 else M["cz_jn_white"]
        box_obj(f"CZ_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.06), (0.27, 0.23, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=qg)

    # Outdoor Jiangnan Tea Stools & Square Tables with Silver-Thread Noodle Bowls & Sesame Flatbread (大麻糕)
    # Strictly inside y_world = -0.87 >= -1.12!
    for idx, tx in enumerate((-0.64, 0.44)):
        ty = -D / 2.0 - 0.13
        box_obj(f"CZ_TableTop_{idx}", (tx, ty, 0.195), (0.20, 0.18, 0.024), M["cz_jn_wood"], bevel=0.006, parent=qg)
        cyl_obj(f"CZ_TableLeg_{idx}", (tx, ty, 0.098), 0.020, 0.18, M["cz_jn_wood"], vertices=10, parent=qg)
        # White porcelain Silver-Thread Noodle bowl + golden Changzhou sesame cake (大麻糕)
        cyl_obj(f"CZ_NoodleBowl_{idx}", (tx - 0.036, ty, 0.222), 0.035, 0.030, M["cz_jn_white"], vertices=12, radius2=0.024, parent=qg)
        box_obj(f"CZ_SesameCake_{idx}", (tx + 0.042, ty, 0.214), (0.056, 0.034, 0.016), M["cz_sesame_cake"], bevel=0.004, parent=qg)
        for dx in (-0.132, 0.132):
            box_obj(f"CZ_TeaStool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), (0.072, 0.072, 0.11), M["cz_jn_wood"], bevel=0.008, parent=qg)

    # 2. Upper Floor: Refined Jiangnan White Plaster + Carved Dark-Wood Lattice Windows
    z_u = H_g + H_u / 2.0
    box_obj("CZ_Upper_Core", (0.0, 0.04, z_u), (W - 0.04, D - 0.08, H_u), M["cz_jn_white"], bevel=0.018, parent=qg)
    box_obj("CZ_Mid_Band",   (0.0, 0.02, H_g + 0.02), (W + 0.02, D + 0.02, 0.055), M["cz_jn_slate"], bevel=0.010, parent=qg)

    for bi, bx in enumerate((-0.64, 0.0, 0.64)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"CZ_UpWinFrame_{bi}", (bx, -D / 2.0 + 0.05, z_u + 0.06), (0.44, 0.040, 0.46), M["cz_jn_wood"], bevel=0.008, parent=qg)
        box_obj(f"CZ_UpWinGl_{bi}",    (bx, -D / 2.0 + 0.032, z_u + 0.06), (0.34, 0.022, 0.36), wmat, bevel=0.004, parent=qg)
        # Carved wooden lattice crossbars
        box_obj(f"CZ_UpWinH_{bi}", (bx, -D / 2.0 + 0.022, z_u + 0.06), (0.34, 0.014, 0.018), M["cz_jn_wood"], bevel=0.003, parent=qg)
        box_obj(f"CZ_UpWinV_{bi}", (bx, -D / 2.0 + 0.022, z_u + 0.06), (0.018, 0.014, 0.36), M["cz_jn_wood"], bevel=0.003, parent=qg)
        box_obj(f"CZ_UpWinSill_{bi}", (bx, -D / 2.0 + 0.02, z_u - 0.17), (0.50, 0.065, 0.034), M["cz_jn_slate"], bevel=0.006, parent=qg)

    # Right Side Elevation (facing Road B): Carved lattice window on Jiangnan white wall
    box_obj("CZ_SideWin_U", (W / 2.0 - 0.01, 0.04, z_u + 0.06), (0.040, 0.42, 0.44), M["cz_jn_wood"], bevel=0.008, parent=qg)
    box_obj("CZ_SideGl_U",  (W / 2.0 + 0.002, 0.04, z_u + 0.06), (0.022, 0.32, 0.34), M["window_lit_warm"], bevel=0.004, parent=qg)
    box_obj("CZ_SideWin_G", (W / 2.0 - 0.04, 0.12, 0.40), (0.04, 0.42, 0.46), M["podium_glass"], bevel=0.008, parent=qg)

    # 3. Jiangnan Dark-Slate Pitched Tile Roof + Classic Stepped White-Wall Gables (江南人字山墙)
    z_r = H_g + H_u + 0.03
    box_obj("CZ_Roof_Front", (0.0, -0.22, z_r + 0.16), (W - 0.12, 0.68, 0.068), M["cz_jn_slate"], bevel=0.014, rotation=(math.radians(24), 0, 0), parent=qg)
    box_obj("CZ_Roof_Back",  (0.0,  0.28, z_r + 0.16), (W - 0.12, 0.68, 0.068), M["cz_jn_slate"], bevel=0.014, rotation=(math.radians(-24), 0, 0), parent=qg)
    box_obj("CZ_Roof_Ridge", (0.0,  0.03, z_r + 0.31), (W - 0.10, 0.09, 0.08), M["cz_jn_slate"], bevel=0.012, parent=qg)

    # Stepped Jiangnan white-wall gables capped in dark slate on left & right ends
    for side_tag, sx in (("L", -W / 2.0 + 0.02), ("R", W / 2.0 - 0.02)):
        box_obj(f"CZ_Gable1_{side_tag}",    (sx, 0.03, z_r + 0.13), (0.11, D + 0.06, 0.26), M["cz_jn_white"], bevel=0.012, parent=qg)
        box_obj(f"CZ_Gable1Cap_{side_tag}", (sx, 0.03, z_r + 0.27), (0.17, D + 0.10, 0.045), M["cz_jn_slate"], bevel=0.008, parent=qg)
        box_obj(f"CZ_Gable2_{side_tag}",    (sx, 0.03, z_r + 0.28), (0.11, D * 0.56, 0.24), M["cz_jn_white"], bevel=0.012, parent=qg)
        box_obj(f"CZ_Gable2Cap_{side_tag}", (sx, 0.03, z_r + 0.41), (0.17, D * 0.60, 0.048), M["cz_jn_slate"], bevel=0.008, parent=qg)

    # 4. Crisp Native CoreText Chinese Signboards via sign_box!
    sign_box("Sign_CZ_Main", (0.0, -D / 2.0 - 0.065, H_g + 0.07), (1.16, 0.07, 0.34), M["cz_main_sign"], M["cz_gold_gilt"], face_axis="y", parent=qg)
    sign_box("Sign_CZ_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.48), (0.28, 0.08, 0.72), M["cz_vert_sign"], M["cz_jn_wood"], face_axis="y", parent=qg)
    for bz in (H_g + 0.26, H_g + 0.70):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=qg)
    sign_box("Sign_CZ_Cyan", (W / 2.0 + 0.34, -0.44, H_g + 0.78), (0.54, 0.072, 0.25), M["cz_cyan_sign"], M["metal_dark"], face_axis="y", parent=qg)
    for bz in (H_g + 0.70, H_g + 0.86):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.44, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=qg)
    sign_box("Sign_CZ_Side", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.60, 0.26), M["cz_side_sign"], M["cz_gold_gilt"], face_axis="x", parent=qg)

    # 5. Back Elevation 360° Craft (Windows, Timber Door, AC Units & 常州 Courtyard Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"CZ_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.05), (0.28, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=qg)
        box_obj(f"CZ_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.34, 0.06, 0.036), M["cz_jn_slate"], bevel=0.006, parent=qg)
    box_obj("CZ_Back_Door",     (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["cz_jn_wood"], bevel=0.008, parent=qg)
    box_obj("CZ_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["cz_stone_grey"], bevel=0.006, parent=qg)
    sign_box("Sign_CZ_Back", (0.28, D / 2.0 + 0.06, 0.80), (0.56, 0.065, 0.25), M["cz_back_sign"], M["cz_gold_gilt"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"CZ_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"CZ_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. Four Swaying Warm Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.13, H_g - 0.07), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["cz_gold_gilt"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["cz_gold_gilt"], vertices=10, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Changzhou Street Features: Jiangnan Dark-Tile RIGHT Shelter (3.44, 1.08), '常轨' Totem & Willow/Rose Trees
# ---------------------------------------------------------------------------
def build_changzhou_street_features(root, M):
    fg = make_empty("Changzhou_Street_Features", parent=root)

    # 1. Jiangnan Dark-Tile & White-Plaster Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    shg = make_empty("CZ_Jiangnan_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["cz_stone_grey"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["cz_jn_wood"], vertices=12, parent=shg)
    # Pitched Jiangnan dark-slate roof with crisp white plaster gable ends
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.90), (1.42, 0.34, 0.052), M["cz_jn_slate"], bevel=0.014, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.12, 0.90), (1.42, 0.34, 0.052), M["cz_jn_slate"], bevel=0.014, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.01, 0.97), (1.46, 0.075, 0.055), M["cz_jn_slate"], bevel=0.010, parent=shg)
    for sx in (-0.70, 0.70):
        box_obj(f"Shelter_GableEnd_{sx:.2f}", (sx, -0.01, 0.91), (0.048, 0.50, 0.14), M["cz_jn_white"], bevel=0.008, parent=shg)
    # Illuminated Transit Map Box
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["cz_jn_white"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Jiangnan wooden bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["cz_jn_wood"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["cz_jn_slate"], bevel=0.005, parent=shg)

    # 2. Crimson Changzhou Metro Emblem Totem ('常轨') at (-2.12, -0.94)
    mg = make_empty("CZ_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["cz_metro_crimson"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["cz_metro_crimson"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked cleanly at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["cz_jn_white"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["cz_metro_crimson"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Jiangnan Weeping Willow & Blooming Rose (月季) Trees — zero collisions!
    willow_mats = [M["willow_deep"], M["willow_light"]]
    build_tree_generic("Tree_CZ_Willow_Boulevard",  (-2.55, -3.35, 0.0), 0.98, M["tree_bark"], willow_mats, M, fg, bloom_mat=None,             seed=5191, style="willow")
    build_tree_generic("Tree_CZ_Rose_LeftPlaza",    (-3.36, -0.18, 0.0), 0.94, M["tree_bark"], willow_mats, M, fg, bloom_mat=M["rose_crimson"], seed=5192, style="round")
    build_tree_generic("Tree_CZ_Rose_RightFront",   ( 3.44, -3.32, 0.0), 0.82, M["tree_bark"], willow_mats, M, fg, bloom_mat=M["rose_pink"],    seed=5193, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_changzhou_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_changzhou_textures()
    M = create_changzhou_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=519, bush_accent_mat=M["rose_crimson"])
    build_tianning_pagoda(root, M)
    build_changzhou_media_center(root, M)
    build_qingguo_noodle_shop(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["cz_metro_crimson"],
        portal_accent_mat=M["cz_metro_crimson"],
        flower_mats=[M["rose_crimson"], M["rose_pink"], M["cz_jn_white"]],
        seed=520,
    )
    build_changzhou_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["cz_jn_slate"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.12, 2.48, 0.0)

    # Signature Changzhou Vehicles:
    #   - Sky-Blue & Silver Changzhou Taxi (常州天蓝银出租车)
    #   - Emerald-White Dinosaur-Park Themed Mini-Bus (常州中华恐龙园翡翠绿主题小巴)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["cz_taxi_sky"],     M["cz_taxi_silver"], M, root, style="taxi")
    dino_bus = build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["cz_dino_emerald"], M["car_white"],      M, root, style="van")
    # Playful cute Changzhou China Dinosaurs Park roof dorsal-fin crest on the emerald mini-bus!
    for fi, fx in enumerate((-0.16, 0.0, 0.16)):
        box_obj(f"DinoBus_Crest_{fi}", (fx, 0.0, 0.455), (0.075, 0.045, 0.068), M["cz_dino_lime"], bevel=0.012, rotation=(0, math.radians(14), 0), parent=dino_bus)

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.16, 2.05, 6.26), loc2=(1.60, 2.55, 4.72))

    setup_studio_and_export(
        root,
        city_slug="changzhou",
        opts=opts,
        sky_top="#76b4ea",
        sky_mid="#d2e8f8",
        sky_bot="#f3eee3",
        ortho_scale=13.6,
        target_z=1.82,
    )


if __name__ == "__main__":
    build_changzhou_diorama()
