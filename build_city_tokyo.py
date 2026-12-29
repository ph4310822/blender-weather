"""Tokyo (东京) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Tokyo Tower (东京塔) — iconic international-orange & crisp-white tapered Eiffel-inspired steel
                lattice broadcast tower (z = 0..5.56) with FootTown podium, 4 curving lattice legs, arched portals,
                glowing Main Deck & Top Deck observation boxes, horizontal cross-bracing bands & red-white spire
  - Back-Right: Senso-ji Five-Story Pagoda (浅草寺五重塔) — vermilion-red pillars, white plaster walls, 5 tiered
                upturned dark-slate kawara roofs with crisp white trim & corner bells, golden sorin finial spire
                (z = 0..3.54), seated on an Edo granite temple podium with stone lanterns (y_max <= 2.20)
  - Front-Ctr:  Shibuya/Shinjuku Corner Ramen & Izakaya (東京ラーメン・居酒屋) — dark smoked cedar lattice,
                indigo noren curtains, glowing shoji counter (Mat_Ramen_Shoji), 4 swaying red chochin lanterns
                (Anim_Lantern_0..3), outdoor ramen stools & bowls (y >= -1.12), crisp CoreText Japanese signage
                (東京ラーメン / 居酒屋 / 渋谷 / 新宿 / 浅草), and 360° back alley detail
  - Elevated:   JR Yamanote Line Elevated Train (white + lime-green stripe) + Sakura blossom viaduct planters
  - Street:     Tokyo Metro sky-blue 'T' / '東京' totem, Japanese minimalist cedar-steel shelter on RIGHT (3.44, 1.08),
                classic red-white Japanese vending machine, blooming Sakura Cherry Blossom trees, Black-Gold Tokyo
                Crown Taxi (Anim_Car_Taxi) & Crisp White Kei Delivery Van (Anim_Car_KeiVan)

Outputs:
  models/tokyo.blend, models/tokyo.glb, models/tokyo_preview.png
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
# Procedural Textures & Native CoreText Japanese Signage
# ---------------------------------------------------------------------------
def generate_tokyo_textures():
    textures = generate_common_textures(seed=8103, sidewalk_tint=(0.81, 0.81, 0.82))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 東京ラーメン
    textures["tokyo_main_sign"] = make_cjk_sign_image(
        "Tex_Tokyo_Main_Sign",
        "東京ラーメン",
        bg_hex="#1c1618",
        fg_hex="#fff0c8",
        border_hex="#e63e28",
        width=600,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Izakaya Sign (Mat_PA_Sign): 居酒屋
    textures["tokyo_vert_sign"] = make_cjk_sign_image(
        "Tex_Tokyo_Vert_Sign",
        "居酒屋",
        bg_hex="#c4221e",
        fg_hex="#fff6dc",
        border_hex="#f2c44e",
        width=192,
        height=440,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Shibuya Neon (Mat_Neon_Cyan): 渋谷
    textures["tokyo_cyan_sign"] = make_cjk_sign_image(
        "Tex_Tokyo_Cyan_Sign",
        "渋谷",
        bg_hex="#0d1d42",
        fg_hex="#6af4ff",
        border_hex="#36dfff",
        width=320,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 新宿
    textures["tokyo_side_sign"] = make_cjk_sign_image(
        "Tex_Tokyo_Side_Sign",
        "新宿",
        bg_hex="#8f1448",
        fg_hex="#fff2cf",
        border_hex="#ff78a8",
        width=320,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 5. Back 360° Plaque (Mat_Neon_Purple): 浅草
    textures["tokyo_back_sign"] = make_cjk_sign_image(
        "Tex_Tokyo_Back_Sign",
        "浅草",
        bg_hex="#2c1752",
        fg_hex="#fff2c8",
        border_hex="#c080ff",
        width=320,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Tokyo Metro Totem Badge (Mat_Metro_Logo): 'T' + sub-plaque '東京'
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_Tokyo_Metro_T",
        "T",
        bg_hex="#009fd9",
        fg_hex="#ffffff",
        border_hex="#f2f6fa",
    )
    textures["metro_sub"] = make_cjk_sign_image(
        "Tex_Tokyo_Metro_Sub",
        "東京",
        bg_hex="#152438",
        fg_hex="#ffffff",
        border_hex="#009fd9",
        width=288,
        height=128,
        vertical=False,
        font_style="sans",
    )
    return textures


def create_tokyo_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#b57a50", soil_dark_hex="#564a45", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Refine architectural glass for Tokyo Tower Main & Top Decks (remove base datablock first to avoid .001 rename!)
    for old_key in ("pa_glass", "bamboo_glass"):
        bpy.data.materials.remove(M[old_key], do_unlink=True)
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#275b82"),
        roughness=0.14,
        metallic=0.22,
        specular=0.82,
        coat=0.55,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#2f6a94"),
        roughness=0.14,
        metallic=0.22,
        specular=0.80,
        coat=0.52,
    )

    M.update({
        # Tokyo Tower International Orange & Crisp Aviation White
        "tokyo_orange": make_mat("Mat_Tokyo_Orange", hex_col("#ef4520"), roughness=0.30, metallic=0.35, specular=0.58, coat=0.25),
        "tokyo_white": make_mat("Mat_Tokyo_White", hex_col("#f5f7fa"), roughness=0.32, metallic=0.25, specular=0.52),
        "tokyo_foot_stone": make_mat("Mat_Tokyo_Foot_Stone", hex_col("#d4d6dc"), roughness=0.62, specular=0.22),

        # Senso-ji Five-Story Pagoda Palette
        "pagoda_vermilion": make_mat("Mat_Tokyo_Vermilion", hex_col("#c82a20"), roughness=0.44, specular=0.28, coat=0.15),
        "pagoda_plaster": make_mat("Mat_Tokyo_Plaster", hex_col("#f3efe6"), roughness=0.68, specular=0.16),
        "pagoda_slate": make_mat("Mat_Tokyo_Kawara", hex_col("#2c3440"), roughness=0.54, specular=0.30),
        "pagoda_stone": make_mat("Mat_Tokyo_Granite", hex_col("#989ca4"), roughness=0.76, specular=0.18),
        "pagoda_gold": make_mat("Mat_Tokyo_Gold", hex_col("#e5b53a"), roughness=0.26, metallic=0.76, specular=0.68),

        # Shibuya/Shinjuku Ramen & Izakaya Palette
        "cedar_dark": make_mat("Mat_Tokyo_Cedar", hex_col("#462c1e"), roughness=0.64, specular=0.18),
        "cedar_warm": make_mat("Mat_Tokyo_Cedar_Warm", hex_col("#8a5c36"), roughness=0.56, specular=0.22),
        "noren_indigo": make_mat("Mat_Tokyo_Noren", hex_col("#1b3566"), roughness=0.72, specular=0.12),
        "ramen_bowl": make_mat("Mat_Tokyo_Bowl", hex_col("#f6f2ea"), roughness=0.24, coat=0.45),
        "ramen_broth": make_mat("Mat_Tokyo_Broth", hex_col("#d68e32"), roughness=0.20, coat=0.60),
        "vend_red": make_mat("Mat_Tokyo_Vend_Red", hex_col("#d62228"), roughness=0.28, coat=0.45),

        # Signage (exact WebGL emissive contract names!)
        "tokyo_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#1c1618"), roughness=0.24, emission_strength=em_sign, image=textures["tokyo_main_sign"], image_emission=True),
        "tokyo_vert_sign": make_mat("Mat_PA_Sign", hex_col("#c4221e"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["tokyo_vert_sign"], image_emission=True),
        "tokyo_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#0d1d42"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["tokyo_cyan_sign"], image_emission=True),
        "tokyo_side_sign": make_mat("Mat_Neon_Pink", hex_col("#8f1448"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["tokyo_side_sign"], image_emission=True),
        "tokyo_back_sign": make_mat("Mat_Neon_Purple", hex_col("#2c1752"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["tokyo_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#009fd9"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),
        "metro_sub": make_mat("Mat_Tokyo_Metro_Sub", hex_col("#152438"), roughness=0.24, emission_strength=1.4 if night_mode else 0.12, image=textures["metro_sub"], image_emission=True),

        # Transit & Signature Vehicles
        "yamanote_lime": make_mat("Mat_Tokyo_Yamanote", hex_col("#7cc23b"), roughness=0.24, metallic=0.14, coat=0.48),
        "crown_black": make_mat("Mat_Tokyo_Taxi_Black", hex_col("#191e27"), roughness=0.18, metallic=0.20, coat=0.65),
        "crown_gold": make_mat("Mat_Tokyo_Taxi_Gold", hex_col("#e8be48"), roughness=0.24, metallic=0.55, coat=0.50),
        "kei_white": make_mat("Mat_Tokyo_Kei_White", hex_col("#f5f7fa"), roughness=0.24, coat=0.52),
        "kei_silver": make_mat("Mat_Tokyo_Kei_Silver", hex_col("#d6dee8"), roughness=0.28, metallic=0.35, coat=0.45),

        # Sakura Cherry Blossom Trees (桜)
        "sakura_bark": make_mat("Mat_Tokyo_Sakura_Bark", hex_col("#543a32"), roughness=0.82),
        "sakura_pink": make_mat("Mat_Tokyo_Sakura_Pink", hex_col("#f7a8c2"), roughness=0.52),
        "sakura_blush": make_mat("Mat_Tokyo_Sakura_Blush", hex_col("#fbd0df"), roughness=0.52),
        "sakura_deep": make_mat("Mat_Tokyo_Sakura_Deep", hex_col("#eb7ea4"), roughness=0.50),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Tokyo Tower (东京塔 — International-Orange & White Steel Lattice)
# ---------------------------------------------------------------------------
def build_tokyo_tower(root, M):
    # Centered at (-2.36, 1.18, 0.0), base leg span 1.38 -> footprint <= 1.56 -> y_max = 1.96 <= 2.42
    tg = make_empty("Landmark_Tokyo_Tower", location=(-2.36, 1.18, 0.0), parent=root)

    def strut(name, p0, p1, radius, mat):
        tube_curve(name, [p0, p1], radius, mat, parent=tg, bevel_res=3)

    # 1. FootTown Podium Base (neatly nestled beneath the 4 sweeping steel legs!)
    box_obj("TT_Plaza_Pad", (0.0, 0.0, 0.04), (1.58, 1.58, 0.08), M["tokyo_foot_stone"], bevel=0.018, parent=tg)
    box_obj("TT_FootTown_Core", (0.0, 0.0, 0.25), (0.94, 0.94, 0.36), M["tokyo_white"], bevel=0.016, parent=tg)
    box_obj("TT_FootTown_Roof", (0.0, 0.0, 0.445), (0.98, 0.98, 0.05), M["tokyo_foot_stone"], bevel=0.010, parent=tg)
    box_obj("TT_FootTown_Band", (0.0, 0.0, 0.41), (0.96, 0.96, 0.036), M["tokyo_orange"], bevel=0.006, parent=tg)
    for tag, loc, dims in (
        ("F", (0.0, -0.475, 0.23), (0.64, 0.03, 0.24)),
        ("B", (0.0,  0.475, 0.23), (0.64, 0.03, 0.24)),
        ("R", ( 0.475, 0.0, 0.23), (0.03, 0.64, 0.24)),
        ("L", (-0.475, 0.0, 0.23), (0.03, 0.64, 0.24)),
    ):
        box_obj(f"TT_FootGlass_{tag}", loc, dims, M["podium_glass"], bevel=0.005, parent=tg)

    # 4 Concrete Anchor Footings for the tower legs
    base_hw = 0.68
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            box_obj(f"TT_LegFoot_{sx:.0f}_{sy:.0f}", (sx * base_hw, sy * base_hw, 0.10), (0.20, 0.20, 0.16), M["tokyo_foot_stone"], bevel=0.016, parent=tg)

    # 2. Eiffel-Inspired Curved Tapered Lattice Structure in Alternating White / Orange Bands!
    # Profile breakpoints (z, half_width)
    profile = [
        (0.08, 0.68),
        (0.76, 0.50),   # Band 0: White lower legs + Eiffel portal arches
        (1.22, 0.40),   # Band 1a: Orange lower-mid lattice
        (1.68, 0.33),   # Band 1b: Orange up to Main Deck
        (2.16, 0.285),  # Main Deck zone
        (2.56, 0.24),   # Band 2a: Orange above Main Deck
        (2.96, 0.20),   # Band 2b: Orange mid-upper
        (3.52, 0.155),  # Band 3: White below Top Deck
        (3.92, 0.130),  # Top Deck zone
        (4.32, 0.095),  # Band 4: Orange antenna truss
        (4.70, 0.068),  # Band 5: White upper antenna truss
    ]
    band_mats = [
        M["tokyo_white"],   # 0.08 -> 0.76
        M["tokyo_orange"],  # 0.76 -> 1.22
        M["tokyo_orange"],  # 1.22 -> 1.68
        M["tokyo_orange"],  # 1.68 -> 2.16 (hidden inside Main Deck)
        M["tokyo_orange"],  # 2.16 -> 2.56
        M["tokyo_orange"],  # 2.56 -> 2.96
        M["tokyo_white"],   # 2.96 -> 3.52
        M["tokyo_orange"],  # 3.52 -> 3.92 (inside Top Deck)
        M["tokyo_orange"],  # 3.92 -> 4.32
        M["tokyo_white"],   # 4.32 -> 4.70
    ]

    corners = [(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)]
    for seg_i in range(len(profile) - 1):
        z0, w0 = profile[seg_i]
        z1, w1 = profile[seg_i + 1]
        mat = band_mats[seg_i]
        # Skip interior of observation decks for X-bracing, keep corner legs continuous
        r_leg = 0.036 if z0 < 1.65 else (0.028 if z0 < 3.50 else 0.020)
        r_brace = 0.017 if z0 < 1.65 else (0.014 if z0 < 3.50 else 0.011)

        # 4 corner main struts
        for ci, (sx, sy) in enumerate(corners):
            p0 = (sx * w0, sy * w0, z0)
            p1 = (sx * w1, sy * w1, z1)
            strut(f"TT_Leg_{seg_i}_{ci}", p0, p1, r_leg, mat)

            # Secondary inner chord leg on lower wide sections for authentic thick Eiffel-leg feel
            if seg_i <= 2:
                iw0, iw1 = w0 - 0.085, w1 - 0.072
                ip0 = (sx * iw0, sy * iw0, z0)
                ip1 = (sx * iw1, sy * iw1, z1)
                strut(f"TT_InnerLeg_{seg_i}_{ci}", ip0, ip1, r_leg * 0.58, mat)
                strut(f"TT_LegTie_{seg_i}_{ci}", p0, ip1, r_brace * 0.72, mat)

        # Skip horizontal & diagonal X-bracing inside the solid Main Deck / Top Deck pods
        if seg_i in (3, 7):
            continue

        # 4 faces horizontal ring at z1 + diagonal X-bracing between z0 and z1
        for fi in range(4):
            sx0, sy0 = corners[fi]
            sx1, sy1 = corners[(fi + 1) % 4]
            a0 = (sx0 * w0, sy0 * w0, z0)
            b0 = (sx1 * w0, sy1 * w0, z0)
            a1 = (sx0 * w1, sy0 * w1, z1)
            b1 = (sx1 * w1, sy1 * w1, z1)
            # Horizontal belt at top of segment
            strut(f"TT_Ring_{seg_i}_{fi}", a1, b1, r_brace * 1.15, mat)
            if seg_i == 0:
                # Classic curved Eiffel portal arch connecting adjacent legs at bottom!
                arch_pts = []
                for k in range(7):
                    t = k / 6.0
                    u = (t - 0.5) * 2.0  # -1..1
                    # Arch curves smoothly upward in the center
                    z_arc = 0.44 + (1.0 - u * u) * 0.25
                    hw_arc = 0.585 - (z_arc - 0.44) * 0.26
                    px = (sx0 * (1.0 - t) + sx1 * t) * hw_arc
                    py = (sy0 * (1.0 - t) + sy1 * t) * hw_arc
                    arch_pts.append((px, py, z_arc))
                tube_curve(f"TT_Arch_{fi}", arch_pts, 0.022, M["tokyo_white"], parent=tg, bevel_res=3)
            else:
                # Crisp X-truss diagonal cross-bracing on every face!
                strut(f"TT_X1_{seg_i}_{fi}", a0, b1, r_brace, mat)
                strut(f"TT_X2_{seg_i}_{fi}", b0, a1, r_brace, mat)

    # Central elevator shaft core rising cleanly through the open lattice!
    box_obj("TT_ElevatorCore_Low", (0.0, 0.0, 1.08), (0.20, 0.20, 1.24), M["tokyo_white"], bevel=0.012, parent=tg)
    box_obj("TT_ElevatorCore_Mid", (0.0, 0.0, 2.86), (0.14, 0.14, 1.38), M["tokyo_orange"], bevel=0.010, parent=tg)
    box_obj("TT_ElevWin_F", (0.0, -0.104, 1.16), (0.08, 0.015, 0.88), M["window_lit_soft"], bevel=0.003, parent=tg)
    box_obj("TT_ElevWin_R", (0.104, 0.0, 1.16), (0.015, 0.08, 0.88), M["window_lit_soft"], bevel=0.003, parent=tg)

    # 3. Main Deck (150m Two-Tier Overhanging Observation Box, z = 1.66 .. 2.20)
    box_obj("TT_MainDeck_Under", (0.0, 0.0, 1.69), (0.76, 0.76, 0.08), M["tokyo_white"], bevel=0.016, parent=tg)
    box_obj("TT_MainDeck_Core",  (0.0, 0.0, 1.93), (0.82, 0.82, 0.42), M["pa_glass"], bevel=0.020, parent=tg)
    box_obj("TT_MainDeck_MidBelt", (0.0, 0.0, 1.93), (0.86, 0.86, 0.065), M["tokyo_white"], bevel=0.012, parent=tg)
    box_obj("TT_MainDeck_Roof",  (0.0, 0.0, 2.165), (0.86, 0.86, 0.075), M["tokyo_white"], bevel=0.016, parent=tg)
    box_obj("TT_MainDeck_TopTrim", (0.0, 0.0, 2.21), (0.74, 0.74, 0.04), M["tokyo_orange"], bevel=0.010, parent=tg)
    # Glowing panoramic observation windows + international-orange corner pilasters on Main Deck
    for sx in (-0.41, 0.41):
        for sy in (-0.41, 0.41):
            box_obj(f"TT_MD_Corner_{sx:.2f}_{sy:.2f}", (sx, sy, 1.93), (0.075, 0.075, 0.44), M["tokyo_orange"], bevel=0.010, parent=tg)
    for wz, wmat in ((1.82, M["window_lit_warm"]), (2.04, M["window_lit_soft"])):
        for tag, loc, dims in (
            ("F", (0.0, -0.415, wz), (0.66, 0.020, 0.095)),
            ("B", (0.0,  0.415, wz), (0.66, 0.020, 0.095)),
            ("R", ( 0.415, 0.0, wz), (0.020, 0.66, 0.095)),
            ("L", (-0.415, 0.0, wz), (0.020, 0.66, 0.095)),
        ):
            box_obj(f"TT_MD_Win_{tag}_{wz:.2f}", loc, dims, wmat, bevel=0.003, parent=tg)
    # Glowing Tokyo Tower night illumination LED collars around Main Deck!
    box_obj("TT_MD_LED_Bot", (0.0, 0.0, 1.725), (0.87, 0.87, 0.026), M["cbd_led_gold"], bevel=0.005, parent=tg)
    box_obj("TT_MD_LED_Top", (0.0, 0.0, 2.135), (0.88, 0.88, 0.026), M["cbd_led_cyan"], bevel=0.005, parent=tg)

    # 4. Top Deck (250m Compact Glowing Observation Box, z = 3.52 .. 3.94)
    box_obj("TT_TopDeck_Base", (0.0, 0.0, 3.55), (0.40, 0.40, 0.065), M["tokyo_white"], bevel=0.012, parent=tg)
    box_obj("TT_TopDeck_Core", (0.0, 0.0, 3.72), (0.42, 0.42, 0.28), M["bamboo_glass"], bevel=0.014, parent=tg)
    box_obj("TT_TopDeck_Roof", (0.0, 0.0, 3.89), (0.44, 0.44, 0.065), M["tokyo_orange"], bevel=0.012, parent=tg)
    for tag, loc, dims in (
        ("F", (0.0, -0.214, 3.72), (0.32, 0.018, 0.14)),
        ("B", (0.0,  0.214, 3.72), (0.32, 0.018, 0.14)),
        ("R", ( 0.214, 0.0, 3.72), (0.018, 0.32, 0.14)),
        ("L", (-0.214, 0.0, 3.72), (0.018, 0.32, 0.14)),
    ):
        box_obj(f"TT_TD_Win_{tag}", loc, dims, M["window_lit_warm"], bevel=0.003, parent=tg)
    box_obj("TT_TD_LED_Ring", (0.0, 0.0, 3.845), (0.46, 0.46, 0.026), M["cbd_led_magenta"], bevel=0.005, parent=tg)

    # 5. Signature Red-White Broadcast Spire (z = 4.70 .. 5.56)
    spire_bands = [
        (4.70, 4.92, 0.066, 0.052, M["tokyo_orange"]),
        (4.92, 5.14, 0.052, 0.038, M["tokyo_white"]),
        (5.14, 5.34, 0.038, 0.024, M["tokyo_orange"]),
        (5.34, 5.52, 0.024, 0.010, M["tokyo_white"]),
    ]
    for si, (zb, zt, r1, r2, smat) in enumerate(spire_bands):
        cyl_obj(f"TT_SpireBand_{si}", (0.0, 0.0, 0.5 * (zb + zt)), r1, zt - zb, smat, vertices=14, radius2=r2, parent=tg)
    # Broadcast cross-arms & glowing crown beacon
    box_obj("TT_SpireCross_X", (0.0, 0.0, 5.08), (0.24, 0.018, 0.018), M["tokyo_white"], bevel=0.003, parent=tg)
    box_obj("TT_SpireCross_Y", (0.0, 0.0, 5.08), (0.018, 0.24, 0.018), M["tokyo_white"], bevel=0.003, parent=tg)
    sphere_obj("TT_Spire_Beacon", (0.0, 0.0, 5.55), 0.032, M["bamboo_crown"], subdivisions=2, parent=tg)

    # Vertical Night Light-Show Uplight Ribs on Hero East/South Edges
    for ci, (sx, sy) in enumerate(((1.0, -1.0), (1.0, 1.0), (-1.0, -1.0))):
        pts = [(sx * (w + 0.022), sy * (w + 0.022), z) for z, w in ((0.78, 0.50), (1.64, 0.335))]
        tube_curve(f"TT_NightRibLow_{ci}", pts, 0.012, M["cbd_led_gold"], parent=tg, bevel_res=2)
        pts_hi = [(sx * (w + 0.018), sy * (w + 0.018), z) for z, w in ((2.22, 0.28), (3.48, 0.158))]
        tube_curve(f"TT_NightRibHi_{ci}", pts_hi, 0.010, M["cbd_led_cyan"] if ci == 0 else M["cbd_led_gold"], parent=tg, bevel_res=2)

    return tg


# ---------------------------------------------------------------------------
# Landmark #2: Senso-ji Five-Story Pagoda (浅草寺五重塔)
# ---------------------------------------------------------------------------
def build_pagoda_roof(name, z_eave, inner_hw, outer_hw, rise_h, corner_lift, slate_mat, trim_mat, gold_mat, parent):
    """Build an authentic Japanese pagoda curved upturned tiled roof with white eave trim & corner bells."""
    bm = bmesh.new()
    # 3 concentric rings: inner top, mid curved waist, outer flared eaves with upturned corners!
    def ring_verts(hw, z, lift):
        # 8 vertices per ring: 4 corners + 4 midpoints so corners sweep gracefully upward!
        pts = [
            (-hw, -hw, z + lift), (0.0, -hw, z),
            ( hw, -hw, z + lift), ( hw, 0.0, z),
            ( hw,  hw, z + lift), (0.0,  hw, z),
            (-hw,  hw, z + lift), (-hw, 0.0, z),
        ]
        return [bm.verts.new(p) for p in pts]

    r_top = ring_verts(inner_hw, z_eave + rise_h, 0.0)
    r_mid = ring_verts(inner_hw * 0.42 + outer_hw * 0.58, z_eave + rise_h * 0.34, corner_lift * 0.30)
    r_out = ring_verts(outer_hw, z_eave, corner_lift)
    r_bot = ring_verts(outer_hw * 0.94, z_eave - 0.035, corner_lift * 0.72)
    bm.verts.ensure_lookup_table()

    bm.faces.new(r_top)
    bm.faces.new(list(reversed(r_bot)))
    for a_ring, b_ring in ((r_top, r_mid), (r_mid, r_out), (r_out, r_bot)):
        for i in range(8):
            j = (i + 1) % 8
            bm.faces.new([b_ring[i], b_ring[j], a_ring[j], a_ring[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_Tiles", bm, slate_mat, parent=parent, smooth=False)

    # Crisp white Senso-ji hip-ridge & upturned eave fascia trim!
    for ci, (sx, sy) in enumerate(((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0))):
        pts_hip = [
            (sx * inner_hw, sy * inner_hw, z_eave + rise_h + 0.012),
            (sx * (inner_hw * 0.42 + outer_hw * 0.58), sy * (inner_hw * 0.42 + outer_hw * 0.58), z_eave + rise_h * 0.34 + corner_lift * 0.30 + 0.012),
            (sx * (outer_hw + 0.015), sy * (outer_hw + 0.015), z_eave + corner_lift + 0.014),
        ]
        tube_curve(f"{name}_Hip_{ci}", pts_hip, 0.013, trim_mat, parent=parent, bevel_res=2)
        # Delicate hanging golden wind bell (futaku) at every corner!
        cyl_obj(f"{name}_Bell_{ci}", (sx * (outer_hw - 0.02), sy * (outer_hw - 0.02), z_eave + corner_lift - 0.048), 0.014, 0.036, gold_mat, vertices=8, radius2=0.008, parent=parent)

    # White eave edge trim connecting corners & midpoints along all 4 sides
    eave_ring = [
        (-outer_hw, -outer_hw, z_eave + corner_lift), (0.0, -outer_hw, z_eave),
        ( outer_hw, -outer_hw, z_eave + corner_lift), ( outer_hw, 0.0, z_eave),
        ( outer_hw,  outer_hw, z_eave + corner_lift), (0.0,  outer_hw, z_eave),
        (-outer_hw,  outer_hw, z_eave + corner_lift), (-outer_hw, 0.0, z_eave),
        (-outer_hw, -outer_hw, z_eave + corner_lift),
    ]
    tube_curve(f"{name}_WhiteEave", eave_ring, 0.010, trim_mat, parent=parent, bevel_res=2)


def build_sensoji_pagoda(root, M):
    # Centered at (0.26, 1.48, 0.0), footprint 1.44 x 1.40 -> y_max = 2.18 <= 2.42 (clear of viaduct!)
    pg = make_empty("Landmark_Sensoji_Pagoda", location=(0.26, 1.48, 0.0), parent=root)

    # 1. Edo Granite Stone Temple Podium (z = 0..0.42) + Front Steps + Stone Lanterns (Ishidoro)
    box_obj("SP_Plinth_Bot", (0.0, 0.0, 0.09), (1.44, 1.40, 0.18), M["pagoda_stone"], bevel=0.018, parent=pg)
    box_obj("SP_Plinth_Top", (0.0, 0.0, 0.27), (1.26, 1.24, 0.18), M["pagoda_stone"], bevel=0.016, parent=pg)
    box_obj("SP_Deck_Slab",  (0.0, 0.0, 0.38), (1.30, 1.28, 0.05), M["pagoda_plaster"], bevel=0.012, parent=pg)
    # Front stone stairs facing -Y
    for si in range(3):
        box_obj(f"SP_Step_{si}", (0.0, -0.66 - si * 0.045, 0.31 - si * 0.095), (0.44, 0.14, 0.09), M["pagoda_stone"], bevel=0.008, parent=pg)
    # Vermilion perimeter temple balustrade around deck
    for side, loc, dims in (
        ("L", (-0.61, 0.0, 0.47), (0.036, 1.20, 0.12)),
        ("R", ( 0.61, 0.0, 0.47), (0.036, 1.20, 0.12)),
        ("B", (0.0,  0.60, 0.47), (1.24, 0.036, 0.12)),
        ("FL", (-0.42, -0.60, 0.47), (0.40, 0.036, 0.12)),
        ("FR", ( 0.42, -0.60, 0.47), (0.40, 0.036, 0.12)),
    ):
        box_obj(f"SP_Balust_{side}", loc, dims, M["pagoda_vermilion"], bevel=0.006, parent=pg)

    # Twin Edo Stone Temple Lanterns (Ishidoro) at front corners
    for idx, sx in enumerate((-0.56, 0.56)):
        ly = -0.58
        box_obj(f"SP_IshidoroBase_{idx}", (sx, ly, 0.22), (0.12, 0.12, 0.08), M["pagoda_stone"], bevel=0.008, parent=pg)
        cyl_obj(f"SP_IshidoroPost_{idx}", (sx, ly, 0.35), 0.034, 0.22, M["pagoda_stone"], vertices=8, parent=pg)
        box_obj(f"SP_IshidoroGlow_{idx}", (sx, ly, 0.49), (0.075, 0.075, 0.08), M["window_lit_warm"], bevel=0.006, parent=pg)
        cyl_obj(f"SP_IshidoroRoof_{idx}", (sx, ly, 0.56), 0.095, 0.06, M["pagoda_stone"], vertices=6, radius2=0.015, parent=pg)

    # 2. Five Gracefully Tapering Pagoda Stories (z = 0.40 .. 2.94)
    # (core_hw, story_h, roof_outer_hw, roof_rise, corner_lift)
    tiers = [
        (0.41, 0.44, 0.68, 0.20, 0.065),
        (0.36, 0.40, 0.60, 0.18, 0.060),
        (0.31, 0.37, 0.53, 0.17, 0.056),
        (0.26, 0.34, 0.46, 0.16, 0.052),
        (0.22, 0.33, 0.41, 0.18, 0.056),
    ]
    z_cur = 0.405
    for ti, (chw, sh, r_out, r_rise, c_lift) in enumerate(tiers):
        # White shikkui plaster inner wall core
        box_obj(f"SP_Wall_{ti}", (0.0, 0.0, z_cur + sh * 0.5), (chw * 1.92, chw * 1.92, sh), M["pagoda_plaster"], bevel=0.010, parent=pg)
        # Bold vermilion corner & mid timber pillars on all 4 facades
        for sx in (-chw, 0.0, chw):
            for sy in (-chw, chw):
                box_obj(f"SP_PillarY_{ti}_{sx:.2f}_{sy:.2f}", (sx, sy, z_cur + sh * 0.5), (0.052, 0.052, sh), M["pagoda_vermilion"], bevel=0.006, parent=pg)
        for sy in (0.0,):
            for sx in (-chw, chw):
                box_obj(f"SP_PillarX_{ti}_{sx:.2f}", (sx, sy, z_cur + sh * 0.5), (0.052, 0.052, sh), M["pagoda_vermilion"], bevel=0.006, parent=pg)
        # Vermilion horizontal sill, lintel & dark-wood dougong bracket collar
        box_obj(f"SP_Lintel_{ti}", (0.0, 0.0, z_cur + sh - 0.045), (chw * 2.08, chw * 2.08, 0.055), M["pagoda_vermilion"], bevel=0.008, parent=pg)
        box_obj(f"SP_Bracket_{ti}", (0.0, 0.0, z_cur + sh + 0.010), (chw * 2.22, chw * 2.22, 0.062), M["cedar_dark"], bevel=0.008, parent=pg)
        # Glowing temple shoji doors/windows on all 4 faces!
        win_w = chw * 0.72
        win_h = sh * 0.56
        wmat = M["window_lit_warm"] if ti % 2 == 0 else M["window_lit_soft"]
        for tag, loc, dims in (
            ("F", (0.0, -chw - 0.004, z_cur + sh * 0.46), (win_w, 0.022, win_h)),
            ("B", (0.0,  chw + 0.004, z_cur + sh * 0.46), (win_w, 0.022, win_h)),
            ("R", ( chw + 0.004, 0.0, z_cur + sh * 0.46), (0.022, win_w, win_h)),
            ("L", (-chw - 0.004, 0.0, z_cur + sh * 0.46), (0.022, win_w, win_h)),
        ):
            box_obj(f"SP_Win_{ti}_{tag}", loc, dims, wmat, bevel=0.004, parent=pg)

        # Curved upturned dark-slate kawara roof with white trim & gold corner bells!
        z_eave = z_cur + sh + 0.028
        next_inner = tiers[ti + 1][0] * 1.04 if ti < len(tiers) - 1 else 0.075
        build_pagoda_roof(
            f"SP_Roof_{ti}",
            z_eave=z_eave,
            inner_hw=next_inner,
            outer_hw=r_out,
            rise_h=r_rise,
            corner_lift=c_lift,
            slate_mat=M["pagoda_slate"],
            trim_mat=M["pagoda_plaster"],
            gold_mat=M["pagoda_gold"],
            parent=pg,
        )
        z_cur = z_eave + r_rise - 0.015

    # 3. Golden Finial Sorin Spire (相輪, z ≈ 2.94 .. 3.56)
    z_sp = z_cur
    box_obj("SP_Sorin_Roban", (0.0, 0.0, z_sp + 0.035), (0.16, 0.16, 0.07), M["pagoda_gold"], bevel=0.010, parent=pg)
    sphere_obj("SP_Sorin_Bowl", (0.0, 0.0, z_sp + 0.085), (0.068, 0.068, 0.045), M["pagoda_gold"], subdivisions=2, parent=pg)
    cyl_obj("SP_Sorin_Shaft", (0.0, 0.0, z_sp + 0.34), 0.020, 0.52, M["pagoda_gold"], vertices=12, radius2=0.012, parent=pg)
    # 7 stacked golden sacred rings (Kurin)
    for ri in range(7):
        rz = z_sp + 0.15 + ri * 0.042
        rmat = M["cbd_led_gold"] if ri in (2, 5) else M["pagoda_gold"]
        cyl_obj(f"SP_Sorin_Ring_{ri}", (0.0, 0.0, rz), 0.046 - ri * 0.002, 0.018, rmat, vertices=14, parent=pg)
    # Flame ornament (Suien) & Jewel finial (Hoju)
    box_obj("SP_Sorin_SuienX", (0.0, 0.0, z_sp + 0.48), (0.11, 0.016, 0.085), M["pagoda_gold"], bevel=0.004, parent=pg)
    box_obj("SP_Sorin_SuienY", (0.0, 0.0, z_sp + 0.48), (0.016, 0.11, 0.085), M["pagoda_gold"], bevel=0.004, parent=pg)
    sphere_obj("SP_Sorin_Hoju", (0.0, 0.0, z_sp + 0.59), (0.032, 0.032, 0.046), M["cbd_led_gold"], subdivisions=2, parent=pg)

    return pg


# ---------------------------------------------------------------------------
# Hero Street Building: Shibuya/Shinjuku Corner Ramen & Izakaya (東京ラーメン・居酒屋)
# ---------------------------------------------------------------------------
def build_tokyo_ramen_izakaya(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.08 -> front y = -0.76, back y = +0.32
    # All eaves, noren, lanterns, outdoor counter & stools strictly inside y >= -1.12 (curb = -1.18)!
    hg = make_empty("Hero_Tokyo_Izakaya", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.88

    # 1. Ground Floor: Dark Smoked Cedar Lattice & Glowing Shoji Ramen Counter
    box_obj("TK_Ground_Core", (0.0, 0.06, H_g / 2.0), (W - 0.06, D - 0.12, H_g), M["cedar_dark"], bevel=0.016, parent=hg)
    # Warm glowing shoji ramen counter windows (Mat_Ramen_Shoji & Mat_Konbini_Glass)
    box_obj("TK_Shoji_Left",  (-0.52, -D / 2.0 + 0.03, 0.40), (0.72, 0.04, 0.52), M["shop_interior"], bevel=0.006, parent=hg)
    box_obj("TK_Shoji_Right", ( 0.52, -D / 2.0 + 0.03, 0.40), (0.72, 0.04, 0.52), M["podium_glass"], bevel=0.006, parent=hg)
    # Crisp dark cedar vertical kumiko lattice bars across front shoji windows
    for lx in (-0.82, -0.67, -0.52, -0.37, -0.22, 0.22, 0.37, 0.52, 0.67, 0.82):
        box_obj(f"TK_LatticeV_{lx:.2f}", (lx, -D / 2.0 + 0.008, 0.40), (0.018, 0.022, 0.54), M["cedar_dark"], bevel=0.002, parent=hg)
    for lz in (0.28, 0.44, 0.58):
        box_obj(f"TK_LatticeH_{lz:.2f}", (0.0, -D / 2.0 + 0.008, lz), (1.76, 0.020, 0.018), M["cedar_dark"], bevel=0.002, parent=hg)

    # Center wooden sliding entrance doorway
    box_obj("TK_Door_Frame", (0.0, -D / 2.0 + 0.02, 0.36), (0.34, 0.05, 0.64), M["cedar_warm"], bevel=0.008, parent=hg)
    box_obj("TK_Door_Shoji", (0.0, -D / 2.0 + 0.005, 0.38), (0.26, 0.024, 0.48), M["shop_interior"], bevel=0.004, parent=hg)

    # Iconic Indigo-Blue Japanese Noren Curtains (暖簾) hanging over entrance & counter!
    for ni, nx in enumerate((-0.64, -0.40, -0.10, 0.10, 0.40, 0.64)):
        box_obj(f"TK_Noren_{ni}", (nx, -D / 2.0 - 0.055, 0.61), (0.18, 0.018, 0.21), M["noren_indigo"], bevel=0.005, parent=hg)
        # Crisp white Japanese circular kamon crest medallion on each noren panel
        cyl_obj(f"TK_NorenCrest_{ni}", (nx, -D / 2.0 - 0.066, 0.60), 0.034, 0.008, M["pagoda_plaster"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # Sloped Dark-Slate Tiled Shopfront Eaves Awning (y_local = -0.68 -> y_world = -0.90 >= -1.12!)
    box_obj("TK_Front_Eaves", (0.0, -D / 2.0 - 0.11, H_g - 0.02), (W + 0.14, 0.30, 0.052), M["pagoda_slate"], bevel=0.010, rotation=(math.radians(18), 0, 0), parent=hg)
    box_obj("TK_Eaves_Trim",  (0.0, -D / 2.0 - 0.24, H_g - 0.068), (W + 0.15, 0.028, 0.032), M["cedar_warm"], bevel=0.005, parent=hg)

    # Outdoor Wooden Ramen Counter Shelf + 4 Red Lacquer Stools + Steaming Bowls (strictly y_world >= -0.98!)
    for idx, cx in enumerate((-0.56, 0.50)):
        box_obj(f"TK_Counter_{idx}", (cx, -D / 2.0 - 0.07, 0.21), (0.62, 0.15, 0.032), M["cedar_warm"], bevel=0.006, parent=hg)
        for bx in (-0.24, 0.24):
            box_obj(f"TK_CntLeg_{idx}_{bx:.2f}", (cx + bx, -D / 2.0 - 0.07, 0.105), (0.035, 0.12, 0.19), M["cedar_dark"], bevel=0.004, parent=hg)
        # Ramen bowl with golden tonkotsu broth!
        cyl_obj(f"TK_Bowl_{idx}",  (cx - 0.08, -D / 2.0 - 0.07, 0.248), 0.044, 0.040, M["ramen_bowl"], vertices=14, radius2=0.056, parent=hg)
        cyl_obj(f"TK_Broth_{idx}", (cx - 0.08, -D / 2.0 - 0.07, 0.264), 0.046, 0.010, M["ramen_broth"], vertices=14, parent=hg)
        # Two red izakaya stools tucked neatly at y_local = -0.74 -> y_world = -0.96 >= -1.12!
        for sx in (-0.17, 0.17):
            cyl_obj(f"TK_StoolTop_{idx}_{sx:.2f}", (cx + sx, -D / 2.0 - 0.20, 0.13), 0.046, 0.026, M["stool_red"], vertices=12, parent=hg)
            cyl_obj(f"TK_StoolLeg_{idx}_{sx:.2f}", (cx + sx, -D / 2.0 - 0.20, 0.065), 0.020, 0.12, M["cedar_dark"], vertices=10, parent=hg)

    # 2. Upper Floor: Traditional Cream Plaster & Dark Timber Izakaya Loft
    z_u = H_g + H_u / 2.0
    box_obj("TK_Upper_Core", (0.0, 0.04, z_u), (W, D - 0.08, H_u), M["pagoda_plaster"], bevel=0.018, parent=hg)
    # Dark cedar timber corner posts & horizontal beams
    for px in (-W / 2.0 + 0.02, -0.36, 0.36, W / 2.0 - 0.02):
        box_obj(f"TK_TimberPostF_{px:.2f}", (px, -D / 2.0 + 0.04, z_u), (0.075, 0.075, H_u), M["cedar_dark"], bevel=0.008, parent=hg)
    box_obj("TK_Upper_Belt", (0.0, 0.02, H_g + 0.03), (W + 0.08, D + 0.02, 0.065), M["cedar_dark"], bevel=0.010, parent=hg)
    box_obj("TK_Upper_EaveBeam", (0.0, 0.02, H_g + H_u - 0.02), (W + 0.10, D + 0.04, 0.075), M["cedar_dark"], bevel=0.010, parent=hg)

    # 3 Warm Glowing Upper Shoji Izakaya Windows + Wooden Balcony Balustrade
    for bi, bx in enumerate((-0.68, 0.0, 0.68)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"TK_UpFrame_{bi}", (bx, -D / 2.0 + 0.035, z_u + 0.04), (0.48, 0.04, 0.50), M["cedar_dark"], bevel=0.006, parent=hg)
        box_obj(f"TK_UpShoji_{bi}", (bx, -D / 2.0 + 0.018, z_u + 0.04), (0.40, 0.024, 0.42), wmat, bevel=0.004, parent=hg)
        box_obj(f"TK_UpMullV_{bi}", (bx, -D / 2.0 + 0.006, z_u + 0.04), (0.020, 0.016, 0.42), M["cedar_dark"], bevel=0.002, parent=hg)
        box_obj(f"TK_UpMullH_{bi}", (bx, -D / 2.0 + 0.006, z_u + 0.04), (0.40, 0.016, 0.020), M["cedar_dark"], bevel=0.002, parent=hg)
    # Continuous Japanese wooden balustrade along upper front
    box_obj("TK_Balc_Rail", (0.0, -D / 2.0 - 0.04, H_g + 0.24), (W - 0.08, 0.032, 0.032), M["cedar_warm"], bevel=0.006, parent=hg)
    for ri in range(13):
        rx = -0.92 + ri * 0.153
        box_obj(f"TK_Balc_Bar_{ri}", (rx, -D / 2.0 - 0.04, H_g + 0.14), (0.020, 0.024, 0.19), M["cedar_dark"], bevel=0.003, parent=hg)

    # Side Elevation (facing Road B): Shoji windows & warm cedar frames
    box_obj("TK_SideWin_U", (W / 2.0 + 0.008, 0.04, z_u + 0.04), (0.036, 0.48, 0.46), M["cedar_dark"], bevel=0.006, parent=hg)
    box_obj("TK_SideGl_U",  (W / 2.0 + 0.020, 0.04, z_u + 0.04), (0.022, 0.38, 0.36), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("TK_SideWin_G", (W / 2.0 - 0.02, 0.06, 0.40), (0.036, 0.46, 0.46), M["shop_interior"], bevel=0.006, parent=hg)

    # 3. Pitched Traditional Kawara Tiled Gable Roof (z = 1.66 .. 2.06)
    z_r = H_g + H_u
    bm = bmesh.new()
    rx_h = W / 2.0 + 0.14
    ry_h = D / 2.0 + 0.14
    ridge_h = 0.38
    v0 = bm.verts.new((-rx_h, -ry_h, z_r))
    v1 = bm.verts.new(( rx_h, -ry_h, z_r))
    v2 = bm.verts.new(( rx_h,  ry_h, z_r))
    v3 = bm.verts.new((-rx_h,  ry_h, z_r))
    v4 = bm.verts.new((-rx_h,  0.04, z_r + ridge_h))
    v5 = bm.verts.new(( rx_h,  0.04, z_r + ridge_h))
    bm.faces.new([v0, v1, v5, v4])
    bm.faces.new([v2, v3, v4, v5])
    bm.faces.new([v0, v3, v2, v1])
    bm.faces.new([v3, v0, v4])
    bm.faces.new([v1, v2, v5])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("TK_Kawara_Roof", bm, M["pagoda_slate"], parent=hg, smooth=False)
    # Crisp white roof ridge & decorative end caps (onigawara)
    box_obj("TK_Roof_Ridge", (0.0, 0.04, z_r + ridge_h + 0.025), (W + 0.30, 0.09, 0.065), M["pagoda_plaster"], bevel=0.012, parent=hg)
    for sx in (-rx_h, rx_h):
        box_obj(f"TK_Onigawara_{sx:.2f}", (sx, 0.04, z_r + ridge_h + 0.04), (0.055, 0.14, 0.12), M["pagoda_slate"], bevel=0.010, parent=hg)
    # Decorative kawara tile ribs along front slope
    for k in range(11):
        kx = -0.95 + k * 0.19
        box_obj(f"TK_RoofRib_{k}", (kx, -0.26, z_r + ridge_h * 0.52), (0.024, 0.68, 0.026), M["metal_dark"], bevel=0.004, rotation=(math.radians(31), 0, 0), parent=hg)

    # 4. Crisp Japanese Neon & Wooden Signboards (ALL via sign_box!)
    # (a) Main Fascia: 東京ラーメン
    sign_box("Sign_Tokyo_Main", (0.0, -D / 2.0 - 0.065, H_g + 0.08), (1.28, 0.072, 0.34), M["tokyo_main_sign"], M["pagoda_vermilion"], face_axis="y", parent=hg)
    # (b) Left Projecting Vertical Izakaya Sign: 居酒屋
    sign_box("Sign_Tokyo_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.46), (0.28, 0.078, 0.68), M["tokyo_vert_sign"], M["metal_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.25, H_g + 0.66):
        box_obj(f"Sign_VertBrk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.030, 0.030), M["metal_dark"], bevel=0.004, parent=hg)
    # (c) Upper Right Projecting Shibuya Neon: 渋谷
    sign_box("Sign_Tokyo_Cyan", (W / 2.0 + 0.30, -0.46, H_g + 0.72), (0.50, 0.072, 0.25), M["tokyo_cyan_sign"], M["metal_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.64, H_g + 0.80):
        box_obj(f"Sign_CyanBrk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=hg)
    # (d) Side Street Plaque facing Road B: 新宿
    sign_box("Sign_Tokyo_Side", (W / 2.0 + 0.045, 0.12, H_g + 0.06), (0.07, 0.56, 0.25), M["tokyo_side_sign"], M["pagoda_gold"], face_axis="x", parent=hg)

    # 5. Complete 360° Back Alley Detail (Shoji Windows, Cedar Service Door, AC Units, Beer Crate & 浅草 Sign!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"TK_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.006, parent=hg)
        box_obj(f"TK_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.15), (0.36, 0.055, 0.034), M["cedar_dark"], bevel=0.005, parent=hg)
    box_obj("TK_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["cedar_warm"], bevel=0.008, parent=hg)
    box_obj("TK_Back_DoorFrame", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["cedar_dark"], bevel=0.006, parent=hg)
    sign_box("Sign_Tokyo_Back", (0.30, D / 2.0 + 0.06, 0.80), (0.56, 0.065, 0.24), M["tokyo_back_sign"], M["cedar_warm"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"TK_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.014, parent=hg)
        cyl_obj(f"TK_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)
    # Izakaya red plastic beer crate in back alley
    box_obj("TK_Back_BeerCrate", (-0.42, D / 2.0 + 0.12, 0.09), (0.18, 0.15, 0.16), M["vend_red"], bevel=0.008, parent=hg)

    # 6. Four Swaying Red Chochin Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.13, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.105), (0.064, 0.064, 0.092), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.025), 0.034, 0.022, M["metal_dark"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.185), 0.030, 0.022, M["metal_dark"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Tokyo Street DNA: Minimalist Shelter (RIGHT), Metro Totem, Vending & Sakura Trees
# ---------------------------------------------------------------------------
def build_tokyo_street_features(root, M):
    fg = make_empty("Tokyo_Street_Features", parent=root)

    # 1. Japanese Minimalist Cedar-and-Steel Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90°
    #    (WebGL contract: shelterSide = "right", shelterLightPos = [3.28, 0.62, -1.08])
    shg = make_empty("Tokyo_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.010, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.026, 0.86, M["metal_dark"], vertices=12, parent=shg)
    # Sleek charcoal steel canopy with warm Japanese cedar soffit trim
    box_obj("Shelter_Canopy", (0.0, -0.01, 0.89), (1.42, 0.60, 0.048), M["metal_dark"], bevel=0.014, parent=shg)
    box_obj("Shelter_CedarSoffit", (0.0, 0.0, 0.86), (1.34, 0.50, 0.026), M["cedar_warm"], bevel=0.008, parent=shg)
    box_obj("Shelter_LimeAccent", (0.0, 0.27, 0.89), (1.42, 0.045, 0.054), M["yamanote_lime"], bevel=0.008, parent=shg)
    # Illuminated Tokyo Transit Map Display
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["metal_dark"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Minimalist warm cedar bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["cedar_warm"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Tokyo Metro 'T' / '東京' Totem at (-2.12, -0.94)
    mg = make_empty("Tokyo_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.56), 0.032, 1.04, M["metal_dark"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.12), (0.34, 0.08, 0.34), M["metro_logo"], M["tokyo_white"], face_axis="y", parent=mg)
    sign_box("Metro_Sign_Sub",  (0.0, 0.0, 0.84), (0.34, 0.06, 0.15), M["metro_sub"],  M["metal_dark"], face_axis="y", parent=mg)

    # 3. Classic Red & White Japanese Beverage Vending Machine at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["tokyo_white"], bevel=0.020, parent=vg)
    box_obj("Vend_TopRed", (0.0, 0.0, 0.64), (0.452, 0.352, 0.11), M["vend_red"], bevel=0.012, parent=vg)
    box_obj("Vend_BotRed", (0.0, 0.0, 0.09), (0.452, 0.352, 0.16), M["vend_red"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.11), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blooming Sakura Cherry Blossom Trees (桜) — clear of shelter, pedestrians & streetlamps!
    sakura_mats = [M["sakura_pink"], M["sakura_blush"]]
    build_tree_generic("Tree_Sakura_Boulevard",  (-2.55, -3.35, 0.0), 0.96, M["sakura_bark"], sakura_mats, M, fg, bloom_mat=M["sakura_deep"],  seed=8101, style="round")
    build_tree_generic("Tree_Sakura_BackPlaza",  (-3.36, -0.15, 0.0), 0.92, M["sakura_bark"], sakura_mats, M, fg, bloom_mat=M["sakura_blush"], seed=8102, style="round")
    build_tree_generic("Tree_Sakura_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["sakura_bark"], sakura_mats, M, fg, bloom_mat=M["sakura_deep"],  seed=8103, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_tokyo_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_tokyo_textures()
    M = create_tokyo_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=8103, bush_accent_mat=M["sakura_pink"])
    build_tokyo_tower(root, M)
    build_sensoji_pagoda(root, M)
    build_tokyo_ramen_izakaya(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["yamanote_lime"],
        portal_accent_mat=M["yamanote_lime"],
        flower_mats=[M["sakura_pink"], M["sakura_blush"], M["sakura_deep"]],
        seed=8104,
    )
    build_tokyo_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["metal_dark"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Tokyo Vehicles:
    #   - Black & Champagne-Gold Tokyo Crown Taxi
    #   - Crisp White & Silver Japanese Kei Delivery Van
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["crown_black"], M["crown_gold"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["kei_white"],   M["kei_silver"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.25, 2.05, 5.95), loc2=(1.72, 2.45, 4.45))

    setup_studio_and_export(
        root,
        city_slug="tokyo",
        opts=opts,
        sky_top="#78b4ea",
        sky_mid="#d0e6f8",
        sky_bot="#f4eee8",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_tokyo_diorama()
