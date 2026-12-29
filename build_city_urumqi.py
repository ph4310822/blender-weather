"""Urumqi (乌鲁木齐) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Xinjiang International Grand Bazaar Silk Road Sightseeing Tower (新疆国际大巴扎观光塔) —
                unmistakable warm sandstone-ochre Islamic minaret-style octagonal tower (z = 0..5.48) banded with
                vivid turquoise & cobalt ceramic tile rings, corbelled balcony, arched panoramic observation gallery
                (Mat_PA_Glass), gleaming ribbed golden dome & crescent spire (Mat_CBD_LED_Gold)
  - Back-Right: Hongshan Red-Mountain Pagoda (乌鲁木齐红山宝塔) — iconic 9-story Qing-dynasty deep brick-red
                octagonal pagoda (z = 0..3.30, y_max <= 2.45) perched dramatically atop a sculpted rust-red
                sandstone Hongshan crag with cliff stairs & turquoise pavilion terrace
  - Front-Ctr:  Grand Bazaar Xinjiang Uyghur Bakehouse & Tea House (大巴扎烤包子羊肉串西域铺) — warm sandstone-ochre
                & turquoise Islamic pointed-arch facade with gleaming golden rooftop mini-dome, carved geometric
                fretwork, colorful Silk Road carpet awning (y >= -1.12), naan/skewer seating, crisp Chinese signs
                (大巴扎 / 烤包子 / 乌鲁木齐 / 手抓饭 / 西域茶馆), 360° back detail & 4 swaying ornate lanterns
  - Elevated:   Urumqi Metro turquoise-and-gold stripe elevated train + pomegranate-red & marigold viaduct planters
  - Street:     Turquoise '乌轨' metro totem, Islamic-arch turquoise-and-sandstone bus shelter on RIGHT sidewalk
                (3.44, 1.08), tall slender Xinjiang golden-autumn Poplar (白杨/胡杨) trees, bright mint-green &
                white Urumqi taxi (Anim_Car_Taxi), and warm terracotta Silk Road mini-van (Anim_Car_KeiVan)

Outputs:
  models/urumqi.blend, models/urumqi.glb, models/urumqi_preview.png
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
    box_obj,
    sign_box,
    cyl_obj,
    sphere_obj,
    tube_curve,
    make_cjk_sign_image,
    make_metro_logo_image,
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
# Procedural Textures & Native CoreText Urumqi Signage
# ---------------------------------------------------------------------------
def generate_urumqi_textures():
    textures = generate_common_textures(seed=991, sidewalk_tint=(0.84, 0.80, 0.74))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 大巴扎
    textures["urq_main_sign"] = make_cjk_sign_image(
        "Tex_URQ_Main_Sign",
        "大巴扎",
        bg_hex="#0f5c63",
        fg_hex="#ffe27a",
        border_hex="#f0b63a",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 烤包子
    textures["urq_vert_sign"] = make_cjk_sign_image(
        "Tex_URQ_Vert_Sign",
        "烤包子",
        bg_hex="#9c2c1c",
        fg_hex="#ffe88a",
        border_hex="#f0ae3a",
        width=192,
        height=480,
        vertical=True,
        font_style="sans",
    )
    # 3. Upper Projecting Sign (Mat_Neon_Cyan): 乌鲁木齐
    textures["urq_cyan_sign"] = make_cjk_sign_image(
        "Tex_URQ_Cyan_Sign",
        "乌鲁木齐",
        bg_hex="#13326b",
        fg_hex="#70f5ec",
        border_hex="#20c7ba",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 手抓饭
    textures["urq_side_sign"] = make_cjk_sign_image(
        "Tex_URQ_Side_Sign",
        "手抓饭",
        bg_hex="#8f1e45",
        fg_hex="#fff0c8",
        border_hex="#f2a246",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 西域茶馆
    textures["urq_back_sign"] = make_cjk_sign_image(
        "Tex_URQ_Back_Sign",
        "西域茶馆",
        bg_hex="#341e66",
        fg_hex="#ffebb0",
        border_hex="#d99a38",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Urumqi Metro Turquoise Emblem Totem (Mat_Metro_Logo): 乌轨
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_URQ_Metro",
        "乌轨",
        bg_hex="#149e9c",
        fg_hex="#ffffff",
        border_hex="#f2c44e",
    )
    return textures


def create_urumqi_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c47a3e", soil_dark_hex="#694b3a", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.18

    # Refine contract glass materials in-place (remove base datablock first to avoid .001 suffix!)
    bpy.data.materials.remove(M["pa_glass"])
    bpy.data.materials.remove(M["bamboo_glass"])
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#1f5a78"),
        roughness=0.14,
        metallic=0.25,
        specular=0.82,
        coat=0.55,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#1c6e80"),
        roughness=0.14,
        metallic=0.22,
        specular=0.80,
        coat=0.52,
    )

    M.update({
        # Silk Road Sandstone, Ochre & Islamic Glazed Ceramics
        "sandstone_main": make_mat("Mat_URQ_Sandstone", hex_col("#d9a25f"), roughness=0.72, specular=0.18),
        "sandstone_light": make_mat("Mat_URQ_Sandstone_Light", hex_col("#ecd09d"), roughness=0.68, specular=0.20),
        "sandstone_dark": make_mat("Mat_URQ_Sandstone_Dark", hex_col("#b5763c"), roughness=0.76, specular=0.16),
        "tile_turquoise": make_mat("Mat_URQ_Turquoise", hex_col("#149e9c"), roughness=0.28, metallic=0.12, coat=0.45),
        "tile_cobalt": make_mat("Mat_URQ_Cobalt", hex_col("#1d4e9e"), roughness=0.28, metallic=0.12, coat=0.45),
        "brass_gold": make_mat("Mat_URQ_Brass_Gold", hex_col("#e0ae38"), roughness=0.26, metallic=0.78, specular=0.72),

        # Hongshan Red Sandstone Crag & Qing Brick-Red Pagoda
        "hongshan_rock_a": make_mat("Mat_URQ_Hongshan_A", hex_col("#a8412b"), roughness=0.84, specular=0.14),
        "hongshan_rock_b": make_mat("Mat_URQ_Hongshan_B", hex_col("#c7593a"), roughness=0.82, specular=0.14),
        "hongshan_rock_c": make_mat("Mat_URQ_Hongshan_C", hex_col("#7d2e20"), roughness=0.86, specular=0.12),
        "pagoda_brick_red": make_mat("Mat_URQ_Pagoda_Red", hex_col("#9c281f"), roughness=0.66, specular=0.20),
        "pagoda_eave_slate": make_mat("Mat_URQ_Pagoda_Eave", hex_col("#4b4542"), roughness=0.64, specular=0.22),

        # Grand Bazaar Carpet Awning & Culinary Accents
        "carpet_crimson": make_mat("Mat_URQ_Carpet_Crimson", hex_col("#b8242c"), roughness=0.62),
        "carpet_gold": make_mat("Mat_URQ_Carpet_Gold", hex_col("#e8af38"), roughness=0.58),
        "naan_crust": make_mat("Mat_URQ_Naan", hex_col("#dfa048"), roughness=0.56),
        "tea_copper": make_mat("Mat_URQ_Copper", hex_col("#bd6c30"), roughness=0.30, metallic=0.72),

        # Signage (exact WebGL emissive contract names)
        "urq_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#0f5c63"), roughness=0.24, emission_strength=em_sign, image=textures["urq_main_sign"], image_emission=True),
        "urq_vert_sign": make_mat("Mat_PA_Sign", hex_col("#9c2c1c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["urq_vert_sign"], image_emission=True),
        "urq_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#13326b"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["urq_cyan_sign"], image_emission=True),
        "urq_side_sign": make_mat("Mat_Neon_Pink", hex_col("#8f1e45"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["urq_side_sign"], image_emission=True),
        "urq_back_sign": make_mat("Mat_Neon_Purple", hex_col("#341e66"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["urq_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#149e9c"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Urumqi Transit & Vehicles
        "urq_metro_teal": make_mat("Mat_URQ_Metro_Teal", hex_col("#149e9c"), roughness=0.24, metallic=0.18, coat=0.48),
        "urq_taxi_mint": make_mat("Mat_URQ_Taxi_Mint", hex_col("#24ba8c"), roughness=0.22, coat=0.58),
        "urq_van_terra": make_mat("Mat_URQ_Van_Terra", hex_col("#c75936"), roughness=0.26, coat=0.50),

        # Xinjiang Golden-Autumn Poplar (白杨/胡杨) & Silk Road Blooms
        "poplar_bark": make_mat("Mat_URQ_Poplar_Bark", hex_col("#b5ada0"), roughness=0.78, specular=0.16),
        "poplar_gold_a": make_mat("Mat_URQ_Poplar_GoldA", hex_col("#f0b82e"), roughness=0.58),
        "poplar_gold_b": make_mat("Mat_URQ_Poplar_GoldB", hex_col("#e08b22"), roughness=0.60),
        "poplar_gold_c": make_mat("Mat_URQ_Poplar_GoldC", hex_col("#f7d24d"), roughness=0.56),
        "pomegranate_red": make_mat("Mat_URQ_Pomegranate", hex_col("#d9322b"), roughness=0.46),
        "marigold_gold": make_mat("Mat_URQ_Marigold", hex_col("#f5a623"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Custom Tree Helper: Tall Slender Xinjiang Golden-Autumn Poplar (白杨/胡杨)
# ---------------------------------------------------------------------------
def build_xinjiang_poplar(name, location, scale, M, parent, seed=1):
    rng = random.Random(seed)
    tg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit",  (0.0, 0.0, 0.032), (0.48 * scale, 0.48 * scale, 0.064), M["sandstone_light"], bevel=0.012, parent=tg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.042), (0.36 * scale, 0.36 * scale, 0.056), M["soil_dark"], bevel=0.006, parent=tg)

    # Tall pale silver-grey white poplar trunk
    cyl_obj(f"{name}_Trunk", (0.0, 0.0, 0.72 * scale), 0.068 * scale, 1.44 * scale, M["poplar_bark"], vertices=12, radius2=0.034 * scale, parent=tg)
    # Slender columnar flame-shaped golden-autumn foliage crown
    gold_mats = [M["poplar_gold_a"], M["poplar_gold_b"], M["poplar_gold_c"]]
    tiers = [
        (0.00,  0.00, 0.86, 0.25, 0.30),
        (0.11, -0.08, 1.06, 0.24, 0.32),
        (-0.11, 0.08, 1.12, 0.24, 0.32),
        (0.05,  0.10, 1.34, 0.23, 0.34),
        (-0.07,-0.09, 1.40, 0.22, 0.32),
        (0.02, -0.02, 1.64, 0.20, 0.32),
        (0.00,  0.00, 1.88, 0.14, 0.26),
    ]
    for ci, (cx, cy, cz, rx, rz) in enumerate(tiers):
        ox = cx + rng.uniform(-0.015, 0.015)
        oy = cy + rng.uniform(-0.015, 0.015)
        sphere_obj(
            f"{name}_Crown_{ci}",
            (ox * scale, oy * scale, cz * scale),
            (rx * scale, rx * 0.96 * scale, rz * scale),
            gold_mats[ci % len(gold_mats)],
            subdivisions=2,
            parent=tg,
        )
    return tg


# ---------------------------------------------------------------------------
# Landmark #1: Xinjiang International Grand Bazaar Sightseeing Tower (新疆国际大巴扎观光塔)
# ---------------------------------------------------------------------------
def build_grand_bazaar_tower(root, M):
    # Centered at (-2.35, 1.16, 0.0), base <= 1.56 -> y_max = 1.94 <= 2.45, total height z ≈ 5.48
    tg = make_empty("Landmark_Grand_Bazaar_Tower", location=(-2.35, 1.16, 0.0), parent=root)

    # 1. Stepped Sandstone & Turquoise Ceramic Plinth Base (z = 0..0.82)
    cyl_obj("GB_Plinth_Step", (0.0, 0.0, 0.07), 0.84, 0.14, M["sandstone_dark"], vertices=8, bevel=0.014, parent=tg)
    cyl_obj("GB_Plinth_Body", (0.0, 0.0, 0.44), 0.72, 0.62, M["sandstone_main"], vertices=8, bevel=0.014, parent=tg)
    cyl_obj("GB_Plinth_Band", (0.0, 0.0, 0.72), 0.75, 0.08, M["tile_turquoise"], vertices=8, bevel=0.008, parent=tg)
    cyl_obj("GB_Plinth_Cap",  (0.0, 0.0, 0.80), 0.77, 0.08, M["sandstone_light"], vertices=8, bevel=0.010, parent=tg)

    # 4 Pointed-Arch Silk Road Portals on plinth faces (-Y, +Y, +X, -X)
    for tag, loc, rot_z in (
        ("F", (0.0, -0.665, 0.40), 0.0),
        ("B", (0.0,  0.665, 0.40), math.pi),
        ("R", ( 0.665, 0.0, 0.40), math.pi * 0.5),
        ("L", (-0.665, 0.0, 0.40), -math.pi * 0.5),
    ):
        pg = make_empty(f"GB_Portal_{tag}", location=loc, parent=tg)
        pg.rotation_euler = (0.0, 0.0, rot_z)
        box_obj(f"GB_ArchFrame_{tag}", (0.0, 0.0, 0.02), (0.36, 0.07, 0.52), M["tile_cobalt"], bevel=0.008, parent=pg)
        box_obj(f"GB_ArchTrim_{tag}",  (0.0, -0.015, 0.00), (0.28, 0.06, 0.44), M["sandstone_light"], bevel=0.006, parent=pg)
        box_obj(f"GB_ArchGlow_{tag}",  (0.0, -0.028, -0.03), (0.20, 0.04, 0.36), M["podium_glass"], bevel=0.004, parent=pg)
        # Pointed Islamic arch finial cap
        cyl_obj(f"GB_ArchPoint_{tag}", (0.0, -0.02, 0.24), 0.14, 0.14, M["tile_turquoise"], vertices=4, radius2=0.01, rotation=(0.0, 0.0, math.pi * 0.25), parent=pg)

    # 2. Soaring Octagonal Minaret Shaft with Vivid Turquoise & Cobalt Ceramic Tile Rings (z = 0.84..3.66)
    # Built in 5 sculptural tapering drums separated by glazed ceramic bands & sandstone ribs
    shaft_tiers = [
        (0.84, 1.40, 0.58, 0.54, M["tile_turquoise"], M["cbd_led_cyan"]),
        (1.40, 1.98, 0.54, 0.50, M["tile_cobalt"],    M["cbd_led_gold"]),
        (1.98, 2.54, 0.50, 0.46, M["tile_turquoise"], M["cbd_led_cyan"]),
        (2.54, 3.10, 0.46, 0.42, M["tile_cobalt"],    M["cbd_led_magenta"]),
        (3.10, 3.64, 0.42, 0.38, M["tile_turquoise"], M["cbd_led_gold"]),
    ]
    for ti, (z0, z1, r0, r1, band_mat, led_mat) in enumerate(shaft_tiers):
        zh = z1 - z0
        zc = 0.5 * (z0 + z1)
        cyl_obj(f"GB_Shaft_{ti}", (0.0, 0.0, zc), r0, zh, M["sandstone_main"], vertices=8, radius2=r1, bevel=0.008, parent=tg)
        # Vivid ceramic mosaic band ring + subtle glowing Silk Road light-show hairline
        cyl_obj(f"GB_TileRing_{ti}", (0.0, 0.0, z1 - 0.045), r1 + 0.028, 0.088, band_mat, vertices=8, bevel=0.006, parent=tg)
        cyl_obj(f"GB_GoldBelt_{ti}", (0.0, 0.0, z1 + 0.006), r1 + 0.036, 0.024, M["sandstone_light"], vertices=8, bevel=0.004, parent=tg)
        cyl_obj(f"GB_LEDLine_{ti}",  (0.0, 0.0, z1 - 0.095), r1 + 0.020, 0.018, led_mat, vertices=8, parent=tg)

        # Warm glowing arched Islamic slit windows on alternating faces around the octagon
        rm = 0.5 * (r0 + r1) * 0.925
        for fi in range(8):
            if (fi + ti) % 2 == 0:
                ang = (fi / 8.0) * 2.0 * math.pi + math.pi / 8.0
                wx, wy = math.cos(ang) * rm, math.sin(ang) * rm
                wmat = M["window_lit_warm"] if ti % 2 == 0 else M["window_lit_soft"]
                box_obj(
                    f"GB_WinFrame_{ti}_{fi}",
                    (wx, wy, zc - 0.02),
                    (0.038, 0.14, 0.25),
                    M["tile_cobalt"] if ti % 2 == 0 else M["tile_turquoise"],
                    bevel=0.004,
                    rotation=(0.0, 0.0, ang),
                    parent=tg,
                )
                box_obj(
                    f"GB_WinGlow_{ti}_{fi}",
                    (math.cos(ang) * (rm + 0.012), math.sin(ang) * (rm + 0.012), zc - 0.02),
                    (0.028, 0.085, 0.19),
                    wmat,
                    bevel=0.003,
                    rotation=(0.0, 0.0, ang),
                    parent=tg,
                )

    # 8 Continuous Vertical Ochre Sandstone Corner Ribs climbing the minaret shaft
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi
        p0 = (math.cos(ang) * 0.57, math.sin(ang) * 0.57, 0.84)
        p1 = (math.cos(ang) * 0.39, math.sin(ang) * 0.39, 3.64)
        tube_curve(f"GB_CornerRib_{k}", [p0, p1], 0.022, M["sandstone_light"], parent=tg, bevel_res=2)

    # 3. Stepped Muqarnas Corbelled Observation Balcony (z = 3.64..3.94)
    cyl_obj("GB_Muqarnas_L1", (0.0, 0.0, 3.70), 0.40, 0.10, M["sandstone_dark"], vertices=8, radius2=0.47, parent=tg)
    cyl_obj("GB_Muqarnas_L2", (0.0, 0.0, 3.79), 0.48, 0.09, M["tile_cobalt"], vertices=8, radius2=0.55, parent=tg)
    cyl_obj("GB_Balc_Deck",   (0.0, 0.0, 3.86), 0.58, 0.07, M["sandstone_light"], vertices=8, bevel=0.010, parent=tg)
    cyl_obj("GB_Balc_Rim",    (0.0, 0.0, 3.93), 0.57, 0.08, M["tile_turquoise"], vertices=8, bevel=0.008, parent=tg)

    # 4. Arched Panoramic Observation Gallery (Mat_PA_Glass, z = 3.96..4.52)
    cyl_obj("GB_Gallery_Glass", (0.0, 0.0, 4.24), 0.45, 0.54, M["pa_glass"], vertices=8, parent=tg)
    cyl_obj("GB_Gallery_Core",  (0.0, 0.0, 4.24), 0.34, 0.46, M["window_lit_warm"], vertices=8, parent=tg)
    # 8 Arched Sandstone Gallery Columns & Glowing Golden Rim
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi
        px, py = math.cos(ang) * 0.49, math.sin(ang) * 0.49
        cyl_obj(f"GB_GalCol_{k}", (px, py, 4.24), 0.036, 0.56, M["sandstone_light"], vertices=10, parent=tg)
        cyl_obj(f"GB_GalCap_{k}", (px, py, 4.50), 0.048, 0.045, M["brass_gold"], vertices=10, parent=tg)
    # Gallery cantilevered cornice & turquoise mosaic drum
    cyl_obj("GB_Gallery_Cornice", (0.0, 0.0, 4.55), 0.56, 0.075, M["sandstone_light"], vertices=8, bevel=0.010, parent=tg)
    cyl_obj("GB_Gallery_LED",     (0.0, 0.0, 4.51), 0.55, 0.022, M["cbd_led_gold"], vertices=8, parent=tg)
    cyl_obj("GB_Dome_Drum",       (0.0, 0.0, 4.66), 0.40, 0.16, M["tile_turquoise"], vertices=8, bevel=0.008, parent=tg)
    cyl_obj("GB_Dome_Collar",     (0.0, 0.0, 4.74), 0.42, 0.04, M["tile_cobalt"], vertices=16, parent=tg)

    # 5. Gleaming Ribbed Golden Islamic Bulbous Dome & Crescent Spire (z = 4.74..5.48)!
    sphere_obj("GB_Gold_Dome_Low",  (0.0, 0.0, 4.92), (0.37, 0.37, 0.23), M["brass_gold"], subdivisions=3, parent=tg)
    cyl_obj("GB_Gold_Dome_Tip",     (0.0, 0.0, 5.10), 0.24, 0.14, M["cbd_led_gold"], vertices=16, radius2=0.05, parent=tg)
    # 8 Delicate Gilded Dome Ribs
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [
            (ca * 0.36, sa * 0.36, 4.78),
            (ca * 0.39, sa * 0.39, 4.94),
            (ca * 0.25, sa * 0.25, 5.08),
            (ca * 0.06, sa * 0.06, 5.18),
        ]
        tube_curve(f"GB_DomeRib_{k}", pts, 0.014, M["cbd_led_gold"], parent=tg, bevel_res=2)

    # Spire shaft, 3 stacked golden alem orbs, and unmistakable Islamic Crescent finial!
    cyl_obj("GB_Spire_Shaft", (0.0, 0.0, 5.30), 0.018, 0.30, M["brass_gold"], vertices=10, radius2=0.008, parent=tg)
    sphere_obj("GB_Alem_Orb1", (0.0, 0.0, 5.20), 0.054, M["brass_gold"], subdivisions=2, parent=tg)
    sphere_obj("GB_Alem_Orb2", (0.0, 0.0, 5.30), 0.038, M["cbd_led_gold"], subdivisions=2, parent=tg)
    # Sculpted curved golden crescent at summit (z ≈ 5.42..5.50)
    crescent_pts = []
    for k in range(11):
        a = math.radians(-145.0 + k * 29.0)
        crescent_pts.append((math.sin(a) * 0.090, 0.0, 5.44 - math.cos(a) * 0.084))
    tube_curve("GB_Crescent_Finial", crescent_pts, 0.018, M["brass_gold"], parent=tg, bevel_res=3)

    return tg


# ---------------------------------------------------------------------------
# Landmark #2: Hongshan Red-Mountain Pagoda (乌鲁木齐红山宝塔 — 9-Story Brick-Red Pagoda)
# ---------------------------------------------------------------------------
def build_hongshan_pagoda(root, M):
    # Centered at (0.28, 1.50, 0.0), footprint <= 1.48 -> y_max = 2.24 <= 2.45 (strict viaduct clearance!)
    hg = make_empty("Landmark_Hongshan_Pagoda", location=(0.28, 1.50, 0.0), parent=root)

    # 1. Sculpted Rust-Red Sandstone Hongshan Crag (z = 0..0.94)
    box_obj("HS_Base_Pad", (0.0, 0.0, 0.045), (1.44, 1.38, 0.09), M["sandstone_dark"], bevel=0.018, parent=hg)
    crag_blocks = [
        # (x, y, z, sx, sy, sz, rot_z, mat)
        ( 0.00,  0.02, 0.28, 1.24, 1.18, 0.44,  0.08, M["hongshan_rock_a"]),
        (-0.34, -0.26, 0.22, 0.56, 0.52, 0.34, -0.22, M["hongshan_rock_b"]),
        ( 0.38, -0.22, 0.25, 0.54, 0.56, 0.38,  0.18, M["hongshan_rock_c"]),
        (-0.28,  0.30, 0.34, 0.62, 0.52, 0.50,  0.14, M["hongshan_rock_c"]),
        ( 0.30,  0.28, 0.32, 0.58, 0.50, 0.46, -0.15, M["hongshan_rock_b"]),
        ( 0.00,  0.00, 0.62, 0.96, 0.90, 0.42, -0.06, M["hongshan_rock_b"]),
        (-0.22, -0.18, 0.56, 0.48, 0.44, 0.36,  0.24, M["hongshan_rock_a"]),
        ( 0.24,  0.14, 0.64, 0.46, 0.46, 0.38, -0.20, M["hongshan_rock_a"]),
        ( 0.00,  0.00, 0.84, 0.76, 0.74, 0.20,  0.04, M["hongshan_rock_c"]),
    ]
    for ci, (cx, cy, cz, sx, sy, sz, rz, rmat) in enumerate(crag_blocks):
        box_obj(f"HS_Crag_{ci}", (cx, cy, cz), (sx, sy, sz), rmat, bevel=0.055, segments=2, rotation=(0.0, 0.0, rz), parent=hg)

    # Winding stone cliff staircase ascending front-right flank + small cliff viewing pavilion with Mat_Bamboo_Glass!
    for si in range(7):
        sx = 0.44 - si * 0.045
        sy = -0.52 + si * 0.055
        sz = 0.14 + si * 0.115
        box_obj(f"HS_Step_{si}", (sx, sy, sz), (0.22, 0.14, 0.055), M["sandstone_light"], bevel=0.008, parent=hg)
    # Miniature Hongshan mid-cliff viewing kiosk (uses Mat_Bamboo_Glass cleanly!)
    box_obj("HS_CliffPav_Base", (-0.42, -0.34, 0.44), (0.34, 0.30, 0.12), M["sandstone_light"], bevel=0.010, parent=hg)
    box_obj("HS_CliffPav_Glass", (-0.42, -0.34, 0.58), (0.26, 0.22, 0.18), M["bamboo_glass"], bevel=0.008, parent=hg)
    cyl_obj("HS_CliffPav_Roof", (-0.42, -0.34, 0.72), 0.25, 0.12, M["pagoda_eave_slate"], vertices=6, radius2=0.04, parent=hg)
    # Hardy golden/green Hongshan cliff shrubs
    for bi, (bx, by, bz, bmat) in enumerate((
        (-0.52,  0.14, 0.46, M["foliage_green"]),
        ( 0.52,  0.22, 0.48, M["poplar_gold_a"]),
        (-0.14, -0.54, 0.36, M["foliage_light"]),
        ( 0.48, -0.02, 0.62, M["poplar_gold_b"]),
    )):
        sphere_obj(f"HS_Shrub_{bi}", (bx, by, bz), (0.11, 0.10, 0.085), bmat, subdivisions=2, parent=hg)

    # 2. Summit Terrace & Iconic 9-Story Qing-Dynasty Deep Brick-Red Hongshan Pagoda (z = 0.94..3.32)
    cyl_obj("HS_Terrace", (0.0, 0.0, 0.97), 0.44, 0.09, M["sandstone_light"], vertices=8, bevel=0.012, parent=hg)
    # Solid brick-red base plinth
    cyl_obj("HS_Pagoda_Plinth", (0.0, 0.0, 1.08), 0.33, 0.15, M["pagoda_brick_red"], vertices=8, bevel=0.008, parent=hg)

    # 9 distinct tapering brick-red stories with crisp flared dark-slate Qing eaves!
    z_cur = 1.15
    for story in range(9):
        t = story / 8.0
        r_body = 0.295 * (1.0 - 0.54 * t)
        r_eave = r_body + 0.082 * (1.0 - 0.35 * t)
        h_body = 0.215 * (1.0 - 0.30 * t)
        h_eave = 0.058 * (1.0 - 0.22 * t)

        # Brick-red octagonal story core
        cyl_obj(f"HS_Story_{story}", (0.0, 0.0, z_cur + h_body * 0.5), r_body, h_body, M["pagoda_brick_red"], vertices=8, radius2=r_body * 0.96, parent=hg)
        # Warm glowing arched doorway/niche on front & alternating sides
        if story == 0:
            box_obj("HS_Door_F", (0.0, -r_body * 0.90, z_cur + h_body * 0.46), (0.11, 0.04, 0.15), M["window_lit_warm"], bevel=0.004, parent=hg)
            box_obj("HS_Door_R", ( r_body * 0.90, 0.0, z_cur + h_body * 0.46), (0.04, 0.11, 0.15), M["window_lit_warm"], bevel=0.004, parent=hg)
        elif story % 2 == 0:
            for ang in (-math.pi * 0.5, 0.0, math.pi * 0.5, math.pi):
                nx, ny = math.cos(ang) * (r_body * 0.91), math.sin(ang) * (r_body * 0.91)
                box_obj(f"HS_Niche_{story}_{ang:.1f}", (nx, ny, z_cur + h_body * 0.50), (0.032, 0.058, 0.082), M["window_lit_soft"], bevel=0.002, rotation=(0.0, 0.0, ang), parent=hg)

        # Flared Qing eave cornice tier
        cyl_obj(f"HS_Eave_{story}", (0.0, 0.0, z_cur + h_body + h_eave * 0.42), r_eave, h_eave, M["pagoda_eave_slate"], vertices=8, radius2=r_body * 0.92, parent=hg)
        # Subtle warm terracotta eave trim underline
        cyl_obj(f"HS_EaveTrim_{story}", (0.0, 0.0, z_cur + h_body), r_body + 0.025, 0.016, M["sandstone_light"], vertices=8, parent=hg)

        z_cur += h_body + h_eave * 0.66

    # Top pyramidal cap & gilded Qing bronze spire finial (z ≈ 3.16..3.34)
    cyl_obj("HS_TopCap", (0.0, 0.0, z_cur + 0.055), 0.15, 0.11, M["pagoda_eave_slate"], vertices=8, radius2=0.028, parent=hg)
    sphere_obj("HS_Finial_Orb", (0.0, 0.0, z_cur + 0.13), 0.036, M["cbd_led_gold"], subdivisions=2, parent=hg)
    cyl_obj("HS_Finial_Spire", (0.0, 0.0, z_cur + 0.22), 0.014, 0.16, M["cbd_led_gold"], vertices=10, radius2=0.005, parent=hg)

    return hg


# ---------------------------------------------------------------------------
# Hero Street Building: Grand Bazaar Uyghur Bakehouse & Tea House (大巴扎烤包子羊肉串西域铺)
# ---------------------------------------------------------------------------
def build_grand_bazaar_bakehouse(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # All awnings, tables, stools & lanterns strictly at y_world >= -1.10 (road curb at y = -1.18!)
    bg = make_empty("Hero_Grand_Bazaar_Bakehouse", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.94

    # 1. Ground Floor: Warm Sandstone-Ochre & Turquoise Islamic Arched Storefront
    box_obj("URQ_Ground_Core", (0.0, 0.10, H_g / 2.0), (W - 0.12, D - 0.24, H_g), M["sandstone_main"], bevel=0.018, parent=bg)
    # Glowing Bakehouse & Tea Shop Front Bays
    box_obj("URQ_Shop_WinL", (-0.54, -0.28, 0.40), (0.64, 0.045, 0.52), M["shop_interior"], bevel=0.008, parent=bg)
    box_obj("URQ_Shop_WinR", ( 0.54, -0.28, 0.40), (0.64, 0.045, 0.52), M["podium_glass"], bevel=0.008, parent=bg)
    box_obj("URQ_Shop_Door", ( 0.00, -0.29, 0.36), (0.30, 0.045, 0.62), M["tile_turquoise"], bevel=0.008, parent=bg)
    box_obj("URQ_Shop_DoorGl", (0.00, -0.306, 0.40), (0.21, 0.025, 0.46), M["shop_interior"], bevel=0.004, parent=bg)

    # 4 Front Sandstone & Turquoise-Tiled Arcade Columns + Pointed Islamic Arch Spandrels
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        box_obj(f"URQ_Col_{idx}", (px, -D / 2.0 + 0.07, H_g / 2.0), (0.14, 0.14, H_g), M["sandstone_light"], bevel=0.014, parent=bg)
        box_obj(f"URQ_ColBand_{idx}", (px, -D / 2.0 + 0.07, 0.58), (0.155, 0.155, 0.09), M["tile_turquoise"], bevel=0.008, parent=bg)
        box_obj(f"URQ_ColBase_{idx}", (px, -D / 2.0 + 0.07, 0.08), (0.17, 0.17, 0.16), M["sandstone_dark"], bevel=0.010, parent=bg)
    # 3 Turquoise & Cobalt Islamic Arch Valances spanning between front columns
    for bi, bx in enumerate((-0.63, 0.0, 0.63)):
        box_obj(f"URQ_ArchSpandrel_{bi}", (bx, -D / 2.0 + 0.06, H_g - 0.09), (0.50, 0.09, 0.14), M["tile_cobalt"], bevel=0.010, parent=bg)
        box_obj(f"URQ_ArchKey_{bi}", (bx, -D / 2.0 + 0.04, H_g - 0.09), (0.12, 0.10, 0.10), M["brass_gold"], bevel=0.008, rotation=(0.0, math.radians(45), 0.0), parent=bg)

    # Colorful Woven Xinjiang Carpet-Striped Awning (outer edge y_local = -0.74 -> y_world = -0.96 >= -1.12!)
    awning_mats = [M["carpet_crimson"], M["carpet_gold"], M["tile_turquoise"], M["tile_cobalt"]]
    for si in range(8):
        sx = -0.84 + si * 0.24
        box_obj(f"URQ_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.11), (0.232, 0.22, 0.040), awning_mats[si % 4], bevel=0.006, rotation=(math.radians(22), 0, 0), parent=bg)

    # Outdoor Silk Road Bakehouse Tables + Golden Naan Bread & Copper Tea Samovar (y_world = -0.90 >= -1.12!)
    for idx, tx in enumerate((-0.62, 0.42)):
        ty = -D / 2.0 - 0.14  # y_local = -0.68 -> y_world = -0.90 (clear of curb & Ped_2!)
        cyl_obj(f"URQ_TableTop_{idx}", (tx, ty, 0.195), 0.105, 0.022, M["wood_dark"], vertices=16, parent=bg)
        cyl_obj(f"URQ_TableLeg_{idx}", (tx, ty, 0.098), 0.020, 0.18, M["metal_dark"], vertices=10, parent=bg)
        # Golden Xinjiang Naan Disc + Copper Tea Pot
        cyl_obj(f"URQ_Naan_{idx}", (tx - 0.028, ty - 0.01, 0.214), 0.044, 0.016, M["naan_crust"], vertices=14, parent=bg)
        cyl_obj(f"URQ_Samovar_{idx}", (tx + 0.036, ty + 0.01, 0.235), 0.022, 0.056, M["tea_copper"], vertices=12, radius2=0.014, parent=bg)
        for dx, smat in ((-0.132, M["carpet_crimson"]), (0.132, M["tile_turquoise"])):
            cyl_obj(f"URQ_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=bg)

    # 2. Upper Floor: Carved Sandstone Geometric Fretwork & Arched Uyghur Windows
    z_u = H_g + H_u / 2.0
    box_obj("URQ_Upper_Core", (0.0, 0.04, z_u), (W, D - 0.10, H_u), M["sandstone_main"], bevel=0.022, parent=bg)
    box_obj("URQ_Mid_Belt",   (0.0, 0.0, H_g + 0.03), (W + 0.08, D + 0.08, 0.075), M["tile_turquoise"], bevel=0.014, parent=bg)
    box_obj("URQ_Top_Belt",   (0.0, 0.0, H_g + H_u + 0.025), (W + 0.10, D + 0.10, 0.080), M["sandstone_light"], bevel=0.014, parent=bg)

    # 3 Arched Uyghur Upper Windows with Carved Lattice & Cobalt Tile Frames
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"URQ_UWinFrame_{bi}", (bx, -D / 2.0 + 0.02, z_u + 0.04), (0.46, 0.045, 0.56), M["tile_cobalt"], bevel=0.008, parent=bg)
        box_obj(f"URQ_UWinGlass_{bi}", (bx, -D / 2.0 + 0.002, z_u + 0.02), (0.36, 0.025, 0.44), wmat, bevel=0.004, parent=bg)
        # Carved wooden geometric mashrabiya fretwork cross
        box_obj(f"URQ_LatticeV_{bi}", (bx, -D / 2.0 - 0.008, z_u + 0.02), (0.022, 0.018, 0.44), M["sandstone_light"], bevel=0.002, parent=bg)
        box_obj(f"URQ_LatticeH_{bi}", (bx, -D / 2.0 - 0.008, z_u + 0.06), (0.36, 0.018, 0.022), M["sandstone_light"], bevel=0.002, parent=bg)
        box_obj(f"URQ_LatticeDia_{bi}", (bx, -D / 2.0 - 0.010, z_u + 0.06), (0.12, 0.018, 0.12), M["brass_gold"], bevel=0.003, rotation=(0.0, math.radians(45), 0.0), parent=bg)
        # Pointed turquoise arch hood over each window
        cyl_obj(f"URQ_UArchCap_{bi}", (bx, -D / 2.0 + 0.01, z_u + 0.34), 0.18, 0.13, M["tile_turquoise"], vertices=4, radius2=0.01, rotation=(0.0, 0.0, math.pi * 0.25), parent=bg)

    # Geometric diamond carved fretwork panels between upper windows
    for dx in (-0.33, 0.33):
        box_obj(f"URQ_FretPanel_{dx:.2f}", (dx, -D / 2.0 + 0.01, z_u + 0.04), (0.14, 0.032, 0.48), M["sandstone_light"], bevel=0.006, parent=bg)
        for dz in (-0.12, 0.04, 0.20):
            box_obj(f"URQ_FretDia_{dx:.2f}_{dz:.2f}", (dx, -D / 2.0 - 0.006, z_u + dz), (0.075, 0.020, 0.075), M["tile_turquoise"], bevel=0.003, rotation=(0.0, math.radians(45), 0.0), parent=bg)

    # Right Side Elevation (facing Road B): Arched upper window + turquoise tile trim + ground showcase
    box_obj("URQ_SideWin_U", (W / 2.0 + 0.008, 0.04, z_u + 0.04), (0.040, 0.46, 0.50), M["tile_cobalt"], bevel=0.008, parent=bg)
    box_obj("URQ_SideGl_U",  (W / 2.0 + 0.020, 0.04, z_u + 0.04), (0.024, 0.36, 0.40), M["window_lit_warm"], bevel=0.004, parent=bg)
    box_obj("URQ_SideWin_G", (W / 2.0 - 0.04, 0.10, 0.40), (0.042, 0.44, 0.46), M["podium_glass"], bevel=0.008, parent=bg)

    # 3. Crenellated Islamic Parapet, Corner Mini-Turrets & Gleaming Golden Rooftop Mini-Dome!
    z_r = H_g + H_u + 0.06
    box_obj("URQ_Roof_Deck", (0.0, 0.04, z_r + 0.02), (W - 0.10, D - 0.16, 0.05), M["sandstone_dark"], bevel=0.010, parent=bg)
    # Stepped Silk Road crenellations along front & back roofline
    for ci in range(7):
        cx = -0.84 + ci * 0.28
        box_obj(f"URQ_MerlonF_{ci}", (cx, -D / 2.0 + 0.04, z_r + 0.11), (0.17, 0.085, 0.16), M["sandstone_light"], bevel=0.010, parent=bg)
        box_obj(f"URQ_MerlonB_{ci}", (cx,  D / 2.0 - 0.04, z_r + 0.10), (0.17, 0.085, 0.14), M["sandstone_light"], bevel=0.010, parent=bg)
    # 4 Miniature Corner Turret Pinnacles with Turquoise Caps
    for cx in (-W / 2.0 + 0.06, W / 2.0 - 0.06):
        for cy in (-D / 2.0 + 0.06, D / 2.0 - 0.06):
            cyl_obj(f"URQ_MiniTurret_{cx:.2f}_{cy:.2f}", (cx, cy, z_r + 0.18), 0.068, 0.26, M["sandstone_light"], vertices=8, parent=bg)
            sphere_obj(f"URQ_MiniCap_{cx:.2f}_{cy:.2f}", (cx, cy, z_r + 0.34), (0.065, 0.065, 0.075), M["tile_turquoise"], subdivisions=2, parent=bg)
    # Center Gleaming Golden Rooftop Mini-Dome (z_r..z_r + 0.62)!
    cyl_obj("URQ_RoofDome_Drum",  (0.0, 0.02, z_r + 0.13), 0.34, 0.18, M["tile_turquoise"], vertices=12, bevel=0.008, parent=bg)
    cyl_obj("URQ_RoofDome_Ring",  (0.0, 0.02, z_r + 0.22), 0.36, 0.04, M["tile_cobalt"], vertices=16, parent=bg)
    sphere_obj("URQ_RoofDome_Gold", (0.0, 0.02, z_r + 0.34), (0.31, 0.31, 0.22), M["brass_gold"], subdivisions=3, parent=bg)
    cyl_obj("URQ_RoofDome_Spire", (0.0, 0.02, z_r + 0.56), 0.015, 0.18, M["cbd_led_gold"], vertices=10, radius2=0.005, parent=bg)
    sphere_obj("URQ_RoofDome_Orb", (0.0, 0.02, z_r + 0.64), 0.028, M["cbd_led_gold"], subdivisions=2, parent=bg)

    # 4. Crisp Signboards (ALL via sign_box — razor-sharp, non-mirrored!)
    sign_box("Sign_URQ_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.14, 0.07, 0.34), M["urq_main_sign"], M["brass_gold"], face_axis="y", parent=bg)
    sign_box("Sign_URQ_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.46), (0.28, 0.08, 0.72), M["urq_vert_sign"], M["brass_gold"], face_axis="y", parent=bg)
    for bz in (H_g + 0.24, H_g + 0.68):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=bg)
    sign_box("Sign_URQ_Cyan", (W / 2.0 + 0.36, -0.46, H_g + 0.78), (0.62, 0.072, 0.25), M["urq_cyan_sign"], M["brass_gold"], face_axis="y", parent=bg)
    for bz in (H_g + 0.70, H_g + 0.86):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=bg)
    sign_box("Sign_URQ_Side", (W / 2.0 + 0.048, 0.14, H_g + 0.04), (0.07, 0.66, 0.26), M["urq_side_sign"], M["brass_gold"], face_axis="x", parent=bg)

    # 5. Complete 360° Back Elevation (Arched Windows, Back Door, AC Units & 西域茶馆 Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"URQ_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=bg)
        box_obj(f"URQ_BackFrame_{bx:.2f}", (bx, D / 2.0 + 0.006, z_u + 0.04), (0.36, 0.030, 0.42), M["tile_turquoise"], bevel=0.006, parent=bg)
    box_obj("URQ_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["wood_dark"], bevel=0.008, parent=bg)
    box_obj("URQ_Back_DoorTrim", (0.0, D / 2.0 + 0.014, 0.35), (0.44, 0.03, 0.66), M["tile_cobalt"], bevel=0.006, parent=bg)
    sign_box("Sign_URQ_Back", (0.24, D / 2.0 + 0.06, 0.80), (0.68, 0.065, 0.25), M["urq_back_sign"], M["brass_gold"], face_axis="y", parent=bg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"URQ_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=bg)
        cyl_obj(f"URQ_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=bg)

    # 6. Four Ornate Brass-and-Jewel Hanging Lanterns (Anim_Lantern_0..3, strictly y_world >= -0.98!)
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=bg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["brass_gold"], vertices=8, parent=lg)
        # Ornate tapered brass crown + glowing jewel lantern body + pointed tassel tip
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.035), 0.045, 0.032, M["brass_gold"], vertices=8, radius2=0.018, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.105), (0.062, 0.062, 0.082), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_Band_{i}", (0.0, 0.0, -0.105), 0.066, 0.016, M["brass_gold"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.178), 0.032, 0.032, M["brass_gold"], vertices=8, radius2=0.006, parent=lg)

    return bg


# ---------------------------------------------------------------------------
# Urumqi Street Features: Islamic-Arch Turquoise Shelter (RIGHT), '乌轨' Totem & Golden Poplars
# ---------------------------------------------------------------------------
def build_urumqi_street_features(root, M):
    fg = make_empty("Urumqi_Street_Features", parent=root)

    # 1. Islamic-Arch Turquoise-and-Sandstone Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    shg = make_empty("URQ_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["sandstone_light"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.032, 0.86, M["sandstone_main"], vertices=8, parent=shg)
        cyl_obj(f"Shelter_Cap_{px:.2f}",  (px, -0.18, 0.84), 0.044, 0.05, M["brass_gold"], vertices=8, parent=shg)
    # Turquoise Islamic-arch overhanging roof canopy + miniature golden dome crown
    box_obj("Shelter_Canopy",   (0.0, -0.01, 0.89), (1.42, 0.60, 0.060), M["tile_turquoise"], bevel=0.016, rotation=(math.radians(-5), 0, 0), parent=shg)
    box_obj("Shelter_GoldTrim", (0.0,  0.26, 0.88), (1.42, 0.055, 0.065), M["brass_gold"], bevel=0.010, parent=shg)
    sphere_obj("Shelter_MiniDome", (0.0, -0.02, 0.96), (0.14, 0.14, 0.095), M["brass_gold"], subdivisions=2, parent=shg)
    cyl_obj("Shelter_DomeTip", (0.0, -0.02, 1.07), 0.010, 0.08, M["cbd_led_gold"], vertices=8, radius2=0.004, parent=shg)
    # Illuminated Transit Map Box facing Road B
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["tile_turquoise"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Warm carved timber bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["sandstone_dark"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Urumqi Metro Turquoise Emblem Totem ('乌轨') at (-2.12, -0.94)
    mg = make_empty("URQ_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["sandstone_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["tile_turquoise"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["brass_gold"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk at (3.56, -0.92) facing -Y (clear of right pedestrians!)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["sandstone_light"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["tile_turquoise"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Tall Slender Xinjiang Golden-Autumn Poplars (白杨/胡杨) — clear of pedestrians & lamps!
    build_xinjiang_poplar("Tree_Poplar_Boulevard",  (-2.55, -3.35, 0.0), 1.02, M, fg, seed=9911)
    build_xinjiang_poplar("Tree_Poplar_BackPlaza",  (-3.36, -0.15, 0.0), 1.08, M, fg, seed=9912)
    build_xinjiang_poplar("Tree_Poplar_RightFront", ( 3.44, -3.32, 0.0), 0.90, M, fg, seed=9913)

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_urumqi_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_urumqi_textures()
    M = create_urumqi_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=991, bush_accent_mat=M["marigold_gold"])
    build_grand_bazaar_tower(root, M)
    build_hongshan_pagoda(root, M)
    build_grand_bazaar_bakehouse(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["urq_metro_teal"],
        portal_accent_mat=M["brass_gold"],
        flower_mats=[M["pomegranate_red"], M["marigold_gold"], M["tile_turquoise"]],
        seed=992,
    )
    build_urumqi_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["tile_turquoise"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Urumqi Vehicles:
    #   - Bright Mint-Green & White Urumqi Taxi (乌鲁木齐薄荷绿出租车)
    #   - Warm Terracotta & Cream Silk Road Mini-Van (丝路暖陶色小巴)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["urq_taxi_mint"], M["car_white"],       M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["urq_van_terra"], M["sandstone_light"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.18, 2.02, 5.95), loc2=(1.60, 2.52, 4.65))

    setup_studio_and_export(
        root,
        city_slug="urumqi",
        opts=opts,
        sky_top="#69a9e8",
        sky_mid="#cce5f8",
        sky_bot="#f7ecdc",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_urumqi_diorama()
