"""Nanjing (南京) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Zifeng Tower (南京紫峰大厦) — stepped triangular-crystalline glass supertall (z = 0..5.55) with
                asymmetric diagonal setback shoulders, dramatic silver diagrid bands, glowing amethyst-cyan LED spine & spire
  - Back-Right: Confucius Temple & Qinhuai Painted Pavilion (夫子庙·秦淮河画舫阁) — Ming-Qing ochre-gold wall &
                double-tier upturned dark-tile pavilion with gilded dragon-crest eaves, crimson pillars, warm paper-lantern
                windows, resting on a carved Qinhuai stone bridge/water plinth (y_max <= 2.42)
  - Front-Ctr:  Laomendong Ming-Style Jinling Salted Duck & Tea House (老门东金陵茶食铺) — Nanjing grey-brick courtyard
                masonry, horse-head firewalls (马头墙), crimson carved lattice windows, crisp signs
                (金陵夫子庙/老门东/鸭血粉/秦淮河) & 4 swaying lanterns
  - Elevated:   Nanjing Metro white + plum-red/indigo stripe train + plum-blossom viaduct planters
  - Street:     Nanjing Metro crimson plum-blossom 'NJ' totem, Ming-eave bus shelter on LEFT sidewalk (-2.26, -3.34),
                Zhongshan Boulevard French Plane Trees (南京法国梧桐), Nanjing emerald-teal & cream taxi

Outputs:
  models/nanjing.blend, models/nanjing.glb, models/nanjing_preview.png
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
    extruded_rounded_poly,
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


def generate_nanjing_textures():
    textures = generate_common_textures(seed=3201, sidewalk_tint=(0.81, 0.79, 0.75))
    textures["nj_main_sign"] = make_cjk_sign_image(
        "Tex_NJ_Main_Sign",
        "金陵夫子庙",
        bg_hex="#5e1828",
        fg_hex="#ffe06b",
        border_hex="#e8b838",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["nj_vert_sign"] = make_cjk_sign_image(
        "Tex_NJ_Vert_Sign",
        "老门东",
        bg_hex="#1f2836",
        fg_hex="#ffe27a",
        border_hex="#c9382b",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    textures["nj_side_sign"] = make_cjk_sign_image(
        "Tex_NJ_Side_Sign",
        "鸭血粉",
        bg_hex="#8c241b",
        fg_hex="#fff4d4",
        border_hex="#e6b842",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["nj_back_sign"] = make_cjk_sign_image(
        "Tex_NJ_Back_Sign",
        "秦淮河",
        bg_hex="#144852",
        fg_hex="#ffeab3",
        border_hex="#58c9b8",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_NJ_Metro_Logo",
        "NJ",
        bg_hex="#a6192e",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_nanjing_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c88a4b", soil_dark_hex="#634d3e", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    M.update({
        # Confucius Temple & Qinhuai Pavilion (Ming-Qing Ochre-Gold Wall, Dark Blue-Grey Tile, Crimson Pillars, Jade Water)
        "ming_ochre": make_mat("Mat_NJ_Ming_Ochre", hex_col("#dfb052"), roughness=0.62, specular=0.22),
        "ming_crimson": make_mat("Mat_NJ_Ming_Crimson", hex_col("#9c1d24"), roughness=0.40, coat=0.24),
        "ming_tile": make_mat("Mat_NJ_Ming_Tile", hex_col("#28313d"), roughness=0.46, specular=0.34, coat=0.18),
        "ming_gold": make_mat("Mat_NJ_Ming_Gold", hex_col("#f5c638"), roughness=0.24, metallic=0.76, specular=0.72),
        "qinhuai_stone": make_mat("Mat_NJ_Qinhuai_Stone", hex_col("#ded8cc"), roughness=0.68, specular=0.22),
        "qinhuai_water": make_mat("Mat_NJ_Qinhuai_Water", hex_col("#227c85"), roughness=0.14, specular=0.72, coat=0.65),

        # Laomendong Grey-Brick Courtyard Masonry & Carved Timber
        "jinling_brick": make_mat("Mat_NJ_Jinling_Brick", hex_col("#6c727a"), roughness=0.76, specular=0.18),
        "jinling_plaster": make_mat("Mat_NJ_Jinling_Plaster", hex_col("#f0e9da"), roughness=0.64),
        "jinling_wood": make_mat("Mat_NJ_Jinling_Wood", hex_col("#5a271c"), roughness=0.52),

        # Signs (WebGL contract names!)
        "nj_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#5e1828"), roughness=0.26, emission_strength=em_sign, image=textures["nj_main_sign"], image_emission=True),
        "nj_vert_sign": make_mat("Mat_PA_Sign", hex_col("#1f2836"), roughness=0.26, emission_strength=em_sign, image=textures["nj_vert_sign"], image_emission=True),
        "nj_side_sign": make_mat("Mat_Neon_Pink", hex_col("#8c241b"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["nj_side_sign"], image_emission=True),
        "nj_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#144852"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["nj_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#a6192e"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "metro_plum": make_mat("Mat_NJ_Metro_Plum", hex_col("#9c1e3e"), roughness=0.24, metallic=0.20, coat=0.50),
        "taxi_teal": make_mat("Mat_NJ_Taxi_Teal", hex_col("#148c78"), roughness=0.24, coat=0.56),
        "taxi_cream": make_mat("Mat_NJ_Taxi_Cream", hex_col("#f5ebd6"), roughness=0.28, coat=0.45),
        "bus_indigo": make_mat("Mat_NJ_Bus_Indigo", hex_col("#2d4785"), roughness=0.26, coat=0.48),

        # Zhongshan Boulevard French Plane Trees (南京法国梧桐) & Plum Blossoms
        "plane_bark": make_mat("Mat_NJ_Plane_Bark", hex_col("#8f8370"), roughness=0.80),
        "plane_jade": make_mat("Mat_NJ_Plane_Jade", hex_col("#337d3d"), roughness=0.64),
        "plane_sun": make_mat("Mat_NJ_Plane_Sun", hex_col("#6da842"), roughness=0.62),
        "plane_gold": make_mat("Mat_NJ_Plane_Gold", hex_col("#d9a938"), roughness=0.58),
        "plum_red": make_mat("Mat_NJ_Plum_Red", hex_col("#cf2b4d"), roughness=0.48),
        "plum_pink": make_mat("Mat_NJ_Plum_Pink", hex_col("#f585a4"), roughness=0.50),
        "plum_white": make_mat("Mat_NJ_Plum_White", hex_col("#faf3f5"), roughness=0.50),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Zifeng Tower (南京紫峰大厦 — Stepped Triangular-Crystalline Supertall!)
# ---------------------------------------------------------------------------
def _tri_prism_verts(scale, cx=0.0, cy=0.0, rot_deg=-18.0, chamfer=0.14):
    """Crisp chamfered crystalline triangle plan for SOM's Zifeng Tower."""
    ang0 = math.radians(rot_deg)
    corners = []
    for k in range(3):
        a = ang0 + k * (2.0 * math.pi / 3.0)
        corners.append((cx + math.cos(a) * scale, cy + math.sin(a) * scale))
    pts = []
    for k in range(3):
        p_prev = corners[(k - 1) % 3]
        p_curr = corners[k]
        p_next = corners[(k + 1) % 3]
        # Two chamfer vertices straddling each sharp triangle tip
        v1 = (p_curr[0] + (p_prev[0] - p_curr[0]) * chamfer, p_curr[1] + (p_prev[1] - p_curr[1]) * chamfer)
        v2 = (p_curr[0] + (p_next[0] - p_curr[0]) * chamfer, p_curr[1] + (p_next[1] - p_curr[1]) * chamfer)
        pts.extend([v1, v2])
    return pts


def build_zifeng_tower(root, M):
    """Iconic stepped triangular-crystalline glass supertall (z = 0..5.55) with asymmetric setback shoulders & spire!"""
    zg = make_empty("Landmark_Zifeng_Tower", location=(-2.35, 1.25, 0.0), parent=root)

    # 1. Crystalline Podium Base (strictly clear of viaduct y_min = 2.63)
    pod_pts = _tri_prism_verts(0.98, 0.0, 0.0, rot_deg=-22.0, chamfer=0.16)
    extruded_rounded_poly("ZF_Podium_Base", pod_pts, 0.0, 0.36, M["podium_glass"], parent=zg, bevel=0.016, bevel_segments=2)
    extruded_rounded_poly("ZF_Podium_Cap", _tri_prism_verts(1.02, 0.0, 0.0, rot_deg=-22.0, chamfer=0.16), 0.35, 0.41, M["pa_steel"], parent=zg, bevel=0.012, bevel_segments=2)

    # 2. Three Stepped Asymmetric Triangular Crystalline Tiers!
    # Tier A (Lower Main Body): z = 0.40 .. 2.38 (full 3-wing triangular prism)
    # Tier B (Mid Asymmetric Setback Shoulder): z = 2.34 .. 3.72 (shifted slightly back-left to create Zifeng's signature diagonal setback terrace!)
    # Tier C (Upper Soaring Spire Crown): z = 3.68 .. 4.92 (narrower tapered triangular crystal apex!)
    tiers = [
        ("ZF_TierA", 0.40, 2.38, 0.84, 0.74,  0.00,  0.00, 5),
        ("ZF_TierB", 2.34, 3.72, 0.64, 0.50, -0.10,  0.08, 4),
        ("ZF_TierC", 3.68, 4.92, 0.42, 0.16, -0.18,  0.14, 4),
    ]

    rng = random.Random(3202)
    for t_idx, (tname, z0, z1, s0, s1, cx, cy, n_diag) in enumerate(tiers):
        # Tapered crystalline glass shaft via bmesh loft
        p_bot = _tri_prism_verts(s0, cx, cy, rot_deg=-22.0, chamfer=0.12)
        p_top = _tri_prism_verts(s1, cx, cy, rot_deg=-22.0, chamfer=0.12)
        bm = bmesh.new()
        v_bot = [bm.verts.new((x, y, z0)) for (x, y) in p_bot]
        v_top = [bm.verts.new((x, y, z1)) for (x, y) in p_top]
        bm.verts.ensure_lookup_table()
        n = len(p_bot)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([v_bot[i], v_bot[j], v_top[j], v_top[i]])
        bm.faces.new(list(reversed(v_bot)))
        bm.faces.new(v_top)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        create_mesh_object(f"{tname}_Glass", bm, M["pa_glass"], parent=zg, smooth=False)

        # Diagonal Silver Diagrid Exoskeleton Bands wrapping around each crystalline face!
        for fi in range(n_diag + 1):
            frac = fi / n_diag
            zf = z0 + frac * (z1 - z0)
            sf = s0 + frac * (s1 - s0)
            pf = _tri_prism_verts(sf * 1.02, cx, cy, rot_deg=-22.0, chamfer=0.12)
            ring_pts = [(x, y, zf) for (x, y) in pf] + [(pf[0][0], pf[0][1], zf)]
            is_terrace = (fi == n_diag)
            tube_curve(f"{tname}_HBand_{fi}", ring_pts, 0.026 if is_terrace else 0.015, M["pa_steel"], parent=zg, bevel_res=2)

            if is_terrace:
                # Glowing amethyst/cyan setback terrace accent!
                led_pts = [(x, y, zf + 0.024) for (x, y) in pf] + [(pf[0][0], pf[0][1], zf + 0.024)]
                tube_curve(f"{tname}_TerraceLED", led_pts, 0.018, M["cbd_led_magenta"] if t_idx == 0 else M["cbd_led_cyan"], parent=zg, bevel_res=2)

            # Diagonal X-braces + warm office window strips on the 3 major faces between horizontal bands
            if fi < n_diag:
                frac2 = (fi + 1) / n_diag
                zf2 = z0 + frac2 * (z1 - z0)
                sf2 = s0 + frac2 * (s1 - s0)
                pf2 = _tri_prism_verts(sf2 * 1.02, cx, cy, rot_deg=-22.0, chamfer=0.12)
                for face_k in range(3):
                    i0 = face_k * 2 + 1
                    i1 = (face_k * 2 + 2) % 6
                    a0 = (pf[i0][0], pf[i0][1], zf)
                    a1 = (pf[i1][0], pf[i1][1], zf)
                    b0 = (pf2[i0][0], pf2[i0][1], zf2)
                    b1 = (pf2[i1][0], pf2[i1][1], zf2)
                    # Crisp silver diagrid X-struts
                    tube_curve(f"{tname}_DiagA_{fi}_{face_k}", [a0, b1], 0.013, M["bamboo_grid"], parent=zg, bevel_res=2)
                    tube_curve(f"{tname}_DiagB_{fi}_{face_k}", [a1, b0], 0.013, M["bamboo_grid"], parent=zg, bevel_res=2)
                    # Warm glowing office window strips
                    if rng.random() < 0.72:
                        mx = (a0[0] + a1[0] + b0[0] + b1[0]) * 0.25
                        my = (a0[1] + a1[1] + b0[1] + b1[1]) * 0.25
                        mz = (zf + zf2) * 0.5
                        tang = math.atan2(a1[1] - a0[1], a1[0] - a0[0])
                        face_len = math.hypot(a1[0] - a0[0], a1[1] - a0[1])
                        wmat = M["window_lit_warm"] if (fi + face_k) % 2 == 0 else M["window_lit_soft"]
                        box_obj(
                            f"{tname}_Win_{fi}_{face_k}",
                            (mx, my, mz),
                            (face_len * 0.54, 0.022, (zf2 - zf) * 0.28),
                            wmat,
                            bevel=0.004,
                            rotation=(0, 0, tang),
                            parent=zg,
                        )

        # Corner vertical silver spines on each tier
        for vi in range(0, 6, 2):
            p0 = ((p_bot[vi][0] + p_bot[vi + 1][0]) * 0.5, (p_bot[vi][1] + p_bot[vi + 1][1]) * 0.5, z0)
            p1 = ((p_top[vi][0] + p_top[vi + 1][0]) * 0.5, (p_top[vi][1] + p_top[vi + 1][1]) * 0.5, z1)
            tube_curve(f"{tname}_Edge_{vi}", [p0, p1], 0.022, M["pa_steel"], parent=zg, bevel_res=2)

    # 3. Dramatic Glowing Amethyst-Cyan Vertical LED Spines hugging exact crystalline tier corners!
    def _tier_corner_pt(s, cx, cy, corner_idx, z, scale_out=1.035):
        verts = _tri_prism_verts(s * scale_out, cx, cy, rot_deg=-22.0, chamfer=0.12)
        vi = corner_idx * 2
        return ((verts[vi][0] + verts[vi + 1][0]) * 0.5, (verts[vi][1] + verts[vi + 1][1]) * 0.5, z)

    for c_idx, cname, lmat in ((0, "ZF_Amethyst_Spine", M["cbd_led_magenta"]), (1, "ZF_Cyan_Spine", M["cbd_led_cyan"])):
        for t_idx, (_, z0, z1, s0, s1, cx, cy, _) in enumerate(tiers):
            p0 = _tier_corner_pt(s0, cx, cy, c_idx, z0 + 0.02)
            p1 = _tier_corner_pt(s1, cx, cy, c_idx, z1 - 0.01)
            tube_curve(f"{cname}_{t_idx}", [p0, p1], 0.022 if c_idx == 0 else 0.018, lmat, parent=zg, bevel_res=3)

    # 4. Sharp Tapered Crystalline Spire Needle (z = 4.90 .. 5.55)!
    sx, sy = -0.18, 0.14
    cyl_obj("ZF_Spire_Collar", (sx, sy, 4.96), 0.14, 0.12, M["bamboo_crown"], vertices=12, radius2=0.09, parent=zg)
    cyl_obj("ZF_Spire_Needle", (sx, sy, 5.26), 0.055, 0.56, M["pa_steel"], vertices=12, radius2=0.008, parent=zg)
    sphere_obj("ZF_Spire_Beacon", (sx, sy, 5.55), 0.032, M["cbd_led_magenta"], subdivisions=2, parent=zg)

    return zg


# ---------------------------------------------------------------------------
# Landmark #2: Confucius Temple & Qinhuai Painted Pavilion (夫子庙·秦淮河画舫阁)
# ---------------------------------------------------------------------------
def build_curved_ming_roof(name, z_base, sx_bot, sy_bot, sx_top, sy_top, height, flare_up, mat_tile, mat_gold, parent):
    """Build a crisp Ming-Qing rectangular/hip-and-gable upturned dark-tile roof with gilded dragon-crest ridges!"""
    n_rings = 5
    bm = bmesh.new()
    rings = []
    # 8-point perimeter around rectangle so eaves curve smoothly up at the 4 corners!
    def rect_ring(hx, hy, zc, fl):
        pts = [
            (-hx, -hy, fl), (0.0, -hy, 0.0), (hx, -hy, fl),
            (hx, 0.0, 0.0),
            (hx, hy, fl), (0.0, hy, 0.0), (-hx, hy, fl),
            (-hx, 0.0, 0.0),
        ]
        return [(x * (1.0 + 0.07 * (1.0 if df > 0 else 0.0)), y * (1.0 + 0.07 * (1.0 if df > 0 else 0.0)), zc + df) for (x, y, df) in pts]

    for ri in range(n_rings + 1):
        u = ri / n_rings
        hx = sx_bot * 0.5 + (sx_top * 0.5 - sx_bot * 0.5) * (u ** 0.78)
        hy = sy_bot * 0.5 + (sy_top * 0.5 - sy_bot * 0.5) * (u ** 0.78)
        zc = z_base + height * (u ** 1.25)
        fl = flare_up * ((1.0 - u) ** 2.0)
        rings.append([bm.verts.new(p) for p in rect_ring(hx, hy, zc, fl)])

    bm.verts.ensure_lookup_table()
    n = 8
    for ri in range(n_rings):
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new([rings[ri][k], rings[ri][k2], rings[ri + 1][k2], rings[ri + 1][k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(name, bm, mat_tile, parent=parent, smooth=False)

    # 4 Gilded Corner Flying-Eave Ridges + Main Top Dragon-Crest Ridge!
    for ci in (0, 2, 4, 6):
        pts = []
        for ri in range(n_rings + 1):
            u = ri / n_rings
            hx = sx_bot * 0.5 + (sx_top * 0.5 - sx_bot * 0.5) * (u ** 0.78)
            hy = sy_bot * 0.5 + (sy_top * 0.5 - sy_bot * 0.5) * (u ** 0.78)
            zc = z_base + height * (u ** 1.25)
            fl = flare_up * ((1.0 - u) ** 2.0)
            p = rect_ring(hx * 1.01, hy * 1.01, zc + 0.016, fl)[ci]
            pts.append(p)
        tube_curve(f"{name}_CornerRidge_{ci}", pts, 0.018, mat_gold, parent=parent, bevel_res=2)
    # Main top ridge beam with upturned gilded chiwen dragon finials at both ends!
    z_ridge = z_base + height + 0.025
    box_obj(f"{name}_MainRidge", (0.0, 0.0, z_ridge), (sx_top + 0.08, 0.075, 0.07), mat_gold, bevel=0.012, parent=parent)
    for sx_s in (-1, 1):
        box_obj(f"{name}_DragonCrest_{sx_s}", (sx_s * (sx_top * 0.5 + 0.04), 0.0, z_ridge + 0.065), (0.065, 0.065, 0.11), mat_gold, bevel=0.014, parent=parent)


def build_confucius_temple_pavilion(root, M):
    """Confucius Temple & Qinhuai Painted Pavilion (夫子庙·秦淮河画舫阁) on Qinhuai stone bridge/water plinth!"""
    # Centered at (0.34, 1.54), depth 1.56 -> y ∈ [0.76, 2.32] strictly <= 2.42 & airy separation from Laomendong!
    cg = make_empty("Landmark_Confucius_Qinhuai", location=(0.34, 1.54, 0.0), parent=root)

    # 1. Carved Qinhuai River Water Basin + Stone Embankment + Arched Stone Bridge Plinth!
    box_obj("QH_Plinth_Frame", (0.0, 0.0, 0.10), (1.64, 1.54, 0.20), M["qinhuai_stone"], bevel=0.016, parent=cg)
    # Shimmering Jade-Teal Qinhuai River channel along front edge (-Y)
    box_obj("QH_River_Water",  (0.0, -0.52, 0.185), (1.56, 0.44, 0.05), M["qinhuai_water"], bevel=0.008, parent=cg)
    # Charming Arched Stone Qinhuai Bridge spanning across the front river channel!
    bridge_pts = [(-0.46, -0.52, 0.22), (-0.22, -0.52, 0.34), (0.0, -0.52, 0.39), (0.22, -0.52, 0.34), (0.46, -0.52, 0.22)]
    tube_curve("QH_Bridge_Deck", bridge_pts, 0.085, M["qinhuai_stone"], parent=cg, bevel_res=3)
    for by in (-0.61, -0.43):
        rail_pts = [(p[0], by, p[2] + 0.095) for p in bridge_pts]
        tube_curve(f"QH_Bridge_Rail_{by:.2f}", rail_pts, 0.016, M["qinhuai_stone"], parent=cg, bevel_res=2)

    # Raised Ming-Qing Ochre-Gold Imperial Wall Terrace behind the river (y = +0.16)
    py_hall = 0.16
    box_obj("CT_Wall_Terrace", (0.0, py_hall, 0.28), (1.52, 1.06, 0.36), M["ming_ochre"], bevel=0.018, parent=cg)
    box_obj("CT_Wall_Coping",  (0.0, py_hall, 0.48), (1.58, 1.12, 0.06), M["ming_tile"], bevel=0.012, parent=cg)
    # Carved stone veranda railings on terrace
    for sx_s in (-1, 1):
        box_obj(f"CT_RailY_{sx_s}", (sx_s * 0.72, py_hall, 0.56), (0.04, 1.00, 0.10), M["qinhuai_stone"], bevel=0.008, parent=cg)
    box_obj("CT_RailF_L", (-0.48, py_hall - 0.50, 0.56), (0.48, 0.04, 0.10), M["qinhuai_stone"], bevel=0.008, parent=cg)
    box_obj("CT_RailF_R", ( 0.48, py_hall - 0.50, 0.56), (0.48, 0.04, 0.10), M["qinhuai_stone"], bevel=0.008, parent=cg)

    # 2. First Story Painted Pavilion: Crimson Pillars + Warm Paper-Lantern Lattice Windows!
    z1 = 0.51
    h1 = 0.68
    box_obj("CT_Hall1_Core", (0.0, py_hall, z1 + h1 / 2.0), (1.16, 0.78, h1), M["ming_crimson"], bevel=0.016, parent=cg)
    # Warm glowing paper-lantern shoji windows on all 4 facades
    for wx in (-0.36, 0.0, 0.36):
        box_obj(f"CT_Win1F_{wx:.2f}", (wx, py_hall - 0.395, z1 + 0.34), (0.26, 0.03, 0.46), M["shop_interior"], bevel=0.006, parent=cg)
        box_obj(f"CT_Win1B_{wx:.2f}", (wx, py_hall + 0.395, z1 + 0.34), (0.26, 0.03, 0.46), M["window_lit_warm"], bevel=0.006, parent=cg)
    for sx_s in (-1, 1):
        box_obj(f"CT_Win1S_{sx_s}", (sx_s * 0.585, py_hall, z1 + 0.34), (0.03, 0.48, 0.44), M["shop_interior"], bevel=0.006, parent=cg)
    # Perimeter crimson colonnade pillars
    for px in (-0.64, -0.22, 0.22, 0.64):
        for py_off in (-0.46, 0.46):
            cyl_obj(f"CT_Col1_{px:.2f}_{py_off:.2f}", (px, py_hall + py_off, z1 + h1 / 2.0), 0.030, h1, M["ming_crimson"], vertices=10, parent=cg)
    # Glowing gold eave strip under lower roof
    box_obj("CT_EaveLED1", (0.0, py_hall, z1 + h1 - 0.02), (1.36, 0.96, 0.036), M["cbd_led_gold"], bevel=0.006, parent=cg)

    # First-Tier Upturned Ming Dark-Tile Roof with Gilded Dragon-Crest Eaves!
    roof1_g = make_empty("CT_Roof1_Anchor", location=(0.0, py_hall, 0.0), parent=cg)
    build_curved_ming_roof("CT_Roof1", z1 + h1 - 0.02, 1.56, 1.18, 1.00, 0.64, 0.36, 0.085, M["ming_tile"], M["ming_gold"], roof1_g)

    # 3. Second Story Upper Painted Pavilion + Double-Tier Sweeping Gilded Roof!
    z2 = z1 + h1 + 0.32
    h2 = 0.56
    box_obj("CT_Hall2_Core", (0.0, py_hall, z2 + h2 / 2.0), (0.90, 0.58, h2), M["ming_crimson"], bevel=0.014, parent=cg)
    for wx in (-0.26, 0.26):
        box_obj(f"CT_Win2F_{wx:.2f}", (wx, py_hall - 0.295, z2 + 0.28), (0.24, 0.03, 0.34), M["window_lit_warm"], bevel=0.006, parent=cg)
        box_obj(f"CT_Win2B_{wx:.2f}", (wx, py_hall + 0.295, z2 + 0.28), (0.24, 0.03, 0.34), M["window_lit_warm"], bevel=0.006, parent=cg)
    for sx_s in (-1, 1):
        box_obj(f"CT_Win2S_{sx_s}", (sx_s * 0.455, py_hall, z2 + 0.28), (0.03, 0.34, 0.34), M["window_lit_warm"], bevel=0.006, parent=cg)
    # Golden honor plaque centered under the upper eaves!
    box_obj("CT_HonorPlaque", (0.0, py_hall - 0.32, z2 + 0.38), (0.34, 0.04, 0.16), M["ming_gold"], bevel=0.008, parent=cg)
    box_obj("CT_EaveLED2", (0.0, py_hall, z2 + h2 - 0.02), (1.00, 0.68, 0.032), M["cbd_led_gold"], bevel=0.006, parent=cg)

    # Upper Tier Sweeping Dark-Tile Roof + Gilded Dragon-Crest Finials (reaches z ≈ 2.68)!
    roof2_g = make_empty("CT_Roof2_Anchor", location=(0.0, py_hall, 0.0), parent=cg)
    build_curved_ming_roof("CT_Roof2", z2 + h2 - 0.02, 1.44, 1.00, 0.66, 0.10, 0.48, 0.11, M["ming_tile"], M["ming_gold"], roof2_g)

    # Twin Qinhuai glowing red lanterns flanking the pavilion front bridge!
    for lx in (-0.54, 0.54):
        cyl_obj(f"CT_BridgePost_{lx:.2f}", (lx, -0.32, 0.42), 0.022, 0.46, M["ming_crimson"], vertices=8, parent=cg)
        sphere_obj(f"CT_BridgeLantern_{lx:.2f}", (lx, -0.32, 0.68), (0.056, 0.056, 0.072), M["lantern_red"], subdivisions=2, parent=cg)

    return cg


# ---------------------------------------------------------------------------
# Hero Street Building: Laomendong Ming-Style Jinling Salted Duck & Tea House
# ---------------------------------------------------------------------------
def build_laomendong_teahouse(root, M):
    lg = make_empty("Hero_Laomendong_Teahouse", location=(-0.40, -0.22, 0.0), parent=root)
    W, D = 2.12, 1.12
    H_g, H_u = 0.78, 0.84

    # 1. Ground Floor: Nanjing Grey-Brick Courtyard Masonry + Crimson Carved Lattice Doors & Warm Tea Counter
    box_obj("LM_Ground_Core", (0.0, 0.08, H_g / 2.0), (W - 0.08, D - 0.18, H_g), M["jinling_brick"], bevel=0.018, parent=lg)
    # Stone plinth base
    box_obj("LM_Stone_Base", (0.0, 0.0, 0.06), (W + 0.04, D + 0.04, 0.12), M["qinhuai_stone"], bevel=0.014, parent=lg)
    # Warm glowing interior shopfront with crimson Ming lattice bars!
    box_obj("LM_Shop_Glow", (0.0, -D / 2.0 + 0.14, 0.40), (W - 0.36, 0.05, 0.54), M["shop_interior"], bevel=0.008, parent=lg)
    for mx in (-0.70, -0.35, 0.0, 0.35, 0.70):
        box_obj(f"LM_LatticeV_{mx:.2f}", (mx, -D / 2.0 + 0.11, 0.40), (0.032, 0.04, 0.56), M["ming_crimson"], bevel=0.005, parent=lg)
    for mz in (0.24, 0.44, 0.62):
        box_obj(f"LM_LatticeH_{mz:.2f}", (0.0, -D / 2.0 + 0.11, mz), (W - 0.36, 0.035, 0.028), M["ming_crimson"], bevel=0.004, parent=lg)

    # Front Crimson Timber Colonnade + Upturned Dark-Tile Porch Eave (strictly y >= -0.98!)
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        cyl_obj(f"LM_Pillar_{idx}", (px, -D / 2.0 + 0.06, H_g / 2.0), 0.048, H_g, M["ming_crimson"], vertices=12, parent=lg)
        cyl_obj(f"LM_DrumBase_{idx}", (px, -D / 2.0 + 0.06, 0.08), 0.072, 0.12, M["qinhuai_stone"], vertices=12, parent=lg)
    box_obj("LM_Porch_Eave", (0.0, -D / 2.0 - 0.12, H_g - 0.04), (W + 0.16, 0.36, 0.065), M["ming_tile"], bevel=0.014, rotation=(math.radians(16), 0, 0), parent=lg)

    # Cozy Jinling Tea & Salted Duck Sidewalk Tables (y = -0.92, clear of curb & Ped_2!)
    for idx, tx in enumerate((-0.62, 0.02)):
        box_obj(f"LM_Table_{idx}", (tx, -D / 2.0 - 0.14, 0.19), (0.20, 0.18, 0.028), M["jinling_wood"], bevel=0.006, parent=lg)
        cyl_obj(f"LM_TableLeg_{idx}", (tx, -D / 2.0 - 0.14, 0.095), 0.020, 0.18, M["jinling_wood"], vertices=10, parent=lg)
        cyl_obj(f"LM_TeaPot_{idx}", (tx, -D / 2.0 - 0.14, 0.228), 0.036, 0.044, M["ming_ochre"], vertices=12, parent=lg)
        for dx in (-0.14, 0.14):
            cyl_obj(f"LM_Stool_{idx}_{dx:.2f}", (tx + dx, -D / 2.0 - 0.14, 0.10), 0.040, 0.11, M["ming_crimson"], vertices=12, parent=lg)

    # 2. Second Floor: Nanjing Grey-Brick & Cream Plaster Banding + Crimson Lattice Windows
    z_u = H_g + H_u / 2.0
    box_obj("LM_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["jinling_brick"], bevel=0.020, parent=lg)
    box_obj("LM_Mid_Band",   (0.0, 0.0, H_g + 0.04), (W + 0.06, D + 0.06, 0.065), M["jinling_plaster"], bevel=0.012, parent=lg)

    # 3 Carved Crimson Lattice Upper Windows
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"LM_UpFrame_{bi}", (bx, -D / 2.0 - 0.015, z_u + 0.02), (0.46, 0.045, 0.48), M["ming_crimson"], bevel=0.008, parent=lg)
        box_obj(f"LM_UpGlow_{bi}",  (bx, -D / 2.0 - 0.028, z_u + 0.02), (0.36, 0.025, 0.38), wmat, bevel=0.005, parent=lg)
        box_obj(f"LM_UpBarV_{bi}",  (bx, -D / 2.0 - 0.036, z_u + 0.02), (0.024, 0.020, 0.38), M["ming_crimson"], bevel=0.004, parent=lg)
        box_obj(f"LM_UpBarH_{bi}",  (bx, -D / 2.0 - 0.036, z_u + 0.02), (0.36, 0.020, 0.024), M["ming_crimson"], bevel=0.004, parent=lg)
        box_obj(f"LM_UpRail_{bi}",  (bx, -D / 2.0 - 0.052, z_u - 0.22), (0.48, 0.06, 0.05), M["jinling_wood"], bevel=0.008, parent=lg)

    # Side-Right Elevation (facing Road B): Crimson lattice upper window + warm ground showcase
    box_obj("LM_SideFrame_U", (W / 2.0 + 0.012, 0.06, z_u + 0.02), (0.045, 0.46, 0.46), M["ming_crimson"], bevel=0.008, parent=lg)
    box_obj("LM_SideGlow_U",  (W / 2.0 + 0.026, 0.06, z_u + 0.02), (0.025, 0.36, 0.36), M["window_lit_warm"], bevel=0.005, parent=lg)
    box_obj("LM_SideBarV_U",  (W / 2.0 + 0.034, 0.06, z_u + 0.02), (0.018, 0.022, 0.36), M["ming_crimson"], bevel=0.004, parent=lg)
    box_obj("LM_SideBarH_U",  (W / 2.0 + 0.034, 0.06, z_u + 0.02), (0.018, 0.36, 0.022), M["ming_crimson"], bevel=0.004, parent=lg)
    box_obj("LM_SideWin_G",   (W / 2.0 - 0.03, 0.12, 0.39), (0.04, 0.44, 0.46), M["shop_interior"], bevel=0.008, parent=lg)

    # 3. Sweeping Ming Dark-Tile Pitched Roof + Barrel-Tile Ribs + Iconic Stepped Horse-Head Firewalls (马头墙)!
    z_r = H_g + H_u
    build_curved_ming_roof("LM_MainRoof", z_r - 0.02, W + 0.24, D + 0.24, W - 0.18, 0.10, 0.44, 0.075, M["ming_tile"], M["ming_gold"], lg)
    for ti in range(-4, 5):
        rx = ti * 0.21
        tube_curve(f"LM_TileRibF_{ti}", [(rx, -(D + 0.20) * 0.5, z_r), (rx, -0.06, z_r + 0.42)], 0.011, M["ming_tile"], parent=lg, bevel_res=2)
        tube_curve(f"LM_TileRibB_{ti}", [(rx,  (D + 0.20) * 0.5, z_r), (rx,  0.06, z_r + 0.42)], 0.011, M["ming_tile"], parent=lg, bevel_res=2)

    # Stepped White-Plaster & Grey-Tile Horse-Head Firewalls (马头墙) at X = ±W/2!
    for sx_s in (-1, 1):
        gx = sx_s * (W / 2.0 + 0.01)
        # Step 1 (Outer low wings)
        box_obj(f"LM_Matou_Low_{sx_s}", (gx, 0.0, z_r + 0.10), (0.11, D + 0.14, 0.22), M["jinling_plaster"], bevel=0.012, parent=lg)
        box_obj(f"LM_Matou_CapL_{sx_s}", (gx, 0.0, z_r + 0.22), (0.15, D + 0.18, 0.045), M["ming_tile"], bevel=0.008, parent=lg)
        # Step 2 (Mid step)
        box_obj(f"LM_Matou_Mid_{sx_s}", (gx, 0.0, z_r + 0.28), (0.11, D * 0.68, 0.20), M["jinling_plaster"], bevel=0.012, parent=lg)
        box_obj(f"LM_Matou_CapM_{sx_s}", (gx, 0.0, z_r + 0.39), (0.15, D * 0.72, 0.045), M["ming_tile"], bevel=0.008, parent=lg)
        # Step 3 (Central peak)
        box_obj(f"LM_Matou_Top_{sx_s}", (gx, 0.0, z_r + 0.46), (0.11, D * 0.32, 0.18), M["jinling_plaster"], bevel=0.012, parent=lg)
        box_obj(f"LM_Matou_CapT_{sx_s}", (gx, 0.0, z_r + 0.56), (0.15, D * 0.36, 0.048), M["ming_tile"], bevel=0.008, parent=lg)

    # 4. Crisp Native Chinese Signs via sign_box!
    # Main Fascia: 金陵夫子庙
    sign_box("Sign_NJ_Main", (0.0, -D / 2.0 - 0.16, H_g + 0.06), (1.28, 0.07, 0.36), M["nj_main_sign"], M["ming_gold"], face_axis="y", parent=lg)
    # Left Vertical Sign: 老门东
    sign_box("Sign_NJ_Vert", (-W / 2.0 - 0.20, -D / 2.0 + 0.02, H_g + 0.42), (0.28, 0.08, 0.72), M["nj_vert_sign"], M["ming_crimson"], face_axis="y", parent=lg)
    for bz in (H_g + 0.22, H_g + 0.62):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.02, bz), (0.16, 0.036, 0.036), M["jinling_wood"], bevel=0.005, parent=lg)
    # Side Plaque facing Road B: 鸭血粉
    sign_box("Sign_NJ_Side", (W / 2.0 + 0.06, 0.12, H_g + 0.03), (0.07, 0.66, 0.26), M["nj_side_sign"], M["ming_gold"], face_axis="x", parent=lg)

    # 5. Rich 360° Back Elevation (Ming Courtyard Door, Windows, AC Units & 秦淮河 Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"LM_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.01, z_u + 0.04), (0.30, 0.036, 0.34), M["window_lit_soft"], bevel=0.008, parent=lg)
        box_obj(f"LM_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.03, z_u - 0.14), (0.36, 0.06, 0.036), M["qinhuai_stone"], bevel=0.006, parent=lg)
    box_obj("LM_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.38, 0.04, 0.62), M["ming_crimson"], bevel=0.008, parent=lg)
    sign_box("Sign_NJ_Back", (0.0, D / 2.0 + 0.06, 0.78), (0.64, 0.065, 0.25), M["nj_back_sign"], M["ming_gold"], face_axis="y", parent=lg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"LM_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=lg)
        cyl_obj(f"LM_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=lg)

    # 6. 4 Swaying Red Lanterns (Anim_Lantern_0..3) tucked cleanly under porch eave (y = -0.20 - 0.80 = -1.00)
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lan = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.22, H_g - 0.10), parent=lg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lan)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lan)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.035, 0.020, M["ming_gold"], vertices=10, parent=lan)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.031, 0.020, M["ming_gold"], vertices=10, parent=lan)

    return lg


# ---------------------------------------------------------------------------
# Nanjing Street DNA: Ming-Eave Shelter (LEFT), NJ Metro Totem & French Plane Trees
# ---------------------------------------------------------------------------
def build_nanjing_street_features(root, M):
    fg = make_empty("Nanjing_Street_Features", parent=root)

    # 1. Ming-Eave Dark-Tile & Crimson-Pillar Bus Shelter on LEFT sidewalk (-2.26, -3.34)
    shg = make_empty("Ming_Bus_Shelter", location=(-2.26, -3.34, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["qinhuai_stone"], bevel=0.01, parent=shg)
    for px in (-0.58, 0.58):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["ming_crimson"], vertices=12, parent=shg)
    # Pitched Ming dark-tile canopy + gilded ridge
    box_obj("Shelter_RoofF", (0.0,  0.10, 0.90), (1.46, 0.36, 0.055), M["ming_tile"], bevel=0.016, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.14, 0.90), (1.46, 0.36, 0.055), M["ming_tile"], bevel=0.016, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.02, 0.97), (1.50, 0.08, 0.065), M["ming_gold"], bevel=0.014, parent=shg)
    # Glowing Nanjing Metro Transit Map
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.06, 0.065, 0.62), M["ming_crimson"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.94, 0.014, 0.50), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.94, 0.014, 0.50), M["transit_map"], bevel=0.004, parent=shg)
    # Carved wooden bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.88, 0.18, 0.036), M["jinling_wood"], bevel=0.008, parent=shg)
    for lx in (-0.34, 0.34):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["ming_crimson"], bevel=0.005, parent=shg)

    # 2. Nanjing Metro Crimson Plum-Blossom 'NJ' Totem on main plaza
    mg = make_empty("Nanjing_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["ming_crimson"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["ming_gold"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["jinling_plaster"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["metro_plum"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Zhongshan Boulevard French Plane Trees (南京法国梧桐 — dappled bark + lush jade-gold canopies!)
    plane_mats = [M["plane_jade"], M["plane_sun"], M["plane_gold"]]
    build_tree_generic("Tree_Plane_MainPlaza",  (-3.16, -0.28, 0.0), 1.04, M["plane_bark"], plane_mats, M, fg, seed=51, style="round")
    build_tree_generic("Tree_Plane_RightSide",  ( 3.46,  1.28, 0.0), 0.96, M["plane_bark"], plane_mats, M, fg, seed=52, style="round")
    build_tree_generic("Tree_Plane_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["plane_bark"], plane_mats, M, fg, seed=53, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_nanjing_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_nanjing_textures()
    M = create_nanjing_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=3201, bush_accent_mat=M["plum_red"])
    build_zifeng_tower(root, M)
    build_confucius_temple_pavilion(root, M)
    build_laomendong_teahouse(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["metro_plum"],
        portal_accent_mat=M["metro_plum"],
        flower_mats=[M["plum_red"], M["plum_pink"], M["plum_white"]],
        seed=3203,
    )
    build_nanjing_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["ming_crimson"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Nanjing Emerald-Teal & Cream Taxi + Indigo-Cream Jinling Shuttle Van
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_teal"], M["taxi_cream"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["bus_indigo"], M["taxi_cream"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.05, 1.95, 5.80), loc2=(1.60, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="nanjing",
        opts=opts,
        sky_top="#7db0e4",
        sky_mid="#d4e4f4",
        sky_bot="#f4ece2",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_nanjing_diorama()
