"""Berlin (柏林) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Fernsehturm / Berlin TV Tower (柏林电视塔) — unmistakable slender pale-concrete tapering
                shaft rising from a pleated modernist Alexanderplatz glass pavilion, crowned by the gleaming
                faceted silver-steel disco sphere with observation window band (Mat_PA_Glass), dramatic
                red-and-white striped broadcast spire (z ≈ 5.58) & cyan/magenta night beacon!
  - Back-Right: Brandenburg Gate (勃兰登堡门) — monumental warm Elbe-sandstone neoclassical gateway
                (y_max <= 2.15) with 6 pairs of fluted Doric columns forming 5 grand passageways, classical
                triglyph entablature & stepped attic, flanking pavilions, and oxidized-bronze Quadriga
                four-horse chariot + Winged Victoria silhouette perched proudly at z ≈ 3.00!
  - Front-Ctr:  Kreuzberg Red-Brick Corner Café & Currywurst/Bakery (克罗伊茨贝格红砖街角咖啡与烘焙坊) —
                warm Berlin clinker brick & cream plaster Gründerzeit corner building with arched café
                windows, dark-slate mansard roof, charcoal-and-mustard awning (y >= -1.12), outdoor café
                tables, crisp signage (BERLIN / KAFFEE / BÄCKEREI / KREUZBERG), 360° back facade & 4
                Berlin gas-style street lanterns (Anim_Lantern_0..3)
  - Elevated:   Unmistakable BVG bright sunny-yellow U-Bahn elevated train + yellow-accent portals
  - Street:     Iconic blue-square white 'U' Berlin U-Bahn totem, crisp yellow-charcoal BVG bus shelter on
                LEFT sidewalk (-2.25, -3.25), lush Berlin Linden (菩提树) trees, classic ivory-cream German
                taxi (Anim_Car_Taxi) & bright BVG yellow-and-white city mini-van (Anim_Car_KeiVan)

Outputs:
  models/berlin.blend, models/berlin.glb, models/berlin_preview.png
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
# Procedural CoreText Berlin Signage
# ---------------------------------------------------------------------------
def generate_berlin_textures():
    textures = generate_common_textures(seed=4930, sidewalk_tint=(0.80, 0.80, 0.81))

    textures["ber_main_sign"] = make_cjk_sign_image(
        "Tex_BER_Main_Sign",
        "BERLIN",
        bg_hex="#1c2129",
        fg_hex="#ffd426",
        border_hex="#f5c400",
        width=512,
        height=160,
        vertical=False,
        font_style="sans",
    )
    textures["ber_kaffee_sign"] = make_cjk_sign_image(
        "Tex_BER_Kaffee_Sign",
        "KAFFEE",
        bg_hex="#7c1d24",
        fg_hex="#fff2d4",
        border_hex="#e6b038",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["ber_bakery_sign"] = make_cjk_sign_image(
        "Tex_BER_Bakery_Sign",
        "BÄCKEREI",
        bg_hex="#183860",
        fg_hex="#fff5d8",
        border_hex="#f0c030",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    textures["ber_back_sign"] = make_cjk_sign_image(
        "Tex_BER_Back_Sign",
        "KREUZBERG",
        bg_hex="#262c36",
        fg_hex="#ffda44",
        border_hex="#d45234",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_BER_UBahn",
        "U",
        bg_hex="#00529b",
        fg_hex="#ffffff",
        border_hex="#f7f8fa",
    )
    return textures


def create_berlin_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#b58356", soil_dark_hex="#564a44", night_mode=night_mode)
    em_sign = 2.4 if night_mode else 0.16

    # Iconic Fernsehturm steel & observation glass + BVG sunny-yellow U-Bahn train body!
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#e4eaf2"),
        roughness=0.20,
        metallic=0.78,
        specular=0.80,
        coat=0.35,
    )
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#1f4e78"),
        roughness=0.12,
        metallic=0.25,
        specular=0.84,
        coat=0.58,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#2a6f82"),
        roughness=0.12,
        metallic=0.16,
        specular=0.82,
        coat=0.60,
    )
    # Unmistakable BVG bright sunny-yellow U-Bahn train body!
    M["train_body"] = make_mat(
        "Mat_Train_Body",
        hex_col("#f5c400"),
        roughness=0.24,
        metallic=0.12,
        coat=0.45,
    )

    M.update({
        # Fernsehturm Pale Concrete & Broadcast Spire Red/White
        "tv_concrete": make_mat("Mat_BER_TV_Concrete", hex_col("#dfe2e6"), roughness=0.66, specular=0.22),
        "tv_concrete_dark": make_mat("Mat_BER_TV_ConcreteDark", hex_col("#9ca4b0"), roughness=0.68),
        "spire_red": make_mat("Mat_BER_Spire_Red", hex_col("#d92626"), roughness=0.32, coat=0.35),
        "spire_white": make_mat("Mat_BER_Spire_White", hex_col("#f5f7fa"), roughness=0.32, coat=0.30),

        # Brandenburg Gate Warm Elbe-Sandstone & Oxidized-Bronze Quadriga
        "elbe_sandstone": make_mat("Mat_BER_Sandstone", hex_col("#e2d0b0"), roughness=0.64, specular=0.22),
        "elbe_sandstone_warm": make_mat("Mat_BER_Sandstone_Warm", hex_col("#cfb993"), roughness=0.68, specular=0.20),
        "quadriga_patina": make_mat("Mat_BER_Quadriga_Patina", hex_col("#3b7c6a"), roughness=0.34, metallic=0.52, specular=0.55),
        "quadriga_bronze": make_mat("Mat_BER_Quadriga_Bronze", hex_col("#6c5b3a"), roughness=0.36, metallic=0.64),

        # Kreuzberg Clinker Red-Brick & Cream Plaster Corner Café
        "clinker_brick": make_mat("Mat_BER_Clinker_Brick", hex_col("#9c3b2c"), roughness=0.72, specular=0.18),
        "clinker_dark": make_mat("Mat_BER_Clinker_Dark", hex_col("#6e2920"), roughness=0.76),
        "cream_plaster": make_mat("Mat_BER_Cream_Plaster", hex_col("#ebe1ca"), roughness=0.62),
        "slate_charcoal": make_mat("Mat_BER_Slate_Charcoal", hex_col("#2c323d"), roughness=0.50, metallic=0.18),
        "mustard_gold": make_mat("Mat_BER_Mustard", hex_col("#d8a224"), roughness=0.46),

        # BVG Yellow, German Ivory Taxi, Linden Blooms
        "bvg_yellow": make_mat("Mat_BER_BVG_Yellow", hex_col("#f5c400"), roughness=0.24, coat=0.48),
        "bvg_charcoal": make_mat("Mat_BER_BVG_Charcoal", hex_col("#222832"), roughness=0.34, metallic=0.28),
        "taxi_ivory": make_mat("Mat_BER_Taxi_Ivory", hex_col("#efe3c0"), roughness=0.24, coat=0.56),
        "linden_bloom": make_mat("Mat_BER_Linden_Bloom", hex_col("#d4e66a"), roughness=0.54),
        "marigold_yellow": make_mat("Mat_BER_Marigold", hex_col("#f5b81d"), roughness=0.48),

        # Signage (WebGL contract!)
        "ber_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#1c2129"), roughness=0.24, emission_strength=em_sign, image=textures["ber_main_sign"], image_emission=True),
        "ber_kaffee_sign": make_mat("Mat_Neon_Cyan", hex_col("#7c1d24"), roughness=0.22, emission_strength=em_sign, image=textures["ber_kaffee_sign"], image_emission=True),
        "ber_bakery_sign": make_mat("Mat_PA_Sign", hex_col("#183860"), roughness=0.22, emission_strength=em_sign, image=textures["ber_bakery_sign"], image_emission=True),
        "ber_back_sign": make_mat("Mat_Neon_Purple", hex_col("#262c36"), roughness=0.22, emission_strength=em_sign, image=textures["ber_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#00529b"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Fernsehturm / Berlin TV Tower (柏林电视塔)
# ---------------------------------------------------------------------------
def build_fernsehturm(root, M):
    # Centered at (-2.38, 1.18, 0.0), base radius 0.72 -> y_max = 1.90 <= 2.45
    fg = make_empty("Landmark_Fernsehturm", location=(-2.38, 1.18, 0.0), parent=root)

    # 1. Modernist Alexanderplatz Pavilion Base (z = 0.0 .. 0.56)
    cyl_obj("TV_Plaza_Plinth", (0.0, 0.0, 0.055), 0.78, 0.11, M["tv_concrete_dark"], vertices=24, bevel=0.014, parent=fg)
    cyl_obj("TV_Pavilion_Core", (0.0, 0.0, 0.28), 0.58, 0.36, M["podium_glass"], vertices=24, parent=fg)
    # Pleated iconic modernist jagged concrete roof petals radiating around the glass pavilion!
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        # Vertical mullion rib
        box_obj(f"TV_PavMull_{k}", (ca * 0.59, sa * 0.59, 0.28), (0.032, 0.032, 0.36), M["tv_concrete"], bevel=0.005, rotation=(0, 0, ang), parent=fg)
        # Pleated roof petal
        box_obj(
            f"TV_PavRoof_{k}",
            (ca * 0.46, sa * 0.46, 0.48),
            (0.46, 0.20, 0.045),
            M["tv_concrete"],
            bevel=0.008,
            rotation=(0.0, math.radians(-10.0), ang),
            parent=fg,
        )
    cyl_obj("TV_Pavilion_Collar", (0.0, 0.0, 0.54), 0.36, 0.12, M["tv_concrete_dark"], vertices=20, radius2=0.29, parent=fg)

    # 2. Unmistakable Slender Pale-Concrete Tapering Shaft (z = 0.54 .. 3.36)
    cyl_obj("TV_Shaft_Lower", (0.0, 0.0, 1.38), 0.275, 1.68, M["tv_concrete"], vertices=28, radius2=0.205, parent=fg)
    cyl_obj("TV_Shaft_Upper", (0.0, 0.0, 2.78), 0.205, 1.24, M["tv_concrete"], vertices=28, radius2=0.148, parent=fg)
    # Subtle architectural concrete joint rings up the shaft
    for rz, rrad in ((1.10, 0.258), (1.75, 0.228), (2.40, 0.194), (3.00, 0.166)):
        cyl_obj(f"TV_ShaftRing_{rz:.2f}", (0.0, 0.0, rz), rrad, 0.030, M["tv_concrete_dark"], vertices=24, parent=fg)

    # Flared concrete neck transition into the disco sphere (z = 3.22 .. 3.44)
    cyl_obj("TV_Neck_Flare", (0.0, 0.0, 3.34), 0.16, 0.24, M["tv_concrete_dark"], vertices=24, radius2=0.29, parent=fg)
    cyl_obj("TV_Neck_LED",   (0.0, 0.0, 3.36), 0.26, 0.032, M["cbd_led_cyan"], vertices=24, parent=fg)

    # 3. Gleaming Faceted Silver-Steel Disco Sphere (z_center = 3.76, radius = 0.50)!
    z_sph = 3.76
    r_sph = 0.50
    # Faceted silver steel core (low-subdivision icosphere flat-shaded gives real Berlin diamond steel facets!)
    sphere_obj("TV_Sphere_Steel", (0.0, 0.0, z_sph), (r_sph, r_sph, r_sph * 0.98), M["pa_steel"], subdivisions=2, parent=fg, smooth=False)

    # Observation Deck & Revolving Telecafé Window Band wrapping lower-mid sphere (Mat_PA_Glass + warm lit bays!)
    cyl_obj("TV_Obs_GlassBand", (0.0, 0.0, z_sph - 0.06), r_sph * 0.995, 0.21, M["pa_glass"], vertices=28, radius2=r_sph * 1.005, parent=fg)
    cyl_obj("TV_Obs_RimBot",    (0.0, 0.0, z_sph - 0.17), r_sph * 0.955, 0.034, M["pa_steel_dark"], vertices=28, parent=fg)
    cyl_obj("TV_Obs_RimTop",    (0.0, 0.0, z_sph + 0.05), r_sph * 1.015, 0.034, M["pa_steel_dark"], vertices=28, parent=fg)

    # Vertical silver window mullions & warm glowing Telecafé observation panes around the entire 360° equator!
    for k in range(20):
        ang = (k / 20.0) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        box_obj(
            f"TV_ObsMull_{k}",
            (ca * (r_sph + 0.008), sa * (r_sph + 0.008), z_sph - 0.06),
            (0.022, 0.022, 0.19),
            M["pa_steel"],
            bevel=0.003,
            rotation=(0, 0, ang),
            parent=fg,
        )
        if k % 2 == 0:
            ang_w = ang + math.pi / 20.0
            box_obj(
                f"TV_ObsLit_{k}",
                (math.cos(ang_w) * (r_sph + 0.004), math.sin(ang_w) * (r_sph + 0.004), z_sph - 0.06),
                (0.014, 0.11, 0.12),
                M["window_lit_warm"] if k % 4 == 0 else M["window_lit_soft"],
                bevel=0.002,
                rotation=(0, 0, ang_w),
                parent=fg,
            )

    # Upper silver steel meridian accent ribs + glowing magenta/gold crown collar above sphere
    for lat_z, lat_r in ((z_sph + 0.22, 0.455), (z_sph + 0.36, 0.345), (z_sph - 0.28, 0.415)):
        cyl_obj(f"TV_SphRing_{lat_z:.2f}", (0.0, 0.0, lat_z), lat_r, 0.020, M["pa_steel_dark"], vertices=24, parent=fg)
    cyl_obj("TV_Crown_Collar", (0.0, 0.0, z_sph + 0.48), 0.20, 0.08, M["pa_steel_dark"], vertices=20, radius2=0.14, parent=fg)
    cyl_obj("TV_Crown_LED",    (0.0, 0.0, z_sph + 0.52), 0.165, 0.028, M["cbd_led_magenta"], vertices=20, parent=fg)

    # 4. Dramatic Red-and-White Striped Broadcast Spire (z = 4.28 .. 5.58)!
    spire_segs = [
        (4.36, 0.105, 0.085, 0.18, M["spire_white"]),
        (4.54, 0.085, 0.068, 0.18, M["spire_red"]),
        (4.72, 0.068, 0.056, 0.18, M["spire_white"]),
        (4.90, 0.056, 0.044, 0.18, M["spire_red"]),
        (5.08, 0.044, 0.034, 0.18, M["spire_white"]),
        (5.26, 0.034, 0.024, 0.18, M["spire_red"]),
        (5.44, 0.024, 0.012, 0.20, M["spire_white"]),
    ]
    for si, (sz, r1, r2, sh, smat) in enumerate(spire_segs):
        cyl_obj(f"TV_SpireSeg_{si}", (0.0, 0.0, sz), r1, sh, smat, vertices=16, radius2=r2, parent=fg)
    # Microwave antenna collar rings on spire
    for pz, pr in ((4.44, 0.14), (4.68, 0.115)):
        cyl_obj(f"TV_DishDeck_{pz:.2f}", (0.0, 0.0, pz), pr, 0.028, M["pa_steel_dark"], vertices=16, parent=fg)
    # Cyan aviation night beacon at apex (z = 5.58)!
    sphere_obj("TV_Apex_Beacon", (0.0, 0.0, 5.58), 0.034, M["cbd_led_cyan"], subdivisions=2, parent=fg)

    return fg


# ---------------------------------------------------------------------------
# Landmark #2: Brandenburg Gate (勃兰登堡门)
# ---------------------------------------------------------------------------
def build_brandenburg_gate(root, M):
    # Centered at (0.32, 1.46, 0.0), width 1.78, depth 1.04 -> x_max = 1.21 < 1.30, y_max = 1.98 <= 2.45!
    bg = make_empty("Landmark_Brandenburg_Gate", location=(0.32, 1.46, 0.0), parent=root)

    # 1. Stepped Pariser Platz Sandstone Plinth & Reflective Pool Accent (Mat_Bamboo_Glass)
    box_obj("BG_Plaza_Base", (0.0, 0.0, 0.055), (1.78, 1.04, 0.11), M["elbe_sandstone_warm"], bevel=0.016, parent=bg)
    box_obj("BG_Plaza_Step", (0.0, 0.0, 0.125), (1.68, 0.86, 0.05), M["elbe_sandstone"], bevel=0.012, parent=bg)
    # Subtle Pariser Platz twin shallow reflecting pools on front corners (uses Mat_Bamboo_Glass!)
    for sx in (-0.64, 0.64):
        box_obj(f"BG_PoolFrame_{sx:.2f}", (sx, -0.44, 0.12), (0.34, 0.14, 0.04), M["elbe_sandstone"], bevel=0.006, parent=bg)
        box_obj(f"BG_PoolWater_{sx:.2f}", (sx, -0.44, 0.138), (0.28, 0.09, 0.018), M["bamboo_glass"], bevel=0.003, parent=bg)

    # 2. Iconic 6 Pairs of Fluted Doric Columns forming 5 Monumental Passageways (z = 0.15 .. 1.56)!
    # Slightly wider central Royal Passageway between x = -0.17 and +0.17
    col_xs = (-0.75, -0.46, -0.17, 0.17, 0.46, 0.75)
    col_ys = (-0.24, 0.24)
    col_h = 1.38
    col_z = 0.15 + col_h / 2.0

    for ci, cx in enumerate(col_xs):
        # Connecting interior partition stone screen wall between front & back columns (authentic to Brandenburg Gate!)
        box_obj(f"BG_WallPier_{ci}", (cx, 0.0, col_z - 0.04), (0.095, 0.38, col_h - 0.08), M["elbe_sandstone_warm"], bevel=0.008, parent=bg)
        for yi, cy in enumerate(col_ys):
            # Classical Doric plinth, tapered fluted shaft (12 vertices), echinus necking & square abacus
            box_obj(f"BG_ColBase_{ci}_{yi}", (cx, cy, 0.18), (0.145, 0.145, 0.065), M["elbe_sandstone"], bevel=0.008, parent=bg)
            cyl_obj(f"BG_ColShaft_{ci}_{yi}", (cx, cy, col_z), 0.062, col_h, M["elbe_sandstone"], vertices=12, radius2=0.051, smooth=False, parent=bg)
            cyl_obj(f"BG_ColCap_{ci}_{yi}",   (cx, cy, 1.50), 0.052, 0.055, M["elbe_sandstone"], vertices=12, radius2=0.072, parent=bg)
            box_obj(f"BG_ColAbac_{ci}_{yi}",  (cx, cy, 1.54), (0.145, 0.145, 0.042), M["elbe_sandstone"], bevel=0.006, parent=bg)

    # Subtle warm gold night uplight strips nestled at the top of the 5 passageways
    for pi, px in enumerate((-0.605, -0.315, 0.0, 0.315, 0.605)):
        box_obj(f"BG_PassageGlow_{pi}", (px, 0.0, 1.54), (0.14, 0.34, 0.025), M["window_lit_warm"], bevel=0.004, parent=bg)

    # Low Flanking Classical Guardhouse Wings on Left & Right ends (authentic Brandenburger Tor Torhäuser!)
    for sx in (-0.86, 0.86):
        box_obj(f"BG_Wing_{sx:.2f}", (sx, 0.0, 0.48), (0.18, 0.56, 0.66), M["elbe_sandstone_warm"], bevel=0.010, parent=bg)
        box_obj(f"BG_WingCap_{sx:.2f}", (sx, 0.0, 0.83), (0.22, 0.62, 0.065), M["elbe_sandstone"], bevel=0.010, parent=bg)
        box_obj(f"BG_WingWinF_{sx:.2f}", (sx, -0.285, 0.48), (0.10, 0.02, 0.24), M["window_lit_soft"], bevel=0.003, parent=bg)
        box_obj(f"BG_WingWinB_{sx:.2f}", (sx,  0.285, 0.48), (0.10, 0.02, 0.24), M["window_lit_soft"], bevel=0.003, parent=bg)

    # 3. Classical Doric Entablature (Architrave, Triglyph Frieze & Dentil Cornice, z = 1.56 .. 1.94)
    box_obj("BG_Architrave", (0.0, 0.0, 1.62), (1.72, 0.66, 0.12), M["elbe_sandstone"], bevel=0.012, parent=bg)
    box_obj("BG_Frieze",     (0.0, 0.0, 1.74), (1.68, 0.62, 0.14), M["elbe_sandstone_warm"], bevel=0.010, parent=bg)
    # Sculpted Doric triglyph relief blocks along front & back frieze!
    for ti in range(11):
        tx = -0.75 + ti * 0.15
        for ty in (-0.315, 0.315):
            box_obj(f"BG_Triglyph_{ti}_{ty:.2f}", (tx, ty, 1.74), (0.055, 0.028, 0.12), M["elbe_sandstone"], bevel=0.004, parent=bg)
    box_obj("BG_Cornice",    (0.0, 0.0, 1.87), (1.82, 0.76, 0.11), M["elbe_sandstone"], bevel=0.016, parent=bg)
    # Warm gold LED accent along entablature ledge
    box_obj("BG_CorniceLED", (0.0, 0.0, 1.93), (1.70, 0.68, 0.022), M["cbd_led_gold"], bevel=0.004, parent=bg)

    # 4. Stepped Neoclassical Attic & Central Quadriga Pedestal (z = 1.94 .. 2.38)
    box_obj("BG_Attic_Main", (0.0, 0.0, 2.06), (1.58, 0.56, 0.22), M["elbe_sandstone"], bevel=0.014, parent=bg)
    box_obj("BG_Attic_Cap",  (0.0, 0.0, 2.18), (1.64, 0.62, 0.055), M["elbe_sandstone_warm"], bevel=0.010, parent=bg)
    # Central raised pedestal for the Quadriga
    box_obj("BG_Quad_Ped",   (0.0, 0.0, 2.28), (0.86, 0.54, 0.18), M["elbe_sandstone"], bevel=0.012, parent=bg)
    box_obj("BG_Quad_Cap",   (0.0, 0.0, 2.38), (0.92, 0.58, 0.045), M["elbe_sandstone_warm"], bevel=0.008, parent=bg)
    # Classical relief panel accents on front & back attic
    for ty in (-0.285, 0.285):
        box_obj(f"BG_Relief_{ty:.2f}", (0.0, ty, 2.06), (0.92, 0.025, 0.12), M["elbe_sandstone_warm"], bevel=0.005, parent=bg)

    # 5. ICONIC OXIDIZED-BRONZE QUADRIGA (4 Horses, Chariot & Winged Victoria, z = 2.40 .. 3.04)!
    # Facing -Y (toward Pariser Platz & hero camera!)
    qg = make_empty("BG_Quadriga", location=(0.0, 0.0, 2.40), parent=bg)
    for hi, hx in enumerate((-0.24, -0.08, 0.08, 0.24)):
        # Rearing bronze horse torso, arched neck, sculpted head & prancing legs
        box_obj(f"Quad_HorseBody_{hi}", (hx, -0.06, 0.19), (0.072, 0.22, 0.095), M["quadriga_patina"], bevel=0.022, rotation=(math.radians(-10), 0, 0), parent=qg)
        box_obj(f"Quad_HorseNeck_{hi}", (hx, -0.16, 0.28), (0.052, 0.075, 0.14), M["quadriga_patina"], bevel=0.014, rotation=(math.radians(22), 0, 0), parent=qg)
        box_obj(f"Quad_HorseHead_{hi}", (hx, -0.22, 0.34), (0.044, 0.10, 0.055), M["quadriga_patina"], bevel=0.012, rotation=(math.radians(-28), 0, 0), parent=qg)
        # Rear & prancing front legs
        cyl_obj(f"Quad_LegR_{hi}", (hx,  0.02, 0.08), 0.018, 0.16, M["quadriga_patina"], vertices=8, parent=qg)
        cyl_obj(f"Quad_LegF_{hi}", (hx, -0.14, 0.10), 0.016, 0.14, M["quadriga_patina"], vertices=8, rotation=(math.radians(24), 0, 0), parent=qg)

    # Bronze Two-Wheeled Chariot behind the 4 horses
    box_obj("Quad_ChariotBody", (0.0, 0.14, 0.17), (0.24, 0.16, 0.16), M["quadriga_patina"], bevel=0.020, parent=qg)
    for wx in (-0.14, 0.14):
        cyl_obj(f"Quad_Wheel_{wx:.2f}", (wx, 0.14, 0.095), 0.090, 0.026, M["quadriga_bronze"], vertices=14, rotation=(0, math.radians(90), 0), parent=qg)

    # Winged Goddess Victoria standing upright in the chariot with staff & golden oak wreath!
    cyl_obj("Quad_VictoriaBody", (0.0, 0.13, 0.34), 0.045, 0.24, M["quadriga_patina"], vertices=12, radius2=0.032, parent=qg)
    sphere_obj("Quad_VictoriaHead", (0.0, 0.13, 0.49), 0.036, M["quadriga_patina"], subdivisions=2, parent=qg)
    # Sculpted outstretched bronze wings
    for sx in (-1.0, 1.0):
        box_obj(
            f"Quad_Wing_{sx:.0f}",
            (sx * 0.10, 0.16, 0.42),
            (0.16, 0.024, 0.12),
            M["quadriga_patina"],
            bevel=0.008,
            rotation=(0.0, math.radians(-26 * sx), math.radians(-18 * sx)),
            parent=qg,
        )
    # Iconic standard staff & golden wreath held aloft (reaches z ≈ 3.04!)
    cyl_obj("Quad_Staff", (0.055, 0.09, 0.44), 0.010, 0.40, M["quadriga_bronze"], vertices=8, parent=qg)
    cyl_obj("Quad_Wreath", (0.055, 0.09, 0.62), 0.046, 0.018, M["cbd_led_gold"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    return bg


# ---------------------------------------------------------------------------
# Hero Street Building: Kreuzberg Red-Brick Corner Café & Currywurst/Bakery
# ---------------------------------------------------------------------------
def build_kreuzberg_corner_cafe(root, M):
    # Centered at (-0.36, -0.20, 0.0), W = 2.10, D = 1.06 -> front y = -0.73, back y = +0.33
    # Awnings, tables & lanterns strictly inside y >= -1.12 (curb at y = -1.18)!
    hg = make_empty("Hero_Kreuzberg_Cafe", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.10, 1.06
    H_g, H_u = 0.78, 0.92

    # 1. Ground Floor: Warm Berlin Clinker Red-Brick Café & Bakery
    box_obj("BER_Ground_Brick", (0.0, 0.0, H_g / 2.0), (W, D, H_g), M["clinker_brick"], bevel=0.018, parent=hg)
    box_obj("BER_Plinth",       (0.0, 0.0, 0.065), (W + 0.04, D + 0.04, 0.13), M["elbe_sandstone_warm"], bevel=0.012, parent=hg)
    # Corner sandstone pilasters & ground/upper belt course
    for cx in (-W / 2.0 + 0.04, W / 2.0 - 0.04):
        for cy in (-D / 2.0 + 0.04, D / 2.0 - 0.04):
            box_obj(f"BER_CornerP_{cx:.2f}_{cy:.2f}", (cx, cy, (H_g + H_u) / 2.0), (0.12, 0.12, H_g + H_u), M["elbe_sandstone"], bevel=0.012, parent=hg)

    # Arched Berlin Café Storefront Windows & Central Wooden Door
    for sx, wmat in ((-0.64, M["podium_glass"]), (0.64, M["shop_interior"])):
        box_obj(f"BER_ShopFrame_{sx:.2f}", (sx, -D / 2.0 - 0.008, 0.40), (0.58, 0.04, 0.50), M["slate_charcoal"], bevel=0.008, parent=hg)
        box_obj(f"BER_ShopGlass_{sx:.2f}", (sx, -D / 2.0 - 0.020, 0.39), (0.50, 0.022, 0.42), wmat, bevel=0.004, parent=hg)
        # Arched top fanlight illusion
        cyl_obj(f"BER_ShopArch_{sx:.2f}", (sx, -D / 2.0 - 0.016, 0.56), 0.24, 0.030, M["slate_charcoal"], vertices=16, rotation=(math.radians(90), 0, 0), parent=hg)
        cyl_obj(f"BER_ShopArchG_{sx:.2f}", (sx, -D / 2.0 - 0.022, 0.56), 0.19, 0.022, wmat, vertices=16, rotation=(math.radians(90), 0, 0), parent=hg)
    box_obj("BER_Cafe_DoorF", (0.0, -D / 2.0 - 0.010, 0.37), (0.34, 0.04, 0.60), M["slate_charcoal"], bevel=0.006, parent=hg)
    box_obj("BER_Cafe_DoorG", (0.0, -D / 2.0 - 0.022, 0.40), (0.24, 0.024, 0.44), M["shop_interior"], bevel=0.004, parent=hg)

    # 2. Upper Floor: Classic Berlin Gründerzeit Cream Plaster with Brick Trim & Arched Windows
    z_u = H_g + H_u / 2.0
    box_obj("BER_Mid_Belt",   (0.0, 0.0, H_g + 0.02), (W + 0.08, D + 0.08, 0.08), M["elbe_sandstone"], bevel=0.014, parent=hg)
    box_obj("BER_Upper_Wall", (0.0, 0.0, z_u), (W - 0.02, D - 0.02, H_u), M["cream_plaster"], bevel=0.018, parent=hg)
    box_obj("BER_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.02), (W + 0.12, D + 0.12, 0.085), M["elbe_sandstone"], bevel=0.016, parent=hg)

    # 3 Tall Front & Back Upper Windows with Classical Sandstone Pediments & Mullions
    for wi, wx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if wi != 1 else M["window_lit_soft"]
        for sgn, sfx in ((-1.0, "F"), (1.0, "B")):
            wy = sgn * (D / 2.0 + 0.004)
            box_obj(f"BER_UWinF_{sfx}_{wi}", (wx, wy, z_u + 0.04), (0.38, 0.036, 0.50), M["clinker_brick"], bevel=0.007, parent=hg)
            box_obj(f"BER_UWinG_{sfx}_{wi}", (wx, wy + sgn * 0.012, z_u + 0.04), (0.30, 0.020, 0.42), wmat if sfx == "F" else M["window_lit_soft"], bevel=0.003, parent=hg)
            box_obj(f"BER_UMullV_{sfx}_{wi}", (wx, wy + sgn * 0.018, z_u + 0.04), (0.018, 0.016, 0.42), M["cream_plaster"], bevel=0.002, parent=hg)
            box_obj(f"BER_UMullH_{sfx}_{wi}", (wx, wy + sgn * 0.018, z_u + 0.10), (0.30, 0.016, 0.018), M["cream_plaster"], bevel=0.002, parent=hg)
            box_obj(f"BER_USill_{sfx}_{wi}",  (wx, wy + sgn * 0.022, z_u - 0.22), (0.44, 0.06, 0.04), M["elbe_sandstone"], bevel=0.006, parent=hg)
            box_obj(f"BER_UPed_{sfx}_{wi}",   (wx, wy + sgn * 0.022, z_u + 0.31), (0.44, 0.06, 0.045), M["elbe_sandstone"], bevel=0.006, parent=hg)

    # Right Side Elevation facing Road B
    box_obj("BER_SideWin_U", (W / 2.0 + 0.006, 0.0, z_u + 0.04), (0.036, 0.44, 0.48), M["clinker_brick"], bevel=0.007, parent=hg)
    box_obj("BER_SideGl_U",  (W / 2.0 + 0.018, 0.0, z_u + 0.04), (0.020, 0.34, 0.40), M["window_lit_warm"], bevel=0.003, parent=hg)
    box_obj("BER_SideWin_G", (W / 2.0 + 0.006, 0.0, 0.40), (0.036, 0.52, 0.46), M["slate_charcoal"], bevel=0.007, parent=hg)
    box_obj("BER_SideGl_G",  (W / 2.0 + 0.018, 0.0, 0.40), (0.020, 0.44, 0.38), M["podium_glass"], bevel=0.003, parent=hg)

    # 3. Classic Berlin Mansard Slate Roof with Dormer Windows & Brick Chimneys (z = 1.74 .. 2.18)
    z_r = H_g + H_u + 0.06
    bm = bmesh.new()
    rx0, ry0 = W / 2.0 + 0.02, D / 2.0 + 0.02
    rx1, ry1 = W / 2.0 - 0.22, D / 2.0 - 0.22
    zh = 0.40
    vb = [bm.verts.new((-rx0, -ry0, z_r)), bm.verts.new((rx0, -ry0, z_r)), bm.verts.new((rx0, ry0, z_r)), bm.verts.new((-rx0, ry0, z_r))]
    vt = [bm.verts.new((-rx1, -ry1, z_r + zh)), bm.verts.new((rx1, -ry1, z_r + zh)), bm.verts.new((rx1, ry1, z_r + zh)), bm.verts.new((-rx1, ry1, z_r + zh))]
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("BER_Mansard_Roof", bm, M["slate_charcoal"], parent=hg, smooth=False)
    box_obj("BER_Roof_RidgeCap", (0.0, 0.0, z_r + zh + 0.02), (W - 0.40, D - 0.40, 0.045), M["elbe_sandstone_warm"], bevel=0.008, parent=hg)

    # Cute Front & Back Mansard Dormers + Clinker Chimneys
    for dx in (-0.54, 0.54):
        for sgn, sfx in ((-1.0, "F"), (1.0, "B")):
            box_obj(f"BER_Dormer_{sfx}_{dx:.2f}", (dx, sgn * (D / 2.0 - 0.12), z_r + 0.20), (0.28, 0.20, 0.24), M["cream_plaster"], bevel=0.008, parent=hg)
            box_obj(f"BER_DormerCap_{sfx}_{dx:.2f}", (dx, sgn * (D / 2.0 - 0.12), z_r + 0.34), (0.33, 0.24, 0.05), M["slate_charcoal"], bevel=0.008, parent=hg)
            box_obj(f"BER_DormerGl_{sfx}_{dx:.2f}", (dx, sgn * (D / 2.0 - 0.01), z_r + 0.19), (0.16, 0.02, 0.14), M["window_lit_soft"], bevel=0.003, parent=hg)
    for cx in (-0.42, 0.44):
        box_obj(f"BER_Chimney_{cx:.2f}", (cx, 0.14, z_r + zh + 0.14), (0.18, 0.18, 0.28), M["clinker_dark"], bevel=0.010, parent=hg)
        box_obj(f"BER_ChimCap_{cx:.2f}", (cx, 0.14, z_r + zh + 0.29), (0.22, 0.22, 0.035), M["elbe_sandstone"], bevel=0.006, parent=hg)

    # 4. Charcoal-and-Mustard Striped Awning (outer edge y_local = -0.73 -> y_world = -0.93 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["slate_charcoal"] if si % 2 == 0 else M["mustard_gold"]
        box_obj(f"BER_Awning_{si}", (sx, -D / 2.0 - 0.10, H_g - 0.08), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Outdoor Kreuzberg Café & Currywurst Tables (y_world = -0.88 >= -1.12!)
    for idx, tx in enumerate((-0.62, 0.48)):
        ty = -D / 2.0 - 0.15  # y_local = -0.68 -> y_world = -0.88
        cyl_obj(f"BER_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["cream_plaster"], vertices=16, parent=hg)
        cyl_obj(f"BER_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["slate_charcoal"], vertices=10, parent=hg)
        # Coffee mug + golden currywurst/pretzel plate
        cyl_obj(f"BER_Coffee_{idx}", (tx - 0.032, ty, 0.228), 0.020, 0.044, M["slate_charcoal"], vertices=10, parent=hg)
        box_obj(f"BER_WurstTray_{idx}", (tx + 0.032, ty, 0.214), (0.062, 0.040, 0.012), M["spire_white"], bevel=0.003, parent=hg)
        box_obj(f"BER_Wurst_{idx}", (tx + 0.032, ty, 0.224), (0.045, 0.018, 0.012), M["clinker_brick"], bevel=0.004, parent=hg)
        for dx, cmat in ((-0.130, M["bvg_yellow"]), (0.130, M["slate_charcoal"])):
            cyl_obj(f"BER_Chair_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, cmat, vertices=12, parent=hg)

    # 5. Back Elevation 360° Courtyard Details
    box_obj("BER_BackDoorF", (0.0, D / 2.0 + 0.018, 0.34), (0.36, 0.04, 0.60), M["elbe_sandstone"], bevel=0.006, parent=hg)
    box_obj("BER_BackDoor",  (0.0, D / 2.0 + 0.026, 0.34), (0.28, 0.03, 0.52), M["slate_charcoal"], bevel=0.004, parent=hg)
    for ax in (-0.68, 0.68):
        box_obj(f"BER_BackWinG_{ax:.2f}", (ax, D / 2.0 + 0.012, 0.42), (0.36, 0.036, 0.36), M["window_lit_soft"], bevel=0.006, parent=hg)
        box_obj(f"BER_BackAC_{ax:.2f}", (ax, D / 2.0 + 0.09, 0.16), (0.24, 0.14, 0.18), M["ac_white"], bevel=0.012, parent=hg)

    # 6. Crisp Berlin Signboards (ALL via sign_box!)
    sign_box("Sign_BER_Main",   (0.0, -D / 2.0 - 0.055, H_g + 0.12), (1.16, 0.068, 0.27), M["ber_main_sign"], M["bvg_yellow"], face_axis="y", parent=hg)
    sign_box("Sign_BER_Kaffee", (W / 2.0 + 0.045, 0.0, H_g + 0.05),  (0.068, 0.64, 0.25), M["ber_kaffee_sign"], M["mustard_gold"], face_axis="x", parent=hg)
    sign_box("Sign_BER_Bakery", (-W / 2.0 - 0.26, -D / 2.0 + 0.04, H_g + 0.44), (0.54, 0.068, 0.24), M["ber_bakery_sign"], M["slate_charcoal"], face_axis="y", parent=hg)
    for bz in (H_g + 0.38, H_g + 0.50):
        box_obj(f"Sign_Bak_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.10, 0.024, 0.024), M["slate_charcoal"], bevel=0.004, parent=hg)
    sign_box("Sign_BER_Back", (0.0, D / 2.0 + 0.055, H_g + 0.08), (0.76, 0.065, 0.24), M["ber_back_sign"], M["bvg_yellow"], face_axis="y", parent=hg)

    # 7. Four Berlin Gas-Style Street Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["slate_charcoal"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.062, 0.062, 0.082), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.042, 0.024, M["slate_charcoal"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.030, 0.020, M["slate_charcoal"], vertices=8, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Berlin Street Features: LEFT BVG Shelter, U-Bahn 'U' Totem, Linden Trees
# ---------------------------------------------------------------------------
def build_berlin_street_features(root, M):
    fg = make_empty("Berlin_Street_Features", parent=root)

    # 1. Crisp Yellow-Charcoal BVG Bus Shelter on LEFT sidewalk (-2.25, -3.25)
    #    (Width 1.32 -> x in [-2.91, -1.59], safely clear of Anim_Pedestrian_1 at (-0.92, -3.22) & Ped_0 at (-3.45, -3.52)!)
    shg = make_empty("BER_BVG_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.32, 0.54, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.54, 0.54):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["bvg_charcoal"], vertices=12, parent=shg)
    # Crisp charcoal-and-BVG-yellow modern shelter roof
    box_obj("Shelter_Canopy",     (0.0, -0.01, 0.89), (1.38, 0.58, 0.055), M["bvg_charcoal"], bevel=0.016, rotation=(math.radians(-5), 0, 0), parent=shg)
    box_obj("Shelter_YellowBand", (0.0,  0.26, 0.88), (1.38, 0.06, 0.072), M["bvg_yellow"], bevel=0.010, parent=shg)
    # Illuminated Berlin U/S-Bahn Transit Map facing Road A
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.00, 0.065, 0.60), M["bvg_charcoal"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.88, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.88, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # BVG yellow-accented modern bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.84, 0.18, 0.036), M["bvg_yellow"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["bvg_charcoal"], bevel=0.005, parent=shg)

    # 2. Iconic Blue-Square White 'U' Berlin U-Bahn Totem at (-2.12, -0.94)
    mg = make_empty("BER_UBahn_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["bvg_charcoal"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["bvg_yellow"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["bvg_charcoal"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["bvg_charcoal"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["bvg_yellow"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Berlin Linden (菩提树 / Unter den Linden) Trees — clear of LEFT shelter & streetlamps!
    canopy_mats = [M["foliage_green"], M["foliage_light"]]
    build_tree_generic("Tree_Linden_LeftPlaza",  (-3.36, -0.20, 0.0), 0.96, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["linden_bloom"], seed=4901, style="round")
    build_tree_generic("Tree_Linden_RightSide",  ( 3.44,  1.15, 0.0), 0.96, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["linden_bloom"], seed=4902, style="round")
    build_tree_generic("Tree_Linden_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["linden_bloom"], seed=4903, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_berlin_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_berlin_textures()
    M = create_berlin_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=4930, bush_accent_mat=M["marigold_yellow"])
    build_fernsehturm(root, M)
    build_brandenburg_gate(root, M)
    build_kreuzberg_corner_cafe(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["bvg_charcoal"],
        portal_accent_mat=M["bvg_yellow"],
        flower_mats=[M["marigold_yellow"], M["linden_bloom"], M["bvg_yellow"]],
        seed=4931,
    )
    build_berlin_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["bvg_charcoal"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Berlin Vehicles:
    #   - Classic Ivory-Cream German Taxi (Anim_Car_Taxi, Hellelfenbein!)
    #   - Bright BVG Yellow-and-White City Mini-Van (Anim_Car_KeiVan)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_ivory"], M["taxi_ivory"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["bvg_yellow"], M["car_white"],  M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.18, 2.02, 6.08), loc2=(1.62, 2.52, 4.38))

    setup_studio_and_export(
        root,
        city_slug="berlin",
        opts=opts,
        sky_top="#70ade6",
        sky_mid="#cce2f5",
        sky_bot="#f0ece3",
        ortho_scale=13.7,
        target_z=1.85,
    )


if __name__ == "__main__":
    build_berlin_diorama()
