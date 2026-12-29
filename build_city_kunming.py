"""Kunming (昆明) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Kunming Twin Towers / Spring City Eye (昆明双塔) — sleek twin crystalline turquoise-silver
                stepped glass skyscrapers (z = 0..5.42, Mat_PA_Glass & Mat_Bamboo_Glass) with chamfered
                diamond tops, mid-height skybridge & glowing cyan/magenta/gold vertical LED ridges
  - Back-Right: Jinma Biji Archway (金马碧鸡坊) — iconic vibrant Ming-dynasty painted timber ceremonial pailou
                archway (z = 0..3.05, y_max <= 2.45) with triple upturned turquoise-and-gold glazed roofs,
                vermilion columns on marble drum plinths, carved dougong bracket beams & glowing golden plaque
  - Front-Ctr:  Old Street Yunnan Crossing-the-Bridge Rice Noodle Courtyard (昆明老街过桥米线) — classic
                Kunming "One Seal" (一颗印) white-wall timber-lattice 2-story courtyard shop with grey upturned
                eaves, blooming flower boxes, outdoor rice-noodle tables (y >= -1.12), crisp Chinese signs
                (过桥米线 / 春城 / 鲜花饼 / 南屏街), complete 360° back courtyard & 4 warm crimson lanterns
  - Elevated:   Kunming Metro Spring-Teal Stripe Elevated Train + blooming Jacaranda & camellia viaduct planters
  - Street:     Spring-teal '春城' metro totem, floral-canopy bus shelter on RIGHT (3.44, 1.08), blooming
                lavender-purple Jacaranda (蓝花楹) trees, turquoise-and-silver Kunming taxi (Anim_Car_Taxi)
                & blossom-pink flower-market van (Anim_Car_KeiVan)

Outputs:
  models/kunming.blend, models/kunming.glb, models/kunming_preview.png
"""

from pathlib import Path
import math
import random
import sys

import bpy
import bmesh
import numpy as np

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
# Procedural Geometry Helpers: Chamfered Diamond Skyscraper & Upturned Ming Roof
# ---------------------------------------------------------------------------
def build_chamfered_prism(name, cx, cy, z0, z1, rx, ry, chamfer, mat, parent, z_top_slope=0.0):
    """Build an octagonal chamfered crystalline glass tower segment with optional diagonal diamond top."""
    # 8-vertex chamfered rectangle in CCW order
    c = chamfer
    pts = [
        (cx - rx + c, cy - ry),
        (cx + rx - c, cy - ry),
        (cx + rx,     cy - ry + c),
        (cx + rx,     cy + ry - c),
        (cx + rx - c, cy + ry),
        (cx - rx + c, cy + ry),
        (cx - rx,     cy + ry - c),
        (cx - rx,     cy - ry + c),
    ]
    bm = bmesh.new()
    v_bot = [bm.verts.new((x, y, z0)) for (x, y) in pts]
    v_top = []
    for (x, y) in pts:
        # Optional diamond crown slope rising toward +Y/-X back peak
        dz = z_top_slope * (((y - cy) / max(ry, 1e-4)) * 0.5 - ((x - cx) / max(rx, 1e-4)) * 0.25)
        v_top.append(bm.verts.new((x, y, z1 + dz)))
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(v_bot)))
    bm.faces.new(v_top)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([v_bot[i], v_bot[j], v_top[j], v_top[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_upturned_chinese_roof(name, location, width, depth, height, mat_roof, mat_ridge, parent, flare=0.14):
    """Build a crisp Ming-dynasty upturned hip-and-gable roof with dramatic flying eaves."""
    rg = make_empty(name, location=location, parent=parent)
    bm = bmesh.new()
    hw, hd = width * 0.5, depth * 0.5
    # 3 stacked profile rings with concave sweep & upturned corner tips!
    # Ring 0: outer upturned eave perimeter (corners lifted slightly for flying eave silhouette!)
    # Ring 1: mid concave slope
    # Ring 2: ridge crest
    def make_ring(rw, rd, z_mid, z_corner_lift):
        # 8 points around rectangle: 4 corners + 4 midpoints
        return [
            bm.verts.new((-rw, -rd, z_mid + z_corner_lift)),
            bm.verts.new((0.0, -rd, z_mid)),
            bm.verts.new(( rw, -rd, z_mid + z_corner_lift)),
            bm.verts.new(( rw, 0.0, z_mid)),
            bm.verts.new(( rw,  rd, z_mid + z_corner_lift)),
            bm.verts.new((0.0,  rd, z_mid)),
            bm.verts.new((-rw,  rd, z_mid + z_corner_lift)),
            bm.verts.new((-rw, 0.0, z_mid)),
        ]

    r0 = make_ring(hw + flare, hd + flare * 0.75, 0.0, flare * 0.65)
    r1 = make_ring(hw * 0.72,  hd * 0.68,        height * 0.42, flare * 0.12)
    r2 = make_ring(hw * 0.36,  hd * 0.14,        height, 0.0)
    bm.verts.ensure_lookup_table()
    # Bottom underside face
    bm.faces.new(list(reversed(r0)))
    # Lower slope & upper slope
    for ra, rb in ((r0, r1), (r1, r2)):
        for i in range(8):
            j = (i + 1) % 8
            bm.faces.new([ra[i], ra[j], rb[j], rb[i]])
    # Top ridge cap
    bm.faces.new(r2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_Tiles", bm, mat_roof, parent=rg, smooth=False)

    # Golden main roof ridge & ornamental chiwen dragon-tail finials
    ridge_w = width * 0.40
    box_obj(f"{name}_MainRidge", (0.0, 0.0, height + 0.024), (ridge_w, 0.052, 0.048), mat_ridge, bevel=0.008, parent=rg)
    for sx in (-1.0, 1.0):
        box_obj(f"{name}_Finial_{sx:.0f}", (sx * (ridge_w * 0.5 + 0.015), 0.0, height + 0.055), (0.045, 0.048, 0.085), mat_ridge, bevel=0.008, parent=rg)
        # Diagonal gilded hip ridges sweeping down to the 4 upturned flying corners
        for sy in (-1.0, 1.0):
            p_top = (sx * ridge_w * 0.45, sy * depth * 0.06, height + 0.015)
            p_mid = (sx * hw * 0.72, sy * hd * 0.68, height * 0.44)
            p_tip = (sx * (hw + flare), sy * (hd + flare * 0.75), flare * 0.68)
            tube_curve(f"{name}_HipRidge_{sx:.0f}_{sy:.0f}", [p_top, p_mid, p_tip], 0.016, mat_ridge, parent=rg, bevel_res=2)
    return rg


# ---------------------------------------------------------------------------
# Textures & Native CoreText Kunming Chinese Signboards
# ---------------------------------------------------------------------------
def generate_kunming_textures():
    textures = generate_common_textures(seed=871, sidewalk_tint=(0.84, 0.83, 0.80))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 过桥米线
    textures["km_main_sign"] = make_cjk_sign_image(
        "Tex_KM_Main_Sign",
        "过桥米线",
        bg_hex="#631b1c",
        fg_hex="#ffe68c",
        border_hex="#e6b640",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Vertical Projecting Sign (Mat_PA_Sign): 春城
    textures["km_vert_sign"] = make_cjk_sign_image(
        "Tex_KM_Vert_Sign",
        "春城",
        bg_hex="#0e6e64",
        fg_hex="#fff5cc",
        border_hex="#4ae0cf",
        width=192,
        height=448,
        vertical=True,
        font_style="serif",
    )
    # 3. Side Sign facing Road B (Mat_Neon_Pink): 鲜花饼
    textures["km_side_sign"] = make_cjk_sign_image(
        "Tex_KM_Side_Sign",
        "鲜花饼",
        bg_hex="#7c1d4c",
        fg_hex="#ffeef5",
        border_hex="#f284b6",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Cyan): 南屏街
    textures["km_back_sign"] = make_cjk_sign_image(
        "Tex_KM_Back_Sign",
        "南屏街",
        bg_hex="#183863",
        fg_hex="#fff2c4",
        border_hex="#56d8f2",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Jinma Biji Archway Imperial Golden Plaque: 金马碧鸡
    textures["km_arch_plaque"] = make_cjk_sign_image(
        "Tex_KM_Arch_Plaque",
        "金马碧鸡",
        bg_hex="#8a181c",
        fg_hex="#ffe166",
        border_hex="#f2c444",
        width=512,
        height=176,
        vertical=False,
        font_style="serif",
    )
    # 6. Kunming Metro Spring-Teal Emblem Totem (Mat_Metro_Logo): 春城
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_KM_Metro",
        "春城",
        bg_hex="#129c8e",
        fg_hex="#ffffff",
        border_hex="#d4fff8",
    )
    return textures


def create_kunming_materials(textures, night_mode=False):
    # Classic Yunnan plateau red-earth soil profile!
    M = create_base_materials(textures, soil_mid_hex="#c46644", soil_dark_hex="#633e34", night_mode=night_mode)
    em_sign = 2.4 if night_mode else 0.16

    # Crystalline turquoise-sapphire & silver-aqua glass for Kunming Twin Towers (replace in-place for exact GLB names!)
    bpy.data.materials.remove(M["pa_glass"], do_unlink=True)
    bpy.data.materials.remove(M["bamboo_glass"], do_unlink=True)
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#1f7a8c"),
        roughness=0.12,
        metallic=0.28,
        specular=0.86,
        coat=0.62,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#2e94a4"),
        roughness=0.13,
        metallic=0.24,
        specular=0.84,
        coat=0.58,
    )

    M.update({
        # Jinma Biji Ming-Dynasty Pailou Palette
        "km_vermilion": make_mat("Mat_KM_Vermilion", hex_col("#c22522"), roughness=0.40, coat=0.24),
        "km_marble": make_mat("Mat_KM_Marble", hex_col("#f2ede2"), roughness=0.52, specular=0.26),
        "km_turquoise_roof": make_mat("Mat_KM_Turquoise_Roof", hex_col("#1c9e92"), roughness=0.24, metallic=0.22, coat=0.52),
        "km_cobalt": make_mat("Mat_KM_Cobalt", hex_col("#1d4e8c"), roughness=0.42),
        "km_emerald": make_mat("Mat_KM_Emerald", hex_col("#1c7d5e"), roughness=0.42),
        "km_gold": make_mat("Mat_KM_Gold", hex_col("#ebb838"), roughness=0.26, metallic=0.74, specular=0.72),
        "km_arch_plaque": make_mat(
            "Mat_KM_Arch_Plaque",
            hex_col("#8a181c"),
            roughness=0.24,
            emission_strength=2.2 if night_mode else 0.24,
            image=textures["km_arch_plaque"],
            image_emission=True,
        ),

        # Old Street "One Seal" (一颗印) Courtyard Palette
        "km_plaster_white": make_mat("Mat_KM_Plaster_White", hex_col("#f6f2e8"), roughness=0.62, specular=0.16),
        "km_stone_grey": make_mat("Mat_KM_Stone_Grey", hex_col("#767d87"), roughness=0.70),
        "km_roof_slate": make_mat("Mat_KM_Roof_Slate", hex_col("#4b5563"), roughness=0.58, specular=0.24),
        "km_timber": make_mat("Mat_KM_Timber", hex_col("#5c321e"), roughness=0.58),
        "km_bowl_white": make_mat("Mat_KM_Bowl_White", hex_col("#faf8f2"), roughness=0.22, coat=0.40),
        "km_broth_gold": make_mat("Mat_KM_Broth_Gold", hex_col("#f0c248"), roughness=0.26),

        # Signage (exact WebGL emissive contract names!)
        "km_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#631b1c"), roughness=0.24, emission_strength=em_sign, image=textures["km_main_sign"], image_emission=True),
        "km_vert_sign": make_mat("Mat_PA_Sign", hex_col("#0e6e64"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["km_vert_sign"], image_emission=True),
        "km_side_sign": make_mat("Mat_Neon_Pink", hex_col("#7c1d4c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["km_side_sign"], image_emission=True),
        "km_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#183863"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["km_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#129c8e"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Kunming Metro & Signature Vehicles
        "km_metro_teal": make_mat("Mat_KM_Metro_Teal", hex_col("#15a89a"), roughness=0.24, metallic=0.18, coat=0.50),
        "km_taxi_turq": make_mat("Mat_KM_Taxi_Turq", hex_col("#18b8ac"), roughness=0.22, coat=0.58),
        "km_taxi_silver": make_mat("Mat_KM_Taxi_Silver", hex_col("#e4eaf0"), roughness=0.24, metallic=0.45, coat=0.52),
        "km_van_pink": make_mat("Mat_KM_Van_Pink", hex_col("#ed7ca8"), roughness=0.24, coat=0.54),
        "km_van_cream": make_mat("Mat_KM_Van_Cream", hex_col("#fbf4e6"), roughness=0.28, coat=0.46),

        # Kunming Beloved Spring Flora: Blooming Lavender-Purple Jacaranda (蓝花楹) & Camellia!
        "jacaranda_violet": make_mat("Mat_KM_Jacaranda_Violet", hex_col("#7b5ae0"), roughness=0.50),
        "jacaranda_lavender": make_mat("Mat_KM_Jacaranda_Lavender", hex_col("#9c7cf2"), roughness=0.48),
        "jacaranda_lilac": make_mat("Mat_KM_Jacaranda_Lilac", hex_col("#bca4fa"), roughness=0.48),
        "camellia_pink": make_mat("Mat_KM_Camellia_Pink", hex_col("#eb4d88"), roughness=0.46),
        "camellia_rose": make_mat("Mat_KM_Camellia_Rose", hex_col("#f785b0"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Kunming Twin Towers / Spring City Eye (昆明双塔)
# ---------------------------------------------------------------------------
def build_kunming_twin_towers(root, M):
    # Centered at (-2.36, 1.12, 0.0), podium 1.72 x 1.38 -> x in [-3.22, -1.50], y in [0.43, 1.81] <= 2.45!
    tg = make_empty("Landmark_Kunming_Twin_Towers", location=(-2.36, 1.12, 0.0), parent=root)

    # 1. Crystalline Spring-City Podium & Terraced Water Plaza (z = 0.0 .. 0.48)
    box_obj("KM_Podium_Base", (0.0, 0.0, 0.07), (1.74, 1.40, 0.14), M["km_marble"], bevel=0.020, parent=tg)
    box_obj("KM_Podium_Main", (0.0, 0.0, 0.28), (1.58, 1.24, 0.30), M["pa_steel"], bevel=0.020, parent=tg)
    box_obj("KM_Podium_GlF",  (0.0, -0.625, 0.27), (1.28, 0.03, 0.22), M["podium_glass"], bevel=0.005, parent=tg)
    box_obj("KM_Podium_GlB",  (0.0,  0.625, 0.27), (1.28, 0.03, 0.22), M["podium_glass"], bevel=0.005, parent=tg)
    box_obj("KM_Podium_Cap",  (0.0, 0.0, 0.45), (1.62, 1.28, 0.06), M["pa_steel"], bevel=0.012, parent=tg)
    # Turquoise reflecting spring-pool terrace accent in front
    box_obj("KM_Spring_Pool", (0.0, -0.65, 0.155), (0.96, 0.16, 0.025), M["km_metro_teal"], bevel=0.004, parent=tg)

    # 2. Twin Crystalline Stepped Turquoise-Silver Glass Skyscrapers!
    # Slight diagonal stagger (-0.43, +0.10) & (+0.43, -0.10) so BOTH towers separate cleanly from hero iso!
    tower_specs = [
        ("TowerA", -0.43,  0.10, 5.42, M["pa_glass"],     M["cbd_led_cyan"],    M["cbd_led_magenta"]),
        ("TowerB",  0.43, -0.10, 5.14, M["bamboo_glass"], M["cbd_led_magenta"], M["cbd_led_cyan"]),
    ]
    rng = random.Random(8710)

    for tag, tx, ty, top_z, glass_mat, led1, led2 in tower_specs:
        # Three crisp stepped crystalline diamond tiers!
        z_t1 = 2.65
        z_t2 = top_z - 1.15
        z_t3 = top_z - 0.32
        build_chamfered_prism(f"KM_{tag}_Low",  tx, ty, 0.46, z_t1, 0.36, 0.36, 0.11, glass_mat, tg, z_top_slope=0.0)
        build_chamfered_prism(f"KM_{tag}_Mid",  tx, ty, z_t1, z_t2, 0.31, 0.31, 0.10, glass_mat, tg, z_top_slope=0.0)
        build_chamfered_prism(f"KM_{tag}_Top",  tx, ty, z_t2, z_t3, 0.26, 0.26, 0.09, glass_mat, tg, z_top_slope=0.34)

        # Crisp silver-white stepped horizontal setback collar ledges
        for ci, (cz, cw) in enumerate(((1.55, 0.75), (z_t1, 0.74), (z_t2, 0.65))):
            box_obj(f"KM_{tag}_Collar_{ci}", (tx, ty, cz), (cw, cw, 0.055), M["pa_steel"], bevel=0.014, parent=tg)

        # Vertical structural silver fins & luminous Cyan/Magenta LED crystalline ridges!
        for fi, (ox, oy, z_hi) in enumerate((
            (-0.365, -0.20, z_t1), ( 0.365, -0.20, z_t1),
            (-0.20, -0.365, z_t1), ( 0.20, -0.365, z_t1),
            (-0.365,  0.20, z_t1), ( 0.365,  0.20, z_t1),
            (-0.20,  0.365, z_t1), ( 0.20,  0.365, z_t1),
        )):
            tube_curve(f"KM_{tag}_LowFin_{fi}", [(tx + ox, ty + oy, 0.48), (tx + ox, ty + oy, z_hi)], 0.015, M["pa_steel"], parent=tg, bevel_res=2)

        # Continuous luminous crystalline corner LED ridges rising all the way to the diamond crown!
        ridge_pts = [
            (-0.26, -0.26, led1),
            ( 0.26, -0.26, led2),
            ( 0.26,  0.26, led1),
            (-0.26,  0.26, led2),
        ]
        for ri, (rx, ry, rmat) in enumerate(ridge_pts):
            # Scale slightly outward per tier
            p0 = (tx + rx * 1.18, ty + ry * 1.18, 0.50)
            p1 = (tx + rx * 1.18, ty + ry * 1.18, z_t1)
            p2 = (tx + rx * 1.02, ty + ry * 1.02, z_t2)
            p3 = (tx + rx * 0.86, ty + ry * 0.86, z_t3 + (0.14 if ry > 0 else -0.10))
            tube_curve(f"KM_{tag}_LEDRidge_{ri}", [p0, p1, p2, p3], 0.015, rmat, parent=tg, bevel_res=2)

        # Glowing diamond-crown spire halo (sleek diagonal crown rim matching chamfered diamond roof!) & rooftop needle
        crown_ring = [
            (tx - 0.22, ty - 0.22, z_t3 - 0.09),
            (tx + 0.22, ty - 0.22, z_t3 - 0.15),
            (tx + 0.22, ty + 0.22, z_t3 + 0.09),
            (tx - 0.22, ty + 0.22, z_t3 + 0.15),
            (tx - 0.22, ty - 0.22, z_t3 - 0.09),
        ]
        tube_curve(f"KM_{tag}_CrownHalo", crown_ring, 0.016, M["cbd_led_gold"], parent=tg, bevel_res=2)
        cyl_obj(f"KM_{tag}_Spire", (tx, ty + 0.04, top_z - 0.02), 0.020, 0.48, M["pa_steel"], vertices=10, radius2=0.006, parent=tg)
        sphere_obj(f"KM_{tag}_Beacon", (tx, ty + 0.04, top_z + 0.22), 0.032, M["bamboo_crown"], subdivisions=2, parent=tg)

        # Warm glowing office window strips around all 4 facades of each tower!
        z_cur = 0.74
        row = 0
        while z_cur < z_t3 - 0.22:
            half = 0.364 if z_cur < z_t1 else (0.314 if z_cur < z_t2 else 0.264)
            span = half * 0.62
            for ftag, fixed, is_y in (("-y", -half, True), ("+y", half, True), ("-x", -half, False), ("+x", half, False)):
                if rng.random() < 0.64:
                    wmat = M["window_lit_warm"] if (row % 2 == 0) else M["window_lit_soft"]
                    if is_y:
                        box_obj(f"KM_{tag}_W_{ftag}_{row}", (tx, ty + fixed, z_cur), (span, 0.010, 0.062), wmat, bevel=0.002, parent=tg)
                    else:
                        box_obj(f"KM_{tag}_W_{ftag}_{row}", (tx + fixed, ty, z_cur), (0.010, span, 0.062), wmat, bevel=0.002, parent=tg)
            z_cur += 0.24
            row += 1

    # 3. Sleek Skybridge Linking the Twin Towers at z = 2.65!
    box_obj("KM_Skybridge_Frame", (0.0, 0.0, 2.65), (0.76, 0.26, 0.22), M["pa_steel"], bevel=0.014, rotation=(0, 0, math.radians(-13)), parent=tg)
    box_obj("KM_Skybridge_Glass", (0.0, 0.0, 2.65), (0.72, 0.28, 0.14), M["bamboo_crown"], bevel=0.006, rotation=(0, 0, math.radians(-13)), parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Landmark #2: Jinma Biji Archway (金马碧鸡坊 — Ming Ceremonial Painted Pailou)
# ---------------------------------------------------------------------------
def build_jinma_biji_archway(root, M):
    # Centered at (0.26, 1.48, 0.0), plaza 1.64 x 1.32 -> y_max = 2.14 <= 2.45!
    ag = make_empty("Landmark_Jinma_Biji_Archway", location=(0.26, 1.48, 0.0), parent=root)

    # 1. White-Marble Ceremonial Terrace Plaza & Carved Balustrades (z = 0.0 .. 0.18)
    box_obj("JMBJ_Plaza_Base", (0.0, 0.0, 0.065), (1.64, 1.30, 0.13), M["km_marble"], bevel=0.018, parent=ag)
    box_obj("JMBJ_Plaza_Step", (0.0, 0.0, 0.145), (1.46, 1.12, 0.05), M["km_marble"], bevel=0.012, parent=ag)
    # Front & back ceremonial steps
    for sy in (-0.64, 0.64):
        box_obj(f"JMBJ_Approach_{sy:.2f}", (0.0, sy, 0.055), (0.58, 0.14, 0.11), M["km_marble"], bevel=0.010, parent=ag)
    # Corner marble balustrade posts around the ceremonial square
    for cx in (-0.74, 0.74):
        for cy in (-0.58, 0.58):
            box_obj(f"JMBJ_CornerPost_{cx:.2f}_{cy:.2f}", (cx, cy, 0.24), (0.075, 0.075, 0.22), M["km_marble"], bevel=0.008, parent=ag)
            sphere_obj(f"JMBJ_CornerOrb_{cx:.2f}_{cy:.2f}", (cx, cy, 0.37), 0.042, M["km_marble"], subdivisions=2, parent=ag)
    for cx in (-0.74, 0.74):
        box_obj(f"JMBJ_RailSide_{cx:.2f}", (cx, 0.0, 0.22), (0.042, 1.12, 0.085), M["km_marble"], bevel=0.006, parent=ag)

    # 2. Four Tall Vermilion Lacquer Timber Columns on Carved White-Marble Drum Plinths (抱鼓石)
    # Central bay width = 0.64 (x = ±0.32), outer side bays to x = ±0.68!
    col_specs = [
        ("OuterL", -0.68, 1.54),
        ("InnerL", -0.32, 2.18),
        ("InnerR",  0.32, 2.18),
        ("OuterR",  0.68, 1.54),
    ]
    z_plinth = 0.17
    for cname, cx, ch in col_specs:
        # Carved marble plinth drum + front/back stone brace blocks (抱鼓石)
        box_obj(f"JMBJ_Base_{cname}", (cx, 0.0, z_plinth + 0.10), (0.16, 0.34, 0.20), M["km_marble"], bevel=0.014, parent=ag)
        for sy in (-0.18, 0.18):
            cyl_obj(f"JMBJ_Drum_{cname}_{sy:.2f}", (cx, sy, z_plinth + 0.12), 0.075, 0.075, M["km_marble"], vertices=14, rotation=(0, math.radians(90), 0), parent=ag)
        # Tall vermilion timber column
        cyl_obj(f"JMBJ_Col_{cname}", (cx, 0.0, z_plinth + 0.18 + ch * 0.5), 0.056, ch, M["km_vermilion"], vertices=16, parent=ag)
        # Gilded collar rings
        cyl_obj(f"JMBJ_RingBot_{cname}", (cx, 0.0, z_plinth + 0.22), 0.066, 0.036, M["km_gold"], vertices=14, parent=ag)
        cyl_obj(f"JMBJ_RingTop_{cname}", (cx, 0.0, z_plinth + 0.12 + ch), 0.068, 0.040, M["km_gold"], vertices=14, parent=ag)

    # 3. Painted Ming-Dynasty Lintels & Carved Dougong Bracket Friezes (Emerald, Cobalt & Gold!)
    # Central Bay Beams (between x = -0.32 and +0.32)
    box_obj("JMBJ_MidBeam_Low",  (0.0, 0.0, 1.48), (0.72, 0.12, 0.11), M["km_vermilion"], bevel=0.010, parent=ag)
    box_obj("JMBJ_MidFrieze_1",  (0.0, 0.0, 1.60), (0.68, 0.10, 0.12), M["km_cobalt"], bevel=0.008, parent=ag)
    box_obj("JMBJ_MidBeam_Mid",  (0.0, 0.0, 1.72), (0.76, 0.13, 0.10), M["km_emerald"], bevel=0.010, parent=ag)
    box_obj("JMBJ_MidDougong",   (0.0, 0.0, 2.02), (0.84, 0.24, 0.14), M["km_cobalt"], bevel=0.010, parent=ag)
    # Individual gilded dougong bracket teeth along front & back of central eave!
    for di in range(7):
        dx = -0.33 + di * 0.11
        box_obj(f"JMBJ_BracketF_{di}", (dx, -0.13, 2.04), (0.048, 0.09, 0.09), M["km_gold"], bevel=0.006, parent=ag)
        box_obj(f"JMBJ_BracketB_{di}", (dx,  0.13, 2.04), (0.048, 0.09, 0.09), M["km_gold"], bevel=0.006, parent=ag)

    # Glowing Golden Ceremonial Plaque centered cleanly below central eave (金马碧鸡)!
    sign_box("JMBJ_Imperial_Plaque", (0.0, -0.04, 1.82), (0.62, 0.08, 0.24), M["km_arch_plaque"], M["km_gold"], face_axis="y", parent=ag)

    # Left & Right Side Bay Beams & Dougong Brackets
    for side_tag, sx in (("L", -0.50), ("R", 0.50)):
        box_obj(f"JMBJ_SideBeam_{side_tag}", (sx, 0.0, 1.24), (0.42, 0.11, 0.09), M["km_vermilion"], bevel=0.008, parent=ag)
        box_obj(f"JMBJ_SideFrieze_{side_tag}", (sx, 0.0, 1.36), (0.38, 0.095, 0.11), M["km_emerald"], bevel=0.008, parent=ag)
        box_obj(f"JMBJ_SideDougong_{side_tag}", (sx, 0.0, 1.54), (0.48, 0.20, 0.12), M["km_cobalt"], bevel=0.008, parent=ag)
        for di, dx in enumerate((-0.14, 0.0, 0.14)):
            box_obj(f"JMBJ_SideBrkF_{side_tag}_{di}", (sx + dx, -0.11, 1.56), (0.044, 0.075, 0.075), M["km_gold"], bevel=0.005, parent=ag)
            box_obj(f"JMBJ_SideBrkB_{side_tag}_{di}", (sx + dx,  0.11, 1.56), (0.044, 0.075, 0.075), M["km_gold"], bevel=0.005, parent=ag)

    # 4. Triple Upturned Turquoise-and-Gold Glazed Tile Roofs!
    # Lower flanking left & right upturned roofs (z = 1.60 .. 2.08)
    build_upturned_chinese_roof("JMBJ_Roof_Left",  (-0.56, 0.0, 1.60), 0.56, 0.44, 0.36, M["km_turquoise_roof"], M["km_gold"], ag, flare=0.11)
    build_upturned_chinese_roof("JMBJ_Roof_Right", ( 0.56, 0.0, 1.60), 0.56, 0.44, 0.36, M["km_turquoise_roof"], M["km_gold"], ag, flare=0.11)
    # Tall central double-eave upturned turquoise-and-gold ceremonial roof (z = 2.12 .. 3.05)!
    build_upturned_chinese_roof("JMBJ_Roof_CenterLow", (0.0, 0.0, 2.12), 0.96, 0.56, 0.36, M["km_turquoise_roof"], M["km_gold"], ag, flare=0.15)
    box_obj("JMBJ_UpperDrum", (0.0, 0.0, 2.46), (0.64, 0.30, 0.18), M["km_vermilion"], bevel=0.010, parent=ag)
    box_obj("JMBJ_UpperGlow", (0.0, 0.0, 2.46), (0.48, 0.32, 0.09), M["window_lit_warm"], bevel=0.005, parent=ag)
    build_upturned_chinese_roof("JMBJ_Roof_CenterTop", (0.0, 0.0, 2.54), 0.80, 0.48, 0.44, M["km_turquoise_roof"], M["km_gold"], ag, flare=0.14)

    # Pair of warm crimson ceremonial court lanterns flanking the main arch
    for idx, lx in enumerate((-0.24, 0.24)):
        cyl_obj(f"JMBJ_LantCord_{idx}", (lx, -0.06, 1.40), 0.007, 0.08, M["km_gold"], vertices=6, parent=ag)
        sphere_obj(f"JMBJ_LantBody_{idx}", (lx, -0.06, 1.31), (0.056, 0.056, 0.072), M["lantern_red"], subdivisions=2, parent=ag)

    return ag


# ---------------------------------------------------------------------------
# Hero Street Building: Old Street Yunnan Rice Noodle Courtyard (昆明老街过桥米线 — 一颗印)
# ---------------------------------------------------------------------------
def build_old_street_noodle_courtyard(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.12, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # All eaves, lanterns & noodle tables strictly inside y >= -1.12!
    cg = make_empty("Hero_Kunming_OldStreet", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.12, 1.08
    H_g, H_u = 0.76, 0.86

    # 1. Ground Floor: Carved Grey-Stone Plinth + Warm Timber-Lattice Rice-Noodle & Flower-Pastry Shopfront
    box_obj("KM_Shop_Plinth", (0.0, 0.0, 0.06), (W + 0.04, D + 0.04, 0.12), M["km_stone_grey"], bevel=0.012, parent=cg)
    box_obj("KM_Shop_Core",   (0.0, 0.06, H_g / 2.0 + 0.02), (W - 0.08, D - 0.12, H_g - 0.04), M["km_plaster_white"], bevel=0.016, parent=cg)

    # Classic Yunnan timber arcade columns along front
    for idx, px in enumerate((-0.96, -0.34, 0.34, 0.96)):
        cyl_obj(f"KM_ShopCol_{idx}", (px, -D / 2.0 + 0.06, H_g / 2.0 + 0.02), 0.048, H_g - 0.04, M["km_timber"], vertices=12, parent=cg)
        box_obj(f"KM_ShopColBase_{idx}", (px, -D / 2.0 + 0.06, 0.08), (0.14, 0.14, 0.12), M["km_stone_grey"], bevel=0.010, parent=cg)

    # Warm glowing ground rice-noodle kitchen & wooden lattice sliding doors
    box_obj("KM_ShopWinL", (-0.64, -D / 2.0 + 0.12, 0.40), (0.56, 0.04, 0.50), M["shop_interior"], bevel=0.008, parent=cg)
    box_obj("KM_ShopWinR", ( 0.64, -D / 2.0 + 0.12, 0.40), (0.56, 0.04, 0.50), M["podium_glass"], bevel=0.008, parent=cg)
    box_obj("KM_ShopDoor", ( 0.00, -D / 2.0 + 0.11, 0.36), (0.44, 0.045, 0.60), M["km_timber"], bevel=0.008, parent=cg)
    box_obj("KM_ShopDoorGl", (0.00, -D / 2.0 + 0.095, 0.41), (0.32, 0.025, 0.44), M["shop_interior"], bevel=0.004, parent=cg)
    # Carved wooden lattice mullions across front shop windows
    for wx in (-0.64, 0.64):
        box_obj(f"KM_ShopLatV_{wx:.2f}", (wx, -D / 2.0 + 0.10, 0.40), (0.022, 0.018, 0.50), M["km_timber"], bevel=0.003, parent=cg)
        box_obj(f"KM_ShopLatH_{wx:.2f}", (wx, -D / 2.0 + 0.10, 0.44), (0.56, 0.018, 0.022), M["km_timber"], bevel=0.003, parent=cg)

    # Ground-floor projecting grey-slate Yunnan tiled rain-eave (outer edge y_local = -0.74 -> y_world = -0.96 >= -1.12!)
    box_obj("KM_Lower_Eave", (0.0, -D / 2.0 - 0.08, H_g - 0.02), (W + 0.14, 0.28, 0.048), M["km_roof_slate"], bevel=0.010, rotation=(math.radians(16), 0, 0), parent=cg)

    # Outdoor Yunnan Crossing-the-Bridge Rice Noodle Tables (y_local = -0.70 -> y_world = -0.92 >= -1.12!)
    for idx, tx in enumerate((-0.66, 0.40)):
        ty = -D / 2.0 - 0.16
        box_obj(f"KM_TableTop_{idx}", (tx, ty, 0.195), (0.20, 0.18, 0.024), M["km_timber"], bevel=0.006, parent=cg)
        for lx in (-0.07, 0.07):
            for ly in (-0.06, 0.06):
                box_obj(f"KM_TableLeg_{idx}_{lx:.2f}_{ly:.2f}", (tx + lx, ty + ly, 0.095), (0.020, 0.020, 0.18), M["km_timber"], bevel=0.003, parent=cg)
        # Signature steaming white porcelain Crossing-the-Bridge Rice Noodle Bowl (过桥米线大碗)!
        cyl_obj(f"KM_Bowl_{idx}", (tx - 0.025, ty, 0.226), 0.038, 0.036, M["km_bowl_white"], vertices=14, radius2=0.048, parent=cg)
        cyl_obj(f"KM_Broth_{idx}", (tx - 0.025, ty, 0.240), 0.042, 0.010, M["km_broth_gold"], vertices=14, parent=cg)
        cyl_obj(f"KM_SideDish_{idx}", (tx + 0.048, ty + 0.02, 0.218), 0.024, 0.018, M["km_bowl_white"], vertices=12, parent=cg)
        for dx in (-0.145, 0.145):
            box_obj(f"KM_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), (0.078, 0.078, 0.11), M["km_timber"], bevel=0.008, parent=cg)

    # 2. Upper Floor: Classic Kunming "One Seal" (一颗印) Whitewashed Walls + Carved Timber Veranda & Flower Boxes!
    z_u = H_g + H_u / 2.0
    box_obj("KM_Upper_Core", (0.0, 0.02, z_u), (W, D - 0.04, H_u), M["km_plaster_white"], bevel=0.020, parent=cg)
    # Recessed dark-timber gallery bay across the front upper facade
    box_obj("KM_Upper_TimberBay", (0.0, -D / 2.0 + 0.06, z_u), (W - 0.26, 0.12, H_u - 0.06), M["km_timber"], bevel=0.012, parent=cg)

    for bi, bx in enumerate((-0.62, 0.0, 0.62)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"KM_UpWin_{bi}", (bx, -D / 2.0 - 0.004, z_u + 0.06), (0.44, 0.032, 0.44), M["km_timber"], bevel=0.006, parent=cg)
        box_obj(f"KM_UpGl_{bi}",  (bx, -D / 2.0 - 0.012, z_u + 0.06), (0.36, 0.020, 0.36), wmat, bevel=0.004, parent=cg)
        # Traditional Yunnan wooden diamond/cross lattice muntins
        box_obj(f"KM_LatV_{bi}", (bx, -D / 2.0 - 0.020, z_u + 0.06), (0.020, 0.014, 0.36), M["km_timber"], bevel=0.002, parent=cg)
        box_obj(f"KM_LatH_{bi}", (bx, -D / 2.0 - 0.020, z_u + 0.06), (0.36, 0.014, 0.020), M["km_timber"], bevel=0.002, parent=cg)
        # Overflowing Spring-City Flower Boxes along the 2nd-story veranda (cleanly above main fascia sign!)
        box_obj(f"KM_FlowerBox_{bi}", (bx, -D / 2.0 - 0.055, H_g + 0.24), (0.42, 0.10, 0.08), M["km_timber"], bevel=0.008, parent=cg)
        for fi, fx in enumerate((-0.14, -0.05, 0.05, 0.14)):
            fmat = M["camellia_pink"] if (bi + fi) % 2 == 0 else M["jacaranda_lavender"]
            sphere_obj(f"KM_BoxBloom_{bi}_{fi}", (bx + fx, -D / 2.0 - 0.065, H_g + 0.31), (0.048, 0.044, 0.042), fmat, subdivisions=2, parent=cg)

    # Side-right "One Seal" stepped whitewashed gable wall & timber lattice windows facing Road B
    box_obj("KM_SideWin_U", (W / 2.0 + 0.008, 0.04, z_u + 0.04), (0.034, 0.42, 0.42), M["km_timber"], bevel=0.008, parent=cg)
    box_obj("KM_SideGl_U",  (W / 2.0 + 0.018, 0.04, z_u + 0.04), (0.020, 0.34, 0.34), M["window_lit_warm"], bevel=0.004, parent=cg)
    box_obj("KM_SideWin_G", (W / 2.0 + 0.008, 0.06, 0.40), (0.034, 0.44, 0.44), M["podium_glass"], bevel=0.008, parent=cg)

    # 3. Classic Kunming "One Seal" Raised End Gables + Upturned Grey-Slate Tiled Roof (z = 1.62 .. 2.18)!
    z_r = H_g + H_u
    # Iconic raised whitewashed end firewall gables (一颗印山墙) framing the tiled roof!
    for sx in (-1.0, 1.0):
        box_obj(f"KM_GableWall_{sx:.0f}", (sx * (W * 0.5 - 0.05), 0.02, z_r + 0.14), (0.12, D + 0.04, 0.32), M["km_plaster_white"], bevel=0.012, parent=cg)
        box_obj(f"KM_GableCap_{sx:.0f}",  (sx * (W * 0.5 - 0.05), 0.02, z_r + 0.31), (0.16, D + 0.10, 0.055), M["km_roof_slate"], bevel=0.010, parent=cg)
    # Main upturned grey-slate Yunnan tiled roof between the whitewashed gable walls
    build_upturned_chinese_roof("KM_OldStreet_Roof", (0.0, 0.02, z_r + 0.02), W - 0.14, D + 0.06, 0.48, M["km_roof_slate"], M["km_stone_grey"], cg, flare=0.12)

    # 4. Crisp CoreText Chinese Signboards (sign_box — proudly mounted on front eave, 100% unobstructed!)
    sign_box("Sign_KM_Main", (0.0, -D / 2.0 - 0.18, H_g + 0.05), (1.18, 0.065, 0.30), M["km_main_sign"], M["km_gold"], face_axis="y", parent=cg)
    sign_box("Sign_KM_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.42), (0.28, 0.08, 0.68), M["km_vert_sign"], M["km_gold"], face_axis="y", parent=cg)
    for bz in (H_g + 0.22, H_g + 0.62):
        box_obj(f"Sign_VertBrk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["km_timber"], bevel=0.005, parent=cg)
    sign_box("Sign_KM_Side", (W / 2.0 + 0.045, 0.06, H_g + 0.02), (0.07, 0.64, 0.26), M["km_side_sign"], M["km_gold"], face_axis="x", parent=cg)

    # 5. Complete 360° Back Courtyard Elevation (Timber Windows, Wooden Gate, AC Units & 南屏街 Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"KM_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.008, z_u + 0.04), (0.32, 0.036, 0.36), M["km_timber"], bevel=0.008, parent=cg)
        box_obj(f"KM_BackGl_{bx:.2f}",  (bx, D / 2.0 + 0.018, z_u + 0.04), (0.24, 0.022, 0.28), M["window_lit_soft"], bevel=0.004, parent=cg)
    box_obj("KM_BackDoorFrame", (0.0, D / 2.0 + 0.014, 0.36), (0.44, 0.045, 0.62), M["km_stone_grey"], bevel=0.008, parent=cg)
    box_obj("KM_BackDoor",      (0.0, D / 2.0 + 0.026, 0.34), (0.34, 0.04, 0.54), M["km_timber"], bevel=0.008, parent=cg)
    sign_box("Sign_KM_Back", (0.30, D / 2.0 + 0.06, 0.78), (0.62, 0.065, 0.24), M["km_back_sign"], M["km_gold"], face_axis="y", parent=cg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"KM_BackAC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=cg)
        cyl_obj(f"KM_BackACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=cg)

    # 6. Four Warm Crimson Yunnan Courtyard Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.18, H_g - 0.06), parent=cg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["km_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["km_gold"], vertices=10, parent=lg)

    return cg


# ---------------------------------------------------------------------------
# Kunming Street Features: Right Floral-Canopy Shelter, Spring-Teal Totem & Jacaranda Trees
# ---------------------------------------------------------------------------
def build_kunming_street_features(root, M):
    fg = make_empty("Kunming_Street_Features", parent=root)

    # 1. Floral-Canopy Spring City Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    shg = make_empty("KM_Floral_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["km_marble"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["km_metro_teal"], vertices=12, parent=shg)
    # Sculpted curved floral-petal overhanging teal canopy with blooming blossom trim!
    box_obj("Shelter_CanopyMain", (0.0, -0.01, 0.89), (1.42, 0.62, 0.055), M["km_metro_teal"], bevel=0.018, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_PetalTrim",  (0.0,  0.27, 0.88), (1.44, 0.06, 0.068), M["camellia_pink"], bevel=0.014, parent=shg)
    # Blossom accents nestled along the canopy crest
    for bi, bx in enumerate((-0.48, -0.16, 0.16, 0.48)):
        fmat = M["jacaranda_lavender"] if bi % 2 == 0 else M["camellia_rose"]
        sphere_obj(f"Shelter_CanopyFlower_{bi}", (bx, 0.25, 0.94), (0.065, 0.055, 0.045), fmat, subdivisions=2, parent=shg)
    # Illuminated Transit Map Box
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["km_metro_teal"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Warm timber bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["km_timber"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["km_metro_teal"], bevel=0.005, parent=shg)

    # 2. Kunming Metro Spring-Teal '春城' Emblem Totem at (-2.12, -0.94)
    mg = make_empty("KM_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["km_metro_teal"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["km_marble"], face_axis="y", parent=mg)

    # 3. Kunming Flower-Tea & Drink Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["km_plaster_white"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["km_metro_teal"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute", (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blooming Lavender-Purple Jacaranda (蓝花楹) Trees — Kunming's beloved spring signature!
    jac_canopy = [M["jacaranda_lavender"], M["jacaranda_violet"], M["jacaranda_lilac"]]
    build_tree_generic("Tree_Jacaranda_Boulevard",  (-2.55, -3.35, 0.0), 0.98, M["tree_bark"], jac_canopy, M, fg, bloom_mat=M["jacaranda_lilac"], seed=8711, style="round")
    build_tree_generic("Tree_Jacaranda_LeftPlaza",  (-3.36, -0.18, 0.0), 0.94, M["tree_bark"], jac_canopy, M, fg, bloom_mat=M["jacaranda_lilac"], seed=8712, style="round")
    build_tree_generic("Tree_Jacaranda_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], jac_canopy, M, fg, bloom_mat=M["jacaranda_lilac"], seed=8713, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_kunming_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_kunming_textures()
    M = create_kunming_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=871, bush_accent_mat=M["jacaranda_lavender"])
    build_kunming_twin_towers(root, M)
    build_jinma_biji_archway(root, M)
    build_old_street_noodle_courtyard(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["km_metro_teal"],
        portal_accent_mat=M["km_metro_teal"],
        flower_mats=[M["jacaranda_lavender"], M["camellia_pink"], M["jacaranda_lilac"]],
        seed=872,
    )
    build_kunming_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["km_metro_teal"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Kunming Vehicles:
    #   - Vibrant Turquoise & Silver Kunming Taxi (昆明蓝绿出租车)
    #   - Blossom-Pink & Cream Dounan Flower-Market Van (斗南鲜花运输车)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["km_taxi_turq"], M["km_taxi_silver"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["km_van_pink"],  M["km_van_cream"],   M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    # Clouds well clear of Kunming Twin Towers (-2.36, 1.12, z=5.42) & Jinma Biji Archway (0.26, 1.48, z=3.05)!
    build_standard_clouds(root, M, loc1=(-4.12, 2.02, 5.65), loc2=(1.68, 2.55, 4.35))

    setup_studio_and_export(
        root,
        city_slug="kunming",
        opts=opts,
        sky_top="#66b0ee",
        sky_mid="#cbe8fb",
        sky_bot="#f4f1ea",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_kunming_diorama()
