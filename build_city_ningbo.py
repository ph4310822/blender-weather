"""Ningbo (宁波) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Ningbo Center Lotus Tower (宁波中心大厦) — graceful lotus-petal tapered glass skyscraper (z = 0..5.15)
                with sweeping vertical silver petal mullions opening gently toward a glowing cyan-gold lotus crown
  - Back-Right: Ningbo Old Bund Gothic Red-Brick Clock Tower & Tianyi Pavilion Roof (老外滩钟楼与书楼) — unmistakable
                crimson-brick pointed-spire waterfront clock tower with crisp white glowing clock faces on all 4 sides,
                flanked by a dark-tile Jiangnan eaves wing (y_max <= 2.42)
  - Front-Ctr:  Nantang Old Street Tangyuan & Seafood House (南塘老街汤圆铺) — Jiangnan dark-wood & cream-plaster portico,
                grey barrel tiles, warm glowing dining counter (y >= -1.12), crisp signs (宁波汤圆/老外滩/天一阁/三江口) & 4 lanterns
  - Elevated:   Ningbo Rail Transit white + harbor-sky-blue stripe train + red camellia viaduct planters
  - Street:     Ningbo Metro teal 'NB' totem, harbour-blue canopy bus shelter on LEFT sidewalk (-2.26, -3.34),
                blooming Red Camellia Trees (宁波市花茶花), Ningbo mint-green & white taxi

Outputs:
  models/ningbo.blend, models/ningbo.glb, models/ningbo_preview.png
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


def make_clock_face_image(name="Tex_NB_Clock_Face"):
    """Crisp vintage Old Bund white glowing Gothic clock dial with Roman-style tick marks & hands."""
    w, h = 256, 256
    img = np.zeros((h, w, 4), dtype=np.float32)
    img[..., :3] = (0.20, 0.16, 0.15)
    img[..., 3] = 1.0
    # Outer gilt bronze bezel & warm illuminated ivory dial
    draw_circle(img, 0.50, 0.50, 0.48, (0.86, 0.72, 0.34))
    draw_circle(img, 0.50, 0.50, 0.43, (0.99, 0.97, 0.90))
    draw_circle(img, 0.50, 0.50, 0.39, (0.95, 0.92, 0.84))
    draw_circle(img, 0.50, 0.50, 0.37, (0.99, 0.98, 0.93))

    # 12 hour markers around the dial
    dark = (0.14, 0.16, 0.22)
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        r_m = 0.315
        cx = 0.50 + math.cos(ang) * r_m
        cy = 0.50 + math.sin(ang) * r_m
        rad = 0.032 if k % 3 == 0 else 0.020
        draw_circle(img, cx, cy, rad, dark)

    # Draw crisp clock hands (10:10 classic showcase pose) via pixel distance to segments
    yy, xx = np.mgrid[0:h, 0:w]
    nx = xx / float(w)
    ny = yy / float(h)

    def draw_seg(x0, y0, x1, y1, half_w, col):
        vx, vy = x1 - x0, y1 - y0
        l2 = vx * vx + vy * vy
        t = np.clip(((nx - x0) * vx + (ny - y0) * vy) / max(l2, 1e-6), 0.0, 1.0)
        dx = nx - (x0 + t * vx)
        dy = ny - (y0 + t * vy)
        dist = np.sqrt(dx * dx + dy * dy) - half_w
        alpha = np.clip(0.5 - dist * w * 0.85, 0.0, 1.0)
        for c in range(3):
            img[..., c] = img[..., c] * (1.0 - alpha) + col[c] * alpha

    # Hour hand pointing ~10 o'clock (angle 145 deg in bottom-up coords)
    draw_seg(0.50, 0.50, 0.50 - 0.17, 0.50 + 0.12, 0.022, dark)
    # Minute hand pointing ~2 o'clock (angle 30 deg)
    draw_seg(0.50, 0.50, 0.50 + 0.24, 0.50 + 0.14, 0.016, dark)
    # Center brass boss
    draw_circle(img, 0.50, 0.50, 0.042, (0.78, 0.60, 0.24))
    return numpy_to_blender_image(name, img)


def generate_ningbo_textures():
    textures = generate_common_textures(seed=3302, sidewalk_tint=(0.81, 0.81, 0.79))
    textures["nb_clock"] = make_clock_face_image()
    textures["nb_main_sign"] = make_cjk_sign_image(
        "Tex_NB_Main_Sign",
        "宁波汤圆",
        bg_hex="#172c47",
        fg_hex="#ffe27a",
        border_hex="#e6b945",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["nb_vert_sign"] = make_cjk_sign_image(
        "Tex_NB_Vert_Sign",
        "老外滩",
        bg_hex="#8a2024",
        fg_hex="#fff0cc",
        border_hex="#e0b044",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    textures["nb_side_sign"] = make_cjk_sign_image(
        "Tex_NB_Side_Sign",
        "天一阁",
        bg_hex="#36241b",
        fg_hex="#f5df98",
        border_hex="#c9a24b",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["nb_back_sign"] = make_cjk_sign_image(
        "Tex_NB_Back_Sign",
        "三江口",
        bg_hex="#125468",
        fg_hex="#eef9ff",
        border_hex="#5fd4e8",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_NB_Metro_Logo",
        "NB",
        bg_hex="#0e8a8a",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_ningbo_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#b58d64", soil_dark_hex="#544b46", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18
    em_clock = 2.4 if night_mode else 0.24

    M.update({
        # Old Bund Gothic Red-Brick Clock Tower & Tianyi Pavilion Jiangnan Wing
        "bund_brick": make_mat("Mat_NB_Bund_Brick", hex_col("#a6362c"), roughness=0.70, specular=0.18),
        "bund_stone": make_mat("Mat_NB_Bund_Stone", hex_col("#ede4d3"), roughness=0.62, specular=0.22),
        "bund_spire": make_mat("Mat_NB_Bund_Spire", hex_col("#333d4a"), roughness=0.46, metallic=0.28),
        "bund_gold": make_mat("Mat_NB_Bund_Gold", hex_col("#f0c240"), roughness=0.24, metallic=0.78),
        "clock_face": make_mat("Mat_NB_Clock_Face", hex_col("#fffaf0"), roughness=0.22, emission_strength=em_clock, image=textures["nb_clock"], image_emission=True),

        # Nantang Old Street Jiangnan Architecture (Dark Timber, Cream Plaster, Barrel Grey Tile)
        "jn_plaster": make_mat("Mat_NB_JN_Plaster", hex_col("#f4efe4"), roughness=0.62, specular=0.18),
        "jn_wood": make_mat("Mat_NB_JN_Wood", hex_col("#4a291d"), roughness=0.52),
        "jn_tile": make_mat("Mat_NB_JN_Tile", hex_col("#3a424d"), roughness=0.50, specular=0.30),
        "porcelain_white": make_mat("Mat_NB_Porcelain", hex_col("#fafbfd"), roughness=0.20, coat=0.50),

        # Signs (WebGL contract names!)
        "nb_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#172c47"), roughness=0.26, emission_strength=em_sign, image=textures["nb_main_sign"], image_emission=True),
        "nb_vert_sign": make_mat("Mat_PA_Sign", hex_col("#8a2024"), roughness=0.26, emission_strength=em_sign, image=textures["nb_vert_sign"], image_emission=True),
        "nb_side_sign": make_mat("Mat_Neon_Pink", hex_col("#36241b"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["nb_side_sign"], image_emission=True),
        "nb_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#125468"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["nb_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#0e8a8a"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "metro_harbor": make_mat("Mat_NB_Metro_Harbor", hex_col("#1c96d4"), roughness=0.24, metallic=0.20, coat=0.50),
        "shelter_harbor": make_mat("Mat_NB_Shelter_Blue", hex_col("#1a6d9e"), roughness=0.28, metallic=0.26, coat=0.45),
        "taxi_mint": make_mat("Mat_NB_Taxi_Mint", hex_col("#26b37d"), roughness=0.24, coat=0.56),
        "bus_harbor": make_mat("Mat_NB_Bus_Harbor", hex_col("#1e78b4"), roughness=0.26, coat=0.48),

        # Ningbo City Flower: Blooming Red Camellia Trees (茶花)
        "camellia_bark": make_mat("Mat_NB_Camellia_Bark", hex_col("#5c4436"), roughness=0.82),
        "camellia_deep": make_mat("Mat_NB_Camellia_LeafDeep", hex_col("#1d6634"), roughness=0.52, coat=0.20),
        "camellia_emerald": make_mat("Mat_NB_Camellia_LeafMid", hex_col("#2d8746"), roughness=0.54, coat=0.18),
        "camellia_red": make_mat("Mat_NB_Camellia_Red", hex_col("#de1f36"), roughness=0.44),
        "camellia_pink": make_mat("Mat_NB_Camellia_Pink", hex_col("#f26888"), roughness=0.46),
        "camellia_white": make_mat("Mat_NB_Camellia_White", hex_col("#fff2f4"), roughness=0.46),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Ningbo Center Lotus Tower (宁波中心大厦 — Lotus-Petal Supertall!)
# ---------------------------------------------------------------------------
def _lotus_ring(r, f, n_pts=32):
    """Graceful 4-petal lotus silhouette with rounded petals that open gently at the crown."""
    pts = []
    # Gentle petal curvature: 4 rounded lotus lobes rotating subtly by 12 deg across height
    rot = math.radians(45.0) + f * math.radians(10.0)
    lobe = 0.115 * (1.0 + 0.30 * f)
    for i in range(n_pts):
        t = (i / n_pts) * 2.0 * math.pi
        rad = r * (1.0 + lobe * math.cos(4.0 * (t - rot)) - 0.025 * math.cos(8.0 * (t - rot)))
        pts.append((math.cos(t) * rad, math.sin(t) * rad))
    return pts


def build_ningbo_lotus_tower(root, M):
    ng = make_empty("Landmark_Ningbo_Center", location=(-2.35, 1.25, 0.0), parent=root)

    # 1. Harbor Plaza Podium Base (r = 0.88, cleanly clear of viaduct y_min = 2.63)
    cyl_obj("NB_Podium_Base", (0.0, 0.0, 0.16), 0.88, 0.32, M["podium_glass"], vertices=32, bevel=0.014, parent=ng)
    cyl_obj("NB_Podium_Cap",  (0.0, 0.0, 0.34), 0.92, 0.06, M["pa_steel"], vertices=32, bevel=0.014, parent=ng)

    # 2. Lofted Tapered Lotus-Petal Glass Tower (z = 0.34 .. 4.92)
    z0, z1 = 0.34, 4.92
    n_rings = 22
    n_pts = 32

    def lotus_radius(f):
        # Soft swell near lower-mid section, then slender taper to graceful open lotus crown!
        return 0.74 * (1.0 + 0.05 * math.sin(f * math.pi) - 0.44 * (f ** 1.18))

    bm = bmesh.new()
    rings_v = []
    for ri in range(n_rings + 1):
        f = ri / n_rings
        z = z0 + f * (z1 - z0)
        r = lotus_radius(f)
        pts2 = _lotus_ring(r, f, n_pts=n_pts)
        rings_v.append([bm.verts.new((x, y, z)) for (x, y) in pts2])
    bm.verts.ensure_lookup_table()
    for ri in range(n_rings):
        for i in range(n_pts):
            j = (i + 1) % n_pts
            bm.faces.new([rings_v[ri][i], rings_v[ri][j], rings_v[ri + 1][j], rings_v[ri + 1][i]])
    bm.faces.new(list(reversed(rings_v[0])))
    bm.faces.new(rings_v[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("NB_Lotus_Glass", bm, M["pa_glass"], parent=ng, smooth=True)

    # 3. Sweeping Vertical Silver Petal Mullions + Peeling Lotus Crown Petals (reaching z = 5.15!)
    for k in range(8):
        is_crest = (k % 2 == 0)
        pts_m = []
        for ri in range(n_rings + 1):
            f = ri / n_rings
            z = z0 + f * (z1 - z0)
            rot = math.radians(45.0) + f * math.radians(10.0)
            ang = rot + (k / 8.0) * 2.0 * math.pi
            lobe = 0.115 * (1.0 + 0.30 * f)
            r = lotus_radius(f) * (1.0 + lobe * math.cos(4.0 * (ang - rot)) - 0.025 * math.cos(8.0 * (ang - rot))) * 1.022
            pts_m.append((math.cos(ang) * r, math.sin(ang) * r, z))
        # Extend the 4 main lotus petal crests gracefully upward & slightly outward into blooming crown tips!
        if is_crest:
            ang_top = math.radians(45.0) + math.radians(10.0) + (k / 8.0) * 2.0 * math.pi
            r_top = lotus_radius(1.0) * 1.14
            pts_m.append((math.cos(ang_top) * (r_top * 1.06), math.sin(ang_top) * (r_top * 1.06), 5.06))
            pts_m.append((math.cos(ang_top) * (r_top * 1.10), math.sin(ang_top) * (r_top * 1.10), 5.15))
        tube_curve(f"NB_PetalMullion_{k}", pts_m, 0.024 if is_crest else 0.015, M["pa_steel"], parent=ng, bevel_res=3)

        if is_crest:
            # Cyan-Gold vertical LED ribbon tracing the opening lotus petals!
            led_pts = [(p[0] * 1.025, p[1] * 1.025, p[2]) for p in pts_m[4:]]
            lmat = M["cbd_led_cyan"] if k % 4 == 0 else M["cbd_led_gold"]
            tube_curve(f"NB_PetalLED_{k}", led_pts, 0.015, lmat, parent=ng, bevel_res=2)

    # 4. Horizontal Silver Floor Rings + Warm Office Windows
    rng = random.Random(3303)
    for zi in range(1, 10):
        f = zi / 10.0
        z = z0 + f * (z1 - z0)
        r = lotus_radius(f) * 1.016
        is_belt = zi in (3, 6, 9)
        pts2 = _lotus_ring(r, f, n_pts=32)
        pts3 = [(x, y, z) for (x, y) in pts2] + [(pts2[0][0], pts2[0][1], z)]
        tube_curve(f"NB_Ring_{zi}", pts3, 0.024 if is_belt else 0.013, M["pa_steel"] if is_belt else M["pa_steel_dark"], parent=ng, bevel_res=2)

        zw = z - 0.22
        fw = max(0.0, f - 0.04)
        rw = lotus_radius(fw) * 1.005
        wpts = _lotus_ring(rw, fw, n_pts=32)
        for wi in range(0, 32, 4):
            if rng.random() < 0.70:
                wx, wy = wpts[wi]
                nx_p, ny_p = wpts[(wi + 1) % 32]
                px_p, py_p = wpts[(wi - 1) % 32]
                tang = math.atan2(ny_p - py_p, nx_p - px_p)
                wmat = M["window_lit_warm"] if (zi + wi) % 2 == 0 else M["window_lit_soft"]
                box_obj(f"NB_Win_{zi}_{wi}", (wx, wy, zw), (0.18, 0.022, 0.085), wmat, bevel=0.004, rotation=(0, 0, tang), parent=ng)

    # 5. Glowing Cyan-Gold Lotus Blossom Crown (sculpted arching petal rims & luminous core, z = 4.92 .. 5.15)!
    r_c = lotus_radius(1.0) * 1.04
    cpts2 = _lotus_ring(r_c, 1.0, n_pts=32)
    cpts3 = [(x, y, 4.94) for (x, y) in cpts2] + [(cpts2[0][0], cpts2[0][1], 4.94)]
    tube_curve("NB_Crown_Ring", cpts3, 0.028, M["bamboo_crown"], parent=ng, bevel_res=4)
    # 4 Graceful Sculpted Lotus-Petal Arching Rims blooming softly upward & outward!
    for k in range(4):
        a_mid = math.radians(45.0) + math.radians(10.0) + k * (math.pi / 2.0)
        a_span = math.radians(38.0)
        petal_arch = []
        for s_i in range(9):
            u = (s_i / 8.0) * 2.0 - 1.0  # -1 .. +1 across petal width
            a = a_mid + u * a_span
            peak = math.cos(u * math.pi * 0.5)
            rp = lotus_radius(1.0) * (1.02 + 0.18 * peak)
            zp = 4.92 + 0.24 * (peak ** 1.3)
            petal_arch.append((math.cos(a) * rp, math.sin(a) * rp, zp))
        tube_curve(f"NB_LotusArch_{k}", petal_arch, 0.020, M["pa_steel"], parent=ng, bevel_res=3)
        led_arch = [(p[0] * 1.02, p[1] * 1.02, p[2] + 0.015) for p in petal_arch]
        tube_curve(f"NB_LotusArchLED_{k}", led_arch, 0.014, M["bamboo_crown"] if k % 2 == 0 else M["cbd_led_gold"], parent=ng, bevel_res=2)
    # Subtle glowing inner lotus skylight dome
    cyl_obj("NB_Crown_Skylight", (0.0, 0.0, 4.96), lotus_radius(1.0) * 0.80, 0.08, M["bamboo_crown"], vertices=24, radius2=lotus_radius(1.0) * 0.56, parent=ng)

    return ng


# ---------------------------------------------------------------------------
# Landmark #2: Old Bund Gothic Red-Brick Clock Tower & Tianyi Pavilion Wing
# ---------------------------------------------------------------------------
def build_old_bund_clock_and_tianyi(root, M):
    """Unmistakable Old Bund crimson-brick Gothic Clock Tower (4 glowing clock faces + spire) + Tianyi Pavilion Jiangnan wing!"""
    # Centered at (0.20, 1.44), total footprint x ∈ [-0.66, +1.08], y ∈ [0.80, 2.18] strictly <= 2.42!
    bg = make_empty("Landmark_OldBund_Tianyi", location=(0.20, 1.44, 0.0), parent=root)

    # 1. Unified Carved Waterfront Stone Terrace Plinth
    box_obj("OB_Plaza_Plinth", (0.08, 0.0, 0.09), (1.68, 1.24, 0.18), M["bund_stone"], bevel=0.016, parent=bg)

    # 2. Old Bund Gothic Red-Brick Clock Tower (left-center at local x = -0.28, y = 0.02)
    tx, ty = -0.28, 0.02
    tw = 0.72
    z0 = 0.18
    # Ground-to-belfry crimson brick shaft (z = 0.18 .. 2.74)
    box_obj("OB_Tower_Lower", (tx, ty, z0 + 0.90), (tw, tw, 1.80), M["bund_brick"], bevel=0.018, parent=bg)
    box_obj("OB_Tower_ClockStage", (tx, ty, z0 + 2.18), (tw - 0.04, tw - 0.04, 0.76), M["bund_brick"], bevel=0.016, parent=bg)

    # Cream Stone Gothic Corner Buttresses & Horizontal Stringcourses!
    for sx_s in (-1, 1):
        for sy_s in (-1, 1):
            bx = tx + sx_s * (tw * 0.5 - 0.02)
            by = ty + sy_s * (tw * 0.5 - 0.02)
            box_obj(f"OB_Buttress_{sx_s}_{sy_s}", (bx, by, z0 + 1.26), (0.11, 0.11, 2.52), M["bund_stone"], bevel=0.012, parent=bg)
    for cz in (z0 + 0.06, z0 + 0.92, z0 + 1.80, z0 + 2.56):
        box_obj(f"OB_Stringcourse_{cz:.2f}", (tx, ty, cz), (tw + 0.08, tw + 0.08, 0.075), M["bund_stone"], bevel=0.012, parent=bg)

    # Tall Glowing Gothic Lancet Windows on all 4 sides of lower & mid tower!
    for face_i, (dx, dy, rot_z) in enumerate(((0, -1, 0), (0, 1, 0), (1, 0, math.pi / 2), (-1, 0, math.pi / 2))):
        # Lower lancet window + cream pointed hood
        wx = tx + dx * (tw * 0.5 + 0.008)
        wy = ty + dy * (tw * 0.5 + 0.008)
        box_obj(f"OB_LancetLow_{face_i}", (wx, wy, z0 + 0.48), (0.22, 0.032, 0.46), M["window_lit_warm"], bevel=0.006, rotation=(0, 0, rot_z), parent=bg)
        box_obj(f"OB_LancetMid_{face_i}", (wx, wy, z0 + 1.36), (0.24, 0.032, 0.50), M["window_lit_warm"], bevel=0.006, rotation=(0, 0, rot_z), parent=bg)
        # Cream lancet frames
        box_obj(f"OB_FrameMid_{face_i}", (tx + dx * (tw * 0.5 + 0.014), ty + dy * (tw * 0.5 + 0.014), z0 + 1.63), (0.30, 0.045, 0.055), M["bund_stone"], bevel=0.008, rotation=(0, 0, rot_z), parent=bg)

    # CRISP WHITE GLOWING CLOCK FACES ON ALL 4 SIDES! (using sign_box for guaranteed non-mirrored UV!)
    z_clock = z0 + 2.18
    # Front (-Y) and Back (+Y) clock faces
    sign_box("OB_Clock_FB", (tx, ty, z_clock), (0.48, tw + 0.02, 0.48), M["clock_face"], M["bund_stone"], face_axis="y", parent=bg)
    # Left (-X) and Right (+X) clock faces
    sign_box("OB_Clock_LR", (tx, ty, z_clock), (tw + 0.02, 0.48, 0.48), M["clock_face"], M["bund_stone"], face_axis="x", parent=bg)

    # Dramatic Steep Gothic Dark-Slate Pointed Spire + Corner Pinnacles + Gilded Cross Finial (z = 2.74 .. 4.02)!
    z_sp = z0 + 2.58
    # 4 Gothic corner pinnacle spirelets
    for sx_s in (-1, 1):
        for sy_s in (-1, 1):
            px = tx + sx_s * (tw * 0.44)
            py = ty + sy_s * (tw * 0.44)
            cyl_obj(f"OB_Pinnacle_{sx_s}_{sy_s}", (px, py, z_sp + 0.16), 0.068, 0.34, M["bund_stone"], vertices=4, radius2=0.008, rotation=(0, 0, math.radians(45)), parent=bg)
    # Main steep octagonal Gothic spire
    cyl_obj("OB_Spire_Main", (tx, ty, z_sp + 0.58), 0.36, 1.16, M["bund_spire"], vertices=8, radius2=0.018, rotation=(0, 0, math.radians(22.5)), parent=bg)
    # Glowing gold collar at spire base for crisp night silhouette!
    cyl_obj("OB_Spire_LED", (tx, ty, z_sp + 0.03), 0.375, 0.036, M["cbd_led_gold"], vertices=8, rotation=(0, 0, math.radians(22.5)), parent=bg)
    # Gilded spire cross/finial
    cyl_obj("OB_Finial_Pole", (tx, ty, z_sp + 1.24), 0.018, 0.24, M["bund_gold"], vertices=10, parent=bg)
    box_obj("OB_Finial_Cross", (tx, ty, z_sp + 1.28), (0.14, 0.026, 0.026), M["bund_gold"], bevel=0.004, parent=bg)
    sphere_obj("OB_Finial_Orb", (tx, ty, z_sp + 1.15), 0.042, M["bund_gold"], subdivisions=2, parent=bg)

    # 3. Tianyi Pavilion Jiangnan Dark-Tile Eaves Wing (天一阁书楼) flanking right side at local x = +0.44, y = 0.02!
    wx, wy = 0.44, 0.02
    ww, wd = 0.78, 0.90
    box_obj("TY_Ground_Wall", (wx, wy, z0 + 0.36), (ww, wd, 0.72), M["jn_plaster"], bevel=0.016, parent=bg)
    box_obj("TY_Upper_Wall",  (wx, wy, z0 + 1.00), (ww - 0.08, wd - 0.10, 0.56), M["jn_wood"], bevel=0.014, parent=bg)
    # Warm library lattice windows on front, right & back
    for ly in (-wd * 0.5 - 0.008, wd * 0.5 + 0.008):
        box_obj(f"TY_WinG_{ly:.2f}", (wx, wy + ly, z0 + 0.36), (0.46, 0.03, 0.40), M["shop_interior"], bevel=0.006, parent=bg)
        box_obj(f"TY_WinU_{ly:.2f}", (wx, wy + ly * 0.88, z0 + 1.00), (0.42, 0.03, 0.32), M["window_lit_warm"], bevel=0.006, parent=bg)
    box_obj("TY_WinSide_G", (wx + ww * 0.5 + 0.008, wy, z0 + 0.36), (0.03, 0.48, 0.40), M["shop_interior"], bevel=0.006, parent=bg)
    box_obj("TY_WinSide_U", (wx + ww * 0.45 + 0.008, wy, z0 + 1.00), (0.03, 0.42, 0.32), M["window_lit_warm"], bevel=0.006, parent=bg)

    # Lower Jiangnan dark-tile eave skirt
    box_obj("TY_Eave_Low", (wx, wy, z0 + 0.73), (ww + 0.18, wd + 0.18, 0.065), M["jn_tile"], bevel=0.016, parent=bg)
    # Sweeping pitched upper Jiangnan dark-tile roof with crisp white gable coping!
    z_tr = z0 + 1.28
    bm = bmesh.new()
    hx0, hy0 = (ww + 0.22) * 0.5, (wd + 0.20) * 0.5
    hx1, hy1 = (ww + 0.04) * 0.5, 0.05
    vb = [bm.verts.new(p) for p in ((wx - hx0, wy - hy0, z_tr), (wx + hx0, wy - hy0, z_tr), (wx + hx0, wy + hy0, z_tr), (wx - hx0, wy + hy0, z_tr))]
    vt = [bm.verts.new(p) for p in ((wx - hx1, wy - hy1, z_tr + 0.40), (wx + hx1, wy - hy1, z_tr + 0.40), (wx + hx1, wy + hy1, z_tr + 0.40), (wx - hx1, wy + hy1, z_tr + 0.40))]
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("TY_Roof_Main", bm, M["jn_tile"], parent=bg, smooth=False)
    box_obj("TY_Roof_Ridge", (wx, wy, z_tr + 0.42), (ww + 0.10, 0.075, 0.07), M["jn_plaster"], bevel=0.012, parent=bg)
    # Stepped white Jiangnan gable end on right (+X)
    box_obj("TY_Gable_Low", (wx + ww * 0.48, wy, z_tr + 0.14), (0.09, wd + 0.06, 0.28), M["jn_plaster"], bevel=0.010, parent=bg)
    box_obj("TY_Gable_Top", (wx + ww * 0.48, wy, z_tr + 0.34), (0.09, wd * 0.52, 0.24), M["jn_plaster"], bevel=0.010, parent=bg)
    box_obj("TY_Gable_Cap", (wx + ww * 0.48, wy, z_tr + 0.48), (0.12, wd * 0.56, 0.045), M["jn_tile"], bevel=0.008, parent=bg)

    return bg


# ---------------------------------------------------------------------------
# Hero Street Building: Nantang Old Street Tangyuan & Seafood House (南塘老街汤圆铺)
# ---------------------------------------------------------------------------
def build_nantang_tangyuan_house(root, M):
    ng = make_empty("Hero_Nantang_Tangyuan", location=(-0.34, -0.20, 0.0), parent=root)
    W, D = 2.14, 1.12
    H_g, H_u = 0.78, 0.86

    # 1. Ground Floor: Jiangnan Dark-Wood Timber Portico & Warm Glowing Tangyuan/Seafood Dining Counter
    box_obj("NT_Ground_Core", (0.0, 0.10, H_g / 2.0), (W - 0.10, D - 0.22, H_g), M["jn_plaster"], bevel=0.018, parent=ng)
    box_obj("NT_Stone_Plinth", (0.0, 0.0, 0.055), (W + 0.04, D + 0.04, 0.11), M["bund_stone"], bevel=0.012, parent=ng)
    # Warm glowing tangyuan counter & traditional wooden folding screens
    box_obj("NT_Shop_Glow", (0.0, -D / 2.0 + 0.16, 0.40), (W - 0.34, 0.05, 0.54), M["shop_interior"], bevel=0.008, parent=ng)
    box_obj("NT_Counter",   (0.0, -D / 2.0 + 0.10, 0.25), (1.28, 0.14, 0.045), M["jn_wood"], bevel=0.008, parent=ng)
    for mx in (-0.64, -0.22, 0.22, 0.64):
        box_obj(f"NT_Mullion_{mx:.2f}", (mx, -D / 2.0 + 0.12, 0.40), (0.032, 0.036, 0.54), M["jn_wood"], bevel=0.004, parent=ng)

    # 4 Front Dark-Wood Jiangnan Portico Columns + Grey Barrel-Tile Porch Eave (y >= -0.98!)
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        cyl_obj(f"NT_Col_{idx}", (px, -D / 2.0 + 0.06, H_g / 2.0), 0.046, H_g, M["jn_wood"], vertices=12, parent=ng)
        cyl_obj(f"NT_ColBase_{idx}", (px, -D / 2.0 + 0.06, 0.08), 0.072, 0.12, M["bund_stone"], vertices=12, parent=ng)
    box_obj("NT_Porch_Eave", (0.0, -D / 2.0 - 0.12, H_g - 0.04), (W + 0.16, 0.36, 0.065), M["jn_tile"], bevel=0.014, rotation=(math.radians(16), 0, 0), parent=ng)

    # Sidewalk Tangyuan Dining Tables & White Porcelain Tangyuan Bowls (y = -0.92, clear of curb & Ped_2!)
    for idx, tx in enumerate((-0.62, 0.02)):
        box_obj(f"NT_Table_{idx}", (tx, -D / 2.0 - 0.14, 0.19), (0.20, 0.18, 0.028), M["jn_wood"], bevel=0.006, parent=ng)
        cyl_obj(f"NT_TableLeg_{idx}", (tx, -D / 2.0 - 0.14, 0.095), 0.018, 0.18, M["jn_wood"], vertices=10, parent=ng)
        # White porcelain bowl with Ningbo glutinous-rice tangyuan!
        cyl_obj(f"NT_Bowl_{idx}", (tx, -D / 2.0 - 0.14, 0.222), 0.042, 0.036, M["porcelain_white"], vertices=14, radius2=0.052, parent=ng)
        for dx_b in (-0.016, 0.016):
            sphere_obj(f"NT_Tangyuan_{idx}_{dx_b:.2f}", (tx + dx_b, -D / 2.0 - 0.14, 0.244), 0.016, M["porcelain_white"], subdivisions=2, parent=ng)
        for dx in (-0.14, 0.14):
            cyl_obj(f"NT_Stool_{idx}_{dx:.2f}", (tx + dx, -D / 2.0 - 0.14, 0.10), 0.040, 0.11, M["stool_red"], vertices=12, parent=ng)

    # 2. Second Floor: Jiangnan White-Cream Plaster & Dark-Wood Timber Framing + Lattice Windows
    z_u = H_g + H_u / 2.0
    box_obj("NT_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["jn_plaster"], bevel=0.020, parent=ng)
    # Dark-wood horizontal tie-beam & vertical timber posts framing the facade
    box_obj("NT_Beam_Mid", (0.0, 0.0, H_g + 0.04), (W + 0.06, D + 0.06, 0.065), M["jn_wood"], bevel=0.010, parent=ng)
    for px in (-1.03, -0.35, 0.35, 1.03):
        box_obj(f"NT_TimberPost_{px:.2f}", (px, -D / 2.0 - 0.01, z_u), (0.075, 0.045, H_u), M["jn_wood"], bevel=0.008, parent=ng)

    # 3 Warm Jiangnan Carved Lattice Windows
    for bi, bx in enumerate((-0.68, 0.0, 0.68)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"NT_UpFrame_{bi}", (bx, -D / 2.0 - 0.015, z_u + 0.02), (0.46, 0.045, 0.50), M["jn_wood"], bevel=0.008, parent=ng)
        box_obj(f"NT_UpGlow_{bi}",  (bx, -D / 2.0 - 0.028, z_u + 0.02), (0.36, 0.025, 0.40), wmat, bevel=0.005, parent=ng)
        box_obj(f"NT_UpBarV_{bi}",  (bx, -D / 2.0 - 0.036, z_u + 0.02), (0.024, 0.020, 0.40), M["jn_wood"], bevel=0.004, parent=ng)
        box_obj(f"NT_UpBarH_{bi}",  (bx, -D / 2.0 - 0.036, z_u + 0.02), (0.36, 0.020, 0.024), M["jn_wood"], bevel=0.004, parent=ng)
        box_obj(f"NT_UpRail_{bi}",  (bx, -D / 2.0 - 0.052, z_u - 0.23), (0.48, 0.06, 0.05), M["jn_wood"], bevel=0.008, parent=ng)

    # Side-Right Elevation (facing Road B) with matching dark-wood lattice mullions
    box_obj("NT_SideFrame_U", (W / 2.0 + 0.012, 0.06, z_u + 0.02), (0.045, 0.46, 0.46), M["jn_wood"], bevel=0.008, parent=ng)
    box_obj("NT_SideGlow_U",  (W / 2.0 + 0.026, 0.06, z_u + 0.02), (0.025, 0.36, 0.36), M["window_lit_warm"], bevel=0.005, parent=ng)
    box_obj("NT_SideBarV_U",  (W / 2.0 + 0.034, 0.06, z_u + 0.02), (0.018, 0.022, 0.36), M["jn_wood"], bevel=0.004, parent=ng)
    box_obj("NT_SideBarH_U",  (W / 2.0 + 0.034, 0.06, z_u + 0.02), (0.018, 0.36, 0.022), M["jn_wood"], bevel=0.004, parent=ng)
    box_obj("NT_SideWin_G",   (W / 2.0 - 0.03, 0.12, 0.39), (0.04, 0.44, 0.46), M["shop_interior"], bevel=0.008, parent=ng)

    # 3. Grey Barrel-Tile Pitched Jiangnan Roof + Stepped White Plaster Gables!
    z_r = H_g + H_u
    bm = bmesh.new()
    hx0, hy0 = (W + 0.24) * 0.5, (D + 0.24) * 0.5
    hx1, hy1 = (W - 0.04) * 0.5, 0.06
    vb = [bm.verts.new(p) for p in ((-hx0, -hy0, z_r - 0.02), (hx0, -hy0, z_r - 0.02), (hx0, hy0, z_r - 0.02), (-hx0, hy0, z_r - 0.02))]
    vt = [bm.verts.new(p) for p in ((-hx1, -hy1, z_r + 0.44), (hx1, -hy1, z_r + 0.44), (hx1, hy1, z_r + 0.44), (-hx1, hy1, z_r + 0.44))]
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("NT_Roof_Main", bm, M["jn_tile"], parent=ng, smooth=False)
    box_obj("NT_Roof_Ridge", (0.0, 0.0, z_r + 0.46), (W + 0.04, 0.085, 0.075), M["jn_plaster"], bevel=0.014, parent=ng)
    # Crisp barrel-tile ribs running down front & back slopes
    for ti in range(-5, 6):
        rx = ti * 0.19
        tube_curve(f"NT_TileRibF_{ti}", [(rx, -hy0 + 0.02, z_r), (rx, -hy1, z_r + 0.44)], 0.012, M["jn_tile"], parent=ng, bevel_res=2)
        tube_curve(f"NT_TileRibB_{ti}", [(rx,  hy0 - 0.02, z_r), (rx,  hy1, z_r + 0.44)], 0.012, M["jn_tile"], parent=ng, bevel_res=2)
    # Stepped Jiangnan gable walls at both ends
    for sx_s in (-1, 1):
        gx = sx_s * (W / 2.0 + 0.01)
        box_obj(f"NT_GableLow_{sx_s}", (gx, 0.0, z_r + 0.12), (0.11, D + 0.12, 0.24), M["jn_plaster"], bevel=0.012, parent=ng)
        box_obj(f"NT_GableCapL_{sx_s}", (gx, 0.0, z_r + 0.25), (0.15, D + 0.16, 0.045), M["jn_tile"], bevel=0.008, parent=ng)
        box_obj(f"NT_GableTop_{sx_s}", (gx, 0.0, z_r + 0.34), (0.11, D * 0.56, 0.24), M["jn_plaster"], bevel=0.012, parent=ng)
        box_obj(f"NT_GableCapT_{sx_s}", (gx, 0.0, z_r + 0.47), (0.15, D * 0.60, 0.048), M["jn_tile"], bevel=0.008, parent=ng)

    # 4. Crisp Native Chinese Signs via sign_box!
    # Main Fascia: 宁波汤圆
    sign_box("Sign_NB_Main", (0.0, -D / 2.0 - 0.16, H_g + 0.06), (1.28, 0.07, 0.36), M["nb_main_sign"], M["bund_gold"], face_axis="y", parent=ng)
    # Left Vertical Sign: 老外滩
    sign_box("Sign_NB_Vert", (-W / 2.0 - 0.20, -D / 2.0 + 0.02, H_g + 0.42), (0.28, 0.08, 0.72), M["nb_vert_sign"], M["bund_gold"], face_axis="y", parent=ng)
    for bz in (H_g + 0.22, H_g + 0.62):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.02, bz), (0.16, 0.036, 0.036), M["jn_wood"], bevel=0.005, parent=ng)
    # Side Plaque facing Road B: 天一阁
    sign_box("Sign_NB_Side", (W / 2.0 + 0.06, 0.12, H_g + 0.03), (0.07, 0.66, 0.26), M["nb_side_sign"], M["bund_gold"], face_axis="x", parent=ng)

    # 5. Rich 360° Back Elevation (Back Courtyard Door, Windows, AC Units & 三江口 Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"NT_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.01, z_u + 0.04), (0.30, 0.036, 0.34), M["window_lit_soft"], bevel=0.008, parent=ng)
        box_obj(f"NT_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.03, z_u - 0.14), (0.36, 0.06, 0.036), M["bund_stone"], bevel=0.006, parent=ng)
    box_obj("NT_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.38, 0.04, 0.62), M["jn_wood"], bevel=0.008, parent=ng)
    sign_box("Sign_NB_Back", (0.0, D / 2.0 + 0.06, 0.78), (0.64, 0.065, 0.25), M["nb_back_sign"], M["shelter_harbor"], face_axis="y", parent=ng)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"NT_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=ng)
        cyl_obj(f"NT_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=ng)

    # 6. 4 Swaying Red Lanterns (Anim_Lantern_0..3) under porch eave (y = -0.20 - 0.80 = -1.00)
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lan = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.22, H_g - 0.10), parent=ng)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lan)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lan)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.035, 0.020, M["bund_gold"], vertices=10, parent=lan)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.031, 0.020, M["bund_gold"], vertices=10, parent=lan)

    return ng


# ---------------------------------------------------------------------------
# Ningbo Street DNA: Harbour-Blue Shelter (LEFT), NB Totem & Red Camellia Trees
# ---------------------------------------------------------------------------
def build_ningbo_street_features(root, M):
    fg = make_empty("Ningbo_Street_Features", parent=root)

    # 1. Harbour-Blue Canopy Bus Shelter on LEFT sidewalk (-2.26, -3.34)
    shg = make_empty("Harbor_Bus_Shelter", location=(-2.26, -3.34, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["bund_stone"], bevel=0.01, parent=shg)
    for px in (-0.58, 0.58):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["metal_light"], vertices=12, parent=shg)
    # Sleek wave-like harbour-blue canopy roof + silver accent rib
    box_obj("Shelter_RoofBase", (0.0, -0.02, 0.88), (1.44, 0.58, 0.068), M["shelter_harbor"], bevel=0.024, parent=shg)
    box_obj("Shelter_RoofWave", (0.0,  0.04, 0.93), (1.28, 0.36, 0.045), M["metro_harbor"], bevel=0.018, parent=shg)
    # Glowing Ningbo Rail Transit Map
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.06, 0.065, 0.62), M["shelter_harbor"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.94, 0.014, 0.50), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.94, 0.014, 0.50), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.88, 0.18, 0.036), M["jn_wood"], bevel=0.008, parent=shg)
    for lx in (-0.34, 0.34):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["shelter_harbor"], bevel=0.005, parent=shg)

    # 2. Ningbo Metro Teal 'NB' Totem on main plaza
    mg = make_empty("Ningbo_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["shelter_harbor"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["metal_light"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked cleanly at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["jn_plaster"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["metro_harbor"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blooming Red Camellia Trees (宁波市花茶花 — lush emerald canopy + crimson camellia blossoms!)
    cam_mats = [M["camellia_deep"], M["camellia_emerald"]]
    build_tree_generic("Tree_Camellia_MainPlaza",  (-3.16, -0.28, 0.0), 1.02, M["camellia_bark"], cam_mats, M, fg, bloom_mat=M["camellia_red"], seed=71, style="round")
    build_tree_generic("Tree_Camellia_RightSide",  ( 3.46,  1.28, 0.0), 0.96, M["camellia_bark"], cam_mats, M, fg, bloom_mat=M["camellia_red"], seed=72, style="round")
    build_tree_generic("Tree_Camellia_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["camellia_bark"], cam_mats, M, fg, bloom_mat=M["camellia_red"], seed=73, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_ningbo_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_ningbo_textures()
    M = create_ningbo_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=3302, bush_accent_mat=M["camellia_red"])
    build_ningbo_lotus_tower(root, M)
    build_old_bund_clock_and_tianyi(root, M)
    build_nantang_tangyuan_house(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["metro_harbor"],
        portal_accent_mat=M["metro_harbor"],
        flower_mats=[M["camellia_red"], M["camellia_pink"], M["camellia_white"]],
        seed=3304,
    )
    build_ningbo_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["shelter_harbor"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Ningbo Mint-Green & White Taxi + Harbor-Blue & White Shuttle Van
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_mint"], M["car_white"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["bus_harbor"], M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.05, 1.95, 5.80), loc2=(1.60, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="ningbo",
        opts=opts,
        sky_top="#76b2e6",
        sky_mid="#d0e6f7",
        sky_bot="#eef0ec",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_ningbo_diorama()
