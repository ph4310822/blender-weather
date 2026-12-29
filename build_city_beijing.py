"""High-craft procedural Beijing isometric city block diorama for Blender 5.x.

Iconic Beijing Landmarks & Streetscape:
  - China Zun / CITIC Tower (中国尊): iconic bronze-vessel hourglass silhouette with champagne-steel fins & glowing sky crown
  - Temple of Heaven Hall of Prayer (天坛祈年殿): 3-tier white marble circular altar, vermilion core, 3-tier cobalt-blue roofs & golden finial
  - Beijing Qianmen / Hutong Roast Duck & Tea House (前门胡同老字号): grey brick, vermilion pillars, pitched grey tile roof,
    golden-on-vermilion plaques ('北京' / '胡同' / '茶馆'), swaying palace lanterns & 360° back elevation
  - Beijing Subway Elevated Viaduct & White-Crimson Train + Beijing Metro Totem + Imperial-Eave Bus Shelter with Subway Map
  - Beijing Street DNA: Golden autumn Ginkgo trees (金黄银杏), dual-tone yellow-green Beijing taxi, red-white city shuttle,
    and North China loess-ochre earth base.

Usage:
    blender -b --python build_city_beijing.py -- --fast --views /tmp/audit_bj
    blender -b --python build_city_beijing.py -- --final
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy
import bmesh
import numpy as np
from mathutils import Vector

from city_diorama_core import (
    PROJECT_DIR,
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
    apply_bevel,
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
# Beijing Custom Procedural Textures & Authentic Chinese Glyphs
# ---------------------------------------------------------------------------
def draw_char_bei(img, x0, y0, s, fg):
    """Crisp geometric '北'."""
    # Left half
    draw_rounded_rect(img, x0 + 0.34*s, y0 + 0.14*s, x0 + 0.44*s, y0 + 0.88*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.10*s, y0 + 0.56*s, x0 + 0.42*s, y0 + 0.66*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.08*s, y0 + 0.22*s, x0 + 0.44*s, y0 + 0.33*s, 0.01, fg)
    # Right half (匕)
    draw_rounded_rect(img, x0 + 0.56*s, y0 + 0.14*s, x0 + 0.66*s, y0 + 0.88*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.58*s, y0 + 0.54*s, x0 + 0.90*s, y0 + 0.65*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.56*s, y0 + 0.14*s, x0 + 0.92*s, y0 + 0.24*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.82*s, y0 + 0.14*s, x0 + 0.92*s, y0 + 0.34*s, 0.01, fg)


def draw_char_jing(img, x0, y0, s, fg):
    """Crisp geometric '京'."""
    draw_rounded_rect(img, x0 + 0.45*s, y0 + 0.82*s, x0 + 0.55*s, y0 + 0.92*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.10*s, y0 + 0.72*s, x0 + 0.90*s, y0 + 0.82*s, 0.01, fg)
    # 口
    draw_rounded_rect(img, x0 + 0.24*s, y0 + 0.58*s, x0 + 0.76*s, y0 + 0.66*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.24*s, y0 + 0.40*s, x0 + 0.76*s, y0 + 0.48*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.24*s, y0 + 0.40*s, x0 + 0.33*s, y0 + 0.66*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.67*s, y0 + 0.40*s, x0 + 0.76*s, y0 + 0.66*s, 0.01, fg)
    # 小
    draw_rounded_rect(img, x0 + 0.45*s, y0 + 0.10*s, x0 + 0.55*s, y0 + 0.44*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.16*s, y0 + 0.16*s, x0 + 0.34*s, y0 + 0.32*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.66*s, y0 + 0.16*s, x0 + 0.84*s, y0 + 0.32*s, 0.01, fg)


def draw_char_hu(img, x0, y0, s, fg):
    """Crisp geometric '胡' (古 + 月)."""
    draw_rounded_rect(img, x0 + 0.08*s, y0 + 0.66*s, x0 + 0.48*s, y0 + 0.75*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.24*s, y0 + 0.44*s, x0 + 0.33*s, y0 + 0.88*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.10*s, y0 + 0.16*s, x0 + 0.46*s, y0 + 0.25*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.10*s, y0 + 0.42*s, x0 + 0.46*s, y0 + 0.50*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.10*s, y0 + 0.16*s, x0 + 0.19*s, y0 + 0.50*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.37*s, y0 + 0.16*s, x0 + 0.46*s, y0 + 0.50*s, 0.01, fg)
    # 月
    draw_rounded_rect(img, x0 + 0.56*s, y0 + 0.12*s, x0 + 0.65*s, y0 + 0.86*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.82*s, y0 + 0.12*s, x0 + 0.91*s, y0 + 0.86*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.56*s, y0 + 0.77*s, x0 + 0.91*s, y0 + 0.86*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.56*s, y0 + 0.54*s, x0 + 0.91*s, y0 + 0.62*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.56*s, y0 + 0.32*s, x0 + 0.91*s, y0 + 0.40*s, 0.01, fg)


def draw_char_tong(img, x0, y0, s, fg):
    """Crisp geometric '同'."""
    draw_rounded_rect(img, x0 + 0.14*s, y0 + 0.10*s, x0 + 0.24*s, y0 + 0.88*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.76*s, y0 + 0.10*s, x0 + 0.86*s, y0 + 0.88*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.14*s, y0 + 0.78*s, x0 + 0.86*s, y0 + 0.88*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.30*s, y0 + 0.60*s, x0 + 0.70*s, y0 + 0.69*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.32*s, y0 + 0.44*s, x0 + 0.68*s, y0 + 0.52*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.32*s, y0 + 0.22*s, x0 + 0.68*s, y0 + 0.30*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.32*s, y0 + 0.22*s, x0 + 0.41*s, y0 + 0.52*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.59*s, y0 + 0.22*s, x0 + 0.68*s, y0 + 0.52*s, 0.01, fg)


def draw_char_cha(img, x0, y0, s, fg):
    """Crisp geometric '茶'."""
    draw_rounded_rect(img, x0 + 0.12*s, y0 + 0.74*s, x0 + 0.88*s, y0 + 0.84*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.28*s, y0 + 0.66*s, x0 + 0.38*s, y0 + 0.92*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.62*s, y0 + 0.66*s, x0 + 0.72*s, y0 + 0.92*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.14*s, y0 + 0.46*s, x0 + 0.86*s, y0 + 0.56*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.44*s, y0 + 0.52*s, x0 + 0.56*s, y0 + 0.66*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.20*s, y0 + 0.28*s, x0 + 0.80*s, y0 + 0.38*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.45*s, y0 + 0.08*s, x0 + 0.55*s, y0 + 0.48*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.18*s, y0 + 0.12*s, x0 + 0.38*s, y0 + 0.22*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.62*s, y0 + 0.12*s, x0 + 0.82*s, y0 + 0.22*s, 0.01, fg)


def draw_char_guan(img, x0, y0, s, fg):
    """Crisp geometric '馆' (simplified architectural strokes)."""
    # Left 饣
    draw_rounded_rect(img, x0 + 0.10*s, y0 + 0.66*s, x0 + 0.38*s, y0 + 0.76*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.16*s, y0 + 0.16*s, x0 + 0.26*s, y0 + 0.72*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.16*s, y0 + 0.16*s, x0 + 0.38*s, y0 + 0.26*s, 0.01, fg)
    # Right 官
    draw_rounded_rect(img, x0 + 0.62*s, y0 + 0.82*s, x0 + 0.72*s, y0 + 0.92*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.44*s, y0 + 0.70*s, x0 + 0.92*s, y0 + 0.80*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.48*s, y0 + 0.12*s, x0 + 0.57*s, y0 + 0.72*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.48*s, y0 + 0.56*s, x0 + 0.88*s, y0 + 0.64*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.48*s, y0 + 0.40*s, x0 + 0.88*s, y0 + 0.48*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.79*s, y0 + 0.40*s, x0 + 0.88*s, y0 + 0.64*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.48*s, y0 + 0.26*s, x0 + 0.90*s, y0 + 0.34*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.48*s, y0 + 0.12*s, x0 + 0.90*s, y0 + 0.20*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.81*s, y0 + 0.12*s, x0 + 0.90*s, y0 + 0.34*s, 0.01, fg)


def draw_char_qian(img, x0, y0, s, fg):
    """Crisp geometric '前' for '前门'."""
    # Top horns + horizontal bar
    draw_rounded_rect(img, x0 + 0.26*s, y0 + 0.78*s, x0 + 0.36*s, y0 + 0.90*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.64*s, y0 + 0.78*s, x0 + 0.74*s, y0 + 0.90*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.08*s, y0 + 0.68*s, x0 + 0.92*s, y0 + 0.77*s, 0.01, fg)
    # Left 月
    draw_rounded_rect(img, x0 + 0.14*s, y0 + 0.12*s, x0 + 0.23*s, y0 + 0.60*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.42*s, y0 + 0.12*s, x0 + 0.51*s, y0 + 0.60*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.14*s, y0 + 0.52*s, x0 + 0.51*s, y0 + 0.60*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.14*s, y0 + 0.36*s, x0 + 0.51*s, y0 + 0.43*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.14*s, y0 + 0.22*s, x0 + 0.51*s, y0 + 0.29*s, 0.01, fg)
    # Right 刂
    draw_rounded_rect(img, x0 + 0.62*s, y0 + 0.24*s, x0 + 0.71*s, y0 + 0.58*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.80*s, y0 + 0.10*s, x0 + 0.90*s, y0 + 0.62*s, 0.01, fg)


def draw_char_mao(img, x0, y0, s, fg):
    """Crisp geometric '门' for '前门'."""
    draw_rounded_rect(img, x0 + 0.16*s, y0 + 0.10*s, x0 + 0.26*s, y0 + 0.84*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.74*s, y0 + 0.10*s, x0 + 0.84*s, y0 + 0.86*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.34*s, y0 + 0.76*s, x0 + 0.84*s, y0 + 0.86*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.20*s, y0 + 0.80*s, x0 + 0.32*s, y0 + 0.90*s, 0.01, fg)


def generate_beijing_textures():
    textures = generate_common_textures(seed=10, sidewalk_tint=(0.79, 0.79, 0.80))

    # 1. Beijing Subway Iconic Blue-White Roundel ('B' inside G-ring!)
    w, h = 256, 256
    metro = np.zeros((h, w, 4), dtype=np.float32)
    metro[..., :3] = (0.96, 0.97, 0.99)
    metro[..., 3] = 1.0
    bj_blue = (0.08, 0.35, 0.74)
    bj_red = (0.80, 0.14, 0.18)
    draw_circle(metro, 0.50, 0.50, 0.42, bj_blue)
    draw_circle(metro, 0.50, 0.50, 0.31, (0.97, 0.98, 0.99))
    draw_circle(metro, 0.50, 0.50, 0.22, bj_red)
    draw_circle(metro, 0.50, 0.50, 0.12, (0.97, 0.98, 0.99))
    draw_rounded_rect(metro, 0.48, 0.45, 0.86, 0.55, 0.02, bj_blue)
    textures["metro_logo"] = numpy_to_blender_image("Tex_Beijing_Subway", metro)

    # 2. Horizontal Imperial Courtyard Plaque: Crisp Gold '北 京' on Deep Vermilion Red!
    w, h = 512, 160
    plaque = np.zeros((h, w, 4), dtype=np.float32)
    plaque[..., :3] = (0.64, 0.11, 0.11)
    plaque[..., 3] = 1.0
    gold = (0.98, 0.82, 0.32)
    draw_rounded_rect(plaque, 0.025, 0.08, 0.975, 0.92, 0.06, gold)
    draw_rounded_rect(plaque, 0.045, 0.16, 0.955, 0.84, 0.04, (0.56, 0.09, 0.10))
    # Decorative corner gold seals
    for cx in (0.11, 0.89):
        draw_circle(plaque, cx, 0.50, 0.12, gold)
        draw_circle(plaque, cx, 0.50, 0.065, (0.56, 0.09, 0.10))
    # Crisp centered '北' and '京' characters (using square slices so aspect ratio stays 1:1!)
    draw_char_bei(plaque[:, 116:236, :], 0.06, 0.16, 0.88, gold)
    draw_char_jing(plaque[:, 276:396, :], 0.06, 0.16, 0.88, gold)
    textures["qilou_sign"] = numpy_to_blender_image("Tex_Beijing_Plaque", plaque)

    # 3. Four Authentic Vertical Beijing Signs ('北京', '胡同', '茶馆', '前门')
    neon_specs = [
        ("bj_neon_red",    (0.76, 0.12, 0.14), (1.00, 0.86, 0.38), draw_char_bei,  draw_char_jing),  # 北京
        ("bj_neon_gold",   (0.92, 0.66, 0.14), (0.24, 0.08, 0.04), draw_char_hu,   draw_char_tong),  # 胡同
        ("bj_neon_blue",   (0.11, 0.36, 0.74), (0.98, 0.96, 0.88), draw_char_cha,  draw_char_guan),  # 茶馆
        ("bj_neon_jade",   (0.10, 0.52, 0.44), (1.00, 0.92, 0.62), draw_char_qian, draw_char_mao),   # 前门
    ]
    for key, bg, fg, fn_top, fn_bot in neon_specs:
        w, h = 256, 512
        img = np.zeros((h, w, 4), dtype=np.float32)
        img[..., :3] = bg
        img[..., 3] = 1.0
        draw_rounded_rect(img, 0.06, 0.03, 0.94, 0.97, 0.06, tuple(min(1.0, c * 1.06) for c in bg))
        fn_top(img[256:512, :, :], 0.12, 0.10, 0.76, fg)
        fn_bot(img[0:256, :, :],   0.12, 0.10, 0.76, fg)
        textures[key] = numpy_to_blender_image(f"Tex_{key}", img)

    # 4. China Zun CBD Podium Sign
    w, h = 512, 160
    cz = np.zeros((h, w, 4), dtype=np.float32)
    cz[..., :3] = (0.10, 0.14, 0.22)
    cz[..., 3] = 1.0
    draw_rounded_rect(cz, 0.04, 0.14, 0.96, 0.86, 0.06, (0.86, 0.68, 0.34))
    draw_rounded_rect(cz, 0.055, 0.20, 0.945, 0.80, 0.04, (0.12, 0.16, 0.26))
    draw_rounded_rect(cz, 0.10, 0.28, 0.22, 0.72, 0.04, (0.82, 0.16, 0.18))
    draw_rounded_rect(cz, 0.28, 0.54, 0.86, 0.68, 0.03, (0.98, 0.94, 0.85))
    draw_rounded_rect(cz, 0.28, 0.32, 0.68, 0.44, 0.03, (0.94, 0.78, 0.42))
    textures["pingan_sign"] = numpy_to_blender_image("Tex_ChinaZun_Sign", cz)

    return textures


def create_beijing_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c99552", soil_dark_hex="#695b50", night_mode=night_mode)
    em_sign = 2.4 if night_mode else 0.25

    # China Zun champagne-silver steel & deep sapphire-slate glass
    M["zun_steel"] = make_mat("Mat_Zun_Steel", hex_col("#dfd8cc"), roughness=0.30, metallic=0.55, specular=0.60)
    M["zun_podium"] = make_mat("Mat_Zun_Podium", hex_col("#d9d4cb"), roughness=0.62)
    M["pa_sign"] = make_mat("Mat_PA_Sign", hex_col("#162238"), roughness=0.28, emission_strength=em_sign, image=textures["pingan_sign"], image_emission=True)

    # Temple of Heaven (天坛祈年殿): Hanbaiyu white marble, Imperial Vermilion Red, Cobalt Blue Glazed Tiles, Gilded Gold!
    M["marble_white"] = make_mat("Mat_Marble_White", hex_col("#f0ece4"), roughness=0.52, specular=0.32)
    M["imperial_red"] = make_mat("Mat_Imperial_Red", hex_col("#b82222"), roughness=0.48, coat=0.20)
    M["temple_blue"] = make_mat("Mat_Temple_Blue", hex_col("#19408c"), roughness=0.32, coat=0.45)
    M["temple_blue_rib"] = make_mat("Mat_Temple_Blue_Rib", hex_col("#2756b0"), roughness=0.30, coat=0.42)
    M["imperial_gold"] = make_mat("Mat_Imperial_Gold", hex_col("#f0ba32"), roughness=0.24, metallic=0.72, specular=0.70)
    M["temple_eave_green"] = make_mat("Mat_Temple_Eave_Green", hex_col("#1b6b58"), roughness=0.48)

    # Beijing Hutong Grey Brick & Ceramic Roof
    M["hutong_brick"] = make_mat("Mat_Hutong_Brick", hex_col("#7c8087"), roughness=0.82, specular=0.15)
    M["hutong_roof"] = make_mat("Mat_Hutong_Roof", hex_col("#464b54"), roughness=0.68, specular=0.20)
    M["hutong_roof_rib"] = make_mat("Mat_Hutong_Roof_Rib", hex_col("#5a606b"), roughness=0.65)
    M["qilou_sign"] = make_mat("Mat_Qilou_Sign", hex_col("#9e1a1a"), roughness=0.30, emission_strength=em_sign, image=textures["qilou_sign"], image_emission=True)
    M["awning_red"] = make_mat("Mat_Awning_Red", hex_col("#b82222"), roughness=0.58)
    M["awning_cream"] = make_mat("Mat_Awning_Cream", hex_col("#f5efe2"), roughness=0.60)

    # Beijing Neon / Lantern Signs
    M["neon_cyan"] = make_mat("Mat_Neon_Cyan", hex_col("#c21f24"), roughness=0.26, emission_strength=em_sign, image=textures["bj_neon_red"], image_emission=True)
    M["neon_gold"] = make_mat("Mat_Neon_Yellow", hex_col("#ebaa24"), roughness=0.26, emission_strength=em_sign, image=textures["bj_neon_gold"], image_emission=True)
    M["neon_emerald"] = make_mat("Mat_Neon_Purple", hex_col("#1c5cbd"), roughness=0.26, emission_strength=em_sign, image=textures["bj_neon_blue"], image_emission=True)
    M["neon_magenta"] = make_mat("Mat_Neon_Pink", hex_col("#1a8570"), roughness=0.26, emission_strength=em_sign, image=textures["bj_neon_jade"], image_emission=True)
    M["frame_red"] = make_mat("Mat_Frame_Red", hex_col("#8a1418"), roughness=0.40)
    M["frame_gold"] = make_mat("Mat_Frame_Gold", hex_col("#b57d14"), roughness=0.40)
    M["frame_blue"] = make_mat("Mat_Frame_Blue", hex_col("#123d82"), roughness=0.40)
    M["frame_jade"] = make_mat("Mat_Frame_Jade", hex_col("#105e4f"), roughness=0.40)

    # Beijing Subway & Vehicles (Classic Yellow-Green Beijing Taxi + Imperial Red Subway!)
    M["bj_metro_red"] = make_mat("Mat_BJ_Metro_Red", hex_col("#c9242b"), roughness=0.30, coat=0.35)
    M["bj_metro_blue"] = make_mat("Mat_BJ_Metro_Blue", hex_col("#1658b5"), roughness=0.32, coat=0.30)
    M["metro_logo"] = make_mat("Mat_Metro_Logo", hex_col("#f7f8fa"), roughness=0.26, emission_strength=1.6 if night_mode else 0.18, image=textures["metro_logo"], image_emission=True)
    M["bj_taxi_yellow"] = make_mat("Mat_BJ_Taxi_Yellow", hex_col("#f0b81d"), roughness=0.25, coat=0.52)
    M["bj_taxi_green"] = make_mat("Mat_BJ_Taxi_Green", hex_col("#1e7a56"), roughness=0.26, coat=0.48)
    M["bj_bus_red"] = make_mat("Mat_BJ_Bus_Red", hex_col("#cc2b2b"), roughness=0.28, coat=0.45)

    # Golden Autumn Ginkgo Trees (金黄银杏!) & Maple Accents
    M["ginkgo_gold"] = make_mat("Mat_Ginkgo_Gold", hex_col("#f5c22c"), roughness=0.62, specular=0.18)
    M["ginkgo_bright"] = make_mat("Mat_Ginkgo_Bright", hex_col("#ffd84d"), roughness=0.60, specular=0.18)
    M["ginkgo_amber"] = make_mat("Mat_Ginkgo_Amber", hex_col("#e0981b"), roughness=0.64, specular=0.16)
    M["maple_red"] = make_mat("Mat_Maple_Red", hex_col("#d93b2b"), roughness=0.62, specular=0.18)

    M["vending_red"] = make_mat("Mat_Vending_Red", hex_col("#ba2424"), roughness=0.34, coat=0.25)
    M["vending_blue"] = make_mat("Mat_Vending_Blue", hex_col("#1d5cb0"), roughness=0.34, coat=0.25)

    return M


# ---------------------------------------------------------------------------
# 1. Landmark #1: China Zun / CITIC Tower (中国尊) — Iconic Hourglass Supertall!
# ---------------------------------------------------------------------------
def build_china_zun(root, M):
    g = make_empty("Landmark_China_Zun", location=(-2.48, 0.64, 0.0), parent=root)

    # Podium base
    pod_w, pod_d, pod_h = 2.06, 1.88, 0.72
    box_obj("Zun_Podium_Core", (0.0, 0.0, pod_h / 2.0), (pod_w, pod_d, pod_h), M["metal_dark"], bevel=0.02, parent=g)
    for i in range(4):
        bx = -0.72 + i * 0.48
        box_obj(f"Zun_Pod_GF_{i}", (bx, -pod_d / 2.0 - 0.005, pod_h * 0.48), (0.39, 0.035, pod_h * 0.74), M["podium_glass"], bevel=0.006, parent=g)
        box_obj(f"Zun_Pod_GB_{i}", (bx,  pod_d / 2.0 + 0.005, pod_h * 0.48), (0.39, 0.035, pod_h * 0.74), M["podium_glass"], bevel=0.006, parent=g)
    for i in range(3):
        by = -0.56 + i * 0.56
        box_obj(f"Zun_Pod_GR_{i}", ( pod_w / 2.0 + 0.005, by, pod_h * 0.48), (0.035, 0.42, pod_h * 0.74), M["podium_glass"], bevel=0.006, parent=g)
        box_obj(f"Zun_Pod_GL_{i}", (-pod_w / 2.0 - 0.005, by, pod_h * 0.48), (0.035, 0.42, pod_h * 0.74), M["podium_glass"], bevel=0.006, parent=g)
    box_obj("Zun_Podium_Canopy", (0.0, -0.05, pod_h + 0.05), (pod_w + 0.18, pod_d + 0.14, 0.10), M["zun_steel"], bevel=0.022, parent=g)
    sign_box("Zun_Brand_Plaque", (-0.12, -pod_d / 2.0 - 0.11, pod_h + 0.115), (1.06, 0.05, 0.22), M["pa_sign"], M["metal_dark"], face_axis="y", parent=g)
    box_obj("Zun_Pod_HVAC0", (-0.70, 0.66, pod_h + 0.18), (0.32, 0.28, 0.16), M["ac_white"], bevel=0.015, parent=g)
    box_obj("Zun_Pod_HVAC1", ( 0.70, 0.66, pod_h + 0.18), (0.32, 0.28, 0.16), M["ac_white"], bevel=0.015, parent=g)

    # Signature Bronze-Vessel "Zun" Hourglass Profile:
    #   Wide base (0.78) -> graceful pinched waist (0.55 at t=0.62) -> flared imperial crown (0.71 at top!)
    z0, z1 = 0.72, 5.05

    def zun_half_width(t):
        # Smooth cubic/cosine hourglass curve matching real China Zun silhouette!
        waist = math.sin(t * math.pi * 1.18)
        base_taper = 0.78 - 0.07 * t
        return base_taper - 0.185 * max(0.0, waist)

    def rounded_sq_ring(hw, z, steps_corner=4):
        pts2 = rounded_rect_points(-hw, -hw, hw, hw, hw * 0.26, hw * 0.26, hw * 0.26, hw * 0.26, arc_steps=steps_corner)
        return [(x, y, z) for (x, y) in pts2]

    # Loft smooth sapphire glass hourglass shaft
    n_rings = 18
    bm = bmesh.new()
    rings = []
    for ri in range(n_rings + 1):
        t = ri / n_rings
        z = z0 + (z1 - z0) * t
        hw = zun_half_width(t)
        rings.append([bm.verts.new(p) for p in rounded_sq_ring(hw, z)])
    bm.faces.new(list(reversed(rings[0])))
    n_v = len(rings[0])
    for ri in range(n_rings):
        r0, r1 = rings[ri], rings[ri + 1]
        for k in range(n_v):
            k2 = (k + 1) % n_v
            bm.faces.new([r0[k], r0[k2], r1[k2], r1[k]])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("Zun_Glass_Shaft", bm, M["pa_glass"], parent=g, smooth=True)

    # Vertical Champagne-Steel Structural Ribs following the hourglass curve (5 ribs per face x 4 faces!)
    for face_idx in range(4):
        ang = face_idx * (math.pi / 2.0)
        ca, sa = math.cos(ang), math.sin(ang)
        for s_pos in (-0.70, -0.35, 0.0, 0.35, 0.70):
            is_corner = abs(s_pos) > 0.6
            pts = []
            for ri in range(n_rings + 1):
                t = ri / n_rings
                z = z0 + (z1 - z0) * t
                hw = zun_half_width(t)
                lx = s_pos * hw * 0.96
                ly = -(hw + 0.020)
                pts.append((lx * ca - ly * sa, lx * sa + ly * ca, z))
            tube_curve(f"Zun_Rib_{face_idx}_{s_pos:.2f}", pts, 0.028 if is_corner else 0.014, M["zun_steel"], parent=g, bevel_res=2)

    # Horizontal Champagne-Steel Floor Spandrels + Warm Glowing Office Window Suites!
    for fi in range(1, 13):
        t = fi / 13.0
        z = z0 + (z1 - z0) * t
        hw = zun_half_width(t)
        is_belt = fi in (4, 8, 12)
        sp_pts = rounded_rect_points(-(hw + 0.018), -(hw + 0.018), hw + 0.018, hw + 0.018, hw * 0.26, hw * 0.26, hw * 0.26, hw * 0.26, arc_steps=3)
        extruded_rounded_poly(
            f"Zun_Spandrel_{fi}",
            sp_pts,
            z - (0.032 if is_belt else 0.014),
            z + (0.032 if is_belt else 0.014),
            M["zun_steel"] if is_belt else M["pa_steel_dark"],
            parent=g,
            bevel=0.004,
            bevel_segments=1,
        )
        if fi in (1, 2, 4, 6, 8, 9, 11):
            bay_span = hw * 1.24
            for face_idx in range(4):
                ang = face_idx * (math.pi / 2.0)
                ca, sa = math.cos(ang), math.sin(ang)
                ly = -(hw + 0.004)
                for b_idx in range(4):
                    if (fi * 2 + b_idx + face_idx) % 4 == 0:
                        continue
                    wmat = M["window_lit_warm"] if (fi + b_idx) % 2 == 0 else M["window_lit_soft"]
                    bx_loc = (-0.375 + b_idx * 0.25) * bay_span
                    box_obj(
                        f"Zun_Win_{fi}_{face_idx}_{b_idx}",
                        (bx_loc * ca - ly * sa, bx_loc * sa + ly * ca, z + 0.14),
                        (bay_span * 0.20, 0.018, 0.14),
                        wmat,
                        bevel=0.003,
                        rotation=(0, 0, ang),
                        parent=g,
                    )

    # Iconic Flared Crown Parapet + Recessed Sapphire Skylight Atrium ("天眼" Chalice Crown!)
    hw_top = zun_half_width(1.0)
    crown_pts = rounded_rect_points(-(hw_top + 0.035), -(hw_top + 0.035), hw_top + 0.035, hw_top + 0.035, hw_top * 0.26, hw_top * 0.26, hw_top * 0.26, hw_top * 0.26, arc_steps=4)
    extruded_rounded_poly("Zun_Crown_Base", crown_pts, z1 - 0.06, z1 + 0.07, M["zun_steel"], parent=g, bevel=0.014, bevel_segments=2)
    # Perimeter champagne-steel parapet walls forming a genuine recessed chalice top
    p_off = hw_top - 0.03
    p_len = hw_top * 1.56
    for idx, (px, py, sx, sy) in enumerate((
        (0.0, -p_off, p_len, 0.10),
        (0.0,  p_off, p_len, 0.10),
        (-p_off, 0.0, 0.10, p_len),
        ( p_off, 0.0, 0.10, p_len),
    )):
        box_obj(f"Zun_Crown_Wall_{idx}", (px, py, z1 + 0.14), (sx, sy, 0.16), M["zun_steel"], bevel=0.014, parent=g)
    # Recessed sapphire skylight + luminous golden-cyan perimeter ring inside crown
    skylight_pts = rounded_rect_points(-(hw_top - 0.11), -(hw_top - 0.11), hw_top - 0.11, hw_top - 0.11, hw_top * 0.18, hw_top * 0.18, hw_top * 0.18, hw_top * 0.18, arc_steps=4)
    extruded_rounded_poly("Zun_Crown_Skylight", skylight_pts, z1 + 0.04, z1 + 0.105, M["pa_glass"], parent=g, bevel=0.008, bevel_segments=1)
    glow_ring_pts = rounded_rect_points(-(hw_top - 0.08), -(hw_top - 0.08), hw_top - 0.08, hw_top - 0.08, hw_top * 0.20, hw_top * 0.20, hw_top * 0.20, hw_top * 0.20, arc_steps=4)
    ring_3d = [(x, y, z1 + 0.215) for (x, y) in glow_ring_pts] + [(glow_ring_pts[0][0], glow_ring_pts[0][1], z1 + 0.215)]
    tube_curve("Zun_Crown_GlowRing", ring_3d, 0.022, M["cbd_led_gold"], parent=g, bevel_res=3)
    # Subtle CBD vertical LED accents along the 4 rounded corners near the crown
    for c_idx in range(4):
        c_ang = math.radians(45.0 + c_idx * 90.0)
        dist = hw_top * 1.24
        box_obj(f"Zun_Crown_LED_{c_idx}", (math.cos(c_ang) * dist, math.sin(c_ang) * dist, z1 - 0.18), (0.14, 0.03, 0.36), M["cbd_led_cyan"] if c_idx % 2 == 0 else M["cbd_led_gold"], bevel=0.006, rotation=(0, 0, c_ang + math.pi / 2.0), parent=g)

    return g


# ---------------------------------------------------------------------------
# 2. Landmark #2: Temple of Heaven — Hall of Prayer (天坛祈年殿)!!
# ---------------------------------------------------------------------------
def build_temple_of_heaven(root, M):
    """Unmistakable Beijing icon: 3-tier Hanbaiyu white marble altar, vermilion hall, 3-tier cobalt-blue glazed roofs & golden finial!"""
    g = make_empty("Landmark_Temple_Of_Heaven", location=(0.44, 1.38, 0.0), parent=root)

    # 3-Tier Circular Hanbaiyu White Marble Altar (三层汉白玉祈谷坛)
    tiers = [
        (0.78, 0.20, 0.10),  # (radius, height, z_mid)
        (0.68, 0.18, 0.28),
        (0.58, 0.18, 0.45),
    ]
    for idx, (rad, h, zm) in enumerate(tiers):
        cyl_obj(f"Temple_Altar_{idx}", (0.0, 0.0, zm), rad, h, M["marble_white"], vertices=32, bevel=0.012, parent=g)
        # Carved circular marble balustrade ring on top edge of each terrace
        z_bal = zm + h / 2.0 + 0.035
        pts = [(math.cos(k / 32 * 2 * math.pi) * (rad - 0.03), math.sin(k / 32 * 2 * math.pi) * (rad - 0.03), z_bal) for k in range(33)]
        tube_curve(f"Temple_Balustrade_{idx}", pts, 0.018, M["marble_white"], parent=g, bevel_res=2)

    # Front imperial marble stairway (-Y side)
    box_obj("Temple_Stairs", (0.0, -0.74, 0.26), (0.28, 0.34, 0.50), M["marble_white"], bevel=0.012, rotation=(math.radians(24), 0, 0), parent=g)

    # Vermilion-Red Circular Hall Core + Glowing Golden Imperial Lattice Doors
    z_hall = 0.54
    cyl_obj("Temple_Core_Lower", (0.0, 0.0, z_hall + 0.32), 0.50, 0.64, M["imperial_red"], vertices=28, parent=g)
    # 8 warm glowing golden imperial lattice panels around the lower hall
    for k in range(8):
        a = k * (math.pi / 4.0)
        box_obj(
            f"Temple_Door_{k}",
            (math.cos(a) * 0.495, math.sin(a) * 0.495, z_hall + 0.30),
            (0.03, 0.20, 0.42),
            M["shop_interior"],
            bevel=0.005,
            rotation=(0, 0, a),
            parent=g,
        )
    # Upper cylindrical drums tucked between the 3 roof tiers
    cyl_obj("Temple_Core_Mid", (0.0, 0.0, z_hall + 0.94), 0.38, 0.52, M["imperial_red"], vertices=24, parent=g)
    cyl_obj("Temple_Core_Top", (0.0, 0.0, z_hall + 1.44), 0.26, 0.44, M["imperial_red"], vertices=24, parent=g)

    # 3-Tier Imperial Cobalt-Blue Glazed Ceramic Roofs (三重湛蓝琉璃瓦顶) with Radial Ribs & Green-Gold Eaves!
    roof_tiers = [
        (z_hall + 0.68, 0.72, 0.42, 0.34),  # (z_base, r_bottom, r_top, height)
        (z_hall + 1.18, 0.58, 0.30, 0.34),
        (z_hall + 1.66, 0.44, 0.05, 0.48),  # Conical top peak roof!
    ]
    for r_idx, (zb, r1, r2, rh) in enumerate(roof_tiers):
        # Green-and-gold painted dougong bracket band directly under each eave!
        cyl_obj(f"Temple_Dougong_{r_idx}", (0.0, 0.0, zb - 0.03), r1 * 0.86, 0.075, M["temple_eave_green"], vertices=28, parent=g)
        cyl_obj(f"Temple_GoldTrim_{r_idx}", (0.0, 0.0, zb + 0.005), r1 * 0.92, 0.032, M["imperial_gold"], vertices=28, parent=g)
        # Main cobalt-blue glazed conical roof
        cyl_obj(f"Temple_Roof_{r_idx}", (0.0, 0.0, zb + rh / 2.0), r1, rh, M["temple_blue"], vertices=28, radius2=r2, parent=g)
        # 12 crisp radial roof ridges running down each cobalt roof tier!
        for k in range(12):
            a = (k / 12.0) * 2.0 * math.pi
            p_bot = (math.cos(a) * (r1 + 0.01), math.sin(a) * (r1 + 0.01), zb + 0.01)
            p_top = (math.cos(a) * (r2 + 0.01), math.sin(a) * (r2 + 0.01), zb + rh)
            tube_curve(f"Temple_Ridge_{r_idx}_{k}", [p_bot, p_top], 0.011, M["temple_blue_rib"], parent=g, bevel_res=2)

    # Gleaming Gilded Bronze Pinnacle Finial (鎏金宝顶) + Subtle Night Crown Beacon!
    z_peak = z_hall + 1.66 + 0.48
    cyl_obj("Temple_Finial_Base", (0.0, 0.0, z_peak + 0.04), 0.075, 0.08, M["imperial_gold"], vertices=16, parent=g)
    sphere_obj("Temple_Finial_Orb", (0.0, 0.0, z_peak + 0.14), (0.068, 0.068, 0.085), M["imperial_gold"], subdivisions=3, parent=g)
    cyl_obj("Temple_Finial_Tip", (0.0, 0.0, z_peak + 0.26), 0.030, 0.18, M["bamboo_crown"], vertices=12, radius2=0.006, parent=g)

    return g


# ---------------------------------------------------------------------------
# 3. Hero Street Building: Beijing Qianmen / Hutong Roast Duck & Tea House (前门胡同老字号)
# ---------------------------------------------------------------------------
def build_beijing_hutong_shop(root, M):
    # Positioned strictly inside the plaza sidewalk so awning, lanterns & stools stay inside y >= -1.12!
    g = make_empty("Building_Beijing_Hutong", location=(0.14, -0.18, 0.0), parent=root)

    W, D = 1.66, 1.12
    h1 = 0.90
    h2 = 0.64

    # Ground floor: Beijing grey brick body + vermilion-red wooden colonnade & glowing lattice storefront!
    box_obj("Hutong_Lower_Body", (0.0, 0.0, h1 / 2.0), (W, D, h1), M["hutong_brick"], bevel=0.02, parent=g)
    for sx in (-W / 2.0 + 0.04, -0.28, 0.28, W / 2.0 - 0.04):
        cyl_obj(f"Hutong_ColF_{sx:.2f}", (sx, -D / 2.0 - 0.01, h1 / 2.0), 0.048, h1, M["imperial_red"], vertices=12, parent=g)
    box_obj("Hutong_Base_Plinth", (0.0, -D / 2.0 - 0.02, 0.075), (W + 0.06, 0.09, 0.15), M["marble_white"], bevel=0.012, parent=g)
    box_obj("Hutong_Shop_Glow", (0.0, -D / 2.0 - 0.004, 0.46), (1.36, 0.04, 0.60), M["shop_interior"], bevel=0.008, parent=g)
    for mx in (-0.66, -0.22, 0.22, 0.66):
        box_obj(f"Hutong_MulV_{mx:.2f}", (mx, -D / 2.0 - 0.024, 0.46), (0.036, 0.036, 0.64), M["imperial_red"], bevel=0.005, parent=g)
    for mz in (0.17, 0.46, 0.76):
        box_obj(f"Hutong_MulH_{mz:.2f}", (0.0, -D / 2.0 - 0.024, mz), (1.40, 0.036, 0.034), M["imperial_red"], bevel=0.005, parent=g)

    # Traditional Green-and-Gold Painted Eave Beam (彩画额枋) separating 1F & 2F
    box_obj("Hutong_Mid_Beam", (0.0, 0.0, h1 + 0.03), (W + 0.12, D + 0.12, 0.08), M["temple_eave_green"], bevel=0.014, parent=g)
    box_obj("Hutong_Mid_Gold", (0.0, -D / 2.0 - 0.062, h1 + 0.03), (W + 0.08, 0.02, 0.028), M["imperial_gold"], bevel=0.004, parent=g)

    # 2nd Floor: Grey Courtyard Brick + Vermilion Carved Windows (Front, Side & Back!)
    z2 = h1 + 0.07
    box_obj("Hutong_2F_Body", (0.0, 0.0, z2 + h2 / 2.0), (W - 0.04, D - 0.04, h2), M["hutong_brick"], bevel=0.02, parent=g)
    for idx, wx in enumerate((-0.46, 0.0, 0.46)):
        box_obj(f"Hutong_2F_Frame_{idx}", (wx, -(D - 0.04) / 2.0 - 0.012, z2 + 0.32), (0.36, 0.045, 0.44), M["imperial_red"], bevel=0.008, parent=g)
        box_obj(f"Hutong_2F_Pane_{idx}",  (wx, -(D - 0.04) / 2.0 - 0.024, z2 + 0.32), (0.27, 0.028, 0.35), M["shop_interior"], bevel=0.005, parent=g)
    for idx, wy in enumerate((-0.28, 0.28)):
        box_obj(f"Hutong_2F_SideF_{idx}", ((W - 0.04) / 2.0 + 0.012, wy, z2 + 0.32), (0.04, 0.30, 0.42), M["imperial_red"], bevel=0.008, parent=g)
        box_obj(f"Hutong_2F_SideP_{idx}", ((W - 0.04) / 2.0 + 0.022, wy, z2 + 0.32), (0.025, 0.23, 0.34), M["shop_interior"], bevel=0.004, parent=g)
    # Detailed Back Wall (+Y) for 360° orbit!
    for idx, bx in enumerate((-0.42, 0.42)):
        box_obj(f"Hutong_Back_Frame_{idx}", (bx, (D - 0.04) / 2.0 + 0.012, z2 + 0.32), (0.34, 0.04, 0.42), M["imperial_red"], bevel=0.008, parent=g)
        box_obj(f"Hutong_Back_Win_{idx}",   (bx, (D - 0.04) / 2.0 + 0.022, z2 + 0.32), (0.26, 0.025, 0.34), M["shop_interior"], bevel=0.004, parent=g)
    box_obj("Hutong_Back_Door", (-0.42, D / 2.0 + 0.01, 0.38), (0.34, 0.04, 0.72), M["imperial_red"], bevel=0.008, parent=g)
    box_obj("Hutong_Back_AC",   ( 0.42, D / 2.0 + 0.09, 0.62), (0.24, 0.14, 0.16), M["ac_white"], bevel=0.015, parent=g)

    # Classic Beijing Grey-Tiled Pitched Roof (硬山灰瓦顶) with Sculpted Ridge & End Ornaments!
    eave_z = z2 + h2 - 0.02
    peak_h = 0.58
    half_d = (D - 0.04) / 2.0
    half_w = (W - 0.04) / 2.0
    bm = bmesh.new()
    v_fl, v_bl, v_pl = bm.verts.new((-half_w, -half_d, eave_z)), bm.verts.new((-half_w, half_d, eave_z)), bm.verts.new((-half_w, 0.0, eave_z + peak_h))
    v_fr, v_br, v_pr = bm.verts.new(( half_w, -half_d, eave_z)), bm.verts.new(( half_w, half_d, eave_z)), bm.verts.new(( half_w, 0.0, eave_z + peak_h))
    bm.faces.new([v_fl, v_bl, v_pl]); bm.faces.new([v_fr, v_pr, v_br])
    bm.faces.new([v_fl, v_fr, v_br, v_bl]); bm.faces.new([v_fl, v_pl, v_pr, v_fr]); bm.faces.new([v_bl, v_br, v_pr, v_pl])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("Hutong_Gable", bm, M["hutong_brick"], parent=g)

    overhang_x, overhang_y = 0.14, 0.22
    roof_w = W + overhang_x * 2.0
    slope_run = half_d + overhang_y
    slope_rise = peak_h + overhang_y * (peak_h / half_d)
    slope_len = math.hypot(slope_run, slope_rise)
    slope_angle = math.atan2(peak_h, half_d)
    front_mid_y = -slope_run / 2.0
    front_mid_z = eave_z + peak_h - slope_rise / 2.0 + 0.055

    box_obj("Hutong_Roof_F", (0.0,  front_mid_y, front_mid_z), (roof_w, slope_len, 0.08), M["hutong_roof"], bevel=0.015, rotation=( slope_angle, 0, 0), parent=g)
    box_obj("Hutong_Roof_B", (0.0, -front_mid_y, front_mid_z), (roof_w, slope_len, 0.08), M["hutong_roof"], bevel=0.015, rotation=(-slope_angle, 0, 0), parent=g)
    for i in range(10):
        rx = -roof_w / 2.0 + 0.10 + i * ((roof_w - 0.20) / 9.0)
        box_obj(f"Hutong_RibF_{i}", (rx,  front_mid_y - 0.018, front_mid_z + 0.036), (0.026, slope_len - 0.02, 0.026), M["hutong_roof_rib"], bevel=0.008, rotation=( slope_angle, 0, 0), parent=g)
        box_obj(f"Hutong_RibB_{i}", (rx, -front_mid_y + 0.018, front_mid_z + 0.036), (0.026, slope_len - 0.02, 0.026), M["hutong_roof_rib"], bevel=0.008, rotation=(-slope_angle, 0, 0), parent=g)
    box_obj("Hutong_Roof_Ridge", (0.0, 0.0, eave_z + peak_h + 0.095), (roof_w + 0.08, 0.14, 0.12), M["hutong_roof_rib"], bevel=0.022, parent=g)
    # Sculpted upturned Chinese roof-end ornaments (吻兽)
    for rx_end in (-roof_w / 2.0 - 0.01, roof_w / 2.0 + 0.01):
        box_obj(f"Hutong_Chiwen_{rx_end:.2f}", (rx_end, 0.0, eave_z + peak_h + 0.18), (0.09, 0.12, 0.14), M["imperial_gold"], bevel=0.02, parent=g)

    # Horizontal Imperial Plaque + Red-and-Cream Awning + 4 Swaying Red Palace Lanterns (all cleanly inside y >= -1.12!)
    sign_box("Hutong_Main_Plaque", (0.0, -D / 2.0 - 0.09, h1 + 0.08), (1.36, 0.075, 0.28), M["qilou_sign"], M["imperial_red"], face_axis="y", parent=g)
    awning_y, awning_z = -D / 2.0 - 0.19, h1 - 0.10
    stripe_w = (W + 0.04) / 11
    for i in range(11):
        sx = -(W + 0.04) / 2.0 + stripe_w * (i + 0.5)
        smat = M["awning_red"] if i % 2 == 0 else M["awning_cream"]
        box_obj(f"Hutong_Awning_{i}", (sx, awning_y, awning_z), (stripe_w * 0.99, 0.36, 0.060), smat, bevel=0.014, rotation=(math.radians(24), 0, 0), parent=g)
        box_obj(f"Hutong_Valance_{i}", (sx, awning_y - 0.16, awning_z - 0.115), (stripe_w * 0.98, 0.042, 0.078), smat, bevel=0.012, parent=g)
    for idx, lx in enumerate((-0.58, -0.19, 0.19, 0.58)):
        lpivot = make_empty(f"Anim_Lantern_{idx}", location=(lx, awning_y - 0.12, awning_z - 0.12), parent=g)
        cyl_obj(f"Lantern_Cord_{idx}", (0.0, 0.0, -0.04), 0.008, 0.08, M["metal_dark"], vertices=6, parent=lpivot)
        cyl_obj(f"Lantern_CapTop_{idx}", (0.0, 0.0, -0.08), 0.048, 0.022, M["imperial_gold"], vertices=14, parent=lpivot)
        sphere_obj(f"Lantern_Body_{idx}", (0.0, 0.0, -0.16), (0.086, 0.086, 0.098), M["lantern_red"], subdivisions=3, parent=lpivot)
        cyl_obj(f"Lantern_CapBot_{idx}", (0.0, 0.0, -0.24), 0.044, 0.022, M["imperial_gold"], vertices=14, parent=lpivot)

    # Authentic Vertical Chinese Signs ('北京', '胡同', '茶馆', '国门') — non-mirrored, solid frames!
    nsx, nsy = -W / 2.0 - 0.24, -D / 2.0 - 0.02
    for sname, smat, fmat, sz in (("Neon_Sign_Cyan", M["neon_cyan"], M["frame_red"], z2 + 0.44), ("Neon_Sign_Yellow", M["neon_gold"], M["frame_gold"], z2 - 0.04)):
        box_obj(f"{sname}_Brk1", (nsx + 0.14, nsy + 0.02, sz + 0.11), (0.18, 0.026, 0.024), M["metal_dark"], bevel=0.004, parent=g)
        box_obj(f"{sname}_Brk2", (nsx + 0.14, nsy + 0.02, sz - 0.11), (0.18, 0.026, 0.024), M["metal_dark"], bevel=0.004, parent=g)
        sign_box(sname, (nsx, nsy, sz), (0.21, 0.075, 0.42), smat, fmat, face_axis="y", parent=g)

    rsx, rsy = W / 2.0 + 0.16, -D / 2.0 + 0.14
    for sname, smat, fmat, sz in (("Neon_Sign_Purple", M["neon_emerald"], M["frame_blue"], z2 + 0.36), ("Neon_Sign_Pink", M["neon_magenta"], M["frame_jade"], h1 - 0.14)):
        box_obj(f"{sname}_Brk1", (rsx - 0.10, rsy, sz + 0.11), (0.14, 0.026, 0.024), M["metal_dark"], bevel=0.004, parent=g)
        box_obj(f"{sname}_Brk2", (rsx - 0.10, rsy, sz - 0.11), (0.14, 0.026, 0.024), M["metal_dark"], bevel=0.004, parent=g)
        sign_box(sname, (rsx, rsy, sz), (0.075, 0.21, 0.42), smat, fmat, face_axis="x", parent=g)

    # Stools & Drink Kiosks
    for idx, sx in enumerate((-0.52, -0.20, 0.12, 0.44)):
        sy = -D / 2.0 - 0.22
        cyl_obj(f"Stool_Seat_{idx}", (sx, sy, 0.19), 0.068, 0.034, M["stool_red"], vertices=16, bevel=0.008, parent=g)
        cyl_obj(f"Stool_Leg_{idx}", (sx, sy, 0.095), 0.017, 0.18, M["metal_dark"], vertices=8, parent=g)
        cyl_obj(f"Stool_Foot_{idx}", (sx, sy, 0.012), 0.045, 0.016, M["metal_dark"], vertices=12, parent=g)
    for vname, vmat, vy in (("Kiosk_Red", M["vending_red"], -0.22), ("Kiosk_Blue", M["vending_blue"], +0.16)):
        vx = W / 2.0 + 0.14
        box_obj(vname, (vx, vy, 0.28), (0.23, 0.31, 0.56), vmat, bevel=0.02, parent=g)
        box_obj(f"{vname}_Display", (vx + 0.112, vy, 0.36), (0.022, 0.24, 0.25), M["vending_display"], bevel=0.004, parent=g)
        box_obj(f"{vname}_Chute",   (vx + 0.112, vy, 0.11), (0.022, 0.21, 0.085), M["metal_dark"], bevel=0.005, parent=g)

    return g


# ---------------------------------------------------------------------------
# 4. Golden Autumn Ginkgo Trees, Beijing Subway Totem & Traditional Bus Shelter
# ---------------------------------------------------------------------------
def build_ginkgo_tree(name, location, scale, M, parent, with_pit=True, autumn_red=False):
    tg = make_empty(name, location=location, parent=parent)
    if with_pit:
        box_obj(f"{name}_Pit_Rim", (0.0, 0.0, 0.032), (0.72, 0.72, 0.064), M["planter_stone"], bevel=0.012, parent=tg)
        box_obj(f"{name}_Pit_Soil", (0.0, 0.0, 0.042), (0.58, 0.58, 0.048), M["soil_dark"], bevel=0.005, parent=tg)
    trunk_h = 0.85 * scale
    cyl_obj(f"{name}_Trunk", (0.0, 0.0, trunk_h * 0.45), 0.075 * scale, trunk_h * 0.90, M["tree_bark"], vertices=12, radius2=0.050 * scale, parent=tg)
    cyl_obj(f"{name}_Fork1", (-0.08 * scale, 0.04 * scale, trunk_h * 0.88), 0.044 * scale, trunk_h * 0.45, M["tree_bark"], vertices=10, radius2=0.026 * scale, rotation=(0.22, -0.32, 0), parent=tg)
    cyl_obj(f"{name}_Fork2", ( 0.09 * scale, -0.04 * scale, trunk_h * 0.85), 0.042 * scale, trunk_h * 0.42, M["tree_bark"], vertices=10, radius2=0.024 * scale, rotation=(-0.20, 0.30, 0), parent=tg)

    c1, c2, c3 = (M["maple_red"], M["ginkgo_gold"], M["ginkgo_amber"]) if autumn_red else (M["ginkgo_gold"], M["ginkgo_bright"], M["ginkgo_amber"])
    blobs = [
        ( 0.00,  0.00, 1.24, 0.34, c1), (-0.28, -0.10, 1.12, 0.27, c2), ( 0.27,  0.10, 1.16, 0.28, c1),
        (-0.14,  0.24, 1.28, 0.26, c2), ( 0.16, -0.22, 1.08, 0.25, c3), ( 0.00,  0.04, 1.54, 0.27, c2),
        (-0.26,  0.14, 1.38, 0.22, c1), ( 0.26, -0.10, 1.36, 0.22, c2), ( 0.02, -0.02, 1.72, 0.20, c1),
    ]
    for idx, (bx, by, bz, rad, smat) in enumerate(blobs):
        sphere_obj(f"{name}_Canopy_{idx}", (bx * scale, by * scale, bz * scale), (rad * scale, rad * scale, rad * 0.92 * scale), smat, subdivisions=3, parent=tg)
    return tg


def build_beijing_street_landmarks(root, M):
    bg = make_empty("Beijing_Street_Props", parent=root)

    # Golden Ginkgo trees (Front boulevard + Back plaza + Autumn Maple-Ginkgo corner!)
    build_ginkgo_tree("Tree_Ginkgo_Front", (-2.55, -3.35, 0.0), 0.98, M, bg, with_pit=True)
    build_ginkgo_tree("Tree_Ginkgo_Back",  (-3.42,  1.88, 0.0), 0.90, M, bg, with_pit=True)
    build_ginkgo_tree("Tree_Maple_Corner", ( 3.38, -3.32, 0.0), 0.68, M, bg, with_pit=False, autumn_red=True)

    # Beijing Subway Iconic Blue-Red Roundel Totem
    tx, ty = -1.86, -0.98
    box_obj("Metro_Totem_Base", (tx, ty, 0.05), (0.24, 0.24, 0.10), M["metal_dark"], bevel=0.014, parent=bg)
    box_obj("Metro_Totem_Shaft", (tx, ty, 0.62), (0.13, 0.11, 1.06), M["metal_light"], bevel=0.014, parent=bg)
    box_obj("Metro_Totem_Stripe", (tx, ty - 0.058, 0.56), (0.036, 0.012, 0.72), M["bj_metro_blue"], bevel=0.004, parent=bg)
    sign_box("Metro_Totem_Head", (tx, ty, 1.24), (0.32, 0.11, 0.32), M["metro_logo"], M["bj_metro_blue"], face_axis="y", parent=bg)

    # Classic Beijing Imperial-Eave Bus Shelter (Vermilion Pillars + Grey Pitched Tile Roof + Glowing Subway Map!)
    px, py = 3.44, 1.08
    for dy in (-0.42, 0.42):
        cyl_obj(f"Bus_Col_{dy:.2f}", (px + 0.08, py + dy, 0.44), 0.034, 0.88, M["imperial_red"], vertices=12, parent=bg)
    box_obj("Bus_Eave_Beam", (px + 0.02, py, 0.88), (0.48, 1.10, 0.07), M["temple_eave_green"], bevel=0.012, parent=bg)
    box_obj("Bus_Roof_F", (px - 0.12, py, 0.99), (0.38, 1.24, 0.065), M["hutong_roof"], bevel=0.014, rotation=(0, math.radians(-24), 0), parent=bg)
    box_obj("Bus_Roof_B", (px + 0.16, py, 0.99), (0.38, 1.24, 0.065), M["hutong_roof"], bevel=0.014, rotation=(0, math.radians(24), 0), parent=bg)
    box_obj("Bus_Roof_Ridge", (px + 0.02, py, 1.08), (0.08, 1.28, 0.07), M["imperial_gold"], bevel=0.014, parent=bg)
    sign_box("Bus_Transit_Map", (px + 0.14, py, 0.45), (0.055, 0.78, 0.56), M["transit_map"], M["metal_dark"], face_axis="x", parent=bg)
    box_obj("Bus_Bench", (px - 0.02, py, 0.19), (0.16, 0.68, 0.04), M["marble_white"], bevel=0.010, parent=bg)

    return bg


def build_scene():
    opts = parse_args()
    clear_scene()

    textures = generate_beijing_textures()
    M = create_beijing_materials(textures, night_mode=opts["night_preview"])

    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=10, bush_accent_mat=M["ginkgo_gold"])
    build_china_zun(root, M)
    build_temple_of_heaven(root, M)
    build_beijing_hutong_shop(root, M)
    build_elevated_metro(root, M, stripe_mat=M["bj_metro_red"], portal_accent_mat=M["bj_metro_blue"], flower_mats=[M["ginkgo_gold"], M["maple_red"]], seed=11)
    build_beijing_street_landmarks(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["metal_dark"])
    # Relocate back streetlamp slightly away from Hutong gable silhouette
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-0.98, 2.38, 0.0)

    # Animated Beijing Vehicles (Classic Dual-Tone Gold-Green Beijing Taxi + Red-White City Shuttle!)
    vehicles_g = make_empty("Vehicles", parent=root)
    build_city_car("Anim_Car_Taxi",   (-1.75, -2.32, -0.04), 0.0,   M["bj_taxi_green"], M["bj_taxi_yellow"], M, vehicles_g, style="taxi")
    build_city_car("Anim_Car_KeiVan", (-3.15, -1.62, -0.04), 180.0, M["bj_bus_red"],    M["car_white"],      M, vehicles_g, style="ev")

    build_standard_pedestrians(root, M, show_umbrella=opts["night_preview"])
    build_standard_clouds(root, M, loc1=(-4.15, 2.05, 5.85), loc2=(1.45, 2.45, 4.45))

    setup_studio_and_export(root, "beijing", opts, sky_top="#7eb2e8", sky_mid="#cfe3f5", sky_bot="#f2eadc", ortho_scale=13.0, target_z=1.66)


if __name__ == "__main__":
    build_scene()
