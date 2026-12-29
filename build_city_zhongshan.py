"""Zhongshan (中山) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Zhongshan Lihe International Financial Twin Towers (中山利和国际双子塔) — sleek soaring
                champagne-silver & sapphire glass twin skyscrapers (Main Tower z = 5.45 + Companion Tower z = 4.55)
                linked by a luminous skybridge, crowned with curved wing fins, rooftop circular helipad & cyan/gold
                LED vertical ribs
  - Back-Right: Fufeng Wen Pagoda on Yandun Hill (阜峰文塔·烟墩山) — iconic Ming-dynasty 7-story hexagonal
                white-and-terracotta hilltop literary pagoda (z = 0..3.35, y_max <= 2.40) rising on a lush green
                Yandun Hill terraced park with stone steps & golden chrysanthemum beds
  - Front-Ctr:  Sunwen West Road Pastel Nanyang Qilou & Shiqi Pigeon House (孙文西路南洋粉彩骑楼·石岐乳鸽) —
                unmistakable pastel rose-pink, Nanyang mint & butter-yellow carved stucco qilou with miniature
                pediment clock crest, arched veranda, warm glowing dining hall, outdoor roast-pigeon tables
                (y >= -1.12), CoreText Chinese signs (石岐乳鸽 / 孙文西路 / 香山 / 脆肉鲩), 360° back facade
                & 4 swaying crimson silk lanterns
  - Elevated:   Zhongshan-Shenzhen corridor sapphire-and-gold elevated rail train + chrysanthemum-gold planters
  - Street:     Crimson '香山' metro totem, pastel Nanyang-arch shelter on RIGHT sidewalk (3.44, 1.08),
                blooming Chrysanthemum-Gold & Tropical Banyan trees, bright mint-green & yellow Zhongshan taxi
                (Anim_Car_Taxi) + pastel-pink Nanyang street shuttle (Anim_Car_KeiVan)

Outputs:
  models/zhongshan.blend, models/zhongshan.glb, models/zhongshan_preview.png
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
# Procedural Textures & Native CoreText Zhongshan Signage
# ---------------------------------------------------------------------------
def make_nanyang_clock_image(name="Tex_ZS_Nanyang_Clock"):
    """Crisp miniature Sunwen West Road Nanyang pediment clock crest (10:10 hands)."""
    w, h = 256, 256
    img = np.zeros((h, w, 4), dtype=np.float32)
    img[..., :3] = (0.94, 0.88, 0.78)
    img[..., 3] = 1.0
    draw_circle(img, 0.50, 0.50, 0.48, (0.82, 0.62, 0.24))
    draw_circle(img, 0.50, 0.50, 0.42, (0.99, 0.98, 0.94))
    dark = (0.14, 0.16, 0.22)
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        draw_circle(img, 0.50 + math.cos(ang) * 0.32, 0.50 + math.sin(ang) * 0.32, 0.036 if k % 3 == 0 else 0.020, dark)
    yy, xx = np.mgrid[0:h, 0:w]
    nx, ny = xx / float(w), yy / float(h)

    def seg(x0, y0, x1, y1, hw):
        vx, vy = x1 - x0, y1 - y0
        t = np.clip(((nx - x0) * vx + (ny - y0) * vy) / max(vx * vx + vy * vy, 1e-6), 0.0, 1.0)
        dist = np.sqrt((nx - (x0 + t * vx)) ** 2 + (ny - (y0 + t * vy)) ** 2) - hw
        a = np.clip(0.5 - dist * w * 0.85, 0.0, 1.0)
        for c in range(3):
            img[..., c] = img[..., c] * (1.0 - a) + dark[c] * a

    seg(0.50, 0.50, 0.33, 0.62, 0.026)
    seg(0.50, 0.50, 0.74, 0.63, 0.018)
    draw_circle(img, 0.50, 0.50, 0.044, (0.82, 0.62, 0.24))
    return numpy_to_blender_image(name, img)


def generate_zhongshan_textures():
    textures = generate_common_textures(seed=760, sidewalk_tint=(0.83, 0.81, 0.78))
    textures["zs_clock"] = make_nanyang_clock_image("Tex_ZS_Nanyang_Clock")

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 石岐乳鸽
    textures["zs_main_sign"] = make_cjk_sign_image(
        "Tex_ZS_Main_Sign",
        "石岐乳鸽",
        bg_hex="#9c1932",
        fg_hex="#ffe892",
        border_hex="#f2b838",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 孙文西路
    textures["zs_vert_sign"] = make_cjk_sign_image(
        "Tex_ZS_Vert_Sign",
        "孙文西路",
        bg_hex="#156e62",
        fg_hex="#fff4d2",
        border_hex="#7be3cb",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    # 3. Side Street Plaque facing Road B (Mat_Neon_Pink): 香山
    textures["zs_side_sign"] = make_cjk_sign_image(
        "Tex_ZS_Side_Sign",
        "香山",
        bg_hex="#c43b68",
        fg_hex="#fff2c8",
        border_hex="#ffa2c2",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Cyan): 脆肉鲩
    textures["zs_back_sign"] = make_cjk_sign_image(
        "Tex_ZS_Back_Sign",
        "脆肉鲩",
        bg_hex="#143c6b",
        fg_hex="#fff0ba",
        border_hex="#46d8f2",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Zhongshan Crimson '香山' Metro Emblem Totem (Mat_Metro_Logo): 香山
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_ZS_Metro",
        "香山",
        bg_hex="#c82342",
        fg_hex="#ffffff",
        border_hex="#ffe4ec",
    )
    return textures


def create_zhongshan_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c68550", soil_dark_hex="#5d4c43", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Replace contract glass materials cleanly (remove base copies first so Blender never adds '.001'!)
    for old_k in ("pa_glass", "bamboo_glass"):
        if old_k in M and M[old_k] is not None:
            bpy.data.materials.remove(M[old_k])

    # Sleek sapphire curtain glass for Lihe Twin Towers & aquamarine skybridge glass
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#1f578c"),
        roughness=0.12,
        metallic=0.28,
        specular=0.86,
        coat=0.60,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#2976a6"),
        roughness=0.14,
        metallic=0.24,
        specular=0.82,
        coat=0.56,
    )

    M.update({
        # Lihe International Twin Towers Champagne-Silver & Helipad
        "zs_champagne": make_mat("Mat_ZS_Champagne", hex_col("#e4d8c4"), roughness=0.26, metallic=0.56, specular=0.72),
        "zs_champagne_dark": make_mat("Mat_ZS_Champagne_Dark", hex_col("#a6967c"), roughness=0.34, metallic=0.52),
        "zs_helipad": make_mat("Mat_ZS_Helipad", hex_col("#3a4452"), roughness=0.62, specular=0.22),
        "zs_gold": make_mat("Mat_ZS_Gold", hex_col("#f0b836"), roughness=0.24, metallic=0.70, specular=0.78),

        # Fufeng Wen Pagoda & Yandun Hill Palette
        "zs_pagoda_white": make_mat("Mat_ZS_Pagoda_White", hex_col("#f5f0e4"), roughness=0.58, specular=0.20),
        "zs_pagoda_terra": make_mat("Mat_ZS_Pagoda_Terra", hex_col("#c24c38"), roughness=0.58, specular=0.22),
        "zs_hill_green": make_mat("Mat_ZS_Hill_Green", hex_col("#3a8e42"), roughness=0.74, specular=0.14),
        "zs_hill_bright": make_mat("Mat_ZS_Hill_Bright", hex_col("#56ad4c"), roughness=0.72, specular=0.14),

        # Sunwen West Road Pastel Nanyang Qilou Palette (Rose Pink, Mint, Butter Yellow & Cream Stucco!)
        "zs_nanyang_pink": make_mat("Mat_ZS_Nanyang_Pink", hex_col("#f098b0"), roughness=0.52, specular=0.22),
        "zs_nanyang_mint": make_mat("Mat_ZS_Nanyang_Mint", hex_col("#88d4be"), roughness=0.52, specular=0.22),
        "zs_nanyang_yellow": make_mat("Mat_ZS_Nanyang_Yellow", hex_col("#f6dc82"), roughness=0.54, specular=0.20),
        "zs_nanyang_cream": make_mat("Mat_ZS_Nanyang_Cream", hex_col("#fbf5e8"), roughness=0.54, specular=0.22),
        "zs_nanyang_teal": make_mat("Mat_ZS_Nanyang_Teal", hex_col("#1b786c"), roughness=0.42, coat=0.24),
        "zs_nanyang_rose": make_mat("Mat_ZS_Nanyang_Rose", hex_col("#d9537e"), roughness=0.44, coat=0.22),
        "zs_pigeon_roast": make_mat("Mat_ZS_Pigeon_Roast", hex_col("#b8581e"), roughness=0.34, coat=0.42),
        "zs_clock_face": make_mat(
            "Mat_ZS_Clock_Face",
            hex_col("#faf6e8"),
            roughness=0.24,
            emission_strength=1.7 if night_mode else 0.16,
            image=textures["zs_clock"],
            image_emission=True,
        ),

        # Signage (exact WebGL emissive contract names!)
        "zs_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#9c1932"), roughness=0.24, emission_strength=em_sign, image=textures["zs_main_sign"], image_emission=True),
        "zs_vert_sign": make_mat("Mat_PA_Sign", hex_col("#156e62"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["zs_vert_sign"], image_emission=True),
        "zs_side_sign": make_mat("Mat_Neon_Pink", hex_col("#c43b68"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["zs_side_sign"], image_emission=True),
        "zs_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#143c6b"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["zs_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#c82342"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Zhongshan-Shenzhen Corridor Rail & Local Vehicles
        "zs_rail_sapphire": make_mat("Mat_ZS_Rail_Sapphire", hex_col("#1d5fb8"), roughness=0.24, metallic=0.22, coat=0.48),
        "zs_taxi_mint": make_mat("Mat_ZS_Taxi_Mint", hex_col("#24c298"), roughness=0.22, coat=0.58),
        "zs_taxi_yellow": make_mat("Mat_ZS_Taxi_Yellow", hex_col("#f5c428"), roughness=0.24, coat=0.52),
        "zs_shuttle_pink": make_mat("Mat_ZS_Shuttle_Pink", hex_col("#f088a8"), roughness=0.24, coat=0.52),

        # Chrysanthemum-Gold & Banyan Foliage (中山菊城)
        "chrys_gold": make_mat("Mat_ZS_Chrys_Gold", hex_col("#f5be24"), roughness=0.46),
        "chrys_amber": make_mat("Mat_ZS_Chrys_Amber", hex_col("#ff9624"), roughness=0.48),
        "banyan_deep": make_mat("Mat_ZS_Banyan_Deep", hex_col("#246e34"), roughness=0.64),
    })
    return M


# ---------------------------------------------------------------------------
# Sculpted Hexagonal Upturned Eave Roof Helper (Ming Literary Pagoda!)
# ---------------------------------------------------------------------------
def build_hex_eave_roof(name, z_base, r_outer, r_inner, roof_h, upturn, mat, parent):
    """Build a crisp 6-sided Ming-dynasty hexagonal terracotta pagoda roof with upturned corners."""
    bm = bmesh.new()
    sides = 6
    profiles = [
        (r_outer, upturn),
        (r_outer * 0.85, 0.00),
        (r_outer * 0.60, roof_h * 0.56),
        (r_inner, roof_h),
    ]
    rings = []
    for rad, dz in profiles:
        ring = []
        for k in range(sides):
            ang = (k / float(sides)) * 2.0 * math.pi + math.pi / 6.0
            ring.append(bm.verts.new((math.cos(ang) * rad, math.sin(ang) * rad, z_base + dz)))
        rings.append(ring)

    bot_ring = []
    for k in range(sides):
        ang = (k / float(sides)) * 2.0 * math.pi + math.pi / 6.0
        bot_ring.append(bm.verts.new((math.cos(ang) * (r_outer * 0.93), math.sin(ang) * (r_outer * 0.93), z_base - 0.04)))

    bm.verts.ensure_lookup_table()
    for ri in range(len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        for k in range(sides):
            kn = (k + 1) % sides
            bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
    for k in range(sides):
        kn = (k + 1) % sides
        bm.faces.new([bot_ring[k], bot_ring[kn], rings[0][kn], rings[0][k]])
    bm.faces.new(list(reversed(bot_ring)))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


# ---------------------------------------------------------------------------
# Landmark #1: Zhongshan Lihe International Financial Twin Towers (中山利和双子塔)
# ---------------------------------------------------------------------------
def build_lihe_twin_towers(root, M):
    # Centered at (-2.38, 1.06, 0.0), footprint 1.78 x 1.66 -> y_max = 1.89 <= 2.42, z_max = 5.45
    lg = make_empty("Landmark_Lihe_Twin_Towers", location=(-2.38, 1.06, 0.0), parent=root)

    # 1. Grand Champagne-Stone & Glass Financial Plaza Podium (z = 0..0.68)
    box_obj("LH_Plinth_Base",  (0.0, 0.0, 0.08), (1.78, 1.66, 0.16), M["zs_champagne_dark"], bevel=0.022, parent=lg)
    box_obj("LH_Podium_Main",  (0.0, 0.0, 0.38), (1.64, 1.52, 0.48), M["zs_champagne"], bevel=0.026, parent=lg)
    box_obj("LH_Podium_Cap",   (0.0, 0.0, 0.65), (1.70, 1.58, 0.08), M["pa_steel"], bevel=0.016, parent=lg)
    # Glowing Atrium Facades on all 4 sides of podium
    for tag, loc, dims in (
        ("F", (0.0, -0.768, 0.38), (1.24, 0.032, 0.34)),
        ("B", (0.0,  0.768, 0.38), (1.24, 0.032, 0.34)),
        ("R", ( 0.828, 0.0, 0.38), (0.032, 1.12, 0.34)),
        ("L", (-0.828, 0.0, 0.38), (0.032, 1.12, 0.34)),
    ):
        box_obj(f"LH_PodGl_{tag}", loc, dims, M["podium_glass"], bevel=0.006, parent=lg)
    # Golden podium plaza canopy overhang facing hero camera
    box_obj("LH_Canopy_F", (0.0, -0.84, 0.46), (0.88, 0.18, 0.042), M["zs_gold"], bevel=0.008, parent=lg)

    rng = random.Random(7601)

    # Helper to build one sleek chamfered Lihe Financial Tower with curved wing crowns!
    def build_lihe_tower_shaft(tname, tx, ty, z_top, w, d, is_main=True):
        tg = make_empty(tname, location=(tx, ty, 0.0), parent=lg)
        z0 = 0.68
        h_shaft = z_top - z0 - 0.56
        # Chamfered sapphire-glass main tower core (Mat_PA_Glass)
        box_obj(f"{tname}_Core", (0.0, 0.0, z0 + h_shaft * 0.5), (w, d, h_shaft), M["pa_glass"], bevel=0.065, segments=2, parent=tg)

        # Champagne-silver vertical structural corner pilasters & central metallic fin
        hx, hy = w * 0.46, d * 0.46
        for cx in (-hx, hx):
            for cy in (-hy, hy):
                box_obj(f"{tname}_Pil_{cx:.2f}_{cy:.2f}", (cx, cy, z0 + h_shaft * 0.5), (0.075, 0.075, h_shaft + 0.04), M["zs_champagne"], bevel=0.012, parent=tg)

        # Horizontal champagne-silver mechanical sky-lobby belt bands
        for frac in (0.30, 0.62, 0.94):
            zb = z0 + h_shaft * frac
            box_obj(f"{tname}_Belt_{frac:.2f}", (0.0, 0.0, zb), (w + 0.045, d + 0.045, 0.055), M["zs_champagne"], bevel=0.010, parent=tg)

        # Glowing warm & soft office window strips across all 4 facades
        z_w = z0 + 0.22
        ri = 0
        while z_w < z0 + h_shaft - 0.14:
            for seg_i, offs in enumerate((-0.14, 0.14)):
                if rng.random() < 0.66:
                    wmat = M["window_lit_warm"] if (ri + seg_i) % 2 == 0 else M["window_lit_soft"]
                    box_obj(f"{tname}_WinF_{ri}_{seg_i}", (offs, -d / 2.0 - 0.005, z_w), (0.18, 0.012, 0.058), wmat, bevel=0.002, parent=tg)
                    box_obj(f"{tname}_WinB_{ri}_{seg_i}", (offs,  d / 2.0 + 0.005, z_w), (0.18, 0.012, 0.058), wmat, bevel=0.002, parent=tg)
                    box_obj(f"{tname}_WinR_{ri}_{seg_i}", ( w / 2.0 + 0.005, offs, z_w), (0.012, 0.18, 0.058), wmat, bevel=0.002, parent=tg)
                    box_obj(f"{tname}_WinL_{ri}_{seg_i}", (-w / 2.0 - 0.005, offs, z_w), (0.012, 0.18, 0.058), wmat, bevel=0.002, parent=tg)
            z_w += 0.23
            ri += 1

        # Vertical Cyan & Gold LED Facade Spine Ribs (unmistakable Zhongshan night skyline glow!)
        led_specs = [
            ("F", (0.0, -d / 2.0 - 0.018), M["cbd_led_cyan"] if is_main else M["cbd_led_gold"]),
            ("R", ( w / 2.0 + 0.018, 0.0), M["cbd_led_gold"] if is_main else M["cbd_led_cyan"]),
            ("B", (0.0,  d / 2.0 + 0.018), M["cbd_led_cyan"]),
            ("L", (-w / 2.0 - 0.018, 0.0), M["cbd_led_magenta"]),
        ]
        for ltag, (lx, ly), lmat in led_specs:
            tube_curve(f"{tname}_LED_{ltag}", [(lx, ly, z0 + 0.08), (lx, ly, z0 + h_shaft + 0.34)], 0.015, lmat, parent=tg, bevel_res=2)

        # Signature Sweeping Curved Champagne-Silver Crown Wings (双翼弧顶) + Rooftop Helipad!
        z_roof = z0 + h_shaft
        box_obj(f"{tname}_CrownBase", (0.0, 0.0, z_roof + 0.06), (w * 0.92, d * 0.92, 0.12), M["zs_champagne"], bevel=0.018, parent=tg)
        # Sculpted twin sweeping curved wing fins flanking the crown
        for ws, wtag in ((-1.0, "L"), (1.0, "R")):
            wing_pts = [
                (ws * (w * 0.45), -d * 0.32, z_roof - 0.05),
                (ws * (w * 0.49), -d * 0.16, z_roof + 0.22),
                (ws * (w * 0.44),  d * 0.12, z_roof + 0.44),
                (ws * (w * 0.30),  d * 0.36, z_roof + 0.50),
            ]
            tube_curve(f"{tname}_Wing_{wtag}", wing_pts, 0.036, M["zs_champagne"], parent=tg, bevel_res=3)
            # Glowing crown wing accent strip
            tube_curve(f"{tname}_WingLED_{wtag}", [(p[0] * 1.03, p[1], p[2] + 0.025) for p in wing_pts], 0.014, M["bamboo_crown"], parent=tg, bevel_res=2)

        if is_main:
            # Circular Rooftop Helipad ('H') + Slender Crown Spire reaching z = 5.45!
            cyl_obj(f"{tname}_HelipadDisc", (0.0, 0.0, z_roof + 0.15), 0.25, 0.045, M["zs_helipad"], vertices=22, parent=tg)
            cyl_obj(f"{tname}_HelipadRing", (0.0, 0.0, z_roof + 0.178), 0.21, 0.012, M["cbd_led_gold"], vertices=22, parent=tg)
            # Crisp 'H' marking on helipad
            box_obj(f"{tname}_H_BarL", (-0.065, 0.0, z_roof + 0.184), (0.026, 0.16, 0.008), M["road_paint"], bevel=0.002, parent=tg)
            box_obj(f"{tname}_H_BarR", ( 0.065, 0.0, z_roof + 0.184), (0.026, 0.16, 0.008), M["road_paint"], bevel=0.002, parent=tg)
            box_obj(f"{tname}_H_BarM", ( 0.000, 0.0, z_roof + 0.184), (0.140, 0.026, 0.008), M["road_paint"], bevel=0.002, parent=tg)
            # Sleek crown mast rising cleanly behind the helipad to z = 5.46!
            cyl_obj(f"{tname}_Spire", (0.0, 0.18, z_roof + 0.42), 0.022, 0.56, M["zs_champagne"], vertices=10, radius2=0.007, parent=tg)
            sphere_obj(f"{tname}_Beacon", (0.0, 0.18, z_roof + 0.72), 0.030, M["bamboo_crown"], subdivisions=2, parent=tg)
        else:
            cyl_obj(f"{tname}_CapGlass", (0.0, 0.0, z_roof + 0.22), 0.18, 0.22, M["bamboo_glass"], vertices=16, radius2=0.14, parent=tg)
            cyl_obj(f"{tname}_Spire", (0.0, 0.0, z_roof + 0.46), 0.018, 0.28, M["cbd_led_gold"], vertices=10, radius2=0.006, parent=tg)

    # West Main Tower (z ≈ 5.46) & East Companion Tower (z ≈ 4.52) placed cleanly along screen left-right axis
    # so BOTH twin towers & their glowing skybridge stand side-by-side with clear sky separation!
    build_lihe_tower_shaft("LH_Main_Tower", -0.36, -0.26, 5.30, w=0.66, d=0.64, is_main=True)
    build_lihe_tower_shaft("LH_Twin_Tower",  0.38,  0.26, 4.46, w=0.58, d=0.56, is_main=False)

    # Iconic Luminous Skybridge linking the Twin Towers at z = 2.68 (Mat_Bamboo_Glass + Gold/Cyan LED!)
    sb = make_empty("LH_Skybridge", location=(0.01, 0.0, 2.68), parent=lg)
    sb.rotation_euler = (0.0, 0.0, math.radians(35.0))
    box_obj("LH_Skybridge_Glass", (0.0, 0.0, 0.0), (0.64, 0.26, 0.22), M["bamboo_glass"], bevel=0.016, parent=sb)
    box_obj("LH_Skybridge_Top",   (0.0, 0.0,  0.12), (0.66, 0.29, 0.038), M["zs_champagne"], bevel=0.008, parent=sb)
    box_obj("LH_Skybridge_Bot",   (0.0, 0.0, -0.12), (0.66, 0.29, 0.038), M["zs_champagne"], bevel=0.008, parent=sb)
    box_obj("LH_Skybridge_LED",   (0.0, -0.145, 0.0), (0.60, 0.018, 0.030), M["cbd_led_gold"], bevel=0.003, parent=sb)

    return lg


# ---------------------------------------------------------------------------
# Landmark #2: Fufeng Wen Pagoda on Yandun Hill (阜峰文塔, z = 0..3.36, y_max <= 2.40)
# ---------------------------------------------------------------------------
def build_fufeng_wen_pagoda(root, M):
    # Centered at (0.26, 1.48, 0.0), base 1.48 x 1.42 -> y_max = 2.19 <= 2.45 (strict viaduct clearance!)
    fg = make_empty("Landmark_Fufeng_Wen_Pagoda", location=(0.26, 1.48, 0.0), parent=root)

    # 1. Lush Green Yandun Hill (烟墩山) Terraced Parkland Plinth & Stone Steps
    box_obj("FF_Park_Curb",  (0.0, 0.0, 0.055), (1.48, 1.42, 0.11), M["zs_nanyang_cream"], bevel=0.018, parent=fg)
    box_obj("FF_Park_Lawn",  (0.0, 0.0, 0.095), (1.38, 1.32, 0.05), M["zs_hill_green"], bevel=0.008, parent=fg)
    cyl_obj("FF_Hill_Tier1", (0.0, 0.02, 0.24), 0.62, 0.26, M["zs_hill_green"], vertices=14, radius2=0.52, bevel=0.020, parent=fg)
    cyl_obj("FF_Hill_Tier2", (0.0, 0.02, 0.44), 0.50, 0.18, M["zs_hill_bright"], vertices=14, radius2=0.42, bevel=0.016, parent=fg)

    # Carved stone hill staircase leading up to the pagoda from hero front (-Y)
    for si in range(4):
        box_obj(f"FF_Step_{si}", (0.0, -0.44 - si * 0.06, 0.44 - si * 0.09), (0.28, 0.08, 0.08), M["zs_pagoda_white"], bevel=0.006, parent=fg)

    # Lush hill greenery & Xiangshan golden chrysanthemum clusters around the base!
    for ci, (cx, cy, cz, cr, cmat) in enumerate((
        (-0.48, -0.44, 0.24, 0.15, M["banyan_deep"]),
        ( 0.48, -0.42, 0.24, 0.15, M["foliage_light"]),
        (-0.52,  0.34, 0.26, 0.16, M["zs_hill_bright"]),
        ( 0.50,  0.38, 0.25, 0.15, M["banyan_deep"]),
        (-0.30, -0.54, 0.18, 0.10, M["chrys_gold"]),
        ( 0.30, -0.54, 0.18, 0.10, M["chrys_amber"]),
    )):
        sphere_obj(f"FF_Bush_{ci}", (cx, cy, cz), (cr * 1.15, cr * 1.05, cr * 0.80), cmat, subdivisions=2, parent=fg)

    # White-stone hexagonal pagoda base terrace
    cyl_obj("FF_Hex_Plinth", (0.0, 0.02, 0.56), 0.44, 0.12, M["zs_pagoda_white"], vertices=6, bevel=0.012, parent=fg)

    # 2. Iconic Ming-Dynasty 7-Story Hexagonal White-and-Terracotta Literary Pagoda (z = 0.62 .. 3.36!)
    z_cur = 0.62
    for story in range(7):
        frac = story / 6.0
        r_body = 0.36 - 0.14 * frac
        h_story = 0.35 - 0.06 * frac
        r_eave = r_body + 0.15 - 0.04 * frac

        # Crisp white-limewashed hexagonal Ming masonry walls
        cyl_obj(f"FF_Body_{story}", (0.0, 0.02, z_cur + h_story * 0.5), r_body, h_story, M["zs_pagoda_white"], vertices=6, radius2=r_body * 0.97, parent=fg)
        # Terracotta horizontal trim band beneath the eaves
        cyl_obj(f"FF_Band_{story}", (0.0, 0.02, z_cur + h_story * 0.86), r_body * 1.02, 0.036, M["zs_pagoda_terra"], vertices=6, parent=fg)

        # Warm glowing arched literary windows on 3 alternating hexagonal faces
        for wi in range(3):
            ang = wi * (2.0 * math.pi / 3.0) + (math.pi / 3.0 if story % 2 == 1 else 0.0)
            wx = math.cos(ang) * (r_body * 0.86)
            wy = 0.02 + math.sin(ang) * (r_body * 0.86)
            wmat = M["window_lit_warm"] if (story + wi) % 2 == 0 else M["window_lit_soft"]
            box_obj(
                f"FF_Win_{story}_{wi}",
                (wx, wy, z_cur + h_story * 0.44),
                (0.030, r_body * 0.34, h_story * 0.46),
                wmat,
                bevel=0.004,
                rotation=(0.0, 0.0, ang),
                parent=fg,
            )

        # Distinctive warm terracotta hexagonal upturned roof!
        roof_h = 0.115 - 0.015 * frac
        roof = build_hex_eave_roof(
            f"FF_Roof_{story}",
            z_cur + h_story - 0.01,
            r_eave,
            r_body * 0.84,
            roof_h,
            upturn=0.036 - 0.006 * frac,
            mat=M["zs_pagoda_terra"],
            parent=fg,
        )
        roof.location = (0.0, 0.02, 0.0)
        # Delicate golden LED ring under alternate eaves
        if story % 2 == 0:
            cyl_obj(f"FF_LED_{story}", (0.0, 0.02, z_cur + h_story - 0.025), r_eave * 0.86, 0.014, M["cbd_led_gold"], vertices=6, parent=fg)

        z_cur += h_story + roof_h * 0.32

    # Top hexagonal terracotta cap + gilded literary-brush spire reaching z = 3.36!
    top_roof = build_hex_eave_roof("FF_TopRoof", z_cur - 0.02, 0.25, 0.03, 0.22, 0.028, M["zs_pagoda_terra"], fg)
    top_roof.location = (0.0, 0.02, 0.0)
    z_sp = z_cur + 0.20
    sphere_obj("FF_Spire_Lotus", (0.0, 0.02, z_sp + 0.06), 0.048, M["zs_gold"], subdivisions=2, parent=fg)
    cyl_obj("FF_Spire_Tip", (0.0, 0.02, z_sp + 0.20), 0.018, 0.22, M["cbd_led_gold"], vertices=10, radius2=0.005, parent=fg)
    sphere_obj("FF_Spire_Orb", (0.0, 0.02, z_sp + 0.32), 0.024, M["cbd_led_gold"], subdivisions=2, parent=fg)

    return fg


# ---------------------------------------------------------------------------
# Hero Street Building: Sunwen West Road Pastel Nanyang Qilou (孙文西路粉彩骑楼)
# ---------------------------------------------------------------------------
def build_sunwen_nanyang_qilou(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.10, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # All awnings, tables, stools & lanterns strictly inside y >= -1.12 (road curb at y = -1.18)!
    qg = make_empty("Hero_Sunwen_Nanyang_Qilou", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.10, 1.08
    H_g, H_u = 0.78, 0.94

    # 1. Ground Floor: Recessed Shiqi Roast Pigeon Arcade & Warm Glowing Dining Hall
    box_obj("SW_Ground_Core", (0.0, 0.12, H_g / 2.0), (W - 0.14, D - 0.28, H_g), M["zs_nanyang_cream"], bevel=0.018, parent=qg)
    box_obj("SW_Shop_WinL",  (-0.52, -0.27, 0.42), (0.64, 0.045, 0.50), M["shop_interior"], bevel=0.008, parent=qg)
    box_obj("SW_Shop_WinR",  ( 0.52, -0.27, 0.42), (0.64, 0.045, 0.50), M["podium_glass"], bevel=0.008, parent=qg)
    box_obj("SW_Shop_Door",  ( 0.00, -0.28, 0.36), (0.30, 0.045, 0.62), M["zs_nanyang_teal"], bevel=0.008, parent=qg)
    box_obj("SW_Shop_DoorGl",( 0.00, -0.295, 0.40), (0.22, 0.025, 0.44), M["shop_interior"], bevel=0.004, parent=qg)

    # 4 Classical Nanyang Arched Veranda Pillars (creamy white stucco + pastel rose bases)
    for idx, px in enumerate((-0.95, -0.32, 0.32, 0.95)):
        box_obj(f"SW_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["zs_nanyang_cream"], bevel=0.014, parent=qg)
        box_obj(f"SW_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.09), (0.18, 0.18, 0.18), M["zs_nanyang_pink"], bevel=0.012, parent=qg)
    # Nanyang arched lintel brackets & carved keystones
    for ai, (ax, am) in enumerate(((-0.635, M["zs_nanyang_yellow"]), (0.0, M["zs_nanyang_pink"]), (0.635, M["zs_nanyang_mint"]))):
        box_obj(f"SW_ArchBeam_{ai}", (ax, -D / 2.0 + 0.08, H_g - 0.07), (0.50, 0.12, 0.11), am, bevel=0.014, parent=qg)
        box_obj(f"SW_ArchKey_{ai}",  (ax, -D / 2.0 + 0.02, H_g - 0.05), (0.10, 0.04, 0.09), M["zs_nanyang_cream"], bevel=0.006, parent=qg)

    # Pastel Rose-Pink & Cream Striped Nanyang Awning (outer edge y_local = -0.73 -> y_world = -0.95 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["zs_nanyang_rose"] if si % 2 == 0 else M["zs_nanyang_cream"]
        box_obj(f"SW_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.09), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=qg)

    # Outdoor Nanyang Bistro Tables + Golden Roast Shiqi Pigeon Platters (y_world = -0.89, clear of curb & Ped_2!)
    for idx, tx in enumerate((-0.64, 0.40)):
        ty = -D / 2.0 - 0.13  # y_world = -0.89
        cyl_obj(f"SW_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["zs_nanyang_cream"], vertices=16, parent=qg)
        cyl_obj(f"SW_TableLeg_{idx}", (tx, ty, 0.098), 0.020, 0.18, M["zs_nanyang_teal"], vertices=10, parent=qg)
        # Signature golden crispy Shiqi roast pigeon platter + teacup
        cyl_obj(f"SW_Plate_{idx}", (tx - 0.022, ty, 0.214), 0.048, 0.014, M["zs_nanyang_cream"], vertices=14, parent=qg)
        sphere_obj(f"SW_Pigeon_{idx}", (tx - 0.022, ty, 0.232), (0.036, 0.026, 0.022), M["zs_pigeon_roast"], subdivisions=2, parent=qg)
        cyl_obj(f"SW_Tea_{idx}", (tx + 0.044, ty - 0.012, 0.228), 0.018, 0.036, M["zs_nanyang_mint"], vertices=10, parent=qg)
        for dx, smat in ((-0.130, M["zs_nanyang_pink"]), (0.130, M["zs_nanyang_mint"])):
            cyl_obj(f"SW_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=qg)

    # 2. Upper Floor: Iconic 3-Bay Pastel Nanyang Color-Blocked Stucco Facade!
    #    Left Bay = Butter Yellow | Center Hero Bay = Pastel Rose Pink | Right Bay = Nanyang Mint!
    z_u = H_g + H_u / 2.0
    box_obj("SW_Upper_Left",   (-0.70, 0.04, z_u), (0.70, D - 0.08, H_u), M["zs_nanyang_yellow"], bevel=0.020, parent=qg)
    box_obj("SW_Upper_Center", ( 0.00, 0.04, z_u), (0.72, D - 0.06, H_u), M["zs_nanyang_pink"],   bevel=0.020, parent=qg)
    box_obj("SW_Upper_Right",  ( 0.70, 0.04, z_u), (0.70, D - 0.08, H_u), M["zs_nanyang_mint"],   bevel=0.020, parent=qg)
    # Creamy white carved stucco horizontal belt mouldings & vertical classical pilasters
    box_obj("SW_Mid_Slab",    (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.075), M["zs_nanyang_cream"], bevel=0.015, parent=qg)
    box_obj("SW_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.025), (W + 0.12, D + 0.12, 0.085), M["zs_nanyang_cream"], bevel=0.016, parent=qg)
    for px in (-1.01, -0.35, 0.35, 1.01):
        box_obj(f"SW_Pilaster_{px:.2f}", (px, -D / 2.0 + 0.01, z_u), (0.085, 0.065, H_u), M["zs_nanyang_cream"], bevel=0.010, parent=qg)

    # Three Nanyang arched veranda windows with teal louvered shutters & cream balustrades!
    for bi, bx in enumerate((-0.68, 0.0, 0.68)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"SW_WinFrame_{bi}", (bx, -D / 2.0 + 0.015, z_u + 0.07), (0.36, 0.042, 0.50), M["zs_nanyang_cream"], bevel=0.008, parent=qg)
        box_obj(f"SW_WinGlass_{bi}", (bx, -D / 2.0 + 0.002, z_u + 0.07), (0.28, 0.025, 0.40), wmat, bevel=0.004, parent=qg)
        for sx in (-0.21, 0.21):
            box_obj(f"SW_Shutter_{bi}_{sx:.2f}", (bx + sx, -D / 2.0 + 0.010, z_u + 0.07), (0.075, 0.028, 0.46), M["zs_nanyang_teal"], bevel=0.005, parent=qg)
        # Carved Nanyang cream balustrade below each window
        box_obj(f"SW_Balc_{bi}", (bx, -D / 2.0 - 0.02, z_u - 0.25), (0.44, 0.055, 0.12), M["zs_nanyang_cream"], bevel=0.008, parent=qg)

    # Right Side Elevation (facing Road B — Mint Nanyang Wall): Arched window + ground showcase
    box_obj("SW_SideWin_U", (W / 2.0 + 0.008, 0.06, z_u + 0.06), (0.036, 0.44, 0.48), M["zs_nanyang_cream"], bevel=0.008, parent=qg)
    box_obj("SW_SideGl_U",  (W / 2.0 + 0.018, 0.06, z_u + 0.06), (0.022, 0.34, 0.38), M["window_lit_warm"], bevel=0.004, parent=qg)
    box_obj("SW_SideWin_G", (W / 2.0 - 0.05, 0.12, 0.42), (0.04, 0.44, 0.44), M["podium_glass"], bevel=0.008, parent=qg)

    # 3. Unmistakable Sunwen West Road Baroque-Nanyang Scalloped Pediment & Miniature Clock Crest!
    z_r = H_g + H_u + 0.07
    # Flat terracotta-tiled rooftop parapet & pastel scalloped crest gables
    box_obj("SW_Roof_Deck", (0.0, 0.04, z_r + 0.04), (W - 0.08, D - 0.12, 0.08), M["zs_pagoda_terra"], bevel=0.014, parent=qg)
    box_obj("SW_Parapet_L", (-0.68, -D / 2.0 + 0.04, z_r + 0.12), (0.68, 0.10, 0.18), M["zs_nanyang_yellow"], bevel=0.014, parent=qg)
    box_obj("SW_Parapet_R", ( 0.68, -D / 2.0 + 0.04, z_r + 0.12), (0.68, 0.10, 0.18), M["zs_nanyang_mint"],   bevel=0.014, parent=qg)
    box_obj("SW_Parapet_B", ( 0.00,  D / 2.0 - 0.04, z_r + 0.10), (W, 0.10, 0.16), M["zs_nanyang_cream"], bevel=0.014, parent=qg)

    # Center Hero Baroque-Nanyang Pink & Cream Pediment with Miniature Working Clock Crest!
    box_obj("SW_Ped_Base", (0.0, -D / 2.0 + 0.04, z_r + 0.18), (0.84, 0.13, 0.28), M["zs_nanyang_pink"], bevel=0.016, parent=qg)
    box_obj("SW_Ped_Mid",  (0.0, -D / 2.0 + 0.04, z_r + 0.34), (0.58, 0.14, 0.16), M["zs_nanyang_cream"], bevel=0.016, parent=qg)
    cyl_obj("SW_Ped_Arch", (0.0, -D / 2.0 + 0.04, z_r + 0.44), 0.19, 0.14, M["zs_nanyang_pink"], vertices=20, rotation=(math.radians(90), 0, 0), parent=qg)
    # Miniature Illuminated Round Sunwen Clock Crest cleanly protruding in front of pediment (zero clipping!)
    clk_y = -D / 2.0 - 0.042
    clk_z = z_r + 0.26
    cyl_obj("SW_Clk_Bezel", (0.0, clk_y, clk_z), 0.125, 0.036, M["zs_gold"], vertices=24, rotation=(math.radians(90), 0, 0), parent=qg)
    bm_clk = bmesh.new()
    segs_c = 24
    c_verts = [
        bm_clk.verts.new((math.cos(k / segs_c * 2.0 * math.pi) * 0.105, clk_y - 0.022, clk_z + math.sin(k / segs_c * 2.0 * math.pi) * 0.105))
        for k in range(segs_c)
    ]
    bm_clk.verts.ensure_lookup_table()
    f_clk = bm_clk.faces.new(c_verts)
    uv_c = bm_clk.loops.layers.uv.new("UVMap")
    for k, loop in enumerate(f_clk.loops):
        ang = (k / segs_c) * 2.0 * math.pi
        loop[uv_c].uv = (0.5 + 0.5 * math.cos(ang), 0.5 + 0.5 * math.sin(ang))
    f_clk.normal_update()
    if f_clk.normal.y > 0:
        bmesh.ops.reverse_faces(bm_clk, faces=[f_clk])
    create_mesh_object("SW_Clk_Face", bm_clk, M["zs_clock_face"], parent=qg, smooth=False)
    # Decorative cream urn finials atop pediment corners
    for ux in (-0.98, -0.38, 0.38, 0.98):
        sphere_obj(f"SW_Urn_{ux:.2f}", (ux, -D / 2.0 + 0.04, z_r + 0.26), 0.046, M["zs_nanyang_cream"], subdivisions=2, parent=qg)

    # 4. Crisp Native CoreText Zhongshan Signboards (ALL via sign_box — zero mirroring!)
    # (a) Main Fascia: 石岐乳鸽
    sign_box("Sign_ZS_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.18, 0.07, 0.34), M["zs_main_sign"], M["zs_gold"], face_axis="y", parent=qg)
    # (b) Left Projecting Vertical: 孙文西路
    sign_box("Sign_ZS_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.46), (0.28, 0.08, 0.74), M["zs_vert_sign"], M["zs_nanyang_cream"], face_axis="y", parent=qg)
    for bz in (H_g + 0.24, H_g + 0.68):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=qg)
    # (c) Side Street Plaque facing Road B: 香山
    sign_box("Sign_ZS_Side", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.58, 0.26), M["zs_side_sign"], M["zs_gold"], face_axis="x", parent=qg)

    # 5. Complete 360° Back Facade Detail (Windows, Teal Door, AC Units & 脆肉鲩 Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"SW_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.05), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=qg)
        box_obj(f"SW_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.36, 0.06, 0.036), M["zs_nanyang_cream"], bevel=0.006, parent=qg)
    box_obj("SW_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["zs_nanyang_teal"], bevel=0.008, parent=qg)
    box_obj("SW_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["zs_nanyang_cream"], bevel=0.006, parent=qg)
    sign_box("Sign_ZS_Back", (0.28, D / 2.0 + 0.06, 0.82), (0.60, 0.065, 0.24), M["zs_back_sign"], M["zs_nanyang_cream"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"SW_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"SW_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. Four Swaying Crimson Silk Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.068, 0.068, 0.086), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["zs_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["zs_gold"], vertices=10, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Zhongshan Street DNA: Pastel Nanyang-Arch RIGHT Shelter, '香山' Totem & Chrysanthemum Trees
# ---------------------------------------------------------------------------
def build_zhongshan_street_features(root, M):
    fg = make_empty("Zhongshan_Street_Features", parent=root)

    # 1. Pastel Nanyang-Arch Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    #    (WebGL contract: shelterSide = "right")
    shg = make_empty("ZS_Nanyang_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["zs_nanyang_cream"], bevel=0.010, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.030, 0.86, M["zs_nanyang_cream"], vertices=12, parent=shg)
    # Pastel pink & cream Nanyang-arch canopy with scalloped crest!
    box_obj("Shelter_Canopy",    (0.0, -0.01, 0.89), (1.42, 0.60, 0.060), M["zs_nanyang_pink"], bevel=0.016, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_Trim",      (0.0,  0.26, 0.88), (1.44, 0.06, 0.068), M["zs_nanyang_cream"], bevel=0.010, parent=shg)
    cyl_obj("Shelter_ArchCrest", (0.0,  0.26, 0.94), 0.16, 0.065, M["zs_nanyang_yellow"], vertices=16, rotation=(math.radians(90), 0, 0), parent=shg)
    # Illuminated Transit Map Box facing Road B
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["zs_nanyang_rose"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat",   (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["zs_nanyang_mint"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Zhongshan Crimson '香山' Metro Emblem Totem at (-2.12, -0.94)
    mg = make_empty("ZS_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["zs_nanyang_cream"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["zs_nanyang_rose"], face_axis="y", parent=mg)

    # 3. Zhongshan Almond-Cookie & Tea Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["zs_nanyang_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["zs_nanyang_rose"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blooming Chrysanthemum-Gold & Tropical Banyan Trees (中山菊城) — clear of pedestrians & shelter!
    banyan_mats = [M["banyan_deep"], M["foliage_green"], M["foliage_light"]]
    build_tree_generic("Tree_Banyan_Boulevard",  (-2.55, -3.35, 0.0), 0.96, M["tree_bark"], banyan_mats, M, fg, bloom_mat=M["chrys_gold"],  seed=7601, style="round")
    build_tree_generic("Tree_Banyan_WestPlaza",  (-3.36, -0.18, 0.0), 0.94, M["tree_bark"], banyan_mats, M, fg, bloom_mat=M["chrys_amber"], seed=7602, style="round")
    build_tree_generic("Tree_Banyan_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], banyan_mats, M, fg, bloom_mat=M["chrys_gold"],  seed=7603, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_zhongshan_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_zhongshan_textures()
    M = create_zhongshan_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=760, bush_accent_mat=M["chrys_gold"])
    build_lihe_twin_towers(root, M)
    build_fufeng_wen_pagoda(root, M)
    build_sunwen_nanyang_qilou(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["zs_rail_sapphire"],
        portal_accent_mat=M["zs_gold"],
        flower_mats=[M["chrys_gold"], M["chrys_amber"], M["zs_nanyang_pink"]],
        seed=761,
    )
    build_zhongshan_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["zs_nanyang_teal"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Zhongshan Vehicles:
    #   - Bright Mint-Green & Yellow Zhongshan Taxi (中山薄荷绿黄出租车)
    #   - Pastel-Pink Nanyang Street Shuttle (孙文西路粉彩观光小巴)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["zs_taxi_mint"],    M["zs_taxi_yellow"],  M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["zs_shuttle_pink"], M["zs_nanyang_cream"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.05, 5.98), loc2=(1.62, 2.50, 4.62))

    setup_studio_and_export(
        root,
        city_slug="zhongshan",
        opts=opts,
        sky_top="#76b2ea",
        sky_mid="#d2e6f8",
        sky_bot="#f7efe6",
        ortho_scale=13.6,
        target_z=1.82,
    )


if __name__ == "__main__":
    build_zhongshan_diorama()
