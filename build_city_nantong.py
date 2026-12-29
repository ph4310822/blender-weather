"""Nantong (南通) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Langshan Zhiyun Pagoda (狼山支云塔) — iconic soaring warm-amber & crimson 5-story Song-dynasty
                square hilltop pagoda (z = 0..5.26) perched dramatically atop a sculpted emerald-green Langshan
                rocky peak with mountain steps, gate arch, gilded bronze finial & warm gold uplights (Mat_CBD_LED_Gold)
  - Back-Right: Nantong Grand Theatre "Qinshan" Opera Pavilion (南通大剧院琴山飞檐馆) — sweeping modern curved
                cream-white & sapphire-glass undulating musical-wing roof (z = 0..3.20, y_max <= 2.45) floating over
                a sparkling Haohe river reflecting basin (Mat_PA_Glass, Mat_Bamboo_Glass)
  - Front-Ctr:  Haohe Historic Red-Brick Clock-Tower Arcade & Blue Calico Shop (濠河红砖钟楼与蓝印花布铺) —
                Zhang Jian modern-industrial heritage red-brick & cream-stone 2-story corner building with miniature
                rooftop clock-tower turret, indigo-and-white Nantong Blue Calico awning (y >= -1.12), warm storefront,
                crisp Chinese signs (蓝印花布 / 濠河 / 南通 / 狼山 / 近代一城), 360° back detail & 4 crimson lanterns
  - Elevated:   Nantong Metro crimson-red stripe elevated train + indigo & white riverside blossom planters
  - Street:     Crimson '通轨' metro totem, indigo-and-brick bus shelter on LEFT sidewalk (-2.25, -3.25) clear of
                Ped_1 (-0.92, -3.22), lush riverside weeping willow & camphor trees, sky-blue & silver Nantong taxi
                (Anim_Car_Taxi), and indigo-and-white Jiangnan shuttle (Anim_Car_KeiVan)

Outputs:
  models/nantong.blend, models/nantong.glb, models/nantong_preview.png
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
# Procedural Clock Dial & Native CoreText Nantong Signage
# ---------------------------------------------------------------------------
def make_clock_face_image(name="Tex_NT_Clock_Face"):
    """Crisp heritage Haohe clock-tower dial with 12 bold hour ticks & 10:10 hands."""
    w, h = 256, 256
    img = np.zeros((h, w, 4), dtype=np.float32)
    img[..., :3] = (0.16, 0.14, 0.14)
    img[..., 3] = 1.0
    draw_circle(img, 0.50, 0.50, 0.49, (0.72, 0.56, 0.26))
    draw_circle(img, 0.50, 0.50, 0.43, (0.98, 0.96, 0.89))
    draw_circle(img, 0.50, 0.50, 0.38, (0.99, 0.98, 0.93))
    dark = (0.12, 0.15, 0.24)
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        cx = 0.50 + math.cos(ang) * 0.31
        cy = 0.50 + math.sin(ang) * 0.31
        draw_circle(img, cx, cy, 0.036 if k % 3 == 0 else 0.022, dark)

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

    draw_seg(0.50, 0.50, 0.50 - 0.18, 0.50 + 0.12, 0.024, dark)
    draw_seg(0.50, 0.50, 0.50 + 0.24, 0.50 + 0.13, 0.017, dark)
    draw_circle(img, 0.50, 0.50, 0.044, (0.76, 0.58, 0.22))
    return numpy_to_blender_image(name, img)


def build_round_clock_disc(name, center, radius, face_dir, mat, parent, segments=24):
    bm = bmesh.new()
    cx, cy, cz = center
    verts = []
    for k in range(segments):
        ang = (k / segments) * 2.0 * math.pi
        ca, sa = math.cos(ang) * radius, math.sin(ang) * radius
        if face_dir == "-y":
            verts.append(bm.verts.new((cx + ca, cy, cz + sa)))
        elif face_dir == "+y":
            verts.append(bm.verts.new((cx - ca, cy, cz + sa)))
        elif face_dir == "+x":
            verts.append(bm.verts.new((cx, cy + ca, cz + sa)))
        else:
            verts.append(bm.verts.new((cx, cy - ca, cz + sa)))
    bm.verts.ensure_lookup_table()
    face = bm.faces.new(verts)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for k, loop in enumerate(face.loops):
        ang = (k / segments) * 2.0 * math.pi
        loop[uv_layer].uv = (0.5 + 0.5 * math.cos(ang), 0.5 + 0.5 * math.sin(ang))
    expected = {"-y": (0, -1, 0), "+y": (0, 1, 0), "+x": (1, 0, 0), "-x": (-1, 0, 0)}[face_dir]
    face.normal_update()
    if face.normal.x * expected[0] + face.normal.y * expected[1] + face.normal.z * expected[2] < 0:
        bmesh.ops.reverse_faces(bm, faces=[face])
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def generate_nantong_textures():
    textures = generate_common_textures(seed=513, sidewalk_tint=(0.81, 0.82, 0.83))
    textures["nt_clock"] = make_clock_face_image("Tex_NT_Clock_Face")

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 蓝印花布
    textures["nt_main_sign"] = make_cjk_sign_image(
        "Tex_NT_Main_Sign",
        "蓝印花布",
        bg_hex="#1c407a",
        fg_hex="#f7f4ec",
        border_hex="#9bc4e8",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 濠河
    textures["nt_vert_sign"] = make_cjk_sign_image(
        "Tex_NT_Vert_Sign",
        "濠河",
        bg_hex="#a8242c",
        fg_hex="#ffe896",
        border_hex="#e8b84a",
        width=192,
        height=400,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Projecting Sign (Mat_Neon_Cyan): 南通
    textures["nt_cyan_sign"] = make_cjk_sign_image(
        "Tex_NT_Cyan_Sign",
        "南通",
        bg_hex="#12305c",
        fg_hex="#7ce8ff",
        border_hex="#46c8f5",
        width=320,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 狼山
    textures["nt_side_sign"] = make_cjk_sign_image(
        "Tex_NT_Side_Sign",
        "狼山",
        bg_hex="#8f1e38",
        fg_hex="#fff0d4",
        border_hex="#f09878",
        width=320,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 近代一城
    textures["nt_back_sign"] = make_cjk_sign_image(
        "Tex_NT_Back_Sign",
        "近代一城",
        bg_hex="#262866",
        fg_hex="#ffebb8",
        border_hex="#82a8e8",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Nantong Metro Crimson Emblem Totem (Mat_Metro_Logo): 通轨
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_NT_Metro",
        "通轨",
        bg_hex="#c4202b",
        fg_hex="#ffffff",
        border_hex="#f5f5f7",
    )
    return textures


def create_nantong_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#9c7e62", soil_dark_hex="#4d535c", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.18

    # Refine sapphire opera & pagoda glazing (remove base datablock first to avoid .001 suffix!)
    bpy.data.materials.remove(M["pa_glass"])
    bpy.data.materials.remove(M["bamboo_glass"])
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#1f5788"),
        roughness=0.13,
        metallic=0.28,
        specular=0.84,
        coat=0.58,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#246c94"),
        roughness=0.13,
        metallic=0.24,
        specular=0.84,
        coat=0.56,
    )

    M.update({
        # Langshan Emerald Rocky Peak & Song-Dynasty Zhiyun Pagoda
        "langshan_rock_a": make_mat("Mat_NT_Langshan_RockA", hex_col("#6b7470"), roughness=0.84, specular=0.14),
        "langshan_rock_b": make_mat("Mat_NT_Langshan_RockB", hex_col("#525d58"), roughness=0.86, specular=0.12),
        "langshan_moss": make_mat("Mat_NT_Langshan_Moss", hex_col("#2c7d42"), roughness=0.72),
        "langshan_emerald": make_mat("Mat_NT_Langshan_Emerald", hex_col("#3fa156"), roughness=0.68),
        "pagoda_amber": make_mat("Mat_NT_Pagoda_Amber", hex_col("#e0a653"), roughness=0.58, specular=0.22),
        "pagoda_crimson": make_mat("Mat_NT_Pagoda_Crimson", hex_col("#ad2824"), roughness=0.54, specular=0.24),
        "pagoda_roof": make_mat("Mat_NT_Pagoda_Roof", hex_col("#3c434d"), roughness=0.52, specular=0.28),
        "gilded_bronze": make_mat("Mat_NT_Gilded_Bronze", hex_col("#dfa836"), roughness=0.28, metallic=0.76, specular=0.70),

        # Nantong Grand Theatre "Qinshan" & Haohe Reflecting Basin
        "opera_wing_cream": make_mat("Mat_NT_Opera_Cream", hex_col("#f5f1e6"), roughness=0.34, metallic=0.16, coat=0.32),
        "opera_wing_silver": make_mat("Mat_NT_Opera_Silver", hex_col("#dde3ec"), roughness=0.28, metallic=0.38, coat=0.36),
        "haohe_water": make_mat("Mat_NT_Haohe_Water", hex_col("#248ea8"), roughness=0.10, metallic=0.12, specular=0.86, coat=0.68),

        # Haohe Red-Brick Clock Tower & Blue Calico Heritage Building
        "nt_red_brick": make_mat("Mat_NT_Red_Brick", hex_col("#a63c30"), roughness=0.72, specular=0.18),
        "nt_cream_stone": make_mat("Mat_NT_Cream_Stone", hex_col("#f2e8d4"), roughness=0.62, specular=0.20),
        "nt_calico_indigo": make_mat("Mat_NT_Calico_Indigo", hex_col("#1e4682"), roughness=0.52),
        "nt_calico_white": make_mat("Mat_NT_Calico_White", hex_col("#f5f2ea"), roughness=0.56),
        "nt_slate_roof": make_mat("Mat_NT_Slate_Roof", hex_col("#364252"), roughness=0.54, specular=0.26),
        "nt_clock_face": make_mat(
            "Mat_NT_Clock_Face",
            hex_col("#faf5e6"),
            roughness=0.22,
            emission_strength=1.9 if night_mode else 0.16,
            image=textures["nt_clock"],
            image_emission=True,
        ),

        # Signage (exact WebGL emissive contract names)
        "nt_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#1c407a"), roughness=0.24, emission_strength=em_sign, image=textures["nt_main_sign"], image_emission=True),
        "nt_vert_sign": make_mat("Mat_PA_Sign", hex_col("#a8242c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["nt_vert_sign"], image_emission=True),
        "nt_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#12305c"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["nt_cyan_sign"], image_emission=True),
        "nt_side_sign": make_mat("Mat_Neon_Pink", hex_col("#8f1e38"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["nt_side_sign"], image_emission=True),
        "nt_back_sign": make_mat("Mat_Neon_Purple", hex_col("#262866"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["nt_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#c4202b"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Nantong Transit & Vehicles
        "nt_metro_crimson": make_mat("Mat_NT_Metro_Crimson", hex_col("#c4202b"), roughness=0.24, metallic=0.18, coat=0.48),
        "nt_taxi_skyblue": make_mat("Mat_NT_Taxi_SkyBlue", hex_col("#34a4e6"), roughness=0.22, coat=0.58),
        "nt_taxi_silver": make_mat("Mat_NT_Taxi_Silver", hex_col("#e4e9f0"), roughness=0.24, metallic=0.44, coat=0.50),
        "nt_shuttle_indigo": make_mat("Mat_NT_Shuttle_Indigo", hex_col("#1e4682"), roughness=0.26, coat=0.50),

        # Jiangnan Riverside Foliage & Hydrangea Accents
        "willow_green": make_mat("Mat_NT_Willow_Green", hex_col("#3b9648"), roughness=0.64),
        "willow_light": make_mat("Mat_NT_Willow_Light", hex_col("#68bd5c"), roughness=0.62),
        "hydrangea_blue": make_mat("Mat_NT_Hydrangea_Blue", hex_col("#5a98e6"), roughness=0.50),
        "hydrangea_white": make_mat("Mat_NT_Hydrangea_White", hex_col("#f5f3ee"), roughness=0.52),
    })
    return M


# ---------------------------------------------------------------------------
# Custom Geometry Helper: Sweeping Curved Opera Wing Roof Shell
# ---------------------------------------------------------------------------
def build_curved_wing_roof(name, x_span, y_span, z_base, peak_lift, arch_lift, thickness, tilt_x, mat, parent, nx=14, ny=8):
    """Build a sculpted double-curved sweeping 'Qinshan' musical-wing roof shell."""
    bm = bmesh.new()
    top_grid = []
    bot_grid = []
    for ix in range(nx + 1):
        u = (ix / nx) * 2.0 - 1.0  # -1..+1
        x = u * (x_span * 0.5)
        top_row = []
        bot_row = []
        # Sweeping concave-up wingtip curve (higher at outer wingtips + asymmetrical musical flourish)
        wing_wave = peak_lift * (u ** 2) + tilt_x * u + 0.12 * math.sin((u + 0.35) * math.pi)
        for iy in range(ny + 1):
            v = (iy / ny) * 2.0 - 1.0
            y = v * (y_span * 0.5)
            # Gentle vault arch along Y + flared front/back eaves
            arch = arch_lift * (1.0 - 0.65 * (v ** 2))
            taper_y = 1.0 - 0.24 * (u ** 2)
            y_cur = y * taper_y
            zt = z_base + wing_wave + arch
            # Thinner at outer wingtips for knife-edge modern architecture elegance
            loc_t = thickness * (1.0 - 0.52 * (u ** 2))
            top_row.append(bm.verts.new((x, y_cur, zt)))
            bot_row.append(bm.verts.new((x, y_cur, zt - loc_t)))
        top_grid.append(top_row)
        bot_grid.append(bot_row)

    bm.verts.ensure_lookup_table()
    # Top & bottom faces
    for ix in range(nx):
        for iy in range(ny):
            bm.faces.new([top_grid[ix][iy], top_grid[ix + 1][iy], top_grid[ix + 1][iy + 1], top_grid[ix][iy + 1]])
            bm.faces.new([bot_grid[ix][iy], bot_grid[ix][iy + 1], bot_grid[ix + 1][iy + 1], bot_grid[ix + 1][iy]])
    # Side rim closure faces
    for ix in range(nx):
        bm.faces.new([bot_grid[ix][0], bot_grid[ix + 1][0], top_grid[ix + 1][0], top_grid[ix][0]])
        bm.faces.new([top_grid[ix][ny], top_grid[ix + 1][ny], bot_grid[ix + 1][ny], bot_grid[ix][ny]])
    for iy in range(ny):
        bm.faces.new([top_grid[0][iy], top_grid[0][iy + 1], bot_grid[0][iy + 1], bot_grid[0][iy]])
        bm.faces.new([bot_grid[nx][iy], bot_grid[nx][iy + 1], top_grid[nx][iy + 1], top_grid[nx][iy]])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=True)


# ---------------------------------------------------------------------------
# Landmark #1: Langshan Zhiyun Pagoda atop Emerald Peak (狼山支云塔)
# ---------------------------------------------------------------------------
def build_langshan_zhiyun_pagoda(root, M):
    # Centered at (-2.36, 1.12, 0.0), peak footprint <= 1.66 -> y_max = 1.95 <= 2.45, total height z ≈ 5.28!
    lg = make_empty("Landmark_Langshan_Zhiyun_Pagoda", location=(-2.36, 1.12, 0.0), parent=root)

    # 1. Dramatic Sculpted Emerald-Green Langshan Rocky Peak (z = 0..1.72)
    box_obj("LS_Base_Plinth", (0.0, 0.0, 0.055), (1.64, 1.60, 0.11), M["langshan_rock_b"], bevel=0.025, parent=lg)
    peak_crags = [
        ( 0.00,  0.00, 0.36, 1.46, 1.40, 0.56,  0.06, M["langshan_rock_a"]),
        (-0.42, -0.34, 0.30, 0.64, 0.58, 0.44, -0.20, M["langshan_rock_b"]),
        ( 0.44, -0.28, 0.34, 0.62, 0.58, 0.50,  0.18, M["langshan_rock_b"]),
        (-0.36,  0.38, 0.46, 0.72, 0.62, 0.68,  0.15, M["langshan_rock_a"]),
        ( 0.36,  0.34, 0.44, 0.68, 0.60, 0.64, -0.14, M["langshan_rock_b"]),
        ( 0.00,  0.02, 0.84, 1.18, 1.12, 0.58, -0.05, M["langshan_rock_a"]),
        (-0.28, -0.22, 0.78, 0.58, 0.52, 0.48,  0.22, M["langshan_rock_b"]),
        ( 0.28,  0.20, 0.86, 0.56, 0.54, 0.52, -0.18, M["langshan_rock_a"]),
        ( 0.00,  0.00, 1.28, 0.94, 0.90, 0.48,  0.04, M["langshan_rock_b"]),
        ( 0.00,  0.00, 1.56, 0.82, 0.82, 0.22,  0.00, M["langshan_rock_a"]),
    ]
    for ci, (cx, cy, cz, sx, sy, sz, rz, rmat) in enumerate(peak_crags):
        box_obj(f"LS_Crag_{ci}", (cx, cy, cz), (sx, sy, sz), rmat, bevel=0.065, segments=2, rotation=(0.0, 0.0, rz), parent=lg)

    # Lush emerald hilltop tree-canopy terraces hugging Langshan slopes!
    foliage_clusters = [
        (-0.62, -0.14, 0.62, 0.26, M["langshan_moss"]),
        (-0.48, -0.52, 0.52, 0.24, M["langshan_emerald"]),
        ( 0.58, -0.10, 0.66, 0.25, M["langshan_emerald"]),
        ( 0.48, -0.48, 0.56, 0.22, M["langshan_moss"]),
        (-0.48,  0.46, 0.88, 0.28, M["langshan_moss"]),
        ( 0.46,  0.44, 0.92, 0.26, M["langshan_emerald"]),
        (-0.36, -0.34, 1.12, 0.24, M["langshan_emerald"]),
        ( 0.40,  0.12, 1.20, 0.24, M["langshan_moss"]),
        (-0.18, -0.48, 1.34, 0.20, M["langshan_emerald"]),
        ( 0.28, -0.38, 1.32, 0.20, M["langshan_moss"]),
    ]
    for fi, (fx, fy, fz, fr, fmat) in enumerate(foliage_clusters):
        sphere_obj(f"LS_Foliage_{fi}", (fx, fy, fz), (fr * 1.15, fr * 1.08, fr * 0.78), fmat, subdivisions=2, parent=lg)

    # Mountain temple stone staircase + miniature Song-style red Mountain Gate (山门) on front-right slope
    for si in range(9):
        sx = 0.52 - si * 0.050
        sy = -0.66 + si * 0.042
        sz = 0.14 + si * 0.175
        box_obj(f"LS_Step_{si}", (sx, sy, sz), (0.24, 0.14, 0.06), M["nt_cream_stone"], bevel=0.008, parent=lg)
    # Miniature crimson temple gate arch at mid-slope
    box_obj("LS_Gate_ColL", (0.16, -0.58, 0.92), (0.045, 0.045, 0.28), M["pagoda_crimson"], bevel=0.006, parent=lg)
    box_obj("LS_Gate_ColR", (0.38, -0.58, 0.92), (0.045, 0.045, 0.28), M["pagoda_crimson"], bevel=0.006, parent=lg)
    box_obj("LS_Gate_Roof", (0.27, -0.58, 1.08), (0.36, 0.16, 0.07), M["pagoda_roof"], bevel=0.012, parent=lg)

    # 2. Summit Stone Terrace & Iconic 5-Story Song-Dynasty Square Zhiyun Pagoda (z = 1.66..5.28)
    box_obj("LS_Summit_Terrace", (0.0, 0.0, 1.72), (0.86, 0.86, 0.14), M["nt_cream_stone"], bevel=0.016, parent=lg)
    # Carved stone summit balustrade posts + warm golden terrace uplight band
    box_obj("LS_Terrace_LED", (0.0, 0.0, 1.795), (0.80, 0.80, 0.022), M["cbd_led_gold"], bevel=0.004, parent=lg)
    for cx in (-0.38, 0.0, 0.38):
        for cy in (-0.38, 0.38):
            box_obj(f"LS_BalPost_{cx:.2f}_{cy:.2f}", (cx, cy, 1.84), (0.055, 0.055, 0.12), M["nt_cream_stone"], bevel=0.006, parent=lg)

    # 5 Distinct Square Song-Dynasty Stories (warm amber walls, crimson pillars, sweeping upturned dark eaves!)
    z_cur = 1.82
    story_specs = [
        # (w_body, w_eave, h_body, h_eave)
        (0.60, 0.92, 0.56, 0.13),
        (0.52, 0.82, 0.50, 0.12),
        (0.45, 0.72, 0.44, 0.11),
        (0.38, 0.62, 0.39, 0.10),
        (0.31, 0.52, 0.35, 0.10),
    ]
    for si, (wb, we, hb, he) in enumerate(story_specs):
        # Warm-amber plaster square core
        box_obj(f"ZY_Core_{si}", (0.0, 0.0, z_cur + hb * 0.5), (wb, wb, hb), M["pagoda_amber"], bevel=0.012, parent=lg)
        # 4 Bold Crimson Song Corner Pillars + Crimson Wrap-Around Balcony Rail
        for cx in (-wb * 0.48, wb * 0.48):
            for cy in (-wb * 0.48, wb * 0.48):
                cyl_obj(f"ZY_Col_{si}_{cx:.2f}_{cy:.2f}", (cx, cy, z_cur + hb * 0.5), 0.032, hb, M["pagoda_crimson"], vertices=10, parent=lg)
        box_obj(f"ZY_Rail_{si}", (0.0, 0.0, z_cur + 0.08), (wb + 0.10, wb + 0.10, 0.06), M["pagoda_crimson"], bevel=0.008, parent=lg)

        # Arched warm glowing temple doorways & dark reflective clerestory panels (Mat_PA_Glass) on all 4 sides
        w_door = wb * 0.34
        h_door = hb * 0.62
        for tag, loc, dims in (
            ("F", (0.0, -wb * 0.5 - 0.008, z_cur + h_door * 0.52), (w_door, 0.026, h_door)),
            ("B", (0.0,  wb * 0.5 + 0.008, z_cur + h_door * 0.52), (w_door, 0.026, h_door)),
            ("R", ( wb * 0.5 + 0.008, 0.0, z_cur + h_door * 0.52), (0.026, w_door, h_door)),
            ("L", (-wb * 0.5 - 0.008, 0.0, z_cur + h_door * 0.52), (0.026, w_door, h_door)),
        ):
            wmat = M["window_lit_warm"] if (si % 2 == 0) else M["window_lit_soft"]
            box_obj(f"ZY_DoorFrame_{si}_{tag}", loc, dims, M["pagoda_crimson"], bevel=0.005, parent=lg)
            inner_d = (dims[0] * 0.72, dims[1] + 0.010, dims[2] * 0.78) if tag in ("F", "B") else (dims[0] + 0.010, dims[1] * 0.72, dims[2] * 0.78)
            box_obj(f"ZY_DoorGlow_{si}_{tag}", loc, inner_d, wmat, bevel=0.003, parent=lg)
            # Dark glazed transom panel above doorway (uses Mat_PA_Glass cleanly!)
            trans_d = (dims[0] * 0.90, 0.024, 0.055) if tag in ("F", "B") else (0.024, dims[1] * 0.90, 0.055)
            box_obj(f"ZY_Transom_{si}_{tag}", (loc[0], loc[1], z_cur + hb - 0.07), trans_d, M["pa_glass"], bevel=0.003, parent=lg)

        # Crimson DouGong bracket cornice + warm gold architectural uplight trim (Mat_CBD_LED_Gold)
        box_obj(f"ZY_Bracket_{si}", (0.0, 0.0, z_cur + hb - 0.01), (wb + 0.14, wb + 0.14, 0.055), M["pagoda_crimson"], bevel=0.008, parent=lg)
        box_obj(f"ZY_GoldLED_{si}", (0.0, 0.0, z_cur + hb + 0.02), (wb + 0.16, wb + 0.16, 0.020), M["cbd_led_gold"], bevel=0.004, parent=lg)

        # Sweeping Square Pagoda Flying Eaves (tapered square pyramid frustum + upturned corner horns!)
        cyl_obj(
            f"ZY_Eave_{si}",
            (0.0, 0.0, z_cur + hb + he * 0.50),
            we * 0.72,
            he,
            M["pagoda_roof"],
            vertices=4,
            radius2=wb * 0.66,
            rotation=(0.0, 0.0, math.pi * 0.25),
            parent=lg,
        )
        # 4 Upturned Song Flying Corner Ridge Horns (翘角) with gold tips!
        for cx in (-1.0, 1.0):
            for cy in (-1.0, 1.0):
                p0 = (cx * wb * 0.44, cy * wb * 0.44, z_cur + hb + he * 0.78)
                p1 = (cx * we * 0.50, cy * we * 0.50, z_cur + hb + he * 0.18)
                p2 = (cx * we * 0.54, cy * we * 0.54, z_cur + hb + he * 0.52)
                tube_curve(f"ZY_Horn_{si}_{cx:.0f}_{cy:.0f}", [p0, p1, p2], 0.018, M["pagoda_roof"], parent=lg, bevel_res=2)
                sphere_obj(f"ZY_Bell_{si}_{cx:.0f}_{cy:.0f}", (cx * we * 0.52, cy * we * 0.52, z_cur + hb + 0.02), 0.018, M["gilded_bronze"], subdivisions=2, parent=lg)

        z_cur += hb + he * 0.74

    # Top Pyramidal Roof Crown & Soaring Gilded Song Spire Finial (z ≈ 4.55..5.28)!
    cyl_obj("ZY_TopRoof", (0.0, 0.0, z_cur + 0.12), 0.36, 0.24, M["pagoda_roof"], vertices=4, radius2=0.05, rotation=(0.0, 0.0, math.pi * 0.25), parent=lg)
    cyl_obj("ZY_Finial_Lotus", (0.0, 0.0, z_cur + 0.26), 0.085, 0.06, M["gilded_bronze"], vertices=12, parent=lg)
    cyl_obj("ZY_Finial_Spire", (0.0, 0.0, z_cur + 0.50), 0.024, 0.46, M["gilded_bronze"], vertices=12, radius2=0.008, parent=lg)
    for ri, rz in enumerate((0.34, 0.42, 0.50, 0.58)):
        cyl_obj(f"ZY_Finial_Ring_{ri}", (0.0, 0.0, z_cur + rz), 0.054 - ri * 0.008, 0.020, M["gilded_bronze"], vertices=12, parent=lg)
    sphere_obj("ZY_Finial_Orb", (0.0, 0.0, z_cur + 0.74), 0.038, M["cbd_led_gold"], subdivisions=2, parent=lg)

    return lg


# ---------------------------------------------------------------------------
# Landmark #2: Nantong Grand Theatre "Qinshan" Opera Pavilion (南通大剧院琴山飞檐馆)
# ---------------------------------------------------------------------------
def build_nantong_grand_theatre(root, M):
    # Centered at (0.26, 1.52, 0.0), footprint 1.52 x 1.44 -> y_max = 2.24 <= 2.45 (strict viaduct clearance!)
    og = make_empty("Landmark_Nantong_Grand_Theatre", location=(0.26, 1.52, 0.0), parent=root)

    # 1. Sparkling Haohe / Zilang Lake Reflecting Basin & Cream-Stone Promenade (z = 0..0.16)
    box_obj("NT_Basin_Rim",   (0.0, 0.0, 0.055), (1.50, 1.42, 0.11), M["nt_cream_stone"], bevel=0.018, parent=og)
    box_obj("NT_Basin_Water", (0.02, -0.02, 0.115), (1.34, 1.26, 0.032), M["haohe_water"], bevel=0.004, parent=og)
    # Floating sculptural crescent terrace island supporting the Opera Pavilion
    cyl_obj("NT_Island_Deck", (0.0, 0.02, 0.17), 0.58, 0.10, M["opera_wing_cream"], vertices=24, bevel=0.014, parent=og)
    # Waterfront light-lined walkway steps extending to front edge
    box_obj("NT_Walkway_Bridge", (0.0, -0.50, 0.16), (0.36, 0.36, 0.06), M["nt_cream_stone"], bevel=0.010, parent=og)
    box_obj("NT_Walkway_LED",    (0.0, -0.50, 0.195), (0.38, 0.34, 0.014), M["cbd_led_cyan"], bevel=0.003, parent=og)

    # 2. Modern Sapphire-Glass & Bamboo-Glass Curved Opera Drum + Cream Architectural Fins (z = 0.22..1.66)
    cyl_obj("NT_Opera_GlassLower", (0.0, 0.04, 0.64), 0.54, 0.80, M["bamboo_glass"], vertices=24, parent=og)
    cyl_obj("NT_Opera_GlassUpper", (0.0, 0.04, 1.30), 0.50, 0.58, M["pa_glass"], vertices=24, radius2=0.46, parent=og)
    # Glowing golden concert-hall atrium core peeking through glass drum!
    cyl_obj("NT_Opera_AtriumCore", (0.0, 0.04, 0.74), 0.38, 0.72, M["window_lit_warm"], vertices=16, parent=og)
    cyl_obj("NT_Opera_UpperCore",  (0.0, 0.04, 1.30), 0.32, 0.38, M["window_lit_soft"], vertices=16, parent=og)

    # Crisp Cream-White Vertical Opera Curtain-Wall Louver Fins around perimeter
    for k in range(16):
        ang = (k / 16.0) * 2.0 * math.pi
        px, py = math.cos(ang) * 0.545, 0.04 + math.sin(ang) * 0.545
        box_obj(
            f"NT_OperaFin_{k}",
            (px, py, 0.90),
            (0.052, 0.022, 1.32),
            M["opera_wing_cream"],
            bevel=0.005,
            rotation=(0.0, 0.0, ang),
            parent=og,
        )
    # Horizontal mid-level promenade ring & dynamic night LED ribbons
    cyl_obj("NT_Opera_MidRing", (0.0, 0.04, 1.04), 0.58, 0.052, M["opera_wing_silver"], vertices=24, parent=og)
    cyl_obj("NT_Opera_LEDCyan", (0.0, 0.04, 1.072), 0.585, 0.018, M["cbd_led_cyan"], vertices=24, parent=og)
    cyl_obj("NT_Opera_LEDMag",  (0.0, 0.04, 0.24),  0.58,  0.018, M["cbd_led_magenta"], vertices=24, parent=og)

    # 3. Signature Paul Andreu "Qinshan" Sweeping Undulating Musical-Wing Roofs (z = 1.54..2.84)!
    # Lower grand sweeping wing shell (silver-cream)
    wing_lo = build_curved_wing_roof(
        "NT_Qinshan_Wing_Low",
        x_span=1.44,
        y_span=1.18,
        z_base=1.52,
        peak_lift=0.28,
        arch_lift=0.20,
        thickness=0.080,
        tilt_x=0.08,
        mat=M["opera_wing_silver"],
        parent=og,
    )
    wing_lo.location = (0.0, 0.04, 0.0)

    # Upper dramatic soaring musical-wing flying roof shell (gleaming cream-white, z ≈ 2.82 — clean below viaduct rail!)
    wing_hi = build_curved_wing_roof(
        "NT_Qinshan_Wing_High",
        x_span=1.50,
        y_span=1.14,
        z_base=1.90,
        peak_lift=0.42,
        arch_lift=0.24,
        thickness=0.090,
        tilt_x=0.14,
        mat=M["opera_wing_cream"],
        parent=og,
    )
    wing_hi.location = (0.0, 0.04, 0.0)

    # Glowing Glass Skylight Clerestory & Sculptural Struts nestled between the twin wings!
    cyl_obj("NT_Opera_Clerestory", (0.0, 0.04, 1.82), 0.40, 0.34, M["bamboo_glass"], vertices=20, parent=og)
    for k in range(5):
        u = -0.8 + k * 0.4
        rx = u * 0.62
        rz_lo = 1.66 + 0.28 * (u ** 2) + 0.08 * u
        rz_hi = 2.08 + 0.42 * (u ** 2) + 0.14 * u
        tube_curve(f"NT_WingStrut_{k}", [(rx, -0.34, rz_lo), (rx, -0.36, rz_hi)], 0.018, M["opera_wing_silver"], parent=og, bevel_res=2)

    # Sweeping Illuminated Front Wingtip Edge Rib (Mat_CBD_LED_Cyan)
    rib_pts = []
    for ix in range(13):
        u = (ix / 12.0) * 2.0 - 1.0
        x = u * 0.75
        y = 0.04 - 0.57 * (1.0 - 0.24 * (u ** 2))
        z = 1.90 + 0.42 * (u ** 2) + 0.14 * u + 0.12 * math.sin((u + 0.35) * math.pi) + 0.08
        rib_pts.append((x, y, z))
    tube_curve("NT_WingFront_LED", rib_pts, 0.018, M["cbd_led_cyan"], parent=og, bevel_res=2)

    return og


# ---------------------------------------------------------------------------
# Hero Street Building: Haohe Red-Brick Clock-Tower Arcade & Blue Calico Shop
# ---------------------------------------------------------------------------
def build_haohe_calico_arcade(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # All awnings, calico bolts, tables & lanterns strictly at y_world >= -1.10 (road curb at y = -1.18!)
    hg = make_empty("Hero_Haohe_Calico_Arcade", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.94

    # 1. Ground Floor: Zhang Jian Red-Brick & Cream-Stone Arcade Storefront
    box_obj("NT_Ground_Core", (0.0, 0.10, H_g / 2.0), (W - 0.12, D - 0.24, H_g), M["nt_red_brick"], bevel=0.018, parent=hg)
    box_obj("NT_Shop_WinL", (-0.54, -0.28, 0.40), (0.64, 0.045, 0.52), M["podium_glass"], bevel=0.008, parent=hg)
    box_obj("NT_Shop_WinR", ( 0.54, -0.28, 0.40), (0.64, 0.045, 0.52), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("NT_Shop_Door", ( 0.00, -0.29, 0.36), (0.30, 0.045, 0.62), M["nt_calico_indigo"], bevel=0.008, parent=hg)
    box_obj("NT_Shop_DoorGl", (0.00, -0.306, 0.40), (0.21, 0.025, 0.46), M["shop_interior"], bevel=0.004, parent=hg)

    # 4 Front Heritage Red-Brick Arcade Pillars with Cream-Stone Quoins & Bases
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        box_obj(f"NT_Pillar_{idx}", (px, -D / 2.0 + 0.07, H_g / 2.0), (0.14, 0.14, H_g), M["nt_red_brick"], bevel=0.012, parent=hg)
        box_obj(f"NT_PillarBase_{idx}", (px, -D / 2.0 + 0.07, 0.09), (0.17, 0.17, 0.18), M["nt_cream_stone"], bevel=0.010, parent=hg)
        box_obj(f"NT_PillarCap_{idx}",  (px, -D / 2.0 + 0.07, H_g - 0.05), (0.17, 0.17, 0.08), M["nt_cream_stone"], bevel=0.008, parent=hg)

    # Signature Nantong Indigo-and-White Blue Calico Awning (outer edge y_local = -0.74 -> y_world = -0.96 >= -1.12!)
    for si in range(8):
        sx = -0.84 + si * 0.24
        amat = M["nt_calico_indigo"] if si % 2 == 0 else M["nt_calico_white"]
        box_obj(f"NT_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.11), (0.232, 0.22, 0.040), amat, bevel=0.006, rotation=(math.radians(22), 0, 0), parent=hg)

    # Outdoor Blue Calico Display Rack + Jiangnan Tea Table (y_world = -0.90 >= -1.12, clear of Ped_2!)
    # Left: Rolled Bolts of Nantong Indigo Blue Calico Cloth on wooden stand!
    box_obj("NT_CalicoStand", (-0.64, -D / 2.0 - 0.14, 0.11), (0.28, 0.16, 0.20), M["wood_dark"], bevel=0.008, parent=hg)
    for bi, (bx, bmat) in enumerate(((-0.71, M["nt_calico_indigo"]), (-0.64, M["nt_calico_white"]), (-0.57, M["nt_calico_indigo"]))):
        cyl_obj(f"NT_ClothBolt_{bi}", (bx, -D / 2.0 - 0.14, 0.27), 0.032, 0.18, bmat, vertices=12, parent=hg)
    # Right: Sidewalk Haohe Tea Table & Stools
    ty = -D / 2.0 - 0.14
    cyl_obj("NT_TableTop", (0.42, ty, 0.195), 0.105, 0.022, M["nt_cream_stone"], vertices=16, parent=hg)
    cyl_obj("NT_TableLeg", (0.42, ty, 0.098), 0.020, 0.18, M["metal_dark"], vertices=10, parent=hg)
    cyl_obj("NT_Teapot",   (0.42, ty, 0.230), 0.026, 0.044, M["nt_calico_indigo"], vertices=12, parent=hg)
    for dx, smat in ((-0.130, M["nt_calico_indigo"]), (0.130, M["stool_red"])):
        cyl_obj(f"NT_Stool_{dx:.2f}", (0.42 + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # 2. Upper Floor: Red-Brick Heritage Facade with Cream-Stone Corner Quoins & Arched Windows
    z_u = H_g + H_u / 2.0
    box_obj("NT_Upper_Core", (0.0, 0.04, z_u), (W, D - 0.10, H_u), M["nt_red_brick"], bevel=0.020, parent=hg)
    box_obj("NT_Mid_Cornice", (0.0, 0.0, H_g + 0.03), (W + 0.09, D + 0.09, 0.080), M["nt_cream_stone"], bevel=0.015, parent=hg)
    box_obj("NT_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.025), (W + 0.11, D + 0.11, 0.085), M["nt_cream_stone"], bevel=0.015, parent=hg)

    # Cream-stone heritage corner quoins on front corners
    for qi in range(5):
        qz = H_g + 0.16 + qi * 0.165
        for sx in (-W / 2.0 + 0.04, W / 2.0 - 0.04):
            box_obj(f"NT_Quoin_{qi}_{sx:.2f}", (sx, -D / 2.0 + 0.04, qz), (0.11, 0.10, 0.085), M["nt_cream_stone"], bevel=0.008, parent=hg)

    # 3 Arched Cream-Stone Framed Upper Windows
    for bi, bx in enumerate((-0.64, 0.0, 0.64)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"NT_UWinFrame_{bi}", (bx, -D / 2.0 + 0.02, z_u + 0.04), (0.44, 0.042, 0.54), M["nt_cream_stone"], bevel=0.008, parent=hg)
        box_obj(f"NT_UWinGlass_{bi}", (bx, -D / 2.0 + 0.002, z_u + 0.04), (0.34, 0.024, 0.44), wmat, bevel=0.004, parent=hg)
        box_obj(f"NT_UMullV_{bi}", (bx, -D / 2.0 - 0.008, z_u + 0.04), (0.020, 0.016, 0.44), M["nt_calico_indigo"], bevel=0.002, parent=hg)
        box_obj(f"NT_UMullH_{bi}", (bx, -D / 2.0 - 0.008, z_u + 0.08), (0.34, 0.016, 0.020), M["nt_calico_indigo"], bevel=0.002, parent=hg)
        box_obj(f"NT_UKey_{bi}",   (bx, -D / 2.0 + 0.00, z_u + 0.32), (0.12, 0.06, 0.07), M["nt_cream_stone"], bevel=0.006, parent=hg)

    # Right Side Elevation (facing Road B)
    box_obj("NT_SideWin_U", (W / 2.0 + 0.008, 0.04, z_u + 0.04), (0.038, 0.46, 0.50), M["nt_cream_stone"], bevel=0.008, parent=hg)
    box_obj("NT_SideGl_U",  (W / 2.0 + 0.020, 0.04, z_u + 0.04), (0.022, 0.36, 0.40), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("NT_SideWin_G", (W / 2.0 - 0.04, 0.10, 0.40), (0.040, 0.44, 0.46), M["podium_glass"], bevel=0.008, parent=hg)

    # 3. Parapet Roof & Charming Haohe Historic Red-Brick Clock Tower Turret!
    z_r = H_g + H_u + 0.06
    box_obj("NT_Roof_Deck", (0.0, 0.04, z_r + 0.02), (W - 0.10, D - 0.16, 0.05), M["nt_slate_roof"], bevel=0.010, parent=hg)
    box_obj("NT_Parapet_F", (0.0, -D / 2.0 + 0.04, z_r + 0.10), (W + 0.02, 0.08, 0.18), M["nt_cream_stone"], bevel=0.012, parent=hg)
    box_obj("NT_Parapet_B", (0.0,  D / 2.0 - 0.04, z_r + 0.09), (W + 0.02, 0.08, 0.16), M["nt_cream_stone"], bevel=0.012, parent=hg)

    # Miniature Red-Brick & Cream-Stone Haohe Clock Tower Turret centered on roof (z_r..z_r + 0.86)!
    box_obj("NT_ClkTurret_Body", (0.0, -0.06, z_r + 0.28), (0.50, 0.46, 0.52), M["nt_red_brick"], bevel=0.014, parent=hg)
    box_obj("NT_ClkTurret_Trim", (0.0, -0.06, z_r + 0.55), (0.56, 0.52, 0.065), M["nt_cream_stone"], bevel=0.012, parent=hg)
    # Crisp Glowing Round 10:10 Clock Faces on front (-Y) and right (+X)!
    for fdir, cpos, rot in (
        ("-y", (0.0, -0.295, z_r + 0.30), (math.radians(90), 0.0, 0.0)),
        ("+x", (0.255, -0.06, z_r + 0.30), (0.0, math.radians(90), 0.0)),
        ("+y", (0.0,  0.175, z_r + 0.30), (math.radians(90), 0.0, 0.0)),
    ):
        cyl_obj(f"NT_ClkRim_{fdir}", cpos, 0.145, 0.030, M["nt_cream_stone"], vertices=20, rotation=rot, parent=hg)
        off = {"-y": (0, -0.018, 0), "+x": (0.018, 0, 0), "+y": (0, 0.018, 0)}[fdir]
        build_round_clock_disc(f"NT_ClkDial_{fdir}", (cpos[0] + off[0], cpos[1] + off[1], cpos[2] + off[2]), 0.125, fdir, M["nt_clock_face"], hg, segments=24)
    # Pyramidal slate cupola roof + brass finial atop the clock turret
    cyl_obj("NT_ClkTurret_Roof", (0.0, -0.06, z_r + 0.70), 0.36, 0.24, M["nt_slate_roof"], vertices=4, radius2=0.03, rotation=(0.0, 0.0, math.pi * 0.25), parent=hg)
    cyl_obj("NT_ClkTurret_Finial", (0.0, -0.06, z_r + 0.87), 0.012, 0.14, M["gilded_bronze"], vertices=10, radius2=0.004, parent=hg)

    # 4. Crisp Signboards (ALL via sign_box — razor-sharp, non-mirrored!)
    sign_box("Sign_NT_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.16, 0.07, 0.34), M["nt_main_sign"], M["nt_cream_stone"], face_axis="y", parent=hg)
    sign_box("Sign_NT_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.44), (0.28, 0.08, 0.62), M["nt_vert_sign"], M["gilded_bronze"], face_axis="y", parent=hg)
    for bz in (H_g + 0.26, H_g + 0.62):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=hg)
    sign_box("Sign_NT_Cyan", (W / 2.0 + 0.30, -0.46, H_g + 0.76), (0.48, 0.072, 0.25), M["nt_cyan_sign"], M["nt_cream_stone"], face_axis="y", parent=hg)
    for bz in (H_g + 0.68, H_g + 0.84):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=hg)
    sign_box("Sign_NT_Side", (W / 2.0 + 0.048, 0.14, H_g + 0.04), (0.07, 0.56, 0.26), M["nt_side_sign"], M["gilded_bronze"], face_axis="x", parent=hg)

    # 5. Complete 360° Back Elevation (Windows, Heritage Door, AC Units & 近代一城 Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"NT_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=hg)
        box_obj(f"NT_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.030, z_u - 0.15), (0.36, 0.055, 0.036), M["nt_cream_stone"], bevel=0.006, parent=hg)
    box_obj("NT_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["wood_dark"], bevel=0.008, parent=hg)
    box_obj("NT_Back_DoorTrim", (0.0, D / 2.0 + 0.014, 0.35), (0.44, 0.03, 0.66), M["nt_cream_stone"], bevel=0.006, parent=hg)
    sign_box("Sign_NT_Back", (0.24, D / 2.0 + 0.06, 0.80), (0.68, 0.065, 0.25), M["nt_back_sign"], M["nt_cream_stone"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"NT_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=hg)
        cyl_obj(f"NT_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Swaying Crimson Lanterns (Anim_Lantern_0..3, strictly y_world >= -0.98!)
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["gilded_bronze"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["gilded_bronze"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Nantong Street Features: Indigo-and-Brick Shelter (LEFT), '通轨' Totem, Willows & Camphors
# ---------------------------------------------------------------------------
def build_nantong_street_features(root, M):
    fg = make_empty("Nantong_Street_Features", parent=root)

    # 1. Indigo-and-Brick Heritage Bus Shelter on LEFT sidewalk (-2.25, -3.25)
    #    Width = 1.06 -> x in [-2.78, -1.72], depth = 0.48 -> y in [-3.49, -3.01]
    #    Cleanly clear of Ped_1 (-0.92, -3.22), Ped_0 (-3.45, -3.52), and Greenbelt (-0.64, -3.68)!
    shg = make_empty("NT_Bus_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.06, 0.48, 0.04), M["nt_cream_stone"], bevel=0.01, parent=shg)
    for px in (-0.46, 0.46):
        box_obj(f"Shelter_BrickCol_{px:.2f}", (px, -0.15, 0.44), (0.09, 0.14, 0.84), M["nt_red_brick"], bevel=0.010, parent=shg)
        box_obj(f"Shelter_Cap_{px:.2f}", (px, -0.15, 0.88), (0.12, 0.18, 0.045), M["nt_cream_stone"], bevel=0.008, parent=shg)
    # Pitched Indigo-Blue Calico & Slate Heritage Canopy Roof
    box_obj("Shelter_RoofF", (0.0,  0.09, 0.91), (1.16, 0.34, 0.050), M["nt_calico_indigo"], bevel=0.014, rotation=(math.radians(17), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.13, 0.91), (1.16, 0.34, 0.050), M["nt_calico_indigo"], bevel=0.014, rotation=(math.radians(-17), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.02, 0.97), (1.18, 0.07, 0.050), M["nt_cream_stone"], bevel=0.010, parent=shg)
    # Back Transit Map Lightbox
    box_obj("Shelter_BackFrame",   (0.0, -0.18, 0.46), (0.86, 0.062, 0.56), M["nt_calico_indigo"], bevel=0.012, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.144, 0.47), (0.76, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.216, 0.47), (0.76, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    # Heritage timber & brick bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.76, 0.16, 0.036), M["wood_dark"], bevel=0.008, parent=shg)
    for lx in (-0.28, 0.28):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.13, 0.15), M["nt_red_brick"], bevel=0.005, parent=shg)

    # 2. Nantong Metro Crimson Emblem Totem ('通轨') at (-2.12, -0.94)
    mg = make_empty("NT_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["nt_metro_crimson"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["nt_cream_stone"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["nt_calico_white"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["nt_calico_indigo"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Riverside Weeping Willows & Camphor Trees (left plaza, right sidewalk & front-right corner!)
    willow_mats = [M["willow_green"], M["willow_light"]]
    camphor_mats = [M["foliage_green"], M["foliage_light"]]
    build_tree_generic("Tree_NT_Willow_Left",   (-3.30, -0.18, 0.0), 0.98, M["tree_bark"], willow_mats,  M, fg, seed=5131, style="willow")
    build_tree_generic("Tree_NT_Willow_Right",  ( 3.46,  1.24, 0.0), 0.96, M["tree_bark"], willow_mats,  M, fg, seed=5132, style="willow")
    build_tree_generic("Tree_NT_Camphor_Front", ( 3.44, -3.32, 0.0), 0.82, M["tree_bark"], camphor_mats, M, fg, bloom_mat=M["hydrangea_blue"], seed=5133, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_nantong_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_nantong_textures()
    M = create_nantong_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=513, bush_accent_mat=M["hydrangea_blue"])
    build_langshan_zhiyun_pagoda(root, M)
    build_nantong_grand_theatre(root, M)
    build_haohe_calico_arcade(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["nt_metro_crimson"],
        portal_accent_mat=M["nt_metro_crimson"],
        flower_mats=[M["hydrangea_blue"], M["hydrangea_white"], M["nt_calico_indigo"]],
        seed=514,
    )
    build_nantong_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["nt_calico_indigo"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Nantong Vehicles:
    #   - Sky-Blue & Silver Nantong Taxi (南通天蓝银顶出租车)
    #   - Indigo-and-White Jiangnan Shuttle (南通蓝白穿梭小巴)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["nt_taxi_skyblue"],   M["nt_taxi_silver"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["nt_shuttle_indigo"], M["car_white"],      M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.02, 5.82), loc2=(1.62, 2.52, 4.65))

    setup_studio_and_export(
        root,
        city_slug="nantong",
        opts=opts,
        sky_top="#76b2e8",
        sky_mid="#d2e8f8",
        sky_bot="#f2eee4",
        ortho_scale=13.5,
        target_z=1.76,
    )


if __name__ == "__main__":
    build_nantong_diorama()
