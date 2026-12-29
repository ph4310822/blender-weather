"""Sydney (悉尼) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Sydney Tower Eye (悉尼塔) — sleek golden-bronze fluted circular observation turret crowned by a tall
                white-and-gold needle spire (z ≈ 5.45) atop a slender concrete-and-steel hyperboloid cable-stayed shaft
                and warm sandstone-glass Westfield/Centrepoint podium (`Mat_CBD_LED_Gold` / `Mat_PA_Glass`)
  - Back-Right: Sydney Opera House (悉尼歌剧院) — unmistakable 3-cluster billowing white ceramic curved shell vaults
                rising to z ≈ 3.12 from a monumental warm Sydney sandstone Bennelong Point podium with grand entrance
                steps, dark bronze fan-mullioned glass mouths (`Mat_Bamboo_Glass`), and shimmering turquoise harbour water
                (strictly y_max <= 2.45!)
  - Front-Ctr:  The Rocks Heritage Sandstone Corner Harbour Café (`HARBOUR` / `SYDNEY` / `COFFEE` / `THE ROCKS`) —
                warm golden Sydney sandstone ashlar walls with rusticated corner quoins, deep harbour-blue corrugated
                verandah awning (strictly y >= -1.12), warm sunlit café windows, outdoor flat-white coffee tables,
                complete 360° back elevation & 4 swaying harbourside lanterns (`Anim_Lantern_0..3`)
  - Elevated:   Sydney Trains silver-and-orange elevated train + blooming purple Jacaranda viaduct planters
  - Street:     Orange-and-white Sydney Trains `T` emblem totem, modern harbour-blue bus shelter on RIGHT sidewalk
                (3.44, 1.08), blooming lavender-violet Jacaranda (蓝花楹) street trees, vibrant yellow Sydney Cab
                (`Anim_Car_Taxi`), and teal-white Bondi Beach Shuttle Van with surfboard (`Anim_Car_KeiVan`)

Outputs:
  models/sydney.blend, models/sydney.glb, models/sydney_preview.png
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
# Textures & Crisp CoreText Signage
# ---------------------------------------------------------------------------
def generate_sydney_textures():
    textures = generate_common_textures(seed=612, sidewalk_tint=(0.84, 0.82, 0.78))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): HARBOUR
    textures["syd_main_sign"] = make_cjk_sign_image(
        "Tex_SYD_Main_Sign",
        "HARBOUR",
        bg_hex="#0f385c",
        fg_hex="#fff0c2",
        border_hex="#eb9b2d",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Banner (Mat_PA_Sign): SYDNEY
    textures["syd_proj_sign"] = make_cjk_sign_image(
        "Tex_SYD_Proj_Sign",
        "SYDNEY",
        bg_hex="#d45614",
        fg_hex="#fff9eb",
        border_hex="#ffd26a",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 3. Side Street Plaque facing Road B (Mat_Neon_Cyan): COFFEE
    textures["syd_side_sign"] = make_cjk_sign_image(
        "Tex_SYD_Side_Sign",
        "COFFEE",
        bg_hex="#104c54",
        fg_hex="#fff5d6",
        border_hex="#46d4e0",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Back 360° Courtyard Plaque (Mat_Neon_Purple): THE ROCKS
    textures["syd_back_sign"] = make_cjk_sign_image(
        "Tex_SYD_Back_Sign",
        "THE ROCKS",
        bg_hex="#3e2259",
        fg_hex="#fff2cf",
        border_hex="#c28aff",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 5. Sydney Trains Iconic Orange-and-White 'T' Badge (Mat_Metro_Logo)
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_SYD_Trains_T",
        "T",
        bg_hex="#eb6e1f",
        fg_hex="#ffffff",
        border_hex="#fff8f0",
    )
    return textures


def create_sydney_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c68652", soil_dark_hex="#634b3d", night_mode=night_mode)
    em_sign = 2.4 if night_mode else 0.16

    # Remove base placeholders before recreating customized canonical contract materials (avoiding .001 suffixes!)
    for k in ("pa_glass", "bamboo_glass", "lantern_red"):
        if k in M and M[k] is not None:
            bpy.data.materials.remove(M[k], do_unlink=True)

    # Sydney Tower Eye reflective bronze-blue sky glass + Opera House dark bronze glass mouths
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#1f4d70"),
        roughness=0.14,
        metallic=0.30,
        specular=0.84,
        coat=0.60,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#2e3a42"),
        roughness=0.14,
        metallic=0.28,
        specular=0.82,
        coat=0.56,
    )
    # Warm golden-amber harbourside café lanterns (keeps exact Mat_Lantern_Red contract!)
    M["lantern_red"] = make_mat(
        "Mat_Lantern_Red",
        hex_col("#f58d26"),
        roughness=0.30,
        emission_color=hex_col("#ffaa38"),
        emission_strength=2.8 if night_mode else 0.34,
    )

    M.update({
        # Sydney Tower Eye Gold-Bronze & Concrete Shaft
        "syd_tower_gold": make_mat("Mat_SYD_Tower_Gold", hex_col("#ebb238"), roughness=0.22, metallic=0.72, specular=0.82, coat=0.38),
        "syd_tower_bronze": make_mat("Mat_SYD_Tower_Bronze", hex_col("#b57d24"), roughness=0.28, metallic=0.68, specular=0.72),
        "syd_tower_concrete": make_mat("Mat_SYD_Tower_Concrete", hex_col("#e0dcd4"), roughness=0.62, specular=0.24),
        "syd_tower_cable": make_mat("Mat_SYD_Tower_Cable", hex_col("#cfd6de"), roughness=0.30, metallic=0.65),
        "syd_spire_white": make_mat("Mat_SYD_Spire_White", hex_col("#f7f8fa"), roughness=0.26, metallic=0.20, coat=0.35),

        # Sydney Opera House Ceramic Sails, Bronze Mullions, Sandstone Podium & Turquoise Harbour
        "syd_sail_white": make_mat("Mat_SYD_Sail_White", hex_col("#fbf8f0"), roughness=0.18, metallic=0.04, specular=0.72, coat=0.62),
        "syd_sail_cream": make_mat("Mat_SYD_Sail_Cream", hex_col("#e8dec8"), roughness=0.40, specular=0.34),
        "syd_bronze_mullion": make_mat("Mat_SYD_Bronze_Mullion", hex_col("#6b5134"), roughness=0.38, metallic=0.55),
        "syd_podium_pink": make_mat("Mat_SYD_Podium_Pink", hex_col("#cfa485"), roughness=0.68, specular=0.20),
        "syd_harbour_water": make_mat("Mat_SYD_Harbour_Water", hex_col("#19a4b8"), roughness=0.10, metallic=0.08, specular=0.86, coat=0.72),

        # The Rocks Heritage Sandstone Café Palette
        "syd_sandstone": make_mat("Mat_SYD_Sandstone", hex_col("#dfb87e"), roughness=0.70, specular=0.20),
        "syd_sandstone_trim": make_mat("Mat_SYD_Sandstone_Trim", hex_col("#f2dcb3"), roughness=0.62, specular=0.22),
        "syd_sandstone_dark": make_mat("Mat_SYD_Sandstone_Dark", hex_col("#b58952"), roughness=0.74, specular=0.18),
        "syd_harbour_blue": make_mat("Mat_SYD_Harbour_Blue", hex_col("#145996"), roughness=0.36, metallic=0.16, coat=0.30),
        "syd_slate_roof": make_mat("Mat_SYD_Slate_Roof", hex_col("#364559"), roughness=0.58, specular=0.24),
        "syd_coffee_cup": make_mat("Mat_SYD_Coffee_Cup", hex_col("#fcfaf5"), roughness=0.24, coat=0.45),
        "syd_croissant": make_mat("Mat_SYD_Croissant", hex_col("#d98b2b"), roughness=0.52),

        # Signage (exact WebGL emissive contract names!)
        "syd_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#0f385c"), roughness=0.24, emission_strength=em_sign, image=textures["syd_main_sign"], image_emission=True),
        "syd_proj_sign": make_mat("Mat_PA_Sign", hex_col("#d45614"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["syd_proj_sign"], image_emission=True),
        "syd_side_sign": make_mat("Mat_Neon_Cyan", hex_col("#104c54"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["syd_side_sign"], image_emission=True),
        "syd_back_sign": make_mat("Mat_Neon_Purple", hex_col("#3e2259"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["syd_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#eb6e1f"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Sydney Transit & Iconic Vehicles
        "syd_train_orange": make_mat("Mat_SYD_Train_Orange", hex_col("#eb6e1f"), roughness=0.24, metallic=0.18, coat=0.48),
        "syd_taxi_yellow": make_mat("Mat_SYD_Taxi_Yellow", hex_col("#f5bc18"), roughness=0.22, coat=0.58),
        "syd_taxi_accent": make_mat("Mat_SYD_Taxi_Accent", hex_col("#ffd84d"), roughness=0.24, coat=0.52),
        "syd_bondi_teal": make_mat("Mat_SYD_Bondi_Teal", hex_col("#169ba8"), roughness=0.24, coat=0.52),
        "syd_surfboard": make_mat("Mat_SYD_Surfboard", hex_col("#ffcf2e"), roughness=0.22, coat=0.55),

        # Blooming Sydney Jacaranda (蓝花楹) Lavender-Violet Canopies!
        "jacaranda_mid": make_mat("Mat_SYD_Jacaranda_Mid", hex_col("#9164e0"), roughness=0.52),
        "jacaranda_light": make_mat("Mat_SYD_Jacaranda_Light", hex_col("#b590f5"), roughness=0.50),
        "jacaranda_deep": make_mat("Mat_SYD_Jacaranda_Deep", hex_col("#7242c4"), roughness=0.54),
        "jacaranda_bloom": make_mat("Mat_SYD_Jacaranda_Bloom", hex_col("#d2b8ff"), roughness=0.46),
    })
    return M


# ---------------------------------------------------------------------------
# Landmark #1: Sydney Tower Eye (悉尼塔 — Hyperboloid Cables & Golden Turret)
# ---------------------------------------------------------------------------
def build_sydney_tower(root, M):
    tg = make_empty("Landmark_Sydney_Tower", location=(-2.48, 1.12, 0.0), parent=root)

    # 1. Westfield / Centrepoint Sandstone-and-Glass Retail Podium (z = 0 .. 1.02)
    box_obj("SYDT_Plinth",      (0.0, 0.0, 0.08), (1.42, 1.42, 0.16), M["syd_sandstone_dark"], bevel=0.020, parent=tg)
    box_obj("SYDT_Podium_Core", (0.0, 0.0, 0.50), (1.28, 1.28, 0.72), M["syd_sandstone"], bevel=0.022, parent=tg)
    box_obj("SYDT_Podium_Cap",  (0.0, 0.0, 0.90), (1.36, 1.36, 0.10), M["syd_sandstone_trim"], bevel=0.018, parent=tg)
    # Recessed luminous glass curtain bays on all 4 podium facades + golden horizontal louvers
    for tag, loc, dims in (
        ("F", (0.0, -0.645, 0.50), (0.94, 0.032, 0.54)),
        ("B", (0.0,  0.645, 0.50), (0.94, 0.032, 0.54)),
        ("R", ( 0.645, 0.0, 0.50), (0.032, 0.94, 0.54)),
        ("L", (-0.645, 0.0, 0.50), (0.032, 0.94, 0.54)),
    ):
        box_obj(f"SYDT_PodiumGl_{tag}", loc, dims, M["pa_glass"], bevel=0.006, parent=tg)
        lit_d = (dims[0] * 0.84, dims[1] + 0.01, 0.12) if tag in ("F", "B") else (dims[0] + 0.01, dims[1] * 0.84, 0.12)
        box_obj(f"SYDT_PodiumLit_{tag}", (loc[0], loc[1], 0.34), lit_d, M["podium_glass"], bevel=0.004, parent=tg)
        for fz in (0.48, 0.64):
            fin_d = (1.02, 0.06, 0.026) if tag in ("F", "B") else (0.06, 1.02, 0.026)
            box_obj(f"SYDT_PodiumFin_{tag}_{fz:.2f}", (loc[0], loc[1], fz), fin_d, M["syd_tower_gold"], bevel=0.004, parent=tg)

    # Circular concrete-and-steel anchor collar atop the podium
    cyl_obj("SYDT_AnchorDrum", (0.0, 0.0, 1.02), 0.48, 0.16, M["syd_tower_concrete"], vertices=24, radius2=0.44, bevel=0.012, parent=tg)
    cyl_obj("SYDT_AnchorRing", (0.0, 0.0, 1.11), 0.46, 0.045, M["syd_tower_gold"], vertices=24, parent=tg)

    # 2. Slender Central Shaft + Signature Hyperboloid Cable-Stayed Lattice (z = 1.10 .. 3.44)
    cyl_obj("SYDT_CoreShaft", (0.0, 0.0, 2.28), 0.145, 2.36, M["syd_tower_concrete"], vertices=20, parent=tg)
    # 4 vertical architectural silver-steel spine ribs on the central shaft
    for k in range(4):
        ang = k * (math.pi / 2.0) + math.pi / 4.0
        rx, ry = math.cos(ang) * 0.148, math.sin(ang) * 0.148
        cyl_obj(f"SYDT_ShaftRib_{k}", (rx, ry, 2.28), 0.016, 2.32, M["pa_steel"], vertices=8, parent=tg)

    # Three intermediate steel compression neck rings around the cinched waist
    for idx, (rz, rrad) in enumerate(((1.68, 0.295), (2.28, 0.235), (2.88, 0.295))):
        cyl_obj(f"SYDT_NeckRing_{idx}", (0.0, 0.0, rz), rrad, 0.042, M["pa_steel"], vertices=24, parent=tg)
        cyl_obj(f"SYDT_NeckGold_{idx}", (0.0, 0.0, rz), rrad + 0.008, 0.016, M["syd_tower_gold"], vertices=24, parent=tg)

    # 24 hyperboloid criss-crossing diagonal steel stay cables (12 CW + 12 CCW) — iconic hourglass net!
    r_bot, r_top = 0.42, 0.41
    z_bot, z_top = 1.10, 3.44
    twist = math.radians(108.0)  # Creates exact cinched hyperboloid waist radius r_bot*cos(54°) ≈ 0.247!
    for i in range(12):
        a0 = (i / 12.0) * 2.0 * math.pi
        for sign, sfx in ((1.0, "CW"), (-1.0, "CCW")):
            a1 = a0 + sign * twist
            p0 = (math.cos(a0) * r_bot, math.sin(a0) * r_bot, z_bot)
            p1 = (math.cos(a1) * r_top, math.sin(a1) * r_top, z_top)
            tube_curve(f"SYDT_Cable_{sfx}_{i}", [p0, p1], 0.0125, M["syd_tower_cable"], parent=tg, bevel_res=2)

    # 3. Sleek Golden-Bronze Fluted Circular Observation Turret (z = 3.40 .. 4.24)
    # Lower tapered golden-bronze underbelly cone
    cyl_obj("SYDT_Turret_Bowl", (0.0, 0.0, 3.51), 0.36, 0.22, M["syd_tower_bronze"], vertices=28, radius2=0.58, parent=tg)
    cyl_obj("SYDT_Turret_RimB", (0.0, 0.0, 3.62), 0.60, 0.048, M["syd_tower_gold"], vertices=28, parent=tg)

    # Main 2-tier glazed observation drum (blue-bronze panoramic glass + glowing interior strips)
    cyl_obj("SYDT_Turret_Glass", (0.0, 0.0, 3.80), 0.57, 0.34, M["pa_glass"], vertices=28, radius2=0.55, parent=tg)
    # Glowing interior warm observation lounge ring bands visible between golden vertical ribs
    for gz in (3.73, 3.87):
        cyl_obj(f"SYDT_Turret_Lit_{gz:.2f}", (0.0, 0.0, gz), 0.576, 0.046, M["window_lit_warm"], vertices=28, parent=tg)
    # Mid-turret golden cornice ring separating Restaurant & Observation levels
    cyl_obj("SYDT_Turret_MidRing", (0.0, 0.0, 3.80), 0.605, 0.036, M["syd_tower_gold"], vertices=28, parent=tg)

    # 20 Bold Vertical Golden-Bronze Exterior Fluted Ribs wrapping the circular turret!
    for k in range(20):
        ang = (k / 20.0) * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        rx, ry = ca * 0.585, sa * 0.585
        box_obj(
            f"SYDT_FluteRib_{k}",
            (rx, ry, 3.80),
            (0.036, 0.024, 0.39),
            M["syd_tower_gold"],
            bevel=0.005,
            rotation=(0.0, 0.0, ang),
            parent=tg,
        )

    # Upper Turret Crown, Skywalk Parapet & Vivid Sydney Golden/Cyan LED Halo Rings!
    cyl_obj("SYDT_Turret_RimT",   (0.0, 0.0, 3.98), 0.60, 0.055, M["syd_tower_gold"], vertices=28, parent=tg)
    cyl_obj("SYDT_LED_Gold_Ring", (0.0, 0.0, 4.01), 0.615, 0.026, M["cbd_led_gold"], vertices=28, parent=tg)
    cyl_obj("SYDT_Skywalk_Deck",  (0.0, 0.0, 4.07), 0.49, 0.12, M["syd_tower_bronze"], vertices=24, radius2=0.45, parent=tg)
    cyl_obj("SYDT_LED_Cyan_Ring", (0.0, 0.0, 4.135), 0.465, 0.024, M["cbd_led_cyan"], vertices=24, parent=tg)
    cyl_obj("SYDT_Cap_Tier1",     (0.0, 0.0, 4.20), 0.36, 0.12, M["syd_tower_gold"], vertices=24, radius2=0.22, parent=tg)
    cyl_obj("SYDT_Cap_Tier2",     (0.0, 0.0, 4.28), 0.21, 0.06, M["syd_spire_white"], vertices=20, radius2=0.12, parent=tg)

    # 4. Tall White-and-Gold Needle Spire (z = 4.30 .. 5.46)
    cyl_obj("SYDT_Spire_Base",  (0.0, 0.0, 4.52), 0.095, 0.44, M["syd_spire_white"], vertices=16, radius2=0.064, parent=tg)
    cyl_obj("SYDT_Spire_Band1", (0.0, 0.0, 4.58), 0.088, 0.055, M["syd_tower_gold"], vertices=16, parent=tg)
    cyl_obj("SYDT_Spire_Mid",   (0.0, 0.0, 4.92), 0.060, 0.42, M["syd_spire_white"], vertices=14, radius2=0.032, parent=tg)
    cyl_obj("SYDT_Spire_Band2", (0.0, 0.0, 4.96), 0.058, 0.052, M["syd_train_orange"], vertices=14, parent=tg)
    cyl_obj("SYDT_Spire_Tip",   (0.0, 0.0, 5.26), 0.030, 0.34, M["syd_spire_white"], vertices=12, radius2=0.008, parent=tg)
    # 3 crisp circular broadcast rings on the needle spire
    for idx, (sz, srad) in enumerate(((4.44, 0.145), (4.74, 0.115), (5.08, 0.075))):
        cyl_obj(f"SYDT_SpireDish_{idx}", (0.0, 0.0, sz), srad, 0.022, M["syd_tower_gold"], vertices=18, parent=tg)
    sphere_obj("SYDT_Spire_Beacon", (0.0, 0.0, 5.45), 0.036, M["cbd_led_gold"], subdivisions=2, parent=tg)

    return tg


# ---------------------------------------------------------------------------
# Landmark #2: Sydney Opera House (悉尼歌剧院 — Sculpted Ceramic Curved Sails)
# ---------------------------------------------------------------------------
def build_opera_sail(
    name,
    location,
    yaw_deg,
    width,
    depth,
    height,
    lean_fwd,
    M,
    parent,
    with_glass_mouth=True,
    flip_mouth=False,
):
    """Build a true 3D billowing pointed-arch ceramic Sydney Opera House shell vault + dark bronze glass mouth."""
    sg = make_empty(name, location=location, parent=parent)
    sg.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    dir_y = 1.0 if flip_mouth else -1.0  # Default mouth faces -Y (towards hero camera!)

    # Loft an iconic Gothic-spherical pointed vault from base (v=0) to pointed apex ridge (v=1)
    # u in [-1, 1] spans across the arch width; w in [0, 1] spans from rear anchor (w=0) to front billowing lip (w=1)
    n_u = 16  # Arch curve resolution
    n_w = 10  # Front-to-back shell loft resolution
    thick = 0.042

    def shell_pt(u, w, outer=True):
        # Cross-section arch: broader Gothic-spherical Utzon Opera House vault profile!
        au = abs(u)
        # Broad sweeping yacht-sail footprint that billows generously out toward the front lip
        half_w_local = (width * 0.5) * (0.42 + 0.58 * (w ** 0.62))
        # Graceful soaring crest curve rising smoothly from rear anchor (w=0) to pointed prow (w=1)
        peak_h = height * (0.14 + 0.86 * (math.sin(w * math.pi * 0.5) ** 0.72))
        # Pointed spherical arch height across u in [-1, 1]
        arch_z = peak_h * ((1.0 - au ** 1.55) ** 0.72)
        # Outward spherical billow on flanks
        x = u * half_w_local * (1.0 + 0.14 * math.sin((1.0 - au) * math.pi))
        # Dramatic forward-sweeping crescent lean along the ridge so each sail cuts an unmistakable Opera House arc!
        ridge_bulge = lean_fwd * (1.0 - au ** 1.45) * (w ** 1.15)
        y = dir_y * (-depth * 0.48 + w * depth + ridge_bulge)
        z = arch_z
        if not outer:
            z = max(0.0, z - thick * (0.65 + 0.35 * (1.0 - au)))
            x *= 0.92
            y -= dir_y * thick * 0.35 * w
        return (x, y, z)

    bm = bmesh.new()
    out_grid = []
    in_grid = []
    for iw in range(n_w + 1):
        w = iw / n_w
        row_o = []
        row_i = []
        for iu in range(n_u + 1):
            u = -1.0 + 2.0 * (iu / n_u)
            row_o.append(bm.verts.new(shell_pt(u, w, outer=True)))
            row_i.append(bm.verts.new(shell_pt(u, w, outer=False)))
        out_grid.append(row_o)
        in_grid.append(row_i)

    # Outer glossy ceramic faces & inner soffit faces
    for iw in range(n_w):
        for iu in range(n_u):
            # Outer face
            v00, v10 = out_grid[iw][iu], out_grid[iw][iu + 1]
            v11, v01 = out_grid[iw + 1][iu + 1], out_grid[iw + 1][iu]
            bm.faces.new([v00, v10, v11, v01])
            # Inner face (reversed winding)
            i00, i10 = in_grid[iw][iu], in_grid[iw][iu + 1]
            i11, i01 = in_grid[iw + 1][iu + 1], in_grid[iw + 1][iu]
            bm.faces.new([i00, i01, i11, i10])

    # Cap front lip (iw = n_w) & rear edge (iw = 0) & side base edges (iu = 0, iu = n_u)
    for iu in range(n_u):
        bm.faces.new([out_grid[n_w][iu], out_grid[n_w][iu + 1], in_grid[n_w][iu + 1], in_grid[n_w][iu]])
        bm.faces.new([out_grid[0][iu + 1], out_grid[0][iu], in_grid[0][iu], in_grid[0][iu + 1]])
    for iw in range(n_w):
        bm.faces.new([out_grid[iw][0], out_grid[iw + 1][0], in_grid[iw + 1][0], in_grid[iw][0]])
        bm.faces.new([out_grid[iw + 1][n_u], out_grid[iw][n_u], in_grid[iw][n_u], in_grid[iw + 1][n_u]])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object(f"{name}_Shell", bm, M["syd_sail_white"], parent=sg, smooth=True)

    # Crisp sculptural ceramic spine ridge rib accentuating the soaring sail edge!
    ridge_pts = [shell_pt(0.0, iw / n_w, outer=True) for iw in range(n_w + 1)]
    tube_curve(f"{name}_RidgeRib", ridge_pts, 0.016, M["syd_sail_cream"], parent=sg, bevel_res=3)

    # Iconic recessed dark-bronze glazed curved glass mouth & radiating fan mullions!
    if with_glass_mouth:
        bm_g = bmesh.new()
        w_glass = 0.94
        center_v = bm_g.verts.new((0.0, dir_y * (-depth * 0.48 + w_glass * depth - 0.01), 0.02))
        rim_verts = []
        for iu in range(n_u + 1):
            u = -1.0 + 2.0 * (iu / n_u)
            px, py, pz = shell_pt(u, w_glass, outer=False)
            rim_verts.append(bm_g.verts.new((px * 0.97, py, max(0.02, pz * 0.96))))
        for iu in range(n_u):
            bm_g.faces.new([center_v, rim_verts[iu], rim_verts[iu + 1]])
        bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
        create_mesh_object(f"{name}_GlassMouth", bm_g, M["bamboo_glass"], parent=sg, smooth=True)

        # Warm glowing interior auditorium band peeking from the lower glass mouth!
        glow_y = dir_y * (-depth * 0.45 + w_glass * depth + 0.005)
        box_obj(f"{name}_HallGlow", (0.0, glow_y, height * 0.14), (width * 0.56, 0.028, height * 0.16), M["window_lit_warm"], bevel=0.004, parent=sg)

        # Radiating bronze-steel mullion fan ribs inside the glass mouth!
        base_fan = (0.0, glow_y, 0.03)
        for fi in (-0.62, -0.32, 0.0, 0.32, 0.62):
            px, py, pz = shell_pt(fi, w_glass, outer=False)
            tube_curve(
                f"{name}_Mullion_{fi:+.2f}",
                [base_fan, (px * 0.94, py + dir_y * 0.012, max(0.05, pz * 0.93))],
                0.0085,
                M["syd_bronze_mullion"],
                parent=sg,
                bevel_res=2,
            )

    return sg


def build_sydney_opera_house(root, M):
    # Centered at (0.18, 1.42, 0.0), total footprint 2.16 x 1.80 -> x in [-0.90, +1.26], y in [0.52, 2.32] <= 2.45!
    og = make_empty("Landmark_Sydney_Opera_House", location=(0.18, 1.42, 0.0), parent=root)

    # 1. Shimmering Turquoise Sydney Harbour Water Basin & Quay Edge!
    box_obj("SOH_Quay_Outer",   (0.0, 0.0, 0.045), (2.14, 1.80, 0.09), M["syd_sandstone_trim"], bevel=0.018, parent=og)
    box_obj("SOH_HarbourWater", (0.04, -0.04, 0.088), (2.00, 1.66, 0.028), M["syd_harbour_water"], bevel=0.006, parent=og)
    # Subtle harbourside Vivid LED water-edge reflection strip
    box_obj("SOH_WaterLED_F", (0.04, -0.85, 0.105), (1.86, 0.024, 0.018), M["bamboo_crown"], bevel=0.004, parent=og)
    box_obj("SOH_WaterLED_R", (1.03, -0.04, 0.105), (0.024, 1.52, 0.018), M["cbd_led_cyan"], bevel=0.004, parent=og)

    # 2. Monumental Stepped Pink-Buff Sydney Sandstone Bennelong Point Podium (z = 0.09 .. 0.54)
    box_obj("SOH_Podium_Base", (-0.04, 0.04, 0.23), (1.78, 1.42, 0.28), M["syd_podium_pink"], bevel=0.018, parent=og)
    box_obj("SOH_Podium_Deck", (-0.04, 0.05, 0.45), (1.72, 1.36, 0.16), M["syd_sandstone_trim"], bevel=0.016, parent=og)
    # Grand ceremonial monumental sandstone entrance steps descending along front-left (-Y)!
    for si in range(5):
        sz = 0.12 + si * 0.072
        sy = -0.76 + si * 0.052
        box_obj(f"SOH_GrandStep_{si}", (-0.22, sy, sz), (1.18, 0.09, 0.068), M["syd_sandstone_trim"], bevel=0.008, parent=og)
    # Harbourside warm glowing foyer bays beneath the podium overhangs (front-right & right seawall & back!)
    for bx in (0.44, 0.68):
        box_obj(f"SOH_FoyerBayF_{bx:.2f}", (bx, -0.675, 0.26), (0.18, 0.03, 0.19), M["window_lit_soft"], bevel=0.005, parent=og)
    for by in (-0.36, -0.04, 0.28, 0.54):
        box_obj(f"SOH_FoyerBayR_{by:.2f}", (0.855, by, 0.26), (0.03, 0.20, 0.19), M["podium_glass"], bevel=0.005, parent=og)
        box_obj(f"SOH_FoyerBayL_{by:.2f}", (-0.935, by, 0.26), (0.03, 0.20, 0.19), M["window_lit_soft"], bevel=0.005, parent=og)
    for bx in (-0.54, -0.18, 0.18, 0.54):
        box_obj(f"SOH_FoyerBayB_{bx:.2f}", (bx, 0.755, 0.26), (0.24, 0.03, 0.19), M["window_lit_soft"], bevel=0.005, parent=og)

    # 3. Three Iconic Multi-Cluster Billowing White Ceramic Sail Groups!
    # Oriented at yaw = -26° so ALL nested billowing sails fan dramatically left-to-right across the hero camera,
    # showcasing BOTH the unmistakable sweeping crescent profiles AND dark-bronze fan-mullioned glass mouths!
    z_deck = 0.51
    # CLUSTER A — Concert Hall (tallest, 4 nested soaring sails + rear counter-sail) along Left/Back of podium
    build_opera_sail("SOH_Concert_1_Front", (-0.48, -0.26, z_deck), -26.0, 0.66, 0.48, 1.18, 0.26, M, og, with_glass_mouth=True)
    build_opera_sail("SOH_Concert_2_Mid",   (-0.34, -0.02, z_deck), -26.0, 0.80, 0.56, 1.72, 0.34, M, og, with_glass_mouth=True)
    build_opera_sail("SOH_Concert_3_Main",  (-0.18,  0.22, z_deck), -26.0, 0.92, 0.64, 2.26, 0.40, M, og, with_glass_mouth=True)
    build_opera_sail("SOH_Concert_4_Rear",  (-0.08,  0.34, z_deck), -26.0, 0.80, 0.48, 1.56, 0.28, M, og, with_glass_mouth=True, flip_mouth=True)

    # CLUSTER B — Joan Sutherland Theatre (secondary dramatic billowing sail wing) along Front-Right of podium
    build_opera_sail("SOH_Theatre_1_Front", ( 0.24, -0.34, z_deck), -26.0, 0.56, 0.44, 0.98, 0.22, M, og, with_glass_mouth=True)
    build_opera_sail("SOH_Theatre_2_Main",  ( 0.38, -0.10, z_deck), -26.0, 0.74, 0.54, 1.68, 0.32, M, og, with_glass_mouth=True)
    build_opera_sail("SOH_Theatre_3_Rear",  ( 0.50,  0.10, z_deck), -26.0, 0.64, 0.44, 1.24, 0.24, M, og, with_glass_mouth=True, flip_mouth=True)

    # CLUSTER C — Bennelong Restaurant Mini-Shells (charming foreground pair flanking the grand steps!)
    build_opera_sail("SOH_Bennelong_1",     (-0.14, -0.46, z_deck), -22.0, 0.42, 0.32, 0.68, 0.14, M, og, with_glass_mouth=True)
    build_opera_sail("SOH_Bennelong_2",     (-0.06, -0.38, z_deck), -22.0, 0.36, 0.28, 0.54, 0.12, M, og, with_glass_mouth=False, flip_mouth=True)

    # Subtle Vivid Sydney magenta accent uplight bar nestled between the two main podium plazas
    box_obj("SOH_Vivid_Strip", (0.14, -0.52, z_deck + 0.02), (0.34, 0.032, 0.028), M["cbd_led_magenta"], bevel=0.005, parent=og)

    return og


# ---------------------------------------------------------------------------
# Hero Street Building: The Rocks Heritage Sandstone Corner Harbour Café
# ---------------------------------------------------------------------------
def build_rocks_sandstone_cafe(root, M):
    # Centered at (-0.28, -0.34, 0.0), W = 2.02, D = 1.02 -> x in [-1.29, +0.73], y in [-0.85, +0.17]
    # Awning, lanterns & outdoor flat-white tables strictly y_world >= -1.08 (curb at y = -1.18)!
    cg = make_empty("Hero_Rocks_Harbour_Cafe", location=(-0.28, -0.34, 0.0), parent=root)
    W, D = 2.02, 1.02
    H_g, H_u = 0.78, 0.88

    # 1. Warm Golden Sydney Sandstone Main Heritage Body
    box_obj("SYD_Base_Plinth", (0.0, 0.0, 0.07), (W + 0.06, D + 0.06, 0.14), M["syd_sandstone_dark"], bevel=0.016, parent=cg)
    box_obj("SYD_Ground_Body", (0.0, 0.04, H_g / 2.0), (W, D - 0.08, H_g), M["syd_sandstone"], bevel=0.020, parent=cg)
    box_obj("SYD_Mid_Cornice", (0.0, 0.0, H_g + 0.025), (W + 0.10, D + 0.08, 0.075), M["syd_sandstone_trim"], bevel=0.015, parent=cg)

    z_u = H_g + H_u / 2.0
    box_obj("SYD_Upper_Body",  (0.0, 0.0, z_u), (W, D, H_u), M["syd_sandstone"], bevel=0.020, parent=cg)
    box_obj("SYD_Top_Cornice", (0.0, 0.0, H_g + H_u + 0.03), (W + 0.12, D + 0.10, 0.085), M["syd_sandstone_trim"], bevel=0.016, parent=cg)

    # Rusticated Sandstone Corner Quoins up all 4 heritage corners!
    for qi in range(8):
        qz = 0.22 + qi * 0.185
        long_x = (qi % 2 == 0)
        qx = 0.16 if long_x else 0.10
        qy = 0.10 if long_x else 0.16
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                px = sx * (W * 0.5 - qx * 0.5 + 0.016)
                py = sy * (D * 0.5 - qy * 0.5 + 0.016)
                box_obj(f"SYD_Quoin_{qi}_{sx:.0f}_{sy:.0f}", (px, py, qz), (qx, qy, 0.115), M["syd_sandstone_trim"], bevel=0.008, parent=cg)

    # 2. Ground Floor Sunlit Harbour Café Shopfront & Deep Harbour-Blue Corrugated Verandah Awning
    box_obj("SYD_Cafe_WinL", (-0.54, -D / 2.0 + 0.04, 0.42), (0.62, 0.042, 0.50), M["podium_glass"], bevel=0.008, parent=cg)
    box_obj("SYD_Cafe_WinR", ( 0.54, -D / 2.0 + 0.04, 0.42), (0.62, 0.042, 0.50), M["shop_interior"], bevel=0.008, parent=cg)
    for wx in (-0.54, 0.54):
        box_obj(f"SYD_Cafe_Frame_{wx:.2f}", (wx, -D / 2.0 + 0.032, 0.42), (0.66, 0.030, 0.54), M["syd_harbour_blue"], bevel=0.006, parent=cg)
        box_obj(f"SYD_Cafe_Glass_{wx:.2f}", (wx, -D / 2.0 + 0.022, 0.42), (0.58, 0.020, 0.46), M["podium_glass"] if wx < 0 else M["shop_interior"], bevel=0.004, parent=cg)
        box_obj(f"SYD_Cafe_MullV_{wx:.2f}", (wx, -D / 2.0 + 0.014, 0.42), (0.024, 0.016, 0.46), M["syd_harbour_blue"], bevel=0.003, parent=cg)
    # Recessed heritage timber & glass double door
    box_obj("SYD_Cafe_DoorFrame", (0.0, -D / 2.0 + 0.032, 0.37), (0.34, 0.04, 0.62), M["syd_harbour_blue"], bevel=0.008, parent=cg)
    box_obj("SYD_Cafe_DoorGlass", (0.0, -D / 2.0 + 0.018, 0.42), (0.24, 0.02, 0.42), M["shop_interior"], bevel=0.004, parent=cg)

    # Deep Harbour-Blue Corrugated Verandah Awning (outer edge y_local = -0.73 -> y_world = -1.07 >= -1.12!)
    for si in range(9):
        sx = -0.84 + si * 0.21
        amat = M["syd_harbour_blue"] if si % 2 == 0 else M["syd_sandstone_trim"]
        box_obj(f"SYD_AwningRib_{si}", (sx, -D / 2.0 - 0.11, H_g - 0.09), (0.205, 0.25, 0.040), amat, bevel=0.008, rotation=(math.radians(20), 0, 0), parent=cg)
    # Slender heritage cast-iron verandah posts at outer corners of awning (y_local = -0.71 -> y_world = -1.05)
    for px in (-0.90, -0.30, 0.30, 0.90):
        cyl_obj(f"SYD_VerPost_{px:.2f}", (px, -D / 2.0 - 0.20, 0.32), 0.016, 0.64, M["syd_harbour_blue"], vertices=10, parent=cg)

    # Outdoor Flat-White Coffee Tables & Croissants (strictly clear of Ped_2 at (0.56, -1.06) & curb y = -1.18!)
    for idx, tx in enumerate((-0.60, 0.06)):
        ty = -D / 2.0 - 0.13  # y_local = -0.64 -> y_world = -0.98
        cyl_obj(f"SYD_TableTop_{idx}", (tx, ty, 0.195), 0.105, 0.022, M["syd_sandstone_trim"], vertices=16, parent=cg)
        cyl_obj(f"SYD_TableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["metal_dark"], vertices=10, parent=cg)
        # Aussie Flat-White coffee cup + golden butter croissant
        cyl_obj(f"SYD_FlatWhite_{idx}", (tx - 0.032, ty - 0.01, 0.228), 0.022, 0.044, M["syd_coffee_cup"], vertices=12, parent=cg)
        sphere_obj(f"SYD_Croissant_{idx}", (tx + 0.036, ty + 0.01, 0.224), (0.038, 0.024, 0.020), M["syd_croissant"], subdivisions=2, parent=cg)
        for dx, smat in ((-0.132, M["syd_harbour_blue"]), (0.132, M["syd_train_orange"])):
            cyl_obj(f"SYD_Chair_{idx}_{dx:.2f}", (tx + dx, ty, 0.10), 0.038, 0.11, smat, vertices=12, parent=cg)

    # 3. Upper Heritage Sandstone Windows with Deep Harbour-Blue Shutters & Side Facade (Road B)
    for bi, bx in enumerate((-0.64, 0.0, 0.64)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"SYD_UWin_Frame_{bi}", (bx, -D / 2.0 - 0.006, z_u + 0.04), (0.34, 0.036, 0.50), M["syd_harbour_blue"], bevel=0.008, parent=cg)
        box_obj(f"SYD_UWin_Glass_{bi}", (bx, -D / 2.0 - 0.016, z_u + 0.04), (0.26, 0.022, 0.42), wmat, bevel=0.004, parent=cg)
        box_obj(f"SYD_UWin_Lintel_{bi}", (bx, -D / 2.0 - 0.020, z_u + 0.31), (0.42, 0.06, 0.055), M["syd_sandstone_trim"], bevel=0.008, parent=cg)
        box_obj(f"SYD_UWin_Sill_{bi}",   (bx, -D / 2.0 - 0.020, z_u - 0.22), (0.40, 0.06, 0.045), M["syd_sandstone_trim"], bevel=0.008, parent=cg)
        # Heritage timber cross-mullion
        box_obj(f"SYD_UWin_MV_{bi}", (bx, -D / 2.0 - 0.024, z_u + 0.04), (0.018, 0.014, 0.42), M["syd_sandstone_trim"], bevel=0.002, parent=cg)
        box_obj(f"SYD_UWin_MH_{bi}", (bx, -D / 2.0 - 0.024, z_u + 0.06), (0.26, 0.014, 0.018), M["syd_sandstone_trim"], bevel=0.002, parent=cg)

    # Right Side Elevation (facing Road B): Harbour-blue framed cafe windows
    box_obj("SYD_SideWinU_Fr", (W / 2.0 + 0.006, 0.02, z_u + 0.04), (0.036, 0.42, 0.48), M["syd_harbour_blue"], bevel=0.008, parent=cg)
    box_obj("SYD_SideWinU_Gl", (W / 2.0 + 0.016, 0.02, z_u + 0.04), (0.022, 0.34, 0.40), M["window_lit_warm"], bevel=0.004, parent=cg)
    box_obj("SYD_SideWinG_Gl", (W / 2.0 + 0.008, 0.04, 0.42), (0.032, 0.44, 0.46), M["podium_glass"], bevel=0.008, parent=cg)

    # 4. Heritage The Rocks Pitched Slate Roof, Sandstone Parapet Pediment & Chimneys
    z_r = H_g + H_u + 0.07
    box_obj("SYD_Parapet_F", (0.0, -D / 2.0 + 0.05, z_r + 0.11), (W + 0.02, 0.10, 0.22), M["syd_sandstone"], bevel=0.014, parent=cg)
    box_obj("SYD_Pediment_M", (0.0, -D / 2.0 + 0.05, z_r + 0.27), (0.94, 0.12, 0.12), M["syd_sandstone_trim"], bevel=0.014, parent=cg)
    box_obj("SYD_Pediment_T", (0.0, -D / 2.0 + 0.05, z_r + 0.36), (0.48, 0.13, 0.09), M["syd_harbour_blue"], bevel=0.012, parent=cg)
    # Pitched dark slate roof slopes behind the sandstone parapet
    box_obj("SYD_Roof_SlopeF", (0.0, -0.18, z_r + 0.16), (W - 0.10, 0.56, 0.065), M["syd_slate_roof"], bevel=0.012, rotation=(math.radians(24), 0, 0), parent=cg)
    box_obj("SYD_Roof_SlopeB", (0.0,  0.18, z_r + 0.16), (W - 0.10, 0.56, 0.065), M["syd_slate_roof"], bevel=0.012, rotation=(math.radians(-24), 0, 0), parent=cg)
    box_obj("SYD_Roof_Ridge",  (0.0,  0.00, z_r + 0.28), (W - 0.06, 0.10, 0.065), M["syd_sandstone_trim"], bevel=0.012, parent=cg)
    # Twin heritage sandstone rooftop chimneys
    for cx in (-0.68, 0.68):
        box_obj(f"SYD_Chimney_{cx:.2f}",    (cx, 0.14, z_r + 0.28), (0.20, 0.20, 0.36), M["syd_sandstone_dark"], bevel=0.014, parent=cg)
        box_obj(f"SYD_ChimneyCap_{cx:.2f}", (cx, 0.14, z_r + 0.47), (0.25, 0.25, 0.05), M["syd_sandstone_trim"], bevel=0.010, parent=cg)

    # 5. Crisp CoreText Signboards (ALL via sign_box — razor-sharp, non-mirrored!)
    sign_box("Sign_SYD_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.05), (1.16, 0.07, 0.32), M["syd_main_sign"], M["syd_tower_gold"], face_axis="y", parent=cg)
    sign_box("Sign_SYD_Proj", (-W / 2.0 - 0.34, -D / 2.0 + 0.08, H_g + 0.48), (0.62, 0.072, 0.24), M["syd_proj_sign"], M["metal_dark"], face_axis="y", parent=cg)
    for bz in (H_g + 0.40, H_g + 0.56):
        box_obj(f"Sign_SYD_Brk_{bz:.2f}", (-W / 2.0 - 0.04, -D / 2.0 + 0.08, bz), (0.12, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=cg)
    sign_box("Sign_SYD_Side", (W / 2.0 + 0.045, 0.08, H_g + 0.05), (0.07, 0.64, 0.25), M["syd_side_sign"], M["syd_sandstone_trim"], face_axis="x", parent=cg)

    # 6. Complete 360° Back Elevation (Windows, Heritage Door, AC Units & THE ROCKS Lane Plaque!)
    for bx in (-0.62, 0.0, 0.62):
        box_obj(f"SYD_BackWin_{bx:.2f}",  (bx, D / 2.0 + 0.012, z_u + 0.04), (0.28, 0.036, 0.38), M["window_lit_soft"], bevel=0.008, parent=cg)
        box_obj(f"SYD_BackSill_{bx:.2f}", (bx, D / 2.0 + 0.030, z_u - 0.16), (0.34, 0.055, 0.038), M["syd_sandstone_trim"], bevel=0.006, parent=cg)
    box_obj("SYD_Back_Door",     (0.0, D / 2.0 + 0.020, 0.34), (0.34, 0.04, 0.62), M["syd_harbour_blue"], bevel=0.008, parent=cg)
    box_obj("SYD_Back_DoorTrim", (0.0, D / 2.0 + 0.014, 0.35), (0.40, 0.03, 0.66), M["syd_sandstone_trim"], bevel=0.006, parent=cg)
    sign_box("Sign_SYD_Back", (0.26, D / 2.0 + 0.06, 0.82), (0.68, 0.065, 0.24), M["syd_back_sign"], M["syd_sandstone_trim"], face_axis="y", parent=cg)
    for idx, ax in enumerate((-0.68, 0.68)):
        box_obj(f"SYD_Back_AC_{idx}", (ax, D / 2.0 + 0.10, 0.42), (0.26, 0.16, 0.20), M["ac_white"], bevel=0.015, parent=cg)
        cyl_obj(f"SYD_Back_ACFan_{idx}", (ax, D / 2.0 + 0.18, 0.42), 0.062, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=cg)

    # 7. Four Swaying Warm Harbourside Brass Lanterns (Anim_Lantern_0..3, strictly y_world >= -1.04!)
    for i, lx in enumerate((-0.78, -0.26, 0.26, 0.78)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.12), parent=cg)
        cyl_obj(f"Lantern_Cord_{i}", (0.0, 0.0, -0.02), 0.008, 0.07, M["metal_dark"], vertices=8, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.095), (0.060, 0.060, 0.078), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}", (0.0, 0.0, -0.032), 0.038, 0.020, M["syd_tower_gold"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}", (0.0, 0.0, -0.160), 0.032, 0.018, M["syd_tower_gold"], vertices=8, parent=lg)

    return cg


# ---------------------------------------------------------------------------
# Sydney Street Features: Right Harbour-Blue Shelter, 'T' Totem & Jacaranda Trees
# ---------------------------------------------------------------------------
def build_sydney_street_features(root, M):
    fg = make_empty("Sydney_Street_Features", parent=root)

    # 1. Modern Harbour-Blue Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° facing Road B
    shg = make_empty("SYD_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["planter_stone"], bevel=0.010, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["syd_harbour_blue"], vertices=12, parent=shg)
    box_obj("Shelter_Canopy",    (0.0, -0.01, 0.89), (1.42, 0.60, 0.055), M["pa_steel"], bevel=0.016, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_BlueBand",  (0.0,  0.26, 0.88), (1.42, 0.06, 0.072), M["syd_harbour_blue"], bevel=0.010, parent=shg)
    box_obj("Shelter_OrangePin", (0.0,  0.295, 0.88), (0.48, 0.016, 0.028), M["syd_train_orange"], bevel=0.004, parent=shg)
    box_obj("Shelter_BackFrame", (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["syd_harbour_blue"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.036), M["syd_sandstone_dark"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metal_dark"], bevel=0.005, parent=shg)

    # 2. Sydney Trains Orange-and-White 'T' Totem at (-2.05, -0.94)
    mg = make_empty("SYD_Trains_Totem", location=(-2.05, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.085, 0.10, M["metal_dark"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.54), 0.034, 0.98, M["pa_steel"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.08), (0.36, 0.08, 0.36), M["metro_logo"], M["syd_train_orange"], face_axis="y", parent=mg)

    # 3. Cold-Drink & Beach Refreshment Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["syd_sandstone_trim"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["syd_harbour_blue"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Blooming Purple Jacaranda Trees (蓝花楹) — unmistakable lavender-violet spring canopies!
    jacaranda_mats = [M["jacaranda_mid"], M["jacaranda_light"], M["jacaranda_deep"]]
    build_tree_generic("Tree_Jacaranda_Boulevard",  (-2.55, -3.35, 0.0), 0.96, M["tree_bark"], jacaranda_mats, M, fg, bloom_mat=M["jacaranda_bloom"], seed=6121, style="round")
    build_tree_generic("Tree_Jacaranda_BackPlaza",  (-3.36, -0.15, 0.0), 0.94, M["tree_bark"], jacaranda_mats, M, fg, bloom_mat=M["jacaranda_bloom"], seed=6122, style="round")
    build_tree_generic("Tree_Jacaranda_RightFront", ( 3.44, -3.32, 0.0), 0.80, M["tree_bark"], jacaranda_mats, M, fg, bloom_mat=M["jacaranda_bloom"], seed=6123, style="round")

    return fg


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_sydney_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_sydney_textures()
    M = create_sydney_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=612, bush_accent_mat=M["jacaranda_mid"])
    build_sydney_tower(root, M)
    build_sydney_opera_house(root, M)
    build_rocks_sandstone_cafe(root, M)
    build_elevated_metro(
        root,
        M,
        stripe_mat=M["syd_train_orange"],
        portal_accent_mat=M["syd_harbour_blue"],
        flower_mats=[M["jacaranda_mid"], M["jacaranda_light"], M["jacaranda_deep"]],
        seed=613,
    )
    build_sydney_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["syd_harbour_blue"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    # Signature Sydney Vehicles:
    #   - Vibrant Yellow Sydney Cab (悉尼黄色出租车)
    #   - Teal-and-White Bondi Beach Shuttle Van + rooftop surfboard!
    build_city_car("Anim_Car_Taxi",   (-1.95, -2.35, -0.04),   0.0, M["syd_taxi_yellow"], M["syd_taxi_accent"], M, root, style="taxi")
    van = build_city_car("Anim_Car_KeiVan", ( 2.48,  1.25, -0.04),  90.0, M["syd_bondi_teal"], M["car_white"], M, root, style="van")
    # Charming sunny-yellow Bondi surfboard strapped neatly on the shuttle van roof!
    sphere_obj("Bondi_Surfboard", (-0.02, 0.0, 0.448), (0.31, 0.088, 0.018), M["syd_surfboard"], subdivisions=2, parent=van)
    box_obj("Bondi_SurfStripe", (-0.02, 0.0, 0.456), (0.50, 0.024, 0.012), M["syd_train_orange"], bevel=0.003, parent=van)

    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    build_standard_clouds(root, M, loc1=(-4.22, 2.08, 5.95), loc2=(1.62, 2.50, 4.48))

    setup_studio_and_export(
        root,
        city_slug="sydney",
        opts=opts,
        sky_top="#5faae8",
        sky_mid="#bfe2fa",
        sky_bot="#f7f1e3",
        ortho_scale=13.5,
        target_z=1.78,
    )


if __name__ == "__main__":
    build_sydney_diorama()
