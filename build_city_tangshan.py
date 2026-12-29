"""Tangshan (唐山) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Tangshan Earthquake Memorial Obelisk & Phoenix Tower (唐山抗震纪念碑与凤凰地标塔) —
                soaring quartet of monumental pale-granite obelisk pylons (z = 0..4.68) rising symmetrically
                around a luminous central core, crowned by a gleaming golden-phoenix emblem (z ≈ 5.38)
                with golden-cyan light ribs (Mat_CBD_LED_Gold, Mat_CBD_LED_Cyan)
  - Back-Right: Qixin 1889 Cement Industrial Museum & Kiln Chimney (启新1889工业红砖烟囱与陶瓷馆) —
                iconic heritage red-brick arched industrial factory hall with sawtooth glass skylights
                flanked by a tall tapered red-brick kiln chimney with iron bands (z ≈ 3.28, y_max <= 2.30)
  - Front-Ctr:  Nanhu / Tangshan Banquet Red-Brick Sesame-Cake & Porcelain Shop (唐山宴棋子烧饼骨质瓷铺) —
                warm red-brick & bone-china white-trimmed 2-story corner building, glowing warm bakery window,
                outdoor benches (y >= -1.12), crisp signs (唐山宴/棋子烧饼/凤凰城/陶瓷/启新街),
                360° back courtyard detail & 4 swaying crimson lanterns (Anim_Lantern_0..3)
  - Elevated:   Tangshan Railway-Birthplace (中国铁路源头) classic dark-green & gold-stripe elevated train
                + autumn golden viaduct planters
  - Street:     Crimson '唐山' metro totem, industrial brick-and-steel bus shelter on LEFT sidewalk (-2.25, -3.22),
                golden autumn ginkgo & Chinese scholar trees, sky-blue & yellow Tangshan taxi (Anim_Car_Taxi),
                and bone-white porcelain shuttle (Anim_Car_KeiVan)

Outputs:
  models/tangshan.blend, models/tangshan.glb, models/tangshan_preview.png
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
# Procedural Textures & Native CoreText Tangshan Signage
# ---------------------------------------------------------------------------
def generate_tangshan_textures():
    textures = generate_common_textures(seed=315, sidewalk_tint=(0.82, 0.80, 0.77))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 唐山宴
    textures["ts_main_sign"] = make_cjk_sign_image(
        "Tex_TS_Main_Sign",
        "唐山宴",
        bg_hex="#7c181a",
        fg_hex="#ffe282",
        border_hex="#e6ae3c",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 棋子烧饼
    textures["ts_vert_sign"] = make_cjk_sign_image(
        "Tex_TS_Vert_Sign",
        "棋子烧饼",
        bg_hex="#a62e22",
        fg_hex="#fff4d2",
        border_hex="#f0bc4a",
        width=192,
        height=520,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Projecting Sign (Mat_Neon_Cyan): 凤凰城
    textures["ts_cyan_sign"] = make_cjk_sign_image(
        "Tex_TS_Cyan_Sign",
        "凤凰城",
        bg_hex="#10294a",
        fg_hex="#76f2ff",
        border_hex="#f0be48",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Plaque facing Road B (Mat_Neon_Pink): 陶瓷
    textures["ts_side_sign"] = make_cjk_sign_image(
        "Tex_TS_Side_Sign",
        "陶瓷",
        bg_hex="#1d4c82",
        fg_hex="#faf8f2",
        border_hex="#dce8f5",
        width=320,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 启新街
    textures["ts_back_sign"] = make_cjk_sign_image(
        "Tex_TS_Back_Sign",
        "启新街",
        bg_hex="#4d1e24",
        fg_hex="#ffe8a6",
        border_hex="#d99442",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Qixin 1889 Heritage Museum Plaque
    textures["ts_qixin_sign"] = make_cjk_sign_image(
        "Tex_TS_Qixin_1889",
        "启新1889",
        bg_hex="#26282e",
        fg_hex="#f5c964",
        border_hex="#b84a32",
        width=384,
        height=140,
        vertical=False,
        font_style="sans",
    )
    # 7. Tangshan Crimson Metro Totem (Mat_Metro_Logo): 唐山
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_TS_Metro",
        "唐山",
        bg_hex="#b81c22",
        fg_hex="#ffffff",
        border_hex="#f5dca0",
    )
    return textures


def create_tangshan_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#b8764c", soil_dark_hex="#5b4942", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.18

    # Classic Chinese Railway Dark-Green Train Body (中国铁路源头绿皮车致敬!)
    if "train_body" in M:
        bpy.data.materials.remove(M["train_body"], do_unlink=True)
    M["train_body"] = make_mat("Mat_Train_Body", hex_col("#1b4f35"), roughness=0.28, metallic=0.18, coat=0.45)

    M.update({
        # Monumental Pale Granite & Phoenix Gold
        "ts_granite_pale": make_mat("Mat_TS_Granite_Pale", hex_col("#e5dfd4"), roughness=0.56, specular=0.26),
        "ts_granite_mid": make_mat("Mat_TS_Granite_Mid", hex_col("#c8c0b4"), roughness=0.62, specular=0.22),
        "ts_granite_dark": make_mat("Mat_TS_Granite_Dark", hex_col("#6c6966"), roughness=0.66),
        "ts_phoenix_gold": make_mat("Mat_TS_Phoenix_Gold", hex_col("#f0b83a"), roughness=0.22, metallic=0.82, specular=0.85, coat=0.42),
        "ts_bronze": make_mat("Mat_TS_Bronze", hex_col("#8c6230"), roughness=0.38, metallic=0.65),

        # Qixin 1889 Heritage Red Brick & Industrial Iron
        "ts_brick_red": make_mat("Mat_TS_Brick_Red", hex_col("#b54832"), roughness=0.74, specular=0.16),
        "ts_brick_dark": make_mat("Mat_TS_Brick_Dark", hex_col("#843224"), roughness=0.78, specular=0.14),
        "ts_iron_steel": make_mat("Mat_TS_Iron_Steel", hex_col("#333a44"), roughness=0.42, metallic=0.62),
        "ts_limestone": make_mat("Mat_TS_Limestone", hex_col("#e6dcc8"), roughness=0.64),

        # Bone-China Porcelain White & Cobalt Blue
        "ts_bone_white": make_mat("Mat_TS_Bone_White", hex_col("#f8f5ee"), roughness=0.22, specular=0.65, coat=0.55),
        "ts_porcelain_blue": make_mat("Mat_TS_Porcelain_Blue", hex_col("#245694"), roughness=0.24, coat=0.48),
        "ts_awning_crimson": make_mat("Mat_TS_Awning_Crimson", hex_col("#9e2420"), roughness=0.54),
        "ts_sesame_gold": make_mat("Mat_TS_Sesame_Gold", hex_col("#e2a542"), roughness=0.56),

        # Signage (WebGL emissive contract!)
        "ts_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#7c181a"), roughness=0.24, emission_strength=em_sign, image=textures["ts_main_sign"], image_emission=True),
        "ts_vert_sign": make_mat("Mat_PA_Sign", hex_col("#a62e22"), roughness=0.24, emission_strength=em_sign * 1.05, image=textures["ts_vert_sign"], image_emission=True),
        "ts_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#10294a"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["ts_cyan_sign"], image_emission=True),
        "ts_side_sign": make_mat("Mat_Neon_Pink", hex_col("#1d4c82"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["ts_side_sign"], image_emission=True),
        "ts_back_sign": make_mat("Mat_Neon_Purple", hex_col("#4d1e24"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["ts_back_sign"], image_emission=True),
        "ts_qixin_sign": make_mat("Mat_TS_Qixin_Sign", hex_col("#26282e"), roughness=0.26, emission_strength=1.4 if night_mode else 0.14, image=textures["ts_qixin_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#b81c22"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Railway Gold Stripe & Tangshan Vehicles
        "ts_rail_gold": make_mat("Mat_TS_Rail_Gold", hex_col("#ebb938"), roughness=0.26, metallic=0.35, coat=0.42),
        "ts_rail_crimson": make_mat("Mat_TS_Rail_Crimson", hex_col("#b81c22"), roughness=0.28, coat=0.40),
        "ts_taxi_blue": make_mat("Mat_TS_Taxi_Blue", hex_col("#2694d8"), roughness=0.22, coat=0.56),
        "ts_taxi_yellow": make_mat("Mat_TS_Taxi_Yellow", hex_col("#f2c232"), roughness=0.22, coat=0.56),

        # Golden Autumn Ginkgo & Chinese Scholar Tree Palette
        "ts_ginkgo_gold": make_mat("Mat_TS_Ginkgo_Gold", hex_col("#ebb224"), roughness=0.50),
        "ts_ginkgo_amber": make_mat("Mat_TS_Ginkgo_Amber", hex_col("#d98a1c"), roughness=0.52),
        "ts_ginkgo_bright": make_mat("Mat_TS_Ginkgo_Bright", hex_col("#f7cf48"), roughness=0.48),
        "ts_scholar_bloom": make_mat("Mat_TS_Scholar_Bloom", hex_col("#f4e8b0"), roughness=0.54),
    })
    return M


# ---------------------------------------------------------------------------
# Geometry Helpers
# ---------------------------------------------------------------------------
def build_tapered_pylon(name, loc, w_bot, d_bot, w_top, d_top, height, mat, parent, bevel=0.014):
    """Build a crisp monumental tapered granite obelisk pylon."""
    bm = bmesh.new()
    hx0, hy0 = w_bot * 0.5, d_bot * 0.5
    hx1, hy1 = w_top * 0.5, d_top * 0.5
    v_bot = [
        bm.verts.new((-hx0, -hy0, 0.0)),
        bm.verts.new(( hx0, -hy0, 0.0)),
        bm.verts.new(( hx0,  hy0, 0.0)),
        bm.verts.new((-hx0,  hy0, 0.0)),
    ]
    v_top = [
        bm.verts.new((-hx1, -hy1, height)),
        bm.verts.new(( hx1, -hy1, height)),
        bm.verts.new(( hx1,  hy1, height)),
        bm.verts.new((-hx1,  hy1, height)),
    ]
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(v_bot)))
    bm.faces.new(v_top)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([v_bot[i], v_bot[j], v_top[j], v_top[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_object(name, bm, mat, location=loc, parent=parent, smooth=False)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
    return obj


# ---------------------------------------------------------------------------
# Landmark #1: Tangshan Earthquake Memorial Obelisk & Phoenix Tower (z ≈ 5.38)
# ---------------------------------------------------------------------------
def build_tangshan_memorial_tower(root, M):
    # Centered at (-2.38, 1.12, 0.0); footprint 1.60 x 1.60 -> y_max = 1.92 <= 2.42
    tg = make_empty("Landmark_Tangshan_Memorial", location=(-2.38, 1.12, 0.0), parent=root)

    # 1. Stepped Monumental Pale-Granite Memorial Pedestal & Bronze Relief Frieze (z = 0..0.68)
    box_obj("TS_Mem_Step1",   (0.0, 0.0, 0.07), (1.60, 1.60, 0.14), M["ts_granite_dark"], bevel=0.018, parent=tg)
    box_obj("TS_Mem_Step2",   (0.0, 0.0, 0.21), (1.38, 1.38, 0.16), M["ts_granite_mid"], bevel=0.018, parent=tg)
    box_obj("TS_Mem_Pedestal",(0.0, 0.0, 0.46), (1.14, 1.14, 0.36), M["ts_granite_pale"], bevel=0.020, parent=tg)
    box_obj("TS_Mem_Cap",     (0.0, 0.0, 0.66), (1.22, 1.22, 0.06), M["ts_granite_mid"], bevel=0.012, parent=tg)

    # Ceremonial front steps facing hero camera (-Y and +X)
    for si, (sw, sd, sz) in enumerate(((0.74, 0.18, 0.05), (0.64, 0.14, 0.12), (0.54, 0.10, 0.19))):
        box_obj(f"TS_Mem_StairF_{si}", (0.0, -0.82 + si * 0.06, sz), (sw, sd, 0.06), M["ts_granite_pale"], bevel=0.008, parent=tg)
        box_obj(f"TS_Mem_StairR_{si}", (0.82 - si * 0.06, 0.0, sz), (sd, sw, 0.06), M["ts_granite_pale"], bevel=0.008, parent=tg)

    # Bronze commemorative relief panels & recessed luminous glass bands on all 4 pedestal faces
    for tag, loc, dims, g_dims in (
        ("F", (0.0, -0.578, 0.46), (0.82, 0.03, 0.22), (0.72, 0.04, 0.045)),
        ("B", (0.0,  0.578, 0.46), (0.82, 0.03, 0.22), (0.72, 0.04, 0.045)),
        ("R", ( 0.578, 0.0, 0.46), (0.03, 0.82, 0.22), (0.04, 0.72, 0.045)),
        ("L", (-0.578, 0.0, 0.46), (0.03, 0.82, 0.22), (0.04, 0.72, 0.045)),
    ):
        box_obj(f"TS_Relief_{tag}", loc, dims, M["ts_bronze"], bevel=0.008, parent=tg)
        box_obj(f"TS_ReliefLine_{tag}", (loc[0], loc[1], 0.55), g_dims, M["cbd_led_gold"], bevel=0.004, parent=tg)

    # 4 corner memorial bronze braziers on the step terrace
    for cx in (-0.64, 0.64):
        for cy in (-0.64, 0.64):
            cyl_obj(f"TS_BrazierBase_{cx:.2f}_{cy:.2f}", (cx, cy, 0.26), 0.055, 0.14, M["ts_granite_dark"], vertices=8, parent=tg)
            sphere_obj(f"TS_BrazierFlame_{cx:.2f}_{cy:.2f}", (cx, cy, 0.35), (0.042, 0.042, 0.056), M["cbd_led_gold"], subdivisions=2, parent=tg)

    # 2. Central Luminous Glass & Steel Core Shaft rising between the 4 pylons (z = 0.68..4.55)
    cyl_obj("TS_Core_Glass", (0.0, 0.0, 2.58), 0.19, 3.84, M["pa_glass"], vertices=8, radius2=0.12, parent=tg)
    # Vertical glowing LED strips on the central spine (cyan, gold, magenta contract!)
    for k in range(4):
        ang = k * math.pi * 0.5
        rx, ry = math.cos(ang) * 0.175, math.sin(ang) * 0.175
        box_obj(f"TS_Core_Cyan_{k}", (rx, ry, 2.55), (0.036, 0.036, 3.60), M["cbd_led_cyan"], bevel=0.005, parent=tg)
    # Horizontal golden structural collar rings uniting the 4 obelisk pylons!
    for idx, (rz, rw) in enumerate(((1.45, 0.80), (2.35, 0.74), (3.25, 0.66), (4.10, 0.58))):
        box_obj(f"TS_Ring_Stone_{idx}", (0.0, 0.0, rz), (rw, rw, 0.085), M["ts_granite_mid"], bevel=0.014, parent=tg)
        box_obj(f"TS_Ring_Gold_{idx}",  (0.0, 0.0, rz + 0.052), (rw + 0.03, rw + 0.03, 0.030), M["cbd_led_gold"], bevel=0.006, parent=tg)
        if idx in (1, 3):
            box_obj(f"TS_Ring_Mag_{idx}", (0.0, 0.0, rz - 0.052), (rw + 0.02, rw + 0.02, 0.024), M["cbd_led_magenta"], bevel=0.004, parent=tg)

    # 3. Quartet of Monumental Pale-Granite Obelisk Pylons (z = 0.68..4.68)!
    pylon_offsets = [(-0.27, -0.27), (0.27, -0.27), (0.27, 0.27), (-0.27, 0.27)]
    for pi, (px, py) in enumerate(pylon_offsets):
        # Tapered pale-granite obelisk shaft (3.88 tall + sharp pyramidal crown)
        build_tapered_pylon(
            f"TS_Pylon_{pi}",
            (px, py, 0.68),
            w_bot=0.29, d_bot=0.29,
            w_top=0.17, d_top=0.17,
            height=3.82,
            mat=M["ts_granite_pale"],
            parent=tg,
            bevel=0.014,
        )
        # Beveled pyramidal capstone on each pylon (z = 4.50..4.72)
        cyl_obj(
            f"TS_PylonCap_{pi}",
            (px, py, 4.61),
            radius=0.125,
            depth=0.22,
            mat=M["ts_granite_pale"],
            vertices=4,
            rotation=(0.0, 0.0, math.radians(45)),
            radius2=0.018,
            smooth=False,
            parent=tg,
        )
        # Recessed vertical bronze/gold memorial inscription flutes on outer faces of each pylon
        sx = 1.0 if px > 0 else -1.0
        sy = 1.0 if py > 0 else -1.0
        box_obj(f"TS_PylonFluteX_{pi}", (px + sx * 0.118, py, 2.55), (0.022, 0.056, 3.25), M["ts_phoenix_gold"], bevel=0.004, parent=tg)
        box_obj(f"TS_PylonFluteY_{pi}", (px, py + sy * 0.118, 2.55), (0.056, 0.022, 3.25), M["ts_phoenix_gold"], bevel=0.004, parent=tg)
        # Subtle warm window-lit commemorative light slits near pylon base
        box_obj(f"TS_PylonSlit_{pi}", (px + sx * 0.132, py + sy * 0.06, 1.04), (0.018, 0.044, 0.42), M["window_lit_warm"], bevel=0.003, parent=tg)

    # 4. Gleaming Golden-Phoenix Summit Emblem & Radiant Crown Ring (z = 4.56..5.38)!
    ph = make_empty("TS_Phoenix_Crown", location=(0.0, 0.0, 4.62), parent=tg)
    # Rotating hero orientation (45 deg toward isometric camera at +X, -Y)
    ph.rotation_euler = (0.0, 0.0, math.radians(-45.0))

    # Radiant lotus/sunburst pedestal ring atop the 4 pylons
    cyl_obj("TS_Crown_Base",  (0.0, 0.0, 0.04), 0.34, 0.09, M["ts_phoenix_gold"], vertices=16, parent=ph)
    cyl_obj("TS_Crown_Halo",  (0.0, 0.0, 0.10), 0.40, 0.036, M["cbd_led_cyan"], vertices=24, parent=ph)
    cyl_obj("TS_Crown_Core",  (0.0, 0.0, 0.16), 0.18, 0.14, M["cbd_led_gold"], vertices=16, radius2=0.10, parent=ph)

    # Sculpted Golden Phoenix Body, Rising Neck, Crest & Tail Plumes
    sphere_obj("TS_Phoenix_Torso", (0.0, 0.0, 0.30), (0.11, 0.18, 0.12), M["ts_phoenix_gold"], subdivisions=2, parent=ph)
    tube_curve(
        "TS_Phoenix_Neck",
        [(0.0, -0.06, 0.34), (0.0, -0.14, 0.50), (0.0, -0.08, 0.66), (0.0, -0.16, 0.72)],
        radius=0.042,
        mat=M["cbd_led_gold"],
        parent=ph,
        bevel_res=3,
        radii=[1.1, 0.9, 0.75, 0.45],
    )
    sphere_obj("TS_Phoenix_Head", (0.0, -0.14, 0.68), 0.056, M["cbd_led_gold"], subdivisions=2, parent=ph)
    # Rising tail feathers curving gracefully backward-upward
    for ti, (tx, tz_top) in enumerate(((-0.07, 0.62), (0.0, 0.74), (0.07, 0.62))):
        tube_curve(
            f"TS_Phoenix_Tail_{ti}",
            [(tx * 0.4, 0.10, 0.32), (tx * 0.9, 0.28, 0.44), (tx * 1.1, 0.36, tz_top)],
            radius=0.026,
            mat=M["ts_phoenix_gold"],
            parent=ph,
            bevel_res=3,
            radii=[1.0, 0.8, 0.3],
        )

    # Sweeping Uplifted Golden Phoenix Wings (3 dramatic feather ribs per wing -> unmistakable silhouette!)
    for side_s, sfx in ((-1.0, "L"), (1.0, "R")):
        wing_ribs = [
            ([(side_s * 0.08, -0.02, 0.32), (side_s * 0.34, -0.04, 0.46), (side_s * 0.56, 0.02, 0.72)], 0.046, M["cbd_led_gold"]),
            ([(side_s * 0.08,  0.02, 0.30), (side_s * 0.32,  0.02, 0.38), (side_s * 0.50, 0.08, 0.58)], 0.038, M["ts_phoenix_gold"]),
            ([(side_s * 0.07,  0.06, 0.28), (side_s * 0.26,  0.08, 0.32), (side_s * 0.40, 0.14, 0.44)], 0.030, M["ts_phoenix_gold"]),
        ]
        for wi, (wpts, wrad, wmat) in enumerate(wing_ribs):
            tube_curve(
                f"TS_Phoenix_Wing_{sfx}_{wi}",
                wpts,
                radius=wrad,
                mat=wmat,
                parent=ph,
                bevel_res=3,
                radii=[1.0, 0.92, 0.28],
            )
    # Radiant phoenix summit pearl above the wings (z_world ≈ 5.38)
    sphere_obj("TS_Phoenix_Orb", (0.0, 0.0, 0.74), 0.055, M["cbd_led_gold"], subdivisions=2, parent=ph)

    return tg


# ---------------------------------------------------------------------------
# Landmark #2: Qixin 1889 Cement Industrial Museum & Kiln Chimney (z ≈ 3.28)
# ---------------------------------------------------------------------------
def build_qixin_1889_museum(root, M):
    # Centered at (0.26, 1.52, 0.0); footprint 1.52 x 1.40 -> y_max = 2.22 <= 2.45 (clear of viaduct at 2.63!)
    qg = make_empty("Landmark_Qixin_1889", location=(0.26, 1.52, 0.0), parent=root)

    # 1. Heritage Industrial Cobble & Limestone Courtyard Plinth
    box_obj("QX_Plinth_Base", (0.0, 0.0, 0.055), (1.52, 1.40, 0.11), M["ts_granite_dark"], bevel=0.018, parent=qg)
    box_obj("QX_Plinth_Deck", (0.0, 0.0, 0.115), (1.44, 1.32, 0.03), M["ts_limestone"], bevel=0.008, parent=qg)

    # 2. Heritage Red-Brick Arched Industrial Factory Hall (left-center portion: x_local = -0.22, y_local = -0.02)
    hx, hy = -0.20, -0.02
    hw, hd, hh = 0.98, 1.04, 1.48
    box_obj("QX_Hall_Base",  (hx, hy, 0.24), (hw + 0.04, hd + 0.04, 0.24), M["ts_granite_mid"], bevel=0.014, parent=qg)
    box_obj("QX_Hall_Body",  (hx, hy, 0.12 + hh * 0.5), (hw, hd, hh), M["ts_brick_red"], bevel=0.018, parent=qg)
    box_obj("QX_Hall_Band1", (hx, hy, 0.92), (hw + 0.05, hd + 0.05, 0.055), M["ts_limestone"], bevel=0.010, parent=qg)
    box_obj("QX_Hall_Cornice",(hx, hy, 0.12 + hh + 0.03), (hw + 0.08, hd + 0.08, 0.08), M["ts_brick_dark"], bevel=0.014, parent=qg)

    # Brick pilasters along front (-Y) and back (+Y) walls
    for px in (-0.42, -0.14, 0.14, 0.42):
        box_obj(f"QX_PilF_{px:.2f}", (hx + px, hy - hd / 2.0 - 0.012, 0.88), (0.085, 0.045, 1.46), M["ts_brick_dark"], bevel=0.008, parent=qg)
        box_obj(f"QX_PilB_{px:.2f}", (hx + px, hy + hd / 2.0 + 0.012, 0.88), (0.085, 0.045, 1.46), M["ts_brick_dark"], bevel=0.008, parent=qg)

    # Tall arched industrial factory windows (with dark-iron grids & warm interior glow!) on front, back & left
    for wi, wx in enumerate((-0.28, 0.0, 0.28)):
        wmat = M["window_lit_warm"] if wi != 1 else M["window_lit_soft"]
        for s_tag, wy, y_out in (("F", hy - hd / 2.0 - 0.008, -1.0), ("B", hy + hd / 2.0 + 0.008, 1.0)):
            box_obj(f"QX_WinFrame_{s_tag}_{wi}", (hx + wx, wy, 0.94), (0.20, 0.036, 0.78), M["ts_iron_steel"], bevel=0.006, parent=qg)
            box_obj(f"QX_WinGlass_{s_tag}_{wi}", (hx + wx, wy + y_out * 0.008, 0.94), (0.15, 0.022, 0.70), wmat, bevel=0.003, parent=qg)
            # Industrial limestone keystone arch header
            cyl_obj(f"QX_WinArch_{s_tag}_{wi}", (hx + wx, wy + y_out * 0.004, 1.32), 0.10, 0.042, M["ts_limestone"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)
            # Crisp dark-iron factory muntin crossbars
            for mz in (0.76, 0.96, 1.16):
                box_obj(f"QX_Mull_{s_tag}_{wi}_{mz:.2f}", (hx + wx, wy + y_out * 0.016, mz), (0.155, 0.014, 0.018), M["ts_iron_steel"], bevel=0.002, parent=qg)

    # Side arched windows on -X and +X (right side visible beside chimney!)
    for wy_off in (-0.24, 0.24):
        box_obj(f"QX_SideWinL_{wy_off:.2f}", (hx - hw / 2.0 - 0.008, hy + wy_off, 0.96), (0.036, 0.24, 0.68), M["ts_iron_steel"], bevel=0.006, parent=qg)
        box_obj(f"QX_SideGlL_{wy_off:.2f}",  (hx - hw / 2.0 - 0.016, hy + wy_off, 0.96), (0.022, 0.18, 0.60), M["window_lit_soft"], bevel=0.003, parent=qg)
    box_obj("QX_SideWinR", (hx + hw / 2.0 + 0.008, hy - 0.24, 0.96), (0.036, 0.26, 0.68), M["ts_iron_steel"], bevel=0.006, parent=qg)
    box_obj("QX_SideGlR",  (hx + hw / 2.0 + 0.016, hy - 0.24, 0.96), (0.022, 0.20, 0.60), M["window_lit_warm"], bevel=0.003, parent=qg)

    # Industrial Sawtooth Skylight Roof (2 dramatic angled bays with Mat_Bamboo_Glass!)
    z_roof = 0.12 + hh + 0.06
    for si, sy_off in enumerate((-0.24, 0.24)):
        # Sloped dark-iron factory roof panel
        box_obj(
            f"QX_SawRoof_{si}",
            (hx, hy + sy_off + 0.06, z_roof + 0.16),
            (hw - 0.02, 0.44, 0.045),
            M["ts_iron_steel"],
            bevel=0.008,
            rotation=(math.radians(-30), 0.0, 0.0),
            parent=qg,
        )
        # Forward-facing glowing north-light industrial glass skylight (Mat_Bamboo_Glass!)
        box_obj(
            f"QX_SawGlass_{si}",
            (hx, hy + sy_off - 0.12, z_roof + 0.15),
            (hw - 0.08, 0.04, 0.25),
            M["bamboo_glass"],
            bevel=0.006,
            rotation=(math.radians(14), 0.0, 0.0),
            parent=qg,
        )
        # Brick side gable end-walls closing each sawtooth bay
        for gx in (-hw / 2.0 + 0.03, hw / 2.0 - 0.03):
            box_obj(f"QX_SawGable_{si}_{gx:.2f}", (hx + gx, hy + sy_off, z_roof + 0.12), (0.06, 0.40, 0.22), M["ts_brick_red"], bevel=0.008, parent=qg)

    # Crisp '启新1889' Industrial Museum Plaque mounted above the front gable cornice
    sign_box("Sign_QX_1889", (hx, hy - hd / 2.0 - 0.048, 1.56), (0.64, 0.055, 0.21), M["ts_qixin_sign"], M["ts_iron_steel"], face_axis="y", parent=qg)

    # 3. Iconic Tall Tapered Red-Brick Kiln Chimney with Dark-Iron Bands (z = 0.12..3.28)!
    cx, cy = 0.48, 0.24  # y_world = 1.76, radius 0.24 -> y_max = 2.00 <= 2.45!
    # Square brick chimney pedestal base
    box_obj("QX_Chimney_Plinth", (cx, cy, 0.46), (0.48, 0.48, 0.68), M["ts_brick_dark"], bevel=0.016, parent=qg)
    box_obj("QX_Chimney_Trim",   (cx, cy, 0.82), (0.52, 0.52, 0.07), M["ts_limestone"], bevel=0.012, parent=qg)
    # Tapered circular red-brick flue shaft rising proudly to z = 3.16
    cyl_obj("QX_Chimney_Shaft",  (cx, cy, 2.00), 0.22, 2.34, M["ts_brick_red"], vertices=20, radius2=0.125, parent=qg)
    # 6 dark-iron structural tension bands wrapping the kiln chimney
    for bi in range(6):
        t = (bi + 0.5) / 6.0
        bz = 0.96 + t * 2.06
        br = 0.22 * (1.0 - t) + 0.125 * t + 0.012
        cyl_obj(f"QX_Chimney_Band_{bi}", (cx, cy, bz), br, 0.045, M["ts_iron_steel"], vertices=20, parent=qg)
    # Corbeled decorative brick chimney crown + glowing kiln-gold heritage rim light
    cyl_obj("QX_Chimney_Crown1", (cx, cy, 3.18), 0.145, 0.07, M["ts_brick_dark"], vertices=20, radius2=0.175, parent=qg)
    cyl_obj("QX_Chimney_Crown2", (cx, cy, 3.24), 0.178, 0.06, M["ts_brick_red"], vertices=20, parent=qg)
    cyl_obj("QX_Chimney_FlueRim",(cx, cy, 3.28), 0.115, 0.03, M["ts_iron_steel"], vertices=16, parent=qg)
    cyl_obj("QX_Chimney_LED",    (cx, cy, 3.14), 0.156, 0.024, M["cbd_led_gold"], vertices=20, parent=qg)

    # 4. Bone-China Ceramic Vase Sculpture on Front-Right Courtyard Pedestal (Northern Porcelain Capital nod!)
    vx, vy = 0.48, -0.36
    box_obj("QX_Porc_Plinth", (vx, vy, 0.22), (0.30, 0.30, 0.20), M["ts_granite_dark"], bevel=0.012, parent=qg)
    cyl_obj("QX_Porc_VaseB",  (vx, vy, 0.38), 0.065, 0.12, M["ts_bone_white"], vertices=16, radius2=0.105, parent=qg)
    sphere_obj("QX_Porc_VaseM",(vx, vy, 0.46), (0.11, 0.11, 0.095), M["ts_bone_white"], subdivisions=2, parent=qg)
    cyl_obj("QX_Porc_Band",   (vx, vy, 0.47), 0.113, 0.032, M["ts_porcelain_blue"], vertices=18, parent=qg)
    cyl_obj("QX_Porc_Neck",   (vx, vy, 0.56), 0.048, 0.10, M["ts_bone_white"], vertices=16, radius2=0.068, parent=qg)

    return qg


# ---------------------------------------------------------------------------
# Hero Street Building: Tangshan Banquet Sesame-Cake & Porcelain Shop
# ---------------------------------------------------------------------------
def build_tangshan_banquet_shop(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # All awnings, benches & lanterns strictly inside y >= -1.12 (curb at y = -1.18) & clear of Ped_2 (0.56, -1.06)!
    hg = make_empty("Hero_Tangshan_Banquet", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.94

    # 1. Ground Floor: Warm Red-Brick Bakery & Bone-China Porcelain Arcade
    box_obj("TS_Ground_Core", (0.0, 0.10, H_g / 2.0), (W - 0.14, D - 0.24, H_g), M["ts_brick_red"], bevel=0.018, parent=hg)
    # Warm glowing sesame-cake bakery showcase (left) & porcelain display window (right)
    box_obj("TS_Bakery_WinL", (-0.52, -0.28, 0.40), (0.66, 0.045, 0.54), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("TS_Porc_WinR",   ( 0.52, -0.28, 0.40), (0.66, 0.045, 0.54), M["podium_glass"], bevel=0.008, parent=hg)
    # Bone-china white trim frames & arched door
    box_obj("TS_Shop_Door",   ( 0.00, -0.29, 0.36), (0.30, 0.048, 0.62), M["ts_bone_white"], bevel=0.008, parent=hg)
    box_obj("TS_Shop_DoorGl", ( 0.00, -0.308, 0.40), (0.22, 0.025, 0.44), M["shop_interior"], bevel=0.004, parent=hg)

    # 4 Front Red-Brick & Bone-China White Trimmed Arcade Pillars
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        box_obj(f"TS_Pillar_{idx}",     (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["ts_brick_dark"], bevel=0.014, parent=hg)
        box_obj(f"TS_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.09), (0.18, 0.18, 0.18), M["ts_bone_white"], bevel=0.012, parent=hg)
        box_obj(f"TS_PillarCap_{idx}",  (px, -D / 2.0 + 0.08, H_g - 0.05), (0.18, 0.18, 0.08), M["ts_bone_white"], bevel=0.010, parent=hg)

    # Striped crimson & bone-china white bakery awning (outer edge y_local = -0.71 -> y_world = -0.93 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["ts_awning_crimson"] if si % 2 == 0 else M["ts_bone_white"]
        box_obj(f"TS_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.10), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Outdoor Wooden Bakery Benches & Sesame-Cake Tables (y_local = -0.68 -> y_world = -0.90, clear of Ped_2!)
    for idx, tx in enumerate((-0.62, 0.38)):
        ty = -D / 2.0 - 0.14  # y_world = -0.90 >= -1.12
        # Rustic timber bench & small round bakery table with golden sesame cakes (棋子烧饼)
        box_obj(f"TS_BenchSeat_{idx}", (tx, ty, 0.135), (0.34, 0.12, 0.032), M["wood_dark"], bevel=0.008, parent=hg)
        for dx in (-0.12, 0.12):
            box_obj(f"TS_BenchLeg_{idx}_{dx:.2f}", (tx + dx, ty, 0.065), (0.035, 0.10, 0.12), M["ts_iron_steel"], bevel=0.005, parent=hg)
        # Small porcelain-topped side tea stand with golden sesame cakes
        cyl_obj(f"TS_StandTop_{idx}", (tx + 0.24, ty, 0.20), 0.078, 0.020, M["ts_bone_white"], vertices=14, parent=hg)
        cyl_obj(f"TS_StandLeg_{idx}", (tx + 0.24, ty, 0.10), 0.016, 0.18, M["ts_iron_steel"], vertices=10, parent=hg)
        for ci, (cx_o, cy_o) in enumerate(((-0.022, -0.01), (0.024, 0.012))):
            cyl_obj(f"TS_Cake_{idx}_{ci}", (tx + 0.24 + cx_o, ty + cy_o, 0.222), 0.024, 0.022, M["ts_sesame_gold"], vertices=12, parent=hg)

    # 2. Upper Floor: Red-Brick & Bone-China White Classical Cornice Building
    z_u = H_g + H_u / 2.0
    box_obj("TS_Upper_Core", (0.0, 0.04, z_u), (W, D - 0.08, H_u), M["ts_brick_red"], bevel=0.020, parent=hg)
    box_obj("TS_Mid_Cornice",(0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.075), M["ts_bone_white"], bevel=0.014, parent=hg)
    box_obj("TS_Top_Cornice",(0.0, 0.0, H_g + H_u + 0.025), (W + 0.10, D + 0.10, 0.085), M["ts_bone_white"], bevel=0.016, parent=hg)

    # Bone-china white corner quoins on upper story
    for qi in range(5):
        qz = H_g + 0.14 + qi * 0.17
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                box_obj(f"TS_Quoin_{qi}_{sx:.0f}_{sy:.0f}", (sx * (W / 2.0 - 0.04), sy * (D / 2.0 - 0.04), qz), (0.12, 0.10, 0.095), M["ts_bone_white"], bevel=0.008, parent=hg)

    # 3 Arched Bone-White Framed Upper Windows with Glowing Warm Interiors & Iron Juliet Balconies
    for bi, bx in enumerate((-0.62, 0.0, 0.62)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"TS_UpWinFrame_{bi}", (bx, -D / 2.0 + 0.02, z_u + 0.04), (0.42, 0.042, 0.54), M["ts_bone_white"], bevel=0.008, parent=hg)
        box_obj(f"TS_UpWinGlass_{bi}", (bx, -D / 2.0 + 0.008, z_u + 0.04), (0.32, 0.024, 0.44), wmat, bevel=0.004, parent=hg)
        box_obj(f"TS_UpWinMullV_{bi}", (bx, -D / 2.0 - 0.002, z_u + 0.04), (0.020, 0.016, 0.44), M["ts_bone_white"], bevel=0.002, parent=hg)
        box_obj(f"TS_UpWinMullH_{bi}", (bx, -D / 2.0 - 0.002, z_u + 0.06), (0.32, 0.016, 0.020), M["ts_bone_white"], bevel=0.002, parent=hg)
        # Decorative blue-and-white porcelain tile accent sill
        box_obj(f"TS_UpWinSill_{bi}",  (bx, -D / 2.0 - 0.025, z_u - 0.24), (0.46, 0.075, 0.042), M["ts_porcelain_blue"], bevel=0.008, parent=hg)
        # Slender dark-iron Juliet balcony rail
        box_obj(f"TS_JulietRail_{bi}", (bx, -D / 2.0 - 0.042, z_u - 0.14), (0.44, 0.022, 0.024), M["ts_iron_steel"], bevel=0.004, parent=hg)

    # Right Side Elevation (facing Road B): Framed window + porcelain showcase
    box_obj("TS_SideWin_U", (W / 2.0 + 0.008, 0.04, z_u + 0.04), (0.036, 0.44, 0.50), M["ts_bone_white"], bevel=0.008, parent=hg)
    box_obj("TS_SideGl_U",  (W / 2.0 + 0.018, 0.04, z_u + 0.04), (0.022, 0.34, 0.40), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("TS_SideWin_G", (W / 2.0 - 0.05, 0.10, 0.40), (0.04, 0.44, 0.46), M["podium_glass"], bevel=0.008, parent=hg)

    # 3. Stepped Red-Brick Parapet, Bone-White Gable Pediment & Rooftop Industrial Detail
    z_r = H_g + H_u + 0.07
    box_obj("TS_Parapet_F", (0.0, -D / 2.0 + 0.04, z_r + 0.10), (W + 0.02, 0.09, 0.20), M["ts_brick_dark"], bevel=0.012, parent=hg)
    box_obj("TS_Parapet_B", (0.0,  D / 2.0 - 0.04, z_r + 0.08), (W + 0.02, 0.09, 0.16), M["ts_brick_dark"], bevel=0.012, parent=hg)
    box_obj("TS_Parapet_L", (-W / 2.0 + 0.04, 0.0, z_r + 0.08), (0.09, D - 0.08, 0.16), M["ts_brick_dark"], bevel=0.012, parent=hg)
    box_obj("TS_Parapet_R", ( W / 2.0 - 0.04, 0.0, z_r + 0.08), (0.09, D - 0.08, 0.16), M["ts_brick_dark"], bevel=0.012, parent=hg)
    # Center Classical Stepped Brick-and-Porcelain Pediment
    box_obj("TS_Pediment_1", (0.0, -D / 2.0 + 0.04, z_r + 0.25), (0.94, 0.11, 0.12), M["ts_bone_white"], bevel=0.014, parent=hg)
    box_obj("TS_Pediment_2", (0.0, -D / 2.0 + 0.04, z_r + 0.34), (0.50, 0.12, 0.08), M["ts_porcelain_blue"], bevel=0.010, parent=hg)
    # Roof deck, brick bakery chimney & skylight hatch
    box_obj("TS_Roof_Deck",    (0.0, 0.0, z_r + 0.02), (W - 0.16, D - 0.16, 0.05), M["viaduct_concrete"], bevel=0.010, parent=hg)
    box_obj("TS_Roof_OvenFlue",(-0.56, 0.14, z_r + 0.24), (0.28, 0.28, 0.42), M["ts_brick_red"], bevel=0.012, parent=hg)
    box_obj("TS_Roof_OvenCap", (-0.56, 0.14, z_r + 0.46), (0.34, 0.34, 0.05), M["ts_bone_white"], bevel=0.008, parent=hg)
    box_obj("TS_Roof_Skylight",( 0.38, 0.10, z_r + 0.14), (0.48, 0.36, 0.18), M["bamboo_glass"], bevel=0.012, parent=hg)

    # 4. Crisp Tangshan Chinese Signage via sign_box (zero mirroring!)
    # (a) Main Fascia: 唐山宴
    sign_box("Sign_TS_Main", (0.0, -D / 2.0 - 0.058, H_g + 0.04), (1.16, 0.072, 0.34), M["ts_main_sign"], M["ts_phoenix_gold"], face_axis="y", parent=hg)
    # (b) Left Projecting Vertical Sign: 棋子烧饼
    sign_box("Sign_TS_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.05, H_g + 0.46), (0.28, 0.078, 0.74), M["ts_vert_sign"], M["ts_iron_steel"], face_axis="y", parent=hg)
    for bz in (H_g + 0.24, H_g + 0.68):
        box_obj(f"Sign_TS_VertBrk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.05, bz), (0.14, 0.030, 0.030), M["ts_iron_steel"], bevel=0.004, parent=hg)
    # (c) Upper Right Projecting Sign: 凤凰城
    sign_box("Sign_TS_Cyan", (W / 2.0 + 0.33, -0.46, H_g + 0.78), (0.56, 0.070, 0.25), M["ts_cyan_sign"], M["ts_iron_steel"], face_axis="y", parent=hg)
    for bz in (H_g + 0.70, H_g + 0.86):
        box_obj(f"Sign_TS_CyanBrk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.026, 0.026), M["ts_iron_steel"], bevel=0.004, parent=hg)
    # (d) Side Plaque facing Road B: 陶瓷
    sign_box("Sign_TS_Side", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.56, 0.25), M["ts_side_sign"], M["ts_bone_white"], face_axis="x", parent=hg)

    # 5. Back Elevation 360° Complete Detail (Windows, Brick Door, AC Units & 启新街 Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"TS_BackWin_{bx:.2f}",  (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.036, 0.38), M["window_lit_soft"], bevel=0.008, parent=hg)
        box_obj(f"TS_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.16), (0.36, 0.06, 0.036), M["ts_bone_white"], bevel=0.006, parent=hg)
    box_obj("TS_Back_Door",     (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["wood_dark"], bevel=0.008, parent=hg)
    box_obj("TS_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["ts_bone_white"], bevel=0.006, parent=hg)
    sign_box("Sign_TS_Back",    (0.28, D / 2.0 + 0.06, 0.82), (0.64, 0.065, 0.25), M["ts_back_sign"], M["ts_bone_white"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"TS_Back_AC_{idx}",    (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=hg)
        cyl_obj(f"TS_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Swaying Crimson Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["ts_phoenix_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["ts_phoenix_gold"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Tangshan Street Features: Left Brick-Steel Shelter, '唐山' Totem, Vending & Autumn Trees
# ---------------------------------------------------------------------------
def build_tangshan_street_features(root, M):
    fg = make_empty("Tangshan_Street_Features", parent=root)

    # 1. Industrial Red-Brick & Steel Bus Shelter on LEFT sidewalk (-2.25, -3.22)
    #    Clear of Ped_0 (-3.45, -3.52), Ped_1 (-0.92, -3.22), Greenbelt (-1.78..0.50, -3.85..-3.51) & curb (-2.78)!
    shg = make_empty("TS_Bus_Shelter", location=(-2.25, -3.22, 0.0), parent=fg)
    box_obj("Shelter_Pad",   (0.0, 0.0, 0.02), (1.20, 0.50, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    # Red-brick heritage end piers & steel truss canopy
    for px in (-0.50, 0.50):
        box_obj(f"Shelter_BrickBase_{px:.2f}", (px, -0.16, 0.24), (0.14, 0.14, 0.44), M["ts_brick_red"], bevel=0.012, parent=shg)
        cyl_obj(f"Shelter_SteelPost_{px:.2f}", (px, -0.16, 0.64), 0.026, 0.46, M["ts_iron_steel"], vertices=10, parent=shg)
    box_obj("Shelter_Canopy",     (0.0, -0.01, 0.89), (1.26, 0.56, 0.055), M["ts_iron_steel"], bevel=0.014, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_GoldTrim",   (0.0,  0.24, 0.88), (1.26, 0.048, 0.055), M["ts_rail_gold"], bevel=0.008, parent=shg)
    # Illuminated Transit Map Box facing Road A (+Y)
    box_obj("Shelter_BackFrame",   (0.0, -0.18, 0.46), (0.86, 0.062, 0.54), M["ts_brick_dark"], bevel=0.012, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.144, 0.47), (0.76, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.216, 0.47), (0.76, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    # Timber & iron station bench
    box_obj("Shelter_BenchSeat",   (0.0, 0.05, 0.17), (0.78, 0.16, 0.036), M["wood_dark"], bevel=0.008, parent=shg)
    for lx in (-0.28, 0.28):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.05, 0.09), (0.04, 0.14, 0.15), M["ts_iron_steel"], bevel=0.005, parent=shg)

    # 2. Crimson '唐山' Metro Totem at (-2.12, -0.94)
    mg = make_empty("TS_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["ts_iron_steel"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["ts_granite_pale"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["ts_rail_crimson"], face_axis="y", parent=mg)

    # 3. Tangshan Street Beverage & Snack Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["ts_bone_white"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["ts_brick_red"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Golden Autumn Ginkgo & Chinese Scholar Trees (clear of shelter, pedestrians & streetlamps!)
    ginkgo_mats = [M["ts_ginkgo_gold"], M["ts_ginkgo_amber"], M["ts_ginkgo_bright"]]
    scholar_mats = [M["foliage_green"], M["foliage_light"]]
    build_tree_generic("Tree_Ginkgo_WestPlaza",   (-3.40, -0.32, 0.0), 0.94, M["tree_bark"], ginkgo_mats, M, fg, bloom_mat=M["ts_ginkgo_bright"], seed=3151, style="round")
    build_tree_generic("Tree_Scholar_RightBack",  ( 3.46,  1.10, 0.0), 0.92, M["tree_bark"], scholar_mats, M, fg, bloom_mat=M["ts_scholar_bloom"], seed=3152, style="round")
    build_tree_generic("Tree_Ginkgo_RightFront",  ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], ginkgo_mats, M, fg, bloom_mat=M["ts_ginkgo_bright"], seed=3153, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_tangshan_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_tangshan_textures()
    M = create_tangshan_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=315, bush_accent_mat=M["ts_ginkgo_gold"])
    build_tangshan_memorial_tower(root, M)
    build_qixin_1889_museum(root, M)
    build_tangshan_banquet_shop(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["ts_rail_gold"],
        portal_accent_mat=M["ts_rail_gold"],
        flower_mats=[M["ts_ginkgo_gold"], M["ts_ginkgo_bright"], M["ts_brick_red"]],
        seed=316,
    )
    build_tangshan_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["ts_iron_steel"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Tangshan Signature Vehicles:
    #   - Sky-blue & yellow Tangshan taxi (Anim_Car_Taxi)
    #   - Bone-white porcelain shuttle with cobalt roof (Anim_Car_KeiVan)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["ts_taxi_blue"],  M["ts_taxi_yellow"],    M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["ts_bone_white"], M["ts_porcelain_blue"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 1.92, 5.95), loc2=(1.65, 2.52, 4.65))

    setup_studio_and_export(
        root,
        city_slug="tangshan",
        opts=opts,
        sky_top="#7cb4e8",
        sky_mid="#d2e6f6",
        sky_bot="#f3ece0",
        ortho_scale=13.4,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_tangshan_diorama()
