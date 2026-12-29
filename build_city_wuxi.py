"""Wuxi (无锡) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Wuxi IFS Supertall (无锡国金中心) — crisp multi-setback crystalline glass skyscraper
                (z = 0..5.25) with glowing silver vertical fins, diagonal sky-terrace setbacks,
                warm lit office bands & emerald-cyan crystalline crown
  - Back-Right: Nanchan Temple Miaoguang Octagonal Pagoda & Grand Canal Arch Bridge (南禅寺妙光塔·清名桥)
                — graceful 5-tier white-plaster & dark-grey upturned-eave octagonal Jiangnan pagoda
                with golden steeple beside a miniature granite humpback canal arch & emerald water strip
  - Front-Ctr:  Qingming Bridge Canal Xiaolongbao & Ribs House (清名桥无锡小笼馆) — Jiangnan white-wall
                ink-tile shopfront with horse-head gable walls, carved dark-wood portico, bamboo steamer
                baskets on sidewalk tables, 4 swaying lanterns & crisp CoreText signs
                (无锡小笼 / 清名桥 / 太湖畔 / 鼋头渚)
  - Elevated:   Wuxi Metro white + vibrant cherry-pink/crimson stripe train + pink cherry viaduct planters
  - Street:     Wuxi Turquoise-Blue & Cream Taxi + sakura-white shuttle, red 'WX' Metro totem, Jiangnan
                ink-tile bus shelter on LEFT sidewalk (-2.38, -3.26), Yuantouzhu blooming pink sakura
                trees + emerald Jiangnan weeping willow, warm Jiangnan silt earth base

Outputs:
  models/wuxi.blend, models/wuxi.glb, models/wuxi_preview.png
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
    rounded_rect_points,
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


def generate_wuxi_textures():
    textures = generate_common_textures(seed=5100, sidewalk_tint=(0.81, 0.81, 0.80))

    textures["wx_main_sign"] = make_cjk_sign_image(
        "Tex_WX_Main_Sign",
        "无锡小笼",
        bg_hex="#5e1b18",
        fg_hex="#ffe588",
        border_hex="#dba944",
        width=576,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["wx_vert_sign"] = make_cjk_sign_image(
        "Tex_WX_Vert_Sign",
        "清名桥",
        bg_hex="#1d2f45",
        fg_hex="#f7f2e6",
        border_hex="#e68ca8",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    textures["wx_side_sign"] = make_cjk_sign_image(
        "Tex_WX_Side_Sign",
        "太湖畔",
        bg_hex="#691c34",
        fg_hex="#ffecf2",
        border_hex="#f0a8c2",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["wx_back_sign"] = make_cjk_sign_image(
        "Tex_WX_Back_Sign",
        "鼋头渚",
        bg_hex="#144a4d",
        fg_hex="#ffebf0",
        border_hex="#f29cb8",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_WX_Metro_Logo",
        "WX",
        bg_hex="#cc1c34",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_wuxi_materials(textures, night_mode=False):
    M = create_base_materials(
        textures,
        soil_mid_hex="#ba8b5e",
        soil_dark_hex="#5e4c41",
        night_mode=night_mode,
    )
    em_sign = 2.6 if night_mode else 0.18

    M.update({
        # Jiangnan White-Wall Ink-Tile & Taihu Canal
        "jn_white": make_mat("Mat_WX_JN_White", hex_col("#f4f1ea"), roughness=0.62),
        "jn_tile": make_mat("Mat_WX_JN_InkTile", hex_col("#363d47"), roughness=0.50),
        "jn_timber": make_mat("Mat_WX_JN_Timber", hex_col("#4d2b1d"), roughness=0.54),
        "jn_stone": make_mat("Mat_WX_Canal_Stone", hex_col("#c8c6c0"), roughness=0.74),
        "canal_water": make_mat("Mat_WX_Canal_Water", hex_col("#1b8778"), roughness=0.10, specular=0.86, coat=0.76),
        "pagoda_gold": make_mat("Mat_WX_Pagoda_Gold", hex_col("#eab944"), roughness=0.26, metallic=0.68),
        "steamer_bamboo": make_mat("Mat_WX_Steamer_Bamboo", hex_col("#deb878"), roughness=0.66),

        # Signs (WebGL contract names!)
        "wx_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#5e1b18"), roughness=0.26, emission_strength=em_sign, image=textures["wx_main_sign"], image_emission=True),
        "wx_vert_sign": make_mat("Mat_PA_Sign", hex_col("#1d2f45"), roughness=0.26, emission_strength=em_sign, image=textures["wx_vert_sign"], image_emission=True),
        "wx_side_sign": make_mat("Mat_Neon_Pink", hex_col("#691c34"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["wx_side_sign"], image_emission=True),
        "wx_back_sign": make_mat("Mat_Neon_Cyan", hex_col("#144a4d"), roughness=0.24, emission_strength=em_sign * 1.1, image=textures["wx_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#cc1c34"), roughness=0.22, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Vehicles
        "metro_cherry": make_mat("Mat_WX_Metro_Cherry", hex_col("#d92658"), roughness=0.24, metallic=0.20, coat=0.52),
        "taxi_turq": make_mat("Mat_WX_Taxi_Turq", hex_col("#1a96ad"), roughness=0.24, coat=0.56),
        "taxi_cream": make_mat("Mat_WX_Taxi_Cream", hex_col("#f2ebd8"), roughness=0.28, coat=0.46),
        "shuttle_sakura": make_mat("Mat_WX_Shuttle_Sakura", hex_col("#e05c88"), roughness=0.26, coat=0.48),

        # Yuantouzhu Sakura Cherry Blossoms & Emerald Willow
        "sakura_pink": make_mat("Mat_WX_Sakura_Pink", hex_col("#f58ab0"), roughness=0.52),
        "sakura_blush": make_mat("Mat_WX_Sakura_Blush", hex_col("#fbb8cf"), roughness=0.50),
        "sakura_white": make_mat("Mat_WX_Sakura_White", hex_col("#fff0f5"), roughness=0.48),
        "sakura_deep": make_mat("Mat_WX_Sakura_Deep", hex_col("#e65c8a"), roughness=0.48),
        "willow_green": make_mat("Mat_WX_Willow_Green", hex_col("#3a9650"), roughness=0.62),
        "willow_light": make_mat("Mat_WX_Willow_Light", hex_col("#66bf60"), roughness=0.60),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Wuxi IFS Supertall (无锡国金中心)
# ---------------------------------------------------------------------------
def _chamfer_rect(w, d, c):
    hw, hd = w * 0.5, d * 0.5
    return [
        (-hw + c, -hd), ( hw - c, -hd),
        ( hw, -hd + c), ( hw,  hd - c),
        ( hw - c,  hd), (-hw + c,  hd),
        (-hw,  hd - c), (-hw, -hd + c),
    ]


def build_wuxi_ifs(root, M):
    ig = make_empty("Landmark_Wuxi_IFS", location=(-2.36, 1.24, 0.0), parent=root)

    # 1. Crystalline Taihu-Plaza Podium (y_max <= 2.18, clear of viaduct)
    box_obj("WX_Podium_Plinth", (0.0, 0.0, 0.07), (1.84, 1.78, 0.14), M["jn_stone"], bevel=0.022, parent=ig)
    box_obj("WX_Podium_Glass",  (0.0, 0.0, 0.30), (1.58, 1.48, 0.36), M["podium_glass"], bevel=0.020, parent=ig)
    box_obj("WX_Podium_Cap",    (0.0, 0.0, 0.50), (1.64, 1.54, 0.06), M["pa_steel"], bevel=0.014, parent=ig)
    box_obj("WX_Podium_LED",    (0.0, 0.0, 0.535), (1.66, 1.56, 0.022), M["cbd_led_cyan"], bevel=0.004, parent=ig)

    # 2. Multi-Setback Crystalline Glass Supertall Shaft (z = 0.48..5.10)
    # 4 ascending architectural setback tiers with diagonal sky-terrace ledges!
    tiers = [
        # (z0, z1, w, d, chamfer, dx, dy)
        (0.48, 2.24, 1.24, 1.16, 0.14,  0.00,  0.00),
        (2.20, 3.42, 1.06, 1.00, 0.13, -0.05,  0.05),
        (3.38, 4.38, 0.88, 0.84, 0.11, -0.09,  0.08),
        (4.34, 5.08, 0.70, 0.68, 0.10, -0.12,  0.10),
    ]
    rng = random.Random(510)
    for ti, (z0, z1, w, d, ch, dx, dy) in enumerate(tiers):
        pts = [(x + dx, y + dy) for (x, y) in _chamfer_rect(w, d, ch)]
        extruded_rounded_poly(f"WX_IFS_Tier_{ti}", pts, z0, z1, M["pa_glass"], parent=ig, bevel=0.016, bevel_segments=2)

        # Sky-terrace setback frame + emerald-cyan/gold LED edge collar
        c_pts = [(x + dx, y + dy) for (x, y) in _chamfer_rect(w + 0.06, d + 0.06, ch + 0.01)]
        extruded_rounded_poly(f"WX_IFS_Ledge_{ti}", c_pts, z1 - 0.05, z1 + 0.02, M["pa_steel"], parent=ig, bevel=0.008, bevel_segments=2)
        led_pts = [(p[0], p[1], z1 + 0.032) for p in c_pts] + [(c_pts[0][0], c_pts[0][1], z1 + 0.032)]
        tube_curve(f"WX_IFS_LED_{ti}", led_pts, 0.018, M["cbd_led_cyan"] if ti % 2 == 0 else M["cbd_led_gold"], parent=ig, bevel_res=3)

        # Glowing silver vertical fins along all 4 main faces + 4 chamfered corners!
        hw, hd = w * 0.5, d * 0.5
        for fx_f in (-0.30, 0.0, 0.30):
            for sy in (-1.0, 1.0):
                tube_curve(f"WX_FinY_{ti}_{fx_f:.2f}_{sy:.0f}", [(dx + fx_f * w, dy + sy * (hd + 0.012), z0), (dx + fx_f * w, dy + sy * (hd + 0.012), z1 + 0.04)], 0.016, M["pa_steel"], parent=ig, bevel_res=2)
        for fy_f in (-0.30, 0.0, 0.30):
            for sx in (-1.0, 1.0):
                tube_curve(f"WX_FinX_{ti}_{fy_f:.2f}_{sx:.0f}", [(dx + sx * (hw + 0.012), dy + fy_f * d, z0), (dx + sx * (hw + 0.012), dy + fy_f * d, z1 + 0.04)], 0.016, M["pa_steel"], parent=ig, bevel_res=2)

        # Diagonal corner LED accent spines on front & right chamfers
        for ci in (1, 3, 5, 7):
            p_a = pts[ci]
            p_b = pts[(ci + 1) % 8]
            mx, my = (p_a[0] + p_b[0]) * 0.5, (p_a[1] + p_b[1]) * 0.5
            tube_curve(f"WX_CornerLED_{ti}_{ci}", [(mx, my, z0 + 0.04), (mx, my, z1)], 0.015, M["cbd_led_cyan"] if ci in (1, 5) else M["cbd_led_gold"], parent=ig, bevel_res=2)

        # Warm illuminated executive office window bands
        n_rows = 5 if ti == 0 else (4 if ti == 1 else 3)
        for ri in range(n_rows):
            wz = z0 + 0.22 + ri * ((z1 - z0 - 0.34) / max(n_rows - 1, 1))
            for sy in (-1.0, 1.0):
                if rng.random() < 0.72:
                    wmat = M["window_lit_warm"] if (ri + ti) % 2 == 0 else M["window_lit_soft"]
                    box_obj(f"WX_WinY_{ti}_{ri}_{sy:.0f}", (dx, dy + sy * (hd + 0.008), wz), (w * 0.66, 0.020, 0.082), wmat, bevel=0.004, parent=ig)
            for sx in (-1.0, 1.0):
                if rng.random() < 0.72:
                    wmat = M["window_lit_soft"] if (ri + ti) % 2 == 0 else M["window_lit_warm"]
                    box_obj(f"WX_WinX_{ti}_{ri}_{sx:.0f}", (dx + sx * (hw + 0.008), dy, wz), (0.020, d * 0.66, 0.082), wmat, bevel=0.004, parent=ig)

    # 3. Sculpted Diagonal Emerald-Cyan Crystal Crown (z = 5.06..5.48)
    cx, cy = -0.12, 0.10
    crown_pts = [(x + cx, y + cy) for (x, y) in _chamfer_rect(0.58, 0.56, 0.09)]
    extruded_rounded_poly("WX_IFS_Crown", crown_pts, 5.04, 5.34, M["bamboo_crown"], parent=ig, bevel=0.014, bevel_segments=2)
    # Sweeping silver parapet fins rising diagonally to iconic Wuxi IFS peak
    box_obj("WX_Crown_FinL", (cx - 0.24, cy, 5.32), (0.045, 0.56, 0.34), M["pa_steel"], bevel=0.010, parent=ig)
    box_obj("WX_Crown_FinR", (cx + 0.24, cy, 5.26), (0.045, 0.56, 0.22), M["pa_steel"], bevel=0.010, parent=ig)
    cyl_obj("WX_Crown_Spire1", (cx - 0.14, cy + 0.08, 5.54), 0.020, 0.44, M["pa_steel"], vertices=12, radius2=0.006, parent=ig)
    cyl_obj("WX_Crown_Spire2", (cx + 0.10, cy - 0.08, 5.44), 0.016, 0.32, M["pa_steel"], vertices=10, radius2=0.005, parent=ig)
    sphere_obj("WX_Crown_Beacon", (cx - 0.14, cy + 0.08, 5.77), 0.030, M["bamboo_crown"], subdivisions=2, parent=ig)

    return ig


# ---------------------------------------------------------------------------
# Landmark #2: Nanchan Temple Miaoguang Pagoda & Grand Canal Arch Bridge
# ---------------------------------------------------------------------------
def _pagoda_oct_eave(name, cx, cy, z_eave, z_peak, r_eave, r_top, mat, parent, flare=0.055):
    bm = bmesh.new()
    n = 8
    r_mid = r_eave * 0.60 + r_top * 0.40
    z_mid = z_eave * 0.58 + z_peak * 0.42 - 0.028
    v_b, v_m, v_t = [], [], []
    for k in range(n):
        a = (k / n) * 2.0 * math.pi + math.pi / 8.0
        ca, sa = math.cos(a), math.sin(a)
        v_b.append(bm.verts.new((cx + ca * (r_eave + flare), cy + sa * (r_eave + flare), z_eave + 0.032)))
        v_m.append(bm.verts.new((cx + ca * r_mid, cy + sa * r_mid, z_mid)))
        v_t.append(bm.verts.new((cx + ca * r_top, cy + sa * r_top, z_peak)))
    bm.verts.ensure_lookup_table()
    for k in range(n):
        k2 = (k + 1) % n
        bm.faces.new([v_b[k], v_b[k2], v_m[k2], v_m[k]])
        bm.faces.new([v_m[k], v_m[k2], v_t[k2], v_t[k]])
    bm.faces.new(list(reversed(v_b)))
    bm.faces.new(v_t)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_miaoguang_and_canal(root, M):
    # Centered at (0.24, 1.46): footprint depth 1.66 => y_max = 2.29 <= 2.42!
    mg = make_empty("Landmark_Miaoguang_Canal", location=(0.24, 1.46, 0.0), parent=root)

    # 1. Jiangnan Canal Granite Plinth & Gleaming Emerald Water Strip along Front Edge
    box_obj("MG_Plinth_Main",  (0.0,  0.18, 0.11), (1.72, 1.30, 0.22), M["jn_stone"], bevel=0.018, parent=mg)
    box_obj("MG_Canal_RimF",   (0.0, -0.76, 0.08), (1.72, 0.14, 0.16), M["jn_stone"], bevel=0.014, parent=mg)
    box_obj("MG_Canal_Water",  (0.0, -0.58, 0.095), (1.66, 0.44, 0.11), M["canal_water"], bevel=0.008, parent=mg)

    # 2. Charming Miniature Qingming Humpback Stone Arch Bridge (清名桥) spanning the canal!
    bx_c, by_c = 0.34, -0.56
    # Curved bridge deck + side parapets built from smooth arch segments
    n_seg = 10
    for si in range(n_seg):
        f0 = -1.0 + 2.0 * (si / n_seg)
        f1 = -1.0 + 2.0 * ((si + 1) / n_seg)
        fm = (f0 + f1) * 0.5
        z_arch = 0.13 + 0.17 * (1.0 - fm * fm)
        dz_dx = -0.34 * fm / 0.44
        pitch = math.atan(dz_dx)
        px = bx_c + fm * 0.44
        box_obj(f"QM_BridgeDeck_{si}", (px, by_c, z_arch), (0.105, 0.30, 0.055), M["jn_stone"], bevel=0.006, rotation=(0, -pitch, 0), parent=mg)
        for sy in (-0.14, 0.14):
            box_obj(f"QM_BridgeWall_{si}_{sy:.2f}", (px, by_c + sy, z_arch + 0.065), (0.105, 0.036, 0.095), M["jn_stone"], bevel=0.005, rotation=(0, -pitch, 0), parent=mg)
    # Bridge abutments & cute stone bollards
    for sx in (-0.42, 0.42):
        box_obj(f"QM_BridgeAbut_{sx:.2f}", (bx_c + sx, by_c, 0.12), (0.12, 0.32, 0.16), M["jn_stone"], bevel=0.008, parent=mg)

    # 3. Graceful 5-Tier Nanchan Temple Miaoguang Octagonal Pagoda (南禅寺妙光塔)
    px, py = -0.14, 0.22
    cyl_obj("MG_Base_Step", (px, py, 0.28), 0.62, 0.16, M["jn_stone"], vertices=8, rotation=(0, 0, math.pi / 8.0), smooth=False, bevel=0.010, parent=mg)

    z_cur = 0.36
    tier_specs = [
        # (body_r, eave_r, body_h, roof_h)
        (0.46, 0.66, 0.52, 0.24),
        (0.40, 0.58, 0.46, 0.22),
        (0.34, 0.50, 0.42, 0.20),
        (0.28, 0.43, 0.38, 0.18),
        (0.23, 0.38, 0.34, 0.34),
    ]
    for ti, (br, er, bh, rh) in enumerate(tier_specs):
        # Whitewashed Jiangnan plaster octagonal pagoda story
        cyl_obj(f"MG_Body_{ti}", (px, py, z_cur + bh * 0.5), br, bh, M["jn_white"], vertices=8, rotation=(0, 0, math.pi / 8.0), smooth=False, parent=mg)
        # Carved dark-timber corner pilasters & warm glowing pagoda doors/windows on 4 cardinal faces
        for k in range(8):
            a = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
            cyl_obj(f"MG_Pil_{ti}_{k}", (px + math.cos(a) * (br * 1.01), py + math.sin(a) * (br * 1.01), z_cur + bh * 0.5), 0.018, bh, M["jn_timber"], vertices=8, parent=mg)
            if k % 2 == 0:
                af = a + math.pi / 8.0
                box_obj(
                    f"MG_Win_{ti}_{k}",
                    (px + math.cos(af) * (br * 0.94), py + math.sin(af) * (br * 0.94), z_cur + bh * 0.48),
                    (br * 0.34, 0.032, bh * 0.58),
                    M["window_lit_warm"],
                    bevel=0.004,
                    rotation=(0, 0, af + math.pi / 2.0),
                    parent=mg,
                )
        # Upturned ink-grey tiled octagonal roof eave
        top_r = tier_specs[ti + 1][0] * 1.04 if ti < 4 else 0.055
        _pagoda_oct_eave(f"MG_Eave_{ti}", px, py, z_cur + bh - 0.02, z_cur + bh + rh, er, top_r, M["jn_tile"], mg, flare=0.055)
        # Subtle warm golden eave glow ring for magical night reflection
        if ti in (0, 2, 4):
            lpts = [(px + math.cos((k / 8.0) * 2 * math.pi + math.pi / 8.0) * (er * 0.86), py + math.sin((k / 8.0) * 2 * math.pi + math.pi / 8.0) * (er * 0.86), z_cur + bh - 0.03) for k in range(9)]
            tube_curve(f"MG_LED_{ti}", lpts, 0.013, M["cbd_led_gold"], parent=mg, bevel_res=2)
        z_cur += bh + rh * 0.68

    # Gleaming Golden Pagoda Steeple Finial (塔刹)
    z_top = z_cur + 0.10
    cyl_obj("MG_Spire_Base", (px, py, z_top + 0.04), 0.085, 0.08, M["pagoda_gold"], vertices=14, parent=mg)
    for ri in range(3):
        cyl_obj(f"MG_Spire_Ring_{ri}", (px, py, z_top + 0.12 + ri * 0.085), 0.062 - ri * 0.012, 0.032, M["pagoda_gold"], vertices=14, parent=mg)
    cyl_obj("MG_Spire_Needle", (px, py, z_top + 0.28), 0.018, 0.42, M["pagoda_gold"], vertices=12, radius2=0.005, parent=mg)
    sphere_obj("MG_Spire_Jewel", (px, py, z_top + 0.46), 0.036, M["cbd_led_gold"], subdivisions=2, parent=mg)

    # Tiny flowering sakura bonsai accent beside the canal bridge!
    sphere_obj("MG_Canal_Sakura1", (-0.64, -0.32, 0.36), (0.14, 0.13, 0.11), M["sakura_pink"], subdivisions=2, parent=mg)
    sphere_obj("MG_Canal_Sakura2", (-0.54, -0.26, 0.44), (0.11, 0.10, 0.09), M["sakura_blush"], subdivisions=2, parent=mg)
    cyl_obj("MG_Canal_Trunk", (-0.60, -0.30, 0.27), 0.022, 0.18, M["tree_bark"], vertices=8, parent=mg)

    return mg


# ---------------------------------------------------------------------------
# Hero Street Building: Qingming Bridge Canal Xiaolongbao & Ribs House
# ---------------------------------------------------------------------------
def build_wuxi_xiaolongbao_house(root, M):
    wg = make_empty("Hero_Wuxi_Xiaolongbao", location=(-0.34, -0.18, 0.0), parent=root)
    W, D = 2.16, 1.12
    H_g, H_u = 0.78, 0.86

    # 1. Ground Floor: Jiangnan White Plaster + Carved Dark-Rosewood Portico + Warm Glowing Interior
    box_obj("WX_Stone_Plinth", (0.0, 0.0, 0.05), (W + 0.04, D + 0.04, 0.10), M["jn_stone"], bevel=0.012, parent=wg)
    box_obj("WX_Ground_Core",  (0.0, 0.08, H_g / 2.0 + 0.02), (W - 0.10, D - 0.18, H_g - 0.04), M["jn_white"], bevel=0.018, parent=wg)
    box_obj("WX_Shop_Glow",    (0.0, -D / 2.0 + 0.09, 0.42), (W - 0.34, 0.05, 0.56), M["shop_interior"], bevel=0.008, parent=wg)

    # Carved dark-wood portico columns & lattice fretwork header
    for px in (-0.98, -0.34, 0.34, 0.98):
        cyl_obj(f"WX_ColG_{px:.2f}", (px, -D / 2.0 + 0.06, H_g / 2.0 + 0.02), 0.042, H_g - 0.04, M["jn_timber"], vertices=12, parent=wg)
        cyl_obj(f"WX_ColBase_{px:.2f}", (px, -D / 2.0 + 0.06, 0.09), 0.062, 0.08, M["jn_stone"], vertices=12, parent=wg)
    box_obj("WX_Portico_Beam", (0.0, -D / 2.0 + 0.06, H_g - 0.06), (W + 0.04, 0.12, 0.11), M["jn_timber"], bevel=0.012, parent=wg)
    # Ground-floor mini ink-tile canopy eave (strictly inside y_local >= -0.74)
    box_obj("WX_Lower_Eave", (0.0, -D / 2.0 - 0.10, H_g - 0.02), (W + 0.16, 0.28, 0.045), M["jn_tile"], bevel=0.010, rotation=(math.radians(18), 0, 0), parent=wg)

    # Sidewalk Xiaolongbao Dining Tables + Stacked Bamboo Steamer Baskets (cleanly clear of Anim_Pedestrian_2!)
    for idx, tx in enumerate((-0.60, 0.48)):
        box_obj(f"WX_TableTop_{idx}", (tx, -D / 2.0 - 0.11, 0.20), (0.19, 0.18, 0.026), M["jn_timber"], bevel=0.006, parent=wg)
        cyl_obj(f"WX_TableLeg_{idx}", (tx, -D / 2.0 - 0.11, 0.10), 0.020, 0.18, M["jn_timber"], vertices=10, parent=wg)
        # Double-stacked miniature bamboo Xiaolongbao steamers!
        cyl_obj(f"WX_Steamer1_{idx}", (tx - 0.03, -D / 2.0 - 0.11, 0.232), 0.036, 0.036, M["steamer_bamboo"], vertices=14, parent=wg)
        cyl_obj(f"WX_Steamer2_{idx}", (tx - 0.03, -D / 2.0 - 0.11, 0.266), 0.036, 0.032, M["steamer_bamboo"], vertices=14, parent=wg)
        cyl_obj(f"WX_SteamerB_{idx}", (tx + 0.04, -D / 2.0 - 0.10, 0.228), 0.032, 0.028, M["steamer_bamboo"], vertices=14, parent=wg)
        for dx in (-0.12, 0.12):
            cyl_obj(f"WX_Stool_{idx}_{dx:.2f}", (tx + dx, -D / 2.0 - 0.11, 0.10), 0.036, 0.11, M["jn_timber"], vertices=12, parent=wg)

    # 2. Second Floor: Whitewashed Jiangnan Walls + Dark-Wood Lattice Gallery & Warm Windows
    z_u = H_g + H_u / 2.0
    box_obj("WX_Upper_Body", (0.0, 0.0, z_u), (W, D, H_u), M["jn_white"], bevel=0.018, parent=wg)
    box_obj("WX_Upper_Belt", (0.0, 0.0, H_g + 0.02), (W + 0.08, D + 0.08, 0.055), M["jn_timber"], bevel=0.010, parent=wg)
    for bx in (-0.68, 0.0, 0.68):
        box_obj(f"WX_UWinFrame_{bx:.2f}", (bx, -D / 2.0 - 0.012, z_u + 0.04), (0.48, 0.042, 0.50), M["jn_timber"], bevel=0.008, parent=wg)
        box_obj(f"WX_UWinGlow_{bx:.2f}",  (bx, -D / 2.0 - 0.024, z_u + 0.04), (0.38, 0.024, 0.40), M["window_lit_warm"], bevel=0.004, parent=wg)
        # Carved Jiangnan wood lattice crossbars
        box_obj(f"WX_ULatH_{bx:.2f}", (bx, -D / 2.0 - 0.034, z_u + 0.04), (0.38, 0.014, 0.020), M["jn_timber"], bevel=0.002, parent=wg)
        box_obj(f"WX_ULatV_{bx:.2f}", (bx, -D / 2.0 - 0.034, z_u + 0.04), (0.020, 0.014, 0.40), M["jn_timber"], bevel=0.002, parent=wg)
        # Meirenkao timber balustrade sill
        box_obj(f"WX_UBalc_{bx:.2f}", (bx, -D / 2.0 - 0.045, z_u - 0.22), (0.50, 0.065, 0.085), M["jn_timber"], bevel=0.006, parent=wg)

    # Side-Right Wall (facing Road B): Circular Jiangnan Moon Window + Warm Shop Showcase
    cyl_obj("WX_MoonWin_Frame", (W / 2.0 + 0.012, 0.04, z_u + 0.06), 0.22, 0.040, M["jn_timber"], vertices=20, rotation=(0, math.radians(90), 0), parent=wg)
    cyl_obj("WX_MoonWin_Glow",  (W / 2.0 + 0.024, 0.04, z_u + 0.06), 0.17, 0.024, M["window_lit_soft"], vertices=20, rotation=(0, math.radians(90), 0), parent=wg)
    box_obj("WX_SideGlowG", (W / 2.0 - 0.03, 0.08, 0.42), (0.04, 0.44, 0.44), M["shop_interior"], bevel=0.006, parent=wg)

    # 3. Jiangnan Ink-Tile Pitched Roof nestled cleanly INSIDE the Stepped Horse-Head Gable Walls (马头墙)!
    z_r = H_g + H_u + 0.02
    box_obj("WX_Roof_Core",   (0.0, 0.0, z_r + 0.10), (W - 0.12, D - 0.22, 0.20), M["jn_white"], bevel=0.010, parent=wg)
    box_obj("WX_Roof_Eave",   (0.0, 0.0, z_r + 0.01), (W - 0.04, D + 0.22, 0.048), M["jn_tile"], bevel=0.010, parent=wg)
    box_obj("WX_Roof_SlopeF", (0.0, -D * 0.27, z_r + 0.22), (W - 0.04, D * 0.66, 0.065), M["jn_tile"], bevel=0.012, rotation=(math.radians(24), 0, 0), parent=wg)
    box_obj("WX_Roof_SlopeB", (0.0,  D * 0.27, z_r + 0.22), (W - 0.04, D * 0.66, 0.065), M["jn_tile"], bevel=0.012, rotation=(math.radians(-24), 0, 0), parent=wg)
    box_obj("WX_Roof_Ridge",  (0.0, 0.0, z_r + 0.39), (W - 0.02, 0.10, 0.075), M["jn_tile"], bevel=0.012, parent=wg)

    # Stepped White-Wall Horse-Head Gables (马头墙) with Ink-Tile Caps framing Left & Right Ends cleanly!
    for sx in (-1.0, 1.0):
        gx = sx * (W * 0.5 + 0.01)
        for st_i, (sd, sh, sz) in enumerate(((D + 0.08, 0.24, z_r + 0.12), (D * 0.66, 0.38, z_r + 0.24), (D * 0.30, 0.50, z_r + 0.34))):
            box_obj(f"WX_Matou_{sx:.0f}_{st_i}", (gx, 0.0, sz), (0.09, sd, sh), M["jn_white"], bevel=0.008, parent=wg)
            box_obj(f"WX_MatouCap_{sx:.0f}_{st_i}", (gx, 0.0, sz + sh * 0.5 + 0.022), (0.14, sd + 0.06, 0.044), M["jn_tile"], bevel=0.008, parent=wg)

    # 4. Crisp CoreText Signs (sign_box!)
    sign_box("Sign_WX_Main", (0.0, -D / 2.0 - 0.09, H_g + 0.12), (1.32, 0.07, 0.34), M["wx_main_sign"], M["pagoda_gold"], face_axis="y", parent=wg)
    sign_box("Sign_WX_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.02, H_g + 0.42), (0.28, 0.08, 0.70), M["wx_vert_sign"], M["jn_timber"], face_axis="y", parent=wg)
    for bz in (H_g + 0.22, H_g + 0.62):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.02, bz), (0.14, 0.036, 0.036), M["jn_timber"], bevel=0.005, parent=wg)
    sign_box("Sign_WX_Side", (W / 2.0 + 0.06, 0.08, H_g + 0.04), (0.07, 0.70, 0.25), M["wx_side_sign"], M["jn_timber"], face_axis="x", parent=wg)

    # 5. Back Elevation 360° Craft (Windows, Timber Back Door, AC Units & 鼋头渚 Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"WX_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.30, 0.032, 0.36), M["window_lit_soft"], bevel=0.006, parent=wg)
        box_obj(f"WX_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.03, z_u - 0.15), (0.36, 0.055, 0.034), M["jn_timber"], bevel=0.006, parent=wg)
    box_obj("WX_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.38, 0.042, 0.58), M["jn_timber"], bevel=0.008, parent=wg)
    sign_box("Sign_WX_Back", (0.0, D / 2.0 + 0.06, 0.78), (0.72, 0.065, 0.25), M["wx_back_sign"], M["jn_timber"], face_axis="y", parent=wg)
    for idx, ax in enumerate((-0.72, 0.72)):
        box_obj(f"WX_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=wg)
        cyl_obj(f"WX_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=wg)

    # 6. 4 Swaying Jiangnan Silk Lanterns (Anim_Lantern_0..3) strictly inside y >= -0.96
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.16, H_g - 0.08), parent=wg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.064, 0.064, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.034, 0.020, M["pagoda_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.030, 0.020, M["pagoda_gold"], vertices=10, parent=lg)

    return wg


# ---------------------------------------------------------------------------
# Wuxi Street DNA: Jiangnan Shelter (LEFT), 'WX' Totem & Yuantouzhu Sakura Trees
# ---------------------------------------------------------------------------
def build_wuxi_street_features(root, M):
    fg = make_empty("Wuxi_Street_Features", parent=root)

    # 1. Jiangnan Ink-Tile Bus Shelter on LEFT sidewalk (-2.38, -3.26) — clear of Greenbelt, Ped0 & Ped1!
    shg = make_empty("Jiangnan_Bus_Shelter", location=(-2.38, -3.26, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.12, 0.48, 0.04), M["jn_stone"], bevel=0.01, parent=shg)
    for px in (-0.48, 0.48):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.16, 0.44), 0.028, 0.86, M["jn_timber"], vertices=12, parent=shg)
    # Ink-tile Jiangnan double-slope eave roof
    box_obj("Shelter_RoofF", (0.0,  0.09, 0.90), (1.24, 0.34, 0.050), M["jn_tile"], bevel=0.014, rotation=(math.radians(18), 0, 0), parent=shg)
    box_obj("Shelter_RoofB", (0.0, -0.13, 0.90), (1.24, 0.34, 0.050), M["jn_tile"], bevel=0.014, rotation=(math.radians(-18), 0, 0), parent=shg)
    box_obj("Shelter_Ridge", (0.0, -0.02, 0.97), (1.26, 0.072, 0.052), M["jn_white"], bevel=0.012, parent=shg)
    # Transit Map Lightbox
    box_obj("Shelter_BackFrame", (0.0, -0.18, 0.46), (0.94, 0.065, 0.58), M["jn_timber"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.142, 0.47), (0.84, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.218, 0.47), (0.84, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    # Wood bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.80, 0.16, 0.036), M["jn_timber"], bevel=0.008, parent=shg)
    for lx in (-0.28, 0.28):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.13, 0.15), M["jn_stone"], bevel=0.005, parent=shg)

    # 2. Wuxi Metro Red 'WX' Totem
    mg = make_empty("Wuxi_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["metro_cherry"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.34, 0.08, 0.34), M["metro_logo"], M["jn_white"], face_axis="y", parent=mg)

    # 3. Street Vending Kiosk tucked at x=3.56, y=-0.92 facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body", (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["jn_white"], bevel=0.020, parent=vg)
    box_obj("Vend_Band", (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["metro_cherry"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Yuantouzhu Blooming Pink Sakura Trees + Emerald Jiangnan Weeping Willow!
    sakura_mats = [M["sakura_pink"], M["sakura_blush"], M["sakura_deep"]]
    willow_mats = [M["willow_green"], M["willow_light"]]
    build_tree_generic("Tree_WX_Sakura_Left",  (-3.24, -0.18, 0.0), 0.98, M["tree_bark"], sakura_mats, M, fg, bloom_mat=M["sakura_white"], seed=511, style="round")
    build_tree_generic("Tree_WX_Willow_Right", ( 3.46,  1.24, 0.0), 0.94, M["tree_bark"], willow_mats, M, fg, seed=512, style="willow")
    build_tree_generic("Tree_WX_Sakura_Front", ( 3.44, -3.32, 0.0), 0.82, M["tree_bark"], sakura_mats, M, fg, bloom_mat=M["sakura_white"], seed=513, style="round")
    return fg


def build_wuxi_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_wuxi_textures()
    M = create_wuxi_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=5100, bush_accent_mat=M["sakura_pink"])
    build_wuxi_ifs(root, M)
    build_miaoguang_and_canal(root, M)
    build_wuxi_xiaolongbao_house(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["metro_cherry"],
        portal_accent_mat=M["metro_cherry"],
        flower_mats=[M["sakura_pink"], M["sakura_blush"], M["sakura_white"]],
        seed=5101,
    )
    build_wuxi_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["jn_tile"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Vehicles: Wuxi Turquoise-Blue & Cream Taxi + Sakura-White Shuttle
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["taxi_turq"],      M["taxi_cream"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["shuttle_sakura"], M["car_white"],  M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.22, 1.85, 6.18), loc2=(1.60, 2.55, 4.75))

    setup_studio_and_export(
        root,
        city_slug="wuxi",
        opts=opts,
        sky_top="#7eb8eb",
        sky_mid="#d8eaf8",
        sky_bot="#f6eef2",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_wuxi_diorama()
