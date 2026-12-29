"""Shanghai (上海) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Oriental Pearl TV Tower (东方明珠电视塔) — tripod legs, pearl-magenta spheres, LED belts & spire
  - Back-Right: Shanghai Tower (上海中心大厦) — 120° twisting Reuleaux-triangle glass mega-tower with spiraling LED rib
  - Front-Ctr:  Wukang / Shikumen Art Deco Red-Brick Corner Café (武康·石库门老洋房) with curved corner bay,
                French iron balconies, striped awning, bistro seating, and crisp non-mirrored signs (上海/咖啡/外滩/弄堂)
  - Elevated:   Shanghai Maglev / Line 3 Elevated Viaduct & aerodynamic sky-blue/white train + Yulan magnolia planters
  - Street:     Shanghai Metro crimson 'M' totem, vintage emerald-iron Bund bus shelter, London Plane Trees (法国梧桐),
                iconic Shanghai mint-turquoise taxi & red-cream sightseeing shuttle

Outputs:
  models/shanghai.blend, models/shanghai.glb, models/shanghai_preview.png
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
    draw_rounded_rect,
    draw_circle,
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
# Crisp Geometric Chinese Glyphs for Shanghai Signs (Non-Mirrored sRGB)
# ---------------------------------------------------------------------------
def _r(img, x0, y0, x1, y1, col):
    draw_rounded_rect(img, x0, y0, x1, y1, 0.008, col)


def draw_char_shang(img, x0, y0, w, h, col):
    """上"""
    _r(img, x0 + w * 0.44, y0 + h * 0.14, x0 + w * 0.56, y0 + h * 0.90, col)
    _r(img, x0 + w * 0.50, y0 + h * 0.50, x0 + w * 0.88, y0 + h * 0.61, col)
    _r(img, x0 + w * 0.08, y0 + h * 0.12, x0 + w * 0.92, y0 + h * 0.24, col)


def draw_char_hai(img, x0, y0, w, h, col):
    """海"""
    # 氵 radical
    _r(img, x0 + w * 0.10, y0 + h * 0.74, x0 + w * 0.24, y0 + h * 0.85, col)
    _r(img, x0 + w * 0.06, y0 + h * 0.48, x0 + w * 0.21, y0 + h * 0.59, col)
    _r(img, x0 + w * 0.10, y0 + h * 0.15, x0 + w * 0.23, y0 + h * 0.36, col)
    # 每 right side
    _r(img, x0 + w * 0.36, y0 + h * 0.76, x0 + w * 0.88, y0 + h * 0.86, col)
    _r(img, x0 + w * 0.38, y0 + h * 0.68, x0 + w * 0.48, y0 + h * 0.92, col)
    # 母 frame
    _r(img, x0 + w * 0.36, y0 + h * 0.58, x0 + w * 0.84, y0 + h * 0.66, col)
    _r(img, x0 + w * 0.36, y0 + h * 0.18, x0 + w * 0.45, y0 + h * 0.64, col)
    _r(img, x0 + w * 0.75, y0 + h * 0.14, x0 + w * 0.84, y0 + h * 0.64, col)
    _r(img, x0 + w * 0.30, y0 + h * 0.38, x0 + w * 0.92, y0 + h * 0.46, col)
    _r(img, x0 + w * 0.36, y0 + h * 0.16, x0 + w * 0.84, y0 + h * 0.24, col)
    _r(img, x0 + w * 0.55, y0 + h * 0.48, x0 + w * 0.64, y0 + h * 0.56, col)
    _r(img, x0 + w * 0.55, y0 + h * 0.26, x0 + w * 0.64, y0 + h * 0.35, col)


def draw_char_ka(img, x0, y0, w, h, col):
    """咖"""
    # 口
    _r(img, x0 + w * 0.06, y0 + h * 0.34, x0 + w * 0.29, y0 + h * 0.74, col)
    _r(img, x0 + w * 0.12, y0 + h * 0.42, x0 + w * 0.23, y0 + h * 0.66, (0.09, 0.22, 0.20))
    # 力
    _r(img, x0 + w * 0.33, y0 + h * 0.62, x0 + w * 0.61, y0 + h * 0.71, col)
    _r(img, x0 + w * 0.44, y0 + h * 0.18, x0 + w * 0.52, y0 + h * 0.84, col)
    _r(img, x0 + w * 0.54, y0 + h * 0.20, x0 + w * 0.62, y0 + h * 0.68, col)
    # 右口
    _r(img, x0 + w * 0.68, y0 + h * 0.24, x0 + w * 0.94, y0 + h * 0.74, col)
    _r(img, x0 + w * 0.75, y0 + h * 0.34, x0 + w * 0.87, y0 + h * 0.64, (0.09, 0.22, 0.20))


def draw_char_fei(img, x0, y0, w, h, col):
    """啡"""
    # 口
    _r(img, x0 + w * 0.06, y0 + h * 0.34, x0 + w * 0.28, y0 + h * 0.74, col)
    _r(img, x0 + w * 0.12, y0 + h * 0.42, x0 + w * 0.22, y0 + h * 0.66, (0.09, 0.22, 0.20))
    # 非
    _r(img, x0 + w * 0.50, y0 + h * 0.14, x0 + w * 0.58, y0 + h * 0.88, col)
    _r(img, x0 + w * 0.68, y0 + h * 0.14, x0 + w * 0.76, y0 + h * 0.88, col)
    for yk in (0.68, 0.46, 0.24):
        _r(img, x0 + w * 0.33, y0 + h * yk, x0 + w * 0.54, y0 + h * (yk + 0.08), col)
        _r(img, x0 + w * 0.72, y0 + h * yk, x0 + w * 0.94, y0 + h * (yk + 0.08), col)


def draw_char_wai(img, x0, y0, w, h, col):
    """外"""
    _r(img, x0 + w * 0.16, y0 + h * 0.66, x0 + w * 0.48, y0 + h * 0.76, col)
    _r(img, x0 + w * 0.22, y0 + h * 0.46, x0 + w * 0.32, y0 + h * 0.84, col)
    _r(img, x0 + w * 0.38, y0 + h * 0.22, x0 + w * 0.48, y0 + h * 0.72, col)
    _r(img, x0 + w * 0.14, y0 + h * 0.18, x0 + w * 0.44, y0 + h * 0.30, col)
    _r(img, x0 + w * 0.62, y0 + h * 0.14, x0 + w * 0.72, y0 + h * 0.88, col)
    _r(img, x0 + w * 0.70, y0 + h * 0.44, x0 + w * 0.90, y0 + h * 0.56, col)


def draw_char_tan(img, x0, y0, w, h, col):
    """滩"""
    _r(img, x0 + w * 0.08, y0 + h * 0.74, x0 + w * 0.21, y0 + h * 0.85, col)
    _r(img, x0 + w * 0.05, y0 + h * 0.48, x0 + w * 0.19, y0 + h * 0.59, col)
    _r(img, x0 + w * 0.09, y0 + h * 0.15, x0 + w * 0.21, y0 + h * 0.36, col)
    # 又
    _r(img, x0 + w * 0.27, y0 + h * 0.66, x0 + w * 0.52, y0 + h * 0.76, col)
    _r(img, x0 + w * 0.30, y0 + h * 0.22, x0 + w * 0.48, y0 + h * 0.68, col)
    # 隹
    _r(img, x0 + w * 0.60, y0 + h * 0.14, x0 + w * 0.69, y0 + h * 0.88, col)
    _r(img, x0 + w * 0.75, y0 + h * 0.18, x0 + w * 0.83, y0 + h * 0.72, col)
    for yk in (0.68, 0.50, 0.34, 0.16):
        _r(img, x0 + w * 0.62, y0 + h * yk, x0 + w * 0.94, y0 + h * (yk + 0.08), col)


def draw_char_long(img, x0, y0, w, h, col):
    """弄"""
    # 王 top
    _r(img, x0 + w * 0.16, y0 + h * 0.78, x0 + w * 0.84, y0 + h * 0.87, col)
    _r(img, x0 + w * 0.22, y0 + h * 0.62, x0 + w * 0.78, y0 + h * 0.70, col)
    _r(img, x0 + w * 0.12, y0 + h * 0.46, x0 + w * 0.88, y0 + h * 0.55, col)
    _r(img, x0 + w * 0.45, y0 + h * 0.48, x0 + w * 0.55, y0 + h * 0.86, col)
    # 廾 bottom
    _r(img, x0 + w * 0.08, y0 + h * 0.30, x0 + w * 0.92, y0 + h * 0.39, col)
    _r(img, x0 + w * 0.28, y0 + h * 0.12, x0 + w * 0.38, y0 + h * 0.44, col)
    _r(img, x0 + w * 0.62, y0 + h * 0.12, x0 + w * 0.72, y0 + h * 0.44, col)


def draw_char_tang(img, x0, y0, w, h, col):
    """堂"""
    _r(img, x0 + w * 0.45, y0 + h * 0.74, x0 + w * 0.55, y0 + h * 0.90, col)
    _r(img, x0 + w * 0.22, y0 + h * 0.76, x0 + w * 0.34, y0 + h * 0.86, col)
    _r(img, x0 + w * 0.66, y0 + h * 0.76, x0 + w * 0.78, y0 + h * 0.86, col)
    _r(img, x0 + w * 0.10, y0 + h * 0.62, x0 + w * 0.90, y0 + h * 0.71, col)
    _r(img, x0 + w * 0.24, y0 + h * 0.40, x0 + w * 0.76, y0 + h * 0.58, col)
    _r(img, x0 + w * 0.34, y0 + h * 0.45, x0 + w * 0.66, y0 + h * 0.53, (0.08, 0.22, 0.36))
    # 土
    _r(img, x0 + w * 0.45, y0 + h * 0.14, x0 + w * 0.55, y0 + h * 0.38, col)
    _r(img, x0 + w * 0.22, y0 + h * 0.26, x0 + w * 0.78, y0 + h * 0.34, col)
    _r(img, x0 + w * 0.10, y0 + h * 0.12, x0 + w * 0.90, y0 + h * 0.21, col)


def generate_shanghai_textures():
    textures = generate_common_textures(seed=520, sidewalk_tint=(0.80, 0.81, 0.82))

    # 1. Main Art Deco Fascia Sign: 上海 (Gold on Heritage Deep Burgundy)
    w, h = 512, 160
    sh = np.zeros((h, w, 4), dtype=np.float32)
    sh[..., :3] = (0.34, 0.08, 0.11)
    sh[..., 3] = 1.0
    draw_rounded_rect(sh, 0.02, 0.07, 0.98, 0.93, 0.08, (0.94, 0.78, 0.36))
    draw_rounded_rect(sh, 0.04, 0.14, 0.96, 0.86, 0.06, (0.38, 0.09, 0.13))
    gold = (0.98, 0.87, 0.46)
    draw_char_shang(sh, 0.22, 0.18, 0.22, 0.64, gold)
    draw_char_hai(sh,   0.56, 0.18, 0.22, 0.64, gold)
    for rx in (0.10, 0.90):
        draw_circle(sh, rx, 0.50, 0.08, gold)
    textures["shanghai_sign"] = numpy_to_blender_image("Tex_SH_Main_Sign", sh)

    # 2. Vertical Corner Café Sign: 咖啡 (Warm Cream on Deep French-Concession Emerald)
    w, h = 192, 448
    kf = np.zeros((h, w, 4), dtype=np.float32)
    kf[..., :3] = (0.09, 0.22, 0.20)
    kf[..., 3] = 1.0
    draw_rounded_rect(kf, 0.06, 0.03, 0.94, 0.97, 0.07, (0.95, 0.80, 0.42))
    draw_rounded_rect(kf, 0.11, 0.06, 0.89, 0.94, 0.05, (0.09, 0.22, 0.20))
    cream = (0.98, 0.93, 0.74)
    draw_char_ka(kf,  0.18, 0.54, 0.64, 0.34, cream)
    draw_char_fei(kf, 0.18, 0.12, 0.64, 0.34, cream)
    textures["cafe_sign"] = numpy_to_blender_image("Tex_SH_Cafe_Sign", kf)

    # 3. Side Bund Heritage Neon Plaque: 外滩 (Rose-Gold on Deep Plum)
    w, h = 384, 160
    wt = np.zeros((h, w, 4), dtype=np.float32)
    wt[..., :3] = (0.30, 0.08, 0.22)
    wt[..., 3] = 1.0
    draw_rounded_rect(wt, 0.03, 0.08, 0.97, 0.92, 0.08, (0.98, 0.52, 0.76))
    draw_rounded_rect(wt, 0.06, 0.16, 0.94, 0.84, 0.06, (0.28, 0.07, 0.20))
    rose = (1.00, 0.76, 0.88)
    draw_char_wai(wt, 0.16, 0.18, 0.28, 0.64, rose)
    draw_char_tan(wt, 0.56, 0.18, 0.28, 0.64, rose)
    textures["bund_sign"] = numpy_to_blender_image("Tex_SH_Bund_Sign", wt)

    # 4. Alley Plaque (Back 360°): 弄堂 (Ice-Cyan on Navy)
    w, h = 384, 160
    lt = np.zeros((h, w, 4), dtype=np.float32)
    lt[..., :3] = (0.08, 0.22, 0.36)
    lt[..., 3] = 1.0
    draw_rounded_rect(lt, 0.03, 0.08, 0.97, 0.92, 0.08, (0.36, 0.88, 0.98))
    draw_rounded_rect(lt, 0.06, 0.16, 0.94, 0.84, 0.06, (0.08, 0.22, 0.36))
    cyan = (0.86, 0.98, 1.00)
    draw_char_long(lt, 0.16, 0.18, 0.28, 0.64, cyan)
    draw_char_tang(lt, 0.56, 0.18, 0.28, 0.64, cyan)
    textures["alley_sign"] = numpy_to_blender_image("Tex_SH_Alley_Sign", lt)

    # 5. Shanghai Metro Logo: Crimson Rounded Square + Geometric White 'M'
    w, h = 256, 256
    sm = np.zeros((h, w, 4), dtype=np.float32)
    sm[..., :3] = (0.82, 0.11, 0.16)
    sm[..., 3] = 1.0
    draw_rounded_rect(sm, 0.05, 0.05, 0.95, 0.95, 0.18, (0.98, 0.98, 0.99))
    draw_rounded_rect(sm, 0.10, 0.10, 0.90, 0.90, 0.14, (0.82, 0.11, 0.16))
    white = (0.99, 0.99, 1.00)
    # Stylized Shanghai Metro M-arc
    draw_circle(sm, 0.50, 0.52, 0.32, white)
    draw_circle(sm, 0.50, 0.52, 0.23, (0.82, 0.11, 0.16))
    _r(sm, 0.18, 0.16, 0.82, 0.44, (0.82, 0.11, 0.16))
    _r(sm, 0.22, 0.22, 0.32, 0.56, white)
    _r(sm, 0.45, 0.28, 0.55, 0.62, white)
    _r(sm, 0.68, 0.22, 0.78, 0.56, white)
    _r(sm, 0.26, 0.50, 0.48, 0.60, white)
    _r(sm, 0.52, 0.50, 0.74, 0.60, white)
    textures["metro_logo"] = numpy_to_blender_image("Tex_SH_Metro_Logo", sm)

    # 6. Striped Café Awning (Burgundy & Warm Cream)
    w, h = 256, 256
    awn = np.zeros((h, w, 4), dtype=np.float32)
    for col_i in range(8):
        x0 = col_i * 32
        c = (0.54, 0.12, 0.16) if col_i % 2 == 0 else (0.96, 0.92, 0.84)
        awn[:, x0:x0 + 32, :3] = c
    awn[..., 3] = 1.0
    textures["awning"] = numpy_to_blender_image("Tex_SH_Awning", awn)

    return textures


def create_shanghai_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#b5835a", soil_dark_hex="#5d4d44", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    M.update({
        # Oriental Pearl materials
        "pearl_rose": make_mat("Mat_SH_Pearl_Rose", hex_col("#cf3d78"), roughness=0.20, metallic=0.45, specular=0.75, coat=0.65),
        "pearl_silver": make_mat("Mat_SH_Pearl_Silver", hex_col("#e4e9f0"), roughness=0.26, metallic=0.58, specular=0.65),
        "pearl_plaza": make_mat("Mat_SH_Plaza_Stone", hex_col("#dfd8cc"), roughness=0.70),

        # Wukang / Shikumen Art Deco materials
        "red_brick": make_mat("Mat_SH_Red_Brick", hex_col("#a84232"), roughness=0.72, specular=0.18),
        "cream_stone": make_mat("Mat_SH_Cream_Stone", hex_col("#e8dcc8"), roughness=0.62, specular=0.22),
        "mansard_slate": make_mat("Mat_SH_Mansard_Slate", hex_col("#3a4452"), roughness=0.52, specular=0.28),
        "terracotta_tile": make_mat("Mat_SH_Terracotta", hex_col("#b84b36"), roughness=0.58),
        "iron_emerald": make_mat("Mat_SH_Iron_Emerald", hex_col("#1f4d40"), roughness=0.38, metallic=0.45),
        "brass_trim": make_mat("Mat_SH_Brass", hex_col("#d9ac4a"), roughness=0.28, metallic=0.72),
        "awning": make_mat("Mat_SH_Awning", hex_col("#8c202a"), roughness=0.64, image=textures["awning"]),

        # Signs (matching WebGL contract names!)
        "sh_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#611721"), roughness=0.26, emission_strength=em_sign, image=textures["shanghai_sign"], image_emission=True),
        "cafe_sign": make_mat("Mat_PA_Sign", hex_col("#173833"), roughness=0.26, emission_strength=em_sign, image=textures["cafe_sign"], image_emission=True),
        "bund_sign": make_mat("Mat_Neon_Pink", hex_col("#4d1438"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["bund_sign"], image_emission=True),
        "alley_sign": make_mat("Mat_Neon_Cyan", hex_col("#14385c"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["alley_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#d11c29"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "maglev_blue": make_mat("Mat_SH_Maglev_Blue", hex_col("#1677d4"), roughness=0.24, metallic=0.25, coat=0.48),
        "taxi_mint": make_mat("Mat_SH_Taxi_Mint", hex_col("#3ec4b6"), roughness=0.24, coat=0.55),
        "bus_red": make_mat("Mat_SH_Bus_Red", hex_col("#d42c34"), roughness=0.26, coat=0.50),
        "bus_cream": make_mat("Mat_SH_Bus_Cream", hex_col("#f7f1e3"), roughness=0.30, coat=0.40),

        # London Plane Tree & Magnolia Flora
        "plane_bark": make_mat("Mat_SH_Plane_Bark", hex_col("#9c957e"), roughness=0.80, specular=0.14),
        "plane_leaf_deep": make_mat("Mat_SH_Plane_Deep", hex_col("#3c843c"), roughness=0.64),
        "plane_leaf_sun": make_mat("Mat_SH_Plane_Sun", hex_col("#8eb83e"), roughness=0.62),
        "plane_leaf_gold": make_mat("Mat_SH_Plane_Gold", hex_col("#d9b441"), roughness=0.62),
        "magnolia_white": make_mat("Mat_SH_Magnolia", hex_col("#f7f4eb"), roughness=0.50),
        "rose_bloom": make_mat("Mat_SH_Rose", hex_col("#e85482"), roughness=0.52),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Oriental Pearl TV Tower (东方明珠电视塔)
# ---------------------------------------------------------------------------
def build_oriental_pearl_tower(root, M):
    pg = make_empty("Landmark_Oriental_Pearl", location=(-2.38, 1.18, 0.0), parent=root)

    # 1. Stepped Circular Plaza Podium (radius 1.00 — clear of viaduct & Shanghai Tower)
    cyl_obj("OP_Plinth_Base", (0.0, 0.0, 0.07), 1.00, 0.14, M["pearl_plaza"], vertices=32, bevel=0.015, parent=pg)
    cyl_obj("OP_Plinth_Step", (0.0, 0.0, 0.17), 0.88, 0.10, M["pearl_silver"], vertices=32, bevel=0.012, parent=pg)
    cyl_obj("OP_Atrium_Glass", (0.0, 0.0, 0.36), 0.56, 0.30, M["podium_glass"], vertices=24, parent=pg)
    cyl_obj("OP_Atrium_Cap",   (0.0, 0.0, 0.53), 0.62, 0.07, M["pearl_silver"], vertices=24, bevel=0.012, parent=pg)
    # Glowing base plaza ring
    cyl_obj("OP_Plinth_LED",   (0.0, 0.0, 0.22), 0.90, 0.025, M["cbd_led_cyan"], vertices=32, parent=pg)

    # 2. Lower Tripod Slant Legs (3 main buttresses + 3 outer mini-spheres at feet)
    for k in range(3):
        ang = math.radians(30.0 + k * 120.0)
        r_foot = 0.82
        r_top = 0.26
        fx, fy = math.cos(ang) * r_foot, math.sin(ang) * r_foot
        tx, ty = math.cos(ang) * r_top,  math.sin(ang) * r_top
        # Anchor pedestal + mini pearl sphere on each foot
        cyl_obj(f"OP_FootPad_{k}", (fx, fy, 0.24), 0.16, 0.16, M["pearl_silver"], vertices=16, parent=pg)
        sphere_obj(f"OP_FootPearl_{k}", (fx * 0.92, fy * 0.92, 0.38), 0.14, M["pearl_rose"], subdivisions=3, parent=pg)
        # Main slanted tubular leg rising into lower pearl
        pts = [(fx, fy, 0.22), (fx * 0.65 + tx * 0.35, fy * 0.65 + ty * 0.35, 0.96), (tx, ty, 1.72)]
        tube_curve(f"OP_SlantLeg_{k}", pts, 0.095, M["pearl_silver"], parent=pg, bevel_res=5)
        # Glowing cyan LED spine along outside of leg
        pts_led = [(fx * 1.04, fy * 1.04, 0.32), (tx * 1.15, ty * 1.15, 1.62)]
        tube_curve(f"OP_LegLED_{k}", pts_led, 0.020, M["cbd_led_cyan"], parent=pg, bevel_res=3)

    # Horizontal truss collar bracing the 3 legs at z=0.98
    for k in range(3):
        a0 = math.radians(30.0 + k * 120.0)
        a1 = math.radians(30.0 + (k + 1) * 120.0)
        p0 = (math.cos(a0) * 0.56, math.sin(a0) * 0.56, 0.98)
        p1 = (math.cos(a1) * 0.56, math.sin(a1) * 0.56, 0.98)
        tube_curve(f"OP_LowerBrace_{k}", [p0, p1], 0.042, M["pearl_silver"], parent=pg, bevel_res=4)

    # Central elevator core column
    cyl_obj("OP_Core_Low", (0.0, 0.0, 1.10), 0.12, 1.35, M["pearl_silver"], vertices=18, parent=pg)

    # 3. Lower Main Pearl Sphere (z = 1.84, r = 0.58)
    z_low = 1.84
    sphere_obj("OP_Lower_Pearl", (0.0, 0.0, z_low), (0.58, 0.58, 0.56), M["pearl_rose"], subdivisions=4, parent=pg)
    # Dark reflective sightseeing window belt around equator
    cyl_obj("OP_Lower_ObsGlass", (0.0, 0.0, z_low), 0.592, 0.14, M["pa_glass"], vertices=32, parent=pg)
    # Upper & lower glowing magenta-gold pearl collars
    cyl_obj("OP_Lower_LED_Top", (0.0, 0.0, z_low + 0.10), 0.595, 0.030, M["cbd_led_magenta"], vertices=32, parent=pg)
    cyl_obj("OP_Lower_LED_Bot", (0.0, 0.0, z_low - 0.10), 0.595, 0.030, M["cbd_led_gold"], vertices=32, parent=pg)
    cyl_obj("OP_Lower_DeckRing", (0.0, 0.0, z_low - 0.42), 0.46, 0.06, M["pearl_silver"], vertices=28, parent=pg)

    # 4. Three Vertical Silver Shafts rising from Lower Pearl to Upper Pearl
    z_high = 3.94
    for k in range(3):
        ang = math.radians(30.0 + k * 120.0)
        sx, sy = math.cos(ang) * 0.25, math.sin(ang) * 0.25
        cyl_obj(f"OP_VertShaft_{k}", (sx, sy, (z_low + z_high) / 2.0), 0.088, z_high - z_low, M["pearl_silver"], vertices=18, parent=pg)
        # Vertical glowing LED accent strip facing outward
        lx, ly = math.cos(ang) * 0.345, math.sin(ang) * 0.345
        box_obj(f"OP_ShaftLED_{k}", (lx, ly, (z_low + z_high) / 2.0), (0.025, 0.025, z_high - z_low - 0.55), M["cbd_led_cyan"], bevel=0.004, parent=pg)

    # 3 Mid-shaft observation / truss rings + mini pearls between the shafts
    for idx, rz in enumerate((2.55, 2.95, 3.35)):
        cyl_obj(f"OP_MidRing_{idx}", (0.0, 0.0, rz), 0.35, 0.055, M["pearl_silver"], vertices=24, parent=pg)
        cyl_obj(f"OP_MidRingLED_{idx}", (0.0, 0.0, rz), 0.362, 0.022, M["cbd_led_gold"] if idx == 1 else M["cbd_led_magenta"], vertices=24, parent=pg)
    sphere_obj("OP_Center_MiniPearl", (0.0, 0.0, 2.95), 0.16, M["pearl_rose"], subdivisions=3, parent=pg)

    # 5. Upper Main Pearl Sphere (z = 3.94, r = 0.42)
    sphere_obj("OP_Upper_Pearl", (0.0, 0.0, z_high), (0.42, 0.42, 0.40), M["pearl_rose"], subdivisions=4, parent=pg)
    cyl_obj("OP_Upper_ObsGlass", (0.0, 0.0, z_high), 0.432, 0.11, M["pa_glass"], vertices=28, parent=pg)
    cyl_obj("OP_Upper_LED_Top", (0.0, 0.0, z_high + 0.075), 0.436, 0.025, M["cbd_led_cyan"], vertices=28, parent=pg)
    cyl_obj("OP_Upper_LED_Bot", (0.0, 0.0, z_high - 0.075), 0.436, 0.025, M["cbd_led_magenta"], vertices=28, parent=pg)

    # 6. Space Capsule Sphere & Broadcast Antenna Spire (up to z = 6.18)
    cyl_obj("OP_Upper_Neck", (0.0, 0.0, 4.54), 0.11, 0.56, M["pearl_silver"], vertices=18, radius2=0.085, parent=pg)
    sphere_obj("OP_Space_Capsule", (0.0, 0.0, 4.88), (0.22, 0.22, 0.21), M["pearl_rose"], subdivisions=3, parent=pg)
    cyl_obj("OP_Capsule_LED", (0.0, 0.0, 4.88), 0.228, 0.036, M["bamboo_crown"], vertices=24, parent=pg)
    # Tapered spire with glowing broadcast beacon
    cyl_obj("OP_Spire_Lower", (0.0, 0.0, 5.34), 0.068, 0.56, M["pearl_silver"], vertices=14, radius2=0.036, parent=pg)
    cyl_obj("OP_Spire_Band",  (0.0, 0.0, 5.62), 0.044, 0.12, M["pearl_rose"], vertices=14, radius2=0.032, parent=pg)
    cyl_obj("OP_Spire_Upper", (0.0, 0.0, 5.92), 0.032, 0.52, M["pearl_silver"], vertices=12, radius2=0.008, parent=pg)
    sphere_obj("OP_Spire_Beacon", (0.0, 0.0, 6.20), 0.034, M["bamboo_crown"], subdivisions=2, parent=pg)
    return pg


# ---------------------------------------------------------------------------
# Landmark #2: Shanghai Tower (上海中心大厦 — 120° Twisting Spiral Mega-Tower)
# ---------------------------------------------------------------------------
def _shanghai_tower_ring(r, twist_rad, n_pts=30):
    """Curved Reuleaux-triangle profile with Shanghai Tower's signature recessed V-notch."""
    pts = []
    for i in range(n_pts):
        t = (i / n_pts) * 2.0 * math.pi
        # Rounded triangle modulation
        rad = r * (1.0 + 0.145 * math.cos(3.0 * t))
        # Signature spiral vertical V-notch near t = pi/3
        dt = math.atan2(math.sin(t - math.pi / 3.0), math.cos(t - math.pi / 3.0))
        if abs(dt) < 0.26:
            notch = 0.14 * (1.0 - abs(dt) / 0.26)
            rad *= (1.0 - notch)
        ang = t + twist_rad
        pts.append((math.cos(ang) * rad, math.sin(ang) * rad))
    return pts


def build_shanghai_tower(root, M):
    sg = make_empty("Landmark_Shanghai_Tower", location=(0.16, 1.44, 0.0), parent=root)

    # Podium base (clear of viaduct y=2.63 and front building y=0.24)
    cyl_obj("ST_Podium_Base", (0.0, 0.0, 0.18), 0.86, 0.36, M["podium_glass"], vertices=24, bevel=0.015, parent=sg)
    cyl_obj("ST_Podium_Cap",  (0.0, 0.0, 0.38), 0.90, 0.07, M["pa_steel"], vertices=24, bevel=0.015, parent=sg)

    # Twisting glass main body lofted via bmesh (z = 0.34 -> 5.05, twist = 118°)
    n_rings = 24
    n_pts = 30
    z0, z1 = 0.34, 5.05
    total_twist = math.radians(118.0)

    bm = bmesh.new()
    rings_verts = []
    for ri in range(n_rings + 1):
        f = ri / n_rings
        z_base = z0 + f * (z1 - z0)
        r = 0.78 * (1.0 - 0.30 * f)
        twist = f * total_twist
        ring_xy = _shanghai_tower_ring(r, twist, n_pts=n_pts)
        v_ring = []
        for idx, (x, y) in enumerate(ring_xy):
            # Sloped asymmetric crown at top (signature Shanghai Tower diagonal roof cut!)
            t_local = (idx / n_pts) * 2.0 * math.pi
            slope_add = 0.32 * math.sin(t_local - 0.4) * (f ** 3.2)
            v_ring.append(bm.verts.new((x, y, z_base + slope_add)))
        rings_verts.append(v_ring)

    bm.verts.ensure_lookup_table()
    for ri in range(n_rings):
        for i in range(n_pts):
            j = (i + 1) % n_pts
            bm.faces.new([
                rings_verts[ri][i],
                rings_verts[ri][j],
                rings_verts[ri + 1][j],
                rings_verts[ri + 1][i],
            ])
    bm.faces.new(list(reversed(rings_verts[0])))
    bm.faces.new(rings_verts[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("ST_Twisting_Glass", bm, M["bamboo_glass"], parent=sg, smooth=True)

    # 8 Horizontal Silver Sky-Garden Zone Rings + Recessed Glowing Office Windows
    rng = random.Random(310)
    for zi in range(1, 9):
        f = zi / 9.0
        z_ring = z0 + f * (z1 - z0) * 0.96
        r = 0.78 * (1.0 - 0.30 * f) * 1.022
        twist = f * total_twist
        pts2 = _shanghai_tower_ring(r, twist, n_pts=28)
        pts3 = [(x, y, z_ring) for (x, y) in pts2] + [(pts2[0][0], pts2[0][1], z_ring)]
        tube_curve(f"ST_ZoneRing_{zi}", pts3, 0.026, M["bamboo_grid"], parent=sg, bevel_res=3)

        # Sleek flush glowing office window bands inset slightly cleanly behind ribs
        z_win = z_ring - 0.22
        rw = 0.78 * (1.0 - 0.30 * (f - 0.04)) * 1.002
        tw = (f - 0.04) * total_twist
        w_pts = _shanghai_tower_ring(rw, tw, n_pts=24)
        for wi in range(0, 24, 3):
            if rng.random() < 0.65:
                wx, wy = w_pts[wi]
                # Tangent angle along ring for flush alignment
                nx_p, ny_p = w_pts[(wi + 1) % 24]
                px_p, py_p = w_pts[(wi - 1) % 24]
                tang_ang = math.atan2(ny_p - py_p, nx_p - px_p)
                wmat = M["window_lit_warm"] if (zi + wi) % 3 != 0 else M["window_lit_soft"]
                box_obj(
                    f"ST_Win_{zi}_{wi}",
                    (wx, wy, z_win),
                    (0.22, 0.028, 0.085),
                    wmat,
                    bevel=0.004,
                    rotation=(0.0, 0.0, tang_ang),
                    parent=sg,
                )

    # Signature Spiraling Cyan & Gold LED Ribbons hugging the 3 twisting ridges flush
    for corner_i, (t_corner, led_mat) in enumerate((
        (0.0, M["cbd_led_cyan"]),
        (2.0 * math.pi / 3.0, M["cbd_led_gold"]),
        (4.0 * math.pi / 3.0, M["cbd_led_cyan"]),
    )):
        rib_pts = []
        for ri in range(n_rings + 1):
            f = ri / n_rings
            z_b = z0 + f * (z1 - z0)
            r = 0.78 * (1.0 - 0.30 * f) * 1.142
            ang = t_corner + f * total_twist
            slope_add = 0.32 * math.sin(t_corner - 0.4) * (f ** 3.2)
            rib_pts.append((math.cos(ang) * r, math.sin(ang) * r, z_b + slope_add))
        tube_curve(f"ST_SpiralLED_{corner_i}", rib_pts, 0.022, led_mat, parent=sg, bevel_res=3)

    # Crown Glowing Rim tracing the diagonal top parapet
    top_pts = []
    for i in range(n_pts + 1):
        idx = i % n_pts
        t_local = (idx / n_pts) * 2.0 * math.pi
        r = 0.78 * 0.70 * 1.02 * (1.0 + 0.145 * math.cos(3.0 * t_local))
        ang = t_local + total_twist
        slope_add = 0.32 * math.sin(t_local - 0.4)
        top_pts.append((math.cos(ang) * r, math.sin(ang) * r, z1 + slope_add + 0.02))
    tube_curve("ST_Crown_Rim", top_pts, 0.036, M["bamboo_crown"], parent=sg, bevel_res=4)

    return sg


# ---------------------------------------------------------------------------
# Hero Street Building: Wukang / Shikumen Art Deco Red-Brick Corner Café
# ---------------------------------------------------------------------------
def build_wukang_corner_building(root, M):
    # Positioned back so striped café awning, lanterns & bistro tables stay strictly inside sidewalk y >= -1.12!
    wg = make_empty("Hero_Wukang_Shikumen", location=(-0.38, -0.18, 0.0), parent=root)
    W, D = 2.18, 1.14
    H_g, H_u = 0.72, 0.92

    # 1. Cream Carved Stone Ground Floor Base (Arcade + Shikumen details)
    box_obj("WK_Ground_Core", (-0.06, 0.0, H_g / 2.0), (W - 0.12, D, H_g), M["cream_stone"], bevel=0.022, parent=wg)
    # Iconic Curved Wukang Corner Bay on Front-Right (+X, -Y)
    cyl_obj("WK_Corner_Ground", (W / 2.0 - 0.16, -D / 2.0 + 0.24, H_g / 2.0), 0.34, H_g, M["cream_stone"], vertices=24, parent=wg)

    # Warm glowing ground café windows & Shikumen arched door
    for wx in (-0.72, -0.22, 0.28):
        box_obj(f"WK_ShopWin_{wx:.2f}", (wx, -D / 2.0 - 0.008, 0.37), (0.36, 0.04, 0.46), M["shop_interior"], bevel=0.008, parent=wg)
        box_obj(f"WK_ShopFrame_{wx:.2f}", (wx, -D / 2.0 - 0.015, 0.37), (0.39, 0.025, 0.03), M["iron_emerald"], bevel=0.004, parent=wg)
        box_obj(f"WK_ShopMullion_{wx:.2f}", (wx, -D / 2.0 - 0.015, 0.37), (0.025, 0.025, 0.46), M["iron_emerald"], bevel=0.004, parent=wg)
    # Curved corner café showcase window
    cyl_obj("WK_Corner_Glass", (W / 2.0 - 0.16, -D / 2.0 + 0.24, 0.38), 0.352, 0.42, M["podium_glass"], vertices=24, parent=wg)
    # Side-right ground window facing Road B
    box_obj("WK_SideWin_G", (W / 2.0 - 0.04, 0.16, 0.37), (0.04, 0.44, 0.46), M["shop_interior"], bevel=0.008, parent=wg)

    # Striped Burgundy-Cream Café Awning along front facade
    box_obj("WK_Awning", (-0.18, -D / 2.0 - 0.18, 0.65), (1.42, 0.38, 0.055), M["awning"], bevel=0.014, rotation=(math.radians(17), 0, 0), parent=wg)

    # Sidewalk Parisian/Shanghai Bistro Tables & Chairs in front of café
    for idx, tx in enumerate((-0.68, -0.14)):
        cyl_obj(f"WK_TableTop_{idx}", (tx, -D / 2.0 - 0.20, 0.21), 0.095, 0.022, M["cream_stone"], vertices=16, parent=wg)
        cyl_obj(f"WK_TableLeg_{idx}", (tx, -D / 2.0 - 0.20, 0.105), 0.018, 0.20, M["iron_emerald"], vertices=10, parent=wg)
        for dx in (-0.13, 0.13):
            cyl_obj(f"WK_Chair_{idx}_{dx:.2f}", (tx + dx, -D / 2.0 - 0.20, 0.11), 0.042, 0.12, M["stool_red"], vertices=12, parent=wg)

    # 2. Terracotta Red-Brick Upper Stories + Cream Horizontal Art Deco Cornices
    z_u = H_g + H_u / 2.0
    box_obj("WK_Upper_Brick", (-0.06, 0.0, z_u), (W - 0.12, D - 0.02, H_u), M["red_brick"], bevel=0.022, parent=wg)
    cyl_obj("WK_Corner_Upper", (W / 2.0 - 0.16, -D / 2.0 + 0.24, z_u), 0.34, H_u, M["red_brick"], vertices=24, parent=wg)

    # Signature Horizontal Cream Stone Cornice Bands (strong Wukang Mansion silhouette!)
    for idx, cz in enumerate((H_g + 0.02, H_g + 0.48, H_g + H_u + 0.02)):
        box_obj(f"WK_Cornice_{idx}", (-0.06, 0.0, cz), (W - 0.02, D + 0.08, 0.075), M["cream_stone"], bevel=0.016, parent=wg)
        cyl_obj(f"WK_CornerCornice_{idx}", (W / 2.0 - 0.16, -D / 2.0 + 0.24, cz), 0.375, 0.075, M["cream_stone"], vertices=24, parent=wg)

    # Upper French Windows + Wrought-Iron Balconies (2 rows on front & side)
    for rz_i, wz in enumerate((H_g + 0.24, H_g + 0.70)):
        for wx_i, wx in enumerate((-0.74, -0.22, 0.30)):
            wmat = M["window_lit_warm"] if (rz_i + wx_i) % 2 == 0 else M["window_lit_soft"]
            box_obj(f"WK_UpWinF_{rz_i}_{wx_i}", (wx, -D / 2.0 - 0.01, wz), (0.28, 0.036, 0.30), wmat, bevel=0.008, parent=wg)
            box_obj(f"WK_UpSillF_{rz_i}_{wx_i}", (wx, -D / 2.0 - 0.035, wz - 0.16), (0.34, 0.07, 0.036), M["cream_stone"], bevel=0.008, parent=wg)
            # Wrought-iron balcony rail
            box_obj(f"WK_BalcRail_{rz_i}_{wx_i}", (wx, -D / 2.0 - 0.06, wz - 0.09), (0.32, 0.016, 0.018), M["iron_emerald"], bevel=0.004, parent=wg)
            for bi in (-0.12, -0.04, 0.04, 0.12):
                box_obj(f"WK_BalcBar_{rz_i}_{wx_i}_{bi:.2f}", (wx + bi, -D / 2.0 - 0.06, wz - 0.125), (0.012, 0.012, 0.07), M["iron_emerald"], bevel=0.002, parent=wg)
        # Side-right upper windows facing Road B
        box_obj(f"WK_UpWinR_{rz_i}", (W / 2.0 - 0.04, 0.18, wz), (0.036, 0.34, 0.30), M["window_lit_warm"], bevel=0.008, parent=wg)
        box_obj(f"WK_UpSillR_{rz_i}", (W / 2.0 - 0.015, 0.18, wz - 0.16), (0.07, 0.40, 0.036), M["cream_stone"], bevel=0.008, parent=wg)

    # Curved Corner Turret Upper Windows
    for rz_i, wz in enumerate((H_g + 0.24, H_g + 0.70)):
        cyl_obj(f"WK_CornerWin_{rz_i}", (W / 2.0 - 0.16, -D / 2.0 + 0.24, wz), 0.348, 0.26, M["window_lit_warm"] if rz_i == 0 else M["window_lit_soft"], vertices=24, parent=wg)

    # 3. French Concession Mansard Slate Roof + Terracotta Trim + Dormers + Turret Dome
    z_roof = H_g + H_u + 0.05
    box_obj("WK_Mansard_Low", (-0.06, 0.0, z_roof + 0.16), (W - 0.20, D - 0.10, 0.30), M["mansard_slate"], bevel=0.045, parent=wg)
    box_obj("WK_Mansard_Cap", (-0.06, 0.0, z_roof + 0.33), (W - 0.38, D - 0.28, 0.08), M["terracotta_tile"], bevel=0.020, parent=wg)
    # Dormer windows along front roof
    for dx in (-0.64, -0.08):
        box_obj(f"WK_DormerBody_{dx:.2f}", (dx, -D / 2.0 + 0.14, z_roof + 0.18), (0.26, 0.20, 0.22), M["cream_stone"], bevel=0.014, parent=wg)
        box_obj(f"WK_DormerGlass_{dx:.2f}", (dx, -D / 2.0 + 0.035, z_roof + 0.18), (0.16, 0.03, 0.14), M["window_lit_soft"], bevel=0.005, parent=wg)
        box_obj(f"WK_DormerCap_{dx:.2f}", (dx, -D / 2.0 + 0.14, z_roof + 0.31), (0.30, 0.24, 0.045), M["mansard_slate"], bevel=0.010, parent=wg)
    # Curved Corner Turret Cupola & Brass Finial
    cyl_obj("WK_Turret_Roof", (W / 2.0 - 0.16, -D / 2.0 + 0.24, z_roof + 0.20), 0.35, 0.34, M["mansard_slate"], vertices=24, radius2=0.14, parent=wg)
    cyl_obj("WK_Turret_Rim",  (W / 2.0 - 0.16, -D / 2.0 + 0.24, z_roof + 0.03), 0.37, 0.05, M["brass_trim"], vertices=24, parent=wg)
    cyl_obj("WK_Turret_Finial", (W / 2.0 - 0.16, -D / 2.0 + 0.24, z_roof + 0.46), 0.018, 0.24, M["brass_trim"], vertices=10, radius2=0.005, parent=wg)
    sphere_obj("WK_Turret_Orb", (W / 2.0 - 0.16, -D / 2.0 + 0.24, z_roof + 0.39), 0.055, M["brass_trim"], subdivisions=2, parent=wg)

    # 4. Crisp Non-Mirrored Shanghai Signs (using sign_box!)
    # Main Fascia Sign: 上海
    sign_box("Sign_Shanghai_Main", (-0.22, -D / 2.0 - 0.09, H_g + 0.04), (1.14, 0.07, 0.34), M["sh_main_sign"], M["brass_trim"], face_axis="y", parent=wg)
    # Projecting Vertical Left-Corner Café Sign: 咖啡 (unobstructed & cleanly balanced!)
    sign_box("Sign_Shanghai_Cafe", (-W / 2.0 - 0.18, -D / 2.0 + 0.02, H_g + 0.44), (0.28, 0.08, 0.68), M["cafe_sign"], M["iron_emerald"], face_axis="y", parent=wg)
    for bz in (H_g + 0.24, H_g + 0.64):
        box_obj(f"Sign_Cafe_Bracket_{bz:.2f}", (-W / 2.0 - 0.01, -D / 2.0 + 0.02, bz), (0.14, 0.036, 0.036), M["iron_emerald"], bevel=0.005, parent=wg)
    # Side Plaque facing Road B: 外滩
    sign_box("Sign_Shanghai_Bund", (W / 2.0 + 0.02, 0.20, H_g + 0.04), (0.07, 0.62, 0.25), M["bund_sign"], M["brass_trim"], face_axis="x", parent=wg)

    # 5. Back Wall 360° Craft (Shikumen Courtyard Door, Back Windows, AC Units & 弄堂 Plaque)
    for bx in (-0.68, -0.14, 0.38):
        box_obj(f"WK_BackWin_U_{bx:.2f}", (bx, D / 2.0 + 0.01, H_g + 0.56), (0.28, 0.036, 0.30), M["window_lit_soft"], bevel=0.008, parent=wg)
        box_obj(f"WK_BackSill_U_{bx:.2f}", (bx, D / 2.0 + 0.03, H_g + 0.40), (0.34, 0.06, 0.035), M["cream_stone"], bevel=0.006, parent=wg)
    # Shikumen stone-framed alley door
    box_obj("WK_Back_DoorFrame", (-0.14, D / 2.0 + 0.02, 0.34), (0.44, 0.06, 0.62), M["cream_stone"], bevel=0.014, parent=wg)
    box_obj("WK_Back_DoorLeaf",  (-0.14, D / 2.0 + 0.04, 0.30), (0.30, 0.04, 0.50), M["wood_dark"], bevel=0.008, parent=wg)
    sign_box("Sign_Shanghai_Alley", (-0.14, D / 2.0 + 0.06, 0.74), (0.62, 0.065, 0.24), M["alley_sign"], M["iron_emerald"], face_axis="y", parent=wg)
    for idx, ax in enumerate((-0.78, 0.48)):
        box_obj(f"WK_Back_AC_{idx}", (ax, D / 2.0 + 0.11, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=wg)
        cyl_obj(f"WK_Back_ACFan_{idx}", (ax, D / 2.0 + 0.19, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=wg)

    # 6. Swaying Warm Lanterns (Anim_Lantern_0..3)
    for i, lx in enumerate((-0.88, -0.44, 0.02, 0.44)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.34, 0.56), parent=wg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.062, 0.062, 0.082), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.034, 0.020, M["brass_trim"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.030, 0.020, M["brass_trim"], vertices=10, parent=lg)

    return wg


# ---------------------------------------------------------------------------
# Shanghai Street DNA: London Plane Trees (法国梧桐), Bund Shelter & Metro Totem
# ---------------------------------------------------------------------------
def build_london_plane_tree(name, location, scale, M, parent, seed=10):
    rng = random.Random(seed)
    tg = make_empty(name, location=location, parent=parent)
    # Sculpted stone tree pit
    box_obj(f"{name}_Pit", (0.0, 0.0, 0.035), (0.50 * scale, 0.50 * scale, 0.07), M["planter_stone"], bevel=0.012, parent=tg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.045), (0.38 * scale, 0.38 * scale, 0.06), M["soil_dark"], bevel=0.008, parent=tg)

    # Dappled pale bark trunk splitting into 3 graceful French-Concession limbs
    cyl_obj(f"{name}_Trunk", (0.0, 0.0, 0.42 * scale), 0.092 * scale, 0.84 * scale, M["plane_bark"], vertices=12, radius2=0.068 * scale, parent=tg)
    branches = [
        [(0.0, 0.0, 0.72 * scale), ( 0.24 * scale, -0.10 * scale, 1.12 * scale)],
        [(0.0, 0.0, 0.74 * scale), (-0.22 * scale,  0.14 * scale, 1.15 * scale)],
        [(0.0, 0.0, 0.78 * scale), ( 0.04 * scale,  0.22 * scale, 1.18 * scale)],
    ]
    for bi, pts in enumerate(branches):
        tube_curve(f"{name}_Branch_{bi}", pts, 0.040 * scale, M["plane_bark"], parent=tg, bevel_res=3)

    # Layered lush London Plane canopy (jade green + sunlit chartreuse + warm gold tips)
    canopy_specs = [
        ( 0.00,  0.00, 1.38, 0.44, M["plane_leaf_deep"]),
        ( 0.30, -0.14, 1.24, 0.34, M["plane_leaf_sun"]),
        (-0.28,  0.16, 1.28, 0.35, M["plane_leaf_deep"]),
        ( 0.14,  0.26, 1.26, 0.32, M["plane_leaf_sun"]),
        (-0.22, -0.22, 1.18, 0.30, M["plane_leaf_deep"]),
        ( 0.06, -0.06, 1.56, 0.30, M["plane_leaf_sun"]),
        ( 0.32,  0.14, 1.38, 0.25, M["plane_leaf_gold"]),
        (-0.30, -0.04, 1.40, 0.24, M["plane_leaf_gold"]),
    ]
    for ci, (cx, cy, cz, r, cmat) in enumerate(canopy_specs):
        jx = rng.uniform(-0.02, 0.02)
        jy = rng.uniform(-0.02, 0.02)
        sphere_obj(
            f"{name}_Canopy_{ci}",
            ((cx + jx) * scale, (cy + jy) * scale, cz * scale),
            (r * scale * 1.12, r * scale * 1.05, r * scale * 0.86),
            cmat,
            subdivisions=2,
            parent=tg,
        )
    return tg


def build_shanghai_street_features(root, M):
    fg = make_empty("Shanghai_Street_Features", parent=root)

    # 1. Vintage Bund / French Concession Wrought-Iron Bus Shelter (front-left sidewalk)
    shg = make_empty("Bund_Bus_Shelter", location=(-2.26, -3.34, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.58, 0.58):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.026, 0.86, M["iron_emerald"], vertices=12, parent=shg)
    # Arched dark-emerald glass-and-iron roof canopy
    box_obj("Shelter_RoofBase", (0.0, -0.02, 0.88), (1.42, 0.58, 0.065), M["iron_emerald"], bevel=0.022, parent=shg)
    box_obj("Shelter_RoofCrest", (0.0, -0.02, 0.935), (1.16, 0.32, 0.055), M["brass_trim"], bevel=0.016, parent=shg)
    # Back glowing Shanghai Metro Transit Map display
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.06, 0.065, 0.62), M["iron_emerald"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.94, 0.014, 0.50), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.94, 0.014, 0.50), M["transit_map"], bevel=0.004, parent=shg)
    # Wooden bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.88, 0.18, 0.036), M["wood_dark"], bevel=0.008, parent=shg)
    for lx in (-0.34, 0.34):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["iron_emerald"], bevel=0.005, parent=shg)

    # 2. Shanghai Metro Crimson 'M' Totem on main plaza (clear of pedestrians & café sign!)
    mg = make_empty("Shanghai_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["iron_emerald"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["metal_light"], face_axis="y", parent=mg)

    # 3. Street Vending Machine facing camera-front (tucked at x=3.56 clear of right pedestrian lane!)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["bus_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["maglev_blue"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. London Plane Trees (法国梧桐) — crisp street foliage with zero streetlamp collision
    build_london_plane_tree("Tree_Plane_FrontLeft",  (-3.16, -0.28, 0.0), 1.04, M, fg, seed=21)
    build_london_plane_tree("Tree_Plane_RightSide",  ( 3.46,  1.28, 0.0), 0.96, M, fg, seed=22)
    build_london_plane_tree("Tree_Plane_RightFront", ( 3.44, -3.32, 0.0), 0.78, M, fg, seed=23)

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_shanghai_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_shanghai_textures()
    M = create_shanghai_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=520, bush_accent_mat=M["rose_bloom"])
    build_oriental_pearl_tower(root, M)
    build_shanghai_tower(root, M)
    build_wukang_corner_building(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["maglev_blue"],
        portal_accent_mat=M["maglev_blue"],
        flower_mats=[M["magnolia_white"], M["rose_bloom"], M["magnolia_white"]],
        seed=521,
    )
    build_shanghai_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["iron_emerald"])
    # Tuck back streetlamp cleanly by the back bench away from Wukang roof
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Shanghai Mint-Turquoise Taxi + Red-Cream Sightseeing Van
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_mint"], M["car_white"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["bus_red"],   M["bus_cream"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-3.95, 1.85, 5.75), loc2=(1.60, 2.55, 4.70))

    setup_studio_and_export(
        root,
        city_slug="shanghai",
        opts=opts,
        sky_top="#7eb6e6",
        sky_mid="#d2e6f7",
        sky_bot="#eff0eb",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_shanghai_diorama()
