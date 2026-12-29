"""Macau (澳门) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Grand Lisboa Golden Lotus Tower (澳门新葡京金色莲花大厦) — iconic faceted Golden Egg ("金蛋")
                base with glowing gold/magenta LED belts, rising into flared multi-tier blooming golden lotus
                petals, warm amber-sapphire glass core, glowing hotel windows, lotus crown & soaring spire
  - Back-Right: Ruins of St. Paul's (澳门大三巴牌坊) — UNESCO World Heritage 5-tier sculpted honey-limestone
                Baroque facade angled cleanly toward the hero view atop a grand stepped staircase plinth,
                3 arched backlit portals, paired columns, scrolled Baroque volutes, triangular pediment,
                golden cross finial & authentic 360° rear stone buttress arches
  - Front-Ctr:  Senado Square / Rua do Cunha Portuguese Pastel-Yellow Arcade & Egg Tart Bakery
                (官也街葡式蛋挞饼家) — lemon-yellow stucco, white pilasters & arches, emerald louvered shutters,
                Azulejo cobalt tile dado, terracotta pitched roof, glowing egg-tart showcase, bistro tables,
                4 swaying lanterns & crisp non-mirrored CJK signs (澳门蛋挞/大三巴/官也街/议事亭)
  - Elevated:   Macau Light Rapid Transit (澳门轻轨 LRT — white + lotus emerald-teal livery) + pink/white
                lotus viaduct flower boxes
  - Street:     Macau LRT '澳' emerald emblem totem, Portuguese pastel-green & white left-sidewalk bus shelter,
                subtropical lotus-pink & flame blossom trees, Macau Black & Cream-Top Taxi (澳门黑的士) &
                Golden-Amber & White Cotai Shuttle Bus (路氹金色发财车)

Outputs:
  models/macau.blend, models/macau.glb, models/macau_preview.png
"""

from pathlib import Path
import math
import random
import sys

import bpy
import bmesh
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
# Macau Textures & Materials
# ---------------------------------------------------------------------------
def generate_macau_textures():
    textures = generate_common_textures(seed=1999, sidewalk_tint=(0.84, 0.82, 0.78))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 澳门蛋挞 — imperial gold on Portuguese Azulejo cobalt-blue
    textures["mo_main_sign"] = make_cjk_sign_image(
        name="Tex_MO_Main_Sign",
        text="澳门蛋挞",
        bg_hex="#1b468c",
        fg_hex="#ffdf66",
        border_hex="#f2c240",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )

    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 大三巴 — warm cream on Portuguese burgundy-red
    textures["mo_vert_sign"] = make_cjk_sign_image(
        name="Tex_MO_Vert_Sign",
        text="大三巴",
        bg_hex="#8c1d2b",
        fg_hex="#fff2d0",
        border_hex="#f0c048",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )

    # 3. Side Street Plaque facing Road B (Mat_Neon_Pink): 官也街 — gold on heritage emerald-green
    textures["mo_side_sign"] = make_cjk_sign_image(
        name="Tex_MO_Side_Sign",
        text="官也街",
        bg_hex="#175c43",
        fg_hex="#ffe066",
        border_hex="#f7eed6",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )

    # 4. Back 360° Courtyard Plaque (Mat_Neon_Cyan): 议事亭 — cream on Azulejo cobalt
    textures["mo_back_sign"] = make_cjk_sign_image(
        name="Tex_MO_Back_Sign",
        text="议事亭",
        bg_hex="#1b468c",
        fg_hex="#fff7e6",
        border_hex="#7ac8f5",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )

    # 5. Macau LRT Emblem Totem (Mat_Metro_Logo): 澳 in lotus emerald-teal
    textures["metro_logo"] = make_metro_logo_image(
        name="Tex_MO_LRT",
        symbol="澳",
        bg_hex="#0e7c66",
        fg_hex="#ffffff",
        border_hex="#f5e39c",
    )

    return textures


def create_macau_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c9844c", soil_dark_hex="#684d40", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Tint Mat_PA_Glass warm sapphire-amber for Grand Lisboa's golden-lotus facade (preserves WebGL contract!)
    M["pa_glass"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*hex_col("#4a6684"), 1.0)
    M["pa_glass"].diffuse_color = (*hex_col("#4a6684"), 1.0)

    M.update({
        # Grand Lisboa Golden Egg & Lotus Petals
        "lisboa_egg_gold": make_mat("Mat_MO_Lisboa_Egg_Gold", hex_col("#e8b028"), roughness=0.22, metallic=0.78, specular=0.75, coat=0.55),
        "lisboa_petal_gold": make_mat("Mat_MO_Lisboa_Petal_Gold", hex_col("#f0c03e"), roughness=0.20, metallic=0.82, specular=0.80, coat=0.60),
        "lisboa_champagne": make_mat("Mat_MO_Lisboa_Champagne", hex_col("#e6c97a"), roughness=0.24, metallic=0.65, specular=0.70, coat=0.45),
        "lisboa_amber_glass": make_mat("Mat_MO_Lisboa_Amber_Glass", hex_col("#c89332"), roughness=0.14, metallic=0.48, specular=0.82, coat=0.65),
        "lisboa_plaza": make_mat("Mat_MO_Lisboa_Plaza", hex_col("#eae3d5"), roughness=0.62),

        # Ruins of St. Paul's Honey-Limestone Baroque Stone
        "stpaul_stone": make_mat("Mat_MO_StPaul_Stone", hex_col("#dfd0b2"), roughness=0.76, specular=0.18),
        "stpaul_trim": make_mat("Mat_MO_StPaul_Trim", hex_col("#f2e9d4"), roughness=0.68, specular=0.22),
        "stpaul_recess": make_mat("Mat_MO_StPaul_Recess", hex_col("#6c5c46"), roughness=0.84, specular=0.12),
        "stpaul_steps": make_mat("Mat_MO_StPaul_Steps", hex_col("#d4c5aa"), roughness=0.78, specular=0.16),
        "stpaul_bronze": make_mat("Mat_MO_StPaul_Bronze", hex_col("#6e5128"), roughness=0.38, metallic=0.72),
        "calcada_dark": make_mat("Mat_MO_Calcada_Dark", hex_col("#464b54"), roughness=0.78),

        # Portuguese Pastel-Yellow Arcade & Egg Tart Bakery
        "macau_yellow": make_mat("Mat_MO_Portuguese_Yellow", hex_col("#f5dc78"), roughness=0.62, specular=0.18),
        "macau_white": make_mat("Mat_MO_Trim_White", hex_col("#faf8f2"), roughness=0.56, specular=0.22),
        "macau_shutter": make_mat("Mat_MO_Shutter_Emerald", hex_col("#1c6e4d"), roughness=0.46, specular=0.28),
        "macau_azulejo": make_mat("Mat_MO_Azulejo_Cobalt", hex_col("#2456a6"), roughness=0.30, coat=0.40),
        "macau_terracotta": make_mat("Mat_MO_Terracotta_Roof", hex_col("#c44d34"), roughness=0.64, specular=0.18),
        "macau_wood": make_mat("Mat_MO_Timber", hex_col("#6c3d22"), roughness=0.56),
        "macau_mint_pastel": make_mat("Mat_MO_Pastel_Mint", hex_col("#9ad4b8"), roughness=0.54, specular=0.22),
        "tart_crust": make_mat("Mat_MO_Tart_Crust", hex_col("#d99848"), roughness=0.62),
        "tart_custard": make_mat("Mat_MO_Tart_Custard", hex_col("#f8c83c"), roughness=0.34, coat=0.25),

        # Signs (exact WebGL contract material names!)
        "mo_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#1b468c"), roughness=0.24, emission_strength=em_sign, image=textures["mo_main_sign"], image_emission=True),
        "mo_vert_sign": make_mat("Mat_PA_Sign", hex_col("#8c1d2b"), roughness=0.24, emission_strength=em_sign, image=textures["mo_vert_sign"], image_emission=True),
        "mo_side_sign": make_mat("Mat_Neon_Pink", hex_col("#175c43"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["mo_side_sign"], image_emission=True),
        "mo_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#1b468c"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["mo_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#0e7c66"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Signature Macau Vehicles
        "lrt_teal": make_mat("Mat_MO_LRT_Teal", hex_col("#0e7c66"), roughness=0.24, metallic=0.22, coat=0.50),
        "taxi_black": make_mat("Mat_MO_Taxi_Black", hex_col("#1e232b"), roughness=0.22, metallic=0.18, coat=0.62),
        "taxi_cream": make_mat("Mat_MO_Taxi_Cream", hex_col("#f7f0dc"), roughness=0.26, coat=0.50),
        "shuttle_gold": make_mat("Mat_MO_Shuttle_Gold", hex_col("#e0a21c"), roughness=0.24, metallic=0.28, coat=0.54),

        # Macau Subtropical Lotus-Pink & Flame Blossom Flora
        "lotus_pink": make_mat("Mat_MO_Lotus_Pink", hex_col("#f26b9d"), roughness=0.46),
        "lotus_white": make_mat("Mat_MO_Lotus_White", hex_col("#fff3f7"), roughness=0.48),
        "flame_blossom": make_mat("Mat_MO_Flame_Blossom", hex_col("#ee4c32"), roughness=0.46),
        "canopy_deep": make_mat("Mat_MO_Canopy_Deep", hex_col("#247444"), roughness=0.64),
        "canopy_bright": make_mat("Mat_MO_Canopy_Bright", hex_col("#3da35d"), roughness=0.62),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Grand Lisboa Golden Lotus Tower (澳门新葡京金色莲花大厦)
# ---------------------------------------------------------------------------
def _petal_profile_r(t, r_base, r_mid, r_tip):
    """Smooth outward-flaring blooming lotus petal radial curve."""
    # Quadratic Bezier from r_base -> r_mid (control) -> r_tip for natural open lotus flare!
    u = 1.0 - t
    return u * u * r_base + 2.0 * u * t * r_mid + t * t * r_tip


def _make_lotus_petal_mesh(name, angle_rad, z0, z1, r_base, r_mid, r_tip, width_mid, thickness, mat, parent, led_mat=None):
    """Build a sculpted 3D curved blooming lotus petal blade + tightly attached golden LED spine rib."""
    bm = bmesh.new()
    n_seg = 10
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    tx, ty = -sa, ca  # tangential vector perpendicular to radial

    ring_verts = []
    ridge_pts = []
    for i in range(n_seg + 1):
        t = i / n_seg
        z = z0 + t * (z1 - z0)
        r_out = _petal_profile_r(t, r_base, r_mid, r_tip)
        r_in = max(0.08, r_out - thickness * (1.0 - 0.50 * t))
        # Lotus petal shape: sleek waist at base, generous bloom mid-upper, crisp tapered lotus point at tip
        half_w = width_mid * 0.5 * max(0.05, math.sin((t ** 0.82) * math.pi) ** 0.72)
        if i == n_seg:
            half_w = 0.010
        r_ridge = r_out + 0.036 * math.sin(t * math.pi)
        ridge_pts.append((ca * (r_ridge + 0.008), sa * (r_ridge + 0.008), z))

        v_ol = bm.verts.new((ca * r_out - tx * half_w, sa * r_out - ty * half_w, z))
        v_om = bm.verts.new((ca * r_ridge, sa * r_ridge, z))
        v_or = bm.verts.new((ca * r_out + tx * half_w, sa * r_out + ty * half_w, z))
        v_ir = bm.verts.new((ca * r_in + tx * half_w * 0.76, sa * r_in + ty * half_w * 0.76, z))
        v_il = bm.verts.new((ca * r_in - tx * half_w * 0.76, sa * r_in - ty * half_w * 0.76, z))
        ring_verts.append([v_ol, v_om, v_or, v_ir, v_il])

    bm.verts.ensure_lookup_table()
    for i in range(n_seg):
        r0 = ring_verts[i]
        r1 = ring_verts[i + 1]
        for k in range(5):
            k2 = (k + 1) % 5
            bm.faces.new([r0[k], r0[k2], r1[k2], r1[k]])
    bm.faces.new(list(reversed(ring_verts[0])))
    bm.faces.new(ring_verts[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_object(name, bm, mat, parent=parent, smooth=False)
    if led_mat is not None:
        tube_curve(f"{name}_LED", ridge_pts[1:-1], 0.014, led_mat, parent=parent, bevel_res=2)
    return obj


def build_grand_lisboa(root, M):
    # Back-Left Landmark #1: nudged slightly left (-2.48, 1.24) so the Golden Egg peeks proudly beside Bakery!
    lg = make_empty("Landmark_Grand_Lisboa", location=(-2.48, 1.24, 0.0), parent=root)

    # 1. Grand Circular Casino Plinth & Front Canopy Entrance
    cyl_obj("GL_Plinth_Bot", (0.0, 0.0, 0.06), 0.88, 0.12, M["lisboa_plaza"], vertices=32, bevel=0.014, parent=lg)
    cyl_obj("GL_Plinth_Top", (0.0, 0.0, 0.14), 0.82, 0.06, M["lisboa_egg_gold"], vertices=32, bevel=0.010, parent=lg)
    cyl_obj("GL_Plinth_LED", (0.0, 0.0, 0.175), 0.835, 0.022, M["cbd_led_gold"], vertices=32, parent=lg)

    # Grand golden-glass casino portico facing -Y
    box_obj("GL_Portico_Glow", (0.0, -0.70, 0.34), (0.46, 0.24, 0.36), M["podium_glass"], bevel=0.012, parent=lg)
    box_obj("GL_Portico_Canopy", (0.0, -0.78, 0.54), (0.56, 0.34, 0.065), M["lisboa_petal_gold"], bevel=0.014, parent=lg)
    box_obj("GL_Portico_LED", (0.0, -0.95, 0.54), (0.50, 0.02, 0.025), M["cbd_led_magenta"], bevel=0.004, parent=lg)

    # 2. Iconic Faceted "Golden Egg" ("金蛋", z = 0.14 .. 1.54, radius = 0.80)
    sphere_obj("GL_Golden_Egg_Shell", (0.0, 0.0, 0.82), (0.80, 0.80, 0.70), M["lisboa_egg_gold"], subdivisions=2, parent=lg, smooth=False)
    # Recessed golden neck collar connecting Golden Egg to blooming lotus tower
    cyl_obj("GL_Egg_Neck", (0.0, 0.0, 1.50), 0.42, 0.28, M["lisboa_champagne"], vertices=24, radius2=0.34, parent=lg)

    # Shimmering horizontal & diagonal glowing LED bands wrapping the Golden Egg!
    egg_bands = [
        (0.50, 0.735, M["cbd_led_gold"]),
        (0.82, 0.812, M["cbd_led_magenta"]),
        (1.14, 0.735, M["cbd_led_gold"]),
        (1.36, 0.540, M["cbd_led_magenta"]),
    ]
    for bi, (bz, br, bmat) in enumerate(egg_bands):
        pts = [(math.cos((k / 28) * 2.0 * math.pi) * br, math.sin((k / 28) * 2.0 * math.pi) * br, bz) for k in range(29)]
        tube_curve(f"GL_Egg_LED_Band_{bi}", pts, 0.018, bmat, parent=lg, bevel_res=2)

    # 8 Curved Diagonal Rib Arcs spiraling around the Golden Egg
    for ri in range(8):
        th0 = (ri / 8.0) * 2.0 * math.pi
        rib_pts = []
        for si in range(11):
            f = si / 10.0
            phi = -0.34 * math.pi + f * 0.74 * math.pi
            th = th0 + f * math.radians(52.0)
            rr = math.cos(phi) * 0.815
            zz = 0.82 + math.sin(phi) * 0.715
            rib_pts.append((math.cos(th) * rr, math.sin(th) * rr, zz))
        tube_curve(f"GL_Egg_DiagRib_{ri}", rib_pts, 0.015, M["lisboa_petal_gold"], parent=lg, bevel_res=2)

    # 3. Sculpted Flared Inner Golden-Sapphire Glass Tower Core (z = 1.50 .. 5.10)
    # Iconic Grand Lisboa flared tulip/lotus profile: narrow stem -> wide blooming upper body -> stepped crown!
    n_rings = 16
    n_seg = 16
    z_c0, z_c1 = 1.50, 5.10

    def core_rad(f):
        # Flared lotus waist -> generous bloom around f=0.62 -> stepped royal crown
        return 0.30 + 0.38 * (math.sin(f * math.pi * 0.86) ** 0.85) + 0.06 * (f ** 1.4) * (1.0 - f)

    bm = bmesh.new()
    rings_v = []
    for ri in range(n_rings + 1):
        f = ri / n_rings
        z = z_c0 + f * (z_c1 - z_c0)
        r = core_rad(f)
        row = []
        for k in range(n_seg):
            th = (k / n_seg) * 2.0 * math.pi
            rr = r * (1.0 + 0.06 * math.cos(8.0 * th))
            row.append(bm.verts.new((math.cos(th) * rr, math.sin(th) * rr, z)))
        rings_v.append(row)
    bm.verts.ensure_lookup_table()
    for ri in range(n_rings):
        for k in range(n_seg):
            k2 = (k + 1) % n_seg
            bm.faces.new([rings_v[ri][k], rings_v[ri][k2], rings_v[ri + 1][k2], rings_v[ri + 1][k]])
    bm.faces.new(list(reversed(rings_v[0])))
    bm.faces.new(rings_v[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("GL_Tower_GlassCore", bm, M["pa_glass"], parent=lg, smooth=True)

    # Warm Illuminated Hotel Window Bands encircling the flared lotus core
    rng = random.Random(2026)
    for wi in range(1, 13):
        f = wi / 13.0
        zw = z_c0 + f * (z_c1 - z_c0)
        rw = core_rad(f) * 1.024
        for k in range(0, 16, 2):
            if rng.random() < 0.74:
                th = (k / 16.0) * 2.0 * math.pi + math.radians(11.25)
                wx, wy = math.cos(th) * rw, math.sin(th) * rw
                wmat = M["window_lit_warm"] if (wi + k) % 3 != 0 else M["window_lit_soft"]
                box_obj(
                    f"GL_Win_{wi}_{k}",
                    (wx, wy, zw),
                    (0.032, 0.15, 0.072),
                    wmat,
                    bevel=0.004,
                    rotation=(0.0, 0.0, th),
                    parent=lg,
                )

    # 4. Multi-Tier Blooming Golden Lotus Petals (True Open-Flaring Grand Lisboa Silhouette!)
    # Tier A: 8 Lower Lotus Calyx Petals opening dramatically outward from the Golden Egg waist (z = 1.44 .. 3.16)
    for p_i in range(8):
        ang = (p_i / 8.0) * 2.0 * math.pi + math.radians(22.5)
        _make_lotus_petal_mesh(
            f"GL_LotusPetal_Low_{p_i}",
            ang,
            z0=1.44,
            z1=3.16,
            r_base=0.35,
            r_mid=0.72,
            r_tip=0.92,  # Opens gracefully outward like blooming calyx petals!
            width_mid=0.44,
            thickness=0.068,
            mat=M["lisboa_petal_gold"] if p_i % 2 == 0 else M["lisboa_amber_glass"],
            parent=lg,
            led_mat=M["cbd_led_gold"] if p_i % 2 == 0 else M["cbd_led_magenta"],
        )

    # Tier B: 8 Tall Soaring Primary Lotus Petals blooming wide & high (z = 2.08 .. 4.62)
    for p_i in range(8):
        ang = (p_i / 8.0) * 2.0 * math.pi
        _make_lotus_petal_mesh(
            f"GL_LotusPetal_Main_{p_i}",
            ang,
            z0=2.08,
            z1=4.62,
            r_base=0.44,
            r_mid=0.86,
            r_tip=0.94,  # True open blooming lotus flare!
            width_mid=0.44,
            thickness=0.074,
            mat=M["lisboa_petal_gold"] if p_i % 2 == 0 else M["lisboa_champagne"],
            parent=lg,
            led_mat=M["cbd_led_gold"] if p_i % 2 == 0 else M["cbd_led_cyan"],
        )

    # Tier C: 8 Upper Crown Lotus Petals blooming around the royal finial (z = 3.68 .. 5.18)
    for p_i in range(8):
        ang = (p_i / 8.0) * 2.0 * math.pi + math.radians(22.5)
        _make_lotus_petal_mesh(
            f"GL_LotusPetal_Crown_{p_i}",
            ang,
            z0=3.68,
            z1=5.18,
            r_base=0.42,
            r_mid=0.66,
            r_tip=0.56,
            width_mid=0.30,
            thickness=0.058,
            mat=M["lisboa_petal_gold"],
            parent=lg,
            led_mat=M["cbd_led_gold"],
        )

    # 5. Gleaming Lotus Finial & Soaring Golden-Cyan Spire (z = 5.05 .. 5.86)
    cyl_obj("GL_Crown_Collar", (0.0, 0.0, 5.10), 0.36, 0.14, M["lisboa_petal_gold"], vertices=24, radius2=0.22, parent=lg)
    cyl_obj("GL_Crown_GlowRing", (0.0, 0.0, 5.19), 0.30, 0.070, M["bamboo_crown"], vertices=24, parent=lg)
    sphere_obj("GL_Crown_LotusBud", (0.0, 0.0, 5.31), (0.16, 0.16, 0.18), M["lisboa_petal_gold"], subdivisions=2, parent=lg)
    cyl_obj("GL_Spire_Lower", (0.0, 0.0, 5.52), 0.055, 0.30, M["lisboa_petal_gold"], vertices=14, radius2=0.026, parent=lg)
    cyl_obj("GL_Spire_Upper", (0.0, 0.0, 5.74), 0.024, 0.24, M["bamboo_crown"], vertices=12, radius2=0.008, parent=lg)
    sphere_obj("GL_Spire_Beacon", (0.0, 0.0, 5.86), 0.038, M["bamboo_crown"], subdivisions=2, parent=lg)

    return lg


# ---------------------------------------------------------------------------
# Landmark #2: Ruins of St. Paul's (澳门大三巴牌坊 — 5-Tier Baroque Facade)
# ---------------------------------------------------------------------------
def _make_baroque_volute(name, side_sign, x_inner, x_outer, z_bot, z_top, y_center, depth, mat, parent):
    """Sculpted curved Baroque side volute / wing buttress stepping inward cleanly."""
    bm = bmesh.new()
    # Profile polygon in XZ plane extruded along Y
    n_arc = 7
    pts_xz = [(x_inner, z_bot), (x_outer, z_bot)]
    for i in range(n_arc + 1):
        t = i / n_arc
        # Graceful S-scroll curve from outer bottom to inner top
        s = t * t * (3.0 - 2.0 * t)
        px = x_outer + (x_inner - x_outer) * s + side_sign * 0.045 * math.sin(t * math.pi * 2.0) * (1.0 - t)
        pz = z_bot + 0.06 + (z_top - z_bot - 0.06) * t
        pts_xz.append((px, pz))
    pts_xz.append((x_inner, z_top))

    y0 = y_center - depth * 0.5
    y1 = y_center + depth * 0.5
    # Ensure consistent winding whether left (-1) or right (+1)
    if side_sign < 0:
        pts_xz = list(reversed(pts_xz))
    v_f = [bm.verts.new((px, y0, pz)) for (px, pz) in pts_xz]
    v_b = [bm.verts.new((px, y1, pz)) for (px, pz) in pts_xz]
    bm.verts.ensure_lookup_table()
    bm.faces.new(v_f)
    bm.faces.new(list(reversed(v_b)))
    n = len(pts_xz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([v_f[i], v_b[i], v_b[j], v_f[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def _make_triangular_pediment(name, half_w, z_bot, z_peak, y_center, depth, mat, parent):
    """Sculpted triangular Baroque pediment gable extruded along Y."""
    bm = bmesh.new()
    pts_xz = [(-half_w, z_bot), (half_w, z_bot), (0.0, z_peak)]
    y0, y1 = y_center - depth * 0.5, y_center + depth * 0.5
    v_f = [bm.verts.new((px, y0, pz)) for (px, pz) in pts_xz]
    v_b = [bm.verts.new((px, y1, pz)) for (px, pz) in pts_xz]
    bm.verts.ensure_lookup_table()
    bm.faces.new(v_f)
    bm.faces.new(list(reversed(v_b)))
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new([v_f[i], v_b[i], v_b[j], v_f[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def _build_arch_portal(prefix, cx, y_front, z_base, w, h_rect, arch_r, stone_mat, recess_mat, glow_mat, parent):
    """Build a crisp carved Baroque arched opening with recessed backlit warm interior & projecting stone archivolt."""
    # Recessed dark stone surround + glowing warm interior arch
    box_obj(f"{prefix}_RecessBox", (cx, y_front + 0.025, z_base + h_rect * 0.5), (w, 0.07, h_rect), recess_mat, bevel=0.006, parent=parent)
    box_obj(f"{prefix}_GlowRect", (cx, y_front + 0.008, z_base + h_rect * 0.5), (w - 0.06, 0.03, h_rect - 0.04), glow_mat, bevel=0.004, parent=parent)
    cyl_obj(
        f"{prefix}_GlowArch",
        (cx, y_front + 0.008, z_base + h_rect),
        arch_r - 0.03,
        0.032,
        glow_mat,
        vertices=18,
        rotation=(math.radians(90), 0.0, 0.0),
        parent=parent,
    )
    # Sculpted semicircular stone archivolt molding around the arch top
    arch_pts = []
    for k in range(13):
        a = (k / 12.0) * math.pi
        arch_pts.append((cx + math.cos(a) * arch_r, y_front - 0.015, z_base + h_rect + math.sin(a) * arch_r))
    tube_curve(f"{prefix}_Archivolt", arch_pts, 0.022, stone_mat, parent=parent, bevel_res=3)
    # Keystone crest at top of arch
    box_obj(f"{prefix}_Keystone", (cx, y_front - 0.025, z_base + h_rect + arch_r + 0.01), (0.055, 0.05, 0.075), stone_mat, bevel=0.008, parent=parent)


def build_ruins_st_pauls(root, M):
    # Back-Right Landmark #2 angled +16° toward hero isometric camera, strictly inside y_max <= 2.42 & x <= 1.25!
    sp = make_empty("Landmark_Ruins_St_Pauls", location=(0.24, 1.50, 0.0), parent=root)
    sp.rotation_euler = (0.0, 0.0, math.radians(16.0))

    # 1. Grand Stepped Limestone Staircase Plinth (z = 0.0 .. 0.50) + Calçada mosaic apron
    # Upper terrace supporting the monumental facade
    box_obj("SP_Terrace", (0.0, 0.24, 0.25), (1.60, 0.68, 0.50), M["stpaul_steps"], bevel=0.016, parent=sp)
    # 6 Broad Cascading Limestone Steps descending toward -Y
    n_steps = 6
    for si in range(n_steps):
        frac = si / n_steps
        sh = 0.44 * (1.0 - frac) + 0.05
        sy = -0.10 - si * 0.088
        sw = 1.48 + si * 0.014
        box_obj(f"SP_Step_{si}", (0.0, sy, sh * 0.5), (sw, 0.11, sh), M["stpaul_steps"], bevel=0.008, parent=sp)

    # Flanking stepped stone cheek-wall balustrades with golden limestone finial spheres
    for side in (-1.0, 1.0):
        box_obj(f"SP_Balustrade_Hi_{side:+.0f}", (side * 0.77, -0.18, 0.28), (0.10, 0.28, 0.56), M["stpaul_trim"], bevel=0.012, parent=sp)
        box_obj(f"SP_Balustrade_Lo_{side:+.0f}", (side * 0.77, -0.44, 0.16), (0.10, 0.30, 0.32), M["stpaul_trim"], bevel=0.012, parent=sp)
        sphere_obj(f"SP_BalustFinial_{side:+.0f}", (side * 0.77, -0.56, 0.36), 0.048, M["stpaul_trim"], subdivisions=2, parent=sp)

    # Portuguese Calçada wave accent band at foot of staircase
    for ci in range(5):
        box_obj(f"SP_Calcada_{ci}", (-0.52 + ci * 0.26, -0.62, 0.012), (0.14, 0.06, 0.024), M["calcada_dark"], bevel=0.004, parent=sp)

    # 2. Authentic 5-Tier Sculpted Honey-Limestone Baroque Facade (depth = 0.26 at y_c = +0.20)
    y_c = 0.20
    d_wall = 0.26
    y_f = y_c - d_wall * 0.5  # +0.07

    # --- TIER 1: Ground Portal Level (z = 0.50 .. 1.38, width = 1.50) ---
    z1_bot, z1_top = 0.50, 1.38
    box_obj("SP_Tier1_Wall", (0.0, y_c, (z1_bot + z1_top) * 0.5), (1.50, d_wall, z1_top - z1_bot), M["stpaul_stone"], bevel=0.018, parent=sp)
    # 3 Carved Recessed Arched Portals (tall central portal + 2 flanking portals)
    _build_arch_portal("SP_Portal_Ctr", 0.0, y_f, z1_bot + 0.02, 0.30, 0.44, 0.15, M["stpaul_trim"], M["stpaul_recess"], M["window_lit_warm"], sp)
    _build_arch_portal("SP_Portal_L", -0.46, y_f, z1_bot + 0.02, 0.22, 0.34, 0.11, M["stpaul_trim"], M["stpaul_recess"], M["window_lit_warm"], sp)
    _build_arch_portal("SP_Portal_R",  0.46, y_f, z1_bot + 0.02, 0.22, 0.34, 0.11, M["stpaul_trim"], M["stpaul_recess"], M["window_lit_warm"], sp)

    # 8 Paired Classical Granite Columns standing proud of Tier 1
    for idx, cx in enumerate((-0.70, -0.62, -0.26, -0.19, 0.19, 0.26, 0.62, 0.70)):
        cyl_obj(f"SP_T1_Col_{idx}", (cx, y_f - 0.032, (z1_bot + z1_top) * 0.5), 0.028, z1_top - z1_bot - 0.06, M["stpaul_trim"], vertices=14, parent=sp)
        box_obj(f"SP_T1_ColBase_{idx}", (cx, y_f - 0.032, z1_bot + 0.035), (0.072, 0.072, 0.07), M["stpaul_trim"], bevel=0.008, parent=sp)
        box_obj(f"SP_T1_ColCap_{idx}", (cx, y_f - 0.032, z1_top - 0.035), (0.074, 0.074, 0.06), M["stpaul_trim"], bevel=0.008, parent=sp)

    # Projecting Tier 1 Classical Cornice
    box_obj("SP_Cornice_1", (0.0, y_c - 0.01, z1_top + 0.045), (1.60, d_wall + 0.10, 0.095), M["stpaul_trim"], bevel=0.016, parent=sp)

    # --- TIER 2: Second Classical Order (z = 1.47 .. 2.20, width = 1.44) ---
    z2_bot, z2_top = 1.47, 2.20
    box_obj("SP_Tier2_Wall", (0.0, y_c, (z2_bot + z2_top) * 0.5), (1.44, d_wall, z2_top - z2_bot), M["stpaul_stone"], bevel=0.016, parent=sp)
    # Central Arched Window + 2 Flanking Saint Niches with bronze statues
    _build_arch_portal("SP_T2_Win_Ctr", 0.0, y_f, z2_bot + 0.10, 0.24, 0.30, 0.12, M["stpaul_trim"], M["stpaul_recess"], M["window_lit_soft"], sp)
    for sx, tag in ((-0.44, "L"), (0.44, "R")):
        _build_arch_portal(f"SP_T2_Niche_{tag}", sx, y_f, z2_bot + 0.12, 0.18, 0.24, 0.09, M["stpaul_trim"], M["stpaul_recess"], M["window_lit_soft"], sp)
        # Miniature bronze saint silhouette inside niche
        cyl_obj(f"SP_StatueBody_{tag}", (sx, y_f - 0.005, z2_bot + 0.24), 0.030, 0.18, M["stpaul_bronze"], vertices=10, radius2=0.022, parent=sp)
        sphere_obj(f"SP_StatueHead_{tag}", (sx, y_f - 0.005, z2_bot + 0.35), 0.028, M["stpaul_bronze"], subdivisions=2, parent=sp)

    # Paired Pilasters & Columns on Tier 2
    for idx, cx in enumerate((-0.66, -0.59, -0.24, -0.17, 0.17, 0.24, 0.59, 0.66)):
        cyl_obj(f"SP_T2_Col_{idx}", (cx, y_f - 0.028, (z2_bot + z2_top) * 0.5), 0.024, z2_top - z2_bot - 0.06, M["stpaul_trim"], vertices=12, parent=sp)
        box_obj(f"SP_T2_Cap_{idx}", (cx, y_f - 0.028, z2_top - 0.03), (0.064, 0.064, 0.05), M["stpaul_trim"], bevel=0.006, parent=sp)

    box_obj("SP_Cornice_2", (0.0, y_c - 0.01, z2_top + 0.045), (1.52, d_wall + 0.09, 0.09), M["stpaul_trim"], bevel=0.015, parent=sp)

    # --- TIER 3: Baroque Volute Wing Tier (z = 2.29 .. 2.92, center core width = 0.90) ---
    z3_bot, z3_top = 2.29, 2.92
    box_obj("SP_Tier3_Core", (0.0, y_c, (z3_bot + z3_top) * 0.5), (0.90, d_wall, z3_top - z3_bot), M["stpaul_stone"], bevel=0.016, parent=sp)
    _build_arch_portal("SP_T3_Niche_Ctr", 0.0, y_f, z3_bot + 0.08, 0.22, 0.24, 0.11, M["stpaul_trim"], M["stpaul_recess"], M["window_lit_warm"], sp)
    cyl_obj("SP_T3_Madonna", (0.0, y_f - 0.005, z3_bot + 0.22), 0.034, 0.20, M["stpaul_bronze"], vertices=12, radius2=0.022, parent=sp)
    sphere_obj("SP_T3_MadonnaHead", (0.0, y_f - 0.005, z3_bot + 0.34), 0.030, M["stpaul_bronze"], subdivisions=2, parent=sp)

    # Paired Pilasters framing Tier 3
    for idx, cx in enumerate((-0.40, -0.22, 0.22, 0.40)):
        box_obj(f"SP_T3_Pilaster_{idx}", (cx, y_f - 0.018, (z3_bot + z3_top) * 0.5), (0.055, 0.048, z3_top - z3_bot - 0.04), M["stpaul_trim"], bevel=0.008, parent=sp)

    # Sculpted Curved Baroque Side Volutes / Wing Buttresses + Stone Obelisks!
    _make_baroque_volute("SP_Volute_T3_L", -1.0, -0.44, -0.72, z3_bot, z3_top, y_c, d_wall * 0.86, M["stpaul_stone"], sp)
    _make_baroque_volute("SP_Volute_T3_R",  1.0,  0.44,  0.72, z3_bot, z3_top, y_c, d_wall * 0.86, M["stpaul_stone"], sp)
    for sx in (-0.68, 0.68):
        cyl_obj(f"SP_Obelisk_T3_{sx:+.2f}", (sx, y_c, z3_bot + 0.16), 0.042, 0.28, M["stpaul_trim"], vertices=4, radius2=0.010, parent=sp)
        sphere_obj(f"SP_ObeliskTip_T3_{sx:+.2f}", (sx, y_c, z3_bot + 0.31), 0.024, M["cbd_led_gold"], subdivisions=2, parent=sp)

    box_obj("SP_Cornice_3", (0.0, y_c - 0.01, z3_top + 0.04), (1.02, d_wall + 0.08, 0.08), M["stpaul_trim"], bevel=0.014, parent=sp)

    # --- TIER 4: Stepped Classical Attic & Mini Scroll Wings (z = 3.00 .. 3.34, width = 0.56) ---
    z4_bot, z4_top = 3.00, 3.34
    box_obj("SP_Tier4_Attic", (0.0, y_c, (z4_bot + z4_top) * 0.5), (0.56, d_wall * 0.94, z4_top - z4_bot), M["stpaul_stone"], bevel=0.014, parent=sp)
    _build_arch_portal("SP_T4_Niche", 0.0, y_f + 0.008, z4_bot + 0.05, 0.14, 0.12, 0.07, M["stpaul_trim"], M["stpaul_recess"], M["window_lit_warm"], sp)
    _make_baroque_volute("SP_Volute_T4_L", -1.0, -0.27, -0.46, z4_bot, z4_top, y_c, d_wall * 0.78, M["stpaul_stone"], sp)
    _make_baroque_volute("SP_Volute_T4_R",  1.0,  0.27,  0.46, z4_bot, z4_top, y_c, d_wall * 0.78, M["stpaul_stone"], sp)
    for sx in (-0.43, 0.43):
        cyl_obj(f"SP_Obelisk_T4_{sx:+.2f}", (sx, y_c, z4_bot + 0.12), 0.032, 0.20, M["stpaul_trim"], vertices=4, radius2=0.008, parent=sp)
    box_obj("SP_Cornice_4", (0.0, y_c - 0.01, z4_top + 0.035), (0.68, d_wall + 0.06, 0.07), M["stpaul_trim"], bevel=0.012, parent=sp)

    # --- TIER 5: Triangular Baroque Pediment Gable & Golden Cross Finial (z = 3.41 .. 3.84) ---
    z5_bot, z5_peak = 3.41, 3.68
    _make_triangular_pediment("SP_Pediment_Core", 0.31, z5_bot, z5_peak, y_c, d_wall * 0.88, M["stpaul_stone"], sp)
    # Crisp projecting raking cornice moldings along the triangular gable edges
    tube_curve(
        "SP_Pediment_RakingTrim",
        [(-0.34, y_f - 0.01, z5_bot), (0.0, y_f - 0.01, z5_peak + 0.02), (0.34, y_f - 0.01, z5_bot)],
        0.024,
        M["stpaul_trim"],
        parent=sp,
        bevel_res=3,
    )
    # Recessed bronze Holy Dove / Sunburst Medallion inside the pediment tympanum
    cyl_obj("SP_Tympanum_Medallion", (0.0, y_f + 0.005, z5_bot + 0.11), 0.062, 0.03, M["lisboa_petal_gold"], vertices=16, rotation=(math.radians(90), 0.0, 0.0), parent=sp)

    # Crisp Golden Cross & Finial crowning the Ruins of St. Paul's (gleaming gold day & glowing night!)
    box_obj("SP_Cross_Plinth", (0.0, y_c, z5_peak + 0.03), (0.08, 0.08, 0.06), M["stpaul_trim"], bevel=0.008, parent=sp)
    box_obj("SP_Cross_Vert", (0.0, y_c, z5_peak + 0.145), (0.032, 0.030, 0.23), M["lisboa_petal_gold"], bevel=0.005, parent=sp)
    box_obj("SP_Cross_Horiz", (0.0, y_c, z5_peak + 0.180), (0.155, 0.030, 0.032), M["lisboa_petal_gold"], bevel=0.005, parent=sp)
    sphere_obj("SP_Cross_Glow", (0.0, y_c, z5_peak + 0.180), 0.026, M["cbd_led_gold"], subdivisions=2, parent=sp)

    # 3. 360° Authentic Rear Stone Buttress Piers & Viewing Arch Gallery (Museum-grade Back Orbit!)
    y_back = y_c + d_wall * 0.5  # +0.33
    # 4 Stepped Stone Rear Buttresses supporting the free-standing granite wall
    for idx, bx in enumerate((-0.58, -0.20, 0.20, 0.58)):
        box_obj(f"SP_RearButtress_Lo_{idx}", (bx, y_back + 0.11, 0.96), (0.14, 0.22, 0.92), M["stpaul_stone"], bevel=0.014, parent=sp)
        box_obj(f"SP_RearButtress_Hi_{idx}", (bx, y_back + 0.07, 1.78), (0.12, 0.14, 0.78), M["stpaul_stone"], bevel=0.012, parent=sp)
    # Rear Stone Viewing Walkway Deck & Steel Railings (kept strictly within x in [-0.61, +0.61] so nothing pokes past front facade!)
    box_obj("SP_RearGallery_Deck", (0.0, y_back + 0.14, 1.42), (1.24, 0.22, 0.055), M["stpaul_trim"], bevel=0.010, parent=sp)
    box_obj("SP_RearGallery_Rail", (0.0, y_back + 0.24, 1.54), (1.20, 0.022, 0.022), M["metal_dark"], bevel=0.004, parent=sp)
    for rx in (-0.58, -0.29, 0.0, 0.29, 0.58):
        cyl_obj(f"SP_RearRailPost_{rx:+.2f}", (rx, y_back + 0.24, 1.48), 0.010, 0.12, M["metal_dark"], vertices=8, parent=sp)
    # Recessed Rear Portal Arches visible from back orbit
    for rx, rw in ((0.0, 0.28), (-0.44, 0.20), (0.44, 0.20)):
        box_obj(f"SP_RearPortal_{rx:+.2f}", (rx, y_back + 0.005, 0.80), (rw, 0.04, 0.54), M["window_lit_warm"], bevel=0.006, parent=sp)
    # Subtle rear architectural uplight bar along the terrace back
    box_obj("SP_Rear_StoneBench", (0.0, y_back + 0.16, 0.58), (0.72, 0.14, 0.14), M["stpaul_trim"], bevel=0.010, parent=sp)

    return sp


# ---------------------------------------------------------------------------
# Hero Street Building: Senado Square / Rua do Cunha Portuguese Bakery (官也街葡式蛋挞饼家)
# ---------------------------------------------------------------------------
def _build_portuguese_window(prefix, loc, facing_axis, w, h, M, parent):
    """Portuguese arched/molded window with crisp white surround & emerald-green louvered wooden shutters."""
    wx, wy, wz = loc
    wg = make_empty(prefix, location=(wx, wy, wz), parent=parent)
    if facing_axis == "+x":
        wg.rotation_euler = (0.0, 0.0, math.radians(90.0))
    elif facing_axis == "+y":
        wg.rotation_euler = (0.0, 0.0, math.radians(180.0))

    # Crisp white Portuguese surround + arched pediment top
    box_obj(f"{prefix}_Frame", (0.0, 0.0, 0.0), (w + 0.07, 0.045, h + 0.07), M["macau_white"], bevel=0.008, parent=wg)
    box_obj(f"{prefix}_Crown", (0.0, -0.012, h * 0.5 + 0.05), (w + 0.13, 0.065, 0.042), M["macau_white"], bevel=0.008, parent=wg)
    box_obj(f"{prefix}_Sill", (0.0, -0.020, -h * 0.5 - 0.045), (w + 0.12, 0.08, 0.036), M["macau_white"], bevel=0.007, parent=wg)
    # Warm glowing interior glass + white mullions
    box_obj(f"{prefix}_Glass", (0.0, -0.015, 0.0), (w - 0.02, 0.024, h - 0.02), M["window_lit_warm"], bevel=0.004, parent=wg)
    box_obj(f"{prefix}_MullV", (0.0, -0.028, 0.0), (0.022, 0.016, h), M["macau_white"], bevel=0.003, parent=wg)
    box_obj(f"{prefix}_MullH", (0.0, -0.028, 0.03), (w, 0.016, 0.022), M["macau_white"], bevel=0.003, parent=wg)
    # Iconic Macanese Emerald-Green Louvered Wooden Shutters hinged open on left & right!
    sh_w = w * 0.34
    for sgn, tag in ((-1.0, "L"), (1.0, "R")):
        sx = sgn * (w * 0.5 + sh_w * 0.5 + 0.028)
        box_obj(f"{prefix}_Shutter_{tag}", (sx, -0.022, 0.0), (sh_w, 0.028, h + 0.02), M["macau_shutter"], bevel=0.006, parent=wg)
        for li in (-0.14, -0.04, 0.06, 0.16):
            if abs(li) < h * 0.44:
                box_obj(f"{prefix}_Louver_{tag}_{li:+.2f}", (sx, -0.038, li), (sh_w - 0.03, 0.010, 0.016), M["macau_white"], bevel=0.002, parent=wg)
    return wg


def build_macau_portuguese_bakery(root, M):
    # Strictly inside y >= -1.12 (building front y_world = -0.75, tables outer edge y_world = -1.04)
    bg = make_empty("Hero_Macau_Portuguese_Bakery", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.12, 1.10
    H_g, H_u = 0.80, 0.90

    # 1. Ground Floor: Pastel Lemon-Yellow Portuguese Arcade + Azulejo Cobalt Dado + Glowing Egg Tart Showcase!
    box_obj("MO_Ground_Core", (0.0, 0.10, H_g * 0.5), (W - 0.10, D - 0.22, H_g), M["macau_yellow"], bevel=0.020, parent=bg)
    # Portuguese Azulejo cobalt-blue ceramic tile wainscot along base
    box_obj("MO_Ground_Dado", (0.0, 0.10, 0.10), (W - 0.06, D - 0.18, 0.20), M["macau_azulejo"], bevel=0.010, parent=bg)

    # Recessed Warm Glowing Egg Tart Bakery Interior & Display Showcase Window
    box_obj("MO_Shop_Glow", (0.0, -0.34, 0.40), (W - 0.34, 0.05, 0.56), M["shop_interior"], bevel=0.008, parent=bg)
    # Bakery Glass Showcase Counter with Miniature Golden Portuguese Egg Tarts (葡式蛋挞)!
    box_obj("MO_Counter_Base", (-0.54, -0.39, 0.16), (0.64, 0.16, 0.32), M["macau_azulejo"], bevel=0.010, parent=bg)
    box_obj("MO_Counter_Glass", (-0.54, -0.40, 0.39), (0.62, 0.15, 0.18), M["podium_glass"], bevel=0.008, parent=bg)
    for ti in range(4):
        tx = -0.74 + ti * 0.13
        cyl_obj(f"MO_DisplayTartCrust_{ti}", (tx, -0.41, 0.34), 0.034, 0.024, M["tart_crust"], vertices=12, parent=bg)
        cyl_obj(f"MO_DisplayTartFill_{ti}", (tx, -0.41, 0.354), 0.026, 0.010, M["tart_custard"], vertices=12, parent=bg)

    # Arched Timber & Emerald Bakery Doorway
    box_obj("MO_Door_Frame", (0.28, -0.36, 0.38), (0.48, 0.05, 0.62), M["macau_white"], bevel=0.008, parent=bg)
    box_obj("MO_Door_Leaf", (0.28, -0.35, 0.36), (0.38, 0.035, 0.56), M["macau_shutter"], bevel=0.006, parent=bg)
    box_obj("MO_Door_Pane", (0.28, -0.37, 0.44), (0.26, 0.02, 0.28), M["podium_glass"], bevel=0.004, parent=bg)

    # 4 Front Portuguese Arcade Pillars with crisp white bases, capitals & arched fascia!
    for idx, px in enumerate((-0.95, -0.32, 0.32, 0.95)):
        box_obj(f"MO_Pillar_{idx}", (px, -D * 0.5 + 0.07, H_g * 0.5), (0.14, 0.14, H_g), M["macau_yellow"], bevel=0.014, parent=bg)
        box_obj(f"MO_PillarBase_{idx}", (px, -D * 0.5 + 0.07, 0.08), (0.18, 0.18, 0.16), M["macau_white"], bevel=0.012, parent=bg)
        box_obj(f"MO_PillarCap_{idx}", (px, -D * 0.5 + 0.07, H_g - 0.05), (0.18, 0.18, 0.08), M["macau_white"], bevel=0.010, parent=bg)
    # Arched Portuguese spandrel fascia beam
    box_obj("MO_Arcade_Beam", (0.0, -D * 0.5 + 0.07, H_g - 0.06), (W, 0.17, 0.13), M["macau_white"], bevel=0.014, parent=bg)
    # 3 Decorative White Keystone Arches inside the colonnade bays
    for bi, bx in enumerate((-0.635, 0.0, 0.635)):
        arch_pts = [(bx + math.cos((k / 10.0) * math.pi) * 0.24, -D * 0.5 + 0.01, H_g - 0.26 + math.sin((k / 10.0) * math.pi) * 0.14) for k in range(11)]
        tube_curve(f"MO_ArcadeArch_{bi}", arch_pts, 0.022, M["macau_white"], parent=bg, bevel_res=3)

    # Striped Emerald & Cream Portuguese Bakery Awning (tucked neatly at z = 0.67, front edge y_local = -0.68, z = 0.63)
    for si in range(7):
        ax = -0.78 + si * 0.26
        amat = M["macau_shutter"] if si % 2 == 0 else M["macau_white"]
        box_obj(f"MO_Awning_{si}", (ax, -D * 0.5 - 0.06, 0.675), (0.26, 0.18, 0.032), amat, bevel=0.008, rotation=(math.radians(22), 0.0, 0.0), parent=bg)

    # 2 Sidewalk Bistro Tables with Golden Portuguese Egg Tart Trays (strictly y >= -1.04 & clear of Anim_Pedestrian_2!)
    for idx, tx in enumerate((-0.64, 0.48)):
        ty = -D * 0.5 - 0.19  # local -0.74 -> world -0.94, outer edge -1.04 >= -1.12!
        cyl_obj(f"MO_BistroTop_{idx}", (tx, ty, 0.195), 0.10, 0.024, M["macau_white"], vertices=16, parent=bg)
        cyl_obj(f"MO_BistroLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["metal_dark"], vertices=10, parent=bg)
        # Golden baking tray + 3 miniature golden egg tarts on table!
        cyl_obj(f"MO_TartTray_{idx}", (tx, ty, 0.214), 0.064, 0.010, M["lisboa_petal_gold"], vertices=14, parent=bg)
        for dx, dy in ((-0.024, -0.016), (0.026, -0.012), (0.0, 0.024)):
            cyl_obj(f"MO_TableTart_{idx}_{dx:+.2f}", (tx + dx, ty + dy, 0.228), 0.020, 0.018, M["tart_custard"], vertices=10, parent=bg)
        for dx in (-0.135, 0.135):
            cyl_obj(f"MO_BistroStool_{idx}_{dx:+.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, M["macau_shutter"], vertices=12, parent=bg)

    # 2. Second Floor: Warm Macanese Lemon-Yellow Stucco + White Classical Pilasters + Emerald Shutters!
    z_u = H_g + H_u * 0.5
    box_obj("MO_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["macau_yellow"], bevel=0.022, parent=bg)
    box_obj("MO_Mid_Cornice", (0.0, 0.0, H_g + 0.02), (W + 0.10, D + 0.10, 0.072), M["macau_white"], bevel=0.016, parent=bg)
    box_obj("MO_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.02), (W + 0.12, D + 0.12, 0.082), M["macau_white"], bevel=0.016, parent=bg)

    # Crisp White Classical Corner & Bay Pilasters
    for px in (-1.02, -0.35, 0.35, 1.02):
        box_obj(f"MO_PilasterF_{px:+.2f}", (px, -D * 0.5 - 0.01, z_u), (0.085, 0.048, H_u), M["macau_white"], bevel=0.008, parent=bg)
        box_obj(f"MO_PilasterB_{px:+.2f}", (px,  D * 0.5 + 0.01, z_u), (0.085, 0.048, H_u), M["macau_white"], bevel=0.008, parent=bg)

    # 3 Front Portuguese Windows with Emerald-Green Louvered Shutters + Wrought-Iron Juliet Balconies
    for idx, bx in enumerate((-0.68, 0.0, 0.68)):
        _build_portuguese_window(f"MO_FrontWin_{idx}", (bx, -D * 0.5 - 0.015, z_u + 0.06), "-y", 0.34, 0.44, M, bg)
        # Delicate dark-iron Juliet balcony rail
        box_obj(f"MO_BalcRail_{idx}", (bx, -D * 0.5 - 0.055, z_u - 0.10), (0.40, 0.018, 0.018), M["metal_dark"], bevel=0.003, parent=bg)
        for rx in (-0.16, -0.08, 0.0, 0.08, 0.16):
            box_obj(f"MO_BalcBar_{idx}_{rx:+.2f}", (bx + rx, -D * 0.5 - 0.055, z_u - 0.16), (0.014, 0.014, 0.12), M["metal_dark"], bevel=0.002, parent=bg)

    # Side-Right Elevation (facing Road B): Portuguese shuttered window + glowing ground bakery showcase!
    _build_portuguese_window("MO_SideWin_U", (W * 0.5 + 0.015, 0.04, z_u + 0.06), "+x", 0.34, 0.44, M, bg)
    box_obj("MO_SideWinFrame_G", (W * 0.5 - 0.045, 0.10, 0.40), (0.04, 0.52, 0.48), M["macau_white"], bevel=0.008, parent=bg)
    box_obj("MO_SideWin_G", (W * 0.5 - 0.032, 0.10, 0.40), (0.035, 0.44, 0.40), M["shop_interior"], bevel=0.006, parent=bg)
    box_obj("MO_SideWinMullV_G", (W * 0.5 - 0.014, 0.10, 0.40), (0.014, 0.022, 0.42), M["macau_white"], bevel=0.003, parent=bg)
    box_obj("MO_SideWinMullH_G", (W * 0.5 - 0.014, 0.10, 0.42), (0.014, 0.46, 0.022), M["macau_white"], bevel=0.003, parent=bg)

    # 3. Red Terracotta Pitched Roof + White Portuguese Stepped Parapet Gable!
    z_r = H_g + H_u + 0.06
    # Sloped terracotta roof halves
    box_obj("MO_Roof_SlopeF", (0.0, -0.22, z_r + 0.14), (W - 0.06, D * 0.58, 0.08), M["macau_terracotta"], bevel=0.016, rotation=(math.radians(24), 0.0, 0.0), parent=bg)
    box_obj("MO_Roof_SlopeB", (0.0,  0.22, z_r + 0.14), (W - 0.06, D * 0.58, 0.08), M["macau_terracotta"], bevel=0.016, rotation=(math.radians(-24), 0.0, 0.0), parent=bg)
    box_obj("MO_Roof_AtticFill", (0.0, 0.0, z_r + 0.09), (W - 0.14, D - 0.24, 0.18), M["macau_yellow"], bevel=0.015, parent=bg)
    box_obj("MO_Roof_Ridge", (0.0, 0.0, z_r + 0.28), (W - 0.04, 0.11, 0.07), M["macau_terracotta"], bevel=0.015, parent=bg)
    # Front Portuguese Decorative Parapet Crest
    box_obj("MO_Parapet_Low", (0.0, -D * 0.5 + 0.04, z_r + 0.10), (W + 0.02, 0.10, 0.18), M["macau_yellow"], bevel=0.014, parent=bg)
    box_obj("MO_Parapet_Cap", (0.0, -D * 0.5 + 0.04, z_r + 0.20), (W + 0.06, 0.12, 0.045), M["macau_white"], bevel=0.010, parent=bg)
    box_obj("MO_Parapet_Gable", (0.0, -D * 0.5 + 0.04, z_r + 0.30), (0.86, 0.11, 0.18), M["macau_white"], bevel=0.014, parent=bg)
    box_obj("MO_Parapet_Inlay", (0.0, -D * 0.5 - 0.01, z_r + 0.30), (0.64, 0.03, 0.10), M["macau_azulejo"], bevel=0.006, parent=bg)
    sphere_obj("MO_Parapet_Finial", (0.0, -D * 0.5 + 0.04, z_r + 0.43), 0.056, M["lisboa_petal_gold"], subdivisions=2, parent=bg)
    for fx in (-0.98, 0.98):
        sphere_obj(f"MO_CornerFinial_{fx:+.2f}", (fx, -D * 0.5 + 0.04, z_r + 0.26), 0.046, M["macau_white"], subdivisions=2, parent=bg)

    # 4. Crisp Non-Mirrored Macau CJK Signs (sign_box!)
    # Main Fascia (Mat_Qilou_Sign): 澳门蛋挞 — cleanly spaced between awning (0.70) and upper sills (1.05)!
    sign_box("Sign_MO_Main", (0.0, -D * 0.5 - 0.06, H_g + 0.07), (1.16, 0.07, 0.30), M["mo_main_sign"], M["lisboa_petal_gold"], face_axis="y", parent=bg)
    # Left Projecting Vertical Sign (Mat_PA_Sign): 大三巴
    sign_box("Sign_MO_Vert", (-W * 0.5 - 0.18, -D * 0.5 + 0.02, H_g + 0.46), (0.28, 0.08, 0.72), M["mo_vert_sign"], M["lisboa_petal_gold"], face_axis="y", parent=bg)
    for bz in (H_g + 0.24, H_g + 0.68):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W * 0.5 - 0.01, -D * 0.5 + 0.02, bz), (0.14, 0.036, 0.036), M["metal_dark"], bevel=0.005, parent=bg)
    # Side Street Plaque facing Road B (Mat_Neon_Pink): 官也街
    sign_box("Sign_MO_Side", (W * 0.5 + 0.04, 0.10, H_g + 0.05), (0.07, 0.64, 0.25), M["mo_side_sign"], M["macau_white"], face_axis="x", parent=bg)

    # 5. Back Elevation 360° Craftsmanship (Portuguese Windows & Shutters, Timber Door, AC Units & 议事亭 Plaque!)
    for idx, bx in enumerate((-0.68, 0.0, 0.68)):
        _build_portuguese_window(f"MO_BackWin_{idx}", (bx, D * 0.5 + 0.015, z_u + 0.06), "+y", 0.30, 0.42, M, bg)
    box_obj("MO_Back_DoorFrame", (0.0, D * 0.5 + 0.015, 0.34), (0.42, 0.04, 0.64), M["macau_white"], bevel=0.008, parent=bg)
    box_obj("MO_Back_Door", (0.0, D * 0.5 + 0.025, 0.33), (0.34, 0.035, 0.58), M["macau_wood"], bevel=0.008, parent=bg)
    sign_box("Sign_MO_Back", (0.0, D * 0.5 + 0.06, 0.80), (0.66, 0.065, 0.25), M["mo_back_sign"], M["macau_white"], face_axis="y", parent=bg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"MO_Back_AC_{idx}", (ax, D * 0.5 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=bg)
        cyl_obj(f"MO_Back_ACFan_{idx}", (ax, D * 0.5 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0.0, 0.0), parent=bg)

    # 6. 4 Swaying Warm Lanterns (Anim_Lantern_0..3) hung cleanly BELOW awning front edge (zero clipping!)
    for i, lx in enumerate((-0.80, -0.26, 0.26, 0.80)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D * 0.5 - 0.13, 0.625), parent=bg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.007, 0.06, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.095), (0.062, 0.062, 0.078), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.030), 0.032, 0.018, M["lisboa_petal_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.160), 0.028, 0.018, M["lisboa_petal_gold"], vertices=10, parent=lg)

    return bg


# ---------------------------------------------------------------------------
# Macau Street DNA: Portuguese Left Bus Shelter, LRT Totem, Vending & Blossom Trees
# ---------------------------------------------------------------------------
def build_macau_street_features(root, M):
    fg = make_empty("Macau_Street_Features", parent=root)

    # 1. Portuguese Pastel-Green & White Bus Shelter on LEFT sidewalk (-2.48, -3.32)
    # Compact pad 1.12 x 0.48 -> x in [-3.04, -1.92], y in [-3.56, -3.08]
    # Completely clear of Greenbelt (x >= -1.78), Anim_Pedestrian_0 (-3.45, -3.52), Anim_Pedestrian_1 (-0.92, -3.22)!
    shg = make_empty("Portuguese_Bus_Shelter", location=(-2.48, -3.32, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.12, 0.48, 0.04), M["planter_stone"], bevel=0.010, parent=shg)
    # Pastel mint-green Portuguese corner columns with white capitals
    for px in (-0.46, 0.46):
        cyl_obj(f"Shelter_PostB_{px:+.2f}", (px, -0.16, 0.42), 0.028, 0.80, M["macau_mint_pastel"], vertices=12, parent=shg)
        box_obj(f"Shelter_PostBase_{px:+.2f}", (px, -0.16, 0.07), (0.08, 0.08, 0.08), M["macau_white"], bevel=0.008, parent=shg)
        box_obj(f"Shelter_PostCap_{px:+.2f}", (px, -0.16, 0.81), (0.08, 0.08, 0.06), M["macau_white"], bevel=0.008, parent=shg)
    # Pitched Portuguese white-trimmed terracotta-accent shelter roof
    box_obj("Shelter_Roof_F", (0.0,  0.09, 0.88), (1.16, 0.30, 0.048), M["macau_white"], bevel=0.014, rotation=(math.radians(16), 0.0, 0.0), parent=shg)
    box_obj("Shelter_Roof_B", (0.0, -0.12, 0.88), (1.16, 0.30, 0.048), M["macau_white"], bevel=0.014, rotation=(math.radians(-16), 0.0, 0.0), parent=shg)
    box_obj("Shelter_Ridge",  (0.0, -0.015, 0.94), (1.18, 0.075, 0.055), M["macau_mint_pastel"], bevel=0.012, parent=shg)
    # Back Pastel-Green Lightbox Frame + Dual-Sided Illuminated Macau Transit Map
    box_obj("Shelter_BackFrame", (0.0, -0.17, 0.44), (0.84, 0.062, 0.56), M["macau_mint_pastel"], bevel=0.012, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.134, 0.45), (0.74, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.206, 0.45), (0.74, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    # Timber waiting bench facing Road A (+Y)
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.72, 0.16, 0.034), M["macau_wood"], bevel=0.008, parent=shg)
    for lx in (-0.26, 0.26):
        box_obj(f"Shelter_BenchLeg_{lx:+.2f}", (lx, 0.04, 0.09), (0.038, 0.12, 0.14), M["macau_white"], bevel=0.005, parent=shg)

    # 2. Macau LRT Emerald Emblem Totem ('澳') at (-2.12, -0.94, 0.0)
    mg = make_empty("Macau_LRT_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metal_light"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["lrt_teal"], face_axis="y", parent=mg)

    # 3. Street Vending tucked cleanly at (3.56, -0.92, 0.0) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["macau_yellow"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["lrt_teal"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Macau Subtropical Lotus-Pink & Flame Blossom Trees (safely clear of shelter, pedestrians & streetlamps!)
    build_tree_generic(
        "Tree_Macau_LotusPink_Left",
        (-3.30, -0.25, 0.0),
        0.94,
        M["tree_bark"],
        [M["canopy_deep"], M["canopy_bright"]],
        M,
        fg,
        bloom_mat=M["lotus_pink"],
        seed=401,
        style="round",
    )
    build_tree_generic(
        "Tree_Macau_Flame_RightBack",
        (3.46, 1.28, 0.0),
        0.92,
        M["tree_bark"],
        [M["canopy_deep"], M["canopy_bright"]],
        M,
        fg,
        bloom_mat=M["flame_blossom"],
        seed=402,
        style="round",
    )
    build_tree_generic(
        "Tree_Macau_LotusPink_RightFront",
        (3.44, -3.32, 0.0),
        0.80,
        M["tree_bark"],
        [M["canopy_deep"], M["canopy_bright"]],
        M,
        fg,
        bloom_mat=M["lotus_pink"],
        seed=403,
        style="round",
    )

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_macau_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_macau_textures()
    M = create_macau_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=1999, bush_accent_mat=M["lotus_pink"])
    build_grand_lisboa(root, M)
    build_ruins_st_pauls(root, M)
    build_macau_portuguese_bakery(root, M)

    # Elevated Macau Light Rapid Transit (澳门轻轨 LRT) + Lotus-Pink & White Flower Boxes
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["lrt_teal"],
        portal_accent_mat=M["lrt_teal"],
        flower_mats=[M["lotus_pink"], M["lotus_white"], M["flame_blossom"]],
        seed=2000,
    )

    build_macau_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["lrt_teal"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Macau Vehicles: Black & Cream-Top Taxi + Golden-Amber & White Cotai Shuttle Bus
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["taxi_black"],   M["taxi_cream"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["shuttle_gold"], M["car_white"],  M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.22, 2.05, 6.28), loc2=(1.60, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="macau",
        opts=opts,
        sky_top="#7eb8eb",
        sky_mid="#d8eaf8",
        sky_bot="#f6efe2",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_macau_diorama()
