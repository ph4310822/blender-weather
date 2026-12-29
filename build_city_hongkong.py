"""Hong Kong (香港) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Bank of China Tower (香港中银大厦) — I.M. Pei's iconic 4-quadrant interlocking stepped triangular
                glass prism tower (z = 0..5.40) with bold white-silver diagonal X-bracing steel trusses, glowing
                office window bands, twin rooftop broadcast masts (z ≈ 5.92), and Victoria Harbour cyan/magenta LED spines
  - Back-Right: Tsim Sha Tsui Victoria Harbour Clock Tower (尖沙咀前九广铁路百年钟楼) — Edwardian terracotta red-brick
                & white-granite corner-quoin square tower (z = 0..3.82) on a turquoise harbour-edge promenade deck,
                4 crisp round glowing 10:10 clock faces, arched belfry & oxidized-copper green cupola dome with gold spire
  - Front-Ctr:  Mong Kok / TST Retro Neon Tong Lau & Cha Chaan Teng (旺角唐楼·香港冰室茶餐厅) — mint-jade & cream
                mosaic Hong Kong shophouse with recessed veranda balconies, warm glowing Cha Chaan Teng counter,
                milk-tea & pineapple-bun tables (y >= -1.12), iconic projecting HK neon signage (香港冰室/茶餐厅/霓虹街/尖沙咀/中环街),
                360° back courtyard detail & 4 swaying crimson lanterns
  - Elevated:   Hong Kong MTR Elevated Train (white + MTR crimson-red stripe) + Bauhinia (洋紫荆) viaduct planters
  - Street:     Hong Kong MTR crimson '港鐵' emblem totem, modern crimson-silver bus shelter on RIGHT sidewalk (3.44, 1.08),
                blooming Hong Kong Bauhinia Trees (香港市花洋紫荆), Hong Kong Crimson-Red & Silver-Top Taxi (香港红的士),
                and Hong Kong Emerald-Green & Cream Ding-Ding / Mini-Bus (香港叮叮绿白小巴)

Outputs:
  models/hongkong.blend, models/hongkong.glb, models/hongkong_preview.png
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


# ---------------------------------------------------------------------------
# Procedural Textures & Native CoreText Hong Kong Neon Signage
# ---------------------------------------------------------------------------
def make_clock_face_image(name="Tex_HK_Clock_Face"):
    """Crisp Edwardian TST Clock Tower illuminated ivory dial with 12 bold hour ticks & 10:10 hands."""
    w, h = 256, 256
    img = np.zeros((h, w, 4), dtype=np.float32)
    img[..., :3] = (0.18, 0.16, 0.14)
    img[..., 3] = 1.0
    # Outer dark bronze rim & warm illuminated white-ivory clock face
    draw_circle(img, 0.50, 0.50, 0.49, (0.76, 0.62, 0.28))
    draw_circle(img, 0.50, 0.50, 0.44, (0.99, 0.98, 0.92))
    draw_circle(img, 0.50, 0.50, 0.40, (0.92, 0.90, 0.84))
    draw_circle(img, 0.50, 0.50, 0.38, (0.99, 0.98, 0.94))

    dark = (0.10, 0.12, 0.18)
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        r_m = 0.32
        cx = 0.50 + math.cos(ang) * r_m
        cy = 0.50 + math.sin(ang) * r_m
        rad = 0.036 if k % 3 == 0 else 0.022
        draw_circle(img, cx, cy, rad, dark)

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

    # Classic 10:10 showcase clock hands
    draw_seg(0.50, 0.50, 0.50 - 0.18, 0.50 + 0.12, 0.024, dark)
    draw_seg(0.50, 0.50, 0.50 + 0.25, 0.50 + 0.14, 0.017, dark)
    draw_circle(img, 0.50, 0.50, 0.044, (0.76, 0.58, 0.22))
    return numpy_to_blender_image(name, img)


def generate_hongkong_textures():
    textures = generate_common_textures(seed=852, sidewalk_tint=(0.80, 0.81, 0.80))
    textures["hk_clock"] = make_clock_face_image("Tex_HK_Clock_Face")

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 香港冰室
    textures["hk_main_sign"] = make_cjk_sign_image(
        "Tex_HK_Main_Sign",
        "香港冰室",
        bg_hex="#0d4a40",
        fg_hex="#ffe894",
        border_hex="#ebb944",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Neon (Mat_PA_Sign): 茶餐厅
    textures["hk_vert_sign"] = make_cjk_sign_image(
        "Tex_HK_Vert_Sign",
        "茶餐厅",
        bg_hex="#c21462",
        fg_hex="#ffe662",
        border_hex="#ff70b8",
        width=192,
        height=480,
        vertical=True,
        font_style="sans",
    )
    # 3. Upper Projecting Neon (Mat_Neon_Cyan): 霓虹街
    textures["hk_cyan_sign"] = make_cjk_sign_image(
        "Tex_HK_Cyan_Sign",
        "霓虹街",
        bg_hex="#0c1e42",
        fg_hex="#68f4ff",
        border_hex="#36e2ff",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 尖沙咀
    textures["hk_side_sign"] = make_cjk_sign_image(
        "Tex_HK_Side_Sign",
        "尖沙咀",
        bg_hex="#a61642",
        fg_hex="#fff2d6",
        border_hex="#ff7a9e",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 中环街
    textures["hk_back_sign"] = make_cjk_sign_image(
        "Tex_HK_Back_Sign",
        "中环街",
        bg_hex="#2c1759",
        fg_hex="#fff3c4",
        border_hex="#b670ff",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 6. Hong Kong MTR Crimson Emblem Totem (Mat_Metro_Logo): 港鐵
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_HK_MTR",
        "港鐵",
        bg_hex="#b81424",
        fg_hex="#ffffff",
        border_hex="#f5f5f7",
    )
    return textures


def create_hongkong_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#ba784c", soil_dark_hex="#5d4b44", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Refine BOC Tower glass to sleek Victoria Harbour sapphire-silver curtain glass
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#275b85"),
        roughness=0.13,
        metallic=0.28,
        specular=0.82,
        coat=0.58,
    )
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#eef2f8"),
        roughness=0.24,
        metallic=0.62,
        specular=0.72,
    )

    M.update({
        # Bank of China Central Granite Podium
        "boc_granite": make_mat("Mat_HK_BOC_Granite", hex_col("#c8ced6"), roughness=0.58, specular=0.26),
        "boc_granite_dark": make_mat("Mat_HK_BOC_Granite_Dark", hex_col("#6c7684"), roughness=0.62),

        # TST Edwardian Clock Tower & Victoria Harbour Waterfront
        "hk_red_brick": make_mat("Mat_HK_Red_Brick", hex_col("#b04032"), roughness=0.72, specular=0.18),
        "hk_granite_white": make_mat("Mat_HK_Granite_White", hex_col("#efe9dc"), roughness=0.60, specular=0.22),
        "hk_copper_dome": make_mat("Mat_HK_Copper_Dome", hex_col("#3a967e"), roughness=0.38, metallic=0.36, specular=0.50),
        "hk_bronze": make_mat("Mat_HK_Bronze", hex_col("#8a6830"), roughness=0.34, metallic=0.64),
        "hk_harbour_water": make_mat("Mat_HK_Harbour_Water", hex_col("#2498a6"), roughness=0.12, metallic=0.10, specular=0.82, coat=0.65),
        "hk_clock_face": make_mat(
            "Mat_NB_Clock_Face",
            hex_col("#faf6e8"),
            roughness=0.22,
            emission_strength=1.9 if night_mode else 0.16,
            image=textures["hk_clock"],
            image_emission=True,
        ),

        # Mong Kok Tong Lau & Cha Chaan Teng Palette
        "hk_mint_wall": make_mat("Mat_HK_Mint_Wall", hex_col("#7ac4aa"), roughness=0.56, specular=0.22),
        "hk_mint_soft": make_mat("Mat_HK_Mint_Soft", hex_col("#a6dec8"), roughness=0.58),
        "hk_cream_trim": make_mat("Mat_HK_Cream_Trim", hex_col("#f5ecd8"), roughness=0.58),
        "hk_emerald": make_mat("Mat_HK_Emerald_Tile", hex_col("#135e4f"), roughness=0.36, coat=0.25),
        "hk_awning_green": make_mat("Mat_HK_Awning_Green", hex_col("#1b7d62"), roughness=0.54),
        "hk_bun_gold": make_mat("Mat_HK_Bun_Gold", hex_col("#ebb044"), roughness=0.52),
        "hk_milktea": make_mat("Mat_HK_MilkTea", hex_col("#c88446"), roughness=0.34),

        # Signage (exact WebGL emissive contract names!)
        "hk_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#0d4a40"), roughness=0.24, emission_strength=em_sign, image=textures["hk_main_sign"], image_emission=True),
        "hk_vert_sign": make_mat("Mat_PA_Sign", hex_col("#c21462"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["hk_vert_sign"], image_emission=True),
        "hk_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#0c1e42"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["hk_cyan_sign"], image_emission=True),
        "hk_side_sign": make_mat("Mat_Neon_Pink", hex_col("#a61642"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["hk_side_sign"], image_emission=True),
        "hk_back_sign": make_mat("Mat_Neon_Purple", hex_col("#2c1759"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["hk_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#b81424"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Hong Kong Transit & Signature Vehicles
        "mtr_crimson": make_mat("Mat_HK_MTR_Crimson", hex_col("#b81424"), roughness=0.24, metallic=0.18, coat=0.48),
        "hk_taxi_red": make_mat("Mat_HK_Taxi_Red", hex_col("#d41c24"), roughness=0.22, coat=0.58),
        "hk_taxi_silver": make_mat("Mat_HK_Taxi_Silver", hex_col("#e8ecf2"), roughness=0.24, metallic=0.45, coat=0.52),
        "hk_tram_green": make_mat("Mat_HK_Tram_Green", hex_col("#146b48"), roughness=0.24, coat=0.52),
        "hk_tram_cream": make_mat("Mat_HK_Tram_Cream", hex_col("#f7efd8"), roughness=0.28, coat=0.45),

        # Hong Kong City Flower: Blooming Bauhinia (洋紫荆)
        "bauhinia_magenta": make_mat("Mat_HK_Bauhinia_Magenta", hex_col("#d93892"), roughness=0.46),
        "bauhinia_orchid": make_mat("Mat_HK_Bauhinia_Orchid", hex_col("#eb62b2"), roughness=0.48),
        "bauhinia_pink": make_mat("Mat_HK_Bauhinia_Pink", hex_col("#b82476"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Geometry Helpers for Bank of China Prism & Round Clock Discs
# ---------------------------------------------------------------------------
def build_sloped_tri_prism(name, base_tri_2d, z_bottom, z_tops, mat, parent):
    """Build a crisp triangular glass prism with individually sloped top vertex heights."""
    bm = bmesh.new()
    v_bot = [bm.verts.new((x, y, z_bottom)) for (x, y) in base_tri_2d]
    v_top = [bm.verts.new((x, y, zt)) for (x, y), zt in zip(base_tri_2d, z_tops)]
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(v_bot)))
    bm.faces.new(v_top)
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new([v_bot[i], v_bot[j], v_top[j], v_top[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_round_clock_disc(name, center, radius, face_dir, mat, parent, segments=28):
    """Build a true circular UV-mapped clock dial disc facing -Y, +Y, +X, or -X (zero stretching/mirroring)."""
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
        else:  # "-x"
            verts.append(bm.verts.new((cx, cy - ca, cz + sa)))
    bm.verts.ensure_lookup_table()
    face = bm.faces.new(verts)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for k, loop in enumerate(face.loops):
        ang = (k / segments) * 2.0 * math.pi
        u = 0.5 + 0.5 * math.cos(ang)
        v = 0.5 + 0.5 * math.sin(ang)
        loop[uv_layer].uv = (u, v)
    # Orient normal cleanly outward
    expected = {"-y": (0, -1, 0), "+y": (0, 1, 0), "+x": (1, 0, 0), "-x": (-1, 0, 0)}[face_dir]
    face.normal_update()
    if face.normal.x * expected[0] + face.normal.y * expected[1] + face.normal.z * expected[2] < 0:
        bmesh.ops.reverse_faces(bm, faces=[face])
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


# ---------------------------------------------------------------------------
# Landmark #1: Bank of China Tower (香港中银大厦 — I.M. Pei Stepped Glass Prisms)
# ---------------------------------------------------------------------------
def build_bank_of_china_tower(root, M):
    bg = make_empty("Landmark_Bank_Of_China", location=(-2.35, 1.24, 0.0), parent=root)

    # 1. Central Hong Kong Granite Podium & Terraced Water-Garden Step (footprint <= 1.62 -> y_max = 2.05 <= 2.42)
    box_obj("BOC_Plinth_Base",  (0.0, 0.0, 0.08), (1.62, 1.62, 0.16), M["boc_granite_dark"], bevel=0.020, parent=bg)
    box_obj("BOC_Podium_Main",  (0.0, 0.0, 0.30), (1.46, 1.46, 0.32), M["boc_granite"], bevel=0.020, parent=bg)
    box_obj("BOC_Podium_Cap",   (0.0, 0.0, 0.48), (1.50, 1.50, 0.06), M["pa_steel"], bevel=0.012, parent=bg)
    # Glowing Central Atrium Portal Bays on front-left (-Y) and front-right (+X)
    box_obj("BOC_Atrium_Front", (0.0, -0.735, 0.28), (0.86, 0.03, 0.28), M["podium_glass"], bevel=0.006, parent=bg)
    box_obj("BOC_Atrium_Right", (0.735, 0.0, 0.28), (0.03, 0.86, 0.28), M["podium_glass"], bevel=0.006, parent=bg)
    box_obj("BOC_Atrium_Back",  (0.0,  0.735, 0.28), (0.86, 0.03, 0.28), M["podium_glass"], bevel=0.006, parent=bg)
    box_obj("BOC_Atrium_Left",  (-0.735, 0.0, 0.28), (0.03, 0.86, 0.28), M["podium_glass"], bevel=0.006, parent=bg)
    # Subtle granite entrance columns + reflective terrace pool accent
    for sx in (-0.30, 0.0, 0.30):
        box_obj(f"BOC_ColF_{sx:.2f}", (sx, -0.75, 0.28), (0.045, 0.045, 0.30), M["pa_steel"], bevel=0.006, parent=bg)
        box_obj(f"BOC_ColR_{sx:.2f}", (0.75, sx, 0.28), (0.045, 0.045, 0.30), M["pa_steel"], bevel=0.006, parent=bg)
    box_obj("BOC_Terrace_Pool", (0.56, -0.62, 0.175), (0.38, 0.22, 0.03), M["hk_harbour_water"], bevel=0.005, parent=bg)

    # 2. Four Interlocking Stepped Triangular Glass Prisms (I.M. Pei's Iconic Geometry!)
    h = 0.62
    z0 = 0.48
    # Corner vertices of the square tower plan
    SW = (-h, -h)
    SE = ( h, -h)
    NE = ( h,  h)
    NW = (-h,  h)
    CC = (0.0, 0.0)

    # Exact ascending 4-quadrant heights with dramatic 45° diagonal skylight roofs:
    #   Q1 (South, -Y):  outer edge z = 2.02 -> center z = 2.64 (sloped roof faces -Y)
    #   Q2 (West,  -X):  outer edge z = 2.98 -> center z = 3.60 (sloped roof faces -X)
    #   Q3 (East,  +X):  outer edge z = 3.92 -> center z = 4.54 (sloped roof faces +X, hero camera!)
    #   Q4 (North, +Y):  back edge z = 5.36 -> center z = 4.74 (sloped summit skylight faces -Y, hero camera!)
    quads = [
        ("BOC_Q1_South", [SW, SE, CC], [2.02, 2.02, 2.64]),
        ("BOC_Q2_West",  [NW, SW, CC], [2.98, 2.98, 3.60]),
        ("BOC_Q3_East",  [SE, NE, CC], [3.92, 3.92, 4.54]),
        ("BOC_Q4_North", [NE, NW, CC], [5.36, 5.36, 4.74]),
    ]
    for qname, tri, ztops in quads:
        build_sloped_tri_prism(qname, tri, z0, ztops, M["pa_glass"], bg)

    # 3. Bold Crisp White-Silver Structural Steel Exoskeleton & Diagonal X-Bracing Trusses!
    # Every BOC facade is divided into crisp mega-modules with bold diagonal diamond X-bracing.
    r_main = 0.026
    r_diag = 0.021
    r_roof = 0.028

    def add_strut(name, p0, p1, radius=r_diag, mat=None):
        tube_curve(name, [p0, p1], radius, mat or M["pa_steel"], parent=bg, bevel_res=3)

    # Outer 4 vertical corner columns up to the highest quadrant touching each corner
    corner_max_z = {
        "SW": (SW, 2.98),
        "SE": (SE, 3.92),
        "NE": (NE, 5.36),
        "NW": (NW, 5.36),
    }
    for cname, ((cx, cy), cz_top) in corner_max_z.items():
        add_strut(f"BOC_CornerCol_{cname}", (cx, cy, z0), (cx, cy, cz_top), radius=r_main)
    # Central vertical spine
    add_strut("BOC_CenterSpine", (0.0, 0.0, z0), (0.0, 0.0, 4.74), radius=r_main)

    # Helper to apply iconic diamond X-bracing + horizontal mega-beams on any rectangular outer face
    # Offset trusses cleanly outside the glass & window bands (0.020) so trusses always sit proudly in front!
    def truss_outer_face(tag, pA, pB, z_levels, out_normal):
        ox, oy = out_normal[0] * 0.020, out_normal[1] * 0.020
        ax, ay = pA[0] + ox, pA[1] + oy
        bx, by = pB[0] + ox, pB[1] + oy
        mx, my = (ax + bx) * 0.5, (ay + by) * 0.5
        for i in range(len(z_levels)):
            z = z_levels[i]
            add_strut(f"BOC_HBeam_{tag}_{i}", (ax, ay, z), (bx, by, z), radius=r_diag)
        for i in range(len(z_levels) - 1):
            zb, zt = z_levels[i], z_levels[i + 1]
            # Classic I.M. Pei diamond/X structural truss per module!
            add_strut(f"BOC_X1_{tag}_{i}", (ax, ay, zb), (bx, by, zt), radius=r_diag)
            add_strut(f"BOC_X2_{tag}_{i}", (bx, by, zb), (ax, ay, zt), radius=r_diag)
            # Subtle center vertical mullion on alternate levels for crisp architectural scale
            if i % 2 == 0:
                add_strut(f"BOC_V_{tag}_{i}", (mx, my, zb), (mx, my, zt), radius=0.013)

    truss_outer_face("South", SW, SE, [0.48, 1.25, 2.02], (0, -1))
    truss_outer_face("West",  NW, SW, [0.48, 1.31, 2.15, 2.98], (-1, 0))
    truss_outer_face("East",  SE, NE, [0.48, 1.34, 2.20, 3.06, 3.92], (1, 0))
    truss_outer_face("North", NE, NW, [0.48, 1.46, 2.43, 3.41, 4.38, 5.36], (0, 1))

    # Diagonal interior exposed step-walls where taller prisms rise above shorter ones!
    #   1) SE-CC diagonal exposed wall (between Q1 South [2.02..2.64] and Q3 East [3.92..4.54]) -> faces South-West (-X,-Y)
    #   2) SW-CC diagonal exposed wall (between Q1 South [2.02..2.64] and Q2 West [2.98..3.60]) -> faces South-East (+X,-Y)
    #   3) NE-CC diagonal exposed wall (between Q3 East [3.92..4.54] and Q4 North [5.36..4.74]) -> faces South-East (+X,-Y)
    #   4) NW-CC diagonal exposed wall (between Q2 West [2.98..3.60] and Q4 North [5.36..4.74]) -> faces South-West (-X,-Y)
    exposed_diags = [
        ("Diag_SE_Q3", SE, CC, (2.02, 2.64), (3.92, 4.54), (-0.010, -0.010)),
        ("Diag_SW_Q2", SW, CC, (2.02, 2.64), (2.98, 3.60), ( 0.010, -0.010)),
        ("Diag_NE_Q4", NE, CC, (3.92, 4.54), (5.36, 4.74), ( 0.010, -0.010)),
        ("Diag_NW_Q4", NW, CC, (2.98, 3.60), (5.36, 4.74), (-0.010, -0.010)),
    ]
    for tag, p_out, p_cen, (z_lo_o, z_lo_c), (z_hi_o, z_hi_c), (ox, oy) in exposed_diags:
        pA = (p_out[0] + ox, p_out[1] + oy)
        pB = (p_cen[0] + ox, p_cen[1] + oy)
        # Diagonal X-cross on exposed inner glass face!
        add_strut(f"BOC_{tag}_D1", (pA[0], pA[1], z_lo_o), (pB[0], pB[1], z_hi_c), radius=r_diag)
        add_strut(f"BOC_{tag}_D2", (pB[0], pB[1], z_lo_c), (pA[0], pA[1], z_hi_o), radius=r_diag)
        z_mid_o = 0.5 * (z_lo_o + z_hi_o)
        z_mid_c = 0.5 * (z_lo_c + z_hi_c)
        add_strut(f"BOC_{tag}_Mid", (pA[0], pA[1], z_mid_o), (pB[0], pB[1], z_mid_c), radius=0.016)

    # Frame all 4 sloped 45° skylight roofs with crisp silver steel beams & central skylight mullion!
    for idx, (qname, tri, ztops) in enumerate(quads):
        pts3 = [(p[0], p[1], z + 0.012) for p, z in zip(tri, ztops)]
        for ei in range(3):
            add_strut(f"BOC_RoofRim_{idx}_{ei}", pts3[ei], pts3[(ei + 1) % 3], radius=r_roof)
        # Center mullion bisecting the triangular skylight roof
        mid_outer = (
            0.5 * (pts3[0][0] + pts3[1][0]),
            0.5 * (pts3[0][1] + pts3[1][1]),
            0.5 * (pts3[0][2] + pts3[1][2]),
        )
        add_strut(f"BOC_RoofSpine_{idx}", mid_outer, pts3[2], radius=0.016)

    # 4. Victoria Harbour Night Light Show Diagonal Neon LED Spines!
    # Signature BOC Hong Kong skyline outline in cyan, magenta & crown glow!
    led_edges = [
        ("BOC_LED_Crown0", (NE[0] * 1.02, NE[1] * 1.02, 5.38), (NW[0] * 1.02, NW[1] * 1.02, 5.38), M["bamboo_crown"]),
        ("BOC_LED_Crown1", (NE[0] * 1.02, NE[1] * 1.02, 5.38), (0.0, 0.0, 4.76), M["bamboo_crown"]),
        ("BOC_LED_Crown2", (NW[0] * 1.02, NW[1] * 1.02, 5.38), (0.0, 0.0, 4.76), M["bamboo_crown"]),
        ("BOC_LED_EastRim0", (SE[0] * 1.02, SE[1] * 1.02, 3.94), (NE[0] * 1.02, NE[1] * 1.02, 3.94), M["cbd_led_cyan"]),
        ("BOC_LED_EastRim1", (SE[0] * 1.02, SE[1] * 1.02, 3.94), (0.0, 0.0, 4.56), M["cbd_led_cyan"]),
        ("BOC_LED_SouthRim0", (SW[0] * 1.02, SW[1] * 1.02, 2.04), (SE[0] * 1.02, SE[1] * 1.02, 2.04), M["cbd_led_magenta"]),
        ("BOC_LED_SouthRim1", (SW[0] * 1.02, SW[1] * 1.02, 2.04), (0.0, 0.0, 2.66), M["cbd_led_magenta"]),
        # Iconic diagonal diamond LED chevrons on hero East & South facades
        ("BOC_LED_EastX1", (h + 0.022, -h, 2.20), (h + 0.022,  h, 3.06), M["cbd_led_cyan"]),
        ("BOC_LED_EastX2", (h + 0.022,  h, 2.20), (h + 0.022, -h, 3.06), M["cbd_led_cyan"]),
        ("BOC_LED_EastX3", (h + 0.022, -h, 3.06), (h + 0.022,  h, 3.92), M["cbd_led_magenta"]),
        ("BOC_LED_EastX4", (h + 0.022,  h, 3.06), (h + 0.022, -h, 3.92), M["cbd_led_magenta"]),
        ("BOC_LED_SouthX1", (-h, -h - 0.022, 1.25), (h, -h - 0.022, 2.02), M["cbd_led_cyan"]),
        ("BOC_LED_SouthX2", ( h, -h - 0.022, 1.25), (-h, -h - 0.022, 2.02), M["cbd_led_cyan"]),
        ("BOC_LED_NorthX1", ( h,  h + 0.022, 3.41), (-h,  h + 0.022, 4.38), M["cbd_led_cyan"]),
        ("BOC_LED_NorthX2", (-h,  h + 0.022, 3.41), ( h,  h + 0.022, 4.38), M["cbd_led_magenta"]),
    ]
    for lname, lp0, lp1, lmat in led_edges:
        add_strut(lname, lp0, lp1, radius=0.017, mat=lmat)

    # 5. Glowing Warm Office Window Bands across all 4 quadrants (recessed cleanly behind X-truss!)
    rng = random.Random(8521)
    win_specs = [
        # (axis, coord_fixed, z_min, z_max, span_half)
        ("-y", -h - 0.002, 0.72, 1.88, 0.46),
        ("-x", -h - 0.002, 0.72, 2.82, 0.46),
        ("+x",  h + 0.002, 0.72, 3.76, 0.46),
        ("+y",  h + 0.002, 0.72, 5.18, 0.46),
    ]
    for face_tag, fixed_v, z_lo, z_hi, span in win_specs:
        z_cur = z_lo
        row_i = 0
        while z_cur < z_hi:
            for seg_i, offs in enumerate((-0.26, 0.0, 0.26)):
                if rng.random() < 0.62:
                    wmat = M["window_lit_warm"] if (row_i + seg_i) % 2 == 0 else M["window_lit_soft"]
                    if face_tag in ("-y", "+y"):
                        box_obj(f"BOC_Win_{face_tag}_{row_i}_{seg_i}", (offs, fixed_v, z_cur), (0.19, 0.009, 0.064), wmat, bevel=0.002, parent=bg)
                    else:
                        box_obj(f"BOC_Win_{face_tag}_{row_i}_{seg_i}", (fixed_v, offs, z_cur), (0.009, 0.19, 0.064), wmat, bevel=0.002, parent=bg)
            z_cur += 0.24
            row_i += 1

    # 6. Twin Iconic Slender Broadcast Masts rising from summit ridge to z ≈ 5.95!
    for m_i, mx in enumerate((-0.24, 0.24)):
        my = h - 0.08
        cyl_obj(f"BOC_MastBase_{m_i}", (mx, my, 5.45), 0.042, 0.28, M["pa_steel_dark"], vertices=12, radius2=0.028, parent=bg)
        cyl_obj(f"BOC_MastMid_{m_i}",  (mx, my, 5.68), 0.026, 0.28, M["pa_steel"], vertices=10, radius2=0.015, parent=bg)
        cyl_obj(f"BOC_MastBand_{m_i}", (mx, my, 5.74), 0.024, 0.06, M["mtr_crimson"], vertices=10, parent=bg)
        cyl_obj(f"BOC_MastTip_{m_i}",  (mx, my, 5.87), 0.014, 0.20, M["pa_steel_dark"], vertices=8, radius2=0.006, parent=bg)
        # Delicate horizontal antenna cross-arms
        box_obj(f"BOC_MastArm_{m_i}",  (mx, my, 5.68), (0.16, 0.016, 0.016), M["pa_steel_dark"], bevel=0.003, parent=bg)
        sphere_obj(f"BOC_MastBeacon_{m_i}", (mx, my, 5.98), 0.026, M["bamboo_crown"], subdivisions=2, parent=bg)

    return bg


# ---------------------------------------------------------------------------
# Landmark #2: Tsim Sha Tsui Victoria Harbour Clock Tower (尖沙咀百年钟楼)
# ---------------------------------------------------------------------------
def build_tst_clock_tower(root, M):
    # Centered at (0.26, 1.48, 0.0), footprint 1.48 x 1.44 -> y_max = 2.20 <= 2.42, clear of viaduct & BOC & Tong Lau!
    tg = make_empty("Landmark_TST_Clock_Tower", location=(0.26, 1.48, 0.0), parent=root)

    # 1. Stepped Victoria Harbour Waterfront Stone Promenade & Shimmering Turquoise Pool!
    box_obj("TST_Promenade_Base", (0.0, 0.0, 0.055), (1.48, 1.42, 0.11), M["hk_granite_white"], bevel=0.018, parent=tg)
    # Recessed turquoise harbour-edge water basin wrapping the front & right sides
    box_obj("TST_Pool_Frame", (0.08, -0.08, 0.115), (1.28, 1.22, 0.045), M["boc_granite"], bevel=0.010, parent=tg)
    box_obj("TST_Harbour_Pool", (0.10, -0.10, 0.132), (1.16, 1.10, 0.026), M["hk_harbour_water"], bevel=0.004, parent=tg)
    # Waterfront promenade stone bollards along the front-right edge
    for b_i, (bx, by) in enumerate(((-0.62, -0.62), (-0.18, -0.62), (0.26, -0.62), (0.64, -0.62), (0.64, -0.16), (0.64, 0.30))):
        cyl_obj(f"TST_Bollard_{b_i}", (bx, by, 0.18), 0.026, 0.14, M["hk_granite_white"], vertices=10, parent=tg)

    # 2. Classical Edwardian Rusticated Granite Plinth Base (z = 0.12 .. 0.78)
    box_obj("TST_Base_Step",    (0.0, 0.0, 0.20), (0.94, 0.94, 0.16), M["hk_granite_white"], bevel=0.016, parent=tg)
    box_obj("TST_Base_Block",   (0.0, 0.0, 0.50), (0.82, 0.82, 0.48), M["hk_granite_white"], bevel=0.018, parent=tg)
    box_obj("TST_Base_Cornice", (0.0, 0.0, 0.76), (0.92, 0.92, 0.09), M["hk_granite_white"], bevel=0.018, parent=tg)
    # Arched entrance portals on all 4 sides with warm heritage lighting
    for side_tag, loc, dims in (
        ("F", (0.0, -0.415, 0.46), (0.26, 0.035, 0.34)),
        ("B", (0.0,  0.415, 0.46), (0.26, 0.035, 0.34)),
        ("R", ( 0.415, 0.0, 0.46), (0.035, 0.26, 0.34)),
        ("L", (-0.415, 0.0, 0.46), (0.035, 0.26, 0.34)),
    ):
        box_obj(f"TST_PortalFrame_{side_tag}", loc, dims, M["hk_bronze"], bevel=0.008, parent=tg)
        inner_d = (dims[0] * 0.76, dims[1] + 0.01, dims[2] * 0.80) if side_tag in ("F", "B") else (dims[0] + 0.01, dims[1] * 0.76, dims[2] * 0.80)
        box_obj(f"TST_PortalGlow_{side_tag}", loc, inner_d, M["window_lit_warm"], bevel=0.004, parent=tg)

    # 3. Terracotta Red-Brick Square Shaft + White-Granite Corner Quoins (z = 0.80 .. 2.46)
    shaft_w = 0.70
    box_obj("TST_Brick_Shaft", (0.0, 0.0, 1.63), (shaft_w, shaft_w, 1.66), M["hk_red_brick"], bevel=0.016, parent=tg)

    # Signature Edwardian white-granite alternating corner quoins up all 4 corners!
    for qi in range(11):
        qz = 0.88 + qi * 0.145
        long_x = (qi % 2 == 0)
        qx_w = 0.15 if long_x else 0.10
        qy_w = 0.10 if long_x else 0.15
        for cx in (-1.0, 1.0):
            for cy in (-1.0, 1.0):
                px = cx * (shaft_w * 0.5 - qx_w * 0.5 + 0.018)
                py = cy * (shaft_w * 0.5 - qy_w * 0.5 + 0.018)
                box_obj(f"TST_Quoin_{qi}_{cx:.0f}_{cy:.0f}", (px, py, qz), (qx_w, qy_w, 0.092), M["hk_granite_white"], bevel=0.008, parent=tg)

    # Horizontal white granite mid-shaft belt course & recessed Edwardian bronze-framed lancet windows on all 4 sides
    box_obj("TST_Mid_Belt", (0.0, 0.0, 1.62), (shaft_w + 0.09, shaft_w + 0.09, 0.075), M["hk_granite_white"], bevel=0.014, parent=tg)
    for wz in (1.22, 2.02):
        for tag, loc, dims, sill_d in (
            ("F", (0.0, -shaft_w / 2.0 - 0.008, wz), (0.18, 0.030, 0.31), (0.24, 0.055, 0.042)),
            ("B", (0.0,  shaft_w / 2.0 + 0.008, wz), (0.18, 0.030, 0.31), (0.24, 0.055, 0.042)),
            ("R", ( shaft_w / 2.0 + 0.008, 0.0, wz), (0.030, 0.18, 0.31), (0.055, 0.24, 0.042)),
            ("L", (-shaft_w / 2.0 - 0.008, 0.0, wz), (0.030, 0.18, 0.31), (0.055, 0.24, 0.042)),
        ):
            box_obj(f"TST_ShaftFrame_{tag}_{wz:.2f}", loc, dims, M["hk_bronze"], bevel=0.005, parent=tg)
            inner_d = (0.12, 0.038, 0.24) if tag in ("F", "B") else (0.038, 0.12, 0.24)
            box_obj(f"TST_ShaftWin_{tag}_{wz:.2f}", loc, inner_d, M["window_lit_soft"], bevel=0.004, parent=tg)
            # Crisp bronze cross-mullion bar inside each Edwardian window
            mull_d = (0.13, 0.044, 0.018) if tag in ("F", "B") else (0.044, 0.13, 0.018)
            box_obj(f"TST_ShaftMull_{tag}_{wz:.2f}", loc, mull_d, M["hk_bronze"], bevel=0.002, parent=tg)
            box_obj(f"TST_ShaftKey_{tag}_{wz:.2f}", (loc[0], loc[1], wz + 0.165), sill_d, M["hk_granite_white"], bevel=0.008, parent=tg)
            box_obj(f"TST_ShaftSill_{tag}_{wz:.2f}", (loc[0], loc[1], wz - 0.165), sill_d, M["hk_granite_white"], bevel=0.008, parent=tg)

    # 4. Projecting Granite Balcony & Clock Chamber (z = 2.46 .. 3.16)
    box_obj("TST_Balc_Slab",    (0.0, 0.0, 2.48), (0.94, 0.94, 0.095), M["hk_granite_white"], bevel=0.018, parent=tg)
    box_obj("TST_Balc_Rail",    (0.0, 0.0, 2.57), (0.90, 0.90, 0.085), M["hk_granite_white"], bevel=0.014, parent=tg)
    # Four decorative Edwardian corner urn pillars on balcony corners
    for cx in (-0.41, 0.41):
        for cy in (-0.41, 0.41):
            box_obj(f"TST_UrnBase_{cx:.2f}_{cy:.2f}", (cx, cy, 2.66), (0.10, 0.10, 0.12), M["hk_granite_white"], bevel=0.010, parent=tg)
            sphere_obj(f"TST_UrnTop_{cx:.2f}_{cy:.2f}", (cx, cy, 2.75), 0.046, M["hk_granite_white"], subdivisions=2, parent=tg)

    # Clock chamber (red-brick core with wide granite classical pilaster corners)
    cw = 0.72
    box_obj("TST_Clock_Chamber", (0.0, 0.0, 2.84), (cw, cw, 0.64), M["hk_red_brick"], bevel=0.014, parent=tg)
    for cx in (-0.33, 0.33):
        for cy in (-0.33, 0.33):
            box_obj(f"TST_ClkPilaster_{cx:.2f}_{cy:.2f}", (cx, cy, 2.84), (0.12, 0.12, 0.64), M["hk_granite_white"], bevel=0.012, parent=tg)

    # 4 Crisp Glowing Round 10:10 Clock Faces on all 4 sides!
    clk_z = 2.86
    clk_r = 0.21
    for face_dir, pos, ring_rot in (
        ("-y", (0.0, -cw / 2.0 - 0.022, clk_z), (math.radians(90), 0.0, 0.0)),
        ("+y", (0.0,  cw / 2.0 + 0.022, clk_z), (math.radians(90), 0.0, 0.0)),
        ("+x", ( cw / 2.0 + 0.022, 0.0, clk_z), (0.0, math.radians(90), 0.0)),
        ("-x", (-cw / 2.0 - 0.022, 0.0, clk_z), (0.0, math.radians(90), 0.0)),
    ):
        # Sculpted white-granite & bronze circular clock housing bezel
        cyl_obj(f"TST_ClkRimG_{face_dir}", pos, clk_r + 0.036, 0.038, M["hk_granite_white"], vertices=24, rotation=ring_rot, parent=tg)
        cyl_obj(f"TST_ClkRimB_{face_dir}", pos, clk_r + 0.014, 0.044, M["hk_bronze"], vertices=24, rotation=ring_rot, parent=tg)
        # Outward-facing circular UV-mapped illuminated clock face!
        out_off = {"-y": (0, -0.026, 0), "+y": (0, 0.026, 0), "+x": (0.026, 0, 0), "-x": (-0.026, 0, 0)}[face_dir]
        dial_pos = (pos[0] + out_off[0], pos[1] + out_off[1], pos[2] + out_off[2])
        build_round_clock_disc(f"TST_ClockDial_{face_dir}", dial_pos, clk_r, face_dir, M["hk_clock_face"], tg, segments=28)

    # Top cornice crown above clock chamber
    box_obj("TST_Top_Cornice", (0.0, 0.0, 3.19), (0.86, 0.86, 0.085), M["hk_granite_white"], bevel=0.018, parent=tg)

    # 5. Octagonal Belfry Lantern, Oxidized-Copper Green Cupola Dome & Gilded Spire (z = 3.23 .. 3.88)!
    cyl_obj("TST_Belfry_Base", (0.0, 0.0, 3.32), 0.30, 0.20, M["hk_granite_white"], vertices=8, bevel=0.010, parent=tg)
    # Glowing belfry lantern core inside the octagonal turret
    cyl_obj("TST_Belfry_Glow", (0.0, 0.0, 3.34), 0.22, 0.16, M["window_lit_warm"], vertices=8, parent=tg)
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        px, py = math.cos(ang) * 0.27, math.sin(ang) * 0.27
        cyl_obj(f"TST_BelfryCol_{k}", (px, py, 3.34), 0.028, 0.20, M["hk_granite_white"], vertices=8, parent=tg)
    cyl_obj("TST_Dome_Drum", (0.0, 0.0, 3.44), 0.32, 0.05, M["hk_granite_white"], vertices=8, bevel=0.008, parent=tg)

    # Sculpted octagonal oxidized-copper green cupola dome (3 stacked smooth-tapered tiers!)
    cyl_obj("TST_Cupola_L1", (0.0, 0.0, 3.51), 0.30, 0.11, M["hk_copper_dome"], vertices=8, radius2=0.25, parent=tg)
    cyl_obj("TST_Cupola_L2", (0.0, 0.0, 3.60), 0.25, 0.09, M["hk_copper_dome"], vertices=8, radius2=0.14, parent=tg)
    cyl_obj("TST_Cupola_L3", (0.0, 0.0, 3.67), 0.14, 0.06, M["hk_copper_dome"], vertices=8, radius2=0.04, parent=tg)
    # Gilded cupola finial & spire (rich bronze base + glowing gold spire tip for crisp day/night readability!)
    sphere_obj("TST_Spire_Orb", (0.0, 0.0, 3.72), 0.046, M["hk_bronze"], subdivisions=2, parent=tg)
    cyl_obj("TST_Spire_Rod", (0.0, 0.0, 3.85), 0.018, 0.24, M["cbd_led_gold"], vertices=10, radius2=0.006, parent=tg)
    sphere_obj("TST_Spire_Tip", (0.0, 0.0, 3.97), 0.022, M["cbd_led_gold"], subdivisions=2, parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Hero Street Building: Mong Kok Tong Lau & Cha Chaan Teng (旺角唐楼·香港冰室)
# ---------------------------------------------------------------------------
def build_mongkok_tong_lau(root, M):
    # Centered at (-0.36, -0.20, 0.0), W = 2.10, D = 1.10 -> front wall y = -0.75, back wall y = +0.35
    # All awnings, tables, stools & lanterns strictly inside y >= -1.12 (curb at y = -1.18)!
    hg = make_empty("Hero_MongKok_TongLau", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.10, 1.10
    H_g, H_u = 0.78, 0.96

    # 1. Ground Floor: Deep Emerald-Tiled Cha Chaan Teng Cafe & Recessed Glowing Counter
    box_obj("HK_Ground_Core", (0.0, 0.12, H_g / 2.0), (W - 0.14, D - 0.28, H_g), M["hk_emerald"], bevel=0.018, parent=hg)
    # Warm glowing retro Cha Chaan Teng glass showcase & service counter
    box_obj("HK_Cafe_WindowL", (-0.52, -0.28, 0.40), (0.68, 0.045, 0.54), M["podium_glass"], bevel=0.008, parent=hg)
    box_obj("HK_Cafe_WindowR", ( 0.52, -0.28, 0.40), (0.68, 0.045, 0.54), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("HK_Cafe_Door",    ( 0.00, -0.29, 0.36), (0.30, 0.045, 0.62), M["hk_cream_trim"], bevel=0.008, parent=hg)
    box_obj("HK_Cafe_DoorGl",  ( 0.00, -0.305, 0.40), (0.22, 0.025, 0.46), M["shop_interior"], bevel=0.004, parent=hg)

    # 4 Front Tong Lau Mosaic Arcade Columns
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        box_obj(f"HK_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["hk_emerald"], bevel=0.014, parent=hg)
        box_obj(f"HK_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.08), (0.18, 0.18, 0.16), M["hk_cream_trim"], bevel=0.012, parent=hg)
    # Retro striped green & cream Cha Chaan Teng awning (outer edge y_local = -0.74 -> y_world = -0.94 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["hk_awning_green"] if si % 2 == 0 else M["hk_cream_trim"]
        box_obj(f"HK_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.10), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Outdoor Hong Kong Cha Chaan Teng Sidewalk Tables + Milk Tea & Pineapple Buns (strictly y_world >= -1.04 & clear of Ped_2!)
    for idx, tx in enumerate((-0.64, 0.42)):
        ty = -D / 2.0 - 0.13  # y_local = -0.68 -> y_world = -0.88 (extra pedestrian walkway clearance!)
        cyl_obj(f"HK_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["hk_cream_trim"], vertices=16, parent=hg)
        cyl_obj(f"HK_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["metal_dark"], vertices=10, parent=hg)
        # Signature HK Silk-Stocking Milk Tea Cup + Golden Pineapple Bun (菠萝油)
        cyl_obj(f"HK_MilkTea_{idx}", (tx - 0.030, ty - 0.01, 0.232), 0.022, 0.052, M["hk_milktea"], vertices=12, parent=hg)
        sphere_obj(f"HK_BoloBun_{idx}", (tx + 0.034, ty + 0.01, 0.228), (0.035, 0.035, 0.024), M["hk_bun_gold"], subdivisions=2, parent=hg)
        for dx, smat in ((-0.130, M["stool_red"]), (0.130, M["hk_mint_wall"])):
            cyl_obj(f"HK_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # 2. Upper Floor: Retro Mint-Jade Mosaic Tong Lau with Recessed Veranda Balconies!
    z_u = H_g + H_u / 2.0
    box_obj("HK_Upper_Core", (0.0, 0.06, z_u), (W, D - 0.12, H_u), M["hk_mint_wall"], bevel=0.022, parent=hg)
    box_obj("HK_Mid_Slab",   (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.075), M["hk_cream_trim"], bevel=0.015, parent=hg)
    box_obj("HK_Top_Slab",   (0.0, 0.0, H_g + H_u + 0.025), (W + 0.10, D + 0.10, 0.085), M["hk_cream_trim"], bevel=0.016, parent=hg)

    # Veranda front pillars framing 3 classic recessed Tong Lau balconies
    for px in (-0.98, -0.34, 0.34, 0.98):
        box_obj(f"HK_VerandaCol_{px:.2f}", (px, -D / 2.0 + 0.05, z_u), (0.10, 0.12, H_u), M["hk_cream_trim"], bevel=0.012, parent=hg)
    # Recessed upper apartment glowing windows + retro HK iron window muntins + balcony balustrades + window AC boxes
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"HK_VerandaWinF_{bi}", (bx, -D / 2.0 + 0.12, z_u + 0.06), (0.48, 0.036, 0.56), M["hk_emerald"], bevel=0.008, parent=hg)
        box_obj(f"HK_VerandaGlass_{bi}", (bx, -D / 2.0 + 0.102, z_u + 0.06), (0.40, 0.022, 0.46), wmat, bevel=0.004, parent=hg)
        # Retro Hong Kong Tong Lau steel window muntin cross-bars (铁窗花)
        box_obj(f"HK_WinMullV_{bi}", (bx, -D / 2.0 + 0.092, z_u + 0.06), (0.022, 0.016, 0.46), M["hk_emerald"], bevel=0.003, parent=hg)
        box_obj(f"HK_WinMullH1_{bi}", (bx, -D / 2.0 + 0.092, z_u + 0.16), (0.40, 0.016, 0.020), M["hk_emerald"], bevel=0.003, parent=hg)
        box_obj(f"HK_WinMullH2_{bi}", (bx, -D / 2.0 + 0.092, z_u - 0.04), (0.40, 0.016, 0.020), M["hk_emerald"], bevel=0.003, parent=hg)
        # Retro Tong Lau veranda balcony railing
        box_obj(f"HK_BalcRailTop_{bi}", (bx, -D / 2.0 + 0.02, H_g + 0.28), (0.54, 0.030, 0.030), M["hk_emerald"], bevel=0.006, parent=hg)
        box_obj(f"HK_BalcRailMid_{bi}", (bx, -D / 2.0 + 0.02, H_g + 0.16), (0.54, 0.024, 0.024), M["hk_emerald"], bevel=0.005, parent=hg)
        for ri in range(5):
            rx = bx - 0.22 + ri * 0.11
            cyl_obj(f"HK_BalcBar_{bi}_{ri}", (rx, -D / 2.0 + 0.02, H_g + 0.16), 0.009, 0.22, M["metal_dark"], vertices=6, parent=hg)
        # Classic Hong Kong window-mounted AC unit tucked on right side of outer bays
        if bi in (0, 2):
            box_obj(f"HK_FrontAC_{bi}", (bx + 0.16, -D / 2.0 + 0.06, H_g + 0.72), (0.16, 0.12, 0.11), M["ac_white"], bevel=0.010, parent=hg)

    # Right Side Elevation (facing Road B): Retro cream-framed windows with muntins + ground tiled showcase
    box_obj("HK_SideWin_U", (W / 2.0 + 0.008, 0.06, z_u + 0.06), (0.036, 0.46, 0.50), M["hk_cream_trim"], bevel=0.008, parent=hg)
    box_obj("HK_SideGl_U",  (W / 2.0 + 0.018, 0.06, z_u + 0.06), (0.022, 0.36, 0.40), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("HK_SideMullV", (W / 2.0 + 0.026, 0.06, z_u + 0.06), (0.014, 0.022, 0.40), M["hk_emerald"], bevel=0.002, parent=hg)
    box_obj("HK_SideMullH", (W / 2.0 + 0.026, 0.06, z_u + 0.08), (0.014, 0.36, 0.022), M["hk_emerald"], bevel=0.002, parent=hg)
    box_obj("HK_SideWin_G", (W / 2.0 - 0.05, 0.12, 0.40), (0.04, 0.44, 0.46), M["podium_glass"], bevel=0.008, parent=hg)

    # 3. Classic Hong Kong Tong Lau Flat Rooftop Terrace, Parapet & Water Tank!
    z_r = H_g + H_u + 0.07
    # Parapet walls around rooftop perimeter
    box_obj("HK_Parapet_F", (0.0, -D / 2.0 + 0.04, z_r + 0.11), (W + 0.02, 0.09, 0.22), M["hk_mint_soft"], bevel=0.014, parent=hg)
    box_obj("HK_Parapet_B", (0.0,  D / 2.0 - 0.04, z_r + 0.09), (W + 0.02, 0.09, 0.18), M["hk_mint_soft"], bevel=0.014, parent=hg)
    box_obj("HK_Parapet_L", (-W / 2.0 + 0.04, 0.0, z_r + 0.09), (0.09, D - 0.08, 0.18), M["hk_mint_soft"], bevel=0.014, parent=hg)
    box_obj("HK_Parapet_R", ( W / 2.0 - 0.04, 0.0, z_r + 0.09), (0.09, D - 0.08, 0.18), M["hk_mint_soft"], bevel=0.014, parent=hg)
    # Center Art-Deco Hong Kong Tong Lau crown pediment
    box_obj("HK_Crown_Mid", (0.0, -D / 2.0 + 0.04, z_r + 0.26), (0.96, 0.11, 0.12), M["hk_cream_trim"], bevel=0.014, parent=hg)
    box_obj("HK_Crown_Top", (0.0, -D / 2.0 + 0.04, z_r + 0.35), (0.50, 0.12, 0.08), M["hk_emerald"], bevel=0.012, parent=hg)
    # Rooftop stair-house penthouse + silver water tank + AC unit
    box_obj("HK_Roof_Deck",      (0.0, 0.0, z_r + 0.02), (W - 0.16, D - 0.16, 0.05), M["viaduct_concrete"], bevel=0.010, parent=hg)
    box_obj("HK_Roof_StairBox",  (-0.46, 0.12, z_r + 0.18), (0.52, 0.44, 0.32), M["hk_cream_trim"], bevel=0.016, parent=hg)
    box_obj("HK_Roof_StairCap",  (-0.46, 0.12, z_r + 0.35), (0.58, 0.50, 0.05), M["hk_emerald"], bevel=0.010, parent=hg)
    cyl_obj("HK_Roof_WaterTank", (0.48, 0.12, z_r + 0.20), 0.14, 0.26, M["metal_light"], vertices=16, parent=hg)
    box_obj("HK_Roof_ACUnit",    (0.10, 0.18, z_r + 0.11), (0.24, 0.18, 0.16), M["ac_white"], bevel=0.012, parent=hg)

    # 4. Signature Hong Kong Projecting Neon Signage (ALL via sign_box — razor-sharp, non-mirrored!)
    # (a) Main Fascia: 香港冰室 (gold-cream on emerald-teal)
    sign_box("Sign_HK_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.18, 0.07, 0.34), M["hk_main_sign"], M["hk_bun_gold"], face_axis="y", parent=hg)

    # (b) Left Projecting Vertical Neon: 茶餐厅 (warm gold on hot neon magenta)
    sign_box("Sign_HK_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.48), (0.28, 0.08, 0.72), M["hk_vert_sign"], M["metal_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.26, H_g + 0.70):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=hg)

    # (c) Upper Right Projecting Neon: 霓虹街 (electric cyan on deep navy) cleanly projecting from front-right corner!
    # Placed at y_local = -0.48 (near front corner, matching left 茶餐厅) so all 3 characters are 100% unobstructed from hero iso!
    sign_box("Sign_HK_Cyan", (W / 2.0 + 0.34, -0.48, H_g + 0.80), (0.56, 0.072, 0.25), M["hk_cyan_sign"], M["metal_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.72, H_g + 0.88):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.48, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=hg)

    # (d) Side Street Plaque facing Road B: 尖沙咀 (warm cream on crimson-magenta)
    sign_box("Sign_HK_Side", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.64, 0.26), M["hk_side_sign"], M["hk_bun_gold"], face_axis="x", parent=hg)

    # 5. Back Elevation 360° Detail (Windows, Metal Door, AC Units & 中环街 Courtyard Plaque cleanly visible in 360° orbit!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"HK_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.05), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=hg)
        box_obj(f"HK_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.36, 0.06, 0.036), M["hk_cream_trim"], bevel=0.006, parent=hg)
    box_obj("HK_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["metal_dark"], bevel=0.008, parent=hg)
    box_obj("HK_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["hk_cream_trim"], bevel=0.006, parent=hg)
    sign_box("Sign_HK_Back", (0.28, D / 2.0 + 0.06, 0.82), (0.64, 0.065, 0.25), M["hk_back_sign"], M["hk_cream_trim"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"HK_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=hg)
        cyl_obj(f"HK_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Swaying Crimson Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["hk_bun_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["hk_bun_gold"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Hong Kong Street Features: MTR Totem, Right-Side Bus Shelter, Vending & Bauhinia Trees
# ---------------------------------------------------------------------------
def build_hongkong_street_features(root, M):
    fg = make_empty("HongKong_Street_Features", parent=root)

    # 1. Hong Kong Modern Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    #    (WebGL contract: shelterSide = "right", shelterLightPos = [3.28, 0.62, -1.08])
    shg = make_empty("HK_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["metal_dark"], vertices=12, parent=shg)
    # Sleek Hong Kong KMB/MTR crimson-and-silver overhanging roof canopy
    box_obj("Shelter_Canopy",      (0.0, -0.01, 0.89), (1.42, 0.60, 0.055), M["pa_steel"], bevel=0.016, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_CrimsonBand", (0.0,  0.26, 0.88), (1.42, 0.06, 0.070), M["mtr_crimson"], bevel=0.010, parent=shg)
    # Illuminated Transit Map Box facing Road B
    box_obj("Shelter_BackFrame",  (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["mtr_crimson"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Modern silver-slat Hong Kong bus bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["metal_light"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Hong Kong MTR Crimson Emblem Totem ('港鐵') at (-2.12, -0.94)
    mg = make_empty("HK_MTR_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["pa_steel"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["mtr_crimson"], face_axis="y", parent=mg)

    # 3. Hong Kong Cold-Drink & Lemon-Tea Vending Kiosk at (3.56, -0.92) facing -Y (clear of right pedestrians!)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["hk_cream_trim"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["mtr_crimson"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blooming Hong Kong Bauhinia Trees (香港市花洋紫荆) — clear of pedestrians & streetlamps!
    canopy_mats = [M["foliage_green"], M["foliage_light"]]
    build_tree_generic("Tree_Bauhinia_Boulevard",  (-2.55, -3.35, 0.0), 0.96, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["bauhinia_magenta"], seed=8521, style="round")
    build_tree_generic("Tree_Bauhinia_BackPlaza",  (-3.36, -0.15, 0.0), 0.92, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["bauhinia_orchid"],  seed=8522, style="round")
    build_tree_generic("Tree_Bauhinia_RightFront", ( 3.44, -3.32, 0.0), 0.78, M["tree_bark"], canopy_mats, M, fg, bloom_mat=M["bauhinia_magenta"], seed=8523, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_hongkong_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_hongkong_textures()
    M = create_hongkong_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=852, bush_accent_mat=M["bauhinia_magenta"])
    build_bank_of_china_tower(root, M)
    build_tst_clock_tower(root, M)
    build_mongkok_tong_lau(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["mtr_crimson"],
        portal_accent_mat=M["mtr_crimson"],
        flower_mats=[M["bauhinia_magenta"], M["bauhinia_orchid"], M["bauhinia_pink"]],
        seed=853,
    )
    build_hongkong_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["hk_emerald"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Hong Kong Vehicles:
    #   - Crimson-Red & Silver-Top Hong Kong Taxi (香港红的士)
    #   - Emerald-Green & Cream Ding-Ding / Mini-Bus (香港叮叮绿白小巴)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["hk_taxi_red"],   M["hk_taxi_silver"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["hk_tram_green"], M["hk_tram_cream"],  M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.22, 2.05, 6.28), loc2=(1.60, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="hongkong",
        opts=opts,
        sky_top="#76b2ea",
        sky_mid="#cde6f8",
        sky_bot="#f4efe5",
        ortho_scale=13.6,
        target_z=1.82,
    )


if __name__ == "__main__":
    build_hongkong_diorama()
