"""Xiamen (厦门) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Shimao Straits Twin Towers (厦门世茂海峡双子塔) — iconic symmetrical twin curving
                silver-blue billowing sailboat-blade skyscrapers (z = 0..5.45) rising above a curved
                waterfront podium with cyan/magenta/gold LED light-show edges
  - Back-Right: Gulangyu Bagua Mansion (鼓浪屿八卦楼红穹顶) — warm coral-red brick & white classical
                colonnaded octagonal villa topped by an unmistakable ribbed crimson-red octagonal
                cupola dome & golden finial (z = 0..3.26) over a turquoise sea terrace (y_max <= 2.45)
  - Front-Ctr:  Zhongshan Road Minnan Shacha Noodle Arcade (中山路闽南骑楼沙茶面) — pastel peach-pink
                & cream Nanyang-Minnan qilou with arched verandas, turquoise louvered shutters, ornate
                white stucco pediment, cozy noodle tables (y >= -1.12), crisp signage (沙茶面/鼓浪屿/
                中山路/鹭岛/八市), 360° back facade & 4 swaying crimson lanterns
  - Elevated:   Xiamen Metro sea-blue & vibrant orange stripe 3-car train + fiery bougainvillea planters
  - Street:     Orange-blue '鹭岛' metro totem, pastel coastal Nanyang bus shelter on LEFT (-2.25, -3.25),
                blazing Flame-Red Poinciana / Phoenix Trees (凤凰木), sky-blue & yellow Xiamen taxi
                (Anim_Car_Taxi) + pastel-cream coastal mini-shuttle (Anim_Car_KeiVan)

Outputs:
  models/xiamen.blend, models/xiamen.glb, models/xiamen_preview.png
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
# Procedural Textures & Native CoreText Xiamen Signage
# ---------------------------------------------------------------------------
def generate_xiamen_textures():
    textures = generate_common_textures(seed=592, sidewalk_tint=(0.84, 0.82, 0.79))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 沙茶面
    textures["xm_main_sign"] = make_cjk_sign_image(
        "Tex_XM_Main_Sign",
        "沙茶面",
        bg_hex="#9c261e",
        fg_hex="#ffe899",
        border_hex="#f2b844",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 鼓浪屿
    textures["xm_vert_sign"] = make_cjk_sign_image(
        "Tex_XM_Vert_Sign",
        "鼓浪屿",
        bg_hex="#0f5c6e",
        fg_hex="#fff2c2",
        border_hex="#5ce0f0",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Projecting Sign (Mat_Neon_Cyan): 中山路
    textures["xm_cyan_sign"] = make_cjk_sign_image(
        "Tex_XM_Cyan_Sign",
        "中山路",
        bg_hex="#102a52",
        fg_hex="#72f2ff",
        border_hex="#3ed8ff",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): 鹭岛
    textures["xm_side_sign"] = make_cjk_sign_image(
        "Tex_XM_Side_Sign",
        "鹭岛",
        bg_hex="#c83d58",
        fg_hex="#fff4d8",
        border_hex="#ff9cb0",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): 八市
    textures["xm_back_sign"] = make_cjk_sign_image(
        "Tex_XM_Back_Sign",
        "八市",
        bg_hex="#3b2266",
        fg_hex="#ffe89e",
        border_hex="#c482ff",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 6. Xiamen Metro Orange-Blue Totem (Mat_Metro_Logo): 鹭岛
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_XM_Metro",
        "鹭岛",
        bg_hex="#eb6b1e",
        fg_hex="#ffffff",
        border_hex="#1f8cc8",
    )
    return textures


def create_xiamen_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#cc8252", soil_dark_hex="#685248", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.18

    # Sleek silver-sapphire sailboat-blade curtain glass for Shimao Straits Twin Towers
    for k in ("pa_glass", "bamboo_glass", "pa_steel"):
        if k in M and M[k] is not None:
            bpy.data.materials.remove(M[k], do_unlink=True)
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#2f71a0"),
        roughness=0.12,
        metallic=0.30,
        specular=0.84,
        coat=0.60,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#4aa2c8"),
        roughness=0.14,
        metallic=0.25,
        specular=0.82,
        coat=0.55,
    )
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#eef3f8"),
        roughness=0.24,
        metallic=0.62,
        specular=0.72,
    )

    M.update({
        # Waterfront Podium & Turquoise Xiamen Sea
        "xm_podium_stone": make_mat("Mat_XM_Podium_Stone", hex_col("#ebe4d8"), roughness=0.55, specular=0.24),
        "xm_sea_water": make_mat("Mat_XM_Sea_Water", hex_col("#22a8b8"), roughness=0.12, metallic=0.10, specular=0.84, coat=0.68),

        # Gulangyu Bagua Mansion Palette (Coral-Red Brick + Crisp White Stucco + Crimson Ribbed Dome)
        "xm_coral_brick": make_mat("Mat_XM_Coral_Brick", hex_col("#c8523c"), roughness=0.68, specular=0.18),
        "xm_white_stucco": make_mat("Mat_XM_White_Stucco", hex_col("#f7f1e6"), roughness=0.56, specular=0.20),
        "xm_dome_crimson": make_mat("Mat_XM_Dome_Crimson", hex_col("#b82422"), roughness=0.38, metallic=0.16, specular=0.42, coat=0.24),
        "xm_shutter_teal": make_mat("Mat_XM_Shutter_Teal", hex_col("#1f8078"), roughness=0.48, specular=0.22),
        "xm_gold_trim": make_mat("Mat_XM_Gold_Trim", hex_col("#e5b03e"), roughness=0.32, metallic=0.62),

        # Zhongshan Road Pastel Minnan Qilou Palette
        "xm_qilou_peach": make_mat("Mat_XM_Qilou_Peach", hex_col("#f2b49e"), roughness=0.56, specular=0.20),
        "xm_qilou_coral": make_mat("Mat_XM_Qilou_Coral", hex_col("#e27864"), roughness=0.54, specular=0.20),
        "xm_awning_coral": make_mat("Mat_XM_Awning_Coral", hex_col("#de5844"), roughness=0.52),
        "xm_noodle_bowl": make_mat("Mat_XM_Noodle_Bowl", hex_col("#d96a2b"), roughness=0.38),
        "xm_broth_gold": make_mat("Mat_XM_Broth_Gold", hex_col("#eb9a36"), roughness=0.30),

        # Signage (exact WebGL emissive contract names!)
        "xm_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#9c261e"), roughness=0.24, emission_strength=em_sign, image=textures["xm_main_sign"], image_emission=True),
        "xm_vert_sign": make_mat("Mat_PA_Sign", hex_col("#0f5c6e"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["xm_vert_sign"], image_emission=True),
        "xm_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#102a52"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["xm_cyan_sign"], image_emission=True),
        "xm_side_sign": make_mat("Mat_Neon_Pink", hex_col("#c83d58"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["xm_side_sign"], image_emission=True),
        "xm_back_sign": make_mat("Mat_Neon_Purple", hex_col("#3b2266"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["xm_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#eb6b1e"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Xiamen Metro & Signature Vehicles
        "xm_metro_orange": make_mat("Mat_XM_Metro_Orange", hex_col("#f06c1c"), roughness=0.26, metallic=0.18, coat=0.45),
        "xm_metro_blue": make_mat("Mat_XM_Metro_Blue", hex_col("#1b82c4"), roughness=0.24, metallic=0.18, coat=0.48),
        "xm_taxi_sky": make_mat("Mat_XM_Taxi_Sky", hex_col("#2a9ce0"), roughness=0.22, coat=0.58),
        "xm_taxi_yellow": make_mat("Mat_XM_Taxi_Yellow", hex_col("#f5c62c"), roughness=0.24, coat=0.54),
        "xm_van_cream": make_mat("Mat_XM_Van_Cream", hex_col("#f7efd8"), roughness=0.26, coat=0.48),
        "xm_van_teal": make_mat("Mat_XM_Van_Teal", hex_col("#26a8b8"), roughness=0.26, coat=0.50),

        # Blazing Flame-Red Poinciana / Phoenix Tree (凤凰木) & Coastal Bougainvillea
        "flame_red": make_mat("Mat_XM_Flame_Red", hex_col("#e83324"), roughness=0.46),
        "flame_orange": make_mat("Mat_XM_Flame_Orange", hex_col("#f56622"), roughness=0.46),
        "flame_scarlet": make_mat("Mat_XM_Flame_Scarlet", hex_col("#c81e24"), roughness=0.48),
        "fern_green": make_mat("Mat_XM_Fern_Green", hex_col("#2e8540"), roughness=0.62),
        "fern_bright": make_mat("Mat_XM_Fern_Bright", hex_col("#4ea84b"), roughness=0.60),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Shimao Straits Twin Towers (厦门世茂海峡双子塔 — Billowing Sail Blades)
# ---------------------------------------------------------------------------
def build_sail_blade_mesh(name, side_sign, z_base, z_top, mat, parent, n_rings=22):
    """Sculpt one billowing sailboat-blade skyscraper tower in bmesh.

    side_sign = -1 for West (left) tower bowing toward -X; +1 for East (right) tower bowing toward +X.
    """
    bm = bmesh.new()
    rings = []

    def profile_at(t):
        """Return (x_inner, x_outer, half_y) in local tower coords at normalized height t in [0, 1]."""
        # Inner edge facing sister tower stays crisp & gently arched apart for a clean central sky-gap
        x_in = side_sign * (0.11 + 0.05 * (t ** 2.0))
        # Iconic billowing sailboat belly swells generously in lower-mid section, sweeping to a sleek blade apex!
        belly = math.sin(math.pi * (t ** 0.78))
        taper = (1.0 - t) ** 0.68
        w_blade = 0.54 * taper + 0.30 * belly * (1.0 - 0.48 * t) + 0.07
        x_out = x_in + side_sign * w_blade
        # Thickness (Y-depth) tapers smoothly from generous coastal blade base to knife-sharp top
        half_y = 0.30 * ((1.0 - 0.58 * (t ** 1.20)) + 0.08 * math.sin(math.pi * t))
        return x_in, x_out, half_y

    # 10-point sleek lenticular sailboat-blade cross section
    sec_angles = [0.0, 0.22, 0.45, 0.72, 0.90, 1.0, 0.90, 0.72, 0.45, 0.22]
    sec_signs =  [0.0, 1.0,  1.0,  1.0,  0.55, 0.0, -0.55, -1.0, -1.0, -1.0]

    for i in range(n_rings + 1):
        t = i / float(n_rings)
        z = z_base + (z_top - z_base) * t
        x_in, x_out, hy = profile_at(t)
        # Dramatic diagonal sloped sail crown near summit (inner edge reaches full z_top, outer edge slopes down slightly)
        ring_verts = []
        for u, ys in zip(sec_angles, sec_signs):
            px = x_in + (x_out - x_in) * u
            # Lenticular bulge strongest in middle of blade (u ~ 0.45)
            bulge = math.sin(math.pi * u) ** 0.72
            py = ys * hy * bulge
            # Slant the very top rings like twin gleaming ship prows!
            z_local = z - (0.28 * u * (t ** 3.0))
            ring_verts.append(bm.verts.new((px, py, z_local)))
        rings.append(ring_verts)

    bm.verts.ensure_lookup_table()
    m = len(sec_angles)
    for i in range(n_rings):
        r0 = rings[i]
        r1 = rings[i + 1]
        for j in range(m):
            jn = (j + 1) % m
            bm.faces.new([r0[j], r0[jn], r1[jn], r1[j]])

    # Cap bottom & top
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=True), profile_at


def build_shimao_twin_towers(root, M):
    # Centered at (-2.36, 1.18, 0.0), podium footprint <= 1.84 x 1.46 -> y_max = 1.91 <= 2.42, clear of everything!
    sg = make_empty("Landmark_Shimao_Twin_Towers", location=(-2.36, 1.18, 0.0), parent=root)

    # 1. Curved Waterfront Podium & Turquoise Sea Promenade Strip (z = 0.0 .. 0.62)
    box_obj("Shimao_Plinth", (0.0, 0.0, 0.06), (1.84, 1.44, 0.12), M["xm_podium_stone"], bevel=0.025, parent=sg)
    # Seafront turquoise reflective water moat framing the front edge
    box_obj("Shimao_Sea_Strip", (0.0, -0.62, 0.128), (1.68, 0.16, 0.026), M["xm_sea_water"], bevel=0.005, parent=sg)
    # Sculpted curved-front 2-tier coastal mall podium
    box_obj("Shimao_Podium_Core", (0.0, 0.06, 0.34), (1.66, 1.12, 0.46), M["xm_podium_stone"], bevel=0.045, parent=sg)
    # Glowing mall atrium windows wrapping front, right, left, back
    box_obj("Shimao_Mall_GlF", (0.0, -0.505, 0.34), (1.36, 0.032, 0.28), M["podium_glass"], bevel=0.008, parent=sg)
    box_obj("Shimao_Mall_GlB", (0.0,  0.625, 0.34), (1.36, 0.032, 0.28), M["podium_glass"], bevel=0.008, parent=sg)
    box_obj("Shimao_Mall_GlR", ( 0.835, 0.06, 0.34), (0.032, 0.82, 0.28), M["podium_glass"], bevel=0.008, parent=sg)
    box_obj("Shimao_Mall_GlL", (-0.835, 0.06, 0.34), (0.032, 0.82, 0.28), M["podium_glass"], bevel=0.008, parent=sg)
    # Sleek horizontal white wave fins wrapping podium roof
    for rz in (0.48, 0.58):
        box_obj(f"Shimao_WaveFin_{rz:.2f}", (0.0, 0.04, rz), (1.76, 1.20, 0.048), M["pa_steel"], bevel=0.018, parent=sg)

    # 2. Twin Symmetrical Billowing Sailboat-Blade Towers (z = 0.56 .. 5.46)
    #    Oriented at +32° on top of podium so both wide billowing sails face the hero camera side-by-side!
    sails_g = make_empty("Shimao_Twin_Sails_Group", location=(0.0, 0.04, 0.0), parent=sg)
    sails_g.rotation_euler = (0.0, 0.0, math.radians(32.0))
    z_base = 0.56
    tower_specs = [
        ("TowerW", -1.0, -0.02, 0.0, 5.46, math.radians(-4.0)),
        ("TowerE",  1.0,  0.02, 0.0, 5.42, math.radians( 4.0)),
    ]
    rng = random.Random(5921)

    for tag, side_sign, ox, oy, z_top, yaw in tower_specs:
        tg = make_empty(f"Shimao_{tag}", location=(ox, oy, 0.0), parent=sails_g)
        tg.rotation_euler = (0.0, 0.0, yaw)

        _, prof = build_sail_blade_mesh(f"Shimao_{tag}_Glass", side_sign, z_base, z_top, M["pa_glass"], tg, n_rings=22)

        # Sweeping structural silver-white steel sail ribs & glowing LED curtain-wall spines!
        outer_pts = []
        inner_pts = []
        front_spine_pts = []
        back_spine_pts = []
        led_outer_pts = []
        led_inner_pts = []
        for k in range(23):
            t = k / 22.0
            z = z_base + (z_top - z_base) * t
            x_in, x_out, hy = prof(t)
            z_out = z - 0.28 * (t ** 3.0)
            outer_pts.append((x_out + side_sign * 0.014, 0.0, z_out))
            inner_pts.append((x_in - side_sign * 0.014, 0.0, z))
            x_mid = x_in + (x_out - x_in) * 0.45
            z_mid = z - 0.28 * 0.45 * (t ** 3.0)
            front_spine_pts.append((x_mid, -hy - 0.010, z_mid))
            back_spine_pts.append((x_mid,  hy + 0.010, z_mid))
            if k >= 2:
                led_outer_pts.append((x_out + side_sign * 0.026, 0.0, z_out))
                led_inner_pts.append((x_in - side_sign * 0.026, 0.0, z))

        tube_curve(f"Shimao_{tag}_OuterRib", outer_pts, 0.024, M["pa_steel"], parent=tg, bevel_res=3)
        tube_curve(f"Shimao_{tag}_InnerRib", inner_pts, 0.022, M["pa_steel"], parent=tg, bevel_res=3)
        tube_curve(f"Shimao_{tag}_FrontSpine", front_spine_pts, 0.016, M["pa_steel"], parent=tg, bevel_res=2)
        tube_curve(f"Shimao_{tag}_BackSpine", back_spine_pts, 0.016, M["pa_steel"], parent=tg, bevel_res=2)

        # Signature Xiamen Straits LED light-show edge strips!
        led_mat_out = M["cbd_led_cyan"] if side_sign < 0 else M["cbd_led_magenta"]
        led_mat_in = M["cbd_led_magenta"] if side_sign < 0 else M["cbd_led_cyan"]
        tube_curve(f"Shimao_{tag}_LED_Outer", led_outer_pts, 0.015, led_mat_out, parent=tg, bevel_res=2)
        tube_curve(f"Shimao_{tag}_LED_Inner", led_inner_pts, 0.014, led_mat_in, parent=tg, bevel_res=2)

        # Horizontal curved silver floor-ring louvers + glowing sky-deck & office window bands!
        for fi in range(1, 13):
            t = fi / 13.0
            z = z_base + (z_top - z_base) * t
            x_in, x_out, hy = prof(t)
            ring_pts = []
            for a_i in range(13):
                ang = (a_i / 12.0) * 2.0 * math.pi
                u = 0.5 * (1.0 - math.cos(ang))
                px = x_in + (x_out - x_in) * u
                bulge = math.sin(math.pi * u) ** 0.72
                py = math.sin(ang) * (hy + 0.014) * bulge
                z_l = z - 0.28 * u * (t ** 3.0)
                ring_pts.append((px, py, z_l))
            # Make level 10 the gleaming golden/cyan Cloud Observatory Sky-Deck band!
            if fi == 10:
                tube_curve(f"Shimao_{tag}_SkyDeck_{fi}", ring_pts, 0.022, M["bamboo_crown"], parent=tg, bevel_res=2)
            elif fi in (4, 8):
                tube_curve(f"Shimao_{tag}_LEDBand_{fi}", ring_pts, 0.016, M["cbd_led_gold"], parent=tg, bevel_res=2)
            else:
                tube_curve(f"Shimao_{tag}_Ring_{fi}", ring_pts, 0.012, M["pa_steel"], parent=tg, bevel_res=2)

            # Illuminated warm office window dashes on front & back curved glass faces
            if 1 <= fi <= 11:
                x_mid = x_in + (x_out - x_in) * 0.44
                w_span = abs(x_out - x_in) * 0.44
                z_win = z - 0.28 * 0.44 * (t ** 3.0) - 0.14
                for face_s, ftag in ((-1.0, "F"), (1.0, "B")):
                    if rng.random() < 0.72:
                        wmat = M["window_lit_warm"] if (fi % 2 == 0) else M["window_lit_soft"]
                        box_obj(
                            f"Shimao_{tag}_Win_{ftag}_{fi}",
                            (x_mid, face_s * (hy * 0.94), z_win),
                            (max(w_span, 0.10), 0.022, 0.072),
                            wmat,
                            bevel=0.003,
                            parent=tg,
                        )

        # Crown skylight prism (Mat_Bamboo_Glass) + subtle twin summit beacons
        x_in_t, x_out_t, hy_t = prof(0.95)
        box_obj(
            f"Shimao_{tag}_CrownGlass",
            ((x_in_t + x_out_t) * 0.5, 0.0, z_top - 0.22),
            (abs(x_out_t - x_in_t) * 0.72, max(hy_t * 1.15, 0.10), 0.18),
            M["bamboo_glass"],
            bevel=0.012,
            parent=tg,
        )
        cyl_obj(f"Shimao_{tag}_Spire", (x_in_t, 0.0, z_top + 0.08), 0.014, 0.18, M["pa_steel"], vertices=10, radius2=0.005, parent=tg)
        sphere_obj(f"Shimao_{tag}_Beacon", (x_in_t, 0.0, z_top + 0.18), 0.024, M["cbd_led_gold"], subdivisions=2, parent=tg)

    # Sleek translucent glass sky-atrium podium connector between the twin blades
    box_obj("Shimao_MidAtrium", (0.0, 0.0, 0.78), (0.48, 0.54, 0.36), M["bamboo_glass"], bevel=0.020, parent=sg)
    box_obj("Shimao_MidAtriumCap", (0.0, 0.0, 0.98), (0.54, 0.60, 0.045), M["pa_steel"], bevel=0.010, parent=sg)

    return sg


# ---------------------------------------------------------------------------
# Landmark #2: Gulangyu Bagua Mansion (鼓浪屿八卦楼红穹顶)
# ---------------------------------------------------------------------------
def build_gulangyu_bagua_mansion(root, M):
    # Centered at (0.26, 1.48, 0.0), footprint 1.54 x 1.44 -> y_max = 2.20 <= 2.45!
    bg = make_empty("Landmark_Gulangyu_Bagua", location=(0.26, 1.48, 0.0), parent=root)

    # 1. Turquoise Sea Terrace & White Coastal Stone Balustrade (z = 0.0 .. 0.30)
    box_obj("Bagua_Sea_Base", (0.0, 0.0, 0.055), (1.54, 1.44, 0.11), M["xm_white_stucco"], bevel=0.018, parent=bg)
    box_obj("Bagua_Sea_Pool", (0.04, -0.04, 0.118), (1.40, 1.30, 0.026), M["xm_sea_water"], bevel=0.005, parent=bg)
    # Raised octagonal/chamfered island stone plinth rising out of the turquoise sea
    cyl_obj("Bagua_Island_Plinth", (0.0, 0.0, 0.21), 0.66, 0.18, M["xm_podium_stone"], vertices=8, rotation=(0, 0, math.pi / 8.0), bevel=0.014, parent=bg)
    # Grand coastal front stone stairway
    for si, (sy, sz, sw) in enumerate(((-0.62, 0.14, 0.34), (-0.56, 0.20, 0.30), (-0.50, 0.26, 0.26))):
        box_obj(f"Bagua_Step_{si}", (0.0, sy, sz), (sw, 0.09, 0.06), M["xm_white_stucco"], bevel=0.008, parent=bg)

    # 2. Two-Story Coral-Red Brick & White Classical Colonnaded Villa (z = 0.30 .. 1.94)
    # Ground floor core (octagonal coral-red brick inner core + grand white colonnade veranda!)
    z_g = 0.30
    h_g = 0.78
    cyl_obj("Bagua_Core_G", (0.0, 0.0, z_g + h_g / 2.0), 0.48, h_g, M["xm_coral_brick"], vertices=8, rotation=(0, 0, math.pi / 8.0), bevel=0.010, parent=bg)
    box_obj("Bagua_Slab_Mid", (0.0, 0.0, z_g + h_g + 0.03), (1.16, 1.16, 0.075), M["xm_white_stucco"], bevel=0.015, parent=bg)

    # Upper floor core (coral-red brick + white upper veranda colonnade!)
    z_u = z_g + h_g + 0.06
    h_u = 0.76
    cyl_obj("Bagua_Core_U", (0.0, 0.0, z_u + h_u / 2.0), 0.46, h_u, M["xm_coral_brick"], vertices=8, rotation=(0, 0, math.pi / 8.0), bevel=0.010, parent=bg)
    box_obj("Bagua_Slab_Top", (0.0, 0.0, z_u + h_u + 0.03), (1.20, 1.20, 0.085), M["xm_white_stucco"], bevel=0.016, parent=bg)

    # White Corinthian Veranda Columns around all 4 classical facades (both stories!)
    col_coords = [
        (-0.52, -0.52), (-0.18, -0.52), (0.18, -0.52), (0.52, -0.52),
        ( 0.52, -0.18), ( 0.52,  0.18), (0.52,  0.52),
        ( 0.18,  0.52), (-0.18,  0.52), (-0.52, 0.52),
        (-0.52,  0.18), (-0.52, -0.18),
    ]
    for ci, (cx, cy) in enumerate(col_coords):
        # Ground floor column
        cyl_obj(f"Bagua_ColG_{ci}", (cx, cy, z_g + h_g / 2.0), 0.034, h_g, M["xm_white_stucco"], vertices=12, parent=bg)
        box_obj(f"Bagua_CapG_{ci}", (cx, cy, z_g + h_g - 0.03), (0.095, 0.095, 0.055), M["xm_white_stucco"], bevel=0.008, parent=bg)
        # Upper floor column
        cyl_obj(f"Bagua_ColU_{ci}", (cx, cy, z_u + h_u / 2.0), 0.032, h_u, M["xm_white_stucco"], vertices=12, parent=bg)
        box_obj(f"Bagua_CapU_{ci}", (cx, cy, z_u + h_u - 0.03), (0.092, 0.092, 0.052), M["xm_white_stucco"], bevel=0.008, parent=bg)

    # White veranda balustrades & upper cornice railings on all 4 sides
    for side_tag, loc, dims in (
        ("F", (0.0, -0.52, z_u + 0.13), (1.06, 0.04, 0.18)),
        ("B", (0.0,  0.52, z_u + 0.13), (1.06, 0.04, 0.18)),
        ("R", ( 0.52, 0.0, z_u + 0.13), (0.04, 1.06, 0.18)),
        ("L", (-0.52, 0.0, z_u + 0.13), (0.04, 1.06, 0.18)),
    ):
        box_obj(f"Bagua_Balustrade_{side_tag}", loc, dims, M["xm_white_stucco"], bevel=0.008, parent=bg)
        # Rooftop parapet cornice with crimson coral inlay strip
        p_loc = (loc[0], loc[1], z_u + h_u + 0.11)
        p_dims = (dims[0] + 0.06, dims[1] + 0.02, 0.11) if side_tag in ("F", "B") else (dims[0] + 0.02, dims[1] + 0.06, 0.11)
        box_obj(f"Bagua_Parapet_{side_tag}", p_loc, p_dims, M["xm_white_stucco"], bevel=0.008, parent=bg)

    # Classical triangular white front & right portico pediments (distinctive Bagua Mansion facade!)
    for ptag, px, py, rot_z in (("F", 0.0, -0.56, 0.0), ("R", 0.56, 0.0, math.pi / 2.0)):
        pg = make_empty(f"Bagua_Pediment_{ptag}", location=(px, py, z_u + h_u + 0.14), parent=bg)
        pg.rotation_euler = (0.0, 0.0, rot_z)
        box_obj(f"Bagua_PedBase_{ptag}", (0.0, 0.0, 0.0), (0.58, 0.09, 0.06), M["xm_white_stucco"], bevel=0.008, parent=pg)
        box_obj(f"Bagua_PedL_{ptag}", (-0.14, 0.0, 0.09), (0.34, 0.08, 0.055), M["xm_white_stucco"], bevel=0.008, rotation=(0, math.radians(-26), 0), parent=pg)
        box_obj(f"Bagua_PedR_{ptag}", ( 0.14, 0.0, 0.09), (0.34, 0.08, 0.055), M["xm_white_stucco"], bevel=0.008, rotation=(0, math.radians( 26), 0), parent=pg)
        box_obj(f"Bagua_PedCore_{ptag}", (0.0, 0.01, 0.05), (0.36, 0.05, 0.09), M["xm_coral_brick"], bevel=0.006, parent=pg)

    # Warm glowing windows & Nanyang turquoise shutters on all 4 brick walls (both stories!)
    for floor_tag, fz, wmat in (("G", z_g + 0.40, M["window_lit_warm"]), ("U", z_u + 0.40, M["window_lit_soft"])):
        for side_tag, wloc, wdims, s1, s2, sdims in (
            ("F", (0.0, -0.445, fz), (0.20, 0.036, 0.34), (-0.14, -0.455, fz), ( 0.14, -0.455, fz), (0.075, 0.024, 0.34)),
            ("B", (0.0,  0.445, fz), (0.20, 0.036, 0.34), (-0.14,  0.455, fz), ( 0.14,  0.455, fz), (0.075, 0.024, 0.34)),
            ("R", ( 0.445, 0.0, fz), (0.036, 0.20, 0.34), ( 0.455, -0.14, fz), ( 0.455,  0.14, fz), (0.024, 0.075, 0.34)),
            ("L", (-0.445, 0.0, fz), (0.036, 0.20, 0.34), (-0.455, -0.14, fz), (-0.455,  0.14, fz), (0.024, 0.075, 0.34)),
        ):
            box_obj(f"Bagua_Win_{floor_tag}_{side_tag}", wloc, wdims, wmat, bevel=0.005, parent=bg)
            box_obj(f"Bagua_Shut1_{floor_tag}_{side_tag}", s1, sdims, M["xm_shutter_teal"], bevel=0.004, parent=bg)
            box_obj(f"Bagua_Shut2_{floor_tag}_{side_tag}", s2, sdims, M["xm_shutter_teal"], bevel=0.004, parent=bg)

    # 3. Signature Octagonal Bagua Drum & Sculpted Ribbed Crimson-Red Cupola Dome (z = 1.94 .. 3.26)!
    z_drum = z_u + h_u + 0.06
    cyl_obj("Bagua_Drum_Base", (0.0, 0.0, z_drum + 0.06), 0.46, 0.12, M["xm_white_stucco"], vertices=8, rotation=(0, 0, math.pi / 8.0), bevel=0.010, parent=bg)
    cyl_obj("Bagua_Drum_Core", (0.0, 0.0, z_drum + 0.26), 0.41, 0.30, M["xm_coral_brick"], vertices=8, rotation=(0, 0, math.pi / 8.0), bevel=0.008, parent=bg)
    cyl_obj("Bagua_Drum_Cornice", (0.0, 0.0, z_drum + 0.43), 0.46, 0.07, M["xm_white_stucco"], vertices=8, rotation=(0, 0, math.pi / 8.0), bevel=0.010, parent=bg)

    # 8 White Drum Corner Pilasters + 8 Warm Glowing Clerestory Windows around the Bagua octagon!
    for k in range(8):
        ang_c = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        px, py = math.cos(ang_c) * 0.41, math.sin(ang_c) * 0.41
        cyl_obj(f"Bagua_DrumPil_{k}", (px, py, z_drum + 0.26), 0.026, 0.32, M["xm_white_stucco"], vertices=10, parent=bg)

        ang_w = (k / 8.0) * 2.0 * math.pi
        wx, wy = math.cos(ang_w) * 0.388, math.sin(ang_w) * 0.388
        box_obj(
            f"Bagua_DrumWin_{k}",
            (wx, wy, z_drum + 0.26),
            (0.030, 0.12, 0.19),
            M["window_lit_warm"] if k % 2 == 0 else M["window_lit_soft"],
            bevel=0.004,
            rotation=(0, 0, ang_w),
            parent=bg,
        )

    # Iconic Sculpted Bulbous Ribbed Crimson-Red Octagonal Cupola Dome!
    z_dome = z_drum + 0.46
    dome_tiers = [
        (0.00, 0.42, 0.43, 0.14),
        (0.14, 0.43, 0.39, 0.15),
        (0.29, 0.39, 0.31, 0.15),
        (0.44, 0.31, 0.19, 0.14),
        (0.58, 0.19, 0.07, 0.10),
    ]
    for di, (dz, r1, r2, dh) in enumerate(dome_tiers):
        cyl_obj(
            f"Bagua_CrimsonDome_{di}",
            (0.0, 0.0, z_dome + dz + dh / 2.0),
            r1,
            dh,
            M["xm_dome_crimson"],
            vertices=8,
            radius2=r2,
            rotation=(0, 0, math.pi / 8.0),
            smooth=False,
            parent=bg,
        )

    # 8 Crisp White Curved Structural Ribs hugging the crimson dome up to the cupola lantern!
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        ca, sa = math.cos(ang), math.sin(ang)
        rib_pts = [
            (ca * 0.435, sa * 0.435, z_dome + 0.01),
            (ca * 0.442, sa * 0.442, z_dome + 0.15),
            (ca * 0.402, sa * 0.402, z_dome + 0.30),
            (ca * 0.320, sa * 0.320, z_dome + 0.45),
            (ca * 0.200, sa * 0.200, z_dome + 0.58),
            (ca * 0.090, sa * 0.090, z_dome + 0.68),
        ]
        tube_curve(f"Bagua_DomeRib_{k}", rib_pts, 0.018, M["xm_white_stucco"], parent=bg, bevel_res=3)

    # Top Cupola Lantern & Gilded Finial (z ≈ 3.26)
    z_fin = z_dome + 0.68
    cyl_obj("Bagua_Lantern_Base", (0.0, 0.0, z_fin + 0.04), 0.10, 0.08, M["xm_white_stucco"], vertices=8, parent=bg)
    cyl_obj("Bagua_Lantern_Glow", (0.0, 0.0, z_fin + 0.10), 0.072, 0.08, M["window_lit_warm"], vertices=8, parent=bg)
    cyl_obj("Bagua_Lantern_Cap",  (0.0, 0.0, z_fin + 0.16), 0.105, 0.05, M["xm_dome_crimson"], vertices=8, radius2=0.025, parent=bg)
    sphere_obj("Bagua_Finial_Orb", (0.0, 0.0, z_fin + 0.20), 0.036, M["xm_gold_trim"], subdivisions=2, parent=bg)
    cyl_obj("Bagua_Finial_Spire", (0.0, 0.0, z_fin + 0.29), 0.014, 0.16, M["cbd_led_gold"], vertices=10, radius2=0.004, parent=bg)

    return bg


# ---------------------------------------------------------------------------
# Hero Street Building: Zhongshan Road Minnan Shacha Noodle Arcade (中山路闽南骑楼)
# ---------------------------------------------------------------------------
def build_zhongshan_qilou(root, M):
    # Centered at (-0.36, -0.20, 0.0), W = 2.10, D = 1.08 -> front wall y = -0.74, back wall y = +0.34
    # Awnings, lanterns & tables stay strictly at y >= -1.12 (road curb y = -1.18)!
    qg = make_empty("Hero_Zhongshan_Qilou", location=(-0.36, -0.20, 0.0), parent=root)
    W, D = 2.10, 1.08
    H_g, H_u = 0.78, 0.94

    # 1. Ground Floor: Recessed Nanyang-Minnan Qilou Shacha Noodle Shop
    box_obj("XM_Ground_Core", (0.0, 0.14, H_g / 2.0), (W - 0.14, D - 0.28, H_g), M["xm_qilou_coral"], bevel=0.018, parent=qg)
    # Warm glowing Shacha noodle shop counter & kitchen display windows
    box_obj("XM_Shop_WinL", (-0.52, -0.27, 0.40), (0.66, 0.045, 0.54), M["podium_glass"], bevel=0.008, parent=qg)
    box_obj("XM_Shop_WinR", ( 0.52, -0.27, 0.40), (0.66, 0.045, 0.54), M["shop_interior"], bevel=0.008, parent=qg)
    box_obj("XM_Shop_Door", ( 0.00, -0.28, 0.36), (0.30, 0.045, 0.62), M["xm_white_stucco"], bevel=0.008, parent=qg)
    box_obj("XM_Shop_DoorGl", (0.00, -0.295, 0.40), (0.22, 0.024, 0.46), M["shop_interior"], bevel=0.004, parent=qg)

    # 4 White-Stucco Qilou Arcade Pillars with Nanyang Arch Spandrels
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        box_obj(f"XM_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["xm_white_stucco"], bevel=0.014, parent=qg)
        box_obj(f"XM_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.08), (0.18, 0.18, 0.16), M["xm_qilou_peach"], bevel=0.012, parent=qg)
    # 3 Curved Nanyang-style coral-pink arch lintels spanning between pillars
    for ai, ax in enumerate((-0.63, 0.0, 0.63)):
        box_obj(f"XM_ArchLintel_{ai}", (ax, -D / 2.0 + 0.08, H_g - 0.09), (0.50, 0.12, 0.14), M["xm_qilou_peach"], bevel=0.014, parent=qg)
        box_obj(f"XM_ArchKey_{ai}", (ax, -D / 2.0 + 0.01, H_g - 0.07), (0.11, 0.04, 0.15), M["xm_white_stucco"], bevel=0.008, parent=qg)

    # Coastal striped coral & cream awning (outer edge y_local = -0.73 -> y_world = -0.93 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["xm_awning_coral"] if si % 2 == 0 else M["xm_white_stucco"]
        box_obj(f"XM_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.10), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=qg)

    # Cozy Outdoor Shacha Noodle Tables & Terracotta Bowls (y_world = -0.87 >= -1.12, clear of pedestrians!)
    for idx, tx in enumerate((-0.64, 0.42)):
        ty = -D / 2.0 - 0.13
        cyl_obj(f"XM_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["xm_white_stucco"], vertices=16, parent=qg)
        cyl_obj(f"XM_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["metal_dark"], vertices=10, parent=qg)
        # Steaming Shacha noodle bowls
        cyl_obj(f"XM_Bowl_{idx}", (tx - 0.026, ty - 0.01, 0.224), 0.036, 0.036, M["xm_noodle_bowl"], vertices=12, radius2=0.024, parent=qg)
        cyl_obj(f"XM_Broth_{idx}", (tx - 0.026, ty - 0.01, 0.242), 0.030, 0.008, M["xm_broth_gold"], vertices=12, parent=qg)
        cyl_obj(f"XM_TeaCup_{idx}", (tx + 0.038, ty + 0.015, 0.224), 0.020, 0.038, M["xm_shutter_teal"], vertices=10, parent=qg)
        for dx, smat in ((-0.130, M["stool_red"]), (0.130, M["xm_shutter_teal"])):
            cyl_obj(f"XM_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=qg)

    # 2. Upper Floor: Pastel Peach-Pink Minnan Qilou with Arched Verandas & Turquoise Louvered Shutters!
    z_u = H_g + H_u / 2.0
    box_obj("XM_Upper_Core", (0.0, 0.06, z_u), (W, D - 0.12, H_u), M["xm_qilou_peach"], bevel=0.022, parent=qg)
    box_obj("XM_Mid_Cornice", (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.075), M["xm_white_stucco"], bevel=0.015, parent=qg)
    box_obj("XM_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.025), (W + 0.10, D + 0.10, 0.085), M["xm_white_stucco"], bevel=0.016, parent=qg)

    # Classical white stucco vertical pilasters dividing 3 Nanyang bays
    for px in (-0.98, -0.34, 0.34, 0.98):
        box_obj(f"XM_UpPilaster_{px:.2f}", (px, -D / 2.0 + 0.04, z_u), (0.11, 0.11, H_u), M["xm_white_stucco"], bevel=0.012, parent=qg)

    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"XM_UpWinFrame_{bi}", (bx, -D / 2.0 + 0.11, z_u + 0.06), (0.42, 0.036, 0.52), M["xm_white_stucco"], bevel=0.008, parent=qg)
        box_obj(f"XM_UpWinGl_{bi}", (bx, -D / 2.0 + 0.095, z_u + 0.06), (0.30, 0.022, 0.42), wmat, bevel=0.004, parent=qg)
        # Signature Nanyang turquoise-green louvered wooden shutters flanking each window!
        box_obj(f"XM_ShutL_{bi}", (bx - 0.19, -D / 2.0 + 0.085, z_u + 0.06), (0.085, 0.024, 0.44), M["xm_shutter_teal"], bevel=0.004, parent=qg)
        box_obj(f"XM_ShutR_{bi}", (bx + 0.19, -D / 2.0 + 0.085, z_u + 0.06), (0.085, 0.024, 0.44), M["xm_shutter_teal"], bevel=0.004, parent=qg)
        # Ornate white stucco veranda balustrade
        box_obj(f"XM_BalcTop_{bi}", (bx, -D / 2.0 + 0.02, H_g + 0.25), (0.52, 0.036, 0.034), M["xm_white_stucco"], bevel=0.006, parent=qg)
        for ri in range(5):
            rx = bx - 0.20 + ri * 0.10
            cyl_obj(f"XM_BalcPost_{bi}_{ri}", (rx, -D / 2.0 + 0.02, H_g + 0.14), 0.015, 0.20, M["xm_white_stucco"], vertices=8, parent=qg)

    # Right Side Elevation (facing Road B): White-framed glowing window + turquoise shutters
    box_obj("XM_SideWin_U", (W / 2.0 + 0.008, 0.06, z_u + 0.06), (0.036, 0.44, 0.48), M["xm_white_stucco"], bevel=0.008, parent=qg)
    box_obj("XM_SideGl_U",  (W / 2.0 + 0.018, 0.06, z_u + 0.06), (0.022, 0.32, 0.38), M["window_lit_warm"], bevel=0.004, parent=qg)
    box_obj("XM_SideShut1", (W / 2.0 + 0.024, -0.14, z_u + 0.06), (0.022, 0.08, 0.40), M["xm_shutter_teal"], bevel=0.004, parent=qg)
    box_obj("XM_SideShut2", (W / 2.0 + 0.024,  0.26, z_u + 0.06), (0.022, 0.08, 0.40), M["xm_shutter_teal"], bevel=0.004, parent=qg)
    box_obj("XM_SideWin_G", (W / 2.0 - 0.05, 0.14, 0.40), (0.04, 0.44, 0.46), M["podium_glass"], bevel=0.008, parent=qg)

    # 3. Ornate Minnan-Nanyang Stucco Relief Parapet Pediment (女儿墙山花) & Terracotta Tile Roof!
    z_r = H_g + H_u + 0.07
    box_obj("XM_Roof_Deck", (0.0, 0.04, z_r + 0.02), (W - 0.14, D - 0.14, 0.05), M["viaduct_concrete"], bevel=0.010, parent=qg)
    # Front ornate Nanyang baroque parapet wall + arched central pediment relief!
    box_obj("XM_Parapet_F", (0.0, -D / 2.0 + 0.04, z_r + 0.12), (W + 0.02, 0.09, 0.22), M["xm_qilou_peach"], bevel=0.014, parent=qg)
    box_obj("XM_Parapet_TrimF", (0.0, -D / 2.0 + 0.04, z_r + 0.24), (W + 0.06, 0.11, 0.05), M["xm_white_stucco"], bevel=0.010, parent=qg)
    box_obj("XM_Parapet_B", (0.0,  D / 2.0 - 0.04, z_r + 0.09), (W + 0.02, 0.09, 0.18), M["xm_qilou_peach"], bevel=0.014, parent=qg)
    box_obj("XM_Parapet_L", (-W / 2.0 + 0.04, 0.0, z_r + 0.09), (0.09, D - 0.08, 0.18), M["xm_qilou_peach"], bevel=0.014, parent=qg)
    box_obj("XM_Parapet_R", ( W / 2.0 - 0.04, 0.0, z_r + 0.09), (0.09, D - 0.08, 0.18), M["xm_qilou_peach"], bevel=0.014, parent=qg)

    # Center Nanyang curved scroll pediment + white relief medallion
    box_obj("XM_Pediment_Mid", (0.0, -D / 2.0 + 0.04, z_r + 0.31), (0.94, 0.10, 0.16), M["xm_white_stucco"], bevel=0.016, parent=qg)
    cyl_obj("XM_Pediment_Arch", (0.0, -D / 2.0 + 0.04, z_r + 0.39), 0.24, 0.10, M["xm_white_stucco"], vertices=18, rotation=(math.radians(90), 0, 0), parent=qg)
    cyl_obj("XM_Pediment_Coral", (0.0, -D / 2.0 + 0.02, z_r + 0.39), 0.15, 0.12, M["xm_qilou_coral"], vertices=16, rotation=(math.radians(90), 0, 0), parent=qg)
    for sx in (-0.98, 0.98):
        box_obj(f"XM_CornerFinialB_{sx:.2f}", (sx, -D / 2.0 + 0.04, z_r + 0.29), (0.12, 0.12, 0.10), M["xm_white_stucco"], bevel=0.010, parent=qg)
        sphere_obj(f"XM_CornerFinialOrb_{sx:.2f}", (sx, -D / 2.0 + 0.04, z_r + 0.37), 0.045, M["xm_white_stucco"], subdivisions=2, parent=qg)
    # Pitched Minnan terracotta-tile pavilion roof tucked behind the Nanyang parapet
    box_obj("XM_Roof_SlopeF", (0.0, -0.06, z_r + 0.16), (W - 0.24, 0.48, 0.06), M["xm_coral_brick"], bevel=0.012, rotation=(math.radians(20), 0, 0), parent=qg)
    box_obj("XM_Roof_SlopeB", (0.0,  0.22, z_r + 0.16), (W - 0.24, 0.48, 0.06), M["xm_coral_brick"], bevel=0.012, rotation=(math.radians(-20), 0, 0), parent=qg)
    box_obj("XM_Roof_Ridge",  (0.0,  0.08, z_r + 0.25), (W - 0.20, 0.08, 0.06), M["xm_white_stucco"], bevel=0.010, parent=qg)

    # 4. Crisp Chinese Signboards via sign_box (Zero Mirroring / Zero Stretching!)
    sign_box("Sign_XM_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.16, 0.07, 0.34), M["xm_main_sign"], M["xm_gold_trim"], face_axis="y", parent=qg)
    sign_box("Sign_XM_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.48), (0.28, 0.08, 0.72), M["xm_vert_sign"], M["xm_white_stucco"], face_axis="y", parent=qg)
    for bz in (H_g + 0.26, H_g + 0.70):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=qg)
    sign_box("Sign_XM_Cyan", (W / 2.0 + 0.34, -0.46, H_g + 0.80), (0.56, 0.072, 0.25), M["xm_cyan_sign"], M["metal_dark"], face_axis="y", parent=qg)
    for bz in (H_g + 0.72, H_g + 0.88):
        box_obj(f"Sign_Cyan_Brk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=qg)
    sign_box("Sign_XM_Side", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.58, 0.26), M["xm_side_sign"], M["xm_gold_trim"], face_axis="x", parent=qg)

    # 5. Back Elevation 360° Craft (Windows, Shutters, Back Door, AC Units & 八市 Courtyard Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"XM_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.05), (0.28, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=qg)
        box_obj(f"XM_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.34, 0.06, 0.036), M["xm_white_stucco"], bevel=0.006, parent=qg)
    box_obj("XM_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["xm_shutter_teal"], bevel=0.008, parent=qg)
    box_obj("XM_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["xm_white_stucco"], bevel=0.006, parent=qg)
    sign_box("Sign_XM_Back", (0.28, D / 2.0 + 0.06, 0.82), (0.58, 0.065, 0.25), M["xm_back_sign"], M["xm_white_stucco"], face_axis="y", parent=qg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"XM_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=qg)
        cyl_obj(f"XM_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=qg)

    # 6. Four Swaying Crimson Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=qg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["xm_gold_trim"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["xm_gold_trim"], vertices=10, parent=lg)

    return qg


# ---------------------------------------------------------------------------
# Xiamen Street Features: Flame-Red Poinciana Trees (凤凰木), Left Coastal Shelter & Totem
# ---------------------------------------------------------------------------
def build_phoenix_poinciana_tree(name, location, scale, M, parent, seed=592):
    """Xiamen's iconic Flame-Red Poinciana / Phoenix Tree (凤凰木) with spreading fiery umbrella crown."""
    rng = random.Random(seed)
    tg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit", (0.0, 0.0, 0.032), (0.50 * scale, 0.50 * scale, 0.064), M["planter_stone"], bevel=0.012, parent=tg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.042), (0.38 * scale, 0.38 * scale, 0.056), M["soil_dark"], bevel=0.006, parent=tg)

    # Graceful spreading trunk & wide umbrella branches
    cyl_obj(f"{name}_Trunk", (0.0, 0.0, 0.42 * scale), 0.086 * scale, 0.84 * scale, M["tree_bark"], vertices=12, radius2=0.062 * scale, parent=tg)
    branches = [
        [(0.0, 0.0, 0.70 * scale), ( 0.30 * scale, -0.12 * scale, 1.08 * scale)],
        [(0.0, 0.0, 0.72 * scale), (-0.30 * scale,  0.14 * scale, 1.10 * scale)],
        [(0.0, 0.0, 0.74 * scale), ( 0.06 * scale,  0.26 * scale, 1.12 * scale)],
    ]
    for bi, pts in enumerate(branches):
        tube_curve(f"{name}_Branch_{bi}", pts, 0.034 * scale, M["tree_bark"], parent=tg, bevel_res=3)

    # Broad feathery fern-green umbrella under-canopy
    greens = [
        ( 0.00,  0.00, 1.24, 0.44, M["fern_green"]),
        ( 0.34, -0.14, 1.12, 0.34, M["fern_bright"]),
        (-0.34,  0.16, 1.14, 0.34, M["fern_green"]),
        ( 0.14,  0.30, 1.14, 0.30, M["fern_bright"]),
        (-0.22, -0.26, 1.10, 0.30, M["fern_green"]),
    ]
    for ci, (cx, cy, cz, r, cmat) in enumerate(greens):
        sphere_obj(
            f"{name}_Fern_{ci}",
            (cx * scale, cy * scale, cz * scale),
            (r * scale * 1.24, r * scale * 1.18, r * scale * 0.62),
            cmat,
            subdivisions=2,
            parent=tg,
        )

    # Blazing crimson-scarlet & tangerine-orange Poinciana blossom blanket crowning the umbrella!
    flames = [
        ( 0.02, -0.02, 1.46, 0.36, M["flame_red"]),
        ( 0.36, -0.18, 1.28, 0.28, M["flame_orange"]),
        (-0.36,  0.18, 1.30, 0.28, M["flame_red"]),
        ( 0.18,  0.30, 1.32, 0.25, M["flame_scarlet"]),
        (-0.24, -0.28, 1.24, 0.26, M["flame_orange"]),
        ( 0.46,  0.06, 1.20, 0.21, M["flame_red"]),
        (-0.44, -0.08, 1.22, 0.21, M["flame_scarlet"]),
        ( 0.04,  0.02, 1.62, 0.22, M["flame_orange"]),
    ]
    for fi, (fx, fy, fz, fr, fmat) in enumerate(flames):
        jx = rng.uniform(-0.015, 0.015)
        jy = rng.uniform(-0.015, 0.015)
        sphere_obj(
            f"{name}_Flame_{fi}",
            ((fx + jx) * scale, (fy + jy) * scale, fz * scale),
            (fr * scale * 1.18, fr * scale * 1.12, fr * scale * 0.68),
            fmat,
            subdivisions=2,
            parent=tg,
        )
    return tg


def build_xiamen_street_features(root, M):
    fg = make_empty("Xiamen_Street_Features", parent=root)

    # 1. Pastel Coastal Nanyang Bus Shelter on LEFT sidewalk (-2.25, -3.25)
    #    Clear of Anim_Pedestrian_1 (-0.92, -3.22), Greenbelt_Curb (y=-3.51), and Streetlamp_Left (-3.68, -2.96)!
    shg = make_empty("XM_Coastal_Shelter", location=(-2.25, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.28, 0.48, 0.04), M["xm_white_stucco"], bevel=0.01, parent=shg)
    for px in (-0.54, 0.54):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.16, 0.44), 0.026, 0.86, M["xm_shutter_teal"], vertices=12, parent=shg)
    # Pastel peach-and-sea-teal coastal arched awning roof
    box_obj("Shelter_RoofBase", (0.0, -0.01, 0.88), (1.36, 0.54, 0.055), M["xm_qilou_peach"], bevel=0.018, parent=shg)
    box_obj("Shelter_RoofBand", (0.0,  0.24, 0.88), (1.36, 0.055, 0.068), M["xm_van_teal"], bevel=0.010, parent=shg)
    box_obj("Shelter_RoofCrest", (0.0, -0.01, 0.935), (1.06, 0.24, 0.048), M["xm_white_stucco"], bevel=0.014, parent=shg)
    # Illuminated Transit Map Box
    box_obj("Shelter_BackFrame", (0.0, -0.18, 0.46), (1.00, 0.060, 0.58), M["xm_shutter_teal"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.145, 0.47), (0.88, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.215, 0.47), (0.88, 0.014, 0.46), M["transit_map"], bevel=0.004, parent=shg)
    # Coastal timber bench
    box_obj("Shelter_BenchSeat", (0.0, 0.05, 0.17), (0.84, 0.17, 0.036), M["xm_white_stucco"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.05, 0.09), (0.04, 0.13, 0.15), M["xm_shutter_teal"], bevel=0.005, parent=shg)

    # 2. Xiamen Orange-Blue '鹭岛' Metro Totem at (-2.12, -0.94)
    mg = make_empty("XM_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["xm_metro_blue"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["xm_metro_orange"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["xm_metro_blue"], face_axis="y", parent=mg)

    # 3. Coastal Cold-Drink Vending Kiosk at (3.56, -0.92) facing -Y
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["xm_white_stucco"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["xm_van_teal"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blazing Flame-Red Poinciana / Phoenix Trees (凤凰木 — clear of lamps, shelter & pedestrians!)
    build_phoenix_poinciana_tree("Tree_XM_Phoenix_BackLeft",  (-3.28, -0.22, 0.0), 0.92, M, fg, seed=5921)
    build_phoenix_poinciana_tree("Tree_XM_Phoenix_RightMid",  ( 3.46,  1.28, 0.0), 0.92, M, fg, seed=5922)
    build_phoenix_poinciana_tree("Tree_XM_Phoenix_RightFront",( 3.44, -3.32, 0.0), 0.78, M, fg, seed=5923)

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_xiamen_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_xiamen_textures()
    M = create_xiamen_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=592, bush_accent_mat=M["flame_red"])
    build_shimao_twin_towers(root, M)
    build_gulangyu_bagua_mansion(root, M)
    build_zhongshan_qilou(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["xm_metro_orange"],
        portal_accent_mat=M["xm_metro_blue"],
        flower_mats=[M["flame_red"], M["flame_orange"], M["xm_white_stucco"]],
        seed=593,
    )
    build_xiamen_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["xm_shutter_teal"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Xiamen Vehicles:
    #   - Sky-Blue & Sunny-Yellow Xiamen Taxi (厦门蓝黄出租车)
    #   - Pastel-Cream & Turquoise Coastal Mini-Shuttle (环岛路观光小巴)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["xm_taxi_sky"],   M["xm_taxi_yellow"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["xm_van_cream"],  M["xm_van_teal"],    M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.05, 6.18), loc2=(1.60, 2.55, 4.72))

    setup_studio_and_export(
        root,
        city_slug="xiamen",
        opts=opts,
        sky_top="#6eb8ee",
        sky_mid="#cce9fa",
        sky_bot="#f7efe3",
        ortho_scale=13.6,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_xiamen_diorama()
