"""Nanchang (南昌) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Nanchang Greenland Twin Towers / 303 Twin Towers (南昌绿地303双子塔) — soaring twin
                tapering silver-sapphire diamond-cut glass skyscrapers (z = 0..5.45) linked by a sleek
                Gan Riverfront podium, famous for the world's largest LED light-show curtain wall
                (Mat_CBD_LED_Cyan, Mat_CBD_LED_Magenta, Mat_CBD_LED_Gold)
  - Back-Right: Pavilion of Prince Teng / Tengwang Pavilion (滕王阁) — majestic Song-style grand
                riverfront pavilion on a towering stone terrace with triple-tier emerald-green glazed
                upturned flying eaves, vermilion columns, golden ridge ornaments & warm floodlit cornice
                (z = 0..3.42, y_max <= 2.45)
  - Front-Ctr:  Wanshou Palace Jiangxi Clay-Pot Soup & Rice Noodle Shop (万寿宫瓦罐汤拌粉铺) — authentic
                Gan-style (赣派) white-wall stepped horse-head gables (马头墙) & dark-tile shophouse
                with giant terracotta clay-pot steamer display (大瓦缸), cozy tables (y >= -1.12), crisp
                signage (瓦罐汤/南昌拌粉/滕王阁/万寿宫/洪城), 360° back facade & 4 red silk lanterns
  - Elevated:   Nanchang Metro crimson-red stripe 3-car train + red azalea & golden camphor planters
  - Street:     Hero-City crimson '洪城' metro totem, Gan-style white-wall & grey-tile shelter on LEFT
                (-2.25, -3.25), lush Fragrant Camphor Trees (香樟) with warm autumn-gold accents,
                jade-green & white Nanchang taxi (Anim_Car_Taxi) + crimson-cream Gan River shuttle
                (Anim_Car_KeiVan)

Outputs:
  models/nanchang.blend, models/nanchang.glb, models/nanchang_preview.png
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
# Procedural Textures & Native CoreText Nanchang Signage
# ---------------------------------------------------------------------------
def generate_nanchang_textures():
    textures = generate_common_textures(seed=791, sidewalk_tint=(0.81, 0.81, 0.80))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 瓦罐汤
    textures["nc_main_sign"] = make_cjk_sign_image(
        "Tex_NC_Main_Sign",
        "瓦罐汤",
        bg_hex="#8f1c1c",
        fg_hex="#ffe588",
        border_hex="#ebb840",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 南昌拌粉
    textures["nc_vert_sign"] = make_cjk_sign_image(
        "Tex_NC_Vert_Sign",
        "南昌拌粉",
        bg_hex="#144d46",
        fg_hex="#fff0b8",
        border_hex="#5ce0a8",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Projecting Sign (Mat_Neon_Cyan): 滕王阁
    textures["nc_cyan_sign"] = make_cjk_sign_image(
        "Tex_NC_Cyan_Sign",
        "滕王阁",
        bg_hex="#0c2648",
        fg_hex="#6cf2ff",
        border_hex="#34d6ff",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 万寿宫
    textures["nc_side_sign"] = make_cjk_sign_image(
        "Tex_NC_Side_Sign",
        "万寿宫",
        bg_hex="#a61c2e",
        fg_hex="#fff2cf",
        border_hex="#f2b84a",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 洪城
    textures["nc_back_sign"] = make_cjk_sign_image(
        "Tex_NC_Back_Sign",
        "洪城",
        bg_hex="#3e1e5c",
        fg_hex="#ffebaa",
        border_hex="#c686ff",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Nanchang Metro Hero-City Crimson '洪城' Totem (Mat_Metro_Logo)
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_NC_Metro",
        "洪城",
        bg_hex="#c81e28",
        fg_hex="#ffffff",
        border_hex="#f7f5f2",
    )
    return textures


def create_nanchang_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c47848", soil_dark_hex="#664c42", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.18

    # Diamond-cut silver-sapphire curtain glass for Greenland 303 Twin Towers
    for k in ("pa_glass", "bamboo_glass", "pa_steel"):
        if k in M and M[k] is not None:
            bpy.data.materials.remove(M[k], do_unlink=True)
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#24588a"),
        roughness=0.12,
        metallic=0.30,
        specular=0.84,
        coat=0.60,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#3e86b8"),
        roughness=0.13,
        metallic=0.28,
        specular=0.84,
        coat=0.58,
    )
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#edf2f7"),
        roughness=0.24,
        metallic=0.64,
        specular=0.72,
    )

    M.update({
        # Greenland 303 Plaza Podium & Gan River Edge
        "nc_granite": make_mat("Mat_NC_Granite", hex_col("#dadce0"), roughness=0.54, specular=0.26),
        "nc_gan_water": make_mat("Mat_NC_Gan_Water", hex_col("#2892a4"), roughness=0.12, metallic=0.10, specular=0.82, coat=0.66),

        # Tengwang Pavilion (Song Stone Terrace + Emerald Glazed Tile + Vermilion Columns + Gold Ornaments)
        "nc_terrace_stone": make_mat("Mat_NC_Terrace_Stone", hex_col("#8b8d92"), roughness=0.72, specular=0.18),
        "nc_marble_white": make_mat("Mat_NC_Marble_White", hex_col("#f3efe6"), roughness=0.52, specular=0.24),
        "nc_emerald_tile": make_mat("Mat_NC_Emerald_Tile", hex_col("#197c54"), roughness=0.30, metallic=0.18, specular=0.54, coat=0.38),
        "nc_vermilion": make_mat("Mat_NC_Vermilion", hex_col("#b4241e"), roughness=0.44, specular=0.26),
        "nc_gold_ornament": make_mat("Mat_NC_Gold_Ornament", hex_col("#ebb838"), roughness=0.28, metallic=0.70),

        # Wanshou Palace Gan-Style (赣派) White Wall, Horse-Head Gables & Terracotta Clay-Pot Steamer
        "nc_gan_white": make_mat("Mat_NC_Gan_White", hex_col("#f4f1ea"), roughness=0.62, specular=0.16),
        "nc_gan_tile": make_mat("Mat_NC_Gan_Tile", hex_col("#3d4450"), roughness=0.58, specular=0.24),
        "nc_gan_wood": make_mat("Mat_NC_Gan_Wood", hex_col("#54301e"), roughness=0.56),
        "nc_terracotta_pot": make_mat("Mat_NC_Terracotta_Pot", hex_col("#b85832"), roughness=0.52, specular=0.22),
        "nc_terracotta_dark": make_mat("Mat_NC_Terracotta_Dark", hex_col("#853c22"), roughness=0.56),
        "nc_soup_gold": make_mat("Mat_NC_Soup_Gold", hex_col("#f0b848"), roughness=0.28),

        # Signage (exact WebGL emissive contract names!)
        "nc_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#8f1c1c"), roughness=0.24, emission_strength=em_sign, image=textures["nc_main_sign"], image_emission=True),
        "nc_vert_sign": make_mat("Mat_PA_Sign", hex_col("#144d46"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["nc_vert_sign"], image_emission=True),
        "nc_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#0c2648"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["nc_cyan_sign"], image_emission=True),
        "nc_side_sign": make_mat("Mat_Neon_Pink", hex_col("#a61c2e"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["nc_side_sign"], image_emission=True),
        "nc_back_sign": make_mat("Mat_Neon_Purple", hex_col("#3e1e5c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["nc_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#c81e28"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Nanchang Metro & Signature Vehicles
        "nc_metro_red": make_mat("Mat_NC_Metro_Red", hex_col("#c81e28"), roughness=0.24, metallic=0.18, coat=0.48),
        "nc_taxi_jade": make_mat("Mat_NC_Taxi_Jade", hex_col("#1c8c64"), roughness=0.22, coat=0.58),
        "nc_shuttle_red": make_mat("Mat_NC_Shuttle_Red", hex_col("#c8262e"), roughness=0.24, coat=0.52),
        "nc_shuttle_cream": make_mat("Mat_NC_Shuttle_Cream", hex_col("#f5eedc"), roughness=0.28, coat=0.45),

        # Lush Fragrant Camphor Trees (香樟) with Warm Autumn-Gold Accents & Red Azalea
        "camphor_deep": make_mat("Mat_NC_Camphor_Deep", hex_col("#246e38"), roughness=0.60),
        "camphor_lush": make_mat("Mat_NC_Camphor_Lush", hex_col("#3b9248"), roughness=0.58),
        "camphor_gold": make_mat("Mat_NC_Camphor_Gold", hex_col("#e8ab2e"), roughness=0.52),
        "azalea_red": make_mat("Mat_NC_Azalea_Red", hex_col("#df2e48"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Nanchang Greenland 303 Twin Towers (南昌绿地303双子塔)
# ---------------------------------------------------------------------------
def build_diamond_cut_tower_mesh(name, z_base, z_top, half_w, mat, parent):
    """Build one iconic Nanchang 303 tapering chamfered-diamond glass skyscraper in bmesh."""
    bm = bmesh.new()
    # 5 vertical structural key sections capturing the crisp Greenland 303 diamond taper & beveled apex!
    sections = [
        # (z_frac, scale_xy, chamfer_ratio)
        (0.00, 1.00, 0.28),
        (0.32, 0.94, 0.30),
        (0.68, 0.80, 0.34),
        (0.89, 0.62, 0.38),
        (1.00, 0.26, 0.44),
    ]
    rings = []
    for zf, sc, ch in sections:
        z = z_base + (z_top - z_base) * zf
        a = half_w * sc
        b = a * (1.0 - ch)
        # 8-vertex chamfered octagonal diamond footprint
        pts = [
            (-b, -a), ( b, -a),
            ( a, -b), ( a,  b),
            ( b,  a), (-b,  a),
            (-a,  b), (-a, -b),
        ]
        rings.append([bm.verts.new((px, py, z)) for (px, py) in pts])

    bm.verts.ensure_lookup_table()
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(8):
            jn = (j + 1) % 8
            bm.faces.new([r0[j], r0[jn], r1[jn], r1[j]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_greenland_303_towers(root, M):
    # Centered at (-2.36, 1.18, 0.0), podium footprint 1.86 x 1.44 -> y_max = 1.90 <= 2.42!
    gg = make_empty("Landmark_Greenland_303_Twins", location=(-2.36, 1.18, 0.0), parent=root)

    # 1. Sleek Gan Riverfront Commercial Podium linking both 303 Twin Towers (z = 0.0 .. 0.56)
    box_obj("G303_Plinth", (0.0, 0.0, 0.06), (1.86, 1.42, 0.12), M["nc_granite"], bevel=0.020, parent=gg)
    box_obj("G303_Podium_Core", (0.0, 0.02, 0.32), (1.72, 1.20, 0.42), M["nc_granite"], bevel=0.026, parent=gg)
    # Glowing retail atrium glass wrapping all 4 sides
    box_obj("G303_Atrium_F", (0.0, -0.585, 0.32), (1.42, 0.032, 0.28), M["podium_glass"], bevel=0.006, parent=gg)
    box_obj("G303_Atrium_B", (0.0,  0.625, 0.32), (1.42, 0.032, 0.28), M["podium_glass"], bevel=0.006, parent=gg)
    box_obj("G303_Atrium_R", ( 0.865, 0.02, 0.32), (0.032, 0.88, 0.28), M["podium_glass"], bevel=0.006, parent=gg)
    box_obj("G303_Atrium_L", (-0.865, 0.02, 0.32), (0.032, 0.88, 0.28), M["podium_glass"], bevel=0.006, parent=gg)
    box_obj("G303_Podium_Roof", (0.0, 0.02, 0.54), (1.78, 1.26, 0.06), M["pa_steel"], bevel=0.014, parent=gg)
    # Central translucent sky-lobby bridge connecting the twin bases
    box_obj("G303_Bridge_Gl", (0.0, 0.02, 0.72), (0.50, 0.50, 0.30), M["bamboo_glass"], bevel=0.014, parent=gg)
    box_obj("G303_Bridge_Cap", (0.0, 0.02, 0.88), (0.54, 0.54, 0.04), M["pa_steel"], bevel=0.008, parent=gg)

    # 2. Twin Soaring Tapering Silver-Sapphire Diamond-Cut Skyscrapers (z = 0.54 .. 5.46)!
    z_base = 0.54
    half_w = 0.33
    rng = random.Random(7911)
    led_palette = [M["cbd_led_cyan"], M["cbd_led_magenta"], M["cbd_led_gold"]]

    for ti, (tag, tx, ty, z_top) in enumerate((
        ("TowerW", -0.46,  0.04, 5.46),
        ("TowerE",  0.46, -0.02, 5.46),
    )):
        tg = make_empty(f"G303_{tag}", location=(tx, ty, 0.0), parent=gg)
        build_diamond_cut_tower_mesh(f"G303_{tag}_Glass", z_base, z_top, half_w, M["pa_glass"], tg)

        # Helper for exact faceted outer dimensions at height fraction zf
        def dim_at(zf):
            if zf <= 0.32:
                sc = 1.00 - 0.06 * (zf / 0.32)
                ch = 0.28 + 0.02 * (zf / 0.32)
            elif zf <= 0.68:
                u = (zf - 0.32) / 0.36
                sc = 0.94 - 0.14 * u
                ch = 0.30 + 0.04 * u
            elif zf <= 0.89:
                u = (zf - 0.68) / 0.21
                sc = 0.80 - 0.18 * u
                ch = 0.34 + 0.04 * u
            else:
                u = (zf - 0.89) / 0.11
                sc = 0.62 - 0.36 * u
                ch = 0.38 + 0.06 * u
            a = half_w * sc
            b = a * (1.0 - ch)
            return a, b

        # 8 Vertical Tapering Silver-Steel Corner Facet Ribs!
        key_zfs = [0.00, 0.32, 0.68, 0.89, 1.00]
        for corner_i in range(8):
            pts = []
            for zf in key_zfs:
                a, b = dim_at(zf)
                a += 0.010
                b += 0.008
                ring_xy = [(-b, -a), (b, -a), (a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b)]
                px, py = ring_xy[corner_i]
                pts.append((px, py, z_base + (z_top - z_base) * zf))
            tube_curve(f"G303_{tag}_Rib_{corner_i}", pts, 0.016, M["pa_steel"], parent=tg, bevel_res=2)

        # World's Largest LED Light-Show Curtain Wall + Crisp Horizontal Steel Bands & Warm Windows!
        for li in range(1, 14):
            zf = li / 14.5
            z = z_base + (z_top - z_base) * zf
            a, b = dim_at(zf)
            a_o, b_o = a + 0.014, b + 0.011
            ring_pts = [
                (-b_o, -a_o, z), ( b_o, -a_o, z),
                ( a_o, -b_o, z), ( a_o,  b_o, z),
                ( b_o,  a_o, z), (-b_o,  a_o, z),
                (-a_o,  b_o, z), (-a_o, -b_o, z),
                (-b_o, -a_o, z),
            ]
            # Alternating signature Gan River LED Light-Show bands in Cyan / Magenta / Gold!
            if li in (3, 5, 7, 9, 11, 13):
                lmat = led_palette[(li + ti) % 3]
                tube_curve(f"G303_{tag}_LEDRing_{li}", ring_pts, 0.017, lmat, parent=tg, bevel_res=2)
            else:
                tube_curve(f"G303_{tag}_SteelRing_{li}", ring_pts, 0.011, M["pa_steel"], parent=tg, bevel_res=2)

            # Diagonal diamond LED chevrons on the signature mid-tower show zone (front -Y & right +X)!
            if li in (4, 6, 8, 10):
                zf_next = (li + 1) / 14.5
                z_next = z_base + (z_top - z_base) * zf_next
                a2, b2 = dim_at(zf_next)
                a2 += 0.015
                b2 += 0.012
                cmat = led_palette[(li + ti + 1) % 3]
                # Front -Y chevron
                tube_curve(f"G303_{tag}_ChevF_{li}", [(-b_o, -a_o, z), (0.0, -a2, z_next), (b_o, -a_o, z)], 0.014, cmat, parent=tg, bevel_res=2)
                # Right +X chevron
                tube_curve(f"G303_{tag}_ChevR_{li}", [(a_o, -b_o, z), (a2, 0.0, z_next), (a_o, b_o, z)], 0.014, cmat, parent=tg, bevel_res=2)

            # Glowing warm office window bands on all 4 main faces
            if li <= 12:
                z_win = z - 0.14
                span = max(b * 1.45, 0.14)
                for ftag, loc, dims in (
                    ("F", (0.0, -a - 0.004, z_win), (span, 0.014, 0.068)),
                    ("B", (0.0,  a + 0.004, z_win), (span, 0.014, 0.068)),
                    ("R", ( a + 0.004, 0.0, z_win), (0.014, span, 0.068)),
                    ("L", (-a - 0.004, 0.0, z_win), (0.014, span, 0.068)),
                ):
                    if rng.random() < 0.68:
                        wmat = M["window_lit_warm"] if (li + ti) % 2 == 0 else M["window_lit_soft"]
                        box_obj(f"G303_{tag}_Win_{ftag}_{li}", loc, dims, wmat, bevel=0.002, parent=tg)

        # Glowing Diamond Crown Lantern & Spire Finial (z = 5.15 .. 5.64)!
        cyl_obj(f"G303_{tag}_CrownGlass", (0.0, 0.0, z_top - 0.16), 0.14, 0.26, M["bamboo_glass"], vertices=8, radius2=0.08, rotation=(0, 0, math.pi / 8.0), parent=tg)
        cyl_obj(f"G303_{tag}_CrownGlow",  (0.0, 0.0, z_top + 0.02), 0.095, 0.07, M["bamboo_crown"], vertices=8, radius2=0.03, rotation=(0, 0, math.pi / 8.0), parent=tg)
        cyl_obj(f"G303_{tag}_Spire",      (0.0, 0.0, z_top + 0.14), 0.016, 0.20, M["pa_steel"], vertices=10, radius2=0.005, parent=tg)
        sphere_obj(f"G303_{tag}_Beacon",  (0.0, 0.0, z_top + 0.24), 0.024, M["cbd_led_gold"], subdivisions=2, parent=tg)

    return gg


# ---------------------------------------------------------------------------
# Landmark #2: Pavilion of Prince Teng / Tengwang Pavilion (滕王阁)
# ---------------------------------------------------------------------------
def build_tengwang_eave_tier(name, z_base, body_w, body_d, body_h, eave_w, eave_d, eave_h, M, parent, is_top=False):
    """Build one Song-style vermilion-colonnade & emerald-glazed upturned flying-eave tier of Tengwang Pavilion."""
    tg = make_empty(name, location=(0.0, 0.0, z_base), parent=parent)

    # 1. White Marble Viewing Balcony Deck & Vermilion Balustrade (平座)
    balc_w, balc_d = body_w + 0.20, body_d + 0.20
    box_obj(f"{name}_Deck", (0.0, 0.0, 0.035), (balc_w, balc_d, 0.07), M["nc_marble_white"], bevel=0.012, parent=tg)
    for stag, loc, dims in (
        ("F", (0.0, -balc_d / 2.0 + 0.02, 0.115), (balc_w, 0.032, 0.10)),
        ("B", (0.0,  balc_d / 2.0 - 0.02, 0.115), (balc_w, 0.032, 0.10)),
        ("R", ( balc_w / 2.0 - 0.02, 0.0, 0.115), (0.032, balc_d, 0.10)),
        ("L", (-balc_w / 2.0 + 0.02, 0.0, 0.115), (0.032, balc_d, 0.10)),
    ):
        box_obj(f"{name}_Rail_{stag}", loc, dims, M["nc_vermilion"], bevel=0.005, parent=tg)

    # 2. Inner Warm Floodlit Song Hall Core + Vermilion Colonnade Pillars
    box_obj(f"{name}_HallCore", (0.0, 0.0, 0.07 + body_h / 2.0), (body_w - 0.10, body_d - 0.10, body_h), M["nc_vermilion"], bevel=0.012, parent=tg)
    # Warm glowing golden palace lattice windows on all 4 facades!
    win_h = body_h * 0.64
    win_z = 0.07 + body_h * 0.50
    for stag, loc, dims in (
        ("F", (0.0, -(body_d - 0.10) / 2.0 - 0.008, win_z), ((body_w - 0.24), 0.024, win_h)),
        ("B", (0.0,  (body_d - 0.10) / 2.0 + 0.008, win_z), ((body_w - 0.24), 0.024, win_h)),
        ("R", ( (body_w - 0.10) / 2.0 + 0.008, 0.0, win_z), (0.024, (body_d - 0.24), win_h)),
        ("L", (-(body_w - 0.10) / 2.0 - 0.008, 0.0, win_z), (0.024, (body_d - 0.24), win_h)),
    ):
        box_obj(f"{name}_Win_{stag}", loc, dims, M["window_lit_warm"] if stag in ("F", "R") else M["window_lit_soft"], bevel=0.004, parent=tg)

    # Perimeter Vermilion Columns
    for cx in (-body_w / 2.0 + 0.02, 0.0, body_w / 2.0 - 0.02):
        for cy in (-body_d / 2.0 + 0.02, body_d / 2.0 - 0.02):
            cyl_obj(f"{name}_Col_{cx:.2f}_{cy:.2f}", (cx, cy, 0.07 + body_h / 2.0), 0.024, body_h, M["nc_vermilion"], vertices=10, parent=tg)

    # Warm Golden Floodlit Dougong Cornice Ring under the Emerald Eaves!
    z_eave = 0.07 + body_h
    box_obj(f"{name}_DougongGold", (0.0, 0.0, z_eave + 0.025), (body_w + 0.08, body_d + 0.08, 0.055), M["cbd_led_gold"], bevel=0.008, parent=tg)

    # 3. Dramatic Emerald-Green Glazed Sweeping Eave Roof + 4 Upturned Flying Eave Corners (飞檐翘角)!
    bm = bmesh.new()
    hw_b, hd_b = eave_w / 2.0, eave_d / 2.0
    hw_t = (0.14 if is_top else body_w * 0.44)
    hd_t = (0.06 if is_top else body_d * 0.44)
    # Build 2-stage concave sweeping Song roof curve: flared skirt -> steeper upper slope!
    z0 = z_eave + 0.03
    z1 = z_eave + 0.03 + eave_h * 0.42
    z2 = z_eave + 0.03 + eave_h
    hw_m, hd_m = (hw_b * 0.72 + hw_t * 0.28), (hd_b * 0.72 + hd_t * 0.28)

    r0 = [bm.verts.new((-hw_b, -hd_b, z0 + 0.05)), bm.verts.new((hw_b, -hd_b, z0 + 0.05)),
          bm.verts.new((hw_b,  hd_b, z0 + 0.05)), bm.verts.new((-hw_b,  hd_b, z0 + 0.05))]
    r1 = [bm.verts.new((-hw_m, -hd_m, z1)), bm.verts.new((hw_m, -hd_m, z1)),
          bm.verts.new((hw_m,  hd_m, z1)), bm.verts.new((-hw_m,  hd_m, z1))]
    r2 = [bm.verts.new((-hw_t, -hd_t, z2)), bm.verts.new((hw_t, -hd_t, z2)),
          bm.verts.new((hw_t,  hd_t, z2)), bm.verts.new((-hw_t,  hd_t, z2))]
    bm.verts.ensure_lookup_table()
    for ra, rb in ((r0, r1), (r1, r2)):
        for j in range(4):
            jn = (j + 1) % 4
            bm.faces.new([ra[j], ra[jn], rb[jn], rb[j]])
    bm.faces.new(list(reversed(r0)))
    bm.faces.new(r2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_EmeraldRoof", bm, M["nc_emerald_tile"], parent=tg, smooth=False)

    # 4 Sculpted Golden Upturned Flying Eave Hip Ribs (飞檐翘角脊)!
    for ci, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        hip_pts = [
            (sx * hw_t, sy * hd_t, z2 + 0.015),
            (sx * hw_m, sy * hd_m, z1 + 0.015),
            (sx * hw_b, sy * hd_b, z0 + 0.055),
            (sx * (hw_b + 0.085), sy * (hd_b + 0.085), z0 + 0.135),  # Iconic upturned Song flying tip!
        ]
        tube_curve(f"{name}_FlyEave_{ci}", hip_pts, 0.018, M["nc_gold_ornament"], parent=tg, bevel_res=3)

    if is_top:
        # Majestic Golden Song Roof Ridge + Dragon Finials (正脊吻兽 & 宝顶)!
        box_obj(f"{name}_GoldRidge", (0.0, 0.0, z2 + 0.045), (hw_t * 2.35, 0.085, 0.075), M["cbd_led_gold"], bevel=0.012, parent=tg)
        for rx in (-hw_t * 1.15, hw_t * 1.15):
            box_obj(f"{name}_Chiwen_{rx:.2f}", (rx, 0.0, z2 + 0.105), (0.075, 0.09, 0.11), M["nc_gold_ornament"], bevel=0.010, parent=tg)
        # Central gilded lotus treasure finial (宝顶)
        cyl_obj(f"{name}_BaoBase", (0.0, 0.0, z2 + 0.11), 0.068, 0.07, M["nc_gold_ornament"], vertices=12, radius2=0.036, parent=tg)
        sphere_obj(f"{name}_BaoOrb", (0.0, 0.0, z2 + 0.18), 0.048, M["cbd_led_gold"], subdivisions=2, parent=tg)
        cyl_obj(f"{name}_BaoTip", (0.0, 0.0, z2 + 0.27), 0.016, 0.14, M["cbd_led_gold"], vertices=10, radius2=0.004, parent=tg)

    return tg


def build_tengwang_pavilion(root, M):
    # Centered at (0.26, 1.48, 0.0), footprint 1.54 x 1.44 -> y_max = 2.20 <= 2.45!
    pg = make_empty("Landmark_Tengwang_Pavilion", location=(0.26, 1.48, 0.0), parent=root)

    # 1. Gan Riverfront Edge & Towering Song-Style Trapezoidal Stone City-Wall Terrace (z = 0.0 .. 0.92)!
    box_obj("TWG_WaterDeck", (0.0, 0.0, 0.045), (1.54, 1.44, 0.09), M["nc_marble_white"], bevel=0.016, parent=pg)
    box_obj("TWG_GanWater", (0.06, -0.06, 0.098), (1.38, 1.28, 0.024), M["nc_gan_water"], bevel=0.004, parent=pg)

    # Towering 2-tier tapering granite terrace ("高台建筑" hallmark of Tengwang Pavilion!)
    box_obj("TWG_Terrace_L1", (0.0, 0.02, 0.34), (1.32, 1.22, 0.48), M["nc_terrace_stone"], bevel=0.022, parent=pg)
    box_obj("TWG_Terrace_L2", (0.0, 0.02, 0.72), (1.16, 1.08, 0.32), M["nc_terrace_stone"], bevel=0.018, parent=pg)
    box_obj("TWG_Terrace_Cap", (0.0, 0.02, 0.90), (1.24, 1.16, 0.075), M["nc_marble_white"], bevel=0.014, parent=pg)

    # Carved white marble terrace parapet railing & grand ceremonial front staircase
    for stag, loc, dims in (
        ("F", (0.0, -0.54, 0.98), (1.20, 0.04, 0.11)),
        ("B", (0.0,  0.58, 0.98), (1.20, 0.04, 0.11)),
        ("R", ( 0.58, 0.02, 0.98), (0.04, 1.12, 0.11)),
        ("L", (-0.58, 0.02, 0.98), (0.04, 1.12, 0.11)),
    ):
        box_obj(f"TWG_MarbleRail_{stag}", loc, dims, M["nc_marble_white"], bevel=0.006, parent=pg)

    # Arched stone gateway on terrace front + grand cascading marble stairs
    box_obj("TWG_GateFrame", (0.0, -0.59, 0.36), (0.34, 0.06, 0.40), M["nc_marble_white"], bevel=0.010, parent=pg)
    box_obj("TWG_GateGlow",  (0.0, -0.605, 0.34), (0.22, 0.035, 0.32), M["window_lit_warm"], bevel=0.006, parent=pg)
    for si in range(5):
        sy = -0.66 + si * 0.045
        sz = 0.12 + si * 0.08
        box_obj(f"TWG_StairL_{si}", (-0.36, sy, sz), (0.20, 0.10, 0.08), M["nc_marble_white"], bevel=0.006, parent=pg)
        box_obj(f"TWG_StairR_{si}", ( 0.36, sy, sz), (0.20, 0.10, 0.08), M["nc_marble_white"], bevel=0.006, parent=pg)

    # 2. Triple-Tier Grand Song Pavilion with Emerald-Green Glazed Upturned Flying Eaves (z = 0.92 .. 3.42)!
    # Tier 1 (z = 0.92 .. 1.72)
    build_tengwang_eave_tier("TWG_Tier1", 0.92, 0.96, 0.88, 0.46, 1.38, 1.28, 0.34, M, pg, is_top=False)
    # Tier 2 (z = 1.72 .. 2.46)
    build_tengwang_eave_tier("TWG_Tier2", 1.72, 0.78, 0.72, 0.42, 1.16, 1.08, 0.30, M, pg, is_top=False)
    # Tier 3 & Grand Xieshan Crown Roof + Gold Finial (z = 2.46 .. 3.44)
    build_tengwang_eave_tier("TWG_Tier3", 2.46, 0.58, 0.54, 0.34, 0.94, 0.86, 0.34, M, pg, is_top=True)

    return pg


# ---------------------------------------------------------------------------
# Hero Street Building: Wanshou Palace Clay-Pot Soup & Rice Noodle Shop (万寿宫瓦罐汤拌粉铺)
# ---------------------------------------------------------------------------
def build_wanshou_gan_shophouse(root, M):
    # Centered at (-0.36, -0.20, 0.0), W = 2.10, D = 1.08 -> front wall y = -0.74, back wall y = +0.34
    # Eaves, clay-pot steamer, tables & lanterns strictly inside y >= -1.12 (road curb y = -1.18)!
    wg = make_empty("Hero_Wanshou_Shophouse", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.10, 1.08
    H_g, H_u = 0.78, 0.86

    # 1. Ground Floor: Warm Dark-Timber Gan Shophouse + Glowing Soup & Rice Noodle Kitchen
    box_obj("NC_Ground_Core", (0.0, 0.12, H_g / 2.0), (W - 0.12, D - 0.24, H_g), M["nc_gan_white"], bevel=0.018, parent=wg)
    box_obj("NC_Shop_WinL", (-0.54, -0.29, 0.42), (0.64, 0.042, 0.48), M["shop_interior"], bevel=0.008, parent=wg)
    box_obj("NC_Shop_WinR", ( 0.54, -0.29, 0.42), (0.64, 0.042, 0.48), M["podium_glass"], bevel=0.008, parent=wg)
    # Dark wood carved lattice bars
    for wx in (-0.54, 0.54):
        box_obj(f"NC_LatH_{wx:.2f}", (wx, -0.314, 0.42), (0.64, 0.016, 0.022), M["nc_gan_wood"], bevel=0.003, parent=wg)
        for dx in (-0.16, 0.0, 0.16):
            box_obj(f"NC_LatV_{wx:.2f}_{dx:.2f}", (wx + dx, -0.314, 0.42), (0.020, 0.016, 0.48), M["nc_gan_wood"], bevel=0.003, parent=wg)
    box_obj("NC_Shop_Door", (0.0, -0.30, 0.36), (0.30, 0.045, 0.62), M["nc_gan_wood"], bevel=0.008, parent=wg)
    box_obj("NC_Shop_DoorGl", (0.0, -0.318, 0.42), (0.22, 0.022, 0.40), M["shop_interior"], bevel=0.004, parent=wg)

    # 4 Carved Timber Pillars & Sloped Dark-Tile Front Eave (outer edge y_local = -0.73 -> y_world = -0.93 >= -1.12!)
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        cyl_obj(f"NC_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0 + 0.02), 0.048, H_g - 0.04, M["nc_gan_wood"], vertices=12, parent=wg)
        cyl_obj(f"NC_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.05), 0.078, 0.10, M["nc_terrace_stone"], vertices=12, parent=wg)
    box_obj("NC_LowerEave", (0.0, -D / 2.0 - 0.08, H_g - 0.03), (W + 0.12, 0.24, 0.052), M["nc_gan_tile"], bevel=0.010, rotation=(math.radians(22), 0, 0), parent=wg)

    # Signature Nanchang Terracotta Giant Clay-Pot Soup Steamer Urn (大瓦缸) + Mini Clay Pots (瓦罐)!
    ux, uy = -0.18, -D / 2.0 - 0.06
    cyl_obj("NC_BigUrn_Base", (ux, uy, 0.04), 0.088, 0.08, M["nc_terrace_stone"], vertices=14, parent=wg)
    sphere_obj("NC_BigUrn_Body", (ux, uy, 0.17), (0.105, 0.105, 0.125), M["nc_terracotta_pot"], subdivisions=2, parent=wg)
    cyl_obj("NC_BigUrn_Rim", (ux, uy, 0.28), 0.088, 0.032, M["nc_terracotta_dark"], vertices=14, parent=wg)
    cyl_obj("NC_BigUrn_Lid", (ux, uy, 0.31), 0.082, 0.026, M["nc_gan_wood"], vertices=14, parent=wg)
    # Two mini terracotta soup crocks beside the giant urn
    for pi, (px, py) in enumerate(((0.84, -D / 2.0 - 0.05), (0.93, -D / 2.0 - 0.07))):
        sphere_obj(f"NC_MiniPot_{pi}", (px, py, 0.055), (0.044, 0.044, 0.052), M["nc_terracotta_pot"], subdivisions=2, parent=wg)
        cyl_obj(f"NC_MiniPotCap_{pi}", (px, py, 0.108), 0.030, 0.016, M["nc_soup_gold"], vertices=10, parent=wg)

    # Cozy Outdoor Nanchang Clay-Pot Soup & Rice Noodle Tables (y_world = -0.87 >= -1.12!)
    for idx, tx in enumerate((-0.66, 0.44)):
        ty = -D / 2.0 - 0.13
        box_obj(f"NC_TableTop_{idx}", (tx, ty, 0.195), (0.20, 0.18, 0.024), M["nc_gan_wood"], bevel=0.006, parent=wg)
        cyl_obj(f"NC_TableLeg_{idx}", (tx, ty, 0.098), 0.020, 0.18, M["nc_gan_wood"], vertices=10, parent=wg)
        # Mini terracotta clay soup pot + Nanchang mixed rice-noodle bowl
        sphere_obj(f"NC_TablePot_{idx}", (tx - 0.036, ty, 0.228), (0.028, 0.028, 0.032), M["nc_terracotta_pot"], subdivisions=2, parent=wg)
        cyl_obj(f"NC_TableBowl_{idx}", (tx + 0.036, ty, 0.222), 0.034, 0.028, M["nc_gan_white"], vertices=12, radius2=0.024, parent=wg)
        for dx in (-0.135, 0.135):
            cyl_obj(f"NC_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, M["stool_red"], vertices=12, parent=wg)

    # 2. Upper Floor: Crisp White-Wall Gan-Style Shophouse + Carved Lattice Windows
    z_u = H_g + H_u / 2.0
    box_obj("NC_Upper_Core", (0.0, 0.04, z_u), (W - 0.04, D - 0.08, H_u), M["nc_gan_white"], bevel=0.018, parent=wg)
    box_obj("NC_Mid_Band", (0.0, 0.02, H_g + 0.02), (W + 0.02, D + 0.02, 0.055), M["nc_gan_tile"], bevel=0.010, parent=wg)

    for bi, bx in enumerate((-0.64, 0.0, 0.64)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"NC_UpWinFrame_{bi}", (bx, -D / 2.0 + 0.05, z_u + 0.06), (0.42, 0.040, 0.46), M["nc_gan_wood"], bevel=0.008, parent=wg)
        box_obj(f"NC_UpWinGl_{bi}", (bx, -D / 2.0 + 0.032, z_u + 0.06), (0.32, 0.022, 0.36), wmat, bevel=0.004, parent=wg)
        box_obj(f"NC_UpWinMull_{bi}", (bx, -D / 2.0 + 0.022, z_u + 0.06), (0.020, 0.016, 0.36), M["nc_gan_wood"], bevel=0.003, parent=wg)
        box_obj(f"NC_UpWinSill_{bi}", (bx, -D / 2.0 + 0.02, z_u - 0.17), (0.48, 0.065, 0.036), M["nc_gan_tile"], bevel=0.006, parent=wg)

    # Right Side Elevation (facing Road B): Classic Gan-style carved window on crisp white wall
    box_obj("NC_SideWin_U", (W / 2.0 - 0.01, 0.04, z_u + 0.06), (0.040, 0.42, 0.44), M["nc_gan_wood"], bevel=0.008, parent=wg)
    box_obj("NC_SideGl_U",  (W / 2.0 + 0.002, 0.04, z_u + 0.06), (0.022, 0.32, 0.34), M["window_lit_warm"], bevel=0.004, parent=wg)
    box_obj("NC_SideWin_G", (W / 2.0 - 0.04, 0.12, 0.40), (0.04, 0.42, 0.46), M["podium_glass"], bevel=0.008, parent=wg)

    # 3. Iconic Gan-Style Stepped Horse-Head Gables (马头墙) + Dark-Tile Pitched Roof!
    z_r = H_g + H_u + 0.03
    box_obj("NC_Roof_Front", (0.0, -0.22, z_r + 0.15), (W - 0.16, 0.66, 0.068), M["nc_gan_tile"], bevel=0.014, rotation=(math.radians(24), 0, 0), parent=wg)
    box_obj("NC_Roof_Back",  (0.0,  0.28, z_r + 0.15), (W - 0.16, 0.66, 0.068), M["nc_gan_tile"], bevel=0.014, rotation=(math.radians(-24), 0, 0), parent=wg)
    box_obj("NC_Roof_Ridge", (0.0,  0.03, z_r + 0.30), (W - 0.14, 0.09, 0.08), M["nc_gan_tile"], bevel=0.012, parent=wg)

    # Twin Dramatic 3-Step White-Wall Horse-Head Gables (马头墙) crowning both left & right ends!
    for side_tag, sx in (("L", -W / 2.0 + 0.02), ("R", W / 2.0 - 0.02)):
        # Step 1 (outermost lower wings)
        box_obj(f"NC_Matou1_{side_tag}", (sx, 0.03, z_r + 0.12), (0.11, D + 0.06, 0.24), M["nc_gan_white"], bevel=0.012, parent=wg)
        box_obj(f"NC_Matou1Cap_{side_tag}", (sx, 0.03, z_r + 0.25), (0.17, D + 0.10, 0.045), M["nc_gan_tile"], bevel=0.008, parent=wg)
        # Step 2 (middle raised step)
        box_obj(f"NC_Matou2_{side_tag}", (sx, 0.03, z_r + 0.26), (0.11, D * 0.68, 0.24), M["nc_gan_white"], bevel=0.012, parent=wg)
        box_obj(f"NC_Matou2Cap_{side_tag}", (sx, 0.03, z_r + 0.39), (0.17, D * 0.72, 0.045), M["nc_gan_tile"], bevel=0.008, parent=wg)
        # Step 3 (central proud peak!)
        box_obj(f"NC_Matou3_{side_tag}", (sx, 0.03, z_r + 0.40), (0.11, D * 0.34, 0.20), M["nc_gan_white"], bevel=0.012, parent=wg)
        box_obj(f"NC_Matou3Cap_{side_tag}", (sx, 0.03, z_r + 0.51), (0.18, D * 0.38, 0.048), M["nc_gan_tile"], bevel=0.008, parent=wg)

    # 4. Crisp Chinese Signboards via sign_box!
    sign_box("Sign_NC_Main", (0.0, -D / 2.0 - 0.065, H_g + 0.07), (1.16, 0.07, 0.34), M["nc_main_sign"], M["nc_gold_ornament"], face_axis="y", parent=wg)
    sign_box("Sign_NC_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.48), (0.28, 0.08, 0.76), M["nc_vert_sign"], M["nc_gan_wood"], face_axis="y", parent=wg)
    for bz in (H_g + 0.26, H_g + 0.70):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=wg)
    sign_box("Sign_NC_Cyan", (W / 2.0 + 0.34, -0.44, H_g + 0.76), (0.56, 0.072, 0.25), M["nc_cyan_sign"], M["metal_dark"], face_axis="y", parent=wg)
    for bz in (H_g + 0.68, H_g + 0.84):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.44, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=wg)
    sign_box("Sign_NC_Side", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.62, 0.26), M["nc_side_sign"], M["nc_gold_ornament"], face_axis="x", parent=wg)

    # 5. Back Elevation 360° Craft (Windows, Timber Door, AC Units & 洪城 Courtyard Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"NC_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.28, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=wg)
        box_obj(f"NC_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.34, 0.06, 0.036), M["nc_gan_tile"], bevel=0.006, parent=wg)
    box_obj("NC_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["nc_gan_wood"], bevel=0.008, parent=wg)
    box_obj("NC_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["nc_terrace_stone"], bevel=0.006, parent=wg)
    sign_box("Sign_NC_Back", (0.28, D / 2.0 + 0.06, 0.80), (0.58, 0.065, 0.25), M["nc_back_sign"], M["nc_gold_ornament"], face_axis="y", parent=wg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"NC_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=wg)
        cyl_obj(f"NC_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=wg)

    # 6. Four Swaying Red Silk Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.13, H_g - 0.07), parent=wg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["nc_gold_ornament"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["nc_gold_ornament"], vertices=10, parent=lg)

    return wg


# ---------------------------------------------------------------------------
# Nanchang Street Features: Gan-Style Left Shelter (-2.25, -3.25), '洪城' Totem & Camphor Trees
# ---------------------------------------------------------------------------
def build_nanchang_street_features(root, M):
    fg = make_empty("Nanchang_Street_Features", parent=root)

    # 1. Gan-Style White-Wall & Grey-Tile Bus Shelter on LEFT sidewalk (-2.25, -3.25)
    shg = make_empty("NC_Gan_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.28, 0.48, 0.04), M["nc_terrace_stone"], bevel=0.01, parent=shg)
    for px in (-0.54, 0.54):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.16, 0.44), 0.026, 0.86, M["nc_gan_wood"], vertices=12, parent=shg)
    # Pitched dark Gan-tile shelter roof + miniature stepped white horse-head gable end trims!
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.90), (1.36, 0.32, 0.050), M["nc_gan_tile"], bevel=0.014, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.12, 0.90), (1.36, 0.32, 0.050), M["nc_gan_tile"], bevel=0.014, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.01, 0.97), (1.40, 0.075, 0.056), M["nc_gan_tile"], bevel=0.010, parent=shg)
    for sx in (-0.67, 0.67):
        box_obj(f"Shelter_GanEnd_{sx:.2f}", (sx, -0.01, 0.91), (0.048, 0.48, 0.14), M["nc_gan_white"], bevel=0.008, parent=shg)
    # Illuminated Transit Map Box
    box_obj("Shelter_BackFrame", (0.0, -0.18, 0.46), (1.00, 0.060, 0.58), M["nc_gan_white"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.145, 0.47), (0.88, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.215, 0.47), (0.88, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    # Timber bench
    box_obj("Shelter_BenchSeat", (0.0, 0.05, 0.17), (0.84, 0.17, 0.036), M["nc_gan_wood"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.05, 0.09), (0.04, 0.13, 0.15), M["nc_terrace_stone"], bevel=0.005, parent=shg)

    # 2. Nanchang Metro Hero-City Crimson '洪城' Totem at (-2.12, -0.94)
    mg = make_empty("NC_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["nc_metro_red"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["nc_metro_red"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["nc_gan_white"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["nc_metro_red"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Fragrant Camphor Trees (香樟) with Warm Autumn-Gold Accents — zero collisions!
    camphor_mats = [M["camphor_deep"], M["camphor_lush"], M["camphor_deep"], M["camphor_gold"]]
    build_tree_generic("Tree_NC_Camphor_BackLeft",  (-3.28, -0.22, 0.0), 0.96, M["tree_bark"], camphor_mats, M, fg, bloom_mat=M["camphor_gold"], seed=7911, style="round")
    build_tree_generic("Tree_NC_Camphor_RightMid",  ( 3.46,  1.28, 0.0), 0.94, M["tree_bark"], camphor_mats, M, fg, bloom_mat=M["camphor_gold"], seed=7912, style="round")
    build_tree_generic("Tree_NC_Camphor_RightFront",( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], camphor_mats, M, fg, bloom_mat=M["camphor_gold"], seed=7913, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_nanchang_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_nanchang_textures()
    M = create_nanchang_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=791, bush_accent_mat=M["azalea_red"])
    build_greenland_303_towers(root, M)
    build_tengwang_pavilion(root, M)
    build_wanshou_gan_shophouse(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["nc_metro_red"],
        portal_accent_mat=M["nc_metro_red"],
        flower_mats=[M["azalea_red"], M["camphor_gold"], M["nc_gan_white"]],
        seed=792,
    )
    build_nanchang_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["nc_emerald_tile"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Nanchang Vehicles:
    #   - Jade-Green & White Nanchang Taxi (南昌翡翠绿白出租车)
    #   - Crimson-Red & Cream Gan River Shuttle (赣江红白观光小巴)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["nc_taxi_jade"],    M["car_white"],        M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["nc_shuttle_red"],  M["nc_shuttle_cream"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.18, 2.05, 6.22), loc2=(1.62, 2.55, 4.78))

    setup_studio_and_export(
        root,
        city_slug="nanchang",
        opts=opts,
        sky_top="#76b2ea",
        sky_mid="#d0e6f8",
        sky_bot="#f3eee3",
        ortho_scale=13.6,
        target_z=1.80,
    )


if __name__ == "__main__":
    build_nanchang_diorama()
