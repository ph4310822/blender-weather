"""Foshan (佛山) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Qiandeng Lake Kuixing Pavilion & Lakeside Terrace (千灯湖魁星阁) — grand 7-story octagonal
                gilded-eave Lingnan pagoda pavilion (z = 0..5.18) rising on a carved white-stone lakeside
                terrace with upturned emerald-and-gold roofs, vermilion pillars, glowing cornice lights & spire
  - Back-Right: Foshan Ancestral Temple / Zumiao Gate & Shiwan Ceramic Roof Ridge (佛山祖庙岭南陶塑屋脊) —
                ornate traditional Cantonese grey-brick & crimson hall (z = 0..3.25, y_max <= 2.45) with Lingnan
                wok-ear gables (镬耳山墙), upturned green-glazed eaves, gilded '祖庙' plaque & colorful Shiwan
                ceramic dragon-ridge sculptures (鳌鱼瓦脊)
  - Front-Ctr:  Shunde Double-Skin Milk & Kung-Fu Street Arcade (顺德双皮奶早茶骑楼) — warm ochre & grey-brick
                Lingnan qilou with 4-color Manchu stained-glass windows (Mat_Manchu_Blue/Gold/Ruby/Jade),
                Tanglong sliding bars, tea & double-skin milk tables (y >= -1.12), crisp CoreText signs
                (佛山早茶/双皮奶/岭南天地/咏春), 360° back facade & 4 swaying red silk lanterns
  - Elevated:   Guangfo / Foshan Metro emerald-and-red stripe elevated train + crimson kapok viaduct planters
  - Street:     Foshan Metro '佛山' emblem totem, Lingnan grey-tile shelter on LEFT sidewalk (-2.25, -3.25),
                blooming crimson kapok (木棉) & banyan trees, vibrant green-gold Foshan taxi,
                and orange-white Foshan minibus

Outputs:
  models/foshan.blend, models/foshan.glb, models/foshan_preview.png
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
# Procedural Textures & Native CoreText Foshan Signage
# ---------------------------------------------------------------------------
def generate_foshan_textures():
    textures = generate_common_textures(seed=757, sidewalk_tint=(0.82, 0.80, 0.76))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 佛山早茶
    textures["fs_main_sign"] = make_cjk_sign_image(
        "Tex_FS_Main_Sign",
        "佛山早茶",
        bg_hex="#0d4f3c",
        fg_hex="#ffe484",
        border_hex="#eba934",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 双皮奶
    textures["fs_vert_sign"] = make_cjk_sign_image(
        "Tex_FS_Vert_Sign",
        "双皮奶",
        bg_hex="#a61922",
        fg_hex="#fff0ba",
        border_hex="#f0b63a",
        width=192,
        height=448,
        vertical=True,
        font_style="serif",
    )
    # 3. Side Street Plaque facing Road B (Mat_Neon_Pink): 岭南天地
    textures["fs_side_sign"] = make_cjk_sign_image(
        "Tex_FS_Side_Sign",
        "岭南天地",
        bg_hex="#8f1e2e",
        fg_hex="#fff2d0",
        border_hex="#f2a249",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Cyan): 咏春
    textures["fs_back_sign"] = make_cjk_sign_image(
        "Tex_FS_Back_Sign",
        "咏春",
        bg_hex="#142d59",
        fg_hex="#ffe68a",
        border_hex="#42d4e6",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Zumiao Temple Plaque (Mat_Neon_Yellow): 祖庙
    textures["fs_zumiao_sign"] = make_cjk_sign_image(
        "Tex_FS_Zumiao_Sign",
        "祖庙",
        bg_hex="#7d1216",
        fg_hex="#ffe066",
        border_hex="#f0b429",
        width=320,
        height=144,
        vertical=False,
        font_style="serif",
    )
    # 6. Foshan Metro Emblem Totem (Mat_Metro_Logo): 佛山
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_FS_Metro",
        "佛山",
        bg_hex="#0e7d58",
        fg_hex="#ffffff",
        border_hex="#e63038",
    )
    return textures


def create_foshan_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c67c46", soil_dark_hex="#664c40", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18
    em_manchu = 2.1 if night_mode else 0.12

    M.update({
        # Qiandeng Lake Kuixing Pavilion & Zumiao Heritage Materials
        "fs_stone_white": make_mat("Mat_FS_Stone_White", hex_col("#ebe6dc"), roughness=0.58, specular=0.24),
        "fs_lake_water": make_mat("Mat_FS_Lake_Water", hex_col("#2294a0"), roughness=0.11, metallic=0.10, specular=0.84, coat=0.68),
        "fs_vermilion": make_mat("Mat_FS_Vermilion", hex_col("#ba2420"), roughness=0.44, coat=0.22),
        "fs_emerald_tile": make_mat("Mat_FS_Emerald_Tile", hex_col("#0f6b4a"), roughness=0.26, coat=0.52),
        "fs_emerald_rib": make_mat("Mat_FS_Emerald_Rib", hex_col("#19855e"), roughness=0.26, coat=0.48),
        "fs_gold": make_mat("Mat_FS_Gold", hex_col("#f2bc38"), roughness=0.24, metallic=0.72, specular=0.72),
        "fs_grey_brick": make_mat("Mat_FS_Grey_Brick", hex_col("#6c727a"), roughness=0.76, specular=0.16),
        "fs_lingnan_tile": make_mat("Mat_FS_Lingnan_Tile", hex_col("#434b56"), roughness=0.58),

        # Shiwan Ceramic Polychrome Roof-Ridge Sculptures (石湾陶塑!)
        "fs_shiwan_teal": make_mat("Mat_FS_Shiwan_Teal", hex_col("#1ba39c"), roughness=0.22, coat=0.58),
        "fs_shiwan_cobalt": make_mat("Mat_FS_Shiwan_Cobalt", hex_col("#2255b8"), roughness=0.22, coat=0.58),
        "fs_shiwan_crimson": make_mat("Mat_FS_Shiwan_Crimson", hex_col("#d9322c"), roughness=0.24, coat=0.55),

        # Shunde Double-Skin Milk Qilou Palette
        "fs_ochre": make_mat("Mat_FS_Ochre", hex_col("#e3b972"), roughness=0.60, specular=0.20),
        "fs_cream": make_mat("Mat_FS_Cream", hex_col("#f5ecd8"), roughness=0.58),
        "fs_wood": make_mat("Mat_FS_Wood", hex_col("#68321c"), roughness=0.52),
        "fs_milk_bowl": make_mat("Mat_FS_Milk_Bowl", hex_col("#faf6ec"), roughness=0.24, coat=0.40),
        "fs_bamboo_steamer": make_mat("Mat_FS_Bamboo_Steamer", hex_col("#d8b26e"), roughness=0.66),

        # 4-Color Manchu Stained Glass Windows (exact WebGL contract names!)
        "manchu_blue": make_mat("Mat_Manchu_Blue", hex_col("#2474db"), roughness=0.18, emission_color=hex_col("#3399ff"), emission_strength=em_manchu),
        "manchu_gold": make_mat("Mat_Manchu_Gold", hex_col("#f5b82e"), roughness=0.18, emission_color=hex_col("#ffd24d"), emission_strength=em_manchu),
        "manchu_ruby": make_mat("Mat_Manchu_Ruby", hex_col("#e63547"), roughness=0.18, emission_color=hex_col("#ff475a"), emission_strength=em_manchu),
        "manchu_jade": make_mat("Mat_Manchu_Jade", hex_col("#24b87a"), roughness=0.18, emission_color=hex_col("#33e696"), emission_strength=em_manchu),

        # Signs (WebGL contract names!)
        "fs_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#0d4f3c"), roughness=0.24, emission_strength=em_sign, image=textures["fs_main_sign"], image_emission=True),
        "fs_vert_sign": make_mat("Mat_PA_Sign", hex_col("#a61922"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["fs_vert_sign"], image_emission=True),
        "fs_side_sign": make_mat("Mat_Neon_Pink", hex_col("#8f1e2e"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["fs_side_sign"], image_emission=True),
        "fs_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#142d59"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["fs_back_sign"], image_emission=True),
        "fs_zumiao_sign": make_mat("Mat_Neon_Yellow", hex_col("#7d1216"), roughness=0.24, emission_strength=em_sign * 0.9, image=textures["fs_zumiao_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#0e7d58"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Guangfo Metro & Foshan Vehicles
        "fs_metro_emerald": make_mat("Mat_FS_Metro_Emerald", hex_col("#108a5e"), roughness=0.24, metallic=0.20, coat=0.48),
        "fs_metro_red": make_mat("Mat_FS_Metro_Red", hex_col("#cf222c"), roughness=0.24, metallic=0.18, coat=0.45),
        "fs_taxi_green": make_mat("Mat_FS_Taxi_Green", hex_col("#189c56"), roughness=0.22, coat=0.56),
        "fs_taxi_gold": make_mat("Mat_FS_Taxi_Gold", hex_col("#f2c230"), roughness=0.24, coat=0.50),
        "fs_bus_orange": make_mat("Mat_FS_Bus_Orange", hex_col("#eb6e1e"), roughness=0.24, coat=0.52),

        # Blooming Crimson Kapok (木棉) & Banyan Foliage
        "kapok_red": make_mat("Mat_FS_Kapok_Red", hex_col("#e6381c"), roughness=0.44),
        "kapok_orange": make_mat("Mat_FS_Kapok_Orange", hex_col("#ff6c22"), roughness=0.46),
        "banyan_deep": make_mat("Mat_FS_Banyan_Deep", hex_col("#246e34"), roughness=0.64),
    })
    return M


# ---------------------------------------------------------------------------
# Helper: Upturned Octagonal Lingnan Pagoda Roof Tier
# ---------------------------------------------------------------------------
def build_octagonal_eave_roof(name, z_base, r_eave, r_top, height, tile_mat, gold_mat, led_mat, parent):
    """Build a crisp octagonal emerald-glazed Lingnan roof with 8 sweeping gilded upturned corner ridges!"""
    # Main octagonal sloped roof frustum
    cyl_obj(f"{name}_Roof", (0.0, 0.0, z_base + height * 0.5), r_eave, height, tile_mat, vertices=8, radius2=r_top, smooth=False, parent=parent)
    # Glowing golden cornice LED belt tucked just below the overhanging eave!
    led_pts = []
    for k in range(9):
        ang = ((k % 8) / 8.0) * 2.0 * math.pi + math.pi / 8.0
        led_pts.append((math.cos(ang) * (r_eave * 0.88), math.sin(ang) * (r_eave * 0.88), z_base - 0.015))
    tube_curve(f"{name}_CorniceLED", led_pts, 0.014, led_mat, parent=parent, bevel_res=2)

    # 8 sweeping gilded corner hip-ridges with signature upturned Lingnan flying eaves!
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        ca, sa = math.cos(ang), math.sin(ang)
        p0 = (ca * (r_top * 0.98), sa * (r_top * 0.98), z_base + height + 0.01)
        p1 = (ca * (r_eave * 0.96), sa * (r_eave * 0.96), z_base + 0.015)
        p2 = (ca * (r_eave * 1.07), sa * (r_eave * 1.07), z_base + 0.075)  # Upturned golden wing-tip!
        tube_curve(f"{name}_Ridge_{k}", [p0, p1, p2], 0.013, gold_mat, parent=parent, bevel_res=2)


# ---------------------------------------------------------------------------
# Landmark #1: Qiandeng Lake Kuixing Pavilion (千灯湖魁星阁 — 7-Story Octagonal)
# ---------------------------------------------------------------------------
def build_kuixing_pavilion(root, M):
    # Centered at (-2.36, 1.08, 0.0), stone lakeside base r = 0.86 -> y_max = 1.94 <= 2.45!
    kg = make_empty("Landmark_Kuixing_Pavilion", location=(-2.36, 1.08, 0.0), parent=root)

    # 1. Qiandeng Lake Stone Terrace & Shimmering Waterfront Apron (z = 0.0 .. 0.42)
    box_obj("KX_Lake_Frame", (0.0, 0.0, 0.055), (1.64, 1.64, 0.11), M["fs_stone_white"], bevel=0.018, parent=kg)
    box_obj("KX_Lake_Water", (0.0, 0.0, 0.095), (1.48, 1.48, 0.055), M["fs_lake_water"], bevel=0.005, parent=kg)
    # Two-tier carved octagonal white-granite podium terrace rising out of Qiandeng Lake!
    cyl_obj("KX_Terrace_L1", (0.0, 0.0, 0.19), 0.78, 0.18, M["fs_stone_white"], vertices=8, bevel=0.012, smooth=False, parent=kg)
    cyl_obj("KX_Terrace_L2", (0.0, 0.0, 0.35), 0.68, 0.16, M["fs_stone_white"], vertices=8, bevel=0.012, smooth=False, parent=kg)
    # Carved stone balustrade ring around lakeside terrace + lakeside cyan LED reflection strip
    bal_pts = [(math.cos((k % 8) / 8.0 * 2.0 * math.pi + math.pi / 8.0) * 0.74, math.sin((k % 8) / 8.0 * 2.0 * math.pi + math.pi / 8.0) * 0.74, 0.305) for k in range(9)]
    tube_curve("KX_Balustrade", bal_pts, 0.018, M["fs_stone_white"], parent=kg, bevel_res=2)
    lake_led = [(math.cos((k % 8) / 8.0 * 2.0 * math.pi + math.pi / 8.0) * 0.80, math.sin((k % 8) / 8.0 * 2.0 * math.pi + math.pi / 8.0) * 0.80, 0.13) for k in range(9)]
    tube_curve("KX_Lake_LED", lake_led, 0.015, M["cbd_led_cyan"], parent=kg, bevel_res=2)
    # Front stone ceremonial stairs descending to the lakeside
    box_obj("KX_Front_Stairs", (0.0, -0.76, 0.21), (0.28, 0.24, 0.30), M["fs_stone_white"], bevel=0.010, rotation=(math.radians(22), 0, 0), parent=kg)

    # 2. Grand 7-Story Octagonal Gilded-Eave Lingnan Pagoda Pavilion (z = 0.42 .. 4.76)!
    #    Each tier has: octagonal core (modern glass gallery on ground & top + warm lit windows),
    #    8 vermilion perimeter columns, upturned emerald-and-gold roof & warm glowing cornice LEDs!
    z_cur = 0.42
    n_stories = 7
    for si in range(n_stories):
        f = si / float(n_stories - 1)
        story_h = 0.62 if si == 0 else (0.58 - 0.10 * f)
        core_r = 0.50 - 0.22 * f
        col_r = core_r + 0.075
        roof_r = col_r + 0.20 - 0.05 * f
        roof_top_r = max(0.04, core_r * 0.76) if si < n_stories - 1 else 0.045
        roof_h = 0.24 if si < n_stories - 1 else 0.42

        # Inner core: reflective tinted financial-pavilion glass on tiers 0 & 5-6 (uses Mat_PA_Glass & Mat_Bamboo_Glass!)
        if si == 0:
            core_mat = M["pa_glass"]
        elif si == 5:
            core_mat = M["bamboo_glass"]
        else:
            core_mat = M["fs_vermilion"] if si % 2 == 1 else M["fs_stone_white"]
        cyl_obj(f"KX_Core_S{si}", (0.0, 0.0, z_cur + story_h * 0.5), core_r, story_h, core_mat, vertices=8, smooth=False, parent=kg)

        # Warm glowing golden pavilion windows on alternating faces of every story!
        for k in range(8):
            if si == 0 or (k + si) % 2 == 0:
                ang = (k / 8.0) * 2.0 * math.pi
                wmat = M["window_lit_warm"] if (si + k) % 2 == 0 else M["window_lit_soft"]
                ww = core_r * 0.44
                wh = story_h * 0.56
                box_obj(
                    f"KX_Win_S{si}_{k}",
                    (math.cos(ang) * (core_r * 0.94), math.sin(ang) * (core_r * 0.94), z_cur + story_h * 0.48),
                    (0.024, ww, wh),
                    wmat,
                    bevel=0.004,
                    rotation=(0, 0, ang),
                    parent=kg,
                )

        # 8 Vermilion Lacquer Veranda Columns around each gallery story!
        for k in range(8):
            ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
            cx, cy = math.cos(ang) * col_r, math.sin(ang) * col_r
            cyl_obj(f"KX_Col_S{si}_{k}", (cx, cy, z_cur + story_h * 0.48), 0.022 * (1.0 - 0.25 * f), story_h * 0.94, M["fs_vermilion"], vertices=8, parent=kg)

        # Carved wooden veranda gallery railing ring on upper stories
        if si > 0:
            rail_pts = [(math.cos((k % 8) / 8.0 * 2.0 * math.pi + math.pi / 8.0) * col_r, math.sin((k % 8) / 8.0 * 2.0 * math.pi + math.pi / 8.0) * col_r, z_cur + 0.11) for k in range(9)]
            tube_curve(f"KX_Rail_S{si}", rail_pts, 0.013, M["fs_vermilion"], parent=kg, bevel_res=2)

        # Upturned Emerald-and-Gold Octagonal Pagoda Roof + Warm Glowing Cornice LEDs!
        eave_z = z_cur + story_h - 0.04
        led_m = M["cbd_led_gold"] if si != 3 else M["cbd_led_magenta"]
        build_octagonal_eave_roof(
            f"KX_Eave_S{si}",
            z_base=eave_z,
            r_eave=roof_r,
            r_top=roof_top_r,
            height=roof_h,
            tile_mat=M["fs_emerald_tile"],
            gold_mat=M["fs_gold"],
            led_mat=led_m,
            parent=kg,
        )
        z_cur = eave_z + roof_h * (0.82 if si < n_stories - 1 else 1.0)

    # 3. Gilded Lotus Pinnacle Spire Finial rising to z ≈ 5.18!
    cyl_obj("KX_Finial_Lotus", (0.0, 0.0, z_cur + 0.06), 0.095, 0.10, M["fs_gold"], vertices=16, radius2=0.048, parent=kg)
    sphere_obj("KX_Finial_Orb", (0.0, 0.0, z_cur + 0.17), (0.064, 0.064, 0.080), M["fs_gold"], subdivisions=3, parent=kg)
    cyl_obj("KX_Finial_Spire", (0.0, 0.0, z_cur + 0.34), 0.026, 0.28, M["fs_gold"], vertices=12, radius2=0.006, parent=kg)
    sphere_obj("KX_Finial_Glow", (0.0, 0.0, z_cur + 0.48), 0.026, M["bamboo_crown"], subdivisions=2, parent=kg)

    return kg


# ---------------------------------------------------------------------------
# Landmark #2: Foshan Ancestral Temple / Zumiao Gate & Ceramic Roof Ridge (佛山祖庙)
# ---------------------------------------------------------------------------
def build_foshan_zumiao(root, M):
    # Centered at (0.24, 1.48, 0.0), stone courtyard 1.48 x 1.32 -> y_max = 2.14 <= 2.45 (strict viaduct clearance!)
    zg = make_empty("Landmark_Foshan_Zumiao", location=(0.24, 1.48, 0.0), parent=root)

    # 1. Stepped Cantonese Granite Temple Courtyard Plinth + Twin Gilded Guardian Lions!
    box_obj("ZM_Plinth_Base", (0.0, 0.0, 0.08), (1.48, 1.32, 0.16), M["fs_stone_white"], bevel=0.016, parent=zg)
    box_obj("ZM_Plinth_Top",  (0.0, 0.0, 0.21), (1.36, 1.18, 0.12), M["fs_stone_white"], bevel=0.014, parent=zg)
    box_obj("ZM_Front_Steps", (0.0, -0.62, 0.12), (0.46, 0.20, 0.20), M["fs_stone_white"], bevel=0.010, parent=zg)
    # Miniature gilded bronze guardian lions flanking the front entrance
    for side in (-1.0, 1.0):
        lx = side * 0.44
        box_obj(f"ZM_LionPed_{side:.0f}",  (lx, -0.56, 0.26), (0.14, 0.14, 0.14), M["fs_stone_white"], bevel=0.010, parent=zg)
        sphere_obj(f"ZM_LionBody_{side:.0f}", (lx, -0.56, 0.38), (0.055, 0.065, 0.065), M["fs_gold"], subdivisions=2, parent=zg)
        sphere_obj(f"ZM_LionHead_{side:.0f}", (lx, -0.58, 0.45), 0.044, M["fs_gold"], subdivisions=2, parent=zg)

    # 2. Cantonese Grey-Brick & Vermilion Sanctuary Hall (z = 0.27 .. 1.72)
    W, D = 1.20, 0.88
    H_hall = 1.36
    z0 = 0.27
    box_obj("ZM_Hall_Core", (0.0, 0.04, z0 + H_hall * 0.5), (W, D - 0.14, H_hall), M["fs_grey_brick"], bevel=0.018, parent=zg)
    # Vermilion sanctuary colonnade across the front portico
    for px in (-0.54, -0.18, 0.18, 0.54):
        cyl_obj(f"ZM_FrontCol_{px:.2f}", (px, -D * 0.5 + 0.04, z0 + H_hall * 0.48), 0.038, H_hall * 0.96, M["fs_vermilion"], vertices=12, parent=zg)
        cyl_obj(f"ZM_ColBase_{px:.2f}",  (px, -D * 0.5 + 0.04, z0 + 0.05), 0.054, 0.10, M["fs_stone_white"], vertices=12, parent=zg)
    # Warm glowing recessed golden-lattice temple gates & sanctuary screens
    box_obj("ZM_Sanctuary_Glow", (0.0, -D * 0.5 + 0.14, z0 + 0.54), (0.94, 0.04, 0.82), M["window_lit_warm"], bevel=0.008, parent=zg)
    for mx in (-0.34, 0.0, 0.34):
        box_obj(f"ZM_DoorMulV_{mx:.2f}", (mx, -D * 0.5 + 0.115, z0 + 0.54), (0.032, 0.025, 0.84), M["fs_vermilion"], bevel=0.004, parent=zg)
    for mz in (z0 + 0.28, z0 + 0.62, z0 + 0.92):
        box_obj(f"ZM_DoorMulH_{mz:.2f}", (0.0, -D * 0.5 + 0.115, mz), (0.96, 0.025, 0.030), M["fs_vermilion"], bevel=0.004, parent=zg)
    # Gilded painted eaves beam & crisp '祖庙' Imperial Plaque!
    box_obj("ZM_Eave_Beam", (0.0, -D * 0.5 + 0.04, z0 + H_hall - 0.08), (W + 0.08, 0.14, 0.12), M["fs_vermilion"], bevel=0.012, parent=zg)
    box_obj("ZM_Eave_Gold", (0.0, -D * 0.5 - 0.02, z0 + H_hall - 0.08), (W + 0.04, 0.03, 0.045), M["fs_gold"], bevel=0.005, parent=zg)
    sign_box("Sign_FS_Zumiao", (0.0, -D * 0.5 - 0.045, z0 + H_hall - 0.28), (0.50, 0.055, 0.22), M["fs_zumiao_sign"], M["fs_gold"], face_axis="y", parent=zg)

    # Signature Lingnan Curved "Wok-Ear" Gable Walls (镬耳山墙) on Left & Right Ends!
    for side in (-1.0, 1.0):
        gx = side * (W * 0.5 + 0.02)
        box_obj(f"ZM_Gable_Wall_{side:.0f}", (gx, 0.02, z0 + H_hall + 0.14), (0.075, D * 0.80, 0.44), M["fs_grey_brick"], bevel=0.014, parent=zg)
        # Sculpted white-trimmed wok-ear arch crown flanking the lower eave cleanly
        cyl_obj(f"ZM_WokEar_Crest_{side:.0f}", (gx, 0.02, z0 + H_hall + 0.36), 0.22, 0.075, M["fs_grey_brick"], vertices=18, rotation=(0.0, math.radians(90), 0.0), parent=zg)
        cyl_obj(f"ZM_WokEar_Trim_{side:.0f}",  (gx, 0.02, z0 + H_hall + 0.39), 0.19, 0.088, M["fs_emerald_tile"], vertices=18, rotation=(0.0, math.radians(90), 0.0), parent=zg)
        # Decorative carved stone frieze panel on outer gable wall for 360° craft
        box_obj(f"ZM_GablePanel_{side:.0f}", (gx + side * 0.036, 0.02, z0 + 0.72), (0.022, 0.44, 0.56), M["fs_stone_white"], bevel=0.006, parent=zg)
        box_obj(f"ZM_GableInner_{side:.0f}", (gx + side * 0.044, 0.02, z0 + 0.72), (0.016, 0.34, 0.44), M["fs_vermilion"], bevel=0.004, parent=zg)

    # Complete 360° Back Elevation for Zumiao Hall!
    for bx in (-0.32, 0.32):
        box_obj(f"ZM_BackWinF_{bx:.2f}", (bx, D * 0.5 - 0.02, z0 + 0.72), (0.28, 0.04, 0.40), M["fs_vermilion"], bevel=0.006, parent=zg)
        box_obj(f"ZM_BackWinG_{bx:.2f}", (bx, D * 0.5 - 0.008, z0 + 0.72), (0.20, 0.024, 0.32), M["window_lit_soft"], bevel=0.004, parent=zg)
    box_obj("ZM_Back_Door", (0.0, D * 0.5 - 0.02, z0 + 0.36), (0.30, 0.04, 0.64), M["fs_vermilion"], bevel=0.006, parent=zg)

    # 3. Double-Tier Sweeping Green-Glazed Cantonese Roof (z = 1.60 .. 2.70)
    z_e1 = z0 + H_hall - 0.02  # 1.61
    # Lower veranda overhanging green-glazed eaves
    box_obj("ZM_LowEave_F", (0.0, -0.44, z_e1 + 0.12), (1.36, 0.44, 0.075), M["fs_emerald_tile"], bevel=0.015, rotation=(math.radians(24), 0, 0), parent=zg)
    box_obj("ZM_LowEave_B", (0.0,  0.46, z_e1 + 0.12), (1.36, 0.44, 0.075), M["fs_emerald_tile"], bevel=0.015, rotation=(math.radians(-24), 0, 0), parent=zg)
    # Clerestory gilded frieze between lower & upper eaves
    box_obj("ZM_Upper_Clerestory", (0.0, 0.02, z_e1 + 0.38), (1.06, 0.68, 0.34), M["fs_vermilion"], bevel=0.014, parent=zg)
    box_obj("ZM_Upper_GoldBand",   (0.0, 0.02, z_e1 + 0.38), (1.09, 0.71, 0.08), M["fs_gold"], bevel=0.008, parent=zg)
    # Upper sweeping green-glazed pitched main roof with crisp glazed tile ribs!
    z_e2 = z_e1 + 0.56  # 2.17
    box_obj("ZM_MainRoof_F", (0.0, -0.26, z_e2 + 0.22), (1.42, 0.64, 0.085), M["fs_emerald_tile"], bevel=0.016, rotation=(math.radians(34), 0, 0), parent=zg)
    box_obj("ZM_MainRoof_B", (0.0,  0.30, z_e2 + 0.22), (1.42, 0.64, 0.085), M["fs_emerald_tile"], bevel=0.016, rotation=(math.radians(-34), 0, 0), parent=zg)
    for ri in range(9):
        rx = -0.58 + ri * 0.145
        box_obj(f"ZM_RoofRibF_{ri}", (rx, -0.27, z_e2 + 0.26), (0.026, 0.62, 0.028), M["fs_emerald_rib"], bevel=0.006, rotation=(math.radians(34), 0, 0), parent=zg)
        box_obj(f"ZM_RoofRibB_{ri}", (rx,  0.31, z_e2 + 0.26), (0.026, 0.62, 0.028), M["fs_emerald_rib"], bevel=0.006, rotation=(math.radians(-34), 0, 0), parent=zg)
    # Upturned gilded corner flying-eave tips
    for sx in (-0.70, 0.70):
        for sy in (-0.50, 0.54):
            tube_curve(f"ZM_CornerTip_{sx:.1f}_{sy:.1f}", [(sx * 0.88, sy * 0.82, z_e2 + 0.06), (sx * 1.05, sy * 1.05, z_e2 + 0.18)], 0.020, M["fs_gold"], parent=zg, bevel_res=2)

    # 4. Ornate Polychrome Shiwan Ceramic Dragon-Ridge Sculpture (佛山祖庙石湾陶塑瓦脊, z = 2.58 .. 3.25)!
    z_ridge = z_e2 + 0.44  # 2.61
    # Layered polychrome ceramic frieze base (cobalt, turquoise, gold & ruby glazed figurines!)
    box_obj("ZM_Shiwan_Base",    (0.0, 0.02, z_ridge),        (1.38, 0.16, 0.14), M["fs_shiwan_teal"], bevel=0.016, parent=zg)
    box_obj("ZM_Shiwan_Frieze",  (0.0, 0.02, z_ridge + 0.14), (1.28, 0.13, 0.15), M["fs_gold"], bevel=0.014, parent=zg)
    box_obj("ZM_Shiwan_Crest",   (0.0, 0.02, z_ridge + 0.25), (1.14, 0.10, 0.09), M["fs_shiwan_cobalt"], bevel=0.012, parent=zg)
    # Sculpted colorful Shiwan ceramic opera figurines & blossoms along the frieze
    cer_mats = [M["fs_shiwan_crimson"], M["fs_gold"], M["fs_shiwan_teal"], M["fs_shiwan_cobalt"]]
    for fi in range(7):
        fx = -0.45 + fi * 0.15
        sphere_obj(f"ZM_CeramicFig_{fi}", (fx, 0.02, z_ridge + 0.26), (0.048, 0.055, 0.072), cer_mats[fi % 4], subdivisions=2, parent=zg)
    # Twin dramatic upturned Shiwan Ceramic Dragon-Fish (鳌鱼) finials at both ridge ends!
    for side in (-1.0, 1.0):
        ex = side * 0.68
        pts_ao = [(ex * 0.94, 0.02, z_ridge + 0.04), (ex * 1.04, 0.02, z_ridge + 0.22), (ex * 1.12, 0.02, z_ridge + 0.40), (ex * 1.02, 0.02, z_ridge + 0.48)]
        tube_curve(f"ZM_Aoyu_Tail_{side:.0f}", pts_ao, 0.042, M["fs_shiwan_teal"], parent=zg, bevel_res=3)
        sphere_obj(f"ZM_Aoyu_Crest_{side:.0f}", (ex * 1.04, 0.02, z_ridge + 0.49), 0.052, M["fs_shiwan_crimson"], subdivisions=2, parent=zg)
    # Center radiant golden Flaming Pearl & Miniature Pagoda Finial (z ≈ 3.25!)
    cyl_obj("ZM_Ridge_CenterBase", (0.0, 0.02, z_ridge + 0.36), 0.095, 0.14, M["fs_shiwan_crimson"], vertices=12, radius2=0.055, parent=zg)
    sphere_obj("ZM_Flaming_Pearl", (0.0, 0.02, z_ridge + 0.50), 0.076, M["fs_gold"], subdivisions=3, parent=zg)
    cyl_obj("ZM_Ridge_Needle",     (0.0, 0.02, z_ridge + 0.60), 0.022, 0.12, M["cbd_led_gold"], vertices=10, radius2=0.006, parent=zg)

    return zg


# ---------------------------------------------------------------------------
# Hero Street Building: Shunde Double-Skin Milk & Kung-Fu Qilou (顺德双皮奶早茶骑楼)
# ---------------------------------------------------------------------------
def build_foshan_qilou(root, M):
    # Centered at (-0.34, -0.20, 0.0), W = 2.12, D = 1.10 -> front wall y = -0.75, tables/lanterns y >= -1.10 >= -1.12!
    qg = make_empty("Hero_Foshan_Qilou", location=(-0.34, -0.20, 0.0), parent=root)
    W, D = 2.12, 1.10
    H_g, H_u = 0.78, 0.90

    # 1. Ground Floor: Grey-Brick & Ochre Lingnan Colonnade + Tanglong Sliding Wood Bars (趟栊门)!
    box_obj("FS_Ground_Core", (0.0, 0.14, H_g / 2.0), (W - 0.14, D - 0.28, H_g), M["fs_grey_brick"], bevel=0.018, parent=qg)
    box_obj("FS_Shop_Glow",   (0.0, -0.26, 0.39), (W - 0.36, 0.05, 0.56), M["shop_interior"], bevel=0.008, parent=qg)
    box_obj("FS_Door_Frame",  (0.0, -0.285, 0.38), (0.60, 0.045, 0.58), M["fs_wood"], bevel=0.008, parent=qg)
    box_obj("FS_Door_Glow",   (0.0, -0.275, 0.38), (0.50, 0.03, 0.50), M["podium_glass"], bevel=0.004, parent=qg)
    for bi in range(6):
        bz = 0.18 + bi * 0.072
        cyl_obj(f"FS_Tanglong_Bar_{bi}", (0.0, -0.312, bz), 0.011, 0.48, M["fs_wood"], vertices=8, rotation=(0, math.radians(90), 0), parent=qg)

    # 4 Front Qilou Arcade Columns
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        box_obj(f"FS_Pillar_{idx}",     (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["fs_ochre"], bevel=0.015, parent=qg)
        box_obj(f"FS_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.07), (0.18, 0.18, 0.14), M["fs_grey_brick"], bevel=0.012, parent=qg)
        box_obj(f"FS_PillarCap_{idx}",  (px, -D / 2.0 + 0.08, H_g - 0.05), (0.18, 0.18, 0.08), M["fs_cream"], bevel=0.010, parent=qg)
    box_obj("FS_Arcade_Beam", (0.0, -D / 2.0 + 0.08, H_g - 0.06), (W, 0.18, 0.12), M["fs_vermilion"], bevel=0.014, parent=qg)

    # Morning Tea & Shunde Double-Skin Milk Sidewalk Tables (strictly y_world = -0.89 >= -1.12!)
    for idx, tx in enumerate((-0.62, 0.46)):
        ty = -D / 2.0 - 0.14  # y_local = -0.69 -> y_world = -0.89
        cyl_obj(f"FS_TableTop_{idx}", (tx, ty, 0.195), 0.102, 0.024, M["fs_cream"], vertices=16, parent=qg)
        cyl_obj(f"FS_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["fs_wood"], vertices=10, parent=qg)
        # Signature Porcelain Bowl of Shunde Double-Skin Milk (双皮奶) + Bamboo Dim Sum Steamer!
        cyl_obj(f"FS_MilkBowl_{idx}", (tx - 0.032, ty - 0.01, 0.222), 0.034, 0.032, M["fs_milk_bowl"], vertices=14, radius2=0.040, parent=qg)
        cyl_obj(f"FS_Steamer_{idx}",  (tx + 0.036, ty + 0.012, 0.228), 0.036, 0.042, M["fs_bamboo_steamer"], vertices=14, parent=qg)
        for dx in (-0.132, 0.132):
            cyl_obj(f"FS_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, M["stool_red"], vertices=12, parent=qg)

    # 2. Second Floor: Warm Ochre & Cantonese Grey-Brick + 4-Color Manchu Stained-Glass Windows!
    z_u = H_g + H_u / 2.0
    box_obj("FS_Upper_Body",  (0.0, 0.0, z_u), (W, D, H_u), M["fs_ochre"], bevel=0.022, parent=qg)
    box_obj("FS_Mid_Cornice", (0.0, 0.0, H_g + 0.02), (W + 0.10, D + 0.10, 0.075), M["fs_cream"], bevel=0.015, parent=qg)
    box_obj("FS_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.02), (W + 0.12, D + 0.12, 0.085), M["fs_cream"], bevel=0.016, parent=qg)

    # Vertical grey-brick pilasters framing 3 front Manchu stained-glass bays
    for px in (-1.02, -0.35, 0.35, 1.02):
        box_obj(f"FS_Pilaster_{px:.2f}", (px, -D / 2.0 - 0.01, z_u), (0.09, 0.05, H_u), M["fs_grey_brick"], bevel=0.010, parent=qg)

    # 3 Front Bays of 4-Color Manchu Stained-Glass Windows (满洲窗 — exact WebGL contract materials!)
    manchu_mats = [M["manchu_blue"], M["manchu_gold"], M["manchu_ruby"], M["manchu_jade"]]
    for bay_i, bx in enumerate((-0.68, 0.0, 0.68)):
        box_obj(f"FS_ManchuFrame_{bay_i}", (bx, -D / 2.0 - 0.015, z_u + 0.03), (0.46, 0.045, 0.56), M["fs_wood"], bevel=0.008, parent=qg)
        for gx, dx in ((0, -0.095), (1, 0.095)):
            for gz, dz in ((0, 0.115), (1, -0.115)):
                m_mat = manchu_mats[(bay_i + gx * 2 + gz) % 4]
                box_obj(f"FS_ManchuPane_{bay_i}_{gx}_{gz}", (bx + dx, -D / 2.0 - 0.030, z_u + 0.03 + dz), (0.16, 0.022, 0.19), m_mat, bevel=0.004, parent=qg)
        box_obj(f"FS_BalcSill_{bay_i}", (bx, -D / 2.0 - 0.045, z_u - 0.27), (0.48, 0.08, 0.045), M["fs_cream"], bevel=0.008, parent=qg)

    # Right Side Elevation (facing Road B): Manchu stained-glass window + ground showcase
    box_obj("FS_SideFrame_U", (W / 2.0 + 0.01, 0.06, z_u + 0.03), (0.045, 0.48, 0.54), M["fs_wood"], bevel=0.008, parent=qg)
    for gy, dy in ((0, -0.10), (1, 0.10)):
        for gz, dz in ((0, 0.11), (1, -0.11)):
            box_obj(f"FS_SidePane_{gy}_{gz}", (W / 2.0 + 0.025, 0.06 + dy, z_u + 0.03 + dz), (0.022, 0.17, 0.18), manchu_mats[(gy + gz * 2) % 4], bevel=0.004, parent=qg)
    box_obj("FS_SideWin_G", (W / 2.0 - 0.05, 0.14, 0.39), (0.04, 0.44, 0.46), M["shop_interior"], bevel=0.008, parent=qg)

    # 3. Lingnan Stepped Pediment + Grey-Tile Pitched Roof + Emerald Ridge!
    z_r = H_g + H_u + 0.06
    box_obj("FS_Roof_Deck",  (0.0, 0.04, z_r + 0.12), (W - 0.08, D - 0.12, 0.24), M["fs_lingnan_tile"], bevel=0.028, parent=qg)
    box_obj("FS_Roof_Ridge", (0.0, 0.04, z_r + 0.26), (W - 0.14, 0.16, 0.08), M["fs_emerald_tile"], bevel=0.018, parent=qg)
    box_obj("FS_Ped_Low",    (0.0, -D / 2.0 + 0.04, z_r + 0.11), (W + 0.02, 0.11, 0.20), M["fs_grey_brick"], bevel=0.015, parent=qg)
    box_obj("FS_Ped_Mid",    (0.0, -D / 2.0 + 0.04, z_r + 0.26), (1.14, 0.12, 0.16), M["fs_ochre"], bevel=0.015, parent=qg)
    box_obj("FS_Ped_Top",    (0.0, -D / 2.0 + 0.04, z_r + 0.38), (0.56, 0.13, 0.12), M["fs_cream"], bevel=0.015, parent=qg)
    sphere_obj("FS_Ped_Orb", (0.0, -D / 2.0 + 0.04, z_r + 0.48), 0.060, M["fs_gold"], subdivisions=2, parent=qg)
    for fx in (-0.96, 0.96):
        box_obj(f"FS_ParapetPost_{fx:.2f}", (fx, -D / 2.0 + 0.04, z_r + 0.25), (0.14, 0.14, 0.14), M["fs_cream"], bevel=0.014, parent=qg)

    # 4. Crisp Non-Mirrored CoreText Chinese Signs (sign_box!)
    # (a) Main Fascia: 佛山早茶
    sign_box("Sign_FS_Main", (0.0, -D / 2.0 - 0.06, H_g + 0.03), (1.18, 0.07, 0.34), M["fs_main_sign"], M["fs_gold"], face_axis="y", parent=qg)
    # (b) Left Projecting Vertical Sign: 双皮奶
    sign_box("Sign_FS_Vert", (-W / 2.0 - 0.18, -D / 2.0 + 0.02, H_g + 0.44), (0.28, 0.08, 0.68), M["fs_vert_sign"], M["fs_gold"], face_axis="y", parent=qg)
    for bz in (H_g + 0.24, H_g + 0.64):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.01, -D / 2.0 + 0.02, bz), (0.14, 0.036, 0.036), M["fs_wood"], bevel=0.005, parent=qg)
    # (c) Right Side Plaque facing Road B: 岭南天地
    sign_box("Sign_FS_Side", (W / 2.0 + 0.045, 0.12, H_g + 0.03), (0.07, 0.68, 0.25), M["fs_side_sign"], M["fs_gold"], face_axis="x", parent=qg)

    # 5. Complete 360° Back Elevation (Windows, Door, AC Units & 咏春 Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"FS_BackWin_{bx:.2f}",  (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=qg)
        box_obj(f"FS_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.36, 0.06, 0.036), M["fs_cream"], bevel=0.006, parent=qg)
    box_obj("FS_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["fs_wood"], bevel=0.008, parent=qg)
    sign_box("Sign_FS_Back", (0.24, D / 2.0 + 0.06, 0.80), (0.60, 0.065, 0.24), M["fs_back_sign"], M["fs_gold"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"FS_Back_AC_{idx}",    (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"FS_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. Four Swaying Red Silk Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.068, 0.068, 0.086), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["fs_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["fs_gold"], vertices=10, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Foshan Street DNA: LEFT-Side Lingnan Shelter, '佛山' Totem, Kapok & Banyan Trees
# ---------------------------------------------------------------------------
def build_foshan_street_features(root, M):
    fg = make_empty("Foshan_Street_Features", parent=root)

    # 1. Lingnan Grey-Tile Bus Shelter on LEFT sidewalk (-2.25, -3.25)
    #    Clear of Anim_Pedestrian_1 at (-0.92, -3.22) and Anim_Pedestrian_0 at (-3.45, -3.52)!
    #    (WebGL contract: shelterSide = "left")
    shg = make_empty("FS_Lingnan_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.010, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["fs_vermilion"], vertices=12, parent=shg)
    # Pitched Lingnan grey-tile shelter roof + emerald ridge
    box_obj("Shelter_Roof_F", (0.0,  0.10, 0.90), (1.44, 0.36, 0.055), M["fs_lingnan_tile"], bevel=0.016, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_Roof_B", (0.0, -0.14, 0.90), (1.44, 0.36, 0.055), M["fs_lingnan_tile"], bevel=0.016, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge",  (0.0, -0.02, 0.97), (1.48, 0.08, 0.065), M["fs_emerald_tile"], bevel=0.014, parent=shg)
    # Illuminated Guangfo / Foshan Transit Map facing Road A
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["fs_emerald_tile"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat",   (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["fs_wood"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Foshan Metro '佛山' Emblem Totem at (-2.12, -0.94)
    mg = make_empty("FS_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metal_light"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["fs_metro_red"], face_axis="y", parent=mg)

    # 3. Foshan Cold-Tea & Double-Skin Milk Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["fs_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["fs_metro_emerald"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blooming Crimson Kapok (木棉) & Banyan Trees — zero collision with LEFT shelter, pedestrians & streetlamps!
    canopy_mats = [M["banyan_deep"], M["foliage_green"], M["foliage_light"]]
    build_tree_generic("Tree_Kapok_LeftPlaza",  (-3.30, -0.18, 0.0), 0.96, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["kapok_red"],    seed=7571, style="round")
    build_tree_generic("Tree_Kapok_RightSide",  ( 3.46,  1.28, 0.0), 0.96, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["kapok_orange"], seed=7572, style="round")
    build_tree_generic("Tree_Banyan_RightFront",( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["kapok_red"],    seed=7573, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_foshan_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_foshan_textures()
    M = create_foshan_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=757, bush_accent_mat=M["kapok_red"])
    build_kuixing_pavilion(root, M)
    build_foshan_zumiao(root, M)
    build_foshan_qilou(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["fs_metro_emerald"],
        portal_accent_mat=M["fs_metro_red"],
        flower_mats=[M["kapok_red"], M["kapok_orange"], M["fs_gold"]],
        seed=758,
    )
    build_foshan_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["fs_emerald_tile"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Foshan Signature Vehicles:
    #   - Vibrant Green-Gold Foshan Taxi
    #   - Orange-White Foshan Minibus
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["fs_taxi_green"], M["fs_taxi_gold"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["fs_bus_orange"], M["car_white"],    M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.00, 5.75), loc2=(1.60, 2.55, 4.45))

    setup_studio_and_export(
        root,
        city_slug="foshan",
        opts=opts,
        sky_top="#7eb8eb",
        sky_mid="#d5e8f8",
        sky_bot="#f5efe2",
        ortho_scale=13.5,
        target_z=1.74,
    )


if __name__ == "__main__":
    build_foshan_diorama()
