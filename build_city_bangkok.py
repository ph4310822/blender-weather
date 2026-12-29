"""Bangkok (曼谷) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  King Power MahaNakhon Tower (王权大京都大厦) — sleek dark-sapphire glass megatall (z = 0..5.38)
                with its unmistakable 3D spiraling pixelated ribbon cutout revealing glowing warm-gold & cyan
                cantilevered sky-boxes, stepped rooftop SkyWalk glass tray, and beacon spire
  - Back-Right: Wat Arun / Temple of Dawn (郑王庙) — ornate stepped ivory-porcelain Thai-Khmer grand central prang
                (z = 0..3.48) with pastel turquoise & coral floral porcelain bands, four corner satellite prangs,
                steep cardinal stairs, golden Trishula finial pinnacle, and Chao Phraya riverside terrace (y_max <= 2.30)
  - Front-Ctr:  Yaowarat / Sukhumvit Thai Corner Shophouse & Street Kitchen (BANGKOK / PAD THAI / THAI TEA / YAOWARAT / SIAM)
                — vibrant cream-and-teal Sino-Thai shophouse with golden upturned roof eaves, tiny ornate golden Spirit House
                (ศาลพระภูมิ) neatly on the sidewalk (y >= -1.12), red-gold striped awning, warm glowing street café counter,
                sidewalk Pad Thai & Thai Tea tables, 360° back courtyard detail, and 4 glowing silk lanterns
  - Elevated:   Bangkok BTS Skytrain (crisp white with royal-blue & crimson Thai-flag stripes) + tropical bougainvillea
                & marigold viaduct planters
  - Street:     Bright green-white 'BTS' metro totem, tropical teal-and-gold BTS bus shelter on RIGHT sidewalk (3.44, 1.08),
                lush tropical frangipani & palm trees, vibrant Hot-Pink Bangkok Taxi (Anim_Car_Taxi),
                and Blue-and-Yellow Thai Tuk-Tuk styled mini-van (Anim_Car_KeiVan)

Outputs:
  models/bangkok.blend, models/bangkok.glb, models/bangkok_preview.png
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
# Procedural Textures & Crisp CoreText Bangkok Signage
# ---------------------------------------------------------------------------
def generate_bangkok_textures():
    textures = generate_common_textures(seed=660, sidewalk_tint=(0.82, 0.80, 0.77))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): BANGKOK
    textures["bkk_main_sign"] = make_cjk_sign_image(
        "Tex_BKK_Main_Sign",
        "BANGKOK",
        bg_hex="#9c1428",
        fg_hex="#ffe27a",
        border_hex="#f2b830",
        width=512,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 2. Left Projecting Neon (Mat_PA_Sign): PAD THAI
    textures["bkk_padthai_sign"] = make_cjk_sign_image(
        "Tex_BKK_PadThai_Sign",
        "PAD THAI",
        bg_hex="#c2106c",
        fg_hex="#fff078",
        border_hex="#ff72c2",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 3. Right Projecting Neon (Mat_Neon_Cyan): THAI TEA
    textures["bkk_tea_sign"] = make_cjk_sign_image(
        "Tex_BKK_Tea_Sign",
        "THAI TEA",
        bg_hex="#0a4a4e",
        fg_hex="#72f8ff",
        border_hex="#34e4f2",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): YAOWARAT
    textures["bkk_side_sign"] = make_cjk_sign_image(
        "Tex_BKK_Side_Sign",
        "YAOWARAT",
        bg_hex="#b41c3c",
        fg_hex="#fff2cc",
        border_hex="#ffb638",
        width=480,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): SIAM
    textures["bkk_back_sign"] = make_cjk_sign_image(
        "Tex_BKK_Back_Sign",
        "SIAM",
        bg_hex="#2c165c",
        fg_hex="#ffe896",
        border_hex="#c87cff",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 6. Bangkok BTS Skytrain Metro Totem (Mat_Metro_Logo): BTS
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_BKK_BTS",
        "BTS",
        bg_hex="#139448",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def replace_mat(name, *args, **kwargs):
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name], do_unlink=True)
    return make_mat(name, *args, **kwargs)


def create_bangkok_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#cc8646", soil_dark_hex="#684c3e", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Sleek deep-sapphire curtain glass for MahaNakhon Tower
    M["pa_glass"] = replace_mat(
        "Mat_PA_Glass",
        hex_col("#163d66"),
        roughness=0.11,
        metallic=0.34,
        specular=0.86,
        coat=0.62,
    )
    # Secondary teal-sapphire glass for MahaNakhon pixel terraces & Wat Arun accents
    M["bamboo_glass"] = replace_mat(
        "Mat_Bamboo_Glass",
        hex_col("#1e5b7a"),
        roughness=0.12,
        metallic=0.28,
        specular=0.84,
        coat=0.58,
    )
    M["pa_steel"] = replace_mat(
        "Mat_PA_Steel",
        hex_col("#cfd9e6"),
        roughness=0.24,
        metallic=0.68,
        specular=0.72,
    )

    M.update({
        # MahaNakhon Podium & Accent Metals
        "bkk_slate": make_mat("Mat_BKK_Slate", hex_col("#333e4f"), roughness=0.54, specular=0.32),
        "bkk_stone_warm": make_mat("Mat_BKK_Stone_Warm", hex_col("#dfd3be"), roughness=0.62, specular=0.22),
        "bkk_pixel_frame": make_mat("Mat_BKK_Pixel_Frame", hex_col("#223044"), roughness=0.30, metallic=0.58),

        # Wat Arun / Temple of Dawn Porcelain & Thai Gold
        "bkk_porcelain": make_mat("Mat_BKK_Porcelain", hex_col("#f6f0e2"), roughness=0.40, specular=0.36, coat=0.24),
        "bkk_porcelain_warm": make_mat("Mat_BKK_Porcelain_Warm", hex_col("#eadcc4"), roughness=0.46, specular=0.28),
        "bkk_teal_floral": make_mat("Mat_BKK_Teal_Floral", hex_col("#1b9c92"), roughness=0.38, coat=0.28),
        "bkk_floral_pink": make_mat("Mat_BKK_Floral_Pink", hex_col("#e86c8c"), roughness=0.42, coat=0.22),
        "bkk_floral_jade": make_mat("Mat_BKK_Floral_Jade", hex_col("#54b884"), roughness=0.44),
        "bkk_gold": make_mat("Mat_BKK_Gold", hex_col("#e8b634"), roughness=0.24, metallic=0.78, specular=0.74, coat=0.30),
        "bkk_river_water": make_mat("Mat_BKK_River_Water", hex_col("#1f9ca8"), roughness=0.11, metallic=0.12, specular=0.84, coat=0.68),

        # Yaowarat / Sukhumvit Shophouse & Street Kitchen
        "bkk_cream_wall": make_mat("Mat_BKK_Cream_Wall", hex_col("#f7ebd2"), roughness=0.56, specular=0.20),
        "bkk_shophouse_teal": make_mat("Mat_BKK_Shophouse_Teal", hex_col("#0d7c76"), roughness=0.44, coat=0.20),
        "bkk_roof_terracotta": make_mat("Mat_BKK_Roof_Terracotta", hex_col("#c84c28"), roughness=0.58),
        "bkk_awning_red": make_mat("Mat_BKK_Awning_Red", hex_col("#cf2032"), roughness=0.52),
        "bkk_thai_tea": make_mat("Mat_BKK_Thai_Tea", hex_col("#e86c1c"), roughness=0.30),
        "bkk_padthai_bowl": make_mat("Mat_BKK_PadThai_Bowl", hex_col("#f0b848"), roughness=0.46),

        # Signage (exact WebGL contract names!)
        "bkk_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#9c1428"), roughness=0.24, emission_strength=em_sign, image=textures["bkk_main_sign"], image_emission=True),
        "bkk_padthai_sign": make_mat("Mat_PA_Sign", hex_col("#c2106c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["bkk_padthai_sign"], image_emission=True),
        "bkk_tea_sign": make_mat("Mat_Neon_Cyan", hex_col("#0a4a4e"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["bkk_tea_sign"], image_emission=True),
        "bkk_side_sign": make_mat("Mat_Neon_Pink", hex_col("#b41c3c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["bkk_side_sign"], image_emission=True),
        "bkk_back_sign": make_mat("Mat_Neon_Purple", hex_col("#2c165c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["bkk_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#139448"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # BTS Skytrain & Signature Bangkok Vehicles
        "bts_blue": make_mat("Mat_BKK_BTS_Blue", hex_col("#164694"), roughness=0.24, metallic=0.18, coat=0.48),
        "bts_red": make_mat("Mat_BKK_BTS_Red", hex_col("#d41c2c"), roughness=0.24, metallic=0.15, coat=0.48),
        "bts_green": make_mat("Mat_BKK_BTS_Green", hex_col("#139448"), roughness=0.26, coat=0.42),
        "bkk_taxi_pink": make_mat("Mat_BKK_Taxi_Pink", hex_col("#f5248c"), roughness=0.20, coat=0.62),
        "bkk_tuktuk_blue": make_mat("Mat_BKK_TukTuk_Blue", hex_col("#1554c4"), roughness=0.22, coat=0.56),
        "bkk_tuktuk_yellow": make_mat("Mat_BKK_TukTuk_Yellow", hex_col("#ffd024"), roughness=0.24, coat=0.52),

        # Tropical Flora: Frangipani, Marigold & Bougainvillea
        "palm_trunk": make_mat("Mat_BKK_Palm_Trunk", hex_col("#7d5b42"), roughness=0.82),
        "palm_frond": make_mat("Mat_BKK_Palm_Frond", hex_col("#2b8c42"), roughness=0.56),
        "palm_frond_lt": make_mat("Mat_BKK_Palm_Frond_Lt", hex_col("#4cb452"), roughness=0.54),
        "marigold": make_mat("Mat_BKK_Marigold", hex_col("#ffa614"), roughness=0.44),
        "frangipani_white": make_mat("Mat_BKK_Frangipani_White", hex_col("#fff8e4"), roughness=0.42),
        "bougainvillea": make_mat("Mat_BKK_Bougainvillea", hex_col("#eb2686"), roughness=0.44),
    })
    return M


# ---------------------------------------------------------------------------
# Tropical Frangipani & Palm Tree Builder (with swaying *_Frond_* curves!)
# ---------------------------------------------------------------------------
def build_bangkok_palm_tree(name, location, scale, M, parent, seed=66, frangipani=False):
    rng = random.Random(seed)
    tg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit",  (0.0, 0.0, 0.032), (0.50 * scale, 0.50 * scale, 0.064), M["planter_stone"], bevel=0.012, parent=tg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.042), (0.38 * scale, 0.38 * scale, 0.056), M["soil_dark"], bevel=0.006, parent=tg)

    if frangipani:
        # Lush tropical Frangipani tree with creamy-white & marigold blooms
        cyl_obj(f"{name}_Trunk", (0.0, 0.0, 0.42 * scale), 0.082 * scale, 0.84 * scale, M["palm_trunk"], vertices=12, radius2=0.056 * scale, parent=tg)
        for bi, pts in enumerate((
            [(0.0, 0.0, 0.70 * scale), ( 0.22 * scale, -0.10 * scale, 1.04 * scale)],
            [(0.0, 0.0, 0.74 * scale), (-0.22 * scale,  0.12 * scale, 1.08 * scale)],
        )):
            tube_curve(f"{name}_Branch_{bi}", pts, 0.032 * scale, M["palm_trunk"], parent=tg, bevel_res=3)
        canopy = [
            (0.00, 0.00, 1.32, 0.40), (0.28, -0.12, 1.18, 0.31), (-0.26, 0.14, 1.22, 0.32),
            (0.10, 0.24, 1.18, 0.28), (-0.18, -0.20, 1.14, 0.26), (0.04, -0.02, 1.50, 0.27),
        ]
        for ci, (cx, cy, cz, r) in enumerate(canopy):
            cmat = M["palm_frond"] if ci % 2 == 0 else M["palm_frond_lt"]
            sphere_obj(f"{name}_Canopy_{ci}", (cx * scale, cy * scale, cz * scale), (r * scale * 1.14, r * scale * 1.08, r * scale * 0.84), cmat, subdivisions=2, parent=tg)
        for bi, (bx, by, bz, r) in enumerate((
            (0.28, -0.30, 1.36, 0.115), (-0.26, -0.26, 1.28, 0.11), (0.40, -0.04, 1.22, 0.115),
            (-0.36, 0.18, 1.28, 0.11), (0.04, -0.02, 1.66, 0.115), (0.18, 0.30, 1.28, 0.105),
        )):
            bmat = M["frangipani_white"] if bi % 2 == 0 else M["marigold"]
            sphere_obj(f"{name}_Bloom_{bi}", (bx * scale, by * scale, bz * scale), (r * scale, r * scale, r * 0.82 * scale), bmat, subdivisions=2, parent=tg)
        return tg

    # Graceful curved Tropical Royal Palm with 9 arching fronds (*_Frond_* animates in WebGL!)
    lean_x = rng.uniform(-0.08, 0.08) * scale
    lean_y = rng.uniform(-0.06, 0.06) * scale
    trunk_pts = [
        (0.0, 0.0, 0.04 * scale),
        (lean_x * 0.35, lean_y * 0.35, 0.48 * scale),
        (lean_x * 0.75, lean_y * 0.75, 0.96 * scale),
        (lean_x, lean_y, 1.36 * scale),
    ]
    tube_curve(f"{name}_PalmTrunk", trunk_pts, 0.065 * scale, M["palm_trunk"], parent=tg, bevel_res=3, radii=[1.15, 0.95, 0.78, 0.62])
    top_x, top_y, top_z = lean_x, lean_y, 1.36 * scale
    cyl_obj(f"{name}_Crownshaft", (top_x, top_y, top_z + 0.08 * scale), 0.055 * scale, 0.20 * scale, M["palm_frond"], vertices=10, parent=tg)
    # 11 graceful arching tropical palm fronds
    for fi in range(11):
        ang = (fi / 11.0) * 2.0 * math.pi + rng.uniform(-0.06, 0.06)
        reach = (0.64 if fi % 2 == 0 else 0.54) * scale
        lift = (0.28 if fi % 2 == 0 else 0.36) * scale
        drop = (0.18 if fi % 2 == 0 else 0.08) * scale
        dx, dy = math.cos(ang), math.sin(ang)
        pts = [
            (top_x, top_y, top_z + 0.14 * scale),
            (top_x + dx * reach * 0.42, top_y + dy * reach * 0.42, top_z + 0.14 * scale + lift),
            (top_x + dx * reach * 0.80, top_y + dy * reach * 0.80, top_z + 0.14 * scale + lift * 0.50),
            (top_x + dx * reach, top_y + dy * reach, top_z + 0.14 * scale - drop),
        ]
        fmat = M["palm_frond"] if fi % 2 == 0 else M["palm_frond_lt"]
        tube_curve(f"{name}_Frond_{fi}", pts, 0.036 * scale, fmat, parent=tg, bevel_res=2, radii=[0.42, 1.05, 0.78, 0.18])
    # Tiny golden coconuts nestled under the crown
    for ci in range(3):
        ang = ci * 2.1
        sphere_obj(f"{name}_Coconut_{ci}", (top_x + math.cos(ang) * 0.07 * scale, top_y + math.sin(ang) * 0.07 * scale, top_z + 0.04 * scale), 0.042 * scale, M["bkk_gold"], subdivisions=2, parent=tg)
    return tg


# ---------------------------------------------------------------------------
# Landmark #1: King Power MahaNakhon Tower (王权大京都大厦 — Pixelated Spiral Megatall)
# ---------------------------------------------------------------------------
def build_mahanakhon_tower(root, M):
    # Centered at (-2.38, 1.18, 0.0), base 1.56 x 1.56 -> y_max = 1.96 <= 2.45
    mg = make_empty("Landmark_MahaNakhon", location=(-2.38, 1.18, 0.0), parent=root)

    # 1. Contemporary Bangkok Granite & Water-Feature Plaza Podium (z = 0.0 .. 0.42)
    box_obj("MN_Plinth_Base", (0.0, 0.0, 0.06), (1.56, 1.56, 0.12), M["bkk_slate"], bevel=0.018, parent=mg)
    box_obj("MN_Podium_Cube", (0.0, 0.0, 0.25), (1.38, 1.38, 0.28), M["bkk_stone_warm"], bevel=0.018, parent=mg)
    box_obj("MN_Podium_Cap",  (0.0, 0.0, 0.40), (1.42, 1.42, 0.05), M["bkk_slate"], bevel=0.010, parent=mg)
    # Glowing contemporary lobby facades on all 4 sides
    box_obj("MN_Lobby_F", (0.0, -0.695, 0.24), (0.88, 0.03, 0.22), M["podium_glass"], bevel=0.005, parent=mg)
    box_obj("MN_Lobby_R", ( 0.695, 0.0, 0.24), (0.03, 0.88, 0.22), M["podium_glass"], bevel=0.005, parent=mg)
    box_obj("MN_Lobby_B", (0.0,  0.695, 0.24), (0.88, 0.03, 0.22), M["podium_glass"], bevel=0.005, parent=mg)
    box_obj("MN_Lobby_L", (-0.695, 0.0, 0.24), (0.03, 0.88, 0.22), M["podium_glass"], bevel=0.005, parent=mg)
    # Gold architectural fins & reflective front-right tropical pool
    for sx in (-0.34, 0.0, 0.34):
        box_obj(f"MN_FinF_{sx:.2f}", (sx, -0.71, 0.24), (0.036, 0.04, 0.24), M["bkk_gold"], bevel=0.004, parent=mg)
        box_obj(f"MN_FinR_{sx:.2f}", (0.71, sx, 0.24), (0.04, 0.036, 0.24), M["bkk_gold"], bevel=0.004, parent=mg)
    box_obj("MN_Plaza_Pool", (0.52, -0.58, 0.13), (0.42, 0.24, 0.03), M["bkk_river_water"], bevel=0.004, parent=mg)

    # 2. Inner Dark-Sapphire Structural Core (z = 0.42 .. 5.20)
    # Visible wherever the spiraling pixelated ribbon carves deep into the facade!
    box_obj("MN_Inner_Core", (0.0, 0.0, 2.81), (0.72, 0.72, 4.78), M["bamboo_glass"], bevel=0.014, parent=mg)

    # 3. 4x4 Perimeter Voxel Grid with Unmistakable Spiraling 3D Pixelated Cutout Ribbon!
    # 15 crisp bold tiers from z = 0.42 to z = 5.10 (tier height = 0.312) — bolder miniature pixels & leaner GLB!
    cell = 0.295
    tier_h = 0.312
    z_start = 0.42
    n_tiers = 15

    # Ordered 12 perimeter cells clockwise around the 4x4 square grid
    # Index 0..11 gives clean angular wrapping around the tower!
    perim_cells = [
        (0, 0), (1, 0), (2, 0), (3, 0),  # South (-Y) front edge (0..3)
        (3, 1), (3, 2), (3, 3),          # East  (+X) right edge (4..6)
        (2, 3), (1, 3), (0, 3),          # North (+Y) back edge  (7..9)
        (0, 2), (0, 1),                  # West  (-X) left edge  (10..11)
    ]

    rng = random.Random(6601)
    for k in range(n_tiers):
        zc = z_start + (k + 0.5) * tier_h
        # Continuous diagonal pixel ribbon sweeping proudly across the ENTIRE hero front-right view:
        # starts on lower East (idx=5.6), cuts dramatically right through the mid SE corner (idx=3.0),
        # and spirals across the upper South-West corner (idx=0.2)!
        ribbon_center = (5.6 - k * 0.42) % 12.0

        for idx, (gx, gy) in enumerate(perim_cells):
            cx = (gx - 1.5) * cell
            cy = (gy - 1.5) * cell
            # Shortest cyclic distance along the 12 perimeter cells
            d_raw = abs(idx - ribbon_center)
            d_cyc = min(d_raw, 12.0 - d_raw)

            # Top 2 tiers carve extra dramatic crown pixels!
            in_carve = (d_cyc < 1.50) or (k >= 13 and (idx in (2, 3, 4, 8, 9)))
            at_edge = (1.50 <= d_cyc < 2.25)

            if in_carve:
                # Carved pixelated recess: recessed glowing warm-gold/cyan sky-box + cantilevered glass terrace!
                rx, ry = cx * 0.74, cy * 0.74
                if (k + idx) % 2 == 0:
                    box_obj(f"MN_SkyBox_{k}_{idx}", (rx, ry, zc), (cell * 0.86, cell * 0.86, tier_h * 0.82), M["window_lit_warm"], bevel=0.005, segments=1, parent=mg)
                    led_mat = M["cbd_led_gold"] if (k % 3 != 0) else M["cbd_led_cyan"]
                    box_obj(f"MN_PixRim_{k}_{idx}", (cx * 0.90, cy * 0.90, zc - tier_h * 0.36), (cell * 0.98, cell * 0.98, 0.044), led_mat, bevel=0.004, segments=1, parent=mg)
                else:
                    box_obj(f"MN_VoidSlab_{k}_{idx}", (rx, ry, zc - tier_h * 0.38), (cell * 0.82, cell * 0.82, 0.040), M["pa_steel"], bevel=0.004, segments=1, parent=mg)
                    box_obj(f"MN_VoidCore_{k}_{idx}", (cx * 0.68, cy * 0.68, zc), (cell * 0.66, cell * 0.66, tier_h * 0.72), M["window_lit_soft"], bevel=0.004, segments=1, parent=mg)
            elif at_edge:
                px, py = cx * 1.03, cy * 1.03
                box_obj(f"MN_EdgePix_{k}_{idx}", (px, py, zc), (cell * 0.96, cell * 0.96, tier_h * 0.94), M["pa_glass"], bevel=0.006, segments=1, parent=mg)
                trim_mat = M["cbd_led_cyan"] if (k % 2 == 0) else M["cbd_led_gold"]
                box_obj(f"MN_EdgeTrim_{k}_{idx}", (px, py, zc + tier_h * 0.42), (cell * 0.99, cell * 0.99, 0.028), trim_mat, bevel=0.003, segments=1, parent=mg)
            else:
                box_obj(f"MN_Glass_{k}_{idx}", (cx, cy, zc), (cell * 0.99, cell * 0.99, tier_h * 0.98), M["pa_glass"], bevel=0.005, segments=1, parent=mg)
                if k % 2 == 0:
                    box_obj(f"MN_Mull_{k}_{idx}", (cx, cy, zc + tier_h * 0.46), (cell * 1.01, cell * 1.01, 0.018), M["bkk_pixel_frame"], bevel=0.0, parent=mg)
                if rng.random() < 0.36:
                    wmat = M["window_lit_warm"] if (k + idx) % 2 == 0 else M["window_lit_soft"]
                    if gy == 0:
                        box_obj(f"MN_WinS_{k}_{idx}", (cx, cy - cell * 0.505, zc), (cell * 0.68, 0.012, tier_h * 0.34), wmat, bevel=0.0, parent=mg)
                    if gx == 3:
                        box_obj(f"MN_WinE_{k}_{idx}", (cx + cell * 0.505, cy, zc), (0.012, cell * 0.68, tier_h * 0.34), wmat, bevel=0.0, parent=mg)
                    if gy == 3:
                        box_obj(f"MN_WinN_{k}_{idx}", (cx, cy + cell * 0.505, zc), (cell * 0.68, 0.012, tier_h * 0.34), wmat, bevel=0.0, parent=mg)
                    if gx == 0:
                        box_obj(f"MN_WinW_{k}_{idx}", (cx - cell * 0.505, cy, zc), (0.012, cell * 0.68, tier_h * 0.34), wmat, bevel=0.0, parent=mg)

    # 4. Pixelated Rooftop Crown & Iconic MahaNakhon SkyWalk Cantilevered Glass Tray (z = 5.10 .. 5.44)!
    box_obj("MN_Crown_Core",  (-0.08, 0.08, 5.20), (0.86, 0.86, 0.22), M["pa_glass"], bevel=0.012, parent=mg)
    box_obj("MN_Crown_Rim",   (-0.08, 0.08, 5.31), (0.90, 0.90, 0.045), M["cbd_led_cyan"], bevel=0.008, parent=mg)
    box_obj("MN_Crown_Step",  (-0.22, 0.22, 5.36), (0.50, 0.50, 0.12), M["bkk_pixel_frame"], bevel=0.010, parent=mg)
    # Iconic glass-floor SkyWalk tray jutting proudly toward the hero front-right view!
    box_obj("MN_SkyWalk_Tray", (0.48, -0.34, 5.12), (0.44, 0.36, 0.055), M["bamboo_crown"], bevel=0.008, parent=mg)
    box_obj("MN_SkyWalk_Rail", (0.48, -0.34, 5.18), (0.46, 0.38, 0.025), M["cbd_led_magenta"], bevel=0.005, parent=mg)
    # Sleek rooftop architectural beacon pinnacle
    cyl_obj("MN_Beacon_Pole", (-0.22, 0.22, 5.49), 0.022, 0.18, M["pa_steel"], vertices=10, radius2=0.010, parent=mg)
    sphere_obj("MN_Beacon_Tip", (-0.22, 0.22, 5.58), 0.026, M["cbd_led_gold"], subdivisions=2, parent=mg)

    return mg


# ---------------------------------------------------------------------------
# Landmark #2: Wat Arun / Temple of Dawn (郑王庙 — Porcelain Stepped Prang)
# ---------------------------------------------------------------------------
def build_wat_arun(root, M):
    # Centered at (0.26, 1.48, 0.0), footprint 1.56 x 1.52 -> y_max = 2.24 <= 2.45!
    wg = make_empty("Landmark_Wat_Arun", location=(0.26, 1.48, 0.0), parent=root)

    # 1. Chao Phraya Riverside Marble Terrace & Turquoise River Edge
    box_obj("WA_Terrace_Base", (0.0, 0.0, 0.055), (1.56, 1.52, 0.11), M["bkk_porcelain_warm"], bevel=0.018, parent=wg)
    box_obj("WA_River_Border", (0.08, -0.08, 0.115), (1.36, 1.32, 0.042), M["bkk_porcelain"], bevel=0.010, parent=wg)
    box_obj("WA_ChaoPhraya",   (0.10, -0.10, 0.130), (1.24, 1.20, 0.024), M["bkk_river_water"], bevel=0.004, parent=wg)
    # Traditional Thai lotus-post balustrade corners
    for bi, (bx, by) in enumerate(((-0.68, -0.66), (0.0, -0.66), (0.68, -0.66), (0.68, 0.0), (0.68, 0.66), (-0.68, 0.66))):
        box_obj(f"WA_Post_{bi}", (bx, by, 0.19), (0.075, 0.075, 0.18), M["bkk_porcelain"], bevel=0.008, parent=wg)
        sphere_obj(f"WA_PostFin_{bi}", (bx, by, 0.30), (0.040, 0.040, 0.062), M["bkk_gold"], subdivisions=2, parent=wg)

    # 2. Three Stepped Khmer-Thai Porcelain Terraces with Pastel Floral Mosaic Bands (z = 0.12 .. 1.06)
    terraces = [
        ("T1", 1.18, 0.30, 0.27, M["bkk_teal_floral"]),
        ("T2", 0.90, 0.28, 0.56, M["bkk_floral_pink"]),
        ("T3", 0.68, 0.26, 0.83, M["bkk_teal_floral"]),
    ]
    for tag, tw, th, tz, band_mat in terraces:
        box_obj(f"WA_{tag}_Body", (0.0, 0.0, tz), (tw, tw, th), M["bkk_porcelain"], bevel=0.016, parent=wg)
        # Signature Wat Arun colorful Chinese-porcelain floral mosaic trim band + gold cornice!
        box_obj(f"WA_{tag}_Floral", (0.0, 0.0, tz + 0.02), (tw + 0.03, tw + 0.03, 0.065), band_mat, bevel=0.008, parent=wg)
        box_obj(f"WA_{tag}_GoldRim", (0.0, 0.0, tz + th * 0.48), (tw + 0.05, tw + 0.05, 0.036), M["bkk_gold"], bevel=0.006, parent=wg)

    # Steep Ceremonial Cardinal Stairs on all 4 sides (-Y, +Y, +X, -X)
    for stag, (dx, dy) in (("F", (0, -1)), ("B", (0, 1)), ("R", (1, 0)), ("L", (-1, 0))):
        for si in range(6):
            dist = 0.62 - si * 0.065
            sz = 0.18 + si * 0.135
            sx = dx * dist
            sy = dy * dist
            dims = (0.24, 0.11, 0.10) if dy != 0 else (0.11, 0.24, 0.10)
            box_obj(f"WA_Stair_{stag}_{si}", (sx, sy, sz), dims, M["bkk_porcelain_warm"], bevel=0.006, parent=wg)
        # Golden Naga-style stepped stair rails flanking each staircase
        for side in (-0.13, 0.13):
            p0 = (dx * 0.66 + (side if dy != 0 else 0.0), dy * 0.66 + (side if dx != 0 else 0.0), 0.20)
            p1 = (dx * 0.30 + (side if dy != 0 else 0.0), dy * 0.30 + (side if dx != 0 else 0.0), 0.96)
            tube_curve(f"WA_Rail_{stag}_{side:.2f}", [p0, p1], 0.020, M["bkk_gold"], parent=wg, bevel_res=2)

    # 3. Four Corner Satellite Prangs (rising from Terrace 1 corners to z ≈ 1.78!)
    for ci, (sx, sy) in enumerate(((-0.44, -0.44), (0.44, -0.44), (0.44, 0.44), (-0.44, 0.44))):
        box_obj(f"WA_SatBase_{ci}", (sx, sy, 0.56), (0.25, 0.25, 0.34), M["bkk_porcelain"], bevel=0.012, parent=wg)
        box_obj(f"WA_SatBand_{ci}", (sx, sy, 0.66), (0.27, 0.27, 0.05), M["bkk_floral_pink"] if ci % 2 == 0 else M["bkk_teal_floral"], bevel=0.006, parent=wg)
        # Stacked tapering lotus-bud prang tiers
        sat_tiers = [
            (0.84, 0.125, 0.115, 0.22, M["bkk_porcelain"]),
            (1.04, 0.112, 0.095, 0.20, M["bkk_porcelain_warm"]),
            (1.22, 0.092, 0.072, 0.18, M["bkk_porcelain"]),
            (1.38, 0.070, 0.044, 0.15, M["bkk_porcelain_warm"]),
            (1.50, 0.044, 0.020, 0.11, M["bkk_gold"]),
        ]
        for ti, (tz, r1, r2, td, tmat) in enumerate(sat_tiers):
            cyl_obj(f"WA_SatT_{ci}_{ti}", (sx, sy, tz), r1, td, tmat, vertices=8, radius2=r2, parent=wg)
            if ti in (0, 2):
                cyl_obj(f"WA_SatRing_{ci}_{ti}", (sx, sy, tz + td * 0.42), r2 + 0.015, 0.026, M["bkk_teal_floral"] if ti == 0 else M["bkk_floral_pink"], vertices=8, parent=wg)
        cyl_obj(f"WA_SatSpire_{ci}", (sx, sy, 1.66), 0.014, 0.22, M["bkk_gold"], vertices=8, radius2=0.004, parent=wg)

    # 4. Grand Central Phra Prang Spire (z = 0.96 .. 3.48) — Unmistakable Thai-Khmer Lotus-Corn Silhouette!
    # Lower sanctuary chamber with 4 glowing arched shrine niches
    box_obj("WA_Core_Sanctum", (0.0, 0.0, 1.24), (0.54, 0.54, 0.56), M["bkk_porcelain"], bevel=0.016, parent=wg)
    box_obj("WA_Core_Girdle",  (0.0, 0.0, 1.50), (0.58, 0.58, 0.065), M["bkk_gold"], bevel=0.008, parent=wg)
    for stag, loc, dims in (
        ("F", (0.0, -0.275, 1.24), (0.17, 0.032, 0.28)),
        ("B", (0.0,  0.275, 1.24), (0.17, 0.032, 0.28)),
        ("R", ( 0.275, 0.0, 1.24), (0.032, 0.17, 0.28)),
        ("L", (-0.275, 0.0, 1.24), (0.032, 0.17, 0.28)),
    ):
        box_obj(f"WA_NicheFrame_{stag}", loc, dims, M["bkk_gold"], bevel=0.006, parent=wg)
        in_d = (0.11, 0.040, 0.21) if stag in ("F", "B") else (0.040, 0.11, 0.21)
        box_obj(f"WA_NicheGlow_{stag}", loc, in_d, M["window_lit_warm"], bevel=0.004, parent=wg)

    # Parabolic stepped lotus-petal prang shaft (9 richly banded ivory-porcelain & floral mosaic tiers!)
    prang_tiers = [
        (1.66, 0.295, 0.275, 0.24, M["bkk_teal_floral"]),
        (1.88, 0.272, 0.248, 0.23, M["bkk_floral_pink"]),
        (2.09, 0.246, 0.220, 0.22, M["bkk_floral_jade"]),
        (2.29, 0.218, 0.188, 0.21, M["bkk_teal_floral"]),
        (2.48, 0.186, 0.154, 0.20, M["bkk_floral_pink"]),
        (2.66, 0.152, 0.120, 0.18, M["bkk_gold"]),
        (2.82, 0.118, 0.088, 0.16, M["bkk_teal_floral"]),
        (2.96, 0.086, 0.056, 0.14, M["bkk_gold"]),
    ]
    for idx, (tz, r1, r2, td, accent_mat) in enumerate(prang_tiers):
        # Main octagonal ivory-porcelain prang drum + subtle cross-redented square rib for authentic Khmer texture
        cyl_obj(f"WA_Prang_Drum_{idx}", (0.0, 0.0, tz), r1, td, M["bkk_porcelain"], vertices=8, radius2=r2, parent=wg)
        box_obj(f"WA_Prang_Rib_{idx}",  (0.0, 0.0, tz), (r1 * 1.48, r1 * 1.48, td * 0.72), M["bkk_porcelain_warm"], bevel=0.012, parent=wg)
        # Pastel floral porcelain mosaic collar ring
        cyl_obj(f"WA_Prang_Band_{idx}", (0.0, 0.0, tz + td * 0.36), r2 + 0.022, 0.036, accent_mat, vertices=8, parent=wg)
        # Thin gleaming gold lotus-petal molding every 2 tiers
        if idx % 2 == 1:
            cyl_obj(f"WA_Prang_Gold_{idx}", (0.0, 0.0, tz - td * 0.38), r1 + 0.018, 0.024, M["bkk_gold"], vertices=8, parent=wg)

    # Gleaming Golden Trishula / Vajra Crown Pinnacle (z = 3.03 .. 3.48)!
    cyl_obj("WA_Finial_Lotus", (0.0, 0.0, 3.08), 0.068, 0.11, M["bkk_gold"], vertices=12, radius2=0.032, parent=wg)
    sphere_obj("WA_Finial_Orb", (0.0, 0.0, 3.17), 0.044, M["bkk_gold"], subdivisions=2, parent=wg)
    cyl_obj("WA_Finial_Spire", (0.0, 0.0, 3.33), 0.018, 0.28, M["cbd_led_gold"], vertices=10, radius2=0.005, parent=wg)
    # Iconic 3-prong golden Trishula cross-crown near top
    box_obj("WA_Trishula_Bar", (0.0, 0.0, 3.30), (0.14, 0.016, 0.018), M["bkk_gold"], bevel=0.004, parent=wg)
    for tx in (-0.065, 0.065):
        cyl_obj(f"WA_Trishula_Prong_{tx:.2f}", (tx, 0.0, 3.35), 0.010, 0.10, M["bkk_gold"], vertices=8, radius2=0.004, parent=wg)
    sphere_obj("WA_Finial_Tip", (0.0, 0.0, 3.48), 0.022, M["cbd_led_gold"], subdivisions=2, parent=wg)

    return wg


# ---------------------------------------------------------------------------
# Hero Street Building: Yaowarat / Sukhumvit Thai Corner Shophouse & Street Kitchen
# ---------------------------------------------------------------------------
def build_bangkok_shophouse(root, M):
    # Centered at (-0.36, -0.20, 0.0), W=2.08, D=1.08 -> front wall y=-0.74, back wall y=+0.34
    # Awnings, Spirit House, tables & lanterns strictly inside y >= -1.12 (road curb at y = -1.18)!
    hg = make_empty("Hero_Bangkok_Shophouse", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.76, 0.94

    # 1. Ground Floor: Warm Glowing Street Kitchen & Thai Tea Counter
    box_obj("BKK_Ground_Core", (0.0, 0.10, H_g / 2.0), (W - 0.14, D - 0.24, H_g), M["bkk_shophouse_teal"], bevel=0.018, parent=hg)
    box_obj("BKK_Kitchen_WinL", (-0.50, -0.28, 0.40), (0.68, 0.045, 0.52), M["podium_glass"], bevel=0.008, parent=hg)
    box_obj("BKK_Kitchen_WinR", ( 0.50, -0.28, 0.40), (0.68, 0.045, 0.52), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("BKK_Shop_Door",    ( 0.00, -0.29, 0.35), (0.30, 0.045, 0.60), M["bkk_cream_wall"], bevel=0.008, parent=hg)
    box_obj("BKK_Shop_DoorGl",  ( 0.00, -0.305, 0.39), (0.22, 0.025, 0.44), M["shop_interior"], bevel=0.004, parent=hg)

    # 4 Front Sino-Thai Shophouse Arcade Pillars with Golden Capitals
    for idx, px in enumerate((-0.92, -0.32, 0.32, 0.92)):
        box_obj(f"BKK_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["bkk_cream_wall"], bevel=0.014, parent=hg)
        box_obj(f"BKK_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.08), (0.18, 0.18, 0.16), M["bkk_shophouse_teal"], bevel=0.012, parent=hg)
        box_obj(f"BKK_PillarCap_{idx}", (px, -D / 2.0 + 0.08, H_g - 0.06), (0.17, 0.17, 0.06), M["bkk_gold"], bevel=0.008, parent=hg)

    # Red-and-Gold Striped Street Kitchen Awning (y_world >= -0.96 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["bkk_awning_red"] if si % 2 == 0 else M["bkk_gold"]
        box_obj(f"BKK_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.10), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Sidewalk Street Kitchen Tables with Pad Thai Bowls & Iced Thai Tea (y_world = -0.88, clear of Ped_2!)
    for idx, tx in enumerate((-0.62, 0.42)):
        ty = -D / 2.0 - 0.14  # y_local = -0.68 -> y_world = -0.88
        cyl_obj(f"BKK_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["bkk_cream_wall"], vertices=16, parent=hg)
        cyl_obj(f"BKK_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["metal_dark"], vertices=10, parent=hg)
        cyl_obj(f"BKK_ThaiTea_{idx}", (tx - 0.032, ty - 0.01, 0.232), 0.020, 0.054, M["bkk_thai_tea"], vertices=12, parent=hg)
        sphere_obj(f"BKK_PadThai_{idx}", (tx + 0.032, ty + 0.01, 0.224), (0.040, 0.040, 0.022), M["bkk_padthai_bowl"], subdivisions=2, parent=hg)
        for dx, smat in ((-0.130, M["stool_red"]), (0.130, M["bkk_shophouse_teal"])):
            cyl_obj(f"BKK_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # Tiny Ornate Golden Thai Spirit House (ศาลพระภูมิ / 土地神龛) neatly on the sidewalk!
    # World position: (-0.36 - 1.24, -0.20 - 0.70) = (-1.60, -0.90) — safely y >= -1.12 & clear of BTS totem at (-2.12, -0.94)!
    spg = make_empty("BKK_Spirit_House", location=(-1.24, -0.70, 0.0), parent=hg)
    box_obj("Spirit_Base",     (0.0, 0.0, 0.03), (0.24, 0.24, 0.06), M["bkk_porcelain"], bevel=0.008, parent=spg)
    cyl_obj("Spirit_Pillar",   (0.0, 0.0, 0.22), 0.034, 0.34, M["bkk_porcelain"], vertices=10, parent=spg)
    box_obj("Spirit_Platform", (0.0, 0.0, 0.40), (0.26, 0.26, 0.045), M["bkk_gold"], bevel=0.008, parent=spg)
    box_obj("Spirit_Shrine",   (0.0, 0.0, 0.49), (0.15, 0.15, 0.14), M["bkk_gold"], bevel=0.008, parent=spg)
    box_obj("Spirit_Glow",     (0.0, -0.076, 0.48), (0.085, 0.015, 0.09), M["window_lit_warm"], bevel=0.003, parent=spg)
    # Tiered golden Thai temple roof on the Spirit House + tiny marigold garland!
    cyl_obj("Spirit_Roof1",    (0.0, 0.0, 0.59), 0.14, 0.075, M["bkk_awning_red"], vertices=4, radius2=0.075, rotation=(0, 0, math.radians(45)), parent=spg)
    cyl_obj("Spirit_Roof2",    (0.0, 0.0, 0.65), 0.085, 0.070, M["bkk_gold"], vertices=4, radius2=0.012, rotation=(0, 0, math.radians(45)), parent=spg)
    cyl_obj("Spirit_Spire",    (0.0, 0.0, 0.72), 0.009, 0.10, M["bkk_gold"], vertices=8, radius2=0.003, parent=spg)
    sphere_obj("Spirit_Garland", (0.06, -0.10, 0.43), 0.028, M["marigold"], subdivisions=2, parent=spg)

    # 2. Upper Floor: Cream-and-Teal Sino-Thai Shophouse with Louvered Shutters & Gold Roof Trim
    z_u = H_g + H_u / 2.0
    box_obj("BKK_Upper_Core", (0.0, 0.04, z_u), (W, D - 0.10, H_u), M["bkk_cream_wall"], bevel=0.020, parent=hg)
    box_obj("BKK_Mid_Slab",   (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.072), M["bkk_gold"], bevel=0.014, parent=hg)
    box_obj("BKK_Top_Cornice",(0.0, 0.0, H_g + H_u + 0.02), (W + 0.10, D + 0.10, 0.078), M["bkk_shophouse_teal"], bevel=0.014, parent=hg)

    # Front upper Sino-Thai shuttered windows + golden balcony railings
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"BKK_WinFrame_{bi}", (bx, -D / 2.0 + 0.06, z_u + 0.06), (0.42, 0.040, 0.52), M["bkk_gold"], bevel=0.008, parent=hg)
        box_obj(f"BKK_WinGlass_{bi}", (bx, -D / 2.0 + 0.045, z_u + 0.06), (0.34, 0.022, 0.44), wmat, bevel=0.004, parent=hg)
        # Signature teal Thai louvered shutters flanking each window!
        for sx_off in (-0.24, 0.24):
            box_obj(f"BKK_Shutter_{bi}_{sx_off:.2f}", (bx + sx_off, -D / 2.0 + 0.035, z_u + 0.06), (0.095, 0.028, 0.48), M["bkk_shophouse_teal"], bevel=0.006, parent=hg)
        # Ornate gold-and-teal balcony railing
        box_obj(f"BKK_BalcTop_{bi}", (bx, -D / 2.0 - 0.01, H_g + 0.25), (0.50, 0.028, 0.028), M["bkk_gold"], bevel=0.005, parent=hg)
        for ri in range(5):
            cyl_obj(f"BKK_BalcBar_{bi}_{ri}", (bx - 0.20 + ri * 0.10, -D / 2.0 - 0.01, H_g + 0.15), 0.009, 0.20, M["bkk_shophouse_teal"], vertices=6, parent=hg)

    # Right Side Elevation (facing Road B): Shuttered window + ground showcase
    box_obj("BKK_SideWinF", (W / 2.0 + 0.008, 0.04, z_u + 0.06), (0.038, 0.44, 0.48), M["bkk_gold"], bevel=0.008, parent=hg)
    box_obj("BKK_SideWinG", (W / 2.0 + 0.018, 0.04, z_u + 0.06), (0.022, 0.34, 0.38), M["window_lit_warm"], bevel=0.004, parent=hg)
    for sy_off in (-0.24, 0.24):
        box_obj(f"BKK_SideShut_{sy_off:.2f}", (W / 2.0 + 0.018, 0.04 + sy_off, z_u + 0.06), (0.026, 0.09, 0.44), M["bkk_shophouse_teal"], bevel=0.005, parent=hg)
    box_obj("BKK_SideShop", (W / 2.0 - 0.04, 0.10, 0.40), (0.04, 0.44, 0.44), M["podium_glass"], bevel=0.008, parent=hg)

    # 3. Thai Stepped Terracotta & Teal Roof with Gleaming Golden Upturned Eaves (Chofa Trim!)
    z_r = H_g + H_u + 0.06
    box_obj("BKK_Roof_Lower", (0.0, 0.02, z_r + 0.11), (W + 0.16, D + 0.14, 0.16), M["bkk_roof_terracotta"], bevel=0.022, parent=hg)
    box_obj("BKK_Roof_Upper", (0.0, 0.02, z_r + 0.26), (W - 0.18, D - 0.18, 0.16), M["bkk_shophouse_teal"], bevel=0.022, parent=hg)
    box_obj("BKK_Roof_Ridge", (0.0, 0.02, z_r + 0.36), (W - 0.06, 0.12, 0.075), M["bkk_gold"], bevel=0.014, parent=hg)
    # Upturned Thai golden chofa roof corner finials!
    for fx in (-W * 0.46, W * 0.46):
        cyl_obj(f"BKK_Chofa_{fx:.2f}", (fx, 0.02, z_r + 0.45), 0.032, 0.18, M["bkk_gold"], vertices=8, radius2=0.006, rotation=(0, math.radians(-18 if fx < 0 else 18), 0), parent=hg)
    # Front central golden Thai gable pediment crest
    box_obj("BKK_Gable_Crest", (0.0, -D / 2.0 + 0.02, z_r + 0.26), (0.68, 0.10, 0.16), M["bkk_gold"], bevel=0.014, parent=hg)
    box_obj("BKK_Gable_Inset", (0.0, -D / 2.0 - 0.015, z_r + 0.26), (0.50, 0.06, 0.10), M["bkk_awning_red"], bevel=0.008, parent=hg)

    # 4. Crisp Bangkok Neon Signboards (ALL via sign_box — razor-sharp, non-mirrored!)
    sign_box("Sign_BKK_Main",    (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.16, 0.07, 0.32), M["bkk_main_sign"], M["bkk_gold"], face_axis="y", parent=hg)
    sign_box("Sign_BKK_PadThai", (-W / 2.0 - 0.32, -D / 2.0 + 0.04, H_g + 0.56), (0.58, 0.075, 0.25), M["bkk_padthai_sign"], M["metal_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.48, H_g + 0.64):
        box_obj(f"Sign_PT_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.10, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=hg)
    sign_box("Sign_BKK_ThaiTea", ( W / 2.0 + 0.34, -0.46, H_g + 0.72), (0.58, 0.072, 0.25), M["bkk_tea_sign"], M["metal_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.64, H_g + 0.80):
        box_obj(f"Sign_TT_Brk_{bz:.2f}", ( W / 2.0 + 0.04, -0.46, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=hg)
    sign_box("Sign_BKK_Side",    ( W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.68, 0.25), M["bkk_side_sign"], M["bkk_gold"], face_axis="x", parent=hg)

    # 5. Complete 360° Back Elevation (Shuttered windows, back door, AC units & SIAM plaque)
    for bx in (-0.62, 0.0, 0.62):
        box_obj(f"BKK_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.05), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=hg)
        box_obj(f"BKK_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.030, z_u - 0.14), (0.36, 0.055, 0.036), M["bkk_gold"], bevel=0.006, parent=hg)
    box_obj("BKK_Back_Door",     (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.60), M["wood_dark"], bevel=0.008, parent=hg)
    box_obj("BKK_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.64), M["bkk_gold"], bevel=0.006, parent=hg)
    sign_box("Sign_BKK_Back", (0.28, D / 2.0 + 0.06, 0.80), (0.58, 0.065, 0.24), M["bkk_back_sign"], M["bkk_gold"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.68, 0.68)):
        box_obj(f"BKK_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.42), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=hg)
        cyl_obj(f"BKK_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.42), 0.062, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Glowing Thai Silk Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.088), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.025), 0.036, 0.020, M["bkk_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.175), 0.032, 0.020, M["bkk_gold"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Bangkok Street Features: BTS Totem, Right-Side Tropical Shelter, Vending & Palm/Frangipani
# ---------------------------------------------------------------------------
def build_bangkok_street_features(root, M):
    fg = make_empty("Bangkok_Street_Features", parent=root)

    # 1. Tropical Teal-and-Gold BTS Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90°
    shg = make_empty("BKK_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["bkk_shophouse_teal"], vertices=12, parent=shg)
    box_obj("Shelter_Canopy",   (0.0, -0.01, 0.89), (1.44, 0.62, 0.055), M["bkk_shophouse_teal"], bevel=0.016, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_GoldTrim", (0.0,  0.27, 0.88), (1.44, 0.055, 0.068), M["bkk_gold"], bevel=0.010, parent=shg)
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["bkk_shophouse_teal"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat",   (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["bkk_cream_wall"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["bkk_shophouse_teal"], bevel=0.005, parent=shg)

    # 2. Bright Green-White 'BTS' Metro Totem at (-2.12, -0.94)
    mg = make_empty("BKK_BTS_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["bts_green"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["pa_steel"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.38, 0.08, 0.36), M["metro_logo"], M["bts_green"], face_axis="y", parent=mg)

    # 3. Bangkok Iced-Drink Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["bkk_cream_wall"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["bts_green"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Tropical Royal Palms & Blooming Frangipani Trees (clear of streetlamps & pedestrians!)
    build_bangkok_palm_tree("Tree_Palm_Boulevard",      (-2.58, -3.35, 0.0), 1.02, M, fg, seed=6601, frangipani=False)
    build_bangkok_palm_tree("Tree_Frangipani_BackPlaza",(-3.36, -0.15, 0.0), 0.94, M, fg, seed=6602, frangipani=True)
    build_bangkok_palm_tree("Tree_Palm_RightFront",     ( 3.44, -3.32, 0.0), 0.84, M, fg, seed=6603, frangipani=False)

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_bangkok_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_bangkok_textures()
    M = create_bangkok_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=660, bush_accent_mat=M["marigold"])
    build_mahanakhon_tower(root, M)
    build_wat_arun(root, M)
    build_bangkok_shophouse(root, M)

    # Elevated BTS Skytrain: crisp white body with royal-blue & crimson Thai-flag dual stripes!
    _, train_g = build_elevated_metro(
        root,
        M,
        stripe_mat=M["bts_blue"],
        portal_accent_mat=M["bts_green"],
        flower_mats=[M["bougainvillea"], M["marigold"], M["frangipani_white"]],
        seed=661,
    )
    # Add signature BTS crimson-red lower accent stripe alongside the royal-blue stripe on every car!
    for c_idx in range(3):
        car_obj = bpy.data.objects.get(f"Train_Car_{c_idx}")
        if car_obj is not None:
            box_obj(f"BTS_RedStripe_{c_idx}", (0.0, 0.0, 0.135), (1.576, 0.556, 0.042), M["bts_red"], bevel=0.006, parent=car_obj)

    build_bangkok_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["bkk_shophouse_teal"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Bangkok Vehicles:
    #   - Unmistakable Hot-Pink Bangkok Taxi (Anim_Car_Taxi)
    #   - Blue-and-Yellow Thai Tuk-Tuk styled mini-van (Anim_Car_KeiVan)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["bkk_taxi_pink"],   M["bkk_taxi_pink"],     M, root, style="taxi")
    tuk = build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["bkk_tuktuk_blue"], M["bkk_tuktuk_yellow"], M, root, style="van")
    # Add playful golden Tuk-Tuk bumper bar & front canopy accent stripe
    box_obj("TukTuk_Stripe", (0.0, 0.0, 0.255), (0.75, 0.422, 0.042), M["bkk_tuktuk_yellow"], bevel=0.006, parent=tuk)

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.05, 6.18), loc2=(1.60, 2.55, 4.70))

    setup_studio_and_export(
        root,
        city_slug="bangkok",
        opts=opts,
        sky_top="#6cb0ec",
        sky_mid="#cae6f8",
        sky_bot="#f7eedf",
        ortho_scale=13.6,
        target_z=1.80,
    )


if __name__ == "__main__":
    build_bangkok_diorama()
