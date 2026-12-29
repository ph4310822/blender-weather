"""Seoul (首尔) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Lotte World Tower (乐天世界塔) — sleek tapering silvery-blue fluted glass megatall (z = 0..5.52)
                with Lotte World Mall granite podium, vertical champagne-gold structural ribs, glowing sky-lobby
                bands, signature angled V-notched split crown & cyan/magenta Seoul skyline LED strips
  - Back-Right: N Seoul Tower (N首尔塔) — slender white cylindrical concrete shaft rising from a terraced Namsan
                granite mountain base with micro love-lock deck, signature circular glass observation pod with
                glowing cyan/red LED rings & red-and-white banded antenna mast (z = 0..3.72, y_max <= 2.20)
  - Front-Ctr:  Bukchon Modern Hanok Café (北村韩屋咖啡馆) — curved dark giwa tiled eaves with upturned corners,
                warm Korean red-pine pillars, glowing hanji paper lattice windows (Mat_Ramen_Shoji), outdoor café
                tables & iced-coffee cups (y >= -1.12), 4 traditional silk cheongsachorong lanterns (Anim_Lantern_0..3),
                crisp CoreText Hangul signs (서울 카페 / 한옥 / 명동 / 북촌 / 남산) & 360° back courtyard detail
  - Elevated:   Seoul Metro Line 2 Elevated Train (white + emerald-green stripe) + golden-ginkgo/cherry planters
  - Street:     Seoul Metro 'M' / '서울' totem, modern glass-and-charcoal bus shelter on LEFT (-2.25, -3.25),
                golden ginkgo & pink cherry trees, signature Orange-Silver Seoul Taxi (Anim_Car_Taxi) &
                Blue City Minibus (Anim_Car_KeiVan)

Outputs:
  models/seoul.blend, models/seoul.glb, models/seoul_preview.png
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
# Procedural Textures & Native CoreText Korean Hangul Signage
# ---------------------------------------------------------------------------
def generate_seoul_textures():
    textures = generate_common_textures(seed=8202, sidewalk_tint=(0.80, 0.81, 0.83))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 서울 카페
    textures["seoul_main_sign"] = make_cjk_sign_image(
        "Tex_Seoul_Main_Sign",
        "서울 카페",
        bg_hex="#221d1a",
        fg_hex="#f7e8c4",
        border_hex="#d8a248",
        width=540,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 한옥
    textures["seoul_vert_sign"] = make_cjk_sign_image(
        "Tex_Seoul_Vert_Sign",
        "한옥",
        bg_hex="#8f1e2e",
        fg_hex="#fff0c8",
        border_hex="#ebb94e",
        width=192,
        height=360,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Myeongdong Neon (Mat_Neon_Cyan): 명동
    textures["seoul_cyan_sign"] = make_cjk_sign_image(
        "Tex_Seoul_Cyan_Sign",
        "명동",
        bg_hex="#101c44",
        fg_hex="#68f2ff",
        border_hex="#36dfff",
        width=320,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 북촌
    textures["seoul_side_sign"] = make_cjk_sign_image(
        "Tex_Seoul_Side_Sign",
        "북촌",
        bg_hex="#9c184c",
        fg_hex="#fff4d8",
        border_hex="#ff7aa8",
        width=320,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 남산
    textures["seoul_back_sign"] = make_cjk_sign_image(
        "Tex_Seoul_Back_Sign",
        "남산",
        bg_hex="#2c195c",
        fg_hex="#fff2c8",
        border_hex="#b878ff",
        width=320,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 6. Seoul Metro 'M' / '서울' Totem (Mat_Metro_Logo)
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_Seoul_Metro_M",
        "M",
        bg_hex="#00a84d",
        fg_hex="#ffffff",
        border_hex="#f2f6fa",
    )
    textures["metro_sub"] = make_cjk_sign_image(
        "Tex_Seoul_Metro_Sub",
        "서울",
        bg_hex="#16283e",
        fg_hex="#ffffff",
        border_hex="#00a84d",
        width=288,
        height=128,
        vertical=False,
        font_style="sans",
    )
    return textures


def create_seoul_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#b88052", soil_dark_hex="#554b47", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Refine Lotte World Tower & N Seoul Tower glass/steel (remove base datablocks first to avoid .001 rename!)
    for old_key in ("pa_glass", "pa_steel", "bamboo_glass"):
        bpy.data.materials.remove(M[old_key], do_unlink=True)
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#4b86b5"),
        roughness=0.12,
        metallic=0.30,
        specular=0.84,
        coat=0.60,
    )
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#e8e4da"),
        roughness=0.22,
        metallic=0.66,
        specular=0.72,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#2d6692"),
        roughness=0.13,
        metallic=0.25,
        specular=0.82,
        coat=0.55,
    )

    M.update({
        # Lotte World Tower Champagne-Gold Fluted Ribs & Granite Podium
        "lotte_champagne": make_mat("Mat_Seoul_Champagne", hex_col("#dfd1b6"), roughness=0.24, metallic=0.68, specular=0.70),
        "seoul_granite": make_mat("Mat_Seoul_Granite", hex_col("#c8ccd2"), roughness=0.64, specular=0.22),
        "seoul_granite_dark": make_mat("Mat_Seoul_Granite_Dark", hex_col("#767c84"), roughness=0.72, specular=0.18),

        # N Seoul Tower White Concrete & Crimson Antenna
        "ntower_white": make_mat("Mat_Seoul_NTower_White", hex_col("#f4f6f9"), roughness=0.34, specular=0.42),
        "ntower_red": make_mat("Mat_Seoul_NTower_Red", hex_col("#d92626"), roughness=0.30, coat=0.30),
        "lock_pink": make_mat("Mat_Seoul_Lock_Pink", hex_col("#f0548c"), roughness=0.35),
        "lock_gold": make_mat("Mat_Seoul_Lock_Gold", hex_col("#f2c236"), roughness=0.30, metallic=0.55),

        # Bukchon Hanok Café Palette (Warm Korean Pine, Cream Plaster, Dark Giwa Tile, Silk Lantern Blue)
        "hanok_pine": make_mat("Mat_Seoul_Pine", hex_col("#9c6638"), roughness=0.58, specular=0.22),
        "hanok_pine_dark": make_mat("Mat_Seoul_Pine_Dark", hex_col("#5a3820"), roughness=0.64, specular=0.18),
        "hanok_plaster": make_mat("Mat_Seoul_Plaster", hex_col("#f2ede1"), roughness=0.66, specular=0.16),
        "hanok_giwa": make_mat("Mat_Seoul_Giwa", hex_col("#2d333d"), roughness=0.52, specular=0.32),
        "hanok_silk_blue": make_mat("Mat_Seoul_Silk_Blue", hex_col("#1d4ca8"), roughness=0.45),
        "coffee_cup": make_mat("Mat_Seoul_Coffee", hex_col("#6c4224"), roughness=0.28, coat=0.45),

        # Signage (exact WebGL emissive contract names!)
        "seoul_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#221d1a"), roughness=0.24, emission_strength=em_sign, image=textures["seoul_main_sign"], image_emission=True),
        "seoul_vert_sign": make_mat("Mat_PA_Sign", hex_col("#8f1e2e"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["seoul_vert_sign"], image_emission=True),
        "seoul_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#101c44"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["seoul_cyan_sign"], image_emission=True),
        "seoul_side_sign": make_mat("Mat_Neon_Pink", hex_col("#9c184c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["seoul_side_sign"], image_emission=True),
        "seoul_back_sign": make_mat("Mat_Neon_Purple", hex_col("#2c195c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["seoul_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#00a84d"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),
        "metro_sub": make_mat("Mat_Seoul_Metro_Sub", hex_col("#16283e"), roughness=0.24, emission_strength=1.4 if night_mode else 0.12, image=textures["metro_sub"], image_emission=True),

        # Transit & Signature Vehicles
        "seoul_line2_green": make_mat("Mat_Seoul_Line2_Green", hex_col("#00a84d"), roughness=0.24, metallic=0.14, coat=0.48),
        "seoul_taxi_orange": make_mat("Mat_Seoul_Taxi_Orange", hex_col("#f06418"), roughness=0.22, coat=0.58),
        "seoul_taxi_silver": make_mat("Mat_Seoul_Taxi_Silver", hex_col("#e6ebf2"), roughness=0.24, metallic=0.45, coat=0.52),
        "seoul_bus_blue": make_mat("Mat_Seoul_Bus_Blue", hex_col("#1a5ec4"), roughness=0.24, coat=0.52),
        "seoul_bus_white": make_mat("Mat_Seoul_Bus_White", hex_col("#f4f7fb"), roughness=0.26, coat=0.48),

        # Golden Ginkgo & Spring Cherry Trees
        "ginkgo_gold": make_mat("Mat_Seoul_Ginkgo_Gold", hex_col("#f0b822"), roughness=0.52),
        "ginkgo_sun": make_mat("Mat_Seoul_Ginkgo_Sun", hex_col("#f8d24c"), roughness=0.52),
        "ginkgo_amber": make_mat("Mat_Seoul_Ginkgo_Amber", hex_col("#d98e18"), roughness=0.54),
        "cherry_pink": make_mat("Mat_Seoul_Cherry_Pink", hex_col("#f5abc4"), roughness=0.52),
        "cherry_blush": make_mat("Mat_Seoul_Cherry_Blush", hex_col("#fbd2e0"), roughness=0.52),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Lotte World Tower (乐天世界塔 — Sleek Tapering Split-Crown Megatall)
# ---------------------------------------------------------------------------
def build_lotte_world_tower(root, M):
    # Centered at (-2.36, 1.20, 0.0), footprint 1.52 x 1.52 -> y_max = 1.96 <= 2.42
    lg = make_empty("Landmark_Lotte_World_Tower", location=(-2.36, 1.20, 0.0), parent=root)

    # 1. Lotte World Mall Granite & Glass Podium (z = 0..0.48)
    box_obj("LWT_Plinth", (0.0, 0.0, 0.07), (1.54, 1.54, 0.14), M["seoul_granite_dark"], bevel=0.020, parent=lg)
    box_obj("LWT_Podium", (0.0, 0.0, 0.29), (1.42, 1.42, 0.34), M["seoul_granite"], bevel=0.020, parent=lg)
    box_obj("LWT_PodCap", (0.0, 0.0, 0.475), (1.46, 1.46, 0.055), M["lotte_champagne"], bevel=0.012, parent=lg)
    for tag, loc, dims in (
        ("F", (0.0, -0.715, 0.27), (0.94, 0.03, 0.26)),
        ("B", (0.0,  0.715, 0.27), (0.94, 0.03, 0.26)),
        ("R", ( 0.715, 0.0, 0.27), (0.03, 0.94, 0.26)),
        ("L", (-0.715, 0.0, 0.27), (0.03, 0.94, 0.26)),
    ):
        box_obj(f"LWT_Atrium_{tag}", loc, dims, M["podium_glass"], bevel=0.005, parent=lg)
    for sx in (-0.34, 0.0, 0.34):
        box_obj(f"LWT_FinF_{sx:.2f}", (sx, -0.73, 0.28), (0.036, 0.045, 0.30), M["lotte_champagne"], bevel=0.005, parent=lg)
        box_obj(f"LWT_FinR_{sx:.2f}", (0.73, sx, 0.28), (0.045, 0.036, 0.30), M["lotte_champagne"], bevel=0.005, parent=lg)

    # 2. Gently Curved Chamfered-Square Tapering Glass Body (z = 0.48 .. 4.78)
    def tower_radius(z):
        t = max(0.0, min(1.0, (z - 0.48) / (4.78 - 0.48)))
        # Subtle celadon-vase convex curve tapering gracefully to the crown
        return 0.56 * ((1.0 - t) ** 0.82) + 0.225 * (t ** 0.82)

    def chamfer_ring_pts(r, z):
        # 8-point rounded/chamfered square plan (distinctly Lotte World Tower!)
        c = r * 0.74
        return [
            (-c, -r, z), ( c, -r, z),
            ( r, -c, z), ( r,  c, z),
            ( c,  r, z), (-c,  r, z),
            (-r,  c, z), (-r, -c, z),
        ]

    z_steps = [0.48 + (4.78 - 0.48) * (k / 14.0) for k in range(15)]
    bm = bmesh.new()
    rings = []
    for zv in z_steps:
        rv = tower_radius(zv)
        rings.append([bm.verts.new(p) for p in chamfer_ring_pts(rv, zv)])
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    for ri in range(len(rings) - 1):
        a, b = rings[ri], rings[ri + 1]
        for i in range(8):
            j = (i + 1) % 8
            bm.faces.new([a[i], a[j], b[j], b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("LWT_Glass_Shaft", bm, M["pa_glass"], parent=lg, smooth=False)

    # 3. Vertical Fluted Champagne-Gold Structural Ribs rising smoothly along the curved taper!
    # 8 corner ribs + 4 mid-face fluted vertical ribs = 12 crisp vertical blades!
    rib_dirs = [
        (-0.74, -1.0), (0.0, -1.0), (0.74, -1.0),
        (1.0, -0.74), (1.0, 0.0), (1.0, 0.74),
        (0.74, 1.0), (0.0, 1.0), (-0.74, 1.0),
        (-1.0, 0.74), (-1.0, 0.0), (-1.0, -0.74),
    ]
    for ri, (dx, dy) in enumerate(rib_dirs):
        pts = []
        for zv in z_steps:
            rv = tower_radius(zv) + 0.012
            pts.append((dx * rv, dy * rv, zv))
        r_rad = 0.019 if (dx == 0.0 or dy == 0.0) else 0.016
        tube_curve(f"LWT_FluteRib_{ri}", pts, r_rad, M["lotte_champagne"], parent=lg, bevel_res=3)

    # Horizontal Champagne-Gold Mechanical Sky-Lobby Belts + Glowing Window Strips
    rng = random.Random(8201)
    for bi, zb in enumerate((1.38, 2.38, 3.42, 4.34, 4.78)):
        rb = tower_radius(zb) + 0.016
        belt_pts = chamfer_ring_pts(rb, zb)
        belt_pts.append(belt_pts[0])
        tube_curve(f"LWT_Belt_{bi}", belt_pts, 0.018, M["lotte_champagne"], parent=lg, bevel_res=2)

    for row_i in range(16):
        zw = 0.68 + row_i * 0.255
        if zw > 4.65:
            break
        rw = tower_radius(zw) + 0.005
        span = rw * 0.56
        for f_idx, tag in enumerate(("-y", "+x", "+y", "-x")):
            if rng.random() < 0.72:
                wmat = M["window_lit_warm"] if (row_i + f_idx) % 2 == 0 else M["window_lit_soft"]
                if tag == "-y":
                    box_obj(f"LWT_Win_{row_i}_{f_idx}", (0.0, -rw, zw), (span * 2.0, 0.010, 0.062), wmat, bevel=0.002, parent=lg)
                elif tag == "+y":
                    box_obj(f"LWT_Win_{row_i}_{f_idx}", (0.0,  rw, zw), (span * 2.0, 0.010, 0.062), wmat, bevel=0.002, parent=lg)
                elif tag == "+x":
                    box_obj(f"LWT_Win_{row_i}_{f_idx}", ( rw, 0.0, zw), (0.010, span * 2.0, 0.062), wmat, bevel=0.002, parent=lg)
                else:
                    box_obj(f"LWT_Win_{row_i}_{f_idx}", (-rw, 0.0, zw), (0.010, span * 2.0, 0.062), wmat, bevel=0.002, parent=lg)

    # 4. Signature Angled V-Notched Split Crown (z = 4.78 .. 5.52)!
    # Two dramatic split tapering wings on opposite diagonal halves separated by a glowing central V-notch!
    def build_crown_wing(name, side_sign, z_base, z_peak):
        bm_w = bmesh.new()
        r0 = 0.228
        r1 = 0.145
        # Half-polygon on side_sign * (x + y) >= 0.05 (leaving crisp 0.10 central V-notch gap!)
        if side_sign > 0:
            # East-North tall wing (+X/+Y)
            base_2d = [(-0.04, 0.18), (0.16, 0.22), (0.22, 0.16), (0.22, -0.15), (0.16, -0.22), (0.04, -0.12)]
            top_2d  = [(0.02, 0.12), (0.11, 0.14), (0.14, 0.11), (0.14, -0.08), (0.10, -0.12), (0.04, -0.05)]
        else:
            # West-South companion wing (-X/-Y)
            base_2d = [(0.04, -0.18), (-0.16, -0.22), (-0.22, -0.16), (-0.22, 0.15), (-0.16, 0.22), (-0.04, 0.12)]
            top_2d  = [(-0.02, -0.12), (-0.11, -0.14), (-0.14, -0.11), (-0.14, 0.08), (-0.10, 0.12), (-0.04, 0.05)]

        vb = [bm_w.verts.new((x, y, z_base)) for (x, y) in base_2d]
        # Sloped sculpted apex toward the outer diagonal tip!
        vt = [bm_w.verts.new((x, y, z_peak - (0.14 if i in (0, 5) else 0.0))) for i, (x, y) in enumerate(top_2d)]
        bm_w.verts.ensure_lookup_table()
        bm_w.faces.new(list(reversed(vb)))
        bm_w.faces.new(vt)
        n = len(base_2d)
        for i in range(n):
            j = (i + 1) % n
            bm_w.faces.new([vb[i], vb[j], vt[j], vt[i]])
        bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
        create_mesh_object(name, bm_w, M["pa_glass"], parent=lg, smooth=False)

        # Frame crown rim in champagne-gold steel + glowing crown LED!
        rim_pts = [(x, y, z_peak - (0.14 if i in (0, 5) else 0.0) + 0.01) for i, (x, y) in enumerate(top_2d)]
        rim_pts.append(rim_pts[0])
        tube_curve(f"{name}_Rim", rim_pts, 0.017, M["lotte_champagne"], parent=lg, bevel_res=2)
        tube_curve(f"{name}_LED", [(p[0], p[1], p[2] + 0.018) for p in rim_pts], 0.012, M["bamboo_crown"], parent=lg, bevel_res=2)

    build_crown_wing("LWT_Crown_TallWing", +1.0, 4.78, 5.52)
    build_crown_wing("LWT_Crown_LowWing",  -1.0, 4.78, 5.26)

    # Exposed silver-champagne horizontal sky-bridge struts spanning the central split V-notch!
    for si, sz in enumerate((4.88, 5.04, 5.20)):
        tube_curve(f"LWT_NotchTie_{si}", [(-0.08, -0.08, sz), (0.08, 0.08, sz)], 0.014, M["lotte_champagne"], parent=lg, bevel_res=2)

    # 5. Signature Cyan & Magenta Vertical Seoul Night LED Strips running up the tapering silhouette!
    for li, (dx, dy, lmat) in enumerate((
        ( 1.0,  0.0, M["cbd_led_cyan"]),
        ( 0.0, -1.0, M["cbd_led_magenta"]),
        ( 0.74, -1.0, M["cbd_led_cyan"]),
        ( 1.0,  0.74, M["cbd_led_gold"]),
        ( 0.0,  1.0, M["cbd_led_cyan"]),
        (-1.0,  0.0, M["cbd_led_magenta"]),
    )):
        pts = [(dx * (tower_radius(zv) + 0.024), dy * (tower_radius(zv) + 0.024), zv) for zv in z_steps[2:]]
        tube_curve(f"LWT_LEDStrip_{li}", pts, 0.012, lmat, parent=lg, bevel_res=2)

    return lg


# ---------------------------------------------------------------------------
# Landmark #2: N Seoul Tower (N首尔塔 — Terraced Namsan Base & Glowing Pod)
# ---------------------------------------------------------------------------
def build_n_seoul_tower(root, M):
    # Centered at (0.26, 1.48, 0.0), footprint 1.44 x 1.42 -> y_max = 2.19 <= 2.42 (clear of viaduct!)
    ng = make_empty("Landmark_N_Seoul_Tower", location=(0.26, 1.48, 0.0), parent=root)

    # 1. Terraced Namsan Granite Mountain Base & Plaza Pavilion (z = 0..0.72)
    box_obj("NST_Terrace_L1", (0.0, 0.0, 0.10), (1.44, 1.40, 0.20), M["seoul_granite_dark"], bevel=0.024, parent=ng)
    box_obj("NST_Terrace_L2", (0.0, 0.02, 0.28), (1.20, 1.16, 0.18), M["seoul_granite"], bevel=0.020, parent=ng)
    # Lush Namsan hillside pine & golden-ginkgo micro-shrubs tucked around terrace corners
    shrub_specs = [
        (-0.56, -0.52, 0.25, 0.12, M["foliage_green"]), (-0.42, -0.56, 0.23, 0.09, M["ginkgo_gold"]),
        ( 0.56, -0.50, 0.25, 0.11, M["foliage_green"]), ( 0.44, -0.56, 0.23, 0.09, M["cherry_pink"]),
        (-0.54,  0.52, 0.26, 0.12, M["ginkgo_gold"]),   ( 0.54,  0.52, 0.26, 0.12, M["foliage_green"]),
    ]
    for si, (sx, sy, sz, r, smat) in enumerate(shrub_specs):
        sphere_obj(f"NST_Shrub_{si}", (sx, sy, sz), (r * 1.15, r * 1.05, r * 0.85), smat, subdivisions=2, parent=ng)

    # Namsan Plaza circular glass pavilion base (z = 0.36 .. 0.72)
    cyl_obj("NST_Plaza_Drum", (0.0, 0.0, 0.54), 0.46, 0.34, M["seoul_granite"], vertices=24, bevel=0.012, parent=ng)
    cyl_obj("NST_Plaza_Glass", (0.0, 0.0, 0.53), 0.475, 0.18, M["podium_glass"], vertices=24, parent=ng)
    cyl_obj("NST_Plaza_Deck", (0.0, 0.0, 0.72), 0.50, 0.055, M["ntower_white"], vertices=24, bevel=0.010, parent=ng)

    # Signature Namsan Love-Lock Terrace Fence along front (-Y) edge!
    box_obj("NST_LockRail", (0.0, -0.54, 0.44), (0.72, 0.025, 0.10), M["metal_light"], bevel=0.004, parent=ng)
    lock_mats = [M["lock_pink"], M["lock_gold"], M["cbd_led_cyan"], M["ntower_red"]]
    for li in range(9):
        lx = -0.32 + li * 0.08
        box_obj(f"NST_Lock_{li}", (lx, -0.558, 0.435 + (li % 2) * 0.022), (0.032, 0.022, 0.042), lock_mats[li % len(lock_mats)], bevel=0.005, parent=ng)

    # 2. Slender Crisp-White Cylindrical Tower Shaft (z = 0.74 .. 2.50, elevated cleanly above train silhouette!)
    cyl_obj("NST_Shaft_Main", (0.0, 0.0, 1.62), 0.165, 1.76, M["ntower_white"], vertices=24, radius2=0.155, parent=ng)
    # Subtle architectural vertical structural ribs & mid ring collar
    for k in range(6):
        ang = (k / 6.0) * 2.0 * math.pi
        rx, ry = math.cos(ang) * 0.162, math.sin(ang) * 0.162
        cyl_obj(f"NST_ShaftRib_{k}", (rx, ry, 1.62), 0.014, 1.74, M["pa_steel"], vertices=8, parent=ng)
    cyl_obj("NST_ShaftRing", (0.0, 0.0, 1.60), 0.182, 0.045, M["pa_steel"], vertices=24, parent=ng)

    # 3. Signature Circular Observation Deck Pod with Glowing Cyan & Red LED Rings (z = 2.48 .. 3.20)!
    # Flared white under-cone supporting the observation deck
    cyl_obj("NST_Pod_Cone", (0.0, 0.0, 2.56), 0.16, 0.18, M["ntower_white"], vertices=28, radius2=0.39, parent=ng)
    # Glowing cyan air-quality under-ring!
    cyl_obj("NST_Pod_CyanRing1", (0.0, 0.0, 2.655), 0.405, 0.036, M["cbd_led_cyan"], vertices=28, parent=ng)
    # Lower Observation Deck (reflective glass + warm interior ring)
    cyl_obj("NST_Pod_Deck1Glass", (0.0, 0.0, 2.77), 0.40, 0.19, M["bamboo_glass"], vertices=28, parent=ng)
    cyl_obj("NST_Pod_Deck1Glow",  (0.0, 0.0, 2.77), 0.408, 0.095, M["window_lit_warm"], vertices=28, parent=ng)
    # Crisp white mid-deck ring
    cyl_obj("NST_Pod_MidSlab", (0.0, 0.0, 2.885), 0.43, 0.048, M["ntower_white"], vertices=28, bevel=0.008, parent=ng)
    # Upper Revolving Restaurant Deck (slightly wider!)
    cyl_obj("NST_Pod_Deck2Glass", (0.0, 0.0, 3.00), 0.42, 0.18, M["bamboo_glass"], vertices=28, parent=ng)
    cyl_obj("NST_Pod_Deck2Glow",  (0.0, 0.0, 3.00), 0.428, 0.088, M["window_lit_soft"], vertices=28, parent=ng)
    # Vertical white mullions around both observation decks
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        mx, my = math.cos(ang) * 0.424, math.sin(ang) * 0.424
        box_obj(f"NST_PodMull_{k}", (mx, my, 2.885), (0.022, 0.022, 0.44), M["ntower_white"], bevel=0.003, parent=ng)

    # Signature Glowing Red/Magenta & Cyan Crown LED Rings around top of Observation Pod!
    cyl_obj("NST_Pod_RedRing",  (0.0, 0.0, 3.105), 0.442, 0.038, M["cbd_led_magenta"], vertices=28, parent=ng)
    cyl_obj("NST_Pod_TopSlab",  (0.0, 0.0, 3.145), 0.43, 0.045, M["ntower_white"], vertices=28, bevel=0.008, parent=ng)
    cyl_obj("NST_Pod_Turret",   (0.0, 0.0, 3.23), 0.24, 0.13, M["ntower_white"], vertices=24, radius2=0.18, parent=ng)
    cyl_obj("NST_Pod_CyanRing2", (0.0, 0.0, 3.24), 0.25, 0.028, M["cbd_led_cyan"], vertices=24, parent=ng)

    # 4. Iconic Red-and-White Banded Antenna Mast (z = 3.29 .. 3.98)
    mast_bands = [
        (3.29, 3.45, 0.072, 0.056, M["ntower_red"]),
        (3.45, 3.61, 0.056, 0.042, M["ntower_white"]),
        (3.61, 3.77, 0.042, 0.028, M["ntower_red"]),
        (3.77, 3.94, 0.028, 0.012, M["ntower_white"]),
    ]
    for mi, (zb, zt, r1, r2, mmat) in enumerate(mast_bands):
        cyl_obj(f"NST_Mast_{mi}", (0.0, 0.0, 0.5 * (zb + zt)), r1, zt - zb, mmat, vertices=14, radius2=r2, parent=ng)
    # Microwave dish ring & beacon tip
    box_obj("NST_MastCrossX", (0.0, 0.0, 3.62), (0.20, 0.016, 0.016), M["ntower_white"], bevel=0.003, parent=ng)
    box_obj("NST_MastCrossY", (0.0, 0.0, 3.62), (0.016, 0.20, 0.016), M["ntower_white"], bevel=0.003, parent=ng)
    sphere_obj("NST_MastBeacon", (0.0, 0.0, 3.97), 0.028, M["cbd_led_cyan"], subdivisions=2, parent=ng)

    return ng


# ---------------------------------------------------------------------------
# Hero Street Building: Bukchon Modern Hanok Café (北村韩屋咖啡馆)
# ---------------------------------------------------------------------------
def build_hanok_giwa_roof(name, z_eave, rx_half, ry_half, ridge_h, corner_lift, giwa_mat, trim_mat, pine_mat, parent):
    """Build a sculpted Korean Hanok curved Giwa tiled roof (paljak-jibung) with sweeping concave eaves & upturned corners."""
    bm = bmesh.new()
    # Profile along Y: front eave (-ry), mid front slope, ridge (0), mid back slope, back eave (+ry)
    # Profile along X: left corner (-rx), left-mid, center (0), right-mid, right corner (+rx)
    xs = [-rx_half, -rx_half * 0.52, 0.0, rx_half * 0.52, rx_half]
    ys = [-ry_half, -ry_half * 0.52, 0.0, ry_half * 0.52, ry_half]

    grid_top = []
    grid_bot = []
    for iy, yv in enumerate(ys):
        row_t = []
        row_b = []
        ay = abs(yv) / ry_half  # 0 at ridge, 1 at eave
        for ix, xv in enumerate(xs):
            ax = abs(xv) / rx_half  # 0 at center, 1 at gable end
            # Concave Korean roof curve: steeper near ridge, sweeping out gently at eaves
            z_slope = z_eave + ridge_h * ((1.0 - ay) ** 1.38)
            # Signature upturned cheoma corners at (ax -> 1, ay -> 1) + gentle ridge uplift at ends!
            z_lift = corner_lift * (ax ** 2) * (0.35 + 0.65 * (ay ** 1.5))
            zt = z_slope + z_lift
            row_t.append(bm.verts.new((xv, yv, zt)))
            row_b.append(bm.verts.new((xv, yv, zt - 0.055)))
        grid_top.append(row_t)
        grid_bot.append(row_b)

    bm.verts.ensure_lookup_table()
    # Top & bottom curved tile shells
    for iy in range(4):
        for ix in range(4):
            bm.faces.new([grid_top[iy][ix], grid_top[iy][ix + 1], grid_top[iy + 1][ix + 1], grid_top[iy + 1][ix]])
            bm.faces.new([grid_bot[iy][ix], grid_bot[iy + 1][ix], grid_bot[iy + 1][ix + 1], grid_bot[iy][ix + 1]])
    # Stitch perimeter edges
    for ix in range(4):
        bm.faces.new([grid_bot[0][ix], grid_bot[0][ix + 1], grid_top[0][ix + 1], grid_top[0][ix]])
        bm.faces.new([grid_bot[4][ix + 1], grid_bot[4][ix], grid_top[4][ix], grid_top[4][ix + 1]])
    for iy in range(4):
        bm.faces.new([grid_bot[iy + 1][0], grid_bot[iy][0], grid_top[iy][0], grid_top[iy + 1][0]])
        bm.faces.new([grid_bot[iy][4], grid_bot[iy + 1][4], grid_top[iy + 1][4], grid_top[iy][4]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_Shell", bm, giwa_mat, parent=parent, smooth=False)

    # Raised curved central ridge beam (Yongmaru) + white decorative end-tile discs (Sumaksae)!
    ridge_pts = [(xv, 0.0, z_eave + ridge_h + corner_lift * 0.35 * ((abs(xv) / rx_half) ** 2) + 0.032) for xv in xs]
    tube_curve(f"{name}_Yongmaru", ridge_pts, 0.042, giwa_mat, parent=parent, bevel_res=3)
    tube_curve(f"{name}_RidgeWhite", [(p[0], p[1], p[2] + 0.025) for p in ridge_pts], 0.016, trim_mat, parent=parent, bevel_res=2)

    # Crisp white round roof-end tiles (Sumaksae) & exposed warm pine rafters (Seokkarae) along front & back eaves!
    for s_y, sfx in ((-1.0, "F"), (1.0, "B")):
        for k in range(11):
            t = -1.0 + 2.0 * (k / 10.0)
            xv = t * (rx_half - 0.05)
            ax = abs(t)
            ze = z_eave + corner_lift * (ax ** 2)
            cyl_obj(f"{name}_Sumaksae_{sfx}_{k}", (xv, s_y * (ry_half + 0.008), ze - 0.018), 0.024, 0.020, trim_mat, vertices=10, rotation=(math.radians(90), 0, 0), parent=parent)
            cyl_obj(f"{name}_Rafter_{sfx}_{k}", (xv, s_y * (ry_half - 0.06), ze - 0.062), 0.016, 0.14, pine_mat, vertices=8, rotation=(math.radians(90), 0, 0), parent=parent)


def build_bukchon_hanok_cafe(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.08 -> front y = -0.76, back y = +0.32
    # All eaves, lanterns, outdoor café tables strictly inside y >= -1.12 (curb = -1.18)!
    hg = make_empty("Hero_Bukchon_Hanok", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.80, 0.78

    # 1. Korean Granite Stone Plinth (기단) & Warm Pine Ground Floor Café
    box_obj("HK_Granite_Base", (0.0, 0.02, 0.05), (W + 0.06, D + 0.02, 0.10), M["seoul_granite"], bevel=0.014, parent=hg)
    box_obj("HK_Ground_Core", (0.0, 0.06, 0.10 + (H_g - 0.10) / 2.0), (W - 0.06, D - 0.12, H_g - 0.10), M["hanok_plaster"], bevel=0.016, parent=hg)

    # Warm Korean Red-Pine Structural Columns & Lintels (기둥 / 인방)
    for px in (-W / 2.0 + 0.04, -0.34, 0.34, W / 2.0 - 0.04):
        cyl_obj(f"HK_PineColF_{px:.2f}", (px, -D / 2.0 + 0.04, 0.10 + (H_g - 0.10) / 2.0), 0.042, H_g - 0.10, M["hanok_pine"], vertices=12, parent=hg)
        box_obj(f"HK_Juchutdol_{px:.2f}", (px, -D / 2.0 + 0.04, 0.115), (0.11, 0.11, 0.04), M["seoul_granite_dark"], bevel=0.008, parent=hg)
    box_obj("HK_Ground_Lintel", (0.0, -D / 2.0 + 0.04, H_g - 0.03), (W + 0.04, 0.09, 0.065), M["hanok_pine_dark"], bevel=0.008, parent=hg)

    # Glowing Hanji Paper Lattice Doors & Café Windows (Mat_Ramen_Shoji & Mat_Konbini_Glass)
    box_obj("HK_Hanji_Left",  (-0.66, -D / 2.0 + 0.03, 0.45), (0.56, 0.038, 0.56), M["shop_interior"], bevel=0.006, parent=hg)
    box_obj("HK_Hanji_Mid",   ( 0.00, -D / 2.0 + 0.03, 0.44), (0.54, 0.038, 0.58), M["podium_glass"], bevel=0.006, parent=hg)
    box_obj("HK_Hanji_Right", ( 0.66, -D / 2.0 + 0.03, 0.45), (0.56, 0.038, 0.56), M["shop_interior"], bevel=0.006, parent=hg)
    # Traditional Korean Changhoji wooden lattice mullions!
    for bx in (-0.66, 0.0, 0.66):
        for dx in (-0.18, 0.0, 0.18):
            box_obj(f"HK_ChangV_{bx:.2f}_{dx:.2f}", (bx + dx, -D / 2.0 + 0.008, 0.45), (0.016, 0.018, 0.56), M["hanok_pine"], bevel=0.002, parent=hg)
        for dz in (0.28, 0.45, 0.62):
            box_obj(f"HK_ChangH_{bx:.2f}_{dz:.2f}", (bx, -D / 2.0 + 0.008, dz), (0.56, 0.018, 0.016), M["hanok_pine"], bevel=0.002, parent=hg)

    # Sloped Lower Giwa Porch Eaves (y_local = -0.68 -> y_world = -0.90 >= -1.12!)
    box_obj("HK_Lower_Eaves", (0.0, -D / 2.0 - 0.10, H_g + 0.01), (W + 0.16, 0.28, 0.048), M["hanok_giwa"], bevel=0.010, rotation=(math.radians(16), 0, 0), parent=hg)
    box_obj("HK_Lower_EaveWood", (0.0, -D / 2.0 - 0.21, H_g - 0.035), (W + 0.14, 0.032, 0.028), M["hanok_pine"], bevel=0.004, parent=hg)

    # Outdoor Bukchon Hanok Café Wood Tables + Iced Americano Cups (strictly y_world = -0.91 >= -1.12!)
    for idx, tx in enumerate((-0.60, 0.46)):
        ty = -D / 2.0 - 0.15  # y_local = -0.69 -> y_world = -0.91
        box_obj(f"HK_TableTop_{idx}", (tx, ty, 0.19), (0.22, 0.16, 0.024), M["hanok_pine"], bevel=0.006, parent=hg)
        cyl_obj(f"HK_TableLeg_{idx}", (tx, ty, 0.095), 0.018, 0.18, M["metal_dark"], vertices=10, parent=hg)
        # Signature Seoul Iced Americano cup + golden pastry
        cyl_obj(f"HK_Coffee_{idx}", (tx - 0.04, ty, 0.232), 0.020, 0.055, M["coffee_cup"], vertices=12, parent=hg)
        sphere_obj(f"HK_Pastry_{idx}", (tx + 0.045, ty, 0.218), (0.032, 0.026, 0.018), M["lock_gold"], subdivisions=2, parent=hg)
        for dx in (-0.15, 0.15):
            box_obj(f"HK_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), (0.08, 0.08, 0.12), M["hanok_pine_dark"], bevel=0.008, parent=hg)

    # 2. Upper Floor: Modern Bukchon Hanok Loft with Pine Mullions & Glowing Hanji Windows
    z_u = H_g + H_u / 2.0
    box_obj("HK_Upper_Core", (0.0, 0.04, z_u), (W - 0.04, D - 0.08, H_u), M["hanok_plaster"], bevel=0.016, parent=hg)
    for px in (-W / 2.0 + 0.04, -0.34, 0.34, W / 2.0 - 0.04):
        box_obj(f"HK_UpCol_{px:.2f}", (px, -D / 2.0 + 0.04, z_u), (0.068, 0.068, H_u), M["hanok_pine"], bevel=0.008, parent=hg)
    box_obj("HK_UpBeam_Bot", (0.0, 0.02, H_g + 0.04), (W + 0.04, D + 0.02, 0.06), M["hanok_pine_dark"], bevel=0.008, parent=hg)
    box_obj("HK_UpBeam_Top", (0.0, 0.02, H_g + H_u - 0.02), (W + 0.08, D + 0.04, 0.068), M["hanok_pine_dark"], bevel=0.008, parent=hg)

    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"HK_UpFrame_{bi}", (bx, -D / 2.0 + 0.032, z_u + 0.02), (0.48, 0.036, 0.46), M["hanok_pine"], bevel=0.006, parent=hg)
        box_obj(f"HK_UpHanji_{bi}", (bx, -D / 2.0 + 0.016, z_u + 0.02), (0.40, 0.022, 0.38), wmat, bevel=0.004, parent=hg)
        box_obj(f"HK_UpMullV_{bi}", (bx, -D / 2.0 + 0.005, z_u + 0.02), (0.018, 0.014, 0.38), M["hanok_pine"], bevel=0.002, parent=hg)
        box_obj(f"HK_UpMullH_{bi}", (bx, -D / 2.0 + 0.005, z_u + 0.02), (0.40, 0.014, 0.018), M["hanok_pine"], bevel=0.002, parent=hg)

    # Right Side Elevation facing Road B
    box_obj("HK_SideWin_U", (W / 2.0 - 0.01, 0.04, z_u + 0.02), (0.036, 0.46, 0.42), M["hanok_pine"], bevel=0.006, parent=hg)
    box_obj("HK_SideGl_U",  (W / 2.0 + 0.004, 0.04, z_u + 0.02), (0.022, 0.36, 0.34), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("HK_SideWin_G", (W / 2.0 - 0.02, 0.06, 0.44), (0.036, 0.46, 0.46), M["shop_interior"], bevel=0.006, parent=hg)

    # 3. Sculpted Sweeping Curved Korean Giwa Tiled Roof (z = 1.56 .. 2.02)!
    build_hanok_giwa_roof(
        "HK_Giwa_Roof",
        z_eave=H_g + H_u - 0.01,
        rx_half=W / 2.0 + 0.22,
        ry_half=D / 2.0 + 0.22,
        ridge_h=0.40,
        corner_lift=0.11,
        giwa_mat=M["hanok_giwa"],
        trim_mat=M["hanok_plaster"],
        pine_mat=M["hanok_pine"],
        parent=hg,
    )

    # 4. Crisp Korean Hangul Signboards (ALL via sign_box!)
    # (a) Main Fascia: 서울 카페
    sign_box("Sign_Seoul_Main", (0.0, -D / 2.0 - 0.065, H_g + 0.08), (1.20, 0.072, 0.33), M["seoul_main_sign"], M["hanok_pine"], face_axis="y", parent=hg)
    # (b) Left Projecting Vertical Sign: 한옥
    sign_box("Sign_Seoul_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.42), (0.28, 0.076, 0.56), M["seoul_vert_sign"], M["hanok_pine_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.24, H_g + 0.60):
        box_obj(f"Sign_VertBrk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.030, 0.030), M["metal_dark"], bevel=0.004, parent=hg)
    # (c) Upper Right Projecting Myeongdong Neon: 명동
    sign_box("Sign_Seoul_Cyan", (W / 2.0 + 0.30, -0.46, H_g + 0.64), (0.50, 0.072, 0.24), M["seoul_cyan_sign"], M["metal_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.56, H_g + 0.72):
        box_obj(f"Sign_CyanBrk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=hg)
    # (d) Side Street Plaque facing Road B: 북촌
    sign_box("Sign_Seoul_Side", (W / 2.0 + 0.045, 0.12, H_g + 0.06), (0.07, 0.54, 0.24), M["seoul_side_sign"], M["lotte_champagne"], face_axis="x", parent=hg)

    # 5. Complete 360° Back Hanok Courtyard Facade (Hanji Windows, Pine Gate, AC Units & 남산 Sign)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"HK_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.02), (0.30, 0.036, 0.34), M["window_lit_soft"], bevel=0.006, parent=hg)
        box_obj(f"HK_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.030, z_u - 0.16), (0.36, 0.055, 0.032), M["hanok_pine"], bevel=0.005, parent=hg)
    box_obj("HK_Back_Door", (0.0, D / 2.0 + 0.02, 0.38), (0.38, 0.04, 0.58), M["hanok_pine"], bevel=0.008, parent=hg)
    box_obj("HK_Back_DoorFrame", (0.0, D / 2.0 + 0.015, 0.39), (0.44, 0.03, 0.62), M["hanok_pine_dark"], bevel=0.006, parent=hg)
    sign_box("Sign_Seoul_Back", (0.30, D / 2.0 + 0.06, 0.80), (0.54, 0.065, 0.24), M["seoul_back_sign"], M["hanok_pine"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"HK_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.014, parent=hg)
        cyl_obj(f"HK_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Swaying Traditional Korean Silk Lanterns (청사초롱, Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.06), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        # Traditional Korean Cheongsachorong: royal-blue silk top cuff + glowing crimson silk body!
        cyl_obj(f"Lantern_BlueTop_{i}", (0.0, 0.0, -0.055), 0.048, 0.055, M["hanok_silk_blue"], vertices=14, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.115), (0.056, 0.056, 0.072), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.180), 0.036, 0.024, M["hanok_silk_blue"], vertices=12, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Seoul Street DNA: Modern Glass Shelter (LEFT), Metro Totem, Ginkgo & Cherry Trees
# ---------------------------------------------------------------------------
def build_seoul_street_features(root, M):
    fg = make_empty("Seoul_Street_Features", parent=root)

    # 1. Modern Seoul Glass & Charcoal Bus Shelter on LEFT sidewalk (-2.25, -3.25)
    #    Clear of Anim_Pedestrian_1 at (-0.92, -3.22) and Anim_Pedestrian_0 at (-3.45, -3.52)!
    #    (WebGL contract: shelterSide = "left")
    shg = make_empty("Seoul_Bus_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.010, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.026, 0.86, M["metal_dark"], vertices=12, parent=shg)
    # Sleek Seoul cantilevered glass-and-charcoal canopy with Line 2 emerald LED strip
    box_obj("Shelter_Canopy", (0.0, -0.01, 0.89), (1.42, 0.60, 0.050), M["metal_dark"], bevel=0.014, parent=shg)
    box_obj("Shelter_GlassTop", (0.0, -0.01, 0.916), (1.28, 0.44, 0.018), M["pa_glass"], bevel=0.005, parent=shg)
    box_obj("Shelter_GreenBand", (0.0, 0.27, 0.89), (1.42, 0.045, 0.056), M["seoul_line2_green"], bevel=0.008, parent=shg)
    # Illuminated Seoul Metro Transit Map Box
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["metal_dark"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Heated Seoul smart bus bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["hanok_pine"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Seoul Metro 'M' / '서울' Totem at (-2.12, -0.94)
    mg = make_empty("Seoul_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.56), 0.032, 1.04, M["pa_steel"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.12), (0.34, 0.08, 0.34), M["metro_logo"], M["seoul_line2_green"], face_axis="y", parent=mg)
    sign_box("Metro_Sign_Sub",  (0.0, 0.0, 0.84), (0.34, 0.06, 0.15), M["metro_sub"],  M["metal_dark"], face_axis="y", parent=mg)

    # 3. Seoul Street Drink Vending Machine at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["seoul_bus_white"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.11), M["seoul_line2_green"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Golden Ginkgo & Spring Cherry Trees — zero collision with left bus shelter, pedestrians & streetlamps!
    ginkgo_mats = [M["ginkgo_gold"], M["ginkgo_sun"]]
    cherry_mats = [M["cherry_pink"], M["cherry_blush"]]
    build_tree_generic("Tree_Ginkgo_FrontLeft",  (-3.16, -0.28, 0.0), 0.98, M["tree_bark"], ginkgo_mats, M, fg, bloom_mat=M["ginkgo_amber"], seed=8201, style="round")
    build_tree_generic("Tree_Ginkgo_RightSide",  ( 3.46,  1.28, 0.0), 0.96, M["tree_bark"], ginkgo_mats, M, fg, bloom_mat=M["ginkgo_sun"],   seed=8202, style="round")
    build_tree_generic("Tree_Cherry_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], cherry_mats, M, fg, bloom_mat=M["cherry_pink"],  seed=8203, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_seoul_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_seoul_textures()
    M = create_seoul_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=8202, bush_accent_mat=M["ginkgo_gold"])
    build_lotte_world_tower(root, M)
    build_n_seoul_tower(root, M)
    build_bukchon_hanok_cafe(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["seoul_line2_green"],
        portal_accent_mat=M["seoul_line2_green"],
        flower_mats=[M["ginkgo_gold"], M["cherry_pink"], M["ginkgo_sun"]],
        seed=8203,
    )
    build_seoul_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["metal_dark"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Seoul Vehicles:
    #   - Haechi Orange & Silver Seoul Taxi
    #   - Seoul Blue & White Trunk City Minibus
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["seoul_taxi_orange"], M["seoul_taxi_silver"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["seoul_bus_blue"],    M["seoul_bus_white"],   M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.22, 2.05, 5.92), loc2=(1.78, 2.48, 4.74))

    setup_studio_and_export(
        root,
        city_slug="seoul",
        opts=opts,
        sky_top="#76b0e8",
        sky_mid="#cce4f8",
        sky_bot="#f3eee6",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_seoul_diorama()
