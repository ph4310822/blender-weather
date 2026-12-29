"""Nanning (南宁) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Guangxi China Resources Tower (广西华润大厦) — sleek soaring 403m silver-and-sapphire
                tapering faceted diamond-crown supertall (z = 0..5.46) with gleaming silver vertical fins,
                glowing office window bands & crystalline diamond-cut illuminated crown (Mat_PA_Glass,
                Mat_CBD_LED_Cyan, Mat_CBD_LED_Gold, Mat_CBD_LED_Magenta, Mat_Bamboo_Crown)
  - Back-Right: Nanning International Convention Center Hibiscus Dome (南宁国际会展中心朱槿花穹顶) —
                unmistakable sculptural 12-petal blooming white-and-glass Hibiscus flower dome (Mat_Bamboo_Glass)
                rising from a terraced emerald & stone garden plaza (z = 0..3.16, y_max <= 2.26)
  - Front-Ctr:  SanJie LiangXiang Guangxi Old-Friend Noodle Arcade (三街两巷老友粉骑楼) — warm grey-brick
                & ochre Guangxi qilou shophouse with Lingnan stepped gable roof, carved timber lintels,
                tropical emerald-green louvered shutters, glowing noodle counter, outdoor tables & stools
                (y >= -1.12), crisp signs (老友粉 / 三街两巷 / 绿城南宁 / 酸嘢 / 邕城老街), 360° back detail &
                4 swaying red-gold lanterns (Anim_Lantern_0..3)
  - Elevated:   Nanning Metro vibrant emerald-green stripe elevated train + blooming crimson hibiscus planters
  - Street:     Green '邕轨' metro totem, lush green-canopy bus shelter on RIGHT sidewalk (3.44, 1.08),
                lush tropical mango/banyan trees with bright crimson hibiscus accents, lime-green & white
                Nanning EV taxi (Anim_Car_Taxi) & tropical teal shuttle van (Anim_Car_KeiVan)

Outputs:
  models/nanning.blend, models/nanning.glb, models/nanning_preview.png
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
# Procedural Textures & Crisp Native CoreText Nanning Signage
# ---------------------------------------------------------------------------
def generate_nanning_textures():
    textures = generate_common_textures(seed=771, sidewalk_tint=(0.81, 0.82, 0.79))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 老友粉
    textures["nn_main_sign"] = make_cjk_sign_image(
        "Tex_NN_Main_Sign",
        "老友粉",
        bg_hex="#691916",
        fg_hex="#ffe27a",
        border_hex="#e6b03c",
        width=480,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 三街两巷
    textures["nn_vert_sign"] = make_cjk_sign_image(
        "Tex_NN_Vert_Sign",
        "三街两巷",
        bg_hex="#0f5c3a",
        fg_hex="#ffe996",
        border_hex="#4ee696",
        width=192,
        height=512,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Projecting Sign (Mat_Neon_Cyan): 绿城南宁
    textures["nn_green_sign"] = make_cjk_sign_image(
        "Tex_NN_Green_Sign",
        "绿城南宁",
        bg_hex="#0b3b2c",
        fg_hex="#6effc2",
        border_hex="#36e8a4",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 酸嘢
    textures["nn_side_sign"] = make_cjk_sign_image(
        "Tex_NN_Side_Sign",
        "酸嘢",
        bg_hex="#b51946",
        fg_hex="#fff4d4",
        border_hex="#ff7aa2",
        width=320,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 邕城老街
    textures["nn_back_sign"] = make_cjk_sign_image(
        "Tex_NN_Back_Sign",
        "邕城老街",
        bg_hex="#59361a",
        fg_hex="#ffe9a6",
        border_hex="#d9a441",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Green Nanning Metro Emblem Totem (Mat_Metro_Logo): 邕轨
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_NN_Metro",
        "邕轨",
        bg_hex="#138c54",
        fg_hex="#ffffff",
        border_hex="#a6ffd0",
    )
    return textures


def create_nanning_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c27a46", soil_dark_hex="#5c493e", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Refine contract materials cleanly (remove old datablocks first to avoid .001 suffixes!)
    for k in ("pa_glass", "bamboo_glass", "pa_steel"):
        if k in M and M[k] is not None:
            bpy.data.materials.remove(M[k], do_unlink=True)

    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#1f5a8c"),
        roughness=0.12,
        metallic=0.28,
        specular=0.86,
        coat=0.60,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#247b96"),
        roughness=0.12,
        metallic=0.22,
        specular=0.84,
        coat=0.60,
    )
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#eff3f8"),
        roughness=0.22,
        metallic=0.64,
        specular=0.74,
    )

    M.update({
        # Green City Emerald & Tropical Hibiscus Palette
        "nn_emerald": make_mat("Mat_NN_Emerald", hex_col("#149458"), roughness=0.26, metallic=0.16, coat=0.48),
        "nn_emerald_dark": make_mat("Mat_NN_Emerald_Dark", hex_col("#0c5e3a"), roughness=0.38),
        "nn_lime_taxi": make_mat("Mat_NN_Taxi_Lime", hex_col("#4ec748"), roughness=0.22, coat=0.58),
        "nn_teal_van": make_mat("Mat_NN_Shuttle_Teal", hex_col("#159494"), roughness=0.24, coat=0.52),
        "nn_petal_white": make_mat("Mat_NN_Petal_White", hex_col("#f5f7fa"), roughness=0.28, metallic=0.18, specular=0.62, coat=0.34),
        "nn_petal_rib": make_mat("Mat_NN_Petal_Rib", hex_col("#d4dce6"), roughness=0.32, metallic=0.45),
        "nn_stone_light": make_mat("Mat_NN_Stone_Light", hex_col("#dcd8ce"), roughness=0.62),

        # SanJie LiangXiang Guangxi Qilou Arcade Palette
        "gx_grey_brick": make_mat("Mat_NN_Grey_Brick", hex_col("#83878e"), roughness=0.74, specular=0.16),
        "gx_brick_dark": make_mat("Mat_NN_Brick_Dark", hex_col("#5a5f68"), roughness=0.78),
        "gx_ochre": make_mat("Mat_NN_Ochre", hex_col("#deb06a"), roughness=0.60, specular=0.20),
        "gx_ochre_trim": make_mat("Mat_NN_Ochre_Trim", hex_col("#f2e0ba"), roughness=0.58),
        "gx_teak": make_mat("Mat_NN_Teak_Wood", hex_col("#5e341c"), roughness=0.54),
        "gx_shutter_green": make_mat("Mat_NN_Shutter_Green", hex_col("#1c7d52"), roughness=0.46),
        "gx_roof_tile": make_mat("Mat_NN_Roof_Tile", hex_col("#444c57"), roughness=0.52),
        "gx_gold": make_mat("Mat_NN_Gold", hex_col("#dea83a"), roughness=0.30, metallic=0.56),
        "gx_noodle_soup": make_mat("Mat_NN_Noodle_Soup", hex_col("#d95926"), roughness=0.34),

        # Tropical Foliage & Bright Crimson Hibiscus (南宁市花朱槿花)
        "trop_dark": make_mat("Mat_NN_Trop_Dark", hex_col("#1d6b34"), roughness=0.60),
        "trop_mid": make_mat("Mat_NN_Trop_Mid", hex_col("#2f9446"), roughness=0.58),
        "trop_lime": make_mat("Mat_NN_Trop_Lime", hex_col("#58ba4c"), roughness=0.56),
        "hibiscus_crimson": make_mat("Mat_NN_Hibiscus_Crimson", hex_col("#e62450"), roughness=0.42),
        "hibiscus_coral": make_mat("Mat_NN_Hibiscus_Coral", hex_col("#ff5268"), roughness=0.44),
        "hibiscus_pink": make_mat("Mat_NN_Hibiscus_Pink", hex_col("#c41846"), roughness=0.44),

        # Signage (exact WebGL emissive contract names!)
        "nn_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#691916"), roughness=0.24, emission_strength=em_sign, image=textures["nn_main_sign"], image_emission=True),
        "nn_vert_sign": make_mat("Mat_PA_Sign", hex_col("#0f5c3a"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["nn_vert_sign"], image_emission=True),
        "nn_green_sign": make_mat("Mat_Neon_Cyan", hex_col("#0b3b2c"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["nn_green_sign"], image_emission=True),
        "nn_side_sign": make_mat("Mat_Neon_Pink", hex_col("#b51946"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["nn_side_sign"], image_emission=True),
        "nn_back_sign": make_mat("Mat_Neon_Purple", hex_col("#59361a"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["nn_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#138c54"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),
    })
    return M


# ---------------------------------------------------------------------------
# Geometry Helpers: Tapered Chamfered Prism & Sculpted Hibiscus Petal
# ---------------------------------------------------------------------------
def build_tapered_chamfer_shaft(name, z0, z1, r0, r1, chamfer_ratio, mat, parent):
    """Build a crisp 8-sided chamfered-square tapering supertall tower prism."""
    bm = bmesh.new()
    def make_ring(z, r):
        c = r * chamfer_ratio
        pts = [
            (-r + c, -r), ( r - c, -r), ( r, -r + c), ( r,  r - c),
            ( r - c,  r), (-r + c,  r), (-r,  r - c), (-r, -r + c),
        ]
        return [bm.verts.new((x, y, z)) for x, y in pts]

    bot = make_ring(z0, r0)
    top = make_ring(z1, r1)
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    for i in range(8):
        j = (i + 1) % 8
        bm.faces.new([bot[i], bot[j], top[j], top[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_hibiscus_petal(name, angle_rad, r_base, z_base, height, mat, parent):
    """Build one sculpted outward-blooming snow-white ribbed Hibiscus (朱槿花) dome petal."""
    bm = bmesh.new()
    # Parametric cross-sections from base (t=0) to gracefully outward-flaring blooming tip (t=1):
    # Narrower scalloped waist reveals luminous turquoise glass dome between all 12 white petals!
    slices = [
        (0.00, r_base + 0.03, 0.112, 0.044),
        (0.24, r_base + 0.16, 0.132, 0.048),
        (0.52, r_base + 0.18, 0.128, 0.046),
        (0.76, r_base + 0.06, 0.104, 0.040),
        (0.92, r_base - 0.06, 0.068, 0.032),
        (1.00, r_base + 0.06, 0.018, 0.022),  # unmistakable outward-blooming Hibiscus petal flare!
    ]
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    tx, ty = -sa, ca  # tangent vector

    rings = []
    for t, rad, hw, th in slices:
        z = z_base + t * height
        # 4-point diamond/cambered cross-section per slice (outer ridge, right edge, inner belly, left edge)
        p_out = ((rad + th * 0.65) * ca, (rad + th * 0.65) * sa, z)
        p_rgt = (rad * ca + hw * tx,     rad * sa + hw * ty,     z)
        p_in  = ((rad - th * 0.45) * ca, (rad - th * 0.45) * sa, z)
        p_lft = (rad * ca - hw * tx,     rad * sa - hw * ty,     z)
        rings.append([bm.verts.new(p) for p in (p_out, p_rgt, p_in, p_lft)])

    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    for s_i in range(len(rings) - 1):
        rA, rB = rings[s_i], rings[s_i + 1]
        for k in range(4):
            kn = (k + 1) % 4
            bm.faces.new([rA[k], rA[kn], rB[kn], rB[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=True)


# ---------------------------------------------------------------------------
# Landmark #1: Guangxi China Resources Tower (广西华润大厦 — 403m Diamond Crown)
# ---------------------------------------------------------------------------
def build_china_resources_tower(root, M):
    # Centered at (-2.36, 1.14, 0.0), footprint 1.56 x 1.56 -> y_max = 1.92 <= 2.42
    bg = make_empty("Landmark_ChinaResources_Tower", location=(-2.36, 1.14, 0.0), parent=root)

    # 1. Terraced Tropical Stone & Emerald-Garden Podium (z = 0.0..0.48)
    box_obj("CR_PlazaBase",  (0.0, 0.0, 0.06), (1.58, 1.58, 0.12), M["nn_stone_light"], bevel=0.020, parent=bg)
    box_obj("CR_GardenRim",  (0.0, 0.0, 0.13), (1.44, 1.44, 0.04), M["lawn_green"], bevel=0.010, parent=bg)
    # Hibiscus tropical flower accents along podium garden corners
    for hi, (hx, hy) in enumerate(((-0.62, -0.62), (0.62, -0.62), (0.62, 0.62), (-0.62, 0.62))):
        sphere_obj(f"CR_PodBush_{hi}",   (hx, hy, 0.21), (0.12, 0.12, 0.09), M["trop_mid"], subdivisions=2, parent=bg)
        sphere_obj(f"CR_PodFlower_{hi}", (hx * 0.96, hy * 0.96, 0.27), 0.048, M["hibiscus_crimson"], subdivisions=2, parent=bg)
    box_obj("CR_PodiumCore", (0.0, 0.0, 0.30), (1.26, 1.26, 0.34), M["pa_glass"], bevel=0.018, parent=bg)
    box_obj("CR_PodiumCap",  (0.0, 0.0, 0.48), (1.32, 1.32, 0.06), M["pa_steel"], bevel=0.012, parent=bg)
    for tag, loc, dims in (
        ("F", (0.0, -0.635, 0.28), (0.84, 0.03, 0.26)),
        ("R", ( 0.635, 0.0, 0.28), (0.03, 0.84, 0.26)),
        ("B", (0.0,  0.635, 0.28), (0.84, 0.03, 0.26)),
        ("L", (-0.635, 0.0, 0.28), (0.03, 0.84, 0.26)),
    ):
        box_obj(f"CR_Atrium_{tag}", loc, dims, M["podium_glass"], bevel=0.006, parent=bg)

    # 2. Soaring Tapered Faceted Sapphire-and-Silver Tower Shaft (z = 0.48..4.64)
    # 3 gracefully tapering chamfered-square segments giving the iconic slender 403m silhouette!
    segments = [
        ("S1", 0.48, 2.02, 0.56, 0.50),
        ("S2", 2.02, 3.48, 0.50, 0.43),
        ("S3", 3.48, 4.64, 0.43, 0.35),
    ]
    chamfer_r = 0.24
    for sname, z0, z1, r0, r1 in segments:
        build_tapered_chamfer_shaft(f"CR_Shaft_{sname}", z0, z1, r0, r1, chamfer_r, M["pa_glass"], bg)
        # Sleek gleaming silver horizontal mechanical/setback belt collar + subtle LED rim
        build_tapered_chamfer_shaft(f"CR_Belt_{sname}", z1 - 0.03, z1 + 0.03, r1 + 0.022, r1 + 0.022, chamfer_r, M["pa_steel"], bg)
        build_tapered_chamfer_shaft(f"CR_BeltLED_{sname}", z1 + 0.028, z1 + 0.048, r1 + 0.024, r1 + 0.024, chamfer_r, M["cbd_led_cyan"] if sname != "S2" else M["cbd_led_gold"], bg)

    # 8 Continuous Gleaming Silver Corner Vertical Fins climbing all the way into the diamond crown!
    def chamfer_pts(r):
        c = r * chamfer_r
        return [
            (-r + c, -r), ( r - c, -r), ( r, -r + c), ( r,  r - c),
            ( r - c,  r), (-r + c,  r), (-r,  r - c), (-r, -r + c),
        ]

    p_bot = chamfer_pts(0.57)
    p_mid1 = chamfer_pts(0.51)
    p_mid2 = chamfer_pts(0.44)
    p_top = chamfer_pts(0.36)
    for fi in range(8):
        pts = [
            (p_bot[fi][0],  p_bot[fi][1],  0.48),
            (p_mid1[fi][0], p_mid1[fi][1], 2.02),
            (p_mid2[fi][0], p_mid2[fi][1], 3.48),
            (p_top[fi][0],  p_top[fi][1],  4.64),
        ]
        tube_curve(f"CR_CornerFin_{fi}", pts, 0.020, M["pa_steel"], parent=bg, bevel_res=3)
        # Alternate vertical dynamic LED light-show spines on chamfered edges!
        if fi in (1, 2, 5, 6):
            lmat = M["cbd_led_cyan"] if fi in (1, 5) else M["cbd_led_gold"]
            led_pts = [(p[0] * 1.03, p[1] * 1.03, p[2]) for p in pts]
            tube_curve(f"CR_LED_Spine_{fi}", led_pts, 0.013, lmat, parent=bg, bevel_res=3)

    # Center vertical silver mullion ribs on the 4 main cardinal faces
    for fi, (dx, dy) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        pts = [
            (dx * 0.568, dy * 0.568, 0.50),
            (dx * 0.508, dy * 0.508, 2.02),
            (dx * 0.438, dy * 0.438, 3.48),
            (dx * 0.358, dy * 0.358, 4.64),
        ]
        tube_curve(f"CR_CardRib_{fi}", pts, 0.016, M["pa_steel"], parent=bg, bevel_res=3)

    # Glowing Office Window Bands cleanly tucked onto all 4 main facades
    rng = random.Random(7710)
    for s_idx, (_, z0, z1, r0, r1) in enumerate(segments):
        zc = z0 + 0.16
        row_i = 0
        while zc < z1 - 0.10:
            t = (zc - z0) / max(z1 - z0, 1e-4)
            rc = r0 + (r1 - r0) * t + 0.004
            span = rc * 0.42
            for seg_i, offs in enumerate((-span, span)):
                if rng.random() < 0.65:
                    wmat = M["window_lit_warm"] if (row_i + seg_i) % 2 == 0 else M["window_lit_soft"]
                    box_obj(f"CR_WinF_{s_idx}_{row_i}_{seg_i}", (offs, -rc, zc), (rc * 0.46, 0.010, 0.064), wmat, bevel=0.002, parent=bg)
                    box_obj(f"CR_WinB_{s_idx}_{row_i}_{seg_i}", (offs,  rc, zc), (rc * 0.46, 0.010, 0.064), wmat, bevel=0.002, parent=bg)
                    box_obj(f"CR_WinR_{s_idx}_{row_i}_{seg_i}", ( rc, offs, zc), (0.010, rc * 0.46, 0.064), wmat, bevel=0.002, parent=bg)
                    box_obj(f"CR_WinL_{s_idx}_{row_i}_{seg_i}", (-rc, offs, zc), (0.010, rc * 0.46, 0.064), wmat, bevel=0.002, parent=bg)
            zc += 0.21
            row_i += 1

    # 3. Unmistakable Faceted Crystalline Diamond-Cut Crown (z = 4.64..5.48)!
    # Inner illuminated crystal core + 8 angled diamond facet steel ribs converging to an open crystalline peak!
    build_tapered_chamfer_shaft("CR_Crown_Glass", 4.64, 5.26, 0.34, 0.12, chamfer_r, M["bamboo_crown"], bg)
    # Faceted diagonal diamond-cut exoskeleton framing the crown
    p_c0 = chamfer_pts(0.36)
    p_c1 = chamfer_pts(0.24)
    p_c2 = chamfer_pts(0.08)
    for fi in range(8):
        fn = (fi + 1) % 8
        # Rising tapered diamond corner ribs to summit!
        tube_curve(f"CR_CrownRib_{fi}", [
            (p_c0[fi][0], p_c0[fi][1], 4.64),
            (p_c1[fi][0], p_c1[fi][1], 5.04),
            (p_c2[fi][0], p_c2[fi][1], 5.38),
        ], 0.019, M["pa_steel"], parent=bg, bevel_res=3)
        # Diagonal diamond facet cross-edges!
        lmat = M["cbd_led_cyan"] if fi % 2 == 0 else M["cbd_led_gold"]
        tube_curve(f"CR_CrownDiag_{fi}", [
            (p_c0[fi][0], p_c0[fi][1], 4.64),
            (p_c1[fn][0], p_c1[fn][1], 5.04),
        ], 0.014, lmat, parent=bg, bevel_res=2)
    # Summit illuminated ring + slender spire finial reaching z = 5.48
    cyl_obj("CR_CrownTopRing", (0.0, 0.0, 5.38), 0.10, 0.04, M["pa_steel"], vertices=8, parent=bg)
    cyl_obj("CR_CrownTip",     (0.0, 0.0, 5.44), 0.032, 0.12, M["cbd_led_gold"], vertices=8, radius2=0.010, parent=bg)
    sphere_obj("CR_CrownOrb",  (0.0, 0.0, 5.50), 0.028, M["bamboo_crown"], subdivisions=2, parent=bg)

    return bg


# ---------------------------------------------------------------------------
# Landmark #2: Nanning International Convention Center Hibiscus Dome (朱槿花穹顶)
# ---------------------------------------------------------------------------
def build_nanning_hibiscus_dome(root, M):
    # Centered at (0.30, 1.52, 0.0), footprint radius ~0.77 -> y_max = 1.52 + 0.77 = 2.29 <= 2.42!
    hg = make_empty("Landmark_Nanning_HibiscusDome", location=(0.30, 1.52, 0.0), parent=root)

    # 1. Terraced Emerald Garden & White-Stone Stepped Plaza (z = 0.0..0.46)
    box_obj("NN_PlazaBase",   (0.0, 0.0, 0.055), (1.64, 1.54, 0.11), M["nn_stone_light"], bevel=0.020, parent=hg)
    box_obj("NN_EmeraldDeck", (0.0, 0.0, 0.125), (1.50, 1.40, 0.045), M["lawn_green"], bevel=0.012, parent=hg)
    # Circular stepped limestone plinth rising from the emerald terrace
    cyl_obj("NN_Step1", (0.0, 0.0, 0.19), 0.72, 0.10, M["nn_stone_light"], vertices=24, bevel=0.012, parent=hg)
    cyl_obj("NN_Step2", (0.0, 0.0, 0.28), 0.64, 0.10, M["nn_petal_white"], vertices=24, bevel=0.012, parent=hg)
    # Crimson hibiscus garden clusters in the 4 emerald terrace corners
    for hi, (hx, hy) in enumerate(((-0.62, -0.58), (0.62, -0.58), (0.62, 0.58), (-0.62, 0.58))):
        sphere_obj(f"NN_TerrBush_{hi}",  (hx, hy, 0.20), (0.14, 0.14, 0.09), M["trop_mid"], subdivisions=2, parent=hg)
        sphere_obj(f"NN_TerrBloom_{hi}", (hx, hy, 0.27), 0.056, M["hibiscus_crimson"], subdivisions=2, parent=hg)

    # 2. Circular Glass Colonnade Drum Base (z = 0.32..0.92)
    cyl_obj("NN_DrumGlass", (0.0, 0.0, 0.60), 0.54, 0.56, M["bamboo_glass"], vertices=24, parent=hg)
    cyl_obj("NN_DrumGlow",  (0.0, 0.0, 0.58), 0.50, 0.34, M["window_lit_warm"], vertices=24, parent=hg)
    cyl_obj("NN_DrumRim",   (0.0, 0.0, 0.90), 0.62, 0.075, M["nn_petal_white"], vertices=24, bevel=0.014, parent=hg)
    cyl_obj("NN_DrumLED",   (0.0, 0.0, 0.945), 0.63, 0.022, M["cbd_led_cyan"], vertices=24, parent=hg)
    # 12 crisp white radial colonnade columns ringing the glass hall drum!
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        cx, cy = math.cos(ang) * 0.575, math.sin(ang) * 0.575
        cyl_obj(f"NN_DrumCol_{k}", (cx, cy, 0.60), 0.026, 0.56, M["nn_petal_white"], vertices=10, parent=hg)

    # 3. Unmistakable Sculptural 12-Petal Blooming White-and-Glass Hibiscus Flower Dome (z = 0.92..2.86)!
    # Inner glowing sapphire-cyan hemispherical glass dome clearly gleaming through the 12 blooming petal bays!
    sphere_obj("NN_InnerGlassDome", (0.0, 0.0, 1.62), (0.62, 0.62, 0.98), M["bamboo_glass"], subdivisions=3, parent=hg)
    sphere_obj("NN_InnerWarmCore",  (0.0, 0.0, 1.58), (0.52, 0.52, 0.80), M["window_lit_soft"], subdivisions=2, parent=hg)

    # 12 Sculpted Snow-White Outward-Blooming Hibiscus Petals arranged symmetrically at 30° intervals!
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        pmat = M["nn_petal_white"] if k % 2 == 0 else M["nn_petal_rib"]
        build_hibiscus_petal(f"NN_HibiscusPetal_{k}", ang, r_base=0.52, z_base=0.90, height=1.74, mat=pmat, parent=hg)

        # Delicate glowing spine accent tucked along the inner valley between every pair of petals!
        ang_mid = ((k + 0.5) / 12.0) * 2.0 * math.pi
        ca, sa = math.cos(ang_mid), math.sin(ang_mid)
        rib_pts = [
            (ca * 0.54, sa * 0.54, 0.96),
            (ca * 0.58, sa * 0.58, 1.56),
            (ca * 0.45, sa * 0.45, 2.24),
            (ca * 0.24, sa * 0.24, 2.66),
        ]
        lmat = M["cbd_led_cyan"] if k % 3 == 0 else (M["cbd_led_gold"] if k % 3 == 1 else M["cbd_led_magenta"])
        tube_curve(f"NN_PetalSeamLED_{k}", rib_pts, 0.012, lmat, parent=hg, bevel_res=2)

    # 4. Luminous Hibiscus Crown Oculus & Golden Stamen Finial (reaching z ≈ 3.16!)
    cyl_obj("NN_OculusRing",   (0.0, 0.0, 2.68), 0.26, 0.12, M["nn_petal_white"], vertices=12, bevel=0.012, parent=hg)
    sphere_obj("NN_OculusGlow",(0.0, 0.0, 2.78), (0.20, 0.20, 0.18), M["bamboo_crown"], subdivisions=3, parent=hg)
    cyl_obj("NN_StamenSpire",  (0.0, 0.0, 2.98), 0.032, 0.30, M["gx_gold"], vertices=10, radius2=0.010, parent=hg)
    sphere_obj("NN_StamenTip", (0.0, 0.0, 3.16), 0.038, M["cbd_led_gold"], subdivisions=2, parent=hg)

    return hg


# ---------------------------------------------------------------------------
# Hero Street Building: SanJie LiangXiang Guangxi Old-Friend Noodle Arcade
# ---------------------------------------------------------------------------
def build_sanjie_noodle_arcade(root, M):
    # Centered at (-0.34, -0.20, 0.0), W = 2.08, D = 1.08 -> front wall y = -0.74, back wall y = +0.34
    # Strict safety: all awnings, tables, stools & lanterns stay at y_world >= -1.12!
    hg = make_empty("Hero_SanJie_NoodleArcade", location=(-0.34, -0.20, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.86

    # 1. Ground Floor: Guangxi Qilou Grey-Brick Arcade & Warm Glowing Old-Friend Noodle Counter (老友粉)
    box_obj("SJ_GroundCore", (0.0, 0.12, H_g / 2.0), (W - 0.14, D - 0.28, H_g), M["gx_grey_brick"], bevel=0.018, parent=hg)
    # Recessed glowing noodle shop showcase & open serving window
    box_obj("SJ_ShopWinL", (-0.52, -0.28, 0.40), (0.64, 0.045, 0.50), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("SJ_ShopWinR", ( 0.52, -0.28, 0.40), (0.64, 0.045, 0.50), M["podium_glass"], bevel=0.008, parent=hg)
    box_obj("SJ_ShopDoor", ( 0.00, -0.29, 0.36), (0.30, 0.045, 0.62), M["gx_teak"], bevel=0.008, parent=hg)
    box_obj("SJ_DoorGl",   ( 0.00, -0.305, 0.42), (0.20, 0.022, 0.42), M["shop_interior"], bevel=0.004, parent=hg)
    # Carved dark teak lintel beam across the arcade shopfront
    box_obj("SJ_TimberLintel", (0.0, -D / 2.0 + 0.06, H_g - 0.06), (W - 0.08, 0.10, 0.085), M["gx_teak"], bevel=0.010, parent=hg)

    # 4 Front Guangxi Qilou Grey-Brick & Ochre Arcade Pillars
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        box_obj(f"SJ_Pillar_{idx}",     (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["gx_grey_brick"], bevel=0.014, parent=hg)
        box_obj(f"SJ_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.08), (0.18, 0.18, 0.16), M["gx_ochre_trim"], bevel=0.012, parent=hg)

    # Tropical Emerald-Green & Ochre Striped Qilou Awning (y_local = -0.70 -> y_world = -0.90 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["gx_shutter_green"] if si % 2 == 0 else M["gx_ochre_trim"]
        box_obj(f"SJ_Awning_{si}", (sx, -D / 2.0 - 0.10, H_g - 0.09), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Outdoor Old-Friend Noodle Tables + Steaming Laoyoufen Bowls & Wooden Stools (y_world = -0.88 >= -1.12!)
    for idx, tx in enumerate((-0.62, 0.42)):
        ty = -D / 2.0 - 0.14
        cyl_obj(f"SJ_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.024, M["gx_teak"], vertices=16, parent=hg)
        cyl_obj(f"SJ_TableLeg_{idx}", (tx, ty, 0.098), 0.020, 0.18, M["gx_teak"], vertices=10, parent=hg)
        # Steaming Guangxi Old-Friend Noodle bowl (老友粉) + sour pickled fruit cup (酸嘢)
        cyl_obj(f"SJ_Bowl_{idx}", (tx - 0.025, ty, 0.224), 0.042, 0.030, M["gx_ochre_trim"], vertices=14, parent=hg)
        cyl_obj(f"SJ_Soup_{idx}", (tx - 0.025, ty, 0.240), 0.034, 0.008, M["gx_noodle_soup"], vertices=12, parent=hg)
        cyl_obj(f"SJ_Suanye_{idx}", (tx + 0.044, ty + 0.01, 0.224), 0.022, 0.032, M["hibiscus_coral"], vertices=10, parent=hg)
        for dx, smat in ((-0.130, M["stool_red"]), (0.130, M["gx_shutter_green"])):
            cyl_obj(f"SJ_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # 2. Second Story: Warm Ochre & Grey-Brick Guangxi Qilou with Tropical Green Louvered Shutters!
    z_u = H_g + H_u / 2.0
    box_obj("SJ_UpperCore", (0.0, 0.02, z_u), (W, D - 0.04, H_u), M["gx_ochre"], bevel=0.020, parent=hg)
    box_obj("SJ_MidSlab",   (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.072), M["gx_ochre_trim"], bevel=0.014, parent=hg)
    box_obj("SJ_TopCornice",(0.0, 0.0, H_g + H_u + 0.02), (W + 0.10, D + 0.10, 0.080), M["gx_grey_brick"], bevel=0.015, parent=hg)
    # Corner grey-brick structural pilasters framing the ochre facade
    for px in (-0.98, 0.98):
        box_obj(f"SJ_CornerPil_{px:.2f}", (px, -D / 2.0 + 0.03, z_u), (0.12, 0.12, H_u), M["gx_grey_brick"], bevel=0.012, parent=hg)

    # 3 Warm Upper Windows flanked by Iconic Tropical Emerald-Green Louvered Wooden Shutters!
    for bi, bx in enumerate((-0.64, 0.0, 0.64)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"SJ_WinFrame_{bi}", (bx, -D / 2.0 + 0.01, z_u + 0.04), (0.34, 0.040, 0.48), M["gx_teak"], bevel=0.008, parent=hg)
        box_obj(f"SJ_WinGlass_{bi}", (bx, -D / 2.0 - 0.002, z_u + 0.04), (0.26, 0.022, 0.40), wmat, bevel=0.004, parent=hg)
        # Open tropical green louvered shutters on left & right of each window!
        for sd in (-1.0, 1.0):
            box_obj(f"SJ_Shutter_{bi}_{sd:.0f}", (bx + sd * 0.21, -D / 2.0 - 0.010, z_u + 0.04), (0.10, 0.026, 0.46), M["gx_shutter_green"], bevel=0.005, parent=hg)
        # Carved dark teak balcony sill balustrade
        box_obj(f"SJ_BalcRail_{bi}", (bx, -D / 2.0 - 0.020, z_u - 0.22), (0.46, 0.040, 0.045), M["gx_teak"], bevel=0.006, parent=hg)

    # Right Elevation facing Road B: Green-shuttered upper window + ground tiled showcase
    box_obj("SJ_SideWinU", (W / 2.0 + 0.008, 0.04, z_u + 0.04), (0.036, 0.40, 0.46), M["gx_teak"], bevel=0.008, parent=hg)
    box_obj("SJ_SideGlU",  (W / 2.0 + 0.018, 0.04, z_u + 0.04), (0.022, 0.32, 0.38), M["window_lit_warm"], bevel=0.004, parent=hg)
    for sd in (-1.0, 1.0):
        box_obj(f"SJ_SideShut_{sd:.0f}", (W / 2.0 + 0.020, 0.04 + sd * 0.24, z_u + 0.04), (0.024, 0.09, 0.44), M["gx_shutter_green"], bevel=0.004, parent=hg)
    box_obj("SJ_SideWinG", (W / 2.0 - 0.05, 0.12, 0.40), (0.04, 0.44, 0.46), M["podium_glass"], bevel=0.008, parent=hg)

    # 3. Traditional Lingnan / Guangxi Stepped Parapet Pediment & Sloped Grey-Tile Roof!
    z_r = H_g + H_u + 0.06
    # Sloped pitched grey-tile roof tucked behind ornate stepped qilou gable crown
    bm = bmesh.new()
    hw, hd, rh = W * 0.48, D * 0.46, 0.36
    v0 = bm.verts.new((-hw, -hd, 0.0))
    v1 = bm.verts.new(( hw, -hd, 0.0))
    v2 = bm.verts.new(( hw,  hd, 0.0))
    v3 = bm.verts.new((-hw,  hd, 0.0))
    v4 = bm.verts.new((-hw,  0.0, rh))
    v5 = bm.verts.new(( hw,  0.0, rh))
    bm.faces.new([v3, v2, v1, v0])
    bm.faces.new([v0, v1, v5, v4])
    bm.faces.new([v2, v3, v4, v5])
    bm.faces.new([v0, v4, v3])
    bm.faces.new([v1, v2, v5])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("SJ_PitchedRoof", bm, M["gx_roof_tile"], location=(0.0, 0.02, z_r), parent=hg, smooth=False)
    box_obj("SJ_RoofRidge", (0.0, 0.02, z_r + rh + 0.02), (W * 0.98, 0.075, 0.055), M["gx_grey_brick"], bevel=0.010, parent=hg)
    # Ornate front Guangxi Qilou stepped gable parapet (山花女儿墙)
    box_obj("SJ_ParapetLow", (0.0, -D / 2.0 + 0.04, z_r + 0.11), (W + 0.02, 0.09, 0.22), M["gx_ochre_trim"], bevel=0.014, parent=hg)
    box_obj("SJ_ParapetMid", (0.0, -D / 2.0 + 0.04, z_r + 0.26), (1.16, 0.11, 0.14), M["gx_grey_brick"], bevel=0.014, parent=hg)
    box_obj("SJ_ParapetTop", (0.0, -D / 2.0 + 0.04, z_r + 0.38), (0.64, 0.12, 0.12), M["gx_ochre"], bevel=0.014, parent=hg)
    box_obj("SJ_ParapetCap", (0.0, -D / 2.0 + 0.04, z_r + 0.46), (0.72, 0.14, 0.045), M["gx_shutter_green"], bevel=0.008, parent=hg)

    # 4. Crisp Non-Mirrored Chinese Signboards via sign_box!
    # (a) Main Fascia: 老友粉
    sign_box("Sign_NN_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.14, 0.07, 0.34), M["nn_main_sign"], M["gx_gold"], face_axis="y", parent=hg)
    # (b) Left Projecting Vertical Sign: 三街两巷
    sign_box("Sign_NN_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.46), (0.28, 0.08, 0.74), M["nn_vert_sign"], M["gx_teak"], face_axis="y", parent=hg)
    for bz in (H_g + 0.24, H_g + 0.66):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.030, 0.030), M["gx_teak"], bevel=0.005, parent=hg)
    # (c) Upper Right Projecting Sign: 绿城南宁
    sign_box("Sign_NN_Green", (W / 2.0 + 0.35, -0.46, H_g + 0.72), (0.58, 0.072, 0.25), M["nn_green_sign"], M["nn_emerald"], face_axis="y", parent=hg)
    for bz in (H_g + 0.64, H_g + 0.80):
        box_obj(f"Sign_Green_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=hg)
    # (d) Side Street Plaque facing Road B: 酸嘢
    sign_box("Sign_NN_Side", (W / 2.0 + 0.045, 0.12, H_g + 0.04), (0.07, 0.56, 0.26), M["nn_side_sign"], M["gx_gold"], face_axis="x", parent=hg)

    # 5. Back Elevation 360° Complete Detail (Green-Shuttered Windows, Teak Door, AC Units & 邕城老街 Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"SJ_BackWin_{bx:.2f}",  (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=hg)
        box_obj(f"SJ_BackShutL_{bx:.2f}",(bx - 0.19, D / 2.0 + 0.018, z_u + 0.04), (0.08, 0.024, 0.36), M["gx_shutter_green"], bevel=0.004, parent=hg)
        box_obj(f"SJ_BackShutR_{bx:.2f}",(bx + 0.19, D / 2.0 + 0.018, z_u + 0.04), (0.08, 0.024, 0.36), M["gx_shutter_green"], bevel=0.004, parent=hg)
    box_obj("SJ_BackDoor",     (0.0, D / 2.0 + 0.020, 0.34), (0.34, 0.04, 0.60), M["gx_teak"], bevel=0.008, parent=hg)
    box_obj("SJ_BackDoorTrim", (0.0, D / 2.0 + 0.014, 0.35), (0.42, 0.03, 0.66), M["gx_ochre_trim"], bevel=0.006, parent=hg)
    sign_box("Sign_NN_Back",   (0.28, D / 2.0 + 0.06, 0.82), (0.66, 0.065, 0.25), M["nn_back_sign"], M["gx_gold"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"SJ_BackAC_{idx}",    (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=hg)
        cyl_obj(f"SJ_BackACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.064, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Red-Gold Festive Guangxi Lanterns (Anim_Lantern_0..3) strictly inside y_world >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["gx_gold"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.038, 0.020, M["gx_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.034, 0.020, M["gx_gold"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Nanning Street Features: Lush Green-Canopy RIGHT Shelter, '邕轨' Totem & Tropical Trees
# ---------------------------------------------------------------------------
def build_nanning_street_features(root, M):
    fg = make_empty("Nanning_Street_Features", parent=root)

    # 1. Lush Green-Canopy Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    shg = make_empty("NN_GreenCanopy_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["nn_emerald_dark"], vertices=12, parent=shg)
    # Lush Green-City emerald-canopy shelter roof with living rooftop planter strip & hibiscus blooms!
    box_obj("Shelter_Canopy",    (0.0, -0.01, 0.89), (1.42, 0.60, 0.055), M["nn_emerald"], bevel=0.016, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_GreenTrim", (0.0,  0.26, 0.88), (1.42, 0.06, 0.070), M["trop_lime"], bevel=0.010, parent=shg)
    for bi, bx in enumerate((-0.46, -0.18, 0.14, 0.44)):
        sphere_obj(f"Shelter_RoofFoliage_{bi}", (bx, -0.02, 0.94), (0.14, 0.12, 0.065), M["trop_mid"], subdivisions=2, parent=shg)
        if bi % 2 == 0:
            sphere_obj(f"Shelter_RoofHibiscus_{bi}", (bx + 0.04, 0.04, 0.98), 0.042, M["hibiscus_crimson"], subdivisions=2, parent=shg)
    # Illuminated Transit Map Box facing Road B
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["nn_emerald"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Tropical teak-wood bus bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["gx_teak"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["nn_emerald_dark"], bevel=0.005, parent=shg)

    # 2. Green Nanning Metro Emblem Totem ('邕轨') at (-2.12, -0.94)
    mg = make_empty("NN_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["nn_emerald_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["nn_emerald"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["nn_emerald"], face_axis="y", parent=mg)

    # 3. Tropical Beverage Vending Kiosk tucked cleanly at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["gx_ochre_trim"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["nn_emerald"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Tropical Mango/Banyan Trees with Bright Crimson Hibiscus Accents!
    trop_mats = [M["trop_dark"], M["trop_mid"], M["trop_lime"]]
    build_tree_generic("Tree_NN_Banyan_Boulevard",  (-2.55, -3.35, 0.0), 0.98, M["tree_bark"], trop_mats, M, fg, bloom_mat=M["hibiscus_crimson"], seed=7711, style="round")
    build_tree_generic("Tree_NN_Mango_LeftPlaza",   (-3.36, -0.18, 0.0), 0.94, M["tree_bark"], trop_mats, M, fg, bloom_mat=M["hibiscus_coral"],   seed=7712, style="round")
    build_tree_generic("Tree_NN_Banyan_RightFront", ( 3.44, -3.32, 0.0), 0.82, M["tree_bark"], trop_mats, M, fg, bloom_mat=M["hibiscus_crimson"], seed=7713, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_nanning_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_nanning_textures()
    M = create_nanning_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=7710, bush_accent_mat=M["hibiscus_crimson"])
    build_china_resources_tower(root, M)
    build_nanning_hibiscus_dome(root, M)
    build_sanjie_noodle_arcade(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["nn_emerald"],
        portal_accent_mat=M["nn_emerald"],
        flower_mats=[M["hibiscus_crimson"], M["hibiscus_coral"], M["hibiscus_pink"]],
        seed=7714,
    )
    build_nanning_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["nn_emerald_dark"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.12, 2.48, 0.0)

    # Signature Nanning Vehicles:
    #   - Lime-Green & White Nanning EV Taxi (南宁绿白新能源出租车)
    #   - Tropical Teal & White City Shuttle Van (南宁青绿接驳巴士)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["nn_lime_taxi"], M["car_white"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["nn_teal_van"],  M["car_white"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.16, 2.05, 5.96), loc2=(1.60, 2.55, 4.55))

    setup_studio_and_export(
        root,
        city_slug="nanning",
        opts=opts,
        sky_top="#6eb8e8",
        sky_mid="#cae8f4",
        sky_bot="#f2f0e4",
        ortho_scale=13.6,
        target_z=1.80,
    )


if __name__ == "__main__":
    build_nanning_diorama()
