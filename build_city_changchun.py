"""Changchun (长春) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Jilin Radio & TV Tower / Changchun Landmark Tower (长春电视塔/龙翔国际) — sleek silver-glass
                & white sculptural broadcast/skyscraper tower (z = 0..5.38, Mat_PA_Glass & Mat_Bamboo_Glass)
                with 4 sweeping architectural fins & glowing multi-ring observation crown (Mat_CBD_LED_Gold/Cyan/Magenta)
  - Back-Right: Changchun Historic Manchurian-Style Pavilion Hall (长影旧址/伪满皇宫同德殿风格黄瓦红柱殿) —
                distinctive historic glossy yellow-glazed upturned hipped roof (z = 0..3.25, y_max <= 2.45)
                over pale buff-brick colonial-classical crimson-column colonnade facade & central clock pediment
  - Front-Ctr:  Hongqi Street Retro Cinema & Street-Food Corner (红旗街复古影城咖啡铺) — warm red-brick &
                cream Art-Deco cinema-inspired corner café with glowing vintage marquee lights, outdoor benches
                (y >= -1.12), crisp Chinese signs (长春电影 / 红旗街 / 54路 / 锅包肉), complete 360° back
                facade & 4 warm vintage lanterns (Anim_Lantern_0..3)
  - Elevated:   Iconic Changchun Route 54 Vintage Forest-Green & Cream Tram livery (with brass trim & roof
                pantograph!) on the elevated viaduct + autumn-gold & pine viaduct planters
  - Street:     Forest-green '54路' transit totem, forest-green vintage tram shelter on LEFT (-2.25, -3.25),
                lush autumn golden poplar & Northeast pine trees, vibrant grass-green & silver Changchun taxi
                (Anim_Car_Taxi) & classic crimson FAW Hongqi-inspired retro shuttle (Anim_Car_KeiVan)

Outputs:
  models/changchun.blend, models/changchun.glb, models/changchun_preview.png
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
    numpy_to_blender_image,
    draw_circle,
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
# Procedural Geometry & Texture Helpers: Clock Pediment & Yellow Upturned Roof
# ---------------------------------------------------------------------------
def make_heritage_clock_image(name="Tex_CC_Clock_Face"):
    """Crisp vintage heritage clock dial for the historic pavilion central pediment."""
    w, h = 256, 256
    img = np.zeros((h, w, 4), dtype=np.float32)
    img[..., :3] = (0.18, 0.16, 0.14)
    img[..., 3] = 1.0
    draw_circle(img, 0.50, 0.50, 0.49, (0.78, 0.62, 0.24))
    draw_circle(img, 0.50, 0.50, 0.43, (0.99, 0.97, 0.90))
    draw_circle(img, 0.50, 0.50, 0.39, (0.92, 0.89, 0.80))
    draw_circle(img, 0.50, 0.50, 0.37, (0.99, 0.97, 0.92))

    dark = (0.12, 0.14, 0.18)
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        cx = 0.50 + math.cos(ang) * 0.31
        cy = 0.50 + math.sin(ang) * 0.31
        draw_circle(img, cx, cy, 0.036 if k % 3 == 0 else 0.022, dark)

    yy, xx = np.mgrid[0:h, 0:w]
    nx, ny = xx / float(w), yy / float(h)

    def draw_seg(x0, y0, x1, y1, half_w, col):
        vx, vy = x1 - x0, y1 - y0
        l2 = vx * vx + vy * vy
        t = np.clip(((nx - x0) * vx + (ny - y0) * vy) / max(l2, 1e-6), 0.0, 1.0)
        dx, dy = nx - (x0 + t * vx), ny - (y0 + t * vy)
        dist = np.sqrt(dx * dx + dy * dy) - half_w
        alpha = np.clip(0.5 - dist * w * 0.85, 0.0, 1.0)
        for c in range(3):
            img[..., c] = img[..., c] * (1.0 - alpha) + col[c] * alpha

    draw_seg(0.50, 0.50, 0.50 - 0.17, 0.50 + 0.12, 0.024, dark)
    draw_seg(0.50, 0.50, 0.50 + 0.24, 0.50 + 0.14, 0.017, dark)
    draw_circle(img, 0.50, 0.50, 0.044, (0.76, 0.56, 0.20))
    return numpy_to_blender_image(name, img)


def build_round_clock_disc(name, center, radius, mat, parent, segments=24):
    """Outward -Y facing circular clock dial with exact circular UV mapping."""
    bm = bmesh.new()
    cx, cy, cz = center
    verts = []
    for k in range(segments):
        ang = (k / segments) * 2.0 * math.pi
        verts.append(bm.verts.new((cx + math.cos(ang) * radius, cy, cz + math.sin(ang) * radius)))
    bm.verts.ensure_lookup_table()
    face = bm.faces.new(verts)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for k, loop in enumerate(face.loops):
        ang = (k / segments) * 2.0 * math.pi
        loop[uv_layer].uv = (0.5 + 0.5 * math.cos(ang), 0.5 + 0.5 * math.sin(ang))
    face.normal_update()
    if face.normal.y > 0:
        bmesh.ops.reverse_faces(bm, faces=[face])
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_imperial_hipped_roof(name, location, width, depth, height, mat_roof, mat_ridge, parent, flare=0.14, top_ratio_w=0.42, top_ratio_d=0.16):
    """Build a distinctive Manchurian/Imperial yellow-glazed upturned hipped roof."""
    rg = make_empty(name, location=location, parent=parent)
    bm = bmesh.new()
    hw, hd = width * 0.5, depth * 0.5

    def make_ring(rw, rd, z_mid, z_lift):
        return [
            bm.verts.new((-rw, -rd, z_mid + z_lift)),
            bm.verts.new((0.0, -rd, z_mid)),
            bm.verts.new(( rw, -rd, z_mid + z_lift)),
            bm.verts.new(( rw, 0.0, z_mid)),
            bm.verts.new(( rw,  rd, z_mid + z_lift)),
            bm.verts.new((0.0,  rd, z_mid)),
            bm.verts.new((-rw,  rd, z_mid + z_lift)),
            bm.verts.new((-rw, 0.0, z_mid)),
        ]

    r0 = make_ring(hw + flare, hd + flare * 0.85, 0.0, flare * 0.58)
    r1 = make_ring(hw * 0.74,  hd * 0.72,        height * 0.44, flare * 0.10)
    r2 = make_ring(hw * top_ratio_w, hd * top_ratio_d, height, 0.0)
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(r0)))
    for ra, rb in ((r0, r1), (r1, r2)):
        for i in range(8):
            j = (i + 1) % 8
            bm.faces.new([ra[i], ra[j], rb[j], rb[i]])
    bm.faces.new(r2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_Tiles", bm, mat_roof, parent=rg, smooth=False)

    ridge_w = width * top_ratio_w + 0.04
    box_obj(f"{name}_Ridge", (0.0, 0.0, height + 0.024), (ridge_w, 0.056, 0.050), mat_ridge, bevel=0.008, parent=rg)
    for sx in (-1.0, 1.0):
        box_obj(f"{name}_EndOrb_{sx:.0f}", (sx * (ridge_w * 0.5 + 0.015), 0.0, height + 0.052), (0.048, 0.050, 0.075), mat_ridge, bevel=0.008, parent=rg)
        for sy in (-1.0, 1.0):
            p_top = (sx * hw * top_ratio_w, sy * hd * top_ratio_d, height + 0.012)
            p_mid = (sx * hw * 0.74, sy * hd * 0.72, height * 0.45)
            p_tip = (sx * (hw + flare), sy * (hd + flare * 0.85), flare * 0.62)
            tube_curve(f"{name}_Hip_{sx:.0f}_{sy:.0f}", [p_top, p_mid, p_tip], 0.016, mat_ridge, parent=rg, bevel_res=2)
    return rg


# ---------------------------------------------------------------------------
# Textures & Native CoreText Changchun Chinese Signboards
# ---------------------------------------------------------------------------
def generate_changchun_textures():
    textures = generate_common_textures(seed=431, sidewalk_tint=(0.82, 0.81, 0.79))
    textures["cc_clock"] = make_heritage_clock_image("Tex_CC_Clock_Face")

    # 1. Main Cinema Marquee Fascia (Mat_Qilou_Sign): 长春电影
    textures["cc_main_sign"] = make_cjk_sign_image(
        "Tex_CC_Main_Sign",
        "长春电影",
        bg_hex="#821622",
        fg_hex="#ffe88e",
        border_hex="#eab83e",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Vertical Left Blade Sign (Mat_PA_Sign): 红旗街
    textures["cc_vert_sign"] = make_cjk_sign_image(
        "Tex_CC_Vert_Sign",
        "红旗街",
        bg_hex="#185438",
        fg_hex="#fff0ba",
        border_hex="#e6b842",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    # 3. Side Sign facing Road B (Mat_Neon_Cyan): 54路
    textures["cc_side_sign"] = make_cjk_sign_image(
        "Tex_CC_Side_Sign",
        "54路",
        bg_hex="#195c3c",
        fg_hex="#fff4d2",
        border_hex="#e6be4a",
        width=360,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Back 360° Alley Sign (Mat_Neon_Pink): 锅包肉
    textures["cc_back_sign"] = make_cjk_sign_image(
        "Tex_CC_Back_Sign",
        "锅包肉",
        bg_hex="#8c2418",
        fg_hex="#ffeb96",
        border_hex="#f0a838",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Changchun Route 54 Forest-Green Emblem Totem (Mat_Metro_Logo): 54路
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_CC_Tram54",
        "54路",
        bg_hex="#1c6642",
        fg_hex="#fff4d0",
        border_hex="#e4b842",
    )
    return textures


def create_changchun_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#a87c52", soil_dark_hex="#54443c", night_mode=night_mode)
    em_sign = 2.4 if night_mode else 0.16

    # Sleek silver-blue skyscraper glass & vintage cream tram body (replace in-place for exact GLB names!)
    bpy.data.materials.remove(M["pa_glass"], do_unlink=True)
    bpy.data.materials.remove(M["bamboo_glass"], do_unlink=True)
    bpy.data.materials.remove(M["train_body"], do_unlink=True)
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#2e668f"),
        roughness=0.12,
        metallic=0.30,
        specular=0.86,
        coat=0.60,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#3e7ca6"),
        roughness=0.14,
        metallic=0.25,
        specular=0.82,
        coat=0.56,
    )
    # Route 54 Vintage Cream Tram body (overrides default white train body for unmistakable tram livery!)
    M["train_body"] = make_mat("Mat_Train_Body", hex_col("#f5ebd0"), roughness=0.26, metallic=0.12, coat=0.42)

    M.update({
        # Changchun Tower White Architectural Fins
        "cc_tower_white": make_mat("Mat_CC_Tower_White", hex_col("#f0f3f7"), roughness=0.28, metallic=0.25, coat=0.30),

        # Historic Manchurian-Style Pavilion Hall (黄瓦红柱同德殿/长影风格)
        "cc_yellow_tile": make_mat("Mat_CC_Yellow_Tile", hex_col("#e0a41c"), roughness=0.22, metallic=0.22, specular=0.74, coat=0.60),
        "cc_yellow_ridge": make_mat("Mat_CC_Yellow_Ridge", hex_col("#f0c438"), roughness=0.26, metallic=0.55, coat=0.40),
        "cc_buff_brick": make_mat("Mat_CC_Buff_Brick", hex_col("#e4d2ad"), roughness=0.66, specular=0.18),
        "cc_hall_red": make_mat("Mat_CC_Hall_Red", hex_col("#a62624"), roughness=0.44, coat=0.20),
        "cc_hall_cream": make_mat("Mat_CC_Hall_Cream", hex_col("#f5efe2"), roughness=0.56),
        "cc_hall_jade": make_mat("Mat_CC_Hall_Jade", hex_col("#1f6b56"), roughness=0.46),
        "cc_clock_face": make_mat(
            "Mat_CC_Clock_Face",
            hex_col("#faf6e8"),
            roughness=0.22,
            emission_strength=1.9 if night_mode else 0.16,
            image=textures["cc_clock"],
            image_emission=True,
        ),

        # Hongqi Street Retro Cinema & Art-Deco Café
        "cc_cinema_brick": make_mat("Mat_CC_Cinema_Brick", hex_col("#a83e30"), roughness=0.68, specular=0.18),
        "cc_cinema_crimson": make_mat("Mat_CC_Cinema_Crimson", hex_col("#851824"), roughness=0.38, coat=0.26),
        "cc_brass": make_mat("Mat_CC_Brass", hex_col("#dca832"), roughness=0.26, metallic=0.76, specular=0.72),

        # Signage (exact WebGL emissive contract names!)
        "cc_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#821622"), roughness=0.24, emission_strength=em_sign, image=textures["cc_main_sign"], image_emission=True),
        "cc_vert_sign": make_mat("Mat_PA_Sign", hex_col("#185438"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["cc_vert_sign"], image_emission=True),
        "cc_side_sign": make_mat("Mat_Neon_Cyan", hex_col("#195c3c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["cc_side_sign"], image_emission=True),
        "cc_back_sign": make_mat("Mat_Neon_Pink", hex_col("#8c2418"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["cc_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#1c6642"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Route 54 Forest-Green Tram, Grass-Green Changchun Taxi & Crimson FAW Hongqi Shuttle
        "cc_tram_green": make_mat("Mat_CC_Tram_Green", hex_col("#1d6642"), roughness=0.26, metallic=0.16, coat=0.50),
        "cc_taxi_green": make_mat("Mat_CC_Taxi_Green", hex_col("#2aa84e"), roughness=0.22, coat=0.56),
        "cc_taxi_silver": make_mat("Mat_CC_Taxi_Silver", hex_col("#e4e9ef"), roughness=0.24, metallic=0.45, coat=0.52),
        "cc_hongqi_red": make_mat("Mat_CC_Hongqi_Red", hex_col("#a61624"), roughness=0.20, metallic=0.24, coat=0.64),
        "cc_hongqi_cream": make_mat("Mat_CC_Hongqi_Cream", hex_col("#f2e5c6"), roughness=0.26, coat=0.50),

        # Lush Autumn Golden Poplar & Northeast Pine Foliage
        "poplar_gold": make_mat("Mat_CC_Poplar_Gold", hex_col("#eba824"), roughness=0.56),
        "poplar_sun": make_mat("Mat_CC_Poplar_Sun", hex_col("#f5cc42"), roughness=0.54),
        "poplar_amber": make_mat("Mat_CC_Poplar_Amber", hex_col("#d47c22"), roughness=0.58),
        "pine_deep": make_mat("Mat_CC_Pine_Deep", hex_col("#1f5e3e"), roughness=0.66),
        "pine_mid": make_mat("Mat_CC_Pine_Mid", hex_col("#2f7d52"), roughness=0.64),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Jilin Radio & TV Tower / Changchun Landmark Tower (长春电视塔/龙翔国际)
# ---------------------------------------------------------------------------
def build_changchun_landmark_tower(root, M):
    # Centered at (-2.40, 1.08, 0.0), max radius 0.78 -> y_max = 1.86 <= 2.45!
    tg = make_empty("Landmark_Changchun_Tower", location=(-2.40, 1.08, 0.0), parent=root)

    # 1. Sculptural Stepped Broadcast Plaza Podium (z = 0.0 .. 0.62)
    cyl_obj("CC_Plinth", (0.0, 0.0, 0.07), 0.78, 0.14, M["cc_hall_cream"], vertices=16, bevel=0.014, parent=tg)
    cyl_obj("CC_Podium", (0.0, 0.0, 0.34), 0.66, 0.42, M["cc_tower_white"], vertices=16, bevel=0.015, parent=tg)
    cyl_obj("CC_Podium_Glass", (0.0, 0.0, 0.34), 0.675, 0.24, M["podium_glass"], vertices=16, parent=tg)
    cyl_obj("CC_Podium_Cap", (0.0, 0.0, 0.58), 0.70, 0.08, M["pa_steel"], vertices=16, bevel=0.012, parent=tg)

    # 2. Sleek Faceted Silver-Glass Core Shaft + 4 Sweeping White Sculptural Buttress Fins (z = 0.60 .. 3.16)
    cyl_obj("CC_Shaft_Lower", (0.0, 0.0, 1.28), 0.42, 1.38, M["bamboo_glass"], vertices=12, radius2=0.35, parent=tg)
    cyl_obj("CC_Shaft_Upper", (0.0, 0.0, 2.54), 0.35, 1.24, M["pa_glass"], vertices=12, radius2=0.28, parent=tg)

    # Horizontal warm lit broadcast/office window bands around the faceted glass shaft
    for row_i, wz in enumerate((0.92, 1.20, 1.48, 1.76, 2.04, 2.32, 2.60, 2.86)):
        t = (wz - 0.60) / 2.56
        wr = 0.42 * (1.0 - t) + 0.28 * t + 0.008
        wmat = M["window_lit_warm"] if row_i % 2 == 0 else M["window_lit_soft"]
        cyl_obj(f"CC_ShaftWin_{row_i}", (0.0, 0.0, wz), wr, 0.068, wmat, vertices=12, parent=tg)

    # 4 Sweeping Sculptural White Architectural Buttress Ribs + Cyan/Gold Vertical LED Spines!
    for k in range(4):
        ang = (k / 4.0) * 2.0 * math.pi + math.pi / 4.0
        ca, sa = math.cos(ang), math.sin(ang)
        # Sculpted tapering fin curve from base plinth up into the multi-ring observation crown
        pts_fin = [
            (ca * 0.64, sa * 0.64, 0.58),
            (ca * 0.52, sa * 0.52, 1.35),
            (ca * 0.42, sa * 0.42, 2.25),
            (ca * 0.34, sa * 0.34, 3.12),
        ]
        tube_curve(f"CC_ButtressFin_{k}", pts_fin, 0.068, M["cc_tower_white"], parent=tg, bevel_res=3, radii=[1.25, 1.0, 0.85, 0.72])
        # Luminous vertical LED ridge along the outer crest of each sculptural fin!
        pts_led = [(x * 1.08, y * 1.08, z) for (x, y, z) in pts_fin]
        lmat = M["cbd_led_cyan"] if k % 2 == 0 else M["cbd_led_gold"]
        tube_curve(f"CC_FinLED_{k}", pts_led, 0.016, lmat, parent=tg, bevel_res=2)

    # 3. Iconic Glowing Multi-Ring Observation Crown (z = 3.10 .. 4.08)!
    # Lower orbital ring + warm/cyan neon halo
    cyl_obj("CC_Crown_Neck",    (0.0, 0.0, 3.14), 0.30, 0.14, M["pa_steel"], vertices=20, radius2=0.52, parent=tg)
    cyl_obj("CC_Crown_Ring1",   (0.0, 0.0, 3.24), 0.64, 0.075, M["cc_tower_white"], vertices=24, bevel=0.014, parent=tg)
    cyl_obj("CC_Crown_LED1",    (0.0, 0.0, 3.28), 0.658, 0.032, M["cbd_led_gold"], vertices=24, parent=tg)
    # Main panoramic sky-pod observation deck (Mat_PA_Glass + warm interior band + vertical silver fins)
    cyl_obj("CC_Crown_Glass1",  (0.0, 0.0, 3.44), 0.56, 0.28, M["pa_glass"], vertices=24, radius2=0.59, parent=tg)
    cyl_obj("CC_Crown_Warm1",   (0.0, 0.0, 3.44), 0.578, 0.09, M["window_lit_warm"], vertices=24, parent=tg)
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        box_obj(f"CC_CrownMull_{k}", (math.cos(ang) * 0.58, math.sin(ang) * 0.58, 3.44), (0.032, 0.032, 0.30), M["pa_steel"], bevel=0.005, rotation=(0, 0, ang), parent=tg)
    # Middle wide cantilevered orbital ring + electric cyan LED halo!
    cyl_obj("CC_Crown_Ring2",   (0.0, 0.0, 3.62), 0.68, 0.080, M["cc_tower_white"], vertices=24, bevel=0.016, parent=tg)
    cyl_obj("CC_Crown_LED2",    (0.0, 0.0, 3.665), 0.695, 0.034, M["cbd_led_cyan"], vertices=24, parent=tg)
    # Upper glass broadcast lounge & third orbital magenta/gold crown ring!
    cyl_obj("CC_Crown_Glass2",  (0.0, 0.0, 3.80), 0.45, 0.22, M["pa_glass"], vertices=20, radius2=0.40, parent=tg)
    cyl_obj("CC_Crown_Ring3",   (0.0, 0.0, 3.94), 0.50, 0.068, M["cc_tower_white"], vertices=20, bevel=0.012, parent=tg)
    cyl_obj("CC_Crown_LED3",    (0.0, 0.0, 3.98), 0.515, 0.030, M["cbd_led_magenta"], vertices=20, parent=tg)
    cyl_obj("CC_Crown_Cap",     (0.0, 0.0, 4.04), 0.38, 0.08, M["pa_steel"], vertices=16, radius2=0.20, parent=tg)

    # 4. Sleek Tapering Silver-White Broadcast Spire (z = 4.08 .. 5.38)
    cyl_obj("CC_Spire_Base", (0.0, 0.0, 4.30), 0.14, 0.44, M["cc_tower_white"], vertices=14, radius2=0.085, parent=tg)
    cyl_obj("CC_Spire_Mid",  (0.0, 0.0, 4.74), 0.082, 0.48, M["pa_steel"], vertices=12, radius2=0.042, parent=tg)
    cyl_obj("CC_Spire_Top",  (0.0, 0.0, 5.16), 0.040, 0.40, M["cc_tower_white"], vertices=10, radius2=0.010, parent=tg)
    for ci, (cz, cr) in enumerate(((4.48, 0.19), (4.86, 0.13))):
        cyl_obj(f"CC_SpireRing_{ci}", (0.0, 0.0, cz), cr, 0.024, M["cbd_led_gold"], vertices=16, parent=tg)
    sphere_obj("CC_Spire_Beacon", (0.0, 0.0, 5.38), 0.036, M["bamboo_crown"], subdivisions=2, parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Landmark #2: Changchun Historic Pavilion Hall (长影旧址/同德殿风格黄瓦红柱殿)
# ---------------------------------------------------------------------------
def build_changchun_historic_hall(root, M):
    # Centered at (0.26, 1.48, 0.0), plinth 1.62 x 1.38 -> y_max = 2.17 <= 2.45!
    hg = make_empty("Landmark_Changchun_Hall", location=(0.26, 1.48, 0.0), parent=root)

    # 1. Grand Raised Pale-Granite Ceremonial Terrace & Steps (z = 0.0 .. 0.20)
    box_obj("Hall_Terrace", (0.0, 0.0, 0.085), (1.62, 1.38, 0.17), M["cc_hall_cream"], bevel=0.018, parent=hg)
    box_obj("Hall_StepsF",  (0.0, -0.71, 0.065), (0.58, 0.14, 0.13), M["cc_hall_cream"], bevel=0.010, parent=hg)
    box_obj("Hall_StepsB",  (0.0,  0.71, 0.065), (0.48, 0.10, 0.13), M["cc_hall_cream"], bevel=0.010, parent=hg)

    # 2. 2-Story Pale Buff-Brick Colonial-Classical Building Body + Crimson Colonnade (z = 0.17 .. 1.66)
    W, D, H = 1.40, 1.10, 1.48
    z_b = 0.17
    box_obj("Hall_Body", (0.0, 0.0, z_b + H * 0.5), (W, D, H), M["cc_buff_brick"], bevel=0.018, parent=hg)
    # Crisp cream stone horizontal belt courses & entablature frieze
    box_obj("Hall_PlinthBand", (0.0, 0.0, z_b + 0.08), (W + 0.04, D + 0.04, 0.12), M["cc_hall_cream"], bevel=0.010, parent=hg)
    box_obj("Hall_MidBelt",    (0.0, 0.0, z_b + 0.74), (W + 0.06, D + 0.06, 0.065), M["cc_hall_cream"], bevel=0.010, parent=hg)
    box_obj("Hall_FriezeJade", (0.0, 0.0, z_b + H - 0.08), (W + 0.05, D + 0.05, 0.12), M["cc_hall_jade"], bevel=0.008, parent=hg)
    box_obj("Hall_TopCornice", (0.0, 0.0, z_b + H + 0.01), (W + 0.12, D + 0.12, 0.075), M["cc_hall_cream"], bevel=0.014, parent=hg)

    # Symmetrical Heritage Crimson Columns along Front (-Y), Back (+Y) & Sides!
    for cx in (-0.64, -0.32, 0.32, 0.64):
        cyl_obj(f"Hall_ColF_{cx:.2f}", (cx, -D / 2.0 - 0.045, z_b + H * 0.48), 0.042, H - 0.10, M["cc_hall_red"], vertices=14, parent=hg)
        box_obj(f"Hall_ColBaseF_{cx:.2f}", (cx, -D / 2.0 - 0.045, z_b + 0.08), (0.11, 0.11, 0.14), M["cc_hall_cream"], bevel=0.008, parent=hg)
        cyl_obj(f"Hall_ColB_{cx:.2f}", (cx,  D / 2.0 + 0.040, z_b + H * 0.48), 0.038, H - 0.10, M["cc_hall_red"], vertices=12, parent=hg)
    for cy in (-0.36, 0.0, 0.36):
        cyl_obj(f"Hall_ColR_{cy:.2f}", ( W / 2.0 + 0.040, cy, z_b + H * 0.48), 0.038, H - 0.10, M["cc_hall_red"], vertices=12, parent=hg)
        cyl_obj(f"Hall_ColL_{cy:.2f}", (-W / 2.0 - 0.040, cy, z_b + H * 0.48), 0.038, H - 0.10, M["cc_hall_red"], vertices=12, parent=hg)

    # Tall Recessed Heritage Windows across all 4 facades (full 360°!)
    for floor_i, wz in enumerate((z_b + 0.42, z_b + 1.08)):
        wmat = M["window_lit_warm"] if floor_i == 0 else M["window_lit_soft"]
        for wx in (-0.48, 0.48):
            box_obj(f"Hall_WinF_{floor_i}_{wx:.2f}", (wx, -D / 2.0 - 0.008, wz), (0.20, 0.030, 0.34), M["cc_hall_cream"], bevel=0.005, parent=hg)
            box_obj(f"Hall_GlF_{floor_i}_{wx:.2f}",  (wx, -D / 2.0 - 0.016, wz), (0.14, 0.020, 0.27), wmat, bevel=0.003, parent=hg)
            box_obj(f"Hall_WinB_{floor_i}_{wx:.2f}", (wx,  D / 2.0 + 0.008, wz), (0.20, 0.030, 0.34), M["cc_hall_cream"], bevel=0.005, parent=hg)
            box_obj(f"Hall_GlB_{floor_i}_{wx:.2f}",  (wx,  D / 2.0 + 0.016, wz), (0.14, 0.020, 0.27), wmat, bevel=0.003, parent=hg)
        for wy in (-0.18, 0.18):
            box_obj(f"Hall_WinR_{floor_i}_{wy:.2f}", ( W / 2.0 + 0.008, wy, wz), (0.030, 0.20, 0.34), M["cc_hall_cream"], bevel=0.005, parent=hg)
            box_obj(f"Hall_GlR_{floor_i}_{wy:.2f}",  ( W / 2.0 + 0.016, wy, wz), (0.020, 0.14, 0.27), wmat, bevel=0.003, parent=hg)
            box_obj(f"Hall_WinL_{floor_i}_{wy:.2f}", (-W / 2.0 - 0.008, wy, wz), (0.030, 0.20, 0.34), M["cc_hall_cream"], bevel=0.005, parent=hg)
            box_obj(f"Hall_GlL_{floor_i}_{wy:.2f}",  (-W / 2.0 - 0.016, wy, wz), (0.020, 0.14, 0.27), wmat, bevel=0.003, parent=hg)

    # Central Projecting Portico Entrance + Classical Clock Pediment!
    box_obj("Hall_Portico_Body", (0.0, -D / 2.0 - 0.07, z_b + 0.72), (0.56, 0.16, 1.44), M["cc_hall_cream"], bevel=0.014, parent=hg)
    box_obj("Hall_Portal_Door",  (0.0, -D / 2.0 - 0.145, z_b + 0.36), (0.30, 0.04, 0.56), M["cc_hall_red"], bevel=0.008, parent=hg)
    box_obj("Hall_Portal_Glow",  (0.0, -D / 2.0 - 0.158, z_b + 0.40), (0.20, 0.02, 0.38), M["window_lit_warm"], bevel=0.004, parent=hg)
    # Upper central heritage balcony window
    box_obj("Hall_Portico_Win",  (0.0, -D / 2.0 - 0.148, z_b + 1.06), (0.24, 0.03, 0.32), M["window_lit_warm"], bevel=0.005, parent=hg)
    # Classical Clock Pediment rising cleanly above central portico!
    box_obj("Hall_Clock_Pediment", (0.0, -D / 2.0 - 0.07, z_b + H + 0.15), (0.58, 0.18, 0.34), M["cc_hall_cream"], bevel=0.016, parent=hg)
    box_obj("Hall_Clock_Cap",      (0.0, -D / 2.0 - 0.07, z_b + H + 0.34), (0.64, 0.22, 0.065), M["cc_yellow_tile"], bevel=0.012, parent=hg)
    cyl_obj("Hall_Clock_Bezel",    (0.0, -D / 2.0 - 0.162, z_b + H + 0.16), 0.135, 0.030, M["cc_brass"], vertices=24, rotation=(math.radians(90), 0, 0), parent=hg)
    build_round_clock_disc("Hall_Clock_Dial", (0.0, -D / 2.0 - 0.180, z_b + H + 0.16), 0.118, M["cc_clock_face"], hg, segments=24)

    # 3. Distinctive Glossy Yellow-Glazed Upturned Hipped Roof + Raised Pavilion Crown (z = 1.66 .. 3.25)!
    build_imperial_hipped_roof(
        "Hall_Lower_YellowRoof",
        (0.0, 0.0, z_b + H + 0.04),
        W + 0.14,
        D + 0.12,
        0.58,
        M["cc_yellow_tile"],
        M["cc_yellow_ridge"],
        hg,
        flare=0.14,
        top_ratio_w=0.52,
        top_ratio_d=0.46,
    )
    # Raised central pavilion turret (crimson columns + glowing clerestory windows + green-gold frieze)
    box_obj("Hall_Pavilion_Drum", (0.0, 0.0, 2.40), (0.76, 0.62, 0.38), M["cc_hall_red"], bevel=0.014, parent=hg)
    box_obj("Hall_Pavilion_GlowF", (0.0, -0.315, 2.40), (0.52, 0.025, 0.18), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("Hall_Pavilion_GlowB", (0.0,  0.315, 2.40), (0.52, 0.025, 0.18), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("Hall_Pavilion_GlowR", ( 0.385, 0.0, 2.40), (0.025, 0.40, 0.18), M["window_lit_soft"], bevel=0.004, parent=hg)
    box_obj("Hall_Pavilion_GlowL", (-0.385, 0.0, 2.40), (0.025, 0.40, 0.18), M["window_lit_soft"], bevel=0.004, parent=hg)
    box_obj("Hall_Pavilion_Frieze", (0.0, 0.0, 2.57), (0.80, 0.66, 0.065), M["cc_hall_jade"], bevel=0.008, parent=hg)

    # Upper Imperial Yellow-Glazed Upturned Pavilion Roof reaching z ≈ 3.25!
    build_imperial_hipped_roof(
        "Hall_Upper_YellowRoof",
        (0.0, 0.0, 2.60),
        0.84,
        0.68,
        0.52,
        M["cc_yellow_tile"],
        M["cc_yellow_ridge"],
        hg,
        flare=0.14,
        top_ratio_w=0.38,
        top_ratio_d=0.12,
    )
    # Gilded rooftop finial ornament
    sphere_obj("Hall_Roof_Finial", (0.0, 0.0, 3.20), 0.048, M["cc_brass"], subdivisions=2, parent=hg)
    cyl_obj("Hall_Roof_Pin", (0.0, 0.0, 3.26), 0.012, 0.10, M["cc_brass"], vertices=8, radius2=0.004, parent=hg)

    return hg


# ---------------------------------------------------------------------------
# Hero Street Building: Hongqi Street Retro Cinema & Café (红旗街复古影城咖啡铺)
# ---------------------------------------------------------------------------
def build_hongqi_retro_cinema(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.12, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # Marquee, benches & lanterns strictly inside y >= -1.12!
    cg = make_empty("Hero_Hongqi_RetroCinema", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.12, 1.08
    H_g, H_u = 0.76, 0.94

    # 1. Ground Floor: Art-Deco Cream & Red-Brick Cinema Lobby + Vintage Marquee Canopy!
    box_obj("CC_Shop_Base", (0.0, 0.0, 0.06), (W + 0.04, D + 0.04, 0.12), M["cc_hall_cream"], bevel=0.012, parent=cg)
    box_obj("CC_Shop_Ground", (0.0, 0.0, H_g / 2.0 + 0.03), (W, D, H_g - 0.06), M["cc_cinema_brick"], bevel=0.018, parent=cg)

    # Rounded retro ticket box-office & glowing cinema café display windows
    for idx, wx in enumerate((-0.66, 0.66)):
        box_obj(f"CC_CafeFrame_{idx}", (wx, -D / 2.0 - 0.012, 0.42), (0.56, 0.042, 0.48), M["cc_hall_cream"], bevel=0.008, parent=cg)
        box_obj(f"CC_CafeGlass_{idx}", (wx, -D / 2.0 - 0.022, 0.42), (0.48, 0.024, 0.40), M["podium_glass"] if idx == 0 else M["shop_interior"], bevel=0.005, parent=cg)
        box_obj(f"CC_CafeMull_{idx}",  (wx, -D / 2.0 - 0.030, 0.42), (0.022, 0.016, 0.40), M["cc_brass"], bevel=0.003, parent=cg)
    # Central cinema ticket-booth entrance
    box_obj("CC_Ticket_Arch", (0.0, -D / 2.0 - 0.016, 0.39), (0.44, 0.055, 0.62), M["cc_brass"], bevel=0.010, parent=cg)
    box_obj("CC_Ticket_Door", (0.0, -D / 2.0 - 0.026, 0.37), (0.34, 0.032, 0.54), M["cc_cinema_crimson"], bevel=0.006, parent=cg)
    box_obj("CC_Ticket_Glow", (0.0, -D / 2.0 - 0.034, 0.43), (0.22, 0.020, 0.34), M["shop_interior"], bevel=0.004, parent=cg)

    # Vintage Illuminated Cinema Marquee Canopy (outer edge y_local = -0.78 -> y_world = -1.00 >= -1.12!)
    box_obj("CC_Marquee_Deck", (0.0, -D / 2.0 - 0.12, H_g - 0.02), (1.76, 0.24, 0.10), M["cc_cinema_crimson"], bevel=0.014, parent=cg)
    box_obj("CC_Marquee_Trim", (0.0, -D / 2.0 - 0.12, H_g + 0.035), (1.80, 0.26, 0.030), M["cc_brass"], bevel=0.006, parent=cg)
    # Row of glowing vintage marquee light bulbs along the canopy front & sides!
    for bi in range(11):
        bx = -0.75 + bi * 0.15
        sphere_obj(f"CC_MarqueeBulb_{bi}", (bx, -D / 2.0 - 0.248, H_g - 0.02), 0.020, M["lamp_glow"], subdivisions=2, parent=cg)

    # Outdoor Retro Wooden Cinema Benches & Café Table (y_local = -0.70 -> y_world = -0.92 >= -1.12!)
    for idx, bx in enumerate((-0.72, 0.42)):
        by = -D / 2.0 - 0.16
        box_obj(f"CC_BenchSeat_{idx}", (bx, by, 0.14), (0.34, 0.13, 0.028), M["wood_dark"], bevel=0.006, parent=cg)
        box_obj(f"CC_BenchBack_{idx}", (bx, by + 0.055, 0.22), (0.34, 0.024, 0.12), M["wood_dark"], bevel=0.005, parent=cg)
        for lx in (-0.13, 0.13):
            box_obj(f"CC_BenchLeg_{idx}_{lx:.2f}", (bx + lx, by, 0.07), (0.026, 0.11, 0.13), M["cc_tram_green"], bevel=0.004, parent=cg)

    # 2. Upper Floor: Red-Brick & Cream Art-Deco Cinema Facade with Stepped Crown Pediment!
    z_u = H_g + H_u / 2.0
    box_obj("CC_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["cc_cinema_brick"], bevel=0.020, parent=cg)
    box_obj("CC_Mid_Band",   (0.0, 0.0, H_g + 0.03), (W + 0.08, D + 0.08, 0.07), M["cc_hall_cream"], bevel=0.014, parent=cg)
    box_obj("CC_Top_Band",   (0.0, 0.0, H_g + H_u + 0.02), (W + 0.10, D + 0.10, 0.08), M["cc_hall_cream"], bevel=0.016, parent=cg)

    # Vertical Art-Deco fluted cream stone pilasters
    for px in (-0.98, -0.34, 0.34, 0.98):
        box_obj(f"CC_ArtPilF_{px:.2f}", (px, -D / 2.0 - 0.022, z_u + 0.04), (0.11, 0.055, H_u + 0.10), M["cc_hall_cream"], bevel=0.010, parent=cg)
    for py in (-0.42, 0.42):
        box_obj(f"CC_ArtPilR_{py:.2f}", (W / 2.0 + 0.020, py, z_u), (0.050, 0.10, H_u), M["cc_hall_cream"], bevel=0.010, parent=cg)

    # Tall glowing Art-Deco cinema hall upper windows
    for wi, wx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if wi != 1 else M["window_lit_soft"]
        box_obj(f"CC_UpWinF_{wi}", (wx, -D / 2.0 - 0.010, z_u + 0.04), (0.38, 0.036, 0.50), M["cc_hall_cream"], bevel=0.008, parent=cg)
        box_obj(f"CC_UpGlF_{wi}",  (wx, -D / 2.0 - 0.020, z_u + 0.04), (0.30, 0.022, 0.42), wmat, bevel=0.004, parent=cg)
        box_obj(f"CC_UpMullV_{wi}", (wx, -D / 2.0 - 0.028, z_u + 0.04), (0.020, 0.014, 0.42), M["cc_tram_green"], bevel=0.002, parent=cg)
        box_obj(f"CC_UpMullH_{wi}", (wx, -D / 2.0 - 0.028, z_u + 0.10), (0.30, 0.014, 0.020), M["cc_tram_green"], bevel=0.002, parent=cg)

    # Side-right elevation facing Road B
    box_obj("CC_SideWinU", (W / 2.0 + 0.010, 0.0, z_u + 0.04), (0.036, 0.44, 0.48), M["cc_hall_cream"], bevel=0.008, parent=cg)
    box_obj("CC_SideGlU",  (W / 2.0 + 0.020, 0.0, z_u + 0.04), (0.022, 0.36, 0.40), M["window_lit_warm"], bevel=0.004, parent=cg)
    box_obj("CC_SideWinG", (W / 2.0 + 0.010, 0.0, 0.42), (0.036, 0.46, 0.42), M["podium_glass"], bevel=0.008, parent=cg)

    # 3. Stepped Art-Deco Cinema Rooftop Parapet, Crown Pediment & Vintage Film-Reel Emblem!
    z_r = H_g + H_u + 0.06
    box_obj("CC_Roof_Deck", (0.0, 0.0, z_r + 0.02), (W - 0.08, D - 0.08, 0.06), M["viaduct_concrete"], bevel=0.010, parent=cg)
    box_obj("CC_Parapet_F", (0.0, -D / 2.0 + 0.04, z_r + 0.12), (W + 0.02, 0.10, 0.22), M["cc_cinema_brick"], bevel=0.012, parent=cg)
    box_obj("CC_Parapet_B", (0.0,  D / 2.0 - 0.04, z_r + 0.09), (W + 0.02, 0.09, 0.16), M["cc_cinema_brick"], bevel=0.012, parent=cg)
    box_obj("CC_Parapet_L", (-W / 2.0 + 0.04, 0.0, z_r + 0.09), (0.09, D - 0.08, 0.16), M["cc_cinema_brick"], bevel=0.012, parent=cg)
    box_obj("CC_Parapet_R", ( W / 2.0 - 0.04, 0.0, z_r + 0.09), (0.09, D - 0.08, 0.16), M["cc_cinema_brick"], bevel=0.012, parent=cg)
    # Art-Deco stepped cinema pediment crown + brass film-reel sculpture!
    box_obj("CC_DecoCrown_1", (0.0, -D / 2.0 + 0.04, z_r + 0.28), (1.06, 0.12, 0.14), M["cc_hall_cream"], bevel=0.012, parent=cg)
    box_obj("CC_DecoCrown_2", (0.0, -D / 2.0 + 0.04, z_r + 0.39), (0.58, 0.13, 0.10), M["cc_cinema_crimson"], bevel=0.012, parent=cg)
    # Miniature sculptural twin brass cinema film reels on rooftop crown!
    for rx in (-0.14, 0.14):
        cyl_obj(f"CC_FilmReel_{rx:.2f}", (rx, -D / 2.0 + 0.04, z_r + 0.50), 0.11, 0.042, M["cc_brass"], vertices=18, rotation=(math.radians(90), 0, 0), parent=cg)
        cyl_obj(f"CC_FilmHub_{rx:.2f}",  (rx, -D / 2.0 + 0.04, z_r + 0.50), 0.042, 0.052, M["metal_dark"], vertices=12, rotation=(math.radians(90), 0, 0), parent=cg)
    # Rooftop projection-booth penthouse & AC
    box_obj("CC_ProjHouse", (-0.42, 0.12, z_r + 0.16), (0.54, 0.42, 0.26), M["cc_hall_cream"], bevel=0.014, parent=cg)
    box_obj("CC_RoofAC",    ( 0.44, 0.14, z_r + 0.11), (0.26, 0.18, 0.16), M["ac_white"], bevel=0.012, parent=cg)

    # 4. Crisp CoreText Chinese Signboards (sign_box — non-mirrored!)
    sign_box("Sign_CC_Main", (0.0, -D / 2.0 - 0.16, H_g + 0.14), (1.22, 0.07, 0.34), M["cc_main_sign"], M["cc_brass"], face_axis="y", parent=cg)
    sign_box("Sign_CC_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.46), (0.28, 0.08, 0.72), M["cc_vert_sign"], M["cc_brass"], face_axis="y", parent=cg)
    for bz in (H_g + 0.24, H_g + 0.68):
        box_obj(f"Sign_VertBrk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=cg)
    sign_box("Sign_CC_Side", (W / 2.0 + 0.045, 0.04, H_g + 0.04), (0.07, 0.62, 0.26), M["cc_side_sign"], M["cc_brass"], face_axis="x", parent=cg)

    # 5. Complete 360° Back Elevation (Windows, Stage Door, AC Units & 锅包肉 Sign)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"CC_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=cg)
        box_obj(f"CC_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.15), (0.36, 0.06, 0.036), M["cc_hall_cream"], bevel=0.006, parent=cg)
    box_obj("CC_BackDoorTrim", (0.0, D / 2.0 + 0.016, 0.36), (0.44, 0.04, 0.64), M["cc_hall_cream"], bevel=0.008, parent=cg)
    box_obj("CC_BackDoor",     (0.0, D / 2.0 + 0.026, 0.34), (0.34, 0.04, 0.56), M["cc_tram_green"], bevel=0.008, parent=cg)
    sign_box("Sign_CC_Back", (0.30, D / 2.0 + 0.06, 0.80), (0.64, 0.065, 0.25), M["cc_back_sign"], M["cc_brass"], face_axis="y", parent=cg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"CC_BackAC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=cg)
        cyl_obj(f"CC_BackACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=cg)

    # 6. Four Warm Vintage Cinema Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.19, H_g - 0.06), parent=cg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["cc_brass"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.064, 0.064, 0.082), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["cc_brass"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["cc_brass"], vertices=10, parent=lg)

    return cg


# ---------------------------------------------------------------------------
# Changchun Street Features: Route 54 Left Tram Shelter, 54路 Totem & Autumn Trees
# ---------------------------------------------------------------------------
def build_changchun_street_features(root, M):
    fg = make_empty("Changchun_Street_Features", parent=root)

    # 1. Forest-Green Vintage Route 54 Tram Shelter on LEFT sidewalk (-2.25, -3.25)
    #    Width 1.28 -> x in [-2.89, -1.61], clear of Ped_0 (-3.45) & Ped_1 (-0.92)!
    shg = make_empty("CC_Tram54_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.28, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.54, 0.54):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["cc_tram_green"], vertices=12, parent=shg)
        cyl_obj(f"Shelter_BrassCollar_{px:.2f}", (px, -0.18, 0.82), 0.038, 0.04, M["cc_brass"], vertices=12, parent=shg)
    # Vintage forest-green & cream pitched tram canopy with brass crest rail!
    box_obj("Shelter_CanopyLow",  (0.0, -0.02, 0.89), (1.36, 0.60, 0.060), M["cc_tram_green"], bevel=0.016, parent=shg)
    box_obj("Shelter_CanopyBand", (0.0, -0.02, 0.945), (1.28, 0.48, 0.055), M["cc_hall_cream"], bevel=0.014, parent=shg)
    box_obj("Shelter_CanopyCrest",(0.0, -0.02, 0.995), (1.16, 0.24, 0.045), M["cc_brass"], bevel=0.010, parent=shg)
    # Illuminated Transit Map Box
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (0.98, 0.065, 0.60), M["cc_tram_green"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.86, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.86, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Vintage wooden tram bench
    box_obj("Shelter_BenchSeat", (0.0, 0.05, 0.17), (0.84, 0.18, 0.036), M["wood_dark"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.05, 0.09), (0.04, 0.14, 0.15), M["cc_tram_green"], bevel=0.005, parent=shg)

    # 2. Changchun Route 54 Forest-Green '54路' Emblem Totem at (-2.12, -0.94)
    mg = make_empty("CC_Tram54_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["cc_tram_green"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["cc_brass"], face_axis="y", parent=mg)

    # 3. Street Beverage Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["cc_hall_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["cc_tram_green"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute", (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Autumn Golden Poplar & Northeast Pine Trees (clear of streetlamps, shelter & pedestrians!)
    poplar_mats = [M["poplar_gold"], M["poplar_sun"], M["poplar_amber"]]
    pine_mats = [M["pine_deep"], M["pine_mid"]]
    build_tree_generic("Tree_Poplar_LeftPlaza", (-3.34, -0.20, 0.0), 0.98, M["tree_bark"], poplar_mats, M, fg, seed=4311, style="round")
    build_tree_generic("Tree_Pine_RightSide",   ( 3.46,  1.28, 0.0), 0.94, M["tree_bark"], pine_mats,   M, fg, seed=4312, style="pine")
    build_tree_generic("Tree_Poplar_RightFront",( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], poplar_mats, M, fg, seed=4313, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_changchun_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_changchun_textures()
    M = create_changchun_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=431, bush_accent_mat=M["poplar_gold"])
    build_changchun_landmark_tower(root, M)
    build_changchun_historic_hall(root, M)
    build_hongqi_retro_cinema(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["cc_tram_green"],
        portal_accent_mat=M["cc_brass"],
        flower_mats=[M["poplar_gold"], M["poplar_sun"], M["poplar_amber"]],
        seed=432,
    )
    # Enhance the Route 54 Vintage Tram with brass belt trim & classic diamond roof pantograph!
    for c_idx in range(3):
        car = bpy.data.objects.get(f"Train_Car_{c_idx}")
        if car is not None:
            box_obj(f"Tram_BrassTrim_{c_idx}", (0.0, 0.0, 0.262), (1.576, 0.556, 0.022), M["cc_brass"], bevel=0.004, parent=car)
            if c_idx == 1:
                # Vintage tram brass roof pantograph on middle car!
                tube_curve("Tram_Panto_L", [(-0.18, 0.0, 0.66), (0.0, 0.0, 0.80), (0.18, 0.0, 0.66)], 0.012, M["cc_brass"], parent=car, bevel_res=2)
                box_obj("Tram_Panto_Shoe", (0.0, 0.0, 0.805), (0.05, 0.32, 0.018), M["cc_brass"], bevel=0.004, parent=car)

    build_changchun_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["cc_tram_green"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Changchun Vehicles:
    #   - Vibrant Grass-Green & Silver Changchun Taxi (长春绿银出租车)
    #   - Classic Crimson FAW Hongqi-Inspired Retro Shuttle (一汽红旗复古红白车)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["cc_taxi_green"], M["cc_taxi_silver"],  M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["cc_hongqi_red"], M["cc_hongqi_cream"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    # Clouds well clear of Changchun Tower (-2.40, 1.08, z=5.38) & Historic Hall (0.26, 1.48, z=3.25)!
    build_standard_clouds(root, M, loc1=(-4.15, 2.00, 5.62), loc2=(1.68, 2.55, 4.40))

    setup_studio_and_export(
        root,
        city_slug="changchun",
        opts=opts,
        sky_top="#72aee6",
        sky_mid="#cfe5f7",
        sky_bot="#f5efe2",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_changchun_diorama()
