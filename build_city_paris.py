"""Paris (巴黎) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Eiffel Tower (埃菲尔铁塔) — unmistakable wrought-iron bronze-brown gracefully curving
                4-legged open-lattice iron tower (z = 0..5.58) with 4 bottom semicircular decorative arches,
                1st & 2nd cantilevered observation decks with glowing pavilions, tapered upper lattice spire,
                summit cupola & broadcast mast, and warm champagne-gold night sparkle beacons (`Mat_CBD_LED_Gold`)!
  - Back-Right: Arc de Triomphe (凯旋门) — monumental warm Parisian cream-limestone triumphal arch
                (z = 0..3.12, y_max <= 2.45) with deep central vaulted semicircular archway + transverse side arches,
                carved bas-relief sculptural panels, bold classical cornice ledges with dentils, attic frieze with
                victory medallion shields, Eternal Flame brazier, and warm glowing arch interior uplights!
  - Front-Ctr:  Saint-Germain Haussmann Corner Café & Boulangerie (`CAFÉ PARIS` / `BISTRO` / `BOULANGERIE`) —
                cream Parisian limestone facade with steep charcoal-blue zinc Mansard roof & dormer windows,
                delicate black wrought-iron Juliet balconies, burgundy-and-cream striped awning (`y >= -1.12`),
                Parisian bistro round marble tables & woven chairs with croissants/espresso, complete 360° back
                courtyard (`ST-GERMAIN`), and 4 vintage brass café globe lanterns (`Anim_Lantern_0..3`).
  - Elevated:   Paris Métro RATP Turquoise-White elevated train + crimson geranium & lavender viaduct planters.
  - Street:     Iconic Art Nouveau Guimard green `MÉTRO` arch totem with amber globe lamps, sleek white-and-navy
                Paris Taxi (`Anim_Car_Taxi`), vintage cream-red Citroën-style bakery van (`Anim_Car_KeiVan`),
                lush Parisian chestnut trees, and classic dark-green Parisian Wallace/Morris-inspired bus shelter
                on LEFT `(-2.42, -3.28)` (clear of Greenbelt & `Anim_Pedestrian_1` at `(-0.92, -3.22)`).

Outputs:
  models/paris.blend, models/paris.glb, models/paris_preview.png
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
# Procedural Textures & Crisp Parisian Signage
# ---------------------------------------------------------------------------
def generate_paris_textures():
    textures = generate_common_textures(seed=33, sidewalk_tint=(0.82, 0.80, 0.77))

    # 1. Main Café Fascia Sign (Mat_Qilou_Sign): CAFÉ PARIS
    textures["cafe_main_sign"] = make_cjk_sign_image(
        "Tex_Paris_Cafe_Main",
        "CAFÉ PARIS",
        bg_hex="#6b1424",
        fg_hex="#ffe89c",
        border_hex="#e0b648",
        width=512,
        height=144,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Bistro Plaque (Mat_PA_Sign): BISTRO
    textures["cafe_bistro_sign"] = make_cjk_sign_image(
        "Tex_Paris_Bistro",
        "BISTRO",
        bg_hex="#182b4d",
        fg_hex="#fff0c8",
        border_hex="#d9b252",
        width=384,
        height=150,
        vertical=False,
        font_style="serif",
    )
    # 3. Side Boulangerie Plaque facing Road B (Mat_Neon_Pink): BOULANGERIE
    textures["cafe_boul_sign"] = make_cjk_sign_image(
        "Tex_Paris_Boulangerie",
        "BOULANGERIE",
        bg_hex="#541822",
        fg_hex="#fff4cc",
        border_hex="#e6be58",
        width=512,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Back 360° Courtyard Street Plaque (Mat_Neon_Purple): ST-GERMAIN
    textures["paris_back_sign"] = make_cjk_sign_image(
        "Tex_Paris_Back",
        "ST-GERMAIN",
        bg_hex="#143a70",
        fg_hex="#ffffff",
        border_hex="#2fa36b",
        width=512,
        height=150,
        vertical=False,
        font_style="sans",
    )
    # 5. Art Nouveau Guimard Métro Sign (Mat_Metro_Logo): MÉTRO
    textures["metro_logo"] = make_cjk_sign_image(
        "Tex_Paris_Metro",
        "MÉTRO",
        bg_hex="#184f39",
        fg_hex="#ffe37a",
        border_hex="#d9b248",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    return textures


def create_paris_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#b58355", soil_dark_hex="#5c4c43", night_mode=night_mode)
    em_sign = 2.4 if night_mode else 0.16

    def replace_mat(key, name, *args, **kwargs):
        old = M.get(key)
        if old is not None:
            bpy.data.materials.remove(old, do_unlink=True)
        M[key] = make_mat(name, *args, **kwargs)

    # Refine architectural glass (exact contract names — zero .001 suffixes!)
    replace_mat(
        "pa_glass",
        "Mat_PA_Glass",
        hex_col("#3a6a8c"),
        roughness=0.14,
        metallic=0.22,
        specular=0.80,
        coat=0.52,
    )
    replace_mat(
        "bamboo_glass",
        "Mat_Bamboo_Glass",
        hex_col("#5a8ea8"),
        roughness=0.14,
        metallic=0.18,
        specular=0.78,
        coat=0.50,
    )
    # Champagne-gold hero Eiffel Tower sparkle beacons (exact Mat_CBD_LED_Gold contract!)
    replace_mat(
        "cbd_led_gold",
        "Mat_CBD_LED_Gold",
        hex_col("#f5d98a") if not night_mode else hex_col("#ffd24d"),
        roughness=0.20,
        metallic=0.35,
        emission_color=hex_col("#ffd154"),
        emission_strength=3.2 if night_mode else 0.24,
    )
    # Romantic Parisian vintage brass café globe lantern glow (exact Mat_Lantern_Red contract!)
    replace_mat(
        "lantern_red",
        "Mat_Lantern_Red",
        hex_col("#f58a42"),
        roughness=0.22,
        emission_color=hex_col("#ffab4c"),
        emission_strength=3.0 if night_mode else 0.45,
    )

    M.update({
        # Eiffel Tower Iconic Wrought-Iron Bronze-Brown ("Eiffel Tower Brown")
        "eiffel_iron": make_mat("Mat_Paris_Eiffel_Iron", hex_col("#755b48"), roughness=0.38, metallic=0.58, specular=0.58),
        "eiffel_iron_dark": make_mat("Mat_Paris_Eiffel_IronDark", hex_col("#523f32"), roughness=0.44, metallic=0.54),
        "eiffel_iron_light": make_mat("Mat_Paris_Eiffel_IronLight", hex_col("#91755e"), roughness=0.34, metallic=0.60),

        # Parisian Cream Cut Limestone (richer sculptural relief contrast for Arc de Triomphe & Haussmann!)
        "paris_stone": make_mat("Mat_Paris_Limestone", hex_col("#eadbc2"), roughness=0.62, specular=0.20),
        "paris_stone_warm": make_mat("Mat_Paris_Limestone_Warm", hex_col("#d1c0a0"), roughness=0.68, specular=0.18),
        "paris_stone_light": make_mat("Mat_Paris_Limestone_Light", hex_col("#f8f1e2"), roughness=0.54, specular=0.22),
        "paris_cobble": make_mat("Mat_Paris_Cobble", hex_col("#b5afa4"), roughness=0.78, specular=0.18),

        # Haussmann Mansard Zinc Roof, Bordeaux Awning & Brass Accents
        "mansard_zinc": make_mat("Mat_Paris_Mansard_Zinc", hex_col("#3e4d60"), roughness=0.40, metallic=0.36, specular=0.48),
        "mansard_trim": make_mat("Mat_Paris_Mansard_Trim", hex_col("#6c7d91"), roughness=0.36, metallic=0.44),
        "bistro_burgundy": make_mat("Mat_Paris_Burgundy", hex_col("#7d1829"), roughness=0.48, coat=0.18),
        "bistro_cream": make_mat("Mat_Paris_Cream", hex_col("#f7f0e1"), roughness=0.52),
        "paris_brass": make_mat("Mat_Paris_Brass", hex_col("#deb246"), roughness=0.26, metallic=0.74, specular=0.66),
        "croissant_gold": make_mat("Mat_Paris_Croissant", hex_col("#df9836"), roughness=0.52),

        # Paris Transit: RATP Turquoise, Guimard Art Nouveau Green, Paris Taxi Navy & Bakery Van Red
        "ratp_turquoise": make_mat("Mat_Paris_RATP_Turquoise", hex_col("#00a88f"), roughness=0.24, coat=0.52),
        "paris_navy": make_mat("Mat_Paris_Navy", hex_col("#19325c"), roughness=0.24, coat=0.55),
        "guimard_green": make_mat("Mat_Paris_Guimard_Green", hex_col("#1a583f"), roughness=0.36, metallic=0.38, coat=0.28),
        "guimard_amber": make_mat("Mat_Paris_Guimard_Amber", hex_col("#ff992b"), roughness=0.18, emission_color=hex_col("#ffaa38"), emission_strength=2.8 if night_mode else 0.65),
        "van_cream": make_mat("Mat_Paris_Van_Cream", hex_col("#f5ebd6"), roughness=0.28, coat=0.46),
        "van_red": make_mat("Mat_Paris_Van_Red", hex_col("#bd2632"), roughness=0.24, coat=0.52),

        # Parisian Chestnut Foliage & Romantic Floral Accents
        "chestnut_bark": make_mat("Mat_Paris_Chestnut_Bark", hex_col("#5e4736"), roughness=0.84),
        "chestnut_deep": make_mat("Mat_Paris_Chestnut_Deep", hex_col("#2a6b39"), roughness=0.64),
        "chestnut_mid": make_mat("Mat_Paris_Chestnut_Mid", hex_col("#458c44"), roughness=0.62),
        "chestnut_bright": make_mat("Mat_Paris_Chestnut_Bright", hex_col("#6aa852"), roughness=0.60),
        "flower_geranium": make_mat("Mat_Paris_Geranium", hex_col("#d9293e"), roughness=0.46),
        "flower_lavender": make_mat("Mat_Paris_Lavender", hex_col("#8b66cf"), roughness=0.48),
        "flower_cream": make_mat("Mat_Paris_CreamFlower", hex_col("#f7e3cc"), roughness=0.48),

        # Signage (WebGL Emissive Contract Names!)
        "cafe_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#6b1424"), roughness=0.24, emission_strength=em_sign, image=textures["cafe_main_sign"], image_emission=True),
        "cafe_bistro_sign": make_mat("Mat_PA_Sign", hex_col("#182b4d"), roughness=0.24, emission_strength=em_sign, image=textures["cafe_bistro_sign"], image_emission=True),
        "cafe_boul_sign": make_mat("Mat_Neon_Pink", hex_col("#541822"), roughness=0.24, emission_strength=em_sign, image=textures["cafe_boul_sign"], image_emission=True),
        "paris_back_sign": make_mat("Mat_Neon_Purple", hex_col("#143a70"), roughness=0.22, emission_strength=em_sign, image=textures["paris_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#184f39"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),
    })
    return M


# ---------------------------------------------------------------------------
# Custom Geometry Helper: Crisp Vaulted Arch Spandrel Block for Arc de Triomphe
# ---------------------------------------------------------------------------
def build_arch_spandrel(name, half_span, z_spring, z_top, thickness, axis, mat, parent, arch_steps=16):
    """Build a crisp manifold semicircular arch spandrel extruded along Y (axis='y') or X (axis='x')."""
    bm = bmesh.new()
    ht = thickness * 0.5
    # 2D profile in (u, z): top-left -> top-right -> bottom-right -> semicircular arch right-to-left -> bottom-left
    prof = [(-half_span, z_top), (half_span, z_top)]
    for k in range(arch_steps + 1):
        ang = (k / float(arch_steps)) * math.pi  # 0 (right) -> pi (left)
        u = math.cos(ang) * half_span
        z = z_spring + math.sin(ang) * half_span
        prof.append((u, z))

    if axis == "y":
        v_front = [bm.verts.new((u, -ht, z)) for (u, z) in prof]
        v_back = [bm.verts.new((u,  ht, z)) for (u, z) in prof]
    else:
        v_front = [bm.verts.new((-ht, u, z)) for (u, z) in prof]
        v_back = [bm.verts.new(( ht, u, z)) for (u, z) in prof]
    bm.verts.ensure_lookup_table()
    bm.faces.new(v_front)
    bm.faces.new(list(reversed(v_back)))
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([v_front[i], v_front[j], v_back[j], v_back[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


# ---------------------------------------------------------------------------
# Landmark #1: Eiffel Tower (埃菲尔铁塔, z ≈ 5.58)
# ---------------------------------------------------------------------------
def build_eiffel_tower(root, M):
    # Centered at (-2.46, 1.26, 0.0), Champ de Mars plinth 1.60 x 1.60 -> y_max = 2.06 << 2.63 (viaduct)
    eg = make_empty("Landmark_Eiffel_Tower", location=(-2.46, 1.26, 0.0), parent=root)

    # 1. Champ de Mars Stone Terrace & Formal Lawn Base
    box_obj("Eiffel_Plaza_Base", (0.0, 0.0, 0.04), (1.60, 1.60, 0.08), M["paris_stone_warm"], bevel=0.018, parent=eg)
    box_obj("Eiffel_Center_Lawn",(0.0, 0.0, 0.082), (0.88, 0.88, 0.025), M["lawn_green"], bevel=0.008, parent=eg)

    # Smooth exponential Eiffel Tower profile helper: returns (leg_center_offset, leg_half_width)
    def leg_profile(z):
        # Tuned to match Gustave Eiffel's iconic sweeping silhouette!
        t = max(0.0, min(1.0, z / 4.65))
        cx = 0.54 * ((1.0 - t) ** 1.55) + 0.045
        hw = 0.155 * ((1.0 - t) ** 1.45) + 0.018
        return cx, hw

    def strut(name, p0, p1, radius=0.016, mat=None):
        tube_curve(name, [p0, p1], radius, mat or M["eiffel_iron"], parent=eg, bevel_res=2)

    # 2. Four Stone Foundation Piers & Curving Open-Lattice Iron Legs (z = 0.08 .. 2.34)
    z_samples_lo = [0.08, 0.36, 0.66, 0.96, 1.16, 1.44, 1.72, 2.00, 2.30]
    for lx_s in (-1.0, 1.0):
        for ly_s in (-1.0, 1.0):
            tag = f"{'E' if lx_s > 0 else 'W'}{'N' if ly_s > 0 else 'S'}"
            cx0, hw0 = leg_profile(0.08)
            # Classical Parisian masonry pedestal beneath each wrought-iron leg
            box_obj(f"Eiffel_Pier_{tag}", (lx_s * cx0, ly_s * cx0, 0.11), (hw0 * 2.45, hw0 * 2.45, 0.14), M["paris_stone"], bevel=0.014, parent=eg)

            # 4 curving corner chords per leg (creates genuine see-through open iron lattice!)
            chord_pts = {c: [] for c in range(4)}
            corner_signs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            for z in z_samples_lo:
                cx, hw = leg_profile(z)
                for ci, (dx, dy) in enumerate(corner_signs):
                    px = lx_s * cx + dx * hw
                    py = ly_s * cx + dy * hw
                    chord_pts[ci].append((px, py, z))
            for ci in range(4):
                tube_curve(f"Eiffel_Chord_{tag}_{ci}", chord_pts[ci], 0.022, M["eiffel_iron"], parent=eg, bevel_res=2)

            # Horizontal tie-frames & crisp X-bracing diagonals on each leg tier
            for zi in range(len(z_samples_lo) - 1):
                for ci in range(4):
                    cn = (ci + 1) % 4
                    p_bl = chord_pts[ci][zi]
                    p_br = chord_pts[cn][zi]
                    p_tl = chord_pts[ci][zi + 1]
                    p_tr = chord_pts[cn][zi + 1]
                    # Horizontal brace at bottom of tier
                    if zi > 0:
                        strut(f"Eiffel_LegH_{tag}_{zi}_{ci}", p_bl, p_br, radius=0.012, mat=M["eiffel_iron_dark"])
                    # Diagonal X-truss lattice bars
                    strut(f"Eiffel_LegX1_{tag}_{zi}_{ci}", p_bl, p_tr, radius=0.011, mat=M["eiffel_iron"])
                    strut(f"Eiffel_LegX2_{tag}_{zi}_{ci}", p_br, p_tl, radius=0.011, mat=M["eiffel_iron"])

    # 3. Four Iconic Bottom Semicircular Decorative Arches (z = 0.24 .. 1.02)
    arch_steps = 12
    for face_tag, axis_y, sign in (("F", True, -1.0), ("B", True, 1.0), ("R", False, 1.0), ("L", False, -1.0)):
        arch_outer = []
        arch_inner = []
        for k in range(arch_steps + 1):
            ang = (k / float(arch_steps)) * math.pi  # 0 .. pi
            u = math.cos(ang) * 0.48
            z = 0.24 + math.sin(ang) * 0.72
            cx_z, hw_z = leg_profile(z)
            # Follow the inward sweep of the legs so the arch sits seamlessly flush!
            v_pos = sign * (cx_z + hw_z * 0.45)
            p_in = (u, v_pos, z) if axis_y else (v_pos, u, z)
            p_out = (u * 0.98, v_pos * 1.02, z + 0.075) if axis_y else (v_pos * 1.02, u * 0.98, z + 0.075)
            arch_inner.append(p_in)
            arch_outer.append(p_out)
        tube_curve(f"Eiffel_ArchIn_{face_tag}", arch_inner, 0.022, M["eiffel_iron_dark"], parent=eg, bevel_res=2)
        tube_curve(f"Eiffel_ArchOut_{face_tag}", arch_outer, 0.017, M["eiffel_iron_light"], parent=eg, bevel_res=2)
        # Delicate vertical spandrel lattice bars connecting arch ring up to 1st observation deck!
        for k in range(2, arch_steps - 1, 2):
            p_a = arch_outer[k]
            p_top = (p_a[0], sign * 0.46, 1.12) if axis_y else (sign * 0.46, p_a[1], 1.12)
            if p_a[2] < 1.08:
                strut(f"Eiffel_ArchSpandrel_{face_tag}_{k}", p_a, p_top, radius=0.010, mat=M["eiffel_iron"])

    # 4. 1st Observation Deck (z = 1.12 .. 1.32) — Iconic Wide Iron Gallery & Warm Restaurant Pavilion
    box_obj("Eiffel_Deck1_Base",   (0.0, 0.0, 1.15), (1.06, 1.06, 0.075), M["eiffel_iron_dark"], bevel=0.014, parent=eg)
    box_obj("Eiffel_Deck1_Pav",    (0.0, 0.0, 1.24), (0.86, 0.86, 0.13),  M["pa_glass"], bevel=0.010, parent=eg)
    box_obj("Eiffel_Deck1_Warm",   (0.0, 0.0, 1.24), (0.76, 0.76, 0.10),  M["window_lit_warm"], bevel=0.006, parent=eg)
    box_obj("Eiffel_Deck1_Rail",   (0.0, 0.0, 1.31), (1.08, 1.08, 0.045), M["eiffel_iron_light"], bevel=0.008, parent=eg)
    # Champagne-gold LED light ring around 1st deck
    box_obj("Eiffel_Deck1_LED",    (0.0, 0.0, 1.185),(1.09, 1.09, 0.022), M["cbd_led_gold"], bevel=0.004, parent=eg)
    # Miniature iron parapet pillars along 1st deck railing
    for side_s in (-0.51, 0.51):
        for off in (-0.36, -0.12, 0.12, 0.36):
            box_obj(f"Eiffel_D1ColX_{side_s:.2f}_{off:.2f}", (off, side_s, 1.24), (0.028, 0.028, 0.14), M["eiffel_iron"], bevel=0.004, parent=eg)
            box_obj(f"Eiffel_D1ColY_{side_s:.2f}_{off:.2f}", (side_s, off, 1.24), (0.028, 0.028, 0.14), M["eiffel_iron"], bevel=0.004, parent=eg)

    # 5. 2nd Observation Deck (z = 2.26 .. 2.46) — Sleek Two-Tier Observation Balcony
    box_obj("Eiffel_Deck2_Base",   (0.0, 0.0, 2.29), (0.64, 0.64, 0.068), M["eiffel_iron_dark"], bevel=0.012, parent=eg)
    box_obj("Eiffel_Deck2_Pav",    (0.0, 0.0, 2.38), (0.50, 0.50, 0.12),  M["pa_glass"], bevel=0.008, parent=eg)
    box_obj("Eiffel_Deck2_Warm",   (0.0, 0.0, 2.38), (0.42, 0.42, 0.085), M["window_lit_warm"], bevel=0.005, parent=eg)
    box_obj("Eiffel_Deck2_Rail",   (0.0, 0.0, 2.45), (0.66, 0.66, 0.040), M["eiffel_iron_light"], bevel=0.008, parent=eg)
    box_obj("Eiffel_Deck2_LED",    (0.0, 0.0, 2.325),(0.67, 0.67, 0.020), M["cbd_led_gold"], bevel=0.004, parent=eg)

    # 6. Upper Tapered Lattice Spire Shaft (z = 2.44 .. 4.66) — Gracefully Merging 4-Chord Tower!
    z_spire = [2.44, 2.74, 3.06, 3.38, 3.70, 4.02, 4.34, 4.66]
    spire_chords = {ci: [] for ci in range(4)}
    c_signs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for z in z_spire:
        cx, hw = leg_profile(z)
        r_out = cx + hw
        for ci, (sx, sy) in enumerate(c_signs):
            spire_chords[ci].append((sx * r_out, sy * r_out, z))
    for ci in range(4):
        tube_curve(f"Eiffel_SpireChord_{ci}", spire_chords[ci], 0.024, M["eiffel_iron"], parent=eg, bevel_res=2)

    # Diagonal X-bracing lattice tiers + sparkling champagne-gold night beacons up the shaft!
    for zi in range(len(z_spire) - 1):
        for ci in range(4):
            cn = (ci + 1) % 4
            p_bl = spire_chords[ci][zi]
            p_br = spire_chords[cn][zi]
            p_tl = spire_chords[ci][zi + 1]
            p_tr = spire_chords[cn][zi + 1]
            strut(f"Eiffel_SpireH_{zi}_{ci}", p_bl, p_br, radius=0.013, mat=M["eiffel_iron_dark"])
            strut(f"Eiffel_SpireX1_{zi}_{ci}", p_bl, p_tr, radius=0.012, mat=M["eiffel_iron"])
            strut(f"Eiffel_SpireX2_{zi}_{ci}", p_br, p_tl, radius=0.012, mat=M["eiffel_iron"])
        # Iconic Eiffel Tower champagne-gold sparkle beacons on alternating tiers!
        if zi in (1, 3, 5):
            for ci in range(4):
                pt = spire_chords[ci][zi]
                sphere_obj(f"Eiffel_Sparkle_{zi}_{ci}", (pt[0] * 1.08, pt[1] * 1.08, pt[2]), 0.022, M["cbd_led_gold"], subdivisions=2, parent=eg)

    # Subtle internal central elevator glass shaft inside upper spire
    cyl_obj("Eiffel_Elevator_Core", (0.0, 0.0, 3.55), 0.068, 2.15, M["pa_glass"], vertices=8, radius2=0.036, parent=eg)

    # 7. Summit Observation Deck, Lantern Cupola & Broadcast Spire (z = 4.66 .. 5.60)!
    box_obj("Eiffel_Top_Deck",   (0.0, 0.0, 4.69), (0.28, 0.28, 0.065), M["eiffel_iron_dark"], bevel=0.010, parent=eg)
    box_obj("Eiffel_Top_Glass",  (0.0, 0.0, 4.80), (0.20, 0.20, 0.16),  M["window_lit_warm"], bevel=0.008, parent=eg)
    box_obj("Eiffel_Top_Crown",  (0.0, 0.0, 4.90), (0.25, 0.25, 0.045), M["eiffel_iron_light"], bevel=0.008, parent=eg)
    box_obj("Eiffel_Top_LED",    (0.0, 0.0, 4.72), (0.29, 0.29, 0.022), M["cbd_led_gold"], bevel=0.004, parent=eg)
    # Lantern cupola dome + champagne-gold revolving lighthouse beacon + slender broadcast antenna
    cyl_obj("Eiffel_Cupola_Base",(0.0, 0.0, 4.99), 0.095, 0.14, M["eiffel_iron"], vertices=12, radius2=0.055, parent=eg)
    sphere_obj("Eiffel_Beacon_Dome", (0.0, 0.0, 5.08), (0.072, 0.072, 0.062), M["cbd_led_gold"], subdivisions=2, parent=eg)
    cyl_obj("Eiffel_Antenna_Lo", (0.0, 0.0, 5.26), 0.026, 0.28, M["eiffel_iron_dark"], vertices=10, radius2=0.014, parent=eg)
    cyl_obj("Eiffel_Antenna_Hi", (0.0, 0.0, 5.48), 0.013, 0.22, M["eiffel_iron_light"], vertices=8, radius2=0.005, parent=eg)
    # Subtle evening beacon accent rings on broadcast mast (ensures all dynamic LED contract materials glow!)
    cyl_obj("Eiffel_Beacon_Cyan",    (0.0, 0.0, 5.22), 0.032, 0.022, M["cbd_led_cyan"], vertices=10, parent=eg)
    cyl_obj("Eiffel_Beacon_Magenta", (0.0, 0.0, 5.34), 0.024, 0.020, M["cbd_led_magenta"], vertices=10, parent=eg)
    sphere_obj("Eiffel_Spire_Tip",   (0.0, 0.0, 5.60), 0.024, M["cbd_led_gold"], subdivisions=2, parent=eg)

    return eg


# ---------------------------------------------------------------------------
# Landmark #2: Arc de Triomphe (凯旋门, z ≈ 3.12, y_max <= 2.45)
# ---------------------------------------------------------------------------
def build_arc_de_triomphe(root, M):
    # Centered at (0.28, 1.56, 0.0), radial cobblestone plaza 1.62 x 1.16 -> y_max = 2.14 <= 2.45 (clear of viaduct!)
    ag = make_empty("Landmark_Arc_De_Triomphe", location=(0.28, 1.56, 0.0), parent=root)

    # 1. Place Charles de Gaulle Radial Cobblestone Terrace & Eternal Flame Brazier
    box_obj("Arc_Plaza_Base", (0.0, 0.0, 0.045), (1.62, 1.16, 0.09), M["paris_cobble"], bevel=0.018, parent=ag)
    box_obj("Arc_Plaza_Step", (0.0, 0.0, 0.115), (1.50, 0.94, 0.06), M["paris_stone_warm"], bevel=0.014, parent=ag)
    # Eternal Flame of the Unknown Soldier right beneath the central vault!
    cyl_obj("Arc_Flame_Plinth", (0.0, 0.0, 0.16), 0.10, 0.035, M["eiffel_iron_dark"], vertices=16, parent=ag)
    sphere_obj("Arc_Eternal_Flame", (0.0, 0.0, 0.205), (0.038, 0.038, 0.062), M["cbd_led_gold"], subdivisions=2, parent=ag)

    # 2. Monumental Four Corner Limestone Piers Framing Central Vault + Transverse Side Arches!
    W = 1.44   # X span: [-0.72, +0.72]
    D = 0.78   # Y span: [-0.39, +0.39]
    main_half = 0.27   # Main vault width = 0.54
    side_half = 0.15   # Transverse arch width = 0.30
    z_base = 0.14
    z_side_spring = 1.06
    z_main_spring = 1.54
    z_entab = 2.12

    pier_w = (W * 0.5) - main_half   # 0.45
    pier_d = (D * 0.5) - side_half   # 0.24
    px_c = main_half + pier_w * 0.5  # 0.495
    py_c = side_half + pier_d * 0.5  # 0.270

    # Four corner stone piers rising from z_base to z_entab
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tag = f"{'R' if sx > 0 else 'L'}{'B' if sy > 0 else 'F'}"
            box_obj(f"Arc_Pier_{tag}", (sx * px_c, sy * py_c, 0.5 * (z_base + z_entab)), (pier_w, pier_d, z_entab - z_base), M["paris_stone"], bevel=0.014, parent=ag)
            # Rusticated plinth pedestal base wrapping each corner pier
            box_obj(f"Arc_PierFoot_{tag}", (sx * px_c, sy * py_c, z_base + 0.12), (pier_w + 0.04, pier_d + 0.04, 0.24), M["paris_stone_warm"], bevel=0.012, parent=ag)

    # Transverse side-arch spandrels linking front & back piers over the side openings (x = ±px_c)
    for sx, tag in ((-1.0, "L"), (1.0, "R")):
        sp = build_arch_spandrel(f"Arc_SideArch_{tag}", side_half, z_side_spring, z_entab, pier_w, "x", M["paris_stone"], ag, arch_steps=12)
        sp.location = (sx * px_c, 0.0, 0.0)
        # Side impost cornice ledge at z_side_spring
        box_obj(f"Arc_SideImpost_{tag}", (sx * px_c, 0.0, z_side_spring), (pier_w + 0.05, D + 0.06, 0.06), M["paris_stone_light"], bevel=0.010, parent=ag)

    # Main Central Vaulted Archway Spandrel spanning across the full depth Y (z = 1.54 .. 2.12)!
    build_arch_spandrel("Arc_MainVault_Spandrel", main_half, z_main_spring, z_entab, D, "y", M["paris_stone"], ag, arch_steps=18)

    # Crisp projecting semicircular stone archivolt moldings & carved keystones on Front (-Y) and Back (+Y)
    for sy, tag in ((-1.0, "F"), (1.0, "B")):
        pts_arch = []
        for k in range(15):
            ang = (k / 14.0) * math.pi
            pts_arch.append((math.cos(ang) * (main_half + 0.02), sy * (D * 0.5 + 0.015), z_main_spring + math.sin(ang) * (main_half + 0.02)))
        tube_curve(f"Arc_Archivolt_{tag}", pts_arch, 0.024, M["paris_stone_light"], parent=ag, bevel_res=3)
        # Classical carved keystone crowning the main arch!
        box_obj(f"Arc_Keystone_{tag}", (0.0, sy * (D * 0.5 + 0.025), z_main_spring + main_half + 0.03), (0.095, 0.055, 0.14), M["paris_stone_light"], bevel=0.010, parent=ag)

    # Horizontal impost cornice bands flanking the main arch piers at z_main_spring (iconic Arc de Triomphe line!)
    for sx, tag in ((-1.0, "L"), (1.0, "R")):
        box_obj(f"Arc_MainImpost_{tag}", (sx * px_c, 0.0, z_main_spring), (pier_w + 0.06, D + 0.07, 0.085), M["paris_stone_light"], bevel=0.014, parent=ag)

    # 3. Sculpted Classical Bas-Relief Panels (like "La Marseillaise") on all 4 Front & Back Pier Faces!
    for sy, ftag in ((-1.0, "F"), (1.0, "B")):
        for sx, stag in ((-1.0, "L"), (1.0, "R")):
            # Lower monumental relief sculpture pedestal & carved relief cluster (z = 0.44 .. 1.38)
            box_obj(f"Arc_ReliefFrame_{ftag}_{stag}", (sx * px_c, sy * (D * 0.5 + 0.016), 0.90), (0.30, 0.032, 0.78), M["paris_stone_warm"], bevel=0.008, parent=ag)
            # Stylized carved sculptural wing/figure bas-relief masses catching raking sunlight!
            box_obj(f"Arc_ReliefCore_{ftag}_{stag}",  (sx * px_c, sy * (D * 0.5 + 0.038), 0.86), (0.19, 0.035, 0.54), M["paris_stone_light"], bevel=0.012, parent=ag)
            sphere_obj(f"Arc_ReliefWing_{ftag}_{stag}",(sx * px_c, sy * (D * 0.5 + 0.044), 1.12), (0.12, 0.032, 0.09), M["paris_stone_light"], subdivisions=2, parent=ag)
            # Upper rectangular victory relief frieze plaque above impost (z = 1.72 .. 1.98)
            box_obj(f"Arc_UpperPanel_{ftag}_{stag}",  (sx * px_c, sy * (D * 0.5 + 0.016), 1.84), (0.31, 0.028, 0.24), M["paris_stone_warm"], bevel=0.006, parent=ag)

    # Warm glowing architectural uplights tucked inside the inner arch pier walls!
    for sx, stag in ((-1.0, "L"), (1.0, "R")):
        for sy, ftag in ((-1.0, "F"), (1.0, "B")):
            box_obj(f"Arc_Uplight_{stag}_{ftag}", (sx * (main_half - 0.012), sy * 0.24, 0.86), (0.018, 0.14, 0.92), M["window_lit_warm"], bevel=0.004, parent=ag)
    # Warm glow panel tucked inside the upper vault crown coffer
    box_obj("Arc_Vault_CrownGlow", (0.0, 0.0, z_main_spring + main_half - 0.025), (0.20, D - 0.16, 0.026), M["window_lit_soft"], bevel=0.004, parent=ag)

    # 4. Bold Projecting Classical Entablature, Carved Frieze & Dentil Cornice (z = 2.12 .. 2.46)
    box_obj("Arc_Architrave",    (0.0, 0.0, 2.18), (W + 0.06, D + 0.06, 0.10), M["paris_stone_warm"], bevel=0.012, parent=ag)
    box_obj("Arc_Frieze_Band",   (0.0, 0.0, 2.29), (W + 0.03, D + 0.03, 0.12), M["paris_stone"], bevel=0.010, parent=ag)
    box_obj("Arc_Cornice_Main",  (0.0, 0.0, 2.40), (W + 0.18, D + 0.18, 0.10), M["paris_stone_light"], bevel=0.018, parent=ag)
    # Classical dentil blocks running beneath the main cornice on Front & Back!
    for sy, tag in ((-1.0, "F"), (1.0, "B")):
        for di in range(11):
            dx = -0.65 + di * 0.13
            box_obj(f"Arc_Dentil_{tag}_{di}", (dx, sy * (D * 0.5 + 0.055), 2.345), (0.055, 0.055, 0.045), M["paris_stone_light"], bevel=0.005, parent=ag)

    # 5. Iconic Attic Story with Carved Victory Medallion Shields & Crowning Cornice (z = 2.46 .. 3.12)!
    box_obj("Arc_Attic_Core", (0.0, 0.0, 2.74), (W - 0.02, D - 0.02, 0.56), M["paris_stone"], bevel=0.014, parent=ag)
    # Attic pilasters & circular carved victory shields across front & back (5 shields per face!)
    for sy, tag in ((-1.0, "F"), (1.0, "B")):
        for si in range(5):
            sx = -0.52 + si * 0.26
            box_obj(f"Arc_AtticPil_{tag}_{si}", (sx - 0.13, sy * (D * 0.5), 2.74), (0.055, 0.042, 0.48), M["paris_stone_light"], bevel=0.006, parent=ag)
            cyl_obj(f"Arc_Shield_{tag}_{si}", (sx, sy * (D * 0.5 + 0.012), 2.74), 0.072, 0.028, M["paris_stone_light"], vertices=16, rotation=(math.radians(90), 0, 0), parent=ag)
            cyl_obj(f"Arc_ShieldBoss_{tag}_{si}", (sx, sy * (D * 0.5 + 0.024), 2.74), 0.028, 0.020, M["paris_brass"], vertices=12, rotation=(math.radians(90), 0, 0), parent=ag)
        box_obj(f"Arc_AtticPilEnd_{tag}", (0.65, sy * (D * 0.5), 2.74), (0.055, 0.042, 0.48), M["paris_stone_light"], bevel=0.006, parent=ag)
    # Side shields on +X and -X attic faces
    for sx, tag in ((-1.0, "L"), (1.0, "R")):
        for sy_off in (-0.16, 0.16):
            cyl_obj(f"Arc_SideShield_{tag}_{sy_off:.2f}", (sx * (W * 0.5 + 0.012), sy_off, 2.74), 0.070, 0.028, M["paris_stone_light"], vertices=16, rotation=(0, math.radians(90), 0), parent=ag)

    # Bold crowning attic cornice & rooftop observation parapet
    box_obj("Arc_Top_Cornice", (0.0, 0.0, 3.04), (W + 0.12, D + 0.12, 0.085), M["paris_stone_light"], bevel=0.018, parent=ag)
    box_obj("Arc_Top_Parapet", (0.0, 0.0, 3.11), (W + 0.02, D + 0.02, 0.06),  M["paris_stone_warm"], bevel=0.012, parent=ag)

    return ag


# ---------------------------------------------------------------------------
# Hero Street Building: Saint-Germain Haussmann Corner Café & Boulangerie
# ---------------------------------------------------------------------------
def build_saint_germain_cafe(root, M):
    # Centered at (-0.32, -0.22, 0.0), W = 2.02, D = 1.06 -> front wall y = -0.75, back wall y = +0.31
    # Awning, bistro tables & lanterns strictly inside y >= -1.12 (curb at y = -1.18)!
    hg = make_empty("Hero_SaintGermain_Cafe", location=(-0.32, -0.22, 0.0), parent=root)
    W, D = 2.02, 1.06
    H_g, H_u = 0.80, 0.78

    # 1. Ground Floor: Parisian Cream Limestone Piers + Deep Bordeaux Café & Boulangerie Storefront!
    box_obj("Cafe_Ground_Core", (0.0, 0.04, H_g / 2.0), (W, D - 0.08, H_g), M["bistro_burgundy"], bevel=0.018, parent=hg)
    # Rusticated Parisian limestone corner piers
    for px in (-0.95, 0.95):
        box_obj(f"Cafe_StonePier_{px:.2f}", (px, 0.0, H_g / 2.0), (0.16, D + 0.02, H_g), M["paris_stone"], bevel=0.014, parent=hg)
    # Brass-framed glowing Parisian café & boulangerie showcase windows
    for bi, bx in enumerate((-0.56, 0.56)):
        wmat = M["shop_interior"] if bi == 0 else M["podium_glass"]
        box_obj(f"Cafe_WinFrame_{bi}", (bx, -D / 2.0 - 0.006, 0.44), (0.56, 0.050, 0.50), M["paris_brass"], bevel=0.008, parent=hg)
        box_obj(f"Cafe_WinGlass_{bi}", (bx, -D / 2.0 - 0.020, 0.44), (0.48, 0.026, 0.42), wmat, bevel=0.004, parent=hg)
        # Delicate brass mullion bars
        box_obj(f"Cafe_MullV_{bi}", (bx, -D / 2.0 - 0.032, 0.44), (0.018, 0.014, 0.42), M["paris_brass"], bevel=0.002, parent=hg)
        box_obj(f"Cafe_MullH_{bi}", (bx, -D / 2.0 - 0.032, 0.54), (0.48, 0.014, 0.018), M["paris_brass"], bevel=0.002, parent=hg)
    # Central glazed wooden Parisian café double door
    box_obj("Cafe_Door_Frame", (0.0, -D / 2.0, 0.38), (0.34, 0.048, 0.68), M["wood_dark"], bevel=0.008, parent=hg)
    box_obj("Cafe_Door_Glass", (0.0, -D / 2.0 - 0.014, 0.44), (0.24, 0.024, 0.44), M["shop_interior"], bevel=0.004, parent=hg)

    # Side Boulangerie showcase facing Road B (+X)
    box_obj("Cafe_SideWin_F", (W / 2.0 + 0.006, 0.04, 0.44), (0.048, 0.52, 0.48), M["paris_brass"], bevel=0.008, parent=hg)
    box_obj("Cafe_SideWin_G", (W / 2.0 + 0.018, 0.04, 0.44), (0.026, 0.44, 0.40), M["podium_glass"], bevel=0.004, parent=hg)

    # Iconic Burgundy-and-Cream Striped Parisian Canvas Awning (outer edge y_local = -0.73 -> y_world = -0.95 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["bistro_burgundy"] if si % 2 == 0 else M["bistro_cream"]
        box_obj(f"Cafe_Awning_{si}", (sx, -D / 2.0 - 0.09, H_g - 0.08), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)
    # Scalloped burgundy awning valance fringe
    box_obj("Cafe_Awning_Valance", (0.0, -D / 2.0 - 0.19, H_g - 0.14), (1.92, 0.020, 0.055), M["bistro_burgundy"], bevel=0.005, parent=hg)

    # Outdoor Parisian Bistro Round Marble Tables, Woven Chairs, Espresso & Golden Croissants!
    # Placed at y_local = -0.68 -> y_world = -0.90 (strictly >= -1.12 and clear of Ped_2 at (0.56, -1.06)!)
    for ti, tx in enumerate((-0.60, 0.36)):
        ty = -D / 2.0 - 0.15
        cyl_obj(f"Bistro_TableTop_{ti}",  (tx, ty, 0.195), 0.105, 0.020, M["bistro_cream"], vertices=18, parent=hg)
        cyl_obj(f"Bistro_TableRim_{ti}",  (tx, ty, 0.194), 0.110, 0.014, M["paris_brass"], vertices=18, parent=hg)
        cyl_obj(f"Bistro_TablePed_{ti}",  (tx, ty, 0.098), 0.018, 0.18, M["metal_dark"], vertices=10, parent=hg)
        cyl_obj(f"Bistro_TableFoot_{ti}", (tx, ty, 0.015), 0.068, 0.022, M["metal_dark"], vertices=12, parent=hg)
        # Espresso cup + golden curved croissant on table!
        cyl_obj(f"Bistro_Espresso_{ti}",  (tx - 0.032, ty, 0.222), 0.018, 0.034, M["bistro_cream"], vertices=10, parent=hg)
        sphere_obj(f"Bistro_Croissant_{ti}", (tx + 0.034, ty + 0.01, 0.218), (0.038, 0.022, 0.018), M["croissant_gold"], subdivisions=2, parent=hg)
        # Pair of Parisian bistro chairs with curved wrought-iron backrests
        for dx, ch_mat in ((-0.135, M["bistro_burgundy"]), (0.135, M["paris_navy"])):
            cyl_obj(f"Bistro_ChairSeat_{ti}_{dx:.2f}", (tx + dx, ty + 0.02, 0.115), 0.044, 0.022, ch_mat, vertices=12, parent=hg)
            cyl_obj(f"Bistro_ChairLeg_{ti}_{dx:.2f}",  (tx + dx, ty + 0.02, 0.058), 0.014, 0.11, M["metal_dark"], vertices=8, parent=hg)
            box_obj(f"Bistro_ChairBack_{ti}_{dx:.2f}", (tx + dx * 1.18, ty + 0.045, 0.185), (0.024, 0.072, 0.12), ch_mat, bevel=0.008, parent=hg)

    # 2. Second Floor: Classic Haussmannian Cream Limestone Facade with Black Wrought-Iron Juliet Balconies!
    z_u = H_g + H_u / 2.0
    box_obj("Cafe_Mid_Cornice", (0.0, 0.0, H_g + 0.028), (W + 0.10, D + 0.10, 0.075), M["paris_stone_light"], bevel=0.016, parent=hg)
    box_obj("Cafe_Upper_Core",  (0.0, 0.0, z_u), (W, D, H_u), M["paris_stone"], bevel=0.020, parent=hg)
    # Subtle horizontal Parisian limestone stringcourse & bold top cornice beneath Mansard roof
    box_obj("Cafe_Ashlar_Band", (0.0, 0.0, z_u + 0.18), (W + 0.02, D + 0.02, 0.032), M["paris_stone_warm"], bevel=0.006, parent=hg)
    box_obj("Cafe_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.03), (W + 0.14, D + 0.14, 0.082), M["paris_stone_light"], bevel=0.018, parent=hg)

    # 3 Tall French Casement Windows + Delicate Black Wrought-Iron Juliet Balconies on Front (-Y)!
    for bi, bx in enumerate((-0.62, 0.0, 0.62)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        # Tall French door-window frame & warm glowing panes
        box_obj(f"Hauss_WinFrame_{bi}", (bx, -D / 2.0 - 0.006, z_u - 0.01), (0.34, 0.034, 0.56), M["paris_stone_light"], bevel=0.006, parent=hg)
        box_obj(f"Hauss_WinGlass_{bi}", (bx, -D / 2.0 - 0.016, z_u - 0.01), (0.26, 0.020, 0.48), wmat, bevel=0.004, parent=hg)
        box_obj(f"Hauss_WinMullV_{bi}", (bx, -D / 2.0 - 0.024, z_u - 0.01), (0.016, 0.014, 0.48), M["paris_stone_light"], bevel=0.002, parent=hg)
        box_obj(f"Hauss_WinMullH_{bi}", (bx, -D / 2.0 - 0.024, z_u + 0.08), (0.26, 0.014, 0.016), M["paris_stone_light"], bevel=0.002, parent=hg)
        # Molded stone window pediment cap
        box_obj(f"Hauss_WinCap_{bi}",   (bx, -D / 2.0 - 0.024, z_u + 0.30), (0.40, 0.052, 0.048), M["paris_stone_light"], bevel=0.008, parent=hg)
        # Iconic Delicate Black Wrought-Iron Juliet Balcony!
        by_balc = -D / 2.0 - 0.058
        box_obj(f"Juliet_Slab_{bi}",    (bx, by_balc + 0.02, H_g + 0.09), (0.42, 0.095, 0.032), M["paris_stone_light"], bevel=0.006, parent=hg)
        box_obj(f"Juliet_TopRail_{bi}", (bx, by_balc, H_g + 0.30), (0.40, 0.022, 0.022), M["metal_dark"], bevel=0.004, parent=hg)
        box_obj(f"Juliet_BotRail_{bi}", (bx, by_balc, H_g + 0.12), (0.40, 0.018, 0.018), M["metal_dark"], bevel=0.004, parent=hg)
        for ri in range(5):
            rx = bx - 0.16 + ri * 0.08
            cyl_obj(f"Juliet_Bar_{bi}_{ri}", (rx, by_balc, H_g + 0.21), 0.008, 0.18, M["metal_dark"], vertices=6, parent=hg)
        # Side return iron rails
        for side_dx in (-0.19, 0.19):
            box_obj(f"Juliet_Side_{bi}_{side_dx:.2f}", (bx + side_dx, by_balc + 0.03, H_g + 0.30), (0.018, 0.065, 0.018), M["metal_dark"], bevel=0.003, parent=hg)
        # Small scarlet geranium planter peeking through Juliet balcony!
        sphere_obj(f"Juliet_Bloom_{bi}", (bx, by_balc + 0.02, H_g + 0.155), (0.065, 0.036, 0.036), M["flower_geranium"], subdivisions=2, parent=hg)

    # Right Side Haussmann Window & Juliet Balcony facing Road B (+X)
    box_obj("Hauss_SideWin_F", (W / 2.0 + 0.006, 0.04, z_u - 0.01), (0.034, 0.36, 0.54), M["paris_stone_light"], bevel=0.006, parent=hg)
    box_obj("Hauss_SideWin_G", (W / 2.0 + 0.016, 0.04, z_u - 0.01), (0.020, 0.28, 0.46), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("Hauss_SideJul_S", (W / 2.0 + 0.045, 0.04, H_g + 0.09), (0.085, 0.42, 0.032), M["paris_stone_light"], bevel=0.006, parent=hg)
    box_obj("Hauss_SideJul_R", (W / 2.0 + 0.058, 0.04, H_g + 0.30), (0.022, 0.40, 0.022), M["metal_dark"], bevel=0.004, parent=hg)

    # 3. Iconic Parisian Charcoal-Blue Zinc Mansard Roof, Dormer Windows & Chimneys!
    z_r = H_g + H_u + 0.07
    # Build true sloped 4-sided Mansard frustum via bmesh!
    bm = bmesh.new()
    w0, d0 = W * 0.50, D * 0.50
    w1, d1 = W * 0.41, D * 0.37
    h_m = 0.42
    vb = [bm.verts.new((-w0, -d0, z_r)), bm.verts.new((w0, -d0, z_r)), bm.verts.new((w0, d0, z_r)), bm.verts.new((-w0, d0, z_r))]
    vt = [bm.verts.new((-w1, -d1, z_r + h_m)), bm.verts.new((w1, -d1, z_r + h_m)), bm.verts.new((w1, d1, z_r + h_m)), bm.verts.new((-w1, d1, z_r + h_m))]
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("Hauss_Mansard_Roof", bm, M["mansard_zinc"], parent=hg, smooth=False)

    # Silver-grey zinc standing-seam trim & upper flat roof cresting
    box_obj("Hauss_Mansard_Top", (0.0, 0.0, z_r + h_m + 0.02), (w1 * 2.04, d1 * 2.04, 0.042), M["mansard_trim"], bevel=0.010, parent=hg)
    # Skylight studio window on top deck using Mat_Bamboo_Glass!
    box_obj("Hauss_Roof_Skylight", (0.18, 0.0, z_r + h_m + 0.048), (0.54, 0.34, 0.032), M["bamboo_glass"], bevel=0.008, parent=hg)
    # Standing-seam vertical ribs along the front Mansard slope
    for rx in (-0.86, -0.32, 0.32, 0.86):
        tube_curve(f"Mansard_SeamF_{rx:.2f}", [(rx, -d0, z_r), (rx * 0.84, -d1, z_r + h_m)], 0.011, M["mansard_trim"], parent=hg, bevel_res=2)

    # 3 Iconic Arched Parisian Mansard Dormer Windows (Lucarnes) on Front (-Y), 1 on Side (+X), 2 on Back (+Y)!
    for di, dx in enumerate((-0.62, 0.0, 0.62)):
        box_obj(f"Dormer_F_Body_{di}", (dx, -d0 + 0.10, z_r + 0.19), (0.24, 0.18, 0.26), M["mansard_trim"], bevel=0.010, parent=hg)
        box_obj(f"Dormer_F_Gl_{di}",   (dx, -d0 + 0.006, z_r + 0.18), (0.15, 0.022, 0.18), M["window_lit_warm"] if di == 1 else M["window_lit_soft"], bevel=0.004, parent=hg)
        cyl_obj(f"Dormer_F_Arch_{di}", (dx, -d0 + 0.09, z_r + 0.32), 0.125, 0.20, M["mansard_trim"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)
    # Right side dormer (+X)
    box_obj("Dormer_R_Body", (w0 - 0.10, 0.04, z_r + 0.19), (0.18, 0.24, 0.26), M["mansard_trim"], bevel=0.010, parent=hg)
    box_obj("Dormer_R_Gl",   (w0 - 0.006, 0.04, z_r + 0.18), (0.022, 0.15, 0.18), M["window_lit_soft"], bevel=0.004, parent=hg)
    cyl_obj("Dormer_R_Arch", (w0 - 0.09, 0.04, z_r + 0.32), 0.125, 0.20, M["mansard_trim"], vertices=14, rotation=(0, math.radians(90), 0), parent=hg)
    # Back dormers (+Y) for 360° polish
    for di, dx in enumerate((-0.48, 0.48)):
        box_obj(f"Dormer_B_Body_{di}", (dx, d0 - 0.10, z_r + 0.19), (0.24, 0.18, 0.26), M["mansard_trim"], bevel=0.010, parent=hg)
        box_obj(f"Dormer_B_Gl_{di}",   (dx, d0 - 0.006, z_r + 0.18), (0.15, 0.022, 0.18), M["window_lit_soft"], bevel=0.004, parent=hg)

    # Classic Parisian Limestone Chimney Stack with Terracotta Chimney Flues
    box_obj("Hauss_Chimney", (-0.54, 0.18, z_r + h_m + 0.14), (0.38, 0.18, 0.26), M["paris_stone"], bevel=0.010, parent=hg)
    for fi, fx in enumerate((-0.64, -0.54, -0.44)):
        cyl_obj(f"Hauss_Flue_{fi}", (fx, 0.18, z_r + h_m + 0.32), 0.028, 0.11, M["croissant_gold"], vertices=10, parent=hg)

    # 4. Crisp Legible Parisian Signage (ALL via sign_box!)
    # (a) Main Café Fascia: CAFÉ PARIS
    sign_box("Sign_Cafe_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.035), (1.38, 0.068, 0.29), M["cafe_main_sign"], M["paris_brass"], face_axis="y", parent=hg)

    # (b) Left Projecting Bistro Sign: BISTRO (cleanly separated from Eiffel Tower front-right leg!)
    sign_box("Sign_Cafe_Bistro", (-W / 2.0 - 0.24, -D / 2.0 - 0.03, H_g + 0.48), (0.44, 0.062, 0.21), M["cafe_bistro_sign"], M["paris_brass"], face_axis="y", parent=hg)
    box_obj("Sign_Bistro_Brk", (-W / 2.0 - 0.08, -D / 2.0 - 0.03, H_g + 0.59), (0.26, 0.024, 0.024), M["metal_dark"], bevel=0.004, parent=hg)

    # (c) Side Boulangerie Fascia facing Road B (+X): BOULANGERIE
    sign_box("Sign_Cafe_Boul", (W / 2.0 + 0.045, 0.04, H_g + 0.035), (0.068, 0.84, 0.26), M["cafe_boul_sign"], M["paris_brass"], face_axis="x", parent=hg)

    # 5. Complete 360° Back Elevation (Haussmann Limestone, French Windows, Courtyard Door & ST-GERMAIN Plaque!)
    for bx in (-0.58, 0.0, 0.58):
        box_obj(f"Cafe_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u - 0.01), (0.28, 0.030, 0.44), M["window_lit_soft"], bevel=0.006, parent=hg)
        box_obj(f"Cafe_BackCap_{bx:.2f}", (bx, D / 2.0 + 0.024, z_u + 0.24), (0.34, 0.045, 0.042), M["paris_stone_light"], bevel=0.006, parent=hg)
        box_obj(f"Cafe_BackBal_{bx:.2f}", (bx, D / 2.0 + 0.040, H_g + 0.24), (0.32, 0.018, 0.018), M["metal_dark"], bevel=0.004, parent=hg)
    box_obj("Cafe_Back_Door", (0.0, D / 2.0 + 0.02, 0.36), (0.34, 0.042, 0.64), M["paris_navy"], bevel=0.008, parent=hg)
    box_obj("Cafe_Back_Trim", (0.0, D / 2.0 + 0.014, 0.37), (0.42, 0.030, 0.68), M["paris_stone_light"], bevel=0.006, parent=hg)
    sign_box("Sign_Paris_Back", (0.42, D / 2.0 + 0.06, 0.80), (0.64, 0.060, 0.22), M["paris_back_sign"], M["paris_stone_light"], face_axis="y", parent=hg)

    # 6. Four Glowing Vintage Brass Café Globe Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.78, -0.26, 0.26, 0.78)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.07), parent=hg)
        cyl_obj(f"Lantern_Stem_{i}",  (0.0, 0.0, -0.025), 0.008, 0.06, M["paris_brass"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_Cap_{i}",   (0.0, 0.0, -0.055), 0.042, 0.024, M["paris_brass"], vertices=12, radius2=0.020, parent=lg)
        sphere_obj(f"Lantern_Globe_{i}", (0.0, 0.0, -0.112), (0.056, 0.056, 0.060), M["lantern_red"], subdivisions=3, parent=lg)
        cyl_obj(f"Lantern_Finial_{i}", (0.0, 0.0, -0.175), 0.014, 0.024, M["paris_brass"], vertices=8, radius2=0.004, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Paris Street Features: Art Nouveau Métro Totem, Left Guimard Bus Shelter & Chestnut Trees
# ---------------------------------------------------------------------------
def build_paris_street_features(root, M):
    fg = make_empty("Paris_Street_Features", parent=root)

    # 1. Classic Dark-Green Parisian Wallace/Morris-Inspired Bus Shelter on LEFT sidewalk (-2.42, -3.28)
    #    Pad 1.12 x 0.48 -> x in [-2.98, -1.86], y in [-3.52, -3.04]
    #    100% clear of Greenbelt (x >= -1.78), Ped_0 (-3.45, -3.52), Ped_1 (-0.92, -3.22), Streetlamp_Left (-3.68, -2.96)!
    #    (WebGL contract: shelter = "left")
    shg = make_empty("Paris_Bus_Shelter", location=(-2.42, -3.28, 0.0), parent=fg)
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.12, 0.48, 0.04), M["planter_stone"], bevel=0.010, parent=shg)
    # Ornate dark-green Parisian cast-iron fluted columns with brass capitals
    for px in (-0.46, 0.46):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.16, 0.43), 0.028, 0.82, M["guimard_green"], vertices=12, parent=shg)
        box_obj(f"Shelter_Base_{px:.2f}", (px, -0.16, 0.07), (0.08, 0.08, 0.08), M["guimard_green"], bevel=0.008, parent=shg)
        box_obj(f"Shelter_Cap_{px:.2f}",  (px, -0.16, 0.82), (0.078, 0.078, 0.05), M["paris_brass"], bevel=0.008, parent=shg)
    # Classic dark-green curved Parisian cast-iron & glass canopy with decorative brass finial crest!
    box_obj("Shelter_Canopy_Main",  (0.0,  0.00, 0.88), (1.20, 0.56, 0.052), M["guimard_green"], bevel=0.016, rotation=(math.radians(6), 0, 0), parent=shg)
    box_obj("Shelter_Canopy_Glass", (0.0,  0.00, 0.908),(1.04, 0.36, 0.022), M["bamboo_glass"], bevel=0.006, rotation=(math.radians(6), 0, 0), parent=shg)
    box_obj("Shelter_Canopy_Crest", (0.0,  0.00, 0.935),(1.16, 0.055, 0.045), M["paris_brass"], bevel=0.008, parent=shg)
    # Illuminated Paris RATP Transit Map Lightbox (facing Road A, +Y and -Y)
    box_obj("Shelter_BackFrame",   (0.0, -0.17, 0.44), (0.84, 0.062, 0.56), M["guimard_green"], bevel=0.012, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.134, 0.45), (0.74, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.206, 0.45), (0.74, 0.014, 0.44), M["transit_map"], bevel=0.004, parent=shg)
    # Classic dark-green Parisian slatted boulevard bench
    box_obj("Shelter_BenchSeat", (0.0, 0.05, 0.16), (0.76, 0.16, 0.036), M["guimard_green"], bevel=0.008, parent=shg)
    for lx in (-0.28, 0.28):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.05, 0.085), (0.038, 0.14, 0.14), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Iconic Art Nouveau Guimard Green MÉTRO Sign Totem at (-2.24, -0.94, 0.0)!
    mg = make_empty("Paris_ArtNouveau_Metro", location=(-2.24, -0.94, 0.0), parent=fg)
    # Twin gracefully curving Art Nouveau dark-green cast-iron stems + amber glowing glass bulbs!
    for sx, tag in ((-1.0, "L"), (1.0, "R")):
        cyl_obj(f"Metro_Base_{tag}", (sx * 0.20, 0.0, 0.05), 0.055, 0.10, M["guimard_green"], vertices=12, parent=mg)
        stem_pts = [
            (sx * 0.20, 0.0, 0.05),
            (sx * 0.22, 0.0, 0.48),
            (sx * 0.24, 0.0, 0.92),
            (sx * 0.27, 0.0, 1.14),
            (sx * 0.31, 0.0, 1.24),
        ]
        tube_curve(f"Metro_Stem_{tag}", stem_pts, 0.024, M["guimard_green"], parent=mg, bevel_res=3)
        # Signature Guimard glowing amber-orange Art Nouveau glass bulb lamp!
        sphere_obj(f"Metro_Bulb_{tag}", (sx * 0.31, 0.0, 1.29), (0.052, 0.052, 0.064), M["guimard_amber"], subdivisions=3, parent=mg)
        cyl_obj(f"Metro_BulbCap_{tag}", (sx * 0.31, 0.0, 1.23), 0.036, 0.025, M["guimard_green"], vertices=10, parent=mg)
    # Horizontal Art Nouveau decorative cross-arch + gilded MÉTRO plaque (`Mat_Metro_Logo`)!
    box_obj("Metro_ArchBar", (0.0, 0.0, 0.88), (0.48, 0.034, 0.036), M["guimard_green"], bevel=0.006, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.04), (0.56, 0.072, 0.22), M["metro_logo"], M["guimard_green"], face_axis="y", parent=mg)

    # 3. Iconic Parisian Dark-Green Morris Poster Column (Colonne Morris) on Front-Right Boulevard at (3.48, -2.06)!
    mc = make_empty("Paris_Morris_Column", location=(3.48, -2.06, 0.0), parent=fg)
    cyl_obj("Morris_Base",  (0.0, 0.0, 0.06), 0.145, 0.12, M["guimard_green"], vertices=16, parent=mc)
    cyl_obj("Morris_Drum",  (0.0, 0.0, 0.36), 0.125, 0.50, M["paris_stone_light"], vertices=16, parent=mc)
    # Colorful Parisian theatre poster wrap accents around the drum
    cyl_obj("Morris_Band1", (0.0, 0.0, 0.44), 0.129, 0.14, M["bistro_burgundy"], vertices=16, parent=mc)
    cyl_obj("Morris_Band2", (0.0, 0.0, 0.26), 0.129, 0.14, M["paris_navy"], vertices=16, parent=mc)
    cyl_obj("Morris_Eave",  (0.0, 0.0, 0.64), 0.165, 0.045, M["guimard_green"], vertices=16, parent=mc)
    sphere_obj("Morris_Dome",(0.0, 0.0, 0.67), (0.145, 0.145, 0.115), M["guimard_green"], subdivisions=3, parent=mc)
    cyl_obj("Morris_Finial",(0.0, 0.0, 0.81), 0.016, 0.10, M["paris_brass"], vertices=10, radius2=0.005, parent=mc)

    # 4. Street Vending Kiosk tucked cleanly at (3.56, -0.92) facing -Y (clear of right pedestrians!)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["guimard_green"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["paris_brass"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 5. Lush Parisian Chestnut Trees (clear of LEFT bus shelter, Morris column, pedestrians & streetlamps!)
    chestnut_canopy = [M["chestnut_deep"], M["chestnut_mid"], M["chestnut_bright"]]
    build_tree_generic("Tree_Chestnut_BackLeft",   (-3.36, -0.18, 0.0), 0.95, M["chestnut_bark"], chestnut_canopy, M, fg, bloom_mat=M["flower_cream"], seed=331, style="round")
    build_tree_generic("Tree_Chestnut_RightBack",  ( 3.46,  1.26, 0.0), 0.92, M["chestnut_bark"], chestnut_canopy, M, fg, bloom_mat=M["flower_cream"], seed=332, style="round")
    build_tree_generic("Tree_Chestnut_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["chestnut_bark"], chestnut_canopy, M, fg, bloom_mat=M["flower_cream"], seed=333, style="round")

    return fg


# ---------------------------------------------------------------------------
# Signature Parisian Vehicles: Sleek White-Navy Taxi + Vintage Citroën Bakery Van!
# ---------------------------------------------------------------------------
def build_paris_vehicles(root, M):
    # 1. Sleek White-and-Navy Paris Taxi (Anim_Car_Taxi)
    taxi = build_city_car("Anim_Car_Taxi", (-1.95, -2.35, -0.04), 0.0, M["car_white"], M["paris_navy"], M, root, style="taxi")

    # 2. Vintage Cream-and-Red Citroën HY-Style Bakery Van (Anim_Car_KeiVan)
    van = build_city_car("Anim_Car_KeiVan", (2.48, 1.25, -0.04), 90.0, M["van_cream"], M["van_red"], M, root, style="van")
    # Vintage red lower belt stripe + corrugated Citroën nose trim + rooftop baguette rack!
    box_obj("Anim_Car_KeiVan_Belt",  (0.0, 0.0, 0.13), (0.752, 0.422, 0.058), M["van_red"], bevel=0.008, parent=van)
    box_obj("Anim_Car_KeiVan_Rack",  (-0.04, 0.0, 0.445), (0.42, 0.30, 0.022), M["paris_brass"], bevel=0.005, parent=van)
    # Pair of adorable golden baguettes on the bakery van roof rack!
    for by in (-0.06, 0.06):
        cyl_obj(f"Anim_Car_KeiVan_Baguette_{by:.2f}", (-0.04, by, 0.470), 0.026, 0.34, M["croissant_gold"], vertices=10, rotation=(0, math.radians(90), 0), parent=van)
    return taxi, van


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_paris_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_paris_textures()
    M = create_paris_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=33, bush_accent_mat=M["flower_geranium"])
    build_eiffel_tower(root, M)
    build_arc_de_triomphe(root, M)
    build_saint_germain_cafe(root, M)

    # Paris Métro RATP Turquoise-White Elevated Train!
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["ratp_turquoise"],
        portal_accent_mat=M["paris_navy"],
        flower_mats=[M["flower_geranium"], M["flower_lavender"], M["flower_cream"]],
        seed=334,
    )

    build_paris_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["guimard_green"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    build_paris_vehicles(root, M)
    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    # Clouds well clear (> 1.6 horizontal & above spire) of Eiffel Tower (-2.38, 1.18, z=5.60) & Arc de Triomphe (0.28, 1.56, z=3.12)
    build_standard_clouds(root, M, loc1=(-4.30, 2.10, 6.26), loc2=(1.76, 2.45, 4.45))

    setup_studio_and_export(
        root,
        city_slug="paris",
        opts=opts,
        sky_top="#76b0e4",
        sky_mid="#d2e4f5",
        sky_bot="#f7ede0",
        ortho_scale=13.7,
        target_z=1.84,
    )


if __name__ == "__main__":
    build_paris_diorama()
