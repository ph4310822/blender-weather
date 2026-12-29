"""Yantai (烟台) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Yantai Hill Historic White Lighthouse (烟台山百年灯塔) — unmistakable gleaming white octagonal
                coastal stone lighthouse (z = 0..5.24) rising atop a sculpted Shandong granite headland crag with
                Yellow Sea cove skirt, red-roofed gallery deck, rotating-style glowing glass Fresnel lantern dome
                (Mat_PA_Glass, Mat_CBD_LED_Gold, Mat_CBD_LED_Cyan, Mat_CBD_LED_Magenta) & crimson cupola
  - Back-Right: Penglai Pavilion Coastal Cliff Tower (蓬莱阁丹崖古阁) — poetic Ming-style red-pillared grey-tiled
                2-story seafront pavilion with dramatic upturned eaves (z = 0..3.18, y_max <= 2.45) perched on
                sculpted Dan'ya rust-sandstone cliffs above sparkling turquoise Yellow Sea water (Mat_Bamboo_Glass)
  - Front-Ctr:  Chaoyang Street Red-Tile Coastal Wine & Seafood Villa (朝阳街红瓦洋房海鲜焖子铺) — charming
                Jiaodong cream-stone & terracotta red-tiled European-coastal corner building with gabled dormer roof,
                arched timber windows, oak wine-barrel accent, navy-white striped awning (y >= -1.12), crisp Chinese
                signs (烟台焖子 / 朝阳街 / 葡萄酒 / 仙境烟台 / 张裕酒庄), 360° back detail & 4 harbour lanterns
  - Elevated:   Yantai coastal ocean-blue & white elevated rail train + sea-rose & coastal blossom viaduct planters
  - Street:     Navy '烟台' metro totem, red-tile coastal shelter on RIGHT sidewalk (3.44, 1.08), lush Shandong
                Red Apple Orchard trees dotted with bright glossy red apples & Coastal Pine tree, bright turquoise &
                silver Yantai taxi (Anim_Car_Taxi), and burgundy wine-estate coastal van (Anim_Car_KeiVan)

Outputs:
  models/yantai.blend, models/yantai.glb, models/yantai_preview.png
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
# Procedural Textures & Native CoreText Yantai Signage
# ---------------------------------------------------------------------------
def generate_yantai_textures():
    textures = generate_common_textures(seed=535, sidewalk_tint=(0.82, 0.81, 0.78))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 烟台焖子
    textures["yt_main_sign"] = make_cjk_sign_image(
        "Tex_YT_Main_Sign",
        "烟台焖子",
        bg_hex="#143666",
        fg_hex="#ffe89c",
        border_hex="#e6b044",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 朝阳街
    textures["yt_vert_sign"] = make_cjk_sign_image(
        "Tex_YT_Vert_Sign",
        "朝阳街",
        bg_hex="#7d182e",
        fg_hex="#fff0c2",
        border_hex="#e8b24c",
        width=192,
        height=460,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Projecting Sign (Mat_Neon_Cyan): 葡萄酒
    textures["yt_cyan_sign"] = make_cjk_sign_image(
        "Tex_YT_Cyan_Sign",
        "葡萄酒",
        bg_hex="#12315c",
        fg_hex="#7cf2ff",
        border_hex="#3cc8f2",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 仙境烟台
    textures["yt_side_sign"] = make_cjk_sign_image(
        "Tex_YT_Side_Sign",
        "仙境烟台",
        bg_hex="#9c243c",
        fg_hex="#fff2d8",
        border_hex="#f29a82",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 张裕酒庄
    textures["yt_back_sign"] = make_cjk_sign_image(
        "Tex_YT_Back_Sign",
        "张裕酒庄",
        bg_hex="#42184a",
        fg_hex="#ffebb0",
        border_hex="#d99848",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Yantai Coastal Rail Navy Emblem Totem (Mat_Metro_Logo): 烟台
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_YT_Metro",
        "烟台",
        bg_hex="#163a70",
        fg_hex="#ffffff",
        border_hex="#68d4f2",
    )
    return textures


def create_yantai_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c27954", soil_dark_hex="#5c5350", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.18

    # Refine contract glass for Lighthouse Fresnel Lantern & Penglai Seafront Veranda (remove base datablock first!)
    bpy.data.materials.remove(M["pa_glass"])
    bpy.data.materials.remove(M["bamboo_glass"])
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#246894"),
        roughness=0.11,
        metallic=0.22,
        specular=0.88,
        coat=0.62,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#247c94"),
        roughness=0.12,
        metallic=0.22,
        specular=0.85,
        coat=0.58,
    )

    M.update({
        # Yantai Hill Granite Headland & Gleaming White Lighthouse
        "granite_a": make_mat("Mat_YT_Granite_A", hex_col("#8f8c86"), roughness=0.82, specular=0.16),
        "granite_b": make_mat("Mat_YT_Granite_B", hex_col("#a8a094"), roughness=0.80, specular=0.16),
        "granite_dark": make_mat("Mat_YT_Granite_Dark", hex_col("#646362"), roughness=0.86, specular=0.14),
        "lh_white": make_mat("Mat_YT_Lighthouse_White", hex_col("#f7f6f2"), roughness=0.42, specular=0.28),
        "lh_red_roof": make_mat("Mat_YT_Lighthouse_Red", hex_col("#c43d2c"), roughness=0.46, specular=0.26),
        "yellow_sea": make_mat("Mat_YT_Yellow_Sea", hex_col("#1a96ad"), roughness=0.10, metallic=0.10, specular=0.86, coat=0.68),
        "sea_foam": make_mat("Mat_YT_Sea_Foam", hex_col("#dff4f8"), roughness=0.56),

        # Penglai Pavilion Dan'ya Cliff & Ming Architecture
        "danya_cliff_a": make_mat("Mat_YT_Danya_A", hex_col("#b5623d"), roughness=0.84, specular=0.14),
        "danya_cliff_b": make_mat("Mat_YT_Danya_B", hex_col("#8f472c"), roughness=0.86, specular=0.12),
        "ming_red": make_mat("Mat_YT_Ming_Red", hex_col("#b32620"), roughness=0.52, specular=0.24),
        "ming_tile_grey": make_mat("Mat_YT_Ming_GreyTile", hex_col("#464f5a"), roughness=0.54, specular=0.26),
        "brass_gold": make_mat("Mat_YT_Brass_Gold", hex_col("#dfa936"), roughness=0.28, metallic=0.76, specular=0.72),

        # Chaoyang Street Jiaodong Red-Tile Coastal Wine & Seafood Villa
        "yt_cream_stucco": make_mat("Mat_YT_Cream_Stucco", hex_col("#f5ebd6"), roughness=0.60, specular=0.20),
        "yt_sandstone": make_mat("Mat_YT_Sandstone", hex_col("#cab89e"), roughness=0.70, specular=0.18),
        "yt_terracotta_tile": make_mat("Mat_YT_Terracotta_Tile", hex_col("#c4462e"), roughness=0.54, specular=0.24),
        "yt_navy": make_mat("Mat_YT_Navy", hex_col("#16386b"), roughness=0.46),
        "yt_oak_barrel": make_mat("Mat_YT_Oak_Barrel", hex_col("#7d4c2a"), roughness=0.68),
        "yt_wine_burgundy": make_mat("Mat_YT_Wine_Burgundy", hex_col("#7a1830"), roughness=0.24, coat=0.52),

        # Signage (exact WebGL emissive contract names)
        "yt_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#143666"), roughness=0.24, emission_strength=em_sign, image=textures["yt_main_sign"], image_emission=True),
        "yt_vert_sign": make_mat("Mat_PA_Sign", hex_col("#7d182e"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["yt_vert_sign"], image_emission=True),
        "yt_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#12315c"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["yt_cyan_sign"], image_emission=True),
        "yt_side_sign": make_mat("Mat_Neon_Pink", hex_col("#9c243c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["yt_side_sign"], image_emission=True),
        "yt_back_sign": make_mat("Mat_Neon_Purple", hex_col("#42184a"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["yt_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#163a70"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Yantai Coastal Transit & Vehicles
        "yt_rail_blue": make_mat("Mat_YT_Rail_Blue", hex_col("#1878b8"), roughness=0.24, metallic=0.18, coat=0.48),
        "yt_taxi_turq": make_mat("Mat_YT_Taxi_Turq", hex_col("#18a8a8"), roughness=0.22, coat=0.58),
        "yt_taxi_silver": make_mat("Mat_YT_Taxi_Silver", hex_col("#e4eaf0"), roughness=0.24, metallic=0.44, coat=0.52),

        # Shandong Red Apple Orchard & Coastal Pines
        "apple_red": make_mat("Mat_YT_Apple_Red", hex_col("#dc1e26"), roughness=0.24, coat=0.62),
        "pine_deep": make_mat("Mat_YT_Pine_Deep", hex_col("#225e38"), roughness=0.68),
        "pine_mid": make_mat("Mat_YT_Pine_Mid", hex_col("#347a44"), roughness=0.66),
        "sea_rose": make_mat("Mat_YT_Sea_Rose", hex_col("#eb688a"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Custom Tree Helper: Lush Shandong Red Apple Orchard Tree (烟台大苹果树!)
# ---------------------------------------------------------------------------
def build_yantai_apple_tree(name, location, scale, M, parent, seed=1):
    tg = build_tree_generic(
        name,
        location,
        scale,
        M["tree_bark"],
        [M["foliage_green"], M["foliage_light"]],
        M,
        parent,
        bloom_mat=None,
        seed=seed,
        style="round",
    )
    # Dot the lush canopy surface with charming glossy bright red Yantai apples!
    apple_pts = [
        ( 0.42, -0.34, 1.38), (-0.36, -0.32, 1.32), ( 0.52, -0.06, 1.24),
        (-0.48,  0.16, 1.32), ( 0.06, -0.14, 1.78), ( 0.28,  0.40, 1.34),
        (-0.10, -0.44, 1.18), ( 0.18, -0.38, 1.56), (-0.28,  0.38, 1.26),
        ( 0.40,  0.22, 1.20), (-0.42, -0.14, 1.16),
    ]
    for ai, (ax, ay, az) in enumerate(apple_pts):
        sphere_obj(
            f"{name}_Apple_{ai}",
            (ax * scale, ay * scale, az * scale),
            0.068 * scale,
            M["apple_red"],
            subdivisions=2,
            parent=tg,
        )
    return tg


def build_gable_prism(name, width_x, depth_y, height_z, y_center, z_base, mat, parent):
    """Build a crisp triangular gable attic prism so pitched red-tile roof slopes sit cleanly with zero poke-through."""
    bm = bmesh.new()
    hx, hy = width_x * 0.5, depth_y * 0.5
    v0 = bm.verts.new((-hx, y_center - hy, z_base))
    v1 = bm.verts.new((-hx, y_center + hy, z_base))
    v2 = bm.verts.new((-hx, y_center,      z_base + height_z))
    v3 = bm.verts.new(( hx, y_center - hy, z_base))
    v4 = bm.verts.new(( hx, y_center + hy, z_base))
    v5 = bm.verts.new(( hx, y_center,      z_base + height_z))
    bm.verts.ensure_lookup_table()
    bm.faces.new([v0, v1, v2])
    bm.faces.new([v4, v3, v5])
    bm.faces.new([v0, v3, v4, v1])
    bm.faces.new([v0, v2, v5, v3])
    bm.faces.new([v2, v1, v4, v5])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


# ---------------------------------------------------------------------------
# Landmark #1: Yantai Hill Historic White Lighthouse (烟台山百年灯塔)
# ---------------------------------------------------------------------------
def build_yantai_hill_lighthouse(root, M):
    # Centered at (-2.35, 1.14, 0.0), headland footprint <= 1.62 -> y_max = 1.95 <= 2.45, total height z ≈ 5.26!
    lg = make_empty("Landmark_Yantai_Hill_Lighthouse", location=(-2.35, 1.14, 0.0), parent=root)

    # 1. Sculpted Coastal Granite Headland Crag & Yellow Sea Cove Base (z = 0..1.38)
    box_obj("YT_Sea_Skirt", (0.04, -0.04, 0.045), (1.62, 1.56, 0.09), M["yellow_sea"], bevel=0.016, parent=lg)
    # Crisp white coastal wave foam accents along front-right headland water edge
    for fi, (fx, fy, rx, ry) in enumerate(((0.56, -0.68, 0.20, 0.05), (0.05, -0.72, 0.26, 0.05), (0.72, -0.18, 0.05, 0.22))):
        box_obj(f"YT_Foam_{fi}", (fx, fy, 0.095), (rx, ry, 0.016), M["sea_foam"], bevel=0.005, parent=lg)

    granite_crags = [
        ( 0.00,  0.04, 0.34, 1.38, 1.32, 0.54,  0.07, M["granite_a"]),
        (-0.38, -0.28, 0.28, 0.62, 0.54, 0.42, -0.22, M["granite_dark"]),
        ( 0.38, -0.24, 0.30, 0.58, 0.56, 0.44,  0.18, M["granite_b"]),
        (-0.32,  0.36, 0.44, 0.68, 0.58, 0.66,  0.15, M["granite_b"]),
        ( 0.32,  0.32, 0.40, 0.64, 0.56, 0.60, -0.14, M["granite_dark"]),
        ( 0.00,  0.02, 0.78, 1.08, 1.02, 0.48, -0.05, M["granite_b"]),
        (-0.24, -0.18, 0.72, 0.54, 0.48, 0.40,  0.20, M["granite_a"]),
        ( 0.24,  0.14, 0.80, 0.52, 0.50, 0.44, -0.16, M["granite_a"]),
        ( 0.00,  0.00, 1.18, 0.84, 0.82, 0.36,  0.03, M["granite_dark"]),
    ]
    for ci, (cx, cy, cz, sx, sy, sz, rz, rmat) in enumerate(granite_crags):
        box_obj(f"YT_Crag_{ci}", (cx, cy, cz), (sx, sy, sz), rmat, bevel=0.060, segments=2, rotation=(0.0, 0.0, rz), parent=lg)

    # Charming miniature Red-Roofed Lighthouse Keeper's Cottage tucked on lower-left headland ledge
    box_obj("YT_Keeper_Wall", (-0.48, -0.32, 0.68), (0.36, 0.30, 0.24), M["yt_cream_stucco"], bevel=0.010, parent=lg)
    box_obj("YT_Keeper_Win",  (-0.48, -0.474, 0.69), (0.14, 0.02, 0.11), M["window_lit_warm"], bevel=0.003, parent=lg)
    box_obj("YT_Keeper_RoofF", (-0.48, -0.24, 0.85), (0.42, 0.22, 0.045), M["lh_red_roof"], bevel=0.008, rotation=(math.radians(24), 0, 0), parent=lg)
    box_obj("YT_Keeper_RoofB", (-0.48, -0.40, 0.85), (0.42, 0.22, 0.045), M["lh_red_roof"], bevel=0.008, rotation=(math.radians(-24), 0, 0), parent=lg)

    # Winding headland steps + coastal pine shrubs hugging granite cliffs
    for si in range(7):
        sx = 0.44 - si * 0.045
        sy = -0.56 + si * 0.048
        sz = 0.15 + si * 0.165
        box_obj(f"YT_Step_{si}", (sx, sy, sz), (0.22, 0.14, 0.055), M["yt_cream_stucco"], bevel=0.008, parent=lg)
    for bi, (bx, by, bz, bmat) in enumerate((
        ( 0.54,  0.14, 0.56, M["pine_deep"]),
        (-0.56,  0.22, 0.62, M["pine_mid"]),
        ( 0.36, -0.42, 0.52, M["pine_mid"]),
        (-0.18, -0.52, 0.50, M["pine_deep"]),
        ( 0.42,  0.34, 0.92, M["pine_deep"]),
    )):
        sphere_obj(f"YT_CliffPine_{bi}", (bx, by, bz), (0.14, 0.13, 0.10), bmat, subdivisions=2, parent=lg)

    # 2. Gleaming White Octagonal Coastal Stone Lighthouse (z = 1.34..5.26)!
    # Rusticated granite octagonal terrace & base plinth (z = 1.34..1.86)
    cyl_obj("YT_LH_Terrace", (0.0, 0.0, 1.38), 0.54, 0.10, M["granite_b"], vertices=8, bevel=0.012, parent=lg)
    cyl_obj("YT_LH_Plinth",  (0.0, 0.0, 1.64), 0.44, 0.44, M["granite_a"], vertices=8, radius2=0.41, bevel=0.012, parent=lg)
    cyl_obj("YT_LH_PlinthCap", (0.0, 0.0, 1.87), 0.45, 0.06, M["lh_white"], vertices=8, bevel=0.008, parent=lg)
    # Red-framed arched maritime entrance door facing front (-Y)
    box_obj("YT_LH_DoorFrame", (0.0, -0.395, 1.62), (0.18, 0.04, 0.28), M["lh_red_roof"], bevel=0.006, parent=lg)
    box_obj("YT_LH_DoorGlow",  (0.0, -0.410, 1.61), (0.11, 0.025, 0.22), M["window_lit_warm"], bevel=0.003, parent=lg)

    # Soaring Gleaming White Octagonal Lighthouse Shaft (z = 1.90..3.94)
    cyl_obj("YT_LH_Shaft_Low", (0.0, 0.0, 2.40), 0.39, 1.02, M["lh_white"], vertices=8, radius2=0.35, bevel=0.010, parent=lg)
    # Bold crimson maritime mid-band + crisp stone horizontal string courses
    cyl_obj("YT_LH_RedBand",   (0.0, 0.0, 2.98), 0.365, 0.18, M["lh_red_roof"], vertices=8, radius2=0.355, bevel=0.006, parent=lg)
    cyl_obj("YT_LH_Shaft_Up",  (0.0, 0.0, 3.48), 0.35, 0.88, M["lh_white"], vertices=8, radius2=0.31, bevel=0.010, parent=lg)
    for bz in (2.38, 3.42):
        cyl_obj(f"YT_LH_Belt_{bz:.2f}", (0.0, 0.0, bz), 0.395 - (bz - 2.38) * 0.04, 0.042, M["granite_b"], vertices=8, parent=lg)

    # Spiral glowing maritime lighthouse porthole & lancet windows up the white shaft!
    win_specs = [
        (2.22, -math.pi * 0.50), (2.56, -math.pi * 0.25), (2.56, math.pi * 0.50),
        (3.26,  0.00),           (3.26,  math.pi),        (3.64, -math.pi * 0.50),
        (3.64,  math.pi * 0.25),
    ]
    for wi, (wz, ang) in enumerate(win_specs):
        rm = (0.38 - (wz - 1.90) * 0.038) * 0.94
        wx, wy = math.cos(ang) * rm, math.sin(ang) * rm
        wmat = M["window_lit_warm"] if wi % 2 == 0 else M["window_lit_soft"]
        box_obj(f"YT_LH_WinFrame_{wi}", (wx, wy, wz), (0.04, 0.11, 0.18), M["yt_navy"], bevel=0.004, rotation=(0.0, 0.0, ang), parent=lg)
        box_obj(f"YT_LH_WinGlow_{wi}",  (math.cos(ang) * (rm + 0.012), math.sin(ang) * (rm + 0.012), wz), (0.026, 0.072, 0.13), wmat, bevel=0.002, rotation=(0.0, 0.0, ang), parent=lg)

    # 3. Corbelled Viewing Gallery Deck with Terracotta Red-Roofed Skirt & Iron Maritime Railing (z = 3.92..4.18)
    cyl_obj("YT_LH_Corbel",    (0.0, 0.0, 3.96), 0.32, 0.11, M["lh_white"], vertices=8, radius2=0.44, parent=lg)
    cyl_obj("YT_LH_RedSkirt",  (0.0, 0.0, 4.04), 0.48, 0.075, M["lh_red_roof"], vertices=8, radius2=0.43, parent=lg)
    cyl_obj("YT_LH_GalDeck",   (0.0, 0.0, 4.09), 0.46, 0.045, M["granite_b"], vertices=8, parent=lg)
    # Ornate dark-iron gallery handrail posts + top rail ring
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi
        px, py = math.cos(ang) * 0.43, math.sin(ang) * 0.43
        cyl_obj(f"YT_LH_RailPost_{k}", (px, py, 4.18), 0.014, 0.16, M["metal_dark"], vertices=8, parent=lg)
    rail_pts = [(math.cos(k / 8.0 * 2.0 * math.pi) * 0.43, math.sin(k / 8.0 * 2.0 * math.pi) * 0.43, 4.25) for k in range(9)]
    tube_curve("YT_LH_RailTop", rail_pts, 0.014, M["metal_dark"], parent=lg, bevel_res=2)

    # 4. Rotating-Style Glowing Panoramic Glass Lantern Room & Fresnel Beacon Core (z = 4.12..4.72)!
    cyl_obj("YT_LH_LanternBase", (0.0, 0.0, 4.17), 0.31, 0.12, M["lh_white"], vertices=12, parent=lg)
    cyl_obj("YT_LH_LanternGlass", (0.0, 0.0, 4.46), 0.29, 0.48, M["pa_glass"], vertices=12, parent=lg)
    # Blazing internal Fresnel lens beacon (Mat_CBD_LED_Gold + Mat_CBD_LED_Cyan + subtle Mat_CBD_LED_Magenta harbor ring!)
    cyl_obj("YT_LH_Fresnel_Core", (0.0, 0.0, 4.46), 0.18, 0.34, M["cbd_led_gold"], vertices=16, parent=lg)
    cyl_obj("YT_LH_Fresnel_Ring1", (0.0, 0.0, 4.46), 0.21, 0.08, M["cbd_led_cyan"], vertices=16, parent=lg)
    cyl_obj("YT_LH_Harbor_Ring",  (0.0, 0.0, 4.24), 0.315, 0.022, M["cbd_led_magenta"], vertices=12, parent=lg)
    # Slender vertical white lantern room mullions
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi
        px, py = math.cos(ang) * 0.295, math.sin(ang) * 0.295
        cyl_obj(f"YT_LH_Mull_{k}", (px, py, 4.46), 0.014, 0.48, M["lh_white"], vertices=8, parent=lg)
    # Lantern cornice + glowing cyan maritime ring
    cyl_obj("YT_LH_LanternTop", (0.0, 0.0, 4.71), 0.34, 0.055, M["lh_white"], vertices=12, parent=lg)
    cyl_obj("YT_LH_LanternLED", (0.0, 0.0, 4.68), 0.33, 0.022, M["cbd_led_cyan"], vertices=12, parent=lg)

    # 5. Terracotta-Red Scalloped Cupola Dome & Gilded Weathervane Spire (z = 4.73..5.26)!
    sphere_obj("YT_LH_Cupola", (0.0, 0.0, 4.86), (0.29, 0.29, 0.20), M["lh_red_roof"], subdivisions=3, parent=lg)
    sphere_obj("YT_LH_FinialBall", (0.0, 0.0, 5.06), 0.046, M["cbd_led_gold"], subdivisions=2, parent=lg)
    cyl_obj("YT_LH_Spire", (0.0, 0.0, 5.18), 0.015, 0.20, M["brass_gold"], vertices=10, radius2=0.005, parent=lg)
    box_obj("YT_LH_Vane", (0.0, 0.0, 5.16), (0.18, 0.016, 0.024), M["brass_gold"], bevel=0.003, parent=lg)

    return lg


# ---------------------------------------------------------------------------
# Landmark #2: Penglai Pavilion Coastal Cliff Tower (蓬莱阁丹崖古阁)
# ---------------------------------------------------------------------------
def build_penglai_pavilion(root, M):
    # Centered at (0.26, 1.50, 0.0), footprint 1.50 x 1.44 -> y_max = 2.22 <= 2.45 (strict viaduct clearance!)
    pg = make_empty("Landmark_Penglai_Pavilion", location=(0.26, 1.50, 0.0), parent=root)

    # 1. Turquoise Yellow Sea Water Basin & White Foam Reef Edge (z = 0..0.12)
    box_obj("PL_Sea_Frame", (0.0, 0.0, 0.045), (1.50, 1.42, 0.09), M["granite_b"], bevel=0.016, parent=pg)
    box_obj("PL_Sea_Water", (0.02, -0.02, 0.095), (1.38, 1.30, 0.030), M["yellow_sea"], bevel=0.004, parent=pg)
    for fi, (fx, fy, rx, ry) in enumerate(((0.46, -0.56, 0.30, 0.05), (-0.34, -0.58, 0.28, 0.05), (0.60, 0.08, 0.05, 0.28))):
        box_obj(f"PL_Foam_{fi}", (fx, fy, 0.112), (rx, ry, 0.014), M["sea_foam"], bevel=0.004, parent=pg)

    # 2. Sculpted Dan'ya (丹崖) Rust-Sandstone Coastal Cliff rising from Yellow Sea (z = 0.10..1.18)
    cliff_blocks = [
        ( 0.00,  0.04, 0.34, 1.16, 1.10, 0.48,  0.05, M["danya_cliff_a"]),
        (-0.34, -0.24, 0.28, 0.52, 0.48, 0.36, -0.20, M["danya_cliff_b"]),
        ( 0.34, -0.20, 0.30, 0.50, 0.50, 0.40,  0.16, M["danya_cliff_b"]),
        (-0.26,  0.28, 0.44, 0.58, 0.48, 0.58,  0.12, M["danya_cliff_a"]),
        ( 0.28,  0.24, 0.42, 0.54, 0.46, 0.54, -0.14, M["danya_cliff_b"]),
        ( 0.00,  0.02, 0.78, 0.94, 0.88, 0.46, -0.04, M["danya_cliff_a"]),
        ( 0.00,  0.02, 1.06, 0.82, 0.78, 0.24,  0.00, M["danya_cliff_b"]),
    ]
    for ci, (cx, cy, cz, sx, sy, sz, rz, rmat) in enumerate(cliff_blocks):
        box_obj(f"PL_Cliff_{ci}", (cx, cy, cz), (sx, sy, sz), rmat, bevel=0.055, segments=2, rotation=(0.0, 0.0, rz), parent=pg)

    # Miniature Dan'ya coastal cliff wall battlements & tiny cliff pine shrubs
    box_obj("PL_CliffWall_F", (0.0, -0.44, 0.96), (0.76, 0.07, 0.24), M["granite_b"], bevel=0.010, parent=pg)
    for bi, (bx, by, bz) in enumerate(((-0.48, 0.14, 0.62), (0.48, 0.18, 0.64), (-0.40, -0.34, 0.56))):
        sphere_obj(f"PL_CliffShrub_{bi}", (bx, by, bz), (0.12, 0.11, 0.09), M["pine_deep"], subdivisions=2, parent=pg)

    # 3. Poetic Ming-Style 2-Story Red-Pillared Grey-Tiled Penglai Pavilion (z = 1.18..3.18)!
    # White-marble coastal terrace deck with carved balustrades
    box_obj("PL_Deck_Base", (0.0, 0.02, 1.22), (0.88, 0.80, 0.10), M["yt_cream_stucco"], bevel=0.014, parent=pg)
    for bx in (-0.38, -0.14, 0.14, 0.38):
        box_obj(f"PL_DeckPostF_{bx:.2f}", (bx, -0.35, 1.32), (0.045, 0.045, 0.12), M["yt_cream_stucco"], bevel=0.005, parent=pg)
    box_obj("PL_DeckRailF", (0.0, -0.35, 1.35), (0.80, 0.032, 0.030), M["yt_cream_stucco"], bevel=0.005, parent=pg)

    # Story 1 (z = 1.27..1.86): Ming Vermilion Red Pillars, Warm Lattice Windows & Sea-View Veranda (Mat_Bamboo_Glass!)
    w1, d1, h1 = 0.66, 0.58, 0.58
    z1 = 1.27
    box_obj("PL_S1_Core", (0.0, 0.02, z1 + h1 * 0.5), (w1, d1, h1), M["ming_red"], bevel=0.012, parent=pg)
    # Sea-view glazed veranda panels (Mat_Bamboo_Glass) + glowing Ming lattice interior
    box_obj("PL_S1_GlassF", (0.0, -d1 * 0.5 + 0.012, z1 + h1 * 0.50), (0.48, 0.030, 0.38), M["bamboo_glass"], bevel=0.004, parent=pg)
    box_obj("PL_S1_GlowF",  (0.0, -d1 * 0.5 + 0.002, z1 + h1 * 0.50), (0.28, 0.036, 0.32), M["window_lit_warm"], bevel=0.004, parent=pg)
    box_obj("PL_S1_GlassR", (w1 * 0.5 + 0.008, 0.02, z1 + h1 * 0.50), (0.030, 0.40, 0.36), M["bamboo_glass"], bevel=0.004, parent=pg)
    box_obj("PL_S1_GlowB",  (0.0,  d1 * 0.5 + 0.028, z1 + h1 * 0.50), (0.36, 0.030, 0.32), M["window_lit_soft"], bevel=0.004, parent=pg)
    # 8 Vermilion Ming Veranda Pillars wrapping Story 1
    for px in (-0.34, -0.12, 0.12, 0.34):
        for py in (-0.28, 0.32):
            cyl_obj(f"PL_S1_Col_{px:.2f}_{py:.2f}", (px, py, z1 + h1 * 0.5), 0.026, h1, M["ming_red"], vertices=10, parent=pg)

    # Lower Sweeping Grey-Tiled Upturned Eave Roof (z = 1.85..2.06)
    box_obj("PL_S1_Bracket", (0.0, 0.02, 1.85), (w1 + 0.12, d1 + 0.12, 0.055), M["ming_red"], bevel=0.008, parent=pg)
    cyl_obj("PL_S1_Eave", (0.0, 0.02, 1.94), 0.62, 0.14, M["ming_tile_grey"], vertices=4, radius2=0.44, rotation=(0.0, 0.0, math.pi * 0.25), parent=pg)
    # 4 Dramatic Upturned Ming Corner Flying Eaves (翘角) on Story 1!
    for cx in (-1.0, 1.0):
        for cy in (-1.0, 1.0):
            p0 = (cx * 0.30, 0.02 + cy * 0.28, 1.98)
            p1 = (cx * 0.45, 0.02 + cy * 0.43, 1.88)
            p2 = (cx * 0.50, 0.02 + cy * 0.48, 1.96)
            tube_curve(f"PL_S1_Horn_{cx:.0f}_{cy:.0f}", [p0, p1, p2], 0.018, M["ming_tile_grey"], parent=pg, bevel_res=2)

    # Story 2 (z = 2.02..2.52): Recessed Ming Upper Viewing Gallery with Vermilion Balustrade
    w2, d2, h2 = 0.52, 0.46, 0.48
    z2 = 2.02
    box_obj("PL_S2_Core", (0.0, 0.02, z2 + h2 * 0.5), (w2, d2, h2), M["ming_red"], bevel=0.010, parent=pg)
    box_obj("PL_S2_Rail", (0.0, 0.02, z2 + 0.09), (w2 + 0.12, d2 + 0.12, 0.07), M["ming_red"], bevel=0.008, parent=pg)
    box_obj("PL_S2_GlowF", (0.0, -d2 * 0.5 + 0.012, z2 + h2 * 0.52), (0.34, 0.032, 0.28), M["window_lit_soft"], bevel=0.004, parent=pg)
    box_obj("PL_S2_GlowR", ( w2 * 0.5 + 0.008, 0.02, z2 + h2 * 0.52), (0.032, 0.28, 0.28), M["window_lit_warm"], bevel=0.004, parent=pg)
    box_obj("PL_S2_GlowB", (0.0,  d2 * 0.5 + 0.028, z2 + h2 * 0.52), (0.30, 0.032, 0.26), M["window_lit_soft"], bevel=0.004, parent=pg)
    # Miniature gilded imperial plaque under upper eave
    box_obj("PL_S2_Plaque", (0.0, -d2 * 0.5 - 0.022, z2 + h2 - 0.04), (0.20, 0.03, 0.085), M["brass_gold"], bevel=0.005, parent=pg)

    # Upper Sweeping Ming Xieshan (歇山顶) Grey-Tiled Hip-and-Gable Roof (z = 2.50..3.04)
    box_obj("PL_S2_Bracket", (0.0, 0.02, 2.50), (w2 + 0.12, d2 + 0.12, 0.05), M["ming_red"], bevel=0.008, parent=pg)
    box_obj("PL_S2_GoldLED", (0.0, 0.02, 2.53), (w2 + 0.14, d2 + 0.14, 0.018), M["cbd_led_gold"], bevel=0.003, parent=pg)
    cyl_obj("PL_S2_RoofLow", (0.0, 0.02, 2.64), 0.54, 0.22, M["ming_tile_grey"], vertices=4, radius2=0.28, rotation=(0.0, 0.0, math.pi * 0.25), parent=pg)
    cyl_obj("PL_S2_RoofTop", (0.0, 0.02, 2.86), 0.29, 0.22, M["ming_tile_grey"], vertices=4, radius2=0.05, rotation=(0.0, 0.0, math.pi * 0.25), parent=pg)
    # Main Xieshan roof ridge beam + 4 dramatic upturned upper corner horns + golden roof finial (z ≈ 3.18!)
    box_obj("PL_Roof_Ridge", (0.0, 0.02, 2.97), (0.28, 0.065, 0.065), M["ming_tile_grey"], bevel=0.010, parent=pg)
    for cx in (-1.0, 1.0):
        for cy in (-1.0, 1.0):
            p0 = (cx * 0.24, 0.02 + cy * 0.22, 2.74)
            p1 = (cx * 0.40, 0.02 + cy * 0.38, 2.56)
            p2 = (cx * 0.45, 0.02 + cy * 0.43, 2.68)
            tube_curve(f"PL_S2_Horn_{cx:.0f}_{cy:.0f}", [p0, p1, p2], 0.018, M["ming_tile_grey"], parent=pg, bevel_res=2)
    sphere_obj("PL_Roof_FinialOrb", (0.0, 0.02, 3.04), 0.036, M["cbd_led_gold"], subdivisions=2, parent=pg)
    cyl_obj("PL_Roof_Spire", (0.0, 0.02, 3.13), 0.012, 0.14, M["cbd_led_gold"], vertices=10, radius2=0.004, parent=pg)

    return pg


# ---------------------------------------------------------------------------
# Hero Street Building: Chaoyang Street Red-Tile Coastal Wine & Seafood Villa
# ---------------------------------------------------------------------------
def build_chaoyang_coastal_villa(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # All awnings, oak wine barrels, tables & lanterns strictly at y_world >= -1.10 (road curb at y = -1.18!)
    vg = make_empty("Hero_Chaoyang_Coastal_Villa", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.90

    # 1. Ground Floor: Rusticated Jiaodong Sandstone & Cream-Stone Coastal Wine & Seafood Storefront
    box_obj("YT_Ground_Core", (0.0, 0.10, H_g / 2.0), (W - 0.12, D - 0.24, H_g), M["yt_sandstone"], bevel=0.018, parent=vg)
    box_obj("YT_Shop_WinL", (-0.54, -0.28, 0.40), (0.64, 0.045, 0.52), M["shop_interior"], bevel=0.008, parent=vg)
    box_obj("YT_Shop_WinR", ( 0.54, -0.28, 0.40), (0.64, 0.045, 0.52), M["podium_glass"], bevel=0.008, parent=vg)
    box_obj("YT_Shop_Door", ( 0.00, -0.29, 0.36), (0.30, 0.045, 0.62), M["wood_dark"], bevel=0.008, parent=vg)
    box_obj("YT_Shop_DoorGl", (0.00, -0.306, 0.40), (0.21, 0.025, 0.46), M["shop_interior"], bevel=0.004, parent=vg)

    # 4 Rusticated European-Coastal Sandstone Arcade Columns
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        box_obj(f"YT_Pillar_{idx}", (px, -D / 2.0 + 0.07, H_g / 2.0), (0.14, 0.14, H_g), M["yt_sandstone"], bevel=0.014, parent=vg)
        box_obj(f"YT_PillarBase_{idx}", (px, -D / 2.0 + 0.07, 0.09), (0.17, 0.17, 0.18), M["granite_a"], bevel=0.010, parent=vg)
        box_obj(f"YT_PillarCap_{idx}",  (px, -D / 2.0 + 0.07, H_g - 0.05), (0.17, 0.17, 0.08), M["yt_cream_stucco"], bevel=0.008, parent=vg)

    # Crisp Maritime Navy-and-White Striped Awning (outer edge y_local = -0.74 -> y_world = -0.96 >= -1.12!)
    for si in range(8):
        sx = -0.84 + si * 0.24
        amat = M["yt_navy"] if si % 2 == 0 else M["yt_cream_stucco"]
        box_obj(f"YT_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.11), (0.232, 0.22, 0.040), amat, bevel=0.006, rotation=(math.radians(22), 0, 0), parent=vg)

    # Outdoor Yantai Changyu Oak Wine-Barrel Accent + Coastal Seafood Bistro Table (y_world = -0.90 >= -1.12!)
    # Left: Authentic Wooden Oak Wine Barrel with Brass Hoops + Burgundy Wine Bottles!
    by_prop = -D / 2.0 - 0.14  # y_local = -0.68 -> y_world = -0.90
    cyl_obj("YT_WineBarrel_Body", (-0.64, by_prop, 0.14), 0.105, 0.26, M["yt_oak_barrel"], vertices=16, parent=vg)
    for hz in (0.06, 0.14, 0.22):
        cyl_obj(f"YT_BarrelHoop_{hz:.2f}", (-0.64, by_prop, hz), 0.110, 0.016, M["brass_gold"], vertices=16, parent=vg)
    # Two miniature Changyu burgundy wine bottles atop barrel
    cyl_obj("YT_WineBottle1", (-0.67, by_prop - 0.01, 0.31), 0.018, 0.095, M["yt_wine_burgundy"], vertices=10, parent=vg)
    cyl_obj("YT_WineBottle2", (-0.61, by_prop + 0.02, 0.31), 0.018, 0.095, M["yt_wine_burgundy"], vertices=10, parent=vg)

    # Right: Coastal Seafood & Menzi Sidewalk Table + Stools
    cyl_obj("YT_TableTop", (0.42, by_prop, 0.195), 0.105, 0.022, M["yt_cream_stucco"], vertices=16, parent=vg)
    cyl_obj("YT_TableLeg", (0.42, by_prop, 0.098), 0.020, 0.18, M["metal_dark"], vertices=10, parent=vg)
    cyl_obj("YT_MenziDish", (0.42, by_prop, 0.214), 0.044, 0.018, M["yt_terracotta_tile"], vertices=14, parent=vg)
    for dx, smat in ((-0.130, M["yt_navy"]), (0.130, M["yt_wine_burgundy"])):
        cyl_obj(f"YT_Stool_{dx:.2f}", (0.42 + dx, by_prop, 0.10), 0.038, 0.11, smat, vertices=12, parent=vg)

    # 2. Upper Floor: Jiaodong Cream-Stone European Coastal Villa with Arched Wooden Windows
    z_u = H_g + H_u / 2.0
    box_obj("YT_Upper_Core", (0.0, 0.04, z_u), (W, D - 0.10, H_u), M["yt_cream_stucco"], bevel=0.020, parent=vg)
    box_obj("YT_Mid_Belt",   (0.0, 0.0, H_g + 0.03), (W + 0.08, D + 0.08, 0.075), M["yt_sandstone"], bevel=0.014, parent=vg)
    box_obj("YT_Top_Eave",   (0.0, 0.0, H_g + H_u + 0.02), (W + 0.14, D + 0.14, 0.075), M["yt_cream_stucco"], bevel=0.014, parent=vg)

    # 3 Arched Timber-Framed European Coastal Windows with Wrought-Iron Juliette Railings
    for bi, bx in enumerate((-0.64, 0.0, 0.64)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"YT_UWinFrame_{bi}", (bx, -D / 2.0 + 0.02, z_u + 0.03), (0.44, 0.042, 0.52), M["wood_dark"], bevel=0.008, parent=vg)
        box_obj(f"YT_UWinGlass_{bi}", (bx, -D / 2.0 + 0.002, z_u + 0.03), (0.34, 0.024, 0.42), wmat, bevel=0.004, parent=vg)
        # Timber window muntins & sandstone arch keystone
        box_obj(f"YT_UMullV_{bi}", (bx, -D / 2.0 - 0.008, z_u + 0.03), (0.020, 0.016, 0.42), M["wood_dark"], bevel=0.002, parent=vg)
        box_obj(f"YT_UMullH_{bi}", (bx, -D / 2.0 - 0.008, z_u + 0.06), (0.34, 0.016, 0.020), M["wood_dark"], bevel=0.002, parent=vg)
        box_obj(f"YT_UKey_{bi}",   (bx, -D / 2.0 + 0.00, z_u + 0.30), (0.12, 0.06, 0.07), M["yt_sandstone"], bevel=0.006, parent=vg)
        # Wrought-iron balcony rail at sill
        box_obj(f"YT_BalcRail_{bi}", (bx, -D / 2.0 - 0.02, z_u - 0.14), (0.44, 0.024, 0.08), M["metal_dark"], bevel=0.005, parent=vg)

    # Right Side Elevation (facing Road B)
    box_obj("YT_SideWin_U", (W / 2.0 + 0.008, 0.04, z_u + 0.03), (0.038, 0.46, 0.48), M["wood_dark"], bevel=0.008, parent=vg)
    box_obj("YT_SideGl_U",  (W / 2.0 + 0.020, 0.04, z_u + 0.03), (0.022, 0.36, 0.38), M["window_lit_warm"], bevel=0.004, parent=vg)
    box_obj("YT_SideWin_G", (W / 2.0 - 0.04, 0.10, 0.40), (0.040, 0.44, 0.46), M["podium_glass"], bevel=0.008, parent=vg)

    # 3. Iconic Jiaodong Pitched Terracotta Red-Tile Coastal Roof with Central Gabled Dormer & Chimney!
    z_r = H_g + H_u + 0.05
    # True triangular gable attic prism so terracotta red-tile roof slopes are 100% crisp & seamless!
    build_gable_prism("YT_Roof_GableCore", W - 0.02, D - 0.08, 0.36, 0.04, z_r + 0.01, M["yt_cream_stucco"], vg)
    box_obj("YT_Roof_SlopeF", (0.0, -0.22, z_r + 0.23), (W + 0.14, 0.68, 0.075), M["yt_terracotta_tile"], bevel=0.015, rotation=(math.radians(33), 0, 0), parent=vg)
    box_obj("YT_Roof_SlopeB", (0.0,  0.30, z_r + 0.23), (W + 0.14, 0.68, 0.075), M["yt_terracotta_tile"], bevel=0.015, rotation=(math.radians(-33), 0, 0), parent=vg)
    box_obj("YT_Roof_Ridge",  (0.0,  0.04, z_r + 0.42), (W + 0.16, 0.10, 0.075), M["yt_terracotta_tile"], bevel=0.012, parent=vg)

    # Charming Central European Gabled Dormer Window on front roof slope!
    box_obj("YT_Dormer_Box",  (0.0, -0.28, z_r + 0.19), (0.48, 0.32, 0.28), M["yt_cream_stucco"], bevel=0.012, parent=vg)
    box_obj("YT_Dormer_Win",  (0.0, -0.445, z_r + 0.19), (0.28, 0.025, 0.20), M["window_lit_warm"], bevel=0.004, parent=vg)
    box_obj("YT_Dormer_RoofL", (-0.14, -0.27, z_r + 0.36), (0.34, 0.40, 0.055), M["yt_terracotta_tile"], bevel=0.010, rotation=(0, math.radians(-26), 0), parent=vg)
    box_obj("YT_Dormer_RoofR", ( 0.14, -0.27, z_r + 0.36), (0.34, 0.40, 0.055), M["yt_terracotta_tile"], bevel=0.010, rotation=(0, math.radians(26), 0), parent=vg)
    # Brick coastal chimney on left roof wing
    box_obj("YT_Chimney",    (-0.68, 0.18, z_r + 0.44), (0.18, 0.18, 0.36), M["yt_terracotta_tile"], bevel=0.010, parent=vg)
    box_obj("YT_ChimneyCap", (-0.68, 0.18, z_r + 0.63), (0.23, 0.23, 0.045), M["yt_cream_stucco"], bevel=0.008, parent=vg)

    # 4. Crisp Signboards (ALL via sign_box — razor-sharp, non-mirrored!)
    sign_box("Sign_YT_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.16, 0.07, 0.34), M["yt_main_sign"], M["brass_gold"], face_axis="y", parent=vg)
    sign_box("Sign_YT_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.44), (0.28, 0.08, 0.70), M["yt_vert_sign"], M["brass_gold"], face_axis="y", parent=vg)
    for bz in (H_g + 0.24, H_g + 0.66):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=vg)
    sign_box("Sign_YT_Cyan", (W / 2.0 + 0.34, -0.46, H_g + 0.74), (0.56, 0.072, 0.25), M["yt_cyan_sign"], M["brass_gold"], face_axis="y", parent=vg)
    for bz in (H_g + 0.66, H_g + 0.82):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=vg)
    sign_box("Sign_YT_Side", (W / 2.0 + 0.048, 0.14, H_g + 0.04), (0.07, 0.68, 0.26), M["yt_side_sign"], M["brass_gold"], face_axis="x", parent=vg)

    # 5. Complete 360° Back Elevation (Windows, Timber Door, Wine Barrel, AC Units & 张裕酒庄 Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"YT_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.03), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=vg)
        box_obj(f"YT_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.030, z_u - 0.15), (0.36, 0.055, 0.036), M["yt_sandstone"], bevel=0.006, parent=vg)
    box_obj("YT_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["wood_dark"], bevel=0.008, parent=vg)
    box_obj("YT_Back_DoorTrim", (0.0, D / 2.0 + 0.014, 0.35), (0.44, 0.03, 0.66), M["yt_sandstone"], bevel=0.006, parent=vg)
    sign_box("Sign_YT_Back", (0.24, D / 2.0 + 0.06, 0.80), (0.68, 0.065, 0.25), M["yt_back_sign"], M["brass_gold"], face_axis="y", parent=vg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"YT_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=vg)
        cyl_obj(f"YT_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=vg)

    # 6. Four Warm Harbour Lanterns (Anim_Lantern_0..3, strictly y_world >= -0.98!)
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=vg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.035), 0.044, 0.026, M["brass_gold"], vertices=10, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.102), (0.064, 0.064, 0.082), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.172), 0.034, 0.022, M["brass_gold"], vertices=10, parent=lg)

    return vg


# ---------------------------------------------------------------------------
# Yantai Street Features: Red-Tile Coastal Shelter (RIGHT), '烟台' Totem & Red Apple Trees
# ---------------------------------------------------------------------------
def build_yantai_street_features(root, M):
    fg = make_empty("Yantai_Street_Features", parent=root)

    # 1. Red-Tile Jiaodong Coastal Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    shg = make_empty("YT_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["yt_sandstone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        box_obj(f"Shelter_StoneCol_{px:.2f}", (px, -0.18, 0.44), (0.09, 0.12, 0.86), M["yt_cream_stucco"], bevel=0.010, parent=shg)
        box_obj(f"Shelter_ColBase_{px:.2f}",  (px, -0.18, 0.08), (0.12, 0.15, 0.14), M["granite_a"], bevel=0.008, parent=shg)
    # Pitched Jiaodong Terracotta Red-Tile Coastal Roof Canopy
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.92), (1.44, 0.38, 0.055), M["yt_terracotta_tile"], bevel=0.014, rotation=(math.radians(17), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.14, 0.92), (1.44, 0.38, 0.055), M["yt_terracotta_tile"], bevel=0.014, rotation=(math.radians(-17), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.02, 0.99), (1.46, 0.08, 0.055), M["yt_cream_stucco"], bevel=0.010, parent=shg)
    # Illuminated Transit Map Box facing Road B
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["yt_navy"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Warm coastal timber bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["yt_oak_barrel"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["yt_navy"], bevel=0.005, parent=shg)

    # 2. Yantai Coastal Rail Navy Emblem Totem ('烟台') at (-2.12, -0.94)
    mg = make_empty("YT_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["granite_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["yt_navy"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["yt_cream_stucco"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk at (3.56, -0.92) facing -Y (clear of right pedestrians!)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["yt_cream_stucco"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["yt_rail_blue"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Shandong Red Apple Orchard Trees (with bright red apples!) + Coastal Pine Tree
    build_yantai_apple_tree("Tree_Apple_Boulevard",  (-2.55, -3.35, 0.0), 0.96, M, fg, seed=5351)
    build_tree_generic("Tree_CoastalPine_BackPlaza", (-3.36, -0.15, 0.0), 0.98, M["tree_bark"], [M["pine_deep"], M["pine_mid"]], M, fg, seed=5352, style="pine")
    build_yantai_apple_tree("Tree_Apple_RightFront", ( 3.44, -3.32, 0.0), 0.80, M, fg, seed=5353)

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_yantai_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_yantai_textures()
    M = create_yantai_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=535, bush_accent_mat=M["sea_rose"])
    build_yantai_hill_lighthouse(root, M)
    build_penglai_pavilion(root, M)
    build_chaoyang_coastal_villa(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["yt_rail_blue"],
        portal_accent_mat=M["yt_rail_blue"],
        flower_mats=[M["sea_rose"], M["yt_cream_stucco"], M["yt_rail_blue"]],
        seed=536,
    )
    build_yantai_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["yt_navy"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Yantai Vehicles:
    #   - Bright Turquoise & Silver Yantai Taxi (烟台碧海蓝银出租车)
    #   - Burgundy Wine-Estate & Cream Coastal Van (张裕葡萄酒庄小巴)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["yt_taxi_turq"],     M["yt_taxi_silver"],  M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["yt_wine_burgundy"], M["yt_cream_stucco"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.02, 5.82), loc2=(1.60, 2.52, 4.65))

    setup_studio_and_export(
        root,
        city_slug="yantai",
        opts=opts,
        sky_top="#6cb0ec",
        sky_mid="#cde6f8",
        sky_bot="#f4efe5",
        ortho_scale=13.5,
        target_z=1.75,
    )


if __name__ == "__main__":
    build_yantai_diorama()
