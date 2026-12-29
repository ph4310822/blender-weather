"""Zhuhai (珠海) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Hong Kong-Zhuhai-Macao Bridge Sail Pylon & Zhuhai Center Tower (港珠澳大桥风帆主塔与珠海中心) —
                soaring sculptural gleaming white twin-sail cable-stayed bridge tower (z = 0..5.35) with harp
                silver stay-cables, cyan & gold LED curve ribs, miniature sea-crossing bridge deck over turquoise
                Lingdingyang sea water, and faceted sapphire-glass Zhuhai Center skyline tower accent
  - Back-Right: Zhuhai Grand Theatre / Sun & Moon Shells (珠海大剧院·日月贝) — unmistakable pair of giant
                luminous pearl-white ribbed scallop-shell opera halls (Sun Shell z ≈ 3.10 + Moon Shell z ≈ 2.15)
                with glowing turquoise glass curtain mouths over a Yeli Island seaside promenade (y_max <= 2.40)
  - Front-Ctr:  Lovers' Road Coastal Tea House & Oyster Bistro (情侣路海风茶居与横琴生蚝铺) — breezy
                Mediterranean-Lingnan cream & ocean-blue corner arcade with seaside striped awning (y >= -1.12),
                outdoor rattan cafe tables with Hengqin oyster platters & coconut tea, CoreText Chinese signs
                (情侣路 / 横琴生蚝 / 日月贝 / 珠海), 360° back facade & 4 warm coastal lanterns
  - Elevated:   Zhuhai coastal ocean-blue & white elevated rail train + vibrant magenta bougainvillea planters
  - Street:     Ocean-blue '珠海' metro totem, breezy curved wave-canopy bus shelter on RIGHT sidewalk (3.44, 1.08),
                tall sculpted tropical Palm trees (*_Frond_*) & magenta bougainvillea blooms, sky-blue & yellow
                Zhuhai EV taxi (Anim_Car_Taxi) + coral-white coastal sightseeing bus (Anim_Car_KeiVan)

Outputs:
  models/zhuhai.blend, models/zhuhai.glb, models/zhuhai_preview.png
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
# Procedural Textures & Native CoreText Zhuhai Signage
# ---------------------------------------------------------------------------
def generate_zhuhai_textures():
    textures = generate_common_textures(seed=756, sidewalk_tint=(0.84, 0.83, 0.80))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): 情侣路
    textures["zh_main_sign"] = make_cjk_sign_image(
        "Tex_ZH_Main_Sign",
        "情侣路",
        bg_hex="#0c4e82",
        fg_hex="#fff4d6",
        border_hex="#38bdf8",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Vertical Sign (Mat_PA_Sign): 横琴生蚝
    textures["zh_vert_sign"] = make_cjk_sign_image(
        "Tex_ZH_Vert_Sign",
        "横琴生蚝",
        bg_hex="#c2364c",
        fg_hex="#fff3c4",
        border_hex="#ff9a5a",
        width=192,
        height=480,
        vertical=True,
        font_style="serif",
    )
    # 3. Side Street Plaque facing Road B (Mat_Neon_Cyan): 日月贝
    textures["zh_side_sign"] = make_cjk_sign_image(
        "Tex_ZH_Side_Sign",
        "日月贝",
        bg_hex="#0e3b5c",
        fg_hex="#9ef4ff",
        border_hex="#38d9f5",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Purple): 珠海
    textures["zh_back_sign"] = make_cjk_sign_image(
        "Tex_ZH_Back_Sign",
        "珠海",
        bg_hex="#18386e",
        fg_hex="#fff1cc",
        border_hex="#f472b6",
        width=384,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Zhuhai Coastal Blue Metro Emblem Totem (Mat_Metro_Logo): 珠海
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_ZH_Metro",
        "珠海",
        bg_hex="#0ea5e9",
        fg_hex="#ffffff",
        border_hex="#e0f7ff",
    )
    return textures


def create_zhuhai_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#cc925c", soil_dark_hex="#615249", night_mode=night_mode)
    em_sign = 2.6 if night_mode else 0.18

    # Replace contract materials cleanly (remove base copies first so Blender never adds '.001'!)
    for old_k in ("pa_glass", "bamboo_glass", "lantern_red"):
        if old_k in M and M[old_k] is not None:
            bpy.data.materials.remove(M[old_k])

    # Sapphire glass for Zhuhai Center & luminous ocean-turquoise glass for Sun & Moon Shells
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#1b629c"),
        roughness=0.12,
        metallic=0.26,
        specular=0.86,
        coat=0.60,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#1eb2c8"),
        roughness=0.14,
        metallic=0.18,
        specular=0.84,
        coat=0.58,
    )
    # Warm coastal coral-amber lanterns (keeps exact Mat_Lantern_Red contract!)
    M["lantern_red"] = make_mat(
        "Mat_Lantern_Red",
        hex_col("#f05a36"),
        roughness=0.32,
        emission_color=hex_col("#ff7e42"),
        emission_strength=2.8 if night_mode else 0.32,
    )

    M.update({
        # HZMB Sail Tower & Zhuhai Grand Theatre Pearl-White Surfaces
        "zh_sail_white": make_mat("Mat_ZH_Sail_White", hex_col("#f7f9fc"), roughness=0.20, metallic=0.14, specular=0.72, coat=0.52),
        "zh_shell_pearl": make_mat("Mat_ZH_Shell_Pearl", hex_col("#fbfaf5"), roughness=0.18, metallic=0.06, specular=0.76, coat=0.62),
        "zh_shell_rib": make_mat("Mat_ZH_Shell_Rib", hex_col("#dce8f0"), roughness=0.28, metallic=0.18, specular=0.58),
        "zh_sea_water": make_mat("Mat_ZH_Sea_Water", hex_col("#18a6bc"), roughness=0.10, metallic=0.08, specular=0.88, coat=0.72),
        "zh_sea_foam": make_mat("Mat_ZH_Sea_Foam", hex_col("#d9f4fa"), roughness=0.40, specular=0.35),
        "zh_bridge_deck": make_mat("Mat_ZH_Bridge_Deck", hex_col("#cfd6df"), roughness=0.58, specular=0.25),
        "zh_cable_silver": make_mat("Mat_ZH_Cable_Silver", hex_col("#e4ebf2"), roughness=0.24, metallic=0.72, specular=0.78),
        "zh_seawall": make_mat("Mat_ZH_Seawall", hex_col("#ece6da"), roughness=0.64, specular=0.20),
        "zh_gold_trim": make_mat("Mat_ZH_Gold_Trim", hex_col("#e8b648"), roughness=0.28, metallic=0.64),

        # Lovers' Road Mediterranean-Lingnan Coastal Arcade Palette
        "zh_cream_wall": make_mat("Mat_ZH_Cream_Wall", hex_col("#f7efe0"), roughness=0.58, specular=0.20),
        "zh_ocean_blue": make_mat("Mat_ZH_Ocean_Blue", hex_col("#1374b8"), roughness=0.36, metallic=0.12, coat=0.28),
        "zh_sky_blue": make_mat("Mat_ZH_Sky_Blue", hex_col("#38a8e8"), roughness=0.40, coat=0.24),
        "zh_terracotta_roof": make_mat("Mat_ZH_Terracotta_Roof", hex_col("#cf6a48"), roughness=0.62, specular=0.20),
        "zh_rattan": make_mat("Mat_ZH_Rattan", hex_col("#c89862"), roughness=0.70),
        "zh_shutter_white": make_mat("Mat_ZH_Shutter_White", hex_col("#f4f7fa"), roughness=0.48),
        "zh_oyster_shell": make_mat("Mat_ZH_Oyster_Shell", hex_col("#d8ccb8"), roughness=0.55),

        # Signage (exact WebGL emissive contract names!)
        "zh_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#0c4e82"), roughness=0.24, emission_strength=em_sign, image=textures["zh_main_sign"], image_emission=True),
        "zh_vert_sign": make_mat("Mat_PA_Sign", hex_col("#c2364c"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["zh_vert_sign"], image_emission=True),
        "zh_side_sign": make_mat("Mat_Neon_Cyan", hex_col("#0e3b5c"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["zh_side_sign"], image_emission=True),
        "zh_back_sign": make_mat("Mat_Neon_Purple", hex_col("#18386e"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["zh_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#0ea5e9"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Zhuhai Transit & Coastal Vehicles
        "zh_rail_blue": make_mat("Mat_ZH_Rail_Blue", hex_col("#0ea5e9"), roughness=0.24, metallic=0.18, coat=0.48),
        "zh_taxi_sky": make_mat("Mat_ZH_Taxi_Sky", hex_col("#1ea6eb"), roughness=0.22, coat=0.58),
        "zh_taxi_yellow": make_mat("Mat_ZH_Taxi_Yellow", hex_col("#f7c82a"), roughness=0.24, coat=0.52),
        "zh_bus_coral": make_mat("Mat_ZH_Bus_Coral", hex_col("#f2685c"), roughness=0.24, coat=0.52),

        # Coastal Tropical Palms & Bright Magenta Bougainvillea (勒杜鹃)
        "palm_trunk": make_mat("Mat_ZH_Palm_Trunk", hex_col("#8c6b4a"), roughness=0.82),
        "palm_frond_deep": make_mat("Mat_ZH_Palm_Deep", hex_col("#24803a"), roughness=0.56),
        "palm_frond_bright": make_mat("Mat_ZH_Palm_Bright", hex_col("#46ad42"), roughness=0.54),
        "boug_magenta": make_mat("Mat_ZH_Boug_Magenta", hex_col("#e8287c"), roughness=0.44),
        "boug_rose": make_mat("Mat_ZH_Boug_Rose", hex_col("#ff5ca6"), roughness=0.46),
        "boug_crimson": make_mat("Mat_ZH_Boug_Crimson", hex_col("#c41862"), roughness=0.46),
    })
    return M


# ---------------------------------------------------------------------------
# Sculpted Tropical Palm Tree Helper (with *_Frond_* for WebGL Wind Sway!)
# ---------------------------------------------------------------------------
def build_palm_tree(name, location, scale, M, parent, seed=1, lean=(0.10, -0.06)):
    rng = random.Random(seed)
    pg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit",  (0.0, 0.0, 0.032), (0.50 * scale, 0.50 * scale, 0.064), M["zh_seawall"], bevel=0.012, parent=pg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.044), (0.38 * scale, 0.38 * scale, 0.056), M["soil_dark"], bevel=0.006, parent=pg)

    # Graceful curved segmented tropical palm trunk
    trunk_h = 1.52 * scale
    segs = 8
    pts = []
    radii = []
    for k in range(segs + 1):
        t = k / float(segs)
        px = lean[0] * scale * math.sin(t * math.pi * 0.72)
        py = lean[1] * scale * math.sin(t * math.pi * 0.72)
        pz = 0.05 + t * trunk_h
        pts.append((px, py, pz))
        radii.append((0.068 - 0.024 * t) * scale)
    tube_curve(f"{name}_Trunk", pts, 1.0, M["palm_trunk"], parent=pg, bevel_res=3, radii=radii)

    top_x, top_y, top_z = pts[-1]
    # Subtle coconut cluster right under crownshaft
    for ci in range(3):
        ang = ci * (2.0 * math.pi / 3.0) + 0.4
        sphere_obj(
            f"{name}_Coconut_{ci}",
            (top_x + math.cos(ang) * 0.055 * scale, top_y + math.sin(ang) * 0.055 * scale, top_z - 0.04 * scale),
            0.038 * scale,
            M["wood_dark"],
            subdivisions=2,
            parent=pg,
        )

    # 9 lush arching feathered palm fronds (*_Frond_* animates gently in WebGL!)
    frond_mats = [M["palm_frond_deep"], M["palm_frond_bright"]]
    for fi in range(9):
        ang = (fi / 9.0) * 2.0 * math.pi + rng.uniform(-0.10, 0.10)
        reach = (0.56 + (fi % 2) * 0.10) * scale
        lift = (0.24 + (fi % 3) * 0.05) * scale
        droop = (-0.22 - (fi % 2) * 0.08) * scale
        ca, sa = math.cos(ang), math.sin(ang)
        fmat = frond_mats[fi % 2]

        fg = make_empty(f"{name}_Frond_{fi}", location=(top_x, top_y, top_z), parent=pg)
        fpts = [
            (0.0, 0.0, 0.0),
            (ca * reach * 0.34, sa * reach * 0.34, lift),
            (ca * reach * 0.72, sa * reach * 0.72, lift * 0.55),
            (ca * reach, sa * reach, droop),
        ]
        frad = [0.022 * scale, 0.038 * scale, 0.030 * scale, 0.010 * scale]
        tube_curve(f"{name}_FrondSpine_{fi}", fpts, 1.0, fmat, parent=fg, bevel_res=2, radii=frad)
        # Sculpted feathery leaf lobes along the arching spine for rich silhouette
        for li, (t_f, lw) in enumerate(((0.28, 0.11), (0.54, 0.14), (0.78, 0.10))):
            lx = ca * reach * t_f
            ly = sa * reach * t_f
            lz = lift * (1.0 - t_f * 0.85) if t_f < 0.65 else lift * 0.35 + droop * 0.35
            sphere_obj(
                f"{name}_FrondLeaf_{fi}_{li}",
                (lx, ly, lz),
                (lw * scale, lw * 0.62 * scale, 0.032 * scale),
                fmat,
                subdivisions=2,
                rotation=(0.0, 0.0, ang),
                parent=fg,
            )

    # Bougainvillea bloom tuft accent at base of palm planter
    for bi in range(4):
        ang = bi * 1.57 + 0.5
        sphere_obj(
            f"{name}_BaseBoug_{bi}",
            (math.cos(ang) * 0.16 * scale, math.sin(ang) * 0.16 * scale, 0.10 * scale),
            (0.075 * scale, 0.070 * scale, 0.062 * scale),
            M["boug_magenta"] if bi % 2 == 0 else M["boug_rose"],
            subdivisions=2,
            parent=pg,
        )
    return pg


# ---------------------------------------------------------------------------
# Parametric Lofted Sail Leg & Ribbed Scallop Shell Builders
# ---------------------------------------------------------------------------
def build_sail_leg_mesh(name, side_sign, z_bot, z_top, mat, parent, steps=18):
    """Build a gleaming aerodynamic curved steel sail blade for the HZMB Jiuzhou Sail Pylon."""
    bm = bmesh.new()
    rings = []
    for i in range(steps + 1):
        t = i / float(steps)
        z = z_bot + (z_top - z_bot) * t
        # Graceful outward sail belly curving inward to a soaring needle tip
        belly = math.sin(t * math.pi) ** 0.78
        x_center = side_sign * (0.045 + 0.34 * belly * (1.0 - 0.18 * t))
        # Tapered airfoil-like section thickness
        half_x = 0.068 * (1.0 - 0.58 * t) + 0.018
        half_y = 0.115 * (1.0 - 0.62 * t) + 0.026
        # Slight sculptural forward-back sweep along Y
        y_off = 0.035 * math.sin(t * math.pi)
        ring = [
            bm.verts.new((x_center - half_x, y_off - half_y * 0.72, z)),
            bm.verts.new((x_center,          y_off - half_y,        z)),
            bm.verts.new((x_center + half_x, y_off - half_y * 0.72, z)),
            bm.verts.new((x_center + half_x, y_off + half_y * 0.72, z)),
            bm.verts.new((x_center,          y_off + half_y,        z)),
            bm.verts.new((x_center - half_x, y_off + half_y * 0.72, z)),
        ]
        rings.append(ring)

    bm.verts.ensure_lookup_table()
    n_ring = len(rings[0])
    for i in range(steps):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(n_ring):
            jn = (j + 1) % n_ring
            bm.faces.new([r0[j], r0[jn], r1[jn], r1[j]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=True)


def build_scallop_shell_vault(name, rx, ry, height, thickness, mat, parent, u_steps=26, v_steps=18, open_dir=-1.0):
    """Build a thick-walled, radially-ribbed pearl-white curved scallop opera shell (日月贝)."""
    bm = bmesh.new()
    outer_grid = []
    inner_grid = []

    def shell_pt(u, v, rad_offset):
        # u in [-1, 1] across arch, v in [0, 1] from base to scalloped shell apex
        ang = u * math.pi * 0.52
        # Scallop silhouette: swells gracefully in upper-middle, pinches slightly at base
        width_profile = 0.62 + 0.38 * math.sin(v * math.pi * 0.88 + 0.14)
        # Vertical crest arches highest at center (u=0) and sweeps gently down on flanks
        arch_z = height * (0.28 + 0.72 * math.sin(v * math.pi * 0.5)) * (0.78 + 0.22 * math.cos(ang))
        if v == 0.0:
            arch_z = 0.0
        # Radial sculptural scallop fluting (9 crisp ribs fanning upward!)
        rib_amp = 0.022 * (0.25 + 0.75 * v) * (1.0 - 0.35 * abs(u))
        flute = rib_amp * math.cos(u * 9.0 * math.pi)
        # Curved crescent vault wrapping around back, gently overarching at the crest
        r_cur_x = rx * width_profile + rad_offset + flute * 0.6
        r_cur_y = ry * (0.58 + 0.42 * math.sin(v * math.pi * 0.78 + 0.20)) + rad_offset + flute
        x = r_cur_x * math.sin(ang)
        # open_dir = -1 means shell back is at +Y, mouth opens toward -Y (hero camera!)
        y = -open_dir * (r_cur_y * math.cos(ang) - 0.18 * ry * (v ** 1.4))
        return (x, y, arch_z)

    for iv in range(v_steps + 1):
        v = iv / float(v_steps)
        row_o = []
        row_i = []
        for iu in range(u_steps + 1):
            u = -1.0 + 2.0 * (iu / float(u_steps))
            po = shell_pt(u, v, 0.0)
            pi = shell_pt(u, v, -thickness)
            # Keep bottom base cleanly seated at z = 0
            if iv == 0:
                po = (po[0], po[1], 0.0)
                pi = (pi[0], pi[1], 0.0)
            row_o.append(bm.verts.new(po))
            row_i.append(bm.verts.new(pi))
        outer_grid.append(row_o)
        inner_grid.append(row_i)

    bm.verts.ensure_lookup_table()
    # Outer & inner skins
    for iv in range(v_steps):
        for iu in range(u_steps):
            bm.faces.new([outer_grid[iv][iu], outer_grid[iv][iu + 1], outer_grid[iv + 1][iu + 1], outer_grid[iv + 1][iu]])
            bm.faces.new([inner_grid[iv][iu + 1], inner_grid[iv][iu], inner_grid[iv + 1][iu], inner_grid[iv + 1][iu + 1]])

    # Stitch top arch rim, bottom base rim, and both side edges
    for iu in range(u_steps):
        bm.faces.new([outer_grid[v_steps][iu], outer_grid[v_steps][iu + 1], inner_grid[v_steps][iu + 1], inner_grid[v_steps][iu]])
        bm.faces.new([inner_grid[0][iu], inner_grid[0][iu + 1], outer_grid[0][iu + 1], outer_grid[0][iu]])
    for iv in range(v_steps):
        bm.faces.new([inner_grid[iv][0], outer_grid[iv][0], outer_grid[iv + 1][0], inner_grid[iv + 1][0]])
        bm.faces.new([outer_grid[iv][u_steps], inner_grid[iv][u_steps], inner_grid[iv + 1][u_steps], outer_grid[iv + 1][u_steps]])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, parent=parent, smooth=True)


# ---------------------------------------------------------------------------
# Landmark #1: HZMB Sail Pylon & Zhuhai Center Tower (港珠澳大桥风帆主塔与珠海中心)
# ---------------------------------------------------------------------------
def build_hzmb_sail_and_zhuhai_center(root, M):
    # Centered at (-2.38, 1.06, 0.0), footprint 1.84 x 1.74 -> y_max = 1.93 <= 2.42, x_min = -3.30
    bg = make_empty("Landmark_HZMB_Sail_Tower", location=(-2.38, 1.06, 0.0), parent=root)

    # 1. Turquoise Lingdingyang Sea Basin Plinth + White Coastal Seawall
    box_obj("ZH_Sea_Curb",  (0.0, 0.0, 0.065), (1.86, 1.76, 0.13), M["zh_seawall"], bevel=0.020, parent=bg)
    box_obj("ZH_Sea_Water", (0.0, 0.0, 0.115), (1.72, 1.62, 0.06), M["zh_sea_water"], bevel=0.008, parent=bg)
    # Delicate white sea-foam wave accents on water surface
    for wi, (wx, wy, wl) in enumerate(((-0.42, -0.56, 0.44), (0.36, -0.62, 0.52), (0.50, 0.46, 0.40), (-0.12, -0.38, 0.34))):
        box_obj(f"ZH_Wave_{wi}", (wx, wy, 0.148), (wl, 0.026, 0.008), M["zh_sea_foam"], bevel=0.003, parent=bg)

    # 2. Cable-Stayed HZMB Bridge Group placed cleanly screen-right (+0.34, +0.24) at yaw = +40°
    #    so the soaring Twin-Sail arch faces broadside straight toward the hero camera (+1, -1)!
    bridge_g = make_empty("HZMB_Bridge_Assembly", location=(0.34, 0.24, 0.0), parent=bg)
    bridge_g.rotation_euler = (0.0, 0.0, math.radians(40.0))

    # Sea-crossing bridge roadway deck & guardrails
    deck_z = 0.68
    deck_len = 1.38
    box_obj("HZMB_Deck_Main",  (0.0, 0.0, deck_z), (deck_len, 0.34, 0.075), M["zh_bridge_deck"], bevel=0.012, parent=bridge_g)
    box_obj("HZMB_Deck_Road",  (0.0, 0.0, deck_z + 0.036), (deck_len - 0.02, 0.26, 0.014), M["road"], bevel=0.003, parent=bridge_g)
    for dy in (-0.155, 0.155):
        box_obj(f"HZMB_Rail_{dy:.2f}", (0.0, dy, deck_z + 0.062), (deck_len, 0.024, 0.048), M["zh_sail_white"], bevel=0.005, parent=bridge_g)
    for lx in (-0.54, -0.27, 0.0, 0.27, 0.54):
        box_obj(f"HZMB_LaneDash_{lx:.2f}", (lx, 0.0, deck_z + 0.044), (0.14, 0.022, 0.006), M["road_paint"], bevel=0.001, parent=bridge_g)

    # Sculpted concrete sea piers supporting the bridge deck
    for pi, px in enumerate((-0.60, 0.0, 0.60)):
        pw = 0.26 if pi == 1 else 0.13
        box_obj(f"HZMB_PierBase_{pi}", (px, 0.0, 0.20), (pw + 0.12, 0.54, 0.14), M["viaduct_dark"], bevel=0.018, parent=bridge_g)
        box_obj(f"HZMB_PierShaft_{pi}", (px, 0.0, 0.44), (pw, 0.40, 0.44), M["zh_sail_white"], bevel=0.018, parent=bridge_g)

    # 3. Soaring Gleaming White Twin-Sail Pylon (z = 0.20 .. 5.34!)
    #    Two symmetrical curved steel sail blades forming the iconic HZMB Jiuzhou Sail Tower silhouette!
    build_sail_leg_mesh("HZMB_Sail_Left",  -1.0, 0.20, 5.26, M["zh_sail_white"], bridge_g, steps=20)
    build_sail_leg_mesh("HZMB_Sail_Right",  1.0, 0.20, 5.26, M["zh_sail_white"], bridge_g, steps=20)

    # Sculpted horizontal structural crossbeams tying the twin sails together
    for bi, (bz, bw) in enumerate(((1.45, 0.56), (2.75, 0.72), (3.88, 0.58), (4.68, 0.34))):
        box_obj(f"HZMB_CrossBeam_{bi}", (0.0, 0.02, bz), (bw, 0.14, 0.095), M["zh_sail_white"], bevel=0.018, parent=bridge_g)
        # Cyan/gold night-show LED strip along crossbeams
        lmat = M["cbd_led_cyan"] if bi % 2 == 0 else M["cbd_led_gold"]
        box_obj(f"HZMB_CrossLED_{bi}", (0.0, -0.056, bz), (bw * 0.88, 0.022, 0.028), lmat, bevel=0.004, parent=bridge_g)

    # Sleek glowing apex sail crown & navigation beacon reaching z = 5.36
    cyl_obj("HZMB_Apex_Finial", (0.0, 0.0, 5.28), 0.052, 0.16, M["zh_sail_white"], vertices=14, radius2=0.018, parent=bridge_g)
    sphere_obj("HZMB_Apex_Beacon", (0.0, 0.0, 5.38), 0.036, M["bamboo_crown"], subdivisions=2, parent=bridge_g)

    # Glowing Cyan & Gold LED Curves tracing the outer edges of the twin sails!
    for s_idx, side_sign in enumerate((-1.0, 1.0)):
        pts_led = []
        for k in range(15):
            t = k / 14.0
            z = 0.85 + 4.38 * t
            belly = math.sin(t * math.pi) ** 0.78
            x = side_sign * (0.095 + 0.365 * belly * (1.0 - 0.18 * t))
            y = -0.055 + 0.03 * math.sin(t * math.pi)
            pts_led.append((x, y, z))
        lmat = M["cbd_led_cyan"] if s_idx == 0 else M["cbd_led_gold"]
        tube_curve(f"HZMB_Sail_LED_{s_idx}", pts_led, 0.017, lmat, parent=bridge_g, bevel_res=2)

    # Dramatic Harp Fan of Gleaming Silver Stay-Cables sweeping from twin sails down to bridge deck!
    for side_sign, sfx in ((-1.0, "L"), (1.0, "R")):
        for ci in range(7):
            frac = ci / 6.0
            z_top_c = 2.05 + frac * 2.55
            t_sail = (z_top_c - 0.20) / 5.06
            belly = math.sin(t_sail * math.pi) ** 0.78
            x_top_c = side_sign * (0.06 + 0.34 * belly * (1.0 - 0.18 * t_sail))
            x_deck_c = side_sign * (0.18 + frac * 0.54)
            for dy_c, ctag in ((-0.12, "F"), (0.12, "B")):
                tube_curve(
                    f"HZMB_Cable_{sfx}_{ctag}_{ci}",
                    [(x_top_c, dy_c * 0.45, z_top_c), (x_deck_c, dy_c, deck_z + 0.04)],
                    0.0085,
                    M["zh_cable_silver"],
                    parent=bridge_g,
                    bevel_res=2,
                )

    # 4. Companion Sapphire-Glass Skyline Accent: Zhuhai Center Tower (珠海中心大厦, z = 0..3.92)
    #    Positioned cleanly screen-LEFT at local (-0.60, -0.36) so BOTH the soaring White Sail Pylon AND
    #    Sapphire Zhuhai Center read with unmistakable separation & clean sky gap!
    zc = make_empty("Zhuhai_Center_Tower", location=(-0.60, -0.36, 0.0), parent=bg)
    box_obj("ZC_Podium", (0.0, 0.0, 0.26), (0.62, 0.60, 0.36), M["zh_seawall"], bevel=0.018, parent=zc)
    box_obj("ZC_PodiumGlF", (0.0, -0.305, 0.26), (0.46, 0.025, 0.24), M["podium_glass"], bevel=0.005, parent=zc)
    box_obj("ZC_PodiumGlR", (0.315, 0.0, 0.26), (0.025, 0.44, 0.24), M["podium_glass"], bevel=0.005, parent=zc)

    # Tapered 4-tier octagonal-chamfered sapphire glass tower shaft (iconically faceted like Zhuhai Center!)
    tiers = [
        (0.44, 1.30, 0.52, 0.50),
        (1.30, 2.18, 0.48, 0.46),
        (2.18, 3.00, 0.42, 0.40),
        (3.00, 3.66, 0.35, 0.34),
    ]
    for ti, (z0, z1, tw, td) in enumerate(tiers):
        zc_mid = 0.5 * (z0 + z1)
        th = z1 - z0
        box_obj(f"ZC_Glass_{ti}", (0.0, 0.0, zc_mid), (tw, td, th), M["pa_glass"], bevel=0.055, segments=2, parent=zc)
        # Crisp silver-champagne horizontal spandrel collar rings
        box_obj(f"ZC_Ring_{ti}", (0.0, 0.0, z1), (tw + 0.03, td + 0.03, 0.038), M["pa_steel"], bevel=0.008, parent=zc)
        # Glowing office window bands on all 4 sides
        for wz in (z0 + 0.22, z0 + 0.48, z0 + 0.72):
            if wz < z1 - 0.10:
                wmat = M["window_lit_warm"] if (ti + int(wz * 4)) % 2 == 0 else M["window_lit_soft"]
                box_obj(f"ZC_WinF_{ti}_{wz:.2f}", (0.0, -td / 2.0 - 0.005, wz), (tw * 0.68, 0.012, 0.058), wmat, bevel=0.002, parent=zc)
                box_obj(f"ZC_WinB_{ti}_{wz:.2f}", (0.0,  td / 2.0 + 0.005, wz), (tw * 0.68, 0.012, 0.058), wmat, bevel=0.002, parent=zc)
                box_obj(f"ZC_WinR_{ti}_{wz:.2f}", ( tw / 2.0 + 0.005, 0.0, wz), (0.012, td * 0.68, 0.058), wmat, bevel=0.002, parent=zc)
                box_obj(f"ZC_WinL_{ti}_{wz:.2f}", (-tw / 2.0 - 0.005, 0.0, wz), (0.012, td * 0.68, 0.058), wmat, bevel=0.002, parent=zc)

    # Vertical gold & magenta LED corner accent ribs on Zhuhai Center (ensures Mat_CBD_LED_Magenta + Gold shine!)
    for cx, cy, lmat, tag in (
        ( 0.23, -0.22, M["cbd_led_gold"], "FR"),
        (-0.23, -0.22, M["cbd_led_cyan"], "FL"),
        ( 0.23,  0.22, M["cbd_led_magenta"], "BR"),
        (-0.23,  0.22, M["cbd_led_magenta"], "BL"),
    ):
        tube_curve(f"ZC_CornerLED_{tag}", [(cx, cy, 0.48), (cx * 0.66, cy * 0.66, 3.66)], 0.014, lmat, parent=zc, bevel_res=2)

    # Tapered sculptural glass & steel crown atop Zhuhai Center (z = 3.66..3.96)
    cyl_obj("ZC_Crown_Cap", (0.0, 0.0, 3.78), 0.20, 0.24, M["pa_steel"], vertices=8, radius2=0.06, parent=zc)
    cyl_obj("ZC_Crown_Spire", (0.0, 0.0, 3.96), 0.018, 0.20, M["cbd_led_gold"], vertices=8, radius2=0.006, parent=zc)

    return bg


# ---------------------------------------------------------------------------
# Landmark #2: Zhuhai Grand Theatre / Sun & Moon Shells (珠海大剧院·日月贝)
# ---------------------------------------------------------------------------
def build_zhuhai_grand_theatre(root, M):
    # Centered at (0.28, 1.48, 0.0), base 1.54 x 1.48 -> y_max = 2.22 <= 2.45 (strict viaduct clearance!)
    tg = make_empty("Landmark_Zhuhai_Grand_Theatre", location=(0.28, 1.48, 0.0), parent=root)

    # 1. Yeli Island Seaside Promenade Deck & Shimmering Turquoise Bay Water
    box_obj("ZGT_Water_Frame", (0.0, 0.0, 0.050), (1.56, 1.50, 0.10), M["zh_seawall"], bevel=0.018, parent=tg)
    box_obj("ZGT_Bay_Water",   (0.0, 0.0, 0.095), (1.44, 1.38, 0.045), M["zh_sea_water"], bevel=0.006, parent=tg)
    # Raised elliptical-feel white granite island terrace holding the twin opera shells
    cyl_obj("ZGT_Island_Deck", (0.02, 0.02, 0.155), 0.66, 0.10, M["zh_seawall"], vertices=28, radius2=0.64, bevel=0.014, parent=tg)
    cyl_obj("ZGT_Island_Trim", (0.02, 0.02, 0.208), 0.65, 0.022, M["zh_shell_rib"], vertices=28, parent=tg)
    # Seaside promenade bollards along the front-right waterfront edge
    for bi, (bx, by) in enumerate(((-0.66, -0.66), (-0.22, -0.66), (0.22, -0.66), (0.66, -0.66), (0.66, -0.22), (0.66, 0.22))):
        cyl_obj(f"ZGT_Bollard_{bi}", (bx, by, 0.15), 0.024, 0.11, M["zh_sail_white"], vertices=10, parent=tg)

    # Helper to construct one complete double-shell scalloped opera hall (Sun or Moon!)
    def build_opera_shell_unit(unit_name, loc, yaw_deg, rx, ry, height, led_mat):
        ug = make_empty(unit_name, location=loc, parent=tg)
        ug.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))

        # Glowing turquoise curved glass auditorium lobby core nestled inside the twin shells!
        cyl_obj(f"{unit_name}_LobbyBase", (0.0, 0.02, 0.14), rx * 0.86, 0.28, M["bamboo_glass"], vertices=22, radius2=rx * 0.82, parent=ug)
        cyl_obj(f"{unit_name}_LobbyGlow", (0.0, 0.02, 0.12), rx * 0.87, 0.075, M["window_lit_warm"], vertices=22, parent=ug)
        # Inner tall translucent glass facade visible in the crescent mouth
        cyl_obj(f"{unit_name}_GlassCore", (0.0, 0.02, height * 0.36), rx * 0.72, height * 0.66, M["bamboo_glass"], vertices=20, radius2=rx * 0.44, parent=ug)
        for gz in (0.36, 0.66, 0.98):
            if gz < height * 0.62:
                cyl_obj(f"{unit_name}_IntLit_{gz:.2f}", (0.0, 0.02, gz), rx * (0.74 - 0.14 * (gz / height)), 0.055, M["window_lit_soft"], vertices=20, parent=ug)

        # Primary Front-Facing Sculpted Pearl-White Scallop Shell (curved back, opens to hero camera!)
        build_scallop_shell_vault(f"{unit_name}_Shell_Main", rx, ry, height, 0.075, M["zh_shell_pearl"], ug, u_steps=26, v_steps=16, open_dir=-1.0)
        # Secondary Interlocking Paired Back-Shell Half (iconic bivalve clam-shell twin silhouette!)
        back_shell = build_scallop_shell_vault(f"{unit_name}_Shell_Pair", rx * 0.88, ry * 0.82, height * 0.88, 0.068, M["zh_shell_rib"], ug, u_steps=22, v_steps=14, open_dir=1.0)
        back_shell.location = (0.0, -0.05, 0.0)

        # Crisp glowing LED contour rim tracing the arched scallop crest!
        rim_pts = []
        for k in range(19):
            u = -1.0 + 2.0 * (k / 18.0)
            ang = u * math.pi * 0.52
            x = (rx * 0.78) * math.sin(ang)
            y = (ry * 0.64) * math.cos(ang) - 0.18 * ry
            z = height * (0.78 + 0.22 * math.cos(ang)) + 0.012
            rim_pts.append((x, y, z))
        tube_curve(f"{unit_name}_CrestLED", rim_pts, 0.016, led_mat, parent=ug, bevel_res=2)

        # Sculptural vertical architectural rib spines for crisp sunlight highlights
        for ri in range(-3, 4):
            u = ri / 3.4
            ang = u * math.pi * 0.50
            rpts = []
            for kv in range(10):
                v = kv / 9.0
                wp = 0.62 + 0.38 * math.sin(v * math.pi * 0.88 + 0.14)
                x = (rx * wp + 0.015) * math.sin(ang)
                y = (ry * (0.58 + 0.42 * math.sin(v * math.pi * 0.78 + 0.20)) + 0.015) * math.cos(ang) - 0.18 * ry * (v ** 1.4)
                z = height * (0.28 + 0.72 * math.sin(v * math.pi * 0.5)) * (0.78 + 0.22 * math.cos(ang)) if kv > 0 else 0.02
                rpts.append((x, y, z))
            tube_curve(f"{unit_name}_Rib_{ri+3}", rpts, 0.011, M["zh_shell_rib"], parent=ug, bevel_res=2)

    # Sun Shell (大贝): Broad rounded iconic pearl-white scallop rising to z ≈ 2.90!
    # Rotated +42° so the broad crescent scallop face & glowing turquoise mouth open directly to hero camera!
    build_opera_shell_unit("ZGT_Sun_Shell", (-0.12, 0.14, 0.20), 42.0, rx=0.66, ry=0.34, height=2.68, led_mat=M["cbd_led_cyan"])
    # Moon Shell (小贝): Complementary twin broad scallop rising to z ≈ 1.98!
    build_opera_shell_unit("ZGT_Moon_Shell", (0.34, -0.22, 0.20), 32.0, rx=0.46, ry=0.25, height=1.78, led_mat=M["cbd_led_gold"])

    return tg


# ---------------------------------------------------------------------------
# Hero Street Building: Lovers' Road Coastal Tea House & Oyster Bistro (情侣路海风茶居)
# ---------------------------------------------------------------------------
def build_lovers_road_coastal_arcade(root, M):
    # Centered at (-0.34, -0.22, 0.0), W = 2.08, D = 1.08 -> front wall y = -0.76, back wall y = +0.32
    # All awnings, tables & lanterns strictly inside y >= -1.12 (road curb at y = -1.18)!
    cg = make_empty("Hero_LoversRoad_Bistro", location=(-0.34, -0.22, 0.0), parent=root)
    W, D = 2.08, 1.08
    H_g, H_u = 0.78, 0.94

    # 1. Ground Floor: Mediterranean-Lingnan Ocean-Blue Tile Base & Warm Glowing Oyster Bistro Interior
    box_obj("ZH_Ground_Core", (0.0, 0.12, H_g / 2.0), (W - 0.14, D - 0.28, H_g), M["zh_cream_wall"], bevel=0.018, parent=cg)
    # Ocean-blue glazed ceramic wainscot skirting
    box_obj("ZH_Ground_Tile", (0.0, 0.12, 0.14), (W - 0.12, D - 0.26, 0.26), M["zh_ocean_blue"], bevel=0.012, parent=cg)
    # Warm glowing Hengqin Oyster Bar & Coastal Tea Showcase Windows
    box_obj("ZH_Shop_WinL", (-0.52, -0.27, 0.42), (0.64, 0.045, 0.50), M["podium_glass"], bevel=0.008, parent=cg)
    box_obj("ZH_Shop_WinR", ( 0.52, -0.27, 0.42), (0.64, 0.045, 0.50), M["shop_interior"], bevel=0.008, parent=cg)
    box_obj("ZH_Shop_Door", ( 0.00, -0.28, 0.36), (0.30, 0.045, 0.62), M["zh_ocean_blue"], bevel=0.008, parent=cg)
    box_obj("ZH_Shop_DoorGl", (0.00, -0.295, 0.40), (0.22, 0.025, 0.44), M["shop_interior"], bevel=0.004, parent=cg)

    # 4 Arched Coastal Colonnade Pillars (cream stucco + ocean-blue bases)
    for idx, px in enumerate((-0.94, -0.32, 0.32, 0.94)):
        box_obj(f"ZH_Pillar_{idx}", (px, -D / 2.0 + 0.08, H_g / 2.0), (0.14, 0.14, H_g), M["zh_cream_wall"], bevel=0.014, parent=cg)
        box_obj(f"ZH_PillarBase_{idx}", (px, -D / 2.0 + 0.08, 0.09), (0.18, 0.18, 0.18), M["zh_ocean_blue"], bevel=0.012, parent=cg)
    # Coastal arched lintels spanning between pillars
    for ai, ax in enumerate((-0.63, 0.0, 0.63)):
        box_obj(f"ZH_ArchBeam_{ai}", (ax, -D / 2.0 + 0.08, H_g - 0.07), (0.50, 0.12, 0.11), M["zh_cream_wall"], bevel=0.014, parent=cg)
        box_obj(f"ZH_ArchAccent_{ai}", (ax, -D / 2.0 + 0.02, H_g - 0.05), (0.12, 0.04, 0.09), M["zh_sky_blue"], bevel=0.008, parent=cg)

    # Breezy Ocean-Blue & Cream Striped Coastal Awning (outer edge y_local = -0.73 -> y_world = -0.95 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["zh_sky_blue"] if si % 2 == 0 else M["zh_cream_wall"]
        box_obj(f"ZH_Awning_{si}", (sx, -D / 2.0 - 0.08, H_g - 0.09), (0.27, 0.22, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=cg)

    # Outdoor Rattan Coastal Cafe Tables + Hengqin Grilled Oyster Platters (y_world = -0.89, clear of curb & Ped_2!)
    for idx, tx in enumerate((-0.64, 0.40)):
        ty = -D / 2.0 - 0.13  # y_local = -0.67 -> y_world = -0.89
        cyl_obj(f"ZH_TableTop_{idx}", (tx, ty, 0.195), 0.10, 0.024, M["zh_rattan"], vertices=16, parent=cg)
        cyl_obj(f"ZH_TableLeg_{idx}", (tx, ty, 0.098), 0.020, 0.18, M["zh_ocean_blue"], vertices=10, parent=cg)
        # Oyster platter & coastal iced tea
        cyl_obj(f"ZH_Platter_{idx}", (tx - 0.025, ty, 0.214), 0.046, 0.014, M["zh_oyster_shell"], vertices=12, parent=cg)
        cyl_obj(f"ZH_IcedTea_{idx}", (tx + 0.042, ty - 0.015, 0.232), 0.020, 0.052, M["zh_sky_blue"], vertices=10, parent=cg)
        for dx, smat in ((-0.130, M["zh_rattan"]), (0.130, M["zh_sky_blue"])):
            cyl_obj(f"ZH_Stool_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=cg)

    # 2. Upper Floor: Breezy Cream Coastal Arcade with Ocean-Blue Shutters & Balcony Planters
    z_u = H_g + H_u / 2.0
    box_obj("ZH_Upper_Core", (0.0, 0.04, z_u), (W, D - 0.08, H_u), M["zh_cream_wall"], bevel=0.022, parent=cg)
    box_obj("ZH_Mid_Slab",   (0.0, 0.0, H_g + 0.025), (W + 0.08, D + 0.08, 0.075), M["zh_sky_blue"], bevel=0.014, parent=cg)
    box_obj("ZH_Top_Cornice",(0.0, 0.0, H_g + H_u + 0.025), (W + 0.12, D + 0.12, 0.085), M["zh_cream_wall"], bevel=0.016, parent=cg)

    # Three upper coastal French windows with ocean-blue louvered shutters & bougainvillea window boxes!
    for bi, bx in enumerate((-0.66, 0.0, 0.66)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"ZH_WinFrame_{bi}", (bx, -D / 2.0 + 0.02, z_u + 0.06), (0.38, 0.042, 0.52), M["zh_shutter_white"], bevel=0.008, parent=cg)
        box_obj(f"ZH_WinGlass_{bi}", (bx, -D / 2.0 + 0.008, z_u + 0.06), (0.30, 0.025, 0.42), wmat, bevel=0.004, parent=cg)
        # Coastal blue shutters flanking each window
        for sx in (-0.23, 0.23):
            box_obj(f"ZH_Shutter_{bi}_{sx:.2f}", (bx + sx, -D / 2.0 + 0.015, z_u + 0.06), (0.085, 0.028, 0.48), M["zh_ocean_blue"], bevel=0.005, parent=cg)
        # Seaside bougainvillea flower box below window
        box_obj(f"ZH_WinBox_{bi}", (bx, -D / 2.0 - 0.02, z_u - 0.24), (0.40, 0.09, 0.08), M["zh_shutter_white"], bevel=0.008, parent=cg)
        for fi in (-0.12, 0.0, 0.12):
            sphere_obj(f"ZH_WinBloom_{bi}_{fi:.2f}", (bx + fi, -D / 2.0 - 0.03, z_u - 0.18), (0.062, 0.055, 0.052), M["boug_magenta"] if bi != 1 else M["boug_rose"], subdivisions=2, parent=cg)

    # Right Side Elevation (facing Road B): Glowing arched window + coastal shutters + ground showcase
    box_obj("ZH_SideWin_U", (W / 2.0 + 0.008, 0.06, z_u + 0.06), (0.036, 0.44, 0.48), M["zh_ocean_blue"], bevel=0.008, parent=cg)
    box_obj("ZH_SideGl_U",  (W / 2.0 + 0.018, 0.06, z_u + 0.06), (0.022, 0.34, 0.38), M["window_lit_warm"], bevel=0.004, parent=cg)
    box_obj("ZH_SideWin_G", (W / 2.0 - 0.05, 0.12, 0.42), (0.04, 0.44, 0.44), M["podium_glass"], bevel=0.008, parent=cg)

    # 3. Coastal Terracotta-Tile Pitched Crown & Breezy Rooftop Terrace Pergola!
    z_r = H_g + H_u + 0.07
    box_obj("ZH_Roof_SlopeF", (0.0, -0.24, z_r + 0.16), (W + 0.12, 0.62, 0.075), M["zh_terracotta_roof"], bevel=0.016, rotation=(math.radians(24), 0, 0), parent=cg)
    box_obj("ZH_Roof_SlopeB", (0.0,  0.24, z_r + 0.16), (W + 0.12, 0.62, 0.075), M["zh_terracotta_roof"], bevel=0.016, rotation=(math.radians(-24), 0, 0), parent=cg)
    box_obj("ZH_Roof_Ridge",  (0.0,  0.00, z_r + 0.30), (W + 0.16, 0.12, 0.085), M["zh_ocean_blue"], bevel=0.014, parent=cg)
    # Coastal arched pediment dormer crest facing Lovers' Road
    box_obj("ZH_Pediment_Core", (0.0, -D / 2.0 + 0.04, z_r + 0.18), (0.88, 0.12, 0.24), M["zh_cream_wall"], bevel=0.016, parent=cg)
    box_obj("ZH_Pediment_Cap",  (0.0, -D / 2.0 + 0.04, z_r + 0.32), (0.58, 0.14, 0.09), M["zh_ocean_blue"], bevel=0.012, parent=cg)
    cyl_obj("ZH_Pediment_Med",  (0.0, -D / 2.0 - 0.02, z_r + 0.18), 0.08, 0.04, M["zh_gold_trim"], vertices=16, rotation=(math.radians(90), 0, 0), parent=cg)

    # 4. Crisp Native CoreText Zhuhai Signboards (ALL via sign_box — zero mirroring!)
    # (a) Main Fascia: 情侣路
    sign_box("Sign_ZH_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.04), (1.14, 0.07, 0.34), M["zh_main_sign"], M["zh_gold_trim"], face_axis="y", parent=cg)
    # (b) Left Projecting Vertical: 横琴生蚝
    sign_box("Sign_ZH_Vert", (-W / 2.0 - 0.19, -D / 2.0 + 0.04, H_g + 0.46), (0.28, 0.08, 0.74), M["zh_vert_sign"], M["zh_ocean_blue"], face_axis="y", parent=cg)
    for bz in (H_g + 0.24, H_g + 0.68):
        box_obj(f"Sign_Vert_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.14, 0.032, 0.032), M["metal_dark"], bevel=0.005, parent=cg)
    # (c) Side Street Plaque facing Road B: 日月贝
    sign_box("Sign_ZH_Side", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.62, 0.26), M["zh_side_sign"], M["zh_gold_trim"], face_axis="x", parent=cg)

    # 5. Complete 360° Back Facade Detail (Windows, Wooden Back Door, AC Units & 珠海 Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"ZH_BackWin_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.05), (0.30, 0.036, 0.36), M["window_lit_soft"], bevel=0.008, parent=cg)
        box_obj(f"ZH_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.032, z_u - 0.14), (0.36, 0.06, 0.036), M["zh_sky_blue"], bevel=0.006, parent=cg)
    box_obj("ZH_Back_Door", (0.0, D / 2.0 + 0.02, 0.34), (0.36, 0.04, 0.62), M["zh_ocean_blue"], bevel=0.008, parent=cg)
    box_obj("ZH_Back_DoorTrim", (0.0, D / 2.0 + 0.015, 0.35), (0.42, 0.03, 0.66), M["zh_cream_wall"], bevel=0.006, parent=cg)
    sign_box("Sign_ZH_Back", (0.28, D / 2.0 + 0.06, 0.82), (0.58, 0.065, 0.24), M["zh_back_sign"], M["zh_cream_wall"], face_axis="y", parent=cg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"ZH_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.44), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=cg)
        cyl_obj(f"ZH_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.44), 0.065, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=cg)

    # 6. Four Warm Swaying Coastal Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.12, H_g - 0.08), parent=cg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.10), (0.066, 0.066, 0.084), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.03), 0.036, 0.020, M["zh_gold_trim"], vertices=10, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.17), 0.032, 0.020, M["zh_gold_trim"], vertices=10, parent=lg)

    return cg


# ---------------------------------------------------------------------------
# Zhuhai Street DNA: Wave-Canopy RIGHT Shelter, '珠海' Totem, Palms & Bougainvillea
# ---------------------------------------------------------------------------
def build_zhuhai_street_features(root, M):
    fg = make_empty("Zhuhai_Street_Features", parent=root)

    # 1. Breezy Curved Wave-Canopy Coastal Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B
    #    (WebGL contract: shelterSide = "right")
    shg = make_empty("ZH_Wave_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["zh_seawall"], bevel=0.010, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["zh_ocean_blue"], vertices=12, parent=shg)
    # Sculpted curved wave roof canopy (segmented smooth ocean-wave silhouette!)
    for wi in range(5):
        wx = -0.56 + wi * 0.28
        wz = 0.90 + 0.045 * math.sin((wi / 4.0) * math.pi * 2.0)
        rot_y = math.radians(10.0 * math.cos((wi / 4.0) * math.pi * 2.0))
        box_obj(f"Shelter_WaveSeg_{wi}", (wx, -0.01, wz), (0.31, 0.62, 0.048), M["zh_sail_white"], bevel=0.014, rotation=(math.radians(-6), rot_y, 0), parent=shg)
    box_obj("Shelter_OceanTrim", (0.0, 0.27, 0.88), (1.42, 0.05, 0.055), M["zh_rail_blue"], bevel=0.010, parent=shg)
    # Illuminated Transit Map Box facing Road B
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["zh_ocean_blue"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat",   (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["zh_rattan"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Zhuhai Coastal Blue '珠海' Metro Emblem Totem at (-2.12, -0.94)
    mg = make_empty("ZH_Metro_Totem", location=(-2.12, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["zh_sail_white"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["zh_rail_blue"], face_axis="y", parent=mg)

    # 3. Zhuhai Coconut-Water & Cold-Drink Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["zh_cream_wall"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["zh_rail_blue"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Tall Tropical Palm Trees (*_Frond_*) & Bright Magenta Bougainvillea Planters!
    #    Strictly clear of pedestrians, streetlamps & right-side shelter!
    build_palm_tree("Tree_Palm_Boulevard",  (-2.55, -3.35, 0.0), 1.02, M, fg, seed=7561, lean=( 0.12, -0.05))
    build_palm_tree("Tree_Palm_WestPlaza",  (-3.38, -0.22, 0.0), 0.96, M, fg, seed=7562, lean=(-0.08, -0.08))
    build_palm_tree("Tree_Palm_RightFront", ( 3.44, -3.30, 0.0), 0.86, M, fg, seed=7563, lean=(-0.10,  0.06))

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_zhuhai_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_zhuhai_textures()
    M = create_zhuhai_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=756, bush_accent_mat=M["boug_magenta"])
    build_hzmb_sail_and_zhuhai_center(root, M)
    build_zhuhai_grand_theatre(root, M)
    build_lovers_road_coastal_arcade(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["zh_rail_blue"],
        portal_accent_mat=M["zh_rail_blue"],
        flower_mats=[M["boug_magenta"], M["boug_rose"], M["boug_crimson"]],
        seed=757,
    )
    build_zhuhai_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["zh_ocean_blue"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Zhuhai Coastal Vehicles:
    #   - Sky-Blue & Yellow Zhuhai EV Taxi (珠海纯电出租车)
    #   - Coral-White Coastal Sightseeing Bus (情侣路观光巴士)
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),  0.0, M["zh_taxi_sky"],   M["zh_taxi_yellow"], M, root, style="taxi")
    build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04), 90.0, M["zh_bus_coral"],  M["car_white"],      M, root, style="van")

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.15, 2.05, 5.92), loc2=(1.62, 2.48, 4.48))

    setup_studio_and_export(
        root,
        city_slug="zhuhai",
        opts=opts,
        sky_top="#5faee8",
        sky_mid="#bfe5fa",
        sky_bot="#f4f1e6",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_zhuhai_diorama()
