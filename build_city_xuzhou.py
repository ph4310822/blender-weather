"""Xuzhou (徐州) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Xuzhou Suning Plaza Main Tower (徐州苏宁广场主塔) — soaring 266m tapering crystalline silver-blue
                glass skyscraper (z = 0..5.48, Mat_PA_Glass) with bold diagonal diamond lattice exoskeleton, glowing
                office bands, podium skylight atrium (Mat_Bamboo_Glass), and sculpted cyan/gold LED crown fins
  - Back-Right: Pengcheng Han-Dynasty Ximatai / Cloud Dragon Watchtower (戏马台/彭城汉风阙楼) — fortified Han stone
                rampart base with arched gateway & stairs, twin flanking Han Que watch-pillars (双阙), and grand
                central Han terracotta-red & dark-grey double-eave watchtower hall (z ≈ 3.16, y_max <= 2.32)
  - Front-Ctr:  Huilongwo Han-Style Brick Earth-Pot Chicken & Bazirou Tavern (徐州地锅鸡把子肉老铺) — grey-brick &
                carved timber 2-story corner tavern with warm glowing kitchen counter, outdoor wooden benches & earth-pot
                tables (y >= -1.12), crisp Chinese signboards (地锅鸡/把子肉/彭城/回龙窝), 360° back courtyard detail
                and 4 swaying Han crimson lanterns
  - Elevated:   Xuzhou Metro crimson-red stripe elevated train + golden ginkgo / crimson viaduct planters
  - Street:     Red '彭轨' metro totem, Han-eave grey-brick bus shelter on LEFT (-2.25, -3.25), jade-green & yellow
                Xuzhou taxi (Anim_Car_Taxi), blue-white Huaihai shuttle (Anim_Car_KeiVan), golden autumn ginkgo & pine trees

Outputs:
  models/xuzhou.blend, models/xuzhou.glb, models/xuzhou_preview.png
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
# Procedural Textures & Native CoreText Xuzhou Signage
# ---------------------------------------------------------------------------
def generate_xuzhou_textures():
    textures = generate_common_textures(seed=516, sidewalk_tint=(0.79, 0.79, 0.77))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 地锅鸡
    textures["xz_main_sign"] = make_cjk_sign_image(
        "Tex_XZ_Main_Sign",
        "地锅鸡",
        bg_hex="#7c1618",
        fg_hex="#ffe282",
        border_hex="#e6ae38",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 把子肉
    textures["xz_vert_sign"] = make_cjk_sign_image(
        "Tex_XZ_Vert_Sign",
        "把子肉",
        bg_hex="#2c2420",
        fg_hex="#ffd970",
        border_hex="#c83428",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    # 3. Right Side Street Plaque facing Road B (Mat_Neon_Pink): 彭城
    textures["xz_side_sign"] = make_cjk_sign_image(
        "Tex_XZ_Side_Sign",
        "彭城",
        bg_hex="#9c1e22",
        fg_hex="#fff0cf",
        border_hex="#f0b640",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Purple): 回龙窝
    textures["xz_back_sign"] = make_cjk_sign_image(
        "Tex_XZ_Back_Sign",
        "回龙窝",
        bg_hex="#2c3544",
        fg_hex="#ffe8a8",
        border_hex="#d49e38",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Xuzhou Metro Crimson Emblem Totem (Mat_Metro_Logo): 彭轨
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_XZ_Metro",
        "彭轨",
        bg_hex="#c8282b",
        fg_hex="#ffffff",
        border_hex="#f6f4ef",
    )
    return textures


def create_xuzhou_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#b87c4c", soil_dark_hex="#5b4d45", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.16

    # Suning Plaza sleek crystalline silver-blue glass & brushed aluminum diagrid
    # Remove default base materials first so exact contract names have no .001 suffix!
    for key in ("pa_glass", "bamboo_glass", "pa_steel"):
        old_m = M.get(key)
        if old_m is not None:
            bpy.data.materials.remove(old_m, do_unlink=True)
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#3a78a8"),
        roughness=0.12,
        metallic=0.30,
        specular=0.86,
        coat=0.62,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#4c90be"),
        roughness=0.14,
        metallic=0.25,
        specular=0.82,
        coat=0.55,
    )
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#e8edf5"),
        roughness=0.22,
        metallic=0.68,
        specular=0.76,
    )

    M.update({
        # Han Dynasty Ximatai / Huilongwo Architectural Palette
        "han_terracotta": make_mat("Mat_XZ_Han_Terracotta", hex_col("#9e2c24"), roughness=0.58, specular=0.22),
        "han_crimson": make_mat("Mat_XZ_Han_Crimson", hex_col("#b82422"), roughness=0.46, specular=0.28),
        "han_slate_tile": make_mat("Mat_XZ_Han_Slate_Tile", hex_col("#363d48"), roughness=0.64, specular=0.22),
        "han_grey_brick": make_mat("Mat_XZ_Han_Grey_Brick", hex_col("#767d86"), roughness=0.76, specular=0.16),
        "han_light_stone": make_mat("Mat_XZ_Han_Light_Stone", hex_col("#cfc9bc"), roughness=0.68, specular=0.18),
        "han_rampart_stone": make_mat("Mat_XZ_Han_Rampart", hex_col("#5a6069"), roughness=0.78, specular=0.16),
        "han_timber": make_mat("Mat_XZ_Han_Timber", hex_col("#5e3622"), roughness=0.62, specular=0.22),
        "han_gold": make_mat("Mat_XZ_Han_Gold", hex_col("#d9a63a"), roughness=0.30, metallic=0.70, specular=0.62),
        "pot_clay": make_mat("Mat_XZ_Pot_Clay", hex_col("#8f4326"), roughness=0.68),
        "bread_gold": make_mat("Mat_XZ_Bread_Gold", hex_col("#e8b648"), roughness=0.56),

        # Signage (WebGL emissive contract!)
        "xz_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#7c1618"), roughness=0.24, emission_strength=em_sign, image=textures["xz_main_sign"], image_emission=True),
        "xz_vert_sign": make_mat("Mat_PA_Sign", hex_col("#2c2420"), roughness=0.24, emission_strength=em_sign, image=textures["xz_vert_sign"], image_emission=True),
        "xz_side_sign": make_mat("Mat_Neon_Pink", hex_col("#9c1e22"), roughness=0.24, emission_strength=em_sign, image=textures["xz_side_sign"], image_emission=True),
        "xz_back_sign": make_mat("Mat_Neon_Purple", hex_col("#2c3544"), roughness=0.24, emission_strength=em_sign, image=textures["xz_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#c8282b"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Xuzhou Transit & Vehicles
        "metro_red": make_mat("Mat_XZ_Metro_Red", hex_col("#c8282b"), roughness=0.24, metallic=0.16, coat=0.48),
        "taxi_jade": make_mat("Mat_XZ_Taxi_Jade", hex_col("#198c6e"), roughness=0.22, coat=0.56),
        "taxi_yellow": make_mat("Mat_XZ_Taxi_Yellow", hex_col("#f2c22e"), roughness=0.24, coat=0.52),
        "shuttle_blue": make_mat("Mat_XZ_Shuttle_Blue", hex_col("#2268b8"), roughness=0.24, coat=0.52),

        # Golden Autumn Ginkgo & Pine Foliage
        "ginkgo_gold": make_mat("Mat_XZ_Ginkgo_Gold", hex_col("#eab228"), roughness=0.56),
        "ginkgo_amber": make_mat("Mat_XZ_Ginkgo_Amber", hex_col("#d98b1e"), roughness=0.58),
        "ginkgo_bright": make_mat("Mat_XZ_Ginkgo_Bright", hex_col("#f7cf48"), roughness=0.52),
        "pine_deep": make_mat("Mat_XZ_Pine_Deep", hex_col("#1e5932"), roughness=0.66),
        "pine_mid": make_mat("Mat_XZ_Pine_Mid", hex_col("#2d7843"), roughness=0.64),
    })
    return M


# ---------------------------------------------------------------------------
# Geometry Helpers
# ---------------------------------------------------------------------------
def build_tapered_chamfer_prism(name, z0, z1, hx0, hy0, hx1, hy1, ch0, ch1, mat, parent):
    """Build a crisp tapered octagonal/chamfered skyscraper shaft tier."""
    def ring(hx, hy, ch, z):
        return [
            (-hx + ch, -hy, z),
            ( hx - ch, -hy, z),
            ( hx, -hy + ch, z),
            ( hx,  hy - ch, z),
            ( hx - ch,  hy, z),
            (-hx + ch,  hy, z),
            (-hx,  hy - ch, z),
            (-hx, -hy + ch, z),
        ]

    bm = bmesh.new()
    v_bot = [bm.verts.new(p) for p in ring(hx0, hy0, ch0, z0)]
    v_top = [bm.verts.new(p) for p in ring(hx1, hy1, ch1, z1)]
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(v_bot)))
    bm.faces.new(v_top)
    n = 8
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([v_bot[i], v_bot[j], v_top[j], v_top[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_han_hip_roof(name, center_xy, z_base, w_bot, d_bot, ridge_len, height, roof_mat, ridge_mat, finial_mat, parent):
    """Build a dramatic Han-dynasty sweeping hip-gable roof (庑殿顶) with upturned eaves & golden ridge finials."""
    cx, cy = center_xy
    bm = bmesh.new()
    hw, hd = w_bot * 0.5, d_bot * 0.5
    hr = ridge_len * 0.5
    # Slight upward corner flare at the 4 corners!
    flare = height * 0.16
    b0 = bm.verts.new((cx - hw, cy - hd, z_base + flare))
    b1 = bm.verts.new((cx + hw, cy - hd, z_base + flare))
    b2 = bm.verts.new((cx + hw, cy + hd, z_base + flare))
    b3 = bm.verts.new((cx - hw, cy + hd, z_base + flare))
    # Mid-edge eaves dip slightly to create authentic Han concave curve
    m0 = bm.verts.new((cx, cy - hd * 0.98, z_base))
    m1 = bm.verts.new((cx + hw * 0.98, cy, z_base))
    m2 = bm.verts.new((cx, cy + hd * 0.98, z_base))
    m3 = bm.verts.new((cx - hw * 0.98, cy, z_base))
    # Top main ridge
    rL = bm.verts.new((cx - hr, cy, z_base + height))
    rR = bm.verts.new((cx + hr, cy, z_base + height))
    bm.verts.ensure_lookup_table()
    # Bottom cap
    bm.faces.new([b0, m0, b1, m1, b2, m2, b3, m3][::-1])
    # Sloped concave-feel roof planes
    bm.faces.new([b0, m0, rL])
    bm.faces.new([m0, b1, rR, rL])
    bm.faces.new([b1, m1, rR])
    bm.faces.new([m1, b2, rR])
    bm.faces.new([b2, m2, rR, rL])
    bm.faces.new([m2, b3, rL])
    bm.faces.new([b3, m3, rL])
    bm.faces.new([m3, b0, rL])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(name, bm, roof_mat, parent=parent, smooth=False)

    # Bold main ridge beam + 4 diagonal corner ridges + Chiwen golden finials
    box_obj(f"{name}_MainRidge", (cx, cy, z_base + height + 0.025), (ridge_len + 0.08, 0.055, 0.055), ridge_mat, bevel=0.010, parent=parent)
    for tag, p0, p1 in (
        ("FL", (cx - hr, cy, z_base + height + 0.02), (cx - hw, cy - hd, z_base + flare + 0.02)),
        ("FR", (cx + hr, cy, z_base + height + 0.02), (cx + hw, cy - hd, z_base + flare + 0.02)),
        ("BR", (cx + hr, cy, z_base + height + 0.02), (cx + hw, cy + hd, z_base + flare + 0.02)),
        ("BL", (cx - hr, cy, z_base + height + 0.02), (cx - hw, cy + hd, z_base + flare + 0.02)),
    ):
        tube_curve(f"{name}_HipRidge_{tag}", [p0, p1], 0.020, ridge_mat, parent=parent, bevel_res=2)
    for side in (-1.0, 1.0):
        box_obj(f"{name}_Chiwen_{side:.0f}", (cx + side * (hr + 0.02), cy, z_base + height + 0.075), (0.055, 0.048, 0.095), finial_mat, bevel=0.010, parent=parent)


# ---------------------------------------------------------------------------
# Landmark #1: Xuzhou Suning Plaza Main Tower (徐州苏宁广场主塔 — z = 0..5.48)
# ---------------------------------------------------------------------------
def build_suning_plaza_tower(root, M):
    # Centered at (-2.35, 1.24, 0.0); podium 1.56 x 1.56 -> y_max = 2.02 <= 2.45!
    sg = make_empty("Landmark_Xuzhou_Suning_Plaza", location=(-2.35, 1.24, 0.0), parent=root)

    # 1. Contemporary Suning Commercial Podium & Crystalline Glass Atrium (z = 0..0.54)
    box_obj("SN_Plinth",      (0.0, 0.0, 0.06), (1.56, 1.56, 0.12), M["han_rampart_stone"], bevel=0.018, parent=sg)
    box_obj("SN_Podium_Core", (0.0, 0.0, 0.30), (1.42, 1.42, 0.38), M["han_light_stone"], bevel=0.020, parent=sg)
    box_obj("SN_Podium_Roof", (0.0, 0.0, 0.51), (1.48, 1.48, 0.06), M["pa_steel"], bevel=0.014, parent=sg)
    # Crystalline glass atrium entrances on all 4 podium facades (uses Mat_Bamboo_Glass & Mat_Konbini_Glass!)
    for tag, loc, dims in (
        ("F", (0.0, -0.715, 0.30), (0.86, 0.04, 0.30)),
        ("R", ( 0.715, 0.0, 0.30), (0.04, 0.86, 0.30)),
        ("B", (0.0,  0.715, 0.30), (0.86, 0.04, 0.30)),
        ("L", (-0.715, 0.0, 0.30), (0.04, 0.86, 0.30)),
    ):
        box_obj(f"SN_AtriumGl_{tag}", loc, dims, M["bamboo_glass"], bevel=0.006, parent=sg)
        in_d = (dims[0] * 0.72, dims[1] + 0.01, dims[2] * 0.65) if tag in ("F", "B") else (dims[0] + 0.01, dims[1] * 0.72, dims[2] * 0.65)
        box_obj(f"SN_AtriumGlow_{tag}", (loc[0], loc[1], 0.24), in_d, M["podium_glass"], bevel=0.004, parent=sg)
    # Podium entrance canopy + magenta night-show trim ring
    box_obj("SN_Canopy_F", (0.0, -0.82, 0.43), (0.76, 0.20, 0.036), M["pa_steel"], bevel=0.008, parent=sg)
    box_obj("SN_Podium_LED_F", (0.0, -0.742, 0.48), (1.42, 0.022, 0.028), M["cbd_led_magenta"], bevel=0.004, parent=sg)
    box_obj("SN_Podium_LED_R", ( 0.742, 0.0, 0.48), (0.022, 1.42, 0.028), M["cbd_led_magenta"], bevel=0.004, parent=sg)
    box_obj("SN_Podium_LED_B", (0.0,  0.742, 0.48), (1.42, 0.022, 0.028), M["cbd_led_magenta"], bevel=0.004, parent=sg)
    box_obj("SN_Podium_LED_L", (-0.742, 0.0, 0.48), (0.022, 1.42, 0.028), M["cbd_led_magenta"], bevel=0.004, parent=sg)

    # 2. Soaring Sleek Tapering Crystalline Glass Main Shaft (z = 0.54..4.86)
    # Gently tapers from 1.12 x 1.00 at podium to 0.72 x 0.64 at the sculpted crown!
    z_bot, z_top = 0.54, 4.86
    hx_b, hy_b, ch_b = 0.56, 0.50, 0.12
    hx_t, hy_t, ch_t = 0.36, 0.32, 0.09
    build_tapered_chamfer_prism("SN_Glass_Core", z_bot, z_top, hx_b, hy_b, hx_t, hy_t, ch_b, ch_t, M["pa_glass"], sg)

    def shaft_dims(z):
        t = (z - z_bot) / (z_top - z_bot)
        return (
            hx_b + (hx_t - hx_b) * t,
            hy_b + (hy_t - hy_b) * t,
            ch_b + (ch_t - ch_b) * t,
        )

    # 3. Bold Diagonal Diamond Lattice Exoskeleton (signature Suning Plaza crystalline diagrid!)
    n_tiers = 7
    z_lvls = [z_bot + (z_top - z_bot) * (k / n_tiers) for k in range(n_tiers + 1)]
    off = 0.022

    def diagrid_face(tag, side_sign, is_y_face):
        for i in range(n_tiers):
            z0, z1 = z_lvls[i], z_lvls[i + 1]
            zm = 0.5 * (z0 + z1)
            hx0, hy0, ch0 = shaft_dims(z0)
            hx1, hy1, ch1 = shaft_dims(z1)
            hxm, hym, chm = shaft_dims(zm)

            def pt(span_frac, z_v, hx, hy, ch):
                if is_y_face:
                    w_face = hx - ch
                    return (span_frac * w_face, side_sign * (hy + off), z_v)
                else:
                    w_face = hy - ch
                    return (side_sign * (hx + off), span_frac * w_face, z_v)

            # Horizontal floor belt ring at z1
            tube_curve(f"SN_Belt_{tag}_{i}", [pt(-1.0, z1, hx1, hy1, ch1), pt(1.0, z1, hx1, hy1, ch1)], 0.017, M["pa_steel"], parent=sg, bevel_res=2)
            # Crisp diamond lattice X-diagonals!
            pBL = pt(-1.0, z0, hx0, hy0, ch0)
            pBR = pt( 1.0, z0, hx0, hy0, ch0)
            pTL = pt(-1.0, z1, hx1, hy1, ch1)
            pTR = pt( 1.0, z1, hx1, hy1, ch1)
            pM  = pt( 0.0, zm, hxm, hym, chm)
            tube_curve(f"SN_DiagA_{tag}_{i}", [pBL, pTR], 0.018, M["pa_steel"], parent=sg, bevel_res=2)
            tube_curve(f"SN_DiagB_{tag}_{i}", [pBR, pTL], 0.018, M["pa_steel"], parent=sg, bevel_res=2)
            # Central diamond node accent on hero faces
            if i in (2, 4, 6):
                sphere_obj(f"SN_Node_{tag}_{i}", pM, 0.024, M["pa_steel"], subdivisions=1, parent=sg)

    diagrid_face("South", -1.0, True)
    diagrid_face("North",  1.0, True)
    diagrid_face("East",   1.0, False)
    diagrid_face("West",  -1.0, False)

    # Four sleek vertical corner chamfer ribs + glowing cyan/gold skyline LED spines!
    for ci, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        p_b = (sx * (hx_b - ch_b * 0.45 + 0.018), sy * (hy_b - ch_b * 0.45 + 0.018), z_bot)
        p_t = (sx * (hx_t - ch_t * 0.45 + 0.018), sy * (hy_t - ch_t * 0.45 + 0.018), z_top)
        tube_curve(f"SN_CornerRib_{ci}", [p_b, p_t], 0.024, M["pa_steel"], parent=sg, bevel_res=3)
        led_m = M["cbd_led_cyan"] if ci % 2 == 0 else M["cbd_led_gold"]
        p_lb = (p_b[0] * 1.03, p_b[1] * 1.03, z_bot + 0.15)
        p_lt = (p_t[0] * 1.03, p_t[1] * 1.03, z_top + 0.08)
        tube_curve(f"SN_CornerLED_{ci}", [p_lb, p_lt], 0.014, led_m, parent=sg, bevel_res=2)

    # 4. Warm Glowing Office Window Strips recessed cleanly behind the diagrid!
    rng = random.Random(5160)
    for row_i in range(16):
        wz = z_bot + 0.22 + row_i * 0.265
        if wz > z_top - 0.18:
            break
        hx, hy, ch = shaft_dims(wz)
        span_x = (hx - ch) * 0.78
        span_y = (hy - ch) * 0.78
        for side_sign, tag in ((-1.0, "S"), (1.0, "N")):
            for seg_i, frac in enumerate((-0.55, 0.0, 0.55)):
                if rng.random() < 0.65:
                    wmat = M["window_lit_warm"] if (row_i + seg_i) % 2 == 0 else M["window_lit_soft"]
                    box_obj(f"SN_Win_{tag}_{row_i}_{seg_i}", (frac * span_x, side_sign * (hy + 0.004), wz), (span_x * 0.44, 0.010, 0.056), wmat, bevel=0.002, parent=sg)
        for side_sign, tag in ((1.0, "E"), (-1.0, "W")):
            for seg_i, frac in enumerate((-0.55, 0.0, 0.55)):
                if rng.random() < 0.65:
                    wmat = M["window_lit_warm"] if (row_i + seg_i) % 2 == 0 else M["window_lit_soft"]
                    box_obj(f"SN_Win_{tag}_{row_i}_{seg_i}", (side_sign * (hx + 0.004), frac * span_y, wz), (0.010, span_y * 0.44, 0.056), wmat, bevel=0.002, parent=sg)

    # 5. Iconic Soaring Asymmetrical Sculpted Crown Fins & Cyan/Gold Glowing Halo (z = 4.86..5.54)!
    build_tapered_chamfer_prism("SN_Crown_Neck", z_top, z_top + 0.14, hx_t * 0.96, hy_t * 0.96, hx_t * 0.86, hy_t * 0.86, 0.07, 0.06, M["bamboo_crown"], sg)
    # Four soaring sculptural curved architectural sky-fins tapering toward the summit
    fin_specs = [
        ("Fin_SE",  0.27, -0.22, 5.48, M["cbd_led_cyan"]),
        ("Fin_NW", -0.27,  0.22, 5.56, M["cbd_led_gold"]),
        ("Fin_NE",  0.27,  0.22, 5.38, M["cbd_led_cyan"]),
        ("Fin_SW", -0.27, -0.22, 5.28, M["cbd_led_gold"]),
    ]
    for fname, fx, fy, fz_top, lmat in fin_specs:
        pts_fin = [
            (fx * 1.22, fy * 1.22, z_top - 0.12),
            (fx * 1.08, fy * 1.08, z_top + 0.24),
            (fx * 0.72, fy * 0.72, fz_top - 0.12),
            (fx * 0.36, fy * 0.36, fz_top),
        ]
        tube_curve(f"SN_{fname}_Frame", pts_fin, 0.032, M["pa_steel"], parent=sg, bevel_res=3, radii=[1.15, 1.05, 0.82, 0.45])
        pts_led = [(p[0] * 1.07, p[1] * 1.07, p[2] + 0.012) for p in pts_fin]
        tube_curve(f"SN_{fname}_LED", pts_led, 0.019, lmat, parent=sg, bevel_res=2, radii=[1.05, 0.95, 0.75, 0.45])
    # Sculpted crystal glass crown skylight core + slender glowing summit spire
    build_tapered_chamfer_prism("SN_Crown_Crystal", z_top + 0.14, 5.38, 0.26, 0.23, 0.11, 0.09, 0.05, 0.03, M["pa_glass"], sg)
    cyl_obj("SN_Crown_Spire", (0.0, 0.0, 5.48), 0.020, 0.26, M["cbd_led_cyan"], vertices=10, radius2=0.006, parent=sg)
    sphere_obj("SN_Crown_Beacon", (0.0, 0.0, 5.61), 0.028, M["cbd_led_gold"], subdivisions=2, parent=sg)

    return sg


# ---------------------------------------------------------------------------
# Landmark #2: Pengcheng Han-Dynasty Ximatai Watchtower & Twin Que (戏马台/汉风阙楼)
# ---------------------------------------------------------------------------
def build_han_ximatai_watchtower(root, M):
    # Centered at (0.28, 1.50, 0.0), max depth 1.52 -> y_max = 1.50 + 0.76 = 2.26 <= 2.45!
    hg = make_empty("Landmark_Han_Ximatai", location=(0.28, 1.50, 0.0), parent=root)

    # 1. Fortified Han Stone Rampart Terrace (z = 0..0.76)
    box_obj("HM_Rampart_Foot", (0.0, 0.0, 0.06), (1.76, 1.52, 0.12), M["han_rampart_stone"], bevel=0.018, parent=hg)
    box_obj("HM_Rampart_Body", (0.0, 0.0, 0.40), (1.66, 1.42, 0.62), M["han_grey_brick"], bevel=0.022, parent=hg)
    box_obj("HM_Rampart_Deck", (0.0, 0.0, 0.73), (1.72, 1.48, 0.07), M["han_light_stone"], bevel=0.016, parent=hg)
    # Stone parapet battlements around rampart deck
    for bx in (-0.72, -0.36, 0.36, 0.72):
        box_obj(f"HM_BattlementF_{bx:.2f}", (bx, -0.70, 0.81), (0.22, 0.06, 0.10), M["han_light_stone"], bevel=0.008, parent=hg)
        box_obj(f"HM_BattlementB_{bx:.2f}", (bx,  0.70, 0.81), (0.22, 0.06, 0.10), M["han_light_stone"], bevel=0.008, parent=hg)
    # Arched stone gateway tunnels (front & back) + grand Han stone staircase
    for side, sfx in ((-1.0, "F"), (1.0, "B")):
        box_obj(f"HM_GateFrame_{sfx}", (0.0, side * 0.715, 0.34), (0.44, 0.04, 0.50), M["han_light_stone"], bevel=0.010, parent=hg)
        box_obj(f"HM_GateArch_{sfx}",  (0.0, side * 0.725, 0.30), (0.30, 0.03, 0.40), M["han_crimson"], bevel=0.008, parent=hg)
        box_obj(f"HM_GateGlow_{sfx}",  (0.0, side * 0.732, 0.32), (0.20, 0.02, 0.28), M["window_lit_warm"], bevel=0.004, parent=hg)
    # Front stone stair steps descending smoothly from rampart terrace
    for si in range(4):
        box_obj(f"HM_Step_{si}", (0.0, -0.78 - si * 0.055, 0.24 - si * 0.055), (0.48, 0.07, 0.06), M["han_light_stone"], bevel=0.006, parent=hg)

    # 2. Twin Flanking Han-Dynasty `Que` Watch-Pillars (双阙 — signature Pengcheng Han skyline!)
    for side, tag in ((-1.0, "Left"), (1.0, "Right")):
        qx = side * 0.64
        qy = -0.34
        # Stone plinth + tall tapered terracotta-red Han Que pillar
        box_obj(f"HM_QueBase_{tag}",  (qx, qy, 0.84), (0.32, 0.32, 0.16), M["han_light_stone"], bevel=0.010, parent=hg)
        box_obj(f"HM_QueShaft_{tag}", (qx, qy, 1.32), (0.24, 0.24, 0.82), M["han_terracotta"], bevel=0.012, parent=hg)
        # Carved Han stone relief bands + glowing slit windows
        box_obj(f"HM_QueBand_{tag}",  (qx, qy, 1.24), (0.27, 0.27, 0.06), M["han_light_stone"], bevel=0.008, parent=hg)
        box_obj(f"HM_QueWinF_{tag}",  (qx, qy - 0.125, 1.48), (0.09, 0.02, 0.18), M["window_lit_warm"], bevel=0.003, parent=hg)
        box_obj(f"HM_QueWinS_{tag}",  (qx + side * 0.125, qy, 1.48), (0.02, 0.09, 0.18), M["window_lit_soft"], bevel=0.003, parent=hg)
        # Stepped Han Dougong bracket capital + cantilevered slate-grey hip roof
        box_obj(f"HM_QueDougong_{tag}", (qx, qy, 1.76), (0.34, 0.34, 0.09), M["han_timber"], bevel=0.008, parent=hg)
        build_han_hip_roof(
            f"HM_QueRoof_{tag}", (qx, qy), 1.80, 0.50, 0.46, 0.18, 0.26,
            M["han_slate_tile"], M["han_grey_brick"], M["han_gold"], hg,
        )

    # 3. Grand Central Han Double-Eave Watchtower Hall (崇盖重檐大殿, z = 0.76..3.16)!
    cy = 0.08
    # Lower Hall Story (z = 0.76..1.66)
    box_obj("HM_Hall1_Plinth", (0.0, cy, 0.82), (0.98, 0.86, 0.12), M["han_light_stone"], bevel=0.012, parent=hg)
    box_obj("HM_Hall1_Core",   (0.0, cy, 1.26), (0.86, 0.74, 0.78), M["han_terracotta"], bevel=0.016, parent=hg)
    # Han vermilion colonnade pillars + glowing lattice doors on all 4 faces
    for px in (-0.42, -0.15, 0.15, 0.42):
        cyl_obj(f"HM_Col1F_{px:.2f}", (px, cy - 0.39, 1.26), 0.028, 0.76, M["han_crimson"], vertices=10, parent=hg)
        cyl_obj(f"HM_Col1B_{px:.2f}", (px, cy + 0.39, 1.26), 0.028, 0.76, M["han_crimson"], vertices=10, parent=hg)
    for tag, loc, dims in (
        ("F", (0.0, cy - 0.375, 1.24), (0.48, 0.03, 0.46)),
        ("B", (0.0, cy + 0.375, 1.24), (0.48, 0.03, 0.46)),
        ("R", ( 0.435, cy, 1.24), (0.03, 0.40, 0.46)),
        ("L", (-0.435, cy, 1.24), (0.03, 0.40, 0.46)),
    ):
        box_obj(f"HM_H1Win_{tag}", loc, dims, M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("HM_Hall1_Dougong", (0.0, cy, 1.66), (0.98, 0.86, 0.08), M["han_timber"], bevel=0.010, parent=hg)
    # Lower Sweeping Eave Skirt (重檐下檐)
    build_han_hip_roof(
        "HM_LowerEave", (0.0, cy), 1.68, 1.26, 1.12, 0.56, 0.32,
        M["han_slate_tile"], M["han_grey_brick"], M["han_gold"], hg,
    )

    # Upper Watchtower Pavilion Story (z = 1.94..2.56)
    box_obj("HM_Hall2_Balc", (0.0, cy, 1.98), (0.76, 0.66, 0.08), M["han_crimson"], bevel=0.010, parent=hg)
    box_obj("HM_Hall2_Core", (0.0, cy, 2.26), (0.64, 0.54, 0.52), M["han_terracotta"], bevel=0.014, parent=hg)
    for tag, loc, dims in (
        ("F", (0.0, cy - 0.275, 2.26), (0.38, 0.025, 0.32)),
        ("B", (0.0, cy + 0.275, 2.26), (0.38, 0.025, 0.32)),
        ("R", ( 0.325, cy, 2.26), (0.025, 0.32, 0.32)),
        ("L", (-0.325, cy, 2.26), (0.025, 0.32, 0.32)),
    ):
        box_obj(f"HM_H2Win_{tag}", loc, dims, M["window_lit_soft"], bevel=0.004, parent=hg)
    box_obj("HM_Hall2_Dougong", (0.0, cy, 2.54), (0.74, 0.64, 0.075), M["han_timber"], bevel=0.010, parent=hg)
    # Subtle golden Han eave uplight trim for night elegance
    box_obj("HM_Eave_LED", (0.0, cy - 0.33, 2.50), (0.64, 0.018, 0.022), M["cbd_led_gold"], bevel=0.003, parent=hg)

    # Grand Upper Sweeping Han Hip Roof (重檐主顶, peak z ≈ 3.16!)
    build_han_hip_roof(
        "HM_UpperRoof", (0.0, cy), 2.56, 1.06, 0.94, 0.44, 0.44,
        M["han_slate_tile"], M["han_grey_brick"], M["cbd_led_gold"], hg,
    )
    # Central Han bronze-gold roof ridge pearl ornament (宝珠)
    cyl_obj("HM_RoofFinial_Base", (0.0, cy, 3.05), 0.045, 0.08, M["han_gold"], vertices=12, parent=hg)
    sphere_obj("HM_RoofFinial_Orb", (0.0, cy, 3.14), 0.042, M["cbd_led_gold"], subdivisions=2, parent=hg)

    return hg


# ---------------------------------------------------------------------------
# Hero Street Building: Huilongwo Han-Style Brick Tavern (徐州地锅鸡把子肉老铺)
# ---------------------------------------------------------------------------
def build_huilongwo_tavern(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.06 -> front y = -0.75, back y = +0.31
    # All awnings, benches & lanterns strictly inside y >= -1.08 (curb at y = -1.18)!
    tg = make_empty("Hero_Huilongwo_Tavern", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.06
    H_g, H_u = 0.78, 0.88

    # 1. Ground Floor: Grey-Brick & Carved Timber Han-Flavored Earth-Pot Chicken Tavern
    box_obj("HL_Ground_Core", (0.0, 0.10, H_g / 2.0), (W - 0.12, D - 0.24, H_g), M["han_grey_brick"], bevel=0.018, parent=tg)
    # Warm glowing kitchen showcase & carved timber doorway
    box_obj("HL_Kitchen_WinL", (-0.52, -0.29, 0.40), (0.66, 0.045, 0.52), M["shop_interior"], bevel=0.008, parent=tg)
    box_obj("HL_Kitchen_WinR", ( 0.52, -0.29, 0.40), (0.66, 0.045, 0.52), M["podium_glass"], bevel=0.008, parent=tg)
    # Decorative Han timber lattice cross-bars over glowing kitchen windows
    for wx in (-0.52, 0.52):
        box_obj(f"HL_MullV_{wx:.2f}", (wx, -0.315, 0.40), (0.024, 0.016, 0.52), M["han_timber"], bevel=0.003, parent=tg)
        box_obj(f"HL_MullH_{wx:.2f}", (wx, -0.315, 0.44), (0.66, 0.016, 0.022), M["han_timber"], bevel=0.003, parent=tg)
    box_obj("HL_Door_Frame", (0.0, -0.30, 0.36), (0.32, 0.045, 0.62), M["han_crimson"], bevel=0.008, parent=tg)
    box_obj("HL_Door_Glow",  (0.0, -0.315, 0.40), (0.22, 0.025, 0.46), M["shop_interior"], bevel=0.004, parent=tg)

    # 4 Carved Timber & Stone-Base Corner Arcade Pillars
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        box_obj(f"HL_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), (0.12, 0.12, H_g), M["han_timber"], bevel=0.012, parent=tg)
        box_obj(f"HL_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.08), (0.17, 0.17, 0.16), M["han_light_stone"], bevel=0.010, parent=tg)

    # Sloped Han-Tile Front Rain-Eave Awning (outer edge y_local = -0.71 -> y_world = -0.93 >= -1.12!)
    box_obj("HL_Front_Eave", (0.0, -D / 2.0 - 0.07, H_g - 0.06), (W + 0.08, 0.28, 0.052), M["han_slate_tile"], bevel=0.010, rotation=(math.radians(20), 0, 0), parent=tg)
    box_obj("HL_Eave_Trim",  (0.0, -D / 2.0 - 0.19, H_g - 0.11), (W + 0.08, 0.030, 0.034), M["han_crimson"], bevel=0.006, parent=tg)

    # Outdoor Wooden Tables, Benches & Steaming Xuzhou Earth-Pot Chicken (地锅鸡 + 贴饼子)!
    # Strictly at y_local = -0.68 -> y_world = -0.90 >= -1.12 (clear of Ped_2 & curb!)
    for idx, tx in enumerate((-0.62, 0.44)):
        ty = -D / 2.0 - 0.15
        box_obj(f"HL_TableTop_{idx}", (tx, ty, 0.195), (0.24, 0.16, 0.028), M["han_timber"], bevel=0.006, parent=tg)
        for lx in (-0.09, 0.09):
            box_obj(f"HL_TableLeg_{idx}_{lx:.2f}", (tx + lx, ty, 0.095), (0.026, 0.13, 0.18), M["han_timber"], bevel=0.004, parent=tg)
        # Terracotta Earth-Pot (地锅) with golden flatbread crescents (贴饼子) around the rim!
        cyl_obj(f"HL_EarthPot_{idx}", (tx, ty, 0.228), 0.058, 0.044, M["pot_clay"], vertices=14, radius2=0.066, parent=tg)
        for bi in range(4):
            ang = bi * math.pi * 0.5 + 0.4
            sphere_obj(f"HL_Flatbread_{idx}_{bi}", (tx + math.cos(ang) * 0.054, ty + math.sin(ang) * 0.054, 0.248), (0.024, 0.016, 0.010), M["bread_gold"], subdivisions=1, parent=tg)
        # Rustic Han Wooden Benches flanking each table
        for dx in (-0.165, 0.165):
            box_obj(f"HL_BenchSeat_{idx}_{dx:.2f}", (tx + dx, ty, 0.115), (0.065, 0.18, 0.024), M["han_timber"], bevel=0.005, parent=tg)
            box_obj(f"HL_BenchLeg_{idx}_{dx:.2f}",  (tx + dx, ty, 0.055), (0.045, 0.14, 0.105), M["han_timber"], bevel=0.004, parent=tg)

    # 2. Upper Floor: Huilongwo Grey-Brick Facade with Han Carved Timber Gallery!
    z_u = H_g + H_u / 2.0
    box_obj("HL_Upper_Core", (0.0, 0.05, z_u), (W, D - 0.10, H_u), M["han_grey_brick"], bevel=0.020, parent=tg)
    box_obj("HL_Belt_Course", (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.06, 0.065), M["han_light_stone"], bevel=0.012, parent=tg)
    box_obj("HL_Terracotta_Frieze", (0.0, -D / 2.0 - 0.005, H_g + H_u - 0.06), (W + 0.04, 0.04, 0.075), M["han_terracotta"], bevel=0.008, parent=tg)

    # 3 Upper Han-Lattice Glowing Windows + Carved Timber Balcony Balustrade
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"HL_UWinFrame_{bi}", (bx, -D / 2.0 + 0.04, z_u + 0.04), (0.46, 0.04, 0.50), M["han_timber"], bevel=0.008, parent=tg)
        box_obj(f"HL_UWinGlass_{bi}", (bx, -D / 2.0 + 0.025, z_u + 0.04), (0.38, 0.022, 0.40), wmat, bevel=0.004, parent=tg)
        box_obj(f"HL_UWinMullV_{bi}", (bx, -D / 2.0 + 0.015, z_u + 0.04), (0.020, 0.014, 0.40), M["han_timber"], bevel=0.002, parent=tg)
        box_obj(f"HL_UWinMullH_{bi}", (bx, -D / 2.0 + 0.015, z_u + 0.04), (0.38, 0.014, 0.020), M["han_timber"], bevel=0.002, parent=tg)
        # Carved wooden veranda balustrade rail
        box_obj(f"HL_BalcTop_{bi}", (bx, -D / 2.0 - 0.02, H_g + 0.25), (0.52, 0.032, 0.032), M["han_crimson"], bevel=0.006, parent=tg)
        for ri in range(5):
            rx = bx - 0.20 + ri * 0.10
            cyl_obj(f"HL_BalcBar_{bi}_{ri}", (rx, -D / 2.0 - 0.02, H_g + 0.14), 0.010, 0.20, M["han_timber"], vertices=6, parent=tg)

    # Right Side Elevation (facing Road B): Glowing Lattice Window & Brick Relief
    box_obj("HL_SideWin_Frame", (W / 2.0 + 0.010, 0.04, z_u + 0.04), (0.036, 0.44, 0.46), M["han_timber"], bevel=0.008, parent=tg)
    box_obj("HL_SideWin_Glass", (W / 2.0 + 0.020, 0.04, z_u + 0.04), (0.022, 0.34, 0.36), M["window_lit_warm"], bevel=0.004, parent=tg)
    box_obj("HL_SideWin_G",     (W / 2.0 - 0.04, 0.10, 0.40), (0.04, 0.40, 0.44), M["podium_glass"], bevel=0.008, parent=tg)

    # 3. Traditional Huilongwo Pitched Grey-Tile Roof with Stepped Gable Parapets (硬山/马头墙)
    z_r = H_g + H_u
    box_obj("HL_Roof_Front", (0.0, -0.28, z_r + 0.17), (W + 0.18, 0.68, 0.068), M["han_slate_tile"], bevel=0.012, rotation=(math.radians(24), 0, 0), parent=tg)
    box_obj("HL_Roof_Back",  (0.0,  0.28, z_r + 0.17), (W + 0.18, 0.68, 0.068), M["han_slate_tile"], bevel=0.012, rotation=(math.radians(-24), 0, 0), parent=tg)
    # Recessed triangular-stepped attic core tucked cleanly beneath the sloped tile planes!
    box_obj("HL_Roof_CoreL", (0.0,  0.00, z_r + 0.07), (W - 0.06, D - 0.26, 0.14), M["han_grey_brick"], bevel=0.008, parent=tg)
    box_obj("HL_Roof_CoreU", (0.0,  0.00, z_r + 0.19), (W - 0.06, 0.44, 0.14), M["han_grey_brick"], bevel=0.008, parent=tg)
    box_obj("HL_Roof_Ridge", (0.0,  0.00, z_r + 0.32), (W + 0.20, 0.085, 0.078), M["han_light_stone"], bevel=0.012, parent=tg)
    for side in (-1.0, 1.0):
        # Stepped grey-brick gable end walls + gold Han tile ornaments
        box_obj(f"HL_GableEndL_{side:.0f}", (side * (W / 2.0 + 0.01), 0.0, z_r + 0.10), (0.085, D + 0.04, 0.20), M["han_grey_brick"], bevel=0.010, parent=tg)
        box_obj(f"HL_GableEndU_{side:.0f}", (side * (W / 2.0 + 0.01), 0.0, z_r + 0.24), (0.085, 0.56, 0.18), M["han_grey_brick"], bevel=0.010, parent=tg)
        box_obj(f"HL_GableCap_{side:.0f}",  (side * (W / 2.0 + 0.01), 0.0, z_r + 0.36), (0.11, 0.36, 0.055), M["han_slate_tile"], bevel=0.008, parent=tg)
        box_obj(f"HL_RidgeTip_{side:.0f}",  (side * (W / 2.0 + 0.09), 0.0, z_r + 0.38), (0.06, 0.07, 0.09), M["han_gold"], bevel=0.008, parent=tg)
    # Rustic kitchen brick chimney on roof back slope
    box_obj("HL_Chimney", (-0.58, 0.22, z_r + 0.30), (0.18, 0.18, 0.32), M["han_grey_brick"], bevel=0.010, parent=tg)
    box_obj("HL_ChimneyCap", (-0.58, 0.22, z_r + 0.47), (0.23, 0.23, 0.05), M["han_slate_tile"], bevel=0.008, parent=tg)

    # 4. Crisp Chinese Signboards (ALL via sign_box — non-mirrored!)
    # (a) Main Fascia: 地锅鸡
    sign_box("Sign_XZ_Main", (0.0, -D / 2.0 - 0.06, H_g + 0.05), (1.16, 0.07, 0.33), M["xz_main_sign"], M["han_gold"], face_axis="y", parent=tg)
    # (b) Left Projecting Vertical: 把子肉
    sign_box("Sign_XZ_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.44), (0.27, 0.08, 0.70), M["xz_vert_sign"], M["han_timber"], face_axis="y", parent=tg)
    for bz in (H_g + 0.24, H_g + 0.64):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=tg)
    # (c) Right Side Street Plaque facing Road B: 彭城
    sign_box("Sign_XZ_Side", (W / 2.0 + 0.048, 0.12, H_g + 0.04), (0.07, 0.62, 0.26), M["xz_side_sign"], M["han_gold"], face_axis="x", parent=tg)

    # 5. Complete 360° Back Courtyard Elevation
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"HL_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=tg)
        box_obj(f"HL_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.36, 0.055, 0.034), M["han_light_stone"], bevel=0.006, parent=tg)
    box_obj("HL_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.042, 0.60), M["han_crimson"], bevel=0.008, parent=tg)
    box_obj("HL_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.030, 0.64), M["han_light_stone"], bevel=0.006, parent=tg)
    sign_box("Sign_XZ_Back", (0.28, D / 2.0 + 0.06, 0.80), (0.64, 0.065, 0.25), M["xz_back_sign"], M["han_gold"], face_axis="y", parent=tg)
    for idx, ax in enumerate((-0.68, 0.68)):
        box_obj(f"HL_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=tg)
        cyl_obj(f"HL_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=tg)

    # 6. Four Swaying Crimson Han Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.08!
    for i, lx in enumerate((-0.80, -0.27, 0.27, 0.80)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.08), parent=tg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["han_gold"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["han_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["han_gold"], vertices=10, parent=lg)

    return tg


# ---------------------------------------------------------------------------
# Xuzhou Street DNA: Han-Eave Shelter (LEFT), '彭轨' Totem, Vending & Ginkgo/Pine Trees
# ---------------------------------------------------------------------------
def build_xuzhou_street_features(root, M):
    fg = make_empty("Xuzhou_Street_Features", parent=root)

    # 1. Han-Eave Grey-Brick Bus Shelter on LEFT sidewalk (-2.25, -3.25) — clear of Greenbelt & Ped_0/Ped_1!
    shg = make_empty("Han_Bus_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.12, 0.48, 0.04), M["han_light_stone"], bevel=0.01, parent=shg)
    for px in (-0.48, 0.48):
        box_obj(f"Shelter_Pillar_{px:.2f}", (px, -0.16, 0.44), (0.075, 0.075, 0.84), M["han_grey_brick"], bevel=0.010, parent=shg)
        box_obj(f"Shelter_ColTrim_{px:.2f}", (px, -0.16, 0.82), (0.10, 0.10, 0.05), M["han_crimson"], bevel=0.008, parent=shg)
    # Han double-pitched slate-grey roof with upturned ridge tips
    box_obj("Shelter_RoofF", (0.0,  0.09, 0.90), (1.28, 0.34, 0.050), M["han_slate_tile"], bevel=0.012, rotation=(math.radians(17), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.13, 0.90), (1.28, 0.34, 0.050), M["han_slate_tile"], bevel=0.012, rotation=(math.radians(-17), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.02, 0.96), (1.32, 0.075, 0.058), M["han_crimson"], bevel=0.010, parent=shg)
    box_obj("Shelter_BackFrame",   (0.0, -0.18, 0.45), (0.90, 0.065, 0.56), M["han_grey_brick"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.142, 0.46), (0.80, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.218, 0.46), (0.80, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat",   (0.0,  0.04, 0.17), (0.78, 0.16, 0.036), M["han_timber"], bevel=0.008, parent=shg)
    for lx in (-0.28, 0.28):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.13, 0.15), M["han_grey_brick"], bevel=0.005, parent=shg)

    # 2. Xuzhou Metro Crimson Emblem Totem ('彭轨')
    mg = make_empty("Xuzhou_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metro_red"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.35, 0.08, 0.35), M["metro_logo"], M["han_gold"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["han_light_stone"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["metro_red"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Golden Autumn Ginkgo & Lush Pine Trees (徐州秋日银杏与云龙苍松)
    ginkgo_mats = [M["ginkgo_gold"], M["ginkgo_amber"], M["ginkgo_bright"]]
    pine_mats = [M["pine_deep"], M["pine_mid"]]
    build_tree_generic("Tree_XZ_Ginkgo_Left",  (-3.28, -0.18, 0.0), 0.96, M["tree_bark"], ginkgo_mats, M, fg, seed=5161, style="round")
    build_tree_generic("Tree_XZ_Ginkgo_Right", ( 3.46,  1.28, 0.0), 0.94, M["tree_bark"], ginkgo_mats, M, fg, seed=5162, style="round")
    build_tree_generic("Tree_XZ_Pine_Front",   ( 3.44, -3.32, 0.0), 0.86, M["tree_bark"], pine_mats,   M, fg, seed=5163, style="pine")
    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_xuzhou_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_xuzhou_textures()
    M = create_xuzhou_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=516, bush_accent_mat=M["ginkgo_gold"])
    build_suning_plaza_tower(root, M)
    build_han_ximatai_watchtower(root, M)
    build_huilongwo_tavern(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["metro_red"],
        portal_accent_mat=M["metro_red"],
        flower_mats=[M["ginkgo_gold"], M["han_crimson"], M["ginkgo_bright"]],
        seed=517,
    )
    build_xuzhou_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["han_slate_tile"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Xuzhou Vehicles:
    #   - Jade-Green & Yellow Xuzhou Taxi (徐州绿黄出租车)
    #   - Blue-White Huaihai Shuttle (淮海蓝白巴士)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["taxi_jade"],    M["taxi_yellow"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["shuttle_blue"], M["car_white"],   M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.22, 2.05, 6.20), loc2=(1.60, 2.55, 4.70))

    setup_studio_and_export(
        root,
        city_slug="xuzhou",
        opts=opts,
        sky_top="#78b2e8",
        sky_mid="#d2e6f7",
        sky_bot="#f4eee2",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_xuzhou_diorama()
