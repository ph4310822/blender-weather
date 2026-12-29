"""Zurich (苏黎世) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Grossmünster Twin Towers (苏黎世大教堂双塔) — iconic Swiss Romanesque pale-limestone twin
                square towers rising symmetrically above an arched stone nave facade (z = 0..5.16), topped
                with octagonal arched stone lanterns and unmistakable neogothic ribbed copper-green &
                crimson-tipped domes + warm gold uplighting!
  - Back-Right: Fraumünster Church Spire (圣母大教堂尖顶) — slender sandstone Gothic clock tower beside
                a shimmering turquoise Limmat riverfront terrace (y_max <= 2.18), featuring Chagall-inspired
                stained-glass nave windows, 4 illuminated Zurich clock faces, and the iconic needle-thin
                mint-patina oxidized copper spire reaching z ≈ 3.84!
  - Front-Ctr:  Niederdorf Old Town Swiss Timbered Chocolatier & Café (老城瑞士木筋巧克力咖啡馆) — charming
                cream plaster & dark-walnut half-timbered Swiss townhouse with pitched terracotta roof,
                red-and-white Swiss cross flag, bright red geranium window flower boxes, burgundy awning
                (y >= -1.12), alpine wood bistro tables, crisp signage (ZÜRICH / CHOCOLAT / CAFÉ /
                NIEDERDORF), 360° back courtyard facade & 4 wrought-iron lanterns (Anim_Lantern_0..3)
  - Elevated:   Iconic VBZ Zurich sky-blue & crisp-white elevated tram/S-Bahn train + alpine geranium planters
  - Street:     Crisp blue-and-red Swiss SBB/VBZ 'S' totem, sleek Swiss glass-and-blue VBZ shelter on
                RIGHT sidewalk (3.44, 1.08), alpine spruce & birch trees, sleek silver-white Swiss taxi
                (Anim_Car_Taxi) & Swiss Post bright yellow-and-red PostAuto/delivery van (Anim_Car_KeiVan)

Outputs:
  models/zurich.blend, models/zurich.glb, models/zurich_preview.png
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
# Procedural Zurich Clock Dial & CoreText Swiss Signage
# ---------------------------------------------------------------------------
def make_zurich_clock_face_image(name="Tex_ZRH_Clock_Face"):
    """Fraumünster iconic crisp royal-blue & ivory-gold Swiss tower clock dial with 10:10 hands."""
    w, h = 256, 256
    img = np.zeros((h, w, 4), dtype=np.float32)
    img[..., :3] = (0.16, 0.16, 0.18)
    img[..., 3] = 1.0
    draw_circle(img, 0.50, 0.50, 0.49, (0.86, 0.70, 0.26))
    draw_circle(img, 0.50, 0.50, 0.44, (0.98, 0.97, 0.93))
    draw_circle(img, 0.50, 0.50, 0.39, (0.12, 0.28, 0.56))
    draw_circle(img, 0.50, 0.50, 0.35, (0.98, 0.97, 0.94))

    navy = (0.10, 0.20, 0.42)
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        cx = 0.50 + math.cos(ang) * 0.29
        cy = 0.50 + math.sin(ang) * 0.29
        rad = 0.036 if k % 3 == 0 else 0.022
        draw_circle(img, cx, cy, rad, navy)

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

    draw_seg(0.50, 0.50, 0.50 - 0.16, 0.50 + 0.11, 0.024, navy)
    draw_seg(0.50, 0.50, 0.50 + 0.22, 0.50 + 0.13, 0.017, navy)
    # Iconic Swiss railway red second-hand dot!
    draw_circle(img, 0.50, 0.50, 0.044, (0.84, 0.17, 0.12))
    return numpy_to_blender_image(name, img)


def generate_zurich_textures():
    textures = generate_common_textures(seed=4144, sidewalk_tint=(0.82, 0.83, 0.84))
    textures["zrh_clock"] = make_zurich_clock_face_image("Tex_ZRH_Clock_Face")

    textures["zrh_main_sign"] = make_cjk_sign_image(
        "Tex_ZRH_Main_Sign",
        "ZÜRICH",
        bg_hex="#7c1622",
        fg_hex="#fff4d6",
        border_hex="#e6b640",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["zrh_choc_sign"] = make_cjk_sign_image(
        "Tex_ZRH_Choc_Sign",
        "CHOCOLAT",
        bg_hex="#3c2014",
        fg_hex="#ffe494",
        border_hex="#d9a43c",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["zrh_cafe_sign"] = make_cjk_sign_image(
        "Tex_ZRH_Cafe_Sign",
        "CAFÉ",
        bg_hex="#0068b8",
        fg_hex="#ffffff",
        border_hex="#e2ecf5",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    textures["zrh_back_sign"] = make_cjk_sign_image(
        "Tex_ZRH_Back_Sign",
        "NIEDERDORF",
        bg_hex="#1e4a38",
        fg_hex="#fff2d2",
        border_hex="#d9a844",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_ZRH_SBahn",
        "S",
        bg_hex="#0068b8",
        fg_hex="#ffffff",
        border_hex="#d52b1e",
    )
    return textures


def create_zurich_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#a68a6c", soil_dark_hex="#544b46", night_mode=night_mode)
    em_sign = 2.4 if night_mode else 0.16

    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#22568a"),
        roughness=0.14,
        metallic=0.22,
        specular=0.80,
        coat=0.52,
    )
    # Shimmering alpine turquoise Limmat river water!
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#2698a8"),
        roughness=0.10,
        metallic=0.12,
        specular=0.86,
        coat=0.68,
    )

    M.update({
        # Grossmünster & Fraumünster Swiss Pale Limestone / Sandstone & Oxidized Copper
        "swiss_limestone": make_mat("Mat_ZRH_Limestone", hex_col("#dfd8c8"), roughness=0.62, specular=0.22),
        "swiss_limestone_dark": make_mat("Mat_ZRH_Limestone_Dark", hex_col("#bfb7a4"), roughness=0.66),
        "gross_copper_green": make_mat("Mat_ZRH_Gross_Copper", hex_col("#3a8a70"), roughness=0.38, metallic=0.34, specular=0.48),
        "gross_crimson_tip": make_mat("Mat_ZRH_Gross_Crimson", hex_col("#a82c2c"), roughness=0.36, metallic=0.22),
        "mint_patina": make_mat("Mat_ZRH_Mint_Patina", hex_col("#54b89c"), roughness=0.34, metallic=0.36, specular=0.52),
        "swiss_gold": make_mat("Mat_ZRH_Gold", hex_col("#e6b83c"), roughness=0.26, metallic=0.76),
        "zrh_clock_face": make_mat(
            "Mat_ZRH_Clock_Face",
            hex_col("#f8f6ee"),
            roughness=0.22,
            emission_strength=1.8 if night_mode else 0.16,
            image=textures["zrh_clock"],
            image_emission=True,
        ),

        # Niederdorf Half-Timbered Chocolatier & Café Palette
        "nieder_plaster": make_mat("Mat_ZRH_Plaster", hex_col("#f4ead6"), roughness=0.60),
        "nieder_timber": make_mat("Mat_ZRH_Timber", hex_col("#4a3022"), roughness=0.68),
        "terracotta_roof": make_mat("Mat_ZRH_Terracotta", hex_col("#b54b32"), roughness=0.64),
        "shutter_green": make_mat("Mat_ZRH_Shutter_Green", hex_col("#24583d"), roughness=0.50),
        "burgundy_awning": make_mat("Mat_ZRH_Burgundy", hex_col("#7c1622"), roughness=0.52),
        "alpine_wood": make_mat("Mat_ZRH_Alpine_Wood", hex_col("#9c6b42"), roughness=0.62),

        # Swiss Red, VBZ Sky Blue, Swiss Post Yellow, Geraniums & Birch/Spruce
        "vbz_blue": make_mat("Mat_ZRH_VBZ_Blue", hex_col("#0072c6"), roughness=0.24, metallic=0.14, coat=0.48),
        "swiss_red": make_mat("Mat_ZRH_Swiss_Red", hex_col("#d52b1e"), roughness=0.30, coat=0.38),
        "swiss_white": make_mat("Mat_ZRH_Swiss_White", hex_col("#f7f9fc"), roughness=0.28, coat=0.40),
        "post_yellow": make_mat("Mat_ZRH_Post_Yellow", hex_col("#f5c600"), roughness=0.24, coat=0.48),
        "taxi_silver": make_mat("Mat_ZRH_Taxi_Silver", hex_col("#e4e9f0"), roughness=0.20, metallic=0.50, coat=0.56),
        "spruce_dark": make_mat("Mat_ZRH_Spruce_Dark", hex_col("#1f5e3e"), roughness=0.66),
        "spruce_mid": make_mat("Mat_ZRH_Spruce_Mid", hex_col("#2d784c"), roughness=0.64),
        "birch_bark": make_mat("Mat_ZRH_Birch_Bark", hex_col("#e6e3dc"), roughness=0.72),

        # Signage (WebGL contract!)
        "zrh_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#7c1622"), roughness=0.24, emission_strength=em_sign, image=textures["zrh_main_sign"], image_emission=True),
        "zrh_choc_sign": make_mat("Mat_PA_Sign", hex_col("#3c2014"), roughness=0.22, emission_strength=em_sign, image=textures["zrh_choc_sign"], image_emission=True),
        "zrh_cafe_sign": make_mat("Mat_Neon_Cyan", hex_col("#0068b8"), roughness=0.22, emission_strength=em_sign, image=textures["zrh_cafe_sign"], image_emission=True),
        "zrh_back_sign": make_mat("Mat_Neon_Purple", hex_col("#1e4a38"), roughness=0.22, emission_strength=em_sign, image=textures["zrh_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#0068b8"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),
    })
    return M


# ---------------------------------------------------------------------------
# Circular Clock Disc Helper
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
# Landmark #1: Grossmünster Twin Towers (苏黎世大教堂双塔)
# ---------------------------------------------------------------------------
def build_grossmunster_twin_towers(root, M):
    # Centered at (-2.34, 1.18, 0.0), footprint 1.72 x 1.24 -> y_max = 1.80 <= 2.45
    gg = make_empty("Landmark_Grossmunster", location=(-2.34, 1.18, 0.0), parent=root)

    # 1. Romanesque Pale-Limestone Cathedral Plinth & Central Nave Facade (z = 0.0 .. 2.05)
    box_obj("GM_Plinth", (0.0, 0.0, 0.07), (1.74, 1.24, 0.14), M["swiss_limestone_dark"], bevel=0.018, parent=gg)
    # Central Nave connecting the twin towers
    box_obj("GM_Nave_Core", (0.0, 0.04, 1.02), (0.86, 0.94, 1.80), M["swiss_limestone"], bevel=0.016, parent=gg)
    # Steeply pitched terracotta nave roof behind front gable
    for sgn, ang in ((-1.0, 34.0), (1.0, -34.0)):
        box_obj(
            f"GM_NaveRoof_{sgn:.0f}",
            (sgn * 0.20, 0.06, 2.08),
            (0.46, 0.88, 0.07),
            M["terracotta_roof"],
            bevel=0.010,
            rotation=(0.0, math.radians(ang), 0.0),
            parent=gg,
        )
    # Front & Back Romanesque Gable Wall + Grand Recessed Portal + Rose Window
    for sgn, sfx in ((-1.0, "F"), (1.0, "B")):
        gy = sgn * 0.44
        box_obj(f"GM_GableMid_{sfx}", (0.0, gy, 2.02), (0.58, 0.09, 0.24), M["swiss_limestone"], bevel=0.010, parent=gg)
        box_obj(f"GM_GableTop_{sfx}", (0.0, gy, 2.18), (0.30, 0.09, 0.14), M["swiss_limestone"], bevel=0.010, parent=gg)
        # Romanesque arched portal
        box_obj(f"GM_PortalOut_{sfx}", (0.0, gy + sgn * 0.03, 0.46), (0.38, 0.06, 0.62), M["swiss_limestone_dark"], bevel=0.010, parent=gg)
        box_obj(f"GM_PortalIn_{sfx}",  (0.0, gy + sgn * 0.045, 0.44), (0.24, 0.04, 0.48), M["window_lit_warm"], bevel=0.005, parent=gg)
        # Circular Stained-Glass Rose Window above portal!
        cyl_obj(f"GM_RoseRim_{sfx}",   (0.0, gy + sgn * 0.04, 1.38), 0.19, 0.045, M["swiss_limestone_dark"], vertices=20, rotation=(math.radians(90), 0, 0), parent=gg)
        cyl_obj(f"GM_RoseGlass_{sfx}", (0.0, gy + sgn * 0.05, 1.38), 0.145, 0.035, M["pa_glass"], vertices=20, rotation=(math.radians(90), 0, 0), parent=gg)
        cyl_obj(f"GM_RoseCore_{sfx}",  (0.0, gy + sgn * 0.06, 1.38), 0.065, 0.024, M["cbd_led_gold"], vertices=14, rotation=(math.radians(90), 0, 0), parent=gg)

    # 2. TWIN SYMMETRICAL SQUARE LIMESTONE TOWERS (x = -0.48 and +0.48, rising to z = 5.16!)
    tw = 0.62
    for ti, tx in enumerate((-0.48, 0.48)):
        tname = f"GM_T{ti}"
        tg = make_empty(tname, location=(tx, 0.0, 0.0), parent=gg)

        # Lower & Mid Square Romanesque Limestone Shaft (z = 0.12 .. 3.74)
        box_obj(f"{tname}_Shaft", (0.0, 0.0, 1.93), (tw, tw, 3.62), M["swiss_limestone"], bevel=0.016, parent=tg)

        # Corner limestone pilaster buttresses running cleanly up the tower
        for cx in (-tw / 2.0 + 0.04, tw / 2.0 - 0.04):
            for cy in (-tw / 2.0 + 0.04, tw / 2.0 - 0.04):
                box_obj(f"{tname}_Buttress_{cx:.2f}_{cy:.2f}", (cx, cy, 1.93), (0.10, 0.10, 3.64), M["swiss_limestone_dark"], bevel=0.010, parent=tg)

        # Crisp Romanesque horizontal stone stringcourses dividing the tower stories!
        for sz in (0.96, 1.72, 2.48, 3.16, 3.74):
            box_obj(f"{tname}_Belt_{sz:.2f}", (0.0, 0.0, sz), (tw + 0.09, tw + 0.09, 0.068), M["swiss_limestone_dark"], bevel=0.012, parent=tg)

        # Warm Gold Night Uplight Collar beneath the neogothic lantern!
        box_obj(f"{tname}_GoldGlow", (0.0, 0.0, 3.79), (tw + 0.02, tw + 0.02, 0.024), M["cbd_led_gold"], bevel=0.004, parent=tg)

        # Arched Romanesque Twin Lancet Belfry Windows on all 4 faces across 3 stories!
        for wz, wmat in ((1.34, M["pa_glass"]), (2.10, M["window_lit_soft"]), (2.82, M["window_lit_warm"]), (3.44, M["window_lit_warm"])):
            for tag, loc, dims in (
                ("F", (0.0, -tw / 2.0 - 0.008, wz), (0.28, 0.032, 0.36)),
                ("B", (0.0,  tw / 2.0 + 0.008, wz), (0.28, 0.032, 0.36)),
                ("R", ( tw / 2.0 + 0.008, 0.0, wz), (0.032, 0.28, 0.36)),
                ("L", (-tw / 2.0 - 0.008, 0.0, wz), (0.032, 0.28, 0.36)),
            ):
                # Skip inner face below roof line where towers meet nave
                if wz < 2.20 and ((ti == 0 and tag == "R") or (ti == 1 and tag == "L")):
                    continue
                box_obj(f"{tname}_WinF_{tag}_{wz:.2f}", loc, dims, M["swiss_limestone_dark"], bevel=0.006, parent=tg)
                in_d = (0.20, 0.042, 0.28) if tag in ("F", "B") else (0.042, 0.20, 0.28)
                box_obj(f"{tname}_WinG_{tag}_{wz:.2f}", loc, in_d, wmat, bevel=0.003, parent=tg)
                mul_d = (0.024, 0.048, 0.28) if tag in ("F", "B") else (0.048, 0.024, 0.28)
                box_obj(f"{tname}_WinM_{tag}_{wz:.2f}", loc, mul_d, M["swiss_limestone"], bevel=0.002, parent=tg)

        # Neogothic Corner Pinnacle Turrets around the tower gallery at z = 3.78
        for cx in (-0.28, 0.28):
            for cy in (-0.28, 0.28):
                box_obj(f"{tname}_PinBase_{cx:.2f}_{cy:.2f}", (cx, cy, 3.92), (0.085, 0.085, 0.26), M["swiss_limestone"], bevel=0.008, parent=tg)
                cyl_obj(f"{tname}_PinTip_{cx:.2f}_{cy:.2f}",  (cx, cy, 4.14), 0.046, 0.20, M["swiss_limestone_dark"], vertices=6, radius2=0.008, parent=tg)

        # 3. Octagonal Arched Stone Lantern Story (z = 3.80 .. 4.38)
        cyl_obj(f"{tname}_OctBase", (0.0, 0.0, 3.86), 0.30, 0.12, M["swiss_limestone"], vertices=8, bevel=0.008, parent=tg)
        cyl_obj(f"{tname}_OctGlow", (0.0, 0.0, 4.12), 0.19, 0.42, M["window_lit_warm"], vertices=8, parent=tg)
        for k in range(8):
            ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
            px, py = math.cos(ang) * 0.265, math.sin(ang) * 0.265
            cyl_obj(f"{tname}_OctCol_{k}", (px, py, 4.12), 0.028, 0.44, M["swiss_limestone"], vertices=8, parent=tg)
        cyl_obj(f"{tname}_OctCap", (0.0, 0.0, 4.36), 0.30, 0.065, M["swiss_limestone_dark"], vertices=8, bevel=0.008, parent=tg)

        # 4. UNMISTAKABLE Neogothic Ribbed Copper-Green & Crimson-Tipped Grossmünster Domes (z = 4.39 .. 5.16)!
        # Lower swollen ribbed copper-green ogee cupola
        cyl_obj(f"{tname}_DomeL1", (0.0, 0.0, 4.49), 0.275, 0.20, M["gross_copper_green"], vertices=8, radius2=0.22, parent=tg)
        cyl_obj(f"{tname}_DomeL2", (0.0, 0.0, 4.66), 0.220, 0.16, M["gross_copper_green"], vertices=8, radius2=0.11, parent=tg)
        # Bold crimson-red top lantern cap (Grossmünster's famous red dome tips!)
        cyl_obj(f"{tname}_CrimsonTip", (0.0, 0.0, 4.82), 0.145, 0.22, M["gross_crimson_tip"], vertices=8, radius2=0.042, parent=tg)
        # 8 Raised gilded/limestone ribs along the dome edges
        for k in range(8):
            ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
            ca, sa = math.cos(ang), math.sin(ang)
            pts = [
                (ca * 0.275, sa * 0.275, 4.40),
                (ca * 0.230, sa * 0.230, 4.58),
                (ca * 0.115, sa * 0.115, 4.74),
                (ca * 0.036, sa * 0.036, 4.90),
            ]
            tube_curve(f"{tname}_DomeRib_{k}", pts, 0.011, M["swiss_gold"], parent=tg, bevel_res=2)
        # Gilded finial orb & spire tip (z = 4.92 .. 5.16)
        sphere_obj(f"{tname}_FinialOrb", (0.0, 0.0, 4.94), 0.042, M["swiss_gold"], subdivisions=2, parent=tg)
        cyl_obj(f"{tname}_FinialSpire",  (0.0, 0.0, 5.06), 0.016, 0.20, M["swiss_gold"], vertices=10, radius2=0.004, parent=tg)
        sphere_obj(f"{tname}_FinialTip", (0.0, 0.0, 5.16), 0.020, M["cbd_led_cyan"] if ti == 0 else M["cbd_led_magenta"], subdivisions=2, parent=tg)

    return gg


# ---------------------------------------------------------------------------
# Landmark #2: Fraumünster Church Spire (圣母大教堂尖顶)
# ---------------------------------------------------------------------------
def build_fraumunster_spire(root, M):
    # Centered at (0.26, 1.48, 0.0), base 1.46 x 1.38 -> y_max = 2.17 <= 2.45 (strict viaduct clearance!)
    fg = make_empty("Landmark_Fraumunster", location=(0.26, 1.48, 0.0), parent=root)

    # 1. Limmat Riverfront Stone Terrace & Shimmering Alpine Turquoise River Strip (Mat_Bamboo_Glass!)
    box_obj("FM_Terrace_Base", (0.0, 0.0, 0.055), (1.46, 1.38, 0.11), M["swiss_limestone_dark"], bevel=0.016, parent=fg)
    box_obj("FM_River_Frame",  (0.10, -0.10, 0.115), (1.22, 1.14, 0.045), M["swiss_limestone"], bevel=0.010, parent=fg)
    box_obj("FM_Limmat_Water", (0.12, -0.12, 0.132), (1.10, 1.02, 0.026), M["bamboo_glass"], bevel=0.004, parent=fg)
    # Crisp Limmat riverside stone balustrade bollards
    for bi, (bx, by) in enumerate(((-0.62, -0.58), (-0.18, -0.58), (0.26, -0.58), (0.62, -0.58), (0.62, -0.14), (0.62, 0.30))):
        cyl_obj(f"FM_Bollard_{bi}", (bx, by, 0.18), 0.024, 0.14, M["swiss_limestone"], vertices=10, parent=fg)

    # 2. Gothic Church Nave Wing with Chagall-Inspired Stained-Glass Windows (x_local = +0.24)
    box_obj("FM_Nave_Body", (0.24, 0.10, 0.56), (0.76, 0.72, 0.94), M["swiss_limestone"], bevel=0.016, parent=fg)
    # Pitched terracotta Gothic nave roof
    for sgn, ang in ((-1.0, 36.0), (1.0, -36.0)):
        box_obj(
            f"FM_NaveRoof_{sgn:.0f}",
            (0.24, 0.10 + sgn * 0.19, 1.18),
            (0.80, 0.46, 0.065),
            M["terracotta_roof"],
            bevel=0.010,
            rotation=(math.radians(ang), 0.0, 0.0),
            parent=fg,
        )
    # Iconic Chagall-inspired colorful stained-glass Gothic lancets on front, right & back nave walls!
    chagall_mats = [M["cbd_led_cyan"], M["cbd_led_gold"], M["cbd_led_magenta"]]
    for li, lx in enumerate((0.04, 0.24, 0.44)):
        box_obj(f"FM_ChagallF_{li}", (lx, -0.268, 0.62), (0.10, 0.024, 0.44), chagall_mats[li], bevel=0.004, parent=fg)
        box_obj(f"FM_ChagallB_{li}", (lx,  0.468, 0.62), (0.10, 0.024, 0.44), chagall_mats[(li + 1) % 3], bevel=0.004, parent=fg)
    for li, ly in enumerate((-0.06, 0.10, 0.26)):
        box_obj(f"FM_ChagallR_{li}", (0.628, ly, 0.62), (0.024, 0.10, 0.44), chagall_mats[li], bevel=0.004, parent=fg)

    # 3. Slender Square Sandstone Gothic Clock Tower (x_local = -0.22, y_local = 0.08, z = 0.10 .. 2.22)
    tx, ty = -0.22, 0.08
    tw = 0.64
    box_obj("FM_Tower_Base",  (tx, ty, 0.56), (tw + 0.06, tw + 0.06, 0.92), M["swiss_limestone_dark"], bevel=0.014, parent=fg)
    box_obj("FM_Tower_Shaft", (tx, ty, 1.56), (tw, tw, 1.32), M["swiss_limestone"], bevel=0.014, parent=fg)
    for bz in (1.04, 1.58, 2.20):
        box_obj(f"FM_Belt_{bz:.2f}", (tx, ty, bz), (tw + 0.08, tw + 0.08, 0.055), M["swiss_limestone_dark"], bevel=0.010, parent=fg)

    # Tall Gothic arched belfry openings at z = 1.30
    for tag, loc, dims in (
        ("F", (tx, ty - tw / 2.0 - 0.008, 1.32), (0.20, 0.03, 0.34)),
        ("B", (tx, ty + tw / 2.0 + 0.008, 1.32), (0.20, 0.03, 0.34)),
        ("R", (tx + tw / 2.0 + 0.008, ty, 1.32), (0.03, 0.20, 0.34)),
        ("L", (tx - tw / 2.0 - 0.008, ty, 1.32), (0.03, 0.20, 0.34)),
    ):
        box_obj(f"FM_BelfWin_{tag}", loc, dims, M["window_lit_warm"], bevel=0.004, parent=fg)

    # 4 Crisp Illuminated Zurich Clock Faces on all 4 sides at z = 1.90!
    clk_z = 1.90
    clk_r = 0.185
    for face_dir, pos, ring_rot in (
        ("-y", (tx, ty - tw / 2.0 - 0.018, clk_z), (math.radians(90), 0.0, 0.0)),
        ("+y", (tx, ty + tw / 2.0 + 0.018, clk_z), (math.radians(90), 0.0, 0.0)),
        ("+x", (tx + tw / 2.0 + 0.018, ty, clk_z), (0.0, math.radians(90), 0.0)),
        ("-x", (tx - tw / 2.0 - 0.018, ty, clk_z), (0.0, math.radians(90), 0.0)),
    ):
        cyl_obj(f"FM_ClkRim_{face_dir}", pos, clk_r + 0.028, 0.034, M["swiss_gold"], vertices=24, rotation=ring_rot, parent=fg)
        out_off = {"-y": (0, -0.020, 0), "+y": (0, 0.020, 0), "+x": (0.020, 0, 0), "-x": (-0.020, 0, 0)}[face_dir]
        build_round_clock_disc(
            f"FM_ClockDial_{face_dir}",
            (pos[0] + out_off[0], pos[1] + out_off[1], pos[2] + out_off[2]),
            clk_r,
            face_dir,
            M["zrh_clock_face"],
            fg,
            segments=28,
        )

    # Symmetrical pointed Gothic stone gable pediments crowning all 4 faces of the clock tower!
    z_ped0, z_ped1 = 2.20, 2.52
    half_p = tw * 0.46
    for tag, axis_y in (("F", -1), ("B", 1), ("R", 2), ("L", -2)):
        bm = bmesh.new()
        th = 0.032
        if tag in ("F", "B"):
            cy = ty + axis_y * (tw / 2.0 - 0.01)
            f0 = [bm.verts.new((tx - half_p, cy - th, z_ped0)), bm.verts.new((tx + half_p, cy - th, z_ped0)), bm.verts.new((tx, cy - th, z_ped1))]
            f1 = [bm.verts.new((tx - half_p, cy + th, z_ped0)), bm.verts.new((tx + half_p, cy + th, z_ped0)), bm.verts.new((tx, cy + th, z_ped1))]
        else:
            cx = tx + (1 if tag == "R" else -1) * (tw / 2.0 - 0.01)
            f0 = [bm.verts.new((cx - th, ty - half_p, z_ped0)), bm.verts.new((cx - th, ty + half_p, z_ped0)), bm.verts.new((cx - th, ty, z_ped1))]
            f1 = [bm.verts.new((cx + th, ty - half_p, z_ped0)), bm.verts.new((cx + th, ty + half_p, z_ped0)), bm.verts.new((cx + th, ty, z_ped1))]
        bm.faces.new(f0)
        bm.faces.new(list(reversed(f1)))
        for i in range(3):
            j = (i + 1) % 3
            bm.faces.new([f0[i], f0[j], f1[j], f1[i]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        create_mesh_object(f"FM_GablePed_{tag}", bm, M["swiss_limestone"], parent=fg, smooth=False)

    # 4. ZURICH'S ICONIC TALL NEEDLE-THIN MINT-PATINA OXIDIZED COPPER SPIRE (z = 2.22 .. 3.86)!
    cyl_obj("FM_Spire_Base", (tx, ty, 2.52), 0.31, 0.62, M["mint_patina"], vertices=8, radius2=0.145, parent=fg)
    cyl_obj("FM_Spire_Needle", (tx, ty, 3.28), 0.145, 0.94, M["mint_patina"], vertices=8, radius2=0.018, parent=fg)
    # Delicate copper ring collar & gilded weathervane finial at apex (z = 3.74 .. 3.88)
    cyl_obj("FM_Spire_Collar", (tx, ty, 2.84), 0.160, 0.032, M["swiss_gold"], vertices=12, parent=fg)
    sphere_obj("FM_Spire_Orb", (tx, ty, 3.76), 0.034, M["swiss_gold"], subdivisions=2, parent=fg)
    cyl_obj("FM_Spire_CrossV", (tx, ty, 3.84), 0.010, 0.14, M["cbd_led_gold"], vertices=8, parent=fg)
    box_obj("FM_Spire_CrossH", (tx, ty, 3.85), (0.09, 0.014, 0.014), M["cbd_led_gold"], bevel=0.002, parent=fg)

    return fg


# ---------------------------------------------------------------------------
# Hero Street Building: Niederdorf Old Town Swiss Timbered Chocolatier & Café
# ---------------------------------------------------------------------------
def build_niederdorf_chocolatier(root, M):
    # Centered at (-0.36, -0.20, 0.0), W = 2.10, D = 1.04 -> front y = -0.72, back y = +0.32
    # Awning, tables & lanterns strictly inside y >= -1.12 (curb at y = -1.18)!
    hg = make_empty("Hero_Niederdorf_Chocolatier", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.10, 1.04
    H_g, H_u = 0.78, 0.94

    # 1. Ground Floor: Pale Swiss Limestone Arcade & Warm Glowing Chocolatier Windows
    box_obj("ZRH_Ground_Stone", (0.0, 0.0, H_g / 2.0), (W, D, H_g), M["swiss_limestone"], bevel=0.018, parent=hg)
    box_obj("ZRH_Plinth",       (0.0, 0.0, 0.06), (W + 0.04, D + 0.04, 0.12), M["swiss_limestone_dark"], bevel=0.012, parent=hg)

    # Warm glowing chocolatier showcase bays & timber entry door
    for sx, wmat in ((-0.64, M["podium_glass"]), (0.64, M["shop_interior"])):
        box_obj(f"ZRH_ShopF_{sx:.2f}", (sx, -D / 2.0 - 0.008, 0.40), (0.58, 0.04, 0.50), M["nieder_timber"], bevel=0.008, parent=hg)
        box_obj(f"ZRH_ShopG_{sx:.2f}", (sx, -D / 2.0 - 0.020, 0.40), (0.50, 0.022, 0.42), wmat, bevel=0.004, parent=hg)
    box_obj("ZRH_DoorF", (0.0, -D / 2.0 - 0.010, 0.36), (0.34, 0.04, 0.60), M["nieder_timber"], bevel=0.006, parent=hg)
    box_obj("ZRH_DoorG", (0.0, -D / 2.0 - 0.022, 0.40), (0.24, 0.024, 0.44), M["shop_interior"], bevel=0.004, parent=hg)

    # 2. Upper Floor: Charming Swiss Cream Plaster & Dark-Walnut Half-Timbered (Fachwerk) Story!
    z_u = H_g + H_u / 2.0
    box_obj("ZRH_Mid_Timber", (0.0, 0.0, H_g + 0.02), (W + 0.08, D + 0.08, 0.075), M["nieder_timber"], bevel=0.012, parent=hg)
    box_obj("ZRH_Upper_Wall", (0.0, 0.0, z_u), (W + 0.02, D + 0.02, H_u), M["nieder_plaster"], bevel=0.016, parent=hg)
    box_obj("ZRH_Top_Timber", (0.0, 0.0, H_g + H_u + 0.02), (W + 0.10, D + 0.10, 0.075), M["nieder_timber"], bevel=0.012, parent=hg)

    # Crisp Swiss Half-Timbering (Fachwerk) vertical posts, mid rails & diagonal braces on Front & Back!
    for sgn, sfx in ((-1.0, "F"), (1.0, "B")):
        ty = sgn * (D / 2.0 + 0.018)
        # Vertical timber posts
        for px in (-1.04, -0.36, 0.36, 1.04):
            box_obj(f"ZRH_FachV_{sfx}_{px:.2f}", (px, ty, z_u), (0.055, 0.032, H_u + 0.02), M["nieder_timber"], bevel=0.005, parent=hg)
        # Horizontal timber sill beam
        box_obj(f"ZRH_FachH_{sfx}", (0.0, ty, H_g + 0.24), (W + 0.04, 0.032, 0.048), M["nieder_timber"], bevel=0.005, parent=hg)
        # Diagonal half-timber corner braces!
        for bx, ang in ((-0.92, -32.0), (0.92, 32.0)):
            box_obj(f"ZRH_FachD_{sfx}_{bx:.2f}", (bx, ty, H_g + 0.13), (0.042, 0.028, 0.24), M["nieder_timber"], bevel=0.004, rotation=(0.0, math.radians(ang), 0.0), parent=hg)

    # Side half-timbering facing Road B (+X)
    for py in (-0.50, 0.0, 0.50):
        box_obj(f"ZRH_SideFachV_{py:.2f}", (W / 2.0 + 0.018, py, z_u), (0.032, 0.055, H_u + 0.02), M["nieder_timber"], bevel=0.005, parent=hg)
    box_obj("ZRH_SideFachH", (W / 2.0 + 0.018, 0.0, H_g + 0.24), (0.032, D + 0.04, 0.048), M["nieder_timber"], bevel=0.005, parent=hg)

    # 3 Upper Swiss Windows with Forest-Green Shutters & Red Geranium Window Flower Boxes (Front & Back)!
    for wi, wx in enumerate((-0.70, 0.0, 0.70)):
        wmat = M["window_lit_warm"] if wi != 1 else M["window_lit_soft"]
        for sgn, sfx in ((-1.0, "F"), (1.0, "B")):
            wy = sgn * (D / 2.0 + 0.020)
            box_obj(f"ZRH_UWinF_{sfx}_{wi}", (wx, wy, z_u + 0.10), (0.32, 0.032, 0.42), M["nieder_timber"], bevel=0.006, parent=hg)
            box_obj(f"ZRH_UWinG_{sfx}_{wi}", (wx, wy + sgn * 0.012, z_u + 0.10), (0.24, 0.020, 0.34), wmat if sfx == "F" else M["window_lit_soft"], bevel=0.003, parent=hg)
            # Forest-green traditional Swiss wooden shutters flanking each window!
            for sh_s in (-1.0, 1.0):
                box_obj(f"ZRH_Shutter_{sfx}_{wi}_{sh_s:.0f}", (wx + sh_s * 0.22, wy + sgn * 0.008, z_u + 0.10), (0.11, 0.024, 0.41), M["shutter_green"], bevel=0.005, parent=hg)
            # Charming Geranium Window Flower Box on sill!
            box_obj(f"ZRH_FBox_{sfx}_{wi}", (wx, wy + sgn * 0.042, z_u - 0.13), (0.36, 0.08, 0.07), M["alpine_wood"], bevel=0.008, parent=hg)
            for gi, dx in enumerate((-0.11, 0.0, 0.11)):
                sphere_obj(f"ZRH_Geranium_{sfx}_{wi}_{gi}", (wx + dx, wy + sgn * 0.046, z_u - 0.075), (0.048, 0.042, 0.040), M["swiss_red"] if gi != 1 else M["foliage_green"], subdivisions=2, parent=hg)

    # Right Side Elevation Windows + Geranium Box facing Road B
    box_obj("ZRH_SideWin_U", (W / 2.0 + 0.020, 0.0, z_u + 0.10), (0.032, 0.34, 0.42), M["nieder_timber"], bevel=0.006, parent=hg)
    box_obj("ZRH_SideGl_U",  (W / 2.0 + 0.030, 0.0, z_u + 0.10), (0.020, 0.26, 0.34), M["window_lit_warm"], bevel=0.003, parent=hg)
    for sh_s in (-1.0, 1.0):
        box_obj(f"ZRH_SideShut_{sh_s:.0f}", (W / 2.0 + 0.024, sh_s * 0.23, z_u + 0.10), (0.024, 0.11, 0.41), M["shutter_green"], bevel=0.005, parent=hg)
    box_obj("ZRH_SideFBox", (W / 2.0 + 0.056, 0.0, z_u - 0.13), (0.08, 0.36, 0.07), M["alpine_wood"], bevel=0.008, parent=hg)
    for gi, dy in enumerate((-0.10, 0.0, 0.10)):
        sphere_obj(f"ZRH_SideGer_{gi}", (W / 2.0 + 0.062, dy, z_u - 0.075), 0.044, M["swiss_red"], subdivisions=2, parent=hg)
    box_obj("ZRH_SideWin_G", (W / 2.0 + 0.008, 0.0, 0.40), (0.036, 0.50, 0.46), M["nieder_timber"], bevel=0.006, parent=hg)
    box_obj("ZRH_SideGl_G",  (W / 2.0 + 0.018, 0.0, 0.40), (0.020, 0.42, 0.38), M["podium_glass"], bevel=0.003, parent=hg)

    # 3. Steeply Pitched Terracotta Tiled Swiss Gable Roof + Dormers + SWISS CROSS FLAG (z = 1.76 .. 2.34)!
    z_r = H_g + H_u + 0.05
    # Two pitched terracotta roof slopes + cream plaster gable end triangles
    for sgn, ang in ((-1.0, 38.0), (1.0, -38.0)):
        box_obj(
            f"ZRH_RoofSlope_{sgn:.0f}",
            (0.0, sgn * 0.31, z_r + 0.27),
            (W + 0.18, 0.78, 0.075),
            M["terracotta_roof"],
            bevel=0.012,
            rotation=(math.radians(ang), 0.0, 0.0),
            parent=hg,
        )
    box_obj("ZRH_RoofRidge", (0.0, 0.0, z_r + 0.51), (W + 0.18, 0.10, 0.08), M["terracotta_roof"], bevel=0.014, parent=hg)
    # Gable end triangular infill walls on Left (-X) & Right (+X)
    for sx in (-W / 2.0 + 0.02, W / 2.0 - 0.02):
        bm = bmesh.new()
        v0 = bm.verts.new((sx, -D / 2.0, z_r))
        v1 = bm.verts.new((sx,  D / 2.0, z_r))
        v2 = bm.verts.new((sx,  0.0, z_r + 0.50))
        f = bm.faces.new([v0, v1, v2] if sx > 0 else [v1, v0, v2])
        bmesh.ops.recalc_face_normals(bm, faces=[f])
        create_mesh_object(f"ZRH_GableEnd_{sx:.2f}", bm, M["nieder_plaster"], parent=hg, smooth=False)
        box_obj(f"ZRH_GableWin_{sx:.2f}", (sx + (0.01 if sx > 0 else -0.01), 0.0, z_r + 0.18), (0.03, 0.20, 0.20), M["window_lit_soft"], bevel=0.004, parent=hg)

    # Charming Attic Dormer Windows (Front & Back) + Stone Chimney
    for dx in (-0.52, 0.52):
        for sgn, sfx in ((-1.0, "F"), (1.0, "B")):
            box_obj(f"ZRH_Dormer_{sfx}_{dx:.2f}", (dx, sgn * 0.30, z_r + 0.24), (0.28, 0.24, 0.22), M["nieder_plaster"], bevel=0.008, parent=hg)
            box_obj(f"ZRH_DormCap_{sfx}_{dx:.2f}", (dx, sgn * 0.30, z_r + 0.37), (0.34, 0.28, 0.05), M["terracotta_roof"], bevel=0.008, parent=hg)
            box_obj(f"ZRH_DormGl_{sfx}_{dx:.2f}", (dx, sgn * 0.42, z_r + 0.24), (0.16, 0.02, 0.14), M["window_lit_warm"], bevel=0.003, parent=hg)
    box_obj("ZRH_Chimney", (-0.40, 0.14, z_r + 0.52), (0.18, 0.18, 0.30), M["swiss_limestone_dark"], bevel=0.010, parent=hg)

    # Tiny Iconic Red-and-White SWISS CROSS FLAG projecting cleanly from upper front facade!
    fl_g = make_empty("ZRH_Swiss_Flag", location=(0.36, -D / 2.0 - 0.02, H_g + 0.72), parent=hg)
    fl_g.rotation_euler = (math.radians(-32.0), 0.0, math.radians(-18.0))
    cyl_obj("Swiss_FlagPole", (0.0, -0.18, 0.0), 0.010, 0.38, M["metal_light"], vertices=8, rotation=(math.radians(90), 0, 0), parent=fl_g)
    box_obj("Swiss_FlagRed",    (0.0, -0.26, -0.095), (0.018, 0.19, 0.19), M["swiss_red"], bevel=0.003, parent=fl_g)
    box_obj("Swiss_CrossV",     (0.0, -0.26, -0.095), (0.024, 0.042, 0.125), M["swiss_white"], bevel=0.002, parent=fl_g)
    box_obj("Swiss_CrossH",     (0.0, -0.26, -0.095), (0.024, 0.125, 0.042), M["swiss_white"], bevel=0.002, parent=fl_g)

    # 4. Rich Burgundy Awning (outer edge y_local = -0.72 -> y_world = -0.92 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["burgundy_awning"] if si % 2 == 0 else M["nieder_plaster"]
        box_obj(f"ZRH_Awning_{si}", (sx, -D / 2.0 - 0.10, H_g - 0.08), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Alpine Wood Bistro Tables & Chairs (y_world = -0.88 >= -1.12!)
    for idx, tx in enumerate((-0.62, 0.48)):
        ty = -D / 2.0 - 0.16  # y_local = -0.68 -> y_world = -0.88
        cyl_obj(f"ZRH_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.024, M["alpine_wood"], vertices=16, parent=hg)
        cyl_obj(f"ZRH_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["nieder_timber"], vertices=10, parent=hg)
        # Hot Swiss chocolate mug + chocolate truffle box
        cyl_obj(f"ZRH_HotChoc_{idx}", (tx - 0.030, ty, 0.228), 0.020, 0.046, M["swiss_red"], vertices=10, parent=hg)
        box_obj(f"ZRH_ChocBox_{idx}", (tx + 0.032, ty, 0.218), (0.056, 0.040, 0.020), M["swiss_gold"], bevel=0.004, parent=hg)
        for dx in (-0.130, 0.130):
            cyl_obj(f"ZRH_Chair_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, M["alpine_wood"], vertices=12, parent=hg)
            box_obj(f"ZRH_ChairBack_{idx}_{dx:.2f}", (tx + dx + (-0.026 if dx < 0 else 0.026), ty, 0.18), (0.016, 0.068, 0.09), M["alpine_wood"], bevel=0.004, parent=hg)

    # 5. Back Elevation 360° Courtyard Details
    box_obj("ZRH_BackDoorF", (0.0, D / 2.0 + 0.018, 0.34), (0.36, 0.04, 0.60), M["nieder_timber"], bevel=0.006, parent=hg)
    box_obj("ZRH_BackDoor",  (0.0, D / 2.0 + 0.026, 0.34), (0.28, 0.03, 0.52), M["shutter_green"], bevel=0.004, parent=hg)
    for ax in (-0.68, 0.68):
        box_obj(f"ZRH_BackWinG_{ax:.2f}", (ax, D / 2.0 + 0.012, 0.42), (0.36, 0.036, 0.36), M["window_lit_soft"], bevel=0.006, parent=hg)
        box_obj(f"ZRH_BackPlanter_{ax:.2f}", (ax, D / 2.0 + 0.09, 0.10), (0.40, 0.14, 0.14), M["alpine_wood"], bevel=0.010, parent=hg)
        for gi, dx in enumerate((-0.12, 0.0, 0.12)):
            sphere_obj(f"ZRH_BackGer_{ax:.2f}_{gi}", (ax + dx, D / 2.0 + 0.09, 0.20), 0.046, M["swiss_red"], subdivisions=2, parent=hg)

    # 6. Crisp Zurich Signboards (ALL via sign_box!)
    sign_box("Sign_ZRH_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.11), (1.16, 0.068, 0.27), M["zrh_main_sign"], M["swiss_gold"], face_axis="y", parent=hg)
    sign_box("Sign_ZRH_Choc", (W / 2.0 + 0.048, 0.0, H_g + 0.05),  (0.068, 0.68, 0.25), M["zrh_choc_sign"], M["swiss_gold"], face_axis="x", parent=hg)
    sign_box("Sign_ZRH_Cafe", (-W / 2.0 - 0.24, -D / 2.0 + 0.04, H_g + 0.44), (0.48, 0.068, 0.24), M["zrh_cafe_sign"], M["metal_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.38, H_g + 0.50):
        box_obj(f"Sign_Cafe_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.10, 0.024, 0.024), M["metal_dark"], bevel=0.004, parent=hg)
    sign_box("Sign_ZRH_Back", (0.0, D / 2.0 + 0.055, H_g + 0.08), (0.76, 0.065, 0.24), M["zrh_back_sign"], M["swiss_gold"], face_axis="y", parent=hg)

    # 7. Four Wrought-Iron Old-Town Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.062, 0.062, 0.082), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.040, 0.022, M["metal_dark"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.030, 0.020, M["metal_dark"], vertices=8, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Zurich Street Features: VBZ Right-Side Shelter, SBB 'S' Totem, Alpine Spruce & Birch
# ---------------------------------------------------------------------------
def build_zurich_street_features(root, M):
    fg = make_empty("Zurich_Street_Features", parent=root)

    # 1. Sleek Swiss Glass-and-Blue VBZ Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    shg = make_empty("ZRH_VBZ_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["vbz_blue"], vertices=12, parent=shg)
    box_obj("Shelter_Canopy",   (0.0, -0.01, 0.89), (1.42, 0.60, 0.052), M["swiss_white"], bevel=0.016, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_BlueBand", (0.0,  0.26, 0.88), (1.42, 0.06, 0.072), M["vbz_blue"], bevel=0.010, parent=shg)
    box_obj("Shelter_GlassSide", (-0.64, 0.0, 0.46), (0.024, 0.44, 0.72), M["pa_glass"], bevel=0.004, parent=shg)
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["vbz_blue"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["alpine_wood"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["vbz_blue"], bevel=0.005, parent=shg)

    # 2. Crisp Blue-and-Red Swiss SBB/VBZ Totem ('S') at (-2.12, -0.94)
    mg = make_empty("ZRH_SBB_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["vbz_blue"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["swiss_red"], face_axis="y", parent=mg)

    # 3. Swiss Ticket/Snack Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["swiss_white"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["swiss_red"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Alpine Spruce (pine) & White-Bark Birch Trees — crisp Swiss alpine greenery!
    spruce_mats = [M["spruce_dark"], M["spruce_mid"], M["foliage_green"]]
    birch_mats = [M["foliage_light"], M["foliage_green"]]
    build_tree_generic("Tree_Spruce_Boulevard", (-2.55, -3.35, 0.0), 0.98, M["tree_bark"], spruce_mats, M, fg, seed=4101, style="pine")
    build_tree_generic("Tree_Birch_BackPlaza",  (-3.36, -0.18, 0.0), 0.94, M["birch_bark"], birch_mats, M, fg, seed=4102, style="round")
    build_tree_generic("Tree_Spruce_RightFront", ( 3.44, -3.32, 0.0), 0.84, M["tree_bark"], spruce_mats, M, fg, seed=4103, style="pine")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_zurich_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_zurich_textures()
    M = create_zurich_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=4144, bush_accent_mat=M["swiss_red"])
    build_grossmunster_twin_towers(root, M)
    build_fraumunster_spire(root, M)
    build_niederdorf_chocolatier(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["vbz_blue"],
        portal_accent_mat=M["swiss_red"],
        flower_mats=[M["swiss_red"], M["swiss_white"], M["swiss_red"]],
        seed=4145,
    )
    build_zurich_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["vbz_blue"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Zurich Vehicles:
    #   - Sleek Silver-White Swiss Taxi (Anim_Car_Taxi)
    #   - Swiss Post Bright Yellow-and-Red PostAuto / Delivery Van (Anim_Car_KeiVan)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_silver"], M["swiss_white"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["post_yellow"], M["swiss_red"],   M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.18, 2.02, 5.75), loc2=(1.64, 2.52, 4.55))

    setup_studio_and_export(
        root,
        city_slug="zurich",
        opts=opts,
        sky_top="#6aaee8",
        sky_mid="#cce5f8",
        sky_bot="#f3f1eb",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_zurich_diorama()
