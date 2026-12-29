"""Rio de Janeiro (里约热内卢) High-Craft Isometric City Diorama Generator (Blender 5.x).

Landmarks & Street DNA:
  - Back-Left:  Christ the Redeemer atop Corcovado (基督救世主雕像 — z = 0..5.38) — sculpted lush green tropical
                granite Corcovado peak with stone observation deck & stepped Art Deco granite pedestal crowned by
                the unmistakable pale soapstone outstretched-arms Christ the Redeemer statue rotated to face the
                hero isometric camera, washed by warm golden night floodlights (`Mat_CBD_LED_Gold`)
  - Back-Right: Sugarloaf Mountain & Bondinho Cable Car (面包山与缆车 — z = 0..3.48, y_max <= 2.42) — iconic
                smooth rounded Rio granite monolith dome rising from lush emerald jungle base & turquoise
                Guanabara Bay water strip with Copacabana mosaic promenade curb, paired with Morro da Urca shoulder
                peak and a miniature glass Bondinho cable car (`Mat_PA_Glass` + `Mat_Window_Lit_Warm`) suspended on
                taut steel cables
  - Front-Ctr:  Lapa / Santa Teresa Colorful Brazilian Colonial Corner Café (`CAFÉ RIO` / `IPANEMA` / `AÇAÍ` /
                `LAPA` / `RIO` signs) — cheerful pastel canary-yellow & ocean-teal colonial townhouse with white
                arched stucco trim, colorful Selarón-inspired tiled entrance step, vibrant green-yellow striped
                awning (`y >= -1.12`), outdoor café chairs & açaí bowls, 360° back courtyard detail, and 4 festive
                warm lanterns (`Anim_Lantern_0..3`)
  - Elevated:   MetroRio sleek white elevated train with bold orange & royal-blue stripes + tropical Bougainvillea
                & Golden Ipê viaduct planters
  - Street:     Bright blue-orange 'M' MetroRio totem, vibrant sun-yellow & ocean-blue bus shelter on RIGHT sidewalk
                (3.44, 1.08), lush Royal Palms (`*_Frond_*`) & Golden Ipê yellow-blooming trees, iconic Yellow-with-
                Blue-Stripe Rio Taxi (`Anim_Car_Taxi`), and festive emerald-and-yellow Samba beach shuttle van
                (`Anim_Car_KeiVan`)

Outputs:
  models/rio.blend, models/rio.glb, models/rio_preview.png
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
# Procedural Textures & Native CoreText Rio Signage
# ---------------------------------------------------------------------------
def generate_rio_textures():
    textures = generate_common_textures(seed=5521, sidewalk_tint=(0.84, 0.83, 0.79))

    # 1. Main Fascia Sign (Mat_Qilou_Sign): CAFÉ RIO
    textures["rio_main_sign"] = make_cjk_sign_image(
        "Tex_RIO_Main_Sign",
        "CAFÉ RIO",
        bg_hex="#0c7a48",
        fg_hex="#ffe24a",
        border_hex="#f7c824",
        width=512,
        height=160,
        vertical=False,
        font_style="serif",
    )
    # 2. Left Projecting Sign (Mat_PA_Sign): AÇAÍ
    textures["rio_acai_sign"] = make_cjk_sign_image(
        "Tex_RIO_Acai_Sign",
        "AÇAÍ",
        bg_hex="#5c1668",
        fg_hex="#fff094",
        border_hex="#f270c4",
        width=384,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 3. Side Street Plaque facing Road B (Mat_Neon_Pink): IPANEMA
    textures["rio_ipanema_sign"] = make_cjk_sign_image(
        "Tex_RIO_Ipanema_Sign",
        "IPANEMA",
        bg_hex="#0e688f",
        fg_hex="#ffffff",
        border_hex="#46e0f5",
        width=448,
        height=160,
        vertical=False,
        font_style="sans",
    )
    # 4. Upper Accent Plaque (Mat_Neon_Cyan): LAPA
    textures["rio_lapa_sign"] = make_cjk_sign_image(
        "Tex_RIO_Lapa_Sign",
        "LAPA",
        bg_hex="#134e6e",
        fg_hex="#ffe568",
        border_hex="#34d6eb",
        width=320,
        height=150,
        vertical=False,
        font_style="sans",
    )
    # 5. Back 360° Courtyard Plaque (Mat_Neon_Purple): RIO
    textures["rio_back_sign"] = make_cjk_sign_image(
        "Tex_RIO_Back_Sign",
        "RIO",
        bg_hex="#0f5e52",
        fg_hex="#ffe466",
        border_hex="#f2b830",
        width=320,
        height=150,
        vertical=False,
        font_style="serif",
    )
    # 6. MetroRio Blue-and-Orange 'M' Emblem Totem (Mat_Metro_Logo)
    textures["metro_logo"] = make_metro_logo_image(
        "Tex_RIO_Metro",
        "M",
        bg_hex="#1155a8",
        fg_hex="#ffffff",
        border_hex="#f26b1d",
    )
    return textures


def create_rio_materials(textures, night_mode=False):
    M = create_base_materials(textures, soil_mid_hex="#c68046", soil_dark_hex="#614d42", night_mode=night_mode)
    em_sign = 2.5 if night_mode else 0.16

    # Refine contract glass for Bondinho glass cable car & shelter skylight
    M["pa_glass"] = make_mat(
        "Mat_PA_Glass",
        hex_col("#246f96"),
        roughness=0.12,
        metallic=0.22,
        specular=0.84,
        coat=0.58,
    )
    M["bamboo_glass"] = make_mat(
        "Mat_Bamboo_Glass",
        hex_col("#2886a6"),
        roughness=0.14,
        metallic=0.18,
        specular=0.80,
        coat=0.50,
    )

    M.update({
        # Corcovado & Sugarloaf Granite, Jungle & Soapstone Christ the Redeemer
        "rio_granite": make_mat("Mat_RIO_Granite", hex_col("#8c8882"), roughness=0.78, specular=0.18),
        "rio_granite_warm": make_mat("Mat_RIO_Granite_Warm", hex_col("#a69c90"), roughness=0.74, specular=0.20),
        "rio_granite_dark": make_mat("Mat_RIO_Granite_Dark", hex_col("#646360"), roughness=0.82, specular=0.15),
        "rio_soapstone": make_mat("Mat_RIO_Soapstone", hex_col("#edeae0"), roughness=0.52, specular=0.26),
        "rio_pedestal": make_mat("Mat_RIO_Pedestal", hex_col("#d4cfc4"), roughness=0.64, specular=0.22),
        "rio_jungle_deep": make_mat("Mat_RIO_Jungle_Deep", hex_col("#1b6e35"), roughness=0.68),
        "rio_jungle_bright": make_mat("Mat_RIO_Jungle_Bright", hex_col("#339c44"), roughness=0.64),
        "guanabara_bay": make_mat("Mat_RIO_Bay_Water", hex_col("#149cb0"), roughness=0.11, metallic=0.10, specular=0.86, coat=0.68),
        "bondinho_orange": make_mat("Mat_RIO_Bondinho_Orange", hex_col("#f0681a"), roughness=0.26, coat=0.45),
        "bondinho_blue": make_mat("Mat_RIO_Bondinho_Blue", hex_col("#1a80bd"), roughness=0.26, coat=0.45),

        # Lapa / Santa Teresa Colonial Corner Café & Selarón Steps Palette
        "rio_canary": make_mat("Mat_RIO_Canary", hex_col("#f5cf47"), roughness=0.54, specular=0.20),
        "rio_ocean_teal": make_mat("Mat_RIO_Ocean_Teal", hex_col("#1c98a3"), roughness=0.54, specular=0.22),
        "rio_stucco_white": make_mat("Mat_RIO_Stucco_White", hex_col("#f8f5ec"), roughness=0.58),
        "rio_roof_terra": make_mat("Mat_RIO_Roof_Terra", hex_col("#c25232"), roughness=0.66),
        "rio_emerald": make_mat("Mat_RIO_Emerald", hex_col("#128748"), roughness=0.42, coat=0.24),
        "rio_cobalt": make_mat("Mat_RIO_Cobalt", hex_col("#1352a6"), roughness=0.34, coat=0.30),
        "rio_vermilion": make_mat("Mat_RIO_Vermilion", hex_col("#db2e2c"), roughness=0.40, coat=0.25),
        "rio_acai_purple": make_mat("Mat_RIO_Acai", hex_col("#5a1869"), roughness=0.38, coat=0.25),
        "rio_brass": make_mat("Mat_RIO_Brass", hex_col("#d9a638"), roughness=0.28, metallic=0.72),

        # Signage (exact WebGL emissive contract names!)
        "rio_main_sign": make_mat("Mat_Qilou_Sign", hex_col("#0c7a48"), roughness=0.24, emission_strength=em_sign, image=textures["rio_main_sign"], image_emission=True),
        "rio_acai_sign": make_mat("Mat_PA_Sign", hex_col("#5c1668"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["rio_acai_sign"], image_emission=True),
        "rio_ipanema_sign": make_mat("Mat_Neon_Pink", hex_col("#0e688f"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["rio_ipanema_sign"], image_emission=True),
        "rio_lapa_sign": make_mat("Mat_Neon_Cyan", hex_col("#134e6e"), roughness=0.22, emission_strength=em_sign * 1.1, image=textures["rio_lapa_sign"], image_emission=True),
        "rio_back_sign": make_mat("Mat_Neon_Purple", hex_col("#0f5e52"), roughness=0.22, emission_strength=em_sign * 1.05, image=textures["rio_back_sign"], image_emission=True),
        "metro_logo": make_mat("Mat_Metro_Logo", hex_col("#1155a8"), roughness=0.20, emission_strength=2.2 if night_mode else 0.16, image=textures["metro_logo"], image_emission=True),

        # Transit & Signature Vehicles
        "metrorio_orange": make_mat("Mat_RIO_Metro_Orange", hex_col("#f0681a"), roughness=0.24, coat=0.45),
        "metrorio_blue": make_mat("Mat_RIO_Metro_Blue", hex_col("#1256a8"), roughness=0.24, coat=0.45),
        "rio_taxi_yellow": make_mat("Mat_RIO_Taxi_Yellow", hex_col("#f7c318"), roughness=0.22, coat=0.58),
        "samba_emerald": make_mat("Mat_RIO_Samba_Emerald", hex_col("#148c4c"), roughness=0.24, coat=0.52),

        # Flora: Royal Palms, Golden Ipê & Tropical Bougainvillea
        "palm_trunk": make_mat("Mat_RIO_Palm_Trunk", hex_col("#a69c8e"), roughness=0.76, specular=0.16),
        "palm_crownshaft": make_mat("Mat_RIO_Palm_Shaft", hex_col("#2d8f3f"), roughness=0.54),
        "palm_frond": make_mat("Mat_RIO_Palm_Frond", hex_col("#247d34"), roughness=0.56),
        "palm_frond_hi": make_mat("Mat_RIO_Palm_Frond_Hi", hex_col("#44a842"), roughness=0.54),
        "ipe_gold": make_mat("Mat_RIO_Ipe_Gold", hex_col("#f7c81e"), roughness=0.46),
        "ipe_bright": make_mat("Mat_RIO_Ipe_Bright", hex_col("#ffe04a"), roughness=0.46),
        "boug_pink": make_mat("Mat_RIO_Boug_Pink", hex_col("#e03888"), roughness=0.46),
    })
    return M


# ---------------------------------------------------------------------------
# Sculpted Tapered Granite Crag / Dome Helper (Corcovado & Sugarloaf!)
# ---------------------------------------------------------------------------
def build_granite_monolith(name, location, radius_x, radius_y, height, mat, parent, u_segs=26, v_segs=14, dome_power=0.68, wobble=0.0, seed=1):
    """Build a smoothly sculpted dome-topped Rio granite monolith (Sugarloaf / Corcovado peak)."""
    rng = random.Random(seed)
    bm = bmesh.new()
    rings = []
    # Vertical rings from base (t=0) to summit (t=1)
    for vi in range(v_segs):
        t = vi / float(v_segs)
        ang_v = t * (math.pi * 0.5)
        # Smooth loaf-like silhouette: slightly bulging lower-mid slope, gracefully rounded top!
        r_fac = (math.cos(ang_v) ** dome_power)
        z = math.sin(ang_v) * height
        ring = []
        for ui in range(u_segs):
            th = (ui / float(u_segs)) * 2.0 * math.pi
            # Subtle organic granite undulation
            w = 1.0 + wobble * math.sin(th * 3.0 + seed) * math.sin(t * math.pi)
            w += wobble * 0.5 * math.cos(th * 5.0 - t * 2.4 + seed)
            x = math.cos(th) * radius_x * r_fac * w
            y = math.sin(th) * radius_y * r_fac * w
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    apex = bm.verts.new((0.0, 0.0, height))
    base_c = bm.verts.new((0.0, 0.0, 0.0))

    # Side quads
    for vi in range(v_segs - 1):
        for ui in range(u_segs):
            u2 = (ui + 1) % u_segs
            bm.faces.new([rings[vi][ui], rings[vi][u2], rings[vi + 1][u2], rings[vi + 1][ui]])
    # Summit cap triangles
    top_r = rings[-1]
    for ui in range(u_segs):
        u2 = (ui + 1) % u_segs
        bm.faces.new([top_r[ui], top_r[u2], apex])
    # Base cap
    bot_r = rings[0]
    for ui in range(u_segs):
        u2 = (ui + 1) % u_segs
        bm.faces.new([bot_r[u2], bot_r[ui], base_c])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_object(name, bm, mat, location=location, parent=parent, smooth=True)


# ---------------------------------------------------------------------------
# Landmark #1: Christ the Redeemer atop Corcovado (基督救世主雕像 — Back-Left, z = 0..5.38)
# ---------------------------------------------------------------------------
def build_christ_the_redeemer(root, M):
    # Centered at (-2.38, 0.96, 0.0), footprint <= 1.90 -> x ∈ [-3.35, -1.42], y ∈ [0.00, 1.92]
    cg = make_empty("Landmark_Christ_Corcovado", location=(-2.38, 0.96, 0.0), parent=root)

    # 1. Sculpted Green Tropical Granite Corcovado Mountain Peak (z = 0.00..2.72)!
    # Main steep granite crag core
    build_granite_monolith("Corcovado_Main_Peak", (0.0, 0.0, 0.0), 0.92, 0.86, 2.74, M["rio_granite"], cg, u_segs=24, v_segs=12, dome_power=0.86, wobble=0.08, seed=11)
    # Flanking granite shoulder crags for rich sculptural mountain silhouette
    build_granite_monolith("Corcovado_Crag_SE", ( 0.42, -0.34, 0.0), 0.50, 0.46, 1.65, M["rio_granite_warm"], cg, u_segs=18, v_segs=9, dome_power=0.82, wobble=0.09, seed=12)
    build_granite_monolith("Corcovado_Crag_NW", (-0.42,  0.32, 0.0), 0.52, 0.48, 1.90, M["rio_granite_dark"], cg, u_segs=18, v_segs=9, dome_power=0.82, wobble=0.09, seed=13)
    build_granite_monolith("Corcovado_Crag_SW", (-0.38, -0.32, 0.0), 0.46, 0.42, 1.48, M["rio_granite"], cg, u_segs=16, v_segs=8, dome_power=0.84, wobble=0.07, seed=14)

    # Cascading Lush Emerald Tijuca Rainforest Foliage draping Corcovado slopes + Golden Ipê accents!
    jungle_clumps = [
        ( 0.56, -0.44, 0.34, 0.34, 0.24, M["rio_jungle_bright"]),
        ( 0.66,  0.02, 0.42, 0.32, 0.26, M["rio_jungle_deep"]),
        ( 0.28, -0.64, 0.32, 0.34, 0.24, M["rio_jungle_deep"]),
        (-0.26, -0.64, 0.36, 0.34, 0.26, M["rio_jungle_bright"]),
        (-0.66, -0.26, 0.46, 0.34, 0.28, M["rio_jungle_deep"]),
        (-0.64,  0.34, 0.56, 0.36, 0.30, M["rio_jungle_bright"]),
        (-0.12,  0.66, 0.50, 0.36, 0.28, M["rio_jungle_deep"]),
        ( 0.48,  0.48, 0.44, 0.34, 0.26, M["rio_jungle_bright"]),
        # Mid-slope rainforest canopy tiers
        ( 0.46, -0.28, 1.06, 0.28, 0.22, M["rio_jungle_bright"]),
        (-0.44, -0.26, 1.12, 0.28, 0.22, M["rio_jungle_deep"]),
        ( 0.04, -0.52, 1.02, 0.30, 0.22, M["rio_jungle_bright"]),
        (-0.46,  0.30, 1.32, 0.30, 0.24, M["rio_jungle_deep"]),
        ( 0.40,  0.34, 1.24, 0.28, 0.22, M["rio_jungle_bright"]),
        ( 0.24, -0.34, 1.68, 0.22, 0.17, M["rio_jungle_deep"]),
        (-0.28,  0.22, 1.78, 0.24, 0.18, M["rio_jungle_bright"]),
        # Tropical Golden Ipê & Pink Bougainvillea accent blooms on the green mountainside!
        ( 0.54, -0.34, 0.62, 0.14, 0.11, M["ipe_gold"]),
        (-0.50, -0.40, 0.68, 0.13, 0.10, M["ipe_bright"]),
        ( 0.20, -0.54, 1.24, 0.12, 0.09, M["boug_pink"]),
        (-0.36,  0.44, 1.56, 0.13, 0.10, M["ipe_gold"]),
    ]
    for ji, (jx, jy, jz, rxy, rz, jmat) in enumerate(jungle_clumps):
        sphere_obj(f"Corcovado_Jungle_{ji}", (jx, jy, jz), (rxy, rxy * 0.94, rz), jmat, subdivisions=2, parent=cg)

    # 2. Summit Observation Terrace & Stepped Art Deco Granite Pedestal (z = 2.66..3.66)!
    # Rotated +45° around Z so local -Y faces DIRECTLY toward Hero Isometric Camera (+14.4, -14.4, +12.2)!
    statue_g = make_empty("Christ_Summit_Ensemble", location=(0.0, 0.0, 2.66), parent=cg)
    statue_g.rotation_euler = (0.0, 0.0, math.radians(45.0))

    # Circular Corcovado Observation Deck & Parapet Wall
    cyl_obj("Corcovado_Deck_Base",  (0.0, 0.0, 0.02), 0.54, 0.16, M["rio_pedestal"], vertices=24, bevel=0.014, parent=statue_g)
    cyl_obj("Corcovado_Deck_Floor", (0.0, 0.0, 0.11), 0.56, 0.04, M["rio_stucco_white"], vertices=24, bevel=0.008, parent=statue_g)
    # Viewing parapet ring
    rail_pts = [(math.cos(k / 24.0 * 2 * math.pi) * 0.52, math.sin(k / 24.0 * 2 * math.pi) * 0.52, 0.21) for k in range(25)]
    tube_curve("Corcovado_Deck_Rail", rail_pts, 0.014, M["rio_stucco_white"], parent=statue_g, bevel_res=2)

    # Iconic Stepped Stone Art Deco Pedestal (z_local = 0.12..1.00 -> z_world = 2.78..3.66)
    box_obj("Pedestal_Step1",   (0.0, 0.0, 0.22), (0.56, 0.56, 0.18), M["rio_pedestal"], bevel=0.016, parent=statue_g)
    box_obj("Pedestal_Step2",   (0.0, 0.0, 0.42), (0.48, 0.48, 0.24), M["rio_pedestal"], bevel=0.016, parent=statue_g)
    box_obj("Pedestal_Main",    (0.0, 0.0, 0.72), (0.40, 0.40, 0.42), M["rio_pedestal"], bevel=0.014, parent=statue_g)
    box_obj("Pedestal_Cap",     (0.0, 0.0, 0.96), (0.44, 0.44, 0.08), M["rio_soapstone"], bevel=0.012, parent=statue_g)
    # Art Deco fluted vertical corner pilasters & warm chapel doorway facing hero camera
    for px in (-0.18, 0.18):
        for py in (-0.18, 0.18):
            box_obj(f"Pedestal_Pil_{px:.2f}_{py:.2f}", (px, py, 0.70), (0.065, 0.065, 0.44), M["rio_soapstone"], bevel=0.008, parent=statue_g)
    box_obj("Pedestal_ChapelFrame", (0.0, -0.245, 0.36), (0.14, 0.03, 0.20), M["rio_brass"], bevel=0.006, parent=statue_g)
    box_obj("Pedestal_ChapelGlow",  (0.0, -0.252, 0.36), (0.09, 0.02, 0.15), M["window_lit_warm"], bevel=0.004, parent=statue_g)

    # Warm Golden Night Floodlights (`Mat_CBD_LED_Gold`) illuminating Christ the Redeemer!
    for fx, fy in ((-0.34, -0.34), (0.34, -0.34), (-0.34, 0.34), (0.34, 0.34)):
        cyl_obj(f"Corcovado_FloodBase_{fx:.2f}_{fy:.2f}", (fx, fy, 0.16), 0.038, 0.06, M["metal_dark"], vertices=10, parent=statue_g)
        cyl_obj(f"Corcovado_FloodGlow_{fx:.2f}_{fy:.2f}", (fx, fy, 0.20), 0.032, 0.028, M["cbd_led_gold"], vertices=10, parent=statue_g)
    # Glowing golden halo strip tucked neatly under pedestal cap
    box_obj("Pedestal_GoldTrim", (0.0, 0.0, 0.915), (0.43, 0.43, 0.026), M["cbd_led_gold"], bevel=0.006, parent=statue_g)

    # 3. Iconic Pale Soapstone Christ the Redeemer Statue (z_local = 1.00..2.72 -> z_world = 3.66..5.38)!
    # Unmistakable Art Deco silhouette: pleated columnar robe + grand outstretched arms + draped sleeve capes + serene tilted head!
    # Lower robe plinth & flowing pleated Art Deco tunic column
    cyl_obj("Christ_Robe_Base",   (0.0, 0.0, 1.12), 0.22, 0.24, M["rio_soapstone"], vertices=16, radius2=0.19, bevel=0.012, parent=statue_g)
    cyl_obj("Christ_Robe_Mid",    (0.0, 0.0, 1.56), 0.19, 0.68, M["rio_soapstone"], vertices=16, radius2=0.17, parent=statue_g)
    # Sculpted Art Deco vertical robe drapery folds (front & back!)
    for fdx in (-0.09, 0.0, 0.09):
        cyl_obj(f"Christ_FoldF_{fdx:.2f}", (fdx, -0.14, 1.52), 0.042, 0.88, M["rio_soapstone"], vertices=10, radius2=0.034, parent=statue_g)
        cyl_obj(f"Christ_FoldB_{fdx:.2f}", (fdx,  0.14, 1.52), 0.042, 0.88, M["rio_soapstone"], vertices=10, radius2=0.034, parent=statue_g)

    # Broad sculpted Art Deco torso, chest & shoulder mantle
    box_obj("Christ_Torso",     (0.0, 0.0, 2.08), (0.36, 0.24, 0.42), M["rio_soapstone"], bevel=0.048, segments=3, parent=statue_g)
    # Subtle Art Deco sculpted Heart emblem on chest facing camera
    sphere_obj("Christ_Heart",  (0.0, -0.125, 2.10), (0.042, 0.022, 0.048), M["rio_pedestal"], subdivisions=2, parent=statue_g)
    # Flowing mantle sash curving diagonally across the chest
    tube_curve("Christ_Sash", [(-0.16, -0.11, 2.26), (0.0, -0.135, 1.98), (0.14, -0.11, 1.72)], 0.032, M["rio_soapstone"], parent=statue_g, bevel_res=3)

    # Grand Outstretched Horizontal Arms (full span = 1.56!) with iconic Art Deco draped wide sleeve capes!
    # Main outstretched arm beam (tapered cleanly toward hands)
    box_obj("Christ_Arms_Main", (0.0, 0.0, 2.24), (1.46, 0.16, 0.15), M["rio_soapstone"], bevel=0.038, segments=3, parent=statue_g)
    # Draped triangular sleeve capes hanging beneath both left and right outstretched arms (signature Christ the Redeemer silhouette!)
    for side_s, tag in ((-1.0, "L"), (1.0, "R")):
        bm_s = bmesh.new()
        # Triangular Art Deco sleeve drapery panel with clean thickness
        x_in = side_s * 0.16
        x_mid = side_s * 0.44
        x_out = side_s * 0.68
        pts_2d = [
            (x_in,  2.22),
            (x_out, 2.22),
            (x_mid, 2.04),
            (x_in,  1.86),
        ]
        yf, yb = -0.068, 0.068
        vf = [bm_s.verts.new((px, yf, pz)) for (px, pz) in pts_2d]
        vb = [bm_s.verts.new((px, yb, pz)) for (px, pz) in pts_2d]
        bm_s.verts.ensure_lookup_table()
        bm_s.faces.new(vf if side_s > 0 else list(reversed(vf)))
        bm_s.faces.new(list(reversed(vb)) if side_s > 0 else vb)
        for i in range(4):
            j = (i + 1) % 4
            bm_s.faces.new([vf[i], vf[j], vb[j], vb[i]])
        bmesh.ops.recalc_face_normals(bm_s, faces=bm_s.faces)
        create_mesh_object(f"Christ_Sleeve_{tag}", bm_s, M["rio_soapstone"], parent=statue_g, smooth=True)
        # Sculpted open blessing hand at each arm tip
        box_obj(f"Christ_Hand_{tag}", (side_s * 0.77, -0.01, 2.24), (0.12, 0.095, 0.11), M["rio_soapstone"], bevel=0.025, parent=statue_g)

    # Neck & Slightly Bowed Serene Art Deco Sculpted Head (z_local = 2.34..2.72 -> z_world = 5.00..5.38)
    cyl_obj("Christ_Neck", (0.0, 0.0, 2.38), 0.075, 0.14, M["rio_soapstone"], vertices=14, parent=statue_g)
    head_g = make_empty("Christ_Head_Group", location=(0.0, -0.015, 2.54), parent=statue_g)
    head_g.rotation_euler = (math.radians(-12.0), 0.0, 0.0)  # Gentle compassionate downward tilt toward Rio!
    sphere_obj("Christ_Head_Core", (0.0, 0.0, 0.02), (0.115, 0.125, 0.155), M["rio_soapstone"], subdivisions=3, parent=head_g)
    # Sculpted Art Deco hair locks framing the head
    sphere_obj("Christ_Hair_Crown", (0.0, 0.025, 0.045), (0.128, 0.132, 0.145), M["rio_soapstone"], subdivisions=3, parent=head_g)
    for hx in (-0.095, 0.095):
        cyl_obj(f"Christ_HairSide_{hx:.2f}", (hx, 0.01, -0.04), 0.046, 0.16, M["rio_soapstone"], vertices=10, parent=head_g)
    # Subtle golden halo rim behind head for radiant night silhouette!
    sphere_obj("Christ_Summit_Beacon", (0.0, 0.0, 0.178), 0.018, M["cbd_led_gold"], subdivisions=2, parent=head_g)

    return cg


# ---------------------------------------------------------------------------
# Landmark #2: Sugarloaf Mountain & Bondinho Cable Car (面包山与缆车 — Back-Right, z ≈ 3.48, y_max <= 2.42)
# ---------------------------------------------------------------------------
def build_sugarloaf_mountain(root, M):
    # Centered at (0.26, 1.46, 0.0), base terrace 1.66 x 1.52 -> x ∈ [-0.57, +1.09], y ∈ [+0.70, +2.22] <= 2.45!
    sg = make_empty("Landmark_Sugarloaf_Mountain", location=(0.26, 1.46, 0.0), parent=root)

    # 1. Copacabana Wave Promenade Curb & Shimmering Turquoise Guanabara Bay Water Strip (z = 0.00..0.16)!
    box_obj("Sugar_Base_Plinth", (0.0, 0.0, 0.05), (1.66, 1.50, 0.10), M["rio_stucco_white"], bevel=0.016, parent=sg)
    # Miniature Copacabana black-and-white wave accent stones along front promenade edge!
    for wi in range(11):
        wx = -0.70 + wi * 0.14
        wmat = M["metal_dark"] if wi % 2 == 0 else M["rio_stucco_white"]
        box_obj(f"Copacabana_Wave_{wi}", (wx, -0.71, 0.106), (0.12, 0.07, 0.016), wmat, bevel=0.003, parent=sg)
    # Shimmering Turquoise Guanabara Bay Water Basin wrapping the coastal base!
    box_obj("Guanabara_Bay_Water", (0.02, -0.02, 0.112), (1.50, 1.32, 0.028), M["guanabara_bay"], bevel=0.005, parent=sg)
    # Subtle golden beach sand crescent hugging the shoreline
    box_obj("Guanabara_Sand_Edge", (-0.18, -0.58, 0.124), (1.02, 0.14, 0.022), M["rio_canary"], bevel=0.006, parent=sg)

    # 2. Iconic Smooth Rounded Sugarloaf Granite Monolith Dome (`z = 0.12..3.42`)!
    # Positioned slightly back-right (+0.24, +0.16) so Morro da Urca & the Bondinho cable span diagonally across the front!
    build_granite_monolith("Sugarloaf_Main_Dome", (0.24, 0.14, 0.10), 0.56, 0.50, 3.30, M["rio_granite_warm"], sg, u_segs=32, v_segs=16, dome_power=0.62, wobble=0.035, seed=21)
    # Rocky granite base buttresses anchoring the monolith into the turquoise bay
    build_granite_monolith("Sugarloaf_Buttress_E", (0.50, -0.08, 0.10), 0.28, 0.26, 1.28, M["rio_granite"], sg, u_segs=18, v_segs=8, dome_power=0.72, wobble=0.05, seed=22)
    build_granite_monolith("Sugarloaf_Buttress_N", (0.10,  0.42, 0.10), 0.32, 0.24, 1.44, M["rio_granite_dark"], sg, u_segs=18, v_segs=8, dome_power=0.72, wobble=0.05, seed=23)

    # 3. Morro da Urca (Lower Shoulder Peak, front-left at (-0.42, -0.26), height z = 1.62)!
    build_granite_monolith("Morro_Da_Urca", (-0.42, -0.24, 0.10), 0.36, 0.34, 1.52, M["rio_granite"], sg, u_segs=20, v_segs=10, dome_power=0.72, wobble=0.06, seed=24)

    # Lush Emerald Jungle Skirt clinging around the lower slopes of both Sugarloaf & Morro da Urca!
    skirt_clumps = [
        (-0.56, -0.34, 0.32, 0.24, 0.19, M["rio_jungle_bright"]),
        (-0.34, -0.46, 0.36, 0.24, 0.18, M["rio_jungle_deep"]),
        (-0.12, -0.28, 0.42, 0.26, 0.20, M["rio_jungle_bright"]),
        ( 0.16, -0.36, 0.36, 0.28, 0.20, M["rio_jungle_deep"]),
        ( 0.50, -0.34, 0.34, 0.26, 0.20, M["rio_jungle_bright"]),
        ( 0.62,  0.14, 0.46, 0.24, 0.22, M["rio_jungle_deep"]),
        ( 0.36,  0.50, 0.44, 0.26, 0.20, M["rio_jungle_bright"]),
        (-0.16,  0.34, 0.48, 0.28, 0.22, M["rio_jungle_deep"]),
        (-0.50,  0.04, 0.58, 0.24, 0.20, M["rio_jungle_bright"]),
        (-0.44, -0.24, 1.12, 0.24, 0.18, M["rio_jungle_deep"]),
        ( 0.12, -0.22, 1.06, 0.22, 0.16, M["rio_jungle_bright"]),
        ( 0.48, -0.14, 0.96, 0.20, 0.16, M["rio_jungle_deep"]),
        # Golden Ipê tropical blooms tucked into the emerald base
        (-0.22, -0.42, 0.56, 0.11, 0.09, M["ipe_gold"]),
        ( 0.40, -0.32, 0.58, 0.11, 0.09, M["ipe_bright"]),
    ]
    for si, (sx, sy, sz, rxy, rz, smat) in enumerate(skirt_clumps):
        sphere_obj(f"Sugar_Jungle_{si}", (sx, sy, sz), (rxy, rxy * 0.92, rz), smat, subdivisions=2, parent=sg)

    # 4. Lower & Upper Cable Car Stations + Taut Steel Aerial Cables + Miniature Glass Bondinho!
    # Lower station atop Morro da Urca (-0.42, -0.24, 1.56)
    st_lo = (-0.42, -0.24, 1.56)
    box_obj("Urca_Station_Deck",  (st_lo[0], st_lo[1], st_lo[2]), (0.28, 0.24, 0.06), M["rio_stucco_white"], bevel=0.010, parent=sg)
    box_obj("Urca_Station_Roof",  (st_lo[0], st_lo[1], st_lo[2] + 0.16), (0.26, 0.22, 0.036), M["bondinho_orange"], bevel=0.008, parent=sg)
    box_obj("Urca_Station_Glass", (st_lo[0], st_lo[1], st_lo[2] + 0.08), (0.20, 0.16, 0.11), M["window_lit_warm"], bevel=0.006, parent=sg)

    # Upper station perched on Sugarloaf's shoulder (0.14, 0.06, 3.06) + summit observation mast
    st_hi = (0.14, 0.06, 3.06)
    box_obj("Sugar_Station_Deck",  (st_hi[0], st_hi[1], st_hi[2]), (0.28, 0.24, 0.06), M["rio_stucco_white"], bevel=0.010, parent=sg)
    box_obj("Sugar_Station_Roof",  (st_hi[0], st_hi[1], st_hi[2] + 0.16), (0.26, 0.22, 0.036), M["bondinho_blue"], bevel=0.008, parent=sg)
    box_obj("Sugar_Station_Glass", (st_hi[0], st_hi[1], st_hi[2] + 0.08), (0.20, 0.16, 0.11), M["window_lit_warm"], bevel=0.006, parent=sg)
    # Small summit beacon antenna at apex (0.24, 0.14, 3.40)
    cyl_obj("Sugar_Summit_Mast",   (0.24, 0.14, 3.46), 0.010, 0.18, M["pa_steel"], vertices=8, radius2=0.004, parent=sg)
    sphere_obj("Sugar_Summit_Dot", (0.24, 0.14, 3.56), 0.018, M["cbd_led_gold"], subdivisions=2, parent=sg)

    # Twin Taut Steel Aerial Cables spanning from Morro da Urca to Sugarloaf Summit!
    p_start = Vector((st_lo[0], st_lo[1], st_lo[2] + 0.18))
    p_end   = Vector((st_hi[0], st_hi[1], st_hi[2] + 0.14))
    p_mid   = (p_start + p_end) * 0.5 - Vector((0.0, 0.0, 0.06))  # gentle catenary sag!
    for c_i, off_y in enumerate((-0.035, 0.035)):
        c_pts = [
            (p_start.x, p_start.y + off_y, p_start.z),
            (p_mid.x,   p_mid.y   + off_y, p_mid.z),
            (p_end.x,   p_end.y   + off_y, p_end.z),
        ]
        tube_curve(f"Bondinho_Cable_{c_i}", c_pts, 0.008, M["metal_dark"], parent=sg, bevel_res=2)

    # Iconic Miniature Glass Bondinho Cable Car suspended gracefully mid-span!
    # Placed at t = 0.50 along the cable, rotated along the cable azimuth so its panoramic glass shines toward the camera!
    cable_vec = p_end - p_start
    cable_yaw = math.atan2(cable_vec.y, cable_vec.x)
    bg = make_empty("Bondinho_Cable_Car", location=(p_mid.x, p_mid.y, p_mid.z), parent=sg)
    bg.rotation_euler = (0.0, 0.0, cable_yaw)
    # Steel bogie trolley & suspension hanger arm gripping the twin cables
    box_obj("Bondinho_Trolley", (0.0, 0.0, 0.01), (0.14, 0.10, 0.036), M["metal_dark"], bevel=0.006, parent=bg)
    cyl_obj("Bondinho_Hanger",  (0.0, 0.0, -0.09), 0.014, 0.19, M["pa_steel"], vertices=8, parent=bg)
    # Iconic rounded Bondinho glass bubble cabin!
    box_obj("Bondinho_Roof",    (0.0, 0.0, -0.19), (0.28, 0.20, 0.042), M["bondinho_orange"], bevel=0.014, parent=bg)
    box_obj("Bondinho_Glass",   (0.0, 0.0, -0.27), (0.27, 0.19, 0.13), M["pa_glass"], bevel=0.018, parent=bg)
    box_obj("Bondinho_Glow",    (0.0, 0.0, -0.27), (0.21, 0.14, 0.09), M["window_lit_warm"], bevel=0.010, parent=bg)
    box_obj("Bondinho_Base",    (0.0, 0.0, -0.35), (0.26, 0.18, 0.048), M["bondinho_blue"], bevel=0.014, parent=bg)

    return sg


# ---------------------------------------------------------------------------
# Hero Street Building: Lapa / Santa Teresa Colorful Brazilian Colonial Corner Café
# ---------------------------------------------------------------------------
def build_lapa_colonial_cafe(root, M):
    # Centered at (-0.34, -0.26, 0.0), W = 2.06, D = 1.04 -> front y = -0.78, back y = +0.26
    # All awnings, Selarón steps, tables & festive lanterns strictly at y >= -1.12 (road curb at y = -1.18)!
    hg = make_empty("Hero_Lapa_Colonial_Cafe", location=(-0.34, -0.26, 0.0), parent=root)
    W, D = 2.06, 1.04
    H_g, H_u = 0.78, 0.88

    # 1. Ground Floor: Ocean-Teal Colonial Stucco with Crisp White Arched Moldings!
    box_obj("Lapa_Ground_Core", (0.0, 0.04, H_g / 2.0), (W, D - 0.10, H_g), M["rio_ocean_teal"], bevel=0.020, parent=hg)
    # Crisp white stucco corner quoins & base molding
    box_obj("Lapa_Base_Trim", (0.0, 0.04, 0.055), (W + 0.04, D - 0.06, 0.11), M["rio_stucco_white"], bevel=0.010, parent=hg)
    for cx in (-W / 2.0 + 0.02, W / 2.0 - 0.02):
        box_obj(f"Lapa_GQuoin_{cx:.2f}", (cx, -D / 2.0 + 0.06, H_g / 2.0), (0.08, 0.08, H_g), M["rio_stucco_white"], bevel=0.008, parent=hg)

    # Arched White-Trimmed Glowing Café Windows + Center Colonial Arched Doorway!
    for w_tag, wx, wmat in (("L", -0.58, M["podium_glass"]), ("R", 0.58, M["shop_interior"])):
        box_obj(f"Lapa_GWinFrame_{w_tag}", (wx, -D / 2.0 + 0.04, 0.42), (0.58, 0.048, 0.50), M["rio_stucco_white"], bevel=0.010, parent=hg)
        box_obj(f"Lapa_GWinGlow_{w_tag}",  (wx, -D / 2.0 + 0.024, 0.41), (0.48, 0.028, 0.40), wmat, bevel=0.005, parent=hg)
        # Sculpted semi-circular colonial arch crown over each ground window
        cyl_obj(f"Lapa_GWinArch_{w_tag}",  (wx, -D / 2.0 + 0.036, 0.62), 0.28, 0.044, M["rio_stucco_white"], vertices=16, rotation=(math.radians(90), 0, 0), parent=hg)
        cyl_obj(f"Lapa_GWinFan_{w_tag}",   (wx, -D / 2.0 + 0.022, 0.61), 0.22, 0.026, wmat, vertices=16, rotation=(math.radians(90), 0, 0), parent=hg)

    # Center Arched Colonial Café Doorway + Colorful Selarón-Inspired Tiled Entrance Step!
    box_obj("Lapa_DoorFrame", (0.0, -D / 2.0 + 0.04, 0.37), (0.38, 0.052, 0.62), M["rio_stucco_white"], bevel=0.008, parent=hg)
    box_obj("Lapa_DoorGlow",  (0.0, -D / 2.0 + 0.022, 0.39), (0.28, 0.030, 0.48), M["shop_interior"], bevel=0.004, parent=hg)
    # Selarón-inspired mosaic tiled entrance steps (bright canary, emerald, cobalt & vermilion tiles!)
    selaron_mats = [M["rio_vermilion"], M["rio_canary"], M["rio_emerald"], M["rio_cobalt"], M["rio_vermilion"], M["rio_canary"]]
    for ti, smat in enumerate(selaron_mats):
        tx = -0.20 + ti * 0.08
        box_obj(f"Selaron_Step1_{ti}", (tx, -D / 2.0 - 0.04, 0.045), (0.078, 0.14, 0.09), smat, bevel=0.006, parent=hg)
        box_obj(f"Selaron_Step2_{ti}", (tx, -D / 2.0 - 0.11, 0.022), (0.078, 0.08, 0.045), selaron_mats[(ti + 2) % len(selaron_mats)], bevel=0.005, parent=hg)

    # Vibrant Brazilian Green-and-Yellow Striped Café Awning (outer edge y_local = -0.71 -> y_world = -0.97 >= -1.12!)
    for si in range(7):
        sx = -0.84 + si * 0.28
        amat = M["rio_emerald"] if si % 2 == 0 else M["rio_canary"]
        box_obj(f"Lapa_Awning_{si}", (sx, -D / 2.0 - 0.07, H_g - 0.09), (0.27, 0.24, 0.042), amat, bevel=0.008, rotation=(math.radians(22), 0, 0), parent=hg)

    # Outdoor Sidewalk Café Tables & Colorful Brazilian Chairs + Purple Açaí Bowls (y_world = -0.92 >= -1.12!)
    for idx, tx in enumerate((-0.64, 0.44)):
        ty = -D / 2.0 - 0.14  # y_local = -0.66 -> y_world = -0.92 (clear of curb & Ped_2!)
        cyl_obj(f"Rio_CafeTableTop_{idx}", (tx, ty, 0.195), 0.102, 0.022, M["rio_stucco_white"], vertices=16, parent=hg)
        cyl_obj(f"Rio_CafeTableLeg_{idx}", (tx, ty, 0.098), 0.018, 0.18, M["metal_dark"], vertices=10, parent=hg)
        # Signature purple Açaí bowl + sunny tropical drink!
        sphere_obj(f"Rio_AcaiBowl_{idx}", (tx - 0.032, ty - 0.01, 0.222), (0.036, 0.036, 0.024), M["rio_acai_purple"], subdivisions=2, parent=hg)
        cyl_obj(f"Rio_CoconutCup_{idx}",  (tx + 0.036, ty + 0.01, 0.232), 0.020, 0.048, M["rio_emerald"], vertices=12, parent=hg)
        for dx, cmat in ((-0.132, M["rio_canary"]), (0.132, M["rio_ocean_teal"])):
            cyl_obj(f"Rio_ChairSeat_{idx}_{dx:.2f}", (tx + dx, ty, 0.11), 0.042, 0.022, cmat, vertices=12, parent=hg)
            cyl_obj(f"Rio_ChairLeg_{idx}_{dx:.2f}",  (tx + dx, ty, 0.055), 0.016, 0.10, M["metal_dark"], vertices=8, parent=hg)
            box_obj(f"Rio_ChairBack_{idx}_{dx:.2f}", (tx + dx + (0.032 if dx > 0 else -0.032), ty, 0.165), (0.016, 0.068, 0.095), cmat, bevel=0.004, parent=hg)

    # 2. Upper Floor: Cheerful Pastel Canary-Yellow Colonial Facade with White Arched Trim & Juliet Balconies!
    z_u = H_g + H_u / 2.0
    box_obj("Lapa_Upper_Core", (0.0, 0.02, z_u), (W, D - 0.06, H_u), M["rio_canary"], bevel=0.020, parent=hg)
    box_obj("Lapa_Mid_Cornice",(0.0, 0.01, H_g + 0.02), (W + 0.08, D + 0.02, 0.065), M["rio_stucco_white"], bevel=0.012, parent=hg)
    box_obj("Lapa_Top_Cornice",(0.0, 0.01, H_g + H_u + 0.02), (W + 0.10, D + 0.04, 0.070), M["rio_stucco_white"], bevel=0.014, parent=hg)

    # 3 Tall Arched White-Trimmed Colonial Windows + Teal Shutters + Wrought-Iron Juliet Balconies!
    for bi, bx in enumerate((-0.64, 0.0, 0.64)):
        wmat = M["window_lit_warm"] if bi != 1 else M["window_lit_soft"]
        box_obj(f"Lapa_UWinFrame_{bi}", (bx, -D / 2.0 + 0.01, z_u + 0.03), (0.38, 0.042, 0.56), M["rio_stucco_white"], bevel=0.008, parent=hg)
        box_obj(f"Lapa_UWinGlow_{bi}",  (bx, -D / 2.0 - 0.004, z_u + 0.02), (0.28, 0.024, 0.46), wmat, bevel=0.004, parent=hg)
        cyl_obj(f"Lapa_UWinArch_{bi}",  (bx, -D / 2.0 + 0.006, z_u + 0.28), 0.18, 0.038, M["rio_stucco_white"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)
        # Paired tropical ocean-teal colonial wooden shutters flanking each arched window
        for sdx in (-0.22, 0.22):
            box_obj(f"Lapa_Shutter_{bi}_{sdx:.2f}", (bx + sdx, -D / 2.0 - 0.002, z_u + 0.02), (0.075, 0.024, 0.48), M["rio_ocean_teal"], bevel=0.005, parent=hg)
        # Delicate black wrought-iron Juliet balcony railing + colorful bougainvillea window box!
        box_obj(f"Lapa_JulietSlab_{bi}", (bx, -D / 2.0 - 0.04, H_g + 0.12), (0.46, 0.12, 0.035), M["rio_stucco_white"], bevel=0.006, parent=hg)
        box_obj(f"Lapa_JulietTop_{bi}",  (bx, -D / 2.0 - 0.085, H_g + 0.30), (0.46, 0.022, 0.022), M["metal_dark"], bevel=0.004, parent=hg)
        for ri in range(5):
            rx = bx - 0.18 + ri * 0.09
            cyl_obj(f"Lapa_JulietBar_{bi}_{ri}", (rx, -D / 2.0 - 0.085, H_g + 0.21), 0.007, 0.17, M["metal_dark"], vertices=6, parent=hg)
        sphere_obj(f"Lapa_FlowerBox_{bi}", (bx, -D / 2.0 - 0.06, H_g + 0.19), (0.14, 0.055, 0.055), M["boug_pink"] if bi == 1 else M["rio_emerald"], subdivisions=2, parent=hg)

    # Right Side Elevation (facing Road B): White-trimmed arched colonial windows + teal shutters
    box_obj("Lapa_SideWin_U", (W / 2.0 + 0.008, 0.02, z_u + 0.03), (0.038, 0.42, 0.50), M["rio_stucco_white"], bevel=0.008, parent=hg)
    box_obj("Lapa_SideGl_U",  (W / 2.0 + 0.018, 0.02, z_u + 0.03), (0.022, 0.32, 0.40), M["window_lit_warm"], bevel=0.004, parent=hg)
    box_obj("Lapa_SideWin_G", (W / 2.0 - 0.01, 0.06, 0.42), (0.04, 0.42, 0.44), M["podium_glass"], bevel=0.008, parent=hg)

    # 3. Brazilian Colonial Scalloped Parapet Crown & Terracotta Barrel-Tile Roof (z = 1.66..2.02)!
    z_r = H_g + H_u + 0.05
    box_obj("Lapa_Parapet_F",  (0.0, -D / 2.0 + 0.02, z_r + 0.09), (W + 0.02, 0.09, 0.18), M["rio_stucco_white"], bevel=0.014, parent=hg)
    # Charming curved colonial pediment crest centered over the front facade!
    cyl_obj("Lapa_Pediment_Arch", (0.0, -D / 2.0 + 0.02, z_r + 0.18), 0.38, 0.09, M["rio_stucco_white"], vertices=18, rotation=(math.radians(90), 0, 0), parent=hg)
    cyl_obj("Lapa_Pediment_Inlay",(0.0, -D / 2.0 + 0.012, z_r + 0.18), 0.28, 0.096, M["rio_ocean_teal"], vertices=18, rotation=(math.radians(90), 0, 0), parent=hg)
    # Warm terracotta tiled hip roof tucked cleanly behind colonial parapet
    box_obj("Lapa_Roof_Tier1", (0.0, 0.04, z_r + 0.09), (W - 0.06, D - 0.10, 0.14), M["rio_roof_terra"], bevel=0.024, parent=hg)
    box_obj("Lapa_Roof_Tier2", (0.0, 0.04, z_r + 0.20), (W - 0.38, D - 0.34, 0.12), M["rio_roof_terra"], bevel=0.022, parent=hg)

    # 4. Crisp Rio Signboards (ALL via sign_box — razor-sharp, non-mirrored!)
    # (a) Main Fascia: CAFÉ RIO (sunshine yellow on vibrant emerald green)
    sign_box("Sign_RIO_Main", (0.0, -D / 2.0 - 0.055, H_g + 0.03), (1.16, 0.07, 0.32), M["rio_main_sign"], M["rio_canary"], face_axis="y", parent=hg)
    # (b) Left Projecting Sign: AÇAÍ (sunny cream on rich açaí purple)
    sign_box("Sign_RIO_Acai", (-W / 2.0 - 0.28, -D / 2.0 + 0.04, H_g + 0.52), (0.50, 0.072, 0.24), M["rio_acai_sign"], M["rio_canary"], face_axis="y", parent=hg)
    for bz in (H_g + 0.44, H_g + 0.60):
        box_obj(f"Sign_Acai_Brk_{bz:.2f}", (-W / 2.0 - 0.02, -D / 2.0 + 0.04, bz), (0.09, 0.026, 0.026), M["metal_dark"], bevel=0.004, parent=hg)
    # (c) Upper Right Projecting Sign: LAPA (warm gold on tropical ocean blue)
    sign_box("Sign_RIO_Lapa", (W / 2.0 + 0.27, -0.44, H_g + 0.72), (0.46, 0.070, 0.23), M["rio_lapa_sign"], M["metal_dark"], face_axis="y", parent=hg)
    for bz in (H_g + 0.65, H_g + 0.79):
        box_obj(f"Sign_Lapa_Brk_{bz:.2f}", (W / 2.0 + 0.03, -0.44, bz), (0.09, 0.024, 0.024), M["metal_dark"], bevel=0.004, parent=hg)
    # (d) Side Street Plaque facing Road B: IPANEMA (crisp white on ocean cobalt-teal)
    sign_box("Sign_RIO_Ipanema", (W / 2.0 + 0.045, 0.14, H_g + 0.04), (0.07, 0.68, 0.25), M["rio_ipanema_sign"], M["rio_canary"], face_axis="x", parent=hg)

    # 5. Back Elevation 360° Complete Detail (Windows, Teal Door, AC Units, Tropical Planters & RIO Plaque!)
    for bx in (-0.64, 0.0, 0.64):
        box_obj(f"Lapa_BackWinF_{bx:.2f}", (bx, D / 2.0 + 0.012, z_u + 0.04), (0.32, 0.034, 0.38), M["rio_stucco_white"], bevel=0.006, parent=hg)
        box_obj(f"Lapa_BackWinG_{bx:.2f}", (bx, D / 2.0 + 0.022, z_u + 0.04), (0.24, 0.022, 0.30), M["window_lit_soft"], bevel=0.004, parent=hg)
    box_obj("Lapa_Back_Door",     (0.0, D / 2.0 + 0.018, 0.36), (0.36, 0.04, 0.62), M["rio_cobalt"], bevel=0.008, parent=hg)
    box_obj("Lapa_Back_DoorTrim", (0.0, D / 2.0 + 0.012, 0.37), (0.42, 0.03, 0.66), M["rio_stucco_white"], bevel=0.006, parent=hg)
    sign_box("Sign_RIO_Back", (0.34, D / 2.0 + 0.06, 0.80), (0.50, 0.065, 0.23), M["rio_back_sign"], M["rio_canary"], face_axis="y", parent=hg)
    for idx, ax in enumerate((-0.70, 0.70)):
        box_obj(f"Lapa_Back_AC_{idx}", (ax, D / 2.0 + 0.09, 0.44), (0.24, 0.15, 0.19), M["ac_white"], bevel=0.014, parent=hg)
        cyl_obj(f"Lapa_Back_ACFan_{idx}", (ax, D / 2.0 + 0.165, 0.44), 0.06, 0.02, M["metal_dark"], vertices=14, rotation=(math.radians(90), 0, 0), parent=hg)
    for px in (-0.38, 0.38):
        cyl_obj(f"Lapa_BackPot_{px:.2f}", (px, D / 2.0 + 0.10, 0.09), 0.075, 0.15, M["rio_roof_terra"], vertices=12, radius2=0.092, parent=hg)
        sphere_obj(f"Lapa_BackBush_{px:.2f}", (px, D / 2.0 + 0.10, 0.20), (0.09, 0.09, 0.085), M["rio_jungle_bright"], subdivisions=2, parent=hg)

    # 6. Four Festive Warm Rio Lanterns (Anim_Lantern_0..3) strictly inside y >= -1.12!
    festive_rings = [M["cbd_led_gold"], M["cbd_led_cyan"], M["cbd_led_magenta"], M["cbd_led_gold"]]
    for i, lx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        lg = make_empty(f"Anim_Lantern_{i}", location=(lx, -D / 2.0 - 0.14, H_g - 0.08), parent=hg)
        cyl_obj(f"Lantern_Cord_{i}",  (0.0, 0.0, -0.025), 0.008, 0.06, M["metal_dark"], vertices=8, parent=lg)
        cyl_obj(f"Lantern_CapT_{i}",  (0.0, 0.0, -0.052), 0.038, 0.022, M["rio_brass"], vertices=10, parent=lg)
        sphere_obj(f"Lantern_Body_{i}", (0.0, 0.0, -0.112), (0.065, 0.065, 0.076), M["lantern_red"], subdivisions=2, parent=lg)
        cyl_obj(f"Lantern_FestRing_{i}", (0.0, 0.0, -0.112), 0.068, 0.020, festive_rings[i], vertices=12, parent=lg)
        cyl_obj(f"Lantern_CapB_{i}",  (0.0, 0.0, -0.172), 0.030, 0.022, M["rio_brass"], vertices=10, parent=lg)

    return hg


# ---------------------------------------------------------------------------
# Iconic Rio Royal Palm Tree (帝国王棕 / Roystonea oleracea) with Wind-Swaying `*_Frond_*`
# ---------------------------------------------------------------------------
def build_royal_palm(name, location, scale, M, parent, lean=(0.06, 0.04), seed=1):
    """Build Rio's tall stately Royal Palm with pale-grey trunk, emerald crownshaft & arching fronds!"""
    rng = random.Random(seed)
    pg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit",  (0.0, 0.0, 0.032), (0.50 * scale, 0.50 * scale, 0.064), M["planter_stone"], bevel=0.012, parent=pg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.042), (0.38 * scale, 0.38 * scale, 0.056), M["soil_dark"], bevel=0.006, parent=pg)

    # Tall gently curving pale-grey Royal Palm trunk
    lx, ly = lean[0] * scale, lean[1] * scale
    trunk_pts = [
        (0.0, 0.0, 0.04 * scale),
        (lx * 0.35, ly * 0.35, 0.52 * scale),
        (lx * 0.78, ly * 0.78, 1.02 * scale),
        (lx, ly, 1.44 * scale),
    ]
    tube_curve(f"{name}_Trunk", trunk_pts, 0.072 * scale, M["palm_trunk"], parent=pg, bevel_res=4, radii=[1.18, 0.96, 0.86, 0.78])

    # Signature bright emerald-green Royal Palm Crownshaft + clustered coconuts!
    top = Vector((lx, ly, 1.66 * scale))
    cyl_obj(f"{name}_Crownshaft", (lx, ly, 1.54 * scale), 0.060 * scale, 0.30 * scale, M["palm_crownshaft"], vertices=14, radius2=0.054 * scale, parent=pg)
    for ci in range(4):
        cang = (ci / 4.0) * 2.0 * math.pi + 0.4
        sphere_obj(f"{name}_Coconut_{ci}", (lx + math.cos(cang) * 0.075 * scale, ly + math.sin(cang) * 0.075 * scale, 1.48 * scale), 0.036 * scale, M["wood_dark"], subdivisions=2, parent=pg)

    # 10 Lush Arching Multi-Segmented Palm Fronds (named `*_Frond_*` for WebGL wind animation!)
    n_fronds = 10
    for i in range(n_fronds):
        is_upper = (i % 2 == 0)
        ang = (i / float(n_fronds)) * 2.0 * math.pi + rng.uniform(-0.12, 0.12)
        ca, sa = math.cos(ang), math.sin(ang)
        sx_dir, sy_dir = -sa, ca
        frond_len = (0.76 if is_upper else 0.88) * scale
        lift = (0.34 if is_upper else 0.22) * scale
        droop = (0.30 if is_upper else 0.46) * scale

        bm_f = bmesh.new()
        steps = 8
        prev = None
        for k in range(steps + 1):
            u = k / float(steps)
            r_out = frond_len * u
            z_off = lift * math.sin(u * math.pi * 0.72) - droop * (u ** 2.0)
            cx = top.x + ca * r_out
            cy = top.y + sa * r_out
            cz = top.z + z_off
            half_w = math.sin(u * math.pi) * (0.115 + 0.04 * u) * scale + 0.010 * scale
            v_dip = 0.028 * scale * math.sin(u * math.pi)
            thick = 0.012 * scale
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
# Rio Street Features: Right Sun-Yellow & Ocean-Blue Shelter, MetroRio Totem & Flora
# ---------------------------------------------------------------------------
def build_rio_street_features(root, M):
    fg = make_empty("Rio_Street_Features", parent=root)

    # 1. Vibrant Sun-Yellow & Ocean-Blue Bus Shelter on RIGHT sidewalk (3.44, 1.08), rotated -90° along Road B!
    #    (WebGL contract: shelter = "right")
    shg = make_empty("Rio_Bus_Shelter", location=(3.44, 1.08, 0.0), parent=fg)
    shg.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    box_obj("Shelter_Pad", (0.0, 0.0, 0.02), (1.36, 0.56, 0.04), M["rio_stucco_white"], bevel=0.012, parent=shg)
    for px in (-0.56, 0.56):
        cyl_obj(f"Shelter_Post_{px:.2f}", (px, -0.18, 0.44), 0.028, 0.86, M["metrorio_blue"], vertices=12, parent=shg)
        box_obj(f"Shelter_Cap_{px:.2f}",  (px, -0.18, 0.85), (0.08, 0.08, 0.04), M["rio_canary"], bevel=0.008, parent=shg)
    # Sun-yellow overhanging wave canopy with tinted ocean skylight (`Mat_Bamboo_Glass`) & ocean-blue trim band
    box_obj("Shelter_Canopy_Main",  (0.0, -0.01, 0.89), (1.44, 0.62, 0.056), M["rio_canary"], bevel=0.016, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_Canopy_Glass", (0.0, -0.01, 0.916), (1.22, 0.40, 0.022), M["bamboo_glass"], bevel=0.006, rotation=(math.radians(-6), 0, 0), parent=shg)
    box_obj("Shelter_OceanBand",    (0.0,  0.27, 0.88), (1.44, 0.055, 0.068), M["metrorio_blue"], bevel=0.010, parent=shg)
    # Illuminated MetroRio Transit Map Lightbox
    box_obj("Shelter_BackFrame",   (0.0, -0.20, 0.46), (1.02, 0.065, 0.60), M["metrorio_blue"], bevel=0.014, parent=shg)
    box_obj("Shelter_TransitMapF", (0.0, -0.162, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    box_obj("Shelter_TransitMapB", (0.0, -0.238, 0.47), (0.90, 0.014, 0.48), M["transit_map"], bevel=0.004, parent=shg)
    # Sunny yellow & blue Rio boulevard bench
    box_obj("Shelter_BenchSeat", (0.0, 0.04, 0.17), (0.86, 0.18, 0.038), M["rio_canary"], bevel=0.008, parent=shg)
    for lx in (-0.32, 0.32):
        box_obj(f"Shelter_BenchLeg_{lx:.2f}", (lx, 0.04, 0.09), (0.04, 0.14, 0.15), M["metrorio_blue"], bevel=0.006, parent=shg)

    # 2. Bright Blue-Orange 'M' MetroRio Totem at (-2.14, -0.94)
    mg = make_empty("Rio_Metro_Totem", location=(-2.14, -0.94, 0.0), parent=fg)
    cyl_obj("Metro_Base", (0.0, 0.0, 0.05), 0.088, 0.10, M["metrorio_orange"], vertices=14, parent=mg)
    cyl_obj("Metro_Pole", (0.0, 0.0, 0.56), 0.032, 1.02, M["metrorio_blue"], vertices=12, parent=mg)
    sign_box("Metro_Sign_Head", (0.0, 0.0, 1.10), (0.36, 0.08, 0.36), M["metro_logo"], M["metrorio_orange"], face_axis="y", parent=mg)

    # 3. Tropical Cold-Açaí & Coconut-Water Vending Kiosk at (3.56, -0.92)
    vg = make_empty("Street_Vending", location=(3.56, -0.92, 0.0), parent=fg)
    box_obj("Vend_Body",   (0.0, 0.0, 0.34), (0.44, 0.34, 0.68), M["rio_canary"], bevel=0.020, parent=vg)
    box_obj("Vend_Band",   (0.0, 0.0, 0.62), (0.45, 0.35, 0.10), M["rio_ocean_teal"], bevel=0.012, parent=vg)
    box_obj("Vend_Screen", (0.0, -0.174, 0.39), (0.34, 0.018, 0.36), M["vending_display"], bevel=0.005, parent=vg)
    box_obj("Vend_Chute",  (0.0, -0.172, 0.13), (0.28, 0.018, 0.09), M["metal_dark"], bevel=0.006, parent=vg)

    # 4. Lush Royal Palms (`*_Frond_*`) & Golden Ipê Yellow-Blooming Trees (clear of lamps, shelter & peds!)
    build_royal_palm("Tree_RIO_RoyalPalm_Boulevard",  (-2.55, -3.36, 0.0), 1.02, M, fg, lean=( 0.06,  0.04), seed=551)
    build_royal_palm("Tree_RIO_RoyalPalm_RightFront", ( 3.46, -3.32, 0.0), 0.90, M, fg, lean=(-0.05,  0.04), seed=552)
    # Radiant Golden Ipê (Ipê-Amarelo) yellow-blooming Brazilian national tree on west plaza!
    ipe_mats = [M["ipe_gold"], M["ipe_bright"]]
    build_tree_generic("Tree_RIO_GoldenIpe_West", (-3.45, -0.58, 0.0), 0.94, M["tree_bark"], ipe_mats, M, fg, bloom_mat=M["ipe_bright"], seed=553, style="round")

    return fg


# ---------------------------------------------------------------------------
# Rio Vehicles: Yellow-with-Blue-Stripe Rio Taxi + Emerald-Yellow Samba Beach Shuttle Van
# ---------------------------------------------------------------------------
def build_rio_vehicles(root, M):
    # 1. Iconic Yellow-with-Blue-Stripe Rio de Janeiro Taxi!
    taxi = build_city_car("Anim_Car_Taxi", (-1.95, -2.35, -0.04), 0.0, M["rio_taxi_yellow"], M["rio_taxi_yellow"], M, root, style="taxi")
    box_obj("RIO_Taxi_BlueStripeL", (0.0, -0.210, 0.172), (0.72, 0.012, 0.044), M["metrorio_blue"], bevel=0.003, parent=taxi)
    box_obj("RIO_Taxi_BlueStripeR", (0.0,  0.210, 0.172), (0.72, 0.012, 0.044), M["metrorio_blue"], bevel=0.003, parent=taxi)

    # 2. Festive Emerald-and-Yellow Samba Beach Shuttle Van with Tropical Surfboard on Roof!
    van = build_city_car("Anim_Car_KeiVan", (2.48, 1.25, -0.04), 90.0, M["samba_emerald"], M["rio_canary"], M, root, style="van")
    box_obj("RIO_Samba_Belt",   (0.0, 0.0, 0.165), (0.754, 0.422, 0.048), M["rio_canary"], bevel=0.008, parent=van)
    for rx in (-0.14, 0.14):
        box_obj(f"RIO_SurfRack_{rx:.2f}", (rx, 0.0, 0.435), (0.024, 0.30, 0.018), M["metal_dark"], bevel=0.004, parent=van)
    sphere_obj("RIO_Surfboard", (0.0, -0.04, 0.462), (0.30, 0.090, 0.020), M["metrorio_orange"], subdivisions=2, parent=van)
    box_obj("RIO_SurfStripe",   (0.0, -0.04, 0.478), (0.42, 0.026, 0.008), M["rio_stucco_white"], bevel=0.002, parent=van)
    return taxi, van


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_rio_diorama():
    opts = parse_args()
    night_mode = opts["night_preview"]
    clear_scene()

    textures = generate_rio_textures()
    M = create_rio_materials(textures, night_mode=night_mode)
    root = make_empty("Diorama_Root")

    build_standard_base_and_roads(root, M, seed=552, bush_accent_mat=M["ipe_gold"])
    build_christ_the_redeemer(root, M)
    build_sugarloaf_mountain(root, M)
    build_lapa_colonial_cafe(root, M)
    vg, train_g = build_elevated_metro(
        root,
        M,
        stripe_mat=M["metrorio_orange"],
        portal_accent_mat=M["metrorio_blue"],
        flower_mats=[M["ipe_gold"], M["boug_pink"], M["rio_stucco_white"]],
        seed=554,
    )
    # Add signature MetroRio royal-blue secondary lower pin-stripe along all 3 train cars!
    for c_idx in range(3):
        car_g = bpy.data.objects.get(f"Train_Car_{c_idx}")
        if car_g is not None:
            box_obj(f"Train_RioBlueStripe_{c_idx}", (0.0, 0.0, 0.125), (1.57, 0.552, 0.036), M["metrorio_blue"], bevel=0.006, parent=car_g)

    build_rio_street_features(root, M)
    build_standard_street_hardware(root, M, pole_mat=M["metrorio_blue"])
    back_lamp = bpy.data.objects.get("Streetlamp_Back")
    if back_lamp is not None:
        back_lamp.location = (-1.15, 2.48, 0.0)

    build_rio_vehicles(root, M)
    build_standard_pedestrians(root, M, show_umbrella=night_mode)
    # Clouds cleanly spaced > 1.45 horizontally from Christ the Redeemer (-2.38, 0.96, 5.38) & Sugarloaf (0.26, 1.46, 3.48)!
    build_standard_clouds(root, M, loc1=(-4.20, 2.08, 5.82), loc2=(1.64, 2.52, 4.46))

    setup_studio_and_export(
        root,
        city_slug="rio",
        opts=opts,
        sky_top="#5aaef0",
        sky_mid="#bfe2fa",
        sky_bot="#f7efe0",
        ortho_scale=13.6,
        target_z=1.80,
    )


if __name__ == "__main__":
    build_rio_diorama()
