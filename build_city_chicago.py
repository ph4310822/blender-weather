"""Chicago (芝加哥) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Willis Tower / Sears Tower (威利斯大厦) — unmistakable matte black-aluminum & bronze-glass
                9-tube bundled stepped skyscraper (z = 0..5.64) stepping cleanly at 50/66/90/108 floors with
                glowing warm office window grid bands (Mat_Window_Lit_Warm), 103rd-floor Skydeck glass ledge,
                and twin tall white broadcast antennas (Mat_CBD_LED_Cyan)
  - Back-Right: John Hancock Center / 875 N Michigan (约翰汉考克中心) — sleek tapering trapezoidal dark-charcoal
                skyscraper (z = 0..3.88, y_max <= 2.26) with bold external diagonal X-bracing steel trusses on
                every face, glowing white crown ring, twin white spires, PLUS a gleaming mirror-chrome Cloud Gate
                ("The Bean") sculpture on its front plaza
  - Front-Ctr:  Loop / River North Red-Brick Jazz Club & Deep-Dish Pizzeria (CHICAGO / JAZZ CLUB / PIZZA / THE LOOP / MICHIGAN)
                — classic Chicago terracotta-brick corner building with vintage glowing marquee (Mat_Neon_Pink /
                Mat_Neon_Yellow), dark burgundy awning (y >= -1.12), warm glowing jazz club windows, sidewalk
                deep-dish pizza tables, 360° back elevation with vintage iron fire-escape accents, and 4 bronze lanterns
  - Elevated:   CTA "L" Silver-Stainless elevated train with iconic red-white-blue stripes + golden-green Midwest planters
  - Street:     Blue-and-red 'L' CTA metro totem, vintage dark-green iron CTA bus shelter on RIGHT sidewalk (3.44, 1.08),
                golden-green Midwest oak trees, classic Chicago Yellow Cab (Anim_Car_Taxi),
                and Navy-and-White CTA shuttle van (Anim_Car_KeiVan)

Outputs:
  models/chicago.blend, models/chicago.glb, models/chicago_preview.png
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
# Procedural Textures & Crisp CoreText Chicago Signage
# ---------------------------------------------------------------------------
def generate_chicago_textures():
    textures = generate_common_textures(seed=312, sidewalk_tint=(0.79, 0.79, 0.80))

    # 1. Main Theater Marquee Fascia (Mat_Qilou_Sign): CHICAGO
    textures["chi_main_sign"] = make_cjk_sign_image(
        "Tex_CHI_Main_Sign",
        "CHICAGO",
        bg_hex="#8e1226",
        fg_hex="#ffe87c",
        border_hex="#f7c842",
        width=512,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 2. Left Projecting Vintage Neon (Mat_Neon_Pink): JAZZ CLUB
    textures["chi_jazz_sign"] = make_cjk_sign_image(
        "Tex_CHI_Jazz_Sign",
        "JAZZ CLUB",
        bg_hex="#181844",
        fg_hex="#ff72c6",
        border_hex="#ff4ca8",
        width=480,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 3. Right Projecting Vintage Marquee (Mat_Neon_Yellow): PIZZA
    textures["chi_pizza_sign"] = make_cjk_sign_image(
        "Tex_CHI_Pizza_Sign",
        "PIZZA",
        bg_hex="#7c1824",
        fg_hex="#ffea62",
        border_hex="#ffba38",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_PA_Sign): THE LOOP
    textures["chi_side_sign"] = make_cjk_sign_image(
        "Tex_CHI_Side_Sign",
        "THE LOOP",
        bg_hex="#16468a",
        fg_hex="#fff4d8",
        border_hex="#5ec2f7",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Cyan): MICHIGAN
    textures["chi_back_sign"] = make_cjk_sign_image(
        "Tex_CHI_Back_Sign",
        "MICHIGAN",
        bg_hex="#12304e",
        fg_hex="#74f6ff",
        border_hex="#3ae0f5",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 6. Chicago CTA "L" Metro Totem (Mat_Metro_Logo): L
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_CHI_CTA_L",
        "L",
        bg_hex="#144a9c",
        fg_hex="#ffffff",
        border_hex="#e62834",
    )
    return textures


def replace_mat(name, *args, **kwargs):
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name], do_unlink=True)
    return make_mat(name, *args, **kwargs)


def create_chicago_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#b67f4d", soil_dark_hex="#554a44", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Willis Tower dark bronze-charcoal glass & John Hancock sleek dark charcoal glass
    M["pa_glass"] = replace_mat(
        "Mat_PA_Glass",
        hex_col("#242220"),
        roughness=0.14,
        metallic=0.38,
        specular=0.82,
        coat=0.58,
    )
    M["bamboo_glass"] = replace_mat(
        "Mat_Bamboo_Glass",
        hex_col("#1f2730"),
        roughness=0.14,
        metallic=0.34,
        specular=0.80,
        coat=0.55,
    )
    M["pa_steel"] = replace_mat(
        "Mat_PA_Steel",
        hex_col("#f0f3f8"),
        roughness=0.24,
        metallic=0.52,
        specular=0.72,
    )
    # Iconic CTA "L" brushed stainless-steel train body!
    M["train_body"] = replace_mat(
        "Mat_Train_Body",
        hex_col("#cfd6df"),
        roughness=0.20,
        metallic=0.78,
        specular=0.80,
        coat=0.40,
    )

    M.update({
        # Willis Tower & John Hancock Matte Black Steel / Structural Trusses / Cloud Gate Chrome
        "chi_black_steel": make_mat("Mat_CHI_Black_Steel", hex_col("#1a1d22"), roughness=0.42, metallic=0.58, specular=0.48),
        "chi_truss_steel": make_mat("Mat_CHI_Truss_Steel", hex_col("#46505e"), roughness=0.30, metallic=0.72, specular=0.68),
        "chi_granite": make_mat("Mat_CHI_Granite", hex_col("#c8c6c2"), roughness=0.58, specular=0.24),
        "chi_granite_dark": make_mat("Mat_CHI_Granite_Dark", hex_col("#5a5f68"), roughness=0.60),
        "chi_chrome_bean": make_mat("Mat_CHI_Chrome_Bean", hex_col("#e6ecf4"), roughness=0.05, metallic=0.96, specular=0.95, coat=0.82),

        # Loop / River North Terracotta Brick, Bedford Limestone, Burgundy Awning & Bronze
        "chi_brick": make_mat("Mat_CHI_Brick", hex_col("#a64030"), roughness=0.70, specular=0.18),
        "chi_brick_dark": make_mat("Mat_CHI_Brick_Dark", hex_col("#842e24"), roughness=0.72),
        "chi_limestone": make_mat("Mat_CHI_Limestone", hex_col("#ede4d2"), roughness=0.58, specular=0.22),
        "chi_burgundy": make_mat("Mat_CHI_Burgundy", hex_col("#6e1424"), roughness=0.50),
        "chi_bronze": make_mat("Mat_CHI_Bronze", hex_col("#8a642c"), roughness=0.32, metallic=0.72),
        "chi_pizza_crust": make_mat("Mat_CHI_Pizza_Crust", hex_col("#e6a43c"), roughness=0.52),
        "chi_pizza_sauce": make_mat("Mat_CHI_Pizza_Sauce", hex_col("#c82622"), roughness=0.42),

        # Vintage Dark-Green CTA Iron Shelter & Poles
        "cta_iron_green": make_mat("Mat_CHI_CTA_Green", hex_col("#1b4d3e"), roughness=0.40, metallic=0.46),
        "cta_red": make_mat("Mat_CHI_CTA_Red", hex_col("#d9202e"), roughness=0.24, coat=0.50),
        "cta_blue": make_mat("Mat_CHI_CTA_Blue", hex_col("#144c9c"), roughness=0.24, coat=0.50),
        "cta_white": make_mat("Mat_CHI_CTA_White", hex_col("#f4f6fa"), roughness=0.26, coat=0.45),

        # Signage (exact WebGL contract names!)
        "chi_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#8e1226"), roughness=0.22, emission_strength=em_sign, image=textures["chi_main_sign"], image_emission=True),
        "chi_jazz_sign": make_mat("Mat_Neon_Pink", hex_col("#181844"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["chi_jazz_sign"], image_emission=True),
        "chi_pizza_sign": make_mat("Mat_Neon_Yellow", hex_col("#7c1824"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["chi_pizza_sign"], image_emission=True),
        "chi_side_sign": make_mat("Mat_PA_Sign", hex_col("#16468a"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["chi_side_sign"], image_emission=True),
        "chi_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#12304e"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["chi_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#144a9c"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Signature Chicago Vehicles
        "chi_taxi_yellow": make_mat("Mat_CHI_Taxi_Yellow", hex_col("#f5b818"), roughness=0.22, coat=0.58),
        "chi_shuttle_navy": make_mat("Mat_CHI_Shuttle_Navy", hex_col("#143c72"), roughness=0.24, coat=0.52),

        # Golden-Green Midwest Oak Foliage
        "oak_green": make_mat("Mat_CHI_Oak_Green", hex_col("#3a7a34"), roughness=0.60),
        "oak_olive": make_mat("Mat_CHI_Oak_Olive", hex_col("#789c36"), roughness=0.58),
        "oak_gold": make_mat("Mat_CHI_Oak_Gold", hex_col("#d9a42c"), roughness=0.56),
    })
    return M


# ---------------------------------------------------------------------------
# Geometry Helper for Tapering Trapezoidal Prism (John Hancock Center)
# ---------------------------------------------------------------------------
def build_tapered_box(name, cx, cy, z0, z1, wx0, wy0, wx1, wy1, mat, parent):
    """Build a crisp tapering 4-sided frustum prism."""
    bm = bmesh.new()
    vb = [
        bm.verts.new((cx - wx0 / 2.0, cy - wy0 / 2.0, z0)),
        bm.verts.new((cx + wx0 / 2.0, cy - wy0 / 2.0, z0)),
        bm.verts.new((cx + wx0 / 2.0, cy + wy0 / 2.0, z0)),
        bm.verts.new((cx - wx0 / 2.0, cy + wy0 / 2.0, z0)),
    ]
    vt = [
        bm.verts.new((cx - wx1 / 2.0, cy - wy1 / 2.0, z1)),
        bm.verts.new((cx + wx1 / 2.0, cy - wy1 / 2.0, z1)),
        bm.verts.new((cx + wx1 / 2.0, cy + wy1 / 2.0, z1)),
        bm.verts.new((cx - wx1 / 2.0, cy + wy1 / 2.0, z1)),
    ]
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


# ---------------------------------------------------------------------------
# Landmark #1: Willis Tower / Sears Tower (威利斯大厦 — 9-Tube Stepped Megatall)
# ---------------------------------------------------------------------------
def build_willis_tower(root, M):
    # Centered at (-2.38, 1.18, 0.0), base plinth 1.54 x 1.54 -> y_max = 1.95 <= 2.45!
    wg = make_empty("Landmark_Willis_Tower", location=(-2.38, 1.18, 0.0), parent=root)

    # 1. Dark Granite Wacker Drive Podium & Glass Lobby Base (z = 0.0 .. 0.38)
    box_obj("WT_Plinth_Base", (0.0, 0.0, 0.06), (1.54, 1.54, 0.12), M["chi_granite_dark"], bevel=0.018, parent=wg)
    box_obj("WT_Podium_Main", (0.0, 0.0, 0.24), (1.38, 1.38, 0.26), M["chi_black_steel"], bevel=0.016, parent=wg)
    box_obj("WT_Lobby_F", (0.0, -0.695, 0.22), (0.94, 0.03, 0.20), M["podium_glass"], bevel=0.005, parent=wg)
    box_obj("WT_Lobby_R", ( 0.695, 0.0, 0.22), (0.03, 0.94, 0.20), M["podium_glass"], bevel=0.005, parent=wg)
    box_obj("WT_Lobby_B", (0.0,  0.695, 0.22), (0.94, 0.03, 0.20), M["podium_glass"], bevel=0.005, parent=wg)
    box_obj("WT_Lobby_L", (-0.695, 0.0, 0.22), (0.03, 0.94, 0.20), M["podium_glass"], bevel=0.005, parent=wg)

    # 2. Iconic 3x3 = 9-Tube Bundled Stepped Skyscraper (50 / 66 / 90 / 108 Floor Setbacks!)
    # Each tube is 0.42 x 0.42 (3 x 0.42 = 1.26 total shaft width)
    tw = 0.42
    z_base = 0.36
    # Authentic Sears/Willis Tower 9-tube height choreography:
    #   50 floors -> z = 2.08 (2 diagonally opposite corner tubes: SW & NE)
    #   66 floors -> z = 2.86 (2 remaining corner tubes: SE & NW)
    #   90 floors -> z = 3.78 (3 edge tubes: S, W, E)
    #  108 floors -> z = 4.62 (2 tallest summit tubes: Center & North)
    tube_heights = {
        (-1, -1): 2.08,  # SW (50F)
        ( 1,  1): 2.08,  # NE (50F)
        ( 1, -1): 2.86,  # SE (66F)
        (-1,  1): 2.86,  # NW (66F)
        ( 0, -1): 3.78,  # S  (90F)
        (-1,  0): 3.78,  # W  (90F)
        ( 1,  0): 3.78,  # E  (90F)
        ( 0,  0): 4.62,  # Center (108F)
        ( 0,  1): 4.62,  # North  (108F)
    }

    rng = random.Random(3121)
    for (gx, gy), z_top in tube_heights.items():
        tx = gx * tw
        ty = gy * tw
        h = z_top - z_base
        zc = z_base + h * 0.5
        # Dark bronze-glass tube core + matte black anodized aluminum corner piers & rooftop cap
        box_obj(f"WT_TubeGlass_{gx}_{gy}", (tx, ty, zc), (tw - 0.012, tw - 0.012, h), M["pa_glass"], bevel=0.008, parent=wg)
        box_obj(f"WT_TubeCap_{gx}_{gy}",   (tx, ty, z_top + 0.018), (tw + 0.008, tw + 0.008, 0.040), M["chi_black_steel"], bevel=0.006, parent=wg)
        # Matte black vertical corner mullions defining each bundled tube seam clearly!
        for cx in (-tw * 0.48, tw * 0.48):
            for cy in (-tw * 0.48, tw * 0.48):
                box_obj(f"WT_Col_{gx}_{gy}_{cx:.2f}_{cy:.2f}", (tx + cx, ty + cy, zc), (0.032, 0.032, h + 0.02), M["chi_black_steel"], bevel=0.003, parent=wg)

        # Horizontal dark-steel mechanical belt bands + glowing warm office window grids!
        z_cur = z_base + 0.20
        row_i = 0
        while z_cur < z_top - 0.12:
            # Iconic dark mechanical ventilation louver belts at 30/50/66/90 floor levels
            is_mech = abs(z_cur - 1.38) < 0.10 or abs(z_cur - 2.00) < 0.10 or abs(z_cur - 2.78) < 0.10 or abs(z_cur - 3.68) < 0.10
            if is_mech:
                box_obj(f"WT_MechBelt_{gx}_{gy}_{row_i}", (tx, ty, z_cur), (tw + 0.010, tw + 0.010, 0.085), M["chi_black_steel"], bevel=0.004, parent=wg)
            else:
                # Place glowing warm window bands only on exposed outer faces of this tube at z_cur!
                for dx, dy, ftag in ((0, -1, "S"), (0, 1, "N"), (1, 0, "E"), (-1, 0, "W")):
                    nbr_h = tube_heights.get((gx + dx, gy + dy), 0.0)
                    if z_cur > nbr_h + 0.04 and rng.random() < 0.68:
                        wmat = M["window_lit_warm"] if (row_i + gx + gy) % 2 == 0 else M["window_lit_soft"]
                        if dy != 0:
                            box_obj(f"WT_Win_{gx}_{gy}_{ftag}_{row_i}", (tx, ty + dy * (tw * 0.502), z_cur), (tw * 0.72, 0.012, 0.056), wmat, bevel=0.002, parent=wg)
                        else:
                            box_obj(f"WT_Win_{gx}_{gy}_{ftag}_{row_i}", (tx + dx * (tw * 0.502), ty, z_cur), (0.012, tw * 0.72, 0.056), wmat, bevel=0.002, parent=wg)
            z_cur += 0.21
            row_i += 1

    # Famous 103rd-Floor Skydeck Glass Ledge projecting subtly on the upper East (+X) hero face!
    box_obj("WT_Skydeck_Ledge", (tw * 0.5 + 0.055, 0.0, 4.38), (0.11, 0.20, 0.11), M["bamboo_crown"], bevel=0.006, parent=wg)

    # 3. Twin Iconic Tall White Broadcast Antennas rising from the two 108th-floor summit tubes (z = 4.62 .. 5.64)!
    for a_i, ay in enumerate((0.0, tw)):
        # Stepped white structural steel antenna base & tapering mast
        cyl_obj(f"WT_AntBase_{a_i}", (0.0, ay, 4.78), 0.068, 0.28, M["pa_steel"], vertices=12, radius2=0.052, parent=wg)
        cyl_obj(f"WT_AntMid_{a_i}",  (0.0, ay, 5.08), 0.048, 0.36, M["pa_steel"], vertices=12, radius2=0.032, parent=wg)
        cyl_obj(f"WT_AntTop_{a_i}",  (0.0, ay, 5.44), 0.026, 0.38, M["pa_steel"], vertices=10, radius2=0.010, parent=wg)
        # Signature glowing cyan-white LED antenna collars & aviation beacons!
        cyl_obj(f"WT_AntLED1_{a_i}", (0.0, ay, 4.92), 0.056, 0.055, M["cbd_led_cyan"], vertices=12, parent=wg)
        cyl_obj(f"WT_AntLED2_{a_i}", (0.0, ay, 5.26), 0.036, 0.055, M["cbd_led_cyan"], vertices=12, parent=wg)
        sphere_obj(f"WT_AntBeacon_{a_i}", (0.0, ay, 5.64), 0.026, M["cbd_led_magenta"] if a_i == 0 else M["cbd_led_cyan"], subdivisions=2, parent=wg)

    return wg


# ---------------------------------------------------------------------------
# Landmark #2: John Hancock Center / 875 N Michigan + Cloud Gate ("The Bean")!
# ---------------------------------------------------------------------------
def build_john_hancock_and_bean(root, M):
    # Centered at (0.26, 1.48, 0.0), plaza 1.56 x 1.52 -> y_max = 2.24 <= 2.45!
    hg = make_empty("Landmark_John_Hancock", location=(0.26, 1.48, 0.0), parent=root)

    # 1. Michigan Avenue Granite Plaza Terrace
    box_obj("JH_Plaza_Base", (0.0, 0.0, 0.05), (1.56, 1.52, 0.10), M["chi_granite"], bevel=0.018, parent=hg)
    box_obj("JH_Plaza_Trim", (0.0, 0.0, 0.102), (1.46, 1.42, 0.022), M["chi_granite_dark"], bevel=0.008, parent=hg)

    # 2. Tapering Trapezoidal Dark-Charcoal Skyscraper (shifted slightly back-left at (-0.12, +0.14) to frame Cloud Gate!)
    tcx, tcy = -0.12, 0.14
    z0, z1 = 0.10, 3.16
    wx0, wy0 = 0.96, 0.80  # base dimensions (y_max_world = 1.48 + 0.14 + 0.40 = 2.02 <= 2.45!)
    wx1, wy1 = 0.62, 0.52  # tapered summit dimensions

    build_tapered_box("JH_Tower_Core", tcx, tcy, z0, z1, wx0, wy0, wx1, wy1, M["bamboo_glass"], hg)
    # Rooftop mechanical crown box + signature glowing white 360° observation crown ring!
    box_obj("JH_Crown_Glow", (tcx, tcy, 3.06), (wx1 + 0.045, wy1 + 0.045, 0.075), M["bamboo_crown"], bevel=0.008, parent=hg)
    box_obj("JH_Crown_Gold", (tcx, tcy, 3.13), (wx1 + 0.055, wy1 + 0.055, 0.030), M["cbd_led_gold"], bevel=0.005, parent=hg)
    box_obj("JH_Roof_Cap",   (tcx, tcy, 3.18), (wx1 + 0.03, wy1 + 0.03, 0.065), M["chi_black_steel"], bevel=0.010, parent=hg)

    # 3. Bold External Diagonal X-Bracing Steel Trusses on ALL 4 Tapered Faces (5 Iconic X-Tiers!)
    def corner_at_z(z, sx, sy, out_pad=0.020):
        t = (z - z0) / (z1 - z0)
        hwx = (wx0 + (wx1 - wx0) * t) * 0.5 + out_pad
        hwy = (wy0 + (wy1 - wy0) * t) * 0.5 + out_pad
        return (tcx + sx * hwx, tcy + sy * hwy, z)

    # 4 corner sloped mega-columns
    for ctag, sx, sy in (("SW", -1, -1), ("SE", 1, -1), ("NE", 1, 1), ("NW", -1, 1)):
        tube_curve(f"JH_Corner_{ctag}", [corner_at_z(z0, sx, sy, 0.018), corner_at_z(z1, sx, sy, 0.018)], 0.028, M["chi_truss_steel"], parent=hg, bevel_res=3)

    # 5 stacked bold diagonal X-brace bays + horizontal steel tie-beams on every face!
    n_bays = 5
    z_levels = [z0 + (z1 - z0 - 0.14) * (i / float(n_bays)) for i in range(n_bays + 1)]
    faces = [
        ("S", (-1, -1), ( 1, -1)),
        ("E", ( 1, -1), ( 1,  1)),
        ("N", ( 1,  1), (-1,  1)),
        ("W", (-1,  1), (-1, -1)),
    ]
    for ftag, (sx0, sy0), (sx1, sy1) in faces:
        for bi in range(n_bays + 1):
            pA = corner_at_z(z_levels[bi], sx0, sy0, 0.022)
            pB = corner_at_z(z_levels[bi], sx1, sy1, 0.022)
            tube_curve(f"JH_HBeam_{ftag}_{bi}", [pA, pB], 0.022, M["chi_truss_steel"], parent=hg, bevel_res=2)
        for bi in range(n_bays):
            zb, zt = z_levels[bi], z_levels[bi + 1]
            pBL = corner_at_z(zb, sx0, sy0, 0.024)
            pBR = corner_at_z(zb, sx1, sy1, 0.024)
            pTL = corner_at_z(zt, sx0, sy0, 0.024)
            pTR = corner_at_z(zt, sx1, sy1, 0.024)
            # Signature bold diagonal X-brace steel trusses!
            tube_curve(f"JH_X1_{ftag}_{bi}", [pBL, pTR], 0.025, M["chi_truss_steel"], parent=hg, bevel_res=2)
            tube_curve(f"JH_X2_{ftag}_{bi}", [pBR, pTL], 0.025, M["chi_truss_steel"], parent=hg, bevel_res=2)

    # Warm glowing recessed office/residence windows cleanly behind the X-trusses on all 4 faces
    rng = random.Random(3122)
    for row_i in range(11):
        wz = z0 + 0.24 + row_i * 0.255
        t = (wz - z0) / (z1 - z0)
        hwx = (wx0 + (wx1 - wx0) * t) * 0.5
        hwy = (wy0 + (wy1 - wy0) * t) * 0.5
        for ftag, is_y, sgn in (("S", True, -1), ("N", True, 1), ("E", False, 1), ("W", False, -1)):
            if rng.random() < 0.72:
                wmat = M["window_lit_warm"] if (row_i % 2 == 0) else M["window_lit_soft"]
                if is_y:
                    box_obj(f"JH_Win_{ftag}_{row_i}", (tcx, tcy + sgn * (hwy + 0.004), wz), (hwx * 1.35, 0.012, 0.052), wmat, bevel=0.002, parent=hg)
                else:
                    box_obj(f"JH_Win_{ftag}_{row_i}", (tcx + sgn * (hwx + 0.004), tcy, wz), (0.012, hwy * 1.35, 0.052), wmat, bevel=0.002, parent=hg)

    # 4. Twin Tall White Roof Spires rising cleanly to z = 3.88!
    for si, sx in enumerate((-0.17, 0.17)):
        cyl_obj(f"JH_SpireBase_{si}", (tcx + sx, tcy, 3.30), 0.036, 0.22, M["pa_steel"], vertices=12, radius2=0.024, parent=hg)
        cyl_obj(f"JH_SpireMid_{si}",  (tcx + sx, tcy, 3.55), 0.022, 0.30, M["pa_steel"], vertices=10, radius2=0.013, parent=hg)
        cyl_obj(f"JH_SpireTop_{si}",  (tcx + sx, tcy, 3.79), 0.012, 0.20, M["pa_steel"], vertices=8, radius2=0.005, parent=hg)
        sphere_obj(f"JH_SpireTip_{si}", (tcx + sx, tcy, 3.89), 0.022, M["cbd_led_cyan"], subdivisions=2, parent=hg)

    # 5. Gleaming Mirror-Chrome Cloud Gate ("The Bean") Sculpture on the Front-Right Plaza!
    # Local position (+0.48, -0.46) -> world (+0.74, +1.02), wide open & unmistakable from hero iso!
    bg = make_empty("CHI_Cloud_Gate_Bean", location=(0.48, -0.46, 0.11), parent=hg)
    bg.rotation_euler = (0.0, 0.0, math.radians(-35.0))
    cyl_obj("Bean_Plinth", (0.0, 0.0, 0.015), 0.28, 0.030, M["chi_limestone"], vertices=24, parent=bg)
    # Sculpted arched kidney-bean silhouette (3 smoothly overlapping mirror-chrome lobes with arched underside!)
    sphere_obj("Bean_Arch_Top",  ( 0.00, 0.0, 0.185), (0.24, 0.155, 0.120), M["chi_chrome_bean"], subdivisions=3, parent=bg)
    sphere_obj("Bean_Lobe_L",    (-0.145, 0.0, 0.115), (0.125, 0.135, 0.108), M["chi_chrome_bean"], subdivisions=3, parent=bg)
    sphere_obj("Bean_Lobe_R",    ( 0.145, 0.0, 0.115), (0.125, 0.135, 0.108), M["chi_chrome_bean"], subdivisions=3, parent=bg)

    return hg


# ---------------------------------------------------------------------------
# Hero Street Building: Loop / River North Red-Brick Jazz Club & Deep-Dish Pizzeria
# ---------------------------------------------------------------------------
def build_chicago_jazz_club(root, M):
    # Centered at (-0.36, -0.20, 0.0), W=2.08, D=1.08 -> front wall y=-0.74, back wall y=+0.34
    # Awning, tables & lanterns strictly inside y >= -1.12 (road curb at y = -1.18)!
    hg = make_empty("Hero_Chicago_Jazz_Club", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.96

    # 1. Ground Floor: Warm Glowing Brass-Framed Jazz Club & Deep-Dish Pizzeria Storefront
    box_obj("CHI_Ground_Core", (0.0, 0.10, H_g / 2.0), (W - 0.12, D - 0.22, H_g), M["chi_brick_dark"], bevel=0.018, parent=hg)
    box_obj("CHI_Jazz_WinL",   (-0.52, -0.29, 0.40), (0.66, 0.045, 0.52), M["podium_glass"], bevel=0.008, parent=hg)
    box_obj("CHI_Jazz_WinR",   ( 0.52, -0.29, 0.40), (0.66, 0.045, 0.52), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("CHI_Club_Door",   ( 0.00, -0.30, 0.36), (0.30, 0.045, 0.60), M["chi_burgundy"], bevel=0.008, parent=hg)
    box_obj("CHI_Club_DoorGl", ( 0.00, -0.315, 0.40), (0.22, 0.025, 0.44), M["shop_interior"], bevel=0.004, parent=hg)

    # 4 Terracotta-Brick & Bedford-Limestone Storefront Pilasters
    for idx, px in enumerate((-0.92, -0.32, 0.32, 0.92)):
        box_obj(f"CHI_Pilaster_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["chi_brick"], bevel=0.014, parent=hg)
        box_obj(f"CHI_PilBase_{idx}",  (px, -D / 2.0 + 0.08, 0.08), (0.18, 0.18, 0.16), M["chi_limestone"], bevel=0.012, parent=hg)

    # Dark Burgundy Striped Jazz Club Awning (y_world >= -0.96 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["chi_burgundy"] if si % 2 == 0 else M["chi_limestone"]
        box_obj(f"CHI_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.10), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Sidewalk Bistro Tables with Iconic Chicago Deep-Dish Pizza Pans (y_world = -0.88, clear of Ped_2!)
    for idx, tx in enumerate((-0.62, 0.42)):
        ty = -D / 2.0 - 0.14
        cyl_obj(f"CHI_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["chi_limestone"], vertices=16, parent=hg)
        cyl_obj(f"CHI_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["chi_black_steel"], vertices=10, parent=hg)
        # Signature Chicago Deep-Dish Pizza Pan (golden crust + red marinara center!)
        cyl_obj(f"CHI_PizzaPan_{idx}",   (tx, ty, 0.218), 0.056, 0.024, M["chi_pizza_crust"], vertices=14, parent=hg)
        cyl_obj(f"CHI_PizzaSauce_{idx}", (tx, ty, 0.231), 0.044, 0.008, M["chi_pizza_sauce"], vertices=14, parent=hg)
        for dx, smat in ((-0.130, M["chi_burgundy"]), (0.130, M["cta_iron_green"])):
            cyl_obj(f"CHI_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # 2. Upper Floor: Classic Chicago Terracotta-Brick Commercial Loft with Ornate Limestone Cornice
    z_u = H_g + H_u / 2.0
    box_obj("CHI_Upper_Core",  (0.0, 0.04, z_u), (W, D - 0.10, H_u), M["chi_brick"], bevel=0.020, parent=hg)
    box_obj("CHI_Mid_Ledge",   (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.072), M["chi_limestone"], bevel=0.014, parent=hg)
    box_obj("CHI_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.03), (W + 0.14, D + 0.14, 0.095), M["chi_limestone"], bevel=0.018, parent=hg)

    # Chicago School triple-bay arched/mullioned glowing jazz club windows
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"CHI_WinFrame_{bi}", (bx, -D / 2.0 + 0.055, z_u + 0.05), (0.46, 0.042, 0.54), M["chi_bronze"], bevel=0.008, parent=hg)
        box_obj(f"CHI_WinGlass_{bi}", (bx, -D / 2.0 + 0.040, z_u + 0.05), (0.38, 0.022, 0.46), wmat, bevel=0.004, parent=hg)
        box_obj(f"CHI_MullV_{bi}",    (bx, -D / 2.0 + 0.028, z_u + 0.05), (0.020, 0.016, 0.46), M["chi_bronze"], bevel=0.002, parent=hg)
        box_obj(f"CHI_Lintel_{bi}",   (bx, -D / 2.0 + 0.035, z_u + 0.34), (0.52, 0.062, 0.058), M["chi_limestone"], bevel=0.008, parent=hg)
        box_obj(f"CHI_Sill_{bi}",     (bx, -D / 2.0 + 0.035, z_u - 0.24), (0.50, 0.056, 0.042), M["chi_limestone"], bevel=0.008, parent=hg)

    # Right Side Elevation (facing Road B): Terracotta brick window + ground showcase
    box_obj("CHI_SideWinF", (W / 2.0 + 0.008, 0.04, z_u + 0.05), (0.038, 0.44, 0.48), M["chi_bronze"], bevel=0.008, parent=hg)
    box_obj("CHI_SideWinG", (W / 2.0 + 0.018, 0.04, z_u + 0.05), (0.022, 0.34, 0.38), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("CHI_SideLint", (W / 2.0 + 0.022, 0.04, z_u + 0.30), (0.055, 0.50, 0.050), M["chi_limestone"], bevel=0.006, parent=hg)
    box_obj("CHI_SideShop", (W / 2.0 - 0.04, 0.10, 0.40), (0.04, 0.44, 0.44), M["podium_glass"], bevel=0.008, parent=hg)

    # 3. Classic Chicago Flat Rooftop Parapet, Limestone Pediment & Rooftop Water Tower!
    z_r = H_g + H_u + 0.07
    box_obj("CHI_Parapet_F", (0.0, -D / 2.0 + 0.04, z_r + 0.11), (W + 0.04, 0.10, 0.22), M["chi_brick"], bevel=0.014, parent=hg)
    box_obj("CHI_Parapet_B", (0.0,  D / 2.0 - 0.04, z_r + 0.09), (W + 0.04, 0.10, 0.18), M["chi_brick"], bevel=0.014, parent=hg)
    box_obj("CHI_Parapet_L", (-W / 2.0 + 0.04, 0.0, z_r + 0.09), (0.10, D - 0.08, 0.18), M["chi_brick"], bevel=0.014, parent=hg)
    box_obj("CHI_Parapet_R", ( W / 2.0 - 0.04, 0.0, z_r + 0.09), (0.10, D - 0.08, 0.18), M["chi_brick"], bevel=0.014, parent=hg)
    box_obj("CHI_Crown_Ped", (0.0, -D / 2.0 + 0.04, z_r + 0.26), (0.98, 0.12, 0.12), M["chi_limestone"], bevel=0.014, parent=hg)
    box_obj("CHI_Roof_Deck", (0.0, 0.0, z_r + 0.02), (W - 0.16, D - 0.16, 0.05), M["viaduct_concrete"], bevel=0.010, parent=hg)
    # Iconic miniature Chicago wooden rooftop water tank on steel stilts + brick stairhouse!
    box_obj("CHI_StairBox",  (-0.50, 0.10, z_r + 0.17), (0.48, 0.42, 0.30), M["chi_brick_dark"], bevel=0.014, parent=hg)
    for lx in (0.36, 0.56):
        for ly in (0.02, 0.22):
            cyl_obj(f"CHI_TankLeg_{lx:.2f}_{ly:.2f}", (lx, ly, z_r + 0.14), 0.014, 0.24, M["chi_black_steel"], vertices=8, parent=hg)
    cyl_obj("CHI_WaterTank", (0.46, 0.12, z_r + 0.34), 0.14, 0.22, M["wood_dark"], vertices=14, parent=hg)
    cyl_obj("CHI_TankRoof",  (0.46, 0.12, z_r + 0.49), 0.155, 0.10, M["chi_black_steel"], vertices=14, radius2=0.015, parent=hg)

    # 4. Iconic Chicago Vintage Theater Marquee & Glowing Neon Signage (ALL via sign_box!)
    # Main Theater Marquee Sign: CHICAGO + warm glowing theater marquee light bulbs!
    sign_box("Sign_CHI_Main", (0.0, -D / 2.0 - 0.06, H_g + 0.04), (1.18, 0.08, 0.34), M["chi_main_sign"], M["chi_bronze"], face_axis="y", parent=hg)
    for bi in range(7):
        bx = -0.51 + bi * 0.17
        sphere_obj(f"CHI_MarqueeBulb_{bi}", (bx, -D / 2.0 - 0.105, H_g + 0.225), 0.018, M["lamp_glow"], subdivisions=2, parent=hg)

    # Left Projecting Neon Sign: JAZZ CLUB (Mat_Neon_Pink)
    sign_box("Sign_CHI_Jazz", (-W / 2.0 - 0.34, -D / 2.0 + 0.04, H_g + 0.56), (0.62, 0.075, 0.25), M["chi_jazz_sign"], M["chi_black_steel"], face_axis="y", parent=hg)
    for bz in (H_g + 0.48, H_g + 0.64):
        box_obj(f"Sign_JZ_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.10, 0.026, 0.026), M["chi_black_steel"], bevel=0.004, parent=hg)

    # Right Projecting Neon Sign: PIZZA (Mat_Neon_Yellow)
    sign_box("Sign_CHI_Pizza", ( W / 2.0 + 0.31, -0.46, H_g + 0.72), (0.52, 0.072, 0.25), M["chi_pizza_sign"], M["chi_black_steel"], face_axis="y", parent=hg)
    for bz in (H_g + 0.64, H_g + 0.80):
        box_obj(f"Sign_PZ_Brk_{bz:.2f}", ( W / 2.0 + 0.04, -0.46, bz), (0.12, 0.026, 0.026), M["chi_black_steel"], bevel=0.004, parent=hg)

    # Side Street Plaque facing Road B: THE LOOP (Mat_PA_Sign)
    sign_box("Sign_CHI_Side", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.66, 0.25), M["chi_side_sign"], M["chi_limestone"], face_axis="x", parent=hg)

    # 5. Complete 360° Back Elevation (Windows, Vintage Iron Fire Escape Balcony, AC Units & MICHIGAN Plaque)
    for bx in (-0.62, 0.0, 0.62):
        box_obj(f"CHI_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.05), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=hg)
        box_obj(f"CHI_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.030, z_u - 0.14), (0.36, 0.055, 0.036), M["chi_limestone"], bevel=0.006, parent=hg)
    # Classic Chicago black-iron back fire-escape balcony & diagonal ladder
    box_obj("CHI_FireEsc_Deck", (-0.52, D / 2.0 + 0.12, H_g + 0.14), (0.62, 0.20, 0.032), M["chi_black_steel"], bevel=0.005, parent=hg)
    box_obj("CHI_FireEsc_Rail", (-0.52, D / 2.0 + 0.21, H_g + 0.28), (0.62, 0.024, 0.024), M["chi_black_steel"], bevel=0.004, parent=hg)
    box_obj("CHI_Back_Door",     (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.60), M["chi_black_steel"], bevel=0.008, parent=hg)
    box_obj("CHI_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.64), M["chi_limestone"], bevel=0.006, parent=hg)
    sign_box("Sign_CHI_Back", (0.28, D / 2.0 + 0.06, 0.80), (0.64, 0.065, 0.24), M["chi_back_sign"], M["chi_limestone"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.68, 0.68)):
        box_obj(f"CHI_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.42), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=hg)
        cyl_obj(f"CHI_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.42), 0.062, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Vintage Bronze Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["chi_bronze"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.045), 0.056, 0.026, M["chi_bronze"], vertices=6, radius2=0.022, parent=lg)
        cyl_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.105), 0.048, 0.095, M["lantern_red"], vertices=6, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.165), 0.026, 0.024, M["chi_bronze"], vertices=6, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Chicago Street Features: Right Vintage Green CTA Shelter, 'L' Totem & Midwest Oak Trees
# ---------------------------------------------------------------------------
def build_chicago_street_features(root, M):
    fg = make_empty("Chicago_Street_Features", parent=root)

    # 1. Vintage Dark-Green Iron CTA Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90°
    shg = make_empty("CHI_CTA_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.030, 0.86, M["cta_iron_green"], vertices=12, parent=shg)
    box_obj("Shelter_Canopy",  (0.0, -0.01, 0.89), (1.44, 0.62, 0.058), M["cta_iron_green"], bevel=0.016, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_RedTrim", (0.0,  0.27, 0.88), (1.44, 0.052, 0.064), M["cta_red"], bevel=0.010, parent=shg)
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["cta_iron_green"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat",   (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["wood_dark"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["cta_iron_green"], bevel=0.005, parent=shg)

    # 2. Blue-and-Red 'L' CTA Metro Totem at (-2.12, -0.94)
    mg = make_empty("CHI_CTA_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["cta_iron_green"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["cta_iron_green"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["cta_red"], face_axis="y", parent=mg)

    # 3. Chicago Street Drink Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["cta_iron_green"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["cta_blue"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["pa_steel"], bevel=0.006, parent=vg)

    # 4. Golden-Green Midwest Oak Trees (clear of streetlamps & pedestrians!)
    oak_canopy = [M["oak_green"], M["oak_olive"], M["oak_gold"]]
    build_tree_generic("Tree_Oak_Boulevard",  (-2.55, -3.35, 0.0), 0.96, M["tree_bark"], oak_canopy, M, fg, seed=3121, style="round")
    build_tree_generic("Tree_Oak_BackPlaza",  (-3.36, -0.15, 0.0), 0.94, M["tree_bark"], oak_canopy, M, fg, seed=3122, style="round")
    build_tree_generic("Tree_Oak_RightFront", ( 3.44, -3.32, 0.0), 0.78, M["tree_bark"], oak_canopy, M, fg, seed=3123, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_chicago_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_chicago_textures()
    M = create_chicago_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=312, bush_accent_mat=M["oak_gold"])
    build_willis_tower(root, M)
    build_john_hancock_and_bean(root, M)
    build_chicago_jazz_club(root, M)

    # Elevated CTA "L" Train: silver-stainless steel body with iconic Chicago red-white-blue stripes!
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["cta_blue"],
        portal_accent_mat=M["cta_red"],
        flower_mats=[M["oak_gold"], M["oak_olive"], M["cta_red"]],
        seed=313,
    )
    # Add signature CTA red & crisp white companion stripes along all 3 stainless cars!
    for c_idx in range(3):
        car_obj = bpy.data.objects.get(f"Train_Car_{c_idx}")
        if car_obj is not None:
            box_obj(f"CTA_WhiteStripe_{c_idx}", (0.0, 0.0, 0.145), (1.576, 0.556, 0.030), M["cta_white"], bevel=0.004, parent=car_obj)
            box_obj(f"CTA_RedStripe_{c_idx}",   (0.0, 0.0, 0.115), (1.576, 0.558, 0.034), M["cta_red"],   bevel=0.005, parent=car_obj)

    build_chicago_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["cta_iron_green"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Chicago Vehicles:
    #   - Classic Chicago Yellow Cab (Anim_Car_Taxi)
    #   - Navy-and-White CTA Shuttle Van (Anim_Car_KeiVan)
    taxi = build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["chi_taxi_yellow"],  M["chi_taxi_yellow"], M, root, style="taxi")
    for side_y in (-0.208, 0.208):
        box_obj(f"ChiTaxi_Trim_{side_y:.2f}", (0.0, side_y, 0.165), (0.62, 0.012, 0.032), M["chi_black_steel"], bevel=0.002, parent=taxi)
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["chi_shuttle_navy"], M["car_white"],       M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.05, 6.24), loc2=(1.62, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="chicago",
        opts=opts,
        sky_top="#6ba8e6",
        sky_mid="#c9e2f6",
        sky_bot="#f2ece2",
        ortho_scale=13.6,
        target_z=1.82,
    )


if __name__ == "__main__":
    build_chicago_diorama()
