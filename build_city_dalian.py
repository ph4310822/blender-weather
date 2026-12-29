"""Dalian (大连) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Dalian Eton / Xinghai Bay Twin-Spire Tower & Xinghai Bay Suspension Bridge Pylon
                (星海湾跨海大桥主塔与星海地标) — gleaming ocean-blue & white twin-spire landmark tower
                (z = 0..5.35) + soaring white harbor suspension bridge pylon & parabolic cables over a
                shimmering turquoise Bohai sea strip (Mat_PA_Glass, Mat_CBD_LED_Cyan, Mat_CBD_LED_Gold)
  - Back-Right: Dalian International Conference Center (大连国际会议中心贝壳海浪馆) — sculptural
                futuristic silvery-white ocean-wave cantilevered shell pavilion (z = 0..3.16, y_max <= 2.38)
                with sweeping curved louvered fins & glowing cyan glass atrium (Mat_Bamboo_Glass)
  - Front-Ctr:  Zhongshan Square European Heritage Seafood & Cafe Corner (中山广场俄日风情海鲜铺) —
                cream sandstone & terracotta-red steep-roofed European port corner building with oxidized-copper
                corner cupola dome, navy-striped awning (y >= -1.12), outdoor seafood bistro tables & stools,
                crisp Chinese signs (大连海鲜 / 星海湾 / 201路 / 海胆焖子 / 中山广场), 360° back facade &
                4 swaying brass-capped harbor lanterns (Anim_Lantern_0..3)
  - Elevated:   Iconic Dalian Route 201 Century-Old Wood-and-Maroon Vintage Tram livery on the elevated train
                (mahogany brown + cream + brass gold stripe + clerestory roof!) + white locust viaduct planters
  - Street:     Maritime-blue '大连' metro totem, coastal blue-glass bus shelter on RIGHT sidewalk (3.44, 1.08),
                blooming Dalian Locust Trees (大连市树槐树) with creamy-white blossoms, ocean-blue & white
                Dalian taxi (Anim_Car_Taxi) & vintage wood-panel harbor shuttle (Anim_Car_KeiVan)

Outputs:
  models/dalian.blend, models/dalian.glb, models/dalian_preview.png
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
# Procedural Textures & Crisp Native CoreText Dalian Signage
# ---------------------------------------------------------------------------
def generate_dalian_textures():
    textures = generate_common_textures(seed=411, sidewalk_tint=(0.81, 0.82, 0.85))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 大连海鲜
    textures["dl_main_sign"] = make_cjk_sign_image(
        "Tex_DL_Main_Sign",
        "大连海鲜",
        bg_hex="#0c345e",
        fg_hex="#ffe285",
        border_hex="#3bc2e8",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 星海湾
    textures["dl_vert_sign"] = make_cjk_sign_image(
        "Tex_DL_Vert_Sign",
        "星海湾",
        bg_hex="#1069b5",
        fg_hex="#ffffff",
        border_hex="#7ce8ff",
        width=192,
        height=480,
        vertical=True,
        font_style="sans",
    )
    # 3. Upper Right Projecting Sign (Mat_Neon_Cyan): 201路
    textures["dl_tram_sign"] = make_cjk_sign_image(
        "Tex_DL_Tram_Sign",
        "201路",
        bg_hex="#6e1e1c",
        fg_hex="#ffe496",
        border_hex="#e6b042",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 海胆焖子
    textures["dl_side_sign"] = make_cjk_sign_image(
        "Tex_DL_Side_Sign",
        "海胆焖子",
        bg_hex="#9c2c24",
        fg_hex="#fff4d6",
        border_hex="#f2bc52",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 中山广场
    textures["dl_back_sign"] = make_cjk_sign_image(
        "Tex_DL_Back_Sign",
        "中山广场",
        bg_hex="#183d63",
        fg_hex="#f7e6b2",
        border_hex="#6cd0eb",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Maritime-Blue Dalian Metro Emblem Totem (Mat_Metro_Logo): 大连
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_DL_Metro",
        "大连",
        bg_hex="#0e6eb8",
        fg_hex="#ffffff",
        border_hex="#7de4ff",
    )
    return textures


def create_dalian_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#ba865c", soil_dark_hex="#564e4d", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Refine contract glass & train body in-place (remove old datablocks first to avoid .001 suffixes!)
    for k in ("pa_glass", "bamboo_glass", "pa_steel", "train_body", "train_roof"):
        if k in M and M[k] is not None:
            bpy.data.materials.remove(M[k], do_unlink=True)

    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#1b6aa8"),
        roughness=0.12,
        metallic=0.25,
        specular=0.84,
        coat=0.60,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#1c839e"),
        roughness=0.12,
        metallic=0.22,
        specular=0.84,
        coat=0.58,
    )
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#f0f4f9"),
        roughness=0.24,
        metallic=0.58,
        specular=0.72,
    )
    # Route 201 Century-Old Tram upper cream body + antique mahogany wood lower paneling!
    M["train_body"] = make_mat("Mat_Train_Body", hex_col("#f5ebd4"), roughness=0.30, metallic=0.10, coat=0.40)
    M["train_roof"] = make_mat("Mat_Train_Roof", hex_col("#54201b"), roughness=0.42, metallic=0.18)

    M.update({
        # Bohai Sea & Xinghai Harbor
        "bohai_sea": make_mat("Mat_DL_Bohai_Sea", hex_col("#189db8"), roughness=0.10, metallic=0.12, specular=0.86, coat=0.70),
        "bohai_foam": make_mat("Mat_DL_Bohai_Foam", hex_col("#c8f2fa"), roughness=0.35),
        "dalian_blue": make_mat("Mat_DL_Ocean_Blue", hex_col("#1274c4"), roughness=0.24, metallic=0.22, coat=0.52),
        "dalian_cyan": make_mat("Mat_DL_Cyan_Accent", hex_col("#3cc7e8"), roughness=0.26, coat=0.42),
        "shell_silver": make_mat("Mat_DL_Shell_Silver", hex_col("#e9eef5"), roughness=0.26, metallic=0.48, specular=0.68, coat=0.35),
        "shell_rib": make_mat("Mat_DL_Shell_Rib", hex_col("#cad4e0"), roughness=0.32, metallic=0.52),

        # Zhongshan Square Russian/European Heritage Palette
        "euro_sandstone": make_mat("Mat_DL_Sandstone", hex_col("#efe2c6"), roughness=0.60, specular=0.22),
        "euro_sandstone_warm": make_mat("Mat_DL_Sandstone_Warm", hex_col("#dcc49d"), roughness=0.64),
        "euro_terracotta": make_mat("Mat_DL_Terracotta", hex_col("#be4430"), roughness=0.54, specular=0.24),
        "euro_copper": make_mat("Mat_DL_Copper_Dome", hex_col("#34947a"), roughness=0.36, metallic=0.38, specular=0.52),
        "euro_navy": make_mat("Mat_DL_Navy", hex_col("#163963"), roughness=0.46),
        "euro_brass": make_mat("Mat_DL_Brass", hex_col("#cfa03c"), roughness=0.28, metallic=0.72),
        "euro_stone_base": make_mat("Mat_DL_Stone_Base", hex_col("#a6a8ad"), roughness=0.68),

        # Route 201 Vintage Tram & Dalian Vehicles
        "tram201_mahogany": make_mat("Mat_DL_Tram_Mahogany", hex_col("#6e221b"), roughness=0.30, metallic=0.14, coat=0.54),
        "tram201_gold": make_mat("Mat_DL_Tram_Gold", hex_col("#e0ae3e"), roughness=0.26, metallic=0.58, coat=0.42),
        "dl_taxi_blue": make_mat("Mat_DL_Taxi_Blue", hex_col("#1478cc"), roughness=0.22, coat=0.58),
        "dl_shuttle_wood": make_mat("Mat_DL_Shuttle_Wood", hex_col("#7d3822"), roughness=0.34, coat=0.46),
        "dl_shuttle_cream": make_mat("Mat_DL_Shuttle_Cream", hex_col("#f5ebd4"), roughness=0.26, coat=0.48),

        # Coastal Glass Shelter & Seafood Bistro Accents
        "coastal_glass": make_mat("Mat_DL_Coastal_Glass", hex_col("#4cb6d9"), roughness=0.14, metallic=0.16, specular=0.80, coat=0.56),
        "seafood_urchin": make_mat("Mat_DL_Urchin_Gold", hex_col("#f29d2c"), roughness=0.44),

        # Locust Tree Blossoms (大连槐花 — snow white & soft cream)
        "locust_white": make_mat("Mat_DL_Locust_White", hex_col("#fafbf7"), roughness=0.48),
        "locust_cream": make_mat("Mat_DL_Locust_Cream", hex_col("#f2ebd0"), roughness=0.50),

        # Signage (exact WebGL emissive contract names!)
        "dl_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#0c345e"), roughness=0.24, emission_strength=em_sign, image=textures["dl_main_sign"], image_emission=True),
        "dl_vert_sign": make_mat("Mat_PA_Sign", hex_col("#1069b5"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["dl_vert_sign"], image_emission=True),
        "dl_tram_sign": make_mat("Mat_Neon_Cyan", hex_col("#6e1e1c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["dl_tram_sign"], image_emission=True),
        "dl_side_sign": make_mat("Mat_Neon_Pink", hex_col("#9c2c24"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["dl_side_sign"], image_emission=True),
        "dl_back_sign": make_mat("Mat_Neon_Purple", hex_col("#183d63"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["dl_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#0e6eb8"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Dalian Eton / Xinghai Bay Tower & Suspension Bridge Pylon
# ---------------------------------------------------------------------------
def build_xinghai_tower_and_bridge(root, M):
    # Centered at (-2.38, 1.04, 0.0): footprint x in [-3.42, -1.30], y in [0.10, 2.02] (clear of viaduct y=2.63!)
    bg = make_empty("Landmark_Xinghai_Bay", location=(-2.38, 1.04, 0.0), parent=root)

    # 1. Shimmering Turquoise Bohai Sea Strip & Coastal Granite Embankment (prominent on open front-left!)
    box_obj("XH_Seawall_Base", (-0.08, -0.06, 0.055), (2.16, 1.98, 0.11), M["euro_stone_base"], bevel=0.018, parent=bg)
    box_obj("XH_Bohai_Sea",    (-0.12, -0.44, 0.095), (1.92, 1.04, 0.048), M["bohai_sea"], bevel=0.008, parent=bg)
    # Delicate Bohai sea white wave ripples
    for wi, (wx, wy, wl) in enumerate(((-0.75, -0.68, 0.44), (-0.12, -0.52, 0.40), (-0.42, -0.28, 0.46), (0.34, -0.66, 0.34))):
        box_obj(f"XH_Wave_{wi}", (wx, wy, 0.122), (wl, 0.028, 0.010), M["bohai_foam"], bevel=0.004, parent=bg)
    # Stone seawall promenade edge bollards
    for bi, bx in enumerate((-0.98, -0.54, -0.10, 0.34, 0.78)):
        cyl_obj(f"XH_SeawallPost_{bi}", (bx, -0.98, 0.155), 0.022, 0.11, M["pa_steel"], vertices=8, parent=bg)

    # 2. Gleaming Ocean-Blue & White Dalian Eton Twin-Spire Landmark Tower (back-right of pier so bridge shines in front-left!)
    tx, ty = 0.04, 0.34
    # Modern Coastal Podium
    box_obj("Eton_Podium",     (tx, ty, 0.32), (1.30, 1.18, 0.44), M["euro_stone_base"], bevel=0.020, parent=bg)
    box_obj("Eton_PodiumCap",  (tx, ty, 0.56), (1.34, 1.22, 0.06), M["pa_steel"], bevel=0.012, parent=bg)
    for tag, loc, dims in (
        ("F", (tx, ty - 0.595, 0.32), (0.86, 0.03, 0.28)),
        ("R", (tx + 0.655, ty, 0.32), (0.03, 0.78, 0.28)),
        ("B", (tx, ty + 0.595, 0.32), (0.86, 0.03, 0.28)),
        ("L", (tx - 0.655, ty, 0.32), (0.03, 0.78, 0.28)),
    ):
        box_obj(f"Eton_Lobby_{tag}", loc, dims, M["podium_glass"], bevel=0.006, parent=bg)

    # Main Sculptural Tapered Ocean-Blue Glass Shaft (3 sleek setback tiers -> z = 0.58..4.52)
    tiers = [
        ("T1", 0.58, 2.24, 1.06, 0.94),
        ("T2", 2.24, 3.68, 0.92, 0.82),
        ("T3", 3.68, 4.52, 0.78, 0.70),
    ]
    for tname, z0, z1, tw, td in tiers:
        zc = 0.5 * (z0 + z1)
        th = z1 - z0
        box_obj(f"Eton_Core_{tname}", (tx, ty, zc), (tw, td, th), M["pa_glass"], bevel=0.024, parent=bg)
        # Crisp white coastal vertical steel fins along all 4 faces
        for fx in (-tw * 0.48, -tw * 0.18, tw * 0.18, tw * 0.48):
            box_obj(f"Eton_FinF_{tname}_{fx:.2f}", (tx + fx, ty - td * 0.505, zc), (0.036, 0.044, th + 0.02), M["pa_steel"], bevel=0.008, parent=bg)
            box_obj(f"Eton_FinB_{tname}_{fx:.2f}", (tx + fx, ty + td * 0.505, zc), (0.036, 0.044, th + 0.02), M["pa_steel"], bevel=0.008, parent=bg)
        for fy in (-td * 0.48, 0.0, td * 0.48):
            box_obj(f"Eton_FinR_{tname}_{fy:.2f}", (tx + tw * 0.505, ty + fy, zc), (0.044, 0.036, th + 0.02), M["pa_steel"], bevel=0.008, parent=bg)
            box_obj(f"Eton_FinL_{tname}_{fy:.2f}", (tx - tw * 0.505, ty + fy, zc), (0.044, 0.036, th + 0.02), M["pa_steel"], bevel=0.008, parent=bg)
        # Setback sky-terrace rim collar + glowing cyan LED accent band!
        box_obj(f"Eton_Collar_{tname}", (tx, ty, z1 + 0.015), (tw + 0.07, td + 0.07, 0.048), M["pa_steel"], bevel=0.010, parent=bg)
        box_obj(f"Eton_LED_{tname}",    (tx, ty, z1 + 0.046), (tw + 0.04, td + 0.04, 0.022), M["cbd_led_cyan"], bevel=0.004, parent=bg)

    # Luminous Office Window Bands on all 4 sides
    rng = random.Random(4110)
    for t_idx, (_, z0, z1, tw, td) in enumerate(tiers):
        zc = z0 + 0.18
        row_i = 0
        while zc < z1 - 0.10:
            for seg_i, offs in enumerate((-tw * 0.32, 0.0, tw * 0.32)):
                if rng.random() < 0.62:
                    wmat = M["window_lit_warm"] if (row_i + seg_i) % 2 == 0 else M["window_lit_soft"]
                    box_obj(f"Eton_WinF_{t_idx}_{row_i}_{seg_i}", (tx + offs, ty - td * 0.503, zc), (0.16, 0.012, 0.068), wmat, bevel=0.002, parent=bg)
                    box_obj(f"Eton_WinB_{t_idx}_{row_i}_{seg_i}", (tx + offs, ty + td * 0.503, zc), (0.16, 0.012, 0.068), wmat, bevel=0.002, parent=bg)
            for seg_i, offs in enumerate((-td * 0.24, td * 0.24)):
                if rng.random() < 0.62:
                    wmat = M["window_lit_soft"] if (row_i + seg_i) % 2 == 0 else M["window_lit_warm"]
                    box_obj(f"Eton_WinR_{t_idx}_{row_i}_{seg_i}", (tx + tw * 0.503, ty + offs, zc), (0.012, 0.18, 0.068), wmat, bevel=0.002, parent=bg)
                    box_obj(f"Eton_WinL_{t_idx}_{row_i}_{seg_i}", (tx - tw * 0.503, ty + offs, zc), (0.012, 0.18, 0.068), wmat, bevel=0.002, parent=bg)
            zc += 0.22
            row_i += 1

    # Twin Soaring Sail-Crowned Spires at Summit (z = 4.52..5.35) + Vertical Bohai Light-Show LED Spines!
    box_obj("Eton_Crown_Core", (tx, ty, 4.74), (0.58, 0.50, 0.38), M["pa_glass"], bevel=0.018, parent=bg)
    box_obj("Eton_Crown_Ring", (tx, ty, 4.94), (0.64, 0.56, 0.055), M["bamboo_crown"], bevel=0.010, parent=bg)
    for si, sx in enumerate((-0.24, 0.24)):
        # Sculpted tapered twin white-steel pinnacle fins + slender radio spires
        cyl_obj(f"Eton_SpireBase_{si}", (tx + sx, ty, 4.98), 0.065, 0.32, M["pa_steel"], vertices=8, radius2=0.026, parent=bg)
        cyl_obj(f"Eton_SpireTip_{si}",  (tx + sx, ty, 5.22), 0.024, 0.28, M["pa_steel"], vertices=8, radius2=0.007, parent=bg)
        sphere_obj(f"Eton_Beacon_{si}", (tx + sx, ty, 5.37), 0.028, M["cbd_led_cyan"] if si == 0 else M["cbd_led_gold"], subdivisions=2, parent=bg)

    # Vertical Dynamic LED Light-Show Spines along all 4 outer corner arrises
    for ci, (cx, cy, lmat) in enumerate((
        (tx + 0.49, ty - 0.43, M["cbd_led_cyan"]),
        (tx - 0.49, ty - 0.43, M["cbd_led_gold"]),
        (tx + 0.49, ty + 0.43, M["cbd_led_magenta"]),
        (tx - 0.49, ty + 0.43, M["cbd_led_cyan"]),
    )):
        tube_curve(f"Eton_VertLED_{ci}", [(cx, cy, 0.62), (cx * 0.88 + tx * 0.12, cy * 0.88 + ty * 0.12, 4.52)], 0.017, lmat, parent=bg, bevel_res=3)

    # 3. Iconic Xinghai Bay Cross-Sea Suspension Bridge Pylon & Sweeping White Cables over Bohai Sea Strip!
    # Placed prominently in the open front-left harbor corridor so the pylon, cables & turquoise sea read 100% unobstructed!
    by = -0.56
    deck_z = 0.62
    pylon_x = -0.52  # Proudly visible in the open harbor gap between the left locust tree & Zhongshan Square!
    pylon_h = 2.95

    # Double-deck miniature steel truss bridge span above the turquoise Bohai sea
    box_obj("XHB_Deck_Lower",  (-0.12, by, deck_z - 0.06), (1.92, 0.26, 0.048), M["pa_steel_dark"], bevel=0.008, parent=bg)
    box_obj("XHB_Deck_Upper",  (-0.12, by, deck_z + 0.05), (1.92, 0.28, 0.042), M["pa_steel"], bevel=0.008, parent=bg)
    box_obj("XHB_Deck_LED",    (-0.12, by - 0.145, deck_z), (1.90, 0.016, 0.022), M["cbd_led_cyan"], bevel=0.003, parent=bg)
    box_obj("XHB_Deck_LEDB",   (-0.12, by + 0.145, deck_z), (1.90, 0.016, 0.022), M["cbd_led_gold"], bevel=0.003, parent=bg)
    # Bridge end anchorage blocks on seawall
    for ax_i, ax in enumerate((-1.04, 0.80)):
        box_obj(f"XHB_Anchor_{ax_i}", (ax, by, 0.36), (0.20, 0.34, 0.56), M["euro_stone_base"], bevel=0.014, parent=bg)

    # Iconic White Twin-Leg Xinghai Bay Suspension Pylon (with portal cross-beams & diamond crown!)
    for leg_i, dy in enumerate((-0.18, 0.18)):
        p_pts = [(pylon_x, by + dy * 1.18, 0.10), (pylon_x, by + dy * 1.02, 1.48), (pylon_x, by + dy * 0.86, pylon_h)]
        tube_curve(f"XHB_PylonLeg_{leg_i}", p_pts, 0.046, M["pa_steel"], parent=bg, bevel_res=4)
        sphere_obj(f"XHB_PylonCap_{leg_i}", (pylon_x, by + dy * 0.86, pylon_h + 0.04), 0.048, M["cbd_led_cyan"], subdivisions=2, parent=bg)
    for cb_i, cbz in enumerate((0.46, 1.44, 2.15, 2.78)):
        box_obj(f"XHB_CrossBeam_{cb_i}", (pylon_x, by, cbz), (0.072, 0.38, 0.074), M["pa_steel"], bevel=0.012, parent=bg)
    # Glowing accent crossbar
    box_obj("XHB_CrossLED", (pylon_x, by, 2.78), (0.086, 0.34, 0.028), M["cbd_led_gold"], bevel=0.004, parent=bg)

    # Sweeping Parabolic Main Suspension Cables (Left & Right spans) + Vertical Suspender Hangers!
    def cable_z(x, x0, z0, x1, z1):
        # Smooth catenary/parabola dipping gently down from pylon saddle to anchorage
        t = (x - x0) / (x1 - x0)
        return z0 + (z1 - z0) * (t ** 1.45)

    for side_i, dy in enumerate((-0.15, 0.15)):
        # Left span: pylon_x (-0.52) -> left anchor (-1.02)
        pts_l = []
        for k in range(9):
            u = k / 8.0
            cx = pylon_x + (-1.02 - pylon_x) * u
            cz = cable_z(cx, pylon_x, pylon_h - 0.04, -1.02, deck_z + 0.06)
            pts_l.append((cx, by + dy, cz))
        tube_curve(f"XHB_CableL_{side_i}", pts_l, 0.019, M["pa_steel"], parent=bg, bevel_res=3)

        # Right span: pylon_x (-0.52) -> right anchor (+0.78)
        pts_r = []
        for k in range(13):
            u = k / 12.0
            cx = pylon_x + (0.78 - pylon_x) * u
            cz = cable_z(cx, pylon_x, pylon_h - 0.04, 0.78, deck_z + 0.06)
            pts_r.append((cx, by + dy, cz))
        tube_curve(f"XHB_CableR_{side_i}", pts_r, 0.019, M["pa_steel"], parent=bg, bevel_res=3)

        # Crisp vertical suspender ropes dropping to bridge deck
        for hx in (-0.86, -0.70, -0.30, -0.10, 0.10, 0.30, 0.50):
            if hx < pylon_x:
                hz = cable_z(hx, pylon_x, pylon_h - 0.04, -1.02, deck_z + 0.06)
            else:
                hz = cable_z(hx, pylon_x, pylon_h - 0.04, 0.78, deck_z + 0.06)
            h_len = max(0.08, hz - (deck_z + 0.04))
            cyl_obj(f"XHB_Hanger_{side_i}_{hx:.2f}", (hx, by + dy, deck_z + 0.04 + h_len * 0.5), 0.008, h_len, M["pa_steel"], vertices=6, parent=bg)

    return bg


# ---------------------------------------------------------------------------
# Landmark #2: Dalian International Conference Center (大连国际会议中心贝壳海浪馆)
# ---------------------------------------------------------------------------
def build_dalian_conference_center(root, M):
    # Centered at (0.30, 1.54, 0.0), footprint 1.66 x 1.54 -> y_max = 1.54 + 0.77 = 2.31 <= 2.42 (clean clearance!)
    cg = make_empty("Landmark_Dalian_ConfCenter", location=(0.30, 1.54, 0.0), parent=root)

    # 1. Terraced Coastal Granite Promenade & Turquoise Reflecting Pool
    box_obj("DCC_Plaza_Base", (0.0, 0.0, 0.06), (1.66, 1.54, 0.12), M["euro_stone_base"], bevel=0.020, parent=cg)
    box_obj("DCC_Pool_Rim",   (0.0, 0.0, 0.12), (1.50, 1.38, 0.04), M["pa_steel"], bevel=0.010, parent=cg)
    box_obj("DCC_Pool_Water", (0.0, 0.0, 0.135), (1.38, 1.26, 0.024), M["bohai_sea"], bevel=0.004, parent=cg)
    # Grand front coastal entrance steps
    for si in range(3):
        box_obj(f"DCC_Step_{si}", (0.0, -0.76 + si * 0.06, 0.04 + si * 0.045), (0.64 - si * 0.06, 0.12, 0.045), M["pa_steel"], bevel=0.006, parent=cg)

    # 2. Sculptural Elevated Support Piers & Glowing Ocean-Atrium Pedestal (z = 0.14..0.88)
    box_obj("DCC_Atrium_Core", (0.0, 0.04, 0.52), (1.10, 0.94, 0.74), M["bamboo_glass"], bevel=0.045, parent=cg)
    # Warm glowing grand theater lobby windows wrapping around the base atrium
    for tag, loc, dims in (
        ("F", (0.0, -0.435, 0.46), (0.78, 0.03, 0.34)),
        ("R", ( 0.555, 0.04, 0.46), (0.03, 0.64, 0.34)),
        ("B", (0.0,  0.515, 0.46), (0.78, 0.03, 0.34)),
        ("L", (-0.555, 0.04, 0.46), (0.03, 0.64, 0.34)),
    ):
        box_obj(f"DCC_LobbyGlow_{tag}", loc, dims, M["window_lit_warm"], bevel=0.006, parent=cg)
    # Angled V-shaped white sculptural support columns lifting the cantilevered shell above the pool!
    for ci, (px, py, tx, ty) in enumerate((
        (-0.56, -0.46, -0.64, -0.52), ( 0.56, -0.46,  0.64, -0.52),
        (-0.56,  0.52, -0.64,  0.56), ( 0.56,  0.52,  0.64,  0.56),
        ( 0.00, -0.52,  0.00, -0.58), ( 0.00,  0.56,  0.00,  0.60),
    )):
        tube_curve(f"DCC_Pier_{ci}", [(px, py, 0.14), (tx, ty, 0.92)], 0.048, M["shell_silver"], parent=cg, bevel_res=4)

    # 3. Iconic Coop Himmelb(l)au Cantilevered Ocean-Wave Shell Pavilion (z = 0.85..2.92)!
    # Sleek wide cantilevered hull with sweeping horizontal louvered shell fins & glowing cyan ocean-atrium belly!
    sphere_obj("DCC_Glass_ShellCore", (0.0, 0.02, 1.58), (0.76, 0.62, 0.64), M["bamboo_glass"], subdivisions=3, parent=cg)
    box_obj("DCC_Mid_Deck",           (0.0, 0.02, 0.94), (1.50, 1.28, 0.14), M["shell_silver"], bevel=0.040, parent=cg)

    # 7 Sweeping Sculptural Horizontal-Flaring Wave-Shell Cantilevered Gill Fins wrapping the pavilion!
    for fi in range(7):
        u = fi / 6.0  # 0.0 (bottom cantilever) .. 1.0 (top wave crest)
        fz = 1.04 + u * 1.46
        # Dramatic cantilevered ocean-wave profile: flares widest in the middle belly, sweeps into a wave crest on top!
        rx = 0.84 - 0.24 * ((u - 0.38) ** 2) * 2.2
        ry = 0.66 - 0.22 * ((u - 0.35) ** 2) * 2.2
        shift_x = 0.08 * math.sin(u * math.pi)
        ring_pts = []
        for k in range(25):
            ang = (k / 24.0) * 2.0 * math.pi
            # Organic asymmetrical shell/wave undulation along perimeter
            wave_z = 0.11 * math.sin(ang * 2.0 + u * 1.8) + 0.06 * math.cos(ang - 0.6)
            px = shift_x + math.cos(ang) * rx
            py = math.sin(ang) * ry
            ring_pts.append((px, py, fz + wave_z))
        fmat = M["shell_silver"] if fi % 2 == 0 else M["shell_rib"]
        tube_curve(f"DCC_WaveLouver_{fi}", ring_pts, 0.052 - 0.008 * u, fmat, parent=cg, bevel_res=4)
        # Luminous cyan LED wave underline tucked beneath alternate cantilevered fins!
        if fi in (1, 3, 5):
            led_pts = [(p[0] * 0.96, p[1] * 0.96, p[2] - 0.048) for p in ring_pts]
            tube_curve(f"DCC_WaveLED_{fi}", led_pts, 0.015, M["cbd_led_cyan"] if fi != 3 else M["bamboo_crown"], parent=cg, bevel_res=3)

    # 5 Sweeping Longitudinal Arch Spine Ribs tying the cantilevered wave louvers into a sculptural shell roof!
    for ri, r_ang in enumerate((-0.42, -0.20, 0.0, 0.20, 0.42)):
        spine_pts = []
        for k in range(9):
            t = (k / 8.0) * math.pi
            sx = math.cos(t) * 0.82
            sz = 1.04 + math.sin(t) * (1.76 - 0.28 * abs(r_ang))
            sy = r_ang * 1.15
            spine_pts.append((sx, sy, sz))
        tube_curve(f"DCC_ShellRib_{ri}", spine_pts, 0.042, M["shell_silver"], parent=cg, bevel_res=4)

    # Iconic Cantilevered "Oculus / Wave-Mouth" Glass Bays projecting on Front (-Y) and Hero Right (+X) faces!
    for bi, (loc, rot, dims, glow_mat) in enumerate((
        ((-0.34, -0.58, 1.48), (0.0, 0.0, math.radians(-14)), (0.44, 0.24, 0.34), M["window_lit_warm"]),
        (( 0.36, -0.56, 1.56), (0.0, 0.0, math.radians( 12)), (0.42, 0.24, 0.36), M["cbd_led_cyan"]),
        (( 0.68, -0.14, 1.62), (0.0, 0.0, math.radians( 82)), (0.46, 0.22, 0.38), M["window_lit_soft"]),
        (( 0.64,  0.28, 1.44), (0.0, 0.0, math.radians( 98)), (0.38, 0.20, 0.32), M["window_lit_warm"]),
        ((-0.66,  0.04, 1.52), (0.0, 0.0, math.radians(-90)), (0.48, 0.20, 0.34), M["window_lit_soft"]),
        (( 0.00,  0.58, 1.52), (0.0, 0.0, 0.0),               (0.56, 0.20, 0.34), M["window_lit_warm"]),
    )):
        box_obj(f"DCC_OculusFrame_{bi}", loc, dims, M["shell_silver"], bevel=0.032, rotation=rot, parent=cg)
        box_obj(f"DCC_OculusGlass_{bi}", loc, (dims[0] * 0.78, dims[1] + 0.025, dims[2] * 0.68), glow_mat, bevel=0.016, rotation=rot, parent=cg)

    # Sculptural Sweeping Top Wave-Crest Sail & Glowing Atrium Skylight Crown (reaches z ≈ 3.16!)
    crest_pts = [
        (-0.56, -0.26, 2.52),
        (-0.24, -0.08, 2.94),
        ( 0.08,  0.04, 3.12),
        ( 0.38,  0.14, 2.92),
        ( 0.60,  0.26, 2.48),
    ]
    tube_curve("DCC_WaveCrest_Main", crest_pts, 0.072, M["shell_silver"], parent=cg, bevel_res=4)
    tube_curve("DCC_WaveCrest_Glow", [(p[0], p[1], p[2] + 0.055) for p in crest_pts], 0.020, M["bamboo_crown"], parent=cg, bevel_res=3)

    return cg


# ---------------------------------------------------------------------------
# Hero Street Building: Zhongshan Square European Heritage Seafood Corner
# ---------------------------------------------------------------------------
def build_zhongshan_seafood_corner(root, M):
    # Centered at (-0.34, -0.20, 0.0), W = 2.08, D = 1.08 -> front wall y = -0.74, back wall y = +0.34
    # Strict safety: all awnings, tables, stools & lanterns stay at y_world >= -1.12!
    hg = make_empty("Hero_Zhongshan_Corner", location=(-0.34, -0.20, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.84

    # 1. Ground Floor: Rusticated Granite Base + Warm Cream Sandstone Seafood Bistro Front
    box_obj("ZS_BasePlinth",   (0.0, 0.02, 0.10), (W + 0.04, D + 0.02, 0.20), M["euro_stone_base"], bevel=0.016, parent=hg)
    box_obj("ZS_GroundCore",   (0.0, 0.06, H_g / 2.0), (W - 0.04, D - 0.12, H_g), M["euro_sandstone"], bevel=0.018, parent=hg)
    # Warm glowing arched bistro showcase windows & central arched seafood shop door
    box_obj("ZS_ShopWinL", (-0.54, -D / 2.0 + 0.01, 0.42), (0.64, 0.04, 0.48), M["podium_glass"], bevel=0.008, parent=hg)
    box_obj("ZS_ShopWinR", ( 0.54, -D / 2.0 + 0.01, 0.42), (0.64, 0.04, 0.48), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("ZS_ShopDoor", ( 0.00, -D / 2.0 + 0.00, 0.38), (0.30, 0.045, 0.62), M["euro_navy"], bevel=0.008, parent=hg)
    box_obj("ZS_DoorGlass",( 0.00, -D / 2.0 - 0.014, 0.43), (0.20, 0.022, 0.42), M["shop_interior"], bevel=0.004, parent=hg)
    # Classical sandstone pilasters & brass trim
    for px in (-0.98, -0.19, 0.19, 0.98):
        box_obj(f"ZS_PilasterG_{px:.2f}", (px, -D / 2.0 + 0.01, H_g / 2.0), (0.12, 0.12, H_g), M["euro_sandstone_warm"], bevel=0.012, parent=hg)

    # Navy-Blue & Cream Striped Harbor Bistro Awning (y_local = -0.70 -> y_world = -0.90 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["euro_navy"] if si % 2 == 0 else M["euro_sandstone"]
        box_obj(f"ZS_Awning_{si}", (sx, -D / 2.0 - 0.10, H_g - 0.08), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Outdoor Seafood Bistro Tables + Sea-Urchin & Scallop Dishes + Stools (y_world = -0.88 >= -1.12!)
    for idx, tx in enumerate((-0.62, 0.42)):
        ty = -D / 2.0 - 0.14  # y_local = -0.68 -> y_world = -0.88
        cyl_obj(f"ZS_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["euro_sandstone"], vertices=16, parent=hg)
        cyl_obj(f"ZS_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["euro_navy"], vertices=10, parent=hg)
        # Steaming Dalian sea-urchin bowl & maritime mug
        cyl_obj(f"ZS_SeafoodPlate_{idx}", (tx - 0.025, ty, 0.222), 0.042, 0.026, M["seafood_urchin"], vertices=12, parent=hg)
        cyl_obj(f"ZS_Mug_{idx}",          (tx + 0.042, ty + 0.01, 0.228), 0.018, 0.044, M["dalian_blue"], vertices=10, parent=hg)
        for dx, smat in ((-0.130, M["euro_navy"]), (0.130, M["euro_terracotta"])):
            cyl_obj(f"ZS_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # 2. Second Story: Cream Sandstone European Corner Facade with Quoins & Arched Windows
    z_u = H_g + H_u / 2.0
    box_obj("ZS_UpperCore", (0.0, 0.0, z_u), (W, D, H_u), M["euro_sandstone"], bevel=0.020, parent=hg)
    box_obj("ZS_MidCornice", (0.0, 0.0, H_g + 0.02), (W + 0.10, D + 0.10, 0.075), M["euro_sandstone_warm"], bevel=0.015, parent=hg)
    box_obj("ZS_TopCornice", (0.0, 0.0, H_g + H_u + 0.02), (W + 0.12, D + 0.12, 0.085), M["euro_sandstone_warm"], bevel=0.016, parent=hg)

    # Classical European arched upper windows on front (-Y)
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"ZS_WinFrame_{bi}", (bx, -D / 2.0 - 0.008, z_u + 0.02), (0.38, 0.04, 0.48), M["euro_navy"], bevel=0.008, parent=hg)
        box_obj(f"ZS_WinGlass_{bi}", (bx, -D / 2.0 - 0.018, z_u + 0.02), (0.30, 0.022, 0.40), wmat, bevel=0.004, parent=hg)
        # Cross muntins & arched stone hood molding
        box_obj(f"ZS_WinMullV_{bi}", (bx, -D / 2.0 - 0.026, z_u + 0.02), (0.020, 0.014, 0.40), M["euro_sandstone"], bevel=0.002, parent=hg)
        box_obj(f"ZS_WinMullH_{bi}", (bx, -D / 2.0 - 0.026, z_u + 0.06), (0.30, 0.014, 0.020), M["euro_sandstone"], bevel=0.002, parent=hg)
        box_obj(f"ZS_WinPed_{bi}",   (bx, -D / 2.0 - 0.022, z_u + 0.28), (0.44, 0.055, 0.050), M["euro_sandstone_warm"], bevel=0.008, parent=hg)
        box_obj(f"ZS_WinSill_{bi}",  (bx, -D / 2.0 - 0.022, z_u - 0.24), (0.42, 0.055, 0.042), M["euro_sandstone_warm"], bevel=0.008, parent=hg)

    # Right Elevation facing Road B
    box_obj("ZS_SideWinU", (W / 2.0 + 0.008, 0.04, z_u + 0.02), (0.036, 0.42, 0.46), M["euro_navy"], bevel=0.008, parent=hg)
    box_obj("ZS_SideGlU",  (W / 2.0 + 0.018, 0.04, z_u + 0.02), (0.022, 0.34, 0.38), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("ZS_SideWinG", (W / 2.0 - 0.01,  0.06, 0.42),       (0.04,  0.46, 0.46), M["podium_glass"], bevel=0.008, parent=hg)

    # 3. Steep Terracotta-Red European Mansard Roof, Dormer Windows & Iconic Oxidized-Copper Corner Cupola!
    z_roof = H_g + H_u + 0.06
    # Sloped terracotta mansard roof tiers
    box_obj("ZS_Roof_Lower", (0.0, 0.0, z_roof + 0.14), (W + 0.04, D + 0.04, 0.28), M["euro_terracotta"], bevel=0.030, parent=hg)
    box_obj("ZS_Roof_Upper", (0.0, 0.0, z_roof + 0.32), (W - 0.24, D - 0.24, 0.18), M["euro_terracotta"], bevel=0.026, parent=hg)
    box_obj("ZS_Roof_Ridge", (0.0, 0.0, z_roof + 0.42), (W - 0.34, 0.10, 0.055), M["euro_brass"], bevel=0.010, parent=hg)
    # Charming European dormer windows protruding from the terracotta roof
    for di, dx in enumerate((-0.56, 0.12)):
        box_obj(f"ZS_DormerBody_{di}", (dx, -D / 2.0 + 0.04, z_roof + 0.18), (0.28, 0.20, 0.26), M["euro_sandstone"], bevel=0.012, parent=hg)
        box_obj(f"ZS_DormerGl_{di}",   (dx, -D / 2.0 - 0.065, z_roof + 0.17), (0.16, 0.020, 0.16), M["window_lit_soft"], bevel=0.004, parent=hg)
        box_obj(f"ZS_DormerCap_{di}",  (dx, -D / 2.0 + 0.04, z_roof + 0.33), (0.34, 0.24, 0.06), M["euro_copper"], bevel=0.010, parent=hg)

    # Iconic Zhongshan Square Oxidized-Copper Green Corner Cupola Dome on Front-Right Corner!
    cx, cy = W / 2.0 - 0.22, -D / 2.0 + 0.22
    cyl_obj("ZS_Cupola_Drum",  (cx, cy, z_roof + 0.22), 0.27, 0.34, M["euro_sandstone_warm"], vertices=8, bevel=0.012, parent=hg)
    cyl_obj("ZS_Cupola_Glow",  (cx, cy, z_roof + 0.24), 0.24, 0.14, M["window_lit_warm"], vertices=8, parent=hg)
    cyl_obj("ZS_Cupola_Rim",   (cx, cy, z_roof + 0.39), 0.30, 0.05, M["euro_sandstone"], vertices=8, parent=hg)
    cyl_obj("ZS_Cupola_Dome1", (cx, cy, z_roof + 0.49), 0.28, 0.16, M["euro_copper"], vertices=8, radius2=0.21, parent=hg)
    cyl_obj("ZS_Cupola_Dome2", (cx, cy, z_roof + 0.62), 0.21, 0.12, M["euro_copper"], vertices=8, radius2=0.08, parent=hg)
    sphere_obj("ZS_Cupola_Orb",(cx, cy, z_roof + 0.70), 0.042, M["euro_brass"], subdivisions=2, parent=hg)
    cyl_obj("ZS_Cupola_Spire", (cx, cy, z_roof + 0.82), 0.014, 0.22, M["euro_brass"], vertices=8, radius2=0.005, parent=hg)

    # 4. Crisp Non-Mirrored Chinese Signboards via sign_box!
    # (a) Main Fascia: 大连海鲜
    sign_box("Sign_DL_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.18, 0.07, 0.34), M["dl_main_sign"], M["euro_brass"], face_axis="y", parent=hg)
    # (b) Left Projecting Vertical Sign: 星海湾
    sign_box("Sign_DL_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.44), (0.28, 0.08, 0.70), M["dl_vert_sign"], M["euro_navy"], face_axis="y", parent=hg)
    for bz in (H_g + 0.22, H_g + 0.64):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.030, 0.030), M["metal_dark"], bevel=0.005, parent=hg)
    # (c) Upper Right Projecting Sign: 201路
    sign_box("Sign_DL_Tram", (W / 2.0 + 0.33, -0.46, H_g + 0.72), (0.54, 0.072, 0.25), M["dl_tram_sign"], M["euro_brass"], face_axis="y", parent=hg)
    for bz in (H_g + 0.64, H_g + 0.80):
        box_obj(f"Sign_Tram_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=hg)
    # (d) Side Street Plaque facing Road B: 海胆焖子
    sign_box("Sign_DL_Side", (W / 2.0 + 0.045, 0.12, H_g + 0.04), (0.07, 0.68, 0.26), M["dl_side_sign"], M["euro_brass"], face_axis="x", parent=hg)

    # 5. Back Elevation 360° Complete Detail (Windows, Heritage Door, AC Units & 中山广场 Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"ZS_BackWin_{bx:.2f}",  (bx, D / 2.0 + 0.012, z_u + 0.02), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=hg)
        box_obj(f"ZS_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.030, z_u - 0.17), (0.36, 0.058, 0.036), M["euro_sandstone_warm"], bevel=0.006, parent=hg)
    box_obj("ZS_BackDoor",     (0.0, D / 2.0 + 0.020, 0.34), (0.34, 0.04, 0.60), M["euro_navy"], bevel=0.008, parent=hg)
    box_obj("ZS_BackDoorTrim", (0.0, D / 2.0 + 0.014, 0.35), (0.42, 0.03, 0.66), M["euro_sandstone_warm"], bevel=0.006, parent=hg)
    sign_box("Sign_DL_Back",   (0.28, D / 2.0 + 0.06, 0.82), (0.68, 0.065, 0.25), M["dl_back_sign"], M["euro_brass"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"ZS_BackAC_{idx}",    (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=hg)
        cyl_obj(f"ZS_BackACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.064, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Brass-Capped Harbor Lanterns (Anim_Lantern_0..3) strictly inside y_world >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["euro_brass"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.064, 0.064, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.040, 0.022, M["euro_brass"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.034, 0.020, M["euro_brass"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Dalian Route 201 Vintage Tram Livery Enhancement on Elevated Train
# ---------------------------------------------------------------------------
def enhance_route_201_vintage_tram(train_g, M):
    """Add signature Dalian Route 201 mahogany wood lower paneling, gold trim & brass clerestory roof."""
    for c_idx in range(3):
        car_g = bpy.data.objects.get(f"Train_Car_{c_idx}")
        if car_g is None:
            continue
        # Deep antique mahogany wooden lower body belt around each vintage carriage
        box_obj(f"Tram201_WoodLower_{c_idx}", (0.0, 0.0, 0.175), (1.58, 0.562, 0.145), M["tram201_mahogany"], bevel=0.012, parent=car_g)
        # Gleaming vintage gold pinstripe separating mahogany wood from upper cream cabin
        box_obj(f"Tram201_GoldBelt_{c_idx}",  (0.0, 0.0, 0.255), (1.586, 0.568, 0.028), M["tram201_gold"], bevel=0.004, parent=car_g)
        # Vintage mahogany clerestory roof lantern & brass pantograph frame on center car
        box_obj(f"Tram201_Clerestory_{c_idx}", (0.0, 0.0, 0.655), (1.16, 0.30, 0.075), M["tram201_mahogany"], bevel=0.014, parent=car_g)
        box_obj(f"Tram201_BrassRim_{c_idx}",   (0.0, 0.0, 0.695), (1.18, 0.32, 0.022), M["tram201_gold"], bevel=0.005, parent=car_g)
        if c_idx == 1:
            # Classic diamond pantograph bow on roof of middle vintage tram car!
            tube_curve("Tram201_PantoL", [(-0.14, 0.0, 0.70), (-0.22, 0.0, 0.80), (0.0, 0.0, 0.90)], 0.012, M["euro_brass"], parent=car_g, bevel_res=3)
            tube_curve("Tram201_PantoR", [( 0.14, 0.0, 0.70), ( 0.22, 0.0, 0.80), (0.0, 0.0, 0.90)], 0.012, M["euro_brass"], parent=car_g, bevel_res=3)
            box_obj("Tram201_PantoBar",  (0.0, 0.0, 0.905), (0.04, 0.34, 0.018), M["metal_dark"], bevel=0.004, parent=car_g)


# ---------------------------------------------------------------------------
# Dalian Street Features: Metro Totem, Right Blue-Glass Shelter, Vending & Locust Trees
# ---------------------------------------------------------------------------
def build_dalian_street_features(root, M):
    fg = make_empty("Dalian_Street_Features", parent=root)

    # 1. Coastal Blue-Glass & Silver Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90°
    shg = make_empty("DL_Coastal_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["pa_steel"], vertices=12, parent=shg)
    # Curved coastal blue-glass & silver roof canopy
    box_obj("Shelter_CanopyFrame", (0.0, -0.01, 0.89), (1.42, 0.60, 0.046), M["pa_steel"], bevel=0.014, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_BlueGlass",   (0.0, -0.01, 0.918), (1.32, 0.50, 0.022), M["coastal_glass"], bevel=0.006, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_BlueBand",    (0.0,  0.26, 0.88), (1.42, 0.06, 0.068), M["dalian_blue"], bevel=0.010, parent=shg)
    # Illuminated Transit Map Box facing Road B
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["dalian_blue"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Coastal timber & steel bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["euro_sandstone"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["dalian_blue"], bevel=0.005, parent=shg)

    # 2. Maritime-Blue Dalian Metro Emblem Totem ('大连') at (-2.12, -0.94)
    mg = make_empty("DL_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["dalian_blue"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["pa_steel"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["dalian_blue"], face_axis="y", parent=mg)

    # 3. Harbor Drink Vending Kiosk tucked cleanly at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["pa_steel"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["dalian_blue"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blooming Coastal Green Locust Trees (大连市树槐树) with Creamy-White Blossoms!
    canopy_mats = [M["foliage_green"], M["foliage_light"]]
    build_tree_generic("Tree_Locust_Boulevard",  (-2.55, -3.35, 0.0), 0.96, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["locust_white"], seed=4111, style="round")
    build_tree_generic("Tree_Locust_LeftPlaza",  (-3.46, -0.35, 0.0), 0.90, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["locust_cream"], seed=4112, style="round")
    build_tree_generic("Tree_Locust_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["locust_white"], seed=4113, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_dalian_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_dalian_textures()
    M = create_dalian_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=4110, bush_accent_mat=M["locust_white"])
    build_xinghai_tower_and_bridge(root, M)
    build_dalian_conference_center(root, M)
    build_zhongshan_seafood_corner(root, M)
    _, train_g = build_elevated_metro(
        root,
        M,
        stripe_mat=M["tram201_mahogany"],
        portal_accent_mat=M["dalian_blue"],
        flower_mats=[M["locust_white"], M["dalian_cyan"], M["locust_cream"]],
        seed=4114,
    )
    enhance_route_201_vintage_tram(train_g, M)

    build_dalian_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["euro_navy"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.10, 2.48, 0.0)

    # Signature Dalian Vehicles:
    #   - Vibrant Ocean-Blue & White Dalian Taxi (大连蓝白出租车)
    #   - Vintage Wood-Panel Mahogany & Cream Harbor Shuttle (大连复古木纹港湾小巴)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["dl_taxi_blue"],    M["car_white"],       M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["dl_shuttle_wood"], M["dl_shuttle_cream"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.18, 2.02, 5.88), loc2=(1.60, 2.55, 4.55))

    setup_studio_and_export(
        root,
        city_slug="dalian",
        opts=opts,
        sky_top="#6cb2ec",
        sky_mid="#cae6f9",
        sky_bot="#f2eee4",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_dalian_diorama()
