"""Harbin (哈尔滨) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Dragon Tower / Longta (哈尔滨龙塔) — iconic tapering crimson-and-white open steel-lattice
                broadcast tower (z = 0..5.58) with central sapphire-glass elevator shaft, glowing octagonal
                sky-pod observation deck (Mat_PA_Glass, Mat_CBD_LED_Cyan/Gold/Magenta), and tall red-white spire
  - Back-Right: Saint Sophia Cathedral (圣索菲亚教堂) — unmistakable Neo-Byzantine warm red-brick cathedral
                (z = 0..3.45, y_max <= 2.45) with white arched cornice trim & kokoshnik gables, giant central
                oxidized emerald-green onion dome + 4 flanking green onion domes & gilded Orthodox crosses
  - Front-Ctr:  Central Street Russian Baroque Ice-Cream & Bakery (中央大街马迭尔俄式铺) — pastel butter-yellow
                & cream Baroque facade with oxidized-green copper mansard dome roof, arched gilded windows,
                outdoor café seating (y >= -1.12), crisp Chinese signs (马迭尔 / 中央大街 / 俄式烘焙 / 冰城),
                complete 360° back facade & 4 ornate golden European street lanterns (Anim_Lantern_0..3)
  - Elevated:   Harbin Metro Ice-Blue & Crimson Stripe Elevated Train + frosted winterberry viaduct planters
  - Street:     Icy-blue '冰城' metro totem, Russian-dome heritage bus shelter on LEFT (-2.25, -3.25),
                silver-white Siberian birch & frost-tipped spruce trees, bright cyan-and-yellow Harbin taxi
                (Anim_Car_Taxi) & vintage cream-blue Russian-style minibus (Anim_Car_KeiVan)

Outputs:
  models/harbin.blend, models/harbin.glb, models/harbin_preview.png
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
# Procedural Geometry Helpers: True Ogee Russian Onion Dome & Orthodox Cross
# ---------------------------------------------------------------------------
def build_onion_dome(name, location, max_r, height, mat, parent, segments=20):
    """Build a sculpted Russian Neo-Byzantine onion dome via smooth bmesh lathe profile."""
    # (normalized height t in [0,1], normalized radius r/max_r)
    profile = [
        (0.00, 0.72),
        (0.10, 0.88),
        (0.24, 1.00),
        (0.40, 0.96),
        (0.56, 0.78),
        (0.72, 0.50),
        (0.84, 0.25),
        (0.93, 0.11),
        (1.00, 0.025),
    ]
    bm = bmesh.new()
    rings = []
    for t, rf in profile:
        z = t * height
        r = max_r * rf
        ring = []
        for s in range(segments):
            ang = (s / segments) * 2.0 * math.pi
            ring.append(bm.verts.new((math.cos(ang) * r, math.sin(ang) * r, z)))
        rings.append(ring)

    bm.verts.ensure_lookup_table()
    # Bottom cap
    bm.faces.new(list(reversed(rings[0])))
    # Side quads
    for ri in range(len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        for s in range(segments):
            s2 = (s + 1) % segments
            bm.faces.new([r0[s], r0[s2], r1[s2], r1[s]])
    # Top cap
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, location=location, parent=parent, smooth=True)


def build_orthodox_cross(name, location, scale, mat, parent):
    """Build a gilded Russian Orthodox three-bar cross atop a small orb."""
    cg = make_empty(name, location=location, parent=parent)
    sphere_obj(f"{name}_Orb", (0.0, 0.0, 0.04 * scale), 0.045 * scale, mat, subdivisions=2, parent=cg)
    cyl_obj(f"{name}_Shaft", (0.0, 0.0, 0.22 * scale), 0.014 * scale, 0.34 * scale, mat, vertices=8, parent=cg)
    # Main cross-bar
    box_obj(f"{name}_MainBar", (0.0, 0.0, 0.26 * scale), (0.18 * scale, 0.018 * scale, 0.022 * scale), mat, bevel=0.003, parent=cg)
    # Upper short bar
    box_obj(f"{name}_TopBar", (0.0, 0.0, 0.33 * scale), (0.095 * scale, 0.016 * scale, 0.018 * scale), mat, bevel=0.003, parent=cg)
    # Slanted lower Orthodox foot-bar
    box_obj(
        f"{name}_FootBar",
        (0.0, 0.0, 0.14 * scale),
        (0.11 * scale, 0.016 * scale, 0.018 * scale),
        mat,
        bevel=0.003,
        rotation=(0.0, math.radians(-22.0), 0.0),
        parent=cg,
    )
    return cg


# ---------------------------------------------------------------------------
# Textures & Native CoreText Harbin Chinese Signboards
# ---------------------------------------------------------------------------
def generate_harbin_textures():
    textures = generate_common_textures(seed=451, sidewalk_tint=(0.82, 0.84, 0.87))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 马迭尔
    textures["hrb_main_sign"] = make_cjk_sign_image(
        "Tex_HRB_Main_Sign",
        "马迭尔",
        bg_hex="#6e1420",
        fg_hex="#ffe484",
        border_hex="#e6b440",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Vertical Left Projecting Sign (Mat_PA_Sign): 中央大街
    textures["hrb_vert_sign"] = make_cjk_sign_image(
        "Tex_HRB_Vert_Sign",
        "中央大街",
        bg_hex="#13335e",
        fg_hex="#fff0b8",
        border_hex="#4fc4f5",
        width=192,
        height=512,
        vertical=True,
        font_style="serif",
    )
    # 3. Side Sign facing Road B (Mat_Neon_Cyan): 俄式烘焙
    textures["hrb_side_sign"] = make_cjk_sign_image(
        "Tex_HRB_Side_Sign",
        "俄式烘焙",
        bg_hex="#145746",
        fg_hex="#ffefc2",
        border_hex="#e8ba4a",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Pink): 冰城
    textures["hrb_back_sign"] = make_cjk_sign_image(
        "Tex_HRB_Back_Sign",
        "冰城",
        bg_hex="#1d4d80",
        fg_hex="#e6f8ff",
        border_hex="#62d6ff",
        width=320,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 5. Harbin Metro Icy-Blue Totem Badge (Mat_Metro_Logo): 冰城
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_HRB_Metro",
        "冰城",
        bg_hex="#1d8cd6",
        fg_hex="#ffffff",
        border_hex="#d6f2ff",
    )
    return textures


def create_harbin_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#947e6c", soil_dark_hex="#4f4642", night_mode=night_mode)
    em_sign = 2.4 if night_mode else 0.16

    # Crisp icy sapphire glass for Dragon Tower sky-pod & core (replace in-place to keep exact GLB material names!)
    bpy.data.materials.remove(M["pa_glass"], do_unlink=True)
    bpy.data.materials.remove(M["bamboo_glass"], do_unlink=True)
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#24689c"),
        roughness=0.12,
        metallic=0.26,
        specular=0.84,
        coat=0.60,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#337fb0"),
        roughness=0.14,
        metallic=0.22,
        specular=0.80,
        coat=0.55,
    )

    M.update({
        # Dragon Tower Crimson & Snow-White Lattice Steel
        "longta_red": make_mat("Mat_HRB_Longta_Red", hex_col("#c8262e"), roughness=0.34, metallic=0.32, coat=0.28),
        "longta_white": make_mat("Mat_HRB_Longta_White", hex_col("#f2f5f9"), roughness=0.32, metallic=0.25, coat=0.25),

        # Saint Sophia Cathedral Neo-Byzantine Palette
        "sophia_brick": make_mat("Mat_HRB_Sophia_Brick", hex_col("#b34532"), roughness=0.72, specular=0.18),
        "sophia_brick_dark": make_mat("Mat_HRB_Sophia_Brick_Dark", hex_col("#8a3122"), roughness=0.74),
        "sophia_trim": make_mat("Mat_HRB_Sophia_Trim", hex_col("#f4eee2"), roughness=0.58, specular=0.22),
        "sophia_onion": make_mat("Mat_HRB_Onion_Green", hex_col("#28946e"), roughness=0.34, metallic=0.38, specular=0.56, coat=0.28),
        "sophia_onion_deep": make_mat("Mat_HRB_Onion_Deep", hex_col("#1b6e52"), roughness=0.38, metallic=0.34),
        "hrb_gold": make_mat("Mat_HRB_Gold", hex_col("#e8ba3e"), roughness=0.26, metallic=0.76, specular=0.72),

        # Central Street Russian Baroque Butter-Yellow & Copper Mansard
        "baroque_yellow": make_mat("Mat_HRB_Baroque_Yellow", hex_col("#f0d784"), roughness=0.54, specular=0.20),
        "baroque_cream": make_mat("Mat_HRB_Baroque_Cream", hex_col("#faf3e0"), roughness=0.56),
        "baroque_burgundy": make_mat("Mat_HRB_Baroque_Burgundy", hex_col("#751a24"), roughness=0.46),
        "baroque_copper": make_mat("Mat_HRB_Baroque_Copper", hex_col("#338c72"), roughness=0.36, metallic=0.36, coat=0.22),
        "cobble_grey": make_mat("Mat_HRB_Cobble_Grey", hex_col("#8f959e"), roughness=0.74),
        "popsicle_cream": make_mat("Mat_HRB_Popsicle_Cream", hex_col("#fff2c8"), roughness=0.42),

        # Signage (exact WebGL emissive contract names!)
        "hrb_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#6e1420"), roughness=0.24, emission_strength=em_sign, image=textures["hrb_main_sign"], image_emission=True),
        "hrb_vert_sign": make_mat("Mat_PA_Sign", hex_col("#13335e"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["hrb_vert_sign"], image_emission=True),
        "hrb_side_sign": make_mat("Mat_Neon_Cyan", hex_col("#145746"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["hrb_side_sign"], image_emission=True),
        "hrb_back_sign": make_mat("Mat_Neon_Pink", hex_col("#1d4d80"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["hrb_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#1d8cd6"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Harbin Metro & Signature Vehicles
        "hrb_metro_ice": make_mat("Mat_HRB_Metro_Ice", hex_col("#24a4e8"), roughness=0.24, metallic=0.20, coat=0.50),
        "hrb_taxi_cyan": make_mat("Mat_HRB_Taxi_Cyan", hex_col("#19a9dc"), roughness=0.22, coat=0.56),
        "hrb_taxi_yellow": make_mat("Mat_HRB_Taxi_Yellow", hex_col("#f2c42a"), roughness=0.24, coat=0.54),
        "hrb_van_cream": make_mat("Mat_HRB_Van_Cream", hex_col("#f5eed8"), roughness=0.26, coat=0.48),
        "hrb_van_blue": make_mat("Mat_HRB_Van_Blue", hex_col("#3372b0"), roughness=0.26, coat=0.48),

        # Siberian Birch, Frost-Tipped Spruce & Winter Blooms
        "birch_bark": make_mat("Mat_HRB_Birch_Bark", hex_col("#eceae4"), roughness=0.72),
        "birch_stripe": make_mat("Mat_HRB_Birch_Stripe", hex_col("#3b3a3e"), roughness=0.78),
        "birch_gold": make_mat("Mat_HRB_Birch_Gold", hex_col("#e8b83c"), roughness=0.60),
        "birch_mint": make_mat("Mat_HRB_Birch_Mint", hex_col("#68a862"), roughness=0.62),
        "spruce_deep": make_mat("Mat_HRB_Spruce_Deep", hex_col("#1e5942"), roughness=0.66),
        "spruce_mid": make_mat("Mat_HRB_Spruce_Mid", hex_col("#2d7556"), roughness=0.64),
        "frost_white": make_mat("Mat_HRB_Frost_White", hex_col("#eef7fc"), roughness=0.50, specular=0.35),
        "winter_berry": make_mat("Mat_HRB_Winter_Berry", hex_col("#d93644"), roughness=0.46),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Dragon Tower / Longta (哈尔滨龙塔 — Crimson-White Lattice & Sky-Pod)
# ---------------------------------------------------------------------------
def build_dragon_tower(root, M):
    # Centered at (-2.42, 1.06, 0.0), max radius 0.80 -> y_max = 1.86 <= 2.45, clear of viaduct & street!
    lg = make_empty("Landmark_Dragon_Tower", location=(-2.42, 1.06, 0.0), parent=root)

    # 1. Octagonal Stepped Exhibition Podium Base (z = 0.0 .. 0.68)
    cyl_obj("Longta_Plinth", (0.0, 0.0, 0.07), 0.82, 0.14, M["sophia_trim"], vertices=8, bevel=0.015, parent=lg)
    cyl_obj("Longta_Podium", (0.0, 0.0, 0.34), 0.70, 0.42, M["longta_white"], vertices=8, bevel=0.015, parent=lg)
    cyl_obj("Longta_Podium_Glass", (0.0, 0.0, 0.34), 0.715, 0.24, M["podium_glass"], vertices=8, parent=lg)
    cyl_obj("Longta_Podium_Band", (0.0, 0.0, 0.57), 0.74, 0.08, M["longta_red"], vertices=8, bevel=0.012, parent=lg)
    cyl_obj("Longta_Podium_Cap", (0.0, 0.0, 0.64), 0.64, 0.08, M["pa_steel"], vertices=8, bevel=0.010, parent=lg)
    # 8 structural base buttress piers on podium perimeter
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        px, py = math.cos(ang) * 0.67, math.sin(ang) * 0.67
        box_obj(
            f"Longta_BasePier_{k}",
            (px, py, 0.34),
            (0.085, 0.085, 0.46),
            M["longta_red"] if k % 2 == 0 else M["longta_white"],
            bevel=0.010,
            rotation=(0.0, 0.0, ang),
            parent=lg,
        )

    # 2. Iconic Tapering Crimson-and-White Open Steel-Lattice Shaft (z = 0.64 .. 3.28)
    # Central glazed elevator shaft inside the lattice (showcasing Mat_Bamboo_Glass!)
    cyl_obj("Longta_Core_Shaft", (0.0, 0.0, 1.96), 0.18, 2.66, M["bamboo_glass"], vertices=12, radius2=0.145, parent=lg)
    # Vertical glowing LED ribbons along central shaft
    for k in range(4):
        ang = (k / 4.0) * 2.0 * math.pi + math.pi / 4.0
        lx0, ly0 = math.cos(ang) * 0.19, math.sin(ang) * 0.19
        lx1, ly1 = math.cos(ang) * 0.155, math.sin(ang) * 0.155
        lmat = M["cbd_led_cyan"] if k % 2 == 0 else M["cbd_led_gold"]
        tube_curve(f"Longta_CoreLED_{k}", [(lx0, ly0, 0.72), (lx1, ly1, 3.22)], 0.014, lmat, parent=lg, bevel_res=2)

    # Tapering 8-leg open steel lattice with alternating crimson & white tiers
    z_tiers = [0.64, 1.12, 1.60, 2.08, 2.52, 2.92, 3.28]
    r_tiers = [0.58, 0.47, 0.39, 0.33, 0.285, 0.255, 0.24]
    n_legs = 8

    def ring_pts(z, r):
        return [
            (math.cos((k / n_legs) * 2.0 * math.pi + math.pi / 8.0) * r,
             math.sin((k / n_legs) * 2.0 * math.pi + math.pi / 8.0) * r,
             z)
            for k in range(n_legs)
        ]

    tier_coords = [ring_pts(z, r) for z, r in zip(z_tiers, r_tiers)]

    for ti in range(len(z_tiers) - 1):
        mat_tier = M["longta_red"] if ti % 2 == 0 else M["longta_white"]
        mat_brace = M["longta_white"] if ti % 2 == 0 else M["longta_red"]
        p_bot = tier_coords[ti]
        p_top = tier_coords[ti + 1]
        for k in range(n_legs):
            k2 = (k + 1) % n_legs
            # Main tapering leg segment
            tube_curve(f"Longta_Leg_{ti}_{k}", [p_bot[k], p_top[k]], 0.025, mat_tier, parent=lg, bevel_res=2)
            # Horizontal perimeter ring beam at top of bay
            tube_curve(f"Longta_Ring_{ti}_{k}", [p_top[k], p_top[k2]], 0.018, mat_tier, parent=lg, bevel_res=2)
            # Crisp diagonal X-bracing trusses on every bay!
            tube_curve(f"Longta_DiagA_{ti}_{k}", [p_bot[k], p_top[k2]], 0.013, mat_brace, parent=lg, bevel_res=2)
            tube_curve(f"Longta_DiagB_{ti}_{k}", [p_bot[k2], p_top[k]], 0.013, mat_brace, parent=lg, bevel_res=2)

    # 3. Iconic Glowing Octagonal Sky-Pod Observation Deck (z = 3.22 .. 4.16)
    # Flared crimson-and-white lower saucer bell
    cyl_obj("Longta_Pod_Neck", (0.0, 0.0, 3.30), 0.26, 0.16, M["longta_red"], vertices=8, radius2=0.46, parent=lg)
    cyl_obj("Longta_Pod_Flare", (0.0, 0.0, 3.43), 0.46, 0.12, M["longta_white"], vertices=8, radius2=0.64, parent=lg)
    # Cyan LED under-collar halo
    cyl_obj("Longta_Pod_LEDBot", (0.0, 0.0, 3.50), 0.655, 0.036, M["cbd_led_cyan"], vertices=8, parent=lg)
    # Main panoramic glass observation deck (Mat_PA_Glass + glowing warm interior ring!)
    cyl_obj("Longta_Pod_GlassMain", (0.0, 0.0, 3.66), 0.62, 0.28, M["pa_glass"], vertices=8, radius2=0.65, parent=lg)
    cyl_obj("Longta_Pod_WarmGlow", (0.0, 0.0, 3.66), 0.638, 0.085, M["window_lit_warm"], vertices=8, parent=lg)
    # 8 crisp white vertical mullions framing the octagonal sky-pod windows
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        px, py = math.cos(ang) * 0.635, math.sin(ang) * 0.635
        box_obj(
            f"Longta_PodMull_{k}",
            (px, py, 3.66),
            (0.045, 0.045, 0.30),
            M["longta_white"],
            bevel=0.006,
            rotation=(0.0, 0.0, ang),
            parent=lg,
        )
    # Overhanging observation roof cornice + Gold & Magenta LED sky-rings
    cyl_obj("Longta_Pod_Rim", (0.0, 0.0, 3.82), 0.67, 0.065, M["longta_red"], vertices=8, bevel=0.010, parent=lg)
    cyl_obj("Longta_Pod_LEDMid", (0.0, 0.0, 3.865), 0.65, 0.032, M["cbd_led_gold"], vertices=8, parent=lg)
    # Upper rotating sky-lounge tier
    cyl_obj("Longta_Pod_Upper", (0.0, 0.0, 3.98), 0.48, 0.20, M["pa_glass"], vertices=8, radius2=0.40, parent=lg)
    cyl_obj("Longta_Pod_LEDTop", (0.0, 0.0, 4.09), 0.42, 0.034, M["cbd_led_magenta"], vertices=8, parent=lg)
    cyl_obj("Longta_Pod_Cap", (0.0, 0.0, 4.14), 0.38, 0.08, M["longta_white"], vertices=8, radius2=0.22, parent=lg)

    # 4. Tall Crimson-and-White Banded Broadcast Spire (z = 4.18 .. 5.58)
    spire_segs = [
        (4.18, 4.44, 0.145, 0.105, M["longta_red"]),
        (4.44, 4.70, 0.105, 0.075, M["longta_white"]),
        (4.70, 4.96, 0.075, 0.052, M["longta_red"]),
        (4.96, 5.22, 0.052, 0.034, M["longta_white"]),
        (5.22, 5.52, 0.034, 0.012, M["longta_red"]),
    ]
    for si, (z0, z1, r0, r1, smat) in enumerate(spire_segs):
        cyl_obj(f"Longta_Spire_{si}", (0.0, 0.0, 0.5 * (z0 + z1)), r0, z1 - z0, smat, vertices=12, radius2=r1, parent=lg)
    # Broadcast dish collars along spire
    for ci, (cz, cr) in enumerate(((4.44, 0.18), (4.82, 0.13), (5.16, 0.09))):
        cyl_obj(f"Longta_SpireRing_{ci}", (0.0, 0.0, cz), cr, 0.024, M["pa_steel"], vertices=14, parent=lg)
    sphere_obj("Longta_Spire_Beacon", (0.0, 0.0, 5.56), 0.036, M["bamboo_crown"], subdivisions=2, parent=lg)

    return lg


# ---------------------------------------------------------------------------
# Landmark #2: Saint Sophia Cathedral (圣索菲亚教堂 — Red-Brick & Green Onion Domes)
# ---------------------------------------------------------------------------
def build_saint_sophia_cathedral(root, M):
    # Centered at (0.26, 1.48, 0.0), plinth 1.56 x 1.48 -> y_max = 2.22 <= 2.45!
    sg = make_empty("Landmark_Saint_Sophia", location=(0.26, 1.48, 0.0), parent=root)

    # 1. Cathedral Cobblestone Plinth & Steps (z = 0.0 .. 0.14)
    box_obj("Sophia_Plinth", (0.0, 0.0, 0.065), (1.56, 1.48, 0.13), M["cobble_grey"], bevel=0.018, parent=sg)
    box_obj("Sophia_PlinthTrim", (0.0, 0.0, 0.135), (1.48, 1.40, 0.032), M["sophia_trim"], bevel=0.008, parent=sg)
    # Front approach steps facing -Y
    box_obj("Sophia_Steps", (0.0, -0.74, 0.045), (0.48, 0.12, 0.09), M["sophia_trim"], bevel=0.010, parent=sg)

    # 2. Neo-Byzantine Warm Red-Brick Nave + Greek-Cross Transepts (z = 0.14 .. 1.56)
    W_n, D_n, H_n = 1.24, 1.18, 1.40
    z_base = 0.14
    box_obj("Sophia_Nave", (0.0, 0.0, z_base + H_n / 2.0), (W_n, D_n, H_n), M["sophia_brick"], bevel=0.020, parent=sg)
    # Projecting cross-transept bays on all 4 facades for true Byzantine cruciform relief
    box_obj("Sophia_Trans_NS", (0.0, 0.0, z_base + H_n / 2.0 + 0.04), (0.64, D_n + 0.16, H_n + 0.08), M["sophia_brick"], bevel=0.018, parent=sg)
    box_obj("Sophia_Trans_EW", (0.0, 0.0, z_base + H_n / 2.0 + 0.04), (W_n + 0.16, 0.64, H_n + 0.08), M["sophia_brick"], bevel=0.018, parent=sg)

    # Crisp white-cream Neo-Byzantine horizontal stringcourses & dentil cornices
    for cz, cw_pad, ch in ((0.22, 0.04, 0.06), (0.86, 0.05, 0.055), (1.54, 0.08, 0.075)):
        box_obj(f"Sophia_Belt_Main_{cz:.2f}", (0.0, 0.0, cz), (W_n + cw_pad, D_n + cw_pad, ch), M["sophia_trim"], bevel=0.010, parent=sg)
        box_obj(f"Sophia_Belt_NS_{cz:.2f}", (0.0, 0.0, cz), (0.68, D_n + 0.18 + cw_pad * 0.5, ch), M["sophia_trim"], bevel=0.010, parent=sg)
        box_obj(f"Sophia_Belt_EW_{cz:.2f}", (0.0, 0.0, cz), (W_n + 0.18 + cw_pad * 0.5, 0.68, ch), M["sophia_trim"], bevel=0.010, parent=sg)

    # White corner pilasters & arched kokoshnik gables on all 4 transept faces (full 360°!)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            box_obj(f"Sophia_CornerPil_{sx:.0f}_{sy:.0f}", (sx * 0.60, sy * 0.57, z_base + H_n / 2.0), (0.10, 0.10, H_n + 0.02), M["sophia_trim"], bevel=0.010, parent=sg)

    # Kokoshnik arched pediments + glowing stained/warm lancet windows on all 4 sides
    transept_faces = [
        ("F", (0.0, -(D_n / 2.0 + 0.085), 0.0), "y", -1.0),
        ("B", (0.0,  (D_n / 2.0 + 0.085), 0.0), "y",  1.0),
        ("R", ( (W_n / 2.0 + 0.085), 0.0, 0.0), "x",  1.0),
        ("L", (-(W_n / 2.0 + 0.085), 0.0, 0.0), "x", -1.0),
    ]
    for ftag, (fx, fy, _), axis, sgn in transept_faces:
        # Stepped Byzantine arched gable crest above cornice
        if axis == "y":
            box_obj(f"Sophia_GableLow_{ftag}", (0.0, fy - sgn * 0.02, 1.66), (0.56, 0.10, 0.16), M["sophia_brick"], bevel=0.014, parent=sg)
            box_obj(f"Sophia_GableTrim_{ftag}", (0.0, fy, 1.74), (0.60, 0.11, 0.055), M["sophia_trim"], bevel=0.010, parent=sg)
            cyl_obj(f"Sophia_Kokoshnik_{ftag}", (0.0, fy, 1.72), 0.22, 0.10, M["sophia_trim"], vertices=16, rotation=(math.radians(90), 0, 0), parent=sg)
            cyl_obj(f"Sophia_KokoshnikIn_{ftag}", (0.0, fy + sgn * 0.015, 1.72), 0.16, 0.10, M["sophia_brick_dark"], vertices=16, rotation=(math.radians(90), 0, 0), parent=sg)
            # Upper triple Byzantine arched windows
            for wi, wx in enumerate((-0.18, 0.0, 0.18)):
                wh = 0.36 if wi == 1 else 0.28
                box_obj(f"Sophia_WinFrame_{ftag}_{wi}", (wx, fy + sgn * 0.006, 1.18), (0.12, 0.032, wh), M["sophia_trim"], bevel=0.006, parent=sg)
                box_obj(f"Sophia_WinGlow_{ftag}_{wi}", (wx, fy + sgn * 0.014, 1.18), (0.08, 0.024, wh - 0.05), M["window_lit_warm"], bevel=0.004, parent=sg)
            # Ground-level arched portal / lower arched windows
            box_obj(f"Sophia_DoorFrame_{ftag}", (0.0, fy + sgn * 0.015, 0.46), (0.34, 0.06, 0.56), M["sophia_trim"], bevel=0.012, parent=sg)
            box_obj(f"Sophia_DoorLeaf_{ftag}", (0.0, fy + sgn * 0.032, 0.44), (0.22, 0.04, 0.44), M["wood_dark"] if ftag == "F" else M["window_lit_soft"], bevel=0.008, parent=sg)
            if ftag == "F":
                # Front arched porch hood with emerald roof cap
                box_obj("Sophia_PorchHood", (0.0, fy - 0.09, 0.78), (0.44, 0.18, 0.08), M["sophia_onion"], bevel=0.014, parent=sg)
        else:
            box_obj(f"Sophia_GableLow_{ftag}", (fx - sgn * 0.02, 0.0, 1.66), (0.10, 0.56, 0.16), M["sophia_brick"], bevel=0.014, parent=sg)
            box_obj(f"Sophia_GableTrim_{ftag}", (fx, 0.0, 1.74), (0.11, 0.60, 0.055), M["sophia_trim"], bevel=0.010, parent=sg)
            cyl_obj(f"Sophia_Kokoshnik_{ftag}", (fx, 0.0, 1.72), 0.22, 0.10, M["sophia_trim"], vertices=16, rotation=(0, math.radians(90), 0), parent=sg)
            cyl_obj(f"Sophia_KokoshnikIn_{ftag}", (fx + sgn * 0.015, 0.0, 1.72), 0.16, 0.10, M["sophia_brick_dark"], vertices=16, rotation=(0, math.radians(90), 0), parent=sg)
            for wi, wy in enumerate((-0.18, 0.0, 0.18)):
                wh = 0.36 if wi == 1 else 0.28
                box_obj(f"Sophia_WinFrame_{ftag}_{wi}", (fx + sgn * 0.006, wy, 1.18), (0.032, 0.12, wh), M["sophia_trim"], bevel=0.006, parent=sg)
                box_obj(f"Sophia_WinGlow_{ftag}_{wi}", (fx + sgn * 0.014, wy, 1.18), (0.024, 0.08, wh - 0.05), M["window_lit_soft"], bevel=0.004, parent=sg)
            box_obj(f"Sophia_LowWin_{ftag}", (fx + sgn * 0.012, 0.0, 0.50), (0.036, 0.26, 0.36), M["sophia_trim"], bevel=0.008, parent=sg)
            box_obj(f"Sophia_LowGlow_{ftag}", (fx + sgn * 0.020, 0.0, 0.50), (0.024, 0.18, 0.28), M["window_lit_warm"], bevel=0.004, parent=sg)

    # Oxidized green copper pitched roof deck over main nave
    box_obj("Sophia_NaveRoof", (0.0, 0.0, 1.62), (W_n - 0.04, D_n - 0.04, 0.12), M["sophia_onion_deep"], bevel=0.028, parent=sg)

    # 3. Central Giant Red-Brick Drum + Oxidized Emerald-Green Onion Dome + Gilded Orthodox Cross (z = 1.66 .. 3.45)!
    cyl_obj("Sophia_MainDrum_Base", (0.0, 0.0, 1.74), 0.44, 0.16, M["sophia_trim"], vertices=16, bevel=0.012, parent=sg)
    cyl_obj("Sophia_MainDrum", (0.0, 0.0, 2.02), 0.40, 0.44, M["sophia_brick"], vertices=16, parent=sg)
    cyl_obj("Sophia_MainDrum_Crown", (0.0, 0.0, 2.26), 0.43, 0.075, M["sophia_trim"], vertices=16, bevel=0.010, parent=sg)
    # 8 arched glowing clerestory windows + white colonnettes around central drum
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi
        wx, wy = math.cos(ang) * 0.405, math.sin(ang) * 0.405
        box_obj(f"Sophia_DrumWin_{k}", (wx, wy, 2.02), (0.04, 0.11, 0.26), M["window_lit_warm"], bevel=0.005, rotation=(0, 0, ang), parent=sg)
        ang2 = ang + math.pi / 8.0
        px, py = math.cos(ang2) * 0.415, math.sin(ang2) * 0.415
        cyl_obj(f"Sophia_DrumCol_{k}", (px, py, 2.02), 0.022, 0.42, M["sophia_trim"], vertices=8, parent=sg)
    # Sculpted Giant Emerald-Green Onion Dome!
    build_onion_dome("Sophia_Main_OnionDome", (0.0, 0.0, 2.27), 0.46, 0.84, M["sophia_onion"], sg, segments=24)
    # Subtle gilded collar ring at base of dome
    cyl_obj("Sophia_Main_GoldRing", (0.0, 0.0, 2.29), 0.35, 0.032, M["hrb_gold"], vertices=20, parent=sg)
    # Tall Gilded Orthodox Cross reaching z ≈ 3.45!
    build_orthodox_cross("Sophia_Main_Cross", (0.0, 0.0, 3.08), 0.96, M["hrb_gold"], sg)

    # 4. Four Flanking Smaller Emerald-Green Onion Domes & Miniature Gilded Orthodox Crosses!
    for idx, (cx, cy) in enumerate(((-0.46, -0.44), (0.46, -0.44), (0.46, 0.44), (-0.46, 0.44))):
        # Corner turret brick drum + white trim collar
        cyl_obj(f"Sophia_SubDrum_{idx}", (cx, cy, 1.82), 0.165, 0.36, M["sophia_brick"], vertices=12, parent=sg)
        cyl_obj(f"Sophia_SubTrim_{idx}", (cx, cy, 2.01), 0.185, 0.048, M["sophia_trim"], vertices=12, bevel=0.006, parent=sg)
        for k in range(4):
            ang = (k / 4.0) * 2.0 * math.pi + math.pi / 4.0
            box_obj(
                f"Sophia_SubWin_{idx}_{k}",
                (cx + math.cos(ang) * 0.168, cy + math.sin(ang) * 0.168, 1.84),
                (0.024, 0.055, 0.15),
                M["window_lit_soft"],
                bevel=0.003,
                rotation=(0, 0, ang),
                parent=sg,
            )
        # Sculpted flanking emerald-green onion dome + gilded Orthodox cross
        build_onion_dome(f"Sophia_SubOnion_{idx}", (cx, cy, 2.02), 0.20, 0.44, M["sophia_onion"], sg, segments=18)
        build_orthodox_cross(f"Sophia_SubCross_{idx}", (cx, cy, 2.45), 0.56, M["hrb_gold"], sg)

    return sg


# ---------------------------------------------------------------------------
# Hero Street Building: Central Street Russian Baroque Ice-Cream & Bakery (中央大街马迭尔俄式铺)
# ---------------------------------------------------------------------------
def build_central_street_bakery(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.12, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # All awnings, lanterns & outdoor seats strictly inside y >= -1.12 (curb at y = -1.18)!
    bg = make_empty("Hero_CentralStreet_Bakery", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.12, 1.08
    H_g, H_u = 0.76, 0.90

    # 1. Ground Floor: Rusticated Cream & Cobblestone Plinth + Warm Glowing Ice-Cream & Bakery Showcase
    box_obj("HRB_Base_Cobble", (0.0, 0.0, 0.07), (W + 0.06, D + 0.06, 0.14), M["cobble_grey"], bevel=0.014, parent=bg)
    box_obj("HRB_Ground_Core", (0.0, 0.0, H_g / 2.0 + 0.04), (W, D, H_g - 0.08), M["baroque_cream"], bevel=0.020, parent=bg)
    # Warm glowing bakery & Modern (马迭尔) popsicle showcase windows
    for idx, wx in enumerate((-0.66, 0.66)):
        box_obj(f"HRB_ShopArch_{idx}", (wx, -D / 2.0 - 0.012, 0.42), (0.56, 0.045, 0.48), M["baroque_burgundy"], bevel=0.010, parent=bg)
        box_obj(f"HRB_ShopGlass_{idx}", (wx, -D / 2.0 - 0.022, 0.42), (0.48, 0.025, 0.40), M["podium_glass"] if idx == 0 else M["shop_interior"], bevel=0.005, parent=bg)
        # Gilded mullion cross
        box_obj(f"HRB_ShopMullV_{idx}", (wx, -D / 2.0 - 0.030, 0.42), (0.022, 0.018, 0.40), M["hrb_gold"], bevel=0.003, parent=bg)
        box_obj(f"HRB_ShopMullH_{idx}", (wx, -D / 2.0 - 0.030, 0.46), (0.48, 0.018, 0.022), M["hrb_gold"], bevel=0.003, parent=bg)
    # Arched Russian Baroque entrance door
    box_obj("HRB_DoorFrame", (0.0, -D / 2.0 - 0.014, 0.39), (0.40, 0.05, 0.62), M["hrb_gold"], bevel=0.010, parent=bg)
    box_obj("HRB_DoorLeaf",  (0.0, -D / 2.0 - 0.024, 0.37), (0.30, 0.03, 0.52), M["baroque_burgundy"], bevel=0.006, parent=bg)
    box_obj("HRB_DoorGlass", (0.0, -D / 2.0 - 0.032, 0.43), (0.20, 0.02, 0.32), M["shop_interior"], bevel=0.004, parent=bg)

    # Scalloped Burgundy & Cream Russian Café Awning (outer y_local = -0.74 -> y_world = -0.96 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["baroque_burgundy"] if si % 2 == 0 else M["baroque_cream"]
        box_obj(f"HRB_Awning_{si}", (sx, -D / 2.0 - 0.11, H_g - 0.08), (0.27, 0.22, 0.040), amat, bevel=0.008, rotation=(math.radians(20), 0, 0), parent=bg)

    # Outdoor Central Street Café Tables with Ice-Cream & Russian Pastry (y_local = -0.70 -> y_world = -0.92 >= -1.12!)
    for idx, tx in enumerate((-0.66, 0.40)):
        ty = -D / 2.0 - 0.16
        cyl_obj(f"HRB_TableTop_{idx}", (tx, ty, 0.195), 0.095, 0.022, M["baroque_cream"], vertices=16, parent=bg)
        cyl_obj(f"HRB_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["hrb_gold"], vertices=10, parent=bg)
        # Signature Madieer Ice-Cream Popsicle Cup & Bread Loaf
        cyl_obj(f"HRB_IceCup_{idx}", (tx - 0.028, ty, 0.228), 0.022, 0.048, M["popsicle_cream"], vertices=12, parent=bg)
        sphere_obj(f"HRB_Pastry_{idx}", (tx + 0.032, ty + 0.01, 0.224), (0.036, 0.028, 0.022), M["hrb_gold"], subdivisions=2, parent=bg)
        for dx, smat in ((-0.128, M["baroque_burgundy"]), (0.128, M["baroque_copper"])):
            cyl_obj(f"HRB_Seat_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.036, 0.11, smat, vertices=12, parent=bg)

    # 2. Upper Floor: Pastel Butter-Yellow Baroque Facade + Cream Pilasters & Arched Gilded Windows
    z_u = H_g + H_u / 2.0
    box_obj("HRB_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["baroque_yellow"], bevel=0.020, parent=bg)
    box_obj("HRB_Mid_Cornice", (0.0, 0.0, H_g + 0.02), (W + 0.10, D + 0.10, 0.075), M["baroque_cream"], bevel=0.016, parent=bg)
    box_obj("HRB_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.02), (W + 0.14, D + 0.14, 0.090), M["baroque_cream"], bevel=0.018, parent=bg)

    # Cream Corinthian pilasters across front & side facades
    for px in (-0.98, -0.34, 0.34, 0.98):
        box_obj(f"HRB_PilasterF_{px:.2f}", (px, -D / 2.0 - 0.018, z_u), (0.10, 0.055, H_u - 0.04), M["baroque_cream"], bevel=0.010, parent=bg)
        box_obj(f"HRB_PilCapF_{px:.2f}", (px, -D / 2.0 - 0.024, H_g + H_u - 0.06), (0.13, 0.075, 0.065), M["hrb_gold"], bevel=0.008, parent=bg)
    for py in (-0.42, 0.42):
        box_obj(f"HRB_PilasterR_{py:.2f}", (W / 2.0 + 0.018, py, z_u), (0.055, 0.10, H_u - 0.04), M["baroque_cream"], bevel=0.010, parent=bg)

    # Arched gilded-frame upper windows + Baroque pediments & Juliet balconies
    for wi, wx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if wi != 1 else M["window_lit_soft"]
        box_obj(f"HRB_UpWinF_{wi}", (wx, -D / 2.0 - 0.012, z_u + 0.02), (0.36, 0.036, 0.46), M["hrb_gold"], bevel=0.008, parent=bg)
        box_obj(f"HRB_UpGlassF_{wi}", (wx, -D / 2.0 - 0.022, z_u + 0.02), (0.28, 0.022, 0.38), wmat, bevel=0.004, parent=bg)
        cyl_obj(f"HRB_UpArchF_{wi}", (wx, -D / 2.0 - 0.018, z_u + 0.24), 0.18, 0.042, M["baroque_cream"], vertices=16, rotation=(math.radians(90), 0, 0), parent=bg)
        cyl_obj(f"HRB_UpArchGl_{wi}", (wx, -D / 2.0 - 0.024, z_u + 0.24), 0.13, 0.030, wmat, vertices=16, rotation=(math.radians(90), 0, 0), parent=bg)
        box_obj(f"HRB_UpSillF_{wi}", (wx, -D / 2.0 - 0.042, z_u - 0.22), (0.42, 0.08, 0.045), M["baroque_cream"], bevel=0.008, parent=bg)
        # Ornate Juliet wrought-iron balcony rail
        box_obj(f"HRB_BalcRail_{wi}", (wx, -D / 2.0 - 0.072, z_u - 0.11), (0.38, 0.018, 0.020), M["hrb_gold"], bevel=0.004, parent=bg)
        for bi in (-0.14, -0.05, 0.05, 0.14):
            cyl_obj(f"HRB_BalcBar_{wi}_{bi:.2f}", (wx + bi, -D / 2.0 - 0.072, z_u - 0.16), 0.008, 0.10, M["metal_dark"], vertices=6, parent=bg)

    # Right Side Elevation facing Road B
    box_obj("HRB_SideWinU", (W / 2.0 + 0.012, 0.0, z_u + 0.04), (0.036, 0.42, 0.46), M["hrb_gold"], bevel=0.008, parent=bg)
    box_obj("HRB_SideGlU",  (W / 2.0 + 0.022, 0.0, z_u + 0.04), (0.022, 0.34, 0.38), M["window_lit_warm"], bevel=0.004, parent=bg)
    box_obj("HRB_SideWinG", (W / 2.0 + 0.012, 0.0, 0.42), (0.036, 0.46, 0.42), M["podium_glass"], bevel=0.008, parent=bg)

    # 3. Oxidized Green-Copper Mansard Dome Roof + Baroque Dormers & Central Cupola (z = 1.68 .. 2.38)!
    z_r = H_g + H_u + 0.06
    box_obj("HRB_Mansard_Low", (0.0, 0.0, z_r + 0.16), (W - 0.10, D - 0.08, 0.30), M["baroque_copper"], bevel=0.055, parent=bg)
    box_obj("HRB_Mansard_Top", (0.0, 0.0, z_r + 0.33), (W - 0.34, D - 0.28, 0.08), M["sophia_onion_deep"], bevel=0.020, parent=bg)
    # Cream Baroque dormer windows
    for dx in (-0.64, 0.64):
        box_obj(f"HRB_Dormer_{dx:.2f}", (dx, -D / 2.0 + 0.12, z_r + 0.17), (0.28, 0.20, 0.24), M["baroque_cream"], bevel=0.014, parent=bg)
        box_obj(f"HRB_DormerGl_{dx:.2f}", (dx, -D / 2.0 + 0.015, z_r + 0.17), (0.16, 0.03, 0.15), M["window_lit_soft"], bevel=0.005, parent=bg)
        cyl_obj(f"HRB_DormerCap_{dx:.2f}", (dx, -D / 2.0 + 0.12, z_r + 0.29), 0.15, 0.22, M["baroque_copper"], vertices=14, rotation=(math.radians(90), 0, 0), parent=bg)
    # Central Russian Baroque Rooftop Cupola Dome & Gilded Spire!
    cyl_obj("HRB_Cupola_Drum", (0.0, -0.08, z_r + 0.38), 0.26, 0.22, M["baroque_cream"], vertices=16, parent=bg)
    cyl_obj("HRB_Cupola_Band", (0.0, -0.08, z_r + 0.39), 0.27, 0.09, M["window_lit_warm"], vertices=16, parent=bg)
    build_onion_dome("HRB_Cupola_Dome", (0.0, -0.08, z_r + 0.47), 0.30, 0.36, M["baroque_copper"], bg, segments=20)
    cyl_obj("HRB_Cupola_Spire", (0.0, -0.08, z_r + 0.90), 0.014, 0.18, M["hrb_gold"], vertices=8, radius2=0.004, parent=bg)
    sphere_obj("HRB_Cupola_Orb", (0.0, -0.08, z_r + 0.84), 0.034, M["hrb_gold"], subdivisions=2, parent=bg)

    # 4. Crisp CoreText Chinese Signboards (sign_box — non-mirrored, razor sharp!)
    sign_box("Sign_HRB_Main", (0.0, -D / 2.0 - 0.065, H_g + 0.04), (1.16, 0.07, 0.34), M["hrb_main_sign"], M["hrb_gold"], face_axis="y", parent=bg)
    sign_box("Sign_HRB_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.44), (0.28, 0.08, 0.74), M["hrb_vert_sign"], M["hrb_gold"], face_axis="y", parent=bg)
    for bz in (H_g + 0.22, H_g + 0.66):
        box_obj(f"Sign_VertBrk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=bg)
    sign_box("Sign_HRB_Side", (W / 2.0 + 0.045, 0.04, H_g + 0.04), (0.07, 0.68, 0.26), M["hrb_side_sign"], M["hrb_gold"], face_axis="x", parent=bg)

    # 5. Complete 360° Back Elevation (Windows, Bakery Door, AC Units & 冰城 Plaque)
    for bx in (-0.66, 0.0, 0.66):
        box_obj(f"HRB_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=bg)
        box_obj(f"HRB_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.15), (0.36, 0.06, 0.036), M["baroque_cream"], bevel=0.006, parent=bg)
    box_obj("HRB_BackDoorTrim", (0.0, D / 2.0 + 0.016, 0.36), (0.44, 0.04, 0.64), M["baroque_cream"], bevel=0.008, parent=bg)
    box_obj("HRB_BackDoor",     (0.0, D / 2.0 + 0.026, 0.34), (0.34, 0.04, 0.56), M["baroque_burgundy"], bevel=0.008, parent=bg)
    sign_box("Sign_HRB_Back", (0.32, D / 2.0 + 0.06, 0.80), (0.58, 0.065, 0.24), M["hrb_back_sign"], M["baroque_cream"], face_axis="y", parent=bg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"HRB_BackAC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=bg)
        cyl_obj(f"HRB_BackACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=bg)

    # 6. Four Ornate Golden European Street Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.16, H_g - 0.08), parent=bg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["hrb_gold"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.045), 0.056, 0.036, M["hrb_gold"], vertices=6, radius2=0.022, parent=lg)
        cyl_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.105), 0.048, 0.095, M["lantern_red"], vertices=6, radius2=0.054, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.165), 0.020, 0.030, M["hrb_gold"], vertices=6, radius2=0.046, parent=lg)

    return bg


# ---------------------------------------------------------------------------
# Harbin Street Foliage: Silver-White Siberian Birch & Frost-Tipped Spruce
# ---------------------------------------------------------------------------
def build_siberian_birch(name, location, scale, M, parent, seed=45):
    rng = random.Random(seed)
    tg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit", (0.0, 0.0, 0.032), (0.50 * scale, 0.50 * scale, 0.064), M["planter_stone"], bevel=0.012, parent=tg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.042), (0.38 * scale, 0.38 * scale, 0.056), M["frost_white"], bevel=0.006, parent=tg)
    # Slender twin silver-white birch trunks with dark lenticel bands
    for ti, (tx, ty, th) in enumerate(((-0.04, -0.02, 0.96), (0.05, 0.03, 0.88))):
        cyl_obj(f"{name}_Trunk_{ti}", (tx * scale, ty * scale, th * 0.5 * scale), 0.048 * scale, th * scale, M["birch_bark"], vertices=12, radius2=0.032 * scale, parent=tg)
        for bz in (0.24, 0.46, 0.68):
            cyl_obj(f"{name}_Band_{ti}_{bz:.2f}", (tx * scale, ty * scale, bz * scale), 0.047 * scale, 0.024 * scale, M["birch_stripe"], vertices=12, parent=tg)
    # Layered sunlit gold, frosted-mint & silver-frost birch crown
    canopy = [
        ( 0.00,  0.00, 1.38, 0.38, M["birch_gold"]),
        ( 0.26, -0.12, 1.24, 0.30, M["birch_mint"]),
        (-0.24,  0.14, 1.26, 0.31, M["birch_gold"]),
        ( 0.12,  0.22, 1.20, 0.27, M["birch_mint"]),
        (-0.18, -0.20, 1.16, 0.25, M["birch_gold"]),
        ( 0.04, -0.02, 1.56, 0.25, M["frost_white"]),
    ]
    for ci, (cx, cy, cz, r, cmat) in enumerate(canopy):
        jx, jy = rng.uniform(-0.015, 0.015), rng.uniform(-0.015, 0.015)
        sphere_obj(f"{name}_Canopy_{ci}", ((cx + jx) * scale, (cy + jy) * scale, cz * scale), (r * scale * 1.10, r * scale * 1.05, r * scale * 0.86), cmat, subdivisions=2, parent=tg)
    return tg


def build_frost_spruce(name, location, scale, M, parent):
    tg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit", (0.0, 0.0, 0.032), (0.50 * scale, 0.50 * scale, 0.064), M["planter_stone"], bevel=0.012, parent=tg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.042), (0.38 * scale, 0.38 * scale, 0.056), M["frost_white"], bevel=0.006, parent=tg)
    cyl_obj(f"{name}_Trunk", (0.0, 0.0, 0.42 * scale), 0.072 * scale, 0.84 * scale, M["tree_bark"], vertices=12, radius2=0.042 * scale, parent=tg)
    tiers = [
        (0.76, 0.48, 0.16, 0.38, M["spruce_deep"]),
        (1.06, 0.40, 0.12, 0.36, M["spruce_mid"]),
        (1.34, 0.30, 0.08, 0.32, M["spruce_deep"]),
        (1.58, 0.20, 0.02, 0.28, M["spruce_mid"]),
    ]
    for ti, (tz, r1, r2, th, cmat) in enumerate(tiers):
        cyl_obj(f"{name}_Tier_{ti}", (0.0, 0.0, tz * scale), r1 * scale, th * scale, cmat, vertices=16, radius2=r2 * scale, parent=tg)
        # Delicate frosted snow cap on top of each spruce tier!
        cyl_obj(f"{name}_Frost_{ti}", (0.0, 0.0, (tz + th * 0.24) * scale), (r1 * 0.68) * scale, (th * 0.36) * scale, M["frost_white"], vertices=16, radius2=(r2 * 1.05) * scale, parent=tg)
    return tg


# ---------------------------------------------------------------------------
# Harbin Street Features: Russian-Dome Left Shelter, Ice-Blue Totem, Vending & Trees
# ---------------------------------------------------------------------------
def build_harbin_street_features(root, M):
    fg = make_empty("Harbin_Street_Features", parent=root)

    # 1. Russian-Dome Heritage Bus Shelter on LEFT sidewalk (-2.25, -3.25)
    #    Width 1.28 -> x in [-2.89, -1.61], cleanly clear of Ped_0 (-3.45) & Ped_1 (-0.92)!
    shg = make_empty("HRB_Russian_Bus_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.28, 0.56, 0.04), M["cobble_grey"], bevel=0.01, parent=shg)
    for px in (-0.54, 0.54):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.030, 0.86, M["baroque_cream"], vertices=12, parent=shg)
        cyl_obj(f"Shelter_PostCap_{px:.2f}", (px, -0.18, 0.86), 0.045, 0.05, M["hrb_gold"], vertices=12, parent=shg)
    # Emerald-green Baroque mansard canopy + miniature Russian onion-dome finial!
    box_obj("Shelter_CanopyBase", (0.0, -0.02, 0.90), (1.36, 0.60, 0.065), M["baroque_cream"], bevel=0.016, parent=shg)
    box_obj("Shelter_CanopyRoof", (0.0, -0.02, 0.98), (1.24, 0.50, 0.11), M["baroque_copper"], bevel=0.028, parent=shg)
    build_onion_dome("Shelter_RussianDome", (0.0, -0.02, 1.03), 0.14, 0.24, M["sophia_onion"], shg, segments=16)
    sphere_obj("Shelter_DomeFinial", (0.0, -0.02, 1.28), 0.024, M["hrb_gold"], subdivisions=2, parent=shg)
    # Illuminated Transit Map Box
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (0.98, 0.065, 0.60), M["baroque_burgundy"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.86, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.86, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Warm timber bench
    box_obj("Shelter_BenchSeat", (0.0, 0.05, 0.17), (0.84, 0.18, 0.036), M["wood_dark"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.05, 0.09), (0.04, 0.14, 0.15), M["hrb_gold"], bevel=0.005, parent=shg)

    # 2. Harbin Metro Icy-Blue '冰城' Emblem Totem at (-2.12, -0.94)
    mg = make_empty("HRB_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["hrb_metro_ice"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["longta_white"], face_axis="y", parent=mg)

    # 3. Harbin Warm-Drink & Ice-Cream Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["baroque_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["hrb_metro_ice"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute", (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Siberian Birch & Frost-Tipped Spruce Trees (clear of streetlamps, shelter & pedestrians!)
    build_siberian_birch("Tree_Birch_LeftPlaza",  (-3.34, -0.20, 0.0), 0.98, M, fg, seed=451)
    build_frost_spruce("Tree_Spruce_RightSide",   ( 3.46,  1.28, 0.0), 0.94, M, fg)
    build_siberian_birch("Tree_Birch_RightFront", ( 3.44, -3.32, 0.0), 0.80, M, fg, seed=452)

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_harbin_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_harbin_textures()
    M = create_harbin_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=451, bush_accent_mat=M["frost_white"])
    build_dragon_tower(root, M)
    build_saint_sophia_cathedral(root, M)
    build_central_street_bakery(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["hrb_metro_ice"],
        portal_accent_mat=M["longta_red"],
        flower_mats=[M["frost_white"], M["winter_berry"], M["frost_white"]],
        seed=452,
    )
    # Add signature Harbin Metro crimson thin accent stripe along the ice-blue train cars!
    train_root = bpy.data.objects.get("Anim_Train")
    if train_root is not None:
        for c_idx in range(3):
            car = bpy.data.objects.get(f"Train_Car_{c_idx}")
            if car is not None:
                box_obj(f"Train_RedAccent_{c_idx}", (0.0, 0.0, 0.268), (1.576, 0.556, 0.026), M["longta_red"], bevel=0.004, parent=car)

    build_harbin_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["baroque_copper"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Harbin Vehicles:
    #   - Bright Cyan & Yellow Harbin Taxi (哈尔滨蓝黄出租车)
    #   - Vintage Cream & Blue Russian-Style Minibus (俄式复古蓝白小巴)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["hrb_taxi_cyan"], M["hrb_taxi_yellow"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["hrb_van_cream"], M["hrb_van_blue"],    M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    # Clouds well clear of Dragon Tower (-2.42, 1.06, z=5.58) & Saint Sophia (0.26, 1.48, z=3.45)!
    build_standard_clouds(root, M, loc1=(-4.15, 2.00, 5.76), loc2=(1.70, 2.55, 4.45))

    setup_studio_and_export(
        root,
        city_slug="harbin",
        opts=opts,
        sky_top="#6aa8e2",
        sky_mid="#c9e4f7",
        sky_bot="#eef3f7",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_harbin_diorama()
