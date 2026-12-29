"""Luoyang (洛阳) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Mingtang & Tiantang Octagonal Tang Palace Tower (洛阳天堂金顶重檐八角阁) —
                Empress Wu Zetian's majestic Tang-dynasty 5-story octagonal vermilion-and-white-marble
                palace pagoda (z = 0..5.40) crowned by a dazzling gilded bronze cupola roof & golden spire
                (Mat_CBD_LED_Gold, Mat_PA_Glass, Mat_CBD_LED_Magenta, Mat_CBD_LED_Cyan)
  - Back-Right: Yingtian Gate Tang Imperial City Watchtower (应天门盛唐阙楼) —
                unmistakable Tang-dynasty towering ochre-and-vermilion city gate wall with central arched portal,
                twin flanking 'Que' watchtower wings & sweeping dark-slate hipped roofs (z ≈ 3.16, y_max <= 2.24)
  - Front-Ctr:  Luoyi Ancient City Tang-Style Beef Soup & Peony Tea House (洛邑古城牛肉汤与国色牡丹楼) —
                warm Tang-style white-wall crimson-beam 2-story timber corner hall with golden roof finials,
                glowing warm window, outdoor tables (y >= -1.12), crisp signs (洛阳水席/牛肉汤/应天门/神都/洛邑城),
                360° back facade & 4 palace crimson-gold lanterns (Anim_Lantern_0..3)
  - Elevated:   Luoyang Metro peony-pink & crimson stripe elevated train + blazing peony viaduct planters
  - Street:     Crimson '神都' metro totem, Tang-eave crimson-gold shelter on LEFT sidewalk (-2.25, -3.22),
                blazing Peony-Pink & Magenta blooming trees (洛阳国色牡丹), peony-gold & white Luoyang taxi
                (Anim_Car_Taxi), and royal-red Tang cultural shuttle (Anim_Car_KeiVan)

Outputs:
  models/luoyang.blend, models/luoyang.glb, models/luoyang_preview.png
"""

from pathlib import Path
import math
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
# Procedural Textures & Native CoreText Luoyang Tang Signage
# ---------------------------------------------------------------------------
def generate_luoyang_textures():
    textures = generate_common_textures(seed=379, sidewalk_tint=(0.83, 0.80, 0.77))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 洛阳水席
    textures["luo_main_sign"] = make_cjk_sign_image(
        "Tex_LUO_Main_Sign",
        "洛阳水席",
        bg_hex="#821418",
        fg_hex="#ffe27a",
        border_hex="#ebb538",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Vertical Projecting Sign (Mat_PA_Sign): 牛肉汤
    textures["luo_vert_sign"] = make_cjk_sign_image(
        "Tex_LUO_Vert_Sign",
        "牛肉汤",
        bg_hex="#a61c24",
        fg_hex="#fff4d4",
        border_hex="#f0ba42",
        width=184,
        height=460,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Projecting Sign (Mat_Neon_Cyan): 应天门
    textures["luo_cyan_sign"] = make_cjk_sign_image(
        "Tex_LUO_Cyan_Sign",
        "应天门",
        bg_hex="#182246",
        fg_hex="#ffe37a",
        border_hex="#e6a832",
        width=360,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Side Plaque facing Road B (Mat_Neon_Pink): 神都
    textures["luo_side_sign"] = make_cjk_sign_image(
        "Tex_LUO_Side_Sign",
        "神都",
        bg_hex="#b81e62",
        fg_hex="#fff3d4",
        border_hex="#ff8ac2",
        width=320,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 洛邑城
    textures["luo_back_sign"] = make_cjk_sign_image(
        "Tex_LUO_Back_Sign",
        "洛邑城",
        bg_hex="#4e1640",
        fg_hex="#ffe694",
        border_hex="#e86ea6",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Yingtian Gate Imperial Plaque: 应天门
    textures["luo_gate_sign"] = make_cjk_sign_image(
        "Tex_LUO_Gate_Sign",
        "应天门",
        bg_hex="#681214",
        fg_hex="#ffe47a",
        border_hex="#f0bc3c",
        width=320,
        height=140,
        vertical=False,
        font_style="serif",
    )
    # 7. Luoyang Crimson Metro Totem (Mat_Metro_Logo): 神都
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_LUO_Metro",
        "神都",
        bg_hex="#b81a28",
        fg_hex="#ffe8a8",
        border_hex="#f0be46",
    )
    return textures


def create_luoyang_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c4804a", soil_dark_hex="#5c473e", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.18

    # Imperial bronze-gold cupola & sapphire-glass Tang palace glazing (preserve exact contract name!)
    if "pa_glass" in M:
        bpy.data.materials.remove(M["pa_glass"], do_unlink=True)
    M["pa_glass"] = make_mat("Mat_PA_Glass", hex_col("#2a4d78"), roughness=0.14, metallic=0.28, specular=0.80, coat=0.55)

    M.update({
        # Tang Imperial Palace Palette (Tiantang & Yingtian Gate)
        "luo_vermilion": make_mat("Mat_LUO_Vermilion", hex_col("#b82422"), roughness=0.42, specular=0.35, coat=0.28),
        "luo_crimson_dark": make_mat("Mat_LUO_Crimson_Dark", hex_col("#7d171a"), roughness=0.48),
        "luo_marble": make_mat("Mat_LUO_Marble", hex_col("#f2ece0"), roughness=0.52, specular=0.28),
        "luo_ochre_wall": make_mat("Mat_LUO_Ochre_Wall", hex_col("#cc9252"), roughness=0.68, specular=0.18),
        "luo_ochre_dark": make_mat("Mat_LUO_Ochre_Dark", hex_col("#a06c38"), roughness=0.72),
        "luo_slate_roof": make_mat("Mat_LUO_Slate_Roof", hex_col("#343c48"), roughness=0.56, specular=0.32),
        "luo_slate_ridge": make_mat("Mat_LUO_Slate_Ridge", hex_col("#4f5a6b"), roughness=0.50),
        "luo_gilded_bronze": make_mat("Mat_LUO_Gilded_Bronze", hex_col("#e6ad34"), roughness=0.22, metallic=0.84, specular=0.88, coat=0.46),
        "luo_gold_bright": make_mat("Mat_LUO_Gold_Bright", hex_col("#f7cb4c"), roughness=0.20, metallic=0.78, specular=0.86, coat=0.44),
        "luo_wall_white": make_mat("Mat_LUO_Wall_White", hex_col("#f6f0e4"), roughness=0.64),
        "luo_timber": make_mat("Mat_LUO_Timber", hex_col("#6c2a1e"), roughness=0.58),

        # Signage (exact WebGL emissive contract!)
        "luo_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#821418"), roughness=0.24, emission_strength=em_sign, image=textures["luo_main_sign"], image_emission=True),
        "luo_vert_sign": make_mat("Mat_PA_Sign", hex_col("#a61c24"), roughness=0.24, emission_strength=em_sign * 1.05, image=textures["luo_vert_sign"], image_emission=True),
        "luo_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#182246"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["luo_cyan_sign"], image_emission=True),
        "luo_side_sign": make_mat("Mat_Neon_Pink", hex_col("#b81e62"), roughness=0.22, emission_strength=em_sign * 1.10, image=textures["luo_side_sign"], image_emission=True),
        "luo_back_sign": make_mat("Mat_Neon_Purple", hex_col("#4e1640"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["luo_back_sign"], image_emission=True),
        "luo_gate_sign": make_mat("Mat_LUO_Gate_Sign", hex_col("#681214"), roughness=0.24, emission_strength=1.6 if night_mode else 0.16, image=textures["luo_gate_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#b81a28"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Luoyang Peony-Pink Transit & Signature Vehicles
        "luo_peony_stripe": make_mat("Mat_LUO_Peony_Stripe", hex_col("#d9246e"), roughness=0.24, metallic=0.18, coat=0.48),
        "luo_taxi_gold": make_mat("Mat_LUO_Taxi_Gold", hex_col("#ebb434"), roughness=0.22, coat=0.58),
        "luo_shuttle_red": make_mat("Mat_LUO_Shuttle_Red", hex_col("#b82028"), roughness=0.24, coat=0.54),

        # Blazing Luoyang National-Beauty Peony (洛阳国色牡丹) Palette!
        "luo_peony_magenta": make_mat("Mat_LUO_Peony_Magenta", hex_col("#dc2474"), roughness=0.44),
        "luo_peony_pink": make_mat("Mat_LUO_Peony_Pink", hex_col("#f566a6"), roughness=0.44),
        "luo_peony_rose": make_mat("Mat_LUO_Peony_Rose", hex_col("#eb3d88"), roughness=0.46),
        "luo_peony_blush": make_mat("Mat_LUO_Peony_Blush", hex_col("#ff9cc8"), roughness=0.46),
    })
    return M


# ---------------------------------------------------------------------------
# Geometry Helpers: Octagonal Tang Eave Roof & Tang Hipped Roof (庑殿顶)
# ---------------------------------------------------------------------------
def build_octagonal_tang_eave(name, z_bot, r_bot, r_top, height, flare, mat, parent):
    """Build a sculpted sweeping octagonal Tang pagoda eave tier with concave swoop & upturned corners."""
    bm = bmesh.new()
    rings = []
    # 16 vertices per octagonal ring (8 sharp upturned corners + 8 mid-edge points)
    steps = [
        (0.00, 1.00, flare),
        (0.32, 0.80, flare * 0.25),
        (0.70, 0.54, 0.0),
        (1.00, r_top / max(r_bot, 1e-4), 0.0),
    ]
    for fz, fr, lift in steps:
        rad = r_bot * fr
        zb = z_bot + fz * height
        ring = []
        for k in range(16):
            ang = (k / 16.0) * 2.0 * math.pi + math.pi / 8.0
            is_corner = (k % 2 == 0)
            rr = rad if is_corner else rad * math.cos(math.pi / 8.0)
            zz = zb + (lift if is_corner else 0.0)
            ring.append(bm.verts.new((math.cos(ang) * rr, math.sin(ang) * rr, zz)))
        rings.append(ring)

    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(rings[0])))
    for ri in range(len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        for k in range(16):
            kn = (k + 1) % 16
            bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_tang_hipped_roof(name, loc, w_bot, d_bot, ridge_len, height, flare, mat, parent):
    """Build a monumental Tang imperial hipped roof (庑殿顶) with graceful sweeping upturned corner eaves."""
    bm = bmesh.new()
    hw, hd = w_bot * 0.5, d_bot * 0.5
    hr = ridge_len * 0.5
    # Bottom ring (8 pts: 4 upturned corners + 4 mid-edges)
    b_ring = [
        bm.verts.new((-hw, -hd, flare)),
        bm.verts.new(( 0.0, -hd * 0.96, 0.0)),
        bm.verts.new(( hw, -hd, flare)),
        bm.verts.new(( hw * 0.96, 0.0, 0.0)),
        bm.verts.new(( hw,  hd, flare)),
        bm.verts.new(( 0.0,  hd * 0.96, 0.0)),
        bm.verts.new((-hw,  hd, flare)),
        bm.verts.new((-hw * 0.96, 0.0, 0.0)),
    ]
    # Mid concave inflection ring
    mw, md = hw * 0.62, hd * 0.56
    mz = height * 0.44
    m_ring = [
        bm.verts.new((-mw, -md, mz + flare * 0.2)),
        bm.verts.new(( 0.0, -md * 0.97, mz)),
        bm.verts.new(( mw, -md, mz + flare * 0.2)),
        bm.verts.new(( mw * 0.97, 0.0, mz)),
        bm.verts.new(( mw,  md, mz + flare * 0.2)),
        bm.verts.new(( 0.0,  md * 0.97, mz)),
        bm.verts.new((-mw,  md, mz + flare * 0.2)),
        bm.verts.new((-mw * 0.97, 0.0, mz)),
    ]
    # Top narrow ridge deck (8 pts collapsing cleanly to ridge_len x 0.04)
    tw, td = max(hr, 0.04), 0.024
    t_ring = [
        bm.verts.new((-tw, -td, height)),
        bm.verts.new(( 0.0, -td, height)),
        bm.verts.new(( tw, -td, height)),
        bm.verts.new(( tw,  0.0, height)),
        bm.verts.new(( tw,  td, height)),
        bm.verts.new(( 0.0,  td, height)),
        bm.verts.new((-tw,  td, height)),
        bm.verts.new((-tw,  0.0, height)),
    ]
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(b_ring)))
    for r0, r1 in ((b_ring, m_ring), (m_ring, t_ring)):
        for k in range(8):
            kn = (k + 1) % 8
            bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
    bm.faces.new(t_ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, location=loc, parent=parent, smooth=False)


# ---------------------------------------------------------------------------
# Landmark #1: Mingtang & Tiantang Octagonal Tang Palace Tower (z ≈ 5.40)
# ---------------------------------------------------------------------------
def build_tiantang_palace_tower(root, M):
    # Centered at (-2.38, 1.12, 0.0); footprint radius 0.84 -> y_max = 1.96 <= 2.42
    tg = make_empty("Landmark_Tiantang_Tower", location=(-2.38, 1.12, 0.0), parent=root)

    # 1. Grand White-Marble Octagonal Sumeru Imperial Pedestal (z = 0..0.56)
    cyl_obj("TT_Base_Step1", (0.0, 0.0, 0.08), 0.85, 0.16, M["luo_marble"], vertices=8, bevel=0.015, parent=tg)
    cyl_obj("TT_Base_Core",  (0.0, 0.0, 0.32), 0.74, 0.36, M["luo_ochre_wall"], vertices=8, bevel=0.014, parent=tg)
    cyl_obj("TT_Base_Deck",  (0.0, 0.0, 0.52), 0.79, 0.08, M["luo_marble"], vertices=8, bevel=0.014, parent=tg)
    # Ceremonial Tang white-marble steps on hero sides (-Y and +X)
    for si in range(3):
        box_obj(f"TT_StairF_{si}", (0.0, -0.82 + si * 0.06, 0.06 + si * 0.07), (0.38 - si * 0.03, 0.16, 0.07), M["luo_marble"], bevel=0.006, parent=tg)
        box_obj(f"TT_StairR_{si}", (0.82 - si * 0.06, 0.0, 0.06 + si * 0.07), (0.16, 0.38 - si * 0.03, 0.07), M["luo_marble"], bevel=0.006, parent=tg)
    # 8 white-marble balustrade posts on the pedestal rim + recessed glowing Tang-glass base portals
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        px, py = math.cos(ang) * 0.74, math.sin(ang) * 0.74
        box_obj(f"TT_BalPost_{k}", (px, py, 0.62), (0.055, 0.055, 0.14), M["luo_marble"], bevel=0.006, parent=tg)
        if k % 2 == 0:
            ma = ang + math.pi / 8.0
            gx, gy = math.cos(ma) * 0.695, math.sin(ma) * 0.695
            box_obj(f"TT_BasePortal_{k}", (gx, gy, 0.32), (0.04, 0.24, 0.26), M["pa_glass"], bevel=0.005, rotation=(0, 0, ma), parent=tg)

    # 2. Five-Story Octagonal Vermilion & White-Marble Tang Palace Pagoda (z = 0.56..4.18)!
    tiers = [
        # (idx, z_floor, r_core, body_h, r_eave_bot, r_eave_top, eave_h, flare)
        (0, 0.56, 0.58, 0.58, 0.84, 0.56, 0.22, 0.068),
        (1, 1.32, 0.53, 0.54, 0.78, 0.51, 0.21, 0.064),
        (2, 2.04, 0.48, 0.50, 0.72, 0.46, 0.20, 0.060),
        (3, 2.72, 0.43, 0.46, 0.66, 0.41, 0.19, 0.056),
        (4, 3.36, 0.39, 0.46, 0.62, 0.36, 0.20, 0.062),
    ]
    for ti, zf, rc, bh, re_b, re_t, eh, flare in tiers:
        # Imperial vermilion octagonal palace core wall
        cyl_obj(f"TT_Wall_{ti}", (0.0, 0.0, zf + bh * 0.5), rc, bh, M["luo_vermilion"], vertices=8, parent=tg)
        # White-marble gallery floor ring & railing around each upper tier
        if ti > 0:
            cyl_obj(f"TT_Balc_{ti}", (0.0, 0.0, zf + 0.02), rc + 0.09, 0.05, M["luo_marble"], vertices=8, bevel=0.008, parent=tg)
        # 8 bold vermilion columns + white-marble bases + warm glowing Tang palace windows around all 8 sides!
        wmat = M["window_lit_warm"] if ti % 2 == 0 else M["window_lit_soft"]
        for k in range(8):
            ang_c = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
            cx, cy = math.cos(ang_c) * (rc + 0.03), math.sin(ang_c) * (rc + 0.03)
            cyl_obj(f"TT_Col_{ti}_{k}", (cx, cy, zf + bh * 0.5), 0.028 - ti * 0.002, bh, M["luo_vermilion"], vertices=8, parent=tg)
            cyl_obj(f"TT_ColB_{ti}_{k}", (cx, cy, zf + 0.03), 0.036, 0.045, M["luo_marble"], vertices=8, parent=tg)
            # Glowing imperial lattice window on each face midpoint
            ang_f = (k / 8.0) * 2.0 * math.pi
            fx, fy = math.cos(ang_f) * (rc * 0.94), math.sin(ang_f) * (rc * 0.94)
            win_w = rc * 0.44
            box_obj(f"TT_Win_{ti}_{k}", (fx, fy, zf + bh * 0.50), (0.032, win_w, bh * 0.54), wmat, bevel=0.004, rotation=(0, 0, ang_f), parent=tg)

        # Golden Tang dougong bracket cornice + luminous imperial night-light LED trim!
        cyl_obj(f"TT_Dougong_{ti}", (0.0, 0.0, zf + bh - 0.02), rc + 0.075, 0.055, M["luo_gilded_bronze"], vertices=8, parent=tg)
        led_mat = M["cbd_led_gold"] if ti in (0, 2, 4) else (M["cbd_led_magenta"] if ti == 1 else M["cbd_led_cyan"])
        cyl_obj(f"TT_LED_{ti}", (0.0, 0.0, zf + bh + 0.015), rc + 0.095, 0.024, led_mat, vertices=8, parent=tg)

        # Sweeping octagonal dark-slate Tang double-eave roof + golden corner ridge highlights!
        roof_z = zf + bh + 0.01
        build_octagonal_tang_eave(f"TT_Eave_{ti}", roof_z, re_b, re_t, eh, flare, M["luo_slate_roof"], tg)
        for k in range(8):
            ang_c = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
            p0 = (math.cos(ang_c) * re_b * 0.99, math.sin(ang_c) * re_b * 0.99, roof_z + flare + 0.012)
            p1 = (math.cos(ang_c) * re_t * 0.99, math.sin(ang_c) * re_t * 0.99, roof_z + eh + 0.012)
            tube_curve(f"TT_GoldRib_{ti}_{k}", [p0, p1], 0.013, M["luo_gold_bright"], parent=tg, bevel_res=2)

    # 3. Dazzling Gilded Bronze Cupola Roof & Golden Imperial Spire (z = 4.02..5.40)!
    # Illuminated Tang palace skylight drum (Mat_PA_Glass + golden columns) under the cupola
    cyl_obj("TT_Cupola_Drum",  (0.0, 0.0, 4.10), 0.35, 0.22, M["pa_glass"], vertices=8, parent=tg)
    cyl_obj("TT_Cupola_Band",  (0.0, 0.0, 4.21), 0.38, 0.045, M["cbd_led_gold"], vertices=8, parent=tg)

    # Sweeping 3-tier sculpted octagonal GILDED BRONZE CUPOLA DOME (unmistakable Luoyang Tiantang golden crown!)
    build_octagonal_tang_eave("TT_GoldDome_L1", 4.22, 0.56, 0.34, 0.26, 0.055, M["luo_gilded_bronze"], tg)
    cyl_obj("TT_GoldDome_L2", (0.0, 0.0, 4.58), 0.35, 0.22, M["luo_gold_bright"], vertices=8, radius2=0.18, parent=tg)
    cyl_obj("TT_GoldDome_L3", (0.0, 0.0, 4.76), 0.18, 0.14, M["luo_gilded_bronze"], vertices=8, radius2=0.06, parent=tg)
    # 8 gleaming golden cupola spine ribs
    for k in range(8):
        ang_c = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        ca, sa = math.cos(ang_c), math.sin(ang_c)
        tube_curve(
            f"TT_CupolaRib_{k}",
            [(ca * 0.56, sa * 0.56, 4.28), (ca * 0.34, sa * 0.34, 4.49), (ca * 0.18, sa * 0.18, 4.69), (ca * 0.06, sa * 0.06, 4.83)],
            0.016,
            M["cbd_led_gold"],
            parent=tg,
            bevel_res=2,
        )

    # Ornate Golden Tang Lotus Spire (相轮宝顶) reaching z = 5.40!
    sphere_obj("TT_Spire_Lotus", (0.0, 0.0, 4.86), (0.10, 0.10, 0.075), M["luo_gold_bright"], subdivisions=2, parent=tg)
    cyl_obj("TT_Spire_Mast",     (0.0, 0.0, 5.12), 0.028, 0.50, M["cbd_led_gold"], vertices=12, radius2=0.008, parent=tg)
    for ri, (rz, rr) in enumerate(((4.98, 0.075), (5.06, 0.065), (5.14, 0.055), (5.22, 0.044))):
        cyl_obj(f"TT_Spire_Ring_{ri}", (0.0, 0.0, rz), rr, 0.022, M["luo_gold_bright"], vertices=14, parent=tg)
    sphere_obj("TT_Spire_Pearl", (0.0, 0.0, 5.39), 0.042, M["cbd_led_gold"], subdivisions=2, parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Landmark #2: Yingtian Gate Tang Imperial City Watchtower (z ≈ 3.16)
# ---------------------------------------------------------------------------
def build_yingtian_gate(root, M):
    # Centered at (0.26, 1.52, 0.0); footprint 1.56 x 1.38 -> y_max = 2.21 <= 2.45 (clear of viaduct at 2.63!)
    yg = make_empty("Landmark_Yingtian_Gate", location=(0.26, 1.52, 0.0), parent=root)

    # 1. Imperial Stone Forecourt Plinth & Monumental Ochre City Gate Wall (z = 0..1.24)
    box_obj("YT_Court_Base", (0.0, 0.0, 0.055), (1.56, 1.38, 0.11), M["luo_marble"], bevel=0.018, parent=yg)

    # Main Ochre Fortified Rampart Wall (left pier, right pier & upper spandrel framing real recessed archway!)
    wall_d = 0.72
    wall_h = 1.14
    box_obj("YT_Wall_PierL", (-0.36, 0.06, 0.11 + wall_h * 0.5), (0.36, wall_d, wall_h), M["luo_ochre_wall"], bevel=0.016, parent=yg)
    box_obj("YT_Wall_PierR", ( 0.36, 0.06, 0.11 + wall_h * 0.5), (0.36, wall_d, wall_h), M["luo_ochre_wall"], bevel=0.016, parent=yg)
    box_obj("YT_Wall_Top",   ( 0.00, 0.06, 0.94), (0.44, wall_d, 0.62), M["luo_ochre_wall"], bevel=0.014, parent=yg)
    # Recessed palace arched gateway tunnel + warm glowing arch soffit + crimson imperial studded doors!
    box_obj("YT_Arch_Back",  ( 0.00, 0.06, 0.42), (0.38, wall_d - 0.16, 0.62), M["luo_crimson_dark"], bevel=0.008, parent=yg)
    box_obj("YT_Arch_GlowF", ( 0.00, -0.24, 0.41), (0.32, 0.03, 0.56), M["window_lit_warm"], bevel=0.004, parent=yg)
    box_obj("YT_Arch_GlowB", ( 0.00,  0.36, 0.41), (0.32, 0.03, 0.56), M["window_lit_warm"], bevel=0.004, parent=yg)
    # Recessed crimson palace twin doors framing the glowing central portal
    for dx in (-0.11, 0.11):
        box_obj(f"YT_DoorLeaf_{dx:.2f}", (dx, -0.265, 0.34), (0.095, 0.024, 0.42), M["luo_vermilion"], bevel=0.004, parent=yg)
        sphere_obj(f"YT_DoorRing_{dx:.2f}", (dx * 0.65, -0.282, 0.36), 0.014, M["luo_gold_bright"], subdivisions=2, parent=yg)
    # True open semicircular stone arch molding framing front & back of the Tang portal (zero plug!)
    for s_tag, ay in (("F", -0.305), ("B", 0.425)):
        arch_pts = [
            (math.cos(a) * 0.185, ay, 0.52 + math.sin(a) * 0.185)
            for a in [math.pi * k / 10.0 for k in range(11)]
        ]
        tube_curve(f"YT_ArchMold_{s_tag}", arch_pts, 0.028, M["luo_ochre_dark"], parent=yg, bevel_res=3)
        # Side jamb pilasters framing the portal opening cleanly
        for jx in (-0.185, 0.185):
            box_obj(f"YT_ArchJamb_{s_tag}_{jx:.2f}", (jx, ay, 0.32), (0.048, 0.050, 0.42), M["luo_ochre_dark"], bevel=0.006, parent=yg)
    # White-marble stone base skirt & crenellated parapet along wall top
    box_obj("YT_Wall_Skirt", ( 0.00, 0.06, 0.16), (1.14, wall_d + 0.06, 0.10), M["luo_marble"], bevel=0.012, parent=yg)
    box_obj("YT_Wall_Deck",  ( 0.00, 0.06, 1.26), (1.14, wall_d + 0.08, 0.07), M["luo_marble"], bevel=0.012, parent=yg)
    # Decorative Tang vermilion timber belt trim on the ochre wall
    box_obj("YT_Wall_Band",  ( 0.00, 0.06, 0.88), (1.12, wall_d + 0.03, 0.05), M["luo_vermilion"], bevel=0.006, parent=yg)

    # 2. Central Grand Tang Gatehouse Hall (主城楼) + Double-Tier Sweeping Hipped Roof (z = 1.29..3.16)!
    # Lower main hall gallery (vermilion columns + glowing imperial windows)
    box_obj("YT_Hall1_Core", (0.0, 0.06, 1.62), (0.86, 0.52, 0.64), M["luo_vermilion"], bevel=0.012, parent=yg)
    for cx in (-0.42, -0.21, 0.0, 0.21, 0.42):
        cyl_obj(f"YT_H1ColF_{cx:.2f}", (cx, -0.21, 1.62), 0.028, 0.64, M["luo_vermilion"], vertices=10, parent=yg)
        cyl_obj(f"YT_H1ColB_{cx:.2f}", (cx,  0.33, 1.62), 0.028, 0.64, M["luo_vermilion"], vertices=10, parent=yg)
    for wx in (-0.28, 0.0, 0.28):
        box_obj(f"YT_H1WinF_{wx:.2f}", (wx, -0.205, 1.60), (0.16, 0.024, 0.34), M["window_lit_warm"], bevel=0.003, parent=yg)
        box_obj(f"YT_H1WinB_{wx:.2f}", (wx,  0.325, 1.60), (0.16, 0.024, 0.34), M["window_lit_soft"], bevel=0.003, parent=yg)
    box_obj("YT_H1_GoldBeam", (0.0, 0.06, 1.94), (0.94, 0.60, 0.045), M["cbd_led_gold"], bevel=0.006, parent=yg)
    # Lower sweeping dark-slate Tang hipped skirt roof
    build_tang_hipped_roof("YT_Roof_Lower", (0.0, 0.06, 1.95), 1.18, 0.84, 0.72, 0.28, 0.065, M["luo_slate_roof"], yg)

    # Upper imperial hall clerestory + grand Tang hipped roof (庑殿顶) with golden Chiwen finials!
    box_obj("YT_Hall2_Core", (0.0, 0.06, 2.40), (0.68, 0.40, 0.38), M["luo_vermilion"], bevel=0.010, parent=yg)
    for wx in (-0.20, 0.0, 0.20):
        box_obj(f"YT_H2WinF_{wx:.2f}", (wx, -0.145, 2.40), (0.13, 0.024, 0.22), M["window_lit_soft"], bevel=0.003, parent=yg)
        box_obj(f"YT_H2WinB_{wx:.2f}", (wx,  0.265, 2.40), (0.13, 0.024, 0.22), M["window_lit_soft"], bevel=0.003, parent=yg)
    box_obj("YT_H2_GoldBeam", (0.0, 0.06, 2.59), (0.74, 0.46, 0.036), M["cbd_led_gold"], bevel=0.005, parent=yg)
    build_tang_hipped_roof("YT_Roof_Upper", (0.0, 0.06, 2.60), 0.98, 0.68, 0.46, 0.44, 0.075, M["luo_slate_roof"], yg)
    # Main golden roof ridge & twin gleaming Tang imperial Chiwen finials (z ≈ 3.16)!
    box_obj("YT_MainRidge", (0.0, 0.06, 3.05), (0.48, 0.055, 0.055), M["luo_gilded_bronze"], bevel=0.008, parent=yg)
    for rx in (-0.23, 0.23):
        box_obj(f"YT_Chiwen_{rx:.2f}", (rx, 0.06, 3.12), (0.055, 0.070, 0.10), M["luo_gold_bright"], bevel=0.010, parent=yg)
    # Central '应天门' Imperial Golden Plaque mounted proudly above the archway!
    sign_box("Sign_YT_Plaque", (0.0, -0.32, 1.12), (0.36, 0.050, 0.15), M["luo_gate_sign"], M["luo_gold_bright"], face_axis="y", parent=yg)

    # 3. Twin Flanking 'Que' Watchtower Wings (盛唐双向阙楼) stepping forward on left & right!
    for s_sign, sfx in ((-1.0, "L"), (1.0, "R")):
        qx, qy = s_sign * 0.58, -0.26  # Projects forward creating Yingtian Gate's iconic U-shaped courtyard!
        # Connecting ochre rampart wing wall back to the main city gate
        box_obj(f"YT_WingWall_{sfx}", (s_sign * 0.56, -0.06, 0.64), (0.28, 0.46, 1.04), M["luo_ochre_wall"], bevel=0.012, parent=yg)
        # Covered vermilion gallery corridor linking wing watchtower to central hall
        box_obj(f"YT_Gallery_{sfx}",  (s_sign * 0.56, -0.04, 1.34), (0.22, 0.34, 0.34), M["luo_vermilion"], bevel=0.008, parent=yg)
        box_obj(f"YT_GalRoof_{sfx}",  (s_sign * 0.56, -0.04, 1.54), (0.30, 0.38, 0.07), M["luo_slate_roof"], bevel=0.008, parent=yg)

        # Flanking 'Que' Watchtower Masonry Base
        box_obj(f"YT_QueBase_{sfx}",  (qx, qy, 0.68), (0.36, 0.40, 1.14), M["luo_ochre_wall"], bevel=0.014, parent=yg)
        box_obj(f"YT_QueDeck_{sfx}",  (qx, qy, 1.27), (0.42, 0.46, 0.06), M["luo_marble"], bevel=0.010, parent=yg)
        # Watchtower Vermilion Pavilion
        box_obj(f"YT_QuePav_{sfx}",   (qx, qy, 1.58), (0.32, 0.34, 0.56), M["luo_vermilion"], bevel=0.010, parent=yg)
        box_obj(f"YT_QueWinF_{sfx}",  (qx, qy - 0.175, 1.58), (0.16, 0.022, 0.28), M["window_lit_warm"], bevel=0.003, parent=yg)
        box_obj(f"YT_QueWinS_{sfx}",  (qx + s_sign * 0.165, qy, 1.58), (0.022, 0.16, 0.28), M["window_lit_soft"], bevel=0.003, parent=yg)
        box_obj(f"YT_QueGold_{sfx}",  (qx, qy, 1.87), (0.36, 0.38, 0.032), M["cbd_led_gold"], bevel=0.004, parent=yg)
        # Sweeping dark-slate Tang hipped roof on each flanking Que watchtower!
        build_tang_hipped_roof(f"YT_QueRoof_{sfx}", (qx, qy, 1.88), 0.56, 0.58, 0.18, 0.34, 0.060, M["luo_slate_roof"], yg)
        sphere_obj(f"YT_QueTip_{sfx}", (qx, qy, 2.25), 0.034, M["luo_gold_bright"], subdivisions=2, parent=yg)

    # Glass heritage skylight strip tucked on back gallery (ensuring Mat_Bamboo_Glass contract!)
    box_obj("YT_Back_Skylight", (0.0, 0.46, 0.42), (0.52, 0.04, 0.28), M["bamboo_glass"], bevel=0.006, parent=yg)

    return yg


# ---------------------------------------------------------------------------
# Hero Street Building: Luoyi Ancient City Tang Beef Soup & Peony Tea House
# ---------------------------------------------------------------------------
def build_luoyi_peony_house(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # All awnings, outdoor tables & lanterns strictly inside y >= -1.12 & clear of Ped_2 (0.56, -1.06)!
    hg = make_empty("Hero_Luoyi_Peony_House", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.84

    # 1. Ground Floor: Tang White-Plaster Wall & Crimson-Timber Beef Soup & Tea Hall
    box_obj("LUO_Ground_Core", (0.0, 0.10, H_g / 2.0), (W - 0.14, D - 0.24, H_g), M["luo_wall_white"], bevel=0.018, parent=hg)
    # Warm glowing beef-soup kitchen window (Mat_Ramen_Shoji) & peony tea showcase (Mat_Konbini_Glass)
    box_obj("LUO_Soup_WinL", (-0.52, -0.28, 0.40), (0.66, 0.045, 0.54), M["shop_interior"], bevel=0.008, parent=hg)
    box_obj("LUO_Tea_WinR",  ( 0.52, -0.28, 0.40), (0.66, 0.045, 0.54), M["podium_glass"], bevel=0.008, parent=hg)
    box_obj("LUO_Shop_Door", ( 0.00, -0.29, 0.36), (0.30, 0.048, 0.62), M["luo_vermilion"], bevel=0.008, parent=hg)
    box_obj("LUO_Shop_DoorG",( 0.00, -0.308, 0.40), (0.22, 0.025, 0.44), M["shop_interior"], bevel=0.004, parent=hg)

    # 4 Front Bold Crimson Tang Columns on carved white-marble plinths
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        cyl_obj(f"LUO_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), 0.062, H_g, M["luo_vermilion"], vertices=12, parent=hg)
        box_obj(f"LUO_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.06), (0.16, 0.16, 0.12), M["luo_marble"], bevel=0.010, parent=hg)

    # Tang-style dark-slate sloping eave canopy with golden trim beam (outer edge y_world = -0.94 >= -1.12!)
    box_obj("LUO_Eave_Roof", (0.0, -D / 2.0 - 0.09, H_g - 0.08), (W + 0.08, 0.24, 0.048), M["luo_slate_roof"], bevel=0.008, rotation=(math.radians(20), 0, 0), parent=hg)
    box_obj("LUO_Eave_Beam", (0.0, -D / 2.0 + 0.02, H_g - 0.05), (W + 0.06, 0.08, 0.075), M["luo_vermilion"], bevel=0.008, parent=hg)

    # Outdoor Dark-Timber Tang Tables, Stools & Ceramic Beef-Soup Bowls (y_world = -0.90 >= -1.12, clear of Ped_2!)
    for idx, tx in enumerate((-0.64, 0.34)):
        ty = -D / 2.0 - 0.14  # y_world = -0.90
        box_obj(f"LUO_TableTop_{idx}", (tx, ty, 0.195), (0.24, 0.18, 0.026), M["luo_timber"], bevel=0.006, parent=hg)
        for lx in (-0.09, 0.09):
            box_obj(f"LUO_TableLeg_{idx}_{lx:.2f}", (tx + lx, ty, 0.095), (0.026, 0.14, 0.18), M["luo_vermilion"], bevel=0.004, parent=hg)
        # Signature Luoyang Ceramic Beef-Soup Bowls + Peony Tea Pot
        cyl_obj(f"LUO_SoupBowl_{idx}", (tx - 0.042, ty, 0.224), 0.036, 0.030, M["luo_marble"], vertices=12, parent=hg)
        sphere_obj(f"LUO_TeaPot_{idx}", (tx + 0.048, ty + 0.01, 0.228), (0.030, 0.030, 0.026), M["luo_peony_magenta"], subdivisions=2, parent=hg)
        for dx, smat in ((-0.165, M["stool_red"]), (0.165, M["luo_timber"])):
            cyl_obj(f"LUO_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.095), 0.040, 0.11, smat, vertices=12, parent=hg)

    # 2. Upper Floor: Tang White-Wall & Crimson-Beam Timber Pavilion Hall
    z_u = H_g + H_u / 2.0
    box_obj("LUO_Upper_Core", (0.0, 0.04, z_u), (W, D - 0.08, H_u), M["luo_wall_white"], bevel=0.020, parent=hg)
    for px in (-1.00, -0.34, 0.34, 1.00):
        box_obj(f"LUO_UpCol_{px:.2f}", (px, -D / 2.0 + 0.01, z_u), (0.085, 0.085, H_u), M["luo_vermilion"], bevel=0.008, parent=hg)
    box_obj("LUO_UpBeam_Bot", (0.0, -D / 2.0 + 0.01, H_g + 0.04), (W + 0.06, 0.10, 0.075), M["luo_vermilion"], bevel=0.008, parent=hg)
    box_obj("LUO_UpBeam_Top", (0.0, -D / 2.0 + 0.01, H_g + H_u - 0.02), (W + 0.08, 0.10, 0.080), M["luo_vermilion"], bevel=0.008, parent=hg)
    box_obj("LUO_UpGold_Line",(0.0, -D / 2.0 - 0.02, H_g + H_u - 0.02), (W + 0.04, 0.03, 0.032), M["luo_gold_bright"], bevel=0.004, parent=hg)

    # 3 Warm Glowing Tang Lattice Windows + Crimson Balustrades + Peony Window Boxes
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"LUO_UpWinFrame_{bi}", (bx, -D / 2.0 + 0.02, z_u + 0.04), (0.46, 0.040, 0.50), M["luo_vermilion"], bevel=0.006, parent=hg)
        box_obj(f"LUO_UpWinGlass_{bi}", (bx, -D / 2.0 + 0.006, z_u + 0.04), (0.38, 0.022, 0.42), wmat, bevel=0.003, parent=hg)
        box_obj(f"LUO_WinLatV_{bi}", (bx, -D / 2.0 - 0.004, z_u + 0.04), (0.020, 0.014, 0.42), M["luo_vermilion"], bevel=0.002, parent=hg)
        box_obj(f"LUO_WinLatH_{bi}", (bx, -D / 2.0 - 0.004, z_u + 0.06), (0.38, 0.014, 0.020), M["luo_vermilion"], bevel=0.002, parent=hg)
        box_obj(f"LUO_UpRail_{bi}",  (bx, -D / 2.0 - 0.028, H_g + 0.18), (0.50, 0.028, 0.14), M["luo_vermilion"], bevel=0.005, parent=hg)

    # Right Side Elevation (facing Road B): Tang crimson-framed window + showcase
    box_obj("LUO_SideWin_U", (W / 2.0 + 0.008, 0.04, z_u + 0.04), (0.036, 0.44, 0.46), M["luo_vermilion"], bevel=0.006, parent=hg)
    box_obj("LUO_SideGl_U",  (W / 2.0 + 0.018, 0.04, z_u + 0.04), (0.022, 0.34, 0.36), M["window_lit_warm"], bevel=0.003, parent=hg)
    box_obj("LUO_SideWin_G", (W / 2.0 - 0.05, 0.10, 0.40), (0.04, 0.44, 0.46), M["podium_glass"], bevel=0.008, parent=hg)

    # 3. Sweeping Tang Dark-Slate Hipped Roof with Gleaming Golden Roof Ridge & Chiwen Finials!
    z_r = H_g + H_u + 0.02
    build_tang_hipped_roof("LUO_Main_Roof", (0.0, 0.04, z_r), W + 0.30, D + 0.24, W * 0.62, 0.46, 0.075, M["luo_slate_roof"], hg)
    box_obj("LUO_Roof_Ridge", (0.0, 0.04, z_r + 0.47), (W * 0.64, 0.075, 0.070), M["luo_gilded_bronze"], bevel=0.010, parent=hg)
    for rx in (-W * 0.31, W * 0.31):
        box_obj(f"LUO_RoofFinial_{rx:.2f}", (rx, 0.04, z_r + 0.54), (0.072, 0.085, 0.12), M["luo_gold_bright"], bevel=0.012, parent=hg)

    # 4. Crisp Luoyang Tang Chinese Signage via sign_box (zero mirroring!)
    # (a) Main Fascia: 洛阳水席
    sign_box("Sign_LUO_Main", (0.0, -D / 2.0 - 0.062, H_g + 0.05), (1.18, 0.072, 0.34), M["luo_main_sign"], M["luo_gold_bright"], face_axis="y", parent=hg)
    # (b) Left Projecting Vertical Sign: 牛肉汤
    sign_box("Sign_LUO_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.42), (0.26, 0.076, 0.68), M["luo_vert_sign"], M["luo_gold_bright"], face_axis="y", parent=hg)
    for bz in (H_g + 0.22, H_g + 0.62):
        box_obj(f"Sign_LUO_VertBrk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.028, 0.028), M["luo_vermilion"], bevel=0.004, parent=hg)
    # (c) Upper Right Projecting Sign: 应天门
    sign_box("Sign_LUO_Cyan", (W / 2.0 + 0.33, -0.46, H_g + 0.68), (0.54, 0.070, 0.25), M["luo_cyan_sign"], M["luo_gold_bright"], face_axis="y", parent=hg)
    for bz in (H_g + 0.60, H_g + 0.76):
        box_obj(f"Sign_LUO_CyanBrk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.024, 0.024), M["luo_vermilion"], bevel=0.004, parent=hg)
    # (d) Side Plaque facing Road B: 神都
    sign_box("Sign_LUO_Side", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.56, 0.25), M["luo_side_sign"], M["luo_gold_bright"], face_axis="x", parent=hg)

    # 5. Back Elevation 360° Complete Detail (Tang Windows, Courtyard Door, AC Units & 洛邑城 Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"LUO_BackWin_{bx:.2f}",  (bx, D / 2.0 + 0.012, z_u + 0.02), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=hg)
        box_obj(f"LUO_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.16), (0.36, 0.06, 0.036), M["luo_vermilion"], bevel=0.006, parent=hg)
    box_obj("LUO_Back_Door",     (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["luo_vermilion"], bevel=0.008, parent=hg)
    box_obj("LUO_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["luo_marble"], bevel=0.006, parent=hg)
    sign_box("Sign_LUO_Back",    (0.28, D / 2.0 + 0.06, 0.78), (0.64, 0.065, 0.25), M["luo_back_sign"], M["luo_gold_bright"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"LUO_Back_AC_{idx}",    (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=hg)
        cyl_obj(f"LUO_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Palace Crimson-Gold Swaying Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["luo_gold_bright"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.068, 0.068, 0.088), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.025), 0.040, 0.022, M["luo_gold_bright"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.175), 0.036, 0.022, M["luo_gold_bright"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_Tassel_{i}", (0.0, 0.0, -0.215), 0.012, 0.065, M["luo_gold_bright"], vertices=8, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Luoyang Street Features: Left Tang-Eave Shelter, Crimson '神都' Totem & Blazing Peony Trees!
# ---------------------------------------------------------------------------
def build_luoyang_street_features(root, M):
    fg = make_empty("Luoyang_Street_Features", parent=root)

    # 1. Tang-Eave Crimson-Gold Bus Shelter on LEFT sidewalk (-2.25, -3.22)
    #    Clear of Ped_0 (-3.45, -3.52), Ped_1 (-0.92, -3.22), Greenbelt (-1.78..0.50, -3.85..-3.51) & curb (-2.78)!
    shg = make_empty("LUO_Bus_Shelter", location=(-2.25, -3.22, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.20, 0.50, 0.04), M["luo_marble"], bevel=0.01, parent=shg)
    for px in (-0.50, 0.50):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.16, 0.44), 0.034, 0.86, M["luo_vermilion"], vertices=12, parent=shg)
        box_obj(f"Shelter_PostBase_{px:.2f}", (px, -0.16, 0.06), (0.10, 0.10, 0.08), M["luo_marble"], bevel=0.008, parent=shg)
    # Sweeping Tang-eave crimson-gold pitched roof
    box_obj("Shelter_RoofF", (0.0,  0.14, 0.92), (1.32, 0.34, 0.048), M["luo_slate_roof"], bevel=0.010, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.16, 0.92), (1.32, 0.34, 0.048), M["luo_slate_roof"], bevel=0.010, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.01, 0.99), (1.36, 0.072, 0.062), M["luo_gilded_bronze"], bevel=0.010, parent=shg)
    box_obj("Shelter_Beam",  (0.0,  0.00, 0.85), (1.18, 0.12, 0.055), M["luo_vermilion"], bevel=0.008, parent=shg)
    # Illuminated Transit Map Box facing Road A (+Y)
    box_obj("Shelter_BackFrame",   (0.0, -0.18, 0.46), (0.86, 0.062, 0.54), M["luo_vermilion"], bevel=0.012, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.144, 0.47), (0.76, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.216, 0.47), (0.76, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    # Tang crimson-wood bench
    box_obj("Shelter_BenchSeat",   (0.0, 0.05, 0.17), (0.78, 0.16, 0.036), M["luo_timber"], bevel=0.008, parent=shg)
    for lx in (-0.28, 0.28):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.05, 0.09), (0.04, 0.14, 0.15), M["luo_vermilion"], bevel=0.005, parent=shg)

    # 2. Crimson '神都' Metro Totem at (-2.12, -0.94)
    mg = make_empty("LUO_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["luo_crimson_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["luo_gilded_bronze"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["luo_vermilion"], face_axis="y", parent=mg)

    # 3. Beverage Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["luo_marble"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["luo_peony_magenta"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blazing Peony-Pink & Magenta Blooming Trees (洛阳国色牡丹 — unmistakable signature palette!)
    peony_canopy_1 = [M["luo_peony_magenta"], M["luo_peony_pink"], M["luo_peony_rose"]]
    peony_canopy_2 = [M["luo_peony_pink"], M["luo_peony_blush"], M["luo_peony_magenta"]]
    build_tree_generic("Tree_Peony_WestPlaza",  (-3.40, -0.32, 0.0), 0.96, M["tree_bark"], peony_canopy_1, M, fg, bloom_mat=M["luo_peony_blush"],   seed=3791, style="round")
    build_tree_generic("Tree_Peony_RightBack",  ( 3.46,  1.10, 0.0), 0.94, M["tree_bark"], peony_canopy_2, M, fg, bloom_mat=M["luo_peony_magenta"], seed=3792, style="round")
    build_tree_generic("Tree_Peony_RightFront", ( 3.44, -3.32, 0.0), 0.82, M["tree_bark"], peony_canopy_1, M, fg, bloom_mat=M["luo_peony_blush"],   seed=3793, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_luoyang_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_luoyang_textures()
    M = create_luoyang_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=379, bush_accent_mat=M["luo_peony_magenta"])
    build_tiantang_palace_tower(root, M)
    build_yingtian_gate(root, M)
    build_luoyi_peony_house(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["luo_peony_stripe"],
        portal_accent_mat=M["luo_gilded_bronze"],
        flower_mats=[M["luo_peony_magenta"], M["luo_peony_pink"], M["luo_peony_blush"]],
        seed=380,
    )
    build_luoyang_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["luo_vermilion"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Luoyang Signature Vehicles:
    #   - Peony-gold & white Luoyang taxi (Anim_Car_Taxi)
    #   - Royal-red & gold Tang cultural shuttle (Anim_Car_KeiVan)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["luo_taxi_gold"],   M["car_white"],       M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["luo_shuttle_red"], M["luo_gold_bright"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 1.94, 5.95), loc2=(1.65, 2.52, 4.65))

    setup_studio_and_export(
        root,
        city_slug="luoyang",
        opts=opts,
        sky_top="#7db4ea",
        sky_mid="#d4e6f6",
        sky_bot="#f5ece6",
        ortho_scale=13.5,
        target_z=1.80,
    )


if __name__ == "__main__":
    build_luoyang_diorama()
