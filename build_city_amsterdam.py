"""Amsterdam (阿姆斯特丹) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Westerkerk Bell Tower (西教堂钟楼) — iconic Dutch Renaissance warm red-brick & sandstone
                stepped square tower (z = 0..5.16) with 4 illuminated Dutch navy-gold clock dials, two-tier
                open octagonal lantern belfry, and unmistakable royal-blue & gold Imperial Crown of Maximilian!
  - Back-Right: De Gooyer Dutch Windmill (德古耶风车) — classic octagonal dark-timber smock windmill on a
                warm red-brick base beside a canal edge (y_max <= 2.20), encircled by a braced timber gallery
                balcony and dramatic 4 lattice wooden windmill sails angled cleanly toward the hero camera!
  - Front-Ctr:  Jordaan Narrow Gabled Canal Houses & Corner Café (约丹运河山墙屋与街角咖啡馆) — iconic trio
                of slender Dutch canal townhouses in deep bottle-green, Amsterdam brick-red, and warm
                mustard-ochre with white stepped, bell, and neck gables, hoist beams, multipane windows,
                mini bicycle rack with 2 Dutch bikes, blue-white striped awning (y >= -1.12), crisp signage
                (AMSTERDAM / CAFÉ / CANAL / JORDAAN), 360° back courtyard detail & 4 swaying lanterns
  - Elevated:   GVB Amsterdam crisp blue-and-white elevated tram/metro train + red/yellow tulip viaduct planters
  - Street:     Amsterdam Metro blue 'M' totem, sleek glass-and-blue GVB bus shelter on RIGHT sidewalk
                (3.44, 1.08), Dutch elm trees + red/yellow tulip planter accents, dark-navy Dutch taxi
                (Anim_Car_Taxi) & bright orange-and-white Dutch flower/bakery delivery van (Anim_Car_KeiVan)

Outputs:
  models/amsterdam.blend, models/amsterdam.glb, models/amsterdam_preview.png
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
# Procedural Clock Dial & CoreText Amsterdam Signage
# ---------------------------------------------------------------------------
def make_dutch_clock_face_image(name="Tex_AMS_Clock_Face"):
    """Westerkerk iconic dark-blue & gold illuminated Dutch clock dial with 10:10 gilded hands."""
    w, h = 256, 256
    img = np.zeros((h, w, 4), dtype=np.float32)
    img[..., :3] = (0.14, 0.16, 0.22)
    img[..., 3] = 1.0
    draw_circle(img, 0.50, 0.50, 0.49, (0.86, 0.68, 0.24))
    draw_circle(img, 0.50, 0.50, 0.44, (0.08, 0.17, 0.36))
    draw_circle(img, 0.50, 0.50, 0.39, (0.88, 0.72, 0.28))
    draw_circle(img, 0.50, 0.50, 0.37, (0.10, 0.20, 0.42))

    gold = (0.98, 0.84, 0.38)
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        cx = 0.50 + math.cos(ang) * 0.31
        cy = 0.50 + math.sin(ang) * 0.31
        rad = 0.036 if k % 3 == 0 else 0.022
        draw_circle(img, cx, cy, rad, gold)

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

    draw_seg(0.50, 0.50, 0.50 - 0.17, 0.50 + 0.12, 0.025, gold)
    draw_seg(0.50, 0.50, 0.50 + 0.24, 0.50 + 0.14, 0.018, gold)
    draw_circle(img, 0.50, 0.50, 0.048, gold)
    return numpy_to_blender_image(name, img)


def generate_amsterdam_textures():
    textures = generate_common_textures(seed=310, sidewalk_tint=(0.79, 0.78, 0.77))
    textures["ams_clock"] = make_dutch_clock_face_image("Tex_AMS_Clock_Face")

    textures["ams_main_sign"] = make_cjk_sign_image(
        "Tex_AMS_Main_Sign",
        "AMSTERDAM",
        bg_hex="#0c2d54",
        fg_hex="#fff4d2",
        border_hex="#e8a938",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["ams_cafe_sign"] = make_cjk_sign_image(
        "Tex_AMS_Cafe_Sign",
        "CAFÉ",
        bg_hex="#7d1c24",
        fg_hex="#fff2cf",
        border_hex="#e6b042",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["ams_canal_sign"] = make_cjk_sign_image(
        "Tex_AMS_Canal_Sign",
        "CANAL",
        bg_hex="#0055a8",
        fg_hex="#ffffff",
        border_hex="#f27a24",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    textures["ams_back_sign"] = make_cjk_sign_image(
        "Tex_AMS_Back_Sign",
        "JORDAAN",
        bg_hex="#184a3c",
        fg_hex="#fff0c8",
        border_hex="#d9a63c",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_AMS_Metro",
        "M",
        bg_hex="#0066b8",
        fg_hex="#ffffff",
        border_hex="#f7f8fa",
    )
    return textures


def create_amsterdam_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#b87648", soil_dark_hex="#5a4942", night_mode=night_mode)
    em_sign = 2.4 if night_mode else 0.16

    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#24527a"),
        roughness=0.14,
        metallic=0.22,
        specular=0.80,
        coat=0.52,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#1f7484"),
        roughness=0.12,
        metallic=0.14,
        specular=0.84,
        coat=0.62,
    )

    M.update({
        # Westerkerk & Dutch Brick/Sandstone Palette
        "dutch_brick": make_mat("Mat_AMS_Brick", hex_col("#a6402e"), roughness=0.72, specular=0.18),
        "dutch_brick_dark": make_mat("Mat_AMS_Brick_Dark", hex_col("#7d2e22"), roughness=0.76, specular=0.16),
        "dutch_sandstone": make_mat("Mat_AMS_Sandstone", hex_col("#ece2cc"), roughness=0.60, specular=0.22),
        "dutch_slate": make_mat("Mat_AMS_Slate", hex_col("#333d4a"), roughness=0.54, metallic=0.18),
        "crown_blue": make_mat("Mat_AMS_Crown_Blue", hex_col("#0d47a1"), roughness=0.28, metallic=0.25, coat=0.55),
        "crown_gold": make_mat("Mat_AMS_Crown_Gold", hex_col("#e8b634"), roughness=0.24, metallic=0.78, specular=0.72),
        "ams_clock_face": make_mat(
            "Mat_AMS_Clock_Face",
            hex_col("#1a3466"),
            roughness=0.22,
            emission_strength=1.8 if night_mode else 0.18,
            image=textures["ams_clock"],
            image_emission=True,
        ),

        # De Gooyer Windmill Timber & Sail Cloth
        "mill_timber_dark": make_mat("Mat_AMS_Mill_Timber", hex_col("#3a322c"), roughness=0.72, specular=0.15),
        "mill_wood_warm": make_mat("Mat_AMS_Mill_Wood", hex_col("#6c4b32"), roughness=0.68),
        "mill_white": make_mat("Mat_AMS_Mill_White", hex_col("#f5f3ec"), roughness=0.50),
        "mill_sail_cloth": make_mat("Mat_AMS_Sail_Cloth", hex_col("#d9b47a"), roughness=0.64),
        "mill_green_trim": make_mat("Mat_AMS_Mill_Green", hex_col("#245e3c"), roughness=0.52),

        # Jordaan Canal Houses Palette
        "house_bottle_green": make_mat("Mat_AMS_House_Green", hex_col("#1a4d3e"), roughness=0.58),
        "house_brick_red": make_mat("Mat_AMS_House_Red", hex_col("#9c3329"), roughness=0.66),
        "house_ochre": make_mat("Mat_AMS_House_Ochre", hex_col("#c88a2e"), roughness=0.60),
        "white_trim": make_mat("Mat_AMS_White_Trim", hex_col("#f6f4ee"), roughness=0.46),

        # GVB Blue, Dutch Orange, Tulips & Vehicles
        "gvb_blue": make_mat("Mat_AMS_GVB_Blue", hex_col("#0066b8"), roughness=0.24, metallic=0.14, coat=0.48),
        "dutch_orange": make_mat("Mat_AMS_Orange", hex_col("#ec661c"), roughness=0.26, coat=0.50),
        "taxi_navy": make_mat("Mat_AMS_Taxi_Navy", hex_col("#172a45"), roughness=0.22, metallic=0.20, coat=0.58),
        "tulip_red": make_mat("Mat_AMS_Tulip_Red", hex_col("#e02430"), roughness=0.46),
        "tulip_yellow": make_mat("Mat_AMS_Tulip_Yellow", hex_col("#f7c824"), roughness=0.46),
        "tulip_orange": make_mat("Mat_AMS_Tulip_Orange", hex_col("#f26d21"), roughness=0.46),

        # Signage (WebGL contract materials!)
        "ams_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#0c2d54"), roughness=0.24, emission_strength=em_sign, image=textures["ams_main_sign"], image_emission=True),
        "ams_cafe_sign": make_mat("Mat_PA_Sign", hex_col("#7d1c24"), roughness=0.22, emission_strength=em_sign, image=textures["ams_cafe_sign"], image_emission=True),
        "ams_canal_sign": make_mat("Mat_Neon_Cyan", hex_col("#0055a8"), roughness=0.22, emission_strength=em_sign, image=textures["ams_canal_sign"], image_emission=True),
        "ams_back_sign": make_mat("Mat_Neon_Purple", hex_col("#184a3c"), roughness=0.22, emission_strength=em_sign, image=textures["ams_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#0066b8"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),
    })
    return M


# ---------------------------------------------------------------------------
# Circular UV-Mapped Clock Disc Helper
# ---------------------------------------------------------------------------
def build_round_clock_disc(name, center, radius, face_dir, mat, parent, segments=28):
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


# ---------------------------------------------------------------------------
# Landmark #1: Westerkerk Bell Tower (西教堂钟楼)
# ---------------------------------------------------------------------------
def build_westerkerk_tower(root, M):
    # Centered at (-2.38, 1.18, 0.0), footprint 1.56 x 1.56 -> y_max = 1.96 <= 2.45
    wg = make_empty("Landmark_Westerkerk", location=(-2.38, 1.18, 0.0), parent=root)

    # 1. Dutch Renaissance Church Nave Base & Stepped Sandstone Plinth (z = 0.0 .. 0.78)
    box_obj("WK_Plinth_Step", (0.0, 0.0, 0.07), (1.56, 1.56, 0.14), M["dutch_sandstone"], bevel=0.018, parent=wg)
    box_obj("WK_Base_Brick",  (0.0, 0.0, 0.44), (1.28, 1.28, 0.62), M["dutch_brick"], bevel=0.018, parent=wg)
    # Small flanking nave shoulder wings on -X/+X sides for rich church silhouette
    for sx in (-0.64, 0.64):
        box_obj(f"WK_NaveWing_{sx:.2f}", (sx, 0.06, 0.38), (0.28, 1.02, 0.52), M["dutch_brick_dark"], bevel=0.014, parent=wg)
        box_obj(f"WK_NaveRoof_{sx:.2f}", (sx, 0.06, 0.68), (0.30, 1.06, 0.10), M["dutch_slate"], bevel=0.012, rotation=(0.0, math.radians(-18 if sx < 0 else 18), 0.0), parent=wg)
    box_obj("WK_Base_Cornice", (0.0, 0.0, 0.78), (1.36, 1.36, 0.09), M["dutch_sandstone"], bevel=0.016, parent=wg)

    # Four Classical Renaissance Portals with dark glass fanlights + warm glow
    for tag, loc, dims in (
        ("F", (0.0, -0.645, 0.42), (0.38, 0.04, 0.52)),
        ("B", (0.0,  0.645, 0.42), (0.38, 0.04, 0.52)),
        ("R", ( 0.645, 0.0, 0.42), (0.04, 0.38, 0.52)),
        ("L", (-0.645, 0.0, 0.42), (0.04, 0.38, 0.52)),
    ):
        box_obj(f"WK_PortalFrame_{tag}", loc, dims, M["dutch_sandstone"], bevel=0.008, parent=wg)
        in_d = (0.26, 0.052, 0.40) if tag in ("F", "B") else (0.052, 0.26, 0.40)
        box_obj(f"WK_PortalGlass_{tag}", loc, in_d, M["pa_glass"], bevel=0.004, parent=wg)
        gl_d = (0.20, 0.058, 0.20) if tag in ("F", "B") else (0.058, 0.20, 0.20)
        box_obj(f"WK_PortalWarm_{tag}", (loc[0], loc[1], 0.35), gl_d, M["window_lit_warm"], bevel=0.003, parent=wg)

    # 2. Main Red-Brick Square Shaft with Sandstone Corner Quoins & Pilasters (z = 0.82 .. 2.26)
    sw = 0.96
    box_obj("WK_Shaft_Main", (0.0, 0.0, 1.54), (sw, sw, 1.44), M["dutch_brick"], bevel=0.016, parent=wg)
    # Sandstone corner pilasters + horizontal stringcourse bands
    for cx in (-0.45, 0.45):
        for cy in (-0.45, 0.45):
            box_obj(f"WK_CornerPil_{cx:.2f}_{cy:.2f}", (cx, cy, 1.54), (0.14, 0.14, 1.46), M["dutch_sandstone"], bevel=0.012, parent=wg)
    for bz in (1.28, 1.78, 2.24):
        box_obj(f"WK_Belt_{bz:.2f}", (0.0, 0.0, bz), (sw + 0.10, sw + 0.10, 0.075), M["dutch_sandstone"], bevel=0.014, parent=wg)

    # Tall arched Renaissance mullioned windows on all 4 faces (2 tiers)
    for wz in (1.06, 1.54, 2.00):
        for tag, loc, dims in (
            ("F", (0.0, -sw / 2.0 - 0.010, wz), (0.30, 0.032, 0.34)),
            ("B", (0.0,  sw / 2.0 + 0.010, wz), (0.30, 0.032, 0.34)),
            ("R", ( sw / 2.0 + 0.010, 0.0, wz), (0.032, 0.30, 0.34)),
            ("L", (-sw / 2.0 - 0.010, 0.0, wz), (0.032, 0.30, 0.34)),
        ):
            box_obj(f"WK_WinFrame_{tag}_{wz:.2f}", loc, dims, M["dutch_sandstone"], bevel=0.006, parent=wg)
            in_d = (0.22, 0.042, 0.26) if tag in ("F", "B") else (0.042, 0.22, 0.26)
            wmat = M["window_lit_warm"] if wz > 1.4 else M["pa_glass"]
            box_obj(f"WK_WinPane_{tag}_{wz:.2f}", loc, in_d, wmat, bevel=0.003, parent=wg)
            mul_d = (0.020, 0.048, 0.26) if tag in ("F", "B") else (0.048, 0.020, 0.26)
            box_obj(f"WK_WinMull_{tag}_{wz:.2f}", loc, mul_d, M["dutch_sandstone"], bevel=0.002, parent=wg)

    # 3. Sandstone Clock Gallery Tier with 4 Illuminated Blue-and-Gold Clock Dials (z = 2.28 .. 3.00)
    box_obj("WK_Gallery_Slab", (0.0, 0.0, 2.32), (1.14, 1.14, 0.09), M["dutch_sandstone"], bevel=0.016, parent=wg)
    box_obj("WK_Gallery_Rail", (0.0, 0.0, 2.41), (1.08, 1.08, 0.09), M["dutch_sandstone"], bevel=0.012, parent=wg)
    for cx in (-0.49, 0.49):
        for cy in (-0.49, 0.49):
            cyl_obj(f"WK_Finial_{cx:.2f}_{cy:.2f}", (cx, cy, 2.52), 0.042, 0.16, M["dutch_sandstone"], vertices=8, radius2=0.022, parent=wg)
            sphere_obj(f"WK_FinialBall_{cx:.2f}_{cy:.2f}", (cx, cy, 2.61), 0.032, M["crown_gold"], subdivisions=2, parent=wg)

    cw = 0.80
    box_obj("WK_Clock_Core", (0.0, 0.0, 2.66), (cw, cw, 0.62), M["dutch_sandstone"], bevel=0.016, parent=wg)
    for cx in (-0.38, 0.38):
        for cy in (-0.38, 0.38):
            box_obj(f"WK_ClkCol_{cx:.2f}_{cy:.2f}", (cx, cy, 2.66), (0.11, 0.11, 0.64), M["dutch_sandstone"], bevel=0.010, parent=wg)

    clk_z = 2.67
    clk_r = 0.215
    for face_dir, pos, ring_rot in (
        ("-y", (0.0, -cw / 2.0 - 0.018, clk_z), (math.radians(90), 0.0, 0.0)),
        ("+y", (0.0,  cw / 2.0 + 0.018, clk_z), (math.radians(90), 0.0, 0.0)),
        ("+x", ( cw / 2.0 + 0.018, 0.0, clk_z), (0.0, math.radians(90), 0.0)),
        ("-x", (-cw / 2.0 - 0.018, 0.0, clk_z), (0.0, math.radians(90), 0.0)),
    ):
        cyl_obj(f"WK_ClkRim_{face_dir}", pos, clk_r + 0.030, 0.036, M["crown_gold"], vertices=24, rotation=ring_rot, parent=wg)
        out_off = {"-y": (0, -0.022, 0), "+y": (0, 0.022, 0), "+x": (0.022, 0, 0), "-x": (-0.022, 0, 0)}[face_dir]
        build_round_clock_disc(
            f"WK_ClockDial_{face_dir}",
            (pos[0] + out_off[0], pos[1] + out_off[1], pos[2] + out_off[2]),
            clk_r,
            face_dir,
            M["ams_clock_face"],
            wg,
            segments=28,
        )

    box_obj("WK_Clock_Cornice", (0.0, 0.0, 2.99), (0.94, 0.94, 0.085), M["dutch_sandstone"], bevel=0.016, parent=wg)
    # Subtle night LED gold trim ring around the cornice
    box_obj("WK_LED_GoldRing", (0.0, 0.0, 3.04), (0.88, 0.88, 0.025), M["cbd_led_gold"], bevel=0.005, parent=wg)

    # 4. Iconic Two-Tier Open Lantern Belfry (z = 3.05 .. 4.24)
    # Lower open sandstone belfry with 8 columns & warm glowing bell core
    cyl_obj("WK_Belfry1_Base", (0.0, 0.0, 3.12), 0.42, 0.14, M["dutch_slate"], vertices=8, radius2=0.35, parent=wg)
    cyl_obj("WK_Belfry1_Glow", (0.0, 0.0, 3.42), 0.21, 0.46, M["window_lit_warm"], vertices=12, parent=wg)
    # Hanging gilded church bell silhouette inside
    cyl_obj("WK_Bell", (0.0, 0.0, 3.40), 0.11, 0.18, M["crown_gold"], vertices=14, radius2=0.055, parent=wg)
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        px, py = math.cos(ang) * 0.31, math.sin(ang) * 0.31
        cyl_obj(f"WK_Belfry1_Col_{k}", (px, py, 3.42), 0.036, 0.48, M["dutch_sandstone"], vertices=10, parent=wg)
    cyl_obj("WK_Belfry1_Cap",  (0.0, 0.0, 3.68), 0.38, 0.06, M["dutch_sandstone"], vertices=8, bevel=0.010, parent=wg)
    cyl_obj("WK_Belfry1_Dome", (0.0, 0.0, 3.80), 0.35, 0.20, M["dutch_slate"], vertices=8, radius2=0.22, parent=wg)

    # Upper delicate octagonal lantern tier
    cyl_obj("WK_Belfry2_Glow", (0.0, 0.0, 4.02), 0.13, 0.24, M["window_lit_soft"], vertices=10, parent=wg)
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi
        px, py = math.cos(ang) * 0.20, math.sin(ang) * 0.20
        cyl_obj(f"WK_Belfry2_Col_{k}", (px, py, 4.02), 0.024, 0.26, M["dutch_sandstone"], vertices=8, parent=wg)
    cyl_obj("WK_Belfry2_Cap",  (0.0, 0.0, 4.18), 0.26, 0.055, M["dutch_sandstone"], vertices=8, bevel=0.008, parent=wg)
    cyl_obj("WK_Belfry2_Neck", (0.0, 0.0, 4.26), 0.22, 0.12, M["dutch_slate"], vertices=8, radius2=0.16, parent=wg)

    # 5. UNMISTAKABLE Royal-Blue & Gold Imperial Crown of Maximilian (z = 4.32 .. 5.18)!
    # Gilded circlet band with royal jewels
    cyl_obj("WK_Crown_Band", (0.0, 0.0, 4.38), 0.24, 0.12, M["crown_gold"], vertices=20, radius2=0.28, parent=wg)
    cyl_obj("WK_Crown_RimGlow", (0.0, 0.0, 4.44), 0.285, 0.028, M["cbd_led_gold"], vertices=20, parent=wg)
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi
        jx, jy = math.cos(ang) * 0.265, math.sin(ang) * 0.265
        jmat = M["cbd_led_cyan"] if k % 2 == 0 else M["cbd_led_magenta"]
        sphere_obj(f"WK_Crown_Jewel_{k}", (jx, jy, 4.39), 0.028, jmat, subdivisions=2, parent=wg)
        # Fleur-de-lis gilded crown points around circlet
        cyl_obj(f"WK_Crown_Point_{k}", (jx * 1.03, jy * 1.03, 4.49), 0.024, 0.09, M["crown_gold"], vertices=8, radius2=0.008, parent=wg)

    # Iconic plump Imperial Royal-Blue velvet crown dome!
    sphere_obj("WK_Crown_BlueDome", (0.0, 0.0, 4.62), (0.29, 0.29, 0.25), M["crown_blue"], subdivisions=3, parent=wg)

    # 4 Bold Curved Gold Imperial Arches sweeping over the royal-blue dome to the gilded orb!
    for k in range(4):
        ang = (k / 4.0) * 2.0 * math.pi + math.pi / 4.0
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [
            (ca * 0.26, sa * 0.26, 4.44),
            (ca * 0.32, sa * 0.32, 4.62),
            (ca * 0.25, sa * 0.25, 4.80),
            (ca * 0.12, sa * 0.12, 4.90),
            (0.0, 0.0, 4.92),
        ]
        tube_curve(f"WK_Crown_Arch_{k}", pts, 0.024, M["crown_gold"], parent=wg, bevel_res=3)

    # Gilded Globus Cruciger (Orb + Imperial Cross) at the summit (z = 4.95 .. 5.18)
    sphere_obj("WK_Crown_Orb", (0.0, 0.0, 4.96), 0.068, M["crown_gold"], subdivisions=2, parent=wg)
    box_obj("WK_Crown_CrossV", (0.0, 0.0, 5.10), (0.026, 0.026, 0.18), M["cbd_led_gold"], bevel=0.004, parent=wg)
    box_obj("WK_Crown_CrossH", (0.0, 0.0, 5.12), (0.125, 0.026, 0.026), M["cbd_led_gold"], bevel=0.004, parent=wg)

    return wg


# ---------------------------------------------------------------------------
# Landmark #2: De Gooyer Dutch Windmill (德古耶风车)
# ---------------------------------------------------------------------------
def build_de_gooyer_windmill(root, M):
    # Centered at (0.26, 1.44, 0.0), base 1.46 x 1.40 -> y_max = 2.14 <= 2.45 (strict viaduct clearance!)
    mg = make_empty("Landmark_De_Gooyer_Windmill", location=(0.26, 1.44, 0.0), parent=root)

    # 1. Amsterdam Brick Canal-Edge Wharf & Shimmering Canal Basin (Mat_Bamboo_Glass)
    box_obj("Mill_Wharf_Base", (0.0, 0.0, 0.055), (1.46, 1.40, 0.11), M["dutch_sandstone"], bevel=0.018, parent=mg)
    box_obj("Mill_Canal_Frame", (0.06, -0.06, 0.115), (1.28, 1.22, 0.045), M["dutch_brick_dark"], bevel=0.010, parent=mg)
    box_obj("Mill_Canal_Water", (0.08, -0.08, 0.132), (1.16, 1.10, 0.026), M["bamboo_glass"], bevel=0.004, parent=mg)
    # Charming Amsterdam canal bollards (Amsterdammertjes) in dark brick-iron
    for bi, (bx, by) in enumerate(((-0.62, -0.60), (-0.18, -0.60), (0.26, -0.60), (0.64, -0.60), (0.64, -0.14), (0.64, 0.30))):
        cyl_obj(f"Mill_Bollard_{bi}", (bx, by, 0.19), 0.024, 0.15, M["dutch_brick_dark"], vertices=10, parent=mg)

    # 2. Octagonal Warm Red-Brick Windmill Base (z = 0.10 .. 1.24)
    cyl_obj("Mill_Brick_Plinth", (0.0, 0.0, 0.22), 0.56, 0.24, M["dutch_sandstone"], vertices=8, radius2=0.53, bevel=0.010, parent=mg)
    cyl_obj("Mill_Brick_Base",   (0.0, 0.0, 0.78), 0.52, 0.90, M["dutch_brick"], vertices=8, radius2=0.45, bevel=0.012, parent=mg)
    # Arched timber-and-white windmill doors & warm glowing mullioned windows on front/right/back/left
    for tag, pos, rot_z in (
        ("F", (0.0, -0.45, 0.42), 0.0),
        ("R", (0.45, 0.0, 0.42), 90.0),
        ("B", (0.0, 0.45, 0.42), 0.0),
        ("L", (-0.45, 0.0, 0.42), 90.0),
    ):
        box_obj(f"Mill_DoorF_{tag}", pos, (0.20, 0.05, 0.32), M["mill_white"], bevel=0.006, rotation=(0, 0, math.radians(rot_z)), parent=mg)
        box_obj(f"Mill_DoorG_{tag}", pos, (0.14, 0.06, 0.25), M["window_lit_warm"] if tag in ("F", "R") else M["mill_green_trim"], bevel=0.004, rotation=(0, 0, math.radians(rot_z)), parent=mg)
        # Upper brick-level window
        wpos = (pos[0] * 0.93, pos[1] * 0.93, 0.94)
        box_obj(f"Mill_BWinF_{tag}", wpos, (0.16, 0.05, 0.18), M["mill_white"], bevel=0.005, rotation=(0, 0, math.radians(rot_z)), parent=mg)
        box_obj(f"Mill_BWinG_{tag}", wpos, (0.11, 0.06, 0.13), M["window_lit_soft"], bevel=0.003, rotation=(0, 0, math.radians(rot_z)), parent=mg)

    # 3. Braced Wooden Gallery Balcony (Stelling) encircling the windmill at z = 1.24!
    cyl_obj("Mill_Gallery_Deck", (0.0, 0.0, 1.25), 0.70, 0.055, M["mill_wood_warm"], vertices=8, bevel=0.008, parent=mg)
    # 8 Diagonal timber knee-braces supporting the gallery deck + vertical railing posts + white-accented handrail
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        ca, sa = math.cos(ang), math.sin(ang)
        # Diagonal strut from brick shaft up to gallery rim
        tube_curve(f"Mill_Brace_{k}", [(ca * 0.44, sa * 0.44, 0.88), (ca * 0.66, sa * 0.66, 1.23)], 0.020, M["mill_wood_warm"], parent=mg, bevel_res=2)
        # Railing post
        cyl_obj(f"Mill_RailPost_{k}", (ca * 0.65, sa * 0.65, 1.38), 0.018, 0.22, M["mill_white"], vertices=8, parent=mg)
        # Rail segment to next post
        ang2 = ((k + 1) / 8.0) * 2.0 * math.pi + math.pi / 8.0
        ca2, sa2 = math.cos(ang2), math.sin(ang2)
        tube_curve(f"Mill_RailTop_{k}", [(ca * 0.65, sa * 0.65, 1.48), (ca2 * 0.65, sa2 * 0.65, 1.48)], 0.016, M["mill_white"], parent=mg, bevel_res=2)
        tube_curve(f"Mill_RailMid_{k}", [(ca * 0.65, sa * 0.65, 1.37), (ca2 * 0.65, sa2 * 0.65, 1.37)], 0.012, M["mill_wood_warm"], parent=mg, bevel_res=2)

    # 4. Tapering Octagonal Dark-Timber Smock Body (z = 1.26 .. 2.74)
    cyl_obj("Mill_Smock_Body", (0.0, 0.0, 2.00), 0.44, 1.48, M["mill_timber_dark"], vertices=8, radius2=0.28, bevel=0.010, parent=mg)
    # Crisp Dutch green-and-white trim belt rings & vertical corner ribs
    cyl_obj("Mill_Smock_Collar1", (0.0, 0.0, 1.34), 0.455, 0.055, M["mill_green_trim"], vertices=8, radius2=0.445, parent=mg)
    cyl_obj("Mill_Smock_Collar2", (0.0, 0.0, 2.72), 0.305, 0.065, M["mill_white"], vertices=8, radius2=0.315, parent=mg)
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        ca, sa = math.cos(ang), math.sin(ang)
        tube_curve(f"Mill_Rib_{k}", [(ca * 0.435, sa * 0.435, 1.28), (ca * 0.285, sa * 0.285, 2.72)], 0.014, M["mill_wood_warm"], parent=mg, bevel_res=2)

    # Glowing charming mullioned windows on smock body
    for wz, rad_w in ((1.78, 0.37), (2.32, 0.31)):
        for tag, (wx, wy, rz) in (
            ("F", (0.0, -rad_w, 0.0)),
            ("R", (rad_w, 0.0, 90.0)),
            ("B", (0.0, rad_w, 0.0)),
            ("L", (-rad_w, 0.0, 90.0)),
        ):
            box_obj(f"Mill_SWinF_{tag}_{wz:.2f}", (wx, wy, wz), (0.14, 0.04, 0.16), M["mill_white"], bevel=0.005, rotation=(0, 0, math.radians(rz)), parent=mg)
            box_obj(f"Mill_SWinG_{tag}_{wz:.2f}", (wx, wy, wz), (0.09, 0.05, 0.11), M["window_lit_warm"], bevel=0.003, rotation=(0, 0, math.radians(rz)), parent=mg)

    # 5. Boat-Shaped Rotating Timber Cap + Compact Tailpole (oriented toward hero camera +X,-Y at -45°!)
    cap_g = make_empty("Mill_Cap_Assembly", location=(0.0, 0.0, 2.76), parent=mg)
    cap_g.rotation_euler = (0.0, 0.0, math.radians(-45.0))  # Local +X points toward (+0.707, -0.707) = hero camera!

    # Sculpted curved Dutch boat-cap (layered smooth domes)
    sphere_obj("Mill_Cap_Dome", (0.0, 0.0, 0.18), (0.37, 0.31, 0.25), M["mill_timber_dark"], subdivisions=3, parent=cap_g)
    box_obj("Mill_Cap_Ridge", (-0.02, 0.0, 0.38), (0.44, 0.10, 0.08), M["mill_green_trim"], bevel=0.018, parent=cap_g)
    # Ornate Dutch painted beard-board (baard) under front windshaft
    box_obj("Mill_Beard_Board", (0.31, 0.0, 0.04), (0.05, 0.26, 0.12), M["mill_green_trim"], bevel=0.010, parent=cap_g)
    box_obj("Mill_Beard_Trim",  (0.33, 0.0, 0.04), (0.02, 0.20, 0.06), M["crown_gold"], bevel=0.005, parent=cap_g)

    # Compact rear wooden tailpole (kruipalen) extending cleanly down toward gallery (never exceeding y_max!)
    tube_curve("Mill_Tail_Main", [(-0.26, 0.0, 0.14), (-0.56, 0.0, -1.30)], 0.022, M["mill_white"], parent=cap_g, bevel_res=2)
    tube_curve("Mill_Tail_BrL",  [(-0.18, -0.22, 0.04), (-0.48, -0.14, -1.10)], 0.016, M["mill_white"], parent=cap_g, bevel_res=2)
    tube_curve("Mill_Tail_BrR",  [(-0.18,  0.22, 0.04), (-0.48,  0.14, -1.10)], 0.016, M["mill_white"], parent=cap_g, bevel_res=2)

    # 6. DRAMATIC 4 LATTICE WOODEN WINDMILL SAILS angled cleanly toward hero camera!
    # Hub at local (+0.40, 0.0, 0.14), slight upward tilt (-10° around Y) authentic to Dutch windmills!
    sails_g = make_empty("Mill_Sails_Hub", location=(0.40, 0.0, 0.14), parent=cap_g)
    sails_g.rotation_euler = (0.0, math.radians(-10.0), 0.0)
    # Iron windshaft & nose cone
    cyl_obj("Mill_Shaft", (-0.08, 0.0, 0.0), 0.062, 0.26, M["metal_dark"], vertices=14, rotation=(0, math.radians(90), 0), parent=sails_g)
    sphere_obj("Mill_HubCap", (0.05, 0.0, 0.0), (0.075, 0.068, 0.068), M["crown_gold"], subdivisions=2, parent=sails_g)

    # 4 Sails in classic 45° X-pose (angles 45°, 135°, 225°, 315° in the local Y-Z plane!)
    # Sail length = 0.94 -> min z = 2.90 - 0.94*0.707 = 2.23 (huge clearance above gallery z=1.48 & canal house roof!)
    # Max z = 2.90 + 0.66 = 3.56!
    sail_len = 0.94
    for si in range(4):
        ang = math.radians(45.0 + si * 90.0)
        sg = make_empty(f"Mill_Sail_{si}", location=(0.02, 0.0, 0.0), parent=sails_g)
        sg.rotation_euler = (ang, 0.0, 0.0)
        # Main dark-wood sail stock (roede) along local +Z
        box_obj(f"Sail_Stock_{si}", (0.0, 0.0, sail_len * 0.5), (0.032, 0.036, sail_len), M["mill_timber_dark"], bevel=0.005, parent=sg)
        # Outer white-wood lattice rail (zoomlat) offset on trailing side (+Y)
        box_obj(f"Sail_OuterRail_{si}", (0.0, 0.18, sail_len * 0.58), (0.016, 0.018, sail_len * 0.78), M["mill_white"], bevel=0.003, parent=sg)
        box_obj(f"Sail_MidRail_{si}",   (0.0, 0.09, sail_len * 0.58), (0.014, 0.014, sail_len * 0.78), M["mill_white"], bevel=0.002, parent=sg)
        # Leading wind-board edge (-Y) in Dutch green
        box_obj(f"Sail_LeadBoard_{si}", (0.0, -0.045, sail_len * 0.58), (0.012, 0.052, sail_len * 0.76), M["mill_green_trim"], bevel=0.003, parent=sg)
        # 8 Crisp lattice wooden rungs across each sail
        for ri in range(8):
            rz = 0.22 + ri * 0.098
            box_obj(f"Sail_Rung_{si}_{ri}", (0.0, 0.09, rz), (0.014, 0.19, 0.014), M["mill_white"], bevel=0.002, parent=sg)
        # Warm unfurled Dutch canvas sail cloth neatly laced over the lattice!
        box_obj(f"Sail_Canvas_{si}", (0.010, 0.095, sail_len * 0.60), (0.008, 0.155, sail_len * 0.68), M["mill_sail_cloth"], bevel=0.002, parent=sg)

    return mg


# ---------------------------------------------------------------------------
# Hero Street Building: Jordaan Narrow Gabled Canal Houses & Corner Café
# ---------------------------------------------------------------------------
def build_jordaan_canal_houses(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.16 (3 houses x 0.72), D = 1.04 -> front y = -0.74, back y = +0.30
    # Awnings, tables, bikes & lanterns strictly inside y >= -1.12 (curb at y = -1.18)!
    hg = make_empty("Hero_Jordaan_CanalHouses", location=(-0.34, -0.22, 0.0), parent=root)
    D = 1.04
    H_g = 0.72

    # Three iconic slender Dutch canal townhouses side-by-side!
    houses = [
        # (tag, cx, width, wall_mat, upper_h, gable_style)
        ("L", -0.72, 0.70, M["house_bottle_green"], 0.92, "stepped"),
        ("M",  0.00, 0.72, M["house_brick_red"],    1.04, "bell"),
        ("R",  0.72, 0.70, M["house_ochre"],        0.96, "neck"),
    ]

    for tag, cx, w, wmat, hu, gstyle in houses:
        total_h = H_g + hu
        # Main narrow townhouse volume
        box_obj(f"AMS_House_{tag}", (cx, 0.0, total_h / 2.0), (w, D, total_h), wmat, bevel=0.018, parent=hg)
        # Sandstone ground-floor plinth trim & cornice
        box_obj(f"AMS_Plinth_{tag}",  (cx, 0.0, 0.07), (w + 0.02, D + 0.02, 0.14), M["dutch_sandstone"], bevel=0.010, parent=hg)
        box_obj(f"AMS_Cornice_{tag}", (cx, -D / 2.0 - 0.01, total_h + 0.01), (w + 0.04, 0.09, 0.065), M["white_trim"], bevel=0.010, parent=hg)
        box_obj(f"AMS_BackCorn_{tag}", (cx, D / 2.0 + 0.01, total_h + 0.01), (w + 0.04, 0.08, 0.060), M["white_trim"], bevel=0.010, parent=hg)

        # Pitched slate roof behind the front gable (gives rich 3D depth from every orbit angle!)
        roof_h = 0.44
        for side_s, ang_s in ((-1.0, 32.0), (1.0, -32.0)):
            box_obj(
                f"AMS_RoofSlope_{tag}_{side_s:.0f}",
                (cx + side_s * (w * 0.24), 0.02, total_h + roof_h * 0.44),
                (w * 0.58, D - 0.14, 0.06),
                M["dutch_slate"],
                bevel=0.010,
                rotation=(0.0, math.radians(ang_s), 0.0),
                parent=hg,
            )
        # Brick roof chimney stack
        box_obj(f"AMS_Chimney_{tag}", (cx + (0.16 if tag != "R" else -0.16), 0.18, total_h + 0.46), (0.14, 0.14, 0.34), M["dutch_brick_dark"], bevel=0.010, parent=hg)

        # Iconic Dutch Gable Silhouettes (Front & Back!)
        gy_f = -D / 2.0 + 0.035
        gy_b =  D / 2.0 - 0.035
        for g_sfx, gy in (("F", gy_f), ("B", gy_b)):
            if gstyle == "stepped":
                # Classic Amsterdam Trapgevel (Stepped Gable)
                for si, (gw, gz, gh) in enumerate(((w, total_h + 0.09, 0.16), (w * 0.72, total_h + 0.23, 0.16), (w * 0.44, total_h + 0.37, 0.15), (w * 0.22, total_h + 0.49, 0.11))):
                    box_obj(f"AMS_GableStep_{tag}_{g_sfx}_{si}", (cx, gy, gz), (gw, 0.085, gh), wmat, bevel=0.008, parent=hg)
                    box_obj(f"AMS_GableCap_{tag}_{g_sfx}_{si}",  (cx, gy, gz + gh / 2.0 + 0.01), (gw + 0.035, 0.105, 0.032), M["white_trim"], bevel=0.006, parent=hg)
            elif gstyle == "bell":
                # Classic Amsterdam Klokgevel (Bell Gable)
                box_obj(f"AMS_BellBase_{tag}_{g_sfx}", (cx, gy, total_h + 0.12), (w * 0.90, 0.085, 0.22), wmat, bevel=0.010, parent=hg)
                box_obj(f"AMS_BellMid_{tag}_{g_sfx}",  (cx, gy, total_h + 0.30), (w * 0.56, 0.085, 0.22), wmat, bevel=0.014, parent=hg)
                cyl_obj(f"AMS_BellTop_{tag}_{g_sfx}",  (cx, gy, total_h + 0.43), w * 0.24, 0.090, M["white_trim"], vertices=16, rotation=(math.radians(90), 0, 0), parent=hg)
                for sgn in (-1.0, 1.0):
                    sphere_obj(f"AMS_BellScroll_{tag}_{g_sfx}_{sgn:.0f}", (cx + sgn * w * 0.34, gy, total_h + 0.22), (0.08, 0.06, 0.09), M["white_trim"], subdivisions=2, parent=hg)
            else:
                # Classic Amsterdam Halsgevel (Neck Gable with sandstone volute scrolls)
                box_obj(f"AMS_NeckBase_{tag}_{g_sfx}", (cx, gy, total_h + 0.10), (w * 0.92, 0.085, 0.18), wmat, bevel=0.010, parent=hg)
                box_obj(f"AMS_NeckCol_{tag}_{g_sfx}",  (cx, gy, total_h + 0.30), (w * 0.42, 0.085, 0.30), wmat, bevel=0.010, parent=hg)
                box_obj(f"AMS_NeckPed_{tag}_{g_sfx}",  (cx, gy, total_h + 0.47), (w * 0.50, 0.105, 0.065), M["white_trim"], bevel=0.010, parent=hg)
                for sgn in (-1.0, 1.0):
                    box_obj(f"AMS_NeckScroll_{tag}_{g_sfx}_{sgn:.0f}", (cx + sgn * w * 0.31, gy, total_h + 0.25), (0.14, 0.095, 0.18), M["white_trim"], bevel=0.018, parent=hg)

        # Iconic Amsterdam Hoist Beam & Hook projecting from front gable peak!
        box_obj(f"AMS_HoistBeam_{tag}", (cx, -D / 2.0 - 0.07, total_h + 0.34), (0.036, 0.18, 0.036), M["white_trim"], bevel=0.004, parent=hg)
        cyl_obj(f"AMS_HoistHook_{tag}", (cx, -D / 2.0 - 0.14, total_h + 0.30), 0.010, 0.07, M["metal_dark"], vertices=8, parent=hg)
        # Attic gable window
        box_obj(f"AMS_AtticWinF_{tag}", (cx, -D / 2.0 - 0.008, total_h + 0.16), (0.17, 0.032, 0.20), M["white_trim"], bevel=0.005, parent=hg)
        box_obj(f"AMS_AtticGl_{tag}",   (cx, -D / 2.0 - 0.016, total_h + 0.16), (0.12, 0.020, 0.14), M["window_lit_soft"], bevel=0.003, parent=hg)

        # Crisp White-Framed Multipane Canal-House Windows (2 upper rows x 2 columns on front & back!)
        for row_i, wz in enumerate((H_g + 0.28, H_g + 0.68)):
            if wz + 0.16 > total_h:
                continue
            for col_i, dx in enumerate((-0.17, 0.17)):
                wx = cx + dx
                lit_m = M["window_lit_warm"] if (row_i + col_i) % 2 == 0 else M["window_lit_soft"]
                # Front multipane window
                box_obj(f"AMS_WinF_{tag}_{row_i}_{col_i}",  (wx, -D / 2.0 - 0.008, wz), (0.22, 0.032, 0.29), M["white_trim"], bevel=0.005, parent=hg)
                box_obj(f"AMS_PaneF_{tag}_{row_i}_{col_i}", (wx, -D / 2.0 - 0.018, wz), (0.16, 0.020, 0.23), lit_m, bevel=0.003, parent=hg)
                box_obj(f"AMS_MulFV_{tag}_{row_i}_{col_i}", (wx, -D / 2.0 - 0.024, wz), (0.015, 0.014, 0.23), M["white_trim"], bevel=0.002, parent=hg)
                box_obj(f"AMS_MulFH_{tag}_{row_i}_{col_i}", (wx, -D / 2.0 - 0.024, wz + 0.02), (0.16, 0.014, 0.015), M["white_trim"], bevel=0.002, parent=hg)
                # Back 360° multipane window
                box_obj(f"AMS_WinB_{tag}_{row_i}_{col_i}",  (wx, D / 2.0 + 0.008, wz), (0.21, 0.032, 0.27), M["white_trim"], bevel=0.005, parent=hg)
                box_obj(f"AMS_PaneB_{tag}_{row_i}_{col_i}", (wx, D / 2.0 + 0.018, wz), (0.15, 0.020, 0.21), M["window_lit_soft"], bevel=0.003, parent=hg)

        # Ground-Floor Warm Café Storefront Windows & Stoops
        if tag == "M":
            box_obj("AMS_Cafe_DoorF", (cx, -D / 2.0 - 0.010, 0.36), (0.30, 0.04, 0.56), M["white_trim"], bevel=0.006, parent=hg)
            box_obj("AMS_Cafe_DoorG", (cx, -D / 2.0 - 0.022, 0.38), (0.22, 0.024, 0.44), M["shop_interior"], bevel=0.004, parent=hg)
        else:
            box_obj(f"AMS_ShopF_{tag}", (cx, -D / 2.0 - 0.010, 0.38), (0.50, 0.04, 0.48), M["white_trim"], bevel=0.006, parent=hg)
            box_obj(f"AMS_ShopG_{tag}", (cx, -D / 2.0 - 0.022, 0.38), (0.42, 0.024, 0.40), M["podium_glass"] if tag == "L" else M["shop_interior"], bevel=0.004, parent=hg)

    # Right Side Elevation facing Road B (House R)
    rx = 0.72 + 0.35
    for wz in (H_g + 0.30, H_g + 0.70):
        for dy in (-0.22, 0.22):
            box_obj(f"AMS_SideWin_{wz:.2f}_{dy:.2f}", (rx + 0.008, dy, wz), (0.032, 0.22, 0.28), M["white_trim"], bevel=0.005, parent=hg)
            box_obj(f"AMS_SideGl_{wz:.2f}_{dy:.2f}",  (rx + 0.018, dy, wz), (0.020, 0.16, 0.22), M["window_lit_warm"], bevel=0.003, parent=hg)
    box_obj("AMS_SideShopF", (rx + 0.008, 0.0, 0.38), (0.036, 0.56, 0.46), M["white_trim"], bevel=0.006, parent=hg)
    box_obj("AMS_SideShopG", (rx + 0.018, 0.0, 0.38), (0.022, 0.48, 0.38), M["podium_glass"], bevel=0.004, parent=hg)

    # Back 360° Courtyard Doors, Flower Boxes & AC Units
    box_obj("AMS_BackDoor", (0.0, D / 2.0 + 0.018, 0.34), (0.32, 0.04, 0.58), M["white_trim"], bevel=0.006, parent=hg)
    box_obj("AMS_BackDoorIn", (0.0, D / 2.0 + 0.026, 0.34), (0.24, 0.03, 0.50), M["house_bottle_green"], bevel=0.004, parent=hg)
    for ax in (-0.72, 0.72):
        box_obj(f"AMS_BackPlanter_{ax:.2f}", (ax, D / 2.0 + 0.09, 0.10), (0.44, 0.14, 0.14), M["dutch_brick_dark"], bevel=0.010, parent=hg)
        for ti, dx in enumerate((-0.14, 0.0, 0.14)):
            sphere_obj(f"AMS_BackTulip_{ax:.2f}_{ti}", (ax + dx, D / 2.0 + 0.09, 0.21), 0.048, M["tulip_red"] if ti % 2 == 0 else M["tulip_yellow"], subdivisions=2, parent=hg)

    # Crisp GVB-Blue & White Striped Corner Café Awning (outer edge y_local = -0.72 -> y_world = -0.94 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["gvb_blue"] if si % 2 == 0 else M["white_trim"]
        box_obj(f"AMS_Awning_{si}", (sx, -D / 2.0 - 0.10, H_g - 0.04), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Iconic Mini Amsterdam Bicycle Rack & 2 Stylized Dutch Bicycles tucked by the left house door (y_world = -0.88)!
    by_bike = -D / 2.0 - 0.14  # y_local = -0.66 -> y_world = -0.88
    box_obj("AMS_BikeRack_Base", (-0.68, by_bike, 0.015), (0.42, 0.14, 0.024), M["metal_dark"], bevel=0.004, parent=hg)
    for bi, (bx, bmat) in enumerate(((-0.78, M["dutch_orange"]), (-0.56, M["gvb_blue"]))):
        bg_b = make_empty(f"AMS_DutchBike_{bi}", location=(bx, by_bike, 0.0), parent=hg)
        bg_b.rotation_euler = (0.0, 0.0, math.radians(12.0 if bi == 0 else -10.0))
        # Front & rear wheels
        for wx in (-0.085, 0.085):
            cyl_obj(f"Bike_Wheel_{bi}_{wx:.2f}", (wx, 0.0, 0.078), 0.072, 0.022, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=bg_b)
            cyl_obj(f"Bike_Hub_{bi}_{wx:.2f}",   (wx, 0.0, 0.078), 0.044, 0.026, M["metal_light"], vertices=12, rotation=(math.radians(90), 0, 0), parent=bg_b)
        # Classic Dutch omafiets step-through frame & handlebars
        tube_curve(f"Bike_Frame_{bi}", [(-0.085, 0.0, 0.08), (0.0, 0.0, 0.15), (0.075, 0.0, 0.16), (0.085, 0.0, 0.08)], 0.012, bmat, parent=bg_b, bevel_res=2)
        tube_curve(f"Bike_Handle_{bi}", [(0.068, 0.0, 0.16), (0.055, 0.0, 0.21), (0.055, -0.055, 0.215)], 0.009, M["metal_light"], parent=bg_b, bevel_res=2)
        tube_curve(f"Bike_HandleR_{bi}", [(0.055, 0.0, 0.21), (0.055, 0.055, 0.215)], 0.009, M["metal_light"], parent=bg_b, bevel_res=2)
        box_obj(f"Bike_Seat_{bi}", (-0.02, 0.0, 0.18), (0.048, 0.030, 0.018), M["wood_dark"], bevel=0.005, parent=bg_b)

    # Cozy Sidewalk Canal Café Bistro Tables on right side (y_world = -0.88, clear of Ped_2 & curb!)
    for idx, tx in enumerate((0.24, 0.72)):
        ty = -D / 2.0 - 0.14  # y_world = -0.88
        cyl_obj(f"AMS_TableTop_{idx}", (tx, ty, 0.195), 0.095, 0.022, M["white_trim"], vertices=16, parent=hg)
        cyl_obj(f"AMS_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["metal_dark"], vertices=10, parent=hg)
        cyl_obj(f"AMS_Coffee_{idx}",   (tx - 0.025, ty, 0.228), 0.020, 0.042, M["gvb_blue"], vertices=10, parent=hg)
        cyl_obj(f"AMS_Wafel_{idx}",    (tx + 0.032, ty, 0.214), 0.028, 0.014, M["house_ochre"], vertices=12, parent=hg)
        for dx in (-0.125, 0.125):
            cyl_obj(f"AMS_Chair_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.036, 0.11, M["dutch_orange"] if dx < 0 else M["gvb_blue"], vertices=12, parent=hg)

    # Crisp Signboards (ALL via sign_box!)
    sign_box("Sign_AMS_Main",  (0.0, -D / 2.0 - 0.055, H_g + 0.13), (1.22, 0.065, 0.27), M["ams_main_sign"], M["crown_gold"], face_axis="y", parent=hg)
    sign_box("Sign_AMS_Cafe",  (rx + 0.045, 0.0, H_g + 0.06),       (0.065, 0.62, 0.25), M["ams_cafe_sign"], M["crown_gold"], face_axis="x", parent=hg)
    sign_box("Sign_AMS_Canal", (-1.07 - 0.24, -D / 2.0 + 0.04, H_g + 0.44), (0.48, 0.065, 0.24), M["ams_canal_sign"], M["metal_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.38, H_g + 0.50):
        box_obj(f"Sign_Canal_Brk_{bz:.2f}", (-1.07 - 0.02, -D / 2.0 + 0.04, bz), (0.10, 0.024, 0.024), M["metal_dark"], bevel=0.004, parent=hg)
    sign_box("Sign_AMS_Back", (0.0, D / 2.0 + 0.055, H_g + 0.08), (0.72, 0.065, 0.24), M["ams_back_sign"], M["white_trim"], face_axis="y", parent=hg)

    # 4 Vintage Canal-Side Swaying Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.06), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.064, 0.064, 0.082), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.038, 0.022, M["metal_dark"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.022, M["metal_dark"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Amsterdam Street Features: GVB Right-Side Shelter, Metro 'M', Elm Trees & Tulips
# ---------------------------------------------------------------------------
def build_amsterdam_street_features(root, M):
    fg = make_empty("Amsterdam_Street_Features", parent=root)

    # 1. Sleek Glass-and-Blue GVB Bus/Tram Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    shg = make_empty("AMS_GVB_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["gvb_blue"], vertices=12, parent=shg)
    box_obj("Shelter_Canopy",   (0.0, -0.01, 0.89), (1.42, 0.60, 0.052), M["white_trim"], bevel=0.016, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_BlueBand", (0.0,  0.26, 0.88), (1.42, 0.06, 0.072), M["gvb_blue"], bevel=0.010, parent=shg)
    box_obj("Shelter_GlassSide", (-0.64, 0.0, 0.46), (0.024, 0.44, 0.72), M["pa_glass"], bevel=0.004, parent=shg)
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["gvb_blue"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["mill_wood_warm"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["gvb_blue"], bevel=0.005, parent=shg)

    # 2. Amsterdam Metro Blue 'M' Totem at (-2.12, -0.94)
    mg = make_empty("AMS_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["gvb_blue"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["white_trim"], face_axis="y", parent=mg)

    # 3. Dutch Snack/Drink Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["white_trim"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["gvb_blue"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Dutch Elm Trees + Vibrant Red & Yellow Tulip Flower Planter Accents!
    canopy_mats = [M["foliage_green"], M["foliage_light"]]
    build_tree_generic("Tree_Elm_Boulevard",  (-2.55, -3.35, 0.0), 0.96, M["tree_bark"], canopy_mats, M, fg, seed=3101, style="round")
    build_tree_generic("Tree_Elm_BackPlaza",  (-3.36, -0.18, 0.0), 0.92, M["tree_bark"], canopy_mats, M, fg, seed=3102, style="round")
    build_tree_generic("Tree_Elm_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], canopy_mats, M, fg, seed=3103, style="round")

    # Vibrant Dutch Tulip Beds flanking the boulevard & right plaza
    for p_idx, (px, py) in enumerate(((-2.55, -3.35), (-3.36, -0.18), (3.44, -3.32))):
        for ti, (dx, dy, tmat) in enumerate((
            (-0.18, -0.16, M["tulip_red"]),
            ( 0.18, -0.16, M["tulip_yellow"]),
            (-0.18,  0.16, M["tulip_orange"]),
            ( 0.18,  0.16, M["tulip_red"]),
        )):
            sphere_obj(f"AMS_Tulip_{p_idx}_{ti}", (px + dx, py + dy, 0.115), (0.044, 0.044, 0.056), tmat, subdivisions=2, parent=fg)

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_amsterdam_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_amsterdam_textures()
    M = create_amsterdam_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=310, bush_accent_mat=M["tulip_red"])
    build_westerkerk_tower(root, M)
    build_de_gooyer_windmill(root, M)
    build_jordaan_canal_houses(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["gvb_blue"],
        portal_accent_mat=M["gvb_blue"],
        flower_mats=[M["tulip_red"], M["tulip_yellow"], M["tulip_orange"]],
        seed=311,
    )
    build_amsterdam_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["house_bottle_green"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Amsterdam Vehicles:
    #   - Dark-Navy Dutch Taxi (Anim_Car_Taxi)
    #   - Bright Orange-and-White Dutch Bakery/Flower Delivery Van (Anim_Car_KeiVan)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_navy"],    M["car_white"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["dutch_orange"], M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.00, 5.75), loc2=(1.65, 2.50, 4.45))

    setup_studio_and_export(
        root,
        city_slug="amsterdam",
        opts=opts,
        sky_top="#72b0e8",
        sky_mid="#cce4f7",
        sky_bot="#f2ede4",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_amsterdam_diorama()
