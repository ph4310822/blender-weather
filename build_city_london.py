"""London (伦敦) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Big Ben / Elizabeth Tower (大本钟) — iconic Gothic-Revival honey-limestone square clock tower
                (z = 0..5.48) with vertical carved ribs & corner buttresses, 4 unmistakable glowing ivory-cream
                10:10 clock dials with ornate gold surrounds, arched glowing belfry with 4 corner pinnacles,
                steep dark-slate Gothic spire roof, and glowing Ayrton light at top!
  - Back-Right: The Shard (碎片大厦) — sleek tapering crystalline glass pyramid (z = 0..3.76, y_max <= 2.45)
                composed of 8 jagged ascending glass facets (`Mat_PA_Glass` / `Mat_Bamboo_Glass`) splitting open
                at the apex around a glowing sky-atrium crown, silver-white structural mullions, and glowing
                cyan/gold/magenta architectural LED accent spines!
  - Front-Ctr:  Soho / Covent Garden Traditional British Corner Pub & Tea Room (`THE CROWN` / `LONDON` / `TEA & PUB`) —
                deep British racing-green & dark mahogany paneled ground floor with gilded lettering, warm amber
                mullioned pub windows, Georgian brick upper floor with Portland cream stone trims & chimney pots,
                hanging corner pub sign, iconic Red Telephone Box (K6) right beside the pub (`y >= -1.12`),
                complete 360° rear elevation (`SOHO`), and 4 vintage wrought-iron gas-style lanterns (`Anim_Lantern_0..3`).
  - Elevated:   London Underground Red-White-Blue Tube elevated train + royal rose & delphinium viaduct planters.
  - Street:     Iconic London Underground red-ring blue-bar roundel totem (`UNDERGROUND`), classic glossy London
                Black Cab (`Anim_Car_Taxi`), bright Red Double-Decker Mini-Bus (`Anim_Car_KeiVan`), lush London
                Plane trees, Royal Mail red pillar postbox, and TfL red-and-charcoal bus shelter on RIGHT `(3.44, 1.08)`.

Outputs:
  models/london.blend, models/london.glb, models/london_preview.png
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
    numpy_to_blender_image,
    draw_circle,
    draw_rounded_rect,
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
# Procedural Textures: Big Ben Gothic Clock Dial & Crisp London Signage
# ---------------------------------------------------------------------------
def make_bigben_clock_image(name="Tex_London_BigBen_Clock"):
    """Crisp iconic Elizabeth Tower / Big Ben Gothic ivory-and-gold clock face with 10:10 hands."""
    w, h = 512, 512
    img = np.zeros((h, w, 4), dtype=np.float32)
    # Dark gothic iron corner spandrel backing
    img[..., :3] = (0.12, 0.13, 0.16)
    img[..., 3] = 1.0

    # Concentric gilded bronze frame & warm glowing opal-ivory glass face
    draw_circle(img, 0.50, 0.50, 0.495, (0.82, 0.65, 0.24))  # Outer gold rim
    draw_circle(img, 0.50, 0.50, 0.455, (0.16, 0.16, 0.20))  # Crisp dark iron inner ring
    draw_circle(img, 0.50, 0.50, 0.435, (0.99, 0.96, 0.87))  # Warm illuminated ivory opal glass
    draw_circle(img, 0.50, 0.50, 0.390, (0.76, 0.60, 0.22))  # Gold minute-track outer ring
    draw_circle(img, 0.50, 0.50, 0.374, (0.99, 0.97, 0.89))  # Ivory numeral track
    draw_circle(img, 0.50, 0.50, 0.255, (0.76, 0.60, 0.22))  # Gold inner rosette ring
    draw_circle(img, 0.50, 0.50, 0.238, (0.98, 0.95, 0.86))  # Inner gothic tracery face
    draw_circle(img, 0.50, 0.50, 0.155, (0.86, 0.72, 0.34))  # Subtle inner gold ring
    draw_circle(img, 0.50, 0.50, 0.140, (0.99, 0.96, 0.88))

    yy, xx = np.mgrid[0:h, 0:w]
    nx = xx / float(w)
    ny = yy / float(h)

    def draw_seg(x0, y0, x1, y1, half_w, col):
        vx, vy = x1 - x0, y1 - y0
        l2 = vx * vx + vy * vy
        t = np.clip(((nx - x0) * vx + (ny - y0) * vy) / max(l2, 1e-6), 0.0, 1.0)
        dx = nx - (x0 + t * vx)
        dy = ny - (y0 + t * vy)
        dist = np.sqrt(dx * dx + dy * dy) - half_w
        alpha = np.clip(0.5 - dist * w * 0.85, 0.0, 1.0)
        for c in range(3):
            img[..., c] = img[..., c] * (1.0 - alpha) + col[c] * alpha

    dark_iron = (0.09, 0.10, 0.14)
    gold_line = (0.74, 0.58, 0.20)

    # 12 bold Gothic radial hour bars & subtle inner gold rosette spokes
    for k in range(12):
        ang = (k / 12.0) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        # Inner gothic gold spoke
        draw_seg(0.50 + ca * 0.06, 0.50 + sa * 0.06, 0.50 + ca * 0.24, 0.50 + sa * 0.24, 0.006, gold_line)
        # Bold dark Gothic Roman hour bar
        hw = 0.022 if k % 3 == 0 else 0.0145
        draw_seg(0.50 + ca * 0.265, 0.50 + sa * 0.265, 0.50 + ca * 0.368, 0.50 + sa * 0.368, hw, dark_iron)
        # Outer minute accent dot
        draw_circle(img, 0.50 + ca * 0.412, 0.50 + sa * 0.412, 0.012, dark_iron)

    # 60 subtle minute ticks around outer ring
    for m in range(60):
        if m % 5 == 0:
            continue
        ang = (m / 60.0) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        draw_seg(0.50 + ca * 0.395, 0.50 + sa * 0.395, 0.50 + ca * 0.425, 0.50 + sa * 0.425, 0.0042, dark_iron)

    # Classic ornate 10:10 Big Ben gunmetal clock hands (bold enough to read crisply from iso!)
    ang_hr = math.radians(145.0)
    draw_seg(0.50, 0.50, 0.50 + math.cos(ang_hr) * 0.25, 0.50 + math.sin(ang_hr) * 0.25, 0.026, dark_iron)
    draw_circle(img, 0.50 + math.cos(ang_hr) * 0.16, 0.50 + math.sin(ang_hr) * 0.16, 0.032, dark_iron)
    draw_circle(img, 0.50 + math.cos(ang_hr) * 0.16, 0.50 + math.sin(ang_hr) * 0.16, 0.014, (0.99, 0.96, 0.87))

    # Minute hand pointing to 2 (10 minutes -> angle = 30 deg)
    ang_min = math.radians(30.0)
    draw_seg(0.50 - math.cos(ang_min) * 0.06, 0.50 - math.sin(ang_min) * 0.06,
             0.50 + math.cos(ang_min) * 0.36, 0.50 + math.sin(ang_min) * 0.36, 0.018, dark_iron)

    # Central gilded boss
    draw_circle(img, 0.50, 0.50, 0.042, (0.80, 0.62, 0.22))
    draw_circle(img, 0.50, 0.50, 0.022, dark_iron)
    return numpy_to_blender_image(name, img)


def generate_london_textures():
    textures = generate_common_textures(seed=44, sidewalk_tint=(0.78, 0.78, 0.79))
    textures["bigben_clock"] = make_bigben_clock_image("Tex_London_BigBen_Clock")

    # 1. Main Pub Fascia Sign (Mat_Qilou_Sign): THE CROWN
    textures["pub_main_sign"] = make_cjk_sign_image(
        "Tex_London_Pub_Main",
        "THE CROWN",
        bg_hex="#0c3623",
        fg_hex="#f7d872",
        border_hex="#d9ae3e",
        width=512,
        height=144,
        vertical=False,
        font_style="serif",
    )
    # 2. Hanging Corner Pub Sign (Mat_PA_Sign): TEA & PUB
    textures["pub_hang_sign"] = make_cjk_sign_image(
        "Tex_London_Pub_Hang",
        "TEA & PUB",
        bg_hex="#5c131d",
        fg_hex="#ffdf7d",
        border_hex="#e6b848",
        width=448,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 3. Side Street Plaque facing Road B (Mat_Neon_Cyan): LONDON
    textures["london_side_sign"] = make_cjk_sign_image(
        "Tex_London_Side",
        "LONDON",
        bg_hex="#0e2247",
        fg_hex="#f7f4eb",
        border_hex="#d42027",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Pink): SOHO
    textures["london_back_sign"] = make_cjk_sign_image(
        "Tex_London_Back",
        "SOHO",
        bg_hex="#181b22",
        fg_hex="#f5efe2",
        border_hex="#d9242c",
        width=384,
        height=150,
        vertical=False,
        font_style="sans",
    )
    # 5. London Underground Blue-Bar Roundel Sign (Mat_Metro_Logo): UNDERGROUND
    textures["metro_logo"] = make_cjk_sign_image(
        "Tex_London_Underground",
        "UNDERGROUND",
        bg_hex="#003688",
        fg_hex="#ffffff",
        border_hex="#003688",
        width=512,
        height=128,
        vertical=False,
        font_style="sans",
    )
    return textures


def create_london_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#9c6a4a", soil_dark_hex="#4e443f", night_mode=night_mode)
    em_sign = 2.4 if night_mode else 0.16

    def replace_mat(key, name, *args, **kwargs):
        old = M.get(key)
        if old is not None:
            bpy.data.materials.remove(old, do_unlink=True)
        M[key] = make_mat(name, *args, **kwargs)

    # Sleek London crystalline glass for The Shard (exact contract names — zero .001 suffixes!)
    replace_mat(
        "pa_glass",
        "Mat_PA_Glass",
        hex_col("#3a729c"),
        roughness=0.11,
        metallic=0.30,
        specular=0.86,
        coat=0.64,
    )
    replace_mat(
        "bamboo_glass",
        "Mat_Bamboo_Glass",
        hex_col("#689cc2"),
        roughness=0.10,
        metallic=0.28,
        specular=0.88,
        coat=0.68,
    )
    replace_mat(
        "pa_steel",
        "Mat_PA_Steel",
        hex_col("#eef2f7"),
        roughness=0.24,
        metallic=0.62,
        specular=0.72,
    )
    # Warm Victorian gas-style lantern glow (exact Mat_Lantern_Red contract!)
    replace_mat(
        "lantern_red",
        "Mat_Lantern_Red",
        hex_col("#f07828"),
        roughness=0.24,
        emission_color=hex_col("#ff9636"),
        emission_strength=3.0 if night_mode else 0.42,
    )
    # Authentic warm amber London Black Cab TAXI roof light
    replace_mat(
        "taxi_sign_green",
        "Mat_Taxi_Sign_Green",
        hex_col("#ffb624"),
        roughness=0.18,
        emission_color=hex_col("#ffc236"),
        emission_strength=2.6 if night_mode else 0.85,
    )

    M.update({
        # Big Ben / Palace of Westminster Gothic Honey-Limestone Palette
        "bigben_stone": make_mat("Mat_London_BigBen_Stone", hex_col("#e0c692"), roughness=0.66, specular=0.20),
        "bigben_stone_dark": make_mat("Mat_London_BigBen_StoneDark", hex_col("#bfa06c"), roughness=0.72, specular=0.16),
        "bigben_stone_light": make_mat("Mat_London_BigBen_StoneLight", hex_col("#f0dfb8"), roughness=0.62, specular=0.22),
        "bigben_slate": make_mat("Mat_London_BigBen_Slate", hex_col("#2d3948"), roughness=0.46, metallic=0.22, specular=0.44),
        "bigben_gold": make_mat("Mat_London_BigBen_Gold", hex_col("#e0b238"), roughness=0.28, metallic=0.74, specular=0.65),
        "bigben_clock_face": make_mat(
            "Mat_London_Clock_Face",
            hex_col("#fbf5e3"),
            roughness=0.20,
            emission_strength=2.2 if night_mode else 0.24,
            image=textures["bigben_clock"],
            image_emission=True,
        ),

        # Soho / Covent Garden British Corner Pub Palette
        "pub_green": make_mat("Mat_London_Pub_Green", hex_col("#10452b"), roughness=0.34, coat=0.36),
        "pub_mahogany": make_mat("Mat_London_Pub_Mahogany", hex_col("#3d1e14"), roughness=0.38, coat=0.28),
        "pub_brick": make_mat("Mat_London_Pub_Brick", hex_col("#a64c3a"), roughness=0.74, specular=0.16),
        "pub_cream": make_mat("Mat_London_Pub_Cream", hex_col("#f0e7d6"), roughness=0.60, specular=0.20),
        "pub_burgundy": make_mat("Mat_London_Pub_Burgundy", hex_col("#7c1926"), roughness=0.52),
        "pub_terracotta": make_mat("Mat_London_Terracotta", hex_col("#c46342"), roughness=0.70),

        # Iconic London Red, Underground Blue & Black Cab Lacquer
        "london_red": make_mat("Mat_London_Red", hex_col("#d41c24"), roughness=0.22, coat=0.58),
        "tube_blue": make_mat("Mat_London_Tube_Blue", hex_col("#003688"), roughness=0.24, coat=0.48),
        "cab_black": make_mat("Mat_London_Cab_Black", hex_col("#171b24"), roughness=0.15, metallic=0.22, coat=0.78),
        "bus_cream": make_mat("Mat_London_Bus_Cream", hex_col("#f6f1e4"), roughness=0.28, coat=0.42),
        "thames_water": make_mat("Mat_London_Thames_Water", hex_col("#2d6c86"), roughness=0.14, specular=0.80, coat=0.60),

        # London Plane Tree & Floral Accents
        "plane_bark": make_mat("Mat_London_Plane_Bark", hex_col("#6c5d49"), roughness=0.82),
        "plane_leaf_deep": make_mat("Mat_London_Leaf_Deep", hex_col("#286b33"), roughness=0.64),
        "plane_leaf_mid": make_mat("Mat_London_Leaf_Mid", hex_col("#468f40"), roughness=0.62),
        "plane_leaf_bright": make_mat("Mat_London_Leaf_Bright", hex_col("#67a84d"), roughness=0.60),
        "rose_crimson": make_mat("Mat_London_Rose_Crimson", hex_col("#d92b42"), roughness=0.48),
        "rose_blush": make_mat("Mat_London_Rose_Blush", hex_col("#f27999"), roughness=0.48),
        "delphinium_blue": make_mat("Mat_London_Delphinium_Blue", hex_col("#3a6ce0"), roughness=0.48),

        # Signage (WebGL Emissive Contract Names!)
        "pub_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#0c3623"), roughness=0.24, emission_strength=em_sign, image=textures["pub_main_sign"], image_emission=True),
        "pub_hang_sign": make_mat("Mat_PA_Sign", hex_col("#5c131d"), roughness=0.24, emission_strength=em_sign, image=textures["pub_hang_sign"], image_emission=True),
        "london_side_sign": make_mat("Mat_Neon_Cyan", hex_col("#0e2247"), roughness=0.22, emission_strength=em_sign, image=textures["london_side_sign"], image_emission=True),
        "london_back_sign": make_mat("Mat_Neon_Pink", hex_col("#181b22"), roughness=0.22, emission_strength=em_sign, image=textures["london_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#003688"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),
    })
    return M


# ---------------------------------------------------------------------------
# Custom Geometry Helpers: Round Clock Discs & Faceted Shard Blades
# ---------------------------------------------------------------------------
def build_round_clock_disc(name, center, radius, face_dir, mat, parent, segments=32):
    """True circular UV-mapped clock dial disc facing -Y, +Y, +X, or -X (zero stretching/mirroring)."""
    bm = bmesh.new()
    cx, cy, cz = center
    verts = []
    for k in range(segments):
        ang = (k / segments) * 2.0 * math.pi
        ca, sa = math.cos(ang) * radius, math.sin(ang) * radius
        if face_dir == "-y":
            verts.append(bm.verts.new((cx + ca, cy, cz + sa)))
        elif face_dir == "+y":
            verts.append(bm.verts.new((cx - ca, cy, cz + sa)))
        elif face_dir == "+x":
            verts.append(bm.verts.new((cx, cy + ca, cz + sa)))
        else:
            verts.append(bm.verts.new((cx, cy - ca, cz + sa)))
    bm.verts.ensure_lookup_table()
    face = bm.faces.new(verts)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for k, loop in enumerate(face.loops):
        ang = (k / segments) * 2.0 * math.pi
        loop[uv_layer].uv = (0.5 + 0.5 * math.cos(ang), 0.5 + 0.5 * math.sin(ang))
    expected = {"-y": (0, -1, 0), "+y": (0, 1, 0), "+x": (1, 0, 0), "-x": (-1, 0, 0)}[face_dir]
    face.normal_update()
    if face.normal.x * expected[0] + face.normal.y * expected[1] + face.normal.z * expected[2] < 0:
        bmesh.ops.reverse_faces(bm, faces=[face])
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_tapered_frustum_box(name, w_bot, w_top, z_bot, z_top, mat, parent):
    """Clean 4-sided Gothic pyramidal frustum for Big Ben's steep slate spire roof."""
    bm = bmesh.new()
    hb = w_bot * 0.5
    ht = w_top * 0.5
    vb = [
        bm.verts.new((-hb, -hb, z_bot)),
        bm.verts.new(( hb, -hb, z_bot)),
        bm.verts.new(( hb,  hb, z_bot)),
        bm.verts.new((-hb,  hb, z_bot)),
    ]
    vt = [
        bm.verts.new((-ht, -ht, z_top)),
        bm.verts.new(( ht, -ht, z_top)),
        bm.verts.new(( ht,  ht, z_top)),
        bm.verts.new((-ht,  ht, z_top)),
    ]
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


def build_shard_facet_blade(name, p0_bot, p1_bot, p0_top, p1_top, thickness, mat, parent):
    """Build a crisp slightly-thickened crystalline glass shard facet blade."""
    bm = bmesh.new()
    # Compute inward offset direction toward (0, 0)
    def inward(pt):
        r = math.hypot(pt[0], pt[1])
        if r < 1e-4:
            return (pt[0], pt[1], pt[2])
        s = max(0.02, r - thickness) / r
        return (pt[0] * s, pt[1] * s, pt[2])

    o0, o1, o2, o3 = p0_bot, p1_bot, p1_top, p0_top
    i0, i1, i2, i3 = inward(o0), inward(o1), inward(o2), inward(o3)
    vo = [bm.verts.new(p) for p in (o0, o1, o2, o3)]
    vi = [bm.verts.new(p) for p in (i0, i1, i2, i3)]
    bm.verts.ensure_lookup_table()
    bm.faces.new(vo)
    bm.faces.new(list(reversed(vi)))
    for k in range(4):
        kn = (k + 1) % 4
        bm.faces.new([vo[k], vi[k], vi[kn], vo[kn]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=False)


# ---------------------------------------------------------------------------
# Landmark #1: Big Ben / Elizabeth Tower (大本钟, z ≈ 5.48)
# ---------------------------------------------------------------------------
def build_big_ben(root, M):
    # Centered at (-2.38, 1.18, 0.0), base 1.44 x 1.44 -> y_max = 1.90 << 2.63 (viaduct)
    bg = make_empty("Landmark_Big_Ben", location=(-2.38, 1.18, 0.0), parent=root)

    # 1. Palace of Westminster Neo-Gothic Honey-Limestone Podium (z = 0.0 .. 0.66)
    box_obj("BB_Plinth_Low",  (0.0, 0.0, 0.07), (1.44, 1.44, 0.14), M["bigben_stone_dark"], bevel=0.018, parent=bg)
    box_obj("BB_Podium_Body", (0.0, 0.0, 0.36), (1.24, 1.24, 0.46), M["bigben_stone"], bevel=0.018, parent=bg)
    box_obj("BB_Podium_Cap",  (0.0, 0.0, 0.62), (1.32, 1.32, 0.08), M["bigben_stone_light"], bevel=0.016, parent=bg)
    # Miniature Thames embankment water strip along the front-left plinth step
    box_obj("BB_Thames_Strip", (-0.18, -0.66, 0.148), (0.86, 0.14, 0.024), M["thames_water"], bevel=0.004, parent=bg)

    # Gothic lancet arcade bays around all 4 sides of podium
    for face_tag, axis_y, sign in (("F", True, -1.0), ("B", True, 1.0), ("R", False, 1.0), ("L", False, -1.0)):
        for off in (-0.34, 0.0, 0.34):
            pos = (off, sign * 0.625, 0.36) if axis_y else (sign * 0.625, off, 0.36)
            f_dims = (0.18, 0.032, 0.32) if axis_y else (0.032, 0.18, 0.32)
            g_dims = (0.11, 0.040, 0.24) if axis_y else (0.040, 0.11, 0.24)
            box_obj(f"BB_PodArch_{face_tag}_{off:.2f}", pos, f_dims, M["bigben_stone_dark"], bevel=0.005, parent=bg)
            box_obj(f"BB_PodWin_{face_tag}_{off:.2f}", pos, g_dims, M["window_lit_warm"] if off == 0.0 else M["window_lit_soft"], bevel=0.003, parent=bg)

    # 2. Iconic Square Gothic Tower Shaft with Carved Vertical Ribs (z = 0.66 .. 3.12)
    shaft_w = 0.94
    box_obj("BB_Shaft_Core", (0.0, 0.0, 1.89), (shaft_w, shaft_w, 2.46), M["bigben_stone"], bevel=0.016, parent=bg)

    # Bold corner square Gothic buttress piers rising up all 4 corners
    for cx in (-1.0, 1.0):
        for cy in (-1.0, 1.0):
            box_obj(f"BB_CornerPier_{cx:.0f}_{cy:.0f}", (cx * 0.455, cy * 0.455, 1.89), (0.14, 0.14, 2.48), M["bigben_stone_light"], bevel=0.012, parent=bg)

    # Vertical carved limestone Gothic ribs & dark recessed tracery lancets on ALL 4 faces!
    rib_offsets = (-0.30, -0.15, 0.0, 0.15, 0.30)
    slit_offsets = (-0.225, -0.075, 0.075, 0.225)
    for face_tag, axis_y, sign in (("F", True, -1.0), ("B", True, 1.0), ("R", False, 1.0), ("L", False, -1.0)):
        for r_i, off in enumerate(rib_offsets):
            pos = (off, sign * (shaft_w * 0.5 + 0.014), 1.89) if axis_y else (sign * (shaft_w * 0.5 + 0.014), off, 1.89)
            dims = (0.042, 0.036, 2.44) if axis_y else (0.036, 0.042, 2.44)
            box_obj(f"BB_Rib_{face_tag}_{r_i}", pos, dims, M["bigben_stone_light"], bevel=0.006, parent=bg)
        # Recessed vertical Gothic lancet slits with selective warm heritage glow
        for tier_i, tz in enumerate((1.10, 1.88, 2.66)):
            for s_i, off in enumerate(slit_offsets):
                pos = (off, sign * (shaft_w * 0.5 + 0.004), tz) if axis_y else (sign * (shaft_w * 0.5 + 0.004), off, tz)
                dims = (0.056, 0.016, 0.44) if axis_y else (0.016, 0.056, 0.44)
                is_lit = ((tier_i + s_i) % 2 == 0)
                smat = M["window_lit_soft"] if is_lit else M["bigben_slate"]
                box_obj(f"BB_Slit_{face_tag}_{tier_i}_{s_i}", pos, dims, smat, bevel=0.003, parent=bg)

    # Horizontal carved Gothic stringcourses dividing the shaft into crisp classical tiers
    for bz in (1.48, 2.28, 3.04):
        box_obj(f"BB_Belt_{bz:.2f}", (0.0, 0.0, bz), (shaft_w + 0.11, shaft_w + 0.11, 0.075), M["bigben_stone_light"], bevel=0.014, parent=bg)
        box_obj(f"BB_BeltShadow_{bz:.2f}", (0.0, 0.0, bz - 0.045), (shaft_w + 0.06, shaft_w + 0.06, 0.028), M["bigben_stone_dark"], bevel=0.006, parent=bg)

    # 3. Cantilevered Gothic Clock Stage & 4 Unmistakable Glowing Clock Dials (z = 3.12 .. 4.10)
    # Corbelled overhang beneath clock faces with iconic Latin inscription gold band!
    box_obj("BB_Clock_Corbel",    (0.0, 0.0, 3.15), (1.06, 1.06, 0.10), M["bigben_stone_light"], bevel=0.016, parent=bg)
    box_obj("BB_Clock_GoldFrieze",(0.0, 0.0, 3.22), (1.08, 1.08, 0.045), M["bigben_gold"], bevel=0.008, parent=bg)
    box_obj("BB_Clock_LED_Bot",   (0.0, 0.0, 3.245),(1.09, 1.09, 0.020), M["cbd_led_gold"], bevel=0.004, parent=bg)

    cw = 1.02
    box_obj("BB_Clock_Box", (0.0, 0.0, 3.63), (cw, cw, 0.78), M["bigben_stone"], bevel=0.016, parent=bg)
    # Gilded Gothic corner turrets flanking the clock dials
    for cx in (-0.49, 0.49):
        for cy in (-0.49, 0.49):
            box_obj(f"BB_ClkCorner_{cx:.2f}_{cy:.2f}", (cx, cy, 3.63), (0.12, 0.12, 0.84), M["bigben_stone_light"], bevel=0.010, parent=bg)
            box_obj(f"BB_ClkGoldTrim_{cx:.2f}_{cy:.2f}", (cx, cy, 3.63), (0.135, 0.135, 0.045), M["bigben_gold"], bevel=0.006, parent=bg)

    # 4 Huge Glowing Ivory & Gold Clock Dials (`-Y`, `+Y`, `+X`, `-X`)
    clk_z = 3.63
    clk_r = 0.325
    for face_dir, pos, ring_rot in (
        ("-y", (0.0, -cw / 2.0 - 0.022, clk_z), (math.radians(90), 0.0, 0.0)),
        ("+y", (0.0,  cw / 2.0 + 0.022, clk_z), (math.radians(90), 0.0, 0.0)),
        ("+x", ( cw / 2.0 + 0.022, 0.0, clk_z), (0.0, math.radians(90), 0.0)),
        ("-x", (-cw / 2.0 - 0.022, 0.0, clk_z), (0.0, math.radians(90), 0.0)),
    ):
        # Square Gothic stone & gold surround plaque framing each circular dial
        sq_dims = (0.76, 0.036, 0.74) if face_dir in ("-y", "+y") else (0.036, 0.76, 0.74)
        box_obj(f"BB_DialFrame_{face_dir}", pos, sq_dims, M["bigben_stone_dark"], bevel=0.008, parent=bg)
        # Circular sculpted gilded bronze bezel ring
        cyl_obj(f"BB_DialGoldRim_{face_dir}", pos, clk_r + 0.034, 0.046, M["bigben_gold"], vertices=32, rotation=ring_rot, parent=bg)
        out_off = {"-y": (0, -0.026, 0), "+y": (0, 0.026, 0), "+x": (0.026, 0, 0), "-x": (-0.026, 0, 0)}[face_dir]
        dial_pos = (pos[0] + out_off[0], pos[1] + out_off[1], pos[2] + out_off[2])
        build_round_clock_disc(f"BB_ClockDial_{face_dir}", dial_pos, clk_r, face_dir, M["bigben_clock_face"], bg, segments=32)

    # Ornate Gilded Crown Cornice & Parapet above the Clock Stage (z = 4.02 .. 4.14)
    box_obj("BB_Clock_Crown",     (0.0, 0.0, 4.05), (1.12, 1.12, 0.085), M["bigben_stone_light"], bevel=0.016, parent=bg)
    box_obj("BB_Clock_CrownGold", (0.0, 0.0, 4.105),(1.14, 1.14, 0.034), M["bigben_gold"], bevel=0.008, parent=bg)
    box_obj("BB_Clock_LED_Top",   (0.0, 0.0, 4.125),(1.08, 1.08, 0.020), M["cbd_led_gold"], bevel=0.004, parent=bg)

    # 4 Sharp Gothic Corner Pinnacles flanking the Belfry Stage!
    for cx in (-0.47, 0.47):
        for cy in (-0.47, 0.47):
            box_obj(f"BB_PinBase_{cx:.2f}_{cy:.2f}", (cx, cy, 4.24), (0.11, 0.11, 0.26), M["bigben_stone_light"], bevel=0.010, parent=bg)
            cyl_obj(f"BB_PinSpire_{cx:.2f}_{cy:.2f}", (cx, cy, 4.46), 0.068, 0.22, M["bigben_slate"], vertices=4, radius2=0.008, rotation=(0, 0, math.radians(45)), parent=bg)
            sphere_obj(f"BB_PinTip_{cx:.2f}_{cy:.2f}", (cx, cy, 4.58), 0.018, M["bigben_gold"], subdivisions=2, parent=bg)

    # 4. Ornate Arched Belfry Chamber (z = 4.12 .. 4.54)
    bf_w = 0.78
    box_obj("BB_Belfry_Core", (0.0, 0.0, 4.33), (bf_w, bf_w, 0.42), M["bigben_slate"], bevel=0.012, parent=bg)
    # Warm glowing bell-chamber arched openings framed by slim Gothic stone & gold mullions
    for face_tag, axis_y, sign in (("F", True, -1.0), ("B", True, 1.0), ("R", False, 1.0), ("L", False, -1.0)):
        for off in (-0.21, 0.0, 0.21):
            pos = (off, sign * (bf_w * 0.5 + 0.008), 4.33) if axis_y else (sign * (bf_w * 0.5 + 0.008), off, 4.33)
            g_d = (0.11, 0.022, 0.30) if axis_y else (0.022, 0.11, 0.30)
            box_obj(f"BB_BelfryArch_{face_tag}_{off:.2f}", pos, g_d, M["window_lit_warm"], bevel=0.004, parent=bg)
        for off in (-0.31, -0.105, 0.105, 0.31):
            pos = (off, sign * (bf_w * 0.5 + 0.016), 4.33) if axis_y else (sign * (bf_w * 0.5 + 0.016), off, 4.33)
            p_d = (0.036, 0.032, 0.38) if axis_y else (0.032, 0.036, 0.38)
            box_obj(f"BB_BelfryCol_{face_tag}_{off:.2f}", pos, p_d, M["bigben_stone_light"], bevel=0.005, parent=bg)
    box_obj("BB_Belfry_Cap", (0.0, 0.0, 4.55), (0.86, 0.86, 0.06), M["bigben_gold"], bevel=0.010, parent=bg)

    # 5. Iconic Steep Dark-Slate Gothic Spire Roof & Glowing Ayrton Light (z = 4.58 .. 5.76)!
    # Tall, graceful steep Gothic slate pyramid (authentic Elizabeth Tower silhouette!)
    build_tapered_frustum_box("BB_Spire_Lower", 0.82, 0.28, 4.58, 5.14, M["bigben_slate"], bg)
    # Crisp gilded ridge ribs running up the 4 corners of the slate roof
    for cx in (-1.0, 1.0):
        for cy in (-1.0, 1.0):
            tube_curve(
                f"BB_RoofRib_{cx:.0f}_{cy:.0f}",
                [(cx * 0.41, cy * 0.41, 4.58), (cx * 0.14, cy * 0.14, 5.14)],
                0.015,
                M["bigben_gold"],
                parent=bg,
                bevel_res=3,
            )
    # Miniature gilded Gothic dormer gablets (lucarnes) mid-way up each roof face
    for face_tag, pos in (
        ("F", (0.0, -0.27, 4.86)), ("B", (0.0, 0.27, 4.86)),
        ("R", (0.27, 0.0, 4.86)), ("L", (-0.27, 0.0, 4.86)),
    ):
        box_obj(f"BB_Lucarne_{face_tag}", pos, (0.10, 0.10, 0.13), M["bigben_gold"], bevel=0.008, parent=bg)

    # Ayrton Light Lantern Gallery (z = 5.14 .. 5.36) — glows brightly when Parliament sits!
    box_obj("BB_Ayrton_Deck", (0.0, 0.0, 5.15), (0.32, 0.32, 0.042), M["bigben_gold"], bevel=0.008, parent=bg)
    cyl_obj("BB_Ayrton_Glow", (0.0, 0.0, 5.25), 0.092, 0.18, M["cbd_led_gold"], vertices=12, parent=bg)
    sphere_obj("BB_Ayrton_Bulb", (0.0, 0.0, 5.25), 0.068, M["lamp_glow"], subdivisions=2, parent=bg)
    for k in range(4):
        ang = (k / 4.0) * 2.0 * math.pi + math.pi / 4.0
        cyl_obj(f"BB_AyrtonBar_{k}", (math.cos(ang) * 0.12, math.sin(ang) * 0.12, 5.25), 0.015, 0.20, M["bigben_slate"], vertices=8, parent=bg)

    # Upper steep needle slate crown & gilded finial tip (z = 5.34 .. 5.76)
    build_tapered_frustum_box("BB_Spire_Upper", 0.26, 0.024, 5.34, 5.62, M["bigben_slate"], bg)
    cyl_obj("BB_Finial_Rod", (0.0, 0.0, 5.69), 0.014, 0.15, M["bigben_gold"], vertices=10, radius2=0.005, parent=bg)
    sphere_obj("BB_Finial_Orb", (0.0, 0.0, 5.77), 0.022, M["cbd_led_gold"], subdivisions=2, parent=bg)

    return bg


# ---------------------------------------------------------------------------
# Landmark #2: The Shard (碎片大厦, z ≈ 3.76, y_max <= 2.45)
# ---------------------------------------------------------------------------
def build_the_shard(root, M):
    # Centered at (0.28, 1.56, 0.0), plaza 1.38 x 1.38 -> y_max = 2.25 <= 2.45 (clear of viaduct at 2.63!)
    sg = make_empty("Landmark_The_Shard", location=(0.28, 1.56, 0.0), parent=root)

    # 1. Southwark Granite Plaza & Glowing Crystal Lobby Ring
    box_obj("Shard_Plaza_Base", (0.0, 0.0, 0.06), (1.38, 1.38, 0.12), M["planter_stone"], bevel=0.018, parent=sg)
    box_obj("Shard_Plaza_Trim", (0.0, 0.0, 0.135),(1.22, 1.22, 0.045), M["pa_steel_dark"], bevel=0.010, parent=sg)
    cyl_obj("Shard_Lobby_Glow", (0.0, 0.0, 0.26), 0.50, 0.24, M["podium_glass"], vertices=8, rotation=(0, 0, math.radians(22.5)), parent=sg)

    # 2. Inner Tapered Structural Core (stops below jagged apex so top visibly splits open!)
    cyl_obj("Shard_InnerCore_Lo", (0.0, 0.0, 1.56), 0.46, 2.74, M["pa_glass"], vertices=8, radius2=0.14, rotation=(0, 0, math.radians(22.5)), parent=sg)
    # Glowing Sky-Atrium Crystal Core visible inside the split-open jagged apex!
    cyl_obj("Shard_SkyAtrium_Crown", (0.0, 0.0, 3.16), 0.115, 0.56, M["bamboo_crown"], vertices=8, radius2=0.048, rotation=(0, 0, math.radians(22.5)), parent=sg)

    # 3. Eight Distinct Jagged Ascending Crystalline Glass Shard Facets!
    # Each facet tapers gracefully inward and ends at a distinct sharp staggered peak height.
    n_facets = 8
    r_bot = 0.58
    z_base = 0.16
    # Asymmetric dramatic ascending heights mimicking Renzo Piano's split-open glass shards
    shard_heights = [3.46, 3.74, 3.26, 3.60, 3.38, 3.78, 3.18, 3.54]
    rng = random.Random(4402)

    for k in range(n_facets):
        a0 = (k / n_facets) * 2.0 * math.pi + math.radians(15.0)
        a1 = ((k + 1) / n_facets) * 2.0 * math.pi + math.radians(15.0)
        # Small deliberate angular gap between neighboring shards so the crystalline blades visibly separate!
        gap = math.radians(2.2)
        aa0, aa1 = a0 + gap, a1 - gap
        z_top = shard_heights[k]
        # Top radius tapers steeply toward apex but stays open to form the split crystal crown
        t_frac = (z_top - z_base) / (3.85 - z_base)
        r_top = r_bot * (1.0 - 0.84 * t_frac)
        # Slight upward tilt variance between left/right top corners of each shard for sharp crystalline peaks!
        z_top_l = z_top - (0.14 if k % 2 == 0 else 0.04)
        z_top_r = z_top - (0.03 if k % 2 == 0 else 0.15)

        p0_b = (math.cos(aa0) * r_bot, math.sin(aa0) * r_bot, z_base)
        p1_b = (math.cos(aa1) * r_bot, math.sin(aa1) * r_bot, z_base)
        p0_t = (math.cos(aa0) * r_top, math.sin(aa0) * r_top, z_top_l)
        p1_t = (math.cos(aa1) * r_top, math.sin(aa1) * r_top, z_top_r)

        gmat = M["pa_glass"] if k % 2 == 0 else M["bamboo_glass"]
        build_shard_facet_blade(f"Shard_Facet_{k}", p0_b, p1_b, p0_top=p0_t, p1_top=p1_t, thickness=0.034, mat=gmat, parent=sg)

        # Crisp silver-white edge mullions framing every glass shard blade!
        tube_curve(f"Shard_EdgeL_{k}", [p0_b, p0_t], 0.015, M["pa_steel"], parent=sg, bevel_res=3)
        tube_curve(f"Shard_EdgeR_{k}", [p1_b, p1_t], 0.015, M["pa_steel"], parent=sg, bevel_res=3)
        tube_curve(f"Shard_TopRim_{k}", [p0_t, p1_t], 0.015, M["bamboo_grid"], parent=sg, bevel_res=3)

        # Glowing cyan / gold / magenta architectural LED accent spines along key ascending ridges!
        if k in (0, 2, 5, 7):
            led_mat = M["cbd_led_cyan"] if k in (0, 5) else (M["cbd_led_gold"] if k == 7 else M["cbd_led_magenta"])
            lp0 = (p0_b[0] * 1.03, p0_b[1] * 1.03, z_base + 0.18)
            lp1 = (p0_t[0] * 1.05, p0_t[1] * 1.05, z_top_l)
            tube_curve(f"Shard_LED_Spine_{k}", [lp0, lp1], 0.014, led_mat, parent=sg, bevel_res=3)

        # Horizontal tapering floor spandrels & warm Shangri-La hotel lit window bands on each facet
        n_tiers = 9
        for ti in range(1, n_tiers):
            frac = ti / float(n_tiers)
            zf = z_base + frac * (min(z_top_l, z_top_r) - z_base - 0.12)
            rf = r_bot * (1.0 - 0.84 * ((zf - z_base) / (3.85 - z_base))) + 0.008
            q0 = (math.cos(aa0) * rf, math.sin(aa0) * rf, zf)
            q1 = (math.cos(aa1) * rf, math.sin(aa1) * rf, zf)
            tube_curve(f"Shard_HBar_{k}_{ti}", [q0, q1], 0.009, M["bamboo_grid"], parent=sg, bevel_res=2)
            # Selective glowing warm office/hotel window strip between spandrels
            if ti <= 7 and rng.random() < 0.62:
                am = 0.5 * (aa0 + aa1)
                span = 2.0 * rf * math.sin(0.5 * (aa1 - aa0)) * 0.66
                wx, wy = math.cos(am) * (rf + 0.005), math.sin(am) * (rf + 0.005)
                wmat = M["window_lit_warm"] if (k + ti) % 2 == 0 else M["window_lit_soft"]
                box_obj(
                    f"Shard_Win_{k}_{ti}",
                    (wx, wy, zf - 0.11),
                    (0.014, max(0.06, span), 0.075),
                    wmat,
                    bevel=0.002,
                    rotation=(0.0, 0.0, am),
                    parent=sg,
                )

    return sg


# ---------------------------------------------------------------------------
# Hero Street Building: Soho / Covent Garden British Corner Pub & Tea Room
# ---------------------------------------------------------------------------
def build_soho_british_pub(root, M):
    # Centered at (-0.28, -0.22, 0.0), W = 1.96, D = 1.06 -> x in [-1.26, +0.70], y in [-0.75, +0.31]
    # Leaves generous open room on the left for the Iconic Red Telephone Box (K6) at (-1.58, -0.84)!
    hg = make_empty("Hero_Soho_British_Pub", location=(-0.28, -0.22, 0.0), parent=root)
    W, D = 1.96, 1.06
    H_g, H_u = 0.80, 0.86

    # 1. Ground Floor: Deep British Racing-Green & Dark Mahogany Paneled Pub Frontage
    box_obj("Pub_Ground_Core", (0.0, 0.04, H_g / 2.0), (W, D - 0.08, H_g), M["pub_green"], bevel=0.018, parent=hg)
    # Dark mahogany wainscot skirt base & upper gilded architrave cornice
    box_obj("Pub_Base_Skirt",  (0.0, 0.0, 0.09), (W + 0.05, D + 0.02, 0.18), M["pub_mahogany"], bevel=0.012, parent=hg)
    box_obj("Pub_Mid_Cornice", (0.0, 0.0, H_g + 0.025), (W + 0.10, D + 0.10, 0.075), M["pub_mahogany"], bevel=0.015, parent=hg)
    box_obj("Pub_Gold_Trim",   (0.0, -D / 2.0 - 0.03, H_g - 0.02), (W + 0.06, 0.03, 0.032), M["bigben_gold"], bevel=0.006, parent=hg)

    # Fluted mahogany pub pilasters framing warm amber mullioned bay windows & pub door
    for idx, px in enumerate((-0.92, -0.28, 0.28, 0.92)):
        box_obj(f"Pub_Pilaster_{idx}", (px, -D / 2.0 + 0.02, H_g / 2.0), (0.11, 0.10, H_g), M["pub_mahogany"], bevel=0.010, parent=hg)
        box_obj(f"Pub_PilCap_{idx}",   (px, -D / 2.0 + 0.01, H_g - 0.06), (0.14, 0.13, 0.06), M["bigben_gold"], bevel=0.008, parent=hg)

    # Left & Right Warm Glowing Mullioned Victorian Pub Bay Windows
    for bi, bx in enumerate((-0.60, 0.60)):
        wmat = M["shop_interior"] if bi == 0 else M["podium_glass"]
        box_obj(f"Pub_BayFrame_{bi}", (bx, -D / 2.0 - 0.01, 0.44), (0.50, 0.055, 0.48), M["pub_mahogany"], bevel=0.008, parent=hg)
        box_obj(f"Pub_BayGlass_{bi}", (bx, -D / 2.0 - 0.022, 0.44), (0.42, 0.028, 0.40), wmat, bevel=0.004, parent=hg)
        # Authentic Victorian leaded pub window mullions (3x3 panes)
        for mx in (-0.11, 0.11):
            box_obj(f"Pub_MullV_{bi}_{mx:.2f}", (bx + mx, -D / 2.0 - 0.034, 0.44), (0.018, 0.016, 0.40), M["pub_mahogany"], bevel=0.002, parent=hg)
        for mz in (0.36, 0.52):
            box_obj(f"Pub_MullH_{bi}_{mz:.2f}", (bx, -D / 2.0 - 0.034, mz), (0.42, 0.016, 0.018), M["pub_mahogany"], bevel=0.002, parent=hg)

    # Central Recessed Mahogany Pub Entrance Door with Warm Amber Fanlight Glass
    box_obj("Pub_Door_Frame", (0.0, -D / 2.0 + 0.01, 0.38), (0.36, 0.05, 0.68), M["pub_mahogany"], bevel=0.008, parent=hg)
    box_obj("Pub_Door_Glass", (0.0, -D / 2.0 - 0.01, 0.46), (0.24, 0.026, 0.34), M["shop_interior"], bevel=0.004, parent=hg)
    box_obj("Pub_Door_Brass", (0.0, -D / 2.0 - 0.01, 0.12), (0.26, 0.026, 0.07), M["bigben_gold"], bevel=0.004, parent=hg)

    # Side ground floor pub window facing Road B (+X)
    box_obj("Pub_SideBay_F", (W / 2.0 + 0.01, 0.04, 0.44), (0.05, 0.52, 0.48), M["pub_mahogany"], bevel=0.008, parent=hg)
    box_obj("Pub_SideBay_G", (W / 2.0 + 0.022, 0.04, 0.44), (0.028, 0.44, 0.40), M["shop_interior"], bevel=0.004, parent=hg)

    # Classic British Racing-Green & Cream Striped Pub Awning (outer edge y_local = -0.71 -> y_world = -0.93 >= -1.12!)
    for si in range(7):
        sx = -0.81 + si * 0.27
        amat = M["pub_green"] if si % 2 == 0 else M["pub_cream"]
        box_obj(f"Pub_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.08), (0.26, 0.20, 0.040), amat, bevel=0.007, rotation=(math.radians(22), 0, 0), parent=hg)

    # Lush Hanging Pub Flower Baskets (classic London floral pub charm!)
    for fi, fx in enumerate((-0.92, -0.28, 0.28, 0.92)):
        by = -D / 2.0 - 0.11
        cyl_obj(f"Pub_Basket_{fi}", (fx, by, H_g - 0.10), 0.048, 0.055, M["pub_mahogany"], vertices=10, radius2=0.028, parent=hg)
        sphere_obj(f"Pub_BaskLeaf_{fi}", (fx, by, H_g - 0.06), (0.072, 0.068, 0.052), M["plane_leaf_bright"], subdivisions=2, parent=hg)
        sphere_obj(f"Pub_BaskBloom_{fi}", (fx + 0.02, by - 0.03, H_g - 0.045), 0.034, M["rose_crimson"] if fi % 2 == 0 else M["rose_blush"], subdivisions=2, parent=hg)

    # Outdoor Traditional Wooden Pub Barrels & Tea Tables (y_local = -0.66 -> y_world = -0.88 >= -1.12, clear of Ped_2!)
    for ti, tx in enumerate((-0.62, 0.36)):
        ty = -D / 2.0 - 0.13
        # Iconic oak pub barrel standing table with brass hoops
        cyl_obj(f"Pub_Barrel_{ti}", (tx, ty, 0.115), 0.082, 0.23, M["pub_mahogany"], vertices=14, parent=hg)
        cyl_obj(f"Pub_BarrelHoop1_{ti}", (tx, ty, 0.065), 0.086, 0.018, M["bigben_gold"], vertices=14, parent=hg)
        cyl_obj(f"Pub_BarrelHoop2_{ti}", (tx, ty, 0.175), 0.086, 0.018, M["bigben_gold"], vertices=14, parent=hg)
        cyl_obj(f"Pub_BarrelTop_{ti}", (tx, ty, 0.235), 0.102, 0.018, M["pub_cream"], vertices=16, parent=hg)
        # Tiny amber pint glass + porcelain teacup
        cyl_obj(f"Pub_Pint_{ti}", (tx - 0.032, ty, 0.268), 0.018, 0.050, M["bigben_gold"], vertices=10, parent=hg)
        cyl_obj(f"Pub_Teacup_{ti}", (tx + 0.032, ty + 0.01, 0.258), 0.020, 0.032, M["pub_cream"], vertices=10, parent=hg)

    # 2. Upper Floor: Warm Georgian London Brick Facade with Portland Cream Stone Trims!
    z_u = H_g + H_u / 2.0
    box_obj("Pub_Upper_Core", (0.0, 0.0, z_u), (W, D, H_u), M["pub_brick"], bevel=0.020, parent=hg)
    box_obj("Pub_Top_Cornice",(0.0, 0.0, H_g + H_u + 0.03), (W + 0.12, D + 0.12, 0.085), M["pub_cream"], bevel=0.016, parent=hg)

    # Cream Portland Stone Corner Quoins on upper floor
    for qi in range(5):
        qz = H_g + 0.12 + qi * 0.165
        for cx in (-1.0, 1.0):
            for cy in (-1.0, 1.0):
                box_obj(f"Pub_Quoin_{qi}_{cx:.0f}_{cy:.0f}", (cx * (W / 2.0 - 0.03), cy * (D / 2.0 - 0.03), qz), (0.11, 0.11, 0.10), M["pub_cream"], bevel=0.008, parent=hg)

    # 3 Tall Georgian 6-over-6 Sash Windows on Front (-Y) with Cream Lintels, Keystones & Flower Boxes
    for bi, bx in enumerate((-0.60, 0.0, 0.60)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"Pub_SashFrame_{bi}", (bx, -D / 2.0 - 0.008, z_u + 0.02), (0.36, 0.036, 0.50), M["pub_cream"], bevel=0.006, parent=hg)
        box_obj(f"Pub_SashGlass_{bi}", (bx, -D / 2.0 - 0.018, z_u + 0.02), (0.28, 0.020, 0.42), wmat, bevel=0.004, parent=hg)
        # Georgian white glazing bars
        box_obj(f"Pub_SashBarV_{bi}", (bx, -D / 2.0 - 0.026, z_u + 0.02), (0.018, 0.014, 0.42), M["pub_cream"], bevel=0.002, parent=hg)
        box_obj(f"Pub_SashBarH1_{bi}",(bx, -D / 2.0 - 0.026, z_u + 0.10), (0.28, 0.014, 0.018), M["pub_cream"], bevel=0.002, parent=hg)
        box_obj(f"Pub_SashBarH2_{bi}",(bx, -D / 2.0 - 0.026, z_u - 0.06), (0.28, 0.014, 0.018), M["pub_cream"], bevel=0.002, parent=hg)
        # Cream stone lintel with central keystone & window flowerbox
        box_obj(f"Pub_Lintel_{bi}",   (bx, -D / 2.0 - 0.022, z_u + 0.29), (0.42, 0.055, 0.065), M["pub_cream"], bevel=0.008, parent=hg)
        box_obj(f"Pub_Keystone_{bi}", (bx, -D / 2.0 - 0.032, z_u + 0.30), (0.09, 0.065, 0.095), M["pub_cream"], bevel=0.008, parent=hg)
        box_obj(f"Pub_Sill_{bi}",     (bx, -D / 2.0 - 0.028, z_u - 0.24), (0.40, 0.068, 0.045), M["pub_cream"], bevel=0.006, parent=hg)
        # Geranium window box
        box_obj(f"Pub_WinBox_{bi}",   (bx, -D / 2.0 - 0.055, z_u - 0.195), (0.30, 0.070, 0.055), M["metal_dark"], bevel=0.006, parent=hg)
        for gi, gx in enumerate((-0.09, 0.0, 0.09)):
            sphere_obj(f"Pub_Geranium_{bi}_{gi}", (bx + gx, -D / 2.0 - 0.06, z_u - 0.155), 0.036, M["rose_crimson"] if gi != 1 else M["plane_leaf_bright"], subdivisions=2, parent=hg)

    # Right Side Upper Georgian Sash Window facing Road B (+X)
    box_obj("Pub_SideWin_F", (W / 2.0 + 0.008, 0.04, z_u + 0.02), (0.036, 0.38, 0.48), M["pub_cream"], bevel=0.006, parent=hg)
    box_obj("Pub_SideWin_G", (W / 2.0 + 0.018, 0.04, z_u + 0.02), (0.020, 0.30, 0.40), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("Pub_SideWin_L", (W / 2.0 + 0.024, 0.04, z_u + 0.28), (0.055, 0.44, 0.06), M["pub_cream"], bevel=0.008, parent=hg)

    # 3. Classic Dark-Slate Georgian Pitched Roof, Dormers & Iconic London Brick Chimney Pots!
    z_r = H_g + H_u + 0.07
    # White stone parapet & steep slate mansard-gable roof
    box_obj("Pub_Parapet_F", (0.0, -D / 2.0 + 0.03, z_r + 0.06), (W + 0.04, 0.075, 0.12), M["pub_cream"], bevel=0.010, parent=hg)
    box_obj("Pub_Roof_Base", (0.0, 0.0, z_r + 0.16), (W - 0.08, D - 0.08, 0.28), M["bigben_slate"], bevel=0.030, parent=hg)
    box_obj("Pub_Roof_Top",  (0.0, 0.0, z_r + 0.31), (W - 0.30, D - 0.30, 0.10), M["bigben_slate"], bevel=0.022, parent=hg)
    # 2 Charming Georgian Rooftop Dormer Windows on Front (-Y)
    for di, dx in enumerate((-0.46, 0.46)):
        box_obj(f"Pub_DormerBox_{di}", (dx, -D / 2.0 + 0.14, z_r + 0.18), (0.28, 0.20, 0.24), M["pub_cream"], bevel=0.010, parent=hg)
        box_obj(f"Pub_DormerGl_{di}",  (dx, -D / 2.0 + 0.035, z_r + 0.17), (0.18, 0.022, 0.16), M["window_lit_soft"], bevel=0.004, parent=hg)
        box_obj(f"Pub_DormerCap_{di}", (dx, -D / 2.0 + 0.13, z_r + 0.315), (0.33, 0.24, 0.045), M["bigben_slate"], bevel=0.008, parent=hg)
    # Iconic London Brick Chimney Stack + 3 Round Terracotta Chimney Pots!
    box_obj("Pub_Chimney_Stack", (-0.64, 0.24, z_r + 0.34), (0.42, 0.22, 0.36), M["pub_brick"], bevel=0.012, parent=hg)
    box_obj("Pub_Chimney_Cap",   (-0.64, 0.24, z_r + 0.53), (0.46, 0.26, 0.045), M["pub_cream"], bevel=0.008, parent=hg)
    for pi, px in enumerate((-0.76, -0.64, -0.52)):
        cyl_obj(f"Pub_ChimneyPot_{pi}", (px, 0.24, z_r + 0.61), 0.034, 0.13, M["pub_terracotta"], vertices=12, radius2=0.028, parent=hg)
        cyl_obj(f"Pub_ChimneyRim_{pi}", (px, 0.24, z_r + 0.675), 0.040, 0.022, M["pub_terracotta"], vertices=12, parent=hg)

    # 4. Crisp Legible British Signage (ALL via sign_box!)
    # (a) Main Pub Fascia: THE CROWN (gilded lettering on deep British racing green)
    sign_box("Sign_Pub_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.36, 0.068, 0.30), M["pub_main_sign"], M["bigben_gold"], face_axis="y", parent=hg)

    # (b) Hanging Corner Pub Sign on Wrought-Iron Bracket: TEA & PUB (clearly above K6 phone box!)
    sign_box("Sign_Pub_Hang", (-W / 2.0 - 0.32, -D / 2.0 + 0.02, H_g + 0.54), (0.52, 0.062, 0.22), M["pub_hang_sign"], M["bigben_gold"], face_axis="y", parent=hg)
    box_obj("Sign_Hang_Bar",   (-W / 2.0 - 0.28, -D / 2.0 + 0.02, H_g + 0.68), (0.58, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=hg)
    box_obj("Sign_Hang_Brace", (-W / 2.0 - 0.12, -D / 2.0 + 0.02, H_g + 0.76), (0.28, 0.020, 0.020), M["metal_dark"], bevel=0.003, rotation=(0, math.radians(32), 0), parent=hg)

    # (c) Side Street Plaque facing Road B: LONDON
    sign_box("Sign_London_Side", (W / 2.0 + 0.045, 0.04, H_g + 0.04), (0.068, 0.66, 0.24), M["london_side_sign"], M["pub_cream"], face_axis="x", parent=hg)

    # 5. Complete 360° Back Elevation (Georgian Brick, Sash Windows, Rear Pub Door, Drainpipe & SOHO Sign!)
    for bx in (-0.58, 0.0, 0.58):
        box_obj(f"Pub_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.02), (0.30, 0.032, 0.40), M["window_lit_soft"], bevel=0.006, parent=hg)
        box_obj(f"Pub_BackLin_{bx:.2f}", (bx, D / 2.0 + 0.024, z_u + 0.24), (0.36, 0.05, 0.045), M["pub_cream"], bevel=0.006, parent=hg)
        box_obj(f"Pub_BackSil_{bx:.2f}", (bx, D / 2.0 + 0.024, z_u - 0.20), (0.36, 0.05, 0.040), M["pub_cream"], bevel=0.006, parent=hg)
    box_obj("Pub_Back_Door", (0.0, D / 2.0 + 0.02, 0.36), (0.34, 0.042, 0.64), M["pub_mahogany"], bevel=0.008, parent=hg)
    box_obj("Pub_Back_Trim", (0.0, D / 2.0 + 0.014, 0.37), (0.42, 0.030, 0.68), M["pub_cream"], bevel=0.006, parent=hg)
    cyl_obj("Pub_Back_Pipe", (-0.86, D / 2.0 + 0.04, 0.84), 0.022, 1.66, M["metal_dark"], vertices=10, parent=hg)
    sign_box("Sign_London_Back", (0.42, D / 2.0 + 0.06, 0.78), (0.56, 0.062, 0.23), M["london_back_sign"], M["pub_cream"], face_axis="y", parent=hg)

    # 6. Four Vintage Wrought-Iron Gas-Style Street Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.78, -0.26, 0.26, 0.78)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.06), parent=hg)
        cyl_obj(f"Lantern_Chain_{i}", (0.0, 0.0, -0.02), 0.008, 0.06, M["metal_dark"], vertices=8, parent=lg)
        # Vintage tapered hexagonal brass & wrought-iron gas lantern hood + warm glowing glass!
        cyl_obj(f"Lantern_Hood_{i}",  (0.0, 0.0, -0.055), 0.064, 0.036, M["metal_dark"], vertices=6, radius2=0.022, parent=lg)
        cyl_obj(f"Lantern_Glass_{i}", (0.0, 0.0, -0.115), 0.050, 0.095, M["lantern_red"], vertices=6, radius2=0.036, parent=lg)
        cyl_obj(f"Lantern_Base_{i}",  (0.0, 0.0, -0.172), 0.038, 0.022, M["bigben_gold"], vertices=6, radius2=0.016, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Iconic Classic Red Telephone Box (K6) Right Beside the Pub!
# ---------------------------------------------------------------------------
def build_red_telephone_box_k6(root, M, location=(-1.62, -0.84, 0.0)):
    # Footprint 0.30 x 0.30 -> y in [-0.99, -0.69], strictly >= -1.12!
    kg = make_empty("London_K6_PhoneBox", location=location, parent=root)
    w = 0.28
    # Classic black granite plinth base
    box_obj("K6_Plinth", (0.0, 0.0, 0.03), (w + 0.04, w + 0.04, 0.06), M["metal_dark"], bevel=0.008, parent=kg)
    # Warm glowing interior glass core
    box_obj("K6_GlowCore", (0.0, 0.0, 0.35), (w - 0.04, w - 0.04, 0.54), M["podium_glass"], bevel=0.006, parent=kg)
    # Four red corner pillars + lower kick panel
    for cx in (-1.0, 1.0):
        for cy in (-1.0, 1.0):
            box_obj(f"K6_Corner_{cx:.0f}_{cy:.0f}", (cx * (w * 0.5 - 0.022), cy * (w * 0.5 - 0.022), 0.36), (0.046, 0.046, 0.62), M["london_red"], bevel=0.006, parent=kg)
    box_obj("K6_KickPanel", (0.0, 0.0, 0.115), (w + 0.006, w + 0.006, 0.12), M["london_red"], bevel=0.006, parent=kg)
    # Iconic Georgian red mullion window bars on all 4 sides
    for mz in (0.24, 0.36, 0.48):
        box_obj(f"K6_MullH_{mz:.2f}", (0.0, 0.0, mz), (w + 0.012, w + 0.012, 0.016), M["london_red"], bevel=0.003, parent=kg)
    box_obj("K6_MullVX", (0.0, 0.0, 0.36), (w + 0.012, 0.018, 0.36), M["london_red"], bevel=0.003, parent=kg)
    box_obj("K6_MullVY", (0.0, 0.0, 0.36), (0.018, w + 0.012, 0.36), M["london_red"], bevel=0.003, parent=kg)
    # Iconic illuminated white TELEPHONE transom header frieze
    box_obj("K6_TransomBand", (0.0, 0.0, 0.61), (w + 0.014, w + 0.014, 0.056), M["pub_cream"], bevel=0.006, parent=kg)
    box_obj("K6_Cornice",     (0.0, 0.0, 0.665), (w + 0.034, w + 0.034, 0.045), M["london_red"], bevel=0.010, parent=kg)
    # Unmistakable domed Sir Giles Gilbert Scott K6 roof!
    sphere_obj("K6_DomeRoof", (0.0, 0.0, 0.685), (w * 0.54, w * 0.54, 0.095), M["london_red"], subdivisions=3, parent=kg)
    box_obj("K6_CrownBadge",  (0.0, -w * 0.5 - 0.012, 0.72), (0.055, 0.018, 0.045), M["bigben_gold"], bevel=0.004, parent=kg)
    return kg


# ---------------------------------------------------------------------------
# London Street Features: Underground Roundel Totem, Right Shelter, Postbox & Plane Trees
# ---------------------------------------------------------------------------
def build_london_street_features(root, M):
    fg = make_empty("London_Street_Features", parent=root)

    # 1. Classic London Red-and-Charcoal Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    #    (WebGL contract: shelter = "right")
    shg = make_empty("London_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.01, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["metal_dark"], vertices=12, parent=shg)
    # Sleek charcoal TfL curved roof canopy with unmistakable bright London Red front fascia band!
    box_obj("Shelter_Canopy",   (0.0, -0.01, 0.89), (1.42, 0.60, 0.055), M["metal_dark"], bevel=0.016, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_RedBand",  (0.0,  0.26, 0.88), (1.42, 0.065, 0.072), M["london_red"], bevel=0.010, parent=shg)
    # Illuminated London Tube/Bus Transit Map Lightbox
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["metal_dark"], bevel=0.014, parent=shg)
    box_obj("Shelter_RedBorder",   (0.0, -0.20, 0.77), (1.02, 0.072, 0.055), M["london_red"], bevel=0.008, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # TfL miniature red bus-stop roundel flag perched atop front-right shelter post
    cyl_obj("Shelter_FlagPole", (0.56, 0.24, 0.56), 0.018, 1.12, M["metal_dark"], vertices=10, parent=shg)
    box_obj("Shelter_FlagSign", (0.56, 0.24, 1.06), (0.04, 0.16, 0.16), M["london_red"], bevel=0.010, parent=shg)
    box_obj("Shelter_FlagBar",  (0.56, 0.24, 1.06), (0.048, 0.20, 0.045), M["tube_blue"], bevel=0.005, parent=shg)
    # Charcoal slatted London bus bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["metal_dark"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["london_red"], bevel=0.005, parent=shg)

    # 2. Iconic London Underground Red-Ring Blue-Bar Roundel Totem (`UNDERGROUND`) at (-2.32, -0.96)
    mg = make_empty("London_Underground_Totem", location=(-2.32, -0.96, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.032, 0.98, M["metal_dark"], vertices=12, parent=mg)
    # Authentic 3D Red Circular Ring + White Inner Disc!
    ring_z = 1.14
    cyl_obj("Roundel_RedOuter", (0.0, 0.0, ring_z), 0.245, 0.052, M["london_red"], vertices=28, rotation=(math.radians(90), 0, 0), parent=mg)
    cyl_obj("Roundel_WhiteInner",(0.0, 0.0, ring_z), 0.155, 0.060, M["pub_cream"], vertices=24, rotation=(math.radians(90), 0, 0), parent=mg)
    # Horizontal Royal Blue Sign Bar crossing the red ring bearing crisp `UNDERGROUND` (`Mat_Metro_Logo`)!
    sign_box("Metro_Sign_Head", (0.0, 0.0, ring_z), (0.64, 0.072, 0.165), M["metro_logo"], M["tube_blue"], face_axis="y", parent=mg)

    # 3. Classic Royal Mail Red Pillar Postbox at (0.88, -3.28) — clear of traffic light & pedestrians!
    pb = make_empty("London_RoyalMail_Postbox", location=(0.88, -3.28, 0.0), parent=fg)
    cyl_obj("Postbox_Base", (0.0, 0.0, 0.05), 0.092, 0.10, M["metal_dark"], vertices=16, parent=pb)
    cyl_obj("Postbox_Body", (0.0, 0.0, 0.25), 0.084, 0.32, M["london_red"], vertices=16, parent=pb)
    cyl_obj("Postbox_Rim",  (0.0, 0.0, 0.42), 0.098, 0.032, M["london_red"], vertices=16, parent=pb)
    sphere_obj("Postbox_Cap",(0.0, 0.0, 0.435), (0.092, 0.092, 0.052), M["london_red"], subdivisions=2, parent=pb)
    box_obj("Postbox_Slot", (0.0, -0.082, 0.34), (0.075, 0.016, 0.022), M["metal_dark"], bevel=0.003, parent=pb)
    box_obj("Postbox_Card", (0.0, -0.082, 0.24), (0.055, 0.014, 0.065), M["pub_cream"], bevel=0.002, parent=pb)

    # 4. London Tea & Cold-Drink Kiosk at (3.56, -0.92) facing -Y (clear of right pedestrians!)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["tube_blue"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["london_red"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 5. Lush London Plane Trees (clear of pedestrians, shelter & streetlamps!)
    plane_canopy = [M["plane_leaf_deep"], M["plane_leaf_mid"], M["plane_leaf_bright"]]
    build_tree_generic("Tree_LondonPlane_Boulevard",  (-2.55, -3.35, 0.0), 0.98, M["plane_bark"], plane_canopy, M, fg, bloom_mat=None, seed=441, style="round")
    build_tree_generic("Tree_LondonPlane_BackPlaza",  (-3.38, -0.15, 0.0), 0.94, M["plane_bark"], plane_canopy, M, fg, bloom_mat=None, seed=442, style="round")
    build_tree_generic("Tree_LondonPlane_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["plane_bark"], plane_canopy, M, fg, bloom_mat=None, seed=443, style="round")

    return fg


# ---------------------------------------------------------------------------
# Signature London Vehicles: Glossy Black Cab + Iconic Red Double-Decker Bus!
# ---------------------------------------------------------------------------
def build_london_vehicles(root, M):
    # 1. Classic Glossy London Black Cab (Anim_Car_Taxi)
    cab = build_city_car("Anim_Car_Taxi", (-1.95, -2.35, -0.04), 0.0, M["cab_black"], M["cab_black"], M, root, style="taxi")
    # Classic chrome upright London cab radiator grille accent
    box_obj("Anim_Car_Taxi_ChromeGrille", (0.39, 0.0, 0.165), (0.018, 0.12, 0.088), M["pa_steel"], bevel=0.006, parent=cab)

    # 2. Iconic Bright Red London Double-Decker Mini-Bus (Anim_Car_KeiVan)
    # Placed at (2.48, 0.48, -0.04) so it sits cleanly in unobstructed hero view (clear of crosswalk B & bus shelter!)
    bus = build_city_car("Anim_Car_KeiVan", (2.48, 0.48, -0.04), 90.0, M["london_red"], M["london_red"], M, root, style="van")
    # Cream horizontal inter-deck stripe beltline
    box_obj("Anim_Car_KeiVan_Belt",    (-0.02, 0.0, 0.425), (0.72, 0.415, 0.042), M["bus_cream"], bevel=0.010, parent=bus)
    # Upper deck body, panoramic dark windows & curved bright red Routemaster roof!
    box_obj("Anim_Car_KeiVan_Upper",   (-0.02, 0.0, 0.545), (0.70, 0.40, 0.21), M["london_red"], bevel=0.036, parent=bus)
    box_obj("Anim_Car_KeiVan_UpGlass", (-0.02, 0.0, 0.565), (0.64, 0.408, 0.115), M["car_glass"], bevel=0.016, parent=bus)
    box_obj("Anim_Car_KeiVan_UpFront", ( 0.33, 0.0, 0.565), (0.026, 0.34, 0.115), M["car_glass"], bevel=0.008, parent=bus)
    box_obj("Anim_Car_KeiVan_UpRoof",  (-0.02, 0.0, 0.665), (0.66, 0.37, 0.045), M["london_red"], bevel=0.020, parent=bus)
    # Front illuminated yellow destination blind on the bus brow
    box_obj("Anim_Car_KeiVan_Dest",    ( 0.345, 0.0, 0.475), (0.018, 0.22, 0.038), M["window_lit_warm"], bevel=0.004, parent=bus)
    return cab, bus


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_london_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_london_textures()
    M = create_london_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=44, bush_accent_mat=M["rose_crimson"])
    build_big_ben(root, M)
    build_the_shard(root, M)
    build_soho_british_pub(root, M)
    build_red_telephone_box_k6(root, M, location=(-1.62, -0.84, 0.0))

    # London Underground Red-White-Blue Elevated Tube Train!
    _, train_g = build_elevated_metro(
        root,
        M,
        stripe_mat=M["london_red"],
        portal_accent_mat=M["tube_blue"],
        flower_mats=[M["rose_crimson"], M["delphinium_blue"], M["rose_blush"]],
        seed=444,
    )
    # Add signature Royal Blue lower Tube livery band on each train car for true Red-White-Blue London Underground!
    for c_idx in range(3):
        car_g = bpy.data.objects.get(f"Train_Car_{c_idx}")
        if car_g is not None:
            box_obj(f"Train_BlueSkirt_{c_idx}", (0.0, 0.0, 0.125), (1.57, 0.556, 0.056), M["tube_blue"], bevel=0.008, parent=car_g)

    build_london_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["metal_dark"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    build_london_vehicles(root, M)
    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    # Clouds well clear (> 1.6 horizontal & higher than spires) of Big Ben (-2.38, 1.18, z=5.77) & The Shard (0.28, 1.56, z=3.78)
    build_standard_clouds(root, M, loc1=(-4.30, 2.10, 6.40), loc2=(1.82, 2.48, 4.74))

    setup_studio_and_export(
        root,
        city_slug="london",
        opts=opts,
        sky_top="#6fa6dc",
        sky_mid="#cce0f2",
        sky_bot="#f2ece2",
        ortho_scale=13.9,
        target_z=1.90,
    )


if __name__ == "__main__":
    build_london_diorama()
