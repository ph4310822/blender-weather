"""Singapore (新加坡) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Marina Bay Sands (滨海湾金沙) — 3 sculpted curving champagne-silver & tropical-sapphire glass
                hotel towers (Mat_PA_Glass) crowned by the unmistakable cantilevered curved SkyPark boat deck
                with turquoise rooftop infinity pool, tiny palm trees & glowing cyan/gold LED hull trim (z = 0..5.24)
  - Back-Right: Gardens by the Bay Supertree Grove (滨海湾花园超级树) — 2 dramatic flared hyperboloid bionic tree
                towers with magenta/purple steel lattice canopies, lush green vertical foliage, OCBC aerial skyway
                & glowing purple/cyan LED ribs (Mat_CBD_LED_Magenta / Mat_CBD_LED_Cyan, z = 0..3.44, y_max <= 2.30)
  - Front-Ctr:  Joo Chiat Pastel Peranakan Shophouse & Kopitiam (娘惹骑楼南洋咖啡店) — twin pastel mint & coral
                heritage bays with cream pilasters, louvered timber shutters, ornate cornice, covered five-foot way
                arcade, marble kopitiam tables & stools (y >= -1.12), 4 warm lanterns (Anim_Lantern_0..3), crisp
                CoreText signage (KOPI TIAM / 南洋茶室 / SINGAPORE / JOO CHIAT / MARINA) & 360° back kitchen wing
  - Elevated:   SMRT Elevated Train (white + emerald-green stripe) + vibrant magenta Bougainvillea viaduct planters
  - Street:     Red-white 'MRT' metro totem, tropical curved-canopy bus shelter on RIGHT (3.44, 1.08),
                tropical rain trees with vivid magenta bougainvillea, Royal-Blue ComfortDelGro Taxi (Anim_Car_Taxi)
                & White-Emerald SBS Mini-Shuttle (Anim_Car_KeiVan)

Outputs:
  models/singapore.blend, models/singapore.glb, models/singapore_preview.png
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
# Procedural Textures & Native CoreText Singapore Multilingual Signage
# ---------------------------------------------------------------------------
def generate_singapore_textures():
    textures = generate_common_textures(seed=6565, sidewalk_tint=(0.82, 0.81, 0.79))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): KOPI TIAM
    textures["sg_main_sign"] = make_cjk_sign_image(
        "Tex_SG_Main_Sign",
        "KOPI TIAM",
        bg_hex="#0c4c42",
        fg_hex="#ffe896",
        border_hex="#f0bc46",
        width=600,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 2. Left Projecting Vertical Nanyang Sign (Mat_PA_Sign): 南洋茶室
    textures["sg_vert_sign"] = make_cjk_sign_image(
        "Tex_SG_Vert_Sign",
        "南洋茶室",
        bg_hex="#b51e34",
        fg_hex="#fff0c6",
        border_hex="#f5c64e",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    # 3. Upper Right Singapore Neon (Mat_Neon_Cyan): SINGAPORE
    textures["sg_cyan_sign"] = make_cjk_sign_image(
        "Tex_SG_Cyan_Sign",
        "SINGAPORE",
        bg_hex="#0c2044",
        fg_hex="#68f5ff",
        border_hex="#32e2ff",
        width=540,
        height=144,
        vertical=False,
        font_style="sans",
    )
    # 4. Side Street Plaque facing Road B (Mat_Neon_Pink): JOO CHIAT
    textures["sg_side_sign"] = make_cjk_sign_image(
        "Tex_SG_Side_Sign",
        "JOO CHIAT",
        bg_hex="#a61c54",
        fg_hex="#fff4d8",
        border_hex="#ff86b4",
        width=500,
        height=144,
        vertical=False,
        font_style="sans",
    )
    # 5. Back 360° Plaque (Mat_Neon_Purple): MARINA
    textures["sg_back_sign"] = make_cjk_sign_image(
        "Tex_SG_Back_Sign",
        "MARINA",
        bg_hex="#341862",
        fg_hex="#fff2c8",
        border_hex="#c67eff",
        width=480,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 6. Singapore Red-White 'MRT' Metro Emblem (Mat_Metro_Logo)
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_SG_MRT",
        "MRT",
        bg_hex="#d61f2c",
        fg_hex="#ffffff",
        border_hex="#f7f7fa",
    )
    return textures


def create_singapore_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#bf7a48", soil_dark_hex="#5b473e", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Refine Marina Bay Sands & Supertree glass/steel (remove base datablocks first to avoid .001 rename!)
    for old_key in ("pa_glass", "pa_steel", "bamboo_glass"):
        bpy.data.materials.remove(M[old_key], do_unlink=True)
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#2c6894"),
        roughness=0.12,
        metallic=0.28,
        specular=0.84,
        coat=0.60,
    )
    M["pa_steel"] = make_mat(
        "Mat_PA_Steel",
        hex_col("#eae5d8"),
        roughness=0.22,
        metallic=0.66,
        specular=0.72,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#32709e"),
        roughness=0.13,
        metallic=0.25,
        specular=0.80,
        coat=0.55,
    )

    M.update({
        # Marina Bay Sands Champagne Hull, Turquoise Infinity Pool & Tropical Sandstone
        "mbs_champagne": make_mat("Mat_SG_MBS_Champagne", hex_col("#dfd6c2"), roughness=0.26, metallic=0.62, specular=0.68),
        "mbs_deck_wood": make_mat("Mat_SG_Deck_Wood", hex_col("#c2935e"), roughness=0.56, specular=0.22),
        "sg_pool_cyan": make_mat(
            "Mat_SG_Infinity_Pool",
            hex_col("#19cfd4"),
            roughness=0.10,
            metallic=0.08,
            specular=0.88,
            coat=0.70,
            emission_color=hex_col("#24e6eb"),
            emission_strength=1.1 if night_mode else 0.12,
        ),
        "sg_sandstone": make_mat("Mat_SG_Sandstone", hex_col("#d4cec2"), roughness=0.64, specular=0.20),

        # Gardens by the Bay Supertree Magenta-Purple Exoskeleton & Tropical Orchids
        "supertree_magenta": make_mat("Mat_SG_Supertree_Magenta", hex_col("#b8287c"), roughness=0.34, metallic=0.45, specular=0.56),
        "supertree_orchid": make_mat("Mat_SG_Supertree_Orchid", hex_col("#df4ca2"), roughness=0.38, metallic=0.32),
        "bougain_magenta": make_mat("Mat_SG_Bougain_Magenta", hex_col("#e02488"), roughness=0.46),
        "bougain_pink": make_mat("Mat_SG_Bougain_Pink", hex_col("#f558aa"), roughness=0.48),
        "bougain_coral": make_mat("Mat_SG_Bougain_Coral", hex_col("#f05a4c"), roughness=0.48),

        # Joo Chiat Pastel Peranakan Shophouse Palette
        "peranakan_mint": make_mat("Mat_SG_Mint", hex_col("#76d4be"), roughness=0.54, specular=0.20),
        "peranakan_coral": make_mat("Mat_SG_Coral", hex_col("#f29a86"), roughness=0.54, specular=0.20),
        "peranakan_cream": make_mat("Mat_SG_Cream", hex_col("#faf3e2"), roughness=0.56, specular=0.18),
        "peranakan_teal": make_mat("Mat_SG_Teal_Shutter", hex_col("#146e62"), roughness=0.48, specular=0.24),
        "peranakan_terra": make_mat("Mat_SG_Terra_Roof", hex_col("#ba4c34"), roughness=0.64, specular=0.20),
        "peranakan_gold": make_mat("Mat_SG_Gold_Trim", hex_col("#ebb842"), roughness=0.32, metallic=0.52),
        "kopi_marble": make_mat("Mat_SG_Marble", hex_col("#f4f0e8"), roughness=0.24, coat=0.45),

        # Signage (exact WebGL emissive contract names!)
        "sg_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#0c4c42"), roughness=0.24, emission_strength=em_sign, image=textures["sg_main_sign"], image_emission=True),
        "sg_vert_sign": make_mat("Mat_PA_Sign", hex_col("#b51e34"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["sg_vert_sign"], image_emission=True),
        "sg_cyan_sign": make_mat("Mat_Neon_Cyan", hex_col("#0c2044"), roughness=0.22, emission_strength=em_sign * 1.15, image=textures["sg_cyan_sign"], image_emission=True),
        "sg_side_sign": make_mat("Mat_Neon_Pink", hex_col("#a61c54"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["sg_side_sign"], image_emission=True),
        "sg_back_sign": make_mat("Mat_Neon_Purple", hex_col("#341862"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["sg_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#d61f2c"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Signature Vehicles
        "smrt_emerald": make_mat("Mat_SG_SMRT_Emerald", hex_col("#00964d"), roughness=0.24, metallic=0.14, coat=0.48),
        "mrt_red": make_mat("Mat_SG_MRT_Red", hex_col("#d61f2c"), roughness=0.26, coat=0.45),
        "comfort_blue": make_mat("Mat_SG_Comfort_Blue", hex_col("#144ec4"), roughness=0.22, coat=0.58),
        "comfort_sky": make_mat("Mat_SG_Comfort_Roof", hex_col("#2468e0"), roughness=0.22, coat=0.58),
        "sbs_green": make_mat("Mat_SG_SBS_Green", hex_col("#00964b"), roughness=0.24, coat=0.50),
        "sbs_white": make_mat("Mat_SG_SBS_White", hex_col("#f4f7f8"), roughness=0.26, coat=0.48),

        # Tropical Rain Tree Foliage
        "raintree_deep": make_mat("Mat_SG_RainTree_Deep", hex_col("#1f783c"), roughness=0.62),
        "raintree_lush": make_mat("Mat_SG_RainTree_Lush", hex_col("#3ca44e"), roughness=0.60),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Marina Bay Sands (滨海湾金沙 — 3 Curving Towers + SkyPark Boat Deck)
# ---------------------------------------------------------------------------
def build_mbs_curved_tower(name, x_off, z_bot, z_top, M, parent, seed=1):
    """Build one sculpted Marina Bay Sands leaning twin-blade curving glass hotel tower."""
    tg = make_empty(name, location=(x_off, 0.0, 0.0), parent=parent)
    w_x = 0.185  # sleek half-width along X for crisp sky gaps between all 3 towers!

    # Signature leaning curved front & back blades merging into a sleek upper tower!
    # For each height fraction t in [0..1]:
    #   Front (-Y) blade sweeps inward from y = -0.44 at base to y = -0.17 at top (dramatic MBS curve!)
    #   Back  (+Y) blade rises straighter from y = +0.34 at base to y = +0.17 at top
    n_seg = 10
    z_vals = [z_bot + (z_top - z_bot) * (k / n_seg) for k in range(n_seg + 1)]

    def front_y(t):
        return -0.44 * ((1.0 - t) ** 1.35) - 0.18 * (1.0 - ((1.0 - t) ** 1.35))

    def back_y(t):
        return 0.34 * ((1.0 - t) ** 0.90) + 0.18 * (1.0 - ((1.0 - t) ** 0.90))

    # Build sculpted front-blade & back-blade glass slabs + central recessed glass atrium!
    bm = bmesh.new()
    rings = []
    for k, zv in enumerate(z_vals):
        t = k / float(n_seg)
        yf = front_y(t)
        yb = back_y(t)
        rings.append([
            bm.verts.new((-w_x, yf, zv)),
            bm.verts.new(( w_x, yf, zv)),
            bm.verts.new(( w_x, yb, zv)),
            bm.verts.new((-w_x, yb, zv)),
        ])
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    for k in range(n_seg):
        a, b = rings[k], rings[k + 1]
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new([a[i], a[j], b[j], b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_GlassBody", bm, M["pa_glass"], parent=tg, smooth=False)

    # Recessed dark-blue atrium canyon slit visible on the +X / -X sides in the lower half!
    for sx in (-1.0, 1.0):
        pts_slit_f = [(sx * (w_x + 0.014), front_y(k / n_seg) + 0.04, z_vals[k]) for k in range(n_seg + 1)]
        pts_slit_b = [(sx * (w_x + 0.014), back_y(k / n_seg) - 0.04, z_vals[k]) for k in range(n_seg + 1)]
        tube_curve(f"{name}_EdgeF_{sx:.0f}", pts_slit_f, 0.022, M["pa_steel"], parent=tg, bevel_res=3)
        tube_curve(f"{name}_EdgeB_{sx:.0f}", pts_slit_b, 0.022, M["pa_steel"], parent=tg, bevel_res=3)

    # Signature vertical champagne-silver mullions on front (-Y) and back (+Y) curving faces!
    for mx in (-0.11, 0.0, 0.11):
        pts_f = [(mx, front_y(k / n_seg) - 0.010, z_vals[k]) for k in range(n_seg + 1)]
        pts_b = [(mx, back_y(k / n_seg) + 0.010, z_vals[k]) for k in range(n_seg + 1)]
        tube_curve(f"{name}_RibF_{mx:.2f}", pts_f, 0.012, M["mbs_champagne"], parent=tg, bevel_res=2)
        tube_curve(f"{name}_RibB_{mx:.2f}", pts_b, 0.012, M["mbs_champagne"], parent=tg, bevel_res=2)

    # Horizontal hotel balcony floor bands & glowing warm hotel windows!
    rng = random.Random(seed)
    for k in range(1, n_seg):
        t = k / float(n_seg)
        zv = z_vals[k]
        yf = front_y(t)
        yb = back_y(t)
        ym = 0.5 * (yf + yb)
        yd = yb - yf
        # Subtle champagne horizontal floor slab trim
        box_obj(f"{name}_Floor_{k}", (0.0, ym, zv), (w_x * 2.0 + 0.032, yd + 0.022, 0.028), M["mbs_champagne"], bevel=0.004, parent=tg)
        # Warm glowing hotel room balcony strip
        if rng.random() < 0.78:
            wmat = M["window_lit_warm"] if k % 2 == 0 else M["window_lit_soft"]
            box_obj(f"{name}_WinF_{k}", (0.0, yf - 0.008, zv - 0.15), (w_x * 1.66, 0.012, 0.072), wmat, bevel=0.002, parent=tg)
            box_obj(f"{name}_WinB_{k}", (0.0, yb + 0.008, zv - 0.15), (w_x * 1.66, 0.012, 0.072), wmat, bevel=0.002, parent=tg)
            # Side glowing atrium slit window on lower half
            if k <= 5:
                box_obj(f"{name}_AtriumR_{k}", ( w_x + 0.008, ym, zv - 0.15), (0.012, yd * 0.42, 0.090), M["podium_glass"], bevel=0.002, parent=tg)
                box_obj(f"{name}_AtriumL_{k}", (-w_x - 0.008, ym, zv - 0.15), (0.012, yd * 0.42, 0.090), M["podium_glass"], bevel=0.002, parent=tg)

    return tg


def build_skypark_boat_deck(M, parent):
    """Build the unmistakable cantilevered curved Marina Bay Sands SkyPark boat deck + infinity pool + palms!"""
    sg = make_empty("MBS_SkyPark_Boat", location=(0.0, 0.0, 4.54), parent=parent)

    # Lofted sculpted boat-hull stations along X from stern (-1.06) to cantilevered prow (+1.54)!
    # (x, half_width_y, z_bottom, z_top)
    stations = [
        (-1.06, 0.14, 0.14, 0.34),   # Stern rounded tip
        (-0.84, 0.28, 0.04, 0.34),   # Above Tower 1
        (-0.34, 0.34, 0.00, 0.34),   # Between T1-T2
        ( 0.00, 0.35, 0.00, 0.34),   # Above Tower 2
        ( 0.56, 0.34, 0.00, 0.34),   # Above Tower 3
        ( 0.96, 0.30, 0.05, 0.35),   # Start of dramatic cantilever!
        ( 1.30, 0.21, 0.14, 0.37),   # Sleek upward-rocking cantilevered hull
        ( 1.54, 0.08, 0.24, 0.39),   # Iconic pointed observation deck prow!
    ]
    bm = bmesh.new()
    rings = []
    for x, hy, zb, zt in stations:
        # 6-point sleek tapered boat hull cross-section (narrower keel at bottom, wide deck at top!)
        hy_b = hy * 0.72
        rings.append([
            bm.verts.new((x, -hy_b, zb)),
            bm.verts.new((x,  hy_b, zb)),
            bm.verts.new((x,  hy,   zb + (zt - zb) * 0.52)),
            bm.verts.new((x,  hy,   zt)),
            bm.verts.new((x, -hy,   zt)),
            bm.verts.new((x, -hy,   zb + (zt - zb) * 0.52)),
        ])
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(6):
            kn = (k + 1) % 6
            bm.faces.new([a[k], a[kn], b[kn], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("MBS_SkyPark_Hull", bm, M["pa_steel"], parent=sg, smooth=False)

    # Glowing Cyan & Gold SkyPark Hull LED Trim Bands along both front & back curved flanks!
    for side_s, sfx in ((-1.0, "F"), (1.0, "B")):
        pts_cyan = [(x, side_s * (hy + 0.014), zt - 0.04) for (x, hy, zb, zt) in stations]
        pts_gold = [(x, side_s * (hy * 0.88 + 0.012), zb + (zt - zb) * 0.38) for (x, hy, zb, zt) in stations]
        tube_curve(f"MBS_SkyLED_Cyan_{sfx}", pts_cyan, 0.015, M["cbd_led_cyan"], parent=sg, bevel_res=2)
        tube_curve(f"MBS_SkyLED_Gold_{sfx}", pts_gold, 0.013, M["cbd_led_gold"], parent=sg, bevel_res=2)

    # Rooftop Timber Sun-Deck + Signature Turquoise Infinity Pool + Tiny Sculpted Rooftop Palm Trees!
    box_obj("MBS_SunDeck",      ( 0.06, 0.0, 0.352), (2.06, 0.54, 0.024), M["mbs_deck_wood"], bevel=0.008, parent=sg)
    box_obj("MBS_InfinityPool", (-0.06, -0.05, 0.368), (1.42, 0.24, 0.022), M["sg_pool_cyan"], bevel=0.005, parent=sg)
    # White poolside loungers lined along the infinity pool edge
    for li in range(5):
        lx = -0.58 + li * 0.28
        box_obj(f"MBS_Lounger_{li}", (lx, 0.14, 0.380), (0.09, 0.14, 0.024), M["sbs_white"], bevel=0.005, parent=sg)
    # Glowing rooftop bar canopy at stern + glass observation parapet on prow
    box_obj("MBS_SkyBar_Roof", (-0.72, 0.04, 0.48), (0.34, 0.32, 0.036), M["mbs_champagne"], bevel=0.008, parent=sg)
    box_obj("MBS_SkyBar_Glow", (-0.72, 0.04, 0.41), (0.24, 0.22, 0.10), M["window_lit_warm"], bevel=0.005, parent=sg)

    # 5 Tiny Sculpted SkyPark Rooftop Palm Trees (iconic silhouette on top of the boat deck!)
    palm_locs = [(-0.88, 0.10), (-0.42, 0.18), (0.14, 0.18), (0.68, 0.14), (1.06, 0.04)]
    for pi, (px, py) in enumerate(palm_locs):
        pz_base = 0.365 if px < 0.90 else 0.380
        cyl_obj(f"MBS_PalmTrunk_{pi}", (px, py, pz_base + 0.12), 0.016, 0.24, M["tree_bark"], vertices=8, radius2=0.011, parent=sg)
        for fi in range(5):
            ang = (fi / 5.0) * 2.0 * math.pi + pi * 0.5
            fx, fy = math.cos(ang) * 0.11, math.sin(ang) * 0.11
            pts_f = [(px, py, pz_base + 0.23), (px + fx * 0.65, py + fy * 0.65, pz_base + 0.28), (px + fx, py + fy, pz_base + 0.21)]
            tube_curve(f"MBS_PalmFrond_{pi}_{fi}", pts_f, 0.013, M["raintree_lush"], parent=sg, bevel_res=2)

    return sg


def build_marina_bay_sands(root, M):
    # Centered at (-2.36, 1.18, 0.0), rotated +32° around Z for crisp separation of all 3 towers + dramatic SkyPark prow!
    mg = make_empty("Landmark_Marina_Bay_Sands", location=(-2.36, 1.18, 0.0), parent=root)
    mg.rotation_euler = (0.0, 0.0, math.radians(32.0))

    # 1. Waterfront Shoppes Podium & Reflective Marina Promenade Pool (z = 0..0.38)
    box_obj("MBS_Waterfront_Base", (0.0, 0.0, 0.055), (2.06, 0.96, 0.11), M["sg_sandstone"], bevel=0.018, parent=mg)
    box_obj("MBS_Podium_Main",     (0.0, 0.0, 0.24),  (1.96, 0.86, 0.28), M["mbs_champagne"], bevel=0.018, parent=mg)
    box_obj("MBS_Podium_GlassF",   (0.0, -0.435, 0.23), (1.72, 0.025, 0.20), M["podium_glass"], bevel=0.005, parent=mg)
    box_obj("MBS_Podium_GlassB",   (0.0,  0.435, 0.23), (1.72, 0.025, 0.20), M["podium_glass"], bevel=0.005, parent=mg)
    # Shimmering waterfront lagoon strip along front edge
    box_obj("MBS_Marina_Lagoon",   (0.0, -0.49, 0.095), (1.88, 0.10, 0.028), M["sg_pool_cyan"], bevel=0.004, parent=mg)

    # 2. Three Sculpted Curving Hotel Towers (x = -0.66, 0.0, +0.66, z = 0.38..4.56)
    for ti, tx in enumerate((-0.66, 0.0, 0.66)):
        build_mbs_curved_tower(f"MBS_Tower_{ti + 1}", tx, 0.38, 4.56, M, mg, seed=650 + ti)

    # 3. Cantilevered Curved SkyPark Boat Deck + Infinity Pool + Palm Trees (z = 4.54..5.24)!
    build_skypark_boat_deck(M, mg)

    return mg


# ---------------------------------------------------------------------------
# Landmark #2: Gardens by the Bay Supertree Grove (滨海湾花园超级树)
# ---------------------------------------------------------------------------
def build_single_supertree(name, loc_xy, total_h, canopy_r, waist_r, base_r, M, parent, seed=1):
    """Build a sculpted flared hyperboloid Gardens by the Bay Supertree with magenta steel lattice, lush foliage & LED ribs."""
    stg = make_empty(name, location=(loc_xy[0], loc_xy[1], 0.0), parent=parent)
    rng = random.Random(seed)

    # Height profile curve for the unmistakable flared bionic Supertree hyperboloid silhouette!
    def tree_radius(t):
        if t < 0.56:
            # Gentle inward taper from base mound to slender waist
            u = t / 0.56
            return base_r * (1.0 - u) + waist_r * u
        else:
            # Dramatic exponential flare outward into the iconic inverted-umbrella bionic canopy!
            u = (t - 0.56) / 0.44
            return waist_r + (canopy_r - waist_r) * (u ** 1.75)

    # 1. Lush Green Vertical Living-Wall Concrete/Foliage Core Trunk (z = 0.22 .. total_h * 0.88)
    z0 = 0.22
    z_top = total_h
    n_s = 12
    for si in range(n_s - 1):
        t0 = si / float(n_s)
        t1 = (si + 1) / float(n_s)
        za = z0 + (z_top - z0) * t0
        zb = z0 + (z_top - z0) * t1
        ra = tree_radius(t0) * 0.72
        rb = tree_radius(t1) * 0.72
        cmat = M["raintree_deep"] if si % 2 == 0 else M["raintree_lush"]
        if t0 < 0.78:
            cyl_obj(f"{name}_Core_{si}", (0.0, 0.0, 0.5 * (za + zb)), ra, zb - za + 0.02, cmat, vertices=16, radius2=rb, parent=stg)

    # Organic vertical garden foliage puffs & vivid magenta orchids clinging along the living trunk!
    for fi in range(18):
        tf = 0.08 + (fi / 18.0) * 0.62
        zf = z0 + (z_top - z0) * tf
        ang = fi * 2.15 + rng.uniform(-0.2, 0.2)
        rf = tree_radius(tf) * 0.78
        rad = rng.uniform(0.065, 0.115) * (canopy_r / 0.58)
        fmat = M["raintree_lush"] if fi % 3 != 0 else M["bougain_magenta"]
        sphere_obj(f"{name}_Vine_{fi}", (math.cos(ang) * rf, math.sin(ang) * rf, zf), (rad, rad, rad * 1.15), fmat, subdivisions=2, parent=stg)

    # 2. Flared Magenta-Purple Steel Exoskeleton Lattice Ribs (12 sweeping hyperboloid ribs!)
    n_ribs = 12
    for ri in range(n_ribs):
        ang = (ri / float(n_ribs)) * 2.0 * math.pi
        pts = []
        for k in range(11):
            tk = k / 10.0
            zk = z0 + (z_top - z0) * tk
            rk = tree_radius(tk)
            # Subtle graceful bionic twist along the upper flare
            twist = ang + (0.28 * (tk ** 1.6))
            pts.append((math.cos(twist) * rk, math.sin(twist) * rk, zk))
        # Alternate solid magenta steel exoskeleton with glowing magenta/cyan LED canopy ribs!
        if ri % 3 == 0:
            rmat = M["cbd_led_magenta"]
            rad_r = 0.017
        elif ri % 3 == 1:
            rmat = M["supertree_magenta"]
            rad_r = 0.019
        else:
            rmat = M["cbd_led_cyan"]
            rad_r = 0.015
        tube_curve(f"{name}_Rib_{ri}", pts, rad_r, rmat, parent=stg, bevel_res=2)

    # 3. Concentric Structural Steel Rings + Bold Magenta Halo + Glowing LED Halo + Solar Glass Crown Core!
    for r_idx, tr in enumerate((0.28, 0.54, 0.74, 0.88, 0.96, 1.00)):
        zr = z0 + (z_top - z0) * tr
        rr = tree_radius(tr) + 0.01
        ring_pts = [(math.cos((k / 20.0) * 2.0 * math.pi) * rr, math.sin((k / 20.0) * 2.0 * math.pi) * rr, zr) for k in range(21)]
        if r_idx == 5:
            rmat = M["cbd_led_magenta"]
            r_rad = 0.022
        elif r_idx == 4:
            rmat = M["supertree_magenta"]
            r_rad = 0.024
        elif r_idx == 3:
            rmat = M["cbd_led_cyan"]
            r_rad = 0.018
        else:
            rmat = M["supertree_magenta"] if r_idx % 2 == 0 else M["supertree_orchid"]
            r_rad = 0.016
        tube_curve(f"{name}_Ring_{r_idx}", ring_pts, r_rad, rmat, parent=stg, bevel_res=2)

    # Flared bionic canopy glass solar-collector dish & glowing night crown core!
    cyl_obj(f"{name}_SolarCrown", (0.0, 0.0, z_top - 0.14), canopy_r * 0.45, 0.16, M["bamboo_glass"], vertices=18, radius2=canopy_r * 0.76, parent=stg)
    cyl_obj(f"{name}_CrownGlow",  (0.0, 0.0, z_top - 0.04), canopy_r * 0.52, 0.055, M["bamboo_crown"], vertices=18, parent=stg)

    return stg


def build_supertree_grove(root, M):
    # Centered at (0.34, 1.50, 0.0), mound 1.44 x 1.38 -> y_max = 2.19 <= 2.42 (clear of viaduct & Road B!)
    gg = make_empty("Landmark_Supertree_Grove", location=(0.34, 1.50, 0.0), parent=root)

    # 1. Lush Gardens by the Bay Terraced Botanical Mound & Reflection Pool (z = 0..0.30)
    box_obj("GBB_Base_Stone", (0.0, 0.0, 0.065), (1.44, 1.38, 0.13), M["sg_sandstone"], bevel=0.022, parent=gg)
    box_obj("GBB_Garden_Bed", (0.0, 0.0, 0.16),  (1.28, 1.22, 0.10), M["lawn_green"], bevel=0.020, parent=gg)
    # Turquoise garden reflection pond tucked along front-left edge
    box_obj("GBB_Pond", (-0.28, -0.44, 0.14), (0.64, 0.24, 0.03), M["sg_pool_cyan"], bevel=0.005, parent=gg)
    # Lush tropical garden shrubs & vivid magenta bougainvillea around the mound
    garden_shrubs = [
        (-0.52, -0.18, 0.26, 0.14, M["raintree_deep"]), (-0.54, 0.28, 0.27, 0.13, M["bougain_magenta"]),
        ( 0.10, -0.48, 0.25, 0.12, M["raintree_lush"]), ( 0.48, -0.46, 0.26, 0.13, M["bougain_pink"]),
        ( 0.54,  0.34, 0.26, 0.13, M["raintree_deep"]), ( 0.16,  0.48, 0.26, 0.12, M["bougain_coral"]),
    ]
    for si, (sx, sy, sz, r, smat) in enumerate(garden_shrubs):
        sphere_obj(f"GBB_Shrub_{si}", (sx, sy, sz), (r * 1.15, r * 1.05, r * 0.85), smat, subdivisions=2, parent=gg)

    # 2. Two Sculpted Flared Hyperboloid Supertrees!
    # Main tall Supertree at (-0.22, +0.14): canopy_r = 0.60 -> y_max_world = 1.50 + 0.14 + 0.60 = 2.24 <= 2.45!
    build_single_supertree("Supertree_Main", (-0.22, 0.14), total_h=3.42, canopy_r=0.60, waist_r=0.14, base_r=0.25, M=M, parent=gg, seed=651)
    # Companion Supertree at (+0.36, -0.18): canopy_r = 0.46 -> x_max_world = 0.34 + 0.36 + 0.46 = 1.16 < 1.30!
    build_single_supertree("Supertree_Twin", ( 0.36, -0.18), total_h=2.76, canopy_r=0.46, waist_r=0.115, base_r=0.20, M=M, parent=gg, seed=652)

    # 3. Elevated OCBC Aerial Skyway curving gracefully between the two Supertree trunks at z = 1.68!
    sky_pts = [
        (-0.22,  0.14, 1.68),
        ( 0.02, -0.16, 1.64),
        ( 0.20, -0.24, 1.66),
        ( 0.36, -0.18, 1.70),
    ]
    tube_curve("GBB_Skyway_Deck", sky_pts, 0.045, M["pa_steel"], parent=gg, bevel_res=3)
    tube_curve("GBB_Skyway_LED", [(p[0], p[1], p[2] + 0.048) for p in sky_pts], 0.014, M["cbd_led_cyan"], parent=gg, bevel_res=2)

    return gg


# ---------------------------------------------------------------------------
# Hero Street Building: Joo Chiat Pastel Peranakan Shophouse (娘惹骑楼南洋咖啡店)
# ---------------------------------------------------------------------------
def build_peranakan_shophouse(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.12, D = 1.08 -> front y = -0.76, back y = +0.32
    # All awnings, lanterns, kopitiam tables & stools strictly inside y >= -1.12 (curb = -1.18)!
    hg = make_empty("Hero_Peranakan_Shophouse", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.12, 1.08
    H_g, H_u = 0.80, 0.90

    # 1. Ground Floor Five-Foot Way (五脚基) Covered Arcade & Glowing Kopitiam!
    # Twin pastel cores (left mint bay, right coral bay) recessed behind the covered arcade walkway
    box_obj("SG_Ground_Mint",  (-W * 0.25, 0.12, H_g / 2.0), (W * 0.50 - 0.04, D - 0.28, H_g), M["peranakan_mint"], bevel=0.016, parent=hg)
    box_obj("SG_Ground_Coral", ( W * 0.25, 0.12, H_g / 2.0), (W * 0.50 - 0.04, D - 0.28, H_g), M["peranakan_coral"], bevel=0.016, parent=hg)

    # Warm glowing Kopitiam shopfront counter windows & swinging half-doors (pintu pagar)
    box_obj("SG_Kopi_WinL", (-0.52, -0.27, 0.41), (0.66, 0.04, 0.54), M["shop_interior"], bevel=0.006, parent=hg)
    box_obj("SG_Kopi_WinR", ( 0.52, -0.27, 0.41), (0.66, 0.04, 0.54), M["podium_glass"], bevel=0.006, parent=hg)
    box_obj("SG_Kopi_Door", ( 0.00, -0.28, 0.36), (0.30, 0.04, 0.62), M["peranakan_teal"], bevel=0.006, parent=hg)
    box_obj("SG_Kopi_DoorGl", (0.00, -0.295, 0.44), (0.20, 0.022, 0.34), M["shop_interior"], bevel=0.004, parent=hg)

    # 4 Classical Peranakan Five-Foot Way Arcade Columns with Ornate Ceramic Dado Bases!
    dado_mats = [M["peranakan_teal"], M["peranakan_coral"], M["peranakan_mint"], M["peranakan_gold"]]
    for idx, px in enumerate((-0.96, -0.32, 0.32, 0.96)):
        box_obj(f"SG_ArcadeCol_{idx}",  (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["peranakan_cream"], bevel=0.014, parent=hg)
        box_obj(f"SG_ArcadeBase_{idx}", (px, -D / 2.0 + 0.08, 0.11), (0.175, 0.175, 0.22), dado_mats[idx % len(dado_mats)], bevel=0.010, parent=hg)
        box_obj(f"SG_ArcadeCap_{idx}",  (px, -D / 2.0 + 0.08, H_g - 0.06), (0.18, 0.18, 0.07), M["peranakan_gold"], bevel=0.008, parent=hg)

    # Tropical Striped Mint & Cream Canvas Shade Awning (y_local = -0.73 -> y_world = -0.95 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["peranakan_teal"] if si % 2 == 0 else M["peranakan_cream"]
        box_obj(f"SG_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.08), (0.27, 0.22, 0.040), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Outdoor Marble-Top Kopitiam Tables + Traditional Stools + Kopi Cups (strictly y_world = -0.90 >= -1.12!)
    for idx, tx in enumerate((-0.62, 0.44)):
        ty = -D / 2.0 - 0.14  # y_local = -0.68 -> y_world = -0.90
        cyl_obj(f"SG_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.022, M["kopi_marble"], vertices=16, parent=hg)
        cyl_obj(f"SG_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["wood_dark"], vertices=10, parent=hg)
        # Signature Nanyang Kopi cup + Kaya Toast plate
        cyl_obj(f"SG_KopiCup_{idx}", (tx - 0.032, ty, 0.228), 0.020, 0.044, M["peranakan_teal"], vertices=12, parent=hg)
        box_obj(f"SG_KayaToast_{idx}", (tx + 0.034, ty, 0.218), (0.048, 0.040, 0.020), M["peranakan_gold"], bevel=0.005, parent=hg)
        for dx, smat in ((-0.130, M["stool_red"]), (0.130, M["peranakan_teal"])):
            cyl_obj(f"SG_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=hg)

    # 2. Upper Floor: Twin-Bay Pastel Peranakan Facade (Mint Left + Coral Right) with Louvered Timber Shutters!
    z_u = H_g + H_u / 2.0
    box_obj("SG_Upper_Mint",  (-W * 0.25, 0.04, z_u), (W * 0.50, D - 0.08, H_u), M["peranakan_mint"], bevel=0.018, parent=hg)
    box_obj("SG_Upper_Coral", ( W * 0.25, 0.04, z_u), (W * 0.50, D - 0.08, H_u), M["peranakan_coral"], bevel=0.018, parent=hg)
    # Crisp Cream Classical Stringcourses & Dividing Pilasters
    box_obj("SG_Mid_Cornice", (0.0, 0.0, H_g + 0.03), (W + 0.10, D + 0.08, 0.075), M["peranakan_cream"], bevel=0.014, parent=hg)
    box_obj("SG_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.03), (W + 0.12, D + 0.10, 0.085), M["peranakan_cream"], bevel=0.016, parent=hg)
    for px in (-W / 2.0 + 0.03, 0.0, W / 2.0 - 0.03):
        box_obj(f"SG_Pilaster_{px:.2f}", (px, -D / 2.0 + 0.01, z_u), (0.095, 0.07, H_u + 0.04), M["peranakan_cream"], bevel=0.010, parent=hg)

    # Four Iconic Peranakan Louvered Timber Shutter Windows + Fanlight Transoms!
    win_specs = [
        (-0.74, M["peranakan_coral"], M["window_lit_warm"]),
        (-0.28, M["peranakan_coral"], M["window_lit_soft"]),
        ( 0.28, M["peranakan_teal"],  M["window_lit_warm"]),
        ( 0.74, M["peranakan_teal"],  M["window_lit_soft"]),
    ]
    for wi, (wx, shut_mat, wmat) in enumerate(win_specs):
        # Cream classical surround & sill
        box_obj(f"SG_WinFrame_{wi}", (wx, -D / 2.0 + 0.01, z_u + 0.02), (0.34, 0.042, 0.54), M["peranakan_cream"], bevel=0.008, parent=hg)
        box_obj(f"SG_WinGlass_{wi}", (wx, -D / 2.0 - 0.006, z_u + 0.02), (0.22, 0.022, 0.44), wmat, bevel=0.004, parent=hg)
        # Signature open louvered wooden shutters flanking each window!
        for sd in (-1.0, 1.0):
            box_obj(f"SG_Shutter_{wi}_{sd:.0f}", (wx + sd * 0.145, -D / 2.0 - 0.022, z_u + 0.02), (0.075, 0.026, 0.46), shut_mat, bevel=0.005, parent=hg)
        # Ornamental Peranakan arched stucco fanlight & gold keystone above window!
        cyl_obj(f"SG_Fanlight_{wi}", (wx, -D / 2.0 - 0.004, z_u + 0.29), 0.11, 0.034, M["peranakan_cream"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)
        sphere_obj(f"SG_Keystone_{wi}", (wx, -D / 2.0 - 0.022, z_u + 0.34), 0.028, M["peranakan_gold"], subdivisions=2, parent=hg)

    # Right Side Elevation facing Road B (Coral bay with emerald louvered shutters!)
    box_obj("SG_SideWin_U", (W / 2.0 + 0.008, 0.06, z_u + 0.02), (0.036, 0.42, 0.50), M["peranakan_cream"], bevel=0.008, parent=hg)
    box_obj("SG_SideGl_U",  (W / 2.0 + 0.020, 0.06, z_u + 0.02), (0.022, 0.28, 0.40), M["window_lit_warm"], bevel=0.004, parent=hg)
    for dy in (-0.17, 0.17):
        box_obj(f"SG_SideShut_{dy:.2f}", (W / 2.0 + 0.024, 0.06 + dy, z_u + 0.02), (0.024, 0.08, 0.42), M["peranakan_teal"], bevel=0.004, parent=hg)
    box_obj("SG_SideWin_G", (W / 2.0 - 0.02, 0.10, 0.42), (0.038, 0.44, 0.46), M["podium_glass"], bevel=0.006, parent=hg)

    # 3. Ornate Stepped Peranakan Facade Parapet Gables + Pitched Terracotta Nanyang Tiled Roof!
    z_r = H_g + H_u + 0.07
    # Twin sculpted ornate Peranakan stepped crest gables along front facade!
    for gx, gmat in ((-W * 0.25, M["peranakan_mint"]), (W * 0.25, M["peranakan_coral"])):
        box_obj(f"SG_ParapetBase_{gx:.2f}", (gx, -D / 2.0 + 0.03, z_r + 0.10), (W * 0.48, 0.10, 0.20), gmat, bevel=0.012, parent=hg)
        box_obj(f"SG_ParapetTrim_{gx:.2f}", (gx, -D / 2.0 + 0.03, z_r + 0.21), (W * 0.49, 0.12, 0.045), M["peranakan_cream"], bevel=0.008, parent=hg)
        cyl_obj(f"SG_GableArch_{gx:.2f}",   (gx, -D / 2.0 + 0.03, z_r + 0.22), 0.24, 0.11, M["peranakan_cream"], vertices=16, rotation=(math.radians(90), 0, 0), parent=hg)
        sphere_obj(f"SG_GableJewel_{gx:.2f}", (gx, -D / 2.0 - 0.03, z_r + 0.28), 0.042, M["peranakan_gold"], subdivisions=2, parent=hg)

    # Pitched terracotta Chinese-Malay tiled roof tucked cleanly behind the twin heritage gables
    bm_r = bmesh.new()
    rx_h, ry_h = W / 2.0 + 0.04, D / 2.0 + 0.04
    ridge_h = 0.34
    v0 = bm_r.verts.new((-rx_h, -ry_h + 0.10, z_r))
    v1 = bm_r.verts.new(( rx_h, -ry_h + 0.10, z_r))
    v2 = bm_r.verts.new(( rx_h,  ry_h, z_r))
    v3 = bm_r.verts.new((-rx_h,  ry_h, z_r))
    v4 = bm_r.verts.new((-rx_h,  0.08, z_r + ridge_h))
    v5 = bm_r.verts.new(( rx_h,  0.08, z_r + ridge_h))
    bm_r.faces.new([v0, v1, v5, v4])
    bm_r.faces.new([v2, v3, v4, v5])
    bm_r.faces.new([v0, v3, v2, v1])
    bm_r.faces.new([v3, v0, v4])
    bm_r.faces.new([v1, v2, v5])
    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    create_mesh_object("SG_Terra_Roof", bm_r, M["peranakan_terra"], parent=hg, smooth=False)
    box_obj("SG_Roof_Ridge", (0.0, 0.08, z_r + ridge_h + 0.02), (W + 0.12, 0.08, 0.055), M["peranakan_cream"], bevel=0.010, parent=hg)

    # 4. Crisp Multilingual Singapore Signboards (ALL via sign_box!)
    # (a) Main Fascia: KOPI TIAM
    sign_box("Sign_SG_Main", (0.0, -D / 2.0 - 0.065, H_g + 0.06), (1.26, 0.072, 0.34), M["sg_main_sign"], M["peranakan_gold"], face_axis="y", parent=hg)
    # (b) Left Projecting Vertical Sign: 南洋茶室
    sign_box("Sign_SG_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.48), (0.28, 0.078, 0.72), M["sg_vert_sign"], M["peranakan_gold"], face_axis="y", parent=hg)
    for bz in (H_g + 0.26, H_g + 0.70):
        box_obj(f"Sign_VertBrk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.030, 0.030), M["metal_dark"], bevel=0.004, parent=hg)
    # (c) Upper Right Projecting Neon: SINGAPORE
    sign_box("Sign_SG_Cyan", (W / 2.0 + 0.40, -0.46, H_g + 0.78), (0.72, 0.072, 0.26), M["sg_cyan_sign"], M["metal_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.70, H_g + 0.86):
        box_obj(f"Sign_CyanBrk_{bz:.2f}", (W / 2.0 + 0.04, -0.46, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=hg)
    # (d) Side Street Plaque facing Road B: JOO CHIAT
    sign_box("Sign_SG_Side", (W / 2.0 + 0.045, 0.12, H_g + 0.06), (0.07, 0.70, 0.26), M["sg_side_sign"], M["peranakan_gold"], face_axis="x", parent=hg)

    # 5. Complete 360° Back Kitchen Wing Detail (Shuttered Back Windows, Timber Door, AC Units & MARINA Plaque)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"SG_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.02), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.006, parent=hg)
        box_obj(f"SG_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.030, z_u - 0.16), (0.36, 0.055, 0.034), M["peranakan_cream"], bevel=0.005, parent=hg)
    box_obj("SG_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["peranakan_teal"], bevel=0.008, parent=hg)
    box_obj("SG_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["peranakan_cream"], bevel=0.006, parent=hg)
    sign_box("Sign_SG_Back", (0.30, D / 2.0 + 0.06, 0.80), (0.62, 0.065, 0.24), M["sg_back_sign"], M["peranakan_cream"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"SG_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.014, parent=hg)
        cyl_obj(f"SG_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)

    # 6. Four Warm Swaying Nanyang Silk Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["peranakan_gold"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["peranakan_gold"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Singapore Street DNA: Tropical Canopy Shelter (RIGHT), MRT Totem & Rain Trees
# ---------------------------------------------------------------------------
def build_singapore_street_features(root, M):
    fg = make_empty("Singapore_Street_Features", parent=root)

    # 1. Tropical Curved-Canopy Singapore Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90°
    #    (WebGL contract: shelterSide = "right", shelterLightPos = [3.28, 0.62, -1.08])
    shg = make_empty("SG_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.010, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["sbs_white"], vertices=12, parent=shg)
    # Sculpted curved emerald-green tropical sun-shade canopy with white ribs!
    box_obj("Shelter_CanopyMain", (0.0, -0.02, 0.89), (1.44, 0.62, 0.052), M["smrt_emerald"], bevel=0.018, rotation=(math.radians(-7), 0, 0), parent=shg)
    box_obj("Shelter_CanopyTrim", (0.0,  0.28, 0.87), (1.44, 0.05, 0.060), M["sbs_white"], bevel=0.010, parent=shg)
    for rx in (-0.56, 0.0, 0.56):
        box_obj(f"Shelter_Rib_{rx:.2f}", (rx, 0.0, 0.86), (0.04, 0.56, 0.036), M["sbs_white"], bevel=0.006, parent=shg)
    # Illuminated Singapore MRT Transit Map Display
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["smrt_emerald"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Tropical garden bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["mbs_deck_wood"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["smrt_emerald"], bevel=0.005, parent=shg)

    # 2. Singapore Red-White 'MRT' Metro Totem at (-2.12, -0.94)
    mg = make_empty("SG_MRT_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["sbs_white"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["sbs_white"], face_axis="y", parent=mg)

    # 3. Tropical Cold-Drink Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["peranakan_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.11), M["smrt_emerald"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Tropical Rain Trees & Vibrant Magenta Bougainvillea — zero collision with shelter, pedestrians & lamps!
    rain_mats = [M["raintree_deep"], M["raintree_lush"]]
    build_tree_generic("Tree_RainTree_Boulevard",  (-2.55, -3.35, 0.0), 0.98, M["tree_bark"], rain_mats, M, fg, bloom_mat=M["bougain_magenta"], seed=6501, style="round")
    build_tree_generic("Tree_RainTree_BackPlaza",  (-3.36, -0.15, 0.0), 0.92, M["tree_bark"], rain_mats, M, fg, bloom_mat=M["bougain_pink"],    seed=6502, style="round")
    build_tree_generic("Tree_RainTree_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], rain_mats, M, fg, bloom_mat=M["bougain_magenta"], seed=6503, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_singapore_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_singapore_textures()
    M = create_singapore_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=6565, bush_accent_mat=M["bougain_magenta"])
    build_marina_bay_sands(root, M)
    build_supertree_grove(root, M)
    build_peranakan_shophouse(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["smrt_emerald"],
        portal_accent_mat=M["smrt_emerald"],
        flower_mats=[M["bougain_magenta"], M["bougain_pink"], M["bougain_coral"]],
        seed=6566,
    )
    build_singapore_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["smrt_emerald"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Singapore Vehicles:
    #   - Royal-Blue ComfortDelGro Taxi
    #   - White & Emerald-Green SBS Transit Mini-Shuttle
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["comfort_blue"], M["comfort_sky"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["sbs_green"],    M["sbs_white"],   M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.25, 2.35, 5.75), loc2=(1.85, 2.55, 4.55))

    setup_studio_and_export(
        root,
        city_slug="singapore",
        opts=opts,
        sky_top="#6ab6ee",
        sky_mid="#c4e6fa",
        sky_bot="#f3efe5",
        ortho_scale=13.5,
        target_z=1.76,
    )


if __name__ == "__main__":
    build_singapore_diorama()
