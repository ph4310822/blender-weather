"""Lanzhou (兰州) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  White Pagoda Mountain Seven-Story White Pagoda (白塔山白塔) — poetic Yuan/Ming 7-story octagonal
                gleaming ivory-white brick pagoda (z ≈ 5.18) perched atop a warm terracotta loess-hill 3-tier
                terraced plinth with mountain gate, stone stairs, upturned emerald-jade glazed eaves & golden spire
  - Back-Right: Zhongshan Yellow River Iron Bridge & Wooden Waterwheel (中山桥黄河铁桥与大水车) — iconic 1909
                dark-steel arched Pratt-truss bridge span & ornate entrance memorial arch (z ≈ 3.05, y_max <= 2.34)
                crossing a sunlit golden-ochre Yellow River water strip, paired with a classic spoked wooden
                Lanzhou Waterwheel (兰州水车) & aqueduct trough on the riverbank
  - Front-Ctr:  Zhengning Road Beef Noodle Corner Shop (兰州牛肉面青砖老铺) — warm Northwest ochre-brick &
                turquoise-trimmed 2-story noodle shop with glowing steam-filled ramen counter (Mat_Ramen_Shoji),
                outdoor noodle bowls & dining stools (y >= -1.12), crisp Chinese signs (牛肉面/中山桥/金城/甜胚子),
                360° back courtyard detail & 4 swaying crimson lanterns
  - Elevated:   Lanzhou Metro sky-blue stripe elevated train + golden desert-poplar viaduct planters
  - Street:     Sky-blue '金城' metro totem, steel-truss & ochre-brick bus shelter on LEFT (-2.25, -3.25),
                signature sky-blue & yellow Lanzhou taxi (Anim_Car_Taxi), warm amber Yellow-River shuttle
                (Anim_Car_KeiVan), golden Northwest desert poplar (胡杨/国槐) & Yellow River weeping willow trees

Outputs:
  models/lanzhou.blend, models/lanzhou.glb, models/lanzhou_preview.png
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
# Procedural Textures & Native CoreText Lanzhou Signage
# ---------------------------------------------------------------------------
def generate_lanzhou_textures():
    textures = generate_common_textures(seed=931, sidewalk_tint=(0.81, 0.78, 0.73))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 牛肉面
    textures["lz_main_sign"] = make_cjk_sign_image(
        "Tex_LZ_Main_Sign",
        "牛肉面",
        bg_hex="#135d5e",
        fg_hex="#fff0b3",
        border_hex="#e6ae3c",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 中山桥
    textures["lz_vert_sign"] = make_cjk_sign_image(
        "Tex_LZ_Vert_Sign",
        "中山桥",
        bg_hex="#8f2a1e",
        fg_hex="#ffe27a",
        border_hex="#ebb440",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    # 3. Right Side Street Plaque facing Road B (Mat_Neon_Pink): 金城
    textures["lz_side_sign"] = make_cjk_sign_image(
        "Tex_LZ_Side_Sign",
        "金城",
        bg_hex="#1b6db0",
        fg_hex="#fff4d4",
        border_hex="#68ccff",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Purple): 甜胚子
    textures["lz_back_sign"] = make_cjk_sign_image(
        "Tex_LZ_Back_Sign",
        "甜胚子",
        bg_hex="#66381c",
        fg_hex="#ffea9c",
        border_hex="#e8a43a",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Lanzhou Metro Sky-Blue Emblem Totem (Mat_Metro_Logo): 金城
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_LZ_Metro",
        "金城",
        bg_hex="#248cd8",
        fg_hex="#ffffff",
        border_hex="#f7d058",
    )
    return textures


def create_lanzhou_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#cf8e48", soil_dark_hex="#70523c", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.16

    M.update({
        # White Pagoda Mountain Loess-Hill & Ivory-White Brick Pagoda Palette
        "lz_loess_warm": make_mat("Mat_LZ_Loess_Warm", hex_col("#c8864b"), roughness=0.84, specular=0.14),
        "lz_loess_deep": make_mat("Mat_LZ_Loess_Deep", hex_col("#a66737"), roughness=0.86, specular=0.12),
        "lz_pagoda_white": make_mat("Mat_LZ_Pagoda_White", hex_col("#f7f4ec"), roughness=0.46, specular=0.28),
        "lz_pagoda_cream": make_mat("Mat_LZ_Pagoda_Cream", hex_col("#e5decb"), roughness=0.56, specular=0.22),
        "lz_jade_eave": make_mat("Mat_LZ_Jade_Eave", hex_col("#277e5e"), roughness=0.42, specular=0.34, coat=0.22),
        "lz_temple_red": make_mat("Mat_LZ_Temple_Red", hex_col("#a82c22"), roughness=0.52),
        "lz_gold": make_mat("Mat_LZ_Gold", hex_col("#e5b23a"), roughness=0.28, metallic=0.72, specular=0.66),

        # Zhongshan Yellow River Iron Bridge & Wooden Waterwheel Palette
        "lz_yellow_river": make_mat("Mat_LZ_Yellow_River", hex_col("#c99038"), roughness=0.14, metallic=0.08, specular=0.78, coat=0.62),
        "lz_river_stone": make_mat("Mat_LZ_River_Stone", hex_col("#9c9589"), roughness=0.76, specular=0.18),
        "lz_bridge_steel": make_mat("Mat_LZ_Bridge_Steel", hex_col("#2e3742"), roughness=0.36, metallic=0.70, specular=0.54),
        "lz_bridge_deck": make_mat("Mat_LZ_Bridge_Deck", hex_col("#5a6069"), roughness=0.74, specular=0.18),
        "lz_wheel_wood": make_mat("Mat_LZ_Wheel_Wood", hex_col("#8a542c"), roughness=0.68, specular=0.18),
        "lz_wheel_dark": make_mat("Mat_LZ_Wheel_Dark", hex_col("#5c351a"), roughness=0.72),

        # Zhengning Road Northwest Ochre-Brick & Turquoise Noodle Shop
        "lz_ochre_brick": make_mat("Mat_LZ_Ochre_Brick", hex_col("#b58c63"), roughness=0.74, specular=0.16),
        "lz_grey_brick": make_mat("Mat_LZ_Grey_Brick", hex_col("#7d7a74"), roughness=0.76, specular=0.16),
        "lz_turquoise": make_mat("Mat_LZ_Turquoise", hex_col("#1b7c7d"), roughness=0.44, specular=0.30, coat=0.18),
        "lz_roof_tile": make_mat("Mat_LZ_Roof_Tile", hex_col("#434952"), roughness=0.62),
        "lz_bowl_white": make_mat("Mat_LZ_Bowl_White", hex_col("#f6f4ee"), roughness=0.28, coat=0.30),
        "lz_chili_red": make_mat("Mat_LZ_Chili_Red", hex_col("#d92b1e"), roughness=0.36),

        # Signage (WebGL emissive contract!)
        "lz_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#135d5e"), roughness=0.24, emission_strength=em_sign, image=textures["lz_main_sign"], image_emission=True),
        "lz_vert_sign": make_mat("Mat_PA_Sign", hex_col("#8f2a1e"), roughness=0.24, emission_strength=em_sign, image=textures["lz_vert_sign"], image_emission=True),
        "lz_side_sign": make_mat("Mat_Neon_Pink", hex_col("#1b6db0"), roughness=0.24, emission_strength=em_sign, image=textures["lz_side_sign"], image_emission=True),
        "lz_back_sign": make_mat("Mat_Neon_Purple", hex_col("#66381c"), roughness=0.24, emission_strength=em_sign, image=textures["lz_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#248cd8"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Lanzhou Transit & Signature Vehicles
        "metro_sky": make_mat("Mat_LZ_Metro_Sky", hex_col("#248cd8"), roughness=0.22, metallic=0.18, coat=0.52),
        "taxi_sky": make_mat("Mat_LZ_Taxi_Sky", hex_col("#2294e0"), roughness=0.22, coat=0.58),
        "taxi_yellow": make_mat("Mat_LZ_Taxi_Yellow", hex_col("#f4c428"), roughness=0.24, coat=0.54),
        "shuttle_amber": make_mat("Mat_LZ_Shuttle_Amber", hex_col("#e08b26"), roughness=0.24, coat=0.52),

        # Golden Desert Poplar (胡杨) & Yellow River Weeping Willow Foliage
        "poplar_gold": make_mat("Mat_LZ_Poplar_Gold", hex_col("#e8ab24"), roughness=0.56),
        "poplar_amber": make_mat("Mat_LZ_Poplar_Amber", hex_col("#d47e1c"), roughness=0.58),
        "poplar_sun": make_mat("Mat_LZ_Poplar_Sun", hex_col("#f7cb48"), roughness=0.52),
        "willow_fresh": make_mat("Mat_LZ_Willow_Fresh", hex_col("#5ab046"), roughness=0.62),
        "willow_mid": make_mat("Mat_LZ_Willow_Mid", hex_col("#3d8f38"), roughness=0.64),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: White Pagoda Mountain Seven-Story White Pagoda (白塔山白塔 — z ≈ 5.18)
# ---------------------------------------------------------------------------
def build_white_pagoda_mountain(root, M):
    # Centered at (-2.44, 1.24, 0.0), loess-hill base r=0.92 -> y_max = 2.16 <= 2.45!
    pg = make_empty("Landmark_White_Pagoda_Mountain", location=(-2.44, 1.24, 0.0), parent=root)

    # 1. Warm Terracotta Loess-Hill 3-Tier Terraced Plinth (白塔山黄土台地, z = 0..1.06)
    cyl_obj("WP_Hill_Tier1", (0.0, 0.0, 0.19), 0.94, 0.38, M["lz_loess_deep"], vertices=10, radius2=0.84, smooth=False, bevel=0.018, parent=pg)
    cyl_obj("WP_Hill_Tier2", (0.0, 0.0, 0.54), 0.78, 0.36, M["lz_loess_warm"], vertices=10, radius2=0.68, smooth=False, bevel=0.016, parent=pg)
    cyl_obj("WP_Hill_Tier3", (0.0, 0.0, 0.88), 0.62, 0.36, M["lz_loess_warm"], vertices=8,  radius2=0.56, smooth=False, bevel=0.014, parent=pg)
    # Retaining stone terrace ring & front mountain temple gateway (山门) + stairs!
    cyl_obj("WP_Terrace_Cap", (0.0, 0.0, 1.07), 0.58, 0.06, M["lz_pagoda_cream"], vertices=8, smooth=False, bevel=0.008, parent=pg)
    # Front mountain temple gate at bottom of loess hill
    box_obj("WP_Gate_Wall",  (0.0, -0.82, 0.24), (0.46, 0.14, 0.36), M["lz_temple_red"], bevel=0.010, parent=pg)
    box_obj("WP_Gate_Arch",  (0.0, -0.895, 0.20), (0.18, 0.03, 0.26), M["window_lit_warm"], bevel=0.004, parent=pg)
    box_obj("WP_Gate_Eave",  (0.0, -0.82, 0.44), (0.58, 0.26, 0.06), M["lz_jade_eave"], bevel=0.008, parent=pg)
    box_obj("WP_Gate_LED",   (0.0, -0.90, 0.40), (0.44, 0.016, 0.020), M["cbd_led_magenta"], bevel=0.003, parent=pg)
    # Zig-zagging stone stair steps ascending the loess hillside
    for si in range(5):
        box_obj(f"WP_Stair_{si}", (0.0, -0.78 + si * 0.06, 0.54 + si * 0.10), (0.24, 0.08, 0.08), M["lz_pagoda_cream"], bevel=0.006, parent=pg)
    # Miniature hilltop cypress/poplar tufts nestled on the warm loess terraces!
    for ti, (tx, ty, tz, r, tmat) in enumerate((
        (-0.62, -0.38, 0.48, 0.12, M["willow_mid"]),
        ( 0.60, -0.40, 0.50, 0.13, M["poplar_gold"]),
        (-0.54,  0.34, 0.80, 0.11, M["willow_fresh"]),
        ( 0.52,  0.30, 0.80, 0.12, M["poplar_amber"]),
    )):
        sphere_obj(f"WP_HillBush_{ti}", (tx, ty, tz), (r, r, r * 0.85), tmat, subdivisions=2, parent=pg)

    # 2. Carved White-Marble Sumeru Pedestal (须弥座, z = 1.08..1.38)
    cyl_obj("WP_Sumeru_Bot",   (0.0, 0.0, 1.15), 0.46, 0.13, M["lz_pagoda_cream"], vertices=8, smooth=False, bevel=0.008, parent=pg)
    cyl_obj("WP_Sumeru_Waist", (0.0, 0.0, 1.26), 0.40, 0.11, M["lz_pagoda_white"], vertices=8, smooth=False, bevel=0.008, parent=pg)
    cyl_obj("WP_Sumeru_Top",   (0.0, 0.0, 1.35), 0.44, 0.08, M["lz_pagoda_white"], vertices=8, smooth=False, bevel=0.008, parent=pg)

    # 3. Seven-Story Octagonal Gleaming Ivory-White Brick Pagoda (七级八面白塔, z = 1.39..4.60)!
    # Authentic Yuan/Ming White Pagoda proportion: tall stately 1st story + 6 rhythmic upper eaves!
    story_specs = [
        # (core_r, eave_r, story_h)
        (0.36, 0.47, 0.62),  # Story 1 (tall base shaft with arched Buddha niches)
        (0.32, 0.43, 0.46),  # Story 2
        (0.29, 0.40, 0.44),  # Story 3
        (0.26, 0.37, 0.42),  # Story 4
        (0.23, 0.34, 0.40),  # Story 5
        (0.20, 0.31, 0.38),  # Story 6
        (0.17, 0.28, 0.36),  # Story 7
    ]
    z_cur = 1.39
    for si, (rc, re, sh) in enumerate(story_specs):
        # Gleaming ivory-white octagonal brick shaft
        cyl_obj(f"WP_Shaft_{si}", (0.0, 0.0, z_cur + sh * 0.44), rc, sh * 0.84, M["lz_pagoda_white"], vertices=8, smooth=False, bevel=0.008, parent=pg)
        # Warm glowing arched niches on 4 cardinal faces
        ang_off = 0.0 if si % 2 == 0 else math.pi / 4.0
        for fi in range(4):
            ang = fi * (math.pi * 0.5) + ang_off
            nx, ny = math.cos(ang) * (rc * 0.93), math.sin(ang) * (rc * 0.93)
            nmat = M["window_lit_warm"] if (si + fi) % 2 == 0 else M["window_lit_soft"]
            box_obj(
                f"WP_Niche_{si}_{fi}",
                (nx, ny, z_cur + sh * 0.42),
                (0.030, rc * 0.38, sh * 0.44),
                nmat,
                bevel=0.003,
                rotation=(0.0, 0.0, ang),
                parent=pg,
            )
        # Crisp white corbel collar + Upturned Emerald-Jade Glazed Octagonal Eave Skirt!
        eave_z = z_cur + sh * 0.90
        cyl_obj(f"WP_Corbel_{si}", (0.0, 0.0, eave_z - 0.04), rc * 1.08, 0.055, M["lz_pagoda_cream"], vertices=8, smooth=False, parent=pg)
        cyl_obj(f"WP_Eave_{si}",   (0.0, 0.0, eave_z), re, 0.11, M["lz_jade_eave"], vertices=8, radius2=rc * 0.88, smooth=False, bevel=0.005, parent=pg)
        # 8 crisp upturned jade corner eave tips
        for ci in range(8):
            ang = (ci / 8.0) * 2.0 * math.pi + math.pi / 8.0
            p0 = (math.cos(ang) * rc * 0.92, math.sin(ang) * rc * 0.92, eave_z + 0.04)
            p1 = (math.cos(ang) * re * 1.02, math.sin(ang) * re * 1.02, eave_z - 0.02)
            p2 = (math.cos(ang) * re * 1.11, math.sin(ang) * re * 1.11, eave_z + 0.035)
            tube_curve(f"WP_CornerTip_{si}_{ci}", [p0, p1, p2], 0.011, M["lz_jade_eave"], parent=pg, bevel_res=2)
        z_cur += sh

    # 4. Sculpted Conical Jade Roof Cap & Gleaming Golden Spire (z = 4.50..5.18)!
    cyl_obj("WP_TopCap_Roof",  (0.0, 0.0, z_cur + 0.08), 0.24, 0.18, M["lz_jade_eave"], vertices=8, radius2=0.08, smooth=False, parent=pg)
    cyl_obj("WP_Lotus_Dome",   (0.0, 0.0, z_cur + 0.20), 0.11, 0.12, M["lz_pagoda_white"], vertices=14, radius2=0.075, parent=pg)
    cyl_obj("WP_Spire_Shaft",  (0.0, 0.0, z_cur + 0.44), 0.024, 0.48, M["cbd_led_gold"], vertices=10, radius2=0.008, parent=pg)
    for ri in range(5):
        cyl_obj(f"WP_Spire_Ring_{ri}", (0.0, 0.0, z_cur + 0.27 + ri * 0.06), 0.072 - ri * 0.009, 0.022, M["lz_gold"], vertices=12, parent=pg)
    sphere_obj("WP_Spire_SunOrb", (0.0, 0.0, z_cur + 0.65), 0.038, M["cbd_led_gold"], subdivisions=2, parent=pg)

    return pg


# ---------------------------------------------------------------------------
# Landmark #2: Zhongshan Yellow River Iron Bridge & Wooden Waterwheel (中山桥与水车)
# ---------------------------------------------------------------------------
def build_zhongshan_bridge_and_waterwheel(root, M):
    # Centered at (0.28, 1.54, 0.0), footprint 1.88 x 1.56 -> y_max = 1.54 + 0.78 = 2.32 <= 2.45!
    bg = make_empty("Landmark_Zhongshan_Bridge", location=(0.28, 1.54, 0.0), parent=root)

    # 1. Golden-Ochre Yellow River Water Strip & Carved Riverbank Stone Embankments!
    box_obj("YR_Base_Bank",   (0.0, 0.0, 0.055), (1.88, 1.56, 0.11), M["lz_river_stone"], bevel=0.018, parent=bg)
    # Recessed sunlit golden-ochre Yellow River water channel flowing East-West across the plinth!
    box_obj("YR_Water_Strip", (0.0, -0.02, 0.122), (1.80, 1.18, 0.050), M["lz_yellow_river"], bevel=0.005, parent=bg)
    # Raised North & South Yellow River promenade stone embankments & railings
    box_obj("YR_Embank_S", (0.0, -0.68, 0.13), (1.84, 0.20, 0.16), M["lz_river_stone"], bevel=0.014, parent=bg)
    box_obj("YR_Embank_N", (0.0,  0.66, 0.13), (1.84, 0.22, 0.16), M["lz_river_stone"], bevel=0.014, parent=bg)
    # Subtle glass riverside viewing parapet (uses Mat_PA_Glass!) along front promenade
    box_obj("YR_Rail_Glass", (-0.36, -0.60, 0.27), (0.86, 0.025, 0.11), M["pa_glass"], bevel=0.004, parent=bg)
    box_obj("YR_Rail_Top",   (-0.36, -0.60, 0.34), (0.90, 0.040, 0.026), M["lz_bridge_steel"], bevel=0.005, parent=bg)

    # 2. Iconic 1909 Zhongshan Yellow River Arched Pratt-Truss Steel Bridge (中山桥, z = 0..2.80)!
    by = 0.10
    deck_z = 0.78
    bw = 0.52   # bridge truss width along Y
    span_half = 0.78

    # Twin robust stone masonry river piers rising out of the golden Yellow River!
    for side, sfx in ((-1.0, "W"), (1.0, "E")):
        px = side * span_half
        box_obj(f"ZS_PierFoot_{sfx}", (px, by, 0.18), (0.28, bw + 0.20, 0.22), M["lz_river_stone"], bevel=0.016, parent=bg)
        box_obj(f"ZS_PierBody_{sfx}", (px, by, 0.50), (0.22, bw + 0.12, 0.48), M["lz_river_stone"], bevel=0.014, parent=bg)
        box_obj(f"ZS_PierCap_{sfx}",  (px, by, 0.74), (0.26, bw + 0.16, 0.07), M["lz_pagoda_cream"], bevel=0.010, parent=bg)

    # Riveted steel bridge deck & pedestrian railings
    box_obj("ZS_Bridge_Deck", (0.0, by, deck_z), (span_half * 2.0 + 0.24, bw, 0.095), M["lz_bridge_deck"], bevel=0.012, parent=bg)
    for y_s in (-1.0, 1.0):
        box_obj(f"ZS_DeckBeam_{y_s:.0f}", (0.0, by + y_s * (bw * 0.5), deck_z), (span_half * 2.0 + 0.26, 0.045, 0.115), M["lz_bridge_steel"], bevel=0.008, parent=bg)
        box_obj(f"ZS_DeckLED_{y_s:.0f}",  (0.0, by + y_s * (bw * 0.5 + 0.025), deck_z - 0.02), (span_half * 1.9, 0.014, 0.018), M["cbd_led_magenta"], bevel=0.002, parent=bg)

    # Iconic Parabolic Arched Steel Pratt-Truss Span (z = 0.78..2.12)!
    n_panels = 6
    xs = [-span_half + (2.0 * span_half) * (k / n_panels) for k in range(n_panels + 1)]
    arch_peak = 1.32  # height above deck_z -> arch apex at z = 2.10!

    def arch_z(x):
        u = x / span_half
        return deck_z + 0.36 + (arch_peak - 0.36) * max(0.0, 1.0 - u * u)

    for y_s, sfx in ((-1.0, "F"), (1.0, "B")):
        ty = by + y_s * (bw * 0.5)
        top_pts = [(x, ty, arch_z(x)) for x in xs]
        tube_curve(f"ZS_UpperChord_{sfx}", top_pts, 0.028, M["lz_bridge_steel"], parent=bg, bevel_res=3)
        led_pts = [(x, ty + y_s * 0.022, arch_z(x) + 0.018) for x in xs]
        tube_curve(f"ZS_ArchLED_{sfx}", led_pts, 0.013, M["cbd_led_cyan"], parent=bg, bevel_res=2)
        tube_curve(f"ZS_LowerChord_{sfx}", [(xs[0], ty, deck_z + 0.04), (xs[-1], ty, deck_z + 0.04)], 0.026, M["lz_bridge_steel"], parent=bg, bevel_res=2)
        for i, x in enumerate(xs):
            tube_curve(f"ZS_VPost_{sfx}_{i}", [(x, ty, deck_z + 0.04), (x, ty, arch_z(x))], 0.020, M["lz_bridge_steel"], parent=bg, bevel_res=2)
            if i < n_panels:
                x0, x1 = xs[i], xs[i + 1]
                z0, z1 = arch_z(x0), arch_z(x1)
                tube_curve(f"ZS_Diag1_{sfx}_{i}", [(x0, ty, deck_z + 0.04), (x1, ty, z1)], 0.014, M["lz_bridge_steel"], parent=bg, bevel_res=2)
                tube_curve(f"ZS_Diag2_{sfx}_{i}", [(x1, ty, deck_z + 0.04), (x0, ty, z0)], 0.014, M["lz_bridge_steel"], parent=bg, bevel_res=2)

    for i in range(1, n_panels):
        x = xs[i]
        za = arch_z(x)
        tube_curve(f"ZS_CrossBeam_{i}", [(x, by - bw * 0.5, za), (x, by + bw * 0.5, za)], 0.018, M["lz_bridge_steel"], parent=bg, bevel_res=2)
        if i < n_panels - 1:
            x_n = xs[i + 1]
            za_n = arch_z(x_n)
            tube_curve(f"ZS_RoofX1_{i}", [(x, by - bw * 0.5, za), (x_n, by + bw * 0.5, za_n)], 0.011, M["lz_bridge_steel"], parent=bg, bevel_res=2)
            tube_curve(f"ZS_RoofX2_{i}", [(x, by + bw * 0.5, za), (x_n, by - bw * 0.5, za_n)], 0.011, M["lz_bridge_steel"], parent=bg, bevel_res=2)

    # Iconic Ornate 1909 Steel Memorial Arch Portal Crown cleanly framed below the elevated train (z ≈ 2.74)!
    for y_s in (-1.0, 1.0):
        py = by + y_s * (bw * 0.5)
        cyl_obj(f"ZS_PortalSpire_{y_s:.0f}", (0.0, py, 2.38), 0.026, 0.50, M["lz_bridge_steel"], vertices=10, radius2=0.012, parent=bg)
        sphere_obj(f"ZS_PortalOrb_{y_s:.0f}", (0.0, py, 2.66), 0.034, M["cbd_led_gold"], subdivisions=2, parent=bg)
    crown_pts = [
        (0.0, by - bw * 0.5, 2.24),
        (0.0, by - bw * 0.25, 2.46),
        (0.0, by, 2.56),
        (0.0, by + bw * 0.25, 2.46),
        (0.0, by + bw * 0.5, 2.24),
    ]
    tube_curve("ZS_Memorial_Crown", crown_pts, 0.024, M["lz_bridge_steel"], parent=bg, bevel_res=3)
    box_obj("ZS_Memorial_Crest", (0.0, by, 2.44), (0.08, 0.32, 0.13), M["lz_temple_red"], bevel=0.010, parent=bg)
    box_obj("ZS_Memorial_Trim",  (0.0, by, 2.44), (0.095, 0.34, 0.028), M["cbd_led_gold"], bevel=0.004, parent=bg)
    cyl_obj("ZS_Memorial_Tip",   (0.0, by, 2.66), 0.015, 0.16, M["cbd_led_gold"], vertices=8, radius2=0.005, parent=bg)
    # Warm heritage bridge globe lanterns along the front bridge deck!
    for lx in (-0.52, 0.0, 0.52):
        cyl_obj(f"ZS_LampPost_{lx:.2f}", (lx, by - bw * 0.5 - 0.02, deck_z + 0.18), 0.012, 0.26, M["lz_bridge_steel"], vertices=8, parent=bg)
        sphere_obj(f"ZS_LampGlobe_{lx:.2f}", (lx, by - bw * 0.5 - 0.02, deck_z + 0.33), 0.034, M["window_lit_warm"], subdivisions=2, parent=bg)

    # 3. Classic Wooden Lanzhou Yellow River Waterwheel (兰州大水车) on front-right riverbank!
    # Positioned at (0.48, -0.42, 0.0), wheel plane parallel to XZ facing front hero camera cleanly!
    wg = make_empty("Lanzhou_Waterwheel", location=(0.48, -0.42, 0.0), parent=bg)
    w_cz = 0.72
    w_r = 0.56
    # Heavy timber A-frame support trestles anchored in riverbank embankment
    for y_side in (-0.16, 0.16):
        tube_curve(f"WW_AFrameL_{y_side:.2f}", [(-0.34, y_side, 0.14), (0.0, y_side, w_cz + 0.04)], 0.024, M["lz_wheel_dark"], parent=wg, bevel_res=2)
        tube_curve(f"WW_AFrameR_{y_side:.2f}", [( 0.34, y_side, 0.14), (0.0, y_side, w_cz + 0.04)], 0.024, M["lz_wheel_dark"], parent=wg, bevel_res=2)
    # Horizontal timber axle shaft
    cyl_obj("WW_Axle", (0.0, 0.0, w_cz), 0.042, 0.44, M["lz_wheel_dark"], vertices=12, rotation=(math.radians(90), 0, 0), parent=wg)

    # Twin concentric wooden rims & 14 radial spokes + water-scoop buckets (水斗/刮水板)!
    n_spokes = 14
    for r_ring, thick in ((w_r, 0.026), (w_r * 0.72, 0.018)):
        for y_off in (-0.06, 0.06):
            ring_pts = []
            for k in range(25):
                ang = (k / 24.0) * 2.0 * math.pi
                ring_pts.append((math.cos(ang) * r_ring, y_off, w_cz + math.sin(ang) * r_ring))
            tube_curve(f"WW_Rim_{r_ring:.2f}_{y_off:.2f}", ring_pts, thick, M["lz_wheel_wood"], parent=wg, bevel_res=2)

    for si in range(n_spokes):
        ang = (si / n_spokes) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        # Radial wooden spoke
        p_out = (ca * (w_r + 0.06), 0.0, w_cz + sa * (w_r + 0.06))
        tube_curve(f"WW_Spoke_{si}", [(0.0, 0.0, w_cz), p_out], 0.014, M["lz_wheel_wood"], parent=wg, bevel_res=2)
        # Wooden paddle & oblique scoop bucket around outer wheel rim!
        bx, bz = ca * w_r, w_cz + sa * w_r
        box_obj(f"WW_Bucket_{si}", (bx, 0.0, bz), (0.055, 0.17, 0.036), M["lz_wheel_dark"], bevel=0.005, rotation=(0.0, -ang, 0.0), parent=wg)

    # Raised wooden irrigation aqueduct trough (渡槽) carrying Yellow River water from top of wheel!
    box_obj("WW_Trough_Body", (-0.34, 0.14, w_cz + w_r - 0.04), (0.70, 0.11, 0.075), M["lz_wheel_wood"], bevel=0.008, parent=wg)
    box_obj("WW_Trough_Water", (-0.34, 0.14, w_cz + w_r - 0.01), (0.66, 0.065, 0.03), M["lz_yellow_river"], bevel=0.003, parent=wg)
    for tx in (-0.60, -0.22):
        cyl_obj(f"WW_TroughLeg_{tx:.2f}", (tx, 0.14, (w_cz + w_r - 0.08) * 0.5), 0.020, w_cz + w_r - 0.08, M["lz_wheel_dark"], vertices=8, parent=wg)

    return bg


# ---------------------------------------------------------------------------
# Hero Street Building: Zhengning Road Beef Noodle Corner Shop (兰州牛肉面青砖老铺)
# ---------------------------------------------------------------------------
def build_zhengning_noodle_shop(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.06 -> front y = -0.75, back y = +0.31
    # All awnings, dining tables, stools & lanterns strictly inside y >= -1.06 (curb at y = -1.18)!
    ng = make_empty("Hero_Zhengning_BeefNoodle_Shop", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.06
    H_g, H_u = 0.78, 0.86

    # 1. Ground Floor: Northwest Ochre-Brick & Turquoise-Trimmed Beef Noodle Counter
    box_obj("LZ_Ground_Core", (0.0, 0.10, H_g / 2.0), (W - 0.12, D - 0.24, H_g), M["lz_ochre_brick"], bevel=0.018, parent=ng)
    # Glowing steam-filled beef-noodle pulling counter (Mat_Ramen_Shoji & Mat_Konbini_Glass!)
    box_obj("LZ_Counter_WinL", (-0.52, -0.29, 0.40), (0.66, 0.045, 0.52), M["shop_interior"], bevel=0.008, parent=ng)
    box_obj("LZ_Counter_WinR", ( 0.52, -0.29, 0.40), (0.66, 0.045, 0.52), M["podium_glass"], bevel=0.008, parent=ng)
    for wx in (-0.52, 0.52):
        box_obj(f"LZ_MullV_{wx:.2f}", (wx, -0.315, 0.40), (0.022, 0.016, 0.52), M["lz_turquoise"], bevel=0.003, parent=ng)
        box_obj(f"LZ_MullH_{wx:.2f}", (wx, -0.315, 0.44), (0.66, 0.016, 0.020), M["lz_turquoise"], bevel=0.003, parent=ng)
    box_obj("LZ_Door_Frame", (0.0, -0.30, 0.36), (0.32, 0.045, 0.62), M["lz_turquoise"], bevel=0.008, parent=ng)
    box_obj("LZ_Door_Glow",  (0.0, -0.315, 0.40), (0.22, 0.025, 0.46), M["shop_interior"], bevel=0.004, parent=ng)

    # 4 Northwest Brick & Carved Turquoise-Capped Front Arcade Columns
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        box_obj(f"LZ_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), (0.13, 0.13, H_g), M["lz_grey_brick"], bevel=0.012, parent=ng)
        box_obj(f"LZ_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.08), (0.17, 0.17, 0.16), M["lz_pagoda_cream"], bevel=0.010, parent=ng)
        box_obj(f"LZ_PillarCap_{idx}",  (px, -D / 2.0 + 0.08, H_g - 0.05), (0.16, 0.16, 0.06), M["lz_turquoise"], bevel=0.008, parent=ng)

    # Striped Northwest Turquoise & Warm Ochre Awning (outer edge y_world = -0.94 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["lz_turquoise"] if si % 2 == 0 else M["lz_pagoda_cream"]
        box_obj(f"LZ_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.10), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=ng)

    # Outdoor Beef Noodle Tables & Dining Stools (strictly y_local = -0.68 -> y_world = -0.90 >= -1.12!)
    # Topped with authentic Lanzhou Beef Noodle Bowls (一清二白三红四绿!)
    for idx, tx in enumerate((-0.62, 0.44)):
        ty = -D / 2.0 - 0.15
        cyl_obj(f"LZ_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["lz_wheel_wood"], vertices=16, parent=ng)
        cyl_obj(f"LZ_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["lz_wheel_dark"], vertices=10, parent=ng)
        # White porcelain Lanzhou Beef Noodle bowl + red chili oil + green cilantro accent!
        cyl_obj(f"LZ_NoodleBowl_{idx}", (tx, ty, 0.224), 0.036, 0.034, M["lz_bowl_white"], vertices=14, radius2=0.046, parent=ng)
        sphere_obj(f"LZ_ChiliDot_{idx}",    (tx - 0.012, ty, 0.244), (0.016, 0.014, 0.006), M["lz_chili_red"], subdivisions=1, parent=ng)
        sphere_obj(f"LZ_CilantroDot_{idx}", (tx + 0.014, ty + 0.006, 0.244), (0.014, 0.012, 0.006), M["willow_fresh"], subdivisions=1, parent=ng)
        for dx, smat in ((-0.132, M["stool_red"]), (0.132, M["lz_turquoise"])):
            cyl_obj(f"LZ_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=ng)

    # 2. Upper Floor: Northwest Ochre-Brick & Turquoise Carved Wood Gallery
    z_u = H_g + H_u / 2.0
    box_obj("LZ_Upper_Core", (0.0, 0.05, z_u), (W, D - 0.10, H_u), M["lz_ochre_brick"], bevel=0.020, parent=ng)
    box_obj("LZ_Belt_Course", (0.0, 0.02, H_g + 0.025), (W + 0.08, D + 0.04, 0.068), M["lz_pagoda_cream"], bevel=0.012, parent=ng)
    box_obj("LZ_Turq_Frieze", (0.0, -D / 2.0 - 0.005, H_g + H_u - 0.055), (W + 0.04, 0.04, 0.075), M["lz_turquoise"], bevel=0.008, parent=ng)

    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"LZ_UWinFrame_{bi}", (bx, -D / 2.0 + 0.03, z_u + 0.03), (0.44, 0.04, 0.48), M["lz_turquoise"], bevel=0.008, parent=ng)
        box_obj(f"LZ_UWinGlass_{bi}", (bx, -D / 2.0 + 0.015, z_u), (0.34, 0.022, 0.34), wmat, bevel=0.004, parent=ng)
        # Upper clerestory transom glass (uses Mat_Bamboo_Glass!)
        box_obj(f"LZ_UWinTrans_{bi}", (bx, -D / 2.0 + 0.014, z_u + 0.21), (0.34, 0.020, 0.075), M["bamboo_glass"], bevel=0.003, parent=ng)
        # Carved wooden veranda railing
        box_obj(f"LZ_BalcTop_{bi}", (bx, -D / 2.0 - 0.02, H_g + 0.24), (0.50, 0.030, 0.030), M["lz_turquoise"], bevel=0.006, parent=ng)
        for ri in range(5):
            rx = bx - 0.20 + ri * 0.10
            cyl_obj(f"LZ_BalcBar_{bi}_{ri}", (rx, -D / 2.0 - 0.02, H_g + 0.13), 0.010, 0.19, M["lz_wheel_wood"], vertices=6, parent=ng)

    # Right Side Elevation (facing Road B): Turquoise-framed lit window & ground showcase
    box_obj("LZ_SideWin_Frame", (W / 2.0 + 0.010, 0.05, z_u + 0.04), (0.036, 0.42, 0.46), M["lz_turquoise"], bevel=0.008, parent=ng)
    box_obj("LZ_SideWin_Glass", (W / 2.0 + 0.020, 0.05, z_u + 0.04), (0.022, 0.32, 0.36), M["window_lit_warm"], bevel=0.004, parent=ng)
    box_obj("LZ_SideWin_G",     (W / 2.0 - 0.04, 0.10, 0.40), (0.04, 0.40, 0.44), M["podium_glass"], bevel=0.008, parent=ng)

    # 3. Northwest Pitched Slate-Grey Tile Roof with Turquoise Glazed Ridge & Gilded End-Caps
    z_r = H_g + H_u
    box_obj("LZ_Roof_Front", (0.0, -0.27, z_r + 0.16), (W + 0.18, 0.66, 0.064), M["lz_roof_tile"], bevel=0.012, rotation=(math.radians(23), 0, 0), parent=ng)
    box_obj("LZ_Roof_Back",  (0.0,  0.27, z_r + 0.16), (W + 0.18, 0.66, 0.064), M["lz_roof_tile"], bevel=0.012, rotation=(math.radians(-23), 0, 0), parent=ng)
    # Recessed stepped attic core tucked cleanly beneath the pitched roof tiles!
    box_obj("LZ_Roof_CoreL", (0.0,  0.00, z_r + 0.06), (W - 0.06, D - 0.24, 0.13), M["lz_ochre_brick"], bevel=0.008, parent=ng)
    box_obj("LZ_Roof_CoreU", (0.0,  0.00, z_r + 0.17), (W - 0.06, 0.44, 0.12), M["lz_ochre_brick"], bevel=0.008, parent=ng)
    box_obj("LZ_Roof_Ridge", (0.0,  0.00, z_r + 0.30), (W + 0.20, 0.085, 0.072), M["lz_turquoise"], bevel=0.012, parent=ng)
    for side in (-1.0, 1.0):
        box_obj(f"LZ_GableEndL_{side:.0f}", (side * (W / 2.0 + 0.01), 0.0, z_r + 0.09), (0.08, D + 0.02, 0.18), M["lz_grey_brick"], bevel=0.010, parent=ng)
        box_obj(f"LZ_GableEndU_{side:.0f}", (side * (W / 2.0 + 0.01), 0.0, z_r + 0.22), (0.08, 0.54, 0.16), M["lz_grey_brick"], bevel=0.010, parent=ng)
        box_obj(f"LZ_RidgeCap_{side:.0f}",  (side * (W / 2.0 + 0.09), 0.0, z_r + 0.35), (0.055, 0.065, 0.085), M["lz_gold"], bevel=0.008, parent=ng)

    # 4. Crisp Chinese Signboards (ALL via sign_box — non-mirrored!)
    # (a) Main Fascia: 牛肉面
    sign_box("Sign_LZ_Main", (0.0, -D / 2.0 - 0.06, H_g + 0.05), (1.16, 0.07, 0.33), M["lz_main_sign"], M["lz_gold"], face_axis="y", parent=ng)
    # (b) Left Projecting Vertical: 中山桥
    sign_box("Sign_LZ_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.44), (0.27, 0.08, 0.70), M["lz_vert_sign"], M["lz_wheel_dark"], face_axis="y", parent=ng)
    for bz in (H_g + 0.24, H_g + 0.64):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=ng)
    # (c) Right Side Street Plaque facing Road B: 金城
    sign_box("Sign_LZ_Side", (W / 2.0 + 0.048, 0.12, H_g + 0.04), (0.07, 0.62, 0.26), M["lz_side_sign"], M["lz_gold"], face_axis="x", parent=ng)

    # 5. Complete 360° Back Courtyard Elevation
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"LZ_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=ng)
        box_obj(f"LZ_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.36, 0.055, 0.034), M["lz_pagoda_cream"], bevel=0.006, parent=ng)
    box_obj("LZ_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.042, 0.60), M["lz_turquoise"], bevel=0.008, parent=ng)
    box_obj("LZ_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.030, 0.64), M["lz_pagoda_cream"], bevel=0.006, parent=ng)
    sign_box("Sign_LZ_Back", (0.28, D / 2.0 + 0.06, 0.80), (0.64, 0.065, 0.25), M["lz_back_sign"], M["lz_gold"], face_axis="y", parent=ng)
    for idx, ax in enumerate((-0.68, 0.68)):
        box_obj(f"LZ_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=ng)
        cyl_obj(f"LZ_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=ng)

    # 6. Four Swaying Crimson Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.06!
    for i, lx in enumerate((-0.80, -0.27, 0.27, 0.80)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.13, H_g - 0.08), parent=ng)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["lz_gold"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["lz_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["lz_gold"], vertices=10, parent=lg)

    return ng


# ---------------------------------------------------------------------------
# Lanzhou Street DNA: Steel-Truss & Ochre Shelter (LEFT), '金城' Totem & Poplar/Willow Trees
# ---------------------------------------------------------------------------
def build_lanzhou_street_features(root, M):
    fg = make_empty("Lanzhou_Street_Features", parent=root)

    # 1. Riveted Steel-Truss & Ochre-Brick Bus Shelter on LEFT sidewalk (-2.25, -3.25) — clear of Greenbelt & Ped_0/Ped_1!
    shg = make_empty("Lanzhou_Truss_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.12, 0.48, 0.04), M["lz_pagoda_cream"], bevel=0.01, parent=shg)
    # Ochre-brick knee piers + dark-steel truss columns echoing Zhongshan Bridge!
    for px in (-0.48, 0.48):
        box_obj(f"Shelter_PierBot_{px:.2f}", (px, -0.16, 0.16), (0.09, 0.09, 0.28), M["lz_ochre_brick"], bevel=0.008, parent=shg)
        cyl_obj(f"Shelter_SteelPost_{px:.2f}", (px, -0.16, 0.58), 0.026, 0.62, M["lz_bridge_steel"], vertices=10, parent=shg)
    # Arched dark-steel truss canopy roof
    box_obj("Shelter_Canopy", (0.0, -0.02, 0.89), (1.26, 0.52, 0.048), M["lz_bridge_steel"], bevel=0.012, parent=shg)
    # Mini truss crown arch echoing Zhongshan Bridge
    arch_pts = [(-0.56, 0.20, 0.91), (-0.28, 0.20, 1.02), (0.0, 0.20, 1.06), (0.28, 0.20, 1.02), (0.56, 0.20, 0.91)]
    tube_curve("Shelter_TrussArch", arch_pts, 0.018, M["lz_bridge_steel"], parent=shg, bevel_res=2)
    box_obj("Shelter_SkyTrim", (0.0, 0.23, 0.89), (1.24, 0.03, 0.042), M["metro_sky"], bevel=0.006, parent=shg)
    # Illuminated Transit Map Box
    box_obj("Shelter_BackFrame",   (0.0, -0.18, 0.45), (0.88, 0.065, 0.54), M["lz_ochre_brick"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.142, 0.46), (0.78, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.218, 0.46), (0.78, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat",   (0.0,  0.04, 0.17), (0.78, 0.16, 0.036), M["lz_wheel_wood"], bevel=0.008, parent=shg)
    for lx in (-0.28, 0.28):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.13, 0.15), M["lz_bridge_steel"], bevel=0.005, parent=shg)

    # 2. Lanzhou Metro Sky-Blue '金城' Emblem Totem at (-2.12, -0.94)
    mg = make_empty("Lanzhou_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metro_sky"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.35, 0.08, 0.35), M["metro_logo"], M["lz_gold"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["lz_pagoda_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["metro_sky"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Golden Northwest Desert Poplar (胡杨/国槐) & Yellow River Weeping Willow Trees
    poplar_mats = [M["poplar_gold"], M["poplar_amber"], M["poplar_sun"]]
    willow_mats = [M["willow_fresh"], M["willow_mid"]]
    build_tree_generic("Tree_LZ_Poplar_Left",  (-3.28, -0.18, 0.0), 0.96, M["tree_bark"], poplar_mats, M, fg, seed=9311, style="round")
    build_tree_generic("Tree_LZ_Willow_Right", ( 3.46,  1.28, 0.0), 0.94, M["tree_bark"], willow_mats, M, fg, seed=9312, style="willow")
    build_tree_generic("Tree_LZ_Poplar_Front", ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], poplar_mats, M, fg, seed=9313, style="round")
    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_lanzhou_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_lanzhou_textures()
    M = create_lanzhou_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=931, bush_accent_mat=M["poplar_gold"])
    build_white_pagoda_mountain(root, M)
    build_zhongshan_bridge_and_waterwheel(root, M)
    build_zhengning_noodle_shop(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["metro_sky"],
        portal_accent_mat=M["metro_sky"],
        flower_mats=[M["poplar_gold"], M["poplar_amber"], M["lz_chili_red"]],
        seed=932,
    )
    build_lanzhou_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["lz_bridge_steel"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Lanzhou Vehicles:
    #   - Signature Sky-Blue & Yellow Lanzhou Taxi (兰州蓝黄出租车)
    #   - Warm Amber Yellow-River Shuttle (黄河暖橙观光小巴)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["taxi_sky"],      M["taxi_yellow"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["shuttle_amber"], M["car_white"],   M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.22, 2.05, 5.95), loc2=(1.60, 2.55, 4.65))

    setup_studio_and_export(
        root,
        city_slug="lanzhou",
        opts=opts,
        sky_top="#6caae6",
        sky_mid="#d0e5f6",
        sky_bot="#f7efe0",
        ortho_scale=13.5,
        target_z=1.76,
    )


if __name__ == "__main__":
    build_lanzhou_diorama()
