"""Haikou (海口) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Haikou Century Bridge Diamond Cable-Stayed Pylon (海口世纪大桥斜拉主塔) — soaring sleek white
                diamond-frame twin-leg bridge tower (z = 0..5.46) spanning a sparkling turquoise Qiongzhou Strait
                water channel with fan-array stay cables & glowing cyan/gold night uplighting
  - Back-Right: Haikou Historic Red-Brick Bell Tower (海口钟楼) — 1929 Nanyang-Gothic terracotta-red brick 5-story
                square clock tower (z ≈ 3.44, y_max <= 2.45) with crisp white arched trim, 4 glowing round ivory
                10:10 clock dials, louvered belfry & green-bronze pinnacle
  - Front-Ctr:  Qilou Old Street Hainan "Laoba Tea" & Coconut Chicken Arcade (骑楼老街老爸茶椰子鸡) — whitewashed
                Nanyang-baroque arched Haikou Qilou with scalloped roof parapet, pastel turquoise/coral shuttered
                windows, open-air tea tables & fresh green coconut stand (y >= -1.12), crisp Chinese signs
                (老爸茶 / 骑楼老街 / 椰子鸡 / 椰城海口 / 博爱南), 360° back courtyard & 4 warm crimson lanterns
  - Elevated:   Hainan Ring High-Speed Rail crisp ocean-blue & white elevated train + tropical hibiscus planters
  - Street:     Tropical-blue '椰城' metro totem, whitewashed Nanyang-arch shelter on LEFT (-2.25, -3.25),
                towering curving Hainan Coconut Palm trees (*_Frond_* wind-sway ready with tiny green coconuts!),
                bright turquoise-and-yellow Haikou EV taxi & sunny coconut-green tropical mini-bus

Outputs:
  models/haikou.blend, models/haikou.glb, models/haikou_preview.png
"""

from pathlib import Path
import math
import random
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Vector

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
# Procedural Textures, Crisp Round 10:10 Clock Face & CoreText Haikou Signage
# ---------------------------------------------------------------------------
def make_haikou_clock_face_image(name="Tex_Haikou_Clock_Face"):
    """Crisp 1929 Nanyang-Gothic Haikou Bell Tower illuminated ivory clock dial with 10:10 hands."""
    w, h = 256, 256
    img = np.zeros((h, w, 4), dtype=np.float32)
    img[..., :3] = (0.18, 0.16, 0.14)
    img[..., 3] = 1.0
    draw_circle(img, 0.50, 0.50, 0.49, (0.24, 0.54, 0.46))
    draw_circle(img, 0.50, 0.50, 0.44, (0.99, 0.98, 0.92))
    draw_circle(img, 0.50, 0.50, 0.40, (0.92, 0.90, 0.84))
    draw_circle(img, 0.50, 0.50, 0.38, (0.99, 0.98, 0.94))

    dark = (0.12, 0.14, 0.20)
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        cx = 0.50 + math.cos(ang) * 0.32
        cy = 0.50 + math.sin(ang) * 0.32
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
    draw_seg(0.50, 0.50, 0.50 + 0.25, 0.50 + 0.14, 0.017, dark)
    draw_circle(img, 0.50, 0.50, 0.044, (0.76, 0.56, 0.20))
    return numpy_to_blender_image(name, img)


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


def generate_haikou_textures():
    textures = generate_common_textures(seed=898, sidewalk_tint=(0.83, 0.82, 0.78))
    textures["hk_bell_clock"] = make_haikou_clock_face_image("Tex_Haikou_Clock_Face")

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 老爸茶
    textures["hai_main_sign"] = make_cjk_sign_image(
        "Tex_HAI_Main_Sign",
        "老爸茶",
        bg_hex="#0e6874",
        fg_hex="#ffe88c",
        border_hex="#f0bd42",
        width=480,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Vertical Sign (Mat_PA_Sign): 骑楼老街
    textures["hai_vert_sign"] = make_cjk_sign_image(
        "Tex_HAI_Vert_Sign",
        "骑楼老街",
        bg_hex="#b63e2c",
        fg_hex="#fff0c8",
        border_hex="#f2be52",
        width=192,
        height=512,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Corner Sign (Mat_Neon_Cyan): 椰子鸡
    textures["hai_cyan_sign"] = make_cjk_sign_image(
        "Tex_HAI_Cyan_Sign",
        "椰子鸡",
        bg_hex="#0d3258",
        fg_hex="#72f5ff",
        border_hex="#3ce0ff",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 椰城海口
    textures["hai_side_sign"] = make_cjk_sign_image(
        "Tex_HAI_Side_Sign",
        "椰城海口",
        bg_hex="#c22e58",
        fg_hex="#fff4d8",
        border_hex="#ff86a8",
        width=480,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 博爱南
    textures["hai_back_sign"] = make_cjk_sign_image(
        "Tex_HAI_Back_Sign",
        "博爱南",
        bg_hex="#28346e",
        fg_hex="#fff0c2",
        border_hex="#76b8ff",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Tropical-Blue Metro Totem (Mat_Metro_Logo): 椰城
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_HAI_Metro",
        "椰城",
        bg_hex="#1288cc",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_haikou_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#cf9254", soil_dark_hex="#5d483e", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.16

    M.update({
        # Qiongzhou Strait & Century Bridge
        "hai_strait_water": make_mat("Mat_HAI_Strait_Water", hex_col("#1ca6b8"), roughness=0.10, metallic=0.08, specular=0.86, coat=0.68),
        "hai_bridge_white": make_mat("Mat_HAI_Bridge_White", hex_col("#f5f7fa"), roughness=0.34, specular=0.36),
        "hai_cable_steel": make_mat("Mat_HAI_Cable_Steel", hex_col("#dce3ec"), roughness=0.26, metallic=0.64),
        "hai_deck_asphalt": make_mat("Mat_HAI_Deck_Asphalt", hex_col("#4b5564"), roughness=0.72),

        # Haikou Historic Red-Brick Bell Tower (1929 Nanyang-Gothic)
        "hai_red_brick": make_mat("Mat_HAI_Red_Brick", hex_col("#b54534"), roughness=0.72, specular=0.18),
        "hai_white_trim": make_mat("Mat_HAI_White_Trim", hex_col("#f6f2e8"), roughness=0.58, specular=0.20),
        "hai_bronze_green": make_mat("Mat_HAI_Bronze_Green", hex_col("#358f74"), roughness=0.38, metallic=0.38, specular=0.48),
        "hai_bell_bronze": make_mat("Mat_HAI_Bell_Bronze", hex_col("#9c7834"), roughness=0.34, metallic=0.68),
        "hai_clock_face": make_mat(
            "Mat_HAI_Clock_Face",
            hex_col("#faf6e8"),
            roughness=0.22,
            emission_strength=1.9 if night_mode else 0.16,
            image=textures["hk_bell_clock"],
            image_emission=True,
        ),

        # Qilou Old Street Nanyang-Baroque Palette
        "hai_qilou_cream": make_mat("Mat_HAI_Qilou_Cream", hex_col("#efe3cc"), roughness=0.60),
        "hai_shutter_teal": make_mat("Mat_HAI_Shutter_Teal", hex_col("#3aa6a8"), roughness=0.52),
        "hai_shutter_coral": make_mat("Mat_HAI_Shutter_Coral", hex_col("#e07668"), roughness=0.54),
        "hai_terracotta_tile": make_mat("Mat_HAI_Terracotta", hex_col("#c25236"), roughness=0.62),
        "hai_coconut_green": make_mat("Mat_HAI_Coconut_Green", hex_col("#54b842"), roughness=0.42, coat=0.22),
        "hai_gold_trim": make_mat("Mat_HAI_Gold_Trim", hex_col("#e6b23c"), roughness=0.36, metallic=0.46),

        # Signage (WebGL emissive contract)
        "hai_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#0e6874"), roughness=0.24, emission_strength=em_sign, image=textures["hai_main_sign"], image_emission=True),
        "hai_vert_sign": make_mat("Mat_PA_Sign", hex_col("#b63e2c"), roughness=0.24, emission_strength=em_sign * 1.05, image=textures["hai_vert_sign"], image_emission=True),
        "hai_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#0d3258"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["hai_cyan_sign"], image_emission=True),
        "hai_side_sign": make_mat("Mat_Neon_Pink", hex_col("#c22e58"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["hai_side_sign"], image_emission=True),
        "hai_back_sign": make_mat("Mat_Neon_Purple", hex_col("#28346e"), roughness=0.24, emission_strength=em_sign, image=textures["hai_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#1288cc"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Haikou Transit & Tropical Vehicles
        "hai_rail_blue": make_mat("Mat_HAI_Rail_Blue", hex_col("#1284c8"), roughness=0.24, metallic=0.16, coat=0.48),
        "hai_taxi_turq": make_mat("Mat_HAI_Taxi_Turq", hex_col("#18b2b8"), roughness=0.22, coat=0.56),
        "hai_taxi_yellow": make_mat("Mat_HAI_Taxi_Yellow", hex_col("#f5cc2e"), roughness=0.24, coat=0.52),
        "hai_bus_green": make_mat("Mat_HAI_Bus_Green", hex_col("#36a84c"), roughness=0.24, coat=0.48),
        "hai_bus_cream": make_mat("Mat_HAI_Bus_Cream", hex_col("#f6f2df"), roughness=0.28, coat=0.42),

        # Hainan Coconut Palms & Tropical Bougainvillea/Hibiscus
        "palm_trunk": make_mat("Mat_HAI_Palm_Trunk", hex_col("#9c8266"), roughness=0.84, specular=0.12),
        "palm_frond": make_mat("Mat_HAI_Palm_Frond", hex_col("#2a8c3a"), roughness=0.56, specular=0.22),
        "palm_frond_hi": make_mat("Mat_HAI_Palm_FrondHi", hex_col("#4eb646"), roughness=0.54, specular=0.22),
        "hibiscus_coral": make_mat("Mat_HAI_Hibiscus_Coral", hex_col("#f04c5c"), roughness=0.46),
        "hibiscus_yellow": make_mat("Mat_HAI_Hibiscus_Yellow", hex_col("#f7c434"), roughness=0.46),
        "bougainvillea_mag": make_mat("Mat_HAI_Boug_Mag", hex_col("#de3686"), roughness=0.46),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Haikou Century Bridge Diamond Cable-Stayed Pylon (海口世纪大桥)
# ---------------------------------------------------------------------------
def build_century_bridge_pylon(root, M):
    # Centered at (-2.48, 0.90, 0.0), footprint 1.84 x 1.72 -> y_max = 1.76 <= 2.45!
    # Rotated -20° around Z so the hero camera (+14.4, -14.4) sees BOTH an unmistakably wide-open
    # sculptural white diamond-frame twin-leg portal (88% broadside!) AND the sweeping fan of stay cables
    # over the sparkling turquoise Qiongzhou Strait water channel!
    bg = make_empty("Landmark_Century_Bridge", location=(-2.48, 0.90, 0.0), parent=root)

    # 1. Sparkling Turquoise Qiongzhou Strait Water Channel & Coastal Quay Framing
    box_obj("CB_Quay_Frame", (0.0, 0.0, 0.055), (1.84, 1.72, 0.11), M["hai_white_trim"], bevel=0.018, parent=bg)
    box_obj("CB_Strait_Water", (0.0, 0.0, 0.110), (1.68, 1.56, 0.028), M["hai_strait_water"], bevel=0.004, parent=bg)
    # Subtle coastal wave-foam shimmer lines
    for wi, (wx, wy, wl) in enumerate(((-0.48, -0.48, 0.40), (0.36, -0.54, 0.34), (-0.34, 0.50, 0.34), (0.42, 0.44, 0.30))):
        box_obj(f"CB_Wave_{wi}", (wx, wy, 0.126), (wl, 0.024, 0.006), M["hai_white_trim"], bevel=0.002, parent=bg)

    # Rotate bridge assembly -20° around Z so BOTH the wide open diamond portal and fan cables shine from hero iso!
    bridge_sub = make_empty("CB_Bridge_Assembly", location=(0.0, 0.0, 0.0), parent=bg)
    bridge_sub.rotation_euler = (0.0, 0.0, math.radians(-20.0))

    # 2. Submerged Concrete Caisson Pier & Elevated Cable-Stayed Road Deck (spanning along X, len = 1.76)
    box_obj("CB_Caisson",     (0.0, 0.0, 0.20), (0.58, 1.32, 0.22), M["viaduct_concrete"], bevel=0.026, parent=bridge_sub)
    box_obj("CB_Caisson_Cap", (0.0, 0.0, 0.32), (0.54, 1.26, 0.06), M["hai_bridge_white"], bevel=0.014, parent=bridge_sub)
    # End bridge abutment piers at ±0.78
    for sx in (-0.78, 0.78):
        cyl_obj(f"CB_EndPierL_{sx:.2f}", (sx, -0.22, 0.42), 0.055, 0.62, M["hai_bridge_white"], vertices=12, parent=bridge_sub)
        cyl_obj(f"CB_EndPierR_{sx:.2f}", (sx,  0.22, 0.42), 0.055, 0.62, M["hai_bridge_white"], vertices=12, parent=bridge_sub)

    deck_z = 0.76
    deck_l = 1.76
    deck_w = 0.70
    box_obj("CB_Deck_Girder",  (0.0, 0.0, deck_z), (deck_l, deck_w, 0.11), M["hai_bridge_white"], bevel=0.018, parent=bridge_sub)
    box_obj("CB_Deck_Asphalt", (0.0, 0.0, deck_z + 0.058), (deck_l - 0.04, deck_w - 0.14, 0.022), M["hai_deck_asphalt"], bevel=0.004, parent=bridge_sub)
    for di in range(5):
        box_obj(f"CB_DeckDash_{di}", (-0.64 + di * 0.32, 0.0, deck_z + 0.072), (0.14, 0.024, 0.006), M["road_paint"], bevel=0.002, parent=bridge_sub)
    # Blue-tinted glass windbreak railings along bridge deck (assigns Mat_PA_Glass!)
    for sy in (-deck_w * 0.46, deck_w * 0.46):
        box_obj(f"CB_DeckGlass_{sy:.2f}", (0.0, sy, deck_z + 0.105), (deck_l - 0.04, 0.022, 0.085), M["pa_glass"], bevel=0.004, parent=bridge_sub)
        box_obj(f"CB_DeckLED_{sy:.2f}",   (0.0, sy * 1.06, deck_z - 0.01), (deck_l - 0.02, 0.022, 0.026), M["cbd_led_cyan"], bevel=0.004, parent=bridge_sub)

    # 3. Soaring Sleek White Diamond-Frame Twin-Leg Pylon (z = 0.28 .. 5.46)!
    # Bold sculptural diamond flare: base y=±0.46 -> wide diamond waist y=±0.66 at z=1.65 -> converging sleekly to apex!
    for side_sign, stag in ((-1.0, "L"), (1.0, "R")):
        leg_pts = [
            (0.0, side_sign * 0.46, 0.28),
            (0.0, side_sign * 0.66, 1.65),
            (0.0, side_sign * 0.44, 3.10),
            (0.0, side_sign * 0.18, 4.50),
            (0.0, side_sign * 0.07, 5.18),
        ]
        tube_curve(f"CB_PylonLeg_{stag}", leg_pts, 0.092, M["hai_bridge_white"], parent=bridge_sub, bevel_res=4, radii=[1.15, 1.06, 0.94, 0.80, 0.65])
        # Glowing cyan/gold vertical architectural uplight rib tracing the front & back edges of each diamond leg!
        led_pts = [
            (0.094, side_sign * 0.48, 0.92),
            (0.094, side_sign * 0.58, 1.65),
            (0.084, side_sign * 0.38, 3.10),
            (0.070, side_sign * 0.15, 4.50),
            (0.056, side_sign * 0.06, 5.12),
        ]
        tube_curve(f"CB_PylonLED_{stag}", led_pts, 0.020, M["cbd_led_cyan"] if side_sign < 0 else M["cbd_led_gold"], parent=bridge_sub, bevel_res=3)
        led_pts_b = [(-p[0], p[1], p[2]) for p in led_pts]
        tube_curve(f"CB_PylonLEDB_{stag}", led_pts_b, 0.020, M["cbd_led_gold"] if side_sign < 0 else M["cbd_led_cyan"], parent=bridge_sub, bevel_res=3)

    # Three iconic structural diamond crossbeams + sculptural summit cap & spire beacon (z_top = 5.46!)
    box_obj("CB_CrossBeam_Low",  (0.0, 0.0, 0.62), (0.18, 1.04, 0.13), M["hai_bridge_white"], bevel=0.018, parent=bridge_sub)
    box_obj("CB_CrossBeam_Mid",  (0.0, 0.0, 2.38), (0.17, 1.08, 0.13), M["hai_bridge_white"], bevel=0.018, parent=bridge_sub)
    box_obj("CB_CrossBeam_High", (0.0, 0.0, 3.85), (0.15, 0.58, 0.12), M["hai_bridge_white"], bevel=0.016, parent=bridge_sub)
    box_obj("CB_Crown_Collar",   (0.0, 0.0, 5.12), (0.19, 0.26, 0.20), M["hai_bridge_white"], bevel=0.020, parent=bridge_sub)
    box_obj("CB_Crown_GlowRing", (0.0, 0.0, 5.18), (0.205, 0.275, 0.055), M["cbd_led_magenta"], bevel=0.008, parent=bridge_sub)
    cyl_obj("CB_Crown_Spire",    (0.0, 0.0, 5.34), 0.028, 0.22, M["cbd_led_gold"], vertices=10, radius2=0.008, parent=bridge_sub)
    sphere_obj("CB_Crown_Beacon", (0.0, 0.0, 5.46), 0.034, M["bamboo_crown"], subdivisions=2, parent=bridge_sub)

    # 4. Sleek Fan-Array Stay Cables fanning symmetrically from upper diamond tower down to BOTH deck sides!
    n_cables = 7
    for ci in range(n_cables):
        frac = ci / float(n_cables - 1)  # 0 (inner) -> 1 (outer)
        anchor_z = 2.80 + frac * 2.00
        # Interpolate leg Y at anchor_z along upper diamond segment
        t_y = (anchor_z - 3.10) / (4.50 - 3.10)
        anchor_y = max(0.11, 0.44 + t_y * (0.18 - 0.44))
        deck_x = 0.22 + frac * 0.62
        deck_y = deck_w * 0.44
        for side_x, xtag in ((-1.0, "W"), (1.0, "E")):
            for side_y, ytag in ((-1.0, "L"), (1.0, "R")):
                p0 = (side_x * 0.04, side_y * anchor_y, anchor_z)
                p1 = (side_x * deck_x, side_y * deck_y, deck_z + 0.06)
                tube_curve(f"CB_Cable_{ci}_{xtag}_{ytag}", [p0, p1], 0.0095, M["hai_cable_steel"], parent=bridge_sub, bevel_res=2)

    return bg


# ---------------------------------------------------------------------------
# Landmark #2: Haikou Historic Red-Brick Bell Tower (海口钟楼 — 1929 Nanyang-Gothic)
# ---------------------------------------------------------------------------
def build_haikou_bell_tower(root, M):
    # Centered at (0.26, 1.50, 0.0), footprint 1.44 x 1.40 -> y_max = 2.20 <= 2.45!
    tg = make_empty("Landmark_Haikou_Bell_Tower", location=(0.26, 1.50, 0.0), parent=root)

    # 1. Stepped Coastal Coral-Stone Plaza & White Nanyang Base Plinth (z = 0..0.52)
    box_obj("HKB_Plaza_Base", (0.0, 0.0, 0.055), (1.44, 1.40, 0.11), M["hai_qilou_cream"], bevel=0.018, parent=tg)
    box_obj("HKB_Plaza_Step", (0.0, 0.0, 0.145), (1.12, 1.12, 0.09), M["hai_white_trim"], bevel=0.014, parent=tg)
    # 4 corner ornamental tropical planter bowls on plaza corners
    for cx in (-0.56, 0.56):
        for cy in (-0.54, 0.54):
            cyl_obj(f"HKB_Pot_{cx:.2f}_{cy:.2f}", (cx, cy, 0.16), 0.068, 0.11, M["hai_white_trim"], vertices=12, radius2=0.082, parent=tg)
            sphere_obj(f"HKB_Shrub_{cx:.2f}_{cy:.2f}", (cx, cy, 0.25), (0.088, 0.088, 0.072), M["palm_frond_hi"], subdivisions=2, parent=tg)

    # Whitewashed Nanyang arched base pedestal (z = 0.19..0.64)
    box_obj("HKB_Plinth",      (0.0, 0.0, 0.40), (0.86, 0.86, 0.44), M["hai_white_trim"], bevel=0.016, parent=tg)
    box_obj("HKB_Plinth_Cap",  (0.0, 0.0, 0.64), (0.94, 0.94, 0.075), M["hai_white_trim"], bevel=0.014, parent=tg)
    for tag, loc, dims in (
        ("F", (0.0, -0.435, 0.38), (0.28, 0.032, 0.32)),
        ("B", (0.0,  0.435, 0.38), (0.28, 0.032, 0.32)),
        ("R", ( 0.435, 0.0, 0.38), (0.032, 0.28, 0.32)),
        ("L", (-0.435, 0.0, 0.38), (0.032, 0.28, 0.32)),
    ):
        box_obj(f"HKB_ArchPortal_{tag}", loc, dims, M["hai_red_brick"], bevel=0.008, parent=tg)
        in_d = (dims[0] * 0.72, dims[1] + 0.01, dims[2] * 0.76) if tag in ("F", "B") else (dims[0] + 0.01, dims[1] * 0.72, dims[2] * 0.76)
        box_obj(f"HKB_ArchGlow_{tag}", loc, in_d, M["window_lit_warm"], bevel=0.004, parent=tg)

    # 2. 1929 Nanyang-Gothic Terracotta Red-Brick 5-Story Shaft with Crisp White Trim (z = 0.66..2.34)
    sw = 0.72
    box_obj("HKB_Brick_Shaft", (0.0, 0.0, 1.50), (sw, sw, 1.68), M["hai_red_brick"], bevel=0.016, parent=tg)
    # Four crisp white vertical corner pilasters up the full red-brick shaft
    for cx in (-sw * 0.47, sw * 0.47):
        for cy in (-sw * 0.47, sw * 0.47):
            box_obj(f"HKB_Pilaster_{cx:.2f}_{cy:.2f}", (cx, cy, 1.50), (0.095, 0.095, 1.68), M["hai_white_trim"], bevel=0.010, parent=tg)
    # Horizontal white story cornice belts delineating the 5 Nanyang stories!
    for bi, bz in enumerate((1.06, 1.48, 1.90, 2.32)):
        box_obj(f"HKB_Belt_{bi}", (0.0, 0.0, bz), (sw + 0.09, sw + 0.09, 0.062), M["hai_white_trim"], bevel=0.012, parent=tg)

    # White-trimmed Gothic arched windows across stories 2, 3 & 4 on all 4 facades (includes Mat_Bamboo_Glass!)
    for si, wz in enumerate((0.86, 1.27, 1.69, 2.11)):
        for tag, loc, dims in (
            ("F", (0.0, -sw / 2.0 - 0.008, wz), (0.20, 0.030, 0.25)),
            ("B", (0.0,  sw / 2.0 + 0.008, wz), (0.20, 0.030, 0.25)),
            ("R", ( sw / 2.0 + 0.008, 0.0, wz), (0.030, 0.20, 0.25)),
            ("L", (-sw / 2.0 - 0.008, 0.0, wz), (0.030, 0.20, 0.25)),
        ):
            box_obj(f"HKB_WinTrim_{si}_{tag}", loc, dims, M["hai_white_trim"], bevel=0.006, parent=tg)
            in_d = (0.13, 0.038, 0.18) if tag in ("F", "B") else (0.038, 0.13, 0.18)
            wmat = M["bamboo_glass"] if (si == 2 and tag in ("F", "R")) else (M["window_lit_warm"] if si % 2 == 0 else M["window_lit_soft"])
            box_obj(f"HKB_WinGlow_{si}_{tag}", loc, in_d, wmat, bevel=0.004, parent=tg)

    # 3. 5th-Story Clock Chamber with 4 Glowing Round 10:10 Ivory Clock Dials (z = 2.34..2.94)
    cw = 0.70
    box_obj("HKB_Clock_Chamber", (0.0, 0.0, 2.64), (cw, cw, 0.58), M["hai_red_brick"], bevel=0.014, parent=tg)
    for cx in (-cw * 0.46, cw * 0.46):
        for cy in (-cw * 0.46, cw * 0.46):
            box_obj(f"HKB_ClkPil_{cx:.2f}_{cy:.2f}", (cx, cy, 2.64), (0.11, 0.11, 0.58), M["hai_white_trim"], bevel=0.010, parent=tg)

    clk_z = 2.65
    clk_r = 0.20
    for face_dir, pos, ring_rot in (
        ("-y", (0.0, -cw / 2.0 - 0.022, clk_z), (math.radians(90), 0.0, 0.0)),
        ("+y", (0.0,  cw / 2.0 + 0.022, clk_z), (math.radians(90), 0.0, 0.0)),
        ("+x", ( cw / 2.0 + 0.022, 0.0, clk_z), (0.0, math.radians(90), 0.0)),
        ("-x", (-cw / 2.0 - 0.022, 0.0, clk_z), (0.0, math.radians(90), 0.0)),
    ):
        cyl_obj(f"HKB_ClkRimW_{face_dir}", pos, clk_r + 0.036, 0.038, M["hai_white_trim"], vertices=24, rotation=ring_rot, parent=tg)
        cyl_obj(f"HKB_ClkRimG_{face_dir}", pos, clk_r + 0.014, 0.044, M["hai_bronze_green"], vertices=24, rotation=ring_rot, parent=tg)
        out_off = {"-y": (0, -0.026, 0), "+y": (0, 0.026, 0), "+x": (0.026, 0, 0), "-x": (-0.026, 0, 0)}[face_dir]
        build_round_clock_disc(f"HKB_ClockDial_{face_dir}", (pos[0] + out_off[0], pos[1] + out_off[1], pos[2] + out_off[2]), clk_r, face_dir, M["hai_clock_face"], tg, segments=28)

    # Crown cornice & Nanyang Gothic corner pinnacles
    box_obj("HKB_Crown_Slab", (0.0, 0.0, 2.95), (0.84, 0.84, 0.075), M["hai_white_trim"], bevel=0.014, parent=tg)
    for cx in (-0.36, 0.36):
        for cy in (-0.36, 0.36):
            cyl_obj(f"HKB_CornerPin_{cx:.2f}_{cy:.2f}", (cx, cy, 3.06), 0.042, 0.16, M["hai_white_trim"], vertices=8, radius2=0.012, parent=tg)

    # 4. Louvered White-Arched Belfry & Green-Bronze Gothic Pinnacle (z = 2.98..3.46)!
    for k in range(4):
        cx = 0.20 if k in (0, 1) else -0.20
        cy = 0.20 if k in (0, 2) else -0.20
        box_obj(f"HKB_BelfryPier_{k}", (cx, cy, 3.12), (0.075, 0.075, 0.28), M["hai_white_trim"], bevel=0.008, parent=tg)
    # Miniature gleaming bronze bell hanging inside open belfry!
    cyl_obj("HKB_BronzeBell", (0.0, 0.0, 3.11), 0.082, 0.12, M["hai_bell_bronze"], vertices=14, radius2=0.042, parent=tg)
    box_obj("HKB_BelfryCap",  (0.0, 0.0, 3.26), (0.54, 0.54, 0.055), M["hai_white_trim"], bevel=0.010, parent=tg)
    # Green-bronze Gothic pyramidal pinnacle & gilded finial
    cyl_obj("HKB_Pinnacle_Roof", (0.0, 0.0, 3.37), 0.32, 0.20, M["hai_bronze_green"], vertices=4, rotation=(0, 0, math.pi / 4), radius2=0.03, parent=tg)
    cyl_obj("HKB_Spire_Rod",     (0.0, 0.0, 3.52), 0.016, 0.18, M["cbd_led_gold"], vertices=10, radius2=0.005, parent=tg)
    sphere_obj("HKB_Spire_Tip",  (0.0, 0.0, 3.61), 0.022, M["cbd_led_gold"], subdivisions=2, parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Hero Street Building: Haikou Qilou Old Street "Laoba Tea" & Coconut Chicken Arcade
# ---------------------------------------------------------------------------
def build_haikou_qilou_arcade(root, M):
    # Centered at (-0.32, -0.20, 0.0), W = 2.14, D = 1.08 -> front wall y = -0.74, back wall y = +0.34
    # Strictly keeps all tea tables, coconut stand, lanterns at y_world >= -1.06 (>= -1.12)!
    hg = make_empty("Hero_Haikou_Qilou", location=(-0.32, -0.20, 0.0), parent=root)
    W, D = 2.14, 1.08
    H_g, H_u = 0.80, 0.90

    # 1. Ground Floor: Recessed Whitewashed Nanyang Arched Qilou Colonnade
    box_obj("HAI_Ground_Core", (0.0, 0.14, H_g / 2.0), (W - 0.14, D - 0.30, H_g), M["hai_qilou_cream"], bevel=0.018, parent=hg)
    # Warm glowing Laoba Tea shopfront & Coconut Chicken kitchen counter
    box_obj("HAI_Shop_WinL", (-0.54, -0.26, 0.42), (0.64, 0.04, 0.54), M["shop_interior"], bevel=0.006, parent=hg)
    box_obj("HAI_Shop_WinR", ( 0.54, -0.26, 0.42), (0.64, 0.04, 0.54), M["podium_glass"], bevel=0.006, parent=hg)
    box_obj("HAI_Shop_Door", ( 0.00, -0.27, 0.36), (0.32, 0.04, 0.62), M["hai_shutter_teal"], bevel=0.008, parent=hg)
    box_obj("HAI_Shop_DoorG", (0.00, -0.285, 0.40), (0.22, 0.024, 0.46), M["shop_interior"], bevel=0.004, parent=hg)

    # 4 Whitewashed Nanyang Qilou Arcade Columns with Pastel-Teal Bases + Arched Spandrels!
    for idx, px in enumerate((-0.96, -0.32, 0.32, 0.96)):
        box_obj(f"HAI_ColBase_{idx}", (px, -D / 2.0 + 0.06, 0.10), (0.17, 0.17, 0.20), M["hai_shutter_teal"], bevel=0.012, parent=hg)
        box_obj(f"HAI_Col_{idx}",     (px, -D / 2.0 + 0.06, H_g / 2.0 + 0.04), (0.13, 0.13, H_g - 0.10), M["hai_white_trim"], bevel=0.014, parent=hg)
    # Scalloped/arched arcade header beam connecting columns
    box_obj("HAI_Arcade_Header", (0.0, -D / 2.0 + 0.06, H_g - 0.07), (W, 0.14, 0.14), M["hai_white_trim"], bevel=0.014, parent=hg)
    for bi, bx in enumerate((-0.64, 0.0, 0.64)):
        # Sculpted Nanyang arch keystone & curved spandrel brackets
        box_obj(f"HAI_Keystone_{bi}", (bx, -D / 2.0 - 0.005, H_g - 0.06), (0.10, 0.045, 0.13), M["hai_qilou_cream"], bevel=0.008, parent=hg)
        for dx in (-0.22, 0.22):
            box_obj(f"HAI_ArchBrk_{bi}_{dx:.2f}", (bx + dx, -D / 2.0 + 0.05, H_g - 0.16), (0.14, 0.11, 0.12), M["hai_white_trim"], bevel=0.016, parent=hg)

    # Open-Air Laoba Tea Sidewalk Tables (y_world = -0.89 >= -1.12!) + Fresh Green Coconut Stand!
    for idx, tx in enumerate((-0.64, 0.10)):
        ty = -D / 2.0 - 0.15  # y_local = -0.69 -> y_world = -0.89
        cyl_obj(f"HAI_TeaTable_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["hai_white_trim"], vertices=16, parent=hg)
        cyl_obj(f"HAI_TeaLeg_{idx}",   (tx, ty, 0.098), 0.018, 0.18, M["metal_dark"], vertices=10, parent=hg)
        # Hainan Laoba teapot & pastry plate
        sphere_obj(f"HAI_Teapot_{idx}", (tx - 0.028, ty, 0.228), (0.028, 0.028, 0.024), M["hai_terracotta_tile"], subdivisions=2, parent=hg)
        cyl_obj(f"HAI_Cup_{idx}", (tx + 0.036, ty + 0.01, 0.222), 0.018, 0.026, M["hai_white_trim"], vertices=10, parent=hg)
        for dx, smat in ((-0.135, M["hai_shutter_teal"]), (0.135, M["hai_shutter_coral"])):
            cyl_obj(f"HAI_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # Fresh Hainan Green Coconut Stand tucked neatly on front-right under arcade (x_local = +0.72, y_world = -0.84)
    cx_st, cy_st = 0.72, -D / 2.0 - 0.10
    box_obj("HAI_CocoStand_Box", (cx_st, cy_st, 0.13), (0.32, 0.18, 0.24), M["wood_dark"], bevel=0.010, parent=hg)
    box_obj("HAI_CocoStand_Top", (cx_st, cy_st, 0.255), (0.35, 0.21, 0.024), M["hai_shutter_teal"], bevel=0.006, parent=hg)
    for ci, (ox, oy, oz) in enumerate((
        (-0.09, -0.02, 0.29), (0.0, -0.02, 0.29), (0.09, -0.02, 0.29),
        (-0.045, 0.02, 0.34), (0.045, 0.02, 0.34),
    )):
        sphere_obj(f"HAI_FreshCoco_{ci}", (cx_st + ox, cy_st + oy, oz), (0.038, 0.038, 0.044), M["hai_coconut_green"], subdivisions=2, parent=hg)

    # 2. Upper Floor: Whitewashed Nanyang-Baroque Facade with Pastel Louvered Shutters!
    z_u = H_g + H_u / 2.0
    box_obj("HAI_Upper_Wall", (0.0, 0.04, z_u), (W, D - 0.08, H_u), M["hai_white_trim"], bevel=0.018, parent=hg)
    box_obj("HAI_Mid_Slab",   (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.075), M["hai_qilou_cream"], bevel=0.014, parent=hg)
    box_obj("HAI_Top_Slab",   (0.0, 0.0, H_g + H_u + 0.025), (W + 0.10, D + 0.10, 0.080), M["hai_qilou_cream"], bevel=0.015, parent=hg)

    # White baroque vertical pilasters dividing 3 upper bays
    for px in (-0.98, -0.34, 0.34, 0.98):
        box_obj(f"HAI_UpPil_{px:.2f}", (px, -D / 2.0 + 0.01, z_u), (0.095, 0.065, H_u), M["hai_qilou_cream"], bevel=0.010, parent=hg)

    # 3 Tall Nanyang Windows flanked by Pastel Turquoise & Coral Louvered Shutters!
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        smat = M["hai_shutter_teal"] if bi != 1 else M["hai_shutter_coral"]
        box_obj(f"HAI_UpWinF_{bi}", (bx, -D / 2.0 + 0.015, z_u + 0.04), (0.34, 0.038, 0.54), M["hai_qilou_cream"], bevel=0.008, parent=hg)
        box_obj(f"HAI_UpWinG_{bi}", (bx, -D / 2.0 + 0.002, z_u + 0.04), (0.26, 0.022, 0.44), wmat, bevel=0.004, parent=hg)
        # Open louvered shutters flanking each window!
        for sx in (-0.21, 0.21):
            box_obj(f"HAI_Shutter_{bi}_{sx:.2f}", (bx + sx, -D / 2.0 - 0.004, z_u + 0.04), (0.10, 0.026, 0.46), smat, bevel=0.005, parent=hg)
        # Delicate Juliet balcony railing
        box_obj(f"HAI_JulietRail_{bi}", (bx, -D / 2.0 - 0.03, H_g + 0.18), (0.44, 0.028, 0.12), M["metal_dark"], bevel=0.005, parent=hg)

    # Right Side Elevation (facing Road B)
    box_obj("HAI_SideWin_U", (W / 2.0 + 0.010, 0.04, z_u + 0.04), (0.036, 0.42, 0.48), M["hai_shutter_teal"], bevel=0.006, parent=hg)
    box_obj("HAI_SideGl_U",  (W / 2.0 + 0.018, 0.04, z_u + 0.04), (0.022, 0.32, 0.38), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("HAI_SideWin_G", (W / 2.0 - 0.04, 0.12, 0.40), (0.04, 0.44, 0.46), M["podium_glass"], bevel=0.006, parent=hg)

    # 3. Iconic Scalloped Nanyang-Baroque Curved Parapet Pediment (女儿墙山花) & Terracotta Tile Roof!
    z_r = H_g + H_u + 0.06
    # Terracotta barrel-tile pitched roof tucked cleanly behind the baroque front parapet
    box_obj("HAI_Roof_SlopeF", (0.0, -0.18, z_r + 0.16), (W - 0.08, 0.56, 0.068), M["hai_terracotta_tile"], bevel=0.012, rotation=(math.radians(24), 0, 0), parent=hg)
    box_obj("HAI_Roof_SlopeB", (0.0,  0.24, z_r + 0.16), (W - 0.08, 0.56, 0.068), M["hai_terracotta_tile"], bevel=0.012, rotation=(math.radians(-24), 0, 0), parent=hg)
    box_obj("HAI_Roof_Core",   (0.0,  0.04, z_r + 0.12), (W - 0.16, 0.48, 0.20), M["hai_white_trim"], bevel=0.010, parent=hg)
    # Scalloped white baroque front parapet wall + central arched shell crest + corner finials!
    box_obj("HAI_Parapet_F", (0.0, -D / 2.0 + 0.04, z_r + 0.11), (W + 0.02, 0.095, 0.22), M["hai_white_trim"], bevel=0.014, parent=hg)
    box_obj("HAI_Parapet_Trim", (0.0, -D / 2.0 + 0.03, z_r + 0.22), (W + 0.06, 0.11, 0.042), M["hai_qilou_cream"], bevel=0.008, parent=hg)
    # Central scalloped baroque pediment crest (3 stepped curves + shell medallion!)
    box_obj("HAI_Crest_Base", (0.0, -D / 2.0 + 0.04, z_r + 0.28), (0.94, 0.105, 0.14), M["hai_white_trim"], bevel=0.014, parent=hg)
    cyl_obj("HAI_Crest_Arch", (0.0, -D / 2.0 + 0.04, z_r + 0.34), 0.28, 0.11, M["hai_white_trim"], vertices=20, rotation=(math.radians(90), 0, 0), parent=hg)
    cyl_obj("HAI_Crest_Med",  (0.0, -D / 2.0 - 0.015, z_r + 0.34), 0.14, 0.03, M["hai_shutter_teal"], vertices=16, rotation=(math.radians(90), 0, 0), parent=hg)
    for fx in (-0.98, -0.48, 0.48, 0.98):
        cyl_obj(f"HAI_FinialBase_{fx:.2f}", (fx, -D / 2.0 + 0.04, z_r + 0.27), 0.045, 0.09, M["hai_qilou_cream"], vertices=10, parent=hg)
        sphere_obj(f"HAI_FinialOrb_{fx:.2f}", (fx, -D / 2.0 + 0.04, z_r + 0.34), 0.042, M["hai_gold_trim"], subdivisions=2, parent=hg)

    # 4. Crisp Non-Mirrored Chinese Signboards (ALL via sign_box!)
    # (a) Main Fascia: 老爸茶
    sign_box("Sign_HAI_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.06), (1.06, 0.068, 0.32), M["hai_main_sign"], M["hai_gold_trim"], face_axis="y", parent=hg)
    # (b) Left Vertical Sign: 骑楼老街
    sign_box("Sign_HAI_Vert", (-W / 2.0 - 0.20, -D / 2.0 + 0.06, H_g + 0.44), (0.28, 0.075, 0.72), M["hai_vert_sign"], M["hai_gold_trim"], face_axis="y", parent=hg)
    for bz in (H_g + 0.22, H_g + 0.66):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.03, -D / 2.0 + 0.06, bz), (0.14, 0.030, 0.030), M["metal_dark"], bevel=0.004, parent=hg)
    # (c) Upper Right Corner Sign: 椰子鸡
    sign_box("Sign_HAI_Cyan", (W / 2.0 + 0.34, -0.44, H_g + 0.72), (0.56, 0.068, 0.24), M["hai_cyan_sign"], M["metal_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.65, H_g + 0.79):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.05, -0.44, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=hg)
    # (d) Side Street Plaque facing Road B: 椰城海口
    sign_box("Sign_HAI_Side", (W / 2.0 + 0.055, 0.14, H_g + 0.06), (0.068, 0.68, 0.25), M["hai_side_sign"], M["hai_gold_trim"], face_axis="x", parent=hg)

    # 5. Complete 360° Back Elevation (Shuttered Windows, Back Door, 博爱南 Plaque & AC Units)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"HAI_BackWinF_{bx:.2f}", (bx, D / 2.0 + 0.010, z_u + 0.04), (0.34, 0.036, 0.38), M["hai_shutter_teal"], bevel=0.006, parent=hg)
        box_obj(f"HAI_BackWinG_{bx:.2f}", (bx, D / 2.0 + 0.020, z_u + 0.04), (0.26, 0.022, 0.30), M["window_lit_soft"], bevel=0.004, parent=hg)
    box_obj("HAI_Back_Door", (0.0, D / 2.0 + 0.02, 0.36), (0.38, 0.04, 0.62), M["hai_shutter_teal"], bevel=0.008, parent=hg)
    sign_box("Sign_HAI_Back", (0.28, D / 2.0 + 0.06, 0.80), (0.64, 0.064, 0.24), M["hai_back_sign"], M["hai_qilou_cream"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"HAI_Back_AC_{idx}", (ax, D / 2.0 + 0.09, 0.44), (0.24, 0.15, 0.18), M["ac_white"], bevel=0.014, parent=hg)
        cyl_obj(f"HAI_Back_ACFan_{idx}", (ax, D / 2.0 + 0.17, 0.44), 0.060, 0.02, M["metal_dark"], vertices=12, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Swaying Warm Crimson Lanterns (Anim_Lantern_0..3) tucked neatly under arcade arches (y_world = -0.84)!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.10, H_g - 0.10), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.082), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["hai_gold_trim"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["hai_gold_trim"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Towering Curving Hainan Coconut Palm Tree Builder (*_Frond_* + Tiny Green Coconuts!)
# ---------------------------------------------------------------------------
def build_hainan_coconut_palm(name, location, scale, M, parent, lean=(0.14, -0.08), seed=1):
    """Curving tropical Hainan Coconut Palm with graceful arching fronds & clusters of green coconuts!"""
    rng = random.Random(seed)
    pg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit",  (0.0, 0.0, 0.032), (0.50 * min(scale, 1.0), 0.50 * min(scale, 1.0), 0.064), M["planter_stone"], bevel=0.012, parent=pg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.042), (0.38 * min(scale, 1.0), 0.38 * min(scale, 1.0), 0.052), M["soil_dark"], bevel=0.006, parent=pg)

    # Gracefully curving tropical coconut-palm trunk
    h = 1.94 * scale
    lx, ly = lean[0] * scale, lean[1] * scale
    trunk_pts = [
        (0.0, 0.0, 0.02),
        (lx * 0.42, ly * 0.42, h * 0.30),
        (lx * 0.96, ly * 0.96, h * 0.66),
        (lx * 1.08, ly * 1.08, h),
    ]
    tube_curve(f"{name}_Trunk", trunk_pts, 0.064 * scale, M["palm_trunk"], parent=pg, bevel_res=5, radii=[1.20, 0.92, 0.74, 0.58])
    top = Vector((lx * 1.08, ly * 1.08, h + 0.03 * scale))
    sphere_obj(f"{name}_CrownBase", (top.x, top.y, top.z), 0.072 * scale, M["palm_trunk"], subdivisions=2, parent=pg)

    # Cluster of 5 glossy bright-green Hainan coconuts tucked right beneath the fronds!
    for ci in range(5):
        ang = (ci / 5.0) * 2.0 * math.pi + 0.3
        cx = top.x + math.cos(ang) * 0.092 * scale
        cy = top.y + math.sin(ang) * 0.092 * scale
        cz = top.z - 0.062 * scale
        sphere_obj(f"{name}_Coconut_{ci}", (cx, cy, cz), (0.058 * scale, 0.058 * scale, 0.068 * scale), M["hai_coconut_green"], subdivisions=2, parent=pg)

    # 10 Lush V-creased arching coconut palm fronds (*_Frond_* automatically sways in WebApp!)
    for i in range(10):
        ang = (i / 10.0) * 2.0 * math.pi + rng.uniform(-0.08, 0.08)
        is_upper = (i % 2 == 0)
        lift = (0.34 if is_upper else 0.14) * scale
        reach = (0.64 if is_upper else 0.60) * scale
        droop = (0.30 if is_upper else 0.42) * scale
        ca, sa = math.cos(ang), math.sin(ang)
        sx_dir, sy_dir = -sa, ca

        bm_f = bmesh.new()
        steps = 7
        prev = None
        for k in range(steps + 1):
            u = k / steps
            r_out = reach * u
            z_off = lift * math.sin(u * math.pi * 0.70) - droop * (u ** 2.0)
            cx = top.x + ca * r_out
            cy = top.y + sa * r_out
            cz = top.z + z_off
            half_w = math.sin(u * math.pi) * (0.105 + 0.045 * u) * scale + 0.010 * scale
            v_dip = 0.026 * scale * math.sin(u * math.pi)
            thick = 0.012 * scale
            ring = [
                bm_f.verts.new((cx - sx_dir * half_w, cy - sy_dir * half_w, cz - v_dip)),
                bm_f.verts.new((cx, cy, cz + thick)),
                bm_f.verts.new((cx + sx_dir * half_w, cy + sy_dir * half_w, cz - v_dip)),
                bm_f.verts.new((cx, cy, cz - v_dip * 0.4 - thick)),
            ]
            if prev is not None:
                for m in range(4):
                    m2 = (m + 1) % 4
                    bm_f.faces.new([prev[m], prev[m2], ring[m2], ring[m]])
            else:
                bm_f.faces.new(list(reversed(ring)))
            if k == steps:
                bm_f.faces.new(ring)
            prev = ring
        bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
        create_mesh_object(f"{name}_Frond_{i}", bm_f, M["palm_frond"] if is_upper else M["palm_frond_hi"], parent=pg, smooth=True)

    return pg


# ---------------------------------------------------------------------------
# Haikou Street Features: Left Nanyang-Arch Shelter, '椰城' Totem, Vending & Coconut Palms
# ---------------------------------------------------------------------------
def build_haikou_street_features(root, M):
    fg = make_empty("Haikou_Street_Features", parent=root)

    # 1. Whitewashed Nanyang-Arch Bus Shelter on LEFT sidewalk (-2.25, -3.25)
    #    Clear of Greenbelt (y_max=-3.51), Ped_0 (-3.45,-3.52), Ped_1 (-0.92,-3.22), Streetlamp_Left (-3.68,-2.96)!
    shg = make_empty("HAI_Bus_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.12, 0.48, 0.04), M["hai_qilou_cream"], bevel=0.010, parent=shg)
    for px in (-0.48, 0.48):
        box_obj(f"Shelter_Col_{px:.2f}", (px, -0.15, 0.44), (0.075, 0.075, 0.86), M["hai_white_trim"], bevel=0.010, parent=shg)
        box_obj(f"Shelter_ColB_{px:.2f}", (px, -0.15, 0.08), (0.10, 0.10, 0.14), M["hai_shutter_teal"], bevel=0.008, parent=shg)
    # Whitewashed Nanyang-arch scalloped canopy + turquoise roof trim
    box_obj("Shelter_Canopy",    (0.0,  0.00, 0.89), (1.20, 0.56, 0.060), M["hai_white_trim"], bevel=0.014, parent=shg)
    box_obj("Shelter_RoofTurq",  (0.0,  0.00, 0.94), (1.14, 0.48, 0.055), M["hai_shutter_teal"], bevel=0.012, parent=shg)
    cyl_obj("Shelter_ArchCrest", (0.0,  0.26, 0.96), 0.18, 0.06, M["hai_white_trim"], vertices=16, rotation=(math.radians(90), 0, 0), parent=shg)
    # Illuminated Transit Map Box
    box_obj("Shelter_BackFrame",   (0.0, -0.18, 0.46), (0.88, 0.060, 0.56), M["hai_shutter_teal"], bevel=0.012, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.145, 0.47), (0.78, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.215, 0.47), (0.78, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    # Warm timber bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.76, 0.16, 0.034), M["hai_qilou_cream"], bevel=0.008, parent=shg)
    for lx in (-0.28, 0.28):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.13, 0.15), M["hai_shutter_teal"], bevel=0.005, parent=shg)

    # 2. Tropical-Blue Haikou Metro / Ring Rail Totem ('椰城') at (-2.12, -0.94)
    mg = make_empty("HAI_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["hai_shutter_teal"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["hai_white_trim"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["hai_rail_blue"], face_axis="y", parent=mg)

    # 3. Coconut-Water & Tropical Drink Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["hai_white_trim"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["hai_rail_blue"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Towering Curving Hainan Coconut Palm Trees (椰子树 with tiny green coconuts!)
    build_hainan_coconut_palm("Tree_HAI_Palm_Right",     ( 3.46,  1.12, 0.0), 1.04, M, fg, lean=(-0.10, -0.06), seed=8981)
    build_hainan_coconut_palm("Tree_HAI_Palm_WestPlaza", (-3.50, -0.52, 0.0), 0.96, M, fg, lean=(-0.12, -0.08), seed=8982)
    build_hainan_coconut_palm("Tree_HAI_Palm_FrontR",    ( 3.44, -3.32, 0.0), 0.90, M, fg, lean=(-0.10,  0.06), seed=8983)

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_haikou_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_haikou_textures()
    M = create_haikou_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=898, bush_accent_mat=M["hibiscus_coral"])
    build_century_bridge_pylon(root, M)
    build_haikou_bell_tower(root, M)
    build_haikou_qilou_arcade(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["hai_rail_blue"],
        portal_accent_mat=M["hai_rail_blue"],
        flower_mats=[M["bougainvillea_mag"], M["hibiscus_coral"], M["hibiscus_yellow"]],
        seed=899,
    )
    build_haikou_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["hai_shutter_teal"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Haikou Vehicles:
    #   - Bright Turquoise-and-Yellow Haikou EV Taxi
    #   - Sunny Coconut-Green Tropical Mini-Bus
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["hai_taxi_turq"], M["hai_taxi_yellow"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["hai_bus_green"], M["hai_bus_cream"],   M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.18, 2.04, 6.08), loc2=(1.58, 2.48, 4.68))

    setup_studio_and_export(
        root,
        city_slug="haikou",
        opts=opts,
        sky_top="#5ab2ee",
        sky_mid="#bde4fa",
        sky_bot="#f5f0e4",
        ortho_scale=13.6,
        target_z=1.80,
    )


if __name__ == "__main__":
    build_haikou_diorama()
