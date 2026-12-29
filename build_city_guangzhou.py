"""Guangzhou (广州) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Canton Tower "Xiaomanyao" (广州塔「小蛮腰」) — true mathematical twisted hyperboloid oval steel lattice,
                24 spiraling columns, elliptical rings, rainbow LED belts, rooftop deck & broadcast spire
  - Back-Right: Guangzhou IFC West Tower (广州国际金融中心·西塔) — curved barrel-tapered rounded-triangle glass diagrid tower
  - Front-Ctr:  Xiguan Qilou Dim Sum & Herbal Tea House (西关骑楼·早茶凉茶铺) — ochre & coral Lingnan arcade,
                Tanglong sliding wood bars (趟栊门), 4-color Manchu stained-glass windows (满洲窗),
                stepped Lingnan pediment, swaying lanterns & crisp non-mirrored signs (广州/早茶/西关/糖水)
  - Elevated:   Guangzhou Pearl River Elevated Metro/Tram (white + emerald-green floral livery) + Kapok viaduct planters
  - Street:     Guangzhou Metro crimson Ram-Horn 'Y' totem (羊角标), Lingnan-eave bus shelter, blooming fiery-red
                Kapok trees (英雄花木棉树), emerald-gold Guangzhou taxi & Pearl River blue-white electric shuttle

Outputs:
  models/guangzhou.blend, models/guangzhou.glb, models/guangzhou_preview.png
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
# Crisp Geometric Chinese Glyphs for Guangzhou Signs (Non-Mirrored sRGB)
# ---------------------------------------------------------------------------
def _r(img, x0, y0, x1, y1, col):
    draw_rounded_rect(img, x0, y0, x1, y1, 0.008, col)


def draw_char_guang(img, x0, y0, w, h, col):
    """广"""
    _r(img, x0 + w * 0.44, y0 + h * 0.78, x0 + w * 0.56, y0 + h * 0.92, col)
    _r(img, x0 + w * 0.14, y0 + h * 0.66, x0 + w * 0.90, y0 + h * 0.76, col)
    _r(img, x0 + w * 0.16, y0 + h * 0.14, x0 + w * 0.27, y0 + h * 0.72, col)


def draw_char_zhou(img, x0, y0, w, h, col):
    """州 (crisp 3 vertical strokes + 3 offset diagonal droplets)"""
    # Three tall distinct vertical strokes
    _r(img, x0 + w * 0.24, y0 + h * 0.14, x0 + w * 0.34, y0 + h * 0.84, col)
    _r(img, x0 + w * 0.51, y0 + h * 0.16, x0 + w * 0.61, y0 + h * 0.84, col)
    _r(img, x0 + w * 0.78, y0 + h * 0.10, x0 + w * 0.89, y0 + h * 0.90, col)
    # Three crisp dots clearly to the left of each stroke
    _r(img, x0 + w * 0.05, y0 + h * 0.42, x0 + w * 0.16, y0 + h * 0.58, col)
    _r(img, x0 + w * 0.37, y0 + h * 0.44, x0 + w * 0.46, y0 + h * 0.58, col)
    _r(img, x0 + w * 0.65, y0 + h * 0.44, x0 + w * 0.74, y0 + h * 0.58, col)


def draw_char_zao(img, x0, y0, w, h, col, bg):
    """早"""
    # 日 top
    _r(img, x0 + w * 0.20, y0 + h * 0.52, x0 + w * 0.80, y0 + h * 0.88, col)
    _r(img, x0 + w * 0.30, y0 + h * 0.72, x0 + w * 0.70, y0 + h * 0.80, bg)
    _r(img, x0 + w * 0.30, y0 + h * 0.58, x0 + w * 0.70, y0 + h * 0.66, bg)
    # 十 bottom
    _r(img, x0 + w * 0.10, y0 + h * 0.32, x0 + w * 0.90, y0 + h * 0.42, col)
    _r(img, x0 + w * 0.45, y0 + h * 0.10, x0 + w * 0.55, y0 + h * 0.54, col)


def draw_char_cha(img, x0, y0, w, h, col):
    """茶"""
    _r(img, x0 + w * 0.12, y0 + h * 0.74, x0 + w * 0.88, y0 + h * 0.84, col)
    _r(img, x0 + w * 0.28, y0 + h * 0.66, x0 + w * 0.38, y0 + h * 0.92, col)
    _r(img, x0 + w * 0.62, y0 + h * 0.66, x0 + w * 0.72, y0 + h * 0.92, col)
    _r(img, x0 + w * 0.16, y0 + h * 0.48, x0 + w * 0.84, y0 + h * 0.58, col)
    _r(img, x0 + w * 0.45, y0 + h * 0.54, x0 + w * 0.55, y0 + h * 0.68, col)
    _r(img, x0 + w * 0.20, y0 + h * 0.28, x0 + w * 0.80, y0 + h * 0.38, col)
    _r(img, x0 + w * 0.45, y0 + h * 0.08, x0 + w * 0.55, y0 + h * 0.48, col)
    _r(img, x0 + w * 0.18, y0 + h * 0.12, x0 + w * 0.36, y0 + h * 0.22, col)
    _r(img, x0 + w * 0.64, y0 + h * 0.12, x0 + w * 0.82, y0 + h * 0.22, col)


def draw_char_xi(img, x0, y0, w, h, col, bg):
    """西"""
    _r(img, x0 + w * 0.10, y0 + h * 0.78, x0 + w * 0.90, y0 + h * 0.88, col)
    _r(img, x0 + w * 0.16, y0 + h * 0.16, x0 + w * 0.84, y0 + h * 0.64, col)
    _r(img, x0 + w * 0.26, y0 + h * 0.25, x0 + w * 0.74, y0 + h * 0.55, bg)
    _r(img, x0 + w * 0.36, y0 + h * 0.36, x0 + w * 0.44, y0 + h * 0.82, col)
    _r(img, x0 + w * 0.56, y0 + h * 0.36, x0 + w * 0.64, y0 + h * 0.82, col)
    _r(img, x0 + w * 0.56, y0 + h * 0.36, x0 + w * 0.74, y0 + h * 0.44, col)


def draw_char_guan_simple(img, x0, y0, w, h, col):
    """关"""
    _r(img, x0 + w * 0.24, y0 + h * 0.72, x0 + w * 0.36, y0 + h * 0.88, col)
    _r(img, x0 + w * 0.64, y0 + h * 0.72, x0 + w * 0.76, y0 + h * 0.88, col)
    _r(img, x0 + w * 0.18, y0 + h * 0.58, x0 + w * 0.82, y0 + h * 0.68, col)
    _r(img, x0 + w * 0.10, y0 + h * 0.36, x0 + w * 0.90, y0 + h * 0.46, col)
    _r(img, x0 + w * 0.45, y0 + h * 0.26, x0 + w * 0.55, y0 + h * 0.66, col)
    _r(img, x0 + w * 0.18, y0 + h * 0.12, x0 + w * 0.46, y0 + h * 0.28, col)
    _r(img, x0 + w * 0.54, y0 + h * 0.12, x0 + w * 0.82, y0 + h * 0.28, col)


def draw_char_tang_sweet(img, x0, y0, w, h, col):
    """糖 (clean architectural glyph)"""
    # 米 left
    _r(img, x0 + w * 0.21, y0 + h * 0.14, x0 + w * 0.29, y0 + h * 0.86, col)
    _r(img, x0 + w * 0.08, y0 + h * 0.48, x0 + w * 0.40, y0 + h * 0.57, col)
    _r(img, x0 + w * 0.10, y0 + h * 0.64, x0 + w * 0.19, y0 + h * 0.76, col)
    _r(img, x0 + w * 0.31, y0 + h * 0.64, x0 + w * 0.39, y0 + h * 0.76, col)
    _r(img, x0 + w * 0.08, y0 + h * 0.22, x0 + w * 0.20, y0 + h * 0.36, col)
    # 唐 right
    _r(img, x0 + w * 0.46, y0 + h * 0.76, x0 + w * 0.92, y0 + h * 0.85, col)
    _r(img, x0 + w * 0.46, y0 + h * 0.14, x0 + w * 0.54, y0 + h * 0.82, col)
    _r(img, x0 + w * 0.56, y0 + h * 0.56, x0 + w * 0.92, y0 + h * 0.65, col)
    _r(img, x0 + w * 0.56, y0 + h * 0.40, x0 + w * 0.90, y0 + h * 0.48, col)
    _r(img, x0 + w * 0.68, y0 + h * 0.42, x0 + w * 0.76, y0 + h * 0.82, col)
    _r(img, x0 + w * 0.58, y0 + h * 0.14, x0 + w * 0.90, y0 + h * 0.34, col)
    _r(img, x0 + w * 0.66, y0 + h * 0.20, x0 + w * 0.82, y0 + h * 0.28, (0.09, 0.22, 0.38))


def draw_char_shui(img, x0, y0, w, h, col):
    """水"""
    _r(img, x0 + w * 0.45, y0 + h * 0.12, x0 + w * 0.55, y0 + h * 0.90, col)
    _r(img, x0 + w * 0.12, y0 + h * 0.54, x0 + w * 0.40, y0 + h * 0.64, col)
    _r(img, x0 + w * 0.14, y0 + h * 0.22, x0 + w * 0.36, y0 + h * 0.56, col)
    _r(img, x0 + w * 0.62, y0 + h * 0.58, x0 + w * 0.88, y0 + h * 0.72, col)
    _r(img, x0 + w * 0.60, y0 + h * 0.18, x0 + w * 0.88, y0 + h * 0.46, col)


def generate_guangzhou_textures():
    textures = generate_common_textures(seed=888, sidewalk_tint=(0.82, 0.80, 0.77))

    # 1. Main Xiguan Fascia Plaque: 广 州 (Gold on Lingnan Heritage Emerald-Teal)
    w, h = 512, 160
    gz = np.zeros((h, w, 4), dtype=np.float32)
    gz[..., :3] = (0.07, 0.32, 0.26)
    gz[..., 3] = 1.0
    gold = (0.98, 0.84, 0.38)
    draw_rounded_rect(gz, 0.02, 0.07, 0.98, 0.93, 0.08, gold)
    draw_rounded_rect(gz, 0.04, 0.14, 0.96, 0.86, 0.06, (0.07, 0.32, 0.26))
    for rx in (0.10, 0.90):
        draw_circle(gz, rx, 0.50, 0.09, gold)
        draw_circle(gz, rx, 0.50, 0.045, (0.07, 0.32, 0.26))
    draw_char_guang(gz, 0.22, 0.16, 0.22, 0.68, gold)
    draw_char_zhou(gz,  0.56, 0.16, 0.22, 0.68, gold)
    textures["gz_main_sign"] = numpy_to_blender_image("Tex_GZ_Main_Sign", gz)

    # 2. Vertical Morning Tea Sign: 早茶 (Warm Gold on Lacquer Crimson)
    w, h = 192, 448
    zc = np.zeros((h, w, 4), dtype=np.float32)
    bg_red = (0.64, 0.11, 0.13)
    zc[..., :3] = bg_red
    zc[..., 3] = 1.0
    draw_rounded_rect(zc, 0.06, 0.03, 0.94, 0.97, 0.07, gold)
    draw_rounded_rect(zc, 0.11, 0.06, 0.89, 0.94, 0.05, bg_red)
    draw_char_zao(zc, 0.18, 0.53, 0.64, 0.35, gold, bg_red)
    draw_char_cha(zc, 0.18, 0.11, 0.64, 0.35, gold)
    textures["dimsum_sign"] = numpy_to_blender_image("Tex_GZ_DimSum_Sign", zc)

    # 3. Side Heritage Plaque: 西关 (Warm Cream on Coral-Burgundy)
    w, h = 384, 160
    xg = np.zeros((h, w, 4), dtype=np.float32)
    bg_coral = (0.52, 0.13, 0.18)
    xg[..., :3] = bg_coral
    xg[..., 3] = 1.0
    draw_rounded_rect(xg, 0.03, 0.08, 0.97, 0.92, 0.08, (0.98, 0.76, 0.42))
    draw_rounded_rect(xg, 0.06, 0.16, 0.94, 0.84, 0.06, bg_coral)
    cream = (1.00, 0.92, 0.72)
    draw_char_xi(xg,          0.16, 0.18, 0.28, 0.64, cream, bg_coral)
    draw_char_guan_simple(xg, 0.56, 0.18, 0.28, 0.64, cream)
    textures["xiguan_sign"] = numpy_to_blender_image("Tex_GZ_Xiguan_Sign", xg)

    # 4. Back Courtyard Plaque (360°): 糖水 (Mint-Cream on Deep Indigo)
    w, h = 384, 160
    ts = np.zeros((h, w, 4), dtype=np.float32)
    ts[..., :3] = (0.09, 0.22, 0.38)
    ts[..., 3] = 1.0
    draw_rounded_rect(ts, 0.03, 0.08, 0.97, 0.92, 0.08, (0.42, 0.92, 0.82))
    draw_rounded_rect(ts, 0.06, 0.16, 0.94, 0.84, 0.06, (0.09, 0.22, 0.38))
    mint = (0.86, 0.99, 0.94)
    draw_char_tang_sweet(ts, 0.16, 0.18, 0.28, 0.64, mint)
    draw_char_shui(ts,       0.56, 0.18, 0.28, 0.64, mint)
    textures["dessert_sign"] = numpy_to_blender_image("Tex_GZ_Dessert_Sign", ts)

    # 5. Guangzhou Metro Iconic Crimson Ram-Horn 'Y' Logo (羊角标!)
    w, h = 256, 256
    gm = np.zeros((h, w, 4), dtype=np.float32)
    gm[..., :3] = (0.98, 0.97, 0.95)
    gm[..., 3] = 1.0
    gz_red = (0.82, 0.12, 0.16)
    draw_rounded_rect(gm, 0.05, 0.05, 0.95, 0.95, 0.20, gz_red)
    draw_rounded_rect(gm, 0.11, 0.11, 0.89, 0.89, 0.15, (0.98, 0.97, 0.95))
    # Stylized symmetrical ram-horn Y emblem in Guangzhou Metro crimson
    # Two curved upper horn circles cut cleanly + central stem
    draw_circle(gm, 0.34, 0.62, 0.20, gz_red)
    draw_circle(gm, 0.34, 0.62, 0.11, (0.98, 0.97, 0.95))
    draw_circle(gm, 0.66, 0.62, 0.20, gz_red)
    draw_circle(gm, 0.66, 0.62, 0.11, (0.98, 0.97, 0.95))
    # Clean bottom cutout under horns & crisp central Y stem
    _r(gm, 0.14, 0.20, 0.44, 0.56, (0.98, 0.97, 0.95))
    _r(gm, 0.56, 0.20, 0.86, 0.56, (0.98, 0.97, 0.95))
    _r(gm, 0.43, 0.18, 0.57, 0.64, gz_red)
    _r(gm, 0.34, 0.72, 0.66, 0.82, (0.98, 0.97, 0.95))
    textures["metro_logo"] = numpy_to_blender_image("Tex_GZ_Metro_Logo", gm)

    return textures


def create_guangzhou_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c67844", soil_dark_hex="#684c40", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18
    em_manchu = 2.1 if night_mode else 0.12

    M.update({
        # Canton Tower steel & core
        "canton_steel": make_mat("Mat_GZ_Canton_Steel", hex_col("#ebeef4"), roughness=0.28, metallic=0.56, specular=0.66),
        "canton_ring": make_mat("Mat_GZ_Canton_Ring", hex_col("#cdd6e2"), roughness=0.32, metallic=0.50),
        "canton_plaza": make_mat("Mat_GZ_Plaza_Stone", hex_col("#e5dfd4"), roughness=0.70),

        # Xiguan Qilou Architecture (Warm Ochre-Cream & Terracotta Coral + Lingnan Grey Tile)
        "xiguan_ochre": make_mat("Mat_GZ_Xiguan_Ochre", hex_col("#e6be78"), roughness=0.64, specular=0.20),
        "xiguan_coral": make_mat("Mat_GZ_Xiguan_Coral", hex_col("#cf6548"), roughness=0.66, specular=0.18),
        "xiguan_cream": make_mat("Mat_GZ_Xiguan_Cream", hex_col("#f4ead6"), roughness=0.60),
        "xiguan_tile": make_mat("Mat_GZ_Lingnan_Tile", hex_col("#434b56"), roughness=0.56),
        "xiguan_wood": make_mat("Mat_GZ_Tanglong_Wood", hex_col("#6e3420"), roughness=0.52),
        "xiguan_jade": make_mat("Mat_GZ_Jade_Trim", hex_col("#166654"), roughness=0.42),

        # 4-Color Manchu Stained Glass Windows (exact WebGL contract names!)
        "manchu_blue": make_mat("Mat_Manchu_Blue", hex_col("#2474db"), roughness=0.18, emission_color=hex_col("#3399ff"), emission_strength=em_manchu),
        "manchu_gold": make_mat("Mat_Manchu_Gold", hex_col("#f5b82e"), roughness=0.18, emission_color=hex_col("#ffd24d"), emission_strength=em_manchu),
        "manchu_ruby": make_mat("Mat_Manchu_Ruby", hex_col("#e63547"), roughness=0.18, emission_color=hex_col("#ff475a"), emission_strength=em_manchu),
        "manchu_jade": make_mat("Mat_Manchu_Jade", hex_col("#24b87a"), roughness=0.18, emission_color=hex_col("#33e696"), emission_strength=em_manchu),

        # Signs (WebGL contract names!)
        "gz_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#125242"), roughness=0.26, emission_strength=em_sign, image=textures["gz_main_sign"], image_emission=True),
        "dimsum_sign": make_mat("Mat_PA_Sign", hex_col("#a31c21"), roughness=0.26, emission_strength=em_sign, image=textures["dimsum_sign"], image_emission=True),
        "xiguan_sign": make_mat("Mat_Neon_Pink", hex_col("#85212e"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["xiguan_sign"], image_emission=True),
        "dessert_sign": make_mat("Mat_Neon_Cyan", hex_col("#173861"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["dessert_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#d11f29"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "tram_emerald": make_mat("Mat_GZ_Tram_Emerald", hex_col("#149964"), roughness=0.24, metallic=0.22, coat=0.48),
        "taxi_emerald": make_mat("Mat_GZ_Taxi_Emerald", hex_col("#189658"), roughness=0.24, coat=0.55),
        "taxi_gold": make_mat("Mat_GZ_Taxi_Gold", hex_col("#f0c038"), roughness=0.26, coat=0.48),
        "bus_pearl_blue": make_mat("Mat_GZ_Bus_Blue", hex_col("#2176c9"), roughness=0.26, coat=0.48),

        # Blooming Kapok Tree (英雄花木棉树) & Subtropical Flora
        "kapok_bark": make_mat("Mat_GZ_Kapok_Bark", hex_col("#7d7368"), roughness=0.84),
        "kapok_red": make_mat("Mat_GZ_Kapok_Red", hex_col("#e83d1e"), roughness=0.46),
        "kapok_orange": make_mat("Mat_GZ_Kapok_Orange", hex_col("#ff6c24"), roughness=0.48),
        "bougain_pink": make_mat("Mat_GZ_Bougain_Pink", hex_col("#e62e78"), roughness=0.50),
        "bamboo_steamer": make_mat("Mat_GZ_Bamboo_Steamer", hex_col("#d9b472"), roughness=0.68),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Canton Tower "Xiaomanyao" (广州塔「小蛮腰」)
# ---------------------------------------------------------------------------
def build_canton_tower(root, M):
    cg = make_empty("Landmark_Canton_Tower", location=(-2.36, 1.22, 0.0), parent=root)

    # 1. Stepped Pearl River Plaza Plinth (r = 0.96, clear of viaduct & IFC)
    cyl_obj("CT_Plinth_Base", (0.0, 0.0, 0.07), 0.96, 0.14, M["canton_plaza"], vertices=32, bevel=0.015, parent=cg)
    cyl_obj("CT_Plinth_Step", (0.0, 0.0, 0.18), 0.84, 0.10, M["canton_steel"], vertices=32, bevel=0.012, parent=cg)
    cyl_obj("CT_Base_LED",    (0.0, 0.0, 0.23), 0.86, 0.025, M["cbd_led_cyan"], vertices=32, parent=cg)

    # 2. Mathematical Twisted Hyperboloid Oval Lattice!
    # Straight tubes connecting bottom ellipse (rot 0°) to top ellipse (rot 54°)
    # naturally pinch into Canton Tower's world-famous "slim waist"!
    z_bot, z_top = 0.20, 4.78
    rx0, ry0 = 0.68, 0.54
    rx1, ry1 = 0.48, 0.37
    twist_rad = math.radians(102.0)  # Strong elegant slim waist around z ≈ 2.95!

    def ell_pt(t_frac, theta, scale=1.0):
        p0x = math.cos(theta) * rx0 * scale
        p0y = math.sin(theta) * ry0 * scale
        th1 = theta + twist_rad
        p1x = math.cos(th1) * rx1 * scale
        p1y = math.sin(th1) * ry1 * scale
        x = (1.0 - t_frac) * p0x + t_frac * p1x
        y = (1.0 - t_frac) * p0y + t_frac * p1y
        z = z_bot + t_frac * (z_top - z_bot)
        return (x, y, z)

    # 20 slender twisted perimeter columns
    n_cols = 20
    for k in range(n_cols):
        th = (k / n_cols) * 2.0 * math.pi
        p_b = ell_pt(0.0, th)
        p_m = ell_pt(0.5, th)
        p_t = ell_pt(1.0, th)
        tube_curve(f"CT_Column_{k}", [p_b, p_m, p_t], 0.017, M["canton_steel"], parent=cg, bevel_res=3)

    # 12 Horizontal / Slightly Slanted Structural Rings + Rainbow Canton Night LED Rings!
    led_cycle = [M["cbd_led_cyan"], M["cbd_led_magenta"], M["cbd_led_gold"]]
    for ri in range(1, 13):
        tf = ri / 13.0
        ring_pts = []
        for k in range(n_cols + 1):
            th = ((k % n_cols) / n_cols) * 2.0 * math.pi
            px, py, pz = ell_pt(tf, th, scale=1.015)
            # Subtle architectural tilt on rings like real Canton Tower
            pz += 0.055 * math.sin(th + tf * 1.4)
            ring_pts.append((px, py, pz))
        tube_curve(f"CT_StructRing_{ri}", ring_pts, 0.016, M["canton_ring"], parent=cg, bevel_res=2)
        if ri in (2, 4, 6, 8, 10, 12):
            led_pts = [(p[0] * 1.03, p[1] * 1.03, p[2] + 0.025) for p in ring_pts]
            tube_curve(f"CT_LEDRing_{ri}", led_pts, 0.016, led_cycle[(ri // 2) % 3], parent=cg, bevel_res=2)

    # 3. Inner Glossy Glass Core Tower (tapered oval core + glowing sky-lobby bands)
    n_s = 14
    bm = bmesh.new()
    rings_v = []
    for si in range(n_s + 1):
        tf = si / n_s
        v_r = []
        for k in range(20):
            th = (k / 20) * 2.0 * math.pi
            px, py, pz = ell_pt(tf, th, scale=0.66)
            v_r.append(bm.verts.new((px, py, pz)))
        rings_v.append(v_r)
    bm.verts.ensure_lookup_table()
    for si in range(n_s):
        for k in range(20):
            k2 = (k + 1) % 20
            bm.faces.new([rings_v[si][k], rings_v[si][k2], rings_v[si + 1][k2], rings_v[si + 1][k]])
    bm.faces.new(list(reversed(rings_v[0])))
    bm.faces.new(rings_v[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("CT_Inner_GlassCore", bm, M["pa_glass"], parent=cg, smooth=True)

    # Sky-lobby warm illuminated glass bands inside the core
    for idx, tf in enumerate((0.20, 0.44, 0.72, 0.90)):
        band_pts = []
        for k in range(21):
            th = ((k % 20) / 20) * 2.0 * math.pi
            px, py, pz = ell_pt(tf, th, scale=0.72)
            band_pts.append((px, py, pz))
        tube_curve(f"CT_CoreGlow_{idx}", band_pts, 0.042, M["window_lit_warm"] if idx % 2 == 0 else M["cbd_led_magenta"], parent=cg, bevel_res=3)

    # 4. Sloped Rooftop Observation Deck + Bubble Tram Rim + Tall Broadcast Spire (up to z = 6.22)
    top_pts = []
    for k in range(25):
        th = ((k % 24) / 24) * 2.0 * math.pi
        px, py, pz = ell_pt(1.0, th, scale=1.06)
        pz += 0.14 * math.sin(th + 0.5)
        top_pts.append((px, py, pz))
    tube_curve("CT_Top_Rim", top_pts, 0.036, M["canton_steel"], parent=cg, bevel_res=4)
    crown_pts = [(p[0] * 1.03, p[1] * 1.03, p[2] + 0.03) for p in top_pts]
    tube_curve("CT_Top_CrownLED", crown_pts, 0.022, M["bamboo_crown"], parent=cg, bevel_res=3)

    # Broadcast Mast rising from rooftop deck
    cyl_obj("CT_Mast_Base",  (0.0, 0.0, 4.98), 0.11, 0.44, M["canton_steel"], vertices=16, radius2=0.075, parent=cg)
    cyl_obj("CT_Mast_Mid",   (0.0, 0.0, 5.42), 0.068, 0.48, M["canton_steel"], vertices=14, radius2=0.038, parent=cg)
    cyl_obj("CT_Mast_Band1", (0.0, 0.0, 5.28), 0.076, 0.10, M["cbd_led_magenta"], vertices=14, parent=cg)
    cyl_obj("CT_Mast_Band2", (0.0, 0.0, 5.66), 0.046, 0.09, M["cbd_led_gold"], vertices=14, parent=cg)
    cyl_obj("CT_Mast_Tip",   (0.0, 0.0, 5.94), 0.032, 0.56, M["canton_steel"], vertices=12, radius2=0.008, parent=cg)
    sphere_obj("CT_Mast_Beacon", (0.0, 0.0, 6.24), 0.035, M["bamboo_crown"], subdivisions=2, parent=cg)

    return cg


# ---------------------------------------------------------------------------
# Landmark #2: Guangzhou IFC West Tower (广州国际金融中心·西塔 — Curved Diagrid)
# ---------------------------------------------------------------------------
def _ifc_ring(r, n_pts=24):
    """Smooth rounded-triangle plan of WilkinsonEyre's Guangzhou IFC West Tower."""
    pts = []
    for i in range(n_pts):
        t = (i / n_pts) * 2.0 * math.pi + math.radians(18.0)
        rad = r * (1.0 + 0.125 * math.cos(3.0 * t))
        pts.append((math.cos(t) * rad, math.sin(t) * rad))
    return pts


def build_guangzhou_ifc(root, M):
    ig = make_empty("Landmark_Guangzhou_IFC", location=(0.16, 1.46, 0.0), parent=root)

    # Podium atrium
    cyl_obj("IFC_Podium_Base", (0.0, 0.0, 0.18), 0.84, 0.36, M["podium_glass"], vertices=24, bevel=0.014, parent=ig)
    cyl_obj("IFC_Podium_Cap",  (0.0, 0.0, 0.38), 0.88, 0.07, M["pa_steel"], vertices=24, bevel=0.014, parent=ig)

    # Curved barrel-tapered glass loft (z = 0.34 .. 4.92)
    z0, z1 = 0.34, 4.92
    n_rings = 20
    n_pts = 24

    def ifc_radius(f):
        # Gentle outward swell near f=0.35 then sleek taper to slender apex!
        return 0.74 * (1.0 + 0.07 * math.sin(f * math.pi) - 0.38 * (f ** 1.25))

    bm = bmesh.new()
    rings_v = []
    for ri in range(n_rings + 1):
        f = ri / n_rings
        z = z0 + f * (z1 - z0)
        r = ifc_radius(f)
        pts2 = _ifc_ring(r, n_pts=n_pts)
        rings_v.append([bm.verts.new((x, y, z)) for (x, y) in pts2])
    bm.verts.ensure_lookup_table()
    for ri in range(n_rings):
        for i in range(n_pts):
            j = (i + 1) % n_pts
            bm.faces.new([rings_v[ri][i], rings_v[ri][j], rings_v[ri + 1][j], rings_v[ri + 1][i]])
    bm.faces.new(list(reversed(rings_v[0])))
    bm.faces.new(rings_v[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("IFC_Glass_Body", bm, M["bamboo_glass"], parent=ig, smooth=True)

    # Iconic White-Silver Diagrid Exoskeleton (6 CW + 6 CCW helical steel ribs!)
    for direction, tag in ((1.0, "CW"), (-1.0, "CCW")):
        for s_i in range(6):
            th0 = (s_i / 6.0) * 2.0 * math.pi + math.radians(18.0)
            pts_d = []
            for ri in range(n_rings + 1):
                f = ri / n_rings
                z = z0 + f * (z1 - z0)
                t = th0 + direction * f * math.radians(160.0)
                r = ifc_radius(f) * 1.015 * (1.0 + 0.125 * math.cos(3.0 * t))
                pts_d.append((math.cos(t) * r, math.sin(t) * r, z))
            tube_curve(f"IFC_Diagrid_{tag}_{s_i}", pts_d, 0.017, M["bamboo_grid"], parent=ig, bevel_res=2)

    # Horizontal floor bands + flush glowing office windows
    rng = random.Random(717)
    for zi in range(1, 9):
        f = zi / 9.0
        z = z0 + f * (z1 - z0)
        r = ifc_radius(f) * 1.018
        pts2 = _ifc_ring(r, n_pts=24)
        pts3 = [(x, y, z) for (x, y) in pts2] + [(pts2[0][0], pts2[0][1], z)]
        tube_curve(f"IFC_FloorRing_{zi}", pts3, 0.018, M["bamboo_grid"], parent=ig, bevel_res=2)

        zw = z - 0.22
        rw = ifc_radius(max(0.0, f - 0.04)) * 0.996
        w_pts = _ifc_ring(rw, n_pts=24)
        for wi in range(0, 24, 3):
            if rng.random() < 0.65:
                wx, wy = w_pts[wi]
                nx_p, ny_p = w_pts[(wi + 1) % 24]
                px_p, py_p = w_pts[(wi - 1) % 24]
                tang = math.atan2(ny_p - py_p, nx_p - px_p)
                wmat = M["window_lit_warm"] if (zi + wi) % 2 == 0 else M["window_lit_soft"]
                box_obj(f"IFC_Win_{zi}_{wi}", (wx, wy, zw), (0.20, 0.026, 0.085), wmat, bevel=0.004, rotation=(0, 0, tang), parent=ig)

    # Glowing Crown Helipad Rim + 3 Vertical Zhujiang Night LED Spines
    r_top = ifc_radius(1.0) * 1.03
    top2 = _ifc_ring(r_top, n_pts=24)
    top3 = [(x, y, z1 + 0.02) for (x, y) in top2] + [(top2[0][0], top2[0][1], z1 + 0.02)]
    tube_curve("IFC_Crown_Rim", top3, 0.036, M["bamboo_crown"], parent=ig, bevel_res=4)
    for ci in range(3):
        t = (ci / 3.0) * 2.0 * math.pi + math.radians(18.0)
        led_pts = []
        for ri in range(n_rings + 1):
            f = ri / n_rings
            z = z0 + f * (z1 - z0)
            r = ifc_radius(f) * 1.142
            led_pts.append((math.cos(t) * r, math.sin(t) * r, z))
        tube_curve(f"IFC_CornerLED_{ci}", led_pts, 0.020, M["cbd_led_cyan"] if ci != 1 else M["cbd_led_gold"], parent=ig, bevel_res=3)

    return ig


# ---------------------------------------------------------------------------
# Hero Street Building: Xiguan Qilou Dim Sum & Herbal Tea House (西关骑楼)
# ---------------------------------------------------------------------------
def build_xiguan_qilou(root, M):
    # Positioned generously inside sidewalk so dim sum tables & lanterns clear pedestrian walkway (y >= -1.04)
    qg = make_empty("Hero_Xiguan_Qilou", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.16, 1.14
    H_g, H_u = 0.78, 0.90

    # 1. Ground Floor Qilou Vaulted Colonnade + Warm Interior + Tanglong Wood Grille Bars (趟栊门)
    # Recessed interior core
    box_obj("XG_Ground_Core", (0.0, 0.14, H_g / 2.0), (W - 0.14, D - 0.30, H_g), M["xiguan_cream"], bevel=0.02, parent=qg)
    box_obj("XG_Shop_Glow",   (0.0, -0.27, 0.39), (W - 0.34, 0.05, 0.56), M["shop_interior"], bevel=0.008, parent=qg)

    # Signature Cantonese Tanglong sliding wooden grille bars across the doorway!
    box_obj("XG_Door_Frame", (-0.04, -0.29, 0.38), (0.62, 0.045, 0.58), M["xiguan_wood"], bevel=0.008, parent=qg)
    box_obj("XG_Door_Glow",  (-0.04, -0.28, 0.38), (0.52, 0.03, 0.50), M["shop_interior"], bevel=0.004, parent=qg)
    for bi in range(6):
        bz = 0.18 + bi * 0.072
        cyl_obj(f"XG_Tanglong_Bar_{bi}", (-0.04, -0.315, bz), 0.011, 0.50, M["xiguan_wood"], vertices=8, rotation=(0, math.radians(90), 0), parent=qg)

    # 4 Front Qilou Arcade Pillars supporting the overhanging 2nd floor
    for idx, px in enumerate((-0.96, -0.32, 0.32, 0.96)):
        box_obj(f"XG_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["xiguan_ochre"], bevel=0.016, parent=qg)
        box_obj(f"XG_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.07), (0.19, 0.19, 0.14), M["xiguan_cream"], bevel=0.014, parent=qg)
        box_obj(f"XG_PillarCap_{idx}", (px, -D / 2.0 + 0.08, H_g - 0.05), (0.18, 0.18, 0.08), M["xiguan_cream"], bevel=0.012, parent=qg)
    # Arcade arch fascia beam
    box_obj("XG_Arcade_Beam", (0.0, -D / 2.0 + 0.08, H_g - 0.06), (W, 0.18, 0.12), M["xiguan_coral"], bevel=0.014, parent=qg)

    # Morning Dim Sum Sidewalk Tables + Bamboo Steamer Baskets (一盅两件早茶笼屉!)
    for idx, tx in enumerate((-0.64, 0.64)):
        cyl_obj(f"XG_Table_{idx}", (tx, -D / 2.0 - 0.14, 0.19), 0.10, 0.025, M["xiguan_cream"], vertices=16, parent=qg)
        cyl_obj(f"XG_TableLeg_{idx}", (tx, -D / 2.0 - 0.14, 0.095), 0.018, 0.18, M["xiguan_wood"], vertices=10, parent=qg)
        # Cute stacked bamboo dim sum steamer on table!
        cyl_obj(f"XG_Steamer_{idx}", (tx + 0.02, -D / 2.0 - 0.14, 0.228), 0.042, 0.048, M["bamboo_steamer"], vertices=14, parent=qg)
        for dx in (-0.13, 0.13):
            cyl_obj(f"XG_Stool_{idx}_{dx:.2f}", (tx + dx, -D / 2.0 - 0.14, 0.10), 0.040, 0.11, M["stool_red"], vertices=12, parent=qg)

    # 2. Second Floor: Warm Xiguan Ochre & Coral Plaster + 4-Color Manchu Stained Glass Windows!
    z_u = H_g + H_u / 2.0
    box_obj("XG_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["xiguan_ochre"], bevel=0.024, parent=qg)
    box_obj("XG_Mid_Cornice", (0.0, 0.0, H_g + 0.02), (W + 0.10, D + 0.10, 0.075), M["xiguan_cream"], bevel=0.016, parent=qg)
    box_obj("XG_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.02), (W + 0.12, D + 0.12, 0.085), M["xiguan_cream"], bevel=0.018, parent=qg)

    # Vertical coral pilasters dividing the 3 front Manchu window bays
    for px in (-1.04, -0.35, 0.35, 1.04):
        box_obj(f"XG_Pilaster_{px:.2f}", (px, -D / 2.0 - 0.01, z_u), (0.09, 0.05, H_u), M["xiguan_coral"], bevel=0.010, parent=qg)

    # 3 Front Bays of 4-Color Manchu Stained-Glass Windows (满洲窗!)
    manchu_mats = [M["manchu_blue"], M["manchu_gold"], M["manchu_ruby"], M["manchu_jade"]]
    for bay_i, bx in enumerate((-0.70, 0.0, 0.70)):
        box_obj(f"XG_ManchuFrame_{bay_i}", (bx, -D / 2.0 - 0.015, z_u + 0.03), (0.46, 0.045, 0.56), M["xiguan_wood"], bevel=0.008, parent=qg)
        # 2x2 colorful Manchu glass panes per window!
        for gx, dx in ((0, -0.095), (1, 0.095)):
            for gz, dz in ((0, 0.115), (1, -0.115)):
                m_mat = manchu_mats[(bay_i + gx * 2 + gz) % 4]
                box_obj(f"XG_ManchuPane_{bay_i}_{gx}_{gz}", (bx + dx, -D / 2.0 - 0.030, z_u + 0.03 + dz), (0.16, 0.022, 0.19), m_mat, bevel=0.004, parent=qg)
        # Carved Jade Balcony Balustrade
        box_obj(f"XG_BalcSill_{bay_i}", (bx, -D / 2.0 - 0.045, z_u - 0.27), (0.48, 0.08, 0.045), M["xiguan_cream"], bevel=0.008, parent=qg)

    # Side-Right Wall (facing Road B): Manchu stained-glass window + ground showcase
    box_obj("XG_SideFrame_U", (W / 2.0 + 0.01, 0.06, z_u + 0.03), (0.045, 0.48, 0.54), M["xiguan_wood"], bevel=0.008, parent=qg)
    for gy, dy in ((0, -0.10), (1, 0.10)):
        for gz, dz in ((0, 0.11), (1, -0.11)):
            box_obj(f"XG_SidePane_{gy}_{gz}", (W / 2.0 + 0.025, 0.06 + dy, z_u + 0.03 + dz), (0.022, 0.17, 0.18), manchu_mats[(gy + gz * 2) % 4], bevel=0.004, parent=qg)
    box_obj("XG_SideWin_G", (W / 2.0 - 0.05, 0.14, 0.39), (0.04, 0.44, 0.46), M["shop_interior"], bevel=0.008, parent=qg)

    # 3. Sculpted Lingnan Qilou Stepped Baroque Pediment Crest + Grey-Tile Pitched Roof!
    z_r = H_g + H_u + 0.06
    box_obj("XG_Roof_Deck", (0.0, 0.04, z_r + 0.12), (W - 0.08, D - 0.12, 0.24), M["xiguan_tile"], bevel=0.030, parent=qg)
    box_obj("XG_Roof_Ridge", (0.0, 0.04, z_r + 0.26), (W - 0.14, 0.16, 0.08), M["xiguan_jade"], bevel=0.018, parent=qg)
    # Stepped Cantonese Front Parapet Pediment (crisp box geometry — zero curved dark-shading artifact!)
    box_obj("XG_Pediment_Low",  (0.0, -D / 2.0 + 0.04, z_r + 0.11), (W + 0.02, 0.11, 0.20), M["xiguan_coral"], bevel=0.016, parent=qg)
    box_obj("XG_Pediment_Mid",  (0.0, -D / 2.0 + 0.04, z_r + 0.26), (1.16, 0.12, 0.16), M["xiguan_ochre"], bevel=0.016, parent=qg)
    box_obj("XG_Pediment_Top",  (0.0, -D / 2.0 + 0.04, z_r + 0.38), (0.58, 0.13, 0.12), M["xiguan_cream"], bevel=0.016, parent=qg)
    sphere_obj("XG_Pediment_Finial", (0.0, -D / 2.0 + 0.04, z_r + 0.48), 0.062, M["taxi_gold"], subdivisions=2, parent=qg)
    for fx in (-0.98, 0.98):
        box_obj(f"XG_ParapetPost_{fx:.2f}", (fx, -D / 2.0 + 0.04, z_r + 0.25), (0.14, 0.14, 0.14), M["xiguan_cream"], bevel=0.014, parent=qg)

    # 4. Crisp Non-Mirrored Cantonese Signs (sign_box!)
    # Main Fascia Plaque: 广 州
    sign_box("Sign_GZ_Main", (0.0, -D / 2.0 - 0.06, H_g + 0.03), (1.16, 0.07, 0.34), M["gz_main_sign"], M["taxi_gold"], face_axis="y", parent=qg)
    # Left Projecting Vertical Sign: 早茶 (unobstructed!)
    sign_box("Sign_GZ_DimSum", (-W / 2.0 - 0.18, -D / 2.0 + 0.02, H_g + 0.44), (0.28, 0.08, 0.68), M["dimsum_sign"], M["taxi_gold"], face_axis="y", parent=qg)
    for bz in (H_g + 0.24, H_g + 0.64):
        box_obj(f"Sign_DimSum_Brk_{bz:.2f}", (-W / 2.0 - 0.01, -D / 2.0 + 0.02, bz), (0.14, 0.036, 0.036), M["xiguan_wood"], bevel=0.005, parent=qg)
    # Side Heritage Sign facing Road B: 西关
    sign_box("Sign_GZ_Xiguan", (W / 2.0 + 0.04, 0.12, H_g + 0.03), (0.07, 0.62, 0.25), M["xiguan_sign"], M["taxi_gold"], face_axis="x", parent=qg)

    # 5. Back Elevation 360° Craft (Windows, Wooden Door, AC Units & 糖水 Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"XG_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.01, z_u + 0.04), (0.30, 0.036, 0.34), M["window_lit_soft"], bevel=0.008, parent=qg)
        box_obj(f"XG_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.03, z_u - 0.14), (0.36, 0.06, 0.036), M["xiguan_cream"], bevel=0.006, parent=qg)
    box_obj("XG_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["xiguan_wood"], bevel=0.008, parent=qg)
    sign_box("Sign_GZ_Dessert", (0.0, D / 2.0 + 0.06, 0.78), (0.62, 0.065, 0.24), M["dessert_sign"], M["xiguan_jade"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"XG_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"XG_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. 4 Swaying Cantonese Silk Lanterns (Anim_Lantern_0..3)
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.068, 0.068, 0.086), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["taxi_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["taxi_gold"], vertices=10, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Guangzhou Street DNA: Blooming Kapok Trees (木棉树), Lingnan Shelter & Metro Totem
# ---------------------------------------------------------------------------
def build_kapok_tree(name, location, scale, M, parent, seed=30):
    """Guangzhou City Flower: Blooming Hero Kapok Tree (英雄花木棉树) with fiery vermilion blossoms!"""
    rng = random.Random(seed)
    tg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit", (0.0, 0.0, 0.035), (0.50 * scale, 0.50 * scale, 0.07), M["planter_stone"], bevel=0.012, parent=tg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.045), (0.38 * scale, 0.38 * scale, 0.06), M["soil_dark"], bevel=0.008, parent=tg)

    # Tall sculptural Kapok trunk + tiered horizontal branches
    cyl_obj(f"{name}_Trunk", (0.0, 0.0, 0.48 * scale), 0.095 * scale, 0.96 * scale, M["kapok_bark"], vertices=12, radius2=0.062 * scale, parent=tg)
    branches = [
        [(0.0, 0.0, 0.80 * scale), ( 0.30 * scale, -0.08 * scale, 1.06 * scale)],
        [(0.0, 0.0, 0.84 * scale), (-0.28 * scale,  0.12 * scale, 1.12 * scale)],
        [(0.0, 0.0, 0.90 * scale), ( 0.04 * scale,  0.26 * scale, 1.18 * scale)],
    ]
    for bi, pts in enumerate(branches):
        tube_curve(f"{name}_Branch_{bi}", pts, 0.038 * scale, M["kapok_bark"], parent=tg, bevel_res=3)

    # Lush emerald canopy cushions + fiery vermilion-orange Kapok blossom clusters!
    foliage = [
        ( 0.00,  0.00, 1.38, 0.42, M["foliage_green"]),
        ( 0.32, -0.10, 1.18, 0.32, M["foliage_light"]),
        (-0.30,  0.14, 1.24, 0.33, M["foliage_green"]),
        ( 0.12,  0.26, 1.22, 0.30, M["foliage_light"]),
        (-0.20, -0.22, 1.16, 0.28, M["foliage_green"]),
        ( 0.04, -0.04, 1.56, 0.28, M["foliage_light"]),
    ]
    for ci, (cx, cy, cz, r, cmat) in enumerate(foliage):
        sphere_obj(
            f"{name}_Leaf_{ci}",
            (cx * scale, cy * scale, cz * scale),
            (r * scale * 1.15, r * scale * 1.08, r * scale * 0.78),
            cmat,
            subdivisions=2,
            parent=tg,
        )
    # Fiery Kapok Hero Blossoms crowning the outer canopy surface clearly!
    blooms = [
        ( 0.30, -0.34, 1.44, 0.145, M["kapok_red"]),
        (-0.28, -0.32, 1.32, 0.135, M["kapok_orange"]),
        ( 0.48, -0.06, 1.24, 0.140, M["kapok_red"]),
        (-0.44,  0.18, 1.30, 0.140, M["kapok_red"]),
        ( 0.04, -0.02, 1.76, 0.145, M["kapok_orange"]),
        ( 0.20,  0.36, 1.34, 0.130, M["kapok_red"]),
        (-0.14,  0.30, 1.54, 0.130, M["kapok_orange"]),
        ( 0.34, -0.14, 1.58, 0.135, M["kapok_red"]),
        (-0.08, -0.36, 1.50, 0.125, M["kapok_red"]),
    ]
    for bi, (bx, by, bz, r, bmat) in enumerate(blooms):
        jx = rng.uniform(-0.02, 0.02)
        jy = rng.uniform(-0.02, 0.02)
        sphere_obj(f"{name}_Bloom_{bi}", ((bx + jx) * scale, (by + jy) * scale, bz * scale), (r * scale, r * scale, r * 0.85 * scale), bmat, subdivisions=2, parent=tg)
    return tg


def build_guangzhou_street_features(root, M):
    fg = make_empty("Guangzhou_Street_Features", parent=root)

    # 1. Lingnan Grey-Tile Pavilion Bus Shelter on RIGHT sidewalk (distinct composition from Shanghai!)
    shg = make_empty("Lingnan_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["xiguan_wood"], vertices=12, parent=shg)
    # Pitched Lingnan grey-tile shelter roof + emerald ridge
    box_obj("Shelter_Roof_F", (0.0,  0.10, 0.90), (1.42, 0.36, 0.055), M["xiguan_tile"], bevel=0.016, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_Roof_B", (0.0, -0.14, 0.90), (1.42, 0.36, 0.055), M["xiguan_tile"], bevel=0.016, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge",  (0.0, -0.02, 0.97), (1.46, 0.08, 0.065), M["xiguan_jade"], bevel=0.014, parent=shg)
    # Glowing Guangzhou Metro Transit Map facing Road B
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["xiguan_jade"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Wooden bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["xiguan_wood"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Guangzhou Metro Crimson Ram-Horn 'Y' Totem on main plaza (clear of pedestrians & 早茶 sign!)
    mg = make_empty("Guangzhou_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metal_light"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["xiguan_coral"], face_axis="y", parent=mg)

    # 3. Cantonese Herbal-Tea & Drink Vending Kiosk facing front-left (tucked at x=3.56 clear of right pedestrian lane!)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["xiguan_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["tram_emerald"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blooming Hero Kapok Trees (英雄花木棉树) — distinct boulevard framing with zero streetlamp collision!
    build_kapok_tree("Tree_Kapok_Boulevard",  (-2.55, -3.35, 0.0), 0.98, M, fg, seed=31)
    build_kapok_tree("Tree_Kapok_BackPlaza",  (-3.36, -0.15, 0.0), 0.94, M, fg, seed=32)
    build_kapok_tree("Tree_Kapok_RightFront", ( 3.44, -3.32, 0.0), 0.78, M, fg, seed=33)

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_guangzhou_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_guangzhou_textures()
    M = create_guangzhou_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=888, bush_accent_mat=M["kapok_red"])
    build_canton_tower(root, M)
    build_guangzhou_ifc(root, M)
    build_xiguan_qilou(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["tram_emerald"],
        portal_accent_mat=M["tram_emerald"],
        flower_mats=[M["kapok_red"], M["bougain_pink"], M["kapok_orange"]],
        seed=889,
    )
    build_guangzhou_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["xiguan_jade"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Guangzhou Emerald-Green & Gold Taxi + Pearl River Blue-White Shuttle Van
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_emerald"], M["taxi_gold"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["bus_pearl_blue"], M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-3.98, 1.85, 5.75), loc2=(1.60, 2.55, 4.70))

    setup_studio_and_export(
        root,
        city_slug="guangzhou",
        opts=opts,
        sky_top="#7eb8eb",
        sky_mid="#d6e9f8",
        sky_bot="#f4eee2",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_guangzhou_diorama()
