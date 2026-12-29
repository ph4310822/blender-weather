"""Los Angeles (洛杉矶) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  U.S. Bank Tower + Hillside Hollywood Sign (联邦银行大厦与好莱坞标志) — stepped Art Deco-modern
                circular-crown limestone & glass skyscraper (z = 0..5.16, Mat_PA_Glass) with glowing cyan crown ring
                (Mat_CBD_LED_Cyan), flanked by a sunlit green Mount Lee hillside terrace with crisp 3D white
                HOLLYWOOD letters on steel struts
  - Back-Right: Griffith Observatory (格里菲斯天文台) — iconic white Art Deco triple oxidized-copper domed
                observatory (z = 0..3.15, y_max <= 2.42) on a manicured Griffith Park green hill terrace with
                grand stairs, Astronomers Monument obelisk, and glowing arched entrance
  - Front-Ctr:  Sunset Blvd Retro Mid-Century Googie Diner & Cinema (SUNSET / DINER / LA CAFÉ / LA BLVD) in pastel
                turquoise & coral stucco with angled cantilevered boomerang roof, pink-cyan neon marquee
                (Mat_Neon_Pink / Mat_Neon_Cyan), sidewalk bistro seats (y >= -1.12), 360° back courtyard detail,
                and 4 warm retro patio lanterns (Anim_Lantern_0..3)
  - Elevated:   LA Metro Gold-and-White Elevated Light Rail Train + California bougainvillea viaduct planters
  - Street:     LA Metro orange-and-black 'M' totem, modern palm-shade bus shelter on RIGHT (3.44, 1.08),
                tall slender California fan palm trees (*_Frond_* wind-sway ready), sunny yellow LA Cab
                (Anim_Car_Taxi), and pastel-teal California Surf Van with rooftop surfboard (Anim_Car_KeiVan)

Outputs:
  models/losangeles.blend, models/losangeles.glb, models/losangeles_preview.png
"""

from pathlib import Path
import math
import random
import sys

import bpy
import bmesh
from mathutils import Vector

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
# Procedural Textures & Native CoreText Los Angeles Retro Signage
# ---------------------------------------------------------------------------
def generate_losangeles_textures():
    textures = generate_common_textures(seed=310, sidewalk_tint=(0.85, 0.82, 0.77))

    # 1. Main Marquee Sign (Mat_Qilou_Sign): SUNSET
    textures["la_main_sign"] = make_cjk_sign_image(
        "Tex_LA_Main_Sign",
        "SUNSET",
        bg_hex="#d94e5a",
        fg_hex="#fff5c4",
        border_hex="#54f0e8",
        width=512,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 2. Left Googie Pylon Vertical Sign (Mat_PA_Sign): DINER
    textures["la_vert_sign"] = make_cjk_sign_image(
        "Tex_LA_Vert_Sign",
        "DINER",
        bg_hex="#13525c",
        fg_hex="#ffeb66",
        border_hex="#ff7aa8",
        width=192,
        height=460,
        vertical=True,
        font_style="sans",
    )
    # 3. Upper Corner Neon (Mat_Neon_Cyan): LA CAFÉ
    textures["la_cyan_sign"] = make_cjk_sign_image(
        "Tex_LA_Cyan_Sign",
        "LA CAFÉ",
        bg_hex="#102242",
        fg_hex="#6cf6ff",
        border_hex="#3ee6ff",
        width=420,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): LA BLVD
    textures["la_side_sign"] = make_cjk_sign_image(
        "Tex_LA_Side_Sign",
        "LA BLVD",
        bg_hex="#b5225c",
        fg_hex="#fff3d6",
        border_hex="#ff84b8",
        width=420,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): VENICE
    textures["la_back_sign"] = make_cjk_sign_image(
        "Tex_LA_Back_Sign",
        "VENICE",
        bg_hex="#381d66",
        fg_hex="#ffe89e",
        border_hex="#c080ff",
        width=400,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 6. LA Metro Orange-and-Black Emblem Totem (Mat_Metro_Logo): M
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_LA_Metro",
        "M",
        bg_hex="#e87414",
        fg_hex="#14181f",
        border_hex="#ffffff",
    )
    return textures


def replace_mat(M, key, name, *args, **kwargs):
    old = M.get(key)
    if old is not None:
        bpy.data.materials.remove(old, do_unlink=True)
    M[key] = make_mat(name, *args, **kwargs)


def create_losangeles_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#cc8d52", soil_dark_hex="#6b5040", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.20

    # Sleek California sunlit skyline glass & glowing cyan crown ring (replace in-place to avoid .001 suffix!)
    replace_mat(M, "pa_glass", "Mat_PA_Glass", hex_col("#245f8c"), roughness=0.14, metallic=0.25, specular=0.82, coat=0.55)
    replace_mat(M, "bamboo_glass", "Mat_Bamboo_Glass", hex_col("#337da8"), roughness=0.14, metallic=0.24, specular=0.82, coat=0.55)
    replace_mat(M, "pa_steel", "Mat_PA_Steel", hex_col("#eef2f6"), roughness=0.26, metallic=0.56, specular=0.68)
    replace_mat(M, "cbd_led_cyan", "Mat_CBD_LED_Cyan", hex_col("#4ce0ff"), roughness=0.20, metallic=0.25, emission_color=hex_col("#33d6ff"), emission_strength=2.6 if night_mode else 0.48)

    # Warm retro patio globe lanterns (keep exact Mat_Lantern_Red contract name!)
    replace_mat(
        M,
        "lantern_red",
        "Mat_Lantern_Red",
        hex_col("#ff7b66"),
        roughness=0.28,
        emission_color=hex_col("#ff8559"),
        emission_strength=2.8 if night_mode else 0.30,
    )

    M.update({
        # U.S. Bank Tower Limestone & Hollywood Hillside
        "la_tower_stone": make_mat("Mat_LA_Tower_Stone", hex_col("#e6ded0"), roughness=0.54, specular=0.24),
        "la_tower_trim": make_mat("Mat_LA_Tower_Trim", hex_col("#c8bfb0"), roughness=0.58),
        "la_hill_green": make_mat("Mat_LA_Hill_Green", hex_col("#5e9e4a"), roughness=0.78, specular=0.12),
        "la_hill_sage": make_mat("Mat_LA_Hill_Sage", hex_col("#76ad5a"), roughness=0.78, specular=0.12),
        "la_hollywood_white": make_mat("Mat_LA_Hollywood_White", hex_col("#faf8f2"), roughness=0.38, specular=0.30),

        # Griffith Observatory Art Deco White Stucco & Oxidized Copper Domes
        "la_obs_stucco": make_mat("Mat_LA_Obs_Stucco", hex_col("#f5f0e4"), roughness=0.52, specular=0.22),
        "la_obs_travertine": make_mat("Mat_LA_Obs_Travertine", hex_col("#d9ccb8"), roughness=0.60),
        "la_copper_dome": make_mat("Mat_LA_Copper_Dome", hex_col("#3f9e85"), roughness=0.36, metallic=0.38, specular=0.52),
        "la_bronze": make_mat("Mat_LA_Bronze", hex_col("#916f38"), roughness=0.34, metallic=0.62),

        # Sunset Blvd Retro Mid-Century Googie Diner & Cinema
        "la_turquoise": make_mat("Mat_LA_Turquoise", hex_col("#4ec4b8"), roughness=0.46, specular=0.24),
        "la_coral": make_mat("Mat_LA_Coral", hex_col("#ed7464"), roughness=0.48, specular=0.22),
        "la_cream": make_mat("Mat_LA_Cream", hex_col("#f7f0de"), roughness=0.50),
        "la_teal_dark": make_mat("Mat_LA_Teal_Dark", hex_col("#195b63"), roughness=0.38, coat=0.24),
        "la_chrome": make_mat("Mat_LA_Chrome", hex_col("#e8edf2"), roughness=0.18, metallic=0.82, specular=0.80),

        # Signage (exact WebGL emissive contract names!)
        "la_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#d94e5a"), roughness=0.22, emission_strength=em_sign, image=textures["la_main_sign"], image_emission=True),
        "la_vert_sign": make_mat("Mat_PA_Sign", hex_col("#13525c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["la_vert_sign"], image_emission=True),
        "la_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#102242"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["la_cyan_sign"], image_emission=True),
        "la_side_sign": make_mat("Mat_Neon_Pink", hex_col("#b5225c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["la_side_sign"], image_emission=True),
        "la_back_sign": make_mat("Mat_Neon_Purple", hex_col("#381d66"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["la_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#e87414"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # LA Transit, Palms & Vehicles
        "la_metro_gold": make_mat("Mat_LA_Metro_Gold", hex_col("#f2ae1c"), roughness=0.24, metallic=0.18, coat=0.50),
        "la_metro_orange": make_mat("Mat_LA_Metro_Orange", hex_col("#e66d18"), roughness=0.28, coat=0.40),
        "la_taxi_yellow": make_mat("Mat_LA_Taxi_Yellow", hex_col("#f7c824"), roughness=0.20, coat=0.60),
        "la_surf_teal": make_mat("Mat_LA_Surf_Teal", hex_col("#46c2b8"), roughness=0.24, coat=0.55),
        "la_surf_coral": make_mat("Mat_LA_Surf_Coral", hex_col("#f06c58"), roughness=0.26, coat=0.50),
        "palm_trunk": make_mat("Mat_LA_Palm_Trunk", hex_col("#9c866e"), roughness=0.84, specular=0.12),
        "palm_frond": make_mat("Mat_LA_Palm_Frond", hex_col("#2f873c"), roughness=0.58, specular=0.20),
        "palm_frond_hi": make_mat("Mat_LA_Palm_FrondHi", hex_col("#52ad47"), roughness=0.56, specular=0.20),
        "boug_magenta": make_mat("Mat_LA_Boug_Magenta", hex_col("#e0387c"), roughness=0.48),
        "boug_coral": make_mat("Mat_LA_Boug_Coral", hex_col("#f56e4c"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Custom Sculpted 3D HOLLYWOOD Letter Array Helper
# ---------------------------------------------------------------------------
def build_hollywood_3d_letters(parent, M, origin=(0.0, 0.0, 0.0), letter_w=0.092, letter_h=0.175, spacing=0.124, thick=0.022):
    """Build crisp 3D beveled white 'HOLLYWOOD' sign letters mounted on miniature hillside steel trusses."""
    # Each letter defined as a list of (x0, y0, x1, y1) normalized strokes in [-0.5..0.5] x [0..1]
    glyphs = {
        "H": [(-0.42, 0.0, -0.42, 1.0), (0.42, 0.0, 0.42, 1.0), (-0.42, 0.50, 0.42, 0.50)],
        "O": [(-0.42, 0.0, -0.42, 1.0), (0.42, 0.0, 0.42, 1.0), (-0.42, 0.0, 0.42, 0.0), (-0.42, 1.0, 0.42, 1.0)],
        "L": [(-0.40, 0.0, -0.40, 1.0), (-0.40, 0.0, 0.42, 0.0)],
        "Y": [(0.0, 0.0, 0.0, 0.52), (-0.44, 1.0, 0.0, 0.50), (0.44, 1.0, 0.0, 0.50)],
        "W": [(-0.46, 1.0, -0.26, 0.0), (-0.26, 0.0, 0.0, 0.62), (0.0, 0.62, 0.26, 0.0), (0.26, 0.0, 0.46, 1.0)],
        "D": [(-0.42, 0.0, -0.42, 1.0), (-0.42, 1.0, 0.24, 1.0), (-0.42, 0.0, 0.24, 0.0), (0.24, 1.0, 0.44, 0.72), (0.44, 0.72, 0.44, 0.28), (0.44, 0.28, 0.24, 0.0)],
    }
    word = "HOLLYWOOD"
    total_w = (len(word) - 1) * spacing
    ox, oy, oz = origin
    hg = make_empty("Hollywood_Letters", location=(ox, oy, oz), parent=parent)

    for idx, ch in enumerate(word):
        cx = -total_w * 0.5 + idx * spacing
        # Subtle undulating hillside baseline like the real Mount Lee sign!
        cz_off = math.sin(idx * 0.75) * 0.012
        # Rear steel truss support post anchoring each letter cleanly into the green hillside
        cyl_obj(f"HW_Post_{idx}", (cx, 0.032, cz_off + letter_h * 0.36), 0.008, letter_h * 0.95, M["metal_dark"], vertices=6, parent=hg)
        tube_curve(f"HW_Brace_{idx}", [(cx, 0.032, cz_off + letter_h * 0.78), (cx, 0.14, cz_off - 0.05)], 0.006, M["metal_dark"], parent=hg, bevel_res=2)

        for si, (x0, z0, x1, z1) in enumerate(glyphs[ch]):
            p0 = (cx + x0 * letter_w, 0.0, cz_off + z0 * letter_h)
            p1 = (cx + x1 * letter_w, 0.0, cz_off + z1 * letter_h)
            dx, dz = p1[0] - p0[0], p1[2] - p0[2]
            seg_len = math.hypot(dx, dz) + thick * 0.78
            ang = math.atan2(dz, dx)
            mid = ((p0[0] + p1[0]) * 0.5, 0.0, (p0[2] + p1[2]) * 0.5)
            box_obj(
                f"HW_L_{idx}_{ch}_{si}",
                mid,
                (seg_len, 0.026, thick),
                M["la_hollywood_white"],
                bevel=0.004,
                rotation=(0.0, -ang, 0.0),
                parent=hg,
            )
    return hg


# ---------------------------------------------------------------------------
# Landmark #1: U.S. Bank Tower + Hillside Hollywood Sign (联邦银行大厦与好莱坞标志)
# ---------------------------------------------------------------------------
def build_usbank_and_hollywood(root, M):
    ug = make_empty("Landmark_USBank_Hollywood", location=(-2.34, 1.48, 0.0), parent=root)

    # 1. U.S. Bank Tower Stepped Granite Podium (footprint 1.38 x 1.38 -> y_max = 2.17 <= 2.42!)
    box_obj("USB_Plinth", (0.0, 0.0, 0.07), (1.40, 1.40, 0.14), M["la_tower_trim"], bevel=0.018, parent=ug)
    box_obj("USB_Podium", (0.0, 0.0, 0.34), (1.26, 1.26, 0.44), M["la_tower_stone"], bevel=0.020, parent=ug)
    for tag, loc, dims in (
        ("F", (0.0, -0.635, 0.28), (0.76, 0.032, 0.32)),
        ("B", (0.0,  0.635, 0.28), (0.76, 0.032, 0.32)),
        ("R", ( 0.635, 0.0, 0.28), (0.032, 0.76, 0.32)),
        ("L", (-0.635, 0.0, 0.28), (0.032, 0.76, 0.32)),
    ):
        box_obj(f"USB_Lobby_{tag}", loc, dims, M["podium_glass"], bevel=0.006, parent=ug)

    # 2. Iconic Stepped Circular/Octagonal Limestone & Glass Tower Tiers (z = 0.54 .. 4.42)
    # Tier 1: Lower square-chamfered shaft with cruciform granite corner piers + sapphire glass core
    cyl_obj("USB_T1_Glass", (0.0, 0.0, 1.54), 0.58, 2.00, M["pa_glass"], vertices=16, parent=ug)
    box_obj("USB_T1_CrossA", (0.0, 0.0, 1.44), (1.16, 0.62, 1.80), M["la_tower_stone"], bevel=0.016, parent=ug)
    box_obj("USB_T1_CrossB", (0.0, 0.0, 1.44), (0.62, 1.16, 1.80), M["la_tower_stone"], bevel=0.016, parent=ug)
    # Recessed glass stripes on the cross faces
    for z_ring in (0.82, 1.12, 1.42, 1.72, 2.02, 2.32):
        cyl_obj(f"USB_T1_Ring_{z_ring:.2f}", (0.0, 0.0, z_ring), 0.605, 0.045, M["la_tower_stone"], vertices=16, parent=ug)
        box_obj(f"USB_T1_BandA_{z_ring:.2f}", (0.0, 0.0, z_ring + 0.14), (1.18, 0.44, 0.095), M["pa_glass"], bevel=0.005, parent=ug)
        box_obj(f"USB_T1_BandB_{z_ring:.2f}", (0.0, 0.0, z_ring + 0.14), (0.44, 1.18, 0.095), M["pa_glass"], bevel=0.005, parent=ug)

    # Tier 2: Stepped Mid-Upper Octagonal-Cylindrical Shaft (z = 2.48 .. 3.74)
    cyl_obj("USB_T2_Glass", (0.0, 0.0, 3.11), 0.48, 1.26, M["pa_glass"], vertices=16, parent=ug)
    box_obj("USB_T2_CrossA", (0.0, 0.0, 3.06), (0.96, 0.46, 1.16), M["la_tower_stone"], bevel=0.014, parent=ug)
    box_obj("USB_T2_CrossB", (0.0, 0.0, 3.06), (0.46, 0.96, 1.16), M["la_tower_stone"], bevel=0.014, parent=ug)
    for z_ring in (2.68, 2.98, 3.28, 3.58):
        cyl_obj(f"USB_T2_Ring_{z_ring:.2f}", (0.0, 0.0, z_ring), 0.505, 0.042, M["la_tower_stone"], vertices=16, parent=ug)

    # Tier 3: Stepped Cylindrical Upper Drum (z = 3.74 .. 4.46)
    cyl_obj("USB_T3_Glass", (0.0, 0.0, 4.10), 0.39, 0.72, M["bamboo_glass"], vertices=20, parent=ug)
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        px, py = math.cos(ang) * 0.395, math.sin(ang) * 0.395
        box_obj(f"USB_T3_Rib_{k}", (px, py, 4.10), (0.038, 0.030, 0.70), M["la_tower_stone"], bevel=0.004, rotation=(0, 0, ang), parent=ug)
    cyl_obj("USB_T3_Belt", (0.0, 0.0, 4.44), 0.42, 0.055, M["la_tower_stone"], vertices=20, parent=ug)

    # Warm lit office windows wrapped around all 3 tower tiers!
    rng = random.Random(3101)
    for row_i, wz in enumerate((0.96, 1.26, 1.56, 1.86, 2.16, 2.82, 3.12, 3.42, 3.92, 4.22)):
        rad = 0.59 if wz < 2.45 else (0.49 if wz < 3.70 else 0.40)
        n_wins = 10 if wz < 2.45 else 8
        for k in range(n_wins):
            if rng.random() < 0.62:
                ang = (k / float(n_wins)) * 2.0 * math.pi + 0.15
                wx, wy = math.cos(ang) * rad, math.sin(ang) * rad
                wmat = M["window_lit_warm"] if (row_i + k) % 2 == 0 else M["window_lit_soft"]
                box_obj(f"USB_Win_{row_i}_{k}", (wx, wy, wz), (0.022, 0.11, 0.068), wmat, bevel=0.002, rotation=(0, 0, ang), parent=ug)

    # 3. Unmistakable U.S. Bank Tower Glowing Circular Glass Crown Ring & Helipad (z = 4.46 .. 5.16)!
    cyl_obj("USB_Crown_Core",  (0.0, 0.0, 4.68), 0.31, 0.40, M["bamboo_glass"], vertices=24, parent=ug)
    # Signature bright glowing cyan architectural crown ring (Mat_CBD_LED_Cyan + Mat_Bamboo_Crown)!
    cyl_obj("USB_Crown_Ring1", (0.0, 0.0, 4.54), 0.365, 0.055, M["cbd_led_cyan"], vertices=24, parent=ug)
    cyl_obj("USB_Crown_Ring2", (0.0, 0.0, 4.78), 0.355, 0.068, M["bamboo_crown"], vertices=24, parent=ug)
    cyl_obj("USB_Crown_Ring3", (0.0, 0.0, 4.92), 0.315, 0.048, M["cbd_led_cyan"], vertices=24, parent=ug)
    # 12 Vertical illuminated crown mullions around the iconic circular crown
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        px, py = math.cos(ang) * 0.34, math.sin(ang) * 0.34
        box_obj(f"USB_CrownFin_{k}", (px, py, 4.74), (0.040, 0.026, 0.44), M["pa_steel"], bevel=0.004, rotation=(0, 0, ang), parent=ug)
    # Helipad cap + glowing golden beacon & subtle magenta accent band (ensures all LED contract mats are used!)
    cyl_obj("USB_Helipad",     (0.0, 0.0, 4.97), 0.27, 0.04, M["pa_steel"], vertices=20, parent=ug)
    cyl_obj("USB_Beacon_Mast", (0.0, 0.0, 5.07), 0.022, 0.16, M["pa_steel"], vertices=10, radius2=0.010, parent=ug)
    sphere_obj("USB_Beacon_Tip", (0.0, 0.0, 5.16), 0.032, M["cbd_led_gold"], subdivisions=2, parent=ug)

    # 4. Sunlit Green Mount Lee Hillside Terrace & Crisp 3D White 'HOLLYWOOD' Sign!
    # Positioned cleanly on an elevated terraced green ridge at (-3.04, 0.22), rotated +22° toward hero camera:
    # Elevated at z_letters = 0.96..1.18 so ALL 9 letters sit 100% unobstructed ABOVE the Metro Totem & Diner!
    hw_g = make_empty("Hollywood_Hillside_Sign", location=(-3.04, 0.22, 0.0), parent=root)
    hw_g.rotation_euler = (0.0, 0.0, math.radians(22.0))

    # Sculpted layered sunny California Mount Lee hillside mound (clear of U.S. Bank Tower & Metro Totem!)
    box_obj("HW_RetainWall",  ( 0.00,  0.06, 0.14), (1.36, 0.72, 0.28), M["la_obs_travertine"], bevel=0.024, parent=hw_g)
    sphere_obj("HW_Hill_Low", ( 0.00,  0.08, 0.42), (0.72, 0.38, 0.40), M["la_hill_green"], subdivisions=3, parent=hw_g)
    sphere_obj("HW_Hill_L",   (-0.36,  0.08, 0.46), (0.44, 0.34, 0.42), M["la_hill_sage"], subdivisions=3, parent=hw_g)
    sphere_obj("HW_Hill_R",   ( 0.36,  0.08, 0.44), (0.44, 0.34, 0.40), M["la_hill_green"], subdivisions=3, parent=hw_g)
    sphere_obj("HW_Hill_Top", ( 0.00,  0.24, 0.78), (0.68, 0.34, 0.42), M["foliage_green"], subdivisions=3, parent=hw_g)
    # Chaparral shrubs tucked along the lower slope
    for si, (sx, sy, sz, sr) in enumerate(((-0.48, -0.18, 0.34, 0.09), (-0.12, -0.22, 0.32, 0.085), (0.28, -0.20, 0.33, 0.09), (0.50, -0.14, 0.30, 0.08))):
        sphere_obj(f"HW_Shrub_{si}", (sx, sy, sz), (sr * 1.15, sr, sr * 0.85), M["foliage_green"] if si % 2 == 0 else M["palm_frond_hi"], subdivisions=2, parent=hw_g)

    # Real sculptural crisp 3D white HOLLYWOOD letters mounted proudly on the elevated green crest!
    build_hollywood_3d_letters(hw_g, M, origin=(0.0, -0.09, 0.99), letter_w=0.096, letter_h=0.20, spacing=0.126, thick=0.026)

    return ug


# ---------------------------------------------------------------------------
# Landmark #2: Griffith Observatory (格里菲斯天文台 — Triple Copper Domes)
# ---------------------------------------------------------------------------
def build_griffith_observatory(root, M):
    # Centered at (0.36, 1.44, 0.0), footprint 1.48 x 1.36 -> x_max = 1.10 < 1.30, y_max = 2.12 <= 2.42!
    gg = make_empty("Landmark_Griffith_Observatory", location=(0.36, 1.44, 0.0), parent=root)

    # 1. Manicured Griffith Park Stepped Green Hill Terrace & Grand Entrance Stairs (z = 0.0 .. 1.00)
    box_obj("GO_Hill_Base",  (0.0, 0.0, 0.18), (1.48, 1.36, 0.36), M["la_obs_travertine"], bevel=0.022, parent=gg)
    box_obj("GO_Lawn_L1",    (0.0, 0.02, 0.42), (1.40, 1.28, 0.16), M["la_hill_green"], bevel=0.024, parent=gg)
    box_obj("GO_Hill_Mid",   (0.0, 0.04, 0.70), (1.30, 1.14, 0.44), M["la_hill_sage"], bevel=0.028, parent=gg)
    box_obj("GO_Terrace",    (0.0, 0.04, 0.96), (1.26, 1.08, 0.10), M["la_obs_travertine"], bevel=0.016, parent=gg)
    # Grand stone promenade stairway climbing up the front terrace (-Y)
    for si in range(6):
        box_obj(f"GO_Stair_{si}", (0.0, -0.60 + si * 0.042, 0.12 + si * 0.15), (0.38 - si * 0.01, 0.14, 0.15), M["la_obs_stucco"], bevel=0.008, parent=gg)
    # Astronomers Monument Obelisk standing on the front lawn terrace!
    cyl_obj("GO_Obelisk_Base", (0.0, -0.42, 1.06), 0.068, 0.10, M["la_obs_stucco"], vertices=8, parent=gg)
    cyl_obj("GO_Obelisk_Shaft",(0.0, -0.42, 1.24), 0.038, 0.28, M["la_obs_stucco"], vertices=6, radius2=0.020, parent=gg)
    sphere_obj("GO_Obelisk_Armillary", (0.0, -0.42, 1.40), 0.032, M["la_bronze"], subdivisions=2, parent=gg)
    # Manicured hillside cypress/olive bushes flanking the stairs
    for side_x in (-0.52, 0.52):
        sphere_obj(f"GO_BushA_{side_x:.2f}", (side_x, -0.44, 0.56), (0.14, 0.14, 0.16), M["foliage_green"], subdivisions=2, parent=gg)
        sphere_obj(f"GO_BushB_{side_x:.2f}", (side_x * 0.82, -0.34, 1.06), (0.09, 0.09, 0.11), M["palm_frond_hi"], subdivisions=2, parent=gg)

    # 2. Iconic White Art Deco Tripartite Observatory Building (z = 1.00 .. 2.16)
    z0 = 1.00
    # Central Rotunda Hall + Symmetrical Left & Right Telescope Wings
    box_obj("GO_Main_Wing",    (0.0, 0.10, z0 + 0.44), (1.22, 0.56, 0.88), M["la_obs_stucco"], bevel=0.018, parent=gg)
    box_obj("GO_Center_Hall",  (0.0, 0.04, z0 + 0.56), (0.64, 0.74, 1.12), M["la_obs_stucco"], bevel=0.018, parent=gg)
    box_obj("GO_Wing_Cornice", (0.0, 0.10, z0 + 0.90), (1.26, 0.60, 0.065), M["la_obs_travertine"], bevel=0.012, parent=gg)
    box_obj("GO_Center_Parap", (0.0, 0.04, z0 + 1.14), (0.68, 0.78, 0.065), M["la_obs_travertine"], bevel=0.012, parent=gg)

    # Glowing Arched Art Deco Entrance Portal (front -Y and back +Y for 360° polish!)
    for tag, py in (("F", -0.335), ("B", 0.415)):
        box_obj(f"GO_PortalFrame_{tag}", (0.0, py, z0 + 0.36), (0.30, 0.042, 0.52), M["la_bronze"], bevel=0.008, parent=gg)
        box_obj(f"GO_PortalGlow_{tag}",  (0.0, py + (-0.012 if tag == "F" else 0.012), z0 + 0.34), (0.22, 0.022, 0.42), M["window_lit_warm"], bevel=0.004, parent=gg)
        cyl_obj(f"GO_PortalArch_{tag}",  (0.0, py + (-0.012 if tag == "F" else 0.012), z0 + 0.55), 0.11, 0.026, M["window_lit_warm"], vertices=16, rotation=(math.radians(90), 0, 0), parent=gg)
        # Art Deco vertical fluted pilasters flanking the entrance
        for px in (-0.22, 0.22):
            box_obj(f"GO_Pilaster_{tag}_{px:.2f}", (px, py, z0 + 0.56), (0.055, 0.065, 1.06), M["la_obs_stucco"], bevel=0.008, parent=gg)

    # Side wing Art Deco recessed windows on front, back & outer ends
    for wx in (-0.44, 0.44):
        for py in (-0.185, 0.385):
            box_obj(f"GO_WingWin_{wx:.2f}_{py:.2f}", (wx, py, z0 + 0.46), (0.18, 0.028, 0.38), M["window_lit_soft"], bevel=0.004, parent=gg)
            box_obj(f"GO_WingMul_{wx:.2f}_{py:.2f}", (wx, py + (-0.012 if py < 0 else 0.012), z0 + 0.46), (0.020, 0.016, 0.38), M["la_bronze"], bevel=0.002, parent=gg)
    for sx in (-0.615, 0.615):
        box_obj(f"GO_EndWin_{sx:.2f}", (sx, 0.10, z0 + 0.46), (0.028, 0.22, 0.38), M["window_lit_soft"], bevel=0.004, parent=gg)

    # 3. Signature Triple Oxidized-Copper Green Observatory Domes (z = 1.74 .. 3.15)!
    # (a) Grand Central Samuel Oschin Planetarium Copper Dome
    cyl_obj("GO_Central_Drum", (0.0, 0.08, z0 + 1.24), 0.34, 0.22, M["la_obs_stucco"], vertices=24, parent=gg)
    cyl_obj("GO_Central_Rim",  (0.0, 0.08, z0 + 1.36), 0.36, 0.045, M["la_bronze"], vertices=24, parent=gg)
    # Sculpted copper hemisphere dome using smooth half-sphere
    bm_d = bmesh.new()
    bmesh.ops.create_uvsphere(bm_d, u_segments=24, v_segments=12, radius=0.35)
    bmesh.ops.delete(bm_d, geom=[v for v in bm_d.verts if v.co.z < -0.02], context="VERTS")
    for v in bm_d.verts:
        v.co.z *= 1.18
    create_mesh_object("GO_Central_CopperDome", bm_d, M["la_copper_dome"], location=(0.0, 0.08, z0 + 1.37), parent=gg, smooth=True)
    # Glowing lantern crown & bronze astronomical spire crowning at z ≈ 3.15!
    cyl_obj("GO_Central_Lantern", (0.0, 0.08, z0 + 1.82), 0.075, 0.12, M["window_lit_warm"], vertices=12, parent=gg)
    cyl_obj("GO_Central_Cap",     (0.0, 0.08, z0 + 1.91), 0.095, 0.08, M["la_copper_dome"], vertices=12, radius2=0.015, parent=gg)
    cyl_obj("GO_Central_Spire",   (0.0, 0.08, z0 + 2.12), 0.016, 0.38, M["la_bronze"], vertices=10, radius2=0.005, parent=gg)
    sphere_obj("GO_Central_Tip",  (0.0, 0.08, z0 + 2.32), 0.026, M["cbd_led_gold"], subdivisions=2, parent=gg)

    # (b) Two Flanking Side Copper Telescope Domes (Zeiss Telescope & Solar Telescope!)
    for idx, dx in enumerate((-0.46, 0.46)):
        cyl_obj(f"GO_SideDrum_{idx}", (dx, 0.10, z0 + 1.00), 0.21, 0.18, M["la_obs_stucco"], vertices=20, parent=gg)
        cyl_obj(f"GO_SideRim_{idx}",  (dx, 0.10, z0 + 1.10), 0.225, 0.036, M["la_bronze"], vertices=20, parent=gg)
        bm_s = bmesh.new()
        bmesh.ops.create_uvsphere(bm_s, u_segments=20, v_segments=10, radius=0.215)
        bmesh.ops.delete(bm_s, geom=[v for v in bm_s.verts if v.co.z < -0.02], context="VERTS")
        for v in bm_s.verts:
            v.co.z *= 1.12
        create_mesh_object(f"GO_SideDome_{idx}", bm_s, M["la_copper_dome"], location=(dx, 0.10, z0 + 1.11), parent=gg, smooth=True)
        # Characteristic telescope viewing slit rib across each side dome
        box_obj(f"GO_SideSlit_{idx}", (dx, -0.02, z0 + 1.24), (0.045, 0.18, 0.14), M["la_bronze"], bevel=0.006, rotation=(math.radians(-32), 0, 0), parent=gg)

    return gg


# ---------------------------------------------------------------------------
# Hero Street Building: Sunset Blvd Retro Mid-Century Googie Diner & Cinema
# ---------------------------------------------------------------------------
def build_sunset_googie_diner(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.06 -> front wall y = -0.75, back wall y = +0.31
    # All awnings, bistro tables & lanterns strictly inside y >= -1.12!
    hg = make_empty("Hero_Sunset_Diner", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.06
    H_g, H_u = 0.80, 0.88

    # 1. Ground Floor: Pastel Turquoise & Coral Mid-Century Stucco Diner with Chrome Trim
    box_obj("LA_Ground_Core", (0.0, 0.04, H_g / 2.0), (W - 0.04, D - 0.08, H_g), M["la_turquoise"], bevel=0.020, parent=hg)
    box_obj("LA_Base_Plinth", (0.0, 0.04, 0.08), (W, D - 0.04, 0.16), M["la_coral"], bevel=0.014, parent=hg)
    # Panoramic glowing Googie diner showcase ribbon windows + chrome mullions
    box_obj("LA_Diner_WinL",  (-0.52, -D / 2.0 + 0.01, 0.42), (0.72, 0.042, 0.46), M["podium_glass"], bevel=0.008, parent=hg)
    box_obj("LA_Diner_WinR",  ( 0.52, -D / 2.0 + 0.01, 0.42), (0.72, 0.042, 0.46), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("LA_Diner_Door",  ( 0.00, -D / 2.0 + 0.005, 0.38), (0.28, 0.048, 0.58), M["la_chrome"], bevel=0.008, parent=hg)
    box_obj("LA_Diner_DoorG", ( 0.00, -D / 2.0 - 0.008, 0.40), (0.20, 0.022, 0.44), M["shop_interior"], bevel=0.004, parent=hg)
    # Angled Googie V-strut chrome front columns (signature 1950s Los Angeles architecture!)
    for sx in (-0.92, 0.92):
        tube_curve(f"LA_VStrutA_{sx:.2f}", [(sx, -D / 2.0 - 0.06, 0.02), (sx - 0.08, -D / 2.0 - 0.12, H_g)], 0.018, M["la_chrome"], parent=hg, bevel_res=3)
        tube_curve(f"LA_VStrutB_{sx:.2f}", [(sx, -D / 2.0 - 0.06, 0.02), (sx + 0.08, -D / 2.0 - 0.12, H_g)], 0.018, M["la_chrome"], parent=hg, bevel_res=3)

    # Retro Cantilevered Mid-Century Marquee Overhang with Glowing Pink & Cyan Neon Tubes (outer edge y_world = -0.94 >= -1.12!)
    box_obj("LA_Marquee_Deck", (0.0, -D / 2.0 - 0.08, H_g + 0.01), (W + 0.16, 0.24, 0.075), M["la_cream"], bevel=0.014, parent=hg)
    box_obj("LA_Neon_Strip1",  (0.0, -D / 2.0 - 0.20, H_g + 0.035), (W + 0.18, 0.028, 0.026), M["cbd_led_magenta"], bevel=0.005, parent=hg)
    box_obj("LA_Neon_Strip2",  (0.0, -D / 2.0 - 0.20, H_g - 0.015), (W + 0.18, 0.028, 0.024), M["cbd_led_cyan"], bevel=0.005, parent=hg)

    # Sidewalk Patio Bistro Tables & Pastel Stools (y_local = -0.68 -> y_world = -0.90 >= -1.12, clear of Ped_2!)
    for idx, tx in enumerate((-0.62, 0.42)):
        ty = -D / 2.0 - 0.15
        cyl_obj(f"LA_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["la_cream"], vertices=16, parent=hg)
        cyl_obj(f"LA_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["la_chrome"], vertices=10, parent=hg)
        cyl_obj(f"LA_Shake_{idx}",    (tx - 0.025, ty, 0.232), 0.020, 0.056, M["la_coral"], vertices=10, parent=hg)
        for dx, smat in ((-0.13, M["la_coral"]), (0.13, M["la_turquoise"])):
            cyl_obj(f"LA_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # 2. Upper Floor: Pastel Coral & Cream Retro Cinema Loft + Angled Cantilevered Googie Roof!
    z_u = H_g + H_u / 2.0
    box_obj("LA_Upper_Core", (0.0, 0.06, z_u), (W - 0.08, D - 0.16, H_u), M["la_coral"], bevel=0.020, parent=hg)
    # Recessed mid-century ribbon glass windows + turquoise sun-louvers
    for bi, bx in enumerate((-0.62, 0.0, 0.62)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"LA_UpWinF_{bi}", (bx, -D / 2.0 + 0.01, z_u + 0.02), (0.44, 0.036, 0.44), M["la_cream"], bevel=0.008, parent=hg)
        box_obj(f"LA_UpWinG_{bi}", (bx, -D / 2.0 - 0.005, z_u + 0.02), (0.36, 0.022, 0.36), wmat, bevel=0.004, parent=hg)
    # Right Side Elevation (facing Road B): Retro round cinema porthole + ribbon window + coral fins
    cyl_obj("LA_SidePortF", (W / 2.0 - 0.03, 0.06, z_u + 0.04), 0.20, 0.042, M["la_cream"], vertices=20, rotation=(0, math.radians(90), 0), parent=hg)
    cyl_obj("LA_SidePortG", (W / 2.0 - 0.015, 0.06, z_u + 0.04), 0.15, 0.036, M["window_lit_warm"], vertices=20, rotation=(0, math.radians(90), 0), parent=hg)
    box_obj("LA_SideWinG",  (W / 2.0 - 0.01, 0.04, 0.42), (0.038, 0.46, 0.44), M["podium_glass"], bevel=0.006, parent=hg)

    # Unmistakable Googie Angled Cantilevered Boomerang Roof!
    # Sweeps upward toward the right-front (+X, -Y) like an iconic LA Jet-Age coffee shop!
    z_r = H_g + H_u + 0.06
    box_obj(
        "LA_Googie_Roof",
        (0.06, -0.02, z_r + 0.12),
        (W + 0.42, D + 0.30, 0.095),
        M["la_cream"],
        bevel=0.022,
        rotation=(math.radians(7.0), math.radians(-8.5), 0.0),
        parent=hg,
    )
    box_obj(
        "LA_Googie_RoofEdge",
        (0.06, -D / 2.0 - 0.16, z_r + 0.10),
        (W + 0.44, 0.045, 0.040),
        M["la_turquoise"],
        bevel=0.008,
        rotation=(math.radians(7.0), math.radians(-8.5), 0.0),
        parent=hg,
    )
    # Rooftop Jet-Age Googie Starburst Fin & Neon Spire!
    box_obj("LA_Googie_Fin", (0.58, 0.02, z_r + 0.46), (0.08, 0.46, 0.56), M["la_turquoise"], bevel=0.014, rotation=(0, math.radians(-12), 0), parent=hg)
    sphere_obj("LA_Googie_Star", (0.64, 0.02, z_r + 0.78), 0.062, M["cbd_led_gold"], subdivisions=2, parent=hg)
    for ang_deg in (0, 60, 120):
        cyl_obj(f"LA_StarRay_{ang_deg}", (0.64, 0.02, z_r + 0.78), 0.010, 0.26, M["cbd_led_gold"], vertices=8, rotation=(math.radians(ang_deg), math.radians(90), 0), parent=hg)

    # 3. Crisp LA Neon Signboards (ALL via sign_box — razor-sharp, non-mirrored!)
    sign_box("Sign_LA_Main", (0.0, -D / 2.0 - 0.16, H_g + 0.16), (1.16, 0.072, 0.33), M["la_main_sign"], M["la_chrome"], face_axis="y", parent=hg)
    sign_box("Sign_LA_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.44), (0.28, 0.08, 0.70), M["la_vert_sign"], M["la_chrome"], face_axis="y", parent=hg)
    for bz in (H_g + 0.24, H_g + 0.64):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.030, 0.030), M["la_chrome"], bevel=0.004, parent=hg)
    sign_box("Sign_LA_Cyan", (W / 2.0 + 0.32, -0.44, H_g + 0.72), (0.56, 0.072, 0.25), M["la_cyan_sign"], M["la_chrome"], face_axis="y", parent=hg)
    for bz in (H_g + 0.64, H_g + 0.80):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.44, bz), (0.12, 0.024, 0.024), M["la_chrome"], bevel=0.004, parent=hg)
    sign_box("Sign_LA_Side", (W / 2.0 + 0.045, 0.10, H_g + 0.06), (0.07, 0.68, 0.26), M["la_side_sign"], M["la_chrome"], face_axis="x", parent=hg)

    # 4. Complete 360° Back Courtyard Elevation (Windows, Service Door, AC Units & VENICE Plaque)
    for bx in (-0.62, 0.0, 0.62):
        box_obj(f"LA_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.006, z_u + 0.02), (0.30, 0.034, 0.34), M["window_lit_soft"], bevel=0.006, parent=hg)
        box_obj(f"LA_BackTrim_{bx:.2f}", (bx, D / 2.0 + 0.022, z_u + 0.20), (0.36, 0.052, 0.038), M["la_cream"], bevel=0.006, parent=hg)
    box_obj("LA_Back_Door",     (0.0, D / 2.0 + 0.015, 0.34), (0.36, 0.04, 0.62), M["la_teal_dark"], bevel=0.008, parent=hg)
    box_obj("LA_Back_DoorTrim", (0.0, D / 2.0 + 0.010, 0.35), (0.42, 0.03, 0.66), M["la_cream"], bevel=0.006, parent=hg)
    sign_box("Sign_LA_Back",    (0.28, D / 2.0 + 0.055, 0.84), (0.64, 0.065, 0.25), M["la_back_sign"], M["la_cream"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.68, 0.68)):
        box_obj(f"LA_Back_AC_{idx}",    (ax, D / 2.0 + 0.09, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.014, parent=hg)
        cyl_obj(f"LA_Back_ACFan_{idx}", (ax, D / 2.0 + 0.17, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 5. Four Warm Retro Patio Lanterns (Anim_Lantern_0..3) at y_world = -0.88 >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.13, H_g - 0.05), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.06, M["la_chrome"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Globe_{i}", (0.0, 0.0, -0.095), (0.064, 0.064, 0.072), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_Cap_{i}", (0.0, 0.0, -0.038), 0.042, 0.020, M["la_chrome"], vertices=12, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Tall Slender California Fan Palm Tree Builder (*_Frond_* wind-sway ready!)
# ---------------------------------------------------------------------------
def build_la_fan_palm(name, location, scale, M, parent, lean=(0.06, -0.03), seed=1):
    """Tall slender Los Angeles California Fan Palm (Washingtonia) with gracefully arching fronds."""
    rng = random.Random(seed)
    pg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit",  (0.0, 0.0, 0.032), (0.50 * min(scale, 1.0), 0.50 * min(scale, 1.0), 0.064), M["planter_stone"], bevel=0.012, parent=pg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.042), (0.38 * min(scale, 1.0), 0.38 * min(scale, 1.0), 0.052), M["soil_dark"], bevel=0.006, parent=pg)

    # Tall slender gently sweeping California fan-palm trunk
    h = 1.92 * scale
    lx, ly = lean[0] * scale, lean[1] * scale
    trunk_pts = [
        (0.0, 0.0, 0.02),
        (lx * 0.35, ly * 0.35, h * 0.30),
        (lx * 0.85, ly * 0.85, h * 0.66),
        (lx, ly, h),
    ]
    tube_curve(f"{name}_Trunk", trunk_pts, 0.062 * scale, M["palm_trunk"], parent=pg, bevel_res=5, radii=[1.15, 0.90, 0.72, 0.58])
    sphere_obj(f"{name}_CrownBase", (lx, ly, h + 0.03 * scale), 0.075 * scale, M["palm_trunk"], subdivisions=2, parent=pg)

    # 11 Lush V-creased California Fan Palm Fronds (*_Frond_* automatically sways in WebApp!)
    top = Vector((lx, ly, h + 0.04 * scale))
    for i in range(11):
        ang = (i / 11.0) * 2.0 * math.pi + rng.uniform(-0.08, 0.08)
        is_upper = (i % 2 == 0)
        lift = (0.32 if is_upper else 0.14) * scale
        reach = (0.56 if is_upper else 0.54) * scale
        droop = (0.24 if is_upper else 0.36) * scale
        ca, sa = math.cos(ang), math.sin(ang)
        sx_dir, sy_dir = -sa, ca

        bm_f = bmesh.new()
        steps = 7
        prev = None
        for k in range(steps + 1):
            u = k / steps
            r_out = reach * u
            z_off = lift * math.sin(u * math.pi * 0.72) - droop * (u ** 2.1)
            cx = top.x + ca * r_out
            cy = top.y + sa * r_out
            cz = top.z + z_off
            # Wider fan-palm flare toward the outer third!
            half_w = math.sin(u * math.pi) * (0.095 + 0.055 * u) * scale + 0.010 * scale
            v_dip = 0.024 * scale * math.sin(u * math.pi)
            thick = 0.012 * scale
            ring = [
                bm_f.verts.new((cx - sx_dir * half_w, cy - sy_dir * half_w, cz - v_dip)),
                bm_f.verts.new((cx, cy, cz + thick)),
                bm_f.verts.new((cx + sx_dir * half_w, cy + sy_dir * half_w, cz - v_dip)),
                bm_f.verts.new((cx, cy, cz - v_dip * 0.4 - thick)),
            ]
            if prev is not None:
                for m in range(4):
                    m2 = (m + 1) % 4
                    bm_f.faces.new([prev[m], prev[m2], ring[m2], ring[m]])
            else:
                bm_f.faces.new(list(reversed(ring)))
            if k == steps:
                bm_f.faces.new(ring)
            prev = ring
        bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
        create_mesh_object(f"{name}_Frond_{i}", bm_f, M["palm_frond"] if is_upper else M["palm_frond_hi"], parent=pg, smooth=True)

    return pg


# ---------------------------------------------------------------------------
# Los Angeles Street Features: LA Metro Totem, Right Palm-Shade Shelter, Vending & Fan Palms
# ---------------------------------------------------------------------------
def build_losangeles_street_features(root, M):
    fg = make_empty("LosAngeles_Street_Features", parent=root)

    # 1. Modern Palm-Shade Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    shg = make_empty("LA_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["metal_dark"], vertices=12, parent=shg)
    # Modern sunlit slatted palm-shade louvered canopy in warm gold & aluminum!
    box_obj("Shelter_CanopyFrame", (0.0, -0.01, 0.89), (1.44, 0.62, 0.052), M["pa_steel"], bevel=0.014, rotation=(math.radians(-6), 0, 0), parent=shg)
    for si in range(7):
        sx = -0.54 + si * 0.18
        box_obj(f"Shelter_ShadeSlat_{si}", (sx, 0.02, 0.925), (0.075, 0.54, 0.024), M["la_metro_gold"], bevel=0.005, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_OrangeBand", (0.0, 0.27, 0.88), (1.44, 0.055, 0.068), M["la_metro_orange"], bevel=0.010, parent=shg)
    # Illuminated LA Metro Transit Map Box
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["metal_dark"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Warm California cedar bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["la_metro_gold"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. LA Metro Orange-and-Black 'M' Totem at (-2.00, -0.96) — cleanly forward of Hollywood hillside!
    mg = make_empty("LA_Metro_Totem", location=(-2.00, -0.96, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.48), 0.034, 0.86, M["metal_dark"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 0.96), (0.34, 0.08, 0.34), M["metro_logo"], M["la_metro_orange"], face_axis="y", parent=mg)

    # 3. Retro California Beverage Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["la_turquoise"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["la_coral"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Tall Slender California Fan Palm Trees (clear of Hollywood sign, streetlamps & pedestrians!)
    build_la_fan_palm("Tree_LA_Palm_Boulevard",  (-2.54, -3.38, 0.0), 1.04, M, fg, lean=( 0.08,  0.04), seed=3101)
    build_la_fan_palm("Tree_LA_Palm_WestPlaza",  (-3.60, -0.80, 0.0), 0.94, M, fg, lean=(-0.06, -0.04), seed=3102)
    build_la_fan_palm("Tree_LA_Palm_RightFront", ( 3.46, -3.32, 0.0), 0.88, M, fg, lean=(-0.06,  0.05), seed=3103)

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_losangeles_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_losangeles_textures()
    M = create_losangeles_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=310, bush_accent_mat=M["boug_magenta"])
    build_usbank_and_hollywood(root, M)
    build_griffith_observatory(root, M)
    build_sunset_googie_diner(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["la_metro_gold"],
        portal_accent_mat=M["la_metro_orange"],
        flower_mats=[M["boug_magenta"], M["boug_coral"], M["la_metro_gold"]],
        seed=311,
    )
    build_losangeles_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["la_teal_dark"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Los Angeles Vehicles:
    #   - Sunny Yellow LA Cab (Anim_Car_Taxi)
    #   - Pastel-Teal California Surf Van with Rooftop Surfboard (Anim_Car_KeiVan)
    build_city_car("Anim_Car_Taxi", (-1.95, -2.35, -0.04), 0.0, M["la_taxi_yellow"], M["la_taxi_yellow"], M, root, style="taxi")
    surf_van = build_city_car("Anim_Car_KeiVan", (2.48, 1.25, -0.04), 90.0, M["la_surf_teal"], M["car_white"], M, root, style="van")
    # Classic California surfboard strapped onto the surf van's roof rack!
    for rx in (-0.14, 0.14):
        box_obj(f"Surf_Rack_{rx:.2f}", (rx, 0.0, 0.435), (0.025, 0.30, 0.018), M["metal_dark"], bevel=0.004, parent=surf_van)
    sphere_obj("Surf_Board_Main",   (0.0, -0.05, 0.462), (0.31, 0.092, 0.020), M["la_surf_coral"], subdivisions=2, parent=surf_van)
    box_obj("Surf_Board_Stripe",    (0.0, -0.05, 0.478), (0.44, 0.028, 0.008), M["car_white"], bevel=0.002, parent=surf_van)

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.00, 5.75), loc2=(1.60, 2.55, 4.55))

    setup_studio_and_export(
        root,
        city_slug="losangeles",
        opts=opts,
        sky_top="#6ab3ee",
        sky_mid="#c9e6f8",
        sky_bot="#f7eee0",
        ortho_scale=13.6,
        target_z=1.76,
    )


if __name__ == "__main__":
    build_losangeles_diorama()
