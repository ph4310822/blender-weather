"""Barcelona (巴塞罗那) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Sagrada Família (圣家族大教堂) — Antoni Gaudí's unmistakable 4 sculpted tapering honey-sandstone
                Nativity bell spires crowned with vibrant Venetian trencadís mosaic pinnacles (z ≈ 5.45),
                carved Gothic-Modernist triple Nativity portal gables with emerald Tree of Life cypress finial,
                jewel-like glowing stained-glass rose & lancet windows (`Mat_Manchu_Gold` / `Mat_Manchu_Blue` /
                `Mat_Manchu_Ruby` / `Mat_Manchu_Jade`), rear Crossing Star tower, plus warm amber & magenta
                night architectural uplighting (`Mat_CBD_LED_Gold` / `Mat_CBD_LED_Magenta`)!
  - Back-Right: Torre Glòries / Torre Agbar (荣耀塔) — Jean Nouvel's sleek bullet-shaped curved ellipsoid glass
                tower (`Mat_PA_Glass`, z ≈ 3.66, y_max <= 2.45) over a terracotta-red, fiery-orange & cobalt-blue
                banded core with luminous cyan, magenta & gold horizontal LED glow bands (`Mat_CBD_LED_Cyan` /
                `Mat_CBD_LED_Magenta` / `Mat_Bamboo_Crown`)!
  - Front-Ctr:  Eixample Catalan Modernisme Corner Tapas & Café (`CASA GAUDÍ` / `TAPAS` / `BARCELONA` / `EIXAMPLE`) —
                undulating cream-limestone facade with colorful trencadís ceramic mosaic parapet & scalloped crest,
                curved dark wrought-iron Modernisme balconies, warm amber-gold & terracotta striped awning
                (`y >= -1.12`), outdoor marble tapas tables with paella & sangria, complete 360° back elevation,
                and 4 modernist wrought-iron lanterns (`Anim_Lantern_0..3`).
  - Elevated:   TMB Barcelona crisp white elevated Metro train with crimson-red stripe + Mediterranean geranium
                & bougainvillea viaduct planters.
  - Street:     Iconic Red Diamond `M` Barcelona Metro totem, unmistakable Black-and-Yellow Barcelona Taxi
                (`Anim_Car_Taxi`), terracotta-white Catalan bakery van (`Anim_Car_KeiVan`), Mediterranean Fan Palms
                (with swaying `*_Frond_*`) & Barcelona Plane Trees, and sleek charcoal-and-red TMB bus shelter
                on LEFT sidewalk `(-2.25, -3.25)`.

Outputs:
  models/barcelona.blend, models/barcelona.glb, models/barcelona_preview.png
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
# Procedural Textures & Crisp Catalan Signage
# ---------------------------------------------------------------------------
def generate_barcelona_textures():
    textures = generate_common_textures(seed=34, sidewalk_tint=(0.82, 0.80, 0.77))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): CASA GAUDÍ
    textures["bcn_main_sign"] = make_cjk_sign_image(
        "Tex_BCN_Main",
        "CASA GAUDÍ",
        bg_hex="#183863",
        fg_hex="#ffe270",
        border_hex="#e6a832",
        width=512,
        height=144,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Sign (Mat_PA_Sign): TAPAS
    textures["bcn_tapas_sign"] = make_cjk_sign_image(
        "Tex_BCN_Tapas",
        "TAPAS",
        bg_hex="#b8242a",
        fg_hex="#fff2c8",
        border_hex="#f2bc42",
        width=384,
        height=150,
        vertical=False,
        font_style="sans",
    )
    # 3. Side Street Plaque facing Road B (Mat_Neon_Pink): BARCELONA
    textures["bcn_side_sign"] = make_cjk_sign_image(
        "Tex_BCN_Side",
        "BARCELONA",
        bg_hex="#9c1c28",
        fg_hex="#ffe680",
        border_hex="#f0b636",
        width=512,
        height=152,
        vertical=False,
        font_style="serif",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Purple): EIXAMPLE
    textures["bcn_back_sign"] = make_cjk_sign_image(
        "Tex_BCN_Back",
        "EIXAMPLE",
        bg_hex="#1c4482",
        fg_hex="#fff4d6",
        border_hex="#34a8d9",
        width=480,
        height=144,
        vertical=False,
        font_style="sans",
    )
    # 5. Barcelona Red Diamond 'M' Metro Badge (Mat_Metro_Logo)
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_BCN_Metro_M",
        "M",
        bg_hex="#d41c2c",
        fg_hex="#ffffff",
        border_hex="#ffffff",
    )
    return textures


def create_barcelona_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c67848", soil_dark_hex="#5c4a42", night_mode=night_mode)
    em_sign = 2.4 if night_mode else 0.18
    em_glass = 2.4 if night_mode else 0.32

    def replace_mat(key, name, *args, **kwargs):
        old = M.get(key)
        if old is not None:
            bpy.data.materials.remove(old, do_unlink=True)
        M[key] = make_mat(name, *args, **kwargs)

    # Torre Glòries sleek glass shroud (Mat_PA_Glass) & skylight/canopy glass (Mat_Bamboo_Glass)
    replace_mat(
        "pa_glass",
        "Mat_PA_Glass",
        hex_col("#2d5a8a"),
        roughness=0.12,
        metallic=0.28,
        specular=0.84,
        coat=0.60,
    )
    replace_mat(
        "bamboo_glass",
        "Mat_Bamboo_Glass",
        hex_col("#3a86a8"),
        roughness=0.14,
        metallic=0.22,
        specular=0.80,
        coat=0.52,
    )
    replace_mat(
        "lantern_red",
        "Mat_Lantern_Red",
        hex_col("#ffbc42"),
        roughness=0.24,
        emission_color=hex_col("#ff9d26"),
        emission_strength=3.0 if night_mode else 0.40,
    )

    M.update({
        # Sagrada Família Montjuïc Honey-Sandstone Palette
        "gaudi_sand_light": make_mat("Mat_BCN_Sand_Light", hex_col("#edd4a8"), roughness=0.64, specular=0.20),
        "gaudi_sand_mid": make_mat("Mat_BCN_Sand_Mid", hex_col("#d9b582"), roughness=0.68, specular=0.18),
        "gaudi_sand_deep": make_mat("Mat_BCN_Sand_Deep", hex_col("#b88e5a"), roughness=0.72, specular=0.16),
        "gaudi_cypress": make_mat("Mat_BCN_Cypress", hex_col("#2a8248"), roughness=0.56),

        # Glowing Stained Glass & Trencadís Venetian Mosaic Jewels (WebGL contract names!)
        "manchu_gold": make_mat("Mat_Manchu_Gold", hex_col("#f7c438"), roughness=0.22, metallic=0.25, emission_color=hex_col("#ffd24d"), emission_strength=em_glass),
        "manchu_blue": make_mat("Mat_Manchu_Blue", hex_col("#1c7cd6"), roughness=0.22, metallic=0.20, emission_color=hex_col("#2ea8ff"), emission_strength=em_glass),
        "manchu_ruby": make_mat("Mat_Manchu_Ruby", hex_col("#e0284c"), roughness=0.22, metallic=0.20, emission_color=hex_col("#ff385c"), emission_strength=em_glass),
        "manchu_jade": make_mat("Mat_Manchu_Jade", hex_col("#1cb88a"), roughness=0.22, metallic=0.20, emission_color=hex_col("#24e0a8"), emission_strength=em_glass),

        # Torre Glòries / Agbar Terracotta-Cobalt Pixelated Core Palette
        "agbar_red": make_mat("Mat_BCN_Agbar_Red", hex_col("#d43a2c"), roughness=0.28, metallic=0.24, coat=0.45),
        "agbar_orange": make_mat("Mat_BCN_Agbar_Orange", hex_col("#eb6e24"), roughness=0.28, metallic=0.22, coat=0.42),
        "agbar_cobalt": make_mat("Mat_BCN_Agbar_Cobalt", hex_col("#1b4ca8"), roughness=0.26, metallic=0.28, coat=0.48),
        "agbar_cyan_core": make_mat("Mat_BCN_Agbar_Cyan", hex_col("#1f8cb8"), roughness=0.24, metallic=0.26, coat=0.48),
        "agbar_water": make_mat("Mat_BCN_Agbar_Water", hex_col("#2498ad"), roughness=0.12, specular=0.82, coat=0.64),

        # Eixample Modernisme Tapas & Café Palette
        "eix_cream": make_mat("Mat_BCN_Eix_Cream", hex_col("#f5ead4"), roughness=0.58, specular=0.20),
        "eix_stone": make_mat("Mat_BCN_Eix_Stone", hex_col("#e2d0b2"), roughness=0.64, specular=0.18),
        "eix_terracotta": make_mat("Mat_BCN_Terracotta", hex_col("#c85232"), roughness=0.54, specular=0.22),
        "eix_amber": make_mat("Mat_BCN_Amber_Awning", hex_col("#eb9c28"), roughness=0.52),
        "eix_iron": make_mat("Mat_BCN_Wrought_Iron", hex_col("#22262e"), roughness=0.38, metallic=0.62),
        "paella_gold": make_mat("Mat_BCN_Paella_Gold", hex_col("#f0b82e"), roughness=0.42),
        "sangria_red": make_mat("Mat_BCN_Sangria_Red", hex_col("#a6182c"), roughness=0.24, coat=0.45),

        # TMB Barcelona Transit & Iconic Black-and-Yellow Taxi!
        "tmb_red": make_mat("Mat_BCN_TMB_Red", hex_col("#d41c2c"), roughness=0.24, metallic=0.16, coat=0.48),
        "tmb_charcoal": make_mat("Mat_BCN_TMB_Charcoal", hex_col("#2a3038"), roughness=0.36, metallic=0.42),
        "taxi_black": make_mat("Mat_BCN_Taxi_Black", hex_col("#1a1d24"), roughness=0.20, coat=0.62),
        "taxi_yellow": make_mat("Mat_BCN_Taxi_Yellow", hex_col("#f7c818"), roughness=0.22, coat=0.56),

        # Mediterranean Fan Palms, Plane Trees & Bougainvillea
        "palm_bark": make_mat("Mat_BCN_Palm_Bark", hex_col("#7a583d"), roughness=0.84),
        "palm_frond_a": make_mat("Mat_BCN_Palm_Frond_A", hex_col("#2d8042"), roughness=0.58),
        "palm_frond_b": make_mat("Mat_BCN_Palm_Frond_B", hex_col("#489e4e"), roughness=0.56),
        "plane_deep": make_mat("Mat_BCN_Plane_Deep", hex_col("#347a3a"), roughness=0.66),
        "plane_bright": make_mat("Mat_BCN_Plane_Bright", hex_col("#62a846"), roughness=0.64),
        "boug_magenta": make_mat("Mat_BCN_Boug_Magenta", hex_col("#d92c7a"), roughness=0.46),
        "boug_coral": make_mat("Mat_BCN_Boug_Coral", hex_col("#f05a46"), roughness=0.46),

        # Signage (exact WebGL emissive contract names!)
        "bcn_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#183863"), roughness=0.24, emission_strength=em_sign, image=textures["bcn_main_sign"], image_emission=True),
        "bcn_tapas_sign": make_mat("Mat_PA_Sign", hex_col("#b8242a"), roughness=0.24, emission_strength=em_sign, image=textures["bcn_tapas_sign"], image_emission=True),
        "bcn_side_sign": make_mat("Mat_Neon_Pink", hex_col("#9c1c28"), roughness=0.24, emission_strength=em_sign, image=textures["bcn_side_sign"], image_emission=True),
        "bcn_back_sign": make_mat("Mat_Neon_Purple", hex_col("#1c4482"), roughness=0.24, emission_strength=em_sign, image=textures["bcn_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#d41c2c"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),
    })
    return M


# ---------------------------------------------------------------------------
# Custom Mesh Helpers: Parabolic Gaudí Spires & Bullet Ellipsoid Torre Glòries
# ---------------------------------------------------------------------------
def build_gaudi_spire(name, xy, z_base, z_top, r_base, r_tip, M, parent, pinnacle_mats, uplight_mat=None):
    """Build one of Gaudí's iconic honey-sandstone tapering parabolic Nativity bell towers with mosaic pinnacle!"""
    sx, sy = xy
    h_shaft = z_top - z_base - 0.56  # leave 0.56 for vibrant mosaic pinnacle finial!
    # Smoothly tapering parabolic stone spire built via multi-ring lofted bmesh
    bm = bmesh.new()
    n_seg = 12
    n_rings = 10
    rings = []
    for ri in range(n_rings + 1):
        t = ri / float(n_rings)
        # Parabolic Gaudí taper: wider square-rounded base curving smoothly to slender bell belfry
        r = r_tip + (r_base - r_tip) * ((1.0 - t) ** 1.18)
        z = z_base + h_shaft * t
        rv = []
        for si in range(n_seg):
            ang = (si / float(n_seg)) * 2.0 * math.pi
            # Subtle 4-fold fluting near base transitioning to circular upper spire
            flute = 1.0 + 0.06 * (1.0 - t) * math.cos(4.0 * ang)
            rv.append(bm.verts.new((sx + math.cos(ang) * r * flute, sy + math.sin(ang) * r * flute, z)))
        rings.append(rv)
    bm.verts.ensure_lookup_table()
    for ri in range(n_rings):
        for si in range(n_seg):
            sj = (si + 1) % n_seg
            bm.faces.new([rings[ri][si], rings[ri][sj], rings[ri + 1][sj], rings[ri + 1][si]])
    bm.faces.new(rings[-1])
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_Shaft", bm, M["gaudi_sand_light"], parent=parent, smooth=False)

    # Honeycombed horizontal stone louver rings & dark/warm perforated slots up the bell spire!
    for li in range(7):
        lt = 0.14 + li * 0.12
        lz = z_base + h_shaft * lt
        lr = r_tip + (r_base - r_tip) * ((1.0 - lt) ** 1.18)
        cyl_obj(f"{name}_Ring_{li}", (sx, sy, lz), lr + 0.016, 0.030, M["gaudi_sand_mid"], vertices=12, parent=parent)
        if li % 2 == 1:
            cyl_obj(f"{name}_Slot_{li}", (sx, sy, lz + 0.045), lr + 0.008, 0.028, M["window_lit_warm"], vertices=12, parent=parent)

    # 4 vertical sculpted stone ribs running up each spire + optional warm/magenta night uplight flute
    for ki in range(4):
        ang = (ki / 4.0) * 2.0 * math.pi + math.pi / 4.0
        pts = []
        for rt in (0.0, 0.35, 0.70, 1.0):
            rr = r_tip + (r_base - r_tip) * ((1.0 - rt) ** 1.18) + 0.016
            pts.append((sx + math.cos(ang) * rr, sy + math.sin(ang) * rr, z_base + h_shaft * rt))
        tube_curve(f"{name}_Rib_{ki}", pts, 0.016, M["gaudi_sand_deep"], parent=parent, bevel_res=2)

    if uplight_mat is not None:
        pts_u = []
        for rt in (0.05, 0.45, 0.85):
            rr = r_tip + (r_base - r_tip) * ((1.0 - rt) ** 1.18) + 0.018
            pts_u.append((sx, sy - rr, z_base + h_shaft * rt))
        tube_curve(f"{name}_Uplight", pts_u, 0.013, uplight_mat, parent=parent, bevel_res=2)

    # Iconic Colorful Venetian Trencadís Mosaic Pinnacle Finial crowning the spire!
    z_p0 = z_base + h_shaft
    cyl_obj(f"{name}_PinNeck",  (sx, sy, z_p0 + 0.07), r_tip * 1.12, 0.14, pinnacle_mats[0], vertices=8, radius2=r_tip * 0.85, parent=parent)
    sphere_obj(f"{name}_PinOrb1",(sx, sy, z_p0 + 0.18), (r_tip * 1.15, r_tip * 1.15, 0.095), pinnacle_mats[1], subdivisions=2, parent=parent)
    cyl_obj(f"{name}_PinShaft", (sx, sy, z_p0 + 0.31), r_tip * 0.68, 0.19, M["gaudi_sand_light"], vertices=8, radius2=r_tip * 0.46, parent=parent)
    sphere_obj(f"{name}_PinOrb2",(sx, sy, z_p0 + 0.43), (r_tip * 0.92, r_tip * 0.92, 0.082), pinnacle_mats[2], subdivisions=2, parent=parent)
    # 4 tiny mosaic star-cross prongs around the pinnacle crown!
    for ki in range(4):
        ang = (ki / 4.0) * 2.0 * math.pi
        sphere_obj(f"{name}_PinStar_{ki}", (sx + math.cos(ang) * r_tip * 0.86, sy + math.sin(ang) * r_tip * 0.86, z_p0 + 0.43), 0.026, M["manchu_gold"], subdivisions=2, parent=parent)
    cyl_obj(f"{name}_PinTip",   (sx, sy, z_p0 + 0.52), r_tip * 0.34, 0.11, M["manchu_gold"], vertices=8, radius2=0.008, parent=parent)


def build_agbar_band_ring(name, rx0, ry0, rx1, ry1, z0, z1, mat, parent, segs=32, smooth=True):
    """Build one smooth curved frustum band of Torre Glòries' elliptical bullet profile."""
    bm = bmesh.new()
    v0, v1 = [], []
    for k in range(segs):
        ang = (k / float(segs)) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        v0.append(bm.verts.new((ca * rx0, sa * ry0, z0)))
        v1.append(bm.verts.new((ca * rx1, sa * ry1, z1)))
    bm.verts.ensure_lookup_table()
    for k in range(segs):
        kn = (k + 1) % segs
        bm.faces.new([v0[k], v0[kn], v1[kn], v1[k]])
    bm.faces.new(v1)
    bm.faces.new(list(reversed(v0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=smooth)


# ---------------------------------------------------------------------------
# Landmark #1: Sagrada Família (圣家族大教堂 — Gaudí's 4 Nativity Spires)
# ---------------------------------------------------------------------------
def build_sagrada_familia(root, M):
    # Centered at (-2.38, 1.16, 0.0), footprint 1.72 x 1.48 -> y_max = 1.90 <= 2.45
    sg = make_empty("Landmark_Sagrada_Familia", location=(-2.38, 1.16, 0.0), parent=root)

    # 1. Stepped Honey-Sandstone Plinth & Sculpted Basilica Nave Body (z = 0.0 .. 1.96)
    box_obj("SF_Plinth_Base", (0.0, 0.0, 0.055), (1.74, 1.50, 0.11), M["gaudi_sand_deep"], bevel=0.018, parent=sg)
    box_obj("SF_Nave_Core",   (0.0, 0.14, 0.96), (1.52, 1.12, 1.72), M["gaudi_sand_mid"], bevel=0.022, parent=sg)
    # Front Carved Nativity Facade Wall (-Y) with organic stepped Gothic-Modernist buttresses!
    box_obj("SF_Facade_Wall", (0.0, -0.34, 1.02), (1.60, 0.34, 1.84), M["gaudi_sand_light"], bevel=0.022, parent=sg)

    # Three Pointed Gothic-Modernist Nativity Portals (Hope Left, Charity Center, Faith Right)!
    for pi, (px, pw, ph, gh) in enumerate((
        (-0.50, 0.30, 0.56, 1.38),
        ( 0.00, 0.42, 0.72, 1.68),
        ( 0.50, 0.30, 0.56, 1.38),
    )):
        fy = -0.51
        # Deeply sculpted sandstone portal jambs & warm sanctuary glow
        box_obj(f"SF_PortalFrame_{pi}", (px, fy, 0.11 + ph / 2.0), (pw + 0.10, 0.08, ph), M["gaudi_sand_deep"], bevel=0.012, parent=sg)
        box_obj(f"SF_PortalGlow_{pi}",  (px, fy - 0.028, 0.11 + ph * 0.46), (pw * 0.76, 0.036, ph * 0.84), M["window_lit_warm"], bevel=0.006, parent=sg)
        # Steep pointed Gaudí Gothic-Modernist triangular portal gable rising organically above each portal!
        bm = bmesh.new()
        gw = pw * 0.68
        gz0 = 0.11 + ph - 0.04
        gzt = gz0 + (gh - ph) * 0.95
        vf = [bm.verts.new((px - gw, fy - 0.05, gz0)), bm.verts.new((px + gw, fy - 0.05, gz0)), bm.verts.new((px, fy - 0.03, gzt))]
        vb = [bm.verts.new((px - gw, fy + 0.09, gz0)), bm.verts.new((px + gw, fy + 0.09, gz0)), bm.verts.new((px, fy + 0.09, gzt))]
        bm.verts.ensure_lookup_table()
        bm.faces.new(vf)
        bm.faces.new(list(reversed(vb)))
        for k in range(3):
            kn = (k + 1) % 3
            bm.faces.new([vf[k], vb[k], vb[kn], vf[kn]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        create_mesh_object(f"SF_PortalGable_{pi}", bm, M["gaudi_sand_light"], parent=sg, smooth=False)
        # Carved organic stone finial atop each portal gable
        cyl_obj(f"SF_GablePin_{pi}", (px, fy + 0.02, gzt + 0.12), 0.036, 0.24, M["gaudi_sand_mid"], vertices=8, radius2=0.010, parent=sg)

    # Iconic Central Emerald-Green Cypress Tree of Life Finial atop the Center Charity Gable!
    cyl_obj("SF_Cypress_Trunk", (0.0, -0.49, 2.04), 0.022, 0.18, M["gaudi_sand_deep"], vertices=8, parent=sg)
    cyl_obj("SF_Cypress_Tree",  (0.0, -0.49, 2.26), 0.095, 0.34, M["gaudi_cypress"], vertices=12, radius2=0.014, parent=sg)
    sphere_obj("SF_Cypress_Dove",(0.0, -0.49, 2.45), 0.030, M["manchu_gold"], subdivisions=2, parent=sg)

    # Sculpted Front Nativity Facade Gothic-Modernist Buttress Piers & Blind Lancets (eliminates flat sandstone corners!)
    for fi, fx in enumerate((-0.72, -0.34, 0.34, 0.72)):
        box_obj(f"SF_FrontPier_{fi}", (fx, -0.525, 1.02), (0.11, 0.10, 1.84), M["gaudi_sand_deep"], bevel=0.012, parent=sg)
        cyl_obj(f"SF_FrontPin_{fi}",  (fx, -0.525, 2.06), 0.052, 0.28, M["gaudi_sand_light"], vertices=8, radius2=0.012, parent=sg)
    # Recessed decorative upper blind gothic niches on left & right bays above side portals
    for ni, nx in enumerate((-0.52, 0.52)):
        box_obj(f"SF_FrontNiche_{ni}", (nx, -0.515, 1.56), (0.16, 0.04, 0.36), M["gaudi_sand_deep"], bevel=0.008, parent=sg)
        box_obj(f"SF_FrontNicheGl_{ni}", (nx, -0.522, 1.56), (0.10, 0.025, 0.28), M["manchu_gold"] if ni == 0 else M["manchu_blue"], bevel=0.004, parent=sg)

    # Glowing Jewel Stained-Glass Rose Window raised cleanly above Eixample roof (`z = 1.62`)!
    rz = 1.62
    ry = -0.542
    cyl_obj("SF_Rose_Frame",  (0.0, ry + 0.012, rz), 0.205, 0.048, M["gaudi_sand_deep"], vertices=20, rotation=(math.radians(90), 0, 0), parent=sg)
    cyl_obj("SF_Rose_Outer",  (0.0, ry, rz), 0.172, 0.032, M["manchu_blue"], vertices=20, rotation=(math.radians(90), 0, 0), parent=sg)
    cyl_obj("SF_Rose_Mid",    (0.0, ry - 0.008, rz), 0.116, 0.030, M["manchu_ruby"], vertices=16, rotation=(math.radians(90), 0, 0), parent=sg)
    cyl_obj("SF_Rose_Core",   (0.0, ry - 0.015, rz), 0.058, 0.028, M["manchu_gold"], vertices=14, rotation=(math.radians(90), 0, 0), parent=sg)
    for pi in range(8):
        ang = (pi / 8.0) * 2.0 * math.pi
        sphere_obj(f"SF_RosePetal_{pi}", (math.cos(ang) * 0.140, ry - 0.012, rz + math.sin(ang) * 0.140), 0.024, M["manchu_gold"] if pi % 2 == 0 else M["manchu_jade"], subdivisions=2, parent=sg)

    # Side (+X, -X) & Back (+Y) Gothic-Modernist Buttresses + Glowing Stained-Glass Lancet Windows (360° polish!)
    glass_cycle = [M["manchu_gold"], M["manchu_blue"], M["manchu_ruby"], M["manchu_jade"]]
    for si, sy in enumerate((-0.14, 0.22, 0.56)):
        for sx_sign, tag in ((1.0, "R"), (-1.0, "L")):
            px = sx_sign * 0.78
            box_obj(f"SF_SideBut_{tag}_{si}", (px, sy, 0.96), (0.10, 0.12, 1.72), M["gaudi_sand_deep"], bevel=0.010, parent=sg)
            cyl_obj(f"SF_SidePin_{tag}_{si}", (px, sy, 1.94), 0.048, 0.26, M["gaudi_sand_light"], vertices=8, radius2=0.012, parent=sg)
            if si < 2:
                box_obj(f"SF_SideGl_{tag}_{si}", (sx_sign * 0.768, sy + 0.18, 1.06), (0.030, 0.14, 0.72), glass_cycle[(si * 2 + (0 if sx_sign > 0 else 1)) % 4], bevel=0.005, parent=sg)

    # Back Apse (+Y) with 3 stained-glass lancets & sculpted stone buttresses
    for bi, bx in enumerate((-0.44, 0.0, 0.44)):
        box_obj(f"SF_BackGl_{bi}", (bx, 0.71, 1.04), (0.17, 0.032, 0.82), glass_cycle[bi % 4], bevel=0.005, parent=sg)
        box_obj(f"SF_BackBut_{bi}", (bx + (0.22 if bi < 2 else -0.22), 0.72, 0.96), (0.11, 0.10, 1.74), M["gaudi_sand_deep"], bevel=0.010, parent=sg)

    # Warm Amber & Magenta Night Uplighting Ledges across Nativity Facade!
    box_obj("SF_Uplight_Gold",    (0.0, -0.525, 1.88), (1.34, 0.028, 0.024), M["cbd_led_gold"], bevel=0.004, parent=sg)
    box_obj("SF_Uplight_Magenta", (0.0, -0.530, 0.13), (1.36, 0.030, 0.024), M["cbd_led_magenta"], bevel=0.004, parent=sg)

    # 2. GAUDÍ'S UNMISTAKABLE 4 SCULPTED TAPERING NATIVITY BELL SPIRES (z = 1.65 .. 5.45)!
    #    - 2 Inner taller spires reaching z = 5.45
    #    - 2 Outer gracefully stepped spires reaching z = 4.82
    spire_specs = [
        ("SF_Spire_OuterL", (-0.64, -0.10), 1.62, 4.82, 0.21, 0.072, [M["manchu_blue"], M["manchu_gold"], M["manchu_ruby"]], M["cbd_led_magenta"]),
        ("SF_Spire_InnerL", (-0.23, -0.24), 1.74, 5.45, 0.22, 0.074, [M["manchu_ruby"], M["manchu_gold"], M["manchu_blue"]], M["cbd_led_gold"]),
        ("SF_Spire_InnerR", ( 0.23, -0.24), 1.74, 5.45, 0.22, 0.074, [M["manchu_jade"], M["manchu_gold"], M["manchu_ruby"]], M["cbd_led_gold"]),
        ("SF_Spire_OuterR", ( 0.64, -0.10), 1.62, 4.82, 0.21, 0.072, [M["manchu_gold"], M["manchu_blue"], M["manchu_jade"]], M["cbd_led_magenta"]),
    ]
    for sname, sxy, zb, zt, rb, rt, pmats, umat in spire_specs:
        build_gaudi_spire(sname, sxy, zb, zt, rb, rt, M, sg, pmats, uplight_mat=umat)

    # 3. Rear Tower of the Virgin Mary (Torre de la Mare de Déu) crowned with glowing 12-pointed Morning Star!
    #    Sculpted stone ribs & stained-glass lancets give museum-grade 360° back-orbit detail!
    cyl_obj("SF_Virgin_Base",  (0.0, 0.34, 2.38), 0.34, 1.14, M["gaudi_sand_mid"], vertices=12, radius2=0.25, parent=sg)
    cyl_obj("SF_Virgin_Upper", (0.0, 0.34, 3.28), 0.25, 0.72, M["gaudi_sand_light"], vertices=12, radius2=0.14, parent=sg)
    for vi in range(6):
        ang = (vi / 6.0) * 2.0 * math.pi
        pts_v = [
            (math.cos(ang) * 0.345, 0.34 + math.sin(ang) * 0.345, 1.84),
            (math.cos(ang) * 0.255, 0.34 + math.sin(ang) * 0.255, 2.94),
            (math.cos(ang) * 0.148, 0.34 + math.sin(ang) * 0.148, 3.64),
        ]
        tube_curve(f"SF_Virgin_Rib_{vi}", pts_v, 0.015, M["gaudi_sand_deep"], parent=sg, bevel_res=2)
        ang_w = ang + math.pi / 6.0
        box_obj(f"SF_Virgin_Lan_{vi}", (math.cos(ang_w) * 0.295, 0.34 + math.sin(ang_w) * 0.295, 2.42), (0.032, 0.075, 0.44), M["manchu_blue"] if vi % 2 == 0 else M["manchu_gold"], bevel=0.004, rotation=(0, 0, ang_w), parent=sg)
    cyl_obj("SF_Virgin_Crown", (0.0, 0.34, 3.74), 0.15, 0.22, M["manchu_blue"], vertices=12, radius2=0.06, parent=sg)
    # Glowing Morning Star finial (`Mat_CBD_LED_Gold`)!
    sphere_obj("SF_Virgin_StarCore", (0.0, 0.34, 4.02), 0.095, M["cbd_led_gold"], subdivisions=2, parent=sg)
    for si in range(6):
        ang = (si / 6.0) * math.pi
        box_obj(f"SF_Virgin_StarRay_{si}", (0.0, 0.34, 4.02), (0.30, 0.032, 0.032), M["cbd_led_gold"], bevel=0.004, rotation=(0, ang, si * 0.5), parent=sg)

    return sg


# ---------------------------------------------------------------------------
# Landmark #2: Torre Glòries / Torre Agbar (荣耀塔 — Luminous Bullet Tower)
# ---------------------------------------------------------------------------
def build_torre_glories(root, M):
    # Centered at (0.28, 1.56, 0.0), circular plaza plinth r = 0.70 -> y_max = 2.26 <= 2.45!
    tg = make_empty("Landmark_Torre_Glories", location=(0.28, 1.56, 0.0), parent=root)

    # 1. Sleek Circular Charcoal-Stone Plaza Plinth & Shimmering Turquoise Reflection Moat
    cyl_obj("Agbar_Plaza_Outer", (0.0, 0.0, 0.045), 0.70, 0.09, M["tmb_charcoal"], vertices=28, bevel=0.015, parent=tg)
    cyl_obj("Agbar_Water_Moat",  (0.0, 0.0, 0.088), 0.63, 0.026, M["agbar_water"], vertices=28, parent=tg)
    cyl_obj("Agbar_Podium_Base", (0.0, 0.0, 0.145), 0.55, 0.14, M["tmb_charcoal"], vertices=28, bevel=0.012, parent=tg)
    # Glowing ground entrance pavilion ring (`Mat_Konbini_Glass`)
    cyl_obj("Agbar_Lobby_Glow",  (0.0, 0.0, 0.23), 0.52, 0.16, M["podium_glass"], vertices=28, parent=tg)

    # 2. Iconic Bullet-Shaped Curved Ellipsoid Profile (z = 0.24 .. 3.66)!
    #    Let's define a smooth mathematical bullet curve: slight swelling near lower-mid shaft,
    #    then curving gracefully inward into Jean Nouvel's unmistakable rounded bullet summit!
    def bullet_axes(t):
        # t in [0, 1] -> z in [0.24, 3.66]
        if t < 0.62:
            # Subtle organic swell from 0.96 -> 1.00 -> 0.94
            s = 0.96 + 0.04 * math.sin((t / 0.62) * math.pi)
        else:
            # Smooth elliptical ogive bullet dome cap from t=0.62 to t=1.0
            u = (t - 0.62) / 0.38
            s = 0.96 * math.sqrt(max(0.002, 1.0 - (u ** 2.05)))
        return 0.53 * s, 0.44 * s

    z_min, z_max = 0.24, 3.66
    n_bands = 22
    # Vibrant horizontal bands transitioning from terracotta-red & coral-orange at base
    # to cobalt-blue, shimmering glass (`Mat_PA_Glass`), and glowing cyan/magenta LED strips!
    band_palette = [
        M["agbar_red"],       # 0
        M["agbar_orange"],    # 1
        M["agbar_red"],       # 2
        M["cbd_led_magenta"], # 3
        M["agbar_red"],       # 4
        M["agbar_orange"],    # 5
        M["agbar_red"],       # 6
        M["cbd_led_gold"],    # 7
        M["agbar_red"],       # 8
        M["agbar_cobalt"],    # 9
        M["cbd_led_magenta"], # 10
        M["agbar_cobalt"],    # 11
        M["pa_glass"],        # 12
        M["cbd_led_cyan"],    # 13
        M["agbar_cobalt"],    # 14
        M["agbar_cyan_core"], # 15
        M["cbd_led_cyan"],    # 16
        M["pa_glass"],        # 17
        M["cbd_led_magenta"], # 18
        M["pa_glass"],        # 19
        M["bamboo_crown"],    # 20
        M["pa_glass"],        # 21
    ]

    for bi in range(n_bands):
        t0 = bi / float(n_bands)
        t1 = (bi + 1) / float(n_bands)
        z0 = z_min + (z_max - z_min) * t0
        z1 = z_min + (z_max - z_min) * t1
        rx0, ry0 = bullet_axes(t0)
        rx1, ry1 = bullet_axes(t1)
        bmat = band_palette[bi % len(band_palette)]
        build_agbar_band_ring(f"Agbar_Band_{bi}", rx0, ry0, rx1, ry1, z0, z1, bmat, tg, segs=32, smooth=True)

        # Signature horizontal glass-louver fin rings (`Mat_PA_Glass` / `Mat_Bamboo_Glass`) wrapping the bullet facade!
        if bi < n_bands - 1:
            lmat = M["pa_glass"] if bi % 2 == 0 else M["bamboo_glass"]
            build_agbar_band_ring(
                f"Agbar_Louver_{bi}",
                rx1 + 0.022, ry1 + 0.022,
                rx1 + 0.016, ry1 + 0.016,
                z1 - 0.026, z1 + 0.008,
                lmat,
                tg,
                segs=32,
                smooth=True,
            )

    # Vertical delicate silver glass-shroud structural mullions tracing the bullet curve!
    for mi in range(12):
        ang = (mi / 12.0) * 2.0 * math.pi
        pts = []
        for k in range(13):
            t = k / 12.0
            rx, ry = bullet_axes(t)
            z = z_min + (z_max - z_min) * t
            pts.append((math.cos(ang) * (rx + 0.014), math.sin(ang) * (ry + 0.014), z))
        tube_curve(f"Agbar_Mullion_{mi}", pts, 0.007, M["pa_steel"], parent=tg, bevel_res=2)

    # Staggered illuminated pixel-window accents around the lower & mid bullet body!
    rng = random.Random(3402)
    for bi in range(1, 16, 2):
        t = (bi + 0.5) / float(n_bands)
        z = z_min + (z_max - z_min) * t
        rx, ry = bullet_axes(t)
        for pi in range(10):
            if rng.random() < 0.55:
                ang = (pi / 10.0) * 2.0 * math.pi + bi * 0.22
                px, py = math.cos(ang) * (rx + 0.010), math.sin(ang) * (ry + 0.010)
                yaw = math.atan2(math.cos(ang) * ry, -math.sin(ang) * rx)
                pmat = M["window_lit_warm"] if bi < 9 else M["cbd_led_cyan"]
                box_obj(f"Agbar_Pix_{bi}_{pi}", (px, py, z), (0.068, 0.018, 0.075), pmat, bevel=0.003, rotation=(0, 0, yaw), parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Hero Street Building: Eixample Catalan Modernisme Corner Tapas & Café
# ---------------------------------------------------------------------------
def build_eixample_tapas_cafe(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # All awnings, tables & lanterns strictly inside y >= -1.12 (curb at y = -1.18)!
    hg = make_empty("Hero_Eixample_Modernisme", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.92

    # 1. Ground Floor: Sculpted Catalan Stone Arched Tapas Bar & Glowing Interior!
    box_obj("Eix_Ground_Core", (0.0, 0.06, H_g / 2.0), (W - 0.04, D - 0.10, H_g), M["eix_stone"], bevel=0.022, parent=hg)
    # Sculpted organic Modernisme bone-like stone columns framing 3 wide arched tapas bays!
    for ci, cx in enumerate((-0.92, -0.32, 0.32, 0.92)):
        cyl_obj(f"Eix_Col_{ci}", (cx, -D / 2.0 + 0.06, H_g / 2.0), 0.068, H_g, M["eix_cream"], vertices=14, radius2=0.056, parent=hg)
        cyl_obj(f"Eix_ColBase_{ci}", (cx, -D / 2.0 + 0.06, 0.07), 0.088, 0.14, M["eix_stone"], vertices=14, parent=hg)
        cyl_obj(f"Eix_ColCap_{ci}",  (cx, -D / 2.0 + 0.06, H_g - 0.06), 0.086, 0.10, M["manchu_gold"], vertices=14, parent=hg)

    # Warm glowing Tapas Bar windows & central arched wooden doorway
    for bi, (bx, bw, wmat) in enumerate((
        (-0.62, 0.46, M["podium_glass"]),
        ( 0.00, 0.42, M["shop_interior"]),
        ( 0.62, 0.46, M["shop_interior"]),
    )):
        box_obj(f"Eix_GroundWin_{bi}", (bx, -D / 2.0 + 0.08, 0.38), (bw, 0.04, 0.56), wmat, bevel=0.008, parent=hg)
        cyl_obj(f"Eix_GroundArch_{bi}", (bx, -D / 2.0 + 0.08, 0.62), bw * 0.50, 0.042, wmat, vertices=16, rotation=(math.radians(90), 0, 0), parent=hg)

    # Warm Amber-Gold & Terracotta Striped Catalan Awning (outer edge y_local = -0.74 -> y_world = -0.96 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["eix_amber"] if si % 2 == 0 else M["eix_terracotta"]
        box_obj(f"Eix_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.09), (0.27, 0.24, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # 2. Upper Floor: Undulating Cream-Limestone Modernisme Facade + Curved Wrought-Iron Balconies!
    H_u = 1.00
    z_u = H_g + H_u / 2.0
    box_obj("Eix_Upper_Core", (0.0, 0.02, z_u), (W, D - 0.04, H_u), M["eix_cream"], bevel=0.024, parent=hg)

    # Undulating Casa Milà-style sculpted wave stone cornice along roofline & balcony belt (cleanly above CASA GAUDÍ!)
    for wi in range(9):
        t = (wi / 8.0) * 2.0 * math.pi
        wx = -0.96 + wi * 0.24
        wave_y = -D / 2.0 - 0.01 - 0.038 * math.sin(t * 1.5)
        box_obj(f"Eix_WaveMid_{wi}", (wx, wave_y + 0.02, H_g + 0.20), (0.28, 0.12, 0.055), M["eix_cream"], bevel=0.014, parent=hg)
        box_obj(f"Eix_WaveTop_{wi}", (wx, wave_y, H_g + H_u + 0.02), (0.28, 0.18, 0.080), M["eix_cream"], bevel=0.018, parent=hg)

    # 3 Arched Glowing Modernisme Upper Windows (with crisp iron mullions!) + Curved Wrought-Iron Balconies!
    balc_z = H_g + 0.22  # z = 1.00 — sits cleanly ABOVE CASA GAUDÍ sign (top z = 0.945)!
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        fy = -D / 2.0
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        wz = balc_z + 0.34
        box_obj(f"Eix_UWinFrame_{bi}", (bx, fy, wz), (0.36, 0.045, 0.52), M["eix_stone"], bevel=0.008, parent=hg)
        box_obj(f"Eix_UWinGlass_{bi}", (bx, fy - 0.014, wz), (0.28, 0.024, 0.44), wmat, bevel=0.004, parent=hg)
        cyl_obj(f"Eix_UWinArch_{bi}",  (bx, fy - 0.012, wz + 0.22), 0.14, 0.026, wmat, vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)
        # Crisp wrought-iron Modernisme window mullions
        box_obj(f"Eix_UWinMulV_{bi}",  (bx, fy - 0.024, wz + 0.02), (0.018, 0.014, 0.46), M["eix_iron"], bevel=0.002, parent=hg)
        box_obj(f"Eix_UWinMulH1_{bi}", (bx, fy - 0.024, wz + 0.12), (0.28, 0.014, 0.018), M["eix_iron"], bevel=0.002, parent=hg)
        box_obj(f"Eix_UWinMulH2_{bi}", (bx, fy - 0.024, wz - 0.06), (0.28, 0.014, 0.018), M["eix_iron"], bevel=0.002, parent=hg)
        # Curved Casa Batlló-inspired wrought-iron balcony basket!
        box_obj(f"Eix_BalcFloor_{bi}", (bx, fy - 0.065, balc_z), (0.44, 0.14, 0.040), M["eix_stone"], bevel=0.010, parent=hg)
        pts_rail = [
            (bx - 0.21, fy - 0.01, balc_z + 0.17),
            (bx - 0.16, fy - 0.13, balc_z + 0.18),
            (bx,        fy - 0.16, balc_z + 0.20),
            (bx + 0.16, fy - 0.13, balc_z + 0.18),
            (bx + 0.21, fy - 0.01, balc_z + 0.17),
        ]
        tube_curve(f"Eix_BalcRailT_{bi}", pts_rail, 0.014, M["eix_iron"], parent=hg, bevel_res=3)
        pts_rail_b = [(p[0], p[1], balc_z + 0.06) for p in pts_rail]
        tube_curve(f"Eix_BalcRailB_{bi}", pts_rail_b, 0.011, M["eix_iron"], parent=hg, bevel_res=3)
        for ri in range(5):
            px, py, _ = pts_rail[ri]
            cyl_obj(f"Eix_BalcBar_{bi}_{ri}", (px, py, balc_z + 0.11), 0.008, 0.16, M["eix_iron"], vertices=6, parent=hg)

    # Right Side Elevation (+X, facing Road B): Curved Modernisme balcony window with mullions + trencadís tile trim
    box_obj("Eix_SideWinF", (W / 2.0 + 0.005, 0.02, balc_z + 0.34), (0.042, 0.36, 0.48), M["eix_stone"], bevel=0.008, parent=hg)
    box_obj("Eix_SideWinG", (W / 2.0 + 0.018, 0.02, balc_z + 0.34), (0.024, 0.28, 0.40), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("Eix_SideMulV", (W / 2.0 + 0.028, 0.02, balc_z + 0.34), (0.014, 0.018, 0.40), M["eix_iron"], bevel=0.002, parent=hg)
    box_obj("Eix_SideMulH", (W / 2.0 + 0.028, 0.02, balc_z + 0.36), (0.014, 0.28, 0.018), M["eix_iron"], bevel=0.002, parent=hg)
    box_obj("Eix_SideBalc", (W / 2.0 + 0.06,  0.02, balc_z), (0.12, 0.42, 0.042), M["eix_stone"], bevel=0.008, parent=hg)
    box_obj("Eix_SideRail", (W / 2.0 + 0.10,  0.02, balc_z + 0.15), (0.022, 0.42, 0.024), M["eix_iron"], bevel=0.005, parent=hg)
    box_obj("Eix_SideWinB", (W / 2.0 + 0.010, 0.04, 0.38), (0.036, 0.44, 0.46), M["podium_glass"], bevel=0.006, parent=hg)

    # 3. Playful Undulating Gaudí Trencadís Ceramic Mosaic Parapet & Dragon-Scale Roof Crest!
    z_r = H_g + H_u + 0.06
    box_obj("Eix_Roof_Deck", (0.0, 0.0, z_r + 0.02), (W - 0.12, D - 0.12, 0.05), M["eix_stone"], bevel=0.010, parent=hg)
    # Rooftop Modernisme skylight (`Mat_Bamboo_Glass`) + sculptural Catalan chimney!
    box_obj("Eix_Roof_Skylight", (0.28, 0.06, z_r + 0.07), (0.56, 0.36, 0.06), M["bamboo_glass"], bevel=0.012, parent=hg)
    cyl_obj("Eix_Chimney_Shaft", (-0.54, 0.16, z_r + 0.18), 0.085, 0.26, M["eix_cream"], vertices=10, radius2=0.065, parent=hg)
    sphere_obj("Eix_Chimney_Helm",(-0.54, 0.16, z_r + 0.34), (0.095, 0.095, 0.085), M["manchu_gold"], subdivisions=2, parent=hg)

    # Undulating dragon-back ceramic trencadís mosaic parapet along front (-Y) & side (+X)!
    mosaic_mats = [M["manchu_blue"], M["manchu_jade"], M["manchu_gold"], M["manchu_ruby"], M["eix_terracotta"]]
    for ti in range(13):
        tx = -0.96 + ti * 0.16
        arch_h = 0.18 + 0.13 * math.sin((ti / 12.0) * math.pi) + 0.04 * math.cos(ti * 1.6)
        box_obj(f"Eix_Parapet_{ti}", (tx, -D / 2.0 + 0.02, z_r + arch_h / 2.0), (0.17, 0.095, arch_h), M["eix_cream"], bevel=0.012, parent=hg)
        # Sleek flattened ceramic trencadís crest tiles (Casa Batlló dragon-scale ridge!)
        sphere_obj(f"Eix_Mosaic_{ti}", (tx, -D / 2.0 + 0.01, z_r + arch_h + 0.022), (0.088, 0.056, 0.038), mosaic_mats[ti % len(mosaic_mats)], subdivisions=2, parent=hg)
    # Colorful trencadís ceramic mosaic band tucked beneath the front & side cornice
    for mi in range(11):
        mx = -0.90 + mi * 0.18
        box_obj(f"Eix_TileF_{mi}", (mx, -D / 2.0 - 0.045, H_g + H_u - 0.03), (0.14, 0.028, 0.055), mosaic_mats[(mi + 2) % len(mosaic_mats)], bevel=0.005, parent=hg)
    for mi in range(5):
        my = -0.36 + mi * 0.18
        box_obj(f"Eix_TileR_{mi}", (W / 2.0 + 0.025, my, H_g + H_u - 0.03), (0.028, 0.14, 0.055), mosaic_mats[mi % len(mosaic_mats)], bevel=0.005, parent=hg)

    # 4. Outdoor Tapas Sidewalk Tables (Paella Pan + Sangria Pitcher + Bistro Chairs)
    #    Strictly inside y_world >= -1.04 and clear of Anim_Pedestrian_2 at (0.56, -1.06)!
    for idx, tx in enumerate((-0.66, 0.08)):
        ty = -D / 2.0 - 0.15  # y_local = -0.69 -> y_world = -0.91!
        cyl_obj(f"Eix_TableBase_{idx}", (tx, ty, 0.095), 0.018, 0.18, M["eix_iron"], vertices=10, parent=hg)
        cyl_obj(f"Eix_TableTop_{idx}",  (tx, ty, 0.195), 0.105, 0.024, M["eix_cream"], vertices=16, parent=hg)
        # Golden Paella pan & ruby Sangria pitcher!
        cyl_obj(f"Eix_Paella_{idx}",  (tx - 0.026, ty - 0.01, 0.218), 0.044, 0.018, M["paella_gold"], vertices=14, parent=hg)
        cyl_obj(f"Eix_Sangria_{idx}", (tx + 0.042, ty + 0.01, 0.242), 0.020, 0.068, M["sangria_red"], vertices=10, parent=hg)
        for dx, smat in ((-0.132, M["eix_terracotta"]), (0.132, M["eix_amber"])):
            cyl_obj(f"Eix_Chair_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # 5. Crisp Legible Catalan Signage (ALL via sign_box — 100% unobstructed below balconies!)
    sign_box("Sign_BCN_Main",  (0.0, -D / 2.0 - 0.068, H_g + 0.045), (1.30, 0.064, 0.24), M["bcn_main_sign"], M["manchu_gold"], face_axis="y", parent=hg)
    sign_box("Sign_BCN_Tapas", (-W / 2.0 - 0.23, -D / 2.0 - 0.02, H_g + 0.48), (0.42, 0.062, 0.20), M["bcn_tapas_sign"], M["manchu_gold"], face_axis="y", parent=hg)
    box_obj("Sign_Tapas_Brk",  (-W / 2.0 - 0.08, -D / 2.0 - 0.02, H_g + 0.59), (0.24, 0.024, 0.024), M["eix_iron"], bevel=0.004, parent=hg)
    sign_box("Sign_BCN_Side",  (W / 2.0 + 0.045, 0.04, H_g + 0.045), (0.068, 0.78, 0.24), M["bcn_side_sign"], M["manchu_gold"], face_axis="x", parent=hg)

    # 6. Complete 360° Back Elevation (Modernisme Windows, Balconies, Trencadís Trim, Door & EIXAMPLE Plaque!)
    for bx in (-0.60, 0.0, 0.60):
        box_obj(f"Eix_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.010, z_u + 0.04), (0.28, 0.032, 0.42), M["window_lit_soft"], bevel=0.006, parent=hg)
        box_obj(f"Eix_BackRail_{bx:.2f}", (bx, D / 2.0 + 0.042, H_g + 0.24), (0.34, 0.018, 0.020), M["eix_iron"], bevel=0.004, parent=hg)
    box_obj("Eix_Back_Door", (0.0, D / 2.0 + 0.018, 0.36), (0.34, 0.040, 0.64), M["eix_terracotta"], bevel=0.008, parent=hg)
    box_obj("Eix_Back_Trim", (0.0, D / 2.0 + 0.012, 0.37), (0.42, 0.030, 0.68), M["eix_cream"], bevel=0.006, parent=hg)
    sign_box("Sign_BCN_Back", (0.44, D / 2.0 + 0.058, 0.80), (0.66, 0.058, 0.22), M["bcn_back_sign"], M["eix_cream"], face_axis="y", parent=hg)
    box_obj("Eix_Back_AC", (-0.68, D / 2.0 + 0.09, 0.44), (0.24, 0.15, 0.18), M["ac_white"], bevel=0.012, parent=hg)

    # 7. Four Modernist Wrought-Iron Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.78, -0.26, 0.26, 0.78)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.07), parent=hg)
        cyl_obj(f"Lantern_Stem_{i}",  (0.0, 0.0, -0.025), 0.008, 0.06, M["eix_iron"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_Crown_{i}", (0.0, 0.0, -0.058), 0.050, 0.026, M["eix_iron"], vertices=8, radius2=0.016, parent=lg)
        sphere_obj(f"Lantern_Orb_{i}", (0.0, 0.0, -0.115), (0.054, 0.054, 0.064), M["lantern_red"], subdivisions=3, parent=lg)
        cyl_obj(f"Lantern_Spike_{i}", (0.0, 0.0, -0.180), 0.012, 0.026, M["eix_iron"], vertices=8, radius2=0.003, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Mediterranean Fan Palm Tree (with swaying `*_Frond_*` for WebGL wind!)
# ---------------------------------------------------------------------------
def build_mediterranean_fan_palm(name, location, scale, M, parent, seed=1):
    rng = random.Random(seed)
    tg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit",  (0.0, 0.0, 0.032), (0.50 * scale, 0.50 * scale, 0.064), M["planter_stone"], bevel=0.012, parent=tg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.042), (0.38 * scale, 0.38 * scale, 0.056), M["soil_dark"], bevel=0.006, parent=tg)

    # Gently curved ringed Mediterranean palm trunk
    bx = rng.uniform(-0.07, 0.07) * scale
    by = rng.uniform(-0.06, 0.06) * scale
    pts = [
        (0.0, 0.0, 0.04 * scale),
        (bx * 0.5, by * 0.5, 0.52 * scale),
        (bx, by, 1.02 * scale),
        (bx * 0.9, by * 0.9, 1.38 * scale),
    ]
    tube_curve(f"{name}_Trunk", pts, 0.072 * scale, M["palm_bark"], parent=tg, bevel_res=4, radii=[1.15, 0.94, 0.78, 0.68])
    top_x, top_y, top_z = bx * 0.9, by * 0.9, 1.38 * scale
    sphere_obj(f"{name}_CrownCore", (top_x, top_y, top_z), 0.11 * scale, M["palm_bark"], subdivisions=2, parent=tg)

    # 9 graceful arching fan-palm fronds (named `*_Frond_*` for WebGL breeze sway!)
    for fi in range(9):
        ang = (fi / 9.0) * 2.0 * math.pi + rng.uniform(-0.12, 0.12)
        pitch = 0.28 if fi % 2 == 0 else -0.05
        fmat = M["palm_frond_a"] if fi % 2 == 0 else M["palm_frond_b"]
        fg = make_empty(f"{name}_Frond_{fi}", location=(top_x, top_y, top_z), parent=tg)
        fg.rotation_euler = (0.0, 0.0, ang)
        # Arching stem
        s_pts = [(0.0, 0.0, 0.0), (0.20 * scale, 0.0, (0.14 + pitch * 0.25) * scale), (0.42 * scale, 0.0, (0.02 + pitch * 0.20) * scale)]
        tube_curve(f"{name}_FrondStem_{fi}", s_pts, 0.016 * scale, fmat, parent=fg, bevel_res=2)
        # Sculpted starburst palm fan leaf cluster at tip!
        sphere_obj(f"{name}_FrondFan_{fi}", (0.34 * scale, 0.0, (0.08 + pitch * 0.22) * scale), (0.24 * scale, 0.17 * scale, 0.048 * scale), fmat, subdivisions=2, rotation=(0.0, math.radians(18 - pitch * 35), 0.0), parent=fg)
    return tg


# ---------------------------------------------------------------------------
# Barcelona Street Features: Left TMB Shelter, Red Diamond 'M' Totem & Palms/Planes
# ---------------------------------------------------------------------------
def build_barcelona_street_features(root, M):
    fg = make_empty("Barcelona_Street_Features", parent=root)

    # 1. Sleek Charcoal-and-Red TMB Barcelona Bus Shelter on LEFT sidewalk (-2.25, -3.25)
    #    Pad 1.04 x 0.44 -> x in [-2.77, -1.73], y in [-3.47, -3.03]
    #    Completely clear of Greenbelt (y <= -3.51), Ped_0 (-3.45, -3.52), Ped_1 (-0.92, -3.22), Streetlamp_Left (-3.68, -2.96)!
    #    (WebGL contract: shelter = "left")
    shg = make_empty("BCN_TMB_Bus_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.04, 0.44, 0.04), M["planter_stone"], bevel=0.010, parent=shg)
    for px in (-0.42, 0.42):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.15, 0.43), 0.026, 0.82, M["tmb_charcoal"], vertices=12, parent=shg)
    # Sleek modern Barcelona charcoal-and-crimson cantilevered canopy + glass skylight!
    box_obj("Shelter_Canopy_Main",  (0.0,  0.00, 0.88), (1.12, 0.54, 0.048), M["tmb_charcoal"], bevel=0.014, rotation=(math.radians(6), 0, 0), parent=shg)
    box_obj("Shelter_Canopy_Glass", (0.0,  0.00, 0.905),(0.94, 0.34, 0.020), M["bamboo_glass"], bevel=0.005, rotation=(math.radians(6), 0, 0), parent=shg)
    box_obj("Shelter_TMB_Stripe",   (0.0,  0.24, 0.86), (1.12, 0.048, 0.062), M["tmb_red"], bevel=0.008, parent=shg)
    # Illuminated TMB Barcelona Transit Map Lightbox
    box_obj("Shelter_BackFrame",   (0.0, -0.16, 0.44), (0.80, 0.060, 0.56), M["tmb_red"], bevel=0.012, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.125, 0.45), (0.70, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.195, 0.45), (0.70, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    # Sleek charcoal steel bench with red accent bar
    box_obj("Shelter_BenchSeat", (0.0, 0.05, 0.16), (0.72, 0.15, 0.034), M["tmb_charcoal"], bevel=0.008, parent=shg)
    for lx in (-0.26, 0.26):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.05, 0.085), (0.036, 0.13, 0.14), M["tmb_red"], bevel=0.005, parent=shg)

    # 2. Iconic Red Diamond 'M' Barcelona Metro Totem at (-2.12, -0.94, 0.0)!
    mg = make_empty("BCN_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["tmb_charcoal"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.032, 0.98, M["tmb_charcoal"], vertices=12, parent=mg)
    # Tilted 45° Red Diamond backing frame behind the crisp white 'M' badge (`Mat_Metro_Logo`)!
    box_obj("Metro_Diamond_Back", (0.0, 0.0, 1.12), (0.36, 0.068, 0.36), M["tmb_red"], bevel=0.018, rotation=(0.0, math.radians(45), 0.0), parent=mg)
    sign_box("Metro_Sign_Head",   (0.0, 0.0, 1.12), (0.28, 0.082, 0.28), M["metro_logo"], M["tmb_red"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked cleanly at (3.56, -0.92) facing -Y (clear of right pedestrians!)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["tmb_charcoal"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["tmb_red"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Mediterranean Fan Palms & Barcelona Plane Trees (clear of LEFT bus shelter, pedestrians & lamps!)
    build_mediterranean_fan_palm("Tree_FanPalm_BackLeft",   (-3.36, -0.18, 0.0), 0.96, M, fg, seed=341)
    build_mediterranean_fan_palm("Tree_FanPalm_RightFront", ( 3.44, -3.32, 0.0), 0.86, M, fg, seed=342)
    plane_canopy = [M["plane_deep"], M["plane_bright"]]
    build_tree_generic("Tree_Plane_RightBack", (3.46, 1.18, 0.0), 0.92, M["tree_bark"], plane_canopy, M, fg, bloom_mat=None, seed=343, style="round")

    return fg


# ---------------------------------------------------------------------------
# Barcelona Vehicles: Iconic Black-and-Yellow Taxi + Catalan Terracotta Bakery Van
# ---------------------------------------------------------------------------
def build_barcelona_vehicles(root, M):
    # 1. Unmistakable Black-and-Yellow Barcelona Taxi (`Anim_Car_Taxi`)!
    taxi = build_city_car("Anim_Car_Taxi", (-1.95, -2.35, -0.04), 0.0, M["taxi_black"], M["taxi_black"], M, root, style="taxi")
    # Iconic bright Taxi-Yellow side doors & upper waist panels (defining Barcelona taxi livery!)
    box_obj("Anim_Car_Taxi_DoorL", (-0.03, -0.208, 0.172), (0.38, 0.018, 0.132), M["taxi_yellow"], bevel=0.006, parent=taxi)
    box_obj("Anim_Car_Taxi_DoorR", (-0.03,  0.208, 0.172), (0.38, 0.018, 0.132), M["taxi_yellow"], bevel=0.006, parent=taxi)
    box_obj("Anim_Car_Taxi_HoodY", ( 0.24,  0.000, 0.214), (0.14, 0.36,  0.020), M["taxi_yellow"], bevel=0.005, parent=taxi)

    # 2. Bright Terracotta-and-White Catalan Bakery Van (`Anim_Car_KeiVan`)!
    van = build_city_car("Anim_Car_KeiVan", (2.48, 1.25, -0.04), 90.0, M["eix_terracotta"], M["car_white"], M, root, style="van")
    box_obj("Anim_Car_KeiVan_Stripe", (0.0, 0.0, 0.14), (0.752, 0.422, 0.046), M["eix_amber"], bevel=0.008, parent=van)
    return taxi, van


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_barcelona_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_barcelona_textures()
    M = create_barcelona_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=34, bush_accent_mat=M["boug_magenta"])
    build_sagrada_familia(root, M)
    build_torre_glories(root, M)
    build_eixample_tapas_cafe(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["tmb_red"],
        portal_accent_mat=M["tmb_red"],
        flower_mats=[M["boug_magenta"], M["boug_coral"], M["eix_cream"]],
        seed=340,
    )
    build_barcelona_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["tmb_charcoal"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    build_barcelona_vehicles(root, M)
    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.18, 2.02, 6.18), loc2=(1.68, 2.52, 4.72))

    setup_studio_and_export(
        root,
        city_slug="barcelona",
        opts=opts,
        sky_top="#62a8e8",
        sky_mid="#c4e2f7",
        sky_bot="#f5eee2",
        ortho_scale=13.6,
        target_z=1.84,
    )


if __name__ == "__main__":
    build_barcelona_diorama()
