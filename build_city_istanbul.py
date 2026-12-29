"""Istanbul (伊斯坦布尔) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Galata Tower (加拉塔石塔) — unmistakable medieval Genoese cylindrical warm grey-ochre stone
                tower (z = 0..5.20) with carved limestone stringcourses, arched lancet windows, corbeled
                wrap-around panoramic observation balcony & arched gallery (`Mat_Window_Lit_Warm` + `Mat_PA_Glass`),
                tall steep dark-slate conical cap with ribbed lead seams, gleaming golden Ottoman finial spire,
                and warm golden night uplights (`Mat_CBD_LED_Gold`)
  - Back-Right: Blue Mosque / Sultan Ahmed Mosque (蓝色清真寺) — iconic cascading pale-silver lead-clad central
                dome + 4 semi-domes + 4 corner cupolas over a honey-limestone arched sanctuary (`y_max <= 2.42`),
                flanked by 4 slender white fluted Ottoman minarets with glowing golden şerefe balcony rings &
                dark-slate pencil caps (z ≈ 3.44)
  - Front-Ctr:  Balat / Istiklal Colorful Ottoman Bay-Window Tea & Baklava House (`İSTANBUL` / `ÇAY & KAHVE` /
                `BAKLAVA` / `GALATA` / `BALAT` signs) — vibrant coral-terracotta & Bosphorus turquoise wooden
                cumba projecting bay-window facade, carved walnut corbels, striped crimson-gold awning (`y >= -1.12`),
                low Turkish tea stools & brass tea trays with tulip tea glasses & baklava, 360° back courtyard detail,
                and 4 glowing colorful Turkish mosaic lanterns (`Anim_Lantern_0..3`)
  - Elevated:   Istiklal Crimson-Red Nostalgic Tram styled elevated train (deep ruby-red + antique cream stripe)
                with Turkish Tulip viaduct planters
  - Street:     Red-and-blue 'M' Istanbul Metro totem, Ottoman crimson-brass bus shelter on LEFT sidewalk (-2.28, -3.25),
                slender Mediterranean Cypresses & lush Bosphorus Plane Trees, signature bright Yellow Istanbul Taxi
                (`Anim_Car_Taxi`), and turquoise-and-white Bosphorus dolmuş mini-bus (`Anim_Car_KeiVan`)

Outputs:
  models/istanbul.blend, models/istanbul.glb, models/istanbul_preview.png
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
# Procedural Textures & Native CoreText Istanbul Signage
# ---------------------------------------------------------------------------
def generate_istanbul_textures():
    textures = generate_common_textures(seed=90212, sidewalk_tint=(0.83, 0.80, 0.75))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): İSTANBUL
    textures["ist_main_sign"] = make_cjk_sign_image(
        "Tex_IST_Main_Sign",
        "İSTANBUL",
        bg_hex="#7c121e",
        fg_hex="#ffe282",
        border_hex="#e6b038",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Sign (Mat_PA_Sign): ÇAY & KAHVE
    textures["ist_tea_sign"] = make_cjk_sign_image(
        "Tex_IST_Tea_Sign",
        "ÇAY & KAHVE",
        bg_hex="#0f4e5c",
        fg_hex="#fff0c2",
        border_hex="#e8b84b",
        width=512,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 3. Side Street Plaque facing Road B (Mat_Neon_Pink): BAKLAVA
    textures["ist_baklava_sign"] = make_cjk_sign_image(
        "Tex_IST_Baklava_Sign",
        "BAKLAVA",
        bg_hex="#135c48",
        fg_hex="#ffe37a",
        border_hex="#f0bc42",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 4. Upper Accent Plaque (Mat_Neon_Cyan): GALATA
    textures["ist_galata_sign"] = make_cjk_sign_image(
        "Tex_IST_Galata_Sign",
        "GALATA",
        bg_hex="#102c52",
        fg_hex="#7ef2ff",
        border_hex="#34d6eb",
        width=384,
        height=150,
        vertical=False,
        font_style="sans",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): BALAT
    textures["ist_back_sign"] = make_cjk_sign_image(
        "Tex_IST_Back_Sign",
        "BALAT",
        bg_hex="#591836",
        fg_hex="#fff0c4",
        border_hex="#e6a844",
        width=384,
        height=150,
        vertical=False,
        font_style="serif",
    )
    # 6. Istanbul Metro Red-and-Blue 'M' Emblem Totem (Mat_Metro_Logo)
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_IST_Metro",
        "M",
        bg_hex="#c81d25",
        fg_hex="#ffffff",
        border_hex="#12468a",
    )
    return textures


def create_istanbul_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c28352", soil_dark_hex="#5c4940", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.16

    # Iconic Istiklal Crimson-Red Nostalgic Tram body override!
    M["train_body"] = make_mat(
        "Mat_Train_Body",
        hex_col("#b31924"),
        roughness=0.24,
        metallic=0.14,
        coat=0.46,
    )
    M["train_roof"] = make_mat(
        "Mat_Train_Roof",
        hex_col("#ded6c5"),
        roughness=0.42,
        metallic=0.18,
    )
    # Contract architectural glass refined to Bosphorus sapphire-teal reflections
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#1f4e6e"),
        roughness=0.14,
        metallic=0.24,
        specular=0.80,
        coat=0.52,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#2c748a"),
        roughness=0.14,
        metallic=0.20,
        specular=0.78,
        coat=0.48,
    )

    M.update({
        # Galata Tower Medieval Genoese Stone & Slate Cap
        "galata_stone": make_mat("Mat_IST_Galata_Stone", hex_col("#a89a82"), roughness=0.76, specular=0.18),
        "galata_stone_dark": make_mat("Mat_IST_Galata_Stone_Dark", hex_col("#837560"), roughness=0.80, specular=0.15),
        "galata_trim": make_mat("Mat_IST_Galata_Trim", hex_col("#d4c8b0"), roughness=0.66, specular=0.22),
        "galata_slate": make_mat("Mat_IST_Galata_Slate", hex_col("#333d4a"), roughness=0.46, metallic=0.32, specular=0.45),
        "ottoman_brass": make_mat("Mat_IST_Brass", hex_col("#d4a238"), roughness=0.26, metallic=0.78, specular=0.70),

        # Blue Mosque Limestone, Pale-Silver Lead Domes & Iznik Turquoise Tiles
        "mosque_limestone": make_mat("Mat_IST_Limestone", hex_col("#e8dfd0"), roughness=0.64, specular=0.22),
        "mosque_marble": make_mat("Mat_IST_Marble", hex_col("#f5f1e8"), roughness=0.48, specular=0.30),
        "mosque_dome_silver": make_mat("Mat_IST_Dome_Silver", hex_col("#a7b3bf"), roughness=0.36, metallic=0.48, specular=0.58),
        "mosque_dome_rib": make_mat("Mat_IST_Dome_Rib", hex_col("#8592a0"), roughness=0.38, metallic=0.50),
        "iznik_turquoise": make_mat("Mat_IST_Iznik_Turq", hex_col("#198ea6"), roughness=0.28, coat=0.36),
        "iznik_cobalt": make_mat("Mat_IST_Iznik_Cobalt", hex_col("#174787"), roughness=0.30, coat=0.32),
        "bosphorus_water": make_mat("Mat_IST_Bosphorus", hex_col("#1d8ca6"), roughness=0.12, metallic=0.08, specular=0.82, coat=0.65),

        # Balat / Istiklal Colorful Ottoman Cumba House Palette
        "balat_coral": make_mat("Mat_IST_Balat_Coral", hex_col("#d96548"), roughness=0.60, specular=0.20),
        "balat_turq": make_mat("Mat_IST_Balat_Turq", hex_col("#2a9aa4"), roughness=0.58, specular=0.22),
        "balat_cream": make_mat("Mat_IST_Balat_Cream", hex_col("#f5ead6"), roughness=0.58),
        "balat_walnut": make_mat("Mat_IST_Balat_Walnut", hex_col("#59331e"), roughness=0.64),
        "balat_roof_tile": make_mat("Mat_IST_Roof_Tile", hex_col("#b5482e"), roughness=0.68),
        "ottoman_crimson": make_mat("Mat_IST_Crimson", hex_col("#a81c28"), roughness=0.40, coat=0.24),
        "awning_gold": make_mat("Mat_IST_Awning_Gold", hex_col("#e8b63a"), roughness=0.52),
        "baklava_gold": make_mat("Mat_IST_Baklava_Gold", hex_col("#e6a22e"), roughness=0.42),
        "tea_ruby": make_mat("Mat_IST_Tea_Ruby", hex_col("#b5201a"), roughness=0.20, coat=0.45),

        # Istanbul Signage (exact WebGL emissive contract names!)
        "ist_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#7c121e"), roughness=0.24, emission_strength=em_sign, image=textures["ist_main_sign"], image_emission=True),
        "ist_tea_sign": make_mat("Mat_PA_Sign", hex_col("#0f4e5c"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["ist_tea_sign"], image_emission=True),
        "ist_baklava_sign": make_mat("Mat_Neon_Pink", hex_col("#135c48"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["ist_baklava_sign"], image_emission=True),
        "ist_galata_sign": make_mat("Mat_Neon_Cyan", hex_col("#102c52"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["ist_galata_sign"], image_emission=True),
        "ist_back_sign": make_mat("Mat_Neon_Purple", hex_col("#591836"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["ist_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#c81d25"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Signature Vehicles
        "tram_cream": make_mat("Mat_IST_Tram_Cream", hex_col("#f5ead0"), roughness=0.26, coat=0.42),
        "metro_blue": make_mat("Mat_IST_Metro_Blue", hex_col("#12468a"), roughness=0.28, coat=0.36),
        "ist_taxi_yellow": make_mat("Mat_IST_Taxi_Yellow", hex_col("#f5ba14"), roughness=0.22, coat=0.58),
        "dolmus_turq": make_mat("Mat_IST_Dolmus_Turq", hex_col("#1ca3ad"), roughness=0.24, coat=0.52),

        # Flora: Mediterranean Cypress & Turkish Tulips
        "cypress_deep": make_mat("Mat_IST_Cypress_Deep", hex_col("#1c4f31"), roughness=0.72),
        "cypress_mid": make_mat("Mat_IST_Cypress_Mid", hex_col("#29663c"), roughness=0.70),
        "tulip_red": make_mat("Mat_IST_Tulip_Red", hex_col("#dc2430"), roughness=0.44),
        "tulip_gold": make_mat("Mat_IST_Tulip_Gold", hex_col("#f5be28"), roughness=0.46),
        "tulip_cream": make_mat("Mat_IST_Tulip_Cream", hex_col("#f7e8d0"), roughness=0.48),
    })
    return M


# ---------------------------------------------------------------------------
# Smooth Hemisphere Dome Helper (for Blue Mosque Central & Semi-Domes)
# ---------------------------------------------------------------------------
def build_dome(name, location, radius_xy, height_z, mat, parent, u_segs=28, v_segs=12):
    """Build a crisp smooth hemispherical Ottoman lead dome seated cleanly at location.z."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=1.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02], context="VERTS")
    for v in bm.verts:
        v.co.x *= radius_xy
        v.co.y *= radius_xy
        v.co.z = max(0.0, v.co.z) * height_z
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, location=location, parent=parent, smooth=True)


# ---------------------------------------------------------------------------
# Landmark #1: Galata Tower (加拉塔石塔 — Back-Left, z = 0..5.20)
# ---------------------------------------------------------------------------
def build_galata_tower(root, M):
    # Centered at (-2.42, 0.88, 0.0), max radius ~0.82 -> x ∈ [-3.24, -1.60], y ∈ [+0.06, +1.70]
    gg = make_empty("Landmark_Galata_Tower", location=(-2.42, 0.88, 0.0), parent=root)

    # 1. Medieval Cobblestone & Ochre Stone Stepped Plinth (z = 0.00..0.44)
    cyl_obj("Galata_Plaza_Step",  (0.0, 0.0, 0.07), 0.86, 0.14, M["galata_stone_dark"], vertices=16, radius2=0.83, bevel=0.014, parent=gg)
    cyl_obj("Galata_Plinth_Base", (0.0, 0.0, 0.25), 0.74, 0.26, M["galata_stone_dark"], vertices=28, radius2=0.71, bevel=0.012, parent=gg)
    cyl_obj("Galata_Plinth_Trim", (0.0, 0.0, 0.40), 0.74, 0.06, M["galata_trim"], vertices=28, bevel=0.008, parent=gg)

    # Arched Genoese wooden-and-brass entrance portal facing hero camera (-45° toward +X/-Y)
    portal_g = make_empty("Galata_Portal", location=(0.0, 0.0, 0.0), parent=gg)
    portal_g.rotation_euler = (0.0, 0.0, math.radians(45.0))
    box_obj("Galata_Door_Frame", (0.0, -0.71, 0.34), (0.34, 0.12, 0.44), M["galata_trim"], bevel=0.012, parent=portal_g)
    box_obj("Galata_Door_Wood",  (0.0, -0.75, 0.31), (0.22, 0.05, 0.36), M["balat_walnut"], bevel=0.008, parent=portal_g)
    box_obj("Galata_Door_Glow",  (0.0, -0.755, 0.46), (0.18, 0.04, 0.09), M["window_lit_warm"], bevel=0.004, parent=portal_g)
    # Warm golden night uplight fixtures circling the base!
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi + math.pi / 8.0
        ux, uy = math.cos(ang) * 0.78, math.sin(ang) * 0.78
        cyl_obj(f"Galata_UplightBase_{k}", (ux, uy, 0.17), 0.036, 0.06, M["metal_dark"], vertices=10, parent=gg)
        cyl_obj(f"Galata_UplightGlow_{k}", (ux, uy, 0.21), 0.028, 0.025, M["cbd_led_gold"], vertices=10, parent=gg)

    # 2. Iconic Genoese Cylindrical Warm Grey-Ochre Stone Shaft (z = 0.42..3.32)
    cyl_obj("Galata_Shaft_Low",  (0.0, 0.0, 1.15), 0.65, 1.46, M["galata_stone"], vertices=32, radius2=0.62, parent=gg)
    cyl_obj("Galata_Shaft_High", (0.0, 0.0, 2.58), 0.62, 1.44, M["galata_stone"], vertices=32, radius2=0.59, parent=gg)

    # Signature Horizontal Carved Limestone Stringcourses / Belt Moldings!
    for idx, (sz, sr, sh) in enumerate((
        (0.96, 0.665, 0.055),
        (1.56, 0.652, 0.055),
        (2.16, 0.638, 0.055),
        (2.74, 0.624, 0.055),
        (3.22, 0.618, 0.065),
    )):
        cyl_obj(f"Galata_Stringcourse_{idx}", (0.0, 0.0, sz), sr, sh, M["galata_trim"], vertices=32, bevel=0.008, parent=gg)

    # Deep-set Medieval Arched Lancet Windows around 360° across 3 stories!
    for lvl_i, (wz, wr, n_win, w_h) in enumerate((
        (1.26, 0.632, 6, 0.24),
        (1.86, 0.620, 8, 0.25),
        (2.45, 0.608, 8, 0.26),
        (2.98, 0.598, 8, 0.24),
    )):
        for wi in range(n_win):
            ang = (wi / n_win) * 2.0 * math.pi + (0.25 if lvl_i % 2 else 0.0)
            wx, wy = math.cos(ang) * wr, math.sin(ang) * wr
            wmat = M["window_lit_warm"] if (wi + lvl_i) % 2 == 0 else M["window_lit_soft"]
            wg = make_empty(f"Galata_Win_{lvl_i}_{wi}", location=(wx, wy, wz), parent=gg)
            wg.rotation_euler = (0.0, 0.0, ang)
            box_obj(f"Galata_WinFrame_{lvl_i}_{wi}", (0.0, 0.0, 0.0), (0.055, 0.14, w_h + 0.05), M["galata_trim"], bevel=0.008, parent=wg)
            box_obj(f"Galata_WinPane_{lvl_i}_{wi}",  (0.018, 0.0, -0.01), (0.032, 0.092, w_h), wmat, bevel=0.004, parent=wg)
            # Arched hood top
            cyl_obj(f"Galata_WinArch_{lvl_i}_{wi}", (0.012, 0.0, w_h * 0.48), 0.048, 0.045, M["galata_trim"], vertices=12, rotation=(0.0, math.radians(90), 0.0), parent=wg)

    # 3. Corbeled Wrap-Around Observation Balcony & Arched Panoramic Gallery (z = 3.26..3.90)!
    # 16 Sculpted Stone Corbel Brackets radiating out under the balcony deck
    for ci in range(16):
        ang = (ci / 16.0) * 2.0 * math.pi
        cx, cy = math.cos(ang) * 0.64, math.sin(ang) * 0.64
        cg = make_empty(f"Galata_Corbel_{ci}", location=(cx, cy, 3.28), parent=gg)
        cg.rotation_euler = (0.0, 0.0, ang)
        box_obj(f"Galata_CorbelBlk_{ci}", (0.0, 0.0, 0.0), (0.14, 0.052, 0.14), M["galata_trim"], bevel=0.008, parent=cg)

    # Warm golden uplight ring tucked cleanly underneath the observation balcony!
    cyl_obj("Galata_Balc_GoldRing", (0.0, 0.0, 3.31), 0.68, 0.032, M["cbd_led_gold"], vertices=32, parent=gg)
    # Cantilevered circular panoramic balcony slab
    cyl_obj("Galata_Balc_Deck", (0.0, 0.0, 3.38), 0.74, 0.085, M["galata_trim"], vertices=32, bevel=0.012, parent=gg)
    # Dark-bronze panoramic balustrade rail + 20 vertical balusters
    cyl_obj("Galata_Balc_RailTop", (0.0, 0.0, 3.55), 0.72, 0.024, M["metal_dark"], vertices=32, parent=gg)
    cyl_obj("Galata_Balc_RailCut", (0.0, 0.0, 3.55), 0.68, 0.030, M["galata_stone"], vertices=32, parent=gg)  # solid inner ring? No, let's build proper torus/tube railing!
    # Remove the solid cut cylinder and use a clean tube_curve ring instead!
    bpy.data.objects.remove(bpy.data.objects["Galata_Balc_RailTop"], do_unlink=True)
    bpy.data.objects.remove(bpy.data.objects["Galata_Balc_RailCut"], do_unlink=True)
    rail_pts = []
    for k in range(33):
        ang = (k / 32.0) * 2.0 * math.pi
        rail_pts.append((math.cos(ang) * 0.715, math.sin(ang) * 0.715, 3.54))
    tube_curve("Galata_Balc_Handrail", rail_pts, 0.016, M["metal_dark"], parent=gg, bevel_res=3)
    rail_mid = [(p[0], p[1], 3.46) for p in rail_pts]
    tube_curve("Galata_Balc_Midrail", rail_mid, 0.011, M["ottoman_brass"], parent=gg, bevel_res=2)
    for bi in range(20):
        ang = (bi / 20.0) * 2.0 * math.pi
        cyl_obj(f"Galata_Baluster_{bi}", (math.cos(ang) * 0.715, math.sin(ang) * 0.715, 3.47), 0.011, 0.14, M["metal_dark"], vertices=8, parent=gg)

    # Arched Panoramic Observation Gallery Drum (z = 3.42..3.88)
    # Recessed glowing warm gallery core + architectural sapphire glass mullions + 12 stone arcade piers!
    cyl_obj("Galata_Gallery_Glow",  (0.0, 0.0, 3.65), 0.545, 0.42, M["window_lit_warm"], vertices=28, parent=gg)
    cyl_obj("Galata_Gallery_Glass", (0.0, 0.0, 3.56), 0.556, 0.16, M["pa_glass"], vertices=28, parent=gg)
    cyl_obj("Galata_Gallery_Top",   (0.0, 0.0, 3.86), 0.62, 0.07, M["galata_trim"], vertices=32, bevel=0.010, parent=gg)
    for pi in range(12):
        ang = (pi / 12.0) * 2.0 * math.pi
        px, py = math.cos(ang) * 0.575, math.sin(ang) * 0.575
        pg = make_empty(f"Galata_Pier_{pi}", location=(px, py, 3.64), parent=gg)
        pg.rotation_euler = (0.0, 0.0, ang)
        box_obj(f"Galata_PierCol_{pi}", (0.0, 0.0, 0.0), (0.075, 0.075, 0.42), M["galata_trim"], bevel=0.008, parent=pg)
        # Golden brass lantern sconce on every second pier!
        if pi % 2 == 0:
            sphere_obj(f"Galata_PierLamp_{pi}", (0.055, 0.0, 0.08), 0.024, M["cbd_led_gold"], subdivisions=2, parent=pg)

    # 4. Iconic Tall Steep Dark-Slate Conical Cap + Ribbed Lead Seams + Golden Ottoman Finial (z = 3.88..5.20)!
    cyl_obj("Galata_Eaves_Flare", (0.0, 0.0, 3.93), 0.67, 0.11, M["galata_slate"], vertices=32, radius2=0.60, parent=gg)
    cyl_obj("Galata_Conical_Cap", (0.0, 0.0, 4.41), 0.60, 0.88, M["galata_slate"], vertices=32, radius2=0.045, parent=gg)
    # 12 crisp vertical lead seam ribs running up the steep cone
    for ri in range(12):
        ang = (ri / 12.0) * 2.0 * math.pi
        p0 = (math.cos(ang) * 0.61, math.sin(ang) * 0.61, 3.96)
        p1 = (math.cos(ang) * 0.055, math.sin(ang) * 0.055, 4.84)
        tube_curve(f"Galata_RoofRib_{ri}", [p0, p1], 0.011, M["mosque_dome_rib"], parent=gg, bevel_res=2)

    # Gleaming Golden Finial Spire (Ottoman Alem, z = 4.84..5.22)!
    cyl_obj("Galata_Finial_Collar", (0.0, 0.0, 4.86), 0.068, 0.06, M["ottoman_brass"], vertices=16, parent=gg)
    cyl_obj("Galata_Finial_Rod",    (0.0, 0.0, 5.03), 0.022, 0.34, M["cbd_led_gold"], vertices=12, radius2=0.008, parent=gg)
    sphere_obj("Galata_Finial_Orb1", (0.0, 0.0, 4.94), 0.054, M["ottoman_brass"], subdivisions=2, parent=gg)
    sphere_obj("Galata_Finial_Orb2", (0.0, 0.0, 5.06), 0.038, M["cbd_led_gold"], subdivisions=2, parent=gg)
    sphere_obj("Galata_Finial_Tip",  (0.0, 0.0, 5.20), 0.024, M["cbd_led_gold"], subdivisions=2, parent=gg)

    return gg


# ---------------------------------------------------------------------------
# Landmark #2: Blue Mosque / Sultan Ahmed Mosque (蓝色清真寺 — Back-Right, z ≈ 3.44, y_max <= 2.42)
# ---------------------------------------------------------------------------
def build_blue_mosque(root, M):
    # Centered at (0.26, 1.46, 0.0), footprint 1.68 x 1.54 -> x ∈ [-0.58, +1.10], y ∈ [+0.69, +2.23] <= 2.45!
    mg = make_empty("Landmark_Blue_Mosque", location=(0.26, 1.46, 0.0), parent=root)

    # 1. Stepped Marble Courtyard Plinth & Iznik Turquoise Shadirvan Accent (z = 0.00..0.24)
    box_obj("Mosque_Plinth_Low",  (0.0, 0.0, 0.06), (1.66, 1.52, 0.12), M["mosque_limestone"], bevel=0.018, parent=mg)
    box_obj("Mosque_Plinth_Top",  (0.0, 0.0, 0.17), (1.54, 1.40, 0.10), M["mosque_marble"], bevel=0.015, parent=mg)
    # Decorative Bosphorus-turquoise Iznik inlaid border strip on front marble terrace
    box_obj("Mosque_Iznik_Pool",  (0.0, -0.62, 0.228), (0.64, 0.12, 0.022), M["iznik_turquoise"], bevel=0.004, parent=mg)
    # Front marble entrance steps
    box_obj("Mosque_Step_1", (0.0, -0.78, 0.05), (0.52, 0.12, 0.08), M["mosque_marble"], bevel=0.010, parent=mg)

    # 2. Arched Honey-Limestone Sanctuary Core (z = 0.22..1.48)
    SW, SD = 1.06, 1.02
    box_obj("Mosque_Sanctuary", (0.0, 0.0, 0.84), (SW, SD, 1.24), M["mosque_limestone"], bevel=0.018, parent=mg)
    # Classical Ottoman horizontal stone belt & upper parapet cornice
    box_obj("Mosque_Mid_Band",   (0.0, 0.0, 0.88), (SW + 0.05, SD + 0.05, 0.055), M["mosque_marble"], bevel=0.010, parent=mg)
    box_obj("Mosque_Top_Cornice",(0.0, 0.0, 1.46), (SW + 0.08, SD + 0.08, 0.075), M["mosque_marble"], bevel=0.012, parent=mg)

    # 4 Corner Buttress Turrets crowning the sanctuary cube
    for cx in (-0.50, 0.50):
        for cy in (-0.48, 0.48):
            cyl_obj(f"Mosque_CornerTurret_{cx:.1f}_{cy:.1f}", (cx, cy, 1.56), 0.11, 0.22, M["mosque_limestone"], vertices=12, parent=mg)
            build_dome(f"Mosque_CornerCupola_{cx:.1f}_{cy:.1f}", (cx, cy, 1.66), 0.115, 0.14, M["mosque_dome_silver"], mg, u_segs=16, v_segs=8)
            cyl_obj(f"Mosque_CornerFinial_{cx:.1f}_{cy:.1f}", (cx, cy, 1.84), 0.008, 0.09, M["ottoman_brass"], vertices=8, radius2=0.003, parent=mg)

    # Rhythmic Ottoman Pointed-Arch Window Colonnades & Iznik Turquoise Spandrels on all 4 facades!
    for side_tag, axis, fixed_v in (
        ("F", "y", -SD / 2.0 - 0.008),
        ("B", "y",  SD / 2.0 + 0.008),
        ("R", "x",  SW / 2.0 + 0.008),
        ("L", "x", -SW / 2.0 - 0.008),
    ):
        for row_i, (wz, wh) in enumerate(((0.56, 0.30), (1.16, 0.28))):
            for bi, offs in enumerate((-0.30, 0.0, 0.30)):
                wmat = M["window_lit_warm"] if (bi + row_i) % 2 == 0 else M["window_lit_soft"]
                if axis == "y":
                    loc = (offs, fixed_v, wz)
                    f_dim = (0.20, 0.036, wh + 0.05)
                    g_dim = (0.13, 0.044, wh)
                    t_dim = (0.20, 0.040, 0.045)
                else:
                    loc = (fixed_v, offs, wz)
                    f_dim = (0.036, 0.20, wh + 0.05)
                    g_dim = (0.044, 0.13, wh)
                    t_dim = (0.040, 0.20, 0.045)
                box_obj(f"Mosque_ArchF_{side_tag}_{row_i}_{bi}", loc, f_dim, M["mosque_marble"], bevel=0.006, parent=mg)
                box_obj(f"Mosque_ArchG_{side_tag}_{row_i}_{bi}", loc, g_dim, wmat, bevel=0.004, parent=mg)
                if row_i == 1:
                    box_obj(f"Mosque_IznikSpandrel_{side_tag}_{bi}", (loc[0], loc[1], wz + wh * 0.56), t_dim, M["iznik_turquoise"], bevel=0.004, parent=mg)

    # 3. Iconic Cascading Pale-Silver Lead Semi-Domes + Windowed Drum + Grand Central Dome (z = 1.48..2.94)!
    # Four cascading semi-domes radiating N, S, E, W around the central drum
    for d_tag, dx, dy in (("S", 0.0, -0.34), ("N", 0.0, 0.34), ("E", 0.36, 0.0), ("W", -0.36, 0.0)):
        cyl_obj(f"Mosque_SemiBase_{d_tag}", (dx, dy, 1.56), 0.27, 0.18, M["mosque_limestone"], vertices=20, parent=mg)
        build_dome(f"Mosque_SemiDome_{d_tag}", (dx, dy, 1.64), 0.285, 0.34, M["mosque_dome_silver"], mg, u_segs=22, v_segs=10)
        cyl_obj(f"Mosque_SemiFinial_{d_tag}", (dx, dy, 2.02), 0.009, 0.09, M["ottoman_brass"], vertices=8, radius2=0.004, parent=mg)

    # Central elevated windowed cylindrical drum (z = 1.66..2.12)
    cyl_obj("Mosque_MainDrum",      (0.0, 0.0, 1.88), 0.43, 0.44, M["mosque_limestone"], vertices=28, parent=mg)
    cyl_obj("Mosque_MainDrum_Corn", (0.0, 0.0, 2.10), 0.455, 0.055, M["mosque_marble"], vertices=28, bevel=0.008, parent=mg)
    # 16 miniature glowing arched clerestory windows ringing the central drum!
    for ki in range(16):
        ang = (ki / 16.0) * 2.0 * math.pi
        kx, ky = math.cos(ang) * 0.432, math.sin(ang) * 0.432
        kw = make_empty(f"Mosque_DrumWin_{ki}", location=(kx, ky, 1.94), parent=mg)
        kw.rotation_euler = (0.0, 0.0, ang)
        box_obj(f"Mosque_DrumGl_{ki}", (0.0, 0.0, 0.0), (0.032, 0.068, 0.15), M["window_lit_warm"], bevel=0.004, parent=kw)

    # Grand Pale-Silver Lead Central Dome (z = 2.12..2.66) + subtle lead ribs + gilded Ottoman crescent finial!
    build_dome("Mosque_Central_Dome", (0.0, 0.0, 2.11), 0.44, 0.54, M["mosque_dome_silver"], mg, u_segs=32, v_segs=14)
    # 12 delicate dome meridian ribs for crisp metallic catchlights
    for ri in range(12):
        ang = (ri / 12.0) * 2.0 * math.pi
        pts = []
        for s in range(7):
            phi = (s / 6.0) * (math.pi * 0.48)
            rr = math.cos(phi) * 0.443
            zz = 2.11 + math.sin(phi) * 0.543
            pts.append((math.cos(ang) * rr, math.sin(ang) * rr, zz))
        tube_curve(f"Mosque_DomeRib_{ri}", pts, 0.008, M["mosque_dome_rib"], parent=mg, bevel_res=2)

    # Central Dome Golden Alem Finial (z = 2.65..2.98)
    cyl_obj("Mosque_Alem_Rod", (0.0, 0.0, 2.81), 0.014, 0.30, M["ottoman_brass"], vertices=10, radius2=0.005, parent=mg)
    sphere_obj("Mosque_Alem_Orb1", (0.0, 0.0, 2.71), 0.038, M["ottoman_brass"], subdivisions=2, parent=mg)
    sphere_obj("Mosque_Alem_Orb2", (0.0, 0.0, 2.81), 0.026, M["cbd_led_gold"], subdivisions=2, parent=mg)
    sphere_obj("Mosque_Alem_Tip",  (0.0, 0.0, 2.95), 0.020, M["cbd_led_gold"], subdivisions=2, parent=mg)

    # 4. Four Slender White Fluted Ottoman Minarets with Glowing Balcony Rings & Dark-Slate Pencil Caps!
    #    Positioned at (±0.66, ±0.60) -> max world y = 1.46 + 0.60 + 0.09 = 2.15 <= 2.45!
    minaret_coords = [
        ("FL", -0.66, -0.60, 3.44),
        ("FR",  0.66, -0.60, 3.44),
        ("BL", -0.66,  0.60, 3.36),
        ("BR",  0.66,  0.60, 3.36),
    ]
    for tag, mx, my, mh in minaret_coords:
        min_g = make_empty(f"Mosque_Minaret_{tag}", location=(mx, my, 0.22), parent=mg)
        shaft_h = mh - 0.90
        # Carved square-to-octagonal plinth base
        box_obj(f"Min_Base_{tag}",  (0.0, 0.0, 0.22), (0.19, 0.19, 0.44), M["mosque_limestone"], bevel=0.014, parent=min_g)
        cyl_obj(f"Min_Trans_{tag}", (0.0, 0.0, 0.50), 0.10, 0.16, M["mosque_marble"], vertices=8, radius2=0.068, parent=min_g)
        # Tall slender fluted white-marble cylindrical shaft (16 facets for fluted Ottoman crispness)
        cyl_obj(f"Min_Shaft_{tag}", (0.0, 0.0, 0.56 + shaft_h * 0.5), 0.062, shaft_h, M["mosque_marble"], vertices=16, radius2=0.052, parent=min_g)
        # Two projecting carved stone şerefe balconies with glowing warm golden balcony rings!
        for bi, bz in enumerate((0.56 + shaft_h * 0.46, 0.56 + shaft_h * 0.84)):
            cyl_obj(f"Min_BalcCorb_{tag}_{bi}", (0.0, 0.0, bz - 0.03), 0.058, 0.06, M["mosque_limestone"], vertices=16, radius2=0.105, parent=min_g)
            cyl_obj(f"Min_BalcRail_{tag}_{bi}", (0.0, 0.0, bz + 0.02), 0.106, 0.048, M["mosque_marble"], vertices=16, bevel=0.006, parent=min_g)
            cyl_obj(f"Min_BalcGlow_{tag}_{bi}", (0.0, 0.0, bz + 0.055), 0.095, 0.022, M["cbd_led_gold"], vertices=16, parent=min_g)
        # Iconic steep dark-slate Ottoman conical pencil cap + golden spire!
        z_cap_base = 0.56 + shaft_h
        cyl_obj(f"Min_Cap_{tag}",    (0.0, 0.0, z_cap_base + 0.22), 0.060, 0.44, M["galata_slate"], vertices=16, radius2=0.008, parent=min_g)
        cyl_obj(f"Min_Finial_{tag}", (0.0, 0.0, z_cap_base + 0.49), 0.007, 0.14, M["ottoman_brass"], vertices=8, radius2=0.002, parent=min_g)
        sphere_obj(f"Min_Orb_{tag}", (0.0, 0.0, z_cap_base + 0.47), 0.016, M["cbd_led_gold"], subdivisions=2, parent=min_g)

    return mg


# ---------------------------------------------------------------------------
# Hero Street Building: Balat / Istiklal Colorful Ottoman Cumba Tea & Baklava House
# ---------------------------------------------------------------------------
def build_balat_tea_house(root, M):
    # Centered at (-0.34, -0.26, 0.0), W = 2.06, D = 1.04 -> front y = -0.78, back y = +0.26
    # All awnings, stools, tables & mosaic lanterns strictly at y >= -1.12 (road curb at y = -1.18)!
    hg = make_empty("Hero_Balat_TeaHouse", location=(-0.34, -0.26, 0.0), parent=root)
    W, D = 2.06, 1.04
    H_g, H_u = 0.78, 0.90

    # 1. Ground Floor: Two-Tone Balat Stone/Timber Shopfront (Coral-Terracotta Left + Bosphorus Turquoise Right)
    box_obj("Balat_Ground_L", (-W * 0.25, 0.06, H_g / 2.0), (W * 0.50, D - 0.14, H_g), M["balat_coral"], bevel=0.018, parent=hg)
    box_obj("Balat_Ground_R", ( W * 0.25, 0.06, H_g / 2.0), (W * 0.50, D - 0.14, H_g), M["balat_turq"],  bevel=0.018, parent=hg)
    # Stone plinth wainscot along base
    box_obj("Balat_Plinth", (0.0, 0.06, 0.07), (W + 0.04, D - 0.10, 0.14), M["galata_trim"], bevel=0.012, parent=hg)

    # Warm Glowing Arched Tea & Baklava Storefront Windows + Wooden Double Entry Door
    box_obj("Balat_WinL_Frame", (-0.56, -D / 2.0 + 0.07, 0.42), (0.64, 0.05, 0.52), M["balat_walnut"], bevel=0.008, parent=hg)
    box_obj("Balat_WinL_Glow",  (-0.56, -D / 2.0 + 0.052, 0.42), (0.54, 0.03, 0.42), M["podium_glass"], bevel=0.005, parent=hg)
    box_obj("Balat_WinR_Frame", ( 0.56, -D / 2.0 + 0.07, 0.42), (0.64, 0.05, 0.52), M["balat_walnut"], bevel=0.008, parent=hg)
    box_obj("Balat_WinR_Glow",  ( 0.56, -D / 2.0 + 0.052, 0.42), (0.54, 0.03, 0.42), M["shop_interior"], bevel=0.005, parent=hg)
    # Center wooden café doorway with warm brass transom
    box_obj("Balat_Door_Frame", (0.0, -D / 2.0 + 0.065, 0.38), (0.34, 0.055, 0.64), M["balat_walnut"], bevel=0.008, parent=hg)
    box_obj("Balat_Door_Glow",  (0.0, -D / 2.0 + 0.048, 0.42), (0.24, 0.030, 0.46), M["shop_interior"], bevel=0.004, parent=hg)
    # Baklava golden display tray visible inside right window sill!
    box_obj("Balat_Baklava_Tray", (0.56, -D / 2.0 + 0.025, 0.25), (0.38, 0.06, 0.04), M["baklava_gold"], bevel=0.006, parent=hg)

    # Striped Ottoman Crimson & Gold Awning (outer edge y_local = -0.71 -> y_world = -0.97 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["ottoman_crimson"] if si % 2 == 0 else M["awning_gold"]
        box_obj(f"Balat_Awning_{si}", (sx, -D / 2.0 - 0.07, H_g - 0.09), (0.27, 0.24, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Low Traditional Turkish Wooden Tea Stools (Tabure) & Hammered-Brass Tea Tables (y_world = -0.92 >= -1.12!)
    for idx, tx in enumerate((-0.62, 0.42)):
        ty = -D / 2.0 - 0.14  # y_local = -0.66 -> y_world = -0.92 (cleanly clear of curb & Ped_2!)
        cyl_obj(f"IST_TeaTableTop_{idx}", (tx, ty, 0.175), 0.105, 0.020, M["ottoman_brass"], vertices=16, parent=hg)
        cyl_obj(f"IST_TeaTableLeg_{idx}", (tx, ty, 0.088), 0.020, 0.16, M["balat_walnut"], vertices=10, parent=hg)
        # Signature tulip-shaped Turkish ruby tea glass (çay bardağı) + golden baklava diamond plate
        cyl_obj(f"IST_CayGlass_{idx}", (tx - 0.032, ty - 0.01, 0.208), 0.017, 0.046, M["tea_ruby"], vertices=12, radius2=0.022, parent=hg)
        box_obj(f"IST_BaklavaPlate_{idx}", (tx + 0.036, ty + 0.01, 0.198), (0.056, 0.046, 0.018), M["baklava_gold"], bevel=0.004, parent=hg)
        for dx, smat in ((-0.132, M["ottoman_crimson"]), (0.132, M["iznik_turquoise"])):
            box_obj(f"IST_TabureSeat_{idx}_{dx:.2f}", (tx + dx, ty, 0.115), (0.074, 0.074, 0.026), smat, bevel=0.006, parent=hg)
            cyl_obj(f"IST_TabureBase_{idx}_{dx:.2f}", (tx + dx, ty, 0.055), 0.028, 0.10, M["balat_walnut"], vertices=8, parent=hg)

    # 2. Upper Floor: Iconic Projecting Ottoman Wooden Cumba Bay Windows (z = 0.78..1.68)!
    z_u = H_g + H_u / 2.0
    box_obj("Balat_Upper_L", (-W * 0.25, 0.03, z_u), (W * 0.50, D - 0.06, H_u), M["balat_coral"], bevel=0.020, parent=hg)
    box_obj("Balat_Upper_R", ( W * 0.25, 0.03, z_u), (W * 0.50, D - 0.06, H_u), M["balat_turq"],  bevel=0.020, parent=hg)
    # Carved cream timber horizontal cornice belt between stories
    box_obj("Balat_Belt_Slab", (0.0, 0.02, H_g + 0.02), (W + 0.06, D + 0.02, 0.06), M["balat_cream"], bevel=0.012, parent=hg)

    # Two Iconic Cantilevered Ottoman Wooden Cumba Projecting Bay Windows!
    for ci, (cx, cmat) in enumerate(((-0.54, M["balat_coral"]), (0.54, M["balat_turq"]))):
        # Projecting cumba bay box overhanging front wall by 0.14
        box_obj(f"Balat_Cumba_{ci}", (cx, -D / 2.0 - 0.04, z_u + 0.02), (0.76, 0.22, H_u - 0.04), cmat, bevel=0.014, parent=hg)
        box_obj(f"Balat_CumbaTrimT_{ci}", (cx, -D / 2.0 - 0.04, H_g + H_u - 0.01), (0.82, 0.26, 0.05), M["balat_cream"], bevel=0.008, parent=hg)
        box_obj(f"Balat_CumbaTrimB_{ci}", (cx, -D / 2.0 - 0.04, H_g + 0.04), (0.80, 0.24, 0.045), M["balat_cream"], bevel=0.008, parent=hg)
        # Curved walnut timber corbel brackets (elibelinde) supporting each cumba bay!
        for bdx in (-0.30, 0.0, 0.30):
            box_obj(f"Balat_Corbel_{ci}_{bdx:.2f}", (cx + bdx, -D / 2.0 - 0.02, H_g - 0.04), (0.048, 0.14, 0.13), M["balat_walnut"], bevel=0.008, rotation=(math.radians(28), 0, 0), parent=hg)
        # Paired tall Ottoman sash windows on front face of each cumba!
        for wdx in (-0.17, 0.17):
            wmat = M["window_lit_warm"] if (ci == 0) else M["window_lit_soft"]
            box_obj(f"Balat_CumbaWinF_{ci}_{wdx:.2f}", (cx + wdx, -D / 2.0 - 0.152, z_u + 0.04), (0.26, 0.030, 0.46), M["balat_cream"], bevel=0.006, parent=hg)
            box_obj(f"Balat_CumbaWinG_{ci}_{wdx:.2f}", (cx + wdx, -D / 2.0 - 0.162, z_u + 0.04), (0.19, 0.018, 0.38), wmat, bevel=0.004, parent=hg)
            # Crisp Ottoman sash muntin bar
            box_obj(f"Balat_CumbaMull_{ci}_{wdx:.2f}", (cx + wdx, -D / 2.0 - 0.170, z_u + 0.06), (0.19, 0.014, 0.018), M["balat_cream"], bevel=0.002, parent=hg)
        # Side peep windows of the cantilevered cumba
        for sdx in (-0.385, 0.385):
            box_obj(f"Balat_CumbaSideW_{ci}_{sdx:.2f}", (cx + sdx, -D / 2.0 - 0.04, z_u + 0.04), (0.022, 0.11, 0.36), M["window_lit_soft"], bevel=0.004, parent=hg)

    # Center recessed arched decorative niche window between the two cumbas
    box_obj("Balat_CenterWinF", (0.0, -D / 2.0 + 0.01, z_u + 0.05), (0.24, 0.036, 0.42), M["balat_cream"], bevel=0.006, parent=hg)
    box_obj("Balat_CenterWinG", (0.0, -D / 2.0 - 0.002, z_u + 0.05), (0.17, 0.022, 0.34), M["window_lit_warm"], bevel=0.004, parent=hg)

    # Right Side Elevation (facing Road B): Paired cream-framed Ottoman windows + warm showcase
    box_obj("Balat_SideWin_U", (W / 2.0 + 0.008, 0.04, z_u + 0.04), (0.036, 0.44, 0.46), M["balat_cream"], bevel=0.008, parent=hg)
    box_obj("Balat_SideGl_U",  (W / 2.0 + 0.018, 0.04, z_u + 0.04), (0.022, 0.34, 0.36), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("Balat_SideMullV", (W / 2.0 + 0.026, 0.04, z_u + 0.04), (0.014, 0.020, 0.36), M["balat_cream"], bevel=0.002, parent=hg)
    box_obj("Balat_SideWin_G", (W / 2.0 - 0.02, 0.08, 0.42), (0.04, 0.42, 0.44), M["podium_glass"], bevel=0.008, parent=hg)

    # 3. Ornate Ottoman Eaves Cornice & Hipped Terracotta Tile Roof (z = 1.68..2.06)!
    z_r = H_g + H_u
    box_obj("Balat_Eaves_Cornice", (0.0, -0.02, z_r + 0.03), (W + 0.16, D + 0.22, 0.065), M["balat_cream"], bevel=0.012, parent=hg)
    # Sculpted hipped Ottoman terracotta tiled roof (stepped smooth hip pyramid!)
    box_obj("Balat_Roof_Tier1", (0.0, 0.0, z_r + 0.12), (W + 0.08, D + 0.10, 0.12), M["balat_roof_tile"], bevel=0.024, parent=hg)
    box_obj("Balat_Roof_Tier2", (0.0, 0.0, z_r + 0.23), (W - 0.22, D - 0.16, 0.12), M["balat_roof_tile"], bevel=0.024, parent=hg)
    box_obj("Balat_Roof_Ridge", (0.0, 0.0, z_r + 0.31), (W - 0.56, 0.16, 0.075), M["balat_roof_tile"], bevel=0.016, parent=hg)
    # Charming Ottoman terracotta brick chimney
    box_obj("Balat_Chimney",    (-0.56, 0.16, z_r + 0.36), (0.18, 0.18, 0.26), M["galata_stone"], bevel=0.012, parent=hg)
    box_obj("Balat_ChimneyCap", (-0.56, 0.16, z_r + 0.50), (0.22, 0.22, 0.04), M["balat_roof_tile"], bevel=0.008, parent=hg)

    # 4. Crisp Istanbul Signboards (ALL via sign_box — razor-sharp, non-mirrored!)
    # (a) Main Fascia: İSTANBUL (Ottoman gold on deep ruby crimson)
    sign_box("Sign_IST_Main", (0.0, -D / 2.0 - 0.06, H_g + 0.03), (1.18, 0.07, 0.32), M["ist_main_sign"], M["ottoman_brass"], face_axis="y", parent=hg)
    # (b) Left Projecting Sign: ÇAY & KAHVE (warm cream on Bosphorus teal)
    sign_box("Sign_IST_Tea", (-W / 2.0 - 0.34, -D / 2.0 + 0.04, H_g + 0.54), (0.64, 0.072, 0.24), M["ist_tea_sign"], M["ottoman_brass"], face_axis="y", parent=hg)
    for bz in (H_g + 0.46, H_g + 0.62):
        box_obj(f"Sign_Tea_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.10, 0.028, 0.028), M["metal_dark"], bevel=0.004, parent=hg)
    # (c) Right Projecting Upper Sign: GALATA (glowing turquoise on deep navy)
    sign_box("Sign_IST_Galata", (W / 2.0 + 0.32, -0.44, H_g + 0.72), (0.56, 0.070, 0.23), M["ist_galata_sign"], M["metal_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.65, H_g + 0.79):
        box_obj(f"Sign_Gal_Brk_{bz:.2f}", (W / 2.0 + 0.03, -0.44, bz), (0.10, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=hg)
    # (d) Side Street Plaque facing Road B: BAKLAVA (honey gold on deep emerald)
    sign_box("Sign_IST_Baklava", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.68, 0.25), M["ist_baklava_sign"], M["ottoman_brass"], face_axis="x", parent=hg)

    # 5. Back Elevation 360° Complete Detail (Windows, Wooden Courtyard Door, AC Units, Potted Planters & BALAT Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"Balat_BackWinF_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.05), (0.32, 0.034, 0.38), M["balat_cream"], bevel=0.006, parent=hg)
        box_obj(f"Balat_BackWinG_{bx:.2f}", (bx, D / 2.0 + 0.022, z_u + 0.05), (0.24, 0.022, 0.30), M["window_lit_soft"], bevel=0.004, parent=hg)
    box_obj("Balat_Back_Door",     (0.0, D / 2.0 + 0.018, 0.36), (0.36, 0.04, 0.62), M["balat_walnut"], bevel=0.008, parent=hg)
    box_obj("Balat_Back_DoorTrim", (0.0, D / 2.0 + 0.012, 0.37), (0.42, 0.03, 0.66), M["balat_cream"], bevel=0.006, parent=hg)
    sign_box("Sign_IST_Back", (0.32, D / 2.0 + 0.06, 0.80), (0.60, 0.065, 0.24), M["ist_back_sign"], M["ottoman_brass"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"Balat_Back_AC_{idx}", (ax, D / 2.0 + 0.09, 0.44), (0.24, 0.15, 0.19), M["ac_white"], bevel=0.014, parent=hg)
        cyl_obj(f"Balat_Back_ACFan_{idx}", (ax, D / 2.0 + 0.165, 0.44), 0.06, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)
    for px in (-0.38, 0.38):
        cyl_obj(f"Balat_BackPot_{px:.2f}", (px, D / 2.0 + 0.10, 0.09), 0.075, 0.15, M["balat_roof_tile"], vertices=12, radius2=0.092, parent=hg)
        sphere_obj(f"Balat_BackBush_{px:.2f}", (px, D / 2.0 + 0.10, 0.20), (0.09, 0.09, 0.085), M["cypress_mid"], subdivisions=2, parent=hg)

    # 6. Four Glowing Colorful Turkish Mosaic Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    mosaic_rings = [M["cbd_led_gold"], M["cbd_led_cyan"], M["cbd_led_magenta"], M["cbd_led_gold"]]
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Chain_{i}", (0.0, 0.0, -0.025), 0.008, 0.06, M["ottoman_brass"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}",  (0.0, 0.0, -0.056), 0.044, 0.030, M["ottoman_brass"], vertices=10, radius2=0.016, parent=lg)
        sphere_obj(f"Lantern_Globe_{i}", (0.0, 0.0, -0.115), (0.064, 0.064, 0.074), M["lantern_red"], subdivisions=2, parent=lg)
        # Colorful Turkish glass mosaic jewel ring wrapping each lantern!
        cyl_obj(f"Lantern_MosaicBand_{i}", (0.0, 0.0, -0.115), 0.067, 0.024, mosaic_rings[i], vertices=12, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}",  (0.0, 0.0, -0.175), 0.032, 0.028, M["ottoman_brass"], vertices=10, radius2=0.008, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Iconic Slender Mediterranean Cypress Tree (地中海柏树)
# ---------------------------------------------------------------------------
def build_mediterranean_cypress(name, location, scale, M, parent, seed=1):
    """Build Istanbul's unmistakable tall slender flame-shaped Mediterranean Cypress!"""
    tg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit",  (0.0, 0.0, 0.032), (0.44 * scale, 0.44 * scale, 0.064), M["planter_stone"], bevel=0.012, parent=tg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.042), (0.32 * scale, 0.32 * scale, 0.056), M["soil_dark"], bevel=0.006, parent=tg)
    cyl_obj(f"{name}_Trunk", (0.0, 0.0, 0.24 * scale), 0.056 * scale, 0.44 * scale, M["tree_bark"], vertices=10, radius2=0.042 * scale, parent=tg)
    # Sculpted overlapping tapered emerald flame-foliage tiers
    tiers = [
        (0.56, 0.22, 0.26, M["cypress_deep"]),
        (0.84, 0.24, 0.30, M["cypress_mid"]),
        (1.14, 0.21, 0.30, M["cypress_deep"]),
        (1.42, 0.16, 0.28, M["cypress_mid"]),
        (1.68, 0.10, 0.24, M["cypress_deep"]),
        (1.88, 0.05, 0.16, M["cypress_mid"]),
    ]
    for ti, (tz, r_xy, r_z, cmat) in enumerate(tiers):
        sphere_obj(f"{name}_Flame_{ti}", (0.0, 0.0, tz * scale), (r_xy * scale, r_xy * scale, r_z * scale), cmat, subdivisions=3, parent=tg)
    return tg


# ---------------------------------------------------------------------------
# Istanbul Street Features: Left Ottoman Crimson-Brass Shelter, Metro 'M' Totem & Trees
# ---------------------------------------------------------------------------
def build_istanbul_street_features(root, M):
    fg = make_empty("Istanbul_Street_Features", parent=root)

    # 1. Ottoman Crimson-Brass Bus Shelter on LEFT sidewalk (-2.28, -3.25)
    #    Strictly clear of Ped_0 (-3.45, -3.52), Ped_1 (-0.92, -3.22), Curb (-2.78) & Greenbelt (-3.51)!
    shg = make_empty("Istanbul_Bus_Shelter", location=(-2.28, -3.25, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.08, 0.46, 0.04), M["mosque_limestone"], bevel=0.010, parent=shg)
    for px in (-0.44, 0.44):
        box_obj(f"Shelter_Base_{px:.2f}", (px, -0.15, 0.07), (0.08, 0.08, 0.08), M["ottoman_crimson"], bevel=0.008, parent=shg)
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.15, 0.43), 0.026, 0.80, M["ottoman_crimson"], vertices=12, parent=shg)
        box_obj(f"Shelter_Cap_{px:.2f}",  (px, -0.15, 0.82), (0.075, 0.075, 0.048), M["ottoman_brass"], bevel=0.008, parent=shg)
    # Ornate Ottoman crimson & brass canopy with Bosphorus tinted glass skylight (`Mat_Bamboo_Glass`)
    box_obj("Shelter_Canopy_Main",  (0.0, 0.00, 0.87), (1.16, 0.54, 0.052), M["ottoman_crimson"], bevel=0.016, rotation=(math.radians(6), 0, 0), parent=shg)
    box_obj("Shelter_Canopy_Glass", (0.0, 0.00, 0.898), (0.98, 0.34, 0.022), M["bamboo_glass"], bevel=0.006, rotation=(math.radians(6), 0, 0), parent=shg)
    box_obj("Shelter_Canopy_Crest", (0.0, 0.00, 0.928), (1.12, 0.055, 0.048), M["ottoman_brass"], bevel=0.008, parent=shg)
    # Illuminated Istanbul Metro / Tram Transit Map Lightbox
    box_obj("Shelter_BackFrame",   (0.0, -0.16, 0.44), (0.82, 0.060, 0.54), M["ottoman_crimson"], bevel=0.012, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.125, 0.45), (0.72, 0.014, 0.42), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.195, 0.45), (0.72, 0.014, 0.42), M["transit_map"], bevel=0.004, parent=shg)
    # Warm Ottoman walnut & brass bench
    box_obj("Shelter_BenchSeat", (0.0, 0.05, 0.16), (0.74, 0.16, 0.036), M["balat_walnut"], bevel=0.008, parent=shg)
    for lx in (-0.28, 0.28):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.05, 0.085), (0.038, 0.14, 0.14), M["ottoman_brass"], bevel=0.005, parent=shg)

    # 2. Red-and-Blue 'M' Istanbul Metro Totem at (-2.14, -0.94)
    mg = make_empty("Istanbul_Metro_Totem", location=(-2.14, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.088, 0.10, M["metro_blue"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.56), 0.032, 1.02, M["metal_light"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.10), (0.36, 0.08, 0.36), M["metro_logo"], M["metro_blue"], face_axis="y", parent=mg)

    # 3. Istanbul Çay & Simit Vending Kiosk tucked cleanly on right sidewalk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["balat_cream"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["ottoman_crimson"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Slender Mediterranean Cypresses & Green Bosphorus Plane Trees (clear of lamps, shelter & peds!)
    build_mediterranean_cypress("Tree_IST_Cypress_West",   (-3.46, -0.45, 0.0), 1.06, M, fg, seed=901)
    build_mediterranean_cypress("Tree_IST_Cypress_RightF", ( 3.44, -3.32, 0.0), 0.96, M, fg, seed=902)
    # Lush Bosphorus Green Plane Tree on the open right-side boulevard (since shelter is on LEFT!)
    plane_mats = [M["foliage_green"], M["foliage_light"]]
    build_tree_generic("Tree_IST_Plane_RightMid", (3.44, 1.15, 0.0), 0.96, M["tree_bark"], plane_mats, M, fg, seed=903, style="round")

    return fg


# ---------------------------------------------------------------------------
# Istanbul Vehicles: Bright Yellow Istanbul Taxi + Turquoise-White Bosphorus Dolmuş
# ---------------------------------------------------------------------------
def build_istanbul_vehicles(root, M):
    # 1. Signature Bright Yellow Istanbul Taxi with classic black-and-gold taxi checker side band!
    taxi = build_city_car("Anim_Car_Taxi", (-1.95, -2.35, -0.04), 0.0, M["ist_taxi_yellow"], M["ist_taxi_yellow"], M, root, style="taxi")
    for side_y in (-0.210, 0.210):
        for ci in range(5):
            cx = -0.16 + ci * 0.08
            cmat = M["metal_dark"] if ci % 2 == 0 else M["balat_cream"]
            box_obj(f"IST_TaxiCheck_{side_y:.2f}_{ci}", (cx, side_y, 0.175), (0.068, 0.012, 0.036), cmat, bevel=0.002, parent=taxi)

    # 2. Turquoise-and-White Bosphorus Dolmuş Mini-Bus!
    dolmus = build_city_car("Anim_Car_KeiVan", (2.48, 1.25, -0.04), 90.0, M["dolmus_turq"], M["car_white"], M, root, style="van")
    box_obj("IST_Dolmus_Belt",  (0.0, 0.0, 0.18), (0.754, 0.422, 0.044), M["car_white"], bevel=0.008, parent=dolmus)
    box_obj("IST_Dolmus_Board", (0.28, 0.0, 0.44), (0.12, 0.26, 0.045), M["ist_taxi_yellow"], bevel=0.008, parent=dolmus)
    return taxi, dolmus


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_istanbul_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_istanbul_textures()
    M = create_istanbul_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=902, bush_accent_mat=M["tulip_red"])
    build_galata_tower(root, M)
    build_blue_mosque(root, M)
    build_balat_tea_house(root, M)
    vg, train_g = build_elevated_metro(
        root,
        M,
        stripe_mat=M["tram_cream"],
        portal_accent_mat=M["ottoman_brass"],
        flower_mats=[M["tulip_red"], M["tulip_gold"], M["tulip_cream"]],
        seed=904,
    )
    # Add vintage Istiklal Tram brass rooftop pantograph bow on middle car!
    mid_car = bpy.data.objects.get("Train_Car_1")
    if mid_car is not None:
        tube_curve(
            "Istiklal_Pantograph",
            [(-0.22, 0.0, 0.66), (-0.06, 0.0, 0.80), (0.06, 0.0, 0.80), (0.22, 0.0, 0.66)],
            0.012,
            M["ottoman_brass"],
            parent=mid_car,
            bevel_res=2,
        )
        box_obj("Istiklal_PantoBar", (0.0, 0.0, 0.81), (0.025, 0.28, 0.018), M["metal_dark"], bevel=0.003, parent=mid_car)

    build_istanbul_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["ottoman_crimson"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    build_istanbul_vehicles(root, M)
    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    # Clouds cleanly spaced > 1.45 horizontally from Galata Tower spire (-2.42, 0.88, 5.20) & Blue Mosque (0.26, 1.46, 3.44)!
    build_standard_clouds(root, M, loc1=(-4.18, 2.05, 5.65), loc2=(1.62, 2.52, 4.42))

    setup_studio_and_export(
        root,
        city_slug="istanbul",
        opts=opts,
        sky_top="#6aa8e2",
        sky_mid="#cae2f4",
        sky_bot="#f5ecde",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_istanbul_diorama()
