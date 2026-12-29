"""Dubai (迪拜) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Burj Khalifa (哈利法塔) — iconic Y-shaped 3-wing spiraling setbacks rising smoothly in 9 staggered
                silver-glass tiers (`Mat_PA_Glass`) with gleaming horizontal aluminum fins, vertical stainless ribs,
                telescopic needle-sharp spire (z ≈ 5.76), Dubai Fountain turquoise reflecting basin, and dazzling
                cyan/gold/magenta LED light-show facade spines!
  - Back-Right: Burj Al Arab (帆船酒店) — unmistakable billowing white fiberglass curved sail facade framed by a
                gleaming white exoskeleton diagonal X-truss, twin turquoise-glass V-wings (`Mat_Bamboo_Glass`),
                sky-high cantilevered circular helipad with crisp 'H' marking, Skyview bar pod, towering mast spire
                (z ≈ 3.56), and sapphire Arabian Gulf island water base (strictly y_max <= 2.45!)
  - Front-Ctr:  Al Fahidi Arabian Sandstone Souk & Wind-Tower Café (`DUBAI SOUK` / `ARABIA` / `GOLD CAFÉ` / `AL FAHIDI`)
                — warm desert-ochre coral-stone walls, miniature traditional Barjeel wind-tower with teak poles,
                pointed Islamic horseshoe arches, turquoise-and-gold trim, striped souk awning (strictly y >= -1.12),
                outdoor Arabic coffee seating, 360° back elevation & 4 warm brass lanterns (`Anim_Lantern_0..3`)
  - Elevated:   Dubai Metro sleek silver-and-sky-blue elevated train + red-white portal accents & desert-bloom planters
  - Street:     Red-and-white Dubai Metro `M` emblem totem, sleek air-conditioned silver-glass Dubai bus shelter on
                LEFT sidewalk (-2.42, -3.28), lush sculpted Arabian Date Palms (`*_Frond_*`), signature cream-with-red-roof
                Dubai RTA Taxi (`Anim_Car_Taxi`), and white-gold luxury desert shuttle (`Anim_Car_KeiVan`)

Outputs:
  models/dubai.blend, models/dubai.glb, models/dubai_preview.png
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
# Textures & Crisp CoreText Dubai Signage
# ---------------------------------------------------------------------------
def generate_dubai_textures():
    textures = generate_common_textures(seed=971, sidewalk_tint=(0.88, 0.84, 0.76))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): DUBAI SOUK
    textures["dxb_main_sign"] = make_cjk_sign_image(
        "Tex_DXB_Main_Sign",
        "DUBAI SOUK",
        bg_hex="#0c515c",
        fg_hex="#ffe285",
        border_hex="#ebbc42",
        width=576,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Plaque (Mat_PA_Sign): ARABIA
    textures["dxb_proj_sign"] = make_cjk_sign_image(
        "Tex_DXB_Proj_Sign",
        "ARABIA",
        bg_hex="#5c1639",
        fg_hex="#ffe99c",
        border_hex="#f2b838",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 3. Side Street Plaque facing Road B (Mat_Neon_Cyan): GOLD CAFÉ
    textures["dxb_side_sign"] = make_cjk_sign_image(
        "Tex_DXB_Side_Sign",
        "GOLD CAFÉ",
        bg_hex="#103654",
        fg_hex="#ffdf78",
        border_hex="#36d4eb",
        width=512,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Purple): AL FAHIDI
    textures["dxb_back_sign"] = make_cjk_sign_image(
        "Tex_DXB_Back_Sign",
        "AL FAHIDI",
        bg_hex="#592638",
        fg_hex="#fff0c4",
        border_hex="#e6a947",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Dubai Metro Iconic Red-and-White 'M' Emblem (Mat_Metro_Logo)
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_DXB_Metro_M",
        "M",
        bg_hex="#d41e2a",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_dubai_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#d8a260", soil_dark_hex="#73533b", night_mode=night_mode)
    em_sign = 2.4 if night_mode else 0.16

    # Remove base placeholders before recreating customized canonical contract materials (avoiding .001 suffixes!)
    for k in ("pa_glass", "pa_steel", "bamboo_glass", "lantern_red"):
        if k in M and M[k] is not None:
            bpy.data.materials.remove(M[k], do_unlink=True)

    # Burj Khalifa sleek silver-sky glass + Burj Al Arab luminous turquoise Gulf glass
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#5a8fb8"),
        roughness=0.11,
        metallic=0.42,
        specular=0.88,
        coat=0.68,
    )
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#edf2f8"),
        roughness=0.20,
        metallic=0.72,
        specular=0.80,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#198ea8"),
        roughness=0.12,
        metallic=0.24,
        specular=0.86,
        coat=0.64,
    )
    # Warm golden-amber Arabian brass souk lanterns (exact Mat_Lantern_Red contract!)
    M["lantern_red"] = make_mat(
        "Mat_Lantern_Red",
        hex_col("#f28b24"),
        roughness=0.28,
        emission_color=hex_col("#ffb03b"),
        emission_strength=2.9 if night_mode else 0.36,
    )

    M.update({
        # Burj Khalifa & Burj Al Arab Materials
        "dxb_marble": make_mat("Mat_DXB_Marble", hex_col("#f5efe3"), roughness=0.40, specular=0.42),
        "dxb_sail_white": make_mat("Mat_DXB_Sail_White", hex_col("#fcfaf5"), roughness=0.26, specular=0.58, coat=0.42),
        "dxb_truss_white": make_mat("Mat_DXB_Truss_White", hex_col("#f0f3f7"), roughness=0.24, metallic=0.25, coat=0.40),
        "dxb_gulf_water": make_mat("Mat_DXB_Gulf_Water", hex_col("#0e76a8"), roughness=0.09, metallic=0.10, specular=0.88, coat=0.75),
        "dxb_fountain_water": make_mat("Mat_DXB_Fountain_Water", hex_col("#1fb8c9"), roughness=0.10, metallic=0.08, specular=0.86, coat=0.70),
        "dxb_helipad_green": make_mat("Mat_DXB_Helipad_Green", hex_col("#1b8c78"), roughness=0.42, specular=0.30),

        # Al Fahidi Coral-Stone Souk & Barjeel Wind-Tower Palette
        "dxb_coral_stone": make_mat("Mat_DXB_Coral_Stone", hex_col("#deb882"), roughness=0.74, specular=0.18),
        "dxb_sand_trim": make_mat("Mat_DXB_Sand_Trim", hex_col("#f2dab0"), roughness=0.66, specular=0.20),
        "dxb_ochre_dark": make_mat("Mat_DXB_Ochre_Dark", hex_col("#b5844c"), roughness=0.76, specular=0.16),
        "dxb_turquoise": make_mat("Mat_DXB_Turquoise", hex_col("#158f9e"), roughness=0.34, coat=0.35),
        "dxb_gold": make_mat("Mat_DXB_Gold", hex_col("#e0ae36"), roughness=0.24, metallic=0.78, specular=0.78, coat=0.30),
        "dxb_teak": make_mat("Mat_DXB_Teak", hex_col("#593720"), roughness=0.70),

        # Signage (exact WebGL emissive contract names!)
        "dxb_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#0c515c"), roughness=0.24, emission_strength=em_sign, image=textures["dxb_main_sign"], image_emission=True),
        "dxb_proj_sign": make_mat("Mat_PA_Sign", hex_col("#5c1639"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["dxb_proj_sign"], image_emission=True),
        "dxb_side_sign": make_mat("Mat_Neon_Cyan", hex_col("#103654"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["dxb_side_sign"], image_emission=True),
        "dxb_back_sign": make_mat("Mat_Neon_Purple", hex_col("#592638"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["dxb_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#d41e2a"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Dubai Transit, RTA Taxi & Luxury Desert Shuttle
        "dxb_metro_blue": make_mat("Mat_DXB_Metro_Blue", hex_col("#1c98de"), roughness=0.22, metallic=0.24, coat=0.52),
        "dxb_metro_red": make_mat("Mat_DXB_Metro_Red", hex_col("#d41e2a"), roughness=0.24, coat=0.48),
        "dxb_taxi_cream": make_mat("Mat_DXB_Taxi_Cream", hex_col("#f2e3c2"), roughness=0.24, coat=0.55),
        "dxb_taxi_red": make_mat("Mat_DXB_Taxi_Red", hex_col("#d9212c"), roughness=0.22, coat=0.58),
        "dxb_shuttle_white": make_mat("Mat_DXB_Shuttle_White", hex_col("#f7f6f0"), roughness=0.22, coat=0.58),
        "dxb_shuttle_gold": make_mat("Mat_DXB_Shuttle_Gold", hex_col("#d9a432"), roughness=0.24, metallic=0.58, coat=0.45),

        # Arabian Date Palm Trees & Desert Bougainvillea Blooms
        "palm_trunk": make_mat("Mat_DXB_Palm_Trunk", hex_col("#8f6845"), roughness=0.84, specular=0.14),
        "palm_crown": make_mat("Mat_DXB_Palm_Crown", hex_col("#6e5034"), roughness=0.80),
        "palm_frond": make_mat("Mat_DXB_Palm_Frond", hex_col("#2c823d"), roughness=0.56, specular=0.20),
        "palm_frond_hi": make_mat("Mat_DXB_Palm_Frond_Hi", hex_col("#49a84a"), roughness=0.54, specular=0.20),
        "date_gold": make_mat("Mat_DXB_Date_Gold", hex_col("#e09826"), roughness=0.46),
        "desert_bloom_pink": make_mat("Mat_DXB_Bloom_Pink", hex_col("#e83882"), roughness=0.50),
        "desert_bloom_gold": make_mat("Mat_DXB_Bloom_Gold", hex_col("#f5ba36"), roughness=0.50),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Burj Khalifa (哈利法塔 — Y-Shaped Spiraling Silver-Glass Spire)
# ---------------------------------------------------------------------------
def build_y_wing_lobe(name, angle_rad, length, half_w, z0, z1, mat, parent, nose_segs=10):
    """Build a crisp extruded rounded-nose Y-wing lobe extending from center out along angle_rad."""
    pts = []
    # Base rectangle corners near center
    pts.append((0.0, -half_w))
    # Semicircular rounded nose at tip (x = length)
    for k in range(nose_segs + 1):
        a = -math.pi * 0.5 + math.pi * (k / nose_segs)
        pts.append((length + math.cos(a) * half_w, math.sin(a) * half_w))
    pts.append((0.0, half_w))

    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    bm = bmesh.new()
    bot_v = []
    top_v = []
    for lx, ly in pts:
        wx = lx * ca - ly * sa
        wy = lx * sa + ly * ca
        bot_v.append(bm.verts.new((wx, wy, z0)))
        top_v.append(bm.verts.new((wx, wy, z1)))
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(bot_v)))
    bm.faces.new(top_v)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([bot_v[i], bot_v[j], top_v[j], top_v[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_burj_khalifa(root, M):
    # Centered at (-2.45, 1.12, 0.0) -> Fountain basin r=0.74 gives x in [-3.19, -1.71], y in [0.38, 1.86]
    bg = make_empty("Landmark_Burj_Khalifa", location=(-2.45, 1.12, 0.0), parent=root)

    # 1. Dubai Fountain Turquoise Reflecting Pool & Sculpted Marble Terrace (z = 0.0 .. 0.30)
    cyl_obj("BK_Plinth_Outer",  (0.0, 0.0, 0.05), 0.74, 0.10, M["dxb_marble"], vertices=28, bevel=0.014, parent=bg)
    cyl_obj("BK_Fountain_Pool", (0.0, 0.0, 0.095), 0.68, 0.028, M["dxb_fountain_water"], vertices=28, parent=bg)
    cyl_obj("BK_Podium_Step",   (0.0, 0.0, 0.18), 0.56, 0.16, M["dxb_marble"], vertices=24, bevel=0.012, parent=bg)
    # Miniature turquoise-and-white fountain water jet arcs on the front-right reflecting basin!
    for fi, ang_deg in enumerate((-62.0, -35.0, -8.0)):
        a = math.radians(ang_deg)
        fx, fy = math.cos(a) * 0.60, math.sin(a) * 0.60
        cyl_obj(f"BK_FountainJet_{fi}", (fx, fy, 0.21), 0.018, 0.20, M["bamboo_crown"], vertices=8, radius2=0.008, parent=bg)

    # 2. Iconic Y-Shaped 3-Wing Spiraling Setbacks (9 Staggered Tiers rising cleanly to z = 4.65!)
    # Wing angles chosen so 2 dramatic silver-glass wings frame the (+14.4, -14.4) hero camera!
    wing_angles_deg = (-35.0, 85.0, 205.0)
    # Staggered spiraling setback schedules: (outer_length, half_width, z_top) for 3 concentric setbacks per wing!
    wing_tiers = [
        # Wing 0 (-35°, hero front-right facing camera!)
        [(0.52, 0.165, 1.48), (0.38, 0.145, 2.58), (0.25, 0.120, 3.68)],
        # Wing 1 (+85°, soaring back-center wing!)
        [(0.52, 0.165, 1.84), (0.38, 0.145, 2.96), (0.25, 0.120, 4.06)],
        # Wing 2 (+205°, left-front wing!)
        [(0.52, 0.165, 1.16), (0.38, 0.145, 2.22), (0.25, 0.120, 3.32)],
    ]
    led_mats = [M["cbd_led_cyan"], M["cbd_led_gold"], M["cbd_led_magenta"]]
    rng = random.Random(9711)

    for wi, (ang_deg, tiers) in enumerate(zip(wing_angles_deg, wing_tiers)):
        ang = math.radians(ang_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        z_prev = 0.24
        for ti, (wlen, hw, ztop) in enumerate(tiers):
            # Main silver-glass Y-wing body
            build_y_wing_lobe(f"BK_Wing_{wi}_T{ti}", ang, wlen, hw, z_prev, ztop, M["pa_glass"], bg)
            # Crisp white-metallic setback terrace cap at the top of each setback!
            build_y_wing_lobe(f"BK_Cap_{wi}_T{ti}", ang, wlen + 0.012, hw + 0.010, ztop - 0.028, ztop + 0.018, M["pa_steel"], bg)

            # Gleaming horizontal aluminum fin rings every 0.24 height step + warm lit window accents!
            zf = z_prev + 0.22
            fi = 0
            while zf < ztop - 0.10:
                build_y_wing_lobe(f"BK_Fin_{wi}_{ti}_{fi}", ang, wlen + 0.012, hw + 0.010, zf - 0.014, zf + 0.014, M["pa_steel"], bg, nose_segs=8)
                # Subtle warm illuminated residence window band tucked on the curved wing nose
                if rng.random() < 0.62:
                    wmat = M["window_lit_warm"] if (fi + wi) % 2 == 0 else M["window_lit_soft"]
                    build_y_wing_lobe(f"BK_Lit_{wi}_{ti}_{fi}", ang, wlen + 0.005, hw + 0.004, zf + 0.035, zf + 0.088, wmat, bg, nose_segs=6)
                zf += 0.24
                fi += 1

            # Gleaming vertical stainless-steel nose spine + dazzling Burj Khalifa LED Light-Show strip!
            tip_r = wlen + hw
            nx, ny = ca * (tip_r + 0.010), sa * (tip_r + 0.010)
            tube_curve(f"BK_NoseRib_{wi}_{ti}", [(nx, ny, z_prev), (nx, ny, ztop)], 0.014, M["pa_steel"], parent=bg, bevel_res=2)
            # Dazzling vertical LED light-show spine hugging the curved nose!
            lx, ly = ca * (tip_r + 0.020), sa * (tip_r + 0.020)
            tube_curve(f"BK_LED_{wi}_{ti}", [(lx, ly, z_prev + 0.06), (lx, ly, ztop - 0.02)], 0.012, led_mats[(wi + ti) % 3], parent=bg, bevel_res=2)

            z_prev = ztop

    # 3. Central Hexagonal Silver-Glass Core + Upper Observation Tiers + Needle Spire (z = 0.24 .. 5.76)!
    cyl_obj("BK_Core_Main",   (0.0, 0.0, 2.40), 0.22, 4.32, M["pa_glass"], vertices=12, radius2=0.145, parent=bg)
    # Upper stepped metallic-and-glass observation tiers (At The Top Sky!)
    cyl_obj("BK_Upper_T1",    (0.0, 0.0, 4.62), 0.148, 0.34, M["pa_glass"], vertices=16, radius2=0.115, parent=bg)
    cyl_obj("BK_Upper_Fin1",  (0.0, 0.0, 4.56), 0.162, 0.030, M["pa_steel"], vertices=16, parent=bg)
    cyl_obj("BK_Upper_Fin2",  (0.0, 0.0, 4.78), 0.132, 0.032, M["cbd_led_cyan"], vertices=16, parent=bg)
    cyl_obj("BK_Upper_T2",    (0.0, 0.0, 4.94), 0.105, 0.30, M["pa_steel"], vertices=16, radius2=0.072, parent=bg)
    cyl_obj("BK_Upper_Glow",  (0.0, 0.0, 5.06), 0.088, 0.036, M["bamboo_crown"], vertices=16, parent=bg)
    # Telescopic needle-sharp gleaming metallic spire peaking at z ≈ 5.76!
    cyl_obj("BK_Spire_Low",   (0.0, 0.0, 5.26), 0.056, 0.36, M["pa_steel"], vertices=14, radius2=0.028, parent=bg)
    cyl_obj("BK_Spire_High",  (0.0, 0.0, 5.58), 0.026, 0.34, M["pa_steel"], vertices=12, radius2=0.006, parent=bg)
    sphere_obj("BK_Spire_Tip", (0.0, 0.0, 5.76), 0.026, M["cbd_led_gold"], subdivisions=2, parent=bg)

    return bg


# ---------------------------------------------------------------------------
# Landmark #2: Burj Al Arab (帆船酒店 — Billowing White Sail, X-Truss & Helipad)
# ---------------------------------------------------------------------------
def build_burj_al_arab(root, M):
    # Centered at (0.24, 1.48, 0.0), Gulf island footprint 1.66 x 1.56 -> y in [0.70, 2.26] <= 2.45!
    bg = make_empty("Landmark_Burj_Al_Arab", location=(0.24, 1.48, 0.0), parent=root)

    # 1. Sapphire Arabian Gulf Water Base & Stepped White Artificial Island Deck (z = 0.0 .. 0.28)
    box_obj("BAA_Quay_Outer",   (0.0, 0.0, 0.045), (1.66, 1.56, 0.09), M["dxb_sand_trim"], bevel=0.022, parent=bg)
    box_obj("BAA_Gulf_Water",   (0.0, 0.0, 0.088), (1.52, 1.42, 0.028), M["dxb_gulf_water"], bevel=0.008, parent=bg)
    # Miniature curved white causeway jetty connecting the island to the front promenade!
    box_obj("BAA_Causeway",     (-0.22, -0.56, 0.12), (0.22, 0.44, 0.055), M["dxb_marble"], bevel=0.012, parent=bg)
    # Stepped triangular-rounded artificial island terrace
    cyl_obj("BAA_Island_Base",  (0.04, 0.04, 0.15), 0.56, 0.12, M["dxb_marble"], vertices=24, radius2=0.52, bevel=0.012, parent=bg)
    cyl_obj("BAA_Island_Deck",  (0.04, 0.04, 0.23), 0.48, 0.08, M["dxb_truss_white"], vertices=24, bevel=0.010, parent=bg)
    # Subtle sapphire-gold LED waterfront accent
    cyl_obj("BAA_Island_LED",   (0.04, 0.04, 0.195), 0.535, 0.020, M["cbd_led_cyan"], vertices=24, parent=bg)

    # 2. Iconic Sail Tower Rotated -30° so Hero Camera sees the FULL Sweeping Billowing White Sail Curve,
    #    Turquoise Glass V-Wing, Bold White Exoskeleton Diagonal X-Truss AND Cantilevered Circular Helipad in Profile!
    sg = make_empty("BAA_Sail_Tower", location=(0.04, 0.04, 0.25), parent=bg)
    sg.rotation_euler = (0.0, 0.0, math.radians(-30.0))

    z_h = 2.74  # Tower body height above island deck (top at z_world = 2.99, mast peaks at z_world = 3.56!)
    n_z = 16
    n_arc = 12
    rear_y = 0.42

    def sail_params(t):
        # Smooth upward taper + dramatic convex billowing sail belly (unmistakable Burj Al Arab side profile!)
        hw = 0.46 * (1.0 - 0.62 * (t ** 1.15))
        y_edge = -0.10 + 0.14 * (t ** 1.20)
        billow = 0.36 * math.sin(t * math.pi * 0.88) + 0.16 * (1.0 - t)
        y_front = y_edge - billow
        z = t * z_h
        return hw, y_edge, y_front, z

    # (a) Lofted Billowing White PTFE Fiberglass Sail Front Wall!
    bm_sail = bmesh.new()
    sail_grid = []
    for iz in range(n_z + 1):
        t = iz / n_z
        hw, y_edge, y_front, z = sail_params(t)
        row = []
        for ia in range(n_arc + 1):
            u = -1.0 + 2.0 * (ia / n_arc)  # -1..+1 across sail width
            x = u * hw
            y = y_edge - (y_edge - y_front) * math.cos(u * math.pi * 0.5)
            row.append(bm_sail.verts.new((x, y, z)))
        sail_grid.append(row)
    for iz in range(n_z):
        for ia in range(n_arc):
            bm_sail.faces.new([sail_grid[iz][ia], sail_grid[iz][ia + 1], sail_grid[iz + 1][ia + 1], sail_grid[iz + 1][ia]])
    bmesh.ops.recalc_face_normals(bm_sail, faces=bm_sail.faces)
    create_mesh_object("BAA_Billowing_Sail", bm_sail, M["dxb_sail_white"], parent=sg, smooth=True)

    # (b) Twin Sweeping Turquoise-Glass V-Wings enclosing the Atrium back to the Rear Mast!
    bm_wing = bmesh.new()
    w_left, w_right, w_rear = [], [], []
    for iz in range(n_z + 1):
        t = iz / n_z
        hw, y_edge, _, z = sail_params(t)
        w_left.append(bm_wing.verts.new((-hw, y_edge, z)))
        w_right.append(bm_wing.verts.new((hw, y_edge, z)))
        w_rear.append(bm_wing.verts.new((0.0, rear_y - 0.04 * t, z)))
    for iz in range(n_z):
        # Left wing (-X flank) & Right wing (+X flank)
        bm_wing.faces.new([w_left[iz], w_rear[iz], w_rear[iz + 1], w_left[iz + 1]])
        bm_wing.faces.new([w_right[iz], w_right[iz + 1], w_rear[iz + 1], w_rear[iz]])
    # Cap top roof & bottom base cleanly
    bm_wing.faces.new([w_left[n_z], w_right[n_z], w_rear[n_z]])
    bm_wing.faces.new([w_right[0], w_left[0], w_rear[0]])
    bmesh.ops.recalc_face_normals(bm_wing, faces=bm_wing.faces)
    create_mesh_object("BAA_Turquoise_Wings", bm_wing, M["bamboo_glass"], parent=sg, smooth=False)

    # (c) Horizontal Tension Ribs across the Billowing White Sail + Glowing Sail Rib Accents!
    for iz in (2, 5, 8, 11, 14):
        t = iz / n_z
        hw, y_edge, y_front, z = sail_params(t)
        arc_pts = []
        for ia in range(n_arc + 1):
            u = -1.0 + 2.0 * (ia / n_arc)
            x = u * (hw + 0.012)
            y = (y_edge - (y_edge - y_front) * math.cos(u * math.pi * 0.5)) - 0.012
            arc_pts.append((x, y, z))
        rmat = M["cbd_led_cyan"] if iz in (5, 11) else M["dxb_truss_white"]
        tube_curve(f"BAA_SailRib_{iz}", arc_pts, 0.012, rmat, parent=sg, bevel_res=2)

    # Central vertical mast spine along the curved white sail front
    front_spine = []
    for iz in range(n_z + 1):
        t = iz / n_z
        _, _, y_front, z = sail_params(t)
        front_spine.append((0.0, y_front - 0.014, z))
    tube_curve("BAA_FrontSailSpine", front_spine, 0.018, M["dxb_truss_white"], parent=sg, bevel_res=3)

    # (d) Bold Gleaming White Exoskeleton Frame + Iconic Diagonal X-Trusses on Both Flanks!
    left_col = []
    right_col = []
    rear_col = []
    for iz in range(n_z + 1):
        t = iz / n_z
        hw, y_edge, _, z = sail_params(t)
        left_col.append((-hw - 0.022, y_edge - 0.01, z))
        right_col.append((hw + 0.022, y_edge - 0.01, z))
        rear_col.append((0.0, rear_y - 0.04 * t + 0.02, z))
    # Extend exoskeleton wing columns dramatically above the sail roof!
    left_col.append((-0.14, 0.02, z_h + 0.24))
    right_col.append((0.14, 0.02, z_h + 0.24))
    tube_curve("BAA_ExoCol_L", left_col, 0.028, M["dxb_truss_white"], parent=sg, bevel_res=3)
    tube_curve("BAA_ExoCol_R", right_col, 0.028, M["dxb_truss_white"], parent=sg, bevel_res=3)

    # Iconic bold white exoskeleton diagonal X-truss bays across both turquoise glass V-wings!
    x_levels = [0.04, 0.68, 1.32, 1.98, 2.66]
    for side_sign, sfx in ((-1.0, "L"), (1.0, "R")):
        for bi in range(len(x_levels) - 1):
            zb, zt = x_levels[bi], x_levels[bi + 1]
            tb, tt = zb / z_h, zt / z_h
            hwb, yeb, _, _ = sail_params(tb)
            hwt, yet, _, _ = sail_params(tt)
            # Front edge point & rear mast point at bottom & top of each X-bay
            p_fb = (side_sign * (hwb + 0.026), yeb, zb)
            p_ft = (side_sign * (hwt + 0.026), yet, zt)
            p_rb = (side_sign * 0.036, rear_y - 0.04 * tb + 0.01, zb)
            p_rt = (side_sign * 0.036, rear_y - 0.04 * tt + 0.01, zt)
            tube_curve(f"BAA_X1_{sfx}_{bi}", [p_fb, p_rt], 0.025, M["dxb_truss_white"], parent=sg, bevel_res=3)
            tube_curve(f"BAA_X2_{sfx}_{bi}", [p_rb, p_ft], 0.025, M["dxb_truss_white"], parent=sg, bevel_res=3)
            # Horizontal floor-band transom + warm suite window glow!
            tube_curve(f"BAA_HBar_{sfx}_{bi}", [p_ft, p_rt], 0.020, M["dxb_truss_white"], parent=sg, bevel_res=2)
            # Subtle glowing warm hotel suite ribbon on the turquoise wing glass!
            mid_z = 0.5 * (zb + zt)
            tm = mid_z / z_h
            hwm, yem, _, _ = sail_params(tm)
            mx = side_sign * (hwm * 0.52 + 0.012)
            my = 0.5 * (yem + (rear_y - 0.04 * tm))
            ang_w = math.atan2((rear_y - 0.04 * tm) - yem, -side_sign * hwm)
            wlen = math.hypot(hwm, (rear_y - 0.04 * tm) - yem) * 0.68
            box_obj(f"BAA_SuiteLit_{sfx}_{bi}", (mx, my, mid_z), (wlen, 0.016, 0.055), M["window_lit_warm"], bevel=0.002, rotation=(0, 0, ang_w), parent=sg)

    # (e) Towering Rear Mast Spine & Spire peaking at z_world ≈ 3.56!
    cyl_obj("BAA_RearMast_Body", (0.0, rear_y, 1.56), 0.072, 3.12, M["dxb_truss_white"], vertices=14, radius2=0.044, parent=sg)
    cyl_obj("BAA_RearMast_Spire", (0.0, rear_y - 0.02, 3.14), 0.038, 0.34, M["pa_steel"], vertices=12, radius2=0.010, parent=sg)
    sphere_obj("BAA_Spire_Beacon", (0.0, rear_y - 0.02, 3.31), 0.028, M["cbd_led_gold"], subdivisions=2, parent=sg)

    # (f) Sky-High Cantilevered Circular Helipad with Crisp 'H' Marking (z_local = 2.36 -> z_world = 2.61)!
    _, _, yf_heli, _ = sail_params(0.85)
    heli_y = yf_heli - 0.22
    heli_z = 2.36
    cyl_obj("BAA_Helipad_Disc", (0.0, heli_y, heli_z), 0.22, 0.050, M["dxb_truss_white"], vertices=24, bevel=0.008, parent=sg)
    cyl_obj("BAA_Helipad_Pad",  (0.0, heli_y, heli_z + 0.026), 0.185, 0.010, M["dxb_helipad_green"], vertices=24, parent=sg)
    # Crisp white 'H' marking on top of the cantilevered helipad!
    box_obj("BAA_Heli_HL", (-0.050, heli_y, heli_z + 0.033), (0.024, 0.13, 0.008), M["dxb_sail_white"], bevel=0.002, parent=sg)
    box_obj("BAA_Heli_HR", ( 0.050, heli_y, heli_z + 0.033), (0.024, 0.13, 0.008), M["dxb_sail_white"], bevel=0.002, parent=sg)
    box_obj("BAA_Heli_HM", ( 0.000, heli_y, heli_z + 0.033), (0.110, 0.024, 0.008), M["dxb_sail_white"], bevel=0.002, parent=sg)
    # Twin diagonal structural support struts anchoring the cantilevered helipad to the sail!
    for sx in (-0.075, 0.075):
        tube_curve(f"BAA_HeliStrut_{sx:+.2f}", [(sx, yf_heli + 0.02, heli_z - 0.26), (sx, heli_y - 0.02, heli_z - 0.01)], 0.016, M["dxb_truss_white"], parent=sg, bevel_res=2)

    # (g) Sleek Cantilevered Skyview Restaurant Bar Pod crossing near the upper mast (z_local = 2.26)!
    box_obj("BAA_Skyview_Pod",  (0.0, 0.22, 2.26), (0.94, 0.16, 0.12), M["dxb_truss_white"], bevel=0.038, parent=sg)
    box_obj("BAA_Skyview_Glass", (0.0, 0.22, 2.26), (0.96, 0.10, 0.068), M["bamboo_glass"], bevel=0.014, parent=sg)
    box_obj("BAA_Skyview_LED",  (0.0, 0.14, 2.26), (0.82, 0.018, 0.022), M["cbd_led_gold"], bevel=0.004, parent=sg)

    return bg


# ---------------------------------------------------------------------------
# Hero Street Building: Al Fahidi Arabian Sandstone Souk & Barjeel Wind-Tower Café
# ---------------------------------------------------------------------------
def build_pointed_arch_opening(name, center, width, height, depth, frame_mat, glass_mat, trim_mat, parent):
    """Build a crisp Islamic pointed horseshoe arch surround + recessed warm glowing interior window."""
    ag = make_empty(name, location=center, parent=parent)
    # Recessed glowing interior panel
    box_obj(f"{name}_Glow", (0.0, 0.012, 0.0), (width * 0.78, depth * 0.6, height * 0.86), glass_mat, bevel=0.004, parent=ag)
    # Side slender columns
    col_x = width * 0.42
    box_obj(f"{name}_ColL", (-col_x, -0.006, -height * 0.08), (width * 0.16, depth, height * 0.80), frame_mat, bevel=0.008, parent=ag)
    box_obj(f"{name}_ColR", ( col_x, -0.006, -height * 0.08), (width * 0.16, depth, height * 0.80), frame_mat, bevel=0.008, parent=ag)
    # Pointed Islamic arch chevron spandrel crown (two angled stone-and-turquoise arch arms meeting at apex!)
    arm_len = width * 0.56
    box_obj(f"{name}_ArchL", (-width * 0.20, -0.010, height * 0.34), (arm_len, depth * 1.1, 0.065), frame_mat, bevel=0.008, rotation=(0, math.radians(-28), 0), parent=ag)
    box_obj(f"{name}_ArchR", ( width * 0.20, -0.010, height * 0.34), (arm_len, depth * 1.1, 0.065), frame_mat, bevel=0.008, rotation=(0, math.radians( 28), 0), parent=ag)
    # Turquoise & gold key-accent medallion above the pointed arch apex!
    box_obj(f"{name}_TrimL", (-width * 0.18, -0.018, height * 0.34), (arm_len * 0.82, depth * 0.4, 0.022), trim_mat, bevel=0.004, rotation=(0, math.radians(-28), 0), parent=ag)
    box_obj(f"{name}_TrimR", ( width * 0.18, -0.018, height * 0.34), (arm_len * 0.82, depth * 0.4, 0.022), trim_mat, bevel=0.004, rotation=(0, math.radians( 28), 0), parent=ag)
    return ag


def build_al_fahidi_souk_cafe(root, M):
    # Centered at (-0.26, -0.34, 0.0), W = 2.02, D = 1.02 -> x in [-1.27, +0.75], y in [-0.85, +0.17]
    # Awning, lanterns & café seating strictly y_world >= -1.07 (curb at y = -1.18)!
    sg = make_empty("Hero_AlFahidi_Souk_Cafe", location=(-0.26, -0.34, 0.0), parent=root)
    W, D = 2.02, 1.02
    H_g, H_u = 0.78, 0.84

    # 1. Warm Desert-Ochre Coral-Stone Heritage Body & Stepped Cornice Trim
    box_obj("DXB_Souk_Plinth", (0.0, 0.0, 0.06), (W + 0.06, D + 0.06, 0.12), M["dxb_ochre_dark"], bevel=0.015, parent=sg)
    box_obj("DXB_Souk_Ground", (0.0, 0.04, H_g / 2.0), (W, D - 0.08, H_g), M["dxb_coral_stone"], bevel=0.020, parent=sg)
    box_obj("DXB_Souk_MidBand", (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.072), M["dxb_sand_trim"], bevel=0.014, parent=sg)
    # Turquoise-and-gold Arabian geometric tile frieze band around all 4 sides!
    box_obj("DXB_Souk_TurqBand", (0.0, 0.0, H_g + 0.068), (W + 0.04, D + 0.04, 0.040), M["dxb_turquoise"], bevel=0.006, parent=sg)

    z_u = H_g + H_u / 2.0
    box_obj("DXB_Souk_Upper",   (0.0, 0.0, z_u), (W, D, H_u), M["dxb_coral_stone"], bevel=0.022, parent=sg)
    box_obj("DXB_Souk_TopBand", (0.0, 0.0, H_g + H_u + 0.025), (W + 0.10, D + 0.08, 0.075), M["dxb_sand_trim"], bevel=0.014, parent=sg)
    box_obj("DXB_Souk_GoldRim", (0.0, 0.0, H_g + H_u + 0.068), (W + 0.06, D + 0.04, 0.026), M["dxb_gold"], bevel=0.005, parent=sg)

    # Traditional Emirati protruding teak chandal roof-beam ends along the upper cornice!
    for ix in range(9):
        bx = -0.84 + ix * 0.21
        cyl_obj(f"DXB_ChandalF_{ix}", (bx, -D / 2.0 - 0.055, H_g + H_u - 0.04), 0.015, 0.14, M["dxb_teak"], vertices=8, rotation=(math.radians(90), 0, 0), parent=sg)
        cyl_obj(f"DXB_ChandalB_{ix}", (bx,  D / 2.0 + 0.055, H_g + H_u - 0.04), 0.015, 0.14, M["dxb_teak"], vertices=8, rotation=(math.radians(90), 0, 0), parent=sg)

    # 2. Ground Floor Pointed Islamic Horseshoe Arch Arcade & Shaded Souk Canopy
    build_pointed_arch_opening("DXB_Arch_L", (-0.60, -D / 2.0 + 0.04, 0.39), 0.54, 0.58, 0.07, M["dxb_sand_trim"], M["podium_glass"], M["dxb_turquoise"], sg)
    build_pointed_arch_opening("DXB_Arch_C", ( 0.00, -D / 2.0 + 0.04, 0.39), 0.46, 0.60, 0.07, M["dxb_sand_trim"], M["shop_interior"], M["dxb_gold"], sg)
    build_pointed_arch_opening("DXB_Arch_R", ( 0.60, -D / 2.0 + 0.04, 0.39), 0.54, 0.58, 0.07, M["dxb_sand_trim"], M["podium_glass"], M["dxb_turquoise"], sg)

    # Striped Desert-Ochre & Turquoise Canvas Souk Awning (outer edge y_local = -0.72 -> y_world = -1.06 >= -1.12!)
    for si in range(9):
        sx = -0.84 + si * 0.21
        amat = M["dxb_turquoise"] if si % 2 == 0 else M["dxb_sand_trim"]
        box_obj(f"DXB_Awning_{si}", (sx, -D / 2.0 - 0.10, H_g - 0.09), (0.205, 0.23, 0.038), amat, bevel=0.008, rotation=(math.radians(20), 0, 0), parent=sg)

    # Outdoor Arabian Souk Café Seating with Gleaming Brass Dallah Coffee Pots (clear of Ped_2 at (0.56, -1.06)!)
    for idx, tx in enumerate((-0.60, 0.06)):
        ty = -D / 2.0 - 0.13  # y_local = -0.64 -> y_world = -0.98
        cyl_obj(f"DXB_TableTop_{idx}", (tx, ty, 0.19), 0.105, 0.022, M["dxb_teak"], vertices=16, parent=sg)
        cyl_obj(f"DXB_TableLeg_{idx}", (tx, ty, 0.095), 0.020, 0.17, M["dxb_gold"], vertices=10, parent=sg)
        # Miniature gleaming brass Arabian Dallah coffee pot + golden dates platter
        cyl_obj(f"DXB_Dallah_{idx}", (tx - 0.028, ty, 0.236), 0.022, 0.066, M["dxb_gold"], vertices=12, radius2=0.012, parent=sg)
        cyl_obj(f"DXB_DatesPlate_{idx}", (tx + 0.036, ty, 0.212), 0.034, 0.012, M["dxb_turquoise"], vertices=12, parent=sg)
        for dx, smat in ((-0.130, M["dxb_turquoise"]), (0.130, M["dxb_metro_red"])):
            cyl_obj(f"DXB_Ottoman_{idx}_{dx:.2f}", (tx + dx, ty, 0.095), 0.044, 0.10, smat, vertices=12, parent=sg)

    # 3. Upper Floor Pointed Arch Mashrabiya Windows + Side Facade (facing Road B)
    for bi, bx in enumerate((-0.64, 0.0, 0.64)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        build_pointed_arch_opening(f"DXB_UArch_{bi}", (bx, -D / 2.0 - 0.005, z_u + 0.04), 0.36, 0.46, 0.045, M["dxb_sand_trim"], wmat, M["dxb_turquoise"], sg)
        # Teak mashrabiya lattice bars
        box_obj(f"DXB_MashV_{bi}", (bx, -D / 2.0 - 0.016, z_u + 0.01), (0.018, 0.014, 0.34), M["dxb_teak"], bevel=0.002, parent=sg)
        box_obj(f"DXB_MashH_{bi}", (bx, -D / 2.0 - 0.016, z_u + 0.02), (0.24, 0.014, 0.018), M["dxb_teak"], bevel=0.002, parent=sg)

    # Right Side Elevation facing Road B
    box_obj("DXB_SideWinU_Fr", (W / 2.0 + 0.008, 0.02, z_u + 0.04), (0.036, 0.40, 0.46), M["dxb_turquoise"], bevel=0.008, parent=sg)
    box_obj("DXB_SideWinU_Gl", (W / 2.0 + 0.018, 0.02, z_u + 0.04), (0.022, 0.32, 0.38), M["window_lit_warm"], bevel=0.004, parent=sg)
    box_obj("DXB_SideWinG_Gl", (W / 2.0 + 0.008, 0.04, 0.40), (0.032, 0.44, 0.46), M["podium_glass"], bevel=0.008, parent=sg)

    # 4. Crenellated Arabian Rooftop Parapet & Miniature Traditional Barjeel Wind-Tower!
    z_r = H_g + H_u + 0.07
    box_obj("DXB_Roof_Deck", (0.0, 0.0, z_r), (W - 0.10, D - 0.10, 0.05), M["dxb_ochre_dark"], bevel=0.010, parent=sg)
    # Traditional stepped desert-ochre rooftop parapet merlons along front & sides!
    for mx in (-0.86, -0.52, -0.18, 0.18, 0.52, 0.86):
        box_obj(f"DXB_MerlonF_{mx:.2f}", (mx, -D / 2.0 + 0.05, z_r + 0.11), (0.20, 0.09, 0.18), M["dxb_coral_stone"], bevel=0.012, parent=sg)
        box_obj(f"DXB_MerlonB_{mx:.2f}", (mx,  D / 2.0 - 0.05, z_r + 0.11), (0.20, 0.09, 0.18), M["dxb_coral_stone"], bevel=0.012, parent=sg)

    # Signature Traditional Emirati BARJEEL (Arabian Wind-Tower) rising proudly from left-rear roof corner!
    bg_w = make_empty("DXB_Barjeel_WindTower", location=(-0.50, 0.10, z_r), parent=sg)
    bw = 0.52
    bh = 0.72
    # 4 Corner piers creating the authentic open 4-sided wind-catching shaft!
    for cx in (-0.21, 0.21):
        for cy in (-0.21, 0.21):
            box_obj(f"Barjeel_Pier_{cx:.2f}_{cy:.2f}", (cx, cy, bh * 0.5), (0.11, 0.11, bh), M["dxb_coral_stone"], bevel=0.012, parent=bg_w)
    # Interior diagonal X-vent wind-catcher baffles catching desert breezes from all 4 directions!
    box_obj("Barjeel_Baffle1", (0.0, 0.0, bh * 0.5), (0.44, 0.045, bh * 0.88), M["dxb_ochre_dark"], bevel=0.006, rotation=(0, 0, math.radians(45)), parent=bg_w)
    box_obj("Barjeel_Baffle2", (0.0, 0.0, bh * 0.5), (0.44, 0.045, bh * 0.88), M["dxb_ochre_dark"], bevel=0.006, rotation=(0, 0, math.radians(-45)), parent=bg_w)
    # Warm glowing lantern core tucked subtly inside the Barjeel wind shaft
    box_obj("Barjeel_CoreGlow", (0.0, 0.0, bh * 0.48), (0.16, 0.16, 0.22), M["window_lit_soft"], bevel=0.006, parent=bg_w)
    # Traditional protruding teak poles sticking out of all 4 faces of the Barjeel!
    for pz in (0.34, 0.56):
        for offs in (-0.12, 0.12):
            cyl_obj(f"Barjeel_PoleX_{pz:.2f}_{offs:.2f}", (0.0, offs, pz), 0.014, bw + 0.26, M["dxb_teak"], vertices=8, rotation=(0, math.radians(90), 0), parent=bg_w)
            cyl_obj(f"Barjeel_PoleY_{pz:.2f}_{offs:.2f}", (offs, 0.0, pz), 0.014, bw + 0.26, M["dxb_teak"], vertices=8, rotation=(math.radians(90), 0, 0), parent=bg_w)
    # Stepped Barjeel crown cornice + turquoise-and-gold finial cap!
    box_obj("Barjeel_Crown1", (0.0, 0.0, bh + 0.04), (bw + 0.08, bw + 0.08, 0.08), M["dxb_sand_trim"], bevel=0.012, parent=bg_w)
    box_obj("Barjeel_Crown2", (0.0, 0.0, bh + 0.10), (bw - 0.06, bw - 0.06, 0.05), M["dxb_turquoise"], bevel=0.008, parent=bg_w)
    sphere_obj("Barjeel_Finial", (0.0, 0.0, bh + 0.16), 0.042, M["dxb_gold"], subdivisions=2, parent=bg_w)

    # 5. Crisp CoreText Signboards (ALL via sign_box — razor-sharp, non-mirrored!)
    sign_box("Sign_DXB_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.05), (1.24, 0.07, 0.32), M["dxb_main_sign"], M["dxb_gold"], face_axis="y", parent=sg)
    sign_box("Sign_DXB_Proj", (-W / 2.0 - 0.34, -D / 2.0 + 0.08, H_g + 0.48), (0.60, 0.072, 0.24), M["dxb_proj_sign"], M["dxb_gold"], face_axis="y", parent=sg)
    for bz in (H_g + 0.40, H_g + 0.56):
        box_obj(f"Sign_DXB_Brk_{bz:.2f}", (-W / 2.0 - 0.04, -D / 2.0 + 0.08, bz), (0.12, 0.026, 0.026), M["dxb_teak"], bevel=0.004, parent=sg)
    sign_box("Sign_DXB_Side", (W / 2.0 + 0.045, 0.08, H_g + 0.05), (0.07, 0.68, 0.25), M["dxb_side_sign"], M["dxb_gold"], face_axis="x", parent=sg)

    # 6. Complete 360° Back Elevation (Windows, Carved Teak Door, AC Units & AL FAHIDI Lane Plaque!)
    for bx in (-0.62, 0.0, 0.62):
        box_obj(f"DXB_BackWin_{bx:.2f}",  (bx, D / 2.0 + 0.012, z_u + 0.04), (0.28, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=sg)
        box_obj(f"DXB_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.030, z_u - 0.15), (0.34, 0.055, 0.036), M["dxb_sand_trim"], bevel=0.006, parent=sg)
    box_obj("DXB_Back_Door",     (0.0, D / 2.0 + 0.020, 0.34), (0.36, 0.04, 0.62), M["dxb_teak"], bevel=0.008, parent=sg)
    box_obj("DXB_Back_DoorTrim", (0.0, D / 2.0 + 0.014, 0.35), (0.42, 0.03, 0.66), M["dxb_sand_trim"], bevel=0.006, parent=sg)
    sign_box("Sign_DXB_Back", (0.26, D / 2.0 + 0.06, 0.82), (0.68, 0.065, 0.24), M["dxb_back_sign"], M["dxb_gold"], face_axis="y", parent=sg)
    for idx, ax in enumerate((-0.68, 0.68)):
        box_obj(f"DXB_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.42), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=sg)
        cyl_obj(f"DXB_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.42), 0.062, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=sg)

    # 7. Four Swaying Warm Arabian Brass Lanterns (Anim_Lantern_0..3, strictly y_world >= -1.04!)
    for i, lx in enumerate((-0.78, -0.26, 0.26, 0.78)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.12), parent=sg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["dxb_gold"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.095), 0.056, 0.108, M["lantern_red"], vertices=6, radius2=0.044, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.032), 0.052, 0.032, M["dxb_gold"], vertices=6, radius2=0.014, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.158), 0.040, 0.024, M["dxb_gold"], vertices=6, radius2=0.010, parent=lg)

    return sg


# ---------------------------------------------------------------------------
# Sculpted Arabian Date Palm Trees (`*_Frond_*` for WebGL Wind Sway!)
# ---------------------------------------------------------------------------
def build_date_palm(name, location, scale, M, parent, seed=1):
    """Lush Arabian Date Palm with ringed desert trunk, golden date clusters & 12 V-creased arching fronds."""
    rng = random.Random(seed)
    pg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit_Rim",  (0.0, 0.0, 0.035), (0.56 * scale, 0.56 * scale, 0.07), M["planter_stone"], bevel=0.012, parent=pg)
    box_obj(f"{name}_Pit_Soil", (0.0, 0.0, 0.045), (0.44 * scale, 0.44 * scale, 0.05), M["soil_dark"], bevel=0.005, parent=pg)

    h = 1.48 * scale
    lean_x = rng.uniform(-0.04, 0.05) * scale
    lean_y = rng.uniform(-0.03, 0.03) * scale
    trunk_pts = [
        (0.0, 0.0, 0.02),
        (lean_x * 0.35, lean_y * 0.35, h * 0.30),
        (lean_x * 0.78, lean_y * 0.78, h * 0.65),
        (lean_x, lean_y, h * 0.96),
    ]
    tube_curve(f"{name}_Trunk", trunk_pts, 0.088 * scale, M["palm_trunk"], parent=pg, bevel_res=5, radii=[1.12, 0.96, 0.84, 0.76])
    # Sculpted ringed date-palm bark collars + golden date clusters beneath crown!
    for ri in range(6):
        f = 0.16 + ri * 0.14
        rx = lean_x * f
        ry = lean_y * f
        cyl_obj(f"{name}_Ring_{ri}", (rx, ry, h * f), (0.095 - 0.020 * f) * scale, 0.042 * scale, M["palm_crown"], vertices=12, parent=pg)
    for di in range(4):
        da = (di / 4.0) * 2.0 * math.pi + 0.4
        dx = lean_x + math.cos(da) * 0.11 * scale
        dy = lean_y + math.sin(da) * 0.11 * scale
        sphere_obj(f"{name}_Dates_{di}", (dx, dy, h * 0.93), (0.048 * scale, 0.048 * scale, 0.068 * scale), M["date_gold"], subdivisions=2, parent=pg)

    # 12 layered V-creased arching Arabian Date Palm fronds (named *_Frond_* for WebGL breeze!)
    top = Vector((lean_x, lean_y, h * 1.00))
    for i in range(12):
        ang = (i / 12.0) * 2.0 * math.pi + 0.22
        is_upper = (i % 2 == 0)
        lift = (0.34 if is_upper else 0.16) * scale
        reach = (0.64 if is_upper else 0.62) * scale
        droop = (0.26 if is_upper else 0.42) * scale
        ca, sa = math.cos(ang), math.sin(ang)
        sx_dir, sy_dir = -sa, ca

        bm_f = bmesh.new()
        steps = 8
        prev = None
        for k in range(steps + 1):
            u = k / steps
            r_out = reach * u
            z_off = lift * math.sin(u * math.pi * 0.72) - droop * (u ** 2.1)
            cx = top.x + ca * r_out
            cy = top.y + sa * r_out
            cz = top.z + z_off
            half_w = math.sin(u * math.pi) * 0.112 * scale + 0.010 * scale
            v_dip = 0.028 * scale * math.sin(u * math.pi)
            thick = 0.013 * scale
            ring = [
                bm_f.verts.new((cx - sx_dir * half_w, cy - sy_dir * half_w, cz - v_dip)),
                bm_f.verts.new((cx, cy, cz + thick)),
                bm_f.verts.new((cx + sx_dir * half_w, cy + sy_dir * half_w, cz - v_dip)),
                bm_f.verts.new((cx, cy, cz - v_dip * 0.4 - thick)),
            ]
            if prev is not None:
                for m in range(4):
                    m2 = (m + 1) % 4
                    bm_f.faces.new([prev[m], prev[m2], ring[m2], ring[m]])
            else:
                bm_f.faces.new(list(reversed(ring)))
            if k == steps:
                bm_f.faces.new(ring)
            prev = ring
        bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
        create_mesh_object(f"{name}_Frond_{i}", bm_f, M["palm_frond"] if is_upper else M["palm_frond_hi"], parent=pg, smooth=True)

    return pg


# ---------------------------------------------------------------------------
# Dubai Street Features: Left AC Silver-Glass Shelter, Red 'M' Totem & Date Palms
# ---------------------------------------------------------------------------
def build_dubai_street_features(root, M):
    fg = make_empty("Dubai_Street_Features", parent=root)

    # 1. Sleek Air-Conditioned Silver-Glass Dubai RTA Bus Shelter on LEFT sidewalk (-2.42, -3.28)
    #    Compact pad 1.14 x 0.48 -> x in [-2.99, -1.85], y in [-3.52, -3.04]
    #    Completely clear of Greenbelt (x >= -1.78), Ped_0 (-3.45, -3.52) & Ped_1 (-0.92, -3.22)!
    shg = make_empty("DXB_AC_Bus_Shelter", location=(-2.42, -3.28, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.14, 0.48, 0.04), M["planter_stone"], bevel=0.010, parent=shg)
    # Iconic futuristic curved silver-metallic Dubai AC pod shell + cool glass side walls + RTA crimson fascia!
    box_obj("Shelter_RoofArch",  (0.0, -0.01, 0.88), (1.20, 0.56, 0.085), M["pa_steel"], bevel=0.036, parent=shg)
    box_obj("Shelter_RTABandF",  (0.0,  0.26, 0.87), (1.16, 0.048, 0.056), M["dxb_metro_red"], bevel=0.008, parent=shg)
    box_obj("Shelter_RTABandB",  (0.0, -0.27, 0.87), (1.16, 0.048, 0.056), M["dxb_metro_red"], bevel=0.008, parent=shg)
    box_obj("Shelter_ACPod",     (0.0, -0.02, 0.945), (0.64, 0.34, 0.055), M["pa_steel_dark"], bevel=0.014, parent=shg)
    # Twin side silver-glass AC enclosure panels
    for sx in (-0.54, 0.54):
        box_obj(f"Shelter_SideFrame_{sx:+.2f}", (sx, -0.02, 0.45), (0.048, 0.46, 0.84), M["pa_steel_dark"], bevel=0.012, parent=shg)
        box_obj(f"Shelter_SideGlass_{sx:+.2f}", (sx, -0.02, 0.46), (0.026, 0.36, 0.68), M["pa_glass"], bevel=0.004, parent=shg)
    # Back silver-and-dark-glass frame + dual-sided illuminated Dubai Metro/RTA Transit Map
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (0.98, 0.064, 0.72), M["pa_steel_dark"], bevel=0.014, parent=shg)
    box_obj("Shelter_BackTrimB",   (0.0, -0.232, 0.14), (0.94, 0.018, 0.12), M["pa_glass"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.164, 0.50), (0.82, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.236, 0.50), (0.82, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Sleek metallic AC waiting bench facing Road A (+Y)
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.76, 0.16, 0.036), M["metal_light"], bevel=0.008, parent=shg)
    for lx in (-0.28, 0.28):
        box_obj(f"Shelter_BenchLeg_{lx:+.2f}", (lx, 0.04, 0.09), (0.038, 0.12, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Dubai Metro Iconic Red-and-White 'M' Totem at (-2.05, -0.94)
    mg = make_empty("DXB_Metro_Totem", location=(-2.05, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["pa_steel"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["dxb_metro_red"], face_axis="y", parent=mg)

    # 3. Dubai Gold-Trimmed Cold-Drink Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["dxb_marble"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["dxb_turquoise"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Sculpted Arabian Date Palm Trees (completely clear of left shelter, lamps & pedestrians!)
    build_date_palm("Tree_DatePalm_LeftPlaza",   (-3.36, -0.15, 0.0), 0.96, M, fg, seed=9711)
    build_date_palm("Tree_DatePalm_RightFront",  ( 3.44, -3.32, 0.0), 0.88, M, fg, seed=9712)
    build_date_palm("Tree_DatePalm_RightAvenue", ( 3.44,  1.25, 0.0), 0.92, M, fg, seed=9713)

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_dubai_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_dubai_textures()
    M = create_dubai_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=971, bush_accent_mat=M["desert_bloom_pink"])
    build_burj_khalifa(root, M)
    build_burj_al_arab(root, M)
    build_al_fahidi_souk_cafe(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["dxb_metro_blue"],
        portal_accent_mat=M["dxb_metro_red"],
        flower_mats=[M["desert_bloom_pink"], M["desert_bloom_gold"], M["dxb_turquoise"]],
        seed=972,
    )
    build_dubai_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["dxb_gold"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Dubai Vehicles:
    #   - Cream-with-Red-Roof Dubai RTA Taxi (迪拜红顶出租车)
    #   - White-and-Gold Luxury Desert Shuttle Van (迪拜白金豪华接驳车)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["dxb_taxi_cream"],    M["dxb_taxi_red"],    M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["dxb_shuttle_white"], M["dxb_shuttle_gold"], M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.25, 2.10, 6.20), loc2=(1.62, 2.52, 4.65))

    setup_studio_and_export(
        root,
        city_slug="dubai",
        opts=opts,
        sky_top="#62a8e6",
        sky_mid="#cce3f5",
        sky_bot="#f7ebd6",
        ortho_scale=13.7,
        target_z=1.84,
    )


if __name__ == "__main__":
    build_dubai_diorama()
