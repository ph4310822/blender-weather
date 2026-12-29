"""New York (纽约) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Empire State Building (帝国大厦) — unmistakable Art Deco Indiana-limestone stepped skyscraper
                (z = 0..5.56) with vertical silver aluminum mullions, glowing warm office windows, terraced upper
                setbacks, illuminated Art Deco crown mast, and glowing golden beacon spire
  - Back-Right: Statue of Liberty (自由女神像) — Hudson harbor sea-wall + 11-point Fort Wood star stone plinth,
                Neoclassical rusticated granite pedestal, oxidized verdigris-green copper robed figure with 7-ray
                crown, inscribed tablet, and raised right arm holding a glowing golden torch (z ≈ 3.48)
  - Front-Ctr:  SoHo / Greenwich Village Red-Brick Corner Brownstone & Diner (NYC DINER / SOHO / DELI / BROADWAY / VILLAGE)
                with terracotta red brick, cream stone lintels, iconic black wrought-iron external fire escape stairs,
                rooftop wooden NYC water tower, red-white striped diner awning (y >= -1.12), warm neon windows,
                360° back courtyard detail, and 4 warm globe street/porch lanterns (Anim_Lantern_0..3)
  - Elevated:   NYC MTA Stainless-Steel Subway Elevated Train (brushed steel + MTA blue stripe) + autumn planters
  - Street:     NYC black-and-green subway globe totem ('M'), classic steel NYC bus shelter on LEFT (-2.25, -3.25),
                autumn golden honey locust trees, iconic NYC Yellow Cab with black-white checker band (Anim_Car_Taxi),
                and classic white-and-blue MTA shuttle van (Anim_Car_KeiVan)

Outputs:
  models/newyork.blend, models/newyork.glb, models/newyork_preview.png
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
# Procedural Textures & Native CoreText New York Signage
# ---------------------------------------------------------------------------
def generate_newyork_textures():
    textures = generate_common_textures(seed=212, sidewalk_tint=(0.78, 0.79, 0.81))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): NYC DINER
    textures["ny_main_sign"] = make_cjk_sign_image(
        "Tex_NY_Main_Sign",
        "NYC DINER",
        bg_hex="#9c1c24",
        fg_hex="#fff2c2",
        border_hex="#f2b838",
        width=512,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): SOHO
    textures["ny_vert_sign"] = make_cjk_sign_image(
        "Tex_NY_Vert_Sign",
        "SOHO",
        bg_hex="#132645",
        fg_hex="#ffd859",
        border_hex="#5ec4ff",
        width=192,
        height=440,
        vertical=True,
        font_style="sans",
    )
    # 3. Upper Corner Neon (Mat_Neon_Cyan): DELI
    textures["ny_cyan_sign"] = make_cjk_sign_image(
        "Tex_NY_Cyan_Sign",
        "DELI",
        bg_hex="#0c203c",
        fg_hex="#68f4ff",
        border_hex="#36e2ff",
        width=360,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): BROADWAY
    textures["ny_side_sign"] = make_cjk_sign_image(
        "Tex_NY_Side_Sign",
        "BROADWAY",
        bg_hex="#7c1532",
        fg_hex="#fff4d4",
        border_hex="#ff729c",
        width=480,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): VILLAGE
    textures["ny_back_sign"] = make_cjk_sign_image(
        "Tex_NY_Back_Sign",
        "VILLAGE",
        bg_hex="#23194d",
        fg_hex="#fff0c0",
        border_hex="#b272ff",
        width=440,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 6. NYC Subway Emblem Totem (Mat_Metro_Logo): M
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_NY_MTA",
        "M",
        bg_hex="#146b3a",
        fg_hex="#ffffff",
        border_hex="#e8edf2",
    )
    return textures


def replace_mat(M, key, name, *args, **kwargs):
    old = M.get(key)
    if old is not None:
        bpy.data.materials.remove(old, do_unlink=True)
    M[key] = make_mat(name, *args, **kwargs)


def create_newyork_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#9c7252", soil_dark_hex="#524642", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.18

    # Stainless-steel NYC MTA subway body (replace in-place to avoid .001 suffix!)
    replace_mat(M, "train_body", "Mat_Train_Body", hex_col("#d5dce4"), roughness=0.22, metallic=0.58, coat=0.35)

    # Empire State Building glass & silver aluminum mullions
    replace_mat(M, "pa_glass", "Mat_PA_Glass", hex_col("#2d455e"), roughness=0.16, metallic=0.26, specular=0.78, coat=0.45)
    replace_mat(M, "bamboo_glass", "Mat_Bamboo_Glass", hex_col("#3a6382"), roughness=0.15, metallic=0.24, specular=0.80, coat=0.50)
    replace_mat(M, "pa_steel", "Mat_PA_Steel", hex_col("#dfe6ef"), roughness=0.24, metallic=0.68, specular=0.72)

    # Warm amber-gold glowing porch/street lanterns (preserve exact Mat_Lantern_Red contract name!)
    replace_mat(
        M,
        "lantern_red",
        "Mat_Lantern_Red",
        hex_col("#ffbe5c"),
        roughness=0.26,
        emission_color=hex_col("#ff9c38"),
        emission_strength=2.8 if night_mode else 0.32,
    )

    # Make golden torch/crown LEDs rich warm gold even in daylight for Statue of Liberty's iconic torch!
    replace_mat(
        M,
        "cbd_led_gold",
        "Mat_CBD_LED_Gold",
        hex_col("#ffbf2e"),
        roughness=0.20,
        metallic=0.30,
        emission_color=hex_col("#ffc845"),
        emission_strength=2.8 if night_mode else 0.72,
    )

    M.update({
        # Empire State Art Deco Limestone & Bronze
        "esb_limestone": make_mat("Mat_NY_ESB_Limestone", hex_col("#ded7c8"), roughness=0.58, specular=0.24),
        "esb_limestone_dark": make_mat("Mat_NY_ESB_LimestoneDark", hex_col("#b8b0a0"), roughness=0.64, specular=0.20),
        "esb_bronze": make_mat("Mat_NY_Bronze", hex_col("#8f6f3b"), roughness=0.34, metallic=0.62),

        # Statue of Liberty Pedestal & Oxidized Verdigris Copper
        "lib_granite": make_mat("Mat_NY_Lib_Granite", hex_col("#cfc6b4"), roughness=0.66, specular=0.20),
        "lib_granite_dark": make_mat("Mat_NY_Lib_GraniteDark", hex_col("#9c9384"), roughness=0.72),
        "lib_verdigris": make_mat("Mat_NY_Lib_Verdigris", hex_col("#62b89e"), roughness=0.40, metallic=0.28, specular=0.44),
        "lib_verdigris_hi": make_mat("Mat_NY_Lib_VerdigrisHi", hex_col("#84d4ba"), roughness=0.36, metallic=0.24, specular=0.48),
        "lib_harbor": make_mat("Mat_NY_Harbor_Water", hex_col("#277594"), roughness=0.12, metallic=0.10, specular=0.82, coat=0.62),

        # SoHo / Greenwich Village Brownstone & Diner
        "ny_brick": make_mat("Mat_NY_Red_Brick", hex_col("#a63c2d"), roughness=0.72, specular=0.18),
        "ny_brick_trim": make_mat("Mat_NY_Stone_Lintel", hex_col("#e8dfd0"), roughness=0.60, specular=0.22),
        "ny_diner_green": make_mat("Mat_NY_Diner_Green", hex_col("#194538"), roughness=0.34, metallic=0.18, coat=0.30),
        "ny_awning_red": make_mat("Mat_NY_Awning_Red", hex_col("#c82628"), roughness=0.52),
        "ny_awning_white": make_mat("Mat_NY_Awning_White", hex_col("#f5f2ea"), roughness=0.54),
        "ny_iron": make_mat("Mat_NY_Wrought_Iron", hex_col("#1e232c"), roughness=0.38, metallic=0.58),
        "ny_cedar": make_mat("Mat_NY_Cedar_Wood", hex_col("#8c5e3c"), roughness=0.74),

        # Signage (exact WebGL emissive contract names!)
        "ny_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#9c1c24"), roughness=0.24, emission_strength=em_sign, image=textures["ny_main_sign"], image_emission=True),
        "ny_vert_sign": make_mat("Mat_PA_Sign", hex_col("#132645"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["ny_vert_sign"], image_emission=True),
        "ny_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#0c203c"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["ny_cyan_sign"], image_emission=True),
        "ny_side_sign": make_mat("Mat_Neon_Pink", hex_col("#7c1532"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["ny_side_sign"], image_emission=True),
        "ny_back_sign": make_mat("Mat_Neon_Purple", hex_col("#23194d"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["ny_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#146b3a"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # NYC Transit & Vehicles
        "mta_blue": make_mat("Mat_NY_MTA_Blue", hex_col("#1459b8"), roughness=0.24, metallic=0.18, coat=0.48),
        "subway_green": make_mat("Mat_NY_Subway_Green", hex_col("#167844"), roughness=0.30, metallic=0.25),
        "subway_globe": make_mat(
            "Mat_NY_Subway_Globe",
            hex_col("#46e88c"),
            roughness=0.18,
            emission_color=hex_col("#36f586"),
            emission_strength=2.4 if night_mode else 0.45,
        ),
        "nyc_taxi_yellow": make_mat("Mat_NY_Taxi_Yellow", hex_col("#f5be18"), roughness=0.20, coat=0.60),
        "nyc_checker_black": make_mat("Mat_NY_Checker_Black", hex_col("#1b1f26"), roughness=0.36),

        # Autumn Golden Honey Locust Foliage
        "autumn_gold": make_mat("Mat_NY_Autumn_Gold", hex_col("#e8aa24"), roughness=0.60),
        "autumn_amber": make_mat("Mat_NY_Autumn_Amber", hex_col("#d97e26"), roughness=0.62),
        "autumn_sun": make_mat("Mat_NY_Autumn_Sun", hex_col("#f5cb46"), roughness=0.58),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Empire State Building (帝国大厦 — Art Deco Stepped Skyscraper)
# ---------------------------------------------------------------------------
def build_empire_state_building(root, M):
    # Centered at (-2.38, 1.18, 0.0), base 1.54 x 1.38 -> y_max = 1.87 <= 2.42, clear of viaduct & Liberty!
    eg = make_empty("Landmark_Empire_State", location=(-2.38, 1.18, 0.0), parent=root)

    # 1. Five-Story Art Deco Limestone Podium (z = 0.0 .. 0.68)
    box_obj("ESB_Plinth", (0.0, 0.0, 0.06), (1.56, 1.40, 0.12), M["esb_limestone_dark"], bevel=0.016, parent=eg)
    box_obj("ESB_Podium", (0.0, 0.0, 0.38), (1.48, 1.32, 0.56), M["esb_limestone"], bevel=0.018, parent=eg)
    box_obj("ESB_Podium_Cornice", (0.0, 0.0, 0.67), (1.52, 1.36, 0.055), M["esb_limestone_dark"], bevel=0.012, parent=eg)

    # Recessed Bronze-Framed Fifth Ave Entrance Portals & Illuminated Lobby Bays (all 4 sides)
    for tag, loc, dims in (
        ("F", (0.0, -0.665, 0.30), (0.88, 0.036, 0.38)),
        ("B", (0.0,  0.665, 0.30), (0.88, 0.036, 0.38)),
        ("R", ( 0.745, 0.0, 0.30), (0.036, 0.78, 0.38)),
        ("L", (-0.745, 0.0, 0.30), (0.036, 0.78, 0.38)),
    ):
        box_obj(f"ESB_LobbyFrame_{tag}", loc, dims, M["esb_bronze"], bevel=0.008, parent=eg)
        gl_dims = (dims[0] * 0.88, dims[1] + 0.010, dims[2] * 0.80) if tag in ("F", "B") else (dims[0] + 0.010, dims[1] * 0.88, dims[2] * 0.80)
        box_obj(f"ESB_LobbyGlass_{tag}", loc, gl_dims, M["podium_glass"], bevel=0.004, parent=eg)
    # Fifth Ave Bronze Entrance Marquee Canopy on front (-Y) and right (+X)
    box_obj("ESB_MarqueeF", (0.0, -0.74, 0.47), (0.56, 0.16, 0.045), M["esb_bronze"], bevel=0.008, parent=eg)
    box_obj("ESB_MarqueeR", (0.82, 0.0, 0.47), (0.16, 0.50, 0.045), M["esb_bronze"], bevel=0.008, parent=eg)

    # 2. First Stepped Art Deco Wing Base (z = 0.68 .. 1.38)
    box_obj("ESB_Tier1_Core", (0.0, 0.0, 1.03), (1.30, 1.14, 0.70), M["esb_limestone"], bevel=0.016, parent=eg)
    # Recessed notch piers on East/West corners giving the classic Empire State setback profile
    box_obj("ESB_Tier1_WingX", (0.0, 0.0, 1.00), (1.36, 0.76, 0.64), M["esb_limestone"], bevel=0.014, parent=eg)
    box_obj("ESB_Tier1_Cap",   (0.0, 0.0, 1.38), (1.34, 1.18, 0.05), M["esb_limestone_dark"], bevel=0.010, parent=eg)

    # 3. Iconic Main Shaft with Cruciform Notched Setback Wings (z = 1.38 .. 3.48)
    # Central tall mass + protruding side pavilions
    box_obj("ESB_Shaft_Main",  (0.0, 0.0, 2.43), (0.98, 0.84, 2.10), M["esb_limestone"], bevel=0.016, parent=eg)
    box_obj("ESB_Shaft_WingX", (0.0, 0.0, 2.30), (1.10, 0.48, 1.84), M["esb_limestone"], bevel=0.014, parent=eg)
    box_obj("ESB_Shaft_WingY", (0.0, 0.0, 2.38), (0.58, 0.94, 2.00), M["esb_limestone"], bevel=0.014, parent=eg)

    # Recessed dark steel spandrel glazing bays + crisp vertical silver aluminum mullions (Art Deco verticality!)
    def add_artdeco_facade(tag, w, d, z_bot, z_top, x_cols, y_cols):
        h = z_top - z_bot
        zc = 0.5 * (z_bot + z_top)
        # Front & Back (-Y / +Y)
        for sign_y, sy_tag in ((-1.0, "F"), (1.0, "B")):
            py = sign_y * (d / 2.0 + 0.004)
            for cx in x_cols:
                # Recessed vertical glass slot + flanking silver aluminum mullions
                box_obj(f"ESB_Slot_{tag}_{sy_tag}_{cx:.2f}", (cx, py, zc), (0.095, 0.014, h - 0.06), M["pa_glass"], bevel=0.002, parent=eg)
                for mx in (-0.052, 0.052):
                    box_obj(f"ESB_Mul_{tag}_{sy_tag}_{cx:.2f}_{mx:.2f}", (cx + mx, py + sign_y * 0.008, zc), (0.018, 0.020, h - 0.04), M["pa_steel"], bevel=0.003, parent=eg)
        # Left & Right (-X / +X)
        for sign_x, sx_tag in ((-1.0, "L"), (1.0, "R")):
            px = sign_x * (w / 2.0 + 0.004)
            for cy in y_cols:
                box_obj(f"ESB_Slot_{tag}_{sx_tag}_{cy:.2f}", (px, cy, zc), (0.014, 0.095, h - 0.06), M["pa_glass"], bevel=0.002, parent=eg)
                for my in (-0.052, 0.052):
                    box_obj(f"ESB_Mul_{tag}_{sx_tag}_{cy:.2f}_{my:.2f}", (px + sign_x * 0.008, cy + my, zc), (0.020, 0.018, h - 0.04), M["pa_steel"], bevel=0.003, parent=eg)

    add_artdeco_facade("T1", 1.30, 1.14, 0.72, 1.35, (-0.42, -0.14, 0.14, 0.42), (-0.34, 0.0, 0.34))
    add_artdeco_facade("Main", 0.98, 0.84, 1.44, 3.44, (-0.34, -0.11, 0.11, 0.34), (-0.28, 0.0, 0.28))

    # Glowing Warm Office Windows across all 4 facades (staggered urban night rhythm)
    rng = random.Random(2120)
    for row_i in range(11):
        wz = 1.54 + row_i * 0.175
        for cx in (-0.34, -0.11, 0.11, 0.34):
            for sign_y, sy_tag in ((-1.0, "F"), (1.0, "B")):
                if rng.random() < 0.64:
                    wmat = M["window_lit_warm"] if (row_i + int(cx * 10)) % 2 == 0 else M["window_lit_soft"]
                    py = sign_y * (0.476 if abs(cx) < 0.22 else 0.428)
                    box_obj(f"ESB_WinY_{sy_tag}_{row_i}_{cx:.2f}", (cx, py, wz), (0.072, 0.012, 0.062), wmat, bevel=0.002, parent=eg)
        for cy in (-0.28, 0.0, 0.28):
            for sign_x, sx_tag in ((-1.0, "L"), (1.0, "R")):
                if rng.random() < 0.64:
                    wmat = M["window_lit_warm"] if row_i % 2 == 0 else M["window_lit_soft"]
                    px = sign_x * (0.556 if abs(cy) < 0.18 else 0.498)
                    box_obj(f"ESB_WinX_{sx_tag}_{row_i}_{cy:.2f}", (px, cy, wz), (0.012, 0.072, 0.062), wmat, bevel=0.002, parent=eg)

    # 4. Terraced Upper Art Deco Setbacks & 86th-Floor Observatory (z = 3.48 .. 4.38)
    box_obj("ESB_Setback1_Cap", (0.0, 0.0, 3.48), (1.02, 0.88, 0.055), M["esb_limestone_dark"], bevel=0.012, parent=eg)
    box_obj("ESB_Tier2",        (0.0, 0.0, 3.74), (0.76, 0.66, 0.50), M["esb_limestone"], bevel=0.016, parent=eg)
    add_artdeco_facade("T2", 0.76, 0.66, 3.52, 3.96, (-0.22, 0.0, 0.22), (-0.18, 0.18))
    # Illuminated 86th-Floor Art Deco LED Crown Band #1 (Cyan + Gold signature ESB tower lights!)
    box_obj("ESB_LED_Band1",    (0.0, 0.0, 3.98), (0.80, 0.70, 0.045), M["cbd_led_cyan"], bevel=0.008, parent=eg)

    box_obj("ESB_Tier3",        (0.0, 0.0, 4.18), (0.56, 0.50, 0.36), M["esb_limestone"], bevel=0.014, parent=eg)
    box_obj("ESB_Obs_Glass",    (0.0, 0.0, 4.24), (0.58, 0.52, 0.11), M["bamboo_glass"], bevel=0.006, parent=eg)
    box_obj("ESB_LED_Band2",    (0.0, 0.0, 4.36), (0.60, 0.54, 0.045), M["cbd_led_gold"], bevel=0.008, parent=eg)

    # 5. Iconic 102nd-Floor Illuminated Art Deco Mooring Mast & Glowing Beacon Spire (z = 4.38 .. 5.56)
    cyl_obj("ESB_Mast_Base",    (0.0, 0.0, 4.46), 0.24, 0.16, M["esb_limestone"], vertices=16, radius2=0.20, parent=eg)
    cyl_obj("ESB_Mast_Glass",   (0.0, 0.0, 4.68), 0.18, 0.32, M["bamboo_glass"], vertices=16, radius2=0.145, parent=eg)
    # 8 Vertical Art Deco silver aluminum fins wrapping the cylindrical mast
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi
        fx, fy = math.cos(ang) * 0.175, math.sin(ang) * 0.175
        box_obj(f"ESB_MastFin_{k}", (fx, fy, 4.68), (0.036, 0.022, 0.34), M["pa_steel"], bevel=0.004, rotation=(0, 0, ang), parent=eg)
    cyl_obj("ESB_Mast_LED",     (0.0, 0.0, 4.86), 0.165, 0.055, M["cbd_led_magenta"], vertices=16, parent=eg)
    cyl_obj("ESB_Mast_Dome",    (0.0, 0.0, 4.94), 0.15, 0.11, M["pa_steel"], vertices=16, radius2=0.075, parent=eg)
    cyl_obj("ESB_Spire_Low",    (0.0, 0.0, 5.14), 0.042, 0.32, M["pa_steel"], vertices=12, radius2=0.022, parent=eg)
    cyl_obj("ESB_Spire_Ring",   (0.0, 0.0, 5.16), 0.068, 0.028, M["cbd_led_gold"], vertices=14, parent=eg)
    cyl_obj("ESB_Spire_Needle", (0.0, 0.0, 5.42), 0.018, 0.26, M["pa_steel"], vertices=10, radius2=0.005, parent=eg)
    sphere_obj("ESB_Spire_Beacon", (0.0, 0.0, 5.56), 0.034, M["cbd_led_gold"], subdivisions=2, parent=eg)

    return eg


# ---------------------------------------------------------------------------
# Landmark #2: Statue of Liberty (自由女神像 — Star Pedestal & Glowing Torch)
# ---------------------------------------------------------------------------
def build_statue_of_liberty(root, M):
    # Centered at (0.34, 1.38, 0.0), footprint 1.40 x 1.40 -> y_max = 2.08 <= 2.42, clear of brownstone & viaduct!
    lg = make_empty("Landmark_Statue_Of_Liberty", location=(0.34, 1.38, 0.0), parent=root)

    # 1. Liberty Island Harbor Promenade & Hudson Bay Water Trim
    box_obj("Lib_SeaWall", (0.0, 0.0, 0.05), (1.40, 1.40, 0.10), M["lib_granite_dark"], bevel=0.016, parent=lg)
    box_obj("Lib_Water",   (0.0, 0.0, 0.095), (1.28, 1.28, 0.025), M["lib_harbor"], bevel=0.004, parent=lg)

    # 2. Iconic 11-Pointed Fort Wood Star-Shaped Granite Plinth (z = 0.09 .. 0.46)
    star_pts = []
    n_pts = 11
    for i in range(n_pts * 2):
        ang = (i / float(n_pts * 2)) * 2.0 * math.pi + math.pi / 11.0
        rad = 0.62 if (i % 2 == 0) else 0.45
        star_pts.append((math.cos(ang) * rad, math.sin(ang) * rad))
    extruded_rounded_poly("Lib_Star_Base", star_pts, 0.09, 0.40, M["lib_granite"], parent=lg, bevel=0.012, bevel_segments=2)
    star_pts_inner = [(x * 0.84, y * 0.84) for (x, y) in star_pts]
    extruded_rounded_poly("Lib_Star_Cap", star_pts_inner, 0.40, 0.49, M["lib_granite_dark"], parent=lg, bevel=0.010, bevel_segments=2)

    # 3. Stepped Neoclassical Granite Pedestal (z = 0.49 .. 1.72)
    box_obj("Lib_Ped_Step1", (0.0, 0.0, 0.64), (0.76, 0.76, 0.30), M["lib_granite"], bevel=0.016, parent=lg)
    box_obj("Lib_Ped_Core",  (0.0, 0.0, 1.12), (0.62, 0.62, 0.68), M["lib_granite"], bevel=0.016, parent=lg)
    # Classical recessed portico arches & vertical pilasters on all 4 sides
    for side_tag, pos, dim_w, dim_d in (
        ("F", (0.0, -0.315, 1.22), 0.36, 0.028),
        ("B", (0.0,  0.315, 1.22), 0.36, 0.028),
        ("R", ( 0.315, 0.0, 1.22), 0.028, 0.36),
        ("L", (-0.315, 0.0, 1.22), 0.028, 0.36),
    ):
        box_obj(f"Lib_PorticoGlow_{side_tag}", pos, (dim_w, dim_d, 0.22), M["window_lit_soft"], bevel=0.004, parent=lg)
        for off in (-0.12, 0.0, 0.12):
            ppos = (off, pos[1], 1.22) if side_tag in ("F", "B") else (pos[0], off, 1.22)
            pdim = (0.028, 0.042, 0.24) if side_tag in ("F", "B") else (0.042, 0.028, 0.24)
            box_obj(f"Lib_Col_{side_tag}_{off:.2f}", ppos, pdim, M["lib_granite_dark"], bevel=0.004, parent=lg)
    # Pedestal Cornice Balcony & Statue Plinth
    box_obj("Lib_Ped_Cornice", (0.0, 0.0, 1.52), (0.74, 0.74, 0.085), M["lib_granite_dark"], bevel=0.016, parent=lg)
    box_obj("Lib_Ped_Top",     (0.0, 0.0, 1.64), (0.54, 0.54, 0.16), M["lib_granite"], bevel=0.014, parent=lg)
    # Subtle golden architectural uplight rim on pedestal terrace
    box_obj("Lib_Ped_LED",     (0.0, 0.0, 1.57), (0.66, 0.66, 0.024), M["cbd_led_gold"], bevel=0.004, parent=lg)

    # 4. Lady Liberty Sculpted Oxidized Verdigris-Green Copper Statue (z = 1.72 .. 3.68)
    # Oriented +38° toward hero camera (+X, -Y) so her crown, tablet, and raised golden torch rise cleanly above viaduct!
    statue = make_empty("Lib_Copper_Statue", location=(0.0, 0.0, 1.72), parent=lg)
    statue.rotation_euler = (0.0, 0.0, math.radians(38.0))

    # Draped neoclassical copper robe (graceful multi-segment sculpted silhouette)
    cyl_obj("Lib_Robe_Base",  (0.0, 0.0, 0.26), 0.225, 0.52, M["lib_verdigris"], vertices=18, radius2=0.175, parent=statue)
    cyl_obj("Lib_Robe_Mid",   (0.0, 0.0, 0.64), 0.175, 0.34, M["lib_verdigris"], vertices=18, radius2=0.145, parent=statue)
    cyl_obj("Lib_Torso",      (0.0, 0.0, 0.94), 0.142, 0.30, M["lib_verdigris_hi"], vertices=16, radius2=0.125, parent=statue)
    # Flowing diagonal toga folds & skirt pleats
    for fi in range(6):
        ang = (fi / 6.0) * 2.0 * math.pi + 0.3
        fx, fy = math.cos(ang) * 0.17, math.sin(ang) * 0.17
        pts = [(fx * 1.15, fy * 1.15, 0.04), (fx * 0.95, fy * 0.95, 0.42), (fx * 0.78, fy * 0.78, 0.82)]
        tube_curve(f"Lib_RobePleat_{fi}", pts, 0.036, M["lib_verdigris_hi"] if fi % 2 == 0 else M["lib_verdigris"], parent=statue, bevel_res=3)
    # Draped diagonal sash across torso
    sash_pts = [(-0.12, -0.07, 1.05), (-0.02, -0.13, 0.88), (0.11, -0.10, 0.72), (0.15, 0.02, 0.56)]
    tube_curve("Lib_Toga_Sash", sash_pts, 0.034, M["lib_verdigris_hi"], parent=statue, bevel_res=3)

    # Shoulders, Neck & Sculpted Head
    sphere_obj("Lib_Shoulders", (0.0, 0.0, 1.06), (0.165, 0.115, 0.075), M["lib_verdigris"], subdivisions=2, parent=statue)
    cyl_obj("Lib_Neck", (0.0, 0.0, 1.14), 0.048, 0.10, M["lib_verdigris_hi"], vertices=12, parent=statue)
    sphere_obj("Lib_Head", (0.0, -0.01, 1.24), (0.088, 0.095, 0.108), M["lib_verdigris_hi"], subdivisions=3, parent=statue)
    sphere_obj("Lib_HairBun", (0.0, 0.068, 1.23), (0.064, 0.056, 0.060), M["lib_verdigris"], subdivisions=2, parent=statue)

    # Iconic 7-Ray Spiked Verdigris Crown!
    cyl_obj("Lib_CrownBand", (0.0, -0.01, 1.30), 0.096, 0.036, M["lib_verdigris"], vertices=16, parent=statue)
    for r_i in range(7):
        # Fan 7 rays cleanly across the front/upper arc (-75° to +75° from vertical)
        t = (r_i - 3) / 3.0
        tilt = t * math.radians(66.0)
        rx = math.sin(tilt) * 0.145
        rz = 1.32 + math.cos(tilt) * 0.115
        ry = -0.045 - (1.0 - abs(t)) * 0.025
        cyl_obj(
            f"Lib_CrownRay_{r_i}",
            (rx, ry, rz),
            0.015,
            0.145,
            M["lib_verdigris_hi"],
            vertices=8,
            radius2=0.003,
            rotation=(math.radians(-16), tilt, 0.0),
            parent=statue,
        )

    # Left Draped Arm & Inscribed Declaration Tablet (held proudly on her left side, +X in local facing -Y!)
    left_arm_pts = [(0.13, -0.02, 1.05), (0.18, -0.05, 0.88), (0.15, -0.11, 0.82)]
    tube_curve("Lib_LeftArm", left_arm_pts, 0.044, M["lib_verdigris"], parent=statue, bevel_res=3)
    box_obj("Lib_Tablet", (0.16, -0.135, 0.87), (0.145, 0.042, 0.21), M["lib_verdigris_hi"], bevel=0.008, rotation=(math.radians(8), math.radians(-14), math.radians(-18)), parent=statue)
    box_obj("Lib_TabletTrim", (0.162, -0.150, 0.87), (0.11, 0.016, 0.16), M["esb_bronze"], bevel=0.004, rotation=(math.radians(8), math.radians(-14), math.radians(-18)), parent=statue)

    # Raised Right Arm & Bright Glowing Golden Torch (on her right side, -X in local facing -Y!)
    right_arm_pts = [(-0.13, -0.02, 1.06), (-0.17, -0.03, 1.28), (-0.16, -0.04, 1.54)]
    tube_curve("Lib_RightArm", right_arm_pts, 0.044, M["lib_verdigris"], parent=statue, bevel_res=3, radii=[1.15, 0.92, 0.78])
    # Torch Handle, Gallery Balcony & Glowing Golden Flame (z_local = 1.54..1.90 -> z_world = 3.12..3.48!)
    cyl_obj("Lib_Torch_Handle",  (-0.16, -0.04, 1.62), 0.026, 0.18, M["esb_bronze"], vertices=12, radius2=0.042, parent=statue)
    cyl_obj("Lib_Torch_Balcony", (-0.16, -0.04, 1.71), 0.072, 0.044, M["lib_verdigris"], vertices=14, parent=statue)
    # Sculpted glowing golden torch flame (Mat_CBD_LED_Gold — bold & radiant!)
    sphere_obj("Lib_Torch_FlameBase", (-0.16, -0.04, 1.80), (0.072, 0.072, 0.098), M["cbd_led_gold"], subdivisions=3, parent=statue)
    cyl_obj("Lib_Torch_FlameTip",     (-0.16, -0.04, 1.90), 0.056, 0.145, M["cbd_led_gold"], vertices=12, radius2=0.008, parent=statue)

    return lg


# ---------------------------------------------------------------------------
# Hero Street Building: SoHo / Greenwich Village Red-Brick Brownstone & Diner
# ---------------------------------------------------------------------------
def build_soho_brownstone_diner(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.12, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # All awnings, tables & lanterns strictly at y >= -1.12!
    hg = make_empty("Hero_SoHo_Brownstone", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.12, 1.08
    H_g, H_u = 0.78, 0.98

    # 1. Ground Floor: Classic NYC Cast-Iron & Emerald-Green Corner Diner & Deli
    box_obj("NY_Ground_Core", (0.0, 0.04, H_g / 2.0), (W - 0.04, D - 0.10, H_g), M["ny_diner_green"], bevel=0.018, parent=hg)
    # Warm glowing retro Diner & Deli plate-glass showcase windows + recessed front door
    box_obj("NY_Diner_WinL",  (-0.54, -D / 2.0 + 0.02, 0.40), (0.68, 0.045, 0.50), M["podium_glass"], bevel=0.008, parent=hg)
    box_obj("NY_Diner_WinR",  ( 0.54, -D / 2.0 + 0.02, 0.40), (0.68, 0.045, 0.50), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("NY_Diner_Door",  ( 0.00, -D / 2.0 + 0.01, 0.36), (0.30, 0.050, 0.62), M["ny_iron"], bevel=0.008, parent=hg)
    box_obj("NY_Diner_DoorG", ( 0.00, -D / 2.0 - 0.005, 0.40), (0.21, 0.024, 0.44), M["shop_interior"], bevel=0.004, parent=hg)
    # Cast-iron SoHo storefront pilasters
    for px in (-0.98, -0.18, 0.18, 0.98):
        box_obj(f"NY_Pilaster_{px:.2f}", (px, -D / 2.0 + 0.01, H_g / 2.0), (0.10, 0.10, H_g), M["ny_iron"], bevel=0.010, parent=hg)

    # Classic Red-and-White Striped NYC Diner Awning (outer edge y_local = -0.71 -> y_world = -0.93 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["ny_awning_red"] if si % 2 == 0 else M["ny_awning_white"]
        box_obj(f"NY_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.10), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Sidewalk Diner Bistro Tables & Coffee Cups (y_local = -0.68 -> y_world = -0.90 >= -1.12, clear of Ped_2!)
    for idx, tx in enumerate((-0.62, 0.42)):
        ty = -D / 2.0 - 0.14
        cyl_obj(f"NY_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["ny_brick_trim"], vertices=16, parent=hg)
        cyl_obj(f"NY_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["ny_iron"], vertices=10, parent=hg)
        cyl_obj(f"NY_Coffee_{idx}",   (tx - 0.025, ty, 0.228), 0.020, 0.048, M["ny_awning_white"], vertices=10, parent=hg)
        for dx, smat in ((-0.13, M["stool_red"]), (0.13, M["ny_diner_green"])):
            cyl_obj(f"NY_Chair_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # 2. Upper Floor: Terracotta Red-Brick SoHo Brownstone with Stone Lintels & Cornice
    z_u = H_g + H_u / 2.0
    box_obj("NY_Upper_Brick", (0.0, 0.0, z_u), (W, D, H_u), M["ny_brick"], bevel=0.020, parent=hg)
    box_obj("NY_Mid_Ledge",   (0.0, 0.0, H_g + 0.02), (W + 0.07, D + 0.07, 0.068), M["ny_brick_trim"], bevel=0.014, parent=hg)
    # Ornate projecting brownstone roof cornice
    box_obj("NY_Roof_Cornice",(0.0, 0.0, H_g + H_u + 0.03), (W + 0.14, D + 0.14, 0.095), M["ny_brick_trim"], bevel=0.018, parent=hg)
    for bi in range(11):
        bx = -0.95 + bi * 0.19
        box_obj(f"NY_Bracket_{bi}", (bx, -D / 2.0 - 0.045, H_g + H_u - 0.035), (0.042, 0.065, 0.065), M["ny_brick_trim"], bevel=0.006, parent=hg)

    # Front Brownstone Sash Windows with Carved Stone Lintels & Sills (3 bays)
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"NY_WinFrame_{bi}",  (bx, -D / 2.0 - 0.008, z_u + 0.05), (0.36, 0.032, 0.50), M["ny_iron"], bevel=0.006, parent=hg)
        box_obj(f"NY_WinGlass_{bi}",  (bx, -D / 2.0 - 0.018, z_u + 0.05), (0.29, 0.020, 0.42), wmat, bevel=0.004, parent=hg)
        box_obj(f"NY_WinSash_{bi}",   (bx, -D / 2.0 - 0.026, z_u + 0.06), (0.30, 0.014, 0.022), M["ny_iron"], bevel=0.002, parent=hg)
        box_obj(f"NY_WinLintel_{bi}", (bx, -D / 2.0 - 0.025, z_u + 0.32), (0.44, 0.065, 0.065), M["ny_brick_trim"], bevel=0.008, parent=hg)
        box_obj(f"NY_WinSill_{bi}",   (bx, -D / 2.0 - 0.028, z_u - 0.21), (0.42, 0.072, 0.046), M["ny_brick_trim"], bevel=0.008, parent=hg)

    # 3. Iconic Black Wrought-Iron External NYC Fire Escape across Front Facade!
    fe_y = -D / 2.0 - 0.095  # y_local = -0.635 -> y_world = -0.855 (well inside curb!)
    # Fire escape balcony deck spanning left & center bays
    box_obj("NY_FE_Deck",    (-0.28, fe_y, H_g + 0.22), (1.16, 0.16, 0.026), M["ny_iron"], bevel=0.004, parent=hg)
    box_obj("NY_FE_RailTop", (-0.28, fe_y - 0.07, H_g + 0.44), (1.16, 0.022, 0.022), M["ny_iron"], bevel=0.004, parent=hg)
    box_obj("NY_FE_RailMid", (-0.28, fe_y - 0.07, H_g + 0.33), (1.16, 0.016, 0.016), M["ny_iron"], bevel=0.003, parent=hg)
    for fi in range(10):
        fx = -0.82 + fi * 0.12
        cyl_obj(f"NY_FE_Bar_{fi}", (fx, fe_y - 0.07, H_g + 0.33), 0.008, 0.22, M["ny_iron"], vertices=6, parent=hg)
    # Iconic diagonal iron fire escape staircase climbing from 2nd floor landing up to roofline!
    tube_curve("NY_FE_StairRail1", [(-0.78, fe_y - 0.02, H_g + 0.24), (0.18, fe_y - 0.02, H_g + H_u + 0.02)], 0.013, M["ny_iron"], parent=hg, bevel_res=2)
    tube_curve("NY_FE_StairRail2", [(-0.78, fe_y - 0.08, H_g + 0.36), (0.18, fe_y - 0.08, H_g + H_u + 0.14)], 0.011, M["ny_iron"], parent=hg, bevel_res=2)
    # Iron rungs / steps along the diagonal stair
    for si in range(7):
        t = (si + 0.5) / 7.0
        sx = -0.78 + t * 0.96
        sz = H_g + 0.24 + t * (H_u - 0.22)
        box_obj(f"NY_FE_Step_{si}", (sx, fe_y - 0.02, sz), (0.06, 0.08, 0.014), M["ny_iron"], bevel=0.002, parent=hg)

    # Right Side Elevation (facing Road B): Brick windows + stone lintels + ground deli showcase
    box_obj("NY_SideWin_U", (W / 2.0 + 0.008, 0.02, z_u + 0.05), (0.032, 0.42, 0.48), M["ny_iron"], bevel=0.006, parent=hg)
    box_obj("NY_SideGl_U",  (W / 2.0 + 0.018, 0.02, z_u + 0.05), (0.020, 0.34, 0.40), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("NY_SideLin_U", (W / 2.0 + 0.024, 0.02, z_u + 0.31), (0.058, 0.48, 0.060), M["ny_brick_trim"], bevel=0.008, parent=hg)
    box_obj("NY_SideWin_G", (W / 2.0 - 0.01,  0.04, 0.40), (0.038, 0.48, 0.46), M["podium_glass"], bevel=0.006, parent=hg)

    # 4. Rooftop Parapet + Iconic Wooden NYC Cedar Water Tower on Iron Stilts!
    z_r = H_g + H_u + 0.075
    box_obj("NY_Roof_Deck",    (0.0, 0.0, z_r), (W - 0.12, D - 0.12, 0.04), M["viaduct_dark"], bevel=0.008, parent=hg)
    box_obj("NY_Parapet_F",    (0.0, -D / 2.0 + 0.04, z_r + 0.08), (W, 0.08, 0.16), M["ny_brick"], bevel=0.010, parent=hg)
    box_obj("NY_Parapet_B",    (0.0,  D / 2.0 - 0.04, z_r + 0.08), (W, 0.08, 0.16), M["ny_brick"], bevel=0.010, parent=hg)
    box_obj("NY_Parapet_L",    (-W / 2.0 + 0.04, 0.0, z_r + 0.08), (0.08, D - 0.08, 0.16), M["ny_brick"], bevel=0.010, parent=hg)
    box_obj("NY_Parapet_R",    ( W / 2.0 - 0.04, 0.0, z_r + 0.08), (0.08, D - 0.08, 0.16), M["ny_brick"], bevel=0.010, parent=hg)

    # Iconic Rooftop NYC Wooden Water Tank (instant silhouette recognition!)
    wt_x, wt_y = -0.56, 0.10
    for lx in (-0.11, 0.11):
        for ly in (-0.11, 0.11):
            cyl_obj(f"NY_WT_Leg_{lx:.2f}_{ly:.2f}", (wt_x + lx, wt_y + ly, z_r + 0.15), 0.014, 0.28, M["ny_iron"], vertices=8, parent=hg)
    cyl_obj("NY_WT_Platform", (wt_x, wt_y, z_r + 0.29), 0.19, 0.032, M["ny_iron"], vertices=14, parent=hg)
    cyl_obj("NY_WT_Barrel",   (wt_x, wt_y, z_r + 0.46), 0.165, 0.32, M["ny_cedar"], vertices=16, parent=hg)
    for hz in (z_r + 0.36, z_r + 0.46, z_r + 0.56):
        cyl_obj(f"NY_WT_Hoop_{hz:.2f}", (wt_x, wt_y, hz), 0.172, 0.016, M["ny_iron"], vertices=16, parent=hg)
    cyl_obj("NY_WT_Roof",     (wt_x, wt_y, z_r + 0.69), 0.195, 0.16, M["ny_iron"], vertices=16, radius2=0.012, parent=hg)

    # Rooftop brick stair bulkhead & AC unit
    box_obj("NY_Roof_Bulkhead", (0.42, 0.10, z_r + 0.16), (0.46, 0.42, 0.28), M["ny_brick"], bevel=0.012, parent=hg)
    box_obj("NY_Roof_BHCap",    (0.42, 0.10, z_r + 0.31), (0.50, 0.46, 0.045), M["ny_brick_trim"], bevel=0.008, parent=hg)
    box_obj("NY_Roof_AC",       (0.02, 0.18, z_r + 0.10), (0.24, 0.18, 0.15), M["ac_white"], bevel=0.010, parent=hg)

    # 5. Crisp NYC Signboards (ALL via sign_box — razor-sharp, non-mirrored!)
    sign_box("Sign_NY_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.22, 0.07, 0.34), M["ny_main_sign"], M["esb_bronze"], face_axis="y", parent=hg)
    sign_box("Sign_NY_Vert", (-W / 2.0 - 0.18, -D / 2.0 + 0.04, H_g + 0.48), (0.26, 0.08, 0.68), M["ny_vert_sign"], M["ny_iron"], face_axis="y", parent=hg)
    for bz in (H_g + 0.28, H_g + 0.68):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.030, 0.030), M["ny_iron"], bevel=0.004, parent=hg)
    sign_box("Sign_NY_Cyan", (W / 2.0 + 0.30, -0.46, H_g + 0.78), (0.52, 0.072, 0.25), M["ny_cyan_sign"], M["ny_iron"], face_axis="y", parent=hg)
    for bz in (H_g + 0.70, H_g + 0.86):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.024, 0.024), M["ny_iron"], bevel=0.004, parent=hg)
    sign_box("Sign_NY_Side", (W / 2.0 + 0.045, 0.12, H_g + 0.04), (0.07, 0.72, 0.26), M["ny_side_sign"], M["esb_bronze"], face_axis="x", parent=hg)

    # 6. Complete 360° Back Facade Detail (Windows, Fire Door, Brick Chimney, AC Units & VILLAGE Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"NY_BackWin_{bx:.2f}",  (bx, D / 2.0 + 0.012, z_u + 0.05), (0.30, 0.034, 0.38), M["window_lit_soft"], bevel=0.006, parent=hg)
        box_obj(f"NY_BackLin_{bx:.2f}",  (bx, D / 2.0 + 0.026, z_u + 0.26), (0.36, 0.052, 0.044), M["ny_brick_trim"], bevel=0.006, parent=hg)
        box_obj(f"NY_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.026, z_u - 0.16), (0.36, 0.052, 0.038), M["ny_brick_trim"], bevel=0.006, parent=hg)
    box_obj("NY_Back_Door",     (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["ny_iron"], bevel=0.008, parent=hg)
    box_obj("NY_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["ny_brick_trim"], bevel=0.006, parent=hg)
    sign_box("Sign_NY_Back",    (0.30, D / 2.0 + 0.06, 0.82), (0.68, 0.065, 0.25), M["ny_back_sign"], M["ny_brick_trim"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"NY_Back_AC_{idx}",    (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.014, parent=hg)
        cyl_obj(f"NY_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["ny_iron"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 7. Four Warm Globe Porch / Street Lanterns (Anim_Lantern_0..3) at y_world = -0.87 >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.11, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.009, 0.06, M["ny_iron"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_Cap_{i}",  (0.0, 0.0, -0.05), 0.044, 0.026, M["ny_iron"], vertices=12, parent=lg)
        sphere_obj(f"Lantern_Globe_{i}", (0.0, 0.0, -0.11), 0.064, M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_Finial_{i}", (0.0, 0.0, -0.175), 0.018, 0.022, M["esb_bronze"], vertices=8, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# New York Street Features: Subway Globe Totem, Left Steel Shelter, Newsstand & Honey Locusts
# ---------------------------------------------------------------------------
def build_newyork_street_features(root, M):
    fg = make_empty("NewYork_Street_Features", parent=root)

    # 1. Classic Steel NYC Bus Shelter on LEFT sidewalk at (-2.25, -3.25)
    #    Clear of Anim_Pedestrian_1 at (-0.92, -3.22)!
    shg = make_empty("NYC_Bus_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.58, 0.58):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["ny_iron"], vertices=12, parent=shg)
    # Classic dark-steel & brushed-silver NYC Cemusa-style bus shelter roof
    box_obj("Shelter_Canopy",    (0.0, -0.01, 0.89), (1.42, 0.60, 0.055), M["pa_steel"], bevel=0.016, parent=shg)
    box_obj("Shelter_SteelTrim", (0.0,  0.26, 0.88), (1.42, 0.055, 0.068), M["ny_iron"], bevel=0.010, parent=shg)
    # Illuminated NYC Transit Map Ad Panel
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.06, 0.065, 0.62), M["ny_iron"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.94, 0.014, 0.50), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.94, 0.014, 0.50), M["transit_map"], bevel=0.004, parent=shg)
    # Brushed steel NYC bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["pa_steel"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["ny_iron"], bevel=0.005, parent=shg)

    # 2. Iconic NYC Black-and-Green Subway Globe Totem ('M') at (-2.12, -0.94)
    mg = make_empty("NYC_Subway_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base",  (0.0, 0.0, 0.06), 0.088, 0.12, M["subway_green"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole",  (0.0, 0.0, 0.52), 0.034, 0.92, M["ny_iron"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 0.96), (0.34, 0.08, 0.34), M["metro_logo"], M["ny_iron"], face_axis="y", parent=mg)
    # Classic glowing green NYC subway entrance globe perched above the emblem!
    cyl_obj("Metro_GlobeNeck", (0.0, 0.0, 1.16), 0.022, 0.07, M["subway_green"], vertices=10, parent=mg)
    sphere_obj("Metro_GreenGlobe", (0.0, 0.0, 1.27), 0.095, M["subway_globe"], subdivisions=3, parent=mg)

    # 3. NYC Street Beverage / News Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["ny_iron"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["mta_blue"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["pa_steel"], bevel=0.006, parent=vg)

    # 4. Autumn Golden Honey Locust Trees — clear of streetlamps, shelter & pedestrians!
    autumn_canopy = [M["autumn_gold"], M["autumn_sun"], M["autumn_amber"]]
    build_tree_generic("Tree_HoneyLocust_BackLeft",  (-3.22, -0.22, 0.0), 0.96, M["tree_bark"], autumn_canopy, M, fg, seed=2121, style="round")
    build_tree_generic("Tree_HoneyLocust_RightSide", ( 3.46,  1.28, 0.0), 0.94, M["tree_bark"], autumn_canopy, M, fg, seed=2122, style="round")
    build_tree_generic("Tree_HoneyLocust_RightFront",( 3.44, -3.32, 0.0), 0.78, M["tree_bark"], autumn_canopy, M, fg, seed=2123, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_newyork_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_newyork_textures()
    M = create_newyork_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=212, bush_accent_mat=M["autumn_gold"])
    build_empire_state_building(root, M)
    build_statue_of_liberty(root, M)
    build_soho_brownstone_diner(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["mta_blue"],
        portal_accent_mat=M["mta_blue"],
        flower_mats=[M["autumn_gold"], M["autumn_amber"], M["autumn_sun"]],
        seed=213,
    )
    build_newyork_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["ny_iron"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.45, 2.48, 0.0)

    # Signature NYC Vehicles:
    #   - Iconic NYC Yellow Cab with black-and-white checker side band (Anim_Car_Taxi)
    #   - Classic White-and-Blue MTA Shuttle Van (Anim_Car_KeiVan)
    taxi = build_city_car("Anim_Car_Taxi", (-1.95, -2.35, -0.04), 0.0, M["nyc_taxi_yellow"], M["nyc_taxi_yellow"], M, root, style="taxi")
    # Add crisp alternating black-and-white NYC checker tiles along both taxi doors!
    for side_y in (-0.208, 0.208):
        for ci in range(7):
            cx = -0.24 + ci * 0.08
            cmat = M["nyc_checker_black"] if ci % 2 == 0 else M["car_white"]
            box_obj(f"Taxi_Checker_{side_y:.2f}_{ci}", (cx, side_y, 0.165), (0.072, 0.014, 0.036), cmat, bevel=0.002, parent=taxi)

    build_city_car("Anim_Car_KeiVan", (2.48, 1.25, -0.04), 90.0, M["mta_blue"], M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.00, 6.08), loc2=(1.62, 2.55, 4.72))

    setup_studio_and_export(
        root,
        city_slug="newyork",
        opts=opts,
        sky_top="#76b0e6",
        sky_mid="#cde2f5",
        sky_bot="#f3ece2",
        ortho_scale=13.6,
        target_z=1.80,
    )


if __name__ == "__main__":
    build_newyork_diorama()
