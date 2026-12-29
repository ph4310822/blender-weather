"""Chongqing (重庆) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Raffles City Chaotianmen (重庆来福士「朝天扬帆」) — 3 curved sail-shaped sapphire-silver glass towers
                linked dramatically near the top by the iconic horizontal curved Crystal Skybridge ("水晶连廊")
                glowing with cyan/gold LEDs
  - Back-Right: Hongyadong Stilted Cliff Pavilion (洪崖洞吊脚楼) — 4-tier cascading dark-wood & crimson-eave Bayu
                stilted architecture perched on terraced mountain-stone arches, glowing warmly golden
  - Front-Ctr:  Chongqing Mountain-City Old Hotpot House (重庆老火锅馆) — Bayu grey-brick & crimson timber eaves,
                outdoor yuan-yang bubbling hotpot tables, 4 swaying red lanterns, crisp CoreText signs
                (重庆火锅 / 洪崖洞 / 解放碑 / 山城巷) & 360° back courtyard wall
  - Elevated:   Chongqing Monorail Line 2 (white + vibrant emerald-green stripe) + camellia viaduct planters
  - Street:     Chongqing Bright Yellow "Ferrari" Taxi (#f5c218) + red-white mountain shuttle, CRT green-gold Metro
                totem, terraced dark-timber Bayu bus shelter on RIGHT sidewalk (3.44, 1.08), mountain camellia &
                yellow-banyan trees, warm red-sandstone soil base

Outputs:
  models/chongqing.blend, models/chongqing.glb, models/chongqing_preview.png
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


def generate_chongqing_textures():
    textures = generate_common_textures(seed=1023, sidewalk_tint=(0.80, 0.77, 0.74))

    # Crisp macOS CoreText CJK signs (non-mirrored sRGB)
    textures["cq_main_sign"] = make_cjk_sign_image(
        "Tex_CQ_Main_Sign",
        "重庆火锅",
        bg_hex="#7a1116",
        fg_hex="#ffe266",
        border_hex="#f2b830",
        width=576,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["cq_vert_sign"] = make_cjk_sign_image(
        "Tex_CQ_Vert_Sign",
        "洪崖洞",
        bg_hex="#4e1015",
        fg_hex="#ffdf6b",
        border_hex="#e6a82e",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    textures["cq_side_sign"] = make_cjk_sign_image(
        "Tex_CQ_Side_Sign",
        "解放碑",
        bg_hex="#61171c",
        fg_hex="#fff0b8",
        border_hex="#f0b63a",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["cq_back_sign"] = make_cjk_sign_image(
        "Tex_CQ_Back_Sign",
        "山城巷",
        bg_hex="#1b2c44",
        fg_hex="#ffe9a6",
        border_hex="#48c9b0",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_CQ_Metro_Logo",
        "CRT",
        bg_hex="#11874a",
        fg_hex="#ffe466",
        border_hex="#f5c93d",
    )
    return textures


def create_chongqing_materials(textures, night_mode=False):
    M = create_base_materials(
        textures,
        soil_mid_hex="#bd643c",
        soil_dark_hex="#633c32",
        night_mode=night_mode,
    )
    em_sign = 2.6 if night_mode else 0.20

    M.update({
        # Bayu / Hongyadong Architecture
        "cliff_stone": make_mat("Mat_CQ_Cliff_Stone", hex_col("#6c625b"), roughness=0.84, specular=0.16),
        "cliff_stone_dark": make_mat("Mat_CQ_Cliff_Dark", hex_col("#4c4540"), roughness=0.88, specular=0.12),
        "bayu_brick": make_mat("Mat_CQ_Bayu_Brick", hex_col("#7e7d7b"), roughness=0.76, specular=0.18),
        "bayu_plaster": make_mat("Mat_CQ_Bayu_Plaster", hex_col("#ebe1cf"), roughness=0.68),
        "bayu_timber": make_mat("Mat_CQ_Bayu_Timber", hex_col("#4a2417"), roughness=0.56),
        "bayu_crimson": make_mat("Mat_CQ_Bayu_Crimson", hex_col("#9c1f1d"), roughness=0.46),
        "bayu_tile": make_mat("Mat_CQ_Bayu_Tile", hex_col("#333942"), roughness=0.54),
        "bayu_gold": make_mat("Mat_CQ_Bayu_Gold", hex_col("#e6b332"), roughness=0.34, metallic=0.45),
        "broth_red": make_mat("Mat_CQ_Broth_Red", hex_col("#d92916"), roughness=0.22, coat=0.5),
        "broth_clear": make_mat("Mat_CQ_Broth_Clear", hex_col("#f5e3b0"), roughness=0.26, coat=0.4),
        "copper_pot": make_mat("Mat_CQ_Copper_Pot", hex_col("#c97d3c"), roughness=0.28, metallic=0.72),

        # Signs (exact WebGL contract material names!)
        "cq_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#7a1116"), roughness=0.26, emission_strength=em_sign, image=textures["cq_main_sign"], image_emission=True),
        "cq_vert_sign": make_mat("Mat_PA_Sign", hex_col("#4e1015"), roughness=0.26, emission_strength=em_sign, image=textures["cq_vert_sign"], image_emission=True),
        "cq_side_sign": make_mat("Mat_Neon_Pink", hex_col("#61171c"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["cq_side_sign"], image_emission=True),
        "cq_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#1b2c44"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["cq_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#11874a"), roughness=0.22, emission_strength=2.2 if night_mode else 0.18, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "monorail_green": make_mat("Mat_CQ_Monorail_Green", hex_col("#16a85a"), roughness=0.24, metallic=0.20, coat=0.50),
        "taxi_ferrari_yellow": make_mat("Mat_CQ_Taxi_Yellow", hex_col("#f5c218"), roughness=0.22, coat=0.62),
        "taxi_ferrari_accent": make_mat("Mat_CQ_Taxi_Accent", hex_col("#1f7a4c"), roughness=0.26, coat=0.48),
        "shuttle_red": make_mat("Mat_CQ_Shuttle_Red", hex_col("#d4322a"), roughness=0.26, coat=0.48),

        # Flora (Mountain Camellia + Yellow Banyan)
        "camellia_red": make_mat("Mat_CQ_Camellia_Red", hex_col("#e02b46"), roughness=0.48),
        "camellia_pink": make_mat("Mat_CQ_Camellia_Pink", hex_col("#f56e98"), roughness=0.50),
        "banyan_leaf_deep": make_mat("Mat_CQ_Banyan_Deep", hex_col("#246b34"), roughness=0.64),
        "banyan_leaf_sun": make_mat("Mat_CQ_Banyan_Sun", hex_col("#4ba346"), roughness=0.62),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Raffles City Chaotianmen (重庆来福士「朝天扬帆」)
# ---------------------------------------------------------------------------
def _build_sail_tower(name, base_loc, height, width_x, depth_y, bow_dir_x, bow_dir_y, M, parent, seed=1):
    """Curved billowing sail skyscraper with silver vertical fins & glowing office windows."""
    tg = make_empty(name, location=base_loc, parent=parent)
    n_seg = 18
    n_u = 16

    def sail_center(f):
        # Graceful sweeping sail arc bowing slightly outward then curving upward!
        arc = math.sin(f * math.pi) * 0.16
        return (bow_dir_x * arc, bow_dir_y * arc, f * height)

    def sail_scale(f):
        # Sleek gentle taper near the top, pinched sail-edge look
        sx = width_x * (1.0 - 0.18 * (f ** 1.35))
        sy = depth_y * (1.0 + 0.08 * math.sin(f * math.pi) - 0.24 * (f ** 1.4))
        return sx, sy

    bm = bmesh.new()
    rings = []
    for si in range(n_seg + 1):
        f = si / n_seg
        cx, cy, cz = sail_center(f)
        sx, sy = sail_scale(f)
        ring = []
        for ui in range(n_u):
            th = (ui / n_u) * 2.0 * math.pi
            # Lens / billowing sail cross-section (sharp front/back edge, fuller center)
            px = math.cos(th) * sx * 0.5
            py = math.sin(th) * sy * 0.5 * (0.86 + 0.14 * abs(math.sin(th)))
            ring.append(bm.verts.new((cx + px, cy + py, cz)))
        rings.append(ring)
    bm.verts.ensure_lookup_table()
    for si in range(n_seg):
        for ui in range(n_u):
            uj = (ui + 1) % n_u
            bm.faces.new([rings[si][ui], rings[si][uj], rings[si + 1][uj], rings[si + 1][ui]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_GlassBody", bm, M["pa_glass"], parent=tg, smooth=True)

    # Vertical silver-steel sail ribs along the curved facade
    for k in (0, 2, 4, 6, 8, 10, 12, 14):
        th = (k / n_u) * 2.0 * math.pi
        rib_pts = []
        for si in range(n_seg + 1):
            f = si / n_seg
            cx, cy, cz = sail_center(f)
            sx, sy = sail_scale(f)
            px = math.cos(th) * sx * 0.515
            py = math.sin(th) * sy * 0.515 * (0.86 + 0.14 * abs(math.sin(th)))
            rib_pts.append((cx + px, cy + py, cz))
        is_spine = (k in (0, 8))
        tube_curve(f"{name}_Rib_{k}", rib_pts, 0.017 if is_spine else 0.011, M["pa_steel"], parent=tg, bevel_res=2)

    # Illuminated LED Spine along front leading edge of each sail
    led_pts = []
    for si in range(n_seg + 1):
        f = si / n_seg
        cx, cy, cz = sail_center(f)
        sx, sy = sail_scale(f)
        led_pts.append((cx, cy - sy * 0.52, cz))
    tube_curve(f"{name}_FrontLED", led_pts, 0.016, M["cbd_led_cyan"] if seed % 2 == 1 else M["cbd_led_gold"], parent=tg, bevel_res=2)

    # Horizontal floor bands + warm lit office windows
    rng = random.Random(seed * 73)
    for fi in range(1, 9):
        f = fi / 9.2
        cx, cy, cz = sail_center(f)
        sx, sy = sail_scale(f)
        band_pts = []
        for ui in range(n_u + 1):
            th = ((ui % n_u) / n_u) * 2.0 * math.pi
            px = math.cos(th) * sx * 0.512
            py = math.sin(th) * sy * 0.512 * (0.86 + 0.14 * abs(math.sin(th)))
            band_pts.append((cx + px, cy + py, cz))
        tube_curve(f"{name}_FloorBand_{fi}", band_pts, 0.010, M["pa_steel_dark"], parent=tg, bevel_res=2)
        # Warm interior office light strips flush on front & back faces
        if rng.random() < 0.72:
            wmat = M["window_lit_warm"] if (fi + seed) % 2 == 0 else M["window_lit_soft"]
            box_obj(f"{name}_WinF_{fi}", (cx, cy - sy * 0.45, cz - 0.16), (sx * 0.28, 0.022, 0.085), wmat, bevel=0.004, parent=tg)
        if rng.random() < 0.65:
            box_obj(f"{name}_WinB_{fi}", (cx, cy + sy * 0.45, cz - 0.16), (sx * 0.28, 0.022, 0.085), M["window_lit_soft"], bevel=0.004, parent=tg)

    # Sail Crown Rim
    cx, cy, cz = sail_center(1.0)
    sx, sy = sail_scale(1.0)
    crown_pts = []
    for ui in range(n_u + 1):
        th = ((ui % n_u) / n_u) * 2.0 * math.pi
        px = math.cos(th) * sx * 0.52
        py = math.sin(th) * sy * 0.52 * (0.86 + 0.14 * abs(math.sin(th)))
        crown_pts.append((cx + px, cy + py, cz + 0.02))
    tube_curve(f"{name}_Crown", crown_pts, 0.022, M["bamboo_crown"], parent=tg, bevel_res=3)
    return tg


def build_raffles_city(root, M):
    # Rotated +26° to present the sweeping 3-sail skyline & Crystal Skybridge broadside to hero camera; y_max <= 2.26!
    rg = make_empty("Landmark_Raffles_City", location=(-2.42, 1.24, 0.0), parent=root)
    rg.rotation_euler = (0.0, 0.0, math.radians(26.0))

    # 1. Stepped Chaotianmen Riverfront Stone & Glass Podium
    pod_pts = rounded_rect_points(-1.12, -0.62, 1.12, 0.58, 0.22, 0.22, 0.18, 0.18, arc_steps=8)
    extruded_rounded_poly("RC_Podium_Base", pod_pts, 0.0, 0.24, M["cliff_stone"], parent=rg, bevel=0.018)
    pod_pts2 = rounded_rect_points(-1.02, -0.52, 1.02, 0.48, 0.18, 0.18, 0.15, 0.15, arc_steps=8)
    extruded_rounded_poly("RC_Podium_Atrium", pod_pts2, 0.22, 0.46, M["podium_glass"], parent=rg, bevel=0.014)
    extruded_rounded_poly("RC_Podium_Roof", pod_pts2, 0.45, 0.52, M["pa_steel"], parent=rg, bevel=0.012)
    # Riverfront LED accent strip on podium edge
    box_obj("RC_Podium_LED", (0.0, -0.53, 0.49), (1.76, 0.03, 0.035), M["cbd_led_cyan"], bevel=0.006, parent=rg)

    # 2. Three Curved Sail-Shaped Glass Towers ("朝天扬帆")
    z0 = 0.46
    _build_sail_tower("RC_Sail_Left",  (-0.68,  0.04, z0), 4.02, 0.46, 0.56, -0.20, -0.95, M, rg, seed=1)
    _build_sail_tower("RC_Sail_Mid",   ( 0.00,  0.00, z0), 4.42, 0.50, 0.62,  0.00, -1.00, M, rg, seed=2)
    _build_sail_tower("RC_Sail_Right", ( 0.68,  0.04, z0), 3.92, 0.46, 0.56,  0.20, -0.95, M, rg, seed=3)

    # 3. Iconic Horizontal Curved Crystal Skybridge ("水晶连廊"!) spanning across all 3 towers at z ≈ 3.55!
    n_sb = 22
    n_cs = 16
    sb_z = 3.56
    sb_rx, sb_rz = 0.22, 0.22

    def sb_spine(u):
        # u in [-1, 1] -> spans x in [-1.18, +1.18] with dramatic sweeping bow toward -Y!
        x = u * 1.18
        y = -0.26 + 0.16 * (u ** 2)
        z = sb_z + 0.05 * (1.0 - u ** 2)
        return x, y, z

    bm = bmesh.new()
    sb_rings = []
    for i in range(n_sb + 1):
        u = -1.0 + 2.0 * (i / n_sb)
        sx, sy, sz = sb_spine(u)
        # Slight rounded taper at the two dramatic cantilevered skybridge ends
        end_taper = 1.0 - 0.18 * (u ** 6)
        # Compute tangent for proper cross-section orientation
        u2 = min(1.0, u + 0.02)
        u1 = max(-1.0, u - 0.02)
        tvec = Vector(sb_spine(u2)) - Vector(sb_spine(u1))
        tvec.normalize()
        up = Vector((0.0, 0.0, 1.0))
        side = tvec.cross(up)
        side.normalize()
        ring = []
        for j in range(n_cs):
            th = (j / n_cs) * 2.0 * math.pi
            off = side * (math.cos(th) * sb_rx * end_taper) + up * (math.sin(th) * sb_rz * end_taper)
            ring.append(bm.verts.new((sx + off.x, sy + off.y, sz + off.z)))
        sb_rings.append(ring)
    bm.verts.ensure_lookup_table()
    for i in range(n_sb):
        for j in range(n_cs):
            jn = (j + 1) % n_cs
            bm.faces.new([sb_rings[i][j], sb_rings[i][jn], sb_rings[i + 1][jn], sb_rings[i + 1][j]])
    bm.faces.new(list(reversed(sb_rings[0])))
    bm.faces.new(sb_rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("RC_Crystal_Skybridge_Glass", bm, M["bamboo_glass"], parent=rg, smooth=True)

    # Structural Silver Ring Hoops along the Crystal Skybridge
    for hi in range(1, 10):
        u = -0.92 + (hi - 1) * (1.84 / 8.0)
        sx, sy, sz = sb_spine(u)
        tvec = Vector(sb_spine(min(1.0, u + 0.02))) - Vector(sb_spine(max(-1.0, u - 0.02)))
        tvec.normalize()
        up = Vector((0.0, 0.0, 1.0))
        side = tvec.cross(up)
        side.normalize()
        end_taper = 1.0 - 0.18 * (u ** 6)
        hoop_pts = []
        for j in range(n_cs + 1):
            th = ((j % n_cs) / n_cs) * 2.0 * math.pi
            off = side * (math.cos(th) * sb_rx * 1.06 * end_taper) + up * (math.sin(th) * sb_rz * 1.06 * end_taper)
            hoop_pts.append((sx + off.x, sy + off.y, sz + off.z))
        tube_curve(f"RC_Skybridge_Hoop_{hi}", hoop_pts, 0.015, M["pa_steel"], parent=rg, bevel_res=2)

    # Glowing Cyan & Gold Longitudinal LED Ribbons along the Crystal Skybridge!
    for tag, z_off, y_off, mat in (
        ("TopCyan",  sb_rz * 1.05,  0.0,           M["bamboo_crown"]),
        ("FrontGold", 0.0,         -sb_rx * 1.06,  M["cbd_led_gold"]),
        ("BotCyan", -sb_rz * 1.05,  0.0,           M["cbd_led_cyan"]),
        ("BackGold",  0.0,          sb_rx * 1.06,  M["cbd_led_gold"]),
    ):
        pts = []
        for i in range(n_sb + 1):
            u = -0.95 + 1.90 * (i / n_sb)
            sx, sy, sz = sb_spine(u)
            pts.append((sx, sy + y_off, sz + z_off))
        tube_curve(f"RC_Skybridge_LED_{tag}", pts, 0.019, mat, parent=rg, bevel_res=3)

    # Glowing End-Cap Observation Windows on both tips of the Crystal Skybridge
    for tag, u_end in (("Left", -1.0), ("Right", 1.0)):
        sx, sy, sz = sb_spine(u_end)
        sphere_obj(f"RC_Skybridge_Tip_{tag}", (sx, sy, sz), (0.08, 0.16, 0.16), M["window_lit_warm"], subdivisions=2, parent=rg)

    return rg


# ---------------------------------------------------------------------------
# Landmark #2: Hongyadong Stilted Cliff Pavilion (洪崖洞吊脚楼)
# ---------------------------------------------------------------------------
def _build_bayu_eave_roof(name, center_xyz, w, d, h_roof, M, parent, led_mat=None):
    """Crisp Bayu upturned dark-grey tile roof with flared corner eaves & golden LED outline."""
    cx, cy, cz = center_xyz
    eg = make_empty(name, location=(cx, cy, cz), parent=parent)

    # Lower broad overhanging eave deck
    box_obj(f"{name}_EaveBase", (0.0, 0.0, 0.03), (w + 0.24, d + 0.22, 0.055), M["bayu_tile"], bevel=0.014, parent=eg)
    # Pitched hip roof slopes (front & back + ridge)
    box_obj(f"{name}_SlopeF", (0.0, -d * 0.24, h_roof * 0.50), (w + 0.12, d * 0.58, 0.065), M["bayu_tile"], bevel=0.012, rotation=(math.radians(24), 0, 0), parent=eg)
    box_obj(f"{name}_SlopeB", (0.0,  d * 0.24, h_roof * 0.50), (w + 0.12, d * 0.58, 0.065), M["bayu_tile"], bevel=0.012, rotation=(math.radians(-24), 0, 0), parent=eg)
    # Sculpted upturned flying corner tips (飞檐翘角) seamlessly welded to all 4 corners!
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            box_obj(
                f"{name}_Tip_{sx:.0f}_{sy:.0f}",
                (sx * (w * 0.5 + 0.09), sy * (d * 0.5 + 0.08), 0.058),
                (0.14, 0.14, 0.044),
                M["bayu_tile"],
                bevel=0.010,
                rotation=(math.radians(-sy * 20), math.radians(sx * 22), 0),
                parent=eg,
            )
    # Main Ridge Beam with crimson-gold ornament
    box_obj(f"{name}_Ridge", (0.0, 0.0, h_roof * 0.94), (w - 0.04, 0.10, 0.075), M["bayu_crimson"], bevel=0.012, parent=eg)
    for sx in (-1.0, 1.0):
        box_obj(f"{name}_Finial_{sx:.0f}", (sx * (w * 0.5 - 0.02), 0.0, h_roof * 0.99), (0.07, 0.08, 0.10), M["bayu_gold"], bevel=0.010, parent=eg)

    # Signature Hongyadong Golden Outline LED Strip under front/side/back eaves!
    if led_mat is not None:
        box_obj(f"{name}_LEDF", (0.0, -d * 0.5 - 0.10, 0.005), (w + 0.22, 0.025, 0.026), led_mat, bevel=0.005, parent=eg)
        box_obj(f"{name}_LEDB", (0.0,  d * 0.5 + 0.09, 0.005), (w + 0.22, 0.025, 0.026), led_mat, bevel=0.005, parent=eg)
        for sx in (-1.0, 1.0):
            box_obj(f"{name}_LEDS_{sx:.0f}", (sx * (w * 0.5 + 0.11), 0.0, 0.005), (0.025, d + 0.20, 0.026), led_mat, bevel=0.005, parent=eg)
    return eg


def build_hongyadong(root, M):
    # Positioned back-right: x in [-0.66, 1.14], y in [0.78, 2.26] -> y_max = 2.26 <= 2.42!
    hg = make_empty("Landmark_Hongyadong", location=(0.24, 1.52, 0.0), parent=root)

    # 1. Terraced Mountain Cliff Stone Arch Foundation (z = 0.0 .. 0.78)
    box_obj("HYD_Cliff_Base", (0.0, 0.0, 0.39), (1.76, 1.36, 0.78), M["cliff_stone"], bevel=0.028, parent=hg)
    box_obj("HYD_Cliff_Ledge", (0.0, -0.02, 0.79), (1.84, 1.44, 0.07), M["cliff_stone_dark"], bevel=0.016, parent=hg)

    # 3 Arched Stone Cliff Cave Gateways on Front & 2 on Back (360°!)
    for idx, ax in enumerate((-0.52, 0.0, 0.52)):
        box_obj(f"HYD_ArchFrameF_{idx}", (ax, -0.68, 0.34), (0.36, 0.06, 0.52), M["cliff_stone_dark"], bevel=0.012, parent=hg)
        box_obj(f"HYD_ArchGlowF_{idx}",  (ax, -0.69, 0.31), (0.26, 0.04, 0.44), M["shop_interior"], bevel=0.008, parent=hg)
        cyl_obj(f"HYD_ArchTopF_{idx}",   (ax, -0.69, 0.52), 0.13, 0.045, M["shop_interior"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)
    for idx, ax in enumerate((-0.44, 0.44)):
        box_obj(f"HYD_ArchGlowB_{idx}", (ax, 0.69, 0.34), (0.30, 0.04, 0.44), M["window_lit_soft"], bevel=0.008, parent=hg)
    # Stone rock buttresses along sides
    for sx in (-1.0, 1.0):
        box_obj(f"HYD_CliffButtress_{sx:.0f}", (sx * 0.90, 0.10, 0.36), (0.12, 0.96, 0.72), M["cliff_stone_dark"], bevel=0.022, parent=hg)

    # 2. Four Cascading Stilted Wooden Bayu Tiers (z = 0.80 .. 3.55)!
    tiers = [
        # (z_bot, height, width, depth, y_shift, has_stilts)
        (0.80, 0.68, 1.66, 1.24, -0.04, True),
        (1.52, 0.66, 1.48, 1.08,  0.04, True),
        (2.22, 0.62, 1.26, 0.92,  0.10, True),
        (2.88, 0.56, 0.96, 0.74,  0.14, False),
    ]
    for ti, (zb, th, tw, td, yoff, stilts) in enumerate(tiers):
        zc = zb + th * 0.5
        # Main dark-timber & glowing golden lattice story core
        box_obj(f"HYD_TierCore_{ti}", (0.0, yoff, zc), (tw, td, th), M["bayu_timber"], bevel=0.018, parent=hg)
        # Glowing golden window galleries on Front, Back, and Both Sides!
        n_bays = max(2, 4 - ti // 2)
        bay_w = (tw - 0.24) / n_bays
        for bi in range(n_bays):
            bx = -tw * 0.5 + 0.12 + bay_w * (bi + 0.5)
            wmat = M["shop_interior"] if (ti + bi) % 2 == 0 else M["window_lit_warm"]
            box_obj(f"HYD_WinF_{ti}_{bi}", (bx, yoff - td * 0.5 - 0.012, zc + 0.02), (bay_w * 0.66, 0.028, th * 0.60), wmat, bevel=0.005, parent=hg)
            box_obj(f"HYD_WinB_{ti}_{bi}", (bx, yoff + td * 0.5 + 0.012, zc + 0.02), (bay_w * 0.62, 0.028, th * 0.54), M["window_lit_soft"], bevel=0.005, parent=hg)
        for sx in (-1.0, 1.0):
            box_obj(f"HYD_WinS_{ti}_{sx:.0f}", (sx * (tw * 0.5 + 0.012), yoff, zc + 0.02), (0.028, td * 0.58, th * 0.56), M["window_lit_warm"], bevel=0.005, parent=hg)

        # Crimson wooden carved veranda railings + glowing miniature tier lanterns
        box_obj(f"HYD_RailF_{ti}", (0.0, yoff - td * 0.5 - 0.06, zb + 0.13), (tw + 0.10, 0.035, 0.14), M["bayu_crimson"], bevel=0.006, parent=hg)
        box_obj(f"HYD_RailB_{ti}", (0.0, yoff + td * 0.5 + 0.05, zb + 0.13), (tw + 0.08, 0.035, 0.14), M["bayu_crimson"], bevel=0.006, parent=hg)

        # Iconic Diagonal Stilts (吊脚木柱) bracing overhanging wooden floor onto cliff/lower tier!
        if stilts:
            for stx in (-tw * 0.42, -tw * 0.16, tw * 0.16, tw * 0.42):
                cyl_obj(f"HYD_Stilt_{ti}_{stx:.2f}", (stx, yoff - td * 0.5 - 0.04, zb - 0.12), 0.022, 0.30, M["bayu_timber"], vertices=8, rotation=(math.radians(24), 0, 0), parent=hg)

        # Tier Roof & Golden LED Outline
        r_h = 0.22 if ti < 3 else 0.34
        _build_bayu_eave_roof(f"HYD_Roof_{ti}", (0.0, yoff, zb + th + 0.01), tw, td, r_h, M, hg, led_mat=M["cbd_led_gold"])

        # Tiny glowing red lanterns hanging at front corners of tiers 0 & 1
        if ti in (0, 1):
            for sx in (-1.0, 1.0):
                sphere_obj(f"HYD_Lantern_{ti}_{sx:.0f}", (sx * (tw * 0.5 + 0.08), yoff - td * 0.5 - 0.08, zb + th - 0.05), (0.042, 0.042, 0.056), M["lantern_red"], subdivisions=2, parent=hg)

    # Top Pavilion Glowing Beacon Ornament (z ≈ 3.84)
    sphere_obj("HYD_Crown_Orb", (0.0, 0.14, 3.84), 0.065, M["cbd_led_gold"], subdivisions=2, parent=hg)
    return hg


# ---------------------------------------------------------------------------
# Hero Street Building: Chongqing Old Hotpot House (重庆老火锅馆)
# ---------------------------------------------------------------------------
def build_hotpot_house(root, M):
    # Centered front-center: W = 2.16, D = 1.12 -> y in [-0.76, +0.36], tables/stools strictly y >= -1.06!
    qg = make_empty("Hero_Chongqing_Hotpot", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.16, 1.12
    H_g, H_u = 0.78, 0.84

    # 1. Ground Floor Bayu Grey-Brick & Crimson Timber Dining Hall
    box_obj("HP_Ground_Core", (0.0, 0.06, H_g / 2.0), (W - 0.08, D - 0.14, H_g), M["bayu_brick"], bevel=0.020, parent=qg)
    box_obj("HP_Stone_Base",  (0.0, 0.0, 0.06), (W + 0.06, D + 0.04, 0.12), M["cliff_stone"], bevel=0.014, parent=qg)
    # Warm glowing shopfront interior & wooden lattice doorway
    box_obj("HP_Shop_Glow", (0.0, -D / 2.0 + 0.01, 0.40), (W - 0.28, 0.05, 0.54), M["shop_interior"], bevel=0.008, parent=qg)
    for mx in (-0.64, -0.22, 0.22, 0.64):
        box_obj(f"HP_Mullion_{mx:.2f}", (mx, -D / 2.0 - 0.012, 0.40), (0.036, 0.04, 0.56), M["bayu_crimson"], bevel=0.005, parent=qg)
    # 4 Crimson Timber Front Columns supporting the eave
    for idx, px in enumerate((-0.98, -0.34, 0.34, 0.98)):
        cyl_obj(f"HP_Col_{idx}", (px, -D / 2.0 - 0.02, H_g / 2.0), 0.048, H_g, M["bayu_crimson"], vertices=12, parent=qg)
        box_obj(f"HP_ColBase_{idx}", (px, -D / 2.0 - 0.02, 0.06), (0.14, 0.14, 0.12), M["cliff_stone_dark"], bevel=0.012, parent=qg)

    # Projecting Ground Floor Bayu Eave (keeps strictly inside y >= -0.94!)
    box_obj("HP_Mid_Eave", (0.0, -D / 2.0 - 0.12, H_g + 0.02), (W + 0.18, 0.32, 0.055), M["bayu_tile"], bevel=0.012, rotation=(math.radians(16), 0, 0), parent=qg)

    # Outdoor Mountain-City Hotpot Tables with Yuan-Yang (红白鸳鸯锅) Bubbling Pots!
    # Tucked at tx = -0.62 and +0.34 so Anim_Pedestrian_2 at (0.56, -1.06) has wide open clearance!
    for idx, tx in enumerate((-0.62, 0.34)):
        ty = -D / 2.0 - 0.15
        cyl_obj(f"HP_TableTop_{idx}", (tx, ty, 0.20), 0.115, 0.028, M["bayu_timber"], vertices=16, parent=qg)
        cyl_obj(f"HP_TableLeg_{idx}", (tx, ty, 0.10), 0.024, 0.18, M["bayu_timber"], vertices=10, parent=qg)
        # Copper Hotpot Basin + Spicy Red & Creamy White Yuan-Yang Broth!
        cyl_obj(f"HP_PotRim_{idx}",    (tx, ty, 0.232), 0.062, 0.036, M["copper_pot"], vertices=16, parent=qg)
        box_obj(f"HP_BrothRed_{idx}",  (tx - 0.022, ty, 0.248), (0.046, 0.082, 0.014), M["broth_red"], bevel=0.005, parent=qg)
        box_obj(f"HP_BrothWht_{idx}",  (tx + 0.022, ty, 0.248), (0.046, 0.082, 0.014), M["broth_clear"], bevel=0.005, parent=qg)
        for dx in (-0.14, 0.14):
            cyl_obj(f"HP_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.095), 0.042, 0.11, M["stool_red"], vertices=12, parent=qg)

    # 2. Second Floor: Warm Bayu Plaster + Dark Timber Half-Timbered Framing + Carved Lattice Windows
    z_u = H_g + H_u / 2.0
    box_obj("HP_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["bayu_plaster"], bevel=0.022, parent=qg)
    # Dark timber structural beams & pilasters
    for px in (-1.04, -0.35, 0.35, 1.04):
        box_obj(f"HP_UpCol_{px:.2f}", (px, -D / 2.0 - 0.01, z_u), (0.075, 0.045, H_u), M["bayu_timber"], bevel=0.008, parent=qg)
    box_obj("HP_UpBeam_Bot", (0.0, 0.0, H_g + 0.03), (W + 0.06, D + 0.06, 0.065), M["bayu_timber"], bevel=0.010, parent=qg)
    box_obj("HP_UpBeam_Top", (0.0, 0.0, H_g + H_u - 0.03), (W + 0.08, D + 0.08, 0.070), M["bayu_crimson"], bevel=0.010, parent=qg)

    # 3 Warm Illuminated Upper Dining Room Lattice Windows with Bayu wood muntin grid
    for bi, bx in enumerate((-0.70, 0.0, 0.70)):
        wmat = M["window_lit_warm"] if bi != 1 else M["shop_interior"]
        box_obj(f"HP_UpWin_{bi}",   (bx, -D / 2.0 - 0.014, z_u + 0.04), (0.44, 0.034, 0.46), wmat, bevel=0.006, parent=qg)
        box_obj(f"HP_UpFrameH_{bi}", (bx, -D / 2.0 - 0.026, z_u + 0.04), (0.46, 0.020, 0.026), M["bayu_crimson"], bevel=0.004, parent=qg)
        for vx in (-0.11, 0.11):
            box_obj(f"HP_UpFrameV_{bi}_{vx:.2f}", (bx + vx, -D / 2.0 - 0.026, z_u + 0.04), (0.022, 0.020, 0.46), M["bayu_timber"], bevel=0.003, parent=qg)
        box_obj(f"HP_UpRail_{bi}",  (bx, -D / 2.0 - 0.048, z_u - 0.22), (0.48, 0.055, 0.12), M["bayu_crimson"], bevel=0.006, parent=qg)

    # Side-Right Elevation (facing Road B): lattice windows + ground showcase
    box_obj("HP_SideWin_U", (W / 2.0 + 0.012, 0.06, z_u + 0.04), (0.034, 0.48, 0.44), M["window_lit_warm"], bevel=0.006, parent=qg)
    box_obj("HP_SideFrame_U", (W / 2.0 + 0.022, 0.06, z_u + 0.04), (0.020, 0.50, 0.030), M["bayu_crimson"], bevel=0.004, parent=qg)
    box_obj("HP_SideWin_G", (W / 2.0 - 0.03, 0.12, 0.40), (0.04, 0.44, 0.46), M["shop_interior"], bevel=0.008, parent=qg)

    # 3. Dramatic Double-Sloped Bayu Upturned Grey-Tile Roof!
    _build_bayu_eave_roof("HP_Main_Roof", (0.0, 0.0, H_g + H_u + 0.02), W + 0.06, D + 0.08, 0.42, M, qg, led_mat=None)

    # 4. Crisp CoreText Chinese Signs (sign_box!)
    # Main Fascia Plaque: 重庆火锅
    sign_box("Sign_CQ_Main", (0.0, -D / 2.0 - 0.11, H_g + 0.13), (1.32, 0.07, 0.36), M["cq_main_sign"], M["bayu_gold"], face_axis="y", parent=qg)
    # Vertical Left Projecting Sign: 洪崖洞
    sign_box("Sign_CQ_Vert", (-W / 2.0 - 0.20, -D / 2.0 + 0.02, H_g + 0.44), (0.30, 0.08, 0.72), M["cq_vert_sign"], M["bayu_gold"], face_axis="y", parent=qg)
    for bz in (H_g + 0.24, H_g + 0.64):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.02, bz), (0.14, 0.036, 0.036), M["bayu_timber"], bevel=0.005, parent=qg)
    # Side Plaque facing Road B: 解放碑
    sign_box("Sign_CQ_Side", (W / 2.0 + 0.05, 0.10, H_g + 0.06), (0.07, 0.74, 0.26), M["cq_side_sign"], M["bayu_gold"], face_axis="x", parent=qg)

    # 5. Back Elevation 360° Craft (Windows, Wooden Back Door, AC Units & 山城巷 Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"HP_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.034, 0.36), M["window_lit_soft"], bevel=0.006, parent=qg)
        box_obj(f"HP_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.03, z_u - 0.15), (0.36, 0.055, 0.034), M["bayu_timber"], bevel=0.006, parent=qg)
    box_obj("HP_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.38, 0.045, 0.60), M["bayu_crimson"], bevel=0.008, parent=qg)
    sign_box("Sign_CQ_Back", (0.0, D / 2.0 + 0.06, 0.78), (0.72, 0.065, 0.25), M["cq_back_sign"], M["bayu_gold"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"HP_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"HP_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. 4 Swaying Chongqing Red Lanterns (Anim_Lantern_0..3) strictly inside y >= -0.98
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.16, H_g - 0.04), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.068, 0.068, 0.086), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["bayu_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["bayu_gold"], vertices=10, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Chongqing Street DNA: Bayu Terraced Shelter (RIGHT), CRT Totem & Camellia Trees
# ---------------------------------------------------------------------------
def build_chongqing_street_features(root, M):
    fg = make_empty("Chongqing_Street_Features", parent=root)

    # 1. Terraced Dark-Timber Bayu Bus Shelter on RIGHT sidewalk (3.44, 1.08)
    shg = make_empty("Bayu_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["cliff_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.030, 0.86, M["bayu_timber"], vertices=12, parent=shg)
    # Double-tiered Bayu grey-tile shelter roof with crimson-gold ridge
    box_obj("Shelter_Roof_F", (0.0,  0.10, 0.90), (1.44, 0.36, 0.055), M["bayu_tile"], bevel=0.016, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_Roof_B", (0.0, -0.14, 0.90), (1.44, 0.36, 0.055), M["bayu_tile"], bevel=0.016, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_UpperTier", (0.0, -0.02, 0.98), (1.02, 0.24, 0.060), M["bayu_tile"], bevel=0.014, parent=shg)
    box_obj("Shelter_Ridge",  (0.0, -0.02, 1.03), (1.08, 0.075, 0.055), M["bayu_crimson"], bevel=0.012, parent=shg)
    # Back Transit Map Lightbox
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["bayu_crimson"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Timber bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["bayu_timber"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Chongqing Rail Transit (CRT) Green-Gold Metro Totem
    mg = make_empty("Chongqing_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["monorail_green"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["bayu_gold"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked at x=3.56, y=-0.92 facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["bayu_plaster"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["bayu_crimson"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Mountain Camellia & Yellow-Banyan Trees (zero collision with lamps/peds!)
    canopy = [M["banyan_leaf_deep"], M["banyan_leaf_sun"]]
    build_tree_generic("Tree_CQ_Boulevard",  (-2.55, -3.35, 0.0), 0.98, M["tree_bark"], canopy, M, fg, bloom_mat=M["camellia_red"],  seed=61, style="round")
    build_tree_generic("Tree_CQ_BackPlaza",  (-3.36, -0.15, 0.0), 0.94, M["tree_bark"], canopy, M, fg, bloom_mat=M["camellia_pink"], seed=62, style="round")
    build_tree_generic("Tree_CQ_RightFront", ( 3.44, -3.32, 0.0), 0.78, M["tree_bark"], canopy, M, fg, bloom_mat=M["camellia_red"],  seed=63, style="round")
    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_chongqing_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_chongqing_textures()
    M = create_chongqing_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=1023, bush_accent_mat=M["camellia_red"])
    build_raffles_city(root, M)
    build_hongyadong(root, M)
    build_hotpot_house(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["monorail_green"],
        portal_accent_mat=M["monorail_green"],
        flower_mats=[M["camellia_red"], M["camellia_pink"], M["bayu_gold"]],
        seed=1024,
    )
    build_chongqing_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["bayu_timber"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Chongqing Iconic Bright Yellow "Ferrari" Taxi (#f5c218) + Red-White Mountain Shuttle
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_ferrari_yellow"], M["taxi_ferrari_yellow"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["shuttle_red"],         M["car_white"],           M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.05, 1.95, 5.80), loc2=(1.60, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="chongqing",
        opts=opts,
        sky_top="#7db5e8",
        sky_mid="#d4e6f6",
        sky_bot="#f3ece0",
        ortho_scale=13.4,
        target_z=1.74,
    )


if __name__ == "__main__":
    build_chongqing_diorama()
