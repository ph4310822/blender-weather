"""Wenzhou (温州) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Wenzhou World Trade Center / Junting Tower (温州世贸中心) — soaring sleek chamfered
                sapphire-silver glass skyscraper (z = 0..5.45) stepping cleanly into a dramatic
                glowing golden spire crown (Mat_CBD_LED_Gold, Mat_CBD_LED_Cyan, Mat_CBD_LED_Magenta)
  - Back-Right: Jiangxin Island Twin Ancient Pagodas (江心屿东西双古塔) — poetic Tang/Song twin
                slender warm-ochre brick pagodas with delicate upturned eaves rising on a lush green
                Oujiang river island terrace (z = 0..3.40, y_max <= 2.45)
  - Front-Ctr:  Wuma Street Republican Arcade & Sticky Rice Shop (五马街民国骑楼糯米饭) — cream & sage
                Republican-era arched arcade building with carved stucco pediment, warm glowing
                breakfast window, wooden sticky-rice steamer & tables (y >= -1.12), crisp Chinese
                signs (五马街/糯米饭/灯盏糕/温州/瓯越), 360° back facade & 4 crimson lanterns
                (Anim_Lantern_0..3)
  - Elevated:   Wenzhou Rail Transit S1 sapphire-blue stripe 3-car train + pink camellia planters
  - Street:     Blue '温轨' metro totem, Republican-arch cream-and-sage shelter on LEFT (-2.25, -3.25),
                lush subtropical banyan (榕树) & camellia trees with pink blooms, bright cyan-and-yellow
                Wenzhou taxi (Anim_Car_Taxi) + red-white city shuttle (Anim_Car_KeiVan)

Outputs:
  models/wenzhou.blend, models/wenzhou.glb, models/wenzhou_preview.png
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
# Procedural Textures & Native CoreText Wenzhou Signage
# ---------------------------------------------------------------------------
def generate_wenzhou_textures():
    textures = generate_common_textures(seed=577, sidewalk_tint=(0.82, 0.81, 0.79))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 五马街
    textures["wz_main_sign"] = make_cjk_sign_image(
        "Tex_WZ_Main_Sign",
        "五马街",
        bg_hex="#7c1824",
        fg_hex="#ffe794",
        border_hex="#eab946",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 糯米饭
    textures["wz_vert_sign"] = make_cjk_sign_image(
        "Tex_WZ_Vert_Sign",
        "糯米饭",
        bg_hex="#285848",
        fg_hex="#fff2c6",
        border_hex="#92d4b4",
        width=192,
        height=448,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Projecting Sign (Mat_Neon_Cyan): 灯盏糕
    textures["wz_cyan_sign"] = make_cjk_sign_image(
        "Tex_WZ_Cyan_Sign",
        "灯盏糕",
        bg_hex="#103466",
        fg_hex="#74f0ff",
        border_hex="#42c8ff",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 温州
    textures["wz_side_sign"] = make_cjk_sign_image(
        "Tex_WZ_Side_Sign",
        "温州",
        bg_hex="#8f1e42",
        fg_hex="#fff0d0",
        border_hex="#ff8ab8",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 瓯越
    textures["wz_back_sign"] = make_cjk_sign_image(
        "Tex_WZ_Back_Sign",
        "瓯越",
        bg_hex="#362466",
        fg_hex="#ffebb0",
        border_hex="#b594ff",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Wenzhou Rail Transit S1 Sapphire-Blue '温轨' Emblem (Mat_Metro_Logo)
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_WZ_Metro",
        "温轨",
        bg_hex="#166cc4",
        fg_hex="#ffffff",
        border_hex="#e6f2ff",
    )
    return textures


def create_wenzhou_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#bc8658", soil_dark_hex="#5e4f46", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.18

    # Chamfered sapphire-silver curtain glass for Wenzhou World Trade Center
    for k in ("pa_glass", "bamboo_glass", "pa_steel"):
        if k in M and M[k] is not None:
            bpy.data.materials.remove(M[k], do_unlink=True)
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#1f5594"),
        roughness=0.11,
        metallic=0.32,
        specular=0.86,
        coat=0.64,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#4b88be"),
        roughness=0.12,
        metallic=0.30,
        specular=0.86,
        coat=0.62,
    )
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#edf2f7"),
        roughness=0.22,
        metallic=0.66,
        specular=0.74,
    )

    M.update({
        # Wenzhou WTC Golden Spire & Plaza
        "wz_spire_gold": make_mat("Mat_WZ_Spire_Gold", hex_col("#f0be42"), roughness=0.24, metallic=0.78, specular=0.76),
        "wz_plaza_granite": make_mat("Mat_WZ_Plaza_Granite", hex_col("#dcd8d0"), roughness=0.58, specular=0.22),

        # Jiangxin Island Oujiang River & Tang/Song Ochre Brick Pagodas
        "wz_oujiang_water": make_mat("Mat_WZ_Oujiang_Water", hex_col("#2488a8"), roughness=0.10, metallic=0.10, specular=0.84, coat=0.68),
        "wz_island_grass": make_mat("Mat_WZ_Island_Grass", hex_col("#3a8e46"), roughness=0.68, specular=0.14),
        "wz_pagoda_ochre": make_mat("Mat_WZ_Pagoda_Ochre", hex_col("#c88446"), roughness=0.68, specular=0.18),
        "wz_pagoda_brick": make_mat("Mat_WZ_Pagoda_Brick", hex_col("#a65e32"), roughness=0.72, specular=0.16),
        "wz_pagoda_eave": make_mat("Mat_WZ_Pagoda_Eave", hex_col("#484f5c"), roughness=0.56, specular=0.24),
        "wz_temple_red": make_mat("Mat_WZ_Temple_Red", hex_col("#b42b24"), roughness=0.46),

        # Wuma Street Republican Cream & Sage Arched Arcade
        "wz_rep_cream": make_mat("Mat_WZ_Rep_Cream", hex_col("#f2ead8"), roughness=0.58, specular=0.20),
        "wz_rep_stucco": make_mat("Mat_WZ_Rep_Stucco", hex_col("#faf6ec"), roughness=0.52, specular=0.22),
        "wz_rep_sage": make_mat("Mat_WZ_Rep_Sage", hex_col("#5c8772"), roughness=0.48, specular=0.24),
        "wz_rep_sage_dark": make_mat("Mat_WZ_Rep_Sage_Dark", hex_col("#365a4a"), roughness=0.44, metallic=0.20),
        "wz_rep_tile": make_mat("Mat_WZ_Rep_Tile", hex_col("#464d59"), roughness=0.58, specular=0.22),
        "wz_wood_steamer": make_mat("Mat_WZ_Wood_Steamer", hex_col("#c48844"), roughness=0.58),
        "wz_sticky_rice": make_mat("Mat_WZ_Sticky_Rice", hex_col("#f7f1e0"), roughness=0.62),

        # Signage (exact WebGL emissive contract names!)
        "wz_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#7c1824"), roughness=0.24, emission_strength=em_sign, image=textures["wz_main_sign"], image_emission=True),
        "wz_vert_sign": make_mat("Mat_PA_Sign", hex_col("#285848"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["wz_vert_sign"], image_emission=True),
        "wz_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#103466"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["wz_cyan_sign"], image_emission=True),
        "wz_side_sign": make_mat("Mat_Neon_Pink", hex_col("#8f1e42"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["wz_side_sign"], image_emission=True),
        "wz_back_sign": make_mat("Mat_Neon_Purple", hex_col("#362466"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["wz_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#166cc4"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Wenzhou S1 Rail Transit & Vehicles
        "wz_s1_sapphire": make_mat("Mat_WZ_S1_Sapphire", hex_col("#166ec4"), roughness=0.24, metallic=0.20, coat=0.48),
        "wz_taxi_cyan": make_mat("Mat_WZ_Taxi_Cyan", hex_col("#18b8d4"), roughness=0.22, coat=0.58),
        "wz_taxi_yellow": make_mat("Mat_WZ_Taxi_Yellow", hex_col("#f5c828"), roughness=0.24, coat=0.54),
        "wz_shuttle_red": make_mat("Mat_WZ_Shuttle_Red", hex_col("#d42c34"), roughness=0.24, coat=0.52),

        # Subtropical Banyan (榕树) & Pink Camellia Trees
        "banyan_deep": make_mat("Mat_WZ_Banyan_Deep", hex_col("#1e6e3e"), roughness=0.60),
        "banyan_lush": make_mat("Mat_WZ_Banyan_Lush", hex_col("#3a9652"), roughness=0.58),
        "camellia_pink": make_mat("Mat_WZ_Camellia_Pink", hex_col("#f25c92"), roughness=0.48),
        "camellia_rose": make_mat("Mat_WZ_Camellia_Rose", hex_col("#e03468"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Wenzhou World Trade Center / Junting Tower (温州世贸中心)
# ---------------------------------------------------------------------------
def build_chamfered_tier(name, z0, z1, hw0, hw1, ch, mat, parent):
    """Build a crisp chamfered-octagon skyscraper tier in bmesh."""
    bm = bmesh.new()
    rings = []
    for z, a in ((z0, hw0), (z1, hw1)):
        b = a * (1.0 - ch)
        pts = [
            (-b, -a), ( b, -a),
            ( a, -b), ( a,  b),
            ( b,  a), (-b,  a),
            (-a,  b), (-a, -b),
        ]
        rings.append([bm.verts.new((px, py, z)) for (px, py) in pts])
    bm.verts.ensure_lookup_table()
    r0, r1 = rings[0], rings[1]
    for j in range(8):
        jn = (j + 1) % 8
        bm.faces.new([r0[j], r0[jn], r1[jn], r1[j]])
    bm.faces.new(list(reversed(r0)))
    bm.faces.new(r1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_wenzhou_wtc_tower(root, M):
    wg = make_empty("Landmark_Wenzhou_WTC", location=(-2.38, 1.14, 0.0), parent=root)

    # 1. Sculpted Granite Plaza & Illuminated Podium Gallery
    box_obj("WTC_Plinth", (0.0, 0.0, 0.09), (1.84, 1.68, 0.18), M["wz_plaza_granite"], bevel=0.024, parent=wg)
    box_obj("WTC_Podium_Glass", (0.0, 0.0, 0.36), (1.56, 1.40, 0.42), M["podium_glass"], bevel=0.020, parent=wg)
    box_obj("WTC_Podium_Cap",   (0.0, 0.0, 0.59), (1.64, 1.48, 0.07), M["pa_steel"], bevel=0.016, parent=wg)
    # Podium columns
    for sx in (-0.72, 0.72):
        for sy in (-0.64, 0.64):
            cyl_obj(f"WTC_PodCol_{sx:.2f}_{sy:.2f}", (sx, sy, 0.36), 0.045, 0.42, M["pa_steel"], vertices=12, parent=wg)

    # 2. Iconic Stepped Chamfered Sapphire-Silver Glass Skyscraper Shafts (z = 0.58 .. 4.38)
    # Tier 1: Lower broad chamfered sapphire shaft (z = 0.58..2.22)
    build_chamfered_tier("WTC_Tier1_Glass", 0.58, 2.22, 0.66, 0.62, 0.26, M["pa_glass"], wg)
    # Tier 2: Mid setback silver-sapphire shaft (z = 2.20..3.46)
    build_chamfered_tier("WTC_Tier2_Glass", 2.20, 3.46, 0.54, 0.50, 0.28, M["bamboo_glass"], wg)
    # Tier 3: Upper sleek slender sapphire shaft (z = 3.44..4.34)
    build_chamfered_tier("WTC_Tier3_Glass", 3.44, 4.34, 0.41, 0.36, 0.30, M["pa_glass"], wg)

    # Crisp Metallic Setback Terraces & Curtain-Wall Mullion Rings + Glowing Office Windows
    rng = random.Random(577)
    tier_specs = [
        (0.76, 2.18, 0.65, 0.62, 5),
        (2.34, 3.42, 0.53, 0.50, 4),
        (3.54, 4.28, 0.40, 0.37, 3),
    ]
    for ti, (za, zb, ha, hb, n_r) in enumerate(tier_specs):
        # Setback shoulder terrace trim
        box_obj(f"WTC_Shoulder_{ti}", (0.0, 0.0, zb + 0.03), (hb * 2.10, hb * 2.10, 0.06), M["pa_steel"], bevel=0.014, parent=wg)
        for ri in range(n_r):
            f = (ri + 0.5) / n_r
            z = za + (zb - za) * f
            a = (ha + (hb - ha) * f) * 1.018
            b = a * 0.72
            pts = [
                (-b, -a, z), ( b, -a, z), ( a, -b, z), ( a,  b, z),
                ( b,  a, z), (-b,  a, z), (-a,  b, z), (-a, -b, z), (-b, -a, z),
            ]
            tube_curve(f"WTC_Belt_{ti}_{ri}", pts, 0.014, M["pa_steel"], parent=wg, bevel_res=3)
            # Glowing office windows flush along the 4 faces
            for si, (wx, wy, sx, sy) in enumerate((
                (0.0, -a * 0.992, a * 1.16, 0.022),
                (0.0,  a * 0.992, a * 1.16, 0.022),
                ( a * 0.992, 0.0, 0.022, a * 1.16),
                (-a * 0.992, 0.0, 0.022, a * 1.16),
            )):
                if rng.random() < 0.72:
                    wmat = M["window_lit_warm"] if (ri + si) % 3 != 0 else M["window_lit_soft"]
                    box_obj(f"WTC_Win_{ti}_{ri}_{si}", (wx, wy, z - 0.11), (sx, sy, 0.072), wmat, bevel=0.004, parent=wg)

    # 3. Vertical Silver Corner Ribs & Glowing Cyan/Gold LED Spines
    for ci, (sx_s, sy_s, led_mat) in enumerate((
        (-1, -1, M["cbd_led_cyan"]),
        ( 1, -1, M["cbd_led_gold"]),
        ( 1,  1, M["cbd_led_cyan"]),
        (-1,  1, M["cbd_led_gold"]),
    )):
        pts_low = [
            (sx_s * 0.59, sy_s * 0.59, 0.60),
            (sx_s * 0.56, sy_s * 0.56, 2.22),
        ]
        pts_mid = [
            (sx_s * 0.48, sy_s * 0.48, 2.22),
            (sx_s * 0.45, sy_s * 0.45, 3.46),
        ]
        pts_hi = [
            (sx_s * 0.36, sy_s * 0.36, 3.46),
            (sx_s * 0.32, sy_s * 0.32, 4.36),
        ]
        tube_curve(f"WTC_LED_Low_{ci}", pts_low, 0.018, led_mat, parent=wg, bevel_res=3)
        tube_curve(f"WTC_LED_Mid_{ci}", pts_mid, 0.016, led_mat, parent=wg, bevel_res=3)
        tube_curve(f"WTC_LED_Hi_{ci}",  pts_hi,  0.015, led_mat, parent=wg, bevel_res=3)

    # Magenta sky-collar accent ring at Tier 2 setback (ensures Mat_CBD_LED_Magenta exported!)
    cyl_obj("WTC_SkyCollar_Mag", (0.0, 0.0, 3.49), 0.52, 0.032, M["cbd_led_magenta"], vertices=24, parent=wg)
    cyl_obj("WTC_SkyCollar_Cyn", (0.0, 0.0, 2.25), 0.64, 0.032, M["cbd_led_cyan"], vertices=24, parent=wg)

    # 4. Dramatic Glowing Golden Spire Crown (z = 4.34 .. 5.45)
    # Stepped gilded crown lantern pavilion + tapering golden pyramid + soaring illuminated spire
    build_chamfered_tier("WTC_Crown_Base", 4.32, 4.66, 0.33, 0.24, 0.32, M["wz_spire_gold"], wg)
    cyl_obj("WTC_Crown_GlowBand", (0.0, 0.0, 4.48), 0.30, 0.14, M["cbd_led_gold"], vertices=16, parent=wg)
    cyl_obj("WTC_Crown_Cone",     (0.0, 0.0, 4.86), 0.23, 0.42, M["wz_spire_gold"], vertices=8, radius2=0.048, parent=wg)
    # 4 Glowing gold crown ribs converging cleanly to the spire needle
    for ci in range(4):
        ang = math.radians(45.0 + ci * 90.0)
        pts = [
            (math.cos(ang) * 0.34, math.sin(ang) * 0.34, 4.34),
            (math.cos(ang) * 0.24, math.sin(ang) * 0.24, 4.68),
            (math.cos(ang) * 0.06, math.sin(ang) * 0.06, 5.06),
        ]
        tube_curve(f"WTC_CrownRib_{ci}", pts, 0.018, M["cbd_led_gold"], parent=wg, bevel_res=3)
    cyl_obj("WTC_Spire_Needle", (0.0, 0.0, 5.24), 0.032, 0.42, M["wz_spire_gold"], vertices=12, radius2=0.006, parent=wg)
    sphere_obj("WTC_Spire_Beacon", (0.0, 0.0, 5.46), 0.034, M["bamboo_crown"], subdivisions=2, parent=wg)

    return wg


# ---------------------------------------------------------------------------
# Landmark #2: Jiangxin Island Twin Ancient Pagodas (江心屿东西双古塔)
# ---------------------------------------------------------------------------
def build_ancient_ochre_pagoda(name, loc_xy, z_base, n_tiers, r_bot, tier_h, M, parent, has_tree_crown=False):
    """Build one poetic Tang/Song slender hexagonal warm-ochre brick pagoda with upturned eaves."""
    pg = make_empty(name, location=(loc_xy[0], loc_xy[1], 0.0), parent=parent)

    # Hexagonal stone base pedestal
    cyl_obj(f"{name}_Base", (0.0, 0.0, z_base + 0.09), r_bot * 1.24, 0.18, M["wz_plaza_granite"], vertices=6, bevel=0.010, parent=pg)

    cur_z = z_base + 0.18
    for ti in range(n_tiers):
        f = ti / max(n_tiers - 1, 1)
        r_body = r_bot * (1.0 - 0.40 * f)
        r_eave = r_body * 1.38
        h_seg = tier_h * (1.0 - 0.18 * f)

        # Warm ochre/terracotta brick hexagonal shaft (alternating subtle tones for ancient masonry depth)
        bmat = M["wz_pagoda_ochre"] if ti % 2 == 0 else M["wz_pagoda_brick"]
        cyl_obj(f"{name}_Body_{ti}", (0.0, 0.0, cur_z + h_seg * 0.48), r_body, h_seg * 0.96, bmat, vertices=6, parent=pg)

        # Delicate warm glowing arched Buddhist niche windows on front & back faces
        for wi in range(6):
            ang = math.radians(30.0 + wi * 60.0)
            wx, wy = math.cos(ang) * (r_body * 0.89), math.sin(ang) * (r_body * 0.89)
            wmat = M["window_lit_warm"] if (ti + wi) % 2 == 0 else M["window_lit_soft"]
            box_obj(
                f"{name}_Niche_{ti}_{wi}",
                (wx, wy, cur_z + h_seg * 0.46),
                (r_body * 0.34, 0.024, h_seg * 0.46),
                wmat,
                bevel=0.004,
                rotation=(0.0, 0.0, ang + math.pi / 2.0),
                parent=pg,
            )

        # Sculpted upturned hexagonal dark-grey tile eave
        bm = bmesh.new()
        z_e0 = cur_z + h_seg * 0.88
        z_e1 = z_e0 + 0.085
        v_bot = []
        v_top = []
        for k in range(6):
            ang = math.radians(k * 60.0)
            # Subtle upward corner lift on each hexagonal vertex!
            v_bot.append(bm.verts.new((math.cos(ang) * r_eave, math.sin(ang) * r_eave, z_e0 + 0.026)))
            v_top.append(bm.verts.new((math.cos(ang) * r_body * 0.86, math.sin(ang) * r_body * 0.86, z_e1)))
        bm.verts.ensure_lookup_table()
        for k in range(6):
            kn = (k + 1) % 6
            bm.faces.new([v_bot[k], v_bot[kn], v_top[kn], v_top[k]])
        bm.faces.new(list(reversed(v_bot)))
        bm.faces.new(v_top)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        create_mesh_object(f"{name}_Eave_{ti}", bm, M["wz_pagoda_eave"], parent=pg, smooth=False)

        cur_z += h_seg

    # Top pyramidal roof + gilded bronze finial (or poetic banyan shrub on historic East Pagoda!)
    r_top = r_bot * 0.56
    cyl_obj(f"{name}_CapRoof", (0.0, 0.0, cur_z + 0.14), r_top * 1.32, 0.24, M["wz_pagoda_eave"], vertices=6, radius2=0.03, parent=pg)
    cyl_obj(f"{name}_Finial",  (0.0, 0.0, cur_z + 0.36), 0.026, 0.28, M["wz_spire_gold"], vertices=10, radius2=0.005, parent=pg)
    sphere_obj(f"{name}_Orb",  (0.0, 0.0, cur_z + 0.30), 0.044, M["wz_spire_gold"], subdivisions=2, parent=pg)

    if has_tree_crown:
        # Famous poetic Jiangxin East Pagoda miniature rooftop banyan tuft!
        sphere_obj(f"{name}_RoofBanyan1", ( 0.09, -0.04, cur_z + 0.22), (0.095, 0.088, 0.072), M["banyan_lush"], subdivisions=2, parent=pg)
        sphere_obj(f"{name}_RoofBanyan2", (-0.06,  0.07, cur_z + 0.18), (0.072, 0.072, 0.058), M["banyan_deep"], subdivisions=2, parent=pg)

    return pg


def build_jiangxin_twin_pagodas(root, M):
    # Centered at (0.24, 1.54, 0.0); island water basin half-depth = 0.82 -> y_max = 1.54 + 0.82 = 2.36 <= 2.45!
    jg = make_empty("Landmark_Jiangxin_Pagodas", location=(0.24, 1.54, 0.0), parent=root)

    # 1. Oujiang River Water Basin & Lush Green Jiangxin Island Terrace
    box_obj("JX_River_Frame", (0.0, 0.0, 0.055), (1.80, 1.64, 0.11), M["wz_plaza_granite"], bevel=0.018, parent=jg)
    box_obj("JX_Oujiang_Water", (0.0, 0.0, 0.095), (1.64, 1.48, 0.055), M["wz_oujiang_water"], bevel=0.008, parent=jg)

    # Stepped green river-island terrace rising out of the Oujiang water
    box_obj("JX_Island_Stone", (0.0, 0.02, 0.17), (1.36, 1.12, 0.16), M["wz_plaza_granite"], bevel=0.032, parent=jg)
    box_obj("JX_Island_Lawn",  (0.0, 0.02, 0.27), (1.28, 1.04, 0.09), M["wz_island_grass"], bevel=0.024, parent=jg)

    # Miniature Jiangxin Temple Gatehouse (江心寺) nestled poetically between the twin pagodas!
    box_obj("JX_Temple_Hall",  (0.0, -0.06, 0.44), (0.42, 0.34, 0.26), M["wz_temple_red"], bevel=0.010, parent=jg)
    box_obj("JX_Temple_Door",  (0.0, -0.235, 0.40), (0.14, 0.024, 0.18), M["window_lit_warm"], bevel=0.004, parent=jg)
    box_obj("JX_Temple_RoofF", (0.0, -0.16, 0.62), (0.54, 0.26, 0.048), M["wz_pagoda_eave"], bevel=0.010, rotation=(math.radians(24), 0, 0), parent=jg)
    box_obj("JX_Temple_RoofB", (0.0,  0.04, 0.62), (0.54, 0.26, 0.048), M["wz_pagoda_eave"], bevel=0.010, rotation=(math.radians(-24), 0, 0), parent=jg)
    box_obj("JX_Temple_Ridge", (0.0, -0.06, 0.68), (0.56, 0.055, 0.045), M["wz_spire_gold"], bevel=0.008, parent=jg)

    # Lush miniature Jiangxin island banyan groves & pink camellia accents around the terrace
    island_greens = [
        (-0.56, -0.40, 0.36, 0.14, M["banyan_deep"]),
        (-0.14, -0.42, 0.34, 0.11, M["banyan_lush"]),
        ( 0.56, -0.38, 0.36, 0.13, M["banyan_lush"]),
        ( 0.00,  0.40, 0.38, 0.15, M["banyan_deep"]),
        (-0.54,  0.38, 0.35, 0.12, M["banyan_lush"]),
        ( 0.54,  0.38, 0.35, 0.12, M["banyan_deep"]),
    ]
    for gi, (gx, gy, gz, gr, gmat) in enumerate(island_greens):
        sphere_obj(f"JX_Grove_{gi}", (gx, gy, gz), (gr * 1.15, gr * 1.05, gr * 0.78), gmat, subdivisions=2, parent=jg)
        if gi % 2 == 1:
            sphere_obj(f"JX_Bloom_{gi}", (gx + 0.04, gy - 0.03, gz + 0.07), 0.042, M["camellia_pink"], subdivisions=2, parent=jg)

    # 2. Poetic Twin Slender Warm-Ochre Tang/Song Pagodas (东塔 z≈3.40 & 西塔 z≈3.18)
    build_ancient_ochre_pagoda("JX_East_Pagoda", ( 0.44, -0.04), 0.30, n_tiers=7, r_bot=0.25, tier_h=0.41, M=M, parent=jg, has_tree_crown=True)
    build_ancient_ochre_pagoda("JX_West_Pagoda", (-0.44,  0.06), 0.30, n_tiers=7, r_bot=0.235, tier_h=0.38, M=M, parent=jg, has_tree_crown=False)

    return jg


# ---------------------------------------------------------------------------
# Hero Street Building: Wuma Street Republican Arcade & Sticky Rice Shop (五马街民国骑楼糯米饭)
# ---------------------------------------------------------------------------
def build_wuma_republican_arcade(root, M):
    # Centered at (-0.36, -0.20, 0.0), W = 2.12, D = 1.08 -> front wall y = -0.74, back wall y = +0.34
    # Awning, tables & lanterns stay strictly inside y >= -1.12 (road curb y = -1.18)!
    ag = make_empty("Hero_Wuma_Republican_Arcade", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.12, 1.08
    H_g, H_u = 0.80, 0.86

    # 1. Ground Floor: Republican Cream-and-Sage Arched Colonnade + Warm Sticky Rice Breakfast Shop
    box_obj("WZ_Ground_Core", (0.0, 0.14, H_g / 2.0), (W - 0.14, D - 0.28, H_g), M["wz_rep_cream"], bevel=0.018, parent=ag)
    box_obj("WZ_Shop_WinL", (-0.54, -0.27, 0.42), (0.62, 0.042, 0.50), M["shop_interior"], bevel=0.008, parent=ag)
    box_obj("WZ_Shop_WinR", ( 0.54, -0.27, 0.42), (0.62, 0.042, 0.50), M["podium_glass"], bevel=0.008, parent=ag)
    for wx in (-0.54, 0.54):
        box_obj(f"WZ_WinGridH_{wx:.2f}", (wx, -0.295, 0.42), (0.62, 0.016, 0.022), M["wz_rep_sage_dark"], bevel=0.003, parent=ag)
        box_obj(f"WZ_WinGridV_{wx:.2f}", (wx, -0.295, 0.42), (0.022, 0.016, 0.50), M["wz_rep_sage_dark"], bevel=0.003, parent=ag)
    box_obj("WZ_Shop_Door",   (0.0, -0.28, 0.36), (0.30, 0.045, 0.64), M["wz_rep_sage_dark"], bevel=0.008, parent=ag)
    box_obj("WZ_Shop_DoorGl", (0.0, -0.30, 0.44), (0.20, 0.022, 0.38), M["shop_interior"], bevel=0.004, parent=ag)

    # 4 Classical Republican Cream Arcade Columns + Carved Sage-Trimmed Semi-Circular Arches
    for idx, px in enumerate((-0.96, -0.32, 0.32, 0.96)):
        box_obj(f"WZ_ArcCol_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), (0.15, 0.16, H_g), M["wz_rep_cream"], bevel=0.014, parent=ag)
        box_obj(f"WZ_ArcBase_{idx}", (px, -D / 2.0 + 0.08, 0.06), (0.19, 0.20, 0.12), M["wz_rep_sage"], bevel=0.010, parent=ag)
        box_obj(f"WZ_ArcCap_{idx}",  (px, -D / 2.0 + 0.08, H_g - 0.10), (0.19, 0.20, 0.06), M["wz_rep_stucco"], bevel=0.008, parent=ag)
    # Republican arched spandrel lintels across the 3 arcade bays
    box_obj("WZ_ArcLint", (0.0, -D / 2.0 + 0.08, H_g - 0.05), (W + 0.02, 0.16, 0.12), M["wz_rep_cream"], bevel=0.012, parent=ag)
    for ax in (-0.64, 0.0, 0.64):
        cyl_obj(f"WZ_ArcKey_{ax:.2f}", (ax, -D / 2.0 + 0.02, H_g - 0.10), 0.045, 0.05, M["wz_rep_stucco"], vertices=12, rotation=(math.radians(90), 0, 0), parent=ag)

    # Striped Sage-and-Cream Republican Shop Awning (outer edge y_world = -0.92 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["wz_rep_sage"] if si % 2 == 0 else M["wz_rep_stucco"]
        box_obj(f"WZ_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.11), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=ag)

    # Signature Wenzhou Wooden Sticky-Rice Steamer Bucket (糯米木桶) + Breakfast Tables (y_world = -0.87 >= -1.12!)
    cyl_obj("WZ_RiceBucket", (-0.18, -D / 2.0 - 0.07, 0.13), 0.088, 0.22, M["wz_wood_steamer"], vertices=16, parent=ag)
    cyl_obj("WZ_RiceMound",  (-0.18, -D / 2.0 - 0.07, 0.245), 0.076, 0.036, M["wz_sticky_rice"], vertices=14, parent=ag)
    cyl_obj("WZ_BucketHoop", (-0.18, -D / 2.0 - 0.07, 0.15), 0.092, 0.022, M["wz_spire_gold"], vertices=16, parent=ag)

    for idx, tx in enumerate((-0.66, 0.44)):
        ty = -D / 2.0 - 0.13
        cyl_obj(f"WZ_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["wz_rep_stucco"], vertices=16, parent=ag)
        cyl_obj(f"WZ_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["wz_rep_sage_dark"], vertices=10, parent=ag)
        # Bowls of Wenzhou sticky rice & soy milk cup
        cyl_obj(f"WZ_RiceBowl_{idx}", (tx - 0.028, ty, 0.222), 0.034, 0.030, M["wz_rep_stucco"], vertices=12, radius2=0.024, parent=ag)
        cyl_obj(f"WZ_RiceTop_{idx}",  (tx - 0.028, ty, 0.238), 0.028, 0.012, M["wz_sticky_rice"], vertices=12, parent=ag)
        cyl_obj(f"WZ_SoyCup_{idx}",   (tx + 0.038, ty + 0.01, 0.222), 0.020, 0.036, M["wz_rep_sage"], vertices=10, parent=ag)
        for dx, smat in ((-0.130, M["stool_red"]), (0.130, M["wz_rep_sage"])):
            cyl_obj(f"WZ_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=ag)

    # 2. Upper Floor: Cream Stucco with Sage Pilasters, Louvered Shutters & Wrought-Iron Balconies
    z_u = H_g + H_u / 2.0
    box_obj("WZ_Upper_Core",  (0.0, 0.04, z_u), (W, D - 0.08, H_u), M["wz_rep_cream"], bevel=0.020, parent=ag)
    box_obj("WZ_Mid_Cornice", (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.075), M["wz_rep_stucco"], bevel=0.015, parent=ag)
    box_obj("WZ_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.025), (W + 0.10, D + 0.10, 0.085), M["wz_rep_stucco"], bevel=0.016, parent=ag)

    for px in (-0.98, -0.34, 0.34, 0.98):
        box_obj(f"WZ_UpPilaster_{px:.2f}", (px, -D / 2.0 + 0.02, z_u), (0.11, 0.11, H_u), M["wz_rep_sage"], bevel=0.012, parent=ag)

    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"WZ_UpWinFrame_{bi}", (bx, -D / 2.0 + 0.06, z_u + 0.06), (0.40, 0.036, 0.50), M["wz_rep_stucco"], bevel=0.008, parent=ag)
        box_obj(f"WZ_UpWinGl_{bi}",    (bx, -D / 2.0 + 0.045, z_u + 0.06), (0.28, 0.022, 0.40), wmat, bevel=0.004, parent=ag)
        # Signature Republican sage-green louvered shutters
        box_obj(f"WZ_ShutL_{bi}", (bx - 0.185, -D / 2.0 + 0.036, z_u + 0.06), (0.082, 0.024, 0.42), M["wz_rep_sage"], bevel=0.004, parent=ag)
        box_obj(f"WZ_ShutR_{bi}", (bx + 0.185, -D / 2.0 + 0.036, z_u + 0.06), (0.082, 0.024, 0.42), M["wz_rep_sage"], bevel=0.004, parent=ag)
        # Republican balustrade
        box_obj(f"WZ_BalcTop_{bi}", (bx, -D / 2.0 - 0.01, H_g + 0.25), (0.48, 0.032, 0.030), M["wz_rep_sage_dark"], bevel=0.005, parent=ag)
        for ri in range(5):
            rx = bx - 0.18 + ri * 0.09
            cyl_obj(f"WZ_BalcBar_{bi}_{ri}", (rx, -D / 2.0 - 0.01, H_g + 0.14), 0.012, 0.20, M["wz_rep_sage_dark"], vertices=8, parent=ag)

    # Right Side Elevation (facing Road B): Republican window + sage shutters
    box_obj("WZ_SideWin_U", (W / 2.0 + 0.008, 0.06, z_u + 0.06), (0.036, 0.44, 0.48), M["wz_rep_stucco"], bevel=0.008, parent=ag)
    box_obj("WZ_SideGl_U",  (W / 2.0 + 0.018, 0.06, z_u + 0.06), (0.022, 0.32, 0.38), M["window_lit_warm"], bevel=0.004, parent=ag)
    box_obj("WZ_SideShut1", (W / 2.0 + 0.024, -0.14, z_u + 0.06), (0.022, 0.08, 0.40), M["wz_rep_sage"], bevel=0.004, parent=ag)
    box_obj("WZ_SideShut2", (W / 2.0 + 0.024,  0.26, z_u + 0.06), (0.022, 0.08, 0.40), M["wz_rep_sage"], bevel=0.004, parent=ag)
    box_obj("WZ_SideWin_G", (W / 2.0 - 0.05, 0.14, 0.40), (0.04, 0.44, 0.46), M["podium_glass"], bevel=0.008, parent=ag)

    # 3. Carved Republican Stucco Pediment (民国雕花山花女儿墙) & Pitched Tile Roof
    z_r = H_g + H_u + 0.07
    box_obj("WZ_Parapet_F", (0.0, -D / 2.0 + 0.04, z_r + 0.11), (W + 0.02, 0.09, 0.22), M["wz_rep_cream"], bevel=0.014, parent=ag)
    box_obj("WZ_Parapet_TrimF", (0.0, -D / 2.0 + 0.04, z_r + 0.23), (W + 0.06, 0.11, 0.05), M["wz_rep_stucco"], bevel=0.010, parent=ag)
    box_obj("WZ_Parapet_B", (0.0,  D / 2.0 - 0.04, z_r + 0.09), (W + 0.02, 0.09, 0.18), M["wz_rep_cream"], bevel=0.014, parent=ag)
    box_obj("WZ_Parapet_L", (-W / 2.0 + 0.04, 0.0, z_r + 0.09), (0.09, D - 0.08, 0.18), M["wz_rep_cream"], bevel=0.014, parent=ag)
    box_obj("WZ_Parapet_R", ( W / 2.0 - 0.04, 0.0, z_r + 0.09), (0.09, D - 0.08, 0.18), M["wz_rep_cream"], bevel=0.014, parent=ag)

    # Carved arched Republican central pediment + sage relief medallion & corner finials
    box_obj("WZ_Pediment_Mid",   (0.0, -D / 2.0 + 0.04, z_r + 0.30), (0.98, 0.10, 0.16), M["wz_rep_stucco"], bevel=0.016, parent=ag)
    cyl_obj("WZ_Pediment_Arch",  (0.0, -D / 2.0 + 0.04, z_r + 0.38), 0.25, 0.10, M["wz_rep_stucco"], vertices=18, rotation=(math.radians(90), 0, 0), parent=ag)
    cyl_obj("WZ_Pediment_Sage",  (0.0, -D / 2.0 + 0.02, z_r + 0.38), 0.16, 0.12, M["wz_rep_sage"], vertices=16, rotation=(math.radians(90), 0, 0), parent=ag)
    sphere_obj("WZ_Pediment_Orb",(0.0, -D / 2.0 + 0.04, z_r + 0.65), 0.055, M["wz_spire_gold"], subdivisions=2, parent=ag)
    for sx in (-0.98, 0.98):
        box_obj(f"WZ_FinialBase_{sx:.2f}", (sx, -D / 2.0 + 0.04, z_r + 0.29), (0.12, 0.12, 0.10), M["wz_rep_stucco"], bevel=0.010, parent=ag)
        sphere_obj(f"WZ_FinialOrb_{sx:.2f}", (sx, -D / 2.0 + 0.04, z_r + 0.37), 0.046, M["wz_rep_sage"], subdivisions=2, parent=ag)
    # Pitched roof tucked cleanly behind pediment
    box_obj("WZ_Roof_SlopeF", (0.0, -0.06, z_r + 0.16), (W - 0.24, 0.48, 0.06), M["wz_rep_tile"], bevel=0.012, rotation=(math.radians(20), 0, 0), parent=ag)
    box_obj("WZ_Roof_SlopeB", (0.0,  0.22, z_r + 0.16), (W - 0.24, 0.48, 0.06), M["wz_rep_tile"], bevel=0.012, rotation=(math.radians(-20), 0, 0), parent=ag)
    box_obj("WZ_Roof_Ridge",  (0.0,  0.08, z_r + 0.25), (W - 0.20, 0.08, 0.06), M["wz_rep_stucco"], bevel=0.010, parent=ag)

    # 4. Crisp Native CoreText Chinese Signboards via sign_box!
    sign_box("Sign_WZ_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.16, 0.07, 0.34), M["wz_main_sign"], M["wz_spire_gold"], face_axis="y", parent=ag)
    sign_box("Sign_WZ_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.48), (0.28, 0.08, 0.72), M["wz_vert_sign"], M["wz_rep_stucco"], face_axis="y", parent=ag)
    for bz in (H_g + 0.26, H_g + 0.70):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=ag)
    sign_box("Sign_WZ_Cyan", (W / 2.0 + 0.34, -0.44, H_g + 0.78), (0.56, 0.072, 0.25), M["wz_cyan_sign"], M["metal_dark"], face_axis="y", parent=ag)
    for bz in (H_g + 0.70, H_g + 0.86):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.44, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=ag)
    sign_box("Sign_WZ_Side", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.56, 0.26), M["wz_side_sign"], M["wz_spire_gold"], face_axis="x", parent=ag)

    # 5. Back Elevation 360° Craft (Windows, Sage Door, AC Units & 瓯越 Courtyard Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"WZ_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.05), (0.28, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=ag)
        box_obj(f"WZ_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.34, 0.06, 0.036), M["wz_rep_stucco"], bevel=0.006, parent=ag)
    box_obj("WZ_Back_Door",     (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["wz_rep_sage_dark"], bevel=0.008, parent=ag)
    box_obj("WZ_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["wz_rep_stucco"], bevel=0.006, parent=ag)
    sign_box("Sign_WZ_Back", (0.28, D / 2.0 + 0.06, 0.80), (0.56, 0.065, 0.25), M["wz_back_sign"], M["wz_rep_stucco"], face_axis="y", parent=ag)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"WZ_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=ag)
        cyl_obj(f"WZ_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=ag)

    # 6. Four Swaying Crimson Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=ag)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["wz_spire_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["wz_spire_gold"], vertices=10, parent=lg)

    return ag


# ---------------------------------------------------------------------------
# Wenzhou Street Features: Republican-Arch LEFT Shelter (-2.25, -3.25), '温轨' Totem & Banyan/Camellia Trees
# ---------------------------------------------------------------------------
def build_wenzhou_street_features(root, M):
    fg = make_empty("Wenzhou_Street_Features", parent=root)

    # 1. Republican-Arch Cream & Sage Bus Shelter on LEFT sidewalk (-2.25, -3.25)
    #    Clear of Anim_Pedestrian_1 (-0.92, -3.22), Greenbelt_Curb (y=-3.51), and Streetlamp_Left (-3.68, -2.96)!
    shg = make_empty("WZ_Republican_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.28, 0.48, 0.04), M["wz_plaza_granite"], bevel=0.01, parent=shg)
    for px in (-0.54, 0.54):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.16, 0.44), 0.028, 0.86, M["wz_rep_sage_dark"], vertices=12, parent=shg)
    # Republican cream cornice roof + twin front/back arched sage pediment crests!
    box_obj("Shelter_RoofBase", (0.0, -0.01, 0.88), (1.36, 0.54, 0.062), M["wz_rep_cream"], bevel=0.016, parent=shg)
    box_obj("Shelter_RoofTrim", (0.0, -0.01, 0.925), (1.40, 0.58, 0.034), M["wz_rep_stucco"], bevel=0.010, parent=shg)
    for ay in (-0.25, 0.23):
        cyl_obj(f"Shelter_ArchCrest_{ay:.2f}", (0.0, ay, 0.96), 0.17, 0.055, M["wz_rep_stucco"], vertices=16, rotation=(math.radians(90), 0, 0), parent=shg)
        cyl_obj(f"Shelter_ArchSage_{ay:.2f}",  (0.0, ay + (-0.01 if ay < 0 else 0.01), 0.96), 0.105, 0.060, M["wz_rep_sage"], vertices=14, rotation=(math.radians(90), 0, 0), parent=shg)
    # Illuminated Transit Map Box
    box_obj("Shelter_BackFrame",   (0.0, -0.18, 0.46), (1.00, 0.060, 0.58), M["wz_rep_sage"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.145, 0.47), (0.88, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.215, 0.47), (0.88, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    # Wooden bench
    box_obj("Shelter_BenchSeat", (0.0, 0.05, 0.17), (0.84, 0.17, 0.036), M["wood_dark"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.05, 0.09), (0.04, 0.13, 0.15), M["wz_rep_sage_dark"], bevel=0.005, parent=shg)

    # 2. Blue Wenzhou Rail Transit Emblem Totem ('温轨') at (-2.12, -0.94)
    mg = make_empty("WZ_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["wz_s1_sapphire"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["wz_s1_sapphire"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked cleanly at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["wz_rep_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["wz_s1_sapphire"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Subtropical Banyan (榕树) & Camellia Trees with Pink Blooms — zero collisions!
    banyan_mats = [M["banyan_deep"], M["banyan_lush"], M["wz_island_grass"]]
    build_tree_generic("Tree_WZ_Banyan_LeftPlaza",   (-3.32, -0.20, 0.0), 0.98, M["tree_bark"], banyan_mats, M, fg, bloom_mat=M["camellia_pink"], seed=5771, style="round")
    build_tree_generic("Tree_WZ_Camellia_RightMid",  ( 3.46,  1.28, 0.0), 0.94, M["tree_bark"], banyan_mats, M, fg, bloom_mat=M["camellia_rose"], seed=5772, style="round")
    build_tree_generic("Tree_WZ_Camellia_RightFront",( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], banyan_mats, M, fg, bloom_mat=M["camellia_pink"], seed=5773, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_wenzhou_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_wenzhou_textures()
    M = create_wenzhou_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=577, bush_accent_mat=M["camellia_pink"])
    build_wenzhou_wtc_tower(root, M)
    build_jiangxin_twin_pagodas(root, M)
    build_wuma_republican_arcade(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["wz_s1_sapphire"],
        portal_accent_mat=M["wz_s1_sapphire"],
        flower_mats=[M["camellia_pink"], M["camellia_rose"], M["wz_rep_stucco"]],
        seed=578,
    )
    build_wenzhou_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["wz_rep_sage_dark"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.12, 2.48, 0.0)

    # Signature Wenzhou Vehicles:
    #   - Bright Cyan-and-Yellow Wenzhou Taxi (温州青黄双色出租车)
    #   - Red-White City Shuttle (温州红白城市接驳车)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["wz_taxi_cyan"],    M["wz_taxi_yellow"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["wz_shuttle_red"],  M["car_white"],      M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.16, 2.05, 6.20), loc2=(1.60, 2.55, 4.65))

    setup_studio_and_export(
        root,
        city_slug="wenzhou",
        opts=opts,
        sky_top="#72b2ec",
        sky_mid="#d0e8f8",
        sky_bot="#f3eee2",
        ortho_scale=13.6,
        target_z=1.80,
    )


if __name__ == "__main__":
    build_wenzhou_diorama()
