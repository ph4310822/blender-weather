"""Changsha (长沙) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Changsha IFS Twin Towers (长沙国金中心双子塔) — sleek twin crystalline glass supertalls
                (main z = 0..5.25, companion z = 0..4.08) joined by a glowing neon-lit flagship podium
                with vivid Xiangjiang cyan-magenta LED fins & two stylized silver-blue rooftop mascot
                figurines perched on the podium terrace
  - Back-Right: Yuelu Mountain Aiwan Pavilion (岳麓山爱晚亭) — double-eave square crimson lacquered
                columns & upturned emerald-green glazed-tile pavilion roof framed by fiery scarlet
                maple trees on a terraced Yuelu stone plinth
  - Front-Ctr:  Pozi Street Retro Neon Stinky-Tofu & Tea-Shop Arcade (坡子街·文和友茶饮小吃楼) — vibrant
                Changsha cyber-retro warm ochre/terracotta street arcade packed with bold colorful
                glowing neon plaques, sizzling snack counter, 4 swaying lanterns & crisp CoreText signs
                (星城长沙 / 坡子街 / 岳麓山 / 橘子洲)
  - Elevated:   Changsha Metro white + fiery Xiangjiang crimson-red stripe train + maple/azalea planters
  - Street:     Changsha Iconic Mint-Blue & Silver Taxi + crimson-white shuttle, red 'CS' Metro totem,
                retro-crimson bus shelter on RIGHT sidewalk (3.44, 1.08), fiery autumn Yuelu red maple
                trees (岳麓红枫), red-clay Hunan earth base

Outputs:
  models/changsha.blend, models/changsha.glb, models/changsha_preview.png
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
    rounded_rect_points,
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


def generate_changsha_textures():
    textures = generate_common_textures(seed=7310, sidewalk_tint=(0.82, 0.80, 0.77))

    textures["cs_main_sign"] = make_cjk_sign_image(
        "Tex_CS_Main_Sign",
        "星城长沙",
        bg_hex="#a6141e",
        fg_hex="#ffe875",
        border_hex="#ffb830",
        width=576,
        height=160,
        vertical=False,
        font_style="sans",
    )
    textures["cs_vert_sign"] = make_cjk_sign_image(
        "Tex_CS_Vert_Sign",
        "坡子街",
        bg_hex="#4a124d",
        fg_hex="#8cf5ff",
        border_hex="#ff4da6",
        width=192,
        height=480,
        vertical=True,
        font_style="sans",
    )
    textures["cs_side_sign"] = make_cjk_sign_image(
        "Tex_CS_Side_Sign",
        "岳麓山",
        bg_hex="#0f4734",
        fg_hex="#ffe680",
        border_hex="#ff6338",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["cs_back_sign"] = make_cjk_sign_image(
        "Tex_CS_Back_Sign",
        "橘子洲",
        bg_hex="#182a54",
        fg_hex="#ffcf6b",
        border_hex="#ff7838",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_CS_Metro_Logo",
        "CS",
        bg_hex="#d41c28",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_changsha_materials(textures, night_mode=False):
    M = create_base_materials(
        textures,
        soil_mid_hex="#c25e3c",
        soil_dark_hex="#693b2e",
        night_mode=night_mode,
    )
    em_sign = 2.6 if night_mode else 0.18

    M.update({
        # Changsha IFS Mascots & Stone
        "mascot_silver": make_mat("Mat_CS_Mascot_Silver", hex_col("#a6bfd6"), roughness=0.28, metallic=0.35, coat=0.45),
        "mascot_grey": make_mat("Mat_CS_Mascot_Grey", hex_col("#c8ced6"), roughness=0.32, metallic=0.25, coat=0.40),
        "yuelu_stone": make_mat("Mat_CS_Yuelu_Stone", hex_col("#b8afa2"), roughness=0.78),
        "yuelu_step": make_mat("Mat_CS_Yuelu_Step", hex_col("#dcd4c6"), roughness=0.70),

        # Aiwan Pavilion (Emerald-Green Glazed Tile + Crimson Lacquer Columns)
        "aiwan_emerald": make_mat("Mat_CS_Aiwan_Emerald", hex_col("#148558"), roughness=0.22, metallic=0.22, coat=0.68),
        "aiwan_ridge": make_mat("Mat_CS_Aiwan_Ridge", hex_col("#e8b83a"), roughness=0.26, metallic=0.58),
        "aiwan_crimson": make_mat("Mat_CS_Aiwan_Crimson", hex_col("#b81c22"), roughness=0.32, coat=0.42),

        # Pozi Street Retro Cyber-Snack Arcade (Warm Ochre, Terracotta Brick, Vintage Teal-Green Steel)
        "pozi_ochre": make_mat("Mat_CS_Pozi_Ochre", hex_col("#e09e54"), roughness=0.66),
        "pozi_brick": make_mat("Mat_CS_Pozi_Brick", hex_col("#b55038"), roughness=0.72),
        "pozi_cream": make_mat("Mat_CS_Pozi_Cream", hex_col("#f2e6cf"), roughness=0.62),
        "pozi_steel_green": make_mat("Mat_CS_Pozi_Green", hex_col("#1f614d"), roughness=0.44, metallic=0.30),
        "pozi_dark_tile": make_mat("Mat_CS_Pozi_Tile", hex_col("#3a3e47"), roughness=0.56),

        # Signs (WebGL contract names!)
        "cs_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#a6141e"), roughness=0.26, emission_strength=em_sign, image=textures["cs_main_sign"], image_emission=True),
        "cs_vert_sign": make_mat("Mat_PA_Sign", hex_col("#4a124d"), roughness=0.26, emission_strength=em_sign * 1.1, image=textures["cs_vert_sign"], image_emission=True),
        "cs_side_sign": make_mat("Mat_Neon_Pink", hex_col("#0f4734"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["cs_side_sign"], image_emission=True),
        "cs_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#182a54"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["cs_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#d41c28"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "metro_crimson": make_mat("Mat_CS_Metro_Crimson", hex_col("#d91e2a"), roughness=0.24, metallic=0.20, coat=0.52),
        "taxi_mint": make_mat("Mat_CS_Taxi_Mint", hex_col("#24b8bd"), roughness=0.22, coat=0.58),
        "taxi_silver": make_mat("Mat_CS_Taxi_Silver", hex_col("#dce2e8"), roughness=0.26, metallic=0.38, coat=0.50),
        "shuttle_crimson": make_mat("Mat_CS_Shuttle_Crimson", hex_col("#cf2632"), roughness=0.26, coat=0.48),

        # Fiery Autumn Yuelu Red Maple Trees (岳麓红枫!)
        "maple_crimson": make_mat("Mat_CS_Maple_Crimson", hex_col("#cc2222"), roughness=0.52),
        "maple_scarlet": make_mat("Mat_CS_Maple_Scarlet", hex_col("#eb4620"), roughness=0.50),
        "maple_orange": make_mat("Mat_CS_Maple_Orange", hex_col("#f57c22"), roughness=0.52),
        "maple_gold": make_mat("Mat_CS_Maple_Gold", hex_col("#f5ae2e"), roughness=0.50),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Changsha IFS Twin Towers (长沙国金中心双子塔) + Podium Mascots
# ---------------------------------------------------------------------------
def build_changsha_ifs_twins(root, M):
    cg = make_empty("Landmark_Changsha_IFS", location=(-2.34, 1.24, 0.0), parent=root)

    # 1. Luxury Neon-Lit Flagship Podium uniting the Twin Towers (y_max <= 2.18, clear of viaduct)
    box_obj("CS_Podium_Base",  (0.0, 0.0, 0.07), (1.96, 1.72, 0.14), M["yuelu_step"], bevel=0.020, parent=cg)
    box_obj("CS_Podium_Mall",  (0.0, 0.0, 0.34), (1.84, 1.56, 0.42), M["podium_glass"], bevel=0.020, parent=cg)
    box_obj("CS_Podium_Deck",  (0.0, 0.0, 0.57), (1.90, 1.62, 0.06), M["pa_steel"], bevel=0.014, parent=cg)
    box_obj("CS_Podium_LED1",  (0.0, -0.81, 0.54), (1.88, 0.032, 0.035), M["cbd_led_magenta"], bevel=0.005, parent=cg)
    box_obj("CS_Podium_LED2",  (0.0, -0.81, 0.18), (1.88, 0.032, 0.028), M["cbd_led_cyan"], bevel=0.005, parent=cg)
    box_obj("CS_Podium_LEDR",  (0.95, 0.0, 0.54), (0.032, 1.60, 0.035), M["cbd_led_cyan"], bevel=0.005, parent=cg)

    # 2. Helper to build each sleek chamfered IFS Glass Tower with Xiangjiang Cyan-Magenta LED Fins
    rng = random.Random(731)

    def build_tower(tag, ox, oy, z_top, w, d, n_floors, is_main=True):
        z0 = 0.56
        h_body = z_top - z0 - 0.38
        # Lower main shaft
        box_obj(f"CS_{tag}_Body", (ox, oy, z0 + h_body * 0.5), (w, d, h_body), M["pa_glass"], bevel=0.038, segments=2, parent=cg)
        # Upper stepped crystalline crown shaft
        w2, d2 = w * 0.84, d * 0.84
        box_obj(f"CS_{tag}_Top",  (ox, oy, z0 + h_body + 0.19), (w2, d2, 0.38), M["pa_glass"], bevel=0.028, parent=cg)
        # Glowing rooftop crown box
        box_obj(f"CS_{tag}_Crown", (ox, oy, z_top + 0.04), (w2 + 0.03, d2 + 0.03, 0.12), M["bamboo_crown"], bevel=0.015, parent=cg)

        # Crisp vertical silver structural mullions
        for sx in (-1.0, 1.0):
            for fy in (-0.28, 0.0, 0.28):
                tube_curve(f"CS_{tag}_FinX_{sx:.0f}_{fy:.2f}", [(ox + sx * (w * 0.5 + 0.012), oy + fy * d, z0), (ox + sx * (w * 0.5 + 0.012), oy + fy * d, z0 + h_body + 0.04)], 0.014, M["pa_steel"], parent=cg, bevel_res=2)
        for sy in (-1.0, 1.0):
            for fx in (-0.28, 0.0, 0.28):
                tube_curve(f"CS_{tag}_FinY_{sy:.0f}_{fx:.2f}", [(ox + fx * w, oy + sy * (d * 0.5 + 0.012), z0), (ox + fx * w, oy + sy * (d * 0.5 + 0.012), z0 + h_body + 0.04)], 0.014, M["pa_steel"], parent=cg, bevel_res=2)

        # Vivid Xiangjiang Cyan & Magenta Corner LED Fins!
        for ci, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            lmat = M["cbd_led_magenta"] if (ci % 2 == 0) == is_main else M["cbd_led_cyan"]
            tube_curve(f"CS_{tag}_LED_{ci}", [(ox + sx * (w * 0.5 + 0.015), oy + sy * (d * 0.5 + 0.015), z0), (ox + sx * (w * 0.5 + 0.015), oy + sy * (d * 0.5 + 0.015), z0 + h_body + 0.05)], 0.018, lmat, parent=cg, bevel_res=3)

        # Horizontal sky-lobby collar rings
        for f_frac in (0.38, 0.72, 1.0):
            rz = z0 + h_body * f_frac
            box_obj(f"CS_{tag}_Collar_{f_frac:.2f}", (ox, oy, rz), (w + 0.05, d + 0.05, 0.055), M["pa_steel"], bevel=0.010, parent=cg)

        # Warm glowing office window strips
        for fi in range(n_floors):
            wz = z0 + 0.22 + fi * ((h_body - 0.34) / max(n_floors - 1, 1))
            for sy in (-1.0, 1.0):
                if rng.random() < 0.74:
                    wmat = M["window_lit_warm"] if (fi + int(is_main)) % 2 == 0 else M["window_lit_soft"]
                    box_obj(f"CS_{tag}_WinY_{fi}_{sy:.0f}", (ox, oy + sy * (d * 0.5 + 0.008), wz), (w * 0.72, 0.018, 0.080), wmat, bevel=0.004, parent=cg)
            for sx in (-1.0, 1.0):
                if rng.random() < 0.74:
                    wmat = M["window_lit_soft"] if (fi + int(is_main)) % 2 == 0 else M["window_lit_warm"]
                    box_obj(f"CS_{tag}_WinX_{fi}_{sx:.0f}", (ox + sx * (w * 0.5 + 0.008), oy, wz), (0.018, d * 0.72, 0.080), wmat, bevel=0.004, parent=cg)

    # Main Supertall Tower T1 (z = 0..5.25) & Companion Supertall Tower T2 (z = 0..4.08)
    build_tower("T1", -0.38,  0.14, 5.25, 0.76, 0.68, n_floors=11, is_main=True)
    build_tower("T2",  0.46,  0.04, 4.08, 0.64, 0.60, n_floors=8,  is_main=False)
    # Slender crown twin finials on T1
    cyl_obj("CS_T1_Spire", (-0.38, 0.14, 5.44), 0.020, 0.34, M["pa_steel"], vertices=12, radius2=0.006, parent=cg)
    sphere_obj("CS_T1_Beacon", (-0.38, 0.14, 5.62), 0.030, M["cbd_led_magenta"], subdivisions=2, parent=cg)

    # 3. Two Cute Stylized Silver-Blue & Grey Rooftop Mascot Figurines perched on an elevated Front-Left
    #    IFS Sky-Terrace Podium Wing (100% unobstructed between Yuelu maple & 坡子街 sign!)
    box_obj("CS_Mascot_Wing", (-0.56, -0.68, 0.42), (0.66, 0.54, 0.84), M["podium_glass"], bevel=0.018, parent=cg)
    box_obj("CS_Mascot_Deck", (-0.56, -0.68, 0.86), (0.72, 0.60, 0.06), M["pa_steel"], bevel=0.012, parent=cg)
    box_obj("CS_Mascot_LED",  (-0.56, -0.98, 0.84), (0.70, 0.024, 0.028), M["cbd_led_magenta"], bevel=0.004, parent=cg)
    for mi, (mx, mmat, scale_m) in enumerate(((-0.72, M["mascot_silver"], 1.32), (-0.40, M["mascot_grey"], 1.26))):
        mg = make_empty(f"CS_Rooftop_Mascot_{mi}", location=(mx, -0.82, 0.89), parent=cg)
        # Seated rounded body
        sphere_obj(f"Mascot_Torso_{mi}", (0.0, 0.0, 0.11 * scale_m), (0.105 * scale_m, 0.095 * scale_m, 0.125 * scale_m), mmat, subdivisions=2, parent=mg)
        # Cute oversized sculptural head + twin floppy side ears
        sphere_obj(f"Mascot_Head_{mi}",  (0.0, 0.0, 0.27 * scale_m), (0.105 * scale_m, 0.098 * scale_m, 0.095 * scale_m), mmat, subdivisions=2, parent=mg)
        for ex in (-1.0, 1.0):
            sphere_obj(f"Mascot_Ear_{mi}_{ex:.0f}", (ex * 0.115 * scale_m, 0.0, 0.31 * scale_m), (0.038 * scale_m, 0.032 * scale_m, 0.055 * scale_m), mmat, subdivisions=2, parent=mg)
            # Dangling seated legs over the podium ledge!
            cyl_obj(f"Mascot_Leg_{mi}_{ex:.0f}", (ex * 0.048 * scale_m, -0.10 * scale_m, 0.02 * scale_m), 0.026 * scale_m, 0.16 * scale_m, mmat, vertices=10, rotation=(math.radians(52), 0, 0), parent=mg)
            cyl_obj(f"Mascot_Arm_{mi}_{ex:.0f}", (ex * 0.105 * scale_m, -0.02 * scale_m, 0.12 * scale_m), 0.024 * scale_m, 0.12 * scale_m, mmat, vertices=10, rotation=(math.radians(24), math.radians(-ex * 18), 0), parent=mg)

    return cg


# ---------------------------------------------------------------------------
# Landmark #2: Yuelu Mountain Aiwan Pavilion (岳麓山爱晚亭)
# ---------------------------------------------------------------------------
def _square_pavilion_roof(name, z_eave, z_peak, w_eave, w_top, mat, parent, flare=0.08):
    """Build a curved square upturned classical Chinese pavilion roof."""
    bm = bmesh.new()
    he = w_eave * 0.5
    ht = w_top * 0.5
    hm = he * 0.58 + ht * 0.42
    zm = z_eave * 0.56 + z_peak * 0.44 - 0.055

    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    v_b = [bm.verts.new((sx * (he + flare), sy * (he + flare), z_eave + 0.055)) for (sx, sy) in corners]
    v_m = [bm.verts.new((sx * hm, sy * hm, zm)) for (sx, sy) in corners]
    v_t = [bm.verts.new((sx * ht, sy * ht, z_peak)) for (sx, sy) in corners]
    bm.verts.ensure_lookup_table()
    for k in range(4):
        k2 = (k + 1) % 4
        bm.faces.new([v_b[k], v_b[k2], v_m[k2], v_m[k]])
        bm.faces.new([v_m[k], v_m[k2], v_t[k2], v_t[k]])
    bm.faces.new(list(reversed(v_b)))
    bm.faces.new(v_t)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_aiwan_pavilion(root, M):
    # Centered at (0.24, 1.46): footprint 1.66x1.64 => y_max = 2.28 <= 2.42!
    ag = make_empty("Landmark_Aiwan_Pavilion", location=(0.24, 1.46, 0.0), parent=root)

    # 1. Terraced Yuelu Mountain Stone Plinth + Front Steps
    box_obj("AW_Plinth_Low",  (0.0, 0.0, 0.11), (1.66, 1.64, 0.22), M["yuelu_stone"], bevel=0.022, parent=ag)
    box_obj("AW_Plinth_High", (0.0, 0.04, 0.30), (1.26, 1.24, 0.18), M["yuelu_step"], bevel=0.016, parent=ag)
    for si in range(3):
        box_obj(f"AW_Step_{si}", (0.0, -0.66 - si * 0.08, 0.32 - si * 0.09), (0.48, 0.10, 0.09), M["yuelu_step"], bevel=0.008, parent=ag)

    # 2. Iconic Square Double-Eave Aiwan Pavilion: 8 Crimson Lacquered Columns + Warm Lantern Core
    # 4 outer corner columns + 4 inner core columns
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cyl_obj(f"AW_ColOut_{sx:.0f}_{sy:.0f}", (sx * 0.46, 0.04 + sy * 0.46, 0.84), 0.036, 0.90, M["aiwan_crimson"], vertices=12, parent=ag)
            cyl_obj(f"AW_ColBase_{sx:.0f}_{sy:.0f}", (sx * 0.46, 0.04 + sy * 0.46, 0.42), 0.052, 0.07, M["yuelu_step"], vertices=12, parent=ag)
            cyl_obj(f"AW_ColIn_{sx:.0f}_{sy:.0f}",  (sx * 0.24, 0.04 + sy * 0.24, 0.84), 0.032, 0.90, M["aiwan_crimson"], vertices=12, parent=ag)
    # Warm glowing interior pavilion lantern core + crimson balustrade railings
    box_obj("AW_Inner_Glow", (0.0, 0.04, 0.84), (0.44, 0.44, 0.72), M["window_lit_warm"], bevel=0.012, parent=ag)
    for sx in (-1.0, 1.0):
        box_obj(f"AW_RailX_{sx:.0f}", (sx * 0.46, 0.04, 0.54), (0.04, 0.88, 0.18), M["aiwan_crimson"], bevel=0.006, parent=ag)
    box_obj("AW_RailB", (0.0, 0.50, 0.54), (0.88, 0.04, 0.18), M["aiwan_crimson"], bevel=0.006, parent=ag)

    # Crimson lintel architrave + Golden "Aiwan" front frieze plaque
    box_obj("AW_Beam_Low", (0.0, 0.04, 1.30), (1.02, 1.02, 0.12), M["aiwan_crimson"], bevel=0.012, parent=ag)
    box_obj("AW_Plaque",   (0.0, -0.49, 1.24), (0.34, 0.045, 0.16), M["aiwan_ridge"], bevel=0.008, parent=ag)

    # 3. Lower Sweeping Upturned Emerald-Green Glazed-Tile Pavilion Roof
    _square_pavilion_roof("AW_Roof_Low", 1.34, 1.84, 1.48, 0.78, M["aiwan_emerald"], ag, flare=0.11)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pts = [
                (sx * 0.39, 0.04 + sy * 0.39, 1.84),
                (sx * 0.62, 0.04 + sy * 0.62, 1.54),
                (sx * 0.86, 0.04 + sy * 0.86, 1.42),
            ]
            tube_curve(f"AW_RidgeL_{sx:.0f}_{sy:.0f}", pts, 0.020, M["aiwan_ridge"], parent=ag, bevel_res=2)
    # Warm eave uplight rim
    lpts = [(-0.56, -0.52, 1.33), (0.56, -0.52, 1.33), (0.56, 0.60, 1.33), (-0.56, 0.60, 1.33), (-0.56, -0.52, 1.33)]
    tube_curve("AW_LED_Rim", lpts, 0.016, M["cbd_led_gold"], parent=ag, bevel_res=2)

    # 4. Upper Clerestory + Steep Pyramid Emerald-Green Glazed-Tile Roof + Golden Finial
    box_obj("AW_Upper_Core", (0.0, 0.04, 1.98), (0.64, 0.64, 0.34), M["aiwan_crimson"], bevel=0.012, parent=ag)
    for sy in (-1.0, 1.0):
        box_obj(f"AW_UpWinY_{sy:.0f}", (0.0, 0.04 + sy * 0.33, 1.98), (0.36, 0.024, 0.18), M["window_lit_warm"], bevel=0.004, parent=ag)
    for sx in (-1.0, 1.0):
        box_obj(f"AW_UpWinX_{sx:.0f}", (sx * 0.33, 0.04, 1.98), (0.024, 0.36, 0.18), M["window_lit_warm"], bevel=0.004, parent=ag)

    _square_pavilion_roof("AW_Roof_High", 2.12, 2.86, 1.18, 0.08, M["aiwan_emerald"], ag, flare=0.11)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pts = [
                (sx * 0.04, 0.04 + sy * 0.04, 2.86),
                (sx * 0.38, 0.04 + sy * 0.38, 2.40),
                (sx * 0.71, 0.04 + sy * 0.71, 2.20),
            ]
            tube_curve(f"AW_RidgeH_{sx:.0f}_{sy:.0f}", pts, 0.018, M["aiwan_ridge"], parent=ag, bevel_res=2)

    # Gleaming Golden Roof Finial
    cyl_obj("AW_Finial_Base", (0.0, 0.04, 2.90), 0.085, 0.08, M["aiwan_ridge"], vertices=14, parent=ag)
    sphere_obj("AW_Finial_Orb", (0.0, 0.04, 3.01), 0.068, M["cbd_led_gold"], subdivisions=2, parent=ag)
    cyl_obj("AW_Finial_Tip", (0.0, 0.04, 3.14), 0.022, 0.20, M["aiwan_ridge"], vertices=10, radius2=0.005, parent=ag)

    # 5. Fiery Scarlet Yuelu Maple Accent Trees flanking Aiwan Pavilion on the stone terrace!
    for mi, (mx, my, mmat1, mmat2) in enumerate((
        (-0.62, -0.54, M["maple_crimson"], M["maple_scarlet"]),
        ( 0.62, -0.50, M["maple_scarlet"], M["maple_orange"]),
        (-0.62,  0.56, M["maple_orange"],  M["maple_crimson"]),
        ( 0.62,  0.56, M["maple_crimson"], M["maple_gold"]),
    )):
        cyl_obj(f"AW_MapleTrunk_{mi}", (mx, my, 0.42), 0.028, 0.42, M["tree_bark"], vertices=8, parent=ag)
        sphere_obj(f"AW_MapleLeafA_{mi}", (mx, my, 0.68), (0.19, 0.18, 0.15), mmat1, subdivisions=2, parent=ag)
        sphere_obj(f"AW_MapleLeafB_{mi}", (mx + (0.08 if mx > 0 else -0.08), my, 0.78), (0.14, 0.13, 0.12), mmat2, subdivisions=2, parent=ag)

    return ag


# ---------------------------------------------------------------------------
# Hero Street Building: Pozi Street Retro Neon Stinky-Tofu & Tea-Shop Arcade
# ---------------------------------------------------------------------------
def build_pozi_street_arcade(root, M):
    pg = make_empty("Hero_Pozi_Street", location=(-0.34, -0.18, 0.0), parent=root)
    W, D = 2.16, 1.12
    H_g, H_u = 0.78, 0.88

    # 1. Ground Floor: Terracotta Retro Brick + Bustling Glowing Snack & Tea Counter
    box_obj("PZ_Ground_Body", (0.0, 0.08, H_g / 2.0), (W - 0.08, D - 0.16, H_g), M["pozi_brick"], bevel=0.018, parent=pg)
    box_obj("PZ_Shop_Glow",   (0.0, -D / 2.0 + 0.08, 0.40), (W - 0.30, 0.05, 0.56), M["shop_interior"], bevel=0.008, parent=pg)
    # Retro Ceramic-Tile Snack Counter Bar + Sizzling Stinky-Tofu Griddle + Milk-Tea Cups
    box_obj("PZ_Counter", (0.0, -D / 2.0 + 0.02, 0.16), (1.34, 0.16, 0.30), M["pozi_cream"], bevel=0.010, parent=pg)
    box_obj("PZ_CounterTop", (0.0, -D / 2.0 + 0.02, 0.32), (1.38, 0.18, 0.036), M["pozi_steel_green"], bevel=0.008, parent=pg)
    # Sizzling dark iron griddle & tiny tea cups on counter
    box_obj("PZ_Griddle", (-0.32, -D / 2.0 + 0.02, 0.35), (0.28, 0.12, 0.03), M["metal_dark"], bevel=0.004, parent=pg)
    for ci in range(3):
        cyl_obj(f"PZ_TeaCup_{ci}", (0.20 + ci * 0.09, -D / 2.0 + 0.02, 0.375), 0.022, 0.068, M["maple_orange"] if ci % 2 == 0 else M["pozi_cream"], vertices=10, parent=pg)

    # Arcade front columns
    for px in (-0.98, -0.34, 0.34, 0.98):
        box_obj(f"PZ_ColG_{px:.2f}", (px, -D / 2.0 + 0.05, H_g / 2.0), (0.12, 0.12, H_g), M["pozi_ochre"], bevel=0.012, parent=pg)

    # Bold Striped Retro Changsha Street Awning (strictly inside y_local >= -0.76)
    for si in range(7):
        ax = -0.90 + si * 0.30
        amat = M["aiwan_crimson"] if si % 2 == 0 else M["maple_gold"]
        box_obj(f"PZ_Awning_{si}", (ax, -D / 2.0 - 0.11, H_g - 0.04), (0.295, 0.24, 0.045), amat, bevel=0.008, rotation=(math.radians(18), 0, 0), parent=pg)

    # Street-Food Low Tables & Red Plastic Stools (cleanly clear of Anim_Pedestrian_2!)
    for idx, tx in enumerate((-0.60, 0.46)):
        box_obj(f"PZ_TableTop_{idx}", (tx, -D / 2.0 - 0.11, 0.19), (0.19, 0.18, 0.024), M["pozi_ochre"], bevel=0.006, parent=pg)
        cyl_obj(f"PZ_TableLeg_{idx}", (tx, -D / 2.0 - 0.11, 0.095), 0.018, 0.17, M["metal_dark"], vertices=10, parent=pg)
        box_obj(f"PZ_SnackBox_{idx}", (tx, -D / 2.0 - 0.11, 0.22), (0.075, 0.055, 0.032), M["pozi_cream"], bevel=0.004, parent=pg)
        for dx in (-0.12, 0.12):
            cyl_obj(f"PZ_Stool_{idx}_{dx:.2f}", (tx + dx, -D / 2.0 - 0.11, 0.095), 0.036, 0.105, M["stool_red"], vertices=12, parent=pg)

    # 2. Second Floor: Cyber-Retro Warm Ochre & Brick Arcade + Glowing Neon Trim Bars!
    z_u = H_g + H_u / 2.0
    box_obj("PZ_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["pozi_ochre"], bevel=0.020, parent=pg)
    box_obj("PZ_Upper_Belt", (0.0, 0.0, H_g + 0.02), (W + 0.08, D + 0.08, 0.06), M["pozi_brick"], bevel=0.012, parent=pg)
    box_obj("PZ_Top_Parapet", (0.0, 0.0, H_g + H_u + 0.08), (W + 0.06, D + 0.06, 0.16), M["pozi_brick"], bevel=0.014, parent=pg)

    # Vintage Green-Steel Windows glowing warm amber + retro neon accent tubing
    for bx in (-0.68, 0.0, 0.68):
        box_obj(f"PZ_UWinFrame_{bx:.2f}", (bx, -D / 2.0 - 0.012, z_u + 0.05), (0.46, 0.042, 0.48), M["pozi_steel_green"], bevel=0.008, parent=pg)
        box_obj(f"PZ_UWinGlow_{bx:.2f}",  (bx, -D / 2.0 - 0.024, z_u + 0.05), (0.36, 0.024, 0.38), M["window_lit_warm"], bevel=0.004, parent=pg)
        # Vintage metal balcony guardrail
        box_obj(f"PZ_BalcBar_{bx:.2f}", (bx, -D / 2.0 - 0.055, z_u - 0.17), (0.50, 0.025, 0.025), M["pozi_steel_green"], bevel=0.004, parent=pg)

    # Vibrant Pozi Street Cyber-Neon Accent Tubes along roofline & cornice!
    box_obj("PZ_Neon_Top1", (0.0, -D / 2.0 - 0.04, H_g + H_u + 0.14), (W + 0.04, 0.030, 0.032), M["cbd_led_magenta"], bevel=0.006, parent=pg)
    box_obj("PZ_Neon_Top2", (0.0, -D / 2.0 - 0.04, H_g + H_u + 0.04), (W + 0.04, 0.026, 0.026), M["cbd_led_cyan"], bevel=0.005, parent=pg)
    box_obj("PZ_Neon_Side", (W / 2.0 + 0.04, 0.0, H_g + H_u + 0.12), (0.028, D + 0.02, 0.030), M["cbd_led_gold"], bevel=0.005, parent=pg)

    # Side-Right Wall (facing Road B)
    box_obj("PZ_SideWinU", (W / 2.0 + 0.01, 0.06, z_u + 0.05), (0.042, 0.44, 0.44), M["pozi_steel_green"], bevel=0.008, parent=pg)
    box_obj("PZ_SideGlowU", (W / 2.0 + 0.024, 0.06, z_u + 0.05), (0.024, 0.34, 0.34), M["window_lit_soft"], bevel=0.004, parent=pg)
    box_obj("PZ_SideGlowG", (W / 2.0 - 0.02, 0.08, 0.40), (0.04, 0.44, 0.44), M["shop_interior"], bevel=0.006, parent=pg)

    # 3. Retro Changsha Rooftop: Pitched Grey-Tile Pavilion Cap + Vintage Water Tank & Steel Frame
    z_r = H_g + H_u + 0.16
    box_obj("PZ_Roof_Deck", (0.0, 0.04, z_r + 0.06), (W - 0.14, D - 0.18, 0.14), M["pozi_dark_tile"], bevel=0.018, parent=pg)
    # Retro elevated cylindrical rooftop water tank + cute neon crest frame!
    for lx in (-0.72, -0.52):
        cyl_obj(f"PZ_TankLeg_{lx:.2f}", (lx, 0.16, z_r + 0.20), 0.016, 0.22, M["metal_dark"], vertices=8, parent=pg)
    cyl_obj("PZ_WaterTank", (-0.62, 0.16, z_r + 0.40), 0.16, 0.28, M["metal_light"], vertices=16, parent=pg)
    box_obj("PZ_Roof_Penthouse", (0.48, 0.12, z_r + 0.26), (0.64, 0.48, 0.34), M["pozi_brick"], bevel=0.014, parent=pg)
    box_obj("PZ_Roof_PentCap",   (0.48, 0.12, z_r + 0.46), (0.72, 0.56, 0.06), M["pozi_dark_tile"], bevel=0.012, parent=pg)

    # 4. Bold Glowing Changsha CoreText Neon Plaques (sign_box!)
    sign_box("Sign_CS_Main", (0.0, -D / 2.0 - 0.08, H_g + 0.14), (1.36, 0.075, 0.36), M["cs_main_sign"], M["maple_gold"], face_axis="y", parent=pg)
    sign_box("Sign_CS_Vert", (-W / 2.0 - 0.20, -D / 2.0 + 0.02, H_g + 0.46), (0.28, 0.08, 0.72), M["cs_vert_sign"], M["cbd_led_magenta"], face_axis="y", parent=pg)
    for bz in (H_g + 0.26, H_g + 0.66):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.02, bz), (0.14, 0.036, 0.036), M["metal_dark"], bevel=0.005, parent=pg)
    sign_box("Sign_CS_Side", (W / 2.0 + 0.05, 0.08, H_g + 0.08), (0.07, 0.72, 0.26), M["cs_side_sign"], M["maple_gold"], face_axis="x", parent=pg)

    # 5. Back Elevation 360° Craft (Retro Windows, Back Door, AC Units & 橘子洲 Neon Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"PZ_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.05), (0.30, 0.032, 0.36), M["window_lit_soft"], bevel=0.006, parent=pg)
        box_obj(f"PZ_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.03, z_u - 0.14), (0.36, 0.055, 0.034), M["pozi_steel_green"], bevel=0.006, parent=pg)
    box_obj("PZ_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.38, 0.042, 0.58), M["pozi_steel_green"], bevel=0.008, parent=pg)
    sign_box("Sign_CS_Back", (0.0, D / 2.0 + 0.06, 0.78), (0.72, 0.065, 0.25), M["cs_back_sign"], M["maple_orange"], face_axis="y", parent=pg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"PZ_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=pg)
        cyl_obj(f"PZ_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=pg)

    # 6. 4 Swaying Fiery Red Lanterns (Anim_Lantern_0..3) strictly inside y >= -0.96
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.16, H_g - 0.10), parent=pg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.064, 0.064, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.034, 0.020, M["aiwan_ridge"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.030, 0.020, M["aiwan_ridge"], vertices=10, parent=lg)

    return pg


# ---------------------------------------------------------------------------
# Changsha Street DNA: Retro-Crimson Shelter (RIGHT), 'CS' Totem & Yuelu Maples
# ---------------------------------------------------------------------------
def build_changsha_street_features(root, M):
    fg = make_empty("Changsha_Street_Features", parent=root)

    # 1. Retro-Crimson Bus Shelter on RIGHT sidewalk (3.44, 1.08)
    shg = make_empty("Retro_Crimson_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["yuelu_step"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["aiwan_crimson"], vertices=12, parent=shg)
    # Retro-crimson curved-trim canopy roof with golden fascia
    box_obj("Shelter_RoofMain", (0.0, -0.02, 0.90), (1.44, 0.62, 0.055), M["aiwan_crimson"], bevel=0.018, rotation=(math.radians(8), 0, 0), parent=shg)
    box_obj("Shelter_RoofTrim", (0.0,  0.26, 0.92), (1.46, 0.06, 0.045), M["aiwan_ridge"], bevel=0.010, parent=shg)
    box_obj("Shelter_RoofCap",  (0.0, -0.02, 0.94), (1.36, 0.14, 0.032), M["aiwan_emerald"], bevel=0.008, parent=shg)
    # Transit Map Lightbox
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["aiwan_crimson"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["pozi_ochre"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["aiwan_crimson"], bevel=0.005, parent=shg)

    # 2. Changsha Metro Fiery Red 'CS' Totem
    mg = make_empty("Changsha_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metro_crimson"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["pozi_cream"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked at x=3.56, y=-0.92 facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["pozi_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["metro_crimson"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Fiery Autumn Yuelu Red Maple Trees (岳麓红枫 — scarlet/orange/crimson canopies!)
    maple_mats = [M["maple_crimson"], M["maple_scarlet"], M["maple_orange"]]
    build_tree_generic("Tree_CS_Maple_FrontLeft", (-2.55, -3.35, 0.0), 0.98, M["tree_bark"], maple_mats, M, fg, bloom_mat=M["maple_gold"], seed=731, style="round")
    build_tree_generic("Tree_CS_Maple_BackLeft",  (-3.52, -0.45, 0.0), 0.92, M["tree_bark"], maple_mats, M, fg, bloom_mat=M["maple_crimson"], seed=732, style="round")
    build_tree_generic("Tree_CS_Maple_Right",     ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], maple_mats, M, fg, bloom_mat=M["maple_orange"], seed=733, style="round")
    return fg


def build_changsha_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_changsha_textures()
    M = create_changsha_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=7310, bush_accent_mat=M["maple_scarlet"])
    build_changsha_ifs_twins(root, M)
    build_aiwan_pavilion(root, M)
    build_pozi_street_arcade(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["metro_crimson"],
        portal_accent_mat=M["metro_crimson"],
        flower_mats=[M["maple_crimson"], M["maple_orange"], M["maple_gold"]],
        seed=7311,
    )
    build_changsha_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["aiwan_crimson"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Changsha Iconic Mint-Blue & Silver Taxi + Xiangjiang Crimson-White Shuttle
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_mint"],       M["taxi_silver"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["shuttle_crimson"], M["car_white"],   M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.22, 1.85, 6.20), loc2=(1.60, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="changsha",
        opts=opts,
        sky_top="#7eb4e8",
        sky_mid="#d8e6f5",
        sky_bot="#f7ede4",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_changsha_diorama()
