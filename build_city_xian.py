"""Xi'an (西安) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Giant Wild Goose Pagoda (西安大雁塔) — unmistakable iconic 7-tier square tapered Tang-dynasty
                warm-ochre brick pagoda (z = 0..5.30) with projecting corbeled brick bracket eaves on every
                tier, dark recessed arched doorway niches on all 4 faces, glowing golden night floodlight
                accents & sculpted bronze-gold lotus-stupa pinnacle
  - Back-Right: Xi'an Bell Tower (西安钟楼) — iconic Tang/Ming imperial triple-eave square emerald-green
                glazed-tile pavilion perched atop a grand carved grey-brick arched square terrace plinth with
                white marble balustrades & crimson lacquered columns
  - Front-Ctr:  Grand Tang Ever-Bright City Crimson-Gold Street Shop (大唐不夜城长安肉夹馍茶坊) — authentic
                Tang-dynasty vermilion columns, whitewashed walls, sweeping upturned charcoal-tile Dou-Gong
                eaves, warm golden lantern glow, street tables, 4 swaying imperial palace lanterns, crisp
                CoreText signs (大唐长安 / 肉夹馍 / 大雁塔 / 不夜城) & 360° back courtyard wall
  - Elevated:   Xi'an Metro (white + imperial Tang-crimson & gold stripe) + pomegranate-red & gold viaduct planters
  - Street:     Xi'an Classic Emerald-Green & Gold Taxi + Tang-Crimson shuttle, Xi'an Metro crimson-gold 'XA'
                totem, Tang-palace vermilion-eave bus shelter on LEFT sidewalk (-2.48, -3.32), Autumn Persimmon
                & Pomegranate Trees (西安市花石榴与火红柿子树 — deep jade canopy + fiery orange-red fruit/blossoms),
                Guanzhong warm loess-terracotta earth base

Outputs:
  models/xian.blend, models/xian.glb, models/xian_preview.png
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


def generate_xian_textures():
    textures = generate_common_textures(seed=5401, sidewalk_tint=(0.82, 0.80, 0.76))

    textures["xa_main_sign"] = make_cjk_sign_image(
        "Tex_XA_Main_Sign",
        "大唐长安",
        bg_hex="#7a1618",
        fg_hex="#ffe275",
        border_hex="#e8b83c",
        width=576,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["xa_vert_sign"] = make_cjk_sign_image(
        "Tex_XA_Vert_Sign",
        "肉夹馍",
        bg_hex="#9e241b",
        fg_hex="#fff2cf",
        border_hex="#f0c048",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    textures["xa_side_sign"] = make_cjk_sign_image(
        "Tex_XA_Side_Sign",
        "大雁塔",
        bg_hex="#5e371f",
        fg_hex="#ffe78c",
        border_hex="#e0ae48",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["xa_back_sign"] = make_cjk_sign_image(
        "Tex_XA_Back_Sign",
        "不夜城",
        bg_hex="#3d1736",
        fg_hex="#ffe47a",
        border_hex="#f07846",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_XA_Metro_Logo",
        "XA",
        bg_hex="#b81d26",
        fg_hex="#ffe37a",
        border_hex="#e8b83c",
    )
    return textures


def create_xian_materials(textures, night_mode=False):
    M = create_base_materials(
        textures,
        soil_mid_hex="#c4864c",
        soil_dark_hex="#694c38",
        night_mode=night_mode,
    )
    em_sign = 2.6 if night_mode else 0.18

    M.update({
        # Giant Wild Goose Pagoda Tang Warm-Ochre Brick Palette (大雁塔暖赭青砖!)
        "tang_ochre_brick": make_mat("Mat_XA_Ochre_Brick", hex_col("#c89b62"), roughness=0.74, specular=0.18),
        "tang_ochre_eave": make_mat("Mat_XA_Ochre_Eave", hex_col("#ab7c47"), roughness=0.72, specular=0.20),
        "tang_niche_dark": make_mat("Mat_XA_Niche_Dark", hex_col("#2d221c"), roughness=0.78),
        "tang_grey_brick": make_mat("Mat_XA_Grey_Brick", hex_col("#6c717a"), roughness=0.76),
        "tang_marble": make_mat("Mat_XA_Marble", hex_col("#eeeae2"), roughness=0.62),

        # Xi'an Bell Tower Imperial Emerald Glazed Tile + Tang Crimson-Gold Palette (西安钟楼翠绿琉璃瓦!)
        "bell_emerald_tile": make_mat("Mat_XA_Bell_Emerald", hex_col("#197a56"), roughness=0.28, metallic=0.14, coat=0.58),
        "tang_crimson": make_mat("Mat_XA_Tang_Crimson", hex_col("#b02022"), roughness=0.40),
        "tang_gold": make_mat("Mat_XA_Tang_Gold", hex_col("#eab83c"), roughness=0.26, metallic=0.74),
        "tang_white": make_mat("Mat_XA_Tang_White", hex_col("#f5efe2"), roughness=0.62),
        "tang_charcoal": make_mat("Mat_XA_Tang_Charcoal", hex_col("#333842"), roughness=0.52),
        "tang_wood": make_mat("Mat_XA_Tang_Wood", hex_col("#5e281d"), roughness=0.52),

        # Signs (WebGL contract names!)
        "xa_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#7a1618"), roughness=0.26, emission_strength=em_sign, image=textures["xa_main_sign"], image_emission=True),
        "xa_vert_sign": make_mat("Mat_PA_Sign", hex_col("#9e241b"), roughness=0.26, emission_strength=em_sign, image=textures["xa_vert_sign"], image_emission=True),
        "xa_side_sign": make_mat("Mat_Neon_Pink", hex_col("#5e371f"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["xa_side_sign"], image_emission=True),
        "xa_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#3d1736"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["xa_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#b81d26"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "metro_crimson": make_mat("Mat_XA_Metro_Crimson", hex_col("#b81d26"), roughness=0.24, metallic=0.20, coat=0.52),
        "taxi_emerald": make_mat("Mat_XA_Taxi_Emerald", hex_col("#198e52"), roughness=0.24, coat=0.56),
        "taxi_gold": make_mat("Mat_XA_Taxi_Gold", hex_col("#f0be36"), roughness=0.24, coat=0.52),

        # Autumn Persimmon & Pomegranate Trees (西安市花石榴与火红柿子树!)
        "jade_dark": make_mat("Mat_XA_Jade_Dark", hex_col("#246b38"), roughness=0.64),
        "jade_mid": make_mat("Mat_XA_Jade_Mid", hex_col("#3b8a46"), roughness=0.62),
        "persimmon_fire": make_mat("Mat_XA_Persimmon_Fire", hex_col("#f04b1a"), roughness=0.40),
        "pomegranate_red": make_mat("Mat_XA_Pomegranate_Red", hex_col("#e02624"), roughness=0.42),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Giant Wild Goose Pagoda (西安大雁塔!! — 7-Tier Square Tapered Tang Brick Pagoda)
# ---------------------------------------------------------------------------
def build_giant_wild_goose_pagoda(root, M):
    # Centered at (-2.34, 1.24), platform width 1.84 -> y_max = 1.24 + 0.92 = 2.16 <= 2.42!
    pg = make_empty("Landmark_Giant_Wild_Goose_Pagoda", location=(-2.34, 1.24, 0.0), parent=root)

    # 1. Grand Stepped Tang Grey-Stone Platform + Stone Steps & Balustrade (z = 0..0.46)
    box_obj("DY_Plat_Low", (0.0, 0.0, 0.14), (1.84, 1.84, 0.28), M["tang_grey_brick"], bevel=0.018, parent=pg)
    box_obj("DY_Plat_Top", (0.0, 0.0, 0.36), (1.64, 1.64, 0.18), M["tang_grey_brick"], bevel=0.015, parent=pg)
    box_obj("DY_Plat_Rim", (0.0, 0.0, 0.46), (1.70, 1.70, 0.045), M["tang_marble"], bevel=0.010, parent=pg)
    # Front stone stair approach facing -Y
    for si in range(4):
        box_obj(f"DY_Stair_{si}", (0.0, -0.86 - si * 0.06, 0.38 - si * 0.095), (0.44, 0.075, 0.09), M["tang_marble"], bevel=0.006, parent=pg)
    # Low stone corner bollards around top platform
    for sx in (-0.78, 0.78):
        for sy in (-0.78, 0.78):
            box_obj(f"DY_Bollard_{sx:.2f}_{sy:.2f}", (sx, sy, 0.54), (0.075, 0.075, 0.14), M["tang_marble"], bevel=0.008, parent=pg)

    # 2. Unmistakable 7-Tier Square Tapered Tang Warm-Ochre Brick Pagoda (z = 0.48 .. 4.78)!
    # Each tier has tapered square brick shaft, dark recessed arched doorway niches on all 4 faces,
    # multi-step corbeled brick bracket eaves (叠涩砖檐) & golden Tang floodlight uplights!
    tiers = [
        (0.48, 1.24, 1.18, 0.74),
        (1.22, 1.12, 1.06, 0.66),
        (1.88, 1.00, 0.94, 0.60),
        (2.48, 0.88, 0.83, 0.56),
        (3.04, 0.77, 0.72, 0.52),
        (3.56, 0.67, 0.62, 0.48),
        (4.04, 0.57, 0.52, 0.46),
    ]
    for ti, (z0, w_bot, w_top, h_t) in enumerate(tiers):
        # Tapered square brick shaft (true frustum mesh!)
        bm = bmesh.new()
        hb, ht = w_bot * 0.5, w_top * 0.5
        vb = [bm.verts.new((-hb, -hb, z0)), bm.verts.new((hb, -hb, z0)), bm.verts.new((hb, hb, z0)), bm.verts.new((-hb, hb, z0))]
        vt = [bm.verts.new((-ht, -ht, z0 + h_t)), bm.verts.new((ht, -ht, z0 + h_t)), bm.verts.new((ht, ht, z0 + h_t)), bm.verts.new((-ht, ht, z0 + h_t))]
        bm.verts.ensure_lookup_table()
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new([vb[k], vb[k2], vt[k2], vt[k]])
        bm.faces.new(list(reversed(vb)))
        bm.faces.new(vt)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        create_mesh_object(f"DY_TierShaft_{ti}", bm, M["tang_ochre_brick"], parent=pg, smooth=False)

        # Subtle Tang vertical brick pilaster strips on the 4 faces
        w_mid = (w_bot + w_top) * 0.5
        for side_i, ang_deg in enumerate((0, 90, 180, 270)):
            rad = math.radians(ang_deg)
            dx, dy = math.cos(rad), math.sin(rad)
            # Centered dark recessed arched doorway niche on all 4 faces!
            nw = max(0.11, w_mid * 0.19)
            nh = h_t * 0.46
            nz = z0 + nh * 0.5 + 0.04
            dist_face = w_mid * 0.502
            box_obj(
                f"DY_NicheDark_{ti}_{side_i}",
                (dx * dist_face, dy * dist_face, nz),
                (0.036, nw, nh),
                M["tang_niche_dark"],
                bevel=0.005,
                rotation=(0, 0, rad),
                parent=pg,
            )
            # Arched crown cap over doorway + warm glowing interior slit!
            cyl_obj(
                f"DY_NicheArch_{ti}_{side_i}",
                (dx * dist_face, dy * dist_face, nz + nh * 0.44),
                nw * 0.48,
                0.036,
                M["tang_niche_dark"],
                vertices=10,
                rotation=(0, math.radians(90), rad),
                parent=pg,
            )
            box_obj(
                f"DY_NicheGlow_{ti}_{side_i}",
                (dx * (dist_face + 0.012), dy * (dist_face + 0.012), nz - 0.01),
                (0.018, nw * 0.55, nh * 0.68),
                M["window_lit_warm"] if (ti + side_i) % 2 == 0 else M["window_lit_soft"],
                bevel=0.003,
                rotation=(0, 0, rad),
                parent=pg,
            )

        # Iconic Multi-Step Corbeled Tang Brick Bracket Eaves (叠涩挑檐) + Golden Night Floodlight Accent!
        z_e = z0 + h_t
        box_obj(f"DY_EaveStep1_{ti}", (0.0, 0.0, z_e - 0.05), (w_top + 0.12, w_top + 0.12, 0.042), M["tang_ochre_eave"], bevel=0.006, parent=pg)
        box_obj(f"DY_EaveLED_{ti}",   (0.0, 0.0, z_e - 0.085), (w_top + 0.09, w_top + 0.09, 0.022), M["cbd_led_gold"], bevel=0.004, parent=pg)
        box_obj(f"DY_EaveStep2_{ti}", (0.0, 0.0, z_e - 0.005), (w_top + 0.24, w_top + 0.24, 0.048), M["tang_ochre_eave"], bevel=0.008, parent=pg)
        box_obj(f"DY_EaveSlope_{ti}", (0.0, 0.0, z_e + 0.038), (w_top + 0.16, w_top + 0.16, 0.042), M["tang_ochre_brick"], bevel=0.008, parent=pg)

    # 3. Pyramidal Brick Cap & Sculpted Tang Lotus-Stupa Pinnacle (total z = 5.30!)
    z_top = 4.54
    bm = bmesh.new()
    wb, wt = 0.34, 0.10
    vb = [bm.verts.new((-wb, -wb, z_top)), bm.verts.new((wb, -wb, z_top)), bm.verts.new((wb, wb, z_top)), bm.verts.new((-wb, wb, z_top))]
    vt = [bm.verts.new((-wt, -wt, z_top + 0.34)), bm.verts.new((wt, -wt, z_top + 0.34)), bm.verts.new((wt, wt, z_top + 0.34)), bm.verts.new((-wt, wt, z_top + 0.34))]
    bm.verts.ensure_lookup_table()
    for k in range(4):
        k2 = (k + 1) % 4
        bm.faces.new([vb[k], vb[k2], vt[k2], vt[k]])
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("DY_Pyramid_Cap", bm, M["tang_ochre_eave"], parent=pg, smooth=False)

    # Sculpted Bronze-Gold Lotus-Stupa Finial (塔刹)
    cyl_obj("DY_Stupa_Lotus", (0.0, 0.0, z_top + 0.38), 0.13, 0.08, M["tang_gold"], vertices=14, radius2=0.09, parent=pg)
    sphere_obj("DY_Stupa_Bell", (0.0, 0.0, z_top + 0.50), (0.095, 0.095, 0.11), M["tang_gold"], subdivisions=2, parent=pg)
    cyl_obj("DY_Stupa_Spire", (0.0, 0.0, z_top + 0.66), 0.036, 0.22, M["cbd_led_gold"], vertices=12, radius2=0.012, parent=pg)
    sphere_obj("DY_Stupa_Pearl", (0.0, 0.0, z_top + 0.78), 0.036, M["bamboo_crown"], subdivisions=2, parent=pg)

    return pg


# ---------------------------------------------------------------------------
# Landmark #2: Xi'an Bell Tower (西安钟楼!! — Triple-Eave Emerald Glazed-Tile Pavilion)
# ---------------------------------------------------------------------------
def build_xian_bell_tower(root, M):
    # Centered at (0.24, 1.48), terrace width 1.44 -> y_max = 1.48 + 0.77 = 2.25 <= 2.42!
    bg = make_empty("Landmark_Xian_Bell_Tower", location=(0.24, 1.48, 0.0), parent=root)

    # 1. Grand Carved Grey-Brick Arched Square Terrace Plinth (z = 0..0.86)
    W_base = 1.44
    H_base = 0.84
    box_obj("BT_Terrace_Core", (0.0, 0.0, H_base * 0.5), (W_base, W_base, H_base), M["tang_grey_brick"], bevel=0.018, parent=bg)
    box_obj("BT_Terrace_Foot", (0.0, 0.0, 0.07), (W_base + 0.10, W_base + 0.10, 0.14), M["tang_grey_brick"], bevel=0.014, parent=bg)
    box_obj("BT_Terrace_Cornice", (0.0, 0.0, H_base + 0.02), (W_base + 0.08, W_base + 0.08, 0.065), M["tang_marble"], bevel=0.012, parent=bg)

    # 4 Iconic Recessed Central Arched Tunnel Vaults on all 4 faces!
    for si, ang_deg in enumerate((0, 90, 180, 270)):
        rad = math.radians(ang_deg)
        dx, dy = math.cos(rad), math.sin(rad)
        dist = W_base * 0.502
        # Dark recessed arched vault opening
        box_obj(f"BT_ArchRect_{si}", (dx * dist, dy * dist, 0.24), (0.045, 0.34, 0.42), M["tang_niche_dark"], bevel=0.006, rotation=(0, 0, rad), parent=bg)
        cyl_obj(f"BT_ArchTop_{si}",  (dx * dist, dy * dist, 0.44), 0.17, 0.045, M["tang_niche_dark"], vertices=14, rotation=(0, math.radians(90), rad), parent=bg)
        # Carved marble arch keyframe trim
        box_obj(f"BT_ArchGlow_{si}", (dx * (dist + 0.012), dy * (dist + 0.012), 0.24), (0.018, 0.18, 0.26), M["window_lit_soft"], bevel=0.004, rotation=(0, 0, rad), parent=bg)

    # White Marble Balustrades encircling the terrace top!
    for sx in (-0.70, -0.35, 0.0, 0.35, 0.70):
        for sy in (-0.70, 0.70):
            box_obj(f"BT_PostFB_{sx:.2f}_{sy:.2f}", (sx, sy, H_base + 0.11), (0.042, 0.042, 0.13), M["tang_marble"], bevel=0.005, parent=bg)
    for sy in (-0.35, 0.0, 0.35):
        for sx in (-0.70, 0.70):
            box_obj(f"BT_PostLR_{sx:.2f}_{sy:.2f}", (sx, sy, H_base + 0.11), (0.042, 0.042, 0.13), M["tang_marble"], bevel=0.005, parent=bg)
    box_obj("BT_RailF", (0.0, -0.70, H_base + 0.13), (1.42, 0.032, 0.036), M["tang_marble"], bevel=0.005, parent=bg)
    box_obj("BT_RailB", (0.0,  0.70, H_base + 0.13), (1.42, 0.032, 0.036), M["tang_marble"], bevel=0.005, parent=bg)
    box_obj("BT_RailL", (-0.70, 0.0, H_base + 0.13), (0.032, 1.42, 0.036), M["tang_marble"], bevel=0.005, parent=bg)
    box_obj("BT_RailR", ( 0.70, 0.0, H_base + 0.13), (0.032, 1.42, 0.036), M["tang_marble"], bevel=0.005, parent=bg)

    # 2. Triple-Eave Square Emerald-Green Glazed-Tile Imperial Pavilion (z = 0.86 .. 3.65!)
    tiers = [
        (0.86, 1.08, 0.62, 1.54),
        (1.48, 0.88, 0.56, 1.32),
        (2.04, 0.66, 0.44, 1.08),
    ]
    for ti, (z0, w_c, h_c, w_e) in enumerate(tiers):
        # Warm glowing golden wooden lattice interior core
        box_obj(f"BT_CoreGlow_{ti}", (0.0, 0.0, z0 + h_c * 0.5), (w_c * 0.82, w_c * 0.82, h_c), M["shop_interior"], bevel=0.012, parent=bg)
        # Crimson lacquered colonnade columns around all 4 sides
        n_c = 4 if ti == 0 else 3
        for ix in range(n_c):
            pos = -w_c * 0.46 + ix * (w_c * 0.92 / max(n_c - 1, 1))
            for sy in (-1.0, 1.0):
                cyl_obj(f"BT_ColFB_{ti}_{ix}_{sy:.0f}", (pos, sy * w_c * 0.46, z0 + h_c * 0.5), 0.028, h_c, M["tang_crimson"], vertices=10, parent=bg)
            if 0 < ix < n_c - 1:
                for sx in (-1.0, 1.0):
                    cyl_obj(f"BT_ColLR_{ti}_{ix}_{sx:.0f}", (sx * w_c * 0.46, pos, z0 + h_c * 0.5), 0.028, h_c, M["tang_crimson"], vertices=10, parent=bg)

        # Crimson Dou-Gong architrave + Golden Bell Tower night LED uplight band!
        box_obj(f"BT_Beam_{ti}", (0.0, 0.0, z0 + h_c - 0.04), (w_c * 1.04, w_c * 1.04, 0.08), M["tang_crimson"], bevel=0.008, parent=bg)
        box_obj(f"BT_GoldLED_{ti}", (0.0, 0.0, z0 + h_c - 0.085), (w_c * 1.06, w_c * 1.06, 0.032), M["cbd_led_gold"], bevel=0.005, parent=bg)

        # Sweeping Emerald-Green Glazed-Tile Square Eave Roof (琉璃绿瓦重檐!)
        z_e = z0 + h_c
        bm = bmesh.new()
        wb = w_e * 0.5
        wt = w_c * 0.45 if ti < 2 else 0.08
        roof_h = 0.22 if ti < 2 else 0.58
        vb = [bm.verts.new((-wb, -wb, z_e)), bm.verts.new((wb, -wb, z_e)), bm.verts.new((wb, wb, z_e)), bm.verts.new((-wb, wb, z_e))]
        vt = [bm.verts.new((-wt, -wt, z_e + roof_h)), bm.verts.new((wt, -wt, z_e + roof_h)), bm.verts.new((wt, wt, z_e + roof_h)), bm.verts.new((-wt, wt, z_e + roof_h))]
        bm.verts.ensure_lookup_table()
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new([vb[k], vb[k2], vt[k2], vt[k]])
        bm.faces.new(list(reversed(vb)))
        bm.faces.new(vt)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        create_mesh_object(f"BT_EmeraldEave_{ti}", bm, M["bell_emerald_tile"], parent=bg, smooth=False)

        # Sweeping upturned corner flying-eave tips cleanly embedded into the emerald roof corners!
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                box_obj(
                    f"BT_CornerTip_{ti}_{sx:.0f}_{sy:.0f}",
                    (sx * (wb - 0.025), sy * (wb - 0.025), z_e + 0.020),
                    (0.15, 0.15, 0.032),
                    M["tang_gold"],
                    bevel=0.007,
                    rotation=(math.radians(-sy * 18), math.radians(sx * 18), 0),
                    parent=bg,
                )

    # 3. Imperial Gilded Bronze Spire Finial (z ≈ 3.68!)
    z_fin = 3.06
    cyl_obj("BT_Finial_Base", (0.0, 0.0, z_fin + 0.08), 0.13, 0.12, M["tang_gold"], vertices=14, radius2=0.08, parent=bg)
    sphere_obj("BT_Finial_Orb", (0.0, 0.0, z_fin + 0.22), 0.085, M["tang_gold"], subdivisions=2, parent=bg)
    cyl_obj("BT_Finial_Spire", (0.0, 0.0, z_fin + 0.42), 0.034, 0.30, M["cbd_led_gold"], vertices=12, radius2=0.008, parent=bg)
    sphere_obj("BT_Finial_Tip", (0.0, 0.0, z_fin + 0.58), 0.038, M["bamboo_crown"], subdivisions=2, parent=bg)

    return bg


# ---------------------------------------------------------------------------
# Hero Street Building: Grand Tang Ever-Bright City Crimson-Gold Shop (大唐不夜城长安肉夹馍茶坊)
# ---------------------------------------------------------------------------
def build_datang_shop(root, M):
    qg = make_empty("Hero_Datang_Changan", location=(-0.34, -0.20, 0.0), parent=root)
    W, D = 2.12, 1.10
    H_g, H_u = 0.78, 0.80

    # 1. Ground Floor: Authentic Tang Vermilion Columns, Whitewashed Walls & Warm Golden Glow
    box_obj("DT_Ground_Core", (0.0, 0.10, H_g * 0.5), (W - 0.10, D - 0.22, H_g), M["tang_white"], bevel=0.018, parent=qg)
    box_obj("DT_Shop_Glow",   (0.0, -0.30, 0.39), (W - 0.34, 0.05, 0.54), M["shop_interior"], bevel=0.008, parent=qg)

    for px in (-0.96, -0.34, 0.34, 0.96):
        cyl_obj(f"DT_Col_{px:.2f}", (px, -D * 0.5 + 0.06, H_g * 0.5), 0.052, H_g, M["tang_crimson"], vertices=12, parent=qg)
        cyl_obj(f"DT_ColBase_{px:.2f}", (px, -D * 0.5 + 0.06, 0.055), 0.075, 0.11, M["tang_marble"], vertices=12, parent=qg)
        # Tang Dou-Gong bracket cap on every column!
        box_obj(f"DT_DouGong_{px:.2f}", (px, -D * 0.5 + 0.06, H_g - 0.06), (0.14, 0.16, 0.08), M["tang_gold"], bevel=0.008, parent=qg)
    box_obj("DT_Front_Beam", (0.0, -D * 0.5 + 0.06, H_g - 0.04), (W + 0.02, 0.12, 0.10), M["tang_crimson"], bevel=0.012, parent=qg)
    box_obj("DT_Awning", (0.0, -D * 0.5 - 0.08, H_g + 0.02), (W + 0.08, 0.28, 0.048), M["tang_charcoal"], bevel=0.012, rotation=(math.radians(18), 0, 0), parent=qg)

    # Carved crimson Tang doorway
    box_obj("DT_DoorFrame", (0.0, -0.32, 0.38), (0.58, 0.048, 0.56), M["tang_crimson"], bevel=0.008, parent=qg)
    for bar_x in (-0.15, 0.0, 0.15):
        box_obj(f"DT_DoorBar_{bar_x:.2f}", (bar_x, -0.335, 0.38), (0.020, 0.022, 0.50), M["tang_gold"], bevel=0.003, parent=qg)

    # Chang'an Street Tables with Roujiamo & Golden Tea strictly inside y >= -0.94!
    for idx, tx in enumerate((-0.64, 0.64)):
        cyl_obj(f"DT_TableTop_{idx}", (tx, -D * 0.5 - 0.14, 0.19), 0.095, 0.024, M["tang_wood"], vertices=14, parent=qg)
        cyl_obj(f"DT_TableLeg_{idx}", (tx, -D * 0.5 - 0.14, 0.095), 0.020, 0.18, M["tang_crimson"], vertices=10, parent=qg)
        # Cute golden baked roujiamo bun + bronze teapot!
        sphere_obj(f"DT_Roujiamo_{idx}", (tx - 0.03, -D * 0.5 - 0.14, 0.218), (0.036, 0.036, 0.022), M["tang_ochre_brick"], subdivisions=2, parent=qg)
        sphere_obj(f"DT_Teapot_{idx}",   (tx + 0.03, -D * 0.5 - 0.12, 0.222), 0.024, M["tang_gold"], subdivisions=2, parent=qg)
        for dx in (-0.12, 0.12):
            cyl_obj(f"DT_Stool_{idx}_{dx:.2f}", (tx + dx, -D * 0.5 - 0.14, 0.10), 0.038, 0.11, M["tang_crimson"], vertices=10, parent=qg)

    # 2. Second Floor: Tang Whitewashed Walls, Vermilion Timber Frame & Golden Lattice Windows
    z_u = H_g + H_u * 0.5
    box_obj("DT_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["tang_white"], bevel=0.018, parent=qg)
    box_obj("DT_Mid_Beam", (0.0, 0.0, H_g + 0.04), (W + 0.06, D + 0.06, 0.075), M["tang_crimson"], bevel=0.012, parent=qg)
    for px in (-1.02, -0.34, 0.34, 1.02):
        box_obj(f"DT_UpperCol_{px:.2f}", (px, -D * 0.5 - 0.01, z_u), (0.075, 0.05, H_u), M["tang_crimson"], bevel=0.008, parent=qg)

    for bi, bx in enumerate((-0.68, 0.0, 0.68)):
        box_obj(f"DT_WinFrame_{bi}", (bx, -D * 0.5 - 0.012, z_u + 0.02), (0.44, 0.042, 0.48), M["tang_crimson"], bevel=0.007, parent=qg)
        box_obj(f"DT_WinGlow_{bi}",  (bx, -D * 0.5 - 0.026, z_u + 0.02), (0.36, 0.022, 0.40), M["window_lit_warm"] if bi == 1 else M["window_lit_soft"], bevel=0.004, parent=qg)
        box_obj(f"DT_WinBarV_{bi}",  (bx, -D * 0.5 - 0.036, z_u + 0.02), (0.020, 0.018, 0.40), M["tang_crimson"], bevel=0.002, parent=qg)
        box_obj(f"DT_WinBarH_{bi}",  (bx, -D * 0.5 - 0.036, z_u + 0.02), (0.36, 0.018, 0.020), M["tang_crimson"], bevel=0.002, parent=qg)
        box_obj(f"DT_WinRail_{bi}",  (bx, -D * 0.5 - 0.044, z_u - 0.22), (0.46, 0.055, 0.042), M["tang_gold"], bevel=0.006, parent=qg)

    # Side-Right Wall facing Road B
    box_obj("DT_SideWinFrame", (W * 0.5 + 0.01, 0.06, z_u + 0.02), (0.042, 0.46, 0.46), M["tang_crimson"], bevel=0.007, parent=qg)
    box_obj("DT_SideWinGlow",  (W * 0.5 + 0.025, 0.06, z_u + 0.02), (0.022, 0.38, 0.38), M["window_lit_warm"], bevel=0.004, parent=qg)
    box_obj("DT_SideWinG",     (W * 0.5 - 0.02, 0.12, 0.38), (0.04, 0.42, 0.44), M["shop_interior"], bevel=0.006, parent=qg)

    # 3. Sweeping Upturned Tang Charcoal-Tile Dou-Gong Roof + Golden Chi-Wen Dragon-Tail Ridge!
    z_r = H_g + H_u
    # Row of golden-crimson Dou-Gong brackets supporting the wide Tang eaves
    for dx in (-0.96, -0.48, 0.0, 0.48, 0.96):
        box_obj(f"DT_EaveDG_F_{dx:.2f}", (dx, -D * 0.5 - 0.04, z_r - 0.01), (0.12, 0.12, 0.08), M["tang_crimson"], bevel=0.006, parent=qg)
        box_obj(f"DT_EaveDG_B_{dx:.2f}", (dx,  D * 0.5 + 0.04, z_r - 0.01), (0.12, 0.12, 0.08), M["tang_crimson"], bevel=0.006, parent=qg)
    # Golden roof uplight strip (大唐不夜城招牌金边亮化!)
    box_obj("DT_Roof_GoldLED", (0.0, -D * 0.5 - 0.02, z_r + 0.02), (W + 0.08, 0.04, 0.028), M["cbd_led_gold"], bevel=0.004, parent=qg)

    box_obj("DT_Roof_Front", (0.0, -0.34, z_r + 0.20), (W + 0.34, 0.78, 0.072), M["tang_charcoal"], bevel=0.016, rotation=(math.radians(24), 0, 0), parent=qg)
    box_obj("DT_Roof_Back",  (0.0,  0.34, z_r + 0.20), (W + 0.34, 0.78, 0.072), M["tang_charcoal"], bevel=0.016, rotation=(math.radians(-24), 0, 0), parent=qg)
    box_obj("DT_Roof_Ridge", (0.0,  0.00, z_r + 0.38), (W + 0.34, 0.12, 0.085), M["tang_gold"], bevel=0.014, parent=qg)
    # True triangular crimson gable end fills cleanly tucked beneath the pitched charcoal roof!
    for gx in (-W * 0.5 + 0.03, W * 0.5 - 0.03):
        bm_g = bmesh.new()
        th = 0.035
        h_d = D * 0.48
        pts_tri = [(-h_d, z_r + 0.01), (h_d, z_r + 0.01), (0.0, z_r + 0.34)]
        vl = [bm_g.verts.new((gx - th, y, z)) for (y, z) in pts_tri]
        vr = [bm_g.verts.new((gx + th, y, z)) for (y, z) in pts_tri]
        bm_g.verts.ensure_lookup_table()
        bm_g.faces.new(list(reversed(vl)))
        bm_g.faces.new(vr)
        for k in range(3):
            k2 = (k + 1) % 3
            bm_g.faces.new([vl[k], vl[k2], vr[k2], vr[k]])
        bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
        create_mesh_object(f"DT_Gable_{gx:.2f}", bm_g, M["tang_crimson"], parent=qg, smooth=False)
    # Golden Tang Chi-Wen ridge finials & sweeping upturned corner eaves cleanly embedded in roof corners!
    for sx in (-1.0, 1.0):
        box_obj(f"DT_ChiWen_{sx:.0f}", (sx * (W * 0.5 + 0.14), 0.0, z_r + 0.46), (0.10, 0.10, 0.15), M["tang_gold"], bevel=0.014, parent=qg)
        for sy in (-1.0, 1.0):
            box_obj(
                f"DT_EaveTip_{sx:.0f}_{sy:.0f}",
                (sx * (W * 0.5 + 0.08), sy * (D * 0.5 + 0.07), z_r + 0.05),
                (0.14, 0.14, 0.038),
                M["tang_gold"],
                bevel=0.008,
                rotation=(math.radians(-sy * 18), math.radians(sx * 18), 0),
                parent=qg,
            )

    # 4. Crisp CoreText Chinese Signs (sign_box!)
    sign_box("Sign_XA_Main", (0.0, -D * 0.5 - 0.10, H_g + 0.10), (1.30, 0.07, 0.34), M["xa_main_sign"], M["tang_gold"], face_axis="y", parent=qg)
    sign_box("Sign_XA_Vert", (-W * 0.5 - 0.20, -D * 0.5 + 0.02, H_g + 0.42), (0.28, 0.08, 0.70), M["xa_vert_sign"], M["tang_gold"], face_axis="y", parent=qg)
    for bz in (H_g + 0.22, H_g + 0.62):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W * 0.5 - 0.04, -D * 0.5 + 0.02, bz), (0.14, 0.036, 0.036), M["tang_crimson"], bevel=0.005, parent=qg)
    sign_box("Sign_XA_Side", (W * 0.5 + 0.05, 0.10, H_g + 0.04), (0.07, 0.70, 0.25), M["xa_side_sign"], M["tang_gold"], face_axis="x", parent=qg)

    # 5. Rich 360° Back Elevation (Windows, Back Door, AC Units & 不夜城 Plaque)
    for bx in (-0.62, 0.0, 0.62):
        box_obj(f"DT_BackWin_{bx:.2f}", (bx, D * 0.5 + 0.012, z_u + 0.04), (0.30, 0.034, 0.34), M["window_lit_soft"], bevel=0.006, parent=qg)
        box_obj(f"DT_BackSill_{bx:.2f}", (bx, D * 0.5 + 0.03, z_u - 0.14), (0.36, 0.055, 0.034), M["tang_crimson"], bevel=0.006, parent=qg)
    box_obj("DT_Back_Door", (0.0, D * 0.5 + 0.02, 0.34), (0.38, 0.042, 0.58), M["tang_crimson"], bevel=0.008, parent=qg)
    sign_box("Sign_XA_Back", (0.0, D * 0.5 + 0.06, 0.76), (0.70, 0.065, 0.25), M["xa_back_sign"], M["tang_gold"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.68, 0.68)):
        box_obj(f"DT_Back_AC_{idx}", (ax, D * 0.5 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"DT_Back_ACFan_{idx}", (ax, D * 0.5 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. 4 Swaying Imperial Tang Palace Lanterns (Anim_Lantern_0..3) strictly inside y >= -0.92
    for i, lx in enumerate((-0.80, -0.27, 0.27, 0.80)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D * 0.5 - 0.15, H_g - 0.04), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["tang_gold"], vertices=8, parent=lg)
        # Hexagonal Tang palace lantern silhouette!
        cyl_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.105), 0.064, 0.135, M["lantern_red"], vertices=6, smooth=False, bevel=0.008, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.028), 0.072, 0.024, M["tang_gold"], vertices=6, smooth=False, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.180), 0.056, 0.022, M["tang_gold"], vertices=6, smooth=False, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Xi'an Street DNA: Tang-Palace Shelter (LEFT), 'XA' Totem & Autumn Persimmon/Pomegranate Trees
# ---------------------------------------------------------------------------
def build_xian_street_features(root, M):
    fg = make_empty("Xian_Street_Features", parent=root)

    # 1. Tang-Palace Vermilion-Eave Bus Shelter on LEFT sidewalk (-2.48, -3.32) — clear of Greenbelt & Ped0!
    shg = make_empty("Tang_Bus_Shelter", location=(-2.48, -3.32, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.16, 0.54, 0.04), M["tang_marble"], bevel=0.01, parent=shg)
    for px in (-0.50, 0.50):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.030, 0.86, M["tang_crimson"], vertices=12, parent=shg)
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.90), (1.30, 0.36, 0.052), M["bell_emerald_tile"], bevel=0.014, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.14, 0.90), (1.30, 0.36, 0.052), M["bell_emerald_tile"], bevel=0.014, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.02, 0.97), (1.34, 0.08, 0.062), M["tang_gold"], bevel=0.012, parent=shg)
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (0.96, 0.065, 0.58), M["tang_crimson"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.86, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.86, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.82, 0.18, 0.036), M["tang_wood"], bevel=0.008, parent=shg)
    for lx in (-0.30, 0.30):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["tang_crimson"], bevel=0.005, parent=shg)

    # 2. Xi'an Metro Crimson-Gold 'XA' Totem
    mg = make_empty("Xian_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metro_crimson"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["tang_gold"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["tang_white"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["metro_crimson"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Autumn Persimmon & Pomegranate Trees (西安市花石榴与火红柿子树 — deep jade canopy + fiery fruit!)
    j_mats = [M["jade_dark"], M["jade_mid"]]
    build_tree_generic("Tree_XA_Persimmon_Left",   (-3.28, -0.18, 0.0), 0.96, M["tree_bark"], j_mats, M, fg, bloom_mat=M["persimmon_fire"],  seed=81, style="round")
    build_tree_generic("Tree_XA_Pomegranate_Right",( 3.46,  1.28, 0.0), 0.94, M["tree_bark"], j_mats, M, fg, bloom_mat=M["pomegranate_red"], seed=82, style="round")
    build_tree_generic("Tree_XA_Persimmon_Front",  ( 3.44, -3.32, 0.0), 0.78, M["tree_bark"], j_mats, M, fg, bloom_mat=M["persimmon_fire"],  seed=83, style="round")
    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_xian_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_xian_textures()
    M = create_xian_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=5401, bush_accent_mat=M["pomegranate_red"])
    build_giant_wild_goose_pagoda(root, M)
    build_xian_bell_tower(root, M)
    build_datang_shop(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["metro_crimson"],
        portal_accent_mat=M["tang_gold"],
        flower_mats=[M["pomegranate_red"], M["persimmon_fire"], M["tang_gold"]],
        seed=5402,
    )
    build_xian_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["tang_crimson"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Xi'an Classic Emerald-Green & Gold Taxi + Tang-Crimson Shuttle
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_emerald"],  M["taxi_gold"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["metro_crimson"], M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.22, 2.05, 6.24), loc2=(1.62, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="xian",
        opts=opts,
        sky_top="#7db5e8",
        sky_mid="#d8e9f6",
        sky_bot="#f5eee0",
        ortho_scale=13.5,
        target_z=1.76,
    )


if __name__ == "__main__":
    build_xian_diorama()
