"""San Francisco (旧金山) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Transamerica Pyramid (泛美金字塔) — iconic sleek white quartz-aggregate slender tapering 4-sided
                pyramid (z = 0..5.42) on V-truss concrete stilts with unmistakable twin rectangular elevator
                side-wings, recessed window slits, and glowing aluminum lantern crown
  - Back-Right: Golden Gate Bridge Tower (金门大桥主塔) — signature International-Orange Art Deco twin-leg
                stepped steel suspension tower (z = 0..3.66, y_max <= 2.42) with 3 horizontal cross-struts,
                elevated deck roadway section, and sweeping steel suspension cables over a strip of bay-blue water
  - Front-Ctr:  Alamo Square Painted Ladies Victorian Corner Bakery (BAY CAFÉ / SF BAKERY / POWELL / ALAMO SQ) —
                twin pastel butter-yellow & sky-blue Victorian bay-window townhouses with white gingerbread trim,
                gabled slate roofs, café awning (y >= -1.12), sourdough café tables, 360° back porch detail, and
                4 vintage brass lanterns (Anim_Lantern_0..3)
  - Elevated:   BART Silver-and-Blue Stripe Elevated Train + coastal wildflower viaduct planters
  - Street:     'BART' blue metro totem, burgundy-and-brass Victorian transit shelter on LEFT (-2.25, -3.25),
                Monterey cypress & coastal green trees, iconic SF Yellow Taxi (Anim_Car_Taxi), and burgundy-and-gold
                vintage SF Cable Car mini-tram with clerestory roof & brass bell (Anim_Car_KeiVan)

Outputs:
  models/sanfrancisco.blend, models/sanfrancisco.glb, models/sanfrancisco_preview.png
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
# Procedural Textures & Native CoreText San Francisco Signage
# ---------------------------------------------------------------------------
def generate_sanfrancisco_textures():
    textures = generate_common_textures(seed=415, sidewalk_tint=(0.81, 0.82, 0.84))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): BAY CAFÉ
    textures["sf_main_sign"] = make_cjk_sign_image(
        "Tex_SF_Main_Sign",
        "BAY CAFÉ",
        bg_hex="#18365c",
        fg_hex="#fff2c2",
        border_hex="#e8b848",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): POWELL
    textures["sf_vert_sign"] = make_cjk_sign_image(
        "Tex_SF_Vert_Sign",
        "POWELL",
        bg_hex="#6e1628",
        fg_hex="#ffe270",
        border_hex="#e8b642",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Corner Sign (Mat_Neon_Cyan): SF BAKERY
    textures["sf_cyan_sign"] = make_cjk_sign_image(
        "Tex_SF_Cyan_Sign",
        "SF BAKERY",
        bg_hex="#0e3a59",
        fg_hex="#7cf4ff",
        border_hex="#46d8f5",
        width=480,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): ALAMO SQ
    textures["sf_side_sign"] = make_cjk_sign_image(
        "Tex_SF_Side_Sign",
        "ALAMO SQ",
        bg_hex="#7d1d3c",
        fg_hex="#fff3d4",
        border_hex="#ff86a8",
        width=440,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): MARINA
    textures["sf_back_sign"] = make_cjk_sign_image(
        "Tex_SF_Back_Sign",
        "MARINA",
        bg_hex="#282259",
        fg_hex="#ffefc2",
        border_hex="#9c86ff",
        width=400,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. BART Blue Metro Totem (Mat_Metro_Logo): BART
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_SF_BART",
        "BART",
        bg_hex="#0078c8",
        fg_hex="#ffffff",
        border_hex="#e6f2fa",
    )
    return textures


def replace_mat(M, key, name, *args, **kwargs):
    old = M.get(key)
    if old is not None:
        bpy.data.materials.remove(old, do_unlink=True)
    M[key] = make_mat(name, *args, **kwargs)


def create_sanfrancisco_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#a67a56", soil_dark_hex="#564944", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.18

    # BART brushed silver aluminum body (replace in-place to avoid .001 suffix!)
    replace_mat(M, "train_body", "Mat_Train_Body", hex_col("#d9e0e8"), roughness=0.22, metallic=0.56, coat=0.35)

    # Transamerica glass slits & brushed aluminum lantern
    replace_mat(M, "pa_glass", "Mat_PA_Glass", hex_col("#274d6e"), roughness=0.14, metallic=0.24, specular=0.80, coat=0.50)
    replace_mat(M, "bamboo_glass", "Mat_Bamboo_Glass", hex_col("#3a7294"), roughness=0.14, metallic=0.24, specular=0.80, coat=0.52)
    replace_mat(M, "pa_steel", "Mat_PA_Steel", hex_col("#edf1f7"), roughness=0.24, metallic=0.62, specular=0.72)

    # Warm vintage brass lantern glow (preserve exact Mat_Lantern_Red contract name!)
    replace_mat(
        M,
        "lantern_red",
        "Mat_Lantern_Red",
        hex_col("#ffcf6b"),
        roughness=0.26,
        emission_color=hex_col("#ffaa3b"),
        emission_strength=2.8 if night_mode else 0.30,
    )

    M.update({
        # Transamerica Pyramid White Quartz Aggregate
        "sf_quartz": make_mat("Mat_SF_Quartz_White", hex_col("#f0eee8"), roughness=0.50, specular=0.28),
        "sf_quartz_shade": make_mat("Mat_SF_Quartz_Shade", hex_col("#d2d0c8"), roughness=0.58, specular=0.22),

        # Golden Gate Bridge International Orange & Bay Water
        "gg_orange": make_mat("Mat_SF_GG_Orange", hex_col("#cc3a24"), roughness=0.36, metallic=0.24, specular=0.45),
        "gg_orange_dark": make_mat("Mat_SF_GG_OrangeDark", hex_col("#9e2b1b"), roughness=0.42, metallic=0.28),
        "gg_cable": make_mat("Mat_SF_GG_Cable", hex_col("#d94c32"), roughness=0.34, metallic=0.40),
        "sf_bay_water": make_mat("Mat_SF_Bay_Water", hex_col("#23789c"), roughness=0.12, metallic=0.10, specular=0.84, coat=0.65),
        "sf_seawall": make_mat("Mat_SF_Seawall", hex_col("#b8b4aa"), roughness=0.72),

        # Alamo Square Painted Ladies Victorian Palette
        "sf_butter": make_mat("Mat_SF_Butter_Yellow", hex_col("#f2db82"), roughness=0.54, specular=0.20),
        "sf_skyblue": make_mat("Mat_SF_Sky_Blue", hex_col("#88c2e6"), roughness=0.54, specular=0.20),
        "sf_trim_white": make_mat("Mat_SF_Gingerbread_White", hex_col("#faf8f2"), roughness=0.48, specular=0.24),
        "sf_slate_roof": make_mat("Mat_SF_Slate_Roof", hex_col("#465261"), roughness=0.66, specular=0.22),
        "sf_navy": make_mat("Mat_SF_Navy", hex_col("#1b3b66"), roughness=0.44),
        "sf_brass": make_mat("Mat_SF_Brass", hex_col("#c89a3c"), roughness=0.26, metallic=0.76, specular=0.70),
        "sf_sourdough": make_mat("Mat_SF_Sourdough", hex_col("#d99c4a"), roughness=0.60),

        # Signage (exact WebGL emissive contract names!)
        "sf_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#18365c"), roughness=0.24, emission_strength=em_sign, image=textures["sf_main_sign"], image_emission=True),
        "sf_vert_sign": make_mat("Mat_PA_Sign", hex_col("#6e1628"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["sf_vert_sign"], image_emission=True),
        "sf_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#0e3a59"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["sf_cyan_sign"], image_emission=True),
        "sf_side_sign": make_mat("Mat_Neon_Pink", hex_col("#7d1d3c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["sf_side_sign"], image_emission=True),
        "sf_back_sign": make_mat("Mat_Neon_Purple", hex_col("#282259"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["sf_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#0078c8"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # SF Transit, Cable Car & Coastal Cypress
        "bart_blue": make_mat("Mat_SF_BART_Blue", hex_col("#0082d4"), roughness=0.24, metallic=0.18, coat=0.48),
        "sf_taxi_yellow": make_mat("Mat_SF_Taxi_Yellow", hex_col("#f5c222"), roughness=0.20, coat=0.58),
        "sf_cable_burgundy": make_mat("Mat_SF_Cable_Burgundy", hex_col("#7d1828"), roughness=0.26, coat=0.52),
        "sf_cable_cream": make_mat("Mat_SF_Cable_Cream", hex_col("#f6edd4"), roughness=0.30, coat=0.44),
        "cypress_deep": make_mat("Mat_SF_Cypress_Deep", hex_col("#225e3c"), roughness=0.68),
        "cypress_mid": make_mat("Mat_SF_Cypress_Mid", hex_col("#33784a"), roughness=0.66),
        "coastal_poppy": make_mat("Mat_SF_Poppy_Gold", hex_col("#f58b24"), roughness=0.52),
    })
    return M


# ---------------------------------------------------------------------------
# Geometry Helper: Crisp 4-Sided Tapering Pyramid Frustum & Gable Roof Prism
# ---------------------------------------------------------------------------
def build_square_frustum(name, z_bot, z_top, half_bot, half_top, mat, parent):
    bm = bmesh.new()
    vb = [
        bm.verts.new((-half_bot, -half_bot, z_bot)),
        bm.verts.new(( half_bot, -half_bot, z_bot)),
        bm.verts.new(( half_bot,  half_bot, z_bot)),
        bm.verts.new((-half_bot,  half_bot, z_bot)),
    ]
    vt = [
        bm.verts.new((-half_top, -half_top, z_top)),
        bm.verts.new(( half_top, -half_top, z_top)),
        bm.verts.new(( half_top,  half_top, z_top)),
        bm.verts.new((-half_top,  half_top, z_top)),
    ]
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_gable_prism(name, location, width, depth, height, mat, parent):
    """Pitched triangular Victorian gable roof along Y (ridge runs front-to-back along Y!)."""
    bm = bmesh.new()
    hw, hd = width * 0.5, depth * 0.5
    v_fl = bm.verts.new((-hw, -hd, 0.0))
    v_fr = bm.verts.new(( hw, -hd, 0.0))
    v_ft = bm.verts.new((0.0, -hd, height))
    v_bl = bm.verts.new((-hw,  hd, 0.0))
    v_br = bm.verts.new(( hw,  hd, 0.0))
    v_bt = bm.verts.new((0.0,  hd, height))
    bm.faces.new([v_fl, v_fr, v_ft])
    bm.faces.new([v_br, v_bl, v_bt])
    bm.faces.new([v_fl, v_ft, v_bt, v_bl])
    bm.faces.new([v_fr, v_br, v_bt, v_ft])
    bm.faces.new([v_fl, v_bl, v_br, v_fr])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, location=location, parent=parent, smooth=False)


# ---------------------------------------------------------------------------
# Landmark #1: Transamerica Pyramid (泛美金字塔)
# ---------------------------------------------------------------------------
def build_transamerica_pyramid(root, M):
    # Centered at (-2.36, 1.18, 0.0), base footprint 1.54 x 1.54 -> y_max = 1.95 <= 2.42!
    tg = make_empty("Landmark_Transamerica_Pyramid", location=(-2.36, 1.18, 0.0), parent=root)

    # 1. Redwood Park Granite Podium & Iconic Perimeter V-Truss Structural Concrete Stilts (z = 0.0 .. 0.56)
    box_obj("TP_Plinth", (0.0, 0.0, 0.06), (1.54, 1.54, 0.12), M["sf_quartz_shade"], bevel=0.018, parent=tg)
    box_obj("TP_Lobby",  (0.0, 0.0, 0.32), (1.06, 1.06, 0.44), M["podium_glass"], bevel=0.012, parent=tg)
    # Iconic diagonal X/V-shaped white-quartz perimeter base stilts on all 4 sides!
    for side in range(4):
        ang = side * math.pi * 0.5
        ca, sa = math.cos(ang), math.sin(ang)
        for u_off in (-0.42, 0.0, 0.42):
            # V-truss base point at z=0.10 flaring up to two points at z=0.54
            bx = u_off * ca - (-0.64) * sa
            by = u_off * sa + (-0.64) * ca
            for du in (-0.18, 0.18):
                tx = (u_off + du) * ca - (-0.58) * sa
                ty = (u_off + du) * sa + (-0.58) * ca
                tube_curve(f"TP_Stilt_{side}_{u_off:.2f}_{du:.2f}", [(bx, by, 0.10), (tx, ty, 0.54)], 0.026, M["sf_quartz"], parent=tg, bevel_res=3)
    box_obj("TP_BeltBase", (0.0, 0.0, 0.54), (1.28, 1.28, 0.085), M["sf_quartz"], bevel=0.014, parent=tg)

    # 2. Iconic Sleek White Quartz-Aggregate Slender Tapering 4-Sided Pyramid (z = 0.56 .. 4.78)
    z_bot, z_top = 0.56, 4.78
    hb, ht = 0.61, 0.135
    build_square_frustum("TP_Pyramid_Core", z_bot, z_top, hb, ht, M["sf_quartz"], tg)

    # Crisp Recessed Horizontal Window Grid Slits & Warm Glowing Office Bands climbing all 4 sloped faces!
    rng = random.Random(4150)
    n_floors = 16
    for fi in range(n_floors):
        t = (fi + 0.55) / float(n_floors)
        fz = z_bot + t * (z_top - z_bot - 0.14)
        hw = hb + (ht - hb) * ((fz - z_bot) / (z_top - z_bot))
        # Dark horizontal glass ribbon band slightly proud of the tapering core
        band_w = hw * 2.0 - 0.075
        if band_w > 0.16:
            box_obj(f"TP_WinBandY_{fi}", (0.0, 0.0, fz), (band_w, hw * 2.0 + 0.012, 0.072), M["pa_glass"], bevel=0.003, parent=tg)
            box_obj(f"TP_WinBandX_{fi}", (0.0, 0.0, fz), (hw * 2.0 + 0.012, band_w, 0.072), M["pa_glass"], bevel=0.003, parent=tg)
            # Crisp white quartz horizontal floor spandrel ledge directly below each window row
            box_obj(f"TP_Ledge_{fi}", (0.0, 0.0, fz - 0.056), (hw * 2.0 + 0.022, hw * 2.0 + 0.022, 0.028), M["sf_quartz_shade"], bevel=0.004, parent=tg)
            # Staggered warm lit office windows along all 4 sides
            n_lit = max(1, int(band_w / 0.22))
            for wi in range(n_lit):
                off = -band_w * 0.34 + (wi / max(1, n_lit - 1) if n_lit > 1 else 0.5) * (band_w * 0.68)
                if rng.random() < 0.62:
                    wmat = M["window_lit_warm"] if (fi + wi) % 2 == 0 else M["window_lit_soft"]
                    box_obj(f"TP_LitF_{fi}_{wi}", (off, -hw - 0.009, fz), (0.088, 0.012, 0.054), wmat, bevel=0.002, parent=tg)
                    box_obj(f"TP_LitR_{fi}_{wi}", ( hw + 0.009, off, fz), (0.012, 0.088, 0.054), wmat, bevel=0.002, parent=tg)
                if rng.random() < 0.58:
                    wmat = M["window_lit_soft"] if (fi + wi) % 2 == 0 else M["window_lit_warm"]
                    box_obj(f"TP_LitB_{fi}_{wi}", (off,  hw + 0.009, fz), (0.088, 0.012, 0.054), wmat, bevel=0.002, parent=tg)
                    box_obj(f"TP_LitL_{fi}_{wi}", (-hw - 0.009, off, fz), (0.012, 0.088, 0.054), wmat, bevel=0.002, parent=tg)

    # 3. Unmistakable Twin Rectangular Elevator & Stairwell Side-Wings (-X and +X)!
    for sx, stag in ((-1.0, "L"), (1.0, "R")):
        # Wing rises vertically from z=1.10 to z=3.74, emerging dramatically from the sloped pyramid flanks!
        wx = sx * 0.36
        box_obj(f"TP_Wing_{stag}", (wx, 0.0, 2.42), (0.28, 0.34, 2.64), M["sf_quartz"], bevel=0.012, parent=tg)
        # Signature recessed vertical elevator louver strips & sloped mechanical hood cap
        box_obj(f"TP_WingRib_{stag}", (wx + sx * 0.142, 0.0, 2.42), (0.018, 0.18, 2.44), M["sf_quartz_shade"], bevel=0.004, parent=tg)
        box_obj(f"TP_WingGlass_{stag}", (wx + sx * 0.146, 0.0, 3.52), (0.016, 0.22, 0.18), M["bamboo_glass"], bevel=0.003, parent=tg)
        box_obj(f"TP_WingCap_{stag}", (wx, 0.0, 3.76), (0.30, 0.36, 0.05), M["pa_steel"], bevel=0.008, parent=tg)
        # Subtle cyan/magenta night light-show edge accent on wing caps
        box_obj(f"TP_WingLED_{stag}", (wx, 0.0, 3.79), (0.26, 0.32, 0.024), M["cbd_led_cyan"] if sx > 0 else M["cbd_led_magenta"], bevel=0.004, parent=tg)

    # 4. Glowing Perforated Aluminum Lantern Crown & Beacon Spire (z = 4.78 .. 5.42)!
    box_obj("TP_Crown_Collar", (0.0, 0.0, 4.78), (0.30, 0.30, 0.045), M["cbd_led_cyan"], bevel=0.006, parent=tg)
    # Glowing inner crown prism (Mat_Bamboo_Crown) wrapped in crisp silver-aluminum corner ribs!
    build_square_frustum("TP_Crown_Glow", 4.80, 5.34, 0.128, 0.016, M["bamboo_crown"], tg)
    for cx in (-1.0, 1.0):
        for cy in (-1.0, 1.0):
            tube_curve(
                f"TP_CrownRib_{cx:.0f}_{cy:.0f}",
                [(cx * 0.138, cy * 0.138, 4.78), (cx * 0.018, cy * 0.018, 5.36)],
                0.012,
                M["pa_steel"],
                parent=tg,
                bevel_res=2,
            )
    # Horizontal brushed-aluminum crown louver rings
    for kz, kh in ((4.94, 0.108), (5.08, 0.078), (5.22, 0.048)):
        box_obj(f"TP_CrownRing_{kz:.2f}", (0.0, 0.0, kz), (kh * 2.1, kh * 2.1, 0.018), M["pa_steel"], bevel=0.003, parent=tg)
    sphere_obj("TP_Crown_Beacon", (0.0, 0.0, 5.40), 0.032, M["cbd_led_gold"], subdivisions=2, parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Landmark #2: Golden Gate Bridge Tower (金门大桥主塔 — International Orange)
# ---------------------------------------------------------------------------
def build_golden_gate_tower(root, M):
    # Centered at (0.24, 1.46, 0.0), footprint 1.58 x 1.38 -> y_max = 2.15 <= 2.42!
    gg = make_empty("Landmark_Golden_Gate_Tower", location=(0.24, 1.46, 0.0), parent=root)

    # 1. Strip of Shimmering San Francisco Bay-Blue Water + Seawall & Concrete Tower Pier (z = 0.0 .. 0.36)
    box_obj("GG_Seawall",  (0.0, 0.0, 0.055), (1.58, 1.38, 0.11), M["sf_seawall"], bevel=0.016, parent=gg)
    box_obj("GG_BayWater", (0.0, 0.0, 0.102), (1.46, 1.26, 0.028), M["sf_bay_water"], bevel=0.004, parent=gg)
    # Concrete oval/stepped bridge fender pier rising from bay water
    box_obj("GG_PierBase", (0.0, 0.0, 0.18), (0.44, 1.06, 0.16), M["sf_seawall"], bevel=0.024, parent=gg)
    box_obj("GG_PierCap",  (0.0, 0.0, 0.30), (0.36, 0.96, 0.10), M["viaduct_concrete"], bevel=0.018, parent=gg)

    # 2. Iconic International-Orange Art Deco Twin-Leg Stepped Steel Tower (z = 0.34 .. 3.64)!
    # Twin legs positioned across Y (y = -0.34 and +0.34), so roadway spans X (-0.74..+0.74)
    # and BOTH the 3-strut Art Deco portal arch AND sweeping parabolic cables read dramatically from hero iso!
    leg_y = 0.34
    for sy, stag in ((-1.0, "F"), (1.0, "B")):
        ly = sy * leg_y
        # 4 Art Deco stepped vertical setback segments per tower leg!
        box_obj(f"GG_Leg_{stag}_S0", (0.0, ly, 0.74), (0.24, 0.22, 0.80), M["gg_orange"], bevel=0.012, parent=gg)
        box_obj(f"GG_Leg_{stag}_S1", (0.0, ly, 1.48), (0.21, 0.19, 0.72), M["gg_orange"], bevel=0.012, parent=gg)
        box_obj(f"GG_Leg_{stag}_S2", (0.0, ly, 2.16), (0.18, 0.165, 0.68), M["gg_orange"], bevel=0.010, parent=gg)
        box_obj(f"GG_Leg_{stag}_S3", (0.0, ly, 2.82), (0.155, 0.145, 0.66), M["gg_orange"], bevel=0.010, parent=gg)
        box_obj(f"GG_Leg_{stag}_S4", (0.0, ly, 3.36), (0.135, 0.13, 0.44), M["gg_orange"], bevel=0.010, parent=gg)
        # Signature Art Deco vertical setback fins on outer & inner faces of each leg
        box_obj(f"GG_LegFin_{stag}_L", (0.0, ly + sy * 0.10, 1.85), (0.09, 0.06, 2.90), M["gg_orange_dark"], bevel=0.008, parent=gg)
        box_obj(f"GG_LegFin_{stag}_X", (0.0, ly, 1.85), (0.26, 0.075, 2.70), M["gg_orange_dark"], bevel=0.008, parent=gg)
        # Tower top cable saddle & warm aviation beacon!
        box_obj(f"GG_Saddle_{stag}", (0.0, ly, 3.60), (0.17, 0.15, 0.075), M["gg_orange_dark"], bevel=0.010, parent=gg)
        sphere_obj(f"GG_Beacon_{stag}", (0.0, ly, 3.67), 0.028, M["cbd_led_gold"], subdivisions=2, parent=gg)

    # 3 Bold Art Deco Horizontal Cross-Struts + Lower Roadway Support Strut!
    box_obj("GG_RoadStrut", (0.0, 0.0, 1.06), (0.20, leg_y * 2.0 - 0.12, 0.12), M["gg_orange_dark"], bevel=0.010, parent=gg)
    for si, sz in enumerate((1.80, 2.48, 3.12)):
        # Main Art Deco strut beam + recessed stepped panel ribs
        box_obj(f"GG_Strut_{si}",      (0.0, 0.0, sz), (0.145 - si * 0.01, leg_y * 2.0 - 0.06, 0.175 - si * 0.012), M["gg_orange"], bevel=0.010, parent=gg)
        box_obj(f"GG_StrutRecess_{si}",(0.0, 0.0, sz), (0.160 - si * 0.01, leg_y * 1.4, 0.095), M["gg_orange_dark"], bevel=0.006, parent=gg)
        # Art Deco stepped vertical struts inside portal frame
        for ry in (-0.14, 0.0, 0.14):
            box_obj(f"GG_StrutRib_{si}_{ry:.2f}", (0.0, ry, sz), (0.168 - si * 0.01, 0.028, 0.16 - si * 0.01), M["gg_orange"], bevel=0.004, parent=gg)

    # 3. Elevated Bridge Deck Roadway Section with Side Trusses & Lane Dashes (z = 1.14 .. 1.24)
    deck_len = 1.50
    deck_w = 0.50
    box_obj("GG_Deck_Truss",   (0.0, 0.0, 1.15), (deck_len, deck_w, 0.095), M["gg_orange_dark"], bevel=0.010, parent=gg)
    box_obj("GG_Deck_Asphalt", (0.0, 0.0, 1.202), (deck_len - 0.02, deck_w - 0.08, 0.024), M["road"], bevel=0.004, parent=gg)
    for sy in (-deck_w * 0.5 + 0.02, deck_w * 0.5 - 0.02):
        box_obj(f"GG_Deck_Rail_{sy:.2f}", (0.0, sy, 1.24), (deck_len, 0.032, 0.068), M["gg_orange"], bevel=0.006, parent=gg)
    for di in range(5):
        dx = -0.52 + di * 0.26
        box_obj(f"GG_Deck_Dash_{di}", (dx, 0.0, 1.216), (0.14, 0.026, 0.006), M["road_paint"], bevel=0.001, parent=gg)
    # Miniature International-Orange bridge end abutments anchoring the deck above the seawall
    for sx in (-0.70, 0.70):
        box_obj(f"GG_Abut_{sx:.2f}", (sx, 0.0, 0.62), (0.12, 0.44, 1.02), M["sf_seawall"], bevel=0.014, parent=gg)

    # 4. Sweeping Parabolic Steel Suspension Main Cables & Vertical Suspender Ropes!
    # Parabolic curve: z(x) = z_saddle - (z_saddle - z_end) * (|x| / x_max)^1.65
    z_sad = 3.58
    z_end = 1.30
    x_max = 0.73
    for sy, stag in ((-1.0, "F"), (1.0, "B")):
        cy = sy * leg_y
        cable_pts = []
        n_seg = 18
        for k in range(n_seg + 1):
            u = -1.0 + 2.0 * (k / float(n_seg))
            px = u * x_max
            pz = z_sad - (z_sad - z_end) * (abs(u) ** 1.60)
            cable_pts.append((px, cy, pz))
        tube_curve(f"GG_MainCable_{stag}", cable_pts, 0.028, M["gg_cable"], parent=gg, bevel_res=3)

        # Vertical suspender cables dropping cleanly from main cable down to the bridge deck truss!
        for sx in (-0.60, -0.44, -0.28, 0.28, 0.44, 0.60):
            u = abs(sx) / x_max
            cz_top = z_sad - (z_sad - z_end) * (u ** 1.60)
            cz_bot = 1.22
            cyl_obj(f"GG_Susp_{stag}_{sx:.2f}", (sx, cy, 0.5 * (cz_top + cz_bot)), 0.008, cz_top - cz_bot, M["pa_steel"], vertices=6, parent=gg)

    return gg


# ---------------------------------------------------------------------------
# Hero Street Building: Alamo Square Painted Ladies Victorian Corner Bakery
# ---------------------------------------------------------------------------
def build_painted_ladies_bakery(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.12, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # Twin attached Painted Ladies (left Butter-Yellow, right Sky-Blue), awnings & tables strictly y >= -1.12!
    hg = make_empty("Hero_Painted_Ladies", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.12, 1.08
    half_w = W * 0.5
    H_g, H_u = 0.78, 0.94

    # 1. Ground Floor: Twin Painted-Lady Bases with Warm Glowing SF Corner Bakery & Café!
    box_obj("SF_Ground_Left",  (-half_w * 0.5, 0.04, H_g / 2.0), (half_w, D - 0.08, H_g), M["sf_butter"], bevel=0.016, parent=hg)
    box_obj("SF_Ground_Right", ( half_w * 0.5, 0.04, H_g / 2.0), (half_w, D - 0.08, H_g), M["sf_skyblue"], bevel=0.016, parent=hg)
    box_obj("SF_Plinth_Base",  (0.0, 0.04, 0.07), (W + 0.04, D - 0.04, 0.14), M["sf_trim_white"], bevel=0.012, parent=hg)

    # Warm glowing Victorian bakery display windows & recessed timber-and-brass front door
    box_obj("SF_Shop_WinL", (-0.54, -D / 2.0 + 0.01, 0.42), (0.66, 0.045, 0.48), M["podium_glass"], bevel=0.008, parent=hg)
    box_obj("SF_Shop_WinR", ( 0.54, -D / 2.0 + 0.01, 0.42), (0.66, 0.045, 0.48), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("SF_Shop_Door", ( 0.00, -D / 2.0 + 0.005, 0.37), (0.28, 0.050, 0.60), M["sf_navy"], bevel=0.008, parent=hg)
    box_obj("SF_Shop_DoorG",( 0.00, -D / 2.0 - 0.008, 0.41), (0.19, 0.024, 0.42), M["shop_interior"], bevel=0.004, parent=hg)
    # White Victorian gingerbread storefront pilasters
    for px in (-1.00, -0.17, 0.17, 1.00):
        box_obj(f"SF_Pilaster_{px:.2f}", (px, -D / 2.0 + 0.005, H_g / 2.0), (0.095, 0.095, H_g), M["sf_trim_white"], bevel=0.010, parent=hg)

    # Striped Butter-Yellow & Coastal-Navy Café Awning (outer edge y_local = -0.71 -> y_world = -0.93 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["sf_navy"] if si % 2 == 0 else M["sf_butter"]
        box_obj(f"SF_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.10), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Outdoor SF Sourdough Bakery Café Tables (y_local = -0.68 -> y_world = -0.90 >= -1.12, clear of Ped_2!)
    for idx, tx in enumerate((-0.62, 0.42)):
        ty = -D / 2.0 - 0.14
        cyl_obj(f"SF_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["sf_trim_white"], vertices=16, parent=hg)
        cyl_obj(f"SF_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["sf_brass"], vertices=10, parent=hg)
        # Golden SF sourdough boule & latte cup!
        sphere_obj(f"SF_Sourdough_{idx}", (tx + 0.028, ty, 0.225), (0.042, 0.036, 0.026), M["sf_sourdough"], subdivisions=2, parent=hg)
        cyl_obj(f"SF_Latte_{idx}", (tx - 0.032, ty - 0.01, 0.228), 0.018, 0.044, M["sf_trim_white"], vertices=10, parent=hg)
        for dx, smat in ((-0.13, M["sf_cable_burgundy"]), (0.13, M["sf_navy"])):
            cyl_obj(f"SF_Chair_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # 2. Upper Floor: Twin Butter-Yellow & Sky-Blue Victorian Bay-Window Townhouses!
    z_u = H_g + H_u / 2.0
    box_obj("SF_Upper_Left",  (-half_w * 0.5, 0.0, z_u), (half_w, D, H_u), M["sf_butter"], bevel=0.018, parent=hg)
    box_obj("SF_Upper_Right", ( half_w * 0.5, 0.0, z_u), (half_w, D, H_u), M["sf_skyblue"], bevel=0.018, parent=hg)
    box_obj("SF_Mid_Belt",    (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.068), M["sf_trim_white"], bevel=0.012, parent=hg)
    box_obj("SF_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.02), (W + 0.12, D + 0.12, 0.075), M["sf_trim_white"], bevel=0.014, parent=hg)
    # Crisp white vertical Victorian corner trim & center divider pilaster
    for px in (-W * 0.5, 0.0, W * 0.5):
        box_obj(f"SF_CornerTrim_{px:.2f}", (px, -D * 0.5, z_u), (0.065, 0.065, H_u), M["sf_trim_white"], bevel=0.008, parent=hg)

    # Signature Projecting Victorian Bay Windows on BOTH Houses (-0.53 and +0.53)!
    # Raised cleanly above the BAY CAFÉ fascia sign (bottom at z = 1.00 > sign top z = 0.92 — ZERO clipping!)
    for bi, (bx, wall_mat, wmat) in enumerate((
        (-0.53, M["sf_butter"], M["window_lit_warm"]),
        ( 0.53, M["sf_skyblue"], M["window_lit_soft"]),
    )):
        by = -D / 2.0 - 0.065
        # Projecting bay window core + angled chamfered side cheeks + white gingerbread crown
        box_obj(f"SF_BayCore_{bi}",  (bx, by, z_u + 0.08), (0.62, 0.15, 0.60), wall_mat, bevel=0.014, parent=hg)
        box_obj(f"SF_BayBase_{bi}",  (bx, by - 0.01, z_u - 0.23), (0.68, 0.19, 0.050), M["sf_trim_white"], bevel=0.008, parent=hg)
        box_obj(f"SF_BayCrown_{bi}", (bx, by - 0.01, z_u + 0.40), (0.70, 0.21, 0.058), M["sf_trim_white"], bevel=0.010, parent=hg)
        # Triple tall Victorian sash panes inside each bay window
        for pi, dx in enumerate((-0.18, 0.0, 0.18)):
            box_obj(f"SF_BayFrame_{bi}_{pi}", (bx + dx, by - 0.078, z_u + 0.09), (0.145, 0.026, 0.42), M["sf_trim_white"], bevel=0.004, parent=hg)
            box_obj(f"SF_BayGlass_{bi}_{pi}", (bx + dx, by - 0.088, z_u + 0.09), (0.105, 0.018, 0.34), wmat, bevel=0.003, parent=hg)
            box_obj(f"SF_BaySash_{bi}_{pi}",  (bx + dx, by - 0.096, z_u + 0.11), (0.112, 0.014, 0.018), M["sf_trim_white"], bevel=0.002, parent=hg)

    # Right Side Elevation (facing Road B): Victorian tall arched window + bakery side showcase
    box_obj("SF_SideWin_U", (W / 2.0 + 0.008, 0.02, z_u + 0.04), (0.032, 0.42, 0.50), M["sf_trim_white"], bevel=0.006, parent=hg)
    box_obj("SF_SideGl_U",  (W / 2.0 + 0.018, 0.02, z_u + 0.04), (0.020, 0.32, 0.40), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("SF_SideWin_G", (W / 2.0 - 0.01,  0.04, 0.40), (0.038, 0.46, 0.46), M["podium_glass"], bevel=0.006, parent=hg)

    # 3. Twin Pitched Victorian Gabled Slate Roofs with Gingerbread Bargeboards & Brass Finials!
    z_r = H_g + H_u + 0.055
    for gi, (gx, gmat) in enumerate(((-half_w * 0.5, M["sf_butter"]), (half_w * 0.5, M["sf_skyblue"]))):
        build_gable_prism(f"SF_GableRoof_{gi}", (gx, 0.0, z_r), half_w + 0.08, D + 0.10, 0.46, M["sf_slate_roof"], hg)
        # Recessed painted gable front triangle trim + crisp white scalloped gingerbread fascia + attic bullseye window!
        build_gable_prism(f"SF_GableFace_{gi}", (gx, -D / 2.0 - 0.01, z_r), half_w - 0.06, 0.04, 0.38, gmat, hg)
        # Crisp white Victorian gingerbread gable bargeboards along left & right roof slopes
        tube_curve(f"SF_BargeL_{gi}", [(gx - half_w * 0.52, -D / 2.0 - 0.04, z_r), (gx, -D / 2.0 - 0.04, z_r + 0.46)], 0.018, M["sf_trim_white"], parent=hg, bevel_res=2)
        tube_curve(f"SF_BargeR_{gi}", [(gx + half_w * 0.52, -D / 2.0 - 0.04, z_r), (gx, -D / 2.0 - 0.04, z_r + 0.46)], 0.018, M["sf_trim_white"], parent=hg, bevel_res=2)
        cyl_obj(f"SF_GableWin_{gi}", (gx, -D / 2.0 - 0.035, z_r + 0.16), 0.085, 0.028, M["sf_trim_white"], vertices=16, rotation=(math.radians(90), 0, 0), parent=hg)
        cyl_obj(f"SF_GableGl_{gi}",  (gx, -D / 2.0 - 0.044, z_r + 0.16), 0.058, 0.020, M["window_lit_warm"], vertices=16, rotation=(math.radians(90), 0, 0), parent=hg)
        # Victorian rooftop brass ridge finial
        cyl_obj(f"SF_Finial_{gi}", (gx, -D / 2.0 - 0.02, z_r + 0.50), 0.014, 0.14, M["sf_brass"], vertices=10, radius2=0.004, parent=hg)
        sphere_obj(f"SF_FinialOrb_{gi}", (gx, -D / 2.0 - 0.02, z_r + 0.48), 0.026, M["sf_brass"], subdivisions=2, parent=hg)
    # Classic brick chimney rising from right roof slope
    box_obj("SF_Chimney",    (0.76, 0.16, z_r + 0.34), (0.18, 0.18, 0.38), M["gg_orange_dark"], bevel=0.010, parent=hg)
    box_obj("SF_ChimneyCap", (0.76, 0.16, z_r + 0.54), (0.22, 0.22, 0.045), M["sf_trim_white"], bevel=0.008, parent=hg)

    # 4. Crisp SF Signboards (ALL via sign_box — razor-sharp, non-mirrored, cleanly clear of bay windows!)
    sign_box("Sign_SF_Main", (0.0, -D / 2.0 - 0.10, H_g + 0.00), (1.14, 0.068, 0.28), M["sf_main_sign"], M["sf_brass"], face_axis="y", parent=hg)
    sign_box("Sign_SF_Vert", (-W / 2.0 - 0.18, -D / 2.0 + 0.04, H_g + 0.48), (0.26, 0.08, 0.70), M["sf_vert_sign"], M["sf_brass"], face_axis="y", parent=hg)
    for bz in (H_g + 0.28, H_g + 0.68):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.030, 0.030), M["sf_brass"], bevel=0.004, parent=hg)
    sign_box("Sign_SF_Cyan", (W / 2.0 + 0.34, -0.46, H_g + 0.78), (0.60, 0.072, 0.25), M["sf_cyan_sign"], M["sf_trim_white"], face_axis="y", parent=hg)
    for bz in (H_g + 0.70, H_g + 0.86):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.024, 0.024), M["sf_brass"], bevel=0.004, parent=hg)
    sign_box("Sign_SF_Side", (W / 2.0 + 0.045, 0.12, H_g + 0.04), (0.07, 0.70, 0.26), M["sf_side_sign"], M["sf_brass"], face_axis="x", parent=hg)

    # 5. Complete 360° Back Victorian Courtyard Elevation (Windows, Rear Door, AC Units & MARINA Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"SF_BackWin_{bx:.2f}",  (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.034, 0.38), M["window_lit_soft"], bevel=0.006, parent=hg)
        box_obj(f"SF_BackTrim_{bx:.2f}", (bx, D / 2.0 + 0.024, z_u + 0.25), (0.36, 0.050, 0.042), M["sf_trim_white"], bevel=0.006, parent=hg)
    box_obj("SF_Back_Door",     (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["sf_navy"], bevel=0.008, parent=hg)
    box_obj("SF_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["sf_trim_white"], bevel=0.006, parent=hg)
    sign_box("Sign_SF_Back",    (0.28, D / 2.0 + 0.06, 0.82), (0.64, 0.065, 0.25), M["sf_back_sign"], M["sf_trim_white"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"SF_Back_AC_{idx}",    (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.014, parent=hg)
        cyl_obj(f"SF_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Vintage Brass Victorian Lanterns (Anim_Lantern_0..3) at y_world = -0.87 >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.11, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.06, M["sf_brass"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.048), 0.046, 0.026, M["sf_brass"], vertices=6, parent=lg)
        cyl_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.108), 0.056, 0.105, M["lantern_red"], vertices=6, radius2=0.044, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.166), 0.036, 0.020, M["sf_brass"], vertices=6, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# San Francisco Street Features: BART Totem, Left Victorian Shelter, Vending & Monterey Cypress
# ---------------------------------------------------------------------------
def build_sanfrancisco_street_features(root, M):
    fg = make_empty("SanFrancisco_Street_Features", parent=root)

    # 1. Burgundy-and-Brass Victorian Transit Shelter on LEFT sidewalk at (-2.25, -3.25)
    #    Clear of Anim_Pedestrian_1 at (-0.92, -3.22)!
    shg = make_empty("SF_Victorian_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.58, 0.58):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["sf_cable_burgundy"], vertices=12, parent=shg)
        cyl_obj(f"Shelter_Collar_{px:.2f}", (px, -0.18, 0.82), 0.042, 0.04, M["sf_brass"], vertices=12, parent=shg)
    # Ornate Victorian burgundy roof canopy with gilded brass cresting!
    box_obj("Shelter_RoofBase",  (0.0, -0.01, 0.89), (1.42, 0.60, 0.062), M["sf_cable_burgundy"], bevel=0.018, parent=shg)
    box_obj("Shelter_RoofCrest", (0.0, -0.01, 0.945), (1.16, 0.34, 0.052), M["sf_brass"], bevel=0.014, parent=shg)
    # Illuminated SF Transit Map Box
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.06, 0.065, 0.62), M["sf_cable_burgundy"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.94, 0.014, 0.50), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.94, 0.014, 0.50), M["transit_map"], bevel=0.004, parent=shg)
    # Vintage hardwood & brass bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["wood_dark"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["sf_brass"], bevel=0.005, parent=shg)

    # 2. BART Blue Metro Totem ('BART') at (-2.12, -0.94)
    mg = make_empty("SF_BART_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["pa_steel"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.38, 0.08, 0.36), M["metro_logo"], M["bart_blue"], face_axis="y", parent=mg)

    # 3. Coastal-Blue Street Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["sf_cable_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["bart_blue"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Monterey Cypress & Coastal Green Trees — clear of streetlamps, shelter & pedestrians!
    cypress_mats = [M["cypress_deep"], M["cypress_mid"], M["foliage_green"]]
    build_tree_generic("Tree_SF_Cypress_BackLeft",  (-3.22, -0.22, 0.0), 1.00, M["tree_bark"], cypress_mats, M, fg, seed=4151, style="pine")
    build_tree_generic("Tree_SF_Coastal_RightSide", ( 3.46,  1.28, 0.0), 0.94, M["tree_bark"], [M["cypress_mid"], M["foliage_light"]], M, fg, seed=4152, style="round")
    build_tree_generic("Tree_SF_Cypress_RightFront",( 3.44, -3.32, 0.0), 0.84, M["tree_bark"], cypress_mats, M, fg, seed=4153, style="pine")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_sanfrancisco_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_sanfrancisco_textures()
    M = create_sanfrancisco_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=415, bush_accent_mat=M["coastal_poppy"])
    build_transamerica_pyramid(root, M)
    build_golden_gate_tower(root, M)
    build_painted_ladies_bakery(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["bart_blue"],
        portal_accent_mat=M["bart_blue"],
        flower_mats=[M["coastal_poppy"], M["sf_butter"], M["sf_skyblue"]],
        seed=416,
    )
    build_sanfrancisco_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["sf_cable_burgundy"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature San Francisco Vehicles:
    #   - Iconic SF Yellow Taxi (Anim_Car_Taxi)
    #   - Burgundy-and-Gold Vintage SF Cable Car Mini-Tram (Anim_Car_KeiVan)
    build_city_car("Anim_Car_Taxi", (-1.95, -2.35, -0.04), 0.0, M["sf_taxi_yellow"], M["sf_navy"], M, root, style="taxi")
    cable_car = build_city_car("Anim_Car_KeiVan", (2.48, 1.25, -0.04), 90.0, M["sf_cable_burgundy"], M["sf_cable_cream"], M, root, style="van")
    # Add unmistakable vintage SF Cable Car clerestory roof monitor, gold trim stripes & brass bell!
    box_obj("CableCar_Clerestory", (0.0, 0.0, 0.455), (0.48, 0.22, 0.068), M["sf_cable_burgundy"], bevel=0.012, parent=cable_car)
    box_obj("CableCar_RoofCap",    (0.0, 0.0, 0.495), (0.52, 0.25, 0.025), M["sf_cable_cream"], bevel=0.008, parent=cable_car)
    for sy in (-0.208, 0.208):
        box_obj(f"CableCar_GoldBand_{sy:.2f}", (0.0, sy, 0.21), (0.68, 0.012, 0.030), M["sf_brass"], bevel=0.003, parent=cable_car)
    cyl_obj("CableCar_BrassBell", (0.28, 0.0, 0.455), 0.028, 0.042, M["sf_brass"], vertices=12, radius2=0.016, parent=cable_car)

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.00, 5.95), loc2=(1.62, 2.55, 4.72))

    setup_studio_and_export(
        root,
        city_slug="sanfrancisco",
        opts=opts,
        sky_top="#76b4ea",
        sky_mid="#cce5f7",
        sky_bot="#f2eee6",
        ortho_scale=13.6,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_sanfrancisco_diorama()
