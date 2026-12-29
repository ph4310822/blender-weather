"""Toronto (多伦多) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  CN Tower (加拿大国家电视塔) — unmistakable slender pale-concrete tri-fluted Y-buttress shaft
                (z = 0..5.62) tapering smoothly upward to the gleaming white circular Main Pod with glowing
                observation glass band (Mat_PA_Glass / Mat_CBD_LED_Magenta / Mat_CBD_LED_Cyan), upper SkyPod
                observation ring, and tall white-and-red broadcast antenna mast
  - Back-Right: Gooderham Flatiron Building (古德汉熨斗大厦) — iconic historic Toronto red-brick narrow
                triangular wedge building (z = 0..3.18, y_max <= 2.32) with crisp cream limestone trim &
                horizontal stringcourses, steep dark-slate hip roof with dormers, and unmistakable oxidized-green
                copper circular corner turret at the hero prow
  - Front-Ctr:  Distillery / Kensington Red-Brick Corner Maple Café (TORONTO / MAPLE CAFÉ / COFFEE / DISTILLERY / KENSINGTON)
                — warm heritage red-brick & cedar-timber storefront with Canadian maple-red & cream striped awning
                (y >= -1.12), outdoor cedar coffee tables, tiny red-white Canadian maple-leaf banner, 360° back
                courtyard detail, and 4 vintage wrought-iron lanterns
  - Elevated:   TTC Crimson-Red & White elevated train + scarlet-and-amber autumn maple viaduct planters
  - Street:     Crimson-white 'TTC' metro totem, charcoal-and-red TTC bus shelter on LEFT sidewalk (-2.25, -3.25)
                clear of Anim_Pedestrian_1, brilliant Crimson-Red Canadian Maple Trees, iconic Orange-and-Teal
                Beck Taxi (Anim_Car_Taxi), and crisp Red-and-White TTC mini-shuttle (Anim_Car_KeiVan)

Outputs:
  models/toronto.blend, models/toronto.glb, models/toronto_preview.png
"""

from pathlib import Path
import math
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
# Procedural Canadian Maple Banner Texture & CoreText Toronto Signage
# ---------------------------------------------------------------------------
def make_canada_flag_image(name="Tex_TO_Canada_Banner"):
    """Crisp red-white-red Canadian maple-leaf street banner texture."""
    w, h = 256, 160
    img = np.zeros((h, w, 4), dtype=np.float32)
    img[..., :3] = (0.98, 0.98, 0.98)
    img[..., 3] = 1.0
    red = (0.84, 0.12, 0.16)
    draw_rounded_rect(img, 0.00, 0.00, 0.25, 1.00, 0.00, red)
    draw_rounded_rect(img, 0.75, 0.00, 1.00, 1.00, 0.00, red)
    # Stylized crisp geometric maple leaf silhouette in center white pale
    yy, xx = np.mgrid[0:h, 0:w]
    nx = (xx / float(w) - 0.50) * 2.0
    ny = (yy / float(h) - 0.50) * 2.0
    # Stem
    stem = (np.abs(nx) < 0.032) & (ny < -0.18) & (ny > -0.66)
    # Center upper crown + side lobes (stylized maple leaf)
    c_lobe = (np.abs(nx) * 1.45 + np.maximum(0.0, ny - 0.05) * 0.95 < 0.52) & (ny > -0.22) & (ny < 0.62)
    l_lobe = (np.abs(nx + 0.24) * 1.5 + np.abs(ny - 0.02) * 1.2 < 0.34)
    r_lobe = (np.abs(nx - 0.24) * 1.5 + np.abs(ny - 0.02) * 1.2 < 0.34)
    t_peak = (np.abs(nx) * 2.3 + np.abs(ny - 0.36) * 1.0 < 0.32)
    mask = (stem | c_lobe | l_lobe | r_lobe | t_peak).astype(np.float32)
    for c in range(3):
        img[..., c] = img[..., c] * (1.0 - mask) + red[c] * mask
    return numpy_to_blender_image(name, img)


def generate_toronto_textures():
    textures = generate_common_textures(seed=416, sidewalk_tint=(0.79, 0.80, 0.82))
    textures["canada_flag"] = make_canada_flag_image("Tex_TO_Canada_Banner")

    # 1. Main Fascia Sign (Mat_Qilou_Sign): TORONTO
    textures["to_main_sign"] = make_cjk_sign_image(
        "Tex_TO_Main_Sign",
        "TORONTO",
        bg_hex="#b51824",
        fg_hex="#fff6e2",
        border_hex="#f2d6a0",
        width=512,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 2. Left Projecting Sign (Mat_PA_Sign): MAPLE CAFÉ
    textures["to_maple_sign"] = make_cjk_sign_image(
        "Tex_TO_Maple_Sign",
        "MAPLE CAFÉ",
        bg_hex="#6e2218",
        fg_hex="#ffec9c",
        border_hex="#f29e38",
        width=480,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 3. Right Projecting Sign (Mat_Neon_Cyan): COFFEE
    textures["to_coffee_sign"] = make_cjk_sign_image(
        "Tex_TO_Coffee_Sign",
        "COFFEE",
        bg_hex="#0f4e5c",
        fg_hex="#8cf8ff",
        border_hex="#4be4f2",
        width=416,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Road B Side Plaque (Mat_Neon_Pink): DISTILLERY
    textures["to_side_sign"] = make_cjk_sign_image(
        "Tex_TO_Side_Sign",
        "DISTILLERY",
        bg_hex="#7c1c28",
        fg_hex="#fff0d8",
        border_hex="#e89468",
        width=480,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): KENSINGTON
    textures["to_back_sign"] = make_cjk_sign_image(
        "Tex_TO_Back_Sign",
        "KENSINGTON",
        bg_hex="#243054",
        fg_hex="#ffeec6",
        border_hex="#92a8f0",
        width=480,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 6. Toronto TTC Metro Totem (Mat_Metro_Logo): TTC
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_TO_TTC",
        "TTC",
        bg_hex="#cf1c28",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def replace_mat(name, *args, **kwargs):
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name], do_unlink=True)
    return make_mat(name, *args, **kwargs)


def create_toronto_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#b57a4e", soil_dark_hex="#564a46", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.16

    # CN Tower sleek dark-sapphire observation glass & base atrium glass
    M["pa_glass"] = replace_mat(
        "Mat_PA_Glass",
        hex_col("#1f4e78"),
        roughness=0.12,
        metallic=0.30,
        specular=0.84,
        coat=0.60,
    )
    M["bamboo_glass"] = replace_mat(
        "Mat_Bamboo_Glass",
        hex_col("#2d688a"),
        roughness=0.14,
        metallic=0.26,
        specular=0.80,
        coat=0.55,
    )
    M["pa_steel"] = replace_mat(
        "Mat_PA_Steel",
        hex_col("#edf1f6"),
        roughness=0.28,
        metallic=0.42,
        specular=0.62,
    )

    M.update({
        # CN Tower Pale Concrete & Accent Red
        "cn_concrete": make_mat("Mat_TO_CN_Concrete", hex_col("#ebe9e4"), roughness=0.58, specular=0.24),
        "cn_concrete_shade": make_mat("Mat_TO_CN_Concrete_Shade", hex_col("#d4d2cc"), roughness=0.62, specular=0.20),
        "cn_pod_white": make_mat("Mat_TO_CN_Pod_White", hex_col("#f6f7fa"), roughness=0.34, specular=0.45, coat=0.28),

        # Gooderham Flatiron & Distillery Red Brick / Limestone / Oxidized Copper
        "to_red_brick": make_mat("Mat_TO_Red_Brick", hex_col("#a8382c"), roughness=0.72, specular=0.18),
        "to_brick_deep": make_mat("Mat_TO_Brick_Deep", hex_col("#8a2b24"), roughness=0.74, specular=0.16),
        "to_limestone": make_mat("Mat_TO_Limestone", hex_col("#efe6d5"), roughness=0.60, specular=0.22),
        "to_slate_roof": make_mat("Mat_TO_Slate_Roof", hex_col("#333b48"), roughness=0.56, specular=0.30),
        "to_copper_green": make_mat("Mat_TO_Copper_Green", hex_col("#349e82"), roughness=0.36, metallic=0.38, specular=0.52),
        "to_brass": make_mat("Mat_TO_Brass", hex_col("#cf9e3c"), roughness=0.30, metallic=0.72),
        "to_cedar": make_mat("Mat_TO_Cedar", hex_col("#7d482a"), roughness=0.62),
        "to_cream": make_mat("Mat_TO_Cream", hex_col("#f7efe0"), roughness=0.54),
        "to_iron": make_mat("Mat_TO_Iron", hex_col("#252a32"), roughness=0.42, metallic=0.54),
        "to_canada_flag": make_mat("Mat_TO_Canada_Flag", hex_col("#ffffff"), roughness=0.48, image=textures["canada_flag"]),

        # Signage (exact WebGL contract names!)
        "to_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#b51824"), roughness=0.24, emission_strength=em_sign, image=textures["to_main_sign"], image_emission=True),
        "to_maple_sign": make_mat("Mat_PA_Sign", hex_col("#472318"), roughness=0.24, emission_strength=em_sign * 1.05, image=textures["to_maple_sign"], image_emission=True),
        "to_coffee_sign": make_mat("Mat_Neon_Cyan", hex_col("#0f4e5c"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["to_coffee_sign"], image_emission=True),
        "to_side_sign": make_mat("Mat_Neon_Pink", hex_col("#7c1c28"), roughness=0.24, emission_strength=em_sign * 1.05, image=textures["to_side_sign"], image_emission=True),
        "to_back_sign": make_mat("Mat_Neon_Purple", hex_col("#243054"), roughness=0.24, emission_strength=em_sign * 1.05, image=textures["to_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#cf1c28"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # TTC Transit & Iconic Toronto Beck Taxi (Orange + Teal!)
        "ttc_red": make_mat("Mat_TO_TTC_Red", hex_col("#d41c28"), roughness=0.24, metallic=0.16, coat=0.50),
        "beck_orange": make_mat("Mat_TO_Beck_Orange", hex_col("#f56614"), roughness=0.22, coat=0.58),
        "beck_teal": make_mat("Mat_TO_Beck_Teal", hex_col("#108c8c"), roughness=0.22, coat=0.56),

        # Brilliant Crimson-Red Canadian Autumn Maple Foliage!
        "maple_crimson": make_mat("Mat_TO_Maple_Crimson", hex_col("#cc1e28"), roughness=0.52),
        "maple_scarlet": make_mat("Mat_TO_Maple_Scarlet", hex_col("#e84224"), roughness=0.52),
        "maple_amber": make_mat("Mat_TO_Maple_Amber", hex_col("#f28b22"), roughness=0.54),
    })
    return M


# ---------------------------------------------------------------------------
# Geometry Helpers for CN Tower Tapered Flutes & Gooderham Triangular Wedge
# ---------------------------------------------------------------------------
def build_tapered_fin(name, angle_rad, r_in_bot, r_out_bot, r_in_top, r_out_top, half_w_bot, half_w_top, z0, z1, mat, parent):
    """Build a crisp tapered radial concrete buttress fin for the CN Tower tri-fluted shaft."""
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    tx, ty = -sa, ca  # perpendicular tangent

    def pt(r, t, z):
        return (ca * r + tx * t, sa * r + ty * t, z)

    bm = bmesh.new()
    b0 = bm.verts.new(pt(r_in_bot,  -half_w_bot, z0))
    b1 = bm.verts.new(pt(r_out_bot, -half_w_bot * 0.72, z0))
    b2 = bm.verts.new(pt(r_out_bot,  half_w_bot * 0.72, z0))
    b3 = bm.verts.new(pt(r_in_bot,   half_w_bot, z0))

    t0 = bm.verts.new(pt(r_in_top,  -half_w_top, z1))
    t1 = bm.verts.new(pt(r_out_top, -half_w_top * 0.72, z1))
    t2 = bm.verts.new(pt(r_out_top,  half_w_top * 0.72, z1))
    t3 = bm.verts.new(pt(r_in_top,   half_w_top, z1))

    bm.verts.ensure_lookup_table()
    bm.faces.new([b3, b2, b1, b0])
    bm.faces.new([t0, t1, t2, t3])
    bm.faces.new([b0, b1, t1, t0])
    bm.faces.new([b1, b2, t2, t1])
    bm.faces.new([b2, b3, t3, t2])
    bm.faces.new([b3, b0, t0, t3])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_polygon_prism(name, pts_2d, z_bot, z_top, mat, parent, top_pts_2d=None):
    """Build a crisp extruded or tapered polygonal prism (used for Gooderham Flatiron wedge & roof)."""
    tpts = top_pts_2d if top_pts_2d is not None else pts_2d
    bm = bmesh.new()
    vb = [bm.verts.new((x, y, z_bot)) for (x, y) in pts_2d]
    vt = [bm.verts.new((x, y, z_top)) for (x, y) in tpts]
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    n = len(pts_2d)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


# ---------------------------------------------------------------------------
# Landmark #1: CN Tower (加拿大国家电视塔 — Tri-Fluted Concrete Shaft + Main Pod + SkyPod)
# ---------------------------------------------------------------------------
def build_cn_tower(root, M):
    # Centered at (-2.38, 1.18, 0.0), base radius 0.72 -> y_max = 1.90 <= 2.45!
    cg = make_empty("Landmark_CN_Tower", location=(-2.38, 1.18, 0.0), parent=root)

    # 1. Modern Limestone & Lake-Ontario Glass Base Pavilion (z = 0.0 .. 0.42)
    cyl_obj("CN_Plaza_Step", (0.0, 0.0, 0.05), 0.76, 0.10, M["to_limestone"], vertices=18, bevel=0.012, parent=cg)
    cyl_obj("CN_Atrium_Glass", (0.0, 0.0, 0.23), 0.64, 0.28, M["bamboo_glass"], vertices=18, parent=cg)
    cyl_obj("CN_Atrium_Roof",  (0.0, 0.0, 0.39), 0.68, 0.065, M["cn_pod_white"], vertices=18, bevel=0.010, parent=cg)
    # Warm glowing base entrance lobby panels facing hero front-right
    for ang_deg in (-65, -25, 15, 115, 195):
        ang = math.radians(ang_deg)
        box_obj(
            f"CN_LobbyWin_{ang_deg}",
            (math.cos(ang) * 0.635, math.sin(ang) * 0.635, 0.22),
            (0.03, 0.22, 0.20),
            M["podium_glass"],
            bevel=0.004,
            rotation=(0, 0, ang),
            parent=cg,
        )
    # Crisp maple-red CN Tower entrance awning accent
    box_obj("CN_Entry_Canopy", (0.50, -0.46, 0.28), (0.34, 0.20, 0.045), M["ttc_red"], bevel=0.008, rotation=(0, 0, math.radians(-42)), parent=cg)

    # 2. Slender Pale-Concrete Tri-Fluted Y-Shaft (z = 0.38 .. 3.68)
    # Central hexagonal concrete core tapering smoothly upward
    cyl_obj("CN_Core_Lower", (0.0, 0.0, 1.38), 0.20, 2.00, M["cn_concrete"], vertices=12, radius2=0.145, parent=cg)
    cyl_obj("CN_Core_Upper", (0.0, 0.0, 3.02), 0.145, 1.36, M["cn_concrete"], vertices=12, radius2=0.115, parent=cg)

    # Three iconic radial Y-buttress flutes spaced 120° apart!
    # Oriented at -25°, +95°, +215° so the dramatic sculpted fins catch the hero isometric light cleanly!
    fin_angles = [math.radians(-25), math.radians(95), math.radians(215)]
    for fi, ang in enumerate(fin_angles):
        # Lower graceful sweep (z = 0.34 .. 1.95)
        build_tapered_fin(
            f"CN_FinLow_{fi}", ang,
            r_in_bot=0.12, r_out_bot=0.46,
            r_in_top=0.10, r_out_top=0.29,
            half_w_bot=0.115, half_w_top=0.088,
            z0=0.34, z1=1.95,
            mat=M["cn_concrete"], parent=cg,
        )
        # Upper slender tapered fin rising cleanly to Main Pod underside (z = 1.95 .. 3.58)
        build_tapered_fin(
            f"CN_FinUp_{fi}", ang,
            r_in_bot=0.10, r_out_bot=0.29,
            r_in_top=0.08, r_out_top=0.18,
            half_w_bot=0.088, half_w_top=0.068,
            z0=1.95, z1=3.58,
            mat=M["cn_concrete"], parent=cg,
        )
        # Sleek continuous vertical night light-show LED strip hugging each tapered fin nose!
        ca, sa = math.cos(ang), math.sin(ang)
        led_m = M["cbd_led_magenta"] if fi == 0 else (M["cbd_led_cyan"] if fi == 1 else M["cbd_led_gold"])
        led_pts = [
            (ca * 0.455, sa * 0.455, 0.45),
            (ca * 0.295, sa * 0.295, 1.95),
            (ca * 0.185, sa * 0.185, 3.52),
        ]
        tube_curve(f"CN_FinLED_{fi}", led_pts, 0.016, led_m, parent=cg, bevel_res=2)

    # Three panoramic glass elevator tracks nestled in the Y-grooves between the 3 concrete fins!
    for ei, ang in enumerate([math.radians(35), math.radians(155), math.radians(-85)]):
        ca, sa = math.cos(ang), math.sin(ang)
        box_obj(
            f"CN_ElevShaft_{ei}",
            (ca * 0.175, sa * 0.175, 1.96),
            (0.048, 0.095, 3.04),
            M["pa_glass"],
            bevel=0.006,
            rotation=(0, 0, ang),
            parent=cg,
        )
        # Illuminated glass elevator car climbing the shaft!
        ez = 1.45 + ei * 0.65
        box_obj(
            f"CN_ElevCar_{ei}",
            (ca * 0.196, sa * 0.196, ez),
            (0.035, 0.075, 0.14),
            M["window_lit_warm"],
            bevel=0.004,
            rotation=(0, 0, ang),
            parent=cg,
        )

    # 3. Gleaming White Circular Main Pod (z = 3.50 .. 4.18) — Unmistakable CN Tower Saucer!
    # Lower flared conical concrete collar
    cyl_obj("CN_Pod_BaseCollar", (0.0, 0.0, 3.56), 0.18, 0.15, M["cn_concrete_shade"], vertices=28, radius2=0.38, parent=cg)
    cyl_obj("CN_Pod_LowerBowl",  (0.0, 0.0, 3.68), 0.38, 0.12, M["cn_pod_white"], vertices=28, radius2=0.49, parent=cg)
    # 360° Main Observation Deck dark sapphire glass band + glowing interior windows!
    cyl_obj("CN_Pod_ObsGlass",   (0.0, 0.0, 3.80), 0.485, 0.14, M["pa_glass"], vertices=28, parent=cg)
    for wi in range(12):
        wang = (wi / 12.0) * 2.0 * math.pi
        box_obj(
            f"CN_Pod_LitWin_{wi}",
            (math.cos(wang) * 0.486, math.sin(wang) * 0.486, 3.80),
            (0.018, 0.11, 0.082),
            M["window_lit_warm"] if wi % 2 == 0 else M["window_lit_soft"],
            bevel=0.002,
            rotation=(0, 0, wang),
            parent=cg,
        )
    # Iconic CN Tower Night Light Show Glowing Ring around the Main Pod!
    cyl_obj("CN_Pod_LED_Ring1",  (0.0, 0.0, 3.725), 0.502, 0.032, M["cbd_led_magenta"], vertices=28, parent=cg)
    cyl_obj("CN_Pod_LED_Ring2",  (0.0, 0.0, 3.880), 0.514, 0.032, M["cbd_led_cyan"], vertices=28, parent=cg)
    # Sculpted White Donut/Saucer Upper Roof Cap & Outdoor EdgeWalk Rim!
    cyl_obj("CN_Pod_RimDeck",    (0.0, 0.0, 3.92), 0.515, 0.06, M["cn_pod_white"], vertices=28, radius2=0.49, parent=cg)
    cyl_obj("CN_Pod_UpperGlass", (0.0, 0.0, 3.99), 0.42, 0.085, M["pa_glass"], vertices=28, radius2=0.39, parent=cg)
    cyl_obj("CN_Pod_CapDome",    (0.0, 0.0, 4.07), 0.41, 0.095, M["cn_pod_white"], vertices=28, radius2=0.22, parent=cg)
    cyl_obj("CN_Pod_CapNeck",    (0.0, 0.0, 4.14), 0.22, 0.065, M["cn_concrete"], vertices=24, radius2=0.115, parent=cg)

    # 4. Upper Concrete Shaft & Iconic SkyPod Observation Ring (z = 4.16 .. 4.66)
    cyl_obj("CN_Upper_Shaft",    (0.0, 0.0, 4.32), 0.112, 0.34, M["cn_concrete"], vertices=18, radius2=0.092, parent=cg)
    cyl_obj("CN_SkyPod_Bot",     (0.0, 0.0, 4.49), 0.105, 0.055, M["cn_pod_white"], vertices=22, radius2=0.175, parent=cg)
    cyl_obj("CN_SkyPod_Glass",   (0.0, 0.0, 4.55), 0.172, 0.075, M["pa_glass"], vertices=22, parent=cg)
    cyl_obj("CN_SkyPod_Crown",   (0.0, 0.0, 4.595), 0.182, 0.030, M["bamboo_crown"], vertices=22, parent=cg)
    cyl_obj("CN_SkyPod_Top",     (0.0, 0.0, 4.64), 0.170, 0.060, M["cn_pod_white"], vertices=22, radius2=0.082, parent=cg)

    # 5. Tall White-and-Red Broadcast Antenna Mast (z = 4.66 .. 5.64)!
    mast_segs = [
        (4.78, 0.068, 0.056, 0.24, M["cn_pod_white"]),
        (4.98, 0.054, 0.044, 0.18, M["ttc_red"]),
        (5.16, 0.042, 0.032, 0.20, M["cn_pod_white"]),
        (5.34, 0.030, 0.020, 0.18, M["ttc_red"]),
        (5.52, 0.018, 0.008, 0.20, M["cn_pod_white"]),
    ]
    for si, (sz, r1, r2, sd, smat) in enumerate(mast_segs):
        cyl_obj(f"CN_Mast_{si}", (0.0, 0.0, sz), r1, sd, smat, vertices=14, radius2=r2, parent=cg)
    sphere_obj("CN_Mast_Beacon", (0.0, 0.0, 5.63), 0.026, M["cbd_led_magenta"], subdivisions=2, parent=cg)

    return cg


# ---------------------------------------------------------------------------
# Landmark #2: Gooderham Flatiron Building (古德汉熨斗大厦 — Red-Brick Wedge + Copper Turret)
# ---------------------------------------------------------------------------
def build_gooderham_flatiron(root, M):
    # Centered at (0.26, 1.48, 0.0).
    # Narrow triangular wedge pointing cleanly toward hero camera (+X, -Y) with y_max = 2.24 <= 2.45!
    fg = make_empty("Landmark_Gooderham_Flatiron", location=(0.26, 1.48, 0.0), parent=root)

    # 3 vertices of the iconic Flatiron triangular wedge:
    #   P0 (+0.52, -0.58): sharp hero prow where the circular copper turret sits!
    #   P1 (-0.64, +0.36): back-left corner
    #   P2 (+0.52, +0.74): back-right corner (y_world = 1.48 + 0.74 = 2.22 <= 2.45!)
    P0 = ( 0.52, -0.58)
    P1 = (-0.64,  0.36)
    P2 = ( 0.52,  0.74)
    tri_base = [P0, P2, P1]

    def expand_tri(pts, d):
        cx = sum(p[0] for p in pts) / 3.0
        cy = sum(p[1] for p in pts) / 3.0
        out = []
        for x, y in pts:
            vx, vy = x - cx, y - cy
            ln = math.hypot(vx, vy)
            out.append((x + vx / ln * d, y + vy / ln * d))
        return out

    # 1. Classic Toronto Granite Sidewalk Plinth (z = 0.0 .. 0.12)
    build_polygon_prism("GF_Plinth", expand_tri(tri_base, 0.12), 0.0, 0.10, M["to_limestone"], fg)

    # 2. Rusticated Limestone Ground Floor (z = 0.10 .. 0.64)
    build_polygon_prism("GF_Ground_Stone", tri_base, 0.10, 0.62, M["to_limestone"], fg)
    build_polygon_prism("GF_Ground_Belt",  expand_tri(tri_base, 0.035), 0.60, 0.67, M["to_limestone"], fg)

    # 3. Heritage Red-Brick Triangular Wedge Upper Stories (z = 0.66 .. 2.26)
    build_polygon_prism("GF_Brick_Body", tri_base, 0.66, 2.24, M["to_red_brick"], fg)
    # Crisp limestone stringcourse belt moldings dividing the 4 Victorian stories
    for bz in (1.16, 1.68, 2.20):
        build_polygon_prism(f"GF_Belt_{bz:.2f}", expand_tri(tri_base, 0.038 if bz > 2.0 else 0.025), bz, bz + 0.06, M["to_limestone"], fg)

    # Helper to populate crisp Victorian limestone-trimmed windows along all 3 wedge faces!
    def populate_face_windows(tag, pA, pB, n_cols, skip_start=False):
        dx, dy = pB[0] - pA[0], pB[1] - pA[1]
        wall_len = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        # Outward normal (for CCW triangle P0 -> P2 -> P1, right-hand normal (dy, -dx) points outward!)
        nx, ny = dy / wall_len, -dx / wall_len
        for row_i, wz in enumerate((0.36, 0.90, 1.42, 1.94)):
            for col_i in range(n_cols):
                if skip_start and col_i == 0:
                    continue
                t = (col_i + 0.5) / float(n_cols)
                # Pull slightly back from sharp prow tip to avoid clipping turret
                t_adj = 0.16 + t * 0.72 if tag in ("East", "SouthWest") else 0.12 + t * 0.76
                wx = pA[0] + dx * t_adj + nx * 0.014
                wy = pA[1] + dy * t_adj + ny * 0.014
                w_w = 0.17 if row_i == 0 else 0.135
                w_h = 0.30 if row_i == 0 else 0.27
                wmat = M["podium_glass"] if row_i == 0 else (M["window_lit_warm"] if (row_i + col_i) % 2 == 0 else M["window_lit_soft"])
                # Dark window frame + glowing pane + crisp limestone lintel & sill
                box_obj(f"GF_WinF_{tag}_{row_i}_{col_i}", (wx, wy, wz), (w_w + 0.03, 0.028, w_h + 0.03), M["to_iron"], bevel=0.004, rotation=(0, 0, ang), parent=fg)
                box_obj(f"GF_WinG_{tag}_{row_i}_{col_i}", (wx + nx * 0.008, wy + ny * 0.008, wz), (w_w, 0.020, w_h), wmat, bevel=0.003, rotation=(0, 0, ang), parent=fg)
                box_obj(f"GF_Lint_{tag}_{row_i}_{col_i}", (wx + nx * 0.012, wy + ny * 0.012, wz + w_h * 0.54), (w_w + 0.06, 0.038, 0.036), M["to_limestone"], bevel=0.005, rotation=(0, 0, ang), parent=fg)
                box_obj(f"GF_Sill_{tag}_{row_i}_{col_i}", (wx + nx * 0.012, wy + ny * 0.012, wz - w_h * 0.54), (w_w + 0.05, 0.036, 0.028), M["to_limestone"], bevel=0.005, rotation=(0, 0, ang), parent=fg)

    # All 3 faces (P0->P2 East face along Road B, P2->P1 Back Mural wall, P1->P0 South-West face!)
    populate_face_windows("East",      P0, P2, 4, skip_start=False)
    populate_face_windows("Back",      P2, P1, 4, skip_start=False)
    populate_face_windows("SouthWest", P1, P0, 4, skip_start=False)

    # 4. Steep Dark-Slate Mansard / Hip Wedge Roof + Victorian Dormers (z = 2.26 .. 2.86)
    cx = (P0[0] + P1[0] + P2[0]) / 3.0
    cy = (P0[1] + P1[1] + P2[1]) / 3.0
    ridge_pts = [
        (P0[0] * 0.45 + cx * 0.55, P0[1] * 0.45 + cy * 0.55),
        (P2[0] * 0.55 + cx * 0.45, P2[1] * 0.55 + cy * 0.45),
        (P1[0] * 0.55 + cx * 0.45, P1[1] * 0.55 + cy * 0.45),
    ]
    build_polygon_prism("GF_Slate_Roof", expand_tri(tri_base, 0.04), 2.26, 2.80, M["to_slate_roof"], fg, top_pts_2d=ridge_pts)
    build_polygon_prism("GF_Roof_Crest", ridge_pts, 2.80, 2.87, M["to_copper_green"], fg)
    # Brick chimney rising cleanly from back roof ridge
    box_obj("GF_Chimney", (-0.12, 0.36, 2.86), (0.18, 0.16, 0.36), M["to_brick_deep"], bevel=0.012, parent=fg)
    box_obj("GF_ChimneyCap", (-0.12, 0.36, 3.05), (0.22, 0.20, 0.045), M["to_limestone"], bevel=0.008, parent=fg)

    # Victorian rooftop gable dormers on East & SouthWest roof slopes
    box_obj("GF_Dormer_E",  (0.42, 0.18, 2.48), (0.18, 0.22, 0.24), M["to_red_brick"], bevel=0.008, parent=fg)
    box_obj("GF_DormerW_E", (0.51, 0.18, 2.47), (0.02, 0.12, 0.15), M["window_lit_warm"], bevel=0.003, parent=fg)
    box_obj("GF_Dormer_SW", (-0.08, -0.02, 2.48), (0.22, 0.18, 0.24), M["to_red_brick"], bevel=0.008, rotation=(0, 0, math.radians(-38)), parent=fg)

    # 5. Iconic Oxidized-Green Copper Circular Corner Turret at the Sharp Hero Prow P0!
    tx, ty = P0[0] - 0.02, P0[1] + 0.06
    # Corbeled stone & brick cantilevered turret base (z = 1.08 .. 1.48)
    cyl_obj("GF_Turret_Corbel1", (tx, ty, 1.18), 0.12, 0.20, M["to_limestone"], vertices=18, radius2=0.22, parent=fg)
    cyl_obj("GF_Turret_Corbel2", (tx, ty, 1.34), 0.22, 0.12, M["to_red_brick"], vertices=18, radius2=0.245, parent=fg)
    # Cylindrical red-brick & limestone turret drum (z = 1.40 .. 2.38)
    cyl_obj("GF_Turret_Drum",    (tx, ty, 1.88), 0.24, 0.96, M["to_red_brick"], vertices=20, parent=fg)
    cyl_obj("GF_Turret_Belt1",   (tx, ty, 1.70), 0.258, 0.055, M["to_limestone"], vertices=20, parent=fg)
    cyl_obj("GF_Turret_Belt2",   (tx, ty, 2.24), 0.268, 0.065, M["to_limestone"], vertices=20, parent=fg)
    # Wrap-around glowing Victorian turret windows!
    for ti in range(5):
        tang = math.radians(-110 + ti * 38)
        for tz in (1.52, 1.98):
            box_obj(
                f"GF_TurWin_{ti}_{tz:.2f}",
                (tx + math.cos(tang) * 0.238, ty + math.sin(tang) * 0.238, tz),
                (0.024, 0.095, 0.22),
                M["window_lit_warm"],
                bevel=0.004,
                rotation=(0, 0, tang),
                parent=fg,
            )
    # Steep Conical Oxidized-Green Copper Turret Spire (z = 2.32 .. 3.16)!
    cyl_obj("GF_Turret_Eave",  (tx, ty, 2.34), 0.285, 0.06, M["to_copper_green"], vertices=20, radius2=0.265, parent=fg)
    cyl_obj("GF_Turret_Cone1", (tx, ty, 2.60), 0.265, 0.48, M["to_copper_green"], vertices=20, radius2=0.11, parent=fg)
    cyl_obj("GF_Turret_Cone2", (tx, ty, 2.98), 0.11,  0.30, M["to_copper_green"], vertices=20, radius2=0.015, parent=fg)
    sphere_obj("GF_Turret_Orb", (tx, ty, 3.14), 0.036, M["to_brass"], subdivisions=2, parent=fg)
    cyl_obj("GF_Turret_Finial", (tx, ty, 3.22), 0.012, 0.14, M["cbd_led_gold"], vertices=8, radius2=0.004, parent=fg)

    return fg


# ---------------------------------------------------------------------------
# Hero Street Building: Distillery / Kensington Red-Brick Corner Maple Café
# ---------------------------------------------------------------------------
def build_toronto_maple_cafe(root, M):
    # Centered at (-0.36, -0.20, 0.0), W=2.08, D=1.08 -> front wall y=-0.74, back wall y=+0.34
    # Awning, cedar tables & lanterns strictly inside y >= -1.12 (road curb at y = -1.18)!
    hg = make_empty("Hero_Toronto_Cafe", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.76, 0.94

    # 1. Ground Floor: Heritage Red-Brick & Dark Cedar Timber Storefront
    box_obj("TO_Ground_Core", (0.0, 0.10, H_g / 2.0), (W - 0.12, D - 0.22, H_g), M["to_brick_deep"], bevel=0.018, parent=hg)
    # Warm glowing bakery & maple coffee showcase windows
    box_obj("TO_Cafe_WinL", (-0.52, -0.29, 0.40), (0.66, 0.045, 0.50), M["podium_glass"], bevel=0.008, parent=hg)
    box_obj("TO_Cafe_WinR", ( 0.52, -0.29, 0.40), (0.66, 0.045, 0.50), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("TO_Cafe_Door", ( 0.00, -0.30, 0.36), (0.30, 0.045, 0.60), M["to_cedar"], bevel=0.008, parent=hg)
    box_obj("TO_Cafe_DoorGl",(0.00, -0.315, 0.40), (0.22, 0.025, 0.44), M["shop_interior"], bevel=0.004, parent=hg)

    # 4 Heritage Brick & Cedar Storefront Pilasters
    for idx, px in enumerate((-0.92, -0.32, 0.32, 0.92)):
        box_obj(f"TO_Pilaster_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["to_red_brick"], bevel=0.014, parent=hg)
        box_obj(f"TO_PilBase_{idx}",  (px, -D / 2.0 + 0.08, 0.08), (0.18, 0.18, 0.16), M["to_limestone"], bevel=0.012, parent=hg)

    # Canadian Maple-Red & Cream Striped Awning (y_world >= -0.96 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["ttc_red"] if si % 2 == 0 else M["to_cream"]
        box_obj(f"TO_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.10), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Outdoor Cedar Coffee Tables with Maple Pastries & Coffee Mugs (y_world = -0.88, clear of Ped_2!)
    for idx, tx in enumerate((-0.62, 0.42)):
        ty = -D / 2.0 - 0.14
        cyl_obj(f"TO_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.024, M["to_cedar"], vertices=16, parent=hg)
        cyl_obj(f"TO_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["to_iron"], vertices=10, parent=hg)
        cyl_obj(f"TO_CoffeeMug_{idx}", (tx - 0.030, ty - 0.01, 0.230), 0.020, 0.046, M["to_cream"], vertices=12, parent=hg)
        sphere_obj(f"TO_Pastry_{idx}", (tx + 0.032, ty + 0.01, 0.224), (0.034, 0.034, 0.020), M["maple_amber"], subdivisions=2, parent=hg)
        for dx, smat in ((-0.130, M["to_cedar"]), (0.130, M["ttc_red"])):
            cyl_obj(f"TO_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # Tiny Red-White Canadian Maple-Leaf Banner hanging cleanly from the front-left brick corner!
    box_obj("TO_Flag_Pole",   (-W / 2.0 - 0.15, -D / 2.0 + 0.02, H_g + 0.16), (0.30, 0.018, 0.018), M["to_iron"], bevel=0.003, parent=hg)
    box_obj("TO_Flag_Banner", (-W / 2.0 - 0.18, -D / 2.0 + 0.02, H_g + 0.04), (0.24, 0.014, 0.18), M["to_canada_flag"], bevel=0.002, parent=hg)

    # 2. Upper Floor: Heritage Toronto Red-Brick Victorian Loft with Limestone Lintels
    z_u = H_g + H_u / 2.0
    box_obj("TO_Upper_Core",  (0.0, 0.04, z_u), (W, D - 0.10, H_u), M["to_red_brick"], bevel=0.020, parent=hg)
    box_obj("TO_Mid_Ledge",   (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.072), M["to_limestone"], bevel=0.014, parent=hg)
    box_obj("TO_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.025), (W + 0.12, D + 0.12, 0.082), M["to_limestone"], bevel=0.016, parent=hg)

    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"TO_WinFrame_{bi}", (bx, -D / 2.0 + 0.055, z_u + 0.05), (0.44, 0.042, 0.52), M["to_cedar"], bevel=0.008, parent=hg)
        box_obj(f"TO_WinGlass_{bi}", (bx, -D / 2.0 + 0.040, z_u + 0.05), (0.36, 0.022, 0.44), wmat, bevel=0.004, parent=hg)
        # Cross muntin bars + limestone lintel & sill
        box_obj(f"TO_MullV_{bi}", (bx, -D / 2.0 + 0.028, z_u + 0.05), (0.020, 0.016, 0.44), M["to_cream"], bevel=0.002, parent=hg)
        box_obj(f"TO_MullH_{bi}", (bx, -D / 2.0 + 0.028, z_u + 0.06), (0.36, 0.016, 0.020), M["to_cream"], bevel=0.002, parent=hg)
        box_obj(f"TO_Lintel_{bi}",(bx, -D / 2.0 + 0.035, z_u + 0.33), (0.50, 0.060, 0.055), M["to_limestone"], bevel=0.008, parent=hg)
        box_obj(f"TO_Sill_{bi}",  (bx, -D / 2.0 + 0.035, z_u - 0.23), (0.48, 0.055, 0.042), M["to_limestone"], bevel=0.008, parent=hg)

    # Right Side Elevation (facing Road B): Heritage brick window + storefront glass
    box_obj("TO_SideWinF", (W / 2.0 + 0.008, 0.04, z_u + 0.05), (0.038, 0.44, 0.48), M["to_cedar"], bevel=0.008, parent=hg)
    box_obj("TO_SideWinG", (W / 2.0 + 0.018, 0.04, z_u + 0.05), (0.022, 0.34, 0.38), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("TO_SideLint", (W / 2.0 + 0.022, 0.04, z_u + 0.30), (0.055, 0.50, 0.050), M["to_limestone"], bevel=0.006, parent=hg)
    box_obj("TO_SideShop", (W / 2.0 - 0.04, 0.10, 0.40), (0.04, 0.44, 0.44), M["podium_glass"], bevel=0.008, parent=hg)

    # 3. Steep Dark-Slate Pitched Roof with Brick Chimney & Timber Gable Dormer
    z_r = H_g + H_u + 0.06
    box_obj("TO_Roof_Base",  (0.0, 0.02, z_r + 0.10), (W + 0.12, D + 0.10, 0.16), M["to_slate_roof"], bevel=0.022, parent=hg)
    box_obj("TO_Roof_Upper", (0.0, 0.02, z_r + 0.24), (W - 0.22, D - 0.24, 0.16), M["to_slate_roof"], bevel=0.022, parent=hg)
    box_obj("TO_Roof_Ridge", (0.0, 0.02, z_r + 0.33), (W - 0.18, 0.10, 0.055), M["to_copper_green"], bevel=0.010, parent=hg)
    # Front timber gable dormer + brick chimney
    box_obj("TO_Dormer_Box", (0.0, -D / 2.0 + 0.12, z_r + 0.20), (0.58, 0.30, 0.24), M["to_red_brick"], bevel=0.012, parent=hg)
    box_obj("TO_Dormer_Win", (0.0, -D / 2.0 - 0.025, z_r + 0.20), (0.34, 0.025, 0.16), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("TO_Dormer_Cap", (0.0, -D / 2.0 + 0.10, z_r + 0.34), (0.66, 0.34, 0.065), M["to_copper_green"], bevel=0.010, parent=hg)
    box_obj("TO_Chimney",    (-0.72, 0.18, z_r + 0.30), (0.20, 0.20, 0.38), M["to_brick_deep"], bevel=0.010, parent=hg)
    box_obj("TO_ChimneyCap", (-0.72, 0.18, z_r + 0.50), (0.25, 0.25, 0.045), M["to_limestone"], bevel=0.008, parent=hg)

    # 4. Crisp Toronto CoreText Signboards (ALL via sign_box!)
    sign_box("Sign_TO_Main",   (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.16, 0.07, 0.32), M["to_main_sign"], M["to_cedar"], face_axis="y", parent=hg)
    sign_box("Sign_TO_Maple",  (-W / 2.0 - 0.34, -D / 2.0 + 0.04, H_g + 0.58), (0.62, 0.075, 0.25), M["to_maple_sign"], M["to_iron"], face_axis="y", parent=hg)
    for bz in (H_g + 0.50, H_g + 0.66):
        box_obj(f"Sign_MP_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.10, 0.026, 0.026), M["to_iron"], bevel=0.004, parent=hg)
    sign_box("Sign_TO_Coffee", ( W / 2.0 + 0.32, -0.46, H_g + 0.72), (0.54, 0.072, 0.25), M["to_coffee_sign"], M["to_iron"], face_axis="y", parent=hg)
    for bz in (H_g + 0.64, H_g + 0.80):
        box_obj(f"Sign_CF_Brk_{bz:.2f}", ( W / 2.0 + 0.04, -0.46, bz), (0.12, 0.026, 0.026), M["to_iron"], bevel=0.004, parent=hg)
    sign_box("Sign_TO_Side",   ( W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.68, 0.25), M["to_side_sign"], M["to_limestone"], face_axis="x", parent=hg)

    # 5. Complete 360° Back Elevation (Brick windows, cedar door, AC units & KENSINGTON plaque)
    for bx in (-0.62, 0.0, 0.62):
        box_obj(f"TO_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.05), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=hg)
        box_obj(f"TO_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.030, z_u - 0.14), (0.36, 0.055, 0.036), M["to_limestone"], bevel=0.006, parent=hg)
    box_obj("TO_Back_Door",     (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.60), M["to_cedar"], bevel=0.008, parent=hg)
    box_obj("TO_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.64), M["to_limestone"], bevel=0.006, parent=hg)
    sign_box("Sign_TO_Back", (0.28, D / 2.0 + 0.06, 0.80), (0.68, 0.065, 0.24), M["to_back_sign"], M["to_limestone"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.68, 0.68)):
        box_obj(f"TO_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.42), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=hg)
        cyl_obj(f"TO_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.42), 0.062, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Vintage Wrought-Iron Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["to_iron"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.045), 0.056, 0.026, M["to_iron"], vertices=6, radius2=0.022, parent=lg)
        cyl_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.105), 0.046, 0.095, M["lantern_red"], vertices=6, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.165), 0.026, 0.024, M["to_iron"], vertices=6, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Toronto Street Features: Left Charcoal-Red TTC Shelter, TTC Totem & Crimson Maple Trees
# ---------------------------------------------------------------------------
def build_toronto_street_features(root, M):
    fg = make_empty("Toronto_Street_Features", parent=root)

    # 1. Charcoal-and-Red TTC Bus Shelter on LEFT sidewalk at (-2.25, -3.25)
    #    Clear of Anim_Pedestrian_1 at (-0.92, -3.22)!
    shg = make_empty("TO_TTC_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.58, 0.58):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["to_iron"], vertices=12, parent=shg)
    box_obj("Shelter_Canopy",  (0.0, -0.01, 0.89), (1.42, 0.60, 0.055), M["to_iron"], bevel=0.016, parent=shg)
    box_obj("Shelter_RedTrim", (0.0,  0.26, 0.88), (1.42, 0.055, 0.068), M["ttc_red"], bevel=0.010, parent=shg)
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.04, 0.065, 0.62), M["to_iron"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.92, 0.014, 0.50), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.92, 0.014, 0.50), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat",   (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["to_cedar"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["to_iron"], bevel=0.005, parent=shg)

    # 2. Crimson-White 'TTC' Metro Totem at (-2.12, -0.94)
    mg = make_empty("TO_TTC_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["to_iron"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["to_iron"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.38, 0.08, 0.36), M["metro_logo"], M["ttc_red"], face_axis="y", parent=mg)

    # 3. Toronto Street Drink Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["to_iron"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["ttc_red"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["pa_steel"], bevel=0.006, parent=vg)

    # 4. Brilliant Crimson-Red Canadian Autumn Maple Trees (clear of streetlamps, shelter & pedestrians!)
    maple_canopy = [M["maple_crimson"], M["maple_scarlet"], M["maple_amber"]]
    build_tree_generic("Tree_Maple_BackLeft",  (-3.26, -0.22, 0.0), 0.96, M["tree_bark"], maple_canopy, M, fg, seed=4161, style="round")
    build_tree_generic("Tree_Maple_RightSide", ( 3.46,  1.28, 0.0), 0.94, M["tree_bark"], maple_canopy, M, fg, seed=4162, style="round")
    build_tree_generic("Tree_Maple_RightFront",( 3.44, -3.32, 0.0), 0.78, M["tree_bark"], maple_canopy, M, fg, seed=4163, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_toronto_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_toronto_textures()
    M = create_toronto_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=416, bush_accent_mat=M["maple_crimson"])
    build_cn_tower(root, M)
    build_gooderham_flatiron(root, M)
    build_toronto_maple_cafe(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["ttc_red"],
        portal_accent_mat=M["ttc_red"],
        flower_mats=[M["maple_crimson"], M["maple_scarlet"], M["maple_amber"]],
        seed=417,
    )
    build_toronto_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["to_iron"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.18, 2.48, 0.0)

    # Signature Toronto Vehicles:
    #   - Iconic Orange-and-Teal Toronto Beck Taxi (Anim_Car_Taxi)
    #   - Crisp Red-and-White TTC Mini-Shuttle (Anim_Car_KeiVan)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["beck_orange"], M["beck_teal"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["ttc_red"],     M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.05, 6.24), loc2=(1.60, 2.55, 4.70))

    setup_studio_and_export(
        root,
        city_slug="toronto",
        opts=opts,
        sky_top="#6aa8e8",
        sky_mid="#c6e0f7",
        sky_bot="#f5ece3",
        ortho_scale=13.6,
        target_z=1.82,
    )


if __name__ == "__main__":
    build_toronto_diorama()
