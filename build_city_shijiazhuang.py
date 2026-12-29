"""Shijiazhuang (石家庄) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Shijiazhuang TV Tower (石家庄电视塔) — iconic hollow-steel-lattice crimson-and-white
                hexagonal steel tower (z = 0..5.56) with dramatic cantilevered multi-tier hexagonal/spherical
                glass sky-decks (Mat_PA_Glass, Mat_CBD_LED_Gold, Mat_CBD_LED_Cyan, Mat_CBD_LED_Magenta) & tall spire
  - Back-Right: Zhengding Ancient City Yanghe Tower (正定古城阳和楼) — grand Song/Ming-style grey-brick
                arched city gate terrace base supporting a majestic 2-tier crimson-pillared grey-tiled pavilion
                with dramatic upturned eaves & '阳和楼' gold plaque (z = 0..3.18, y_max <= 2.24)
  - Front-Ctr:  Cotton Mill Industrial Brick & Beef Noodle Corner (石家庄红砖老厂与牛肉板面) — North-China
                red-brick industrial heritage loft with sawtooth skylight roofs, steel-frame multi-pane windows,
                cozy warm beef-noodle storefront, glowing neon electric guitar ('Rock Home Town'), outdoor stools
                (y >= -1.12), crisp signs (正宗板面 / 摇滚之城 / 石家庄 / 正定 / 棉纺厂), 360° back detail &
                4 swaying crimson lanterns (Anim_Lantern_0..3)
  - Elevated:   Shijiazhuang Metro crimson-red stripe elevated train + golden ginkgo viaduct planters
  - Street:     Red '石轨' metro totem, red-brick & glass bus shelter on LEFT sidewalk (-2.25, -3.25) safely
                clear of Anim_Pedestrian_1, lush North-China scholar trees (国槐) & golden ginkgo (银杏),
                mint-green & white Shijiazhuang taxi (Anim_Car_Taxi) & blue-white city shuttle (Anim_Car_KeiVan)

Outputs:
  models/shijiazhuang.blend, models/shijiazhuang.glb, models/shijiazhuang_preview.png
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
# Procedural Textures & Crisp Native CoreText Shijiazhuang Signage
# ---------------------------------------------------------------------------
def generate_shijiazhuang_textures():
    textures = generate_common_textures(seed=311, sidewalk_tint=(0.81, 0.80, 0.78))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 正宗板面
    textures["sjz_main_sign"] = make_cjk_sign_image(
        "Tex_SJZ_Main_Sign",
        "正宗板面",
        bg_hex="#8c1c1c",
        fg_hex="#ffe27a",
        border_hex="#f0b63a",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 摇滚之城
    textures["sjz_rock_sign"] = make_cjk_sign_image(
        "Tex_SJZ_Rock_Sign",
        "摇滚之城",
        bg_hex="#181c36",
        fg_hex="#ff54a8",
        border_hex="#3de8ff",
        width=192,
        height=512,
        vertical=True,
        font_style="sans",
    )
    # 3. Upper Right Projecting Sign (Mat_Neon_Cyan): 石家庄
    textures["sjz_city_sign"] = make_cjk_sign_image(
        "Tex_SJZ_City_Sign",
        "石家庄",
        bg_hex="#1c2738",
        fg_hex="#68f0ff",
        border_hex="#ffcf4d",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 正定
    textures["sjz_side_sign"] = make_cjk_sign_image(
        "Tex_SJZ_Side_Sign",
        "正定",
        bg_hex="#7a1b1e",
        fg_hex="#ffe694",
        border_hex="#dba53b",
        width=320,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 棉纺厂
    textures["sjz_back_sign"] = make_cjk_sign_image(
        "Tex_SJZ_Back_Sign",
        "棉纺厂",
        bg_hex="#6e2822",
        fg_hex="#f7edd6",
        border_hex="#d69c42",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Zhengding Yanghe Tower Plaque: 阳和楼
    textures["sjz_yanghe_sign"] = make_cjk_sign_image(
        "Tex_SJZ_Yanghe_Sign",
        "阳和楼",
        bg_hex="#162d47",
        fg_hex="#ffd95e",
        border_hex="#e6b03c",
        width=384,
        height=144,
        vertical=False,
        font_style="serif",
    )
    # 7. Red Shijiazhuang Metro Emblem Totem (Mat_Metro_Logo): 石轨
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_SJZ_Metro",
        "石轨",
        bg_hex="#c9222a",
        fg_hex="#ffffff",
        border_hex="#f7f5f0",
    )
    return textures


def create_shijiazhuang_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#bd8252", soil_dark_hex="#5c4d46", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Refine contract materials cleanly (remove old datablocks first to avoid .001 suffixes!)
    for k in ("pa_glass", "bamboo_glass", "pa_steel"):
        if k in M and M[k] is not None:
            bpy.data.materials.remove(M[k], do_unlink=True)

    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#235d8a"),
        roughness=0.13,
        metallic=0.25,
        specular=0.84,
        coat=0.58,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#2c5b7d"),
        roughness=0.15,
        metallic=0.22,
        specular=0.80,
        coat=0.52,
    )
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#eef2f7"),
        roughness=0.26,
        metallic=0.58,
        specular=0.70,
    )

    M.update({
        # Shijiazhuang TV Tower & Metro Crimson
        "sjz_crimson": make_mat("Mat_SJZ_Crimson", hex_col("#c9222a"), roughness=0.28, metallic=0.22, coat=0.48),
        "sjz_crimson_dark": make_mat("Mat_SJZ_Crimson_Dark", hex_col("#8c1920"), roughness=0.36, metallic=0.20),
        "sjz_tower_white": make_mat("Mat_SJZ_Tower_White", hex_col("#f2f4f8"), roughness=0.26, metallic=0.42, coat=0.32),

        # Zhengding Ancient City Yanghe Tower Song/Ming Palette
        "zd_grey_brick": make_mat("Mat_SJZ_Grey_Brick", hex_col("#7e848e"), roughness=0.78, specular=0.16),
        "zd_brick_dark": make_mat("Mat_SJZ_Brick_Dark", hex_col("#5a6069"), roughness=0.82),
        "zd_roof_tile": make_mat("Mat_SJZ_Roof_Tile", hex_col("#3e4754"), roughness=0.46, specular=0.30, coat=0.18),
        "zd_pillar_red": make_mat("Mat_SJZ_Pillar_Red", hex_col("#b52226"), roughness=0.40, coat=0.24),
        "zd_beam_gold": make_mat("Mat_SJZ_Beam_Gold", hex_col("#d9a238"), roughness=0.34, metallic=0.46),
        "zd_plaster": make_mat("Mat_SJZ_Plaster", hex_col("#efe5d2"), roughness=0.64),
        "zd_plaque": make_mat("Mat_SJZ_Yanghe_Plaque", hex_col("#162d47"), roughness=0.26, emission_strength=1.4 if night_mode else 0.14, image=textures["sjz_yanghe_sign"], image_emission=True),

        # Cotton Mill Industrial Red-Brick Loft & Beef Noodle Corner
        "mill_red_brick": make_mat("Mat_SJZ_Red_Brick", hex_col("#a83d30"), roughness=0.72, specular=0.16),
        "mill_brick_dark": make_mat("Mat_SJZ_Red_Brick_Dark", hex_col("#7d2b22"), roughness=0.76),
        "mill_concrete": make_mat("Mat_SJZ_Mill_Concrete", hex_col("#c8c2b8"), roughness=0.72),
        "mill_steel": make_mat("Mat_SJZ_Mill_Steel", hex_col("#272d36"), roughness=0.38, metallic=0.62),
        "noodle_chili": make_mat("Mat_SJZ_Noodle_Chili", hex_col("#d93b1c"), roughness=0.34),
        "noodle_bowl": make_mat("Mat_SJZ_Noodle_Bowl", hex_col("#f5eee0"), roughness=0.38),

        # Shijiazhuang Vehicles (Mint-Green & White Taxi + Blue-White Shuttle)
        "sjz_taxi_mint": make_mat("Mat_SJZ_Taxi_Mint", hex_col("#28b584"), roughness=0.22, coat=0.58),
        "sjz_shuttle_blue": make_mat("Mat_SJZ_Shuttle_Blue", hex_col("#2474c4"), roughness=0.24, coat=0.52),

        # North-China Golden Ginkgo & Scholar Trees
        "ginkgo_gold": make_mat("Mat_SJZ_Ginkgo_Gold", hex_col("#f0b526"), roughness=0.52),
        "ginkgo_amber": make_mat("Mat_SJZ_Ginkgo_Amber", hex_col("#de911e"), roughness=0.54),
        "scholar_green": make_mat("Mat_SJZ_Scholar_Green", hex_col("#337d3d"), roughness=0.62),
        "scholar_light": make_mat("Mat_SJZ_Scholar_Light", hex_col("#54a34c"), roughness=0.60),

        # Signage (exact WebGL emissive contract names!)
        "sjz_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#8c1c1c"), roughness=0.24, emission_strength=em_sign, image=textures["sjz_main_sign"], image_emission=True),
        "sjz_rock_sign": make_mat("Mat_PA_Sign", hex_col("#181c36"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["sjz_rock_sign"], image_emission=True),
        "sjz_city_sign": make_mat("Mat_Neon_Cyan", hex_col("#1c2738"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["sjz_city_sign"], image_emission=True),
        "sjz_side_sign": make_mat("Mat_Neon_Pink", hex_col("#7a1b1e"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["sjz_side_sign"], image_emission=True),
        "sjz_back_sign": make_mat("Mat_Neon_Purple", hex_col("#6e2822"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["sjz_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#c9222a"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Shijiazhuang TV Tower (石家庄电视塔 — Hollow Crimson-White Lattice)
# ---------------------------------------------------------------------------
def build_shijiazhuang_tv_tower(root, M):
    # Centered at (-2.38, 1.12, 0.0), hexagonal radius ~0.82 -> y_max <= 1.96 (well clear of viaduct!)
    tg = make_empty("Landmark_Shijiazhuang_TVTower", location=(-2.38, 1.12, 0.0), parent=root)

    # 1. Stepped Hexagonal Plaza Base & Modern Glass Pavilion Lobby (z = 0.0..0.52)
    cyl_obj("TVT_PlazaStep", (0.0, 0.0, 0.06), 0.86, 0.12, M["mill_concrete"], vertices=6, bevel=0.015, parent=tg)
    cyl_obj("TVT_LobbyCore", (0.0, 0.0, 0.28), 0.64, 0.34, M["pa_glass"], vertices=6, bevel=0.014, parent=tg)
    cyl_obj("TVT_LobbyGlow", (0.0, 0.0, 0.28), 0.56, 0.24, M["podium_glass"], vertices=6, parent=tg)
    cyl_obj("TVT_LobbyCap",  (0.0, 0.0, 0.47), 0.72, 0.065, M["sjz_tower_white"], vertices=6, bevel=0.012, parent=tg)
    cyl_obj("TVT_LobbyLED",  (0.0, 0.0, 0.51), 0.68, 0.022, M["cbd_led_gold"], vertices=6, parent=tg)

    # 2. Central Glowing Elevator Shaft Core (z = 0.48..4.32)
    cyl_obj("TVT_CoreShaft", (0.0, 0.0, 2.38), 0.17, 3.84, M["pa_glass"], vertices=6, parent=tg)
    for k in range(6):
        ang = (k / 6.0) * 2.0 * math.pi
        sx, sy = math.cos(ang) * 0.175, math.sin(ang) * 0.175
        lmat = M["cbd_led_gold"] if k % 2 == 0 else M["cbd_led_cyan"]
        tube_curve(f"TVT_CoreLED_{k}", [(sx, sy, 0.54), (sx, sy, 4.24)], 0.013, lmat, parent=tg, bevel_res=3)

    # 3. Iconic Hollow-Steel-Lattice Crimson-and-White Hexagonal Exoskeleton!
    # 6 tapering outer steel legs flaring cleanly out at the base, narrowing at waist, flaring slightly into upper sky-deck!
    z_rings = [0.46, 0.96, 1.48, 2.00, 2.52, 3.04, 3.48, 4.18]
    r_rings = [0.68, 0.56, 0.46, 0.38, 0.34, 0.32, 0.36, 0.28]

    # Build 6 continuous alternating crimson/white hollow lattice legs
    for leg_i in range(6):
        ang = (leg_i / 6.0) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        for seg_i in range(len(z_rings) - 1):
            p0 = (ca * r_rings[seg_i],     sa * r_rings[seg_i],     z_rings[seg_i])
            p1 = (ca * r_rings[seg_i + 1], sa * r_rings[seg_i + 1], z_rings[seg_i + 1])
            lmat = M["sjz_crimson"] if seg_i % 2 == 0 else M["sjz_tower_white"]
            tube_curve(f"TVT_Leg_{leg_i}_{seg_i}", [p0, p1], 0.032, lmat, parent=tg, bevel_res=4)

        # Anchor concrete-and-crimson buttress piers on plaza
        tube_curve(f"TVT_Foot_{leg_i}", [(ca * 0.78, sa * 0.78, 0.10), (ca * 0.68, sa * 0.68, 0.48)], 0.044, M["sjz_crimson"], parent=tg, bevel_res=4)

    # Horizontal hexagonal lattice rings & crisp X-bracing diagonals between adjacent legs!
    for ri in range(len(z_rings)):
        z = z_rings[ri]
        rad = r_rings[ri]
        rmat = M["sjz_tower_white"] if ri % 2 == 0 else M["sjz_crimson"]
        ring_pts = [(math.cos((k % 6) / 6.0 * 2.0 * math.pi) * rad, math.sin((k % 6) / 6.0 * 2.0 * math.pi) * rad, z) for k in range(7)]
        tube_curve(f"TVT_Ring_{ri}", ring_pts, 0.022, rmat, parent=tg, bevel_res=3)

        if ri < len(z_rings) - 1:
            z_next, r_next = z_rings[ri + 1], r_rings[ri + 1]
            dmat = M["sjz_tower_white"] if ri % 2 == 1 else M["sjz_crimson"]
            for k in range(6):
                a0 = (k / 6.0) * 2.0 * math.pi
                a1 = ((k + 1) / 6.0) * 2.0 * math.pi
                b0 = (math.cos(a0) * rad,    math.sin(a0) * rad,    z)
                b1 = (math.cos(a1) * rad,    math.sin(a1) * rad,    z)
                t0 = (math.cos(a0) * r_next, math.sin(a0) * r_next, z_next)
                t1 = (math.cos(a1) * r_next, math.sin(a1) * r_next, z_next)
                tube_curve(f"TVT_DiagA_{ri}_{k}", [b0, t1], 0.014, dmat, parent=tg, bevel_res=2)
                tube_curve(f"TVT_DiagB_{ri}_{k}", [b1, t0], 0.014, dmat, parent=tg, bevel_res=2)

    # 4. Dramatic Cantilevered Multi-Tier Glass Sky-Decks!
    # (a) Lower Cantilevered Sky-Pod at z = 2.08..2.44
    cyl_obj("TVT_Pod1_Under", (0.0, 0.0, 2.08), 0.38, 0.14, M["sjz_crimson"], vertices=6, radius2=0.58, parent=tg)
    cyl_obj("TVT_Pod1_Glass", (0.0, 0.0, 2.24), 0.58, 0.20, M["pa_glass"], vertices=6, parent=tg)
    cyl_obj("TVT_Pod1_Glow",  (0.0, 0.0, 2.24), 0.54, 0.12, M["window_lit_warm"], vertices=6, parent=tg)
    cyl_obj("TVT_Pod1_Cap",   (0.0, 0.0, 2.38), 0.62, 0.08, M["sjz_tower_white"], vertices=6, radius2=0.44, parent=tg)
    cyl_obj("TVT_Pod1_LED",   (0.0, 0.0, 2.36), 0.63, 0.024, M["cbd_led_gold"], vertices=6, parent=tg)

    # (b) Upper Grand Cantilevered Double-Tier Spherical/Hexagonal Observation Palace (z = 3.36..4.26)!
    cyl_obj("TVT_Pod2_Cone",  (0.0, 0.0, 3.44), 0.36, 0.24, M["sjz_crimson"], vertices=6, radius2=0.72, parent=tg)
    cyl_obj("TVT_Pod2_BeltL", (0.0, 0.0, 3.58), 0.75, 0.055, M["sjz_tower_white"], vertices=6, parent=tg)
    cyl_obj("TVT_Pod2_LED1",  (0.0, 0.0, 3.60), 0.77, 0.024, M["cbd_led_cyan"], vertices=6, parent=tg)
    # Main panoramic rotating sky-restaurant glass drum
    cyl_obj("TVT_Pod2_Glass1",(0.0, 0.0, 3.74), 0.72, 0.28, M["pa_glass"], vertices=12, parent=tg)
    cyl_obj("TVT_Pod2_Glow1", (0.0, 0.0, 3.74), 0.68, 0.16, M["window_lit_warm"], vertices=12, parent=tg)
    # 6 Radial Crimson Structural Ribs cradling the grand cantilevered sky-deck!
    for k in range(6):
        ang = (k / 6.0) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        tube_curve(f"TVT_DeckRib_{k}", [
            (ca * 0.36, sa * 0.36, 3.28),
            (ca * 0.76, sa * 0.76, 3.62),
            (ca * 0.74, sa * 0.74, 3.92),
            (ca * 0.46, sa * 0.46, 4.22),
        ], 0.024, M["sjz_crimson"], parent=tg, bevel_res=3)
    # Upper recessed panoramic observation ring + glowing crown rim
    cyl_obj("TVT_Pod2_MidRim",(0.0, 0.0, 3.92), 0.76, 0.065, M["sjz_tower_white"], vertices=12, parent=tg)
    cyl_obj("TVT_Pod2_LED2",  (0.0, 0.0, 3.94), 0.78, 0.024, M["cbd_led_gold"], vertices=12, parent=tg)
    cyl_obj("TVT_Pod2_Glass2",(0.0, 0.0, 4.06), 0.58, 0.22, M["pa_glass"], vertices=12, radius2=0.52, parent=tg)
    cyl_obj("TVT_Pod2_Glow2", (0.0, 0.0, 4.06), 0.54, 0.12, M["window_lit_soft"], vertices=12, parent=tg)
    cyl_obj("TVT_Pod2_Roof",  (0.0, 0.0, 4.22), 0.56, 0.14, M["sjz_crimson"], vertices=12, radius2=0.22, parent=tg)
    cyl_obj("TVT_Pod2_LED3",  (0.0, 0.0, 4.20), 0.58, 0.022, M["cbd_led_magenta"], vertices=12, parent=tg)

    # 5. Tall Crimson-and-White Banded Broadcast Spire (z = 4.28..5.58)!
    spire_segs = [
        (4.28, 4.56, 0.14, 0.10, M["sjz_tower_white"]),
        (4.56, 4.84, 0.10, 0.072, M["sjz_crimson"]),
        (4.84, 5.12, 0.072, 0.048, M["sjz_tower_white"]),
        (5.12, 5.36, 0.048, 0.026, M["sjz_crimson"]),
        (5.36, 5.56, 0.026, 0.010, M["sjz_tower_white"]),
    ]
    for si, (z0, z1, r1, r2, smat) in enumerate(spire_segs):
        cyl_obj(f"TVT_Spire_{si}", (0.0, 0.0, 0.5 * (z0 + z1)), r1, z1 - z0, smat, vertices=12, radius2=r2, parent=tg)
    cyl_obj("TVT_SpireDisc1", (0.0, 0.0, 4.66), 0.20, 0.028, M["sjz_tower_white"], vertices=12, parent=tg)
    cyl_obj("TVT_SpireDisc2", (0.0, 0.0, 5.04), 0.14, 0.024, M["cbd_led_cyan"], vertices=12, parent=tg)
    sphere_obj("TVT_SpireBeacon", (0.0, 0.0, 5.58), 0.036, M["bamboo_crown"], subdivisions=2, parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Landmark #2: Zhengding Ancient City Yanghe Tower (正定古城阳和楼)
# ---------------------------------------------------------------------------
def build_curved_eaves_roof(name, center_z, w_bot, d_bot, w_top, d_top, height, mat, parent, flare=0.12):
    """Build a crisp Song/Ming Chinese pavilion roof with upturned sweeping eaves corners."""
    bm = bmesh.new()
    hw_b, hd_b = w_bot * 0.5, d_bot * 0.5
    hw_t, hd_t = w_top * 0.5, d_top * 0.5
    z0 = center_z
    z_mid = center_z + height * 0.35
    z1 = center_z + height

    # Bottom flared eaves ring (corners lifted by `flare` for unmistakable upturned Chinese eaves!)
    b_ring = [
        bm.verts.new((-hw_b, -hd_b, z0 + flare)),
        bm.verts.new(( 0.0,  -hd_b * 0.94, z0)),
        bm.verts.new(( hw_b, -hd_b, z0 + flare)),
        bm.verts.new(( hw_b * 0.94, 0.0, z0)),
        bm.verts.new(( hw_b,  hd_b, z0 + flare)),
        bm.verts.new(( 0.0,   hd_b * 0.94, z0)),
        bm.verts.new((-hw_b,  hd_b, z0 + flare)),
        bm.verts.new((-hw_b * 0.94, 0.0, z0)),
    ]
    # Mid concave curve ring
    hw_m, hd_m = (hw_b + hw_t) * 0.44, (hd_b + hd_t) * 0.44
    m_ring = [
        bm.verts.new((-hw_m, -hd_m, z_mid)),
        bm.verts.new(( 0.0,  -hd_m, z_mid - 0.02)),
        bm.verts.new(( hw_m, -hd_m, z_mid)),
        bm.verts.new(( hw_m,  0.0,  z_mid - 0.02)),
        bm.verts.new(( hw_m,  hd_m, z_mid)),
        bm.verts.new(( 0.0,   hd_m, z_mid - 0.02)),
        bm.verts.new((-hw_m,  hd_m, z_mid)),
        bm.verts.new((-hw_m,  0.0,  z_mid - 0.02)),
    ]
    # Top ridge ring
    t_ring = [
        bm.verts.new((-hw_t, -hd_t, z1)),
        bm.verts.new(( 0.0,  -hd_t, z1)),
        bm.verts.new(( hw_t, -hd_t, z1)),
        bm.verts.new(( hw_t,  0.0,  z1)),
        bm.verts.new(( hw_t,  hd_t, z1)),
        bm.verts.new(( 0.0,   hd_t, z1)),
        bm.verts.new((-hw_t,  hd_t, z1)),
        bm.verts.new((-hw_t,  0.0,  z1)),
    ]
    bm.verts.ensure_lookup_table()
    n = 8
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([b_ring[i], b_ring[j], m_ring[j], m_ring[i]])
        bm.faces.new([m_ring[i], m_ring[j], t_ring[j], t_ring[i]])
    bm.faces.new(list(reversed(b_ring)))
    bm.faces.new(t_ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_zhengding_yanghe_tower(root, M):
    # Centered at (0.30, 1.54, 0.0), footprint 1.62 x 1.38 -> y_max = 1.54 + 0.69 = 2.23 <= 2.42!
    yg = make_empty("Landmark_Zhengding_Yanghe", location=(0.30, 1.54, 0.0), parent=root)

    # 1. Grand Song/Ming Grey-Brick Arched City Gate Terrace Base (z = 0.0..1.16)
    W_b, D_b, H_b = 1.56, 1.32, 1.12
    # Stepped granite foundation plinth
    box_obj("YH_Plinth", (0.0, 0.0, 0.06), (W_b + 0.12, D_b + 0.10, 0.12), M["mill_concrete"], bevel=0.016, parent=yg)

    # Build authentic vaulted city gate base with central & side piers so a warm arched gateway passes through!
    # Left & Right massive brick bastion piers + upper lintel bridge over the central arched gateway
    box_obj("YH_GatePier_L", (-0.50, 0.0, 0.56), (0.56, D_b, 0.96), M["zd_grey_brick"], bevel=0.020, parent=yg)
    box_obj("YH_GatePier_R", ( 0.50, 0.0, 0.56), (0.56, D_b, 0.96), M["zd_grey_brick"], bevel=0.020, parent=yg)
    box_obj("YH_GateBridge", ( 0.00, 0.0, 0.90), (0.52, D_b, 0.28), M["zd_grey_brick"], bevel=0.016, parent=yg)
    # Recessed dark vault interior + warm golden arch glow + curved stone voussoir arch rings on Front (-Y) & Back (+Y)
    box_obj("YH_VaultCore",  ( 0.00, 0.0, 0.42), (0.44, D_b - 0.10, 0.68), M["zd_brick_dark"], bevel=0.010, parent=yg)
    box_obj("YH_VaultGlowF", ( 0.00, -D_b * 0.44, 0.44), (0.36, 0.03, 0.52), M["window_lit_warm"], bevel=0.008, parent=yg)
    box_obj("YH_VaultGlowB", ( 0.00,  D_b * 0.44, 0.44), (0.36, 0.03, 0.52), M["window_lit_warm"], bevel=0.008, parent=yg)
    for ay_sign, sfx in ((-1.0, "F"), (1.0, "B")):
        ay = ay_sign * (D_b * 0.5 + 0.005)
        arch_pts = []
        for k in range(11):
            ang = math.pi * (k / 10.0)
            arch_pts.append((math.cos(ang) * 0.24, ay, 0.52 + math.sin(ang) * 0.24))
        tube_curve(f"YH_ArchRing_{sfx}", arch_pts, 0.034, M["mill_concrete"], parent=yg, bevel_res=3)
    # Side secondary blind arches on +X and -X walls (classic Zhengding Yanghe multi-arch symmetry!)
    for ax_sign, sfx in ((1.0, "R"), (-1.0, "L")):
        ax = ax_sign * (W_b * 0.5 + 0.006)
        box_obj(f"YH_SideArchRec_{sfx}", (ax, 0.0, 0.44), (0.04, 0.36, 0.52), M["zd_brick_dark"], bevel=0.008, parent=yg)
        box_obj(f"YH_SideArchGl_{sfx}",  (ax + ax_sign * 0.006, 0.0, 0.46), (0.02, 0.24, 0.36), M["window_lit_soft"], bevel=0.005, parent=yg)

    # Terrace top stone deck + crenellated Song/Ming city wall battlements (垛口) around perimeter!
    box_obj("YH_TerraceDeck", (0.0, 0.0, 1.12), (W_b + 0.08, D_b + 0.08, 0.09), M["mill_concrete"], bevel=0.015, parent=yg)
    for mx in (-0.72, -0.48, -0.24, 0.0, 0.24, 0.48, 0.72):
        box_obj(f"YH_MerlonF_{mx:.2f}", (mx, -D_b * 0.5 - 0.01, 1.22), (0.14, 0.075, 0.13), M["zd_grey_brick"], bevel=0.008, parent=yg)
        box_obj(f"YH_MerlonB_{mx:.2f}", (mx,  D_b * 0.5 + 0.01, 1.22), (0.14, 0.075, 0.13), M["zd_grey_brick"], bevel=0.008, parent=yg)
    for my in (-0.48, -0.24, 0.0, 0.24, 0.48):
        box_obj(f"YH_MerlonR_{my:.2f}", ( W_b * 0.5 + 0.01, my, 1.22), (0.075, 0.14, 0.13), M["zd_grey_brick"], bevel=0.008, parent=yg)
        box_obj(f"YH_MerlonL_{my:.2f}", (-W_b * 0.5 - 0.01, my, 1.22), (0.075, 0.14, 0.13), M["zd_grey_brick"], bevel=0.008, parent=yg)

    # 2. Tier 1 Pavilion: Crimson-Pillared Song/Ming Hall (z = 1.16..1.98)
    box_obj("YH_T1_Core", (0.0, 0.0, 1.54), (1.06, 0.84, 0.72), M["zd_plaster"], bevel=0.016, parent=yg)
    # Warm glowing lattice hall doors & windows on all 4 sides
    for tag, loc, dims in (
        ("F", (0.0, -0.425, 1.52), (0.76, 0.03, 0.46)),
        ("B", (0.0,  0.425, 1.52), (0.76, 0.03, 0.46)),
        ("R", ( 0.535, 0.0, 1.52), (0.03, 0.54, 0.46)),
        ("L", (-0.535, 0.0, 1.52), (0.03, 0.54, 0.46)),
    ):
        box_obj(f"YH_T1_Win_{tag}", loc, dims, M["window_lit_warm"], bevel=0.005, parent=yg)
    # Perimeter crimson lacquered round pillars + gilded dougong lintel beam
    for px in (-0.56, -0.28, 0.0, 0.28, 0.56):
        for py in (-0.46, 0.46):
            cyl_obj(f"YH_T1_Col_{px:.2f}_{py:.2f}", (px, py, 1.54), 0.032, 0.74, M["zd_pillar_red"], vertices=10, parent=yg)
    for py in (-0.20, 0.20):
        for px in (-0.56, 0.56):
            cyl_obj(f"YH_T1_ColS_{px:.2f}_{py:.2f}", (px, py, 1.54), 0.032, 0.74, M["zd_pillar_red"], vertices=10, parent=yg)
    box_obj("YH_T1_Dougong", (0.0, 0.0, 1.90), (1.22, 1.00, 0.095), M["zd_beam_gold"], bevel=0.012, parent=yg)

    # First-Tier Sweeping Upturned Grey-Tile Eaves (z = 1.94..2.26)
    build_curved_eaves_roof("YH_Roof_Tier1", 1.92, 1.58, 1.32, 0.96, 0.74, 0.34, M["zd_roof_tile"], yg, flare=0.11)

    # 3. Tier 2 Upper Pavilion: Recessed Crimson Gallery & Grand Xieshan Roof (z = 2.24..3.18)
    box_obj("YH_T2_Core", (0.0, 0.0, 2.48), (0.86, 0.64, 0.46), M["zd_pillar_red"], bevel=0.014, parent=yg)
    for tag, loc, dims in (
        ("F", (0.0, -0.325, 2.48), (0.58, 0.03, 0.28)),
        ("B", (0.0,  0.325, 2.48), (0.58, 0.03, 0.28)),
        ("R", ( 0.435, 0.0, 2.48), (0.03, 0.38, 0.28)),
        ("L", (-0.435, 0.0, 2.48), (0.03, 0.38, 0.28)),
    ):
        box_obj(f"YH_T2_Win_{tag}", loc, dims, M["window_lit_soft"], bevel=0.005, parent=yg)
    for px in (-0.46, -0.16, 0.16, 0.46):
        for py in (-0.35, 0.35):
            cyl_obj(f"YH_T2_Col_{px:.2f}_{py:.2f}", (px, py, 2.48), 0.026, 0.48, M["zd_pillar_red"], vertices=10, parent=yg)
    box_obj("YH_T2_Dougong", (0.0, 0.0, 2.71), (0.98, 0.76, 0.075), M["zd_beam_gold"], bevel=0.010, parent=yg)

    # Crisp Gold-on-Navy Heritage Plaque '阳和楼' hung proudly beneath Tier 2 front eaves!
    sign_box("YH_Plaque_Sign", (0.0, -0.40, 2.58), (0.48, 0.045, 0.19), M["zd_plaque"], M["zd_beam_gold"], face_axis="y", parent=yg)

    # Grand Sweeping Top Grey-Tile Roof + Imperial Ridge & Chiwen Finials (reaching z = 3.18!)
    build_curved_eaves_roof("YH_Roof_Tier2", 2.72, 1.38, 1.12, 0.56, 0.14, 0.38, M["zd_roof_tile"], yg, flare=0.12)
    box_obj("YH_Top_Ridge", (0.0, 0.0, 3.12), (0.62, 0.085, 0.065), M["zd_beam_gold"], bevel=0.012, parent=yg)
    for rx in (-0.30, 0.30):
        box_obj(f"YH_Chiwen_{rx:.2f}", (rx, 0.0, 3.16), (0.065, 0.09, 0.10), M["zd_beam_gold"], bevel=0.012, parent=yg)
    sphere_obj("YH_RidgePearl", (0.0, 0.0, 3.18), 0.040, M["cbd_led_gold"], subdivisions=2, parent=yg)

    return yg


# ---------------------------------------------------------------------------
# Hero Street Building: Cotton Mill Industrial Brick & Beef Noodle Corner
# ---------------------------------------------------------------------------
def build_cotton_mill_noodle_corner(root, M):
    # Centered at (-0.34, -0.20, 0.0), W = 2.08, D = 1.08 -> front wall y = -0.74, back wall y = +0.34
    # Strict safety: all awnings, tables, stools & lanterns stay at y_world >= -1.12!
    hg = make_empty("Hero_CottonMill_Noodles", location=(-0.34, -0.20, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.88

    # 1. Ground Floor: Red-Brick Industrial Base + Cozy Warm Beef Noodle Storefront (牛肉板面)
    box_obj("CM_Plinth",     (0.0, 0.02, 0.08), (W + 0.04, D + 0.02, 0.16), M["mill_concrete"], bevel=0.014, parent=hg)
    box_obj("CM_GroundCore", (0.0, 0.06, H_g / 2.0), (W - 0.04, D - 0.12, H_g), M["mill_red_brick"], bevel=0.018, parent=hg)
    # Warm glowing noodle kitchen counter & timber-steel doorway
    box_obj("CM_ShopWinL", (-0.54, -D / 2.0 + 0.01, 0.42), (0.64, 0.04, 0.48), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("CM_ShopWinR", ( 0.54, -D / 2.0 + 0.01, 0.42), (0.64, 0.04, 0.48), M["podium_glass"], bevel=0.008, parent=hg)
    box_obj("CM_ShopDoor", ( 0.00, -D / 2.0 + 0.00, 0.37), (0.30, 0.045, 0.60), M["mill_steel"], bevel=0.008, parent=hg)
    box_obj("CM_DoorGl",   ( 0.00, -D / 2.0 - 0.014, 0.42), (0.20, 0.022, 0.42), M["shop_interior"], bevel=0.004, parent=hg)
    # Industrial steel-frame window grid mullions on front noodle windows
    for wx in (-0.54, 0.54):
        box_obj(f"CM_WinFrame_{wx:.2f}", (wx, -D / 2.0 - 0.004, 0.42), (0.66, 0.025, 0.026), M["mill_steel"], bevel=0.004, parent=hg)
        box_obj(f"CM_WinMullV_{wx:.2f}", (wx, -D / 2.0 - 0.004, 0.42), (0.024, 0.025, 0.48), M["mill_steel"], bevel=0.004, parent=hg)
    # Heavy red-brick industrial pilasters
    for px in (-0.98, -0.19, 0.19, 0.98):
        box_obj(f"CM_PilasterG_{px:.2f}", (px, -D / 2.0 + 0.01, H_g / 2.0), (0.12, 0.12, H_g), M["mill_brick_dark"], bevel=0.012, parent=hg)

    # Charcoal-Steel & Crimson Industrial Awning (y_local = -0.70 -> y_world = -0.90 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["mill_steel"] if si % 2 == 0 else M["sjz_crimson"]
        box_obj(f"CM_Awning_{si}", (sx, -D / 2.0 - 0.10, H_g - 0.08), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Outdoor Beef Noodle Tables + Steaming Chili-Oil Noodle Bowls & Stools (y_world = -0.88 >= -1.12!)
    for idx, tx in enumerate((-0.62, 0.42)):
        ty = -D / 2.0 - 0.14
        box_obj(f"CM_TableTop_{idx}", (tx, ty, 0.195), (0.22, 0.18, 0.026), M["wood_dark"], bevel=0.006, parent=hg)
        cyl_obj(f"CM_TableLeg_{idx}", (tx, ty, 0.098), 0.020, 0.18, M["mill_steel"], vertices=10, parent=hg)
        # Steaming authentic Shijiazhuang Banmian (牛肉板面) bowl with bright chili oil!
        cyl_obj(f"CM_Bowl_{idx}",  (tx - 0.02, ty, 0.224), 0.044, 0.032, M["noodle_bowl"], vertices=14, parent=hg)
        cyl_obj(f"CM_Chili_{idx}", (tx - 0.02, ty, 0.242), 0.036, 0.008, M["noodle_chili"], vertices=12, parent=hg)
        for dx, smat in ((-0.140, M["stool_red"]), (0.140, M["mill_steel"])):
            cyl_obj(f"CM_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # 2. Second Story: Classic Cotton Mill Red-Brick Industrial Loft with Steel-Frame Multi-Pane Windows!
    z_u = H_g + H_u / 2.0
    box_obj("CM_UpperCore", (0.0, 0.0, z_u), (W, D, H_u), M["mill_red_brick"], bevel=0.020, parent=hg)
    box_obj("CM_ConcreteBelt1", (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.070), M["mill_concrete"], bevel=0.012, parent=hg)
    box_obj("CM_ConcreteBelt2", (0.0, 0.0, H_g + H_u + 0.02), (W + 0.08, D + 0.08, 0.075), M["mill_concrete"], bevel=0.014, parent=hg)

    # Wide black steel-frame loft windows (3 bays across front -Y)
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"CM_LoftWinF_{bi}", (bx, -D / 2.0 - 0.008, z_u + 0.02), (0.46, 0.040, 0.54), M["mill_steel"], bevel=0.006, parent=hg)
        box_obj(f"CM_LoftGl_{bi}",   (bx, -D / 2.0 - 0.018, z_u + 0.02), (0.38, 0.022, 0.46), wmat, bevel=0.004, parent=hg)
        # Multi-pane steel factory window muntins
        for mv in (-0.11, 0.11):
            box_obj(f"CM_LoftMV_{bi}_{mv:.2f}", (bx + mv, -D / 2.0 - 0.026, z_u + 0.02), (0.018, 0.014, 0.46), M["mill_steel"], bevel=0.002, parent=hg)
        for mh in (-0.09, 0.11):
            box_obj(f"CM_LoftMH_{bi}_{mh:.2f}", (bx, -D / 2.0 - 0.026, z_u + mh), (0.38, 0.014, 0.018), M["mill_steel"], bevel=0.002, parent=hg)

    # Right Elevation facing Road B: Loft industrial window + ground showcase
    box_obj("CM_SideWinU", (W / 2.0 + 0.008, 0.04, z_u + 0.02), (0.036, 0.48, 0.50), M["mill_steel"], bevel=0.006, parent=hg)
    box_obj("CM_SideGlU",  (W / 2.0 + 0.018, 0.04, z_u + 0.02), (0.022, 0.40, 0.42), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("CM_SideWinG", (W / 2.0 - 0.01,  0.06, 0.42),       (0.04,  0.46, 0.46), M["podium_glass"], bevel=0.008, parent=hg)

    # 3. Iconic Cotton Mill Sawtooth Industrial Factory Roofline + Rock Home Town Neon Electric Guitar!
    z_r = H_g + H_u + 0.06
    for si, sx in enumerate((-0.48, 0.48)):
        # Sculpted triangular sawtooth skylight bay (angled roof + glowing vertical north-light glass)
        bm = bmesh.new()
        bw, bd, bh = 0.46, D * 0.46, 0.40
        v0 = bm.verts.new((-bw, -bd, 0.0))
        v1 = bm.verts.new(( bw, -bd, 0.0))
        v2 = bm.verts.new(( bw,  bd, 0.0))
        v3 = bm.verts.new((-bw,  bd, 0.0))
        v4 = bm.verts.new((-bw, -bd, bh))
        v5 = bm.verts.new((-bw,  bd, bh))
        bm.faces.new([v3, v2, v1, v0])
        bm.faces.new([v0, v1, v4])
        bm.faces.new([v2, v3, v5])
        bm.faces.new([v0, v4, v5, v3])
        bm.faces.new([v1, v2, v5, v4])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        create_mesh_object(f"CM_Sawtooth_{si}", bm, M["mill_brick_dark"], location=(sx, 0.0, z_r), parent=hg, smooth=False)
        # Glowing industrial skylight strip on vertical sawtooth face
        box_obj(f"CM_SawGlass_{si}", (sx - bw - 0.008, 0.0, z_r + bh * 0.50), (0.024, D * 0.78, bh * 0.66), M["window_lit_soft"], bevel=0.004, parent=hg)
        box_obj(f"CM_SawCap_{si}",   (sx - bw, 0.0, z_r + bh + 0.02), (0.08, D * 0.94, 0.04), M["mill_steel"], bevel=0.006, parent=hg)

    # Mini Industrial Brick Smokestack Chimney on back-left roof corner
    cyl_obj("CM_MiniChimney", (-0.82, 0.32, z_r + 0.34), 0.085, 0.64, M["mill_red_brick"], vertices=12, radius2=0.062, parent=hg)
    cyl_obj("CM_ChimneyRim",  (-0.82, 0.32, z_r + 0.66), 0.078, 0.05, M["mill_concrete"], vertices=12, parent=hg)

    # Iconic 'Rock Home Town (摇滚之城)' Vibrant Electric Guitar Rooftop Sign mounted cleanly on front-right parapet!
    gg = make_empty("SJZ_Neon_Guitar", location=(0.54, -D / 2.0 + 0.08, z_r + 0.28), parent=hg)
    gg.rotation_euler = (0.0, math.radians(-28.0), 0.0)
    # Sturdy steel rooftop support stanchion
    cyl_obj("Guitar_Mount", (0.0, 0.0, -0.22), 0.022, 0.24, M["mill_steel"], vertices=8, parent=gg)
    # Unmistakable solid crimson-red electric guitar body + cream pickguard + glowing neon rim!
    sphere_obj("Guitar_BodyLow",  (0.0, 0.0, -0.08), (0.17, 0.042, 0.14), M["sjz_crimson"], subdivisions=2, parent=gg)
    sphere_obj("Guitar_BodyHigh", (0.0, 0.0,  0.07), (0.13, 0.042, 0.11), M["sjz_crimson"], subdivisions=2, parent=gg)
    box_obj("Guitar_Pickguard",   (0.03, -0.036, -0.02), (0.11, 0.016, 0.14), M["zd_plaster"], bevel=0.008, parent=gg)
    box_obj("Guitar_Bridge",      (0.0, -0.042, -0.10), (0.08, 0.014, 0.024), M["zd_beam_gold"], bevel=0.004, parent=gg)
    # Electric guitar fretboard neck + headstock + glowing cyan/magenta neon highlight tubes
    box_obj("Guitar_NeckBar",     (0.0, 0.0, 0.30), (0.055, 0.032, 0.36), M["mill_steel"], bevel=0.006, parent=gg)
    box_obj("Guitar_Headstock",   (0.02, 0.0, 0.50), (0.095, 0.034, 0.095), M["sjz_crimson"], bevel=0.010, parent=gg)
    tube_curve("Guitar_NeonRim",  [(-0.17, -0.035, -0.09), (-0.13, -0.035, 0.08), (0.0, -0.035, 0.15), (0.13, -0.035, 0.08), (0.17, -0.035, -0.09), (0.0, -0.035, -0.19), (-0.17, -0.035, -0.09)], 0.014, M["cbd_led_magenta"], parent=gg, bevel_res=3)
    tube_curve("Guitar_NeonNeck", [(0.0, -0.025, 0.12), (0.0, -0.025, 0.48)], 0.012, M["cbd_led_cyan"], parent=gg, bevel_res=3)

    # 4. Crisp Non-Mirrored Chinese Signboards via sign_box!
    # (a) Main Fascia: 正宗板面
    sign_box("Sign_SJZ_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.18, 0.07, 0.34), M["sjz_main_sign"], M["mill_steel"], face_axis="y", parent=hg)
    # (b) Left Projecting Vertical Neon: 摇滚之城
    sign_box("Sign_SJZ_Rock", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.46), (0.28, 0.08, 0.74), M["sjz_rock_sign"], M["mill_steel"], face_axis="y", parent=hg)
    for bz in (H_g + 0.24, H_g + 0.66):
        box_obj(f"Sign_Rock_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.030, 0.030), M["mill_steel"], bevel=0.005, parent=hg)
    # (c) Upper Right Projecting Sign: 石家庄
    sign_box("Sign_SJZ_City", (W / 2.0 + 0.33, -0.46, H_g + 0.72), (0.54, 0.072, 0.25), M["sjz_city_sign"], M["mill_steel"], face_axis="y", parent=hg)
    for bz in (H_g + 0.64, H_g + 0.80):
        box_obj(f"Sign_City_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.026, 0.026), M["mill_steel"], bevel=0.004, parent=hg)
    # (d) Side Street Plaque facing Road B: 正定
    sign_box("Sign_SJZ_Side", (W / 2.0 + 0.045, 0.12, H_g + 0.04), (0.07, 0.56, 0.26), M["sjz_side_sign"], M["zd_beam_gold"], face_axis="x", parent=hg)

    # 5. Back Elevation 360° Complete Detail (Industrial Loft Windows, Steel Door, AC Units & 棉纺厂 Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"CM_BackWin_{bx:.2f}",  (bx, D / 2.0 + 0.012, z_u + 0.02), (0.34, 0.036, 0.38), M["window_lit_soft"], bevel=0.008, parent=hg)
        box_obj(f"CM_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.030, z_u - 0.18), (0.40, 0.058, 0.036), M["mill_concrete"], bevel=0.006, parent=hg)
    box_obj("CM_BackDoor",     (0.0, D / 2.0 + 0.020, 0.34), (0.36, 0.04, 0.60), M["mill_steel"], bevel=0.008, parent=hg)
    box_obj("CM_BackDoorTrim", (0.0, D / 2.0 + 0.014, 0.35), (0.42, 0.03, 0.66), M["mill_concrete"], bevel=0.006, parent=hg)
    sign_box("Sign_SJZ_Back",  (0.28, D / 2.0 + 0.06, 0.82), (0.64, 0.065, 0.25), M["sjz_back_sign"], M["mill_concrete"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"CM_BackAC_{idx}",    (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=hg)
        cyl_obj(f"CM_BackACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.064, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Warm Crimson Lanterns (Anim_Lantern_0..3) strictly inside y_world >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.038, 0.020, M["zd_beam_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.034, 0.020, M["zd_beam_gold"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Shijiazhuang Street Features: Red-Brick LEFT Shelter, '石轨' Totem, Scholar & Ginkgo Trees
# ---------------------------------------------------------------------------
def build_shijiazhuang_street_features(root, M):
    fg = make_empty("Shijiazhuang_Street_Features", parent=root)

    # 1. Red-Brick & Steel-Glass Bus Shelter on LEFT sidewalk (-2.25, -3.25)
    #    (Width 1.32 -> x in [-2.91, -1.59], safely clear of Anim_Pedestrian_1 at (-0.92, -3.22) & Ped_0 at (-3.45, -3.52)!)
    shg = make_empty("SJZ_Brick_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.32, 0.54, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    # Red-brick end piers + dark industrial steel roof frame with sleek glass canopy
    for px in (-0.54, 0.54):
        box_obj(f"Shelter_BrickPier_{px:.2f}", (px, -0.18, 0.44), (0.11, 0.11, 0.84), M["mill_red_brick"], bevel=0.012, parent=shg)
    box_obj("Shelter_CanopyFrame", (0.0, -0.01, 0.89), (1.38, 0.58, 0.048), M["mill_steel"], bevel=0.014, rotation=(math.radians(-5), 0, 0), parent=shg)
    box_obj("Shelter_GlassTop",    (0.0, -0.01, 0.916), (1.26, 0.46, 0.020), M["bamboo_glass"], bevel=0.006, rotation=(math.radians(-5), 0, 0), parent=shg)
    box_obj("Shelter_RedBand",     (0.0,  0.26, 0.88), (1.38, 0.06, 0.068), M["sjz_crimson"], bevel=0.010, parent=shg)
    # Illuminated Transit Map Box facing Road A
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (0.98, 0.065, 0.60), M["mill_steel"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.86, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.86, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Warm timber-slat industrial bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.84, 0.18, 0.036), M["wood_dark"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["mill_steel"], bevel=0.005, parent=shg)

    # 2. Red Shijiazhuang Metro Emblem Totem ('石轨') at (-2.12, -0.94)
    mg = make_empty("SJZ_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["mill_steel"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["sjz_crimson"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["sjz_crimson"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked cleanly at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["zd_plaster"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["sjz_crimson"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush North-China Scholar Trees (国槐) & Golden Ginkgo (银杏) — clear of LEFT shelter & streetlamps!
    ginkgo_mats = [M["ginkgo_gold"], M["ginkgo_amber"]]
    scholar_mats = [M["scholar_green"], M["scholar_light"]]
    build_tree_generic("Tree_SJZ_Ginkgo_LeftPlaza",  (-3.36, -0.18, 0.0), 0.94, M["tree_bark"], ginkgo_mats,  M, fg, seed=3111, style="round")
    build_tree_generic("Tree_SJZ_Scholar_RightSide", ( 3.44,  1.15, 0.0), 0.96, M["tree_bark"], scholar_mats, M, fg, bloom_mat=M["ginkgo_gold"], seed=3112, style="round")
    build_tree_generic("Tree_SJZ_Ginkgo_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], ginkgo_mats,  M, fg, seed=3113, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_shijiazhuang_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_shijiazhuang_textures()
    M = create_shijiazhuang_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=3110, bush_accent_mat=M["ginkgo_gold"])
    build_shijiazhuang_tv_tower(root, M)
    build_zhengding_yanghe_tower(root, M)
    build_cotton_mill_noodle_corner(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["sjz_crimson"],
        portal_accent_mat=M["sjz_crimson"],
        flower_mats=[M["ginkgo_gold"], M["sjz_crimson"], M["ginkgo_amber"]],
        seed=3114,
    )
    build_shijiazhuang_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["mill_steel"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.12, 2.48, 0.0)

    # Signature Shijiazhuang Vehicles:
    #   - Mint-Green & White Shijiazhuang Taxi (石家庄薄荷绿白出租车)
    #   - Blue & White City Shuttle Van (石家庄蓝白公交微巴)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["sjz_taxi_mint"],    M["car_white"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["sjz_shuttle_blue"], M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.18, 2.05, 6.02), loc2=(1.60, 2.55, 4.58))

    setup_studio_and_export(
        root,
        city_slug="shijiazhuang",
        opts=opts,
        sky_top="#78b0e6",
        sky_mid="#d2e4f4",
        sky_bot="#f4ece2",
        ortho_scale=13.6,
        target_z=1.82,
    )


if __name__ == "__main__":
    build_shijiazhuang_diorama()
