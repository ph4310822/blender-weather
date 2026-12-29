"""Shared Blender 5.x diorama core library for building high-craft Chinese city blocks.

Provides:
  - Accurate sRGB -> Linear color pipeline (`hex_col`)
  - Clean beveled primitives (`box_obj`, `sign_box`, `cyl_obj`, `sphere_obj`, `extruded_rounded_poly`, `tube_curve`)
  - Procedural NumPy texture & crisp geometric Chinese glyph drawing toolkit
  - Standardized floating rounded island base, recessed T-intersection roads, sidewalks & organic soil pebbles
  - Standard vehicles, pedestrians with rain umbrellas, sculpted cumulus clouds, traffic light, guardrail & streetlamps
  - Studio Cycles sky-gradient world (working in Orthographic), lighting rig, multi-angle diagnostic renderer & GLB exporter
"""

from pathlib import Path
import math
import os
import random
import subprocess
import sys
import tempfile

import bpy
import bmesh
import numpy as np
from mathutils import Vector


PROJECT_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
MODELS_DIR = PROJECT_DIR / "models"


# ---------------------------------------------------------------------------
# Color Conversion (sRGB -> Blender Linear RGB)
# ---------------------------------------------------------------------------
def srgb_to_linear_channel(c: float) -> float:
    c = max(0.0, min(1.0, c))
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_col(h: str):
    h = h.lstrip("#")
    return (
        srgb_to_linear_channel(int(h[0:2], 16) / 255.0),
        srgb_to_linear_channel(int(h[2:4], 16) / 255.0),
        srgb_to_linear_channel(int(h[4:6], 16) / 255.0),
    )


def parse_args():
    argv = sys.argv
    extra = argv[argv.index("--") + 1:] if "--" in argv else []
    opts = {
        "fast": "--fast" in extra,
        "final": "--final" in extra,
        "no_render": "--no-render" in extra,
        "views_dir": None,
        "night_preview": "--night" in extra,
    }
    if "--views" in extra:
        idx = extra.index("--views")
        if idx + 1 < len(extra):
            opts["views_dir"] = Path(extra[idx + 1])
    return opts


# ---------------------------------------------------------------------------
# Scene & Mesh Helpers
# ---------------------------------------------------------------------------
def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for collection in (
        bpy.data.meshes,
        bpy.data.materials,
        bpy.data.images,
        bpy.data.cameras,
        bpy.data.lights,
        bpy.data.curves,
        bpy.data.worlds,
    ):
        for datablock in list(collection):
            try:
                collection.remove(datablock, do_unlink=True)
            except Exception:
                pass


def set_input(node, names, value):
    for name in names:
        sock = node.inputs.get(name)
        if sock is not None:
            sock.default_value = value
            return sock
    return None


def make_empty(name, location=(0.0, 0.0, 0.0), parent=None):
    emp = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(emp)
    emp.location = location
    if parent is not None:
        emp.parent = parent
    return emp


def link_obj(obj, parent=None):
    if obj.name not in bpy.context.collection.objects:
        bpy.context.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def set_smooth(obj, smooth=True):
    mesh = obj.data
    if hasattr(mesh, "polygons"):
        mesh.polygons.foreach_set("use_smooth", [smooth] * len(mesh.polygons))
        mesh.update()


def apply_bevel(obj, width=0.02, segments=2):
    if width <= 0.0:
        return obj
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(32.0)
    mod.harden_normals = False
    return obj


def create_mesh_object(name, bm, mat=None, location=(0.0, 0.0, 0.0), rotation=(0.0, 0.0, 0.0), parent=None, smooth=False):
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    link_obj(obj, parent)
    if mat is not None:
        if isinstance(mat, list):
            for m in mat:
                obj.data.materials.append(m)
        else:
            obj.data.materials.append(mat)
    set_smooth(obj, smooth)
    return obj


def box_obj(
    name,
    location,
    dimensions,
    mat,
    bevel=0.018,
    segments=2,
    rotation=(0.0, 0.0, 0.0),
    parent=None,
    smooth=False,
):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = dimensions
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for face in bm.faces:
        n = face.normal
        for loop in face.loops:
            co = loop.vert.co
            if abs(n.z) > 0.7:
                u = (co.x / max(sx, 1e-4)) + 0.5
                v = (co.y / max(sy, 1e-4)) + 0.5
            elif abs(n.y) > 0.7:
                u = ((co.x / max(sx, 1e-4)) + 0.5) if n.y < 0 else (0.5 - (co.x / max(sx, 1e-4)))
                v = (co.z / max(sz, 1e-4)) + 0.5
            else:
                u = ((co.y / max(sy, 1e-4)) + 0.5) if n.x > 0 else (0.5 - (co.y / max(sy, 1e-4)))
                v = (co.z / max(sz, 1e-4)) + 0.5
            loop[uv_layer].uv = (u, v)
    obj = create_mesh_object(name, bm, mat, location=location, rotation=rotation, parent=parent, smooth=smooth)
    if bevel > 0.0:
        min_dim = min(sx, sy, sz)
        safe_bevel = min(bevel, min_dim * 0.32)
        if safe_bevel > 1e-4:
            apply_bevel(obj, width=safe_bevel, segments=segments)
    return obj


def sign_box(name, location, dimensions, face_mat, frame_mat, face_axis="y", parent=None):
    """Crisp dual-sided signboard with solid side frame and non-mirrored front/back faces."""
    sx, sy, sz = dimensions
    sg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Housing", (0.0, 0.0, 0.0), (sx, sy, sz), frame_mat, bevel=0.015, parent=sg)
    inset = 0.020
    if face_axis == "y":
        box_obj(f"{name}_FaceF", (0.0, -sy / 2.0 - 0.004, 0.0), (sx - inset, 0.014, sz - inset), face_mat, bevel=0.004, parent=sg)
        box_obj(f"{name}_FaceB", (0.0,  sy / 2.0 + 0.004, 0.0), (sx - inset, 0.014, sz - inset), face_mat, bevel=0.004, parent=sg)
    else:
        box_obj(f"{name}_FaceR", ( sx / 2.0 + 0.004, 0.0, 0.0), (0.014, sy - inset, sz - inset), face_mat, bevel=0.004, parent=sg)
        box_obj(f"{name}_FaceL", (-sx / 2.0 - 0.004, 0.0, 0.0), (0.014, sy - inset, sz - inset), face_mat, bevel=0.004, parent=sg)
    return sg


def cyl_obj(
    name,
    location,
    radius,
    depth,
    mat,
    vertices=20,
    rotation=(0.0, 0.0, 0.0),
    parent=None,
    radius2=None,
    smooth=True,
    bevel=0.0,
):
    bm = bmesh.new()
    r2 = radius if radius2 is None else radius2
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=vertices, radius1=radius, radius2=r2, depth=depth)
    obj = create_mesh_object(name, bm, mat, location=location, rotation=rotation, parent=parent, smooth=smooth)
    if bevel > 0.0:
        apply_bevel(obj, width=bevel, segments=2)
    return obj


def sphere_obj(name, location, scale, mat, subdivisions=3, rotation=(0.0, 0.0, 0.0), parent=None, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=1.0)
    if isinstance(scale, (int, float)):
        scale = (scale, scale, scale)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    return create_mesh_object(name, bm, mat, location=location, rotation=rotation, parent=parent, smooth=smooth)


def extruded_rounded_poly(name, pts_2d, z_bottom, z_top, mat, parent=None, bevel=0.025, bevel_segments=3, uv_scale=1.0):
    bm = bmesh.new()
    bottom_verts = [bm.verts.new((x, y, z_bottom)) for (x, y) in pts_2d]
    top_verts = [bm.verts.new((x, y, z_top)) for (x, y) in pts_2d]
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(reversed(bottom_verts)))
    bm.faces.new(top_verts)
    n = len(pts_2d)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([bottom_verts[i], bottom_verts[j], top_verts[j], top_verts[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    uv_layer = bm.loops.layers.uv.new("UVMap")
    for face in bm.faces:
        fn = face.normal
        for loop in face.loops:
            co = loop.vert.co
            if abs(fn.z) > 0.6:
                loop[uv_layer].uv = (co.x * uv_scale * 0.125 + 0.5, co.y * uv_scale * 0.125 + 0.5)
            else:
                loop[uv_layer].uv = ((co.x + co.y) * uv_scale * 0.125, co.z * uv_scale)

    obj = create_mesh_object(name, bm, mat, parent=parent, smooth=False)
    if bevel > 0.0:
        apply_bevel(obj, width=bevel, segments=bevel_segments)
    return obj


def rounded_rect_points(x0, y0, x1, y1, r_bl=0.0, r_br=0.0, r_tr=0.0, r_tl=0.0, arc_steps=10):
    pts = []

    def add_corner(cx, cy, r, a0, a1):
        if r <= 1e-4:
            pts.append((cx, cy))
            return
        for k in range(arc_steps + 1):
            a = a0 + (a1 - a0) * (k / arc_steps)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))

    add_corner(x0 + r_bl, y0 + r_bl, r_bl, math.pi, 1.5 * math.pi)
    add_corner(x1 - r_br, y0 + r_br, r_br, 1.5 * math.pi, 2.0 * math.pi)
    add_corner(x1 - r_tr, y1 - r_tr, r_tr, 0.0, 0.5 * math.pi)
    add_corner(x0 + r_tl, y1 - r_tl, r_tl, 0.5 * math.pi, math.pi)
    return pts


def tube_curve(name, points, radius, mat, parent=None, bevel_res=3, radii=None):
    curve_data = bpy.data.curves.new(name=name, type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = bevel_res
    curve_data.use_fill_caps = True
    spline = curve_data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for i, pt in enumerate(points):
        spline.points[i].co = (pt[0], pt[1], pt[2], 1.0)
        if radii is not None:
            spline.points[i].radius = radii[i]
    obj = bpy.data.objects.new(name, curve_data)
    link_obj(obj, parent)
    obj.data.materials.append(mat)
    return obj


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


# ---------------------------------------------------------------------------
# Procedural Texture Primitives & Material Factory
# ---------------------------------------------------------------------------
def numpy_to_blender_image(name, rgba_srgb_arr):
    h, w, _ = rgba_srgb_arr.shape
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=True)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(rgba_srgb_arr.ravel().astype(np.float32))
    img.pack()
    return img


def draw_rounded_rect(img, x0, y0, x1, y1, r, color):
    h, w, _ = img.shape
    yy, xx = np.mgrid[0:h, 0:w]
    ix0, iy0, ix1, iy1 = x0 * w, y0 * h, x1 * w, y1 * h
    rad = r * min(w, h)
    dx = np.maximum(np.maximum(ix0 + rad - xx, xx - (ix1 - rad)), 0.0)
    dy = np.maximum(np.maximum(iy0 + rad - yy, yy - (iy1 - rad)), 0.0)
    dist = np.sqrt(dx * dx + dy * dy) - rad
    alpha = np.clip(0.5 - dist * 0.85, 0.0, 1.0)
    for c in range(3):
        img[..., c] = img[..., c] * (1.0 - alpha) + color[c] * alpha
    img[..., 3] = 1.0


def draw_circle(img, cx, cy, r, color):
    h, w, _ = img.shape
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt((xx - cx * w) ** 2 + (yy - cy * h) ** 2) - r * min(w, h)
    alpha = np.clip(0.5 - dist * 0.85, 0.0, 1.0)
    for c in range(3):
        img[..., c] = img[..., c] * (1.0 - alpha) + color[c] * alpha
    img[..., 3] = 1.0


def make_cjk_sign_image(
    name,
    text,
    bg_hex="#6e1418",
    fg_hex="#ffdf66",
    border_hex="#f0b830",
    width=512,
    height=160,
    vertical=False,
    font_style="serif",
):
    """Render museum-grade anti-aliased Chinese signboard via compiled macOS CoreText tool."""
    tool = PROJECT_DIR / "tools" / "render_sign_text"
    fd, tmp_path = tempfile.mkstemp(prefix=f"{name}_", suffix=".png")
    os.close(fd)
    try:
        subprocess.run(
            [
                str(tool),
                tmp_path,
                str(width),
                str(height),
                text,
                bg_hex,
                fg_hex,
                border_hex,
                "1" if vertical else "0",
                font_style,
            ],
            check=True,
        )
        img = bpy.data.images.load(tmp_path)
        img.name = name
        img.colorspace_settings.name = "sRGB"
        img.pack()
        return img
    finally:
        try:
            os.remove(tmp_path)
        except OSError:
            pass


def make_metro_logo_image(name, symbol, bg_hex="#d11c29", fg_hex="#ffffff", border_hex="#f7f7fa"):
    """Render a crisp regional Metro emblem badge (e.g., 'M', 'S', 'C', 'W', 'H', 'T', 'Q', 'X')."""
    return make_cjk_sign_image(
        name=name,
        text=symbol,
        bg_hex=bg_hex,
        fg_hex=fg_hex,
        border_hex=border_hex,
        width=256,
        height=256,
        vertical=False,
        font_style="sans",
    )


def build_tree_generic(name, location, scale, trunk_mat, canopy_mats, M, parent, bloom_mat=None, seed=1, style="round"):
    """Build rich stylized city trees: 'round' (broadleaf/cherry/osmanthus/maple), 'willow', 'bamboo', or 'pine'."""
    rng = random.Random(seed)
    tg = make_empty(name, location=location, parent=parent)
    box_obj(f"{name}_Pit",  (0.0, 0.0, 0.032), (0.50 * scale, 0.50 * scale, 0.064), M["planter_stone"], bevel=0.012, parent=tg)
    box_obj(f"{name}_Soil", (0.0, 0.0, 0.042), (0.38 * scale, 0.38 * scale, 0.056), M["soil_dark"], bevel=0.006, parent=tg)

    if style == "bamboo":
        # Graceful Chengdu emerald bamboo culm grove!
        culms = [(-0.11, -0.08, 1.48), (0.09, -0.06, 1.68), (-0.03, 0.10, 1.56), (0.12, 0.09, 1.32), (-0.13, 0.06, 1.24)]
        for i, (cx, cy, ch) in enumerate(culms):
            cyl_obj(f"{name}_Culm_{i}", (cx * scale, cy * scale, ch * 0.5 * scale), 0.028 * scale, ch * scale, trunk_mat, vertices=10, radius2=0.020 * scale, parent=tg)
            for nk in (0.35, 0.65, 0.90):
                cyl_obj(f"{name}_Node_{i}_{nk:.2f}", (cx * scale, cy * scale, ch * nk * scale), 0.033 * scale, 0.018 * scale, canopy_mats[0], vertices=10, parent=tg)
        clusters = [
            (0.00, 0.00, 1.56, 0.34), (-0.22, -0.10, 1.38, 0.28), (0.24, 0.06, 1.44, 0.28),
            (0.06, 0.20, 1.28, 0.25), (-0.16, 0.16, 1.18, 0.24), (0.12, -0.18, 1.16, 0.23),
        ]
        for ci, (bx, by, bz, r) in enumerate(clusters):
            sphere_obj(f"{name}_Leaf_{ci}", (bx * scale, by * scale, bz * scale), (r * scale * 1.18, r * scale * 1.12, r * scale * 0.66), canopy_mats[ci % len(canopy_mats)], subdivisions=2, parent=tg)
        return tg

    if style == "willow":
        # Romantic Jiangnan / West Lake / Daming Lake weeping willow!
        cyl_obj(f"{name}_Trunk", (0.0, 0.0, 0.44 * scale), 0.088 * scale, 0.88 * scale, trunk_mat, vertices=12, radius2=0.060 * scale, parent=tg)
        for ci, (bx, by, bz, r) in enumerate(((0.0, 0.0, 1.34, 0.40), (0.24, -0.12, 1.22, 0.30), (-0.24, 0.14, 1.24, 0.30), (0.06, 0.22, 1.20, 0.28))):
            sphere_obj(f"{name}_Crown_{ci}", (bx * scale, by * scale, bz * scale), (r * scale * 1.12, r * scale * 1.12, r * scale * 0.82), canopy_mats[ci % len(canopy_mats)], subdivisions=2, parent=tg)
        for fi in range(10):
            ang = (fi / 10.0) * 2.0 * math.pi + rng.uniform(-0.1, 0.1)
            rad = rng.uniform(0.28, 0.42) * scale
            fx, fy = math.cos(ang) * rad, math.sin(ang) * rad
            pts = [(fx * 0.55, fy * 0.55, 1.28 * scale), (fx * 0.95, fy * 0.95, 0.98 * scale), (fx * 1.02, fy * 1.02, 0.56 * scale)]
            tube_curve(f"{name}_Frond_{fi}", pts, 0.026 * scale, canopy_mats[fi % len(canopy_mats)], parent=tg, bevel_res=2)
        return tg

    if style == "pine":
        # Layered coastal pine (Qingdao / mountain city)!
        cyl_obj(f"{name}_Trunk", (0.0, 0.0, 0.48 * scale), 0.082 * scale, 0.96 * scale, trunk_mat, vertices=12, radius2=0.048 * scale, parent=tg)
        for ti, (tz, r1, r2, th) in enumerate(((0.88, 0.46, 0.16, 0.36), (1.16, 0.38, 0.12, 0.34), (1.42, 0.28, 0.04, 0.32))):
            cyl_obj(f"{name}_Tier_{ti}", (0.0, 0.0, tz * scale), r1 * scale, th * scale, canopy_mats[ti % len(canopy_mats)], vertices=16, radius2=r2 * scale, parent=tg)
        return tg

    # Default 'round': sculpted broadleaf / cherry blossom / golden ginkgo / red maple / osmanthus!
    cyl_obj(f"{name}_Trunk", (0.0, 0.0, 0.44 * scale), 0.088 * scale, 0.88 * scale, trunk_mat, vertices=12, radius2=0.058 * scale, parent=tg)
    branches = [
        [(0.0, 0.0, 0.74 * scale), ( 0.24 * scale, -0.10 * scale, 1.08 * scale)],
        [(0.0, 0.0, 0.78 * scale), (-0.24 * scale,  0.12 * scale, 1.12 * scale)],
    ]
    for bi, pts in enumerate(branches):
        tube_curve(f"{name}_Branch_{bi}", pts, 0.036 * scale, trunk_mat, parent=tg, bevel_res=3)
    canopy = [
        ( 0.00,  0.00, 1.36, 0.42), ( 0.30, -0.12, 1.20, 0.33), (-0.28,  0.14, 1.24, 0.34),
        ( 0.12,  0.26, 1.22, 0.30), (-0.20, -0.22, 1.16, 0.28), ( 0.04, -0.04, 1.56, 0.29),
    ]
    for ci, (cx, cy, cz, r) in enumerate(canopy):
        sphere_obj(f"{name}_Canopy_{ci}", (cx * scale, cy * scale, cz * scale), (r * scale * 1.12, r * scale * 1.06, r * scale * 0.86), canopy_mats[ci % len(canopy_mats)], subdivisions=2, parent=tg)
    if bloom_mat is not None:
        for bi, (bx, by, bz, r) in enumerate((
            (0.28, -0.32, 1.40, 0.13), (-0.28, -0.28, 1.32, 0.12), (0.44, -0.04, 1.24, 0.13),
            (-0.40, 0.18, 1.30, 0.13), (0.04, -0.02, 1.72, 0.13), (0.20, 0.34, 1.32, 0.12),
        )):
            sphere_obj(f"{name}_Bloom_{bi}", (bx * scale, by * scale, bz * scale), (r * scale, r * scale, r * 0.85 * scale), bloom_mat, subdivisions=2, parent=tg)
    return tg


def make_mat(
    name,
    color_lin,
    roughness=0.55,
    metallic=0.0,
    emission_color=None,
    emission_strength=0.0,
    specular=0.40,
    coat=0.0,
    image=None,
    image_emission=False,
):
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    mat.diffuse_color = (*color_lin, 1.0)
    set_input(bsdf, ("Base Color",), (*color_lin, 1.0))
    set_input(bsdf, ("Roughness",), roughness)
    set_input(bsdf, ("Metallic",), metallic)
    set_input(bsdf, ("Specular IOR Level", "Specular"), specular)
    if coat > 0.0:
        set_input(bsdf, ("Coat Weight", "Clearcoat"), coat)
        set_input(bsdf, ("Coat Roughness", "Clearcoat Roughness"), 0.14)

    if image is not None:
        tex_node = nodes.new("ShaderNodeTexImage")
        tex_node.image = image
        tex_node.location = (-360, 220)
        links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
        if image_emission:
            em_sock = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
            if em_sock is not None:
                links.new(tex_node.outputs["Color"], em_sock)
                set_input(bsdf, ("Emission Strength",), emission_strength)
    elif emission_color is not None and emission_strength > 0.0:
        set_input(bsdf, ("Emission Color", "Emission"), (*emission_color, 1.0))
        set_input(bsdf, ("Emission Strength",), emission_strength)
    return mat


def generate_common_textures(seed=42, sidewalk_tint=(0.80, 0.81, 0.84)):
    """Generate shared tactile asphalt, sidewalk pavers, colorful vending drinks & metro map textures."""
    textures = {}
    rng = np.random.default_rng(seed)

    # Asphalt
    w, h = 512, 512
    noise = rng.normal(0.0, 0.015, (h, w))
    grain = (noise + np.roll(noise, 1, 0) + np.roll(noise, -1, 0) + np.roll(noise, 1, 1) + np.roll(noise, -1, 1)) / 5.0
    asphalt = np.zeros((h, w, 4), dtype=np.float32)
    asphalt[..., 0] = np.clip(0.265 + grain, 0.18, 0.34)
    asphalt[..., 1] = np.clip(0.295 + grain, 0.21, 0.37)
    asphalt[..., 2] = np.clip(0.350 + grain * 1.1, 0.25, 0.43)
    asphalt[..., 3] = 1.0
    textures["asphalt"] = numpy_to_blender_image("Tex_Asphalt", asphalt)

    # Sidewalk paver grid
    sw = np.zeros((h, w, 4), dtype=np.float32)
    sw_noise = rng.normal(0.0, 0.008, (h, w))
    for c in range(3):
        sw[..., c] = np.clip(sidewalk_tint[c] + sw_noise, 0.65, 0.92)
    sw[..., 3] = 1.0
    for step in range(0, 512, 64):
        sw[step:step+2, :, :3] *= 0.92
        sw[:, step:step+2, :3] *= 0.92
    textures["sidewalk"] = numpy_to_blender_image("Tex_Sidewalk", sw)

    # Colorful drink-row vending display
    w, h = 256, 256
    vend = np.zeros((h, w, 4), dtype=np.float32)
    vend[..., :3] = (0.14, 0.18, 0.25)
    vend[..., 3] = 1.0
    draw_rounded_rect(vend, 0.06, 0.06, 0.94, 0.94, 0.04, (0.84, 0.90, 0.95))
    bottle_cols = [
        (0.88, 0.22, 0.24), (0.18, 0.68, 0.36), (0.16, 0.56, 0.92), (0.96, 0.72, 0.18),
        (0.92, 0.42, 0.64), (0.14, 0.72, 0.68), (0.95, 0.48, 0.16), (0.45, 0.36, 0.86),
    ]
    for row_i, y_bot in enumerate((0.68, 0.40, 0.13)):
        draw_rounded_rect(vend, 0.08, y_bot - 0.03, 0.92, y_bot, 0.005, (0.25, 0.30, 0.38))
        for col_i in range(5):
            bx0 = 0.12 + col_i * 0.16
            bcol = bottle_cols[(row_i * 3 + col_i) % len(bottle_cols)]
            draw_rounded_rect(vend, bx0, y_bot + 0.01, bx0 + 0.11, y_bot + 0.19, 0.02, bcol)
            draw_rounded_rect(vend, bx0 + 0.025, y_bot + 0.18, bx0 + 0.085, y_bot + 0.22, 0.01, (0.96, 0.96, 0.98))
    textures["vending_drinks"] = numpy_to_blender_image("Tex_Vending_Drinks", vend)

    # Illuminated City Metro Transit Map
    w, h = 384, 256
    tmap = np.zeros((h, w, 4), dtype=np.float32)
    tmap[..., :3] = (0.12, 0.17, 0.28)
    tmap[..., 3] = 1.0
    draw_rounded_rect(tmap, 0.04, 0.06, 0.96, 0.94, 0.05, (0.93, 0.95, 0.98))
    draw_rounded_rect(tmap, 0.07, 0.78, 0.93, 0.90, 0.03, (0.82, 0.16, 0.22))
    draw_rounded_rect(tmap, 0.12, 0.82, 0.45, 0.86, 0.015, (0.98, 0.98, 0.99))
    draw_rounded_rect(tmap, 0.10, 0.56, 0.90, 0.61, 0.01, (0.10, 0.66, 0.38))
    draw_rounded_rect(tmap, 0.14, 0.36, 0.86, 0.41, 0.01, (0.92, 0.52, 0.14))
    draw_rounded_rect(tmap, 0.34, 0.14, 0.39, 0.72, 0.01, (0.14, 0.58, 0.92))
    draw_rounded_rect(tmap, 0.62, 0.14, 0.67, 0.72, 0.01, (0.84, 0.18, 0.24))
    draw_rounded_rect(tmap, 0.16, 0.20, 0.84, 0.25, 0.01, (0.48, 0.24, 0.74))
    for cx, cy in ((0.365, 0.585), (0.645, 0.585), (0.365, 0.385), (0.645, 0.385), (0.645, 0.225)):
        draw_circle(tmap, cx, cy, 0.045, (0.12, 0.16, 0.24))
        draw_circle(tmap, cx, cy, 0.025, (1.0, 1.0, 1.0))
    textures["transit_map"] = numpy_to_blender_image("Tex_Transit_Map", tmap)

    return textures


def create_base_materials(textures, soil_mid_hex="#c88044", soil_dark_hex="#68564c", night_mode=False):
    """Create the core standardized material dictionary matching the WebApp emissive/weather contract."""
    em_win = 2.2 if night_mode else 0.08
    em_cbd = 2.6 if night_mode else 0.05

    M = {
        "soil_dark": make_mat("Mat_Soil_Dark", hex_col(soil_dark_hex), roughness=0.90, specular=0.12),
        "soil_mid": make_mat("Mat_Soil_Mid", hex_col(soil_mid_hex), roughness=0.86, specular=0.14),
        "pebble_light": make_mat("Mat_Pebble_Light", hex_col("#e6d8c5"), roughness=0.75, specular=0.18),
        "pebble_warm": make_mat("Mat_Pebble_Warm", hex_col("#c4ae94"), roughness=0.78, specular=0.15),
        "sidewalk": make_mat("Mat_Sidewalk", hex_col("#d2d6de"), roughness=0.76, specular=0.22, image=textures["sidewalk"]),
        "curb": make_mat("Mat_Curb", hex_col("#b4bac6"), roughness=0.78, specular=0.20),
        "road": make_mat("Mat_Road_Asphalt", hex_col("#404856"), roughness=0.18 if night_mode else 0.82, specular=0.80 if night_mode else 0.22, coat=0.60 if night_mode else 0.0, image=textures["asphalt"]),
        "road_paint": make_mat("Mat_Road_Paint", hex_col("#f3f5f9"), roughness=0.62, specular=0.20),
        "lawn_green": make_mat("Mat_Lawn_Green", hex_col("#4c9e47"), roughness=0.76, specular=0.14),

        # Shared architectural metals & glass (contract names for WebApp!)
        "pa_steel": make_mat("Mat_PA_Steel", hex_col("#e2e7ef"), roughness=0.30, metallic=0.60, specular=0.62),
        "pa_steel_dark": make_mat("Mat_PA_Steel_Dark", hex_col("#8b98a8"), roughness=0.38, metallic=0.55),
        "pa_glass": make_mat("Mat_PA_Glass", hex_col("#2a5f88"), roughness=0.15, metallic=0.20, specular=0.78, coat=0.48),
        "bamboo_glass": make_mat("Mat_Bamboo_Glass", hex_col("#366c91"), roughness=0.14, metallic=0.22, specular=0.80, coat=0.52),
        "bamboo_grid": make_mat("Mat_Bamboo_Grid", hex_col("#eef2f6"), roughness=0.34, metallic=0.36, specular=0.52),
        "bamboo_crown": make_mat("Mat_Bamboo_Crown", hex_col("#bfe3f5"), roughness=0.20, metallic=0.25, emission_color=hex_col("#66d9ff"), emission_strength=2.6 if night_mode else 0.14),

        # Dynamic Light Show LEDs
        "cbd_led_cyan": make_mat("Mat_CBD_LED_Cyan", hex_col("#a6d8ee") if not night_mode else hex_col("#33d6ff"), roughness=0.22, metallic=0.28, emission_color=hex_col("#33d6ff"), emission_strength=em_cbd),
        "cbd_led_gold": make_mat("Mat_CBD_LED_Gold", hex_col("#d9cfba") if not night_mode else hex_col("#ffc845"), roughness=0.22, metallic=0.28, emission_color=hex_col("#ffc845"), emission_strength=em_cbd),
        "cbd_led_magenta": make_mat("Mat_CBD_LED_Magenta", hex_col("#d4c0d8") if not night_mode else hex_col("#ff3d9e"), roughness=0.22, metallic=0.28, emission_color=hex_col("#ff3d9e"), emission_strength=em_cbd),

        # Windows & Interiors
        "window_dark": make_mat("Mat_Window_Dark", hex_col("#26415c"), roughness=0.18, specular=0.60, coat=0.30),
        "window_lit_warm": make_mat("Mat_Window_Lit_Warm", hex_col("#f5d27a"), roughness=0.25, emission_color=hex_col("#ffd870"), emission_strength=em_win),
        "window_lit_soft": make_mat("Mat_Window_Lit_Soft", hex_col("#f7e3a8"), roughness=0.28, emission_color=hex_col("#ffe59e"), emission_strength=em_win * 0.85),
        "podium_glass": make_mat("Mat_Konbini_Glass", hex_col("#f5e8c4"), roughness=0.20, emission_color=hex_col("#ffe6a3"), emission_strength=1.8 if night_mode else 0.14),
        "shop_interior": make_mat("Mat_Ramen_Shoji", hex_col("#f7d486"), roughness=0.36, emission_color=hex_col("#ffbc4d"), emission_strength=2.2 if night_mode else 0.18),
        "lantern_red": make_mat("Mat_Lantern_Red", hex_col("#eb3426"), roughness=0.36, emission_color=hex_col("#ff5226"), emission_strength=2.8 if night_mode else 0.28),
        "stool_red": make_mat("Mat_Stool_Red", hex_col("#d9322b"), roughness=0.40),

        # Viaduct, Metro & Street Hardware
        "viaduct_concrete": make_mat("Mat_Viaduct_Concrete", hex_col("#c9c6bf"), roughness=0.80, specular=0.18),
        "viaduct_dark": make_mat("Mat_Viaduct_Dark", hex_col("#8f8d88"), roughness=0.82, specular=0.14),
        "metal_dark": make_mat("Mat_Metal_Dark", hex_col("#252c38"), roughness=0.40, metallic=0.50),
        "metal_light": make_mat("Mat_Metal_Light", hex_col("#dce1e8"), roughness=0.32, metallic=0.40),
        "guardrail_white": make_mat("Mat_Guardrail_White", hex_col("#eff2f7"), roughness=0.38, metallic=0.15),
        "planter_stone": make_mat("Mat_Planter_Stone", hex_col("#c8ccd4"), roughness=0.72),
        "ac_white": make_mat("Mat_AC_White", hex_col("#e2e5ea"), roughness=0.50),
        "wood_dark": make_mat("Mat_Wood_Dark", hex_col("#472b1c"), roughness=0.66),
        "tree_bark": make_mat("Mat_Tree_Bark", hex_col("#6b4a34"), roughness=0.84, specular=0.14),
        "foliage_green": make_mat("Mat_Foliage_Green", hex_col("#2d7a36"), roughness=0.66),
        "foliage_light": make_mat("Mat_Foliage_Light", hex_col("#4da844"), roughness=0.64),
        "transit_map": make_mat("Mat_Transit_Map", hex_col("#eef2f8"), roughness=0.24, emission_strength=1.8 if night_mode else 0.16, image=textures["transit_map"], image_emission=True),
        "vending_display": make_mat("Mat_Vending_Display", hex_col("#e8f0f7"), roughness=0.22, emission_strength=1.35 if night_mode else 0.14, image=textures["vending_drinks"], image_emission=True),

        # Lights & Signals
        "lamp_glow": make_mat("Mat_Lamp_Glow", hex_col("#fff3d4"), roughness=0.18, emission_color=hex_col("#ffecb8"), emission_strength=3.6 if night_mode else 0.30),
        "traffic_green": make_mat("Mat_Traffic_Green", hex_col("#24f08a"), roughness=0.18, emission_color=hex_col("#24ff92"), emission_strength=3.2 if night_mode else 1.6),
        "traffic_red": make_mat("Mat_Traffic_Red", hex_col("#f02b2b"), roughness=0.18, emission_color=hex_col("#ff2e2e"), emission_strength=0.10),
        "taxi_sign_green": make_mat("Mat_Taxi_Sign_Green", hex_col("#24e888"), roughness=0.18, emission_color=hex_col("#24ff92"), emission_strength=2.4 if night_mode else 0.9),

        # Vehicles
        "car_glass": make_mat("Mat_Car_Glass", hex_col("#182436"), roughness=0.12, coat=0.50),
        "car_white": make_mat("Mat_Car_White", hex_col("#f5f7fa"), roughness=0.26, coat=0.50),
        "car_headlight": make_mat("Mat_Car_Headlight", hex_col("#fff5d4"), roughness=0.15, emission_color=hex_col("#fff0ba"), emission_strength=3.2 if night_mode else 0.20),
        "car_taillight": make_mat("Mat_Car_Taillight", hex_col("#eb1e1e"), roughness=0.18, emission_color=hex_col("#ff2424"), emission_strength=2.4 if night_mode else 0.12),
        "train_body": make_mat("Mat_Train_Body", hex_col("#f2f4f7"), roughness=0.28, metallic=0.15, coat=0.30),
        "train_roof": make_mat("Mat_Train_Roof", hex_col("#9ea5ae"), roughness=0.45, metallic=0.25),
        "train_window": make_mat("Mat_Train_Window", hex_col("#f5e8ba") if night_mode else hex_col("#243547"), roughness=0.16, emission_color=hex_col("#ffeaad"), emission_strength=1.8 if night_mode else 0.05),

        # Pedestrians & Umbrellas
        "skin": make_mat("Mat_Skin", hex_col("#f2c2a2"), roughness=0.58),
        "hair": make_mat("Mat_Hair", hex_col("#221e24"), roughness=0.68),
        "coat_blue": make_mat("Mat_Coat_Blue", hex_col("#2268cf"), roughness=0.60),
        "coat_coral": make_mat("Mat_Coat_Red", hex_col("#e64949"), roughness=0.60),
        "coat_mint": make_mat("Mat_Coat_Teal", hex_col("#24a38c"), roughness=0.60),
        "coat_white": make_mat("Mat_Coat_Cream", hex_col("#f0efe8"), roughness=0.60),
        "coat_violet": make_mat("Mat_Coat_Purple", hex_col("#764ec2"), roughness=0.60),
        "umb_red": make_mat("Mat_Umbrella_Red", hex_col("#e03142"), roughness=0.36, coat=0.25),
        "umb_yellow": make_mat("Mat_Umbrella_Yellow", hex_col("#f5c22c"), roughness=0.36, coat=0.25),
        "umb_cyan": make_mat("Mat_Umbrella_Blue", hex_col("#22a8e6"), roughness=0.36, coat=0.25),
        "umb_pink": make_mat("Mat_Umbrella_Pink", hex_col("#f05998"), roughness=0.36, coat=0.25),

        # Clouds
        "cloud": make_mat("Mat_Cloud", hex_col("#3a4478") if night_mode else hex_col("#faf8f5"), roughness=0.88, specular=0.08),
    }
    return M


# ---------------------------------------------------------------------------
# Standardized Floating Base, Roads, Viaduct, Train, Cars, Pedestrians & Clouds
# ---------------------------------------------------------------------------
def build_standard_base_and_roads(root, M, seed=100, bush_accent_mat=None):
    base_group = make_empty("Base_And_Roads", parent=root)
    S, R = 4.0, 0.58

    pts_bot = rounded_rect_points(-S, -S, S, S, R, R, R, R, arc_steps=12)
    extruded_rounded_poly("Base_Soil_Bottom", pts_bot, -0.84, -0.37, M["soil_dark"], parent=base_group, bevel=0.045, bevel_segments=3)

    pts_mid = rounded_rect_points(-S + 0.008, -S + 0.008, S - 0.008, S - 0.008, R, R, R, R, arc_steps=12)
    extruded_rounded_poly("Base_Soil_Mid", pts_mid, -0.38, -0.13, M["soil_mid"], parent=base_group, bevel=0.025, bevel_segments=2)

    pts_road = rounded_rect_points(-S + 0.014, -S + 0.014, S - 0.014, S - 0.014, R, R, R, R, arc_steps=12)
    extruded_rounded_poly("Base_Road_Asphalt", pts_road, -0.14, -0.04, M["road"], parent=base_group, bevel=0.015, bevel_segments=2, uv_scale=2.2)

    pts_sw_main = rounded_rect_points(-S - 0.02, -1.18, 1.30, S + 0.02, r_bl=0.0, r_br=0.14, r_tr=0.0, r_tl=R, arc_steps=10)
    extruded_rounded_poly("Sidewalk_Main_Plaza", pts_sw_main, -0.145, 0.0, M["sidewalk"], parent=base_group, bevel=0.018, bevel_segments=2, uv_scale=2.0)

    pts_sw_fl = rounded_rect_points(-S - 0.02, -S - 0.02, 1.30, -2.78, r_bl=R, r_br=0.0, r_tr=0.14, r_tl=0.0, arc_steps=10)
    extruded_rounded_poly("Sidewalk_Front_Left", pts_sw_fl, -0.145, 0.0, M["sidewalk"], parent=base_group, bevel=0.018, bevel_segments=2, uv_scale=2.0)

    pts_sw_fr = rounded_rect_points(2.90, -S - 0.02, S + 0.02, S + 0.02, r_bl=0.0, r_br=R, r_tr=R, r_tl=0.0, arc_steps=10)
    extruded_rounded_poly("Sidewalk_Front_Right", pts_sw_fr, -0.145, 0.0, M["sidewalk"], parent=base_group, bevel=0.018, bevel_segments=2, uv_scale=2.0)

    box_obj("Lip_RoadA_Left",   (-3.98, -1.98, -0.095), (0.08, 1.62, 0.10), M["sidewalk"], bevel=0.015, parent=base_group)
    box_obj("Lip_RoadB_Bottom", ( 2.10, -3.98, -0.095), (1.62, 0.08, 0.10), M["sidewalk"], bevel=0.015, parent=base_group)
    box_obj("Lip_RoadB_Top",    ( 2.10,  3.98, -0.095), (1.62, 0.08, 0.10), M["sidewalk"], bevel=0.015, parent=base_group)

    # Raised Boulevard Curb Planter Strip along front-left sidewalk
    box_obj("Greenbelt_Curb", (-0.64, -3.68, 0.032), (2.28, 0.34, 0.064), M["planter_stone"], bevel=0.012, parent=base_group)
    box_obj("Greenbelt_Lawn", (-0.64, -3.68, 0.048), (2.16, 0.24, 0.048), M["lawn_green"], bevel=0.008, parent=base_group)
    accent = bush_accent_mat or M["foliage_light"]
    for idx, (sx, r, smat) in enumerate((
        (-1.45, 0.095, M["foliage_green"]), (-1.28, 0.078, accent),
        (-0.85, 0.090, M["foliage_green"]), (-0.70, 0.070, accent),
        (-0.22, 0.095, M["foliage_green"]), (-0.06, 0.072, accent),
        ( 0.24, 0.085, M["foliage_light"]),
    )):
        sphere_obj(f"Greenbelt_Bush_{idx}", (sx, -3.68, 0.115), (r * 1.15, r * 0.92, r * 0.80), smat, subdivisions=2, parent=base_group)

    # Road markings
    z_paint = -0.036
    for i in range(6):
        box_obj(f"CrosswalkA_{i}", (0.62, -2.58 + i * 0.24, z_paint), (0.88, 0.125, 0.008), M["road_paint"], bevel=0.002, parent=base_group)
    for i in range(6):
        box_obj(f"CrosswalkB_{i}", (1.50 + i * 0.24, -0.55, z_paint), (0.125, 0.88, 0.008), M["road_paint"], bevel=0.002, parent=base_group)
    for idx, cx in enumerate((-3.45, -2.55, -1.65, -0.75)):
        box_obj(f"LaneDashA_{idx}", (cx, -1.98, z_paint), (0.42, 0.065, 0.007), M["road_paint"], bevel=0.002, parent=base_group)
    for idx, cy in enumerate((0.55, 1.45, 2.35, 3.25)):
        box_obj(f"LaneDashB_{idx}", (2.10, cy, z_paint), (0.065, 0.42, 0.007), M["road_paint"], bevel=0.002, parent=base_group)

    # Organic pebbles
    rng = random.Random(seed)
    pebble_idx = 0
    front_left_specs = [
        (-3.35, -0.34, 0.13, 0.065, True), (-3.05, -0.46, 0.05, 0.038, False),
        (-2.35, -0.64, 0.11, 0.058, True), (-1.42, -0.39, 0.095, 0.052, True),
        (-0.20, -0.68, 0.08, 0.048, False), (0.42, -0.62, 0.12, 0.062, True),
        (0.74, -0.50, 0.045, 0.034, True), (1.92, -0.56, 0.085, 0.050, False),
        (2.65, -0.37, 0.115, 0.058, True), (2.90, -0.64, 0.055, 0.038, True),
    ]
    for px, pz, rx, rz, is_light in front_left_specs:
        sphere_obj(f"Soil_Pebble_{pebble_idx}", (px, -S - 0.005, pz), (rx, 0.055, rz), M["pebble_light"] if is_light else M["pebble_warm"], subdivisions=2, parent=base_group)
        pebble_idx += 1
    front_right_specs = [
        (-2.95, -0.58, 0.11, 0.060, True), (-2.60, -0.42, 0.05, 0.036, False),
        (-1.55, -0.37, 0.12, 0.062, True), (-1.28, -0.52, 0.055, 0.038, True),
        (-0.12, -0.66, 0.095, 0.052, False), (0.85, -0.44, 0.085, 0.048, True),
        (1.88, -0.60, 0.11, 0.055, True), (2.78, -0.36, 0.09, 0.050, False),
        (3.12, -0.55, 0.055, 0.038, True),
    ]
    for py, pz, ry, rz, is_light in front_right_specs:
        sphere_obj(f"Soil_Pebble_{pebble_idx}", (S + 0.005, py, pz), (0.055, ry, rz), M["pebble_light"] if is_light else M["pebble_warm"], subdivisions=2, parent=base_group)
        pebble_idx += 1
    for side in ("x_neg", "y_pos"):
        for _ in range(7):
            pos = rng.uniform(-3.1, 3.1)
            pz = rng.uniform(-0.68, -0.34)
            r_maj = rng.uniform(0.05, 0.12)
            rz = r_maj * rng.uniform(0.48, 0.62)
            mat_p = M["pebble_light"] if rng.random() > 0.4 else M["pebble_warm"]
            loc = (-S - 0.005, pos, pz) if side == "x_neg" else (pos, S + 0.005, pz)
            sc = (0.05, r_maj, rz) if side == "x_neg" else (r_maj, 0.05, rz)
            sphere_obj(f"Soil_Pebble_{pebble_idx}", loc, sc, mat_p, subdivisions=2, parent=base_group)
            pebble_idx += 1

    return base_group


def build_elevated_metro(root, M, stripe_mat, portal_accent_mat, flower_mats=None, seed=101):
    """Standard elevated city metro viaduct + sloped-nose 3-car train with gangways & portal arches."""
    vg = make_empty("Railway_Viaduct", parent=root)
    vy = 3.06
    deck_z = 1.62
    deck_w = 0.86

    box_obj("Viaduct_Deck_Base", (0.10, vy, deck_z), (7.74, deck_w, 0.24), M["viaduct_concrete"], bevel=0.025, parent=vg)
    box_obj("Viaduct_Wall_Front", (0.10, vy - deck_w / 2.0 + 0.045, deck_z + 0.175), (7.74, 0.09, 0.17), M["viaduct_concrete"], bevel=0.015, parent=vg)
    box_obj("Viaduct_Wall_Back",  (0.10, vy + deck_w / 2.0 - 0.045, deck_z + 0.175), (7.74, 0.09, 0.17), M["viaduct_concrete"], bevel=0.015, parent=vg)
    box_obj("Viaduct_Ballast", (0.10, vy, deck_z + 0.125), (7.70, deck_w - 0.18, 0.05), M["viaduct_dark"], bevel=0.005, parent=vg)

    # End portal frames
    for idx, px in enumerate((-3.68, 3.84)):
        box_obj(f"Viaduct_PortalL_{idx}", (px, vy - deck_w / 2.0 + 0.05, deck_z + 0.56), (0.075, 0.085, 0.84), M["metal_light"], bevel=0.012, parent=vg)
        box_obj(f"Viaduct_PortalR_{idx}", (px, vy + deck_w / 2.0 - 0.05, deck_z + 0.56), (0.075, 0.085, 0.84), M["metal_light"], bevel=0.012, parent=vg)
        box_obj(f"Viaduct_PortalTop_{idx}", (px, vy, deck_z + 0.98), (0.09, deck_w + 0.02, 0.075), M["metal_light"], bevel=0.014, parent=vg)
        box_obj(f"Viaduct_PortalAccent_{idx}", (px, vy, deck_z + 1.02), (0.095, deck_w * 0.55, 0.028), portal_accent_mat, bevel=0.005, parent=vg)

    # Optional double-sided flower planters along viaduct
    if flower_mats:
        rng = random.Random(seed)
        for side_sign, sfx in ((-1.0, "F"), (1.0, "B")):
            xs = (1.75, 2.55, 3.30, -0.85) if side_sign < 0 else (2.55, 1.75, -0.85, -2.15)
            for seg_x in xs:
                py_box = vy + side_sign * (deck_w / 2.0 + 0.055)
                box_obj(f"Viaduct_Planter_{sfx}_{seg_x:.2f}", (seg_x, py_box, deck_z + 0.12), (0.66, 0.12, 0.11), M["planter_stone"], bevel=0.012, parent=vg)
                for k in range(6):
                    bx = seg_x - 0.25 + k * 0.10
                    sphere_obj(f"Viaduct_Leaf_{sfx}_{seg_x:.1f}_{k}", (bx, py_box + side_sign * 0.02, deck_z + 0.185), (0.082, 0.072, 0.068), M["foliage_green"], subdivisions=2, parent=vg)
                for k in range(8):
                    bx = seg_x - 0.26 + k * 0.074 + rng.uniform(-0.015, 0.015)
                    bz = deck_z + 0.22 + rng.uniform(-0.03, 0.035)
                    by = py_box + side_sign * (0.04 + rng.uniform(-0.015, 0.02))
                    rad = rng.uniform(0.044, 0.075)
                    sphere_obj(f"Viaduct_Bloom_{sfx}_{seg_x:.1f}_{k}", (bx, by, bz), (rad, rad * 0.85, rad * 0.88), flower_mats[k % len(flower_mats)], subdivisions=2, parent=vg)

    for ry in (vy - 0.165, vy + 0.165):
        box_obj(f"Viaduct_Rail_{ry:.2f}", (0.10, ry, deck_z + 0.172), (7.70, 0.032, 0.04), M["metal_dark"], bevel=0.004, parent=vg)
    for idx in range(28):
        box_obj(f"Viaduct_Sleeper_{idx}", (-3.55 + idx * 0.27, vy, deck_z + 0.150), (0.075, 0.52, 0.024), M["wood_dark"], bevel=0.003, parent=vg)

    for idx, px in enumerate((3.44, 1.05, -3.28)):
        box_obj(f"Viaduct_Pier_Col_{idx}", (px, vy, (deck_z - 0.12) / 2.0), (0.34, 0.62, deck_z - 0.10), M["viaduct_concrete"], bevel=0.030, parent=vg)
        box_obj(f"Viaduct_Pier_Foot_{idx}", (px, vy, 0.06), (0.44, 0.72, 0.12), M["viaduct_dark"], bevel=0.018, parent=vg)
        box_obj(f"Viaduct_Pier_Cap_{idx}", (px, vy, deck_z - 0.16), (0.48, deck_w + 0.04, 0.15), M["viaduct_concrete"], bevel=0.022, parent=vg)

    # Sloped-nose 3-car city train
    train_g = make_empty("Anim_Train", location=(1.18, vy, deck_z + 0.20), parent=root)
    car_len, car_w, car_h, gap = 1.56, 0.54, 0.56, 0.08
    for c_idx in range(3):
        cx = (1 - c_idx) * (car_len + gap)
        car_g = make_empty(f"Train_Car_{c_idx}", location=(cx, 0.0, 0.0), parent=train_g)
        box_obj(f"Train_Bogie_{c_idx}", (0.0, 0.0, 0.06), (car_len - 0.14, car_w - 0.10, 0.12), M["metal_dark"], bevel=0.015, parent=car_g)
        box_obj(f"Train_Body_{c_idx}", (0.0, 0.0, 0.34), (car_len, car_w, car_h - 0.08), M["train_body"], bevel=0.055, parent=car_g)
        box_obj(f"Train_Stripe_{c_idx}", (0.0, 0.0, 0.20), (car_len + 0.014, car_w + 0.014, 0.105), stripe_mat, bevel=0.010, parent=car_g)
        box_obj(f"Train_TopStripe_{c_idx}", (0.0, 0.0, 0.545), (car_len + 0.008, car_w + 0.010, 0.032), stripe_mat, bevel=0.005, parent=car_g)
        box_obj(f"Train_RoofAC_{c_idx}", (0.0, 0.0, 0.625), (car_len * 0.64, car_w * 0.58, 0.075), M["train_roof"], bevel=0.022, parent=car_g)
        for w_idx in range(4):
            wx = -0.50 + w_idx * 0.335
            box_obj(f"Train_WinF_{c_idx}_{w_idx}", (wx, -car_w / 2.0 - 0.006, 0.38), (0.24, 0.02, 0.20), M["train_window"], bevel=0.006, parent=car_g)
            box_obj(f"Train_WinB_{c_idx}_{w_idx}", (wx, +car_w / 2.0 + 0.006, 0.38), (0.24, 0.02, 0.20), M["train_window"], bevel=0.006, parent=car_g)
        if c_idx == 0:
            box_obj("Train_Nose_Low", (car_len / 2.0 + 0.06, 0.0, 0.21), (0.14, car_w - 0.04, 0.24), M["train_body"], bevel=0.045, parent=car_g)
            box_obj("Train_Nose_Stripe", (car_len / 2.0 + 0.07, 0.0, 0.19), (0.13, car_w - 0.02, 0.10), stripe_mat, bevel=0.020, parent=car_g)
            box_obj("Train_Front_Glass", (car_len / 2.0 + 0.04, 0.0, 0.42), (0.14, car_w - 0.08, 0.20), M["car_glass"], bevel=0.030, rotation=(0, math.radians(-16), 0), parent=car_g)
            for hy in (-0.15, 0.15):
                box_obj(f"Train_Headlight_{hy:.2f}", (car_len / 2.0 + 0.128, hy, 0.16), (0.025, 0.075, 0.052), M["car_headlight"], bevel=0.006, parent=car_g)
        elif c_idx == 2:
            box_obj("Train_Tail_Low", (-car_len / 2.0 - 0.06, 0.0, 0.21), (0.14, car_w - 0.04, 0.24), M["train_body"], bevel=0.045, parent=car_g)
            box_obj("Train_Tail_Stripe", (-car_len / 2.0 - 0.07, 0.0, 0.19), (0.13, car_w - 0.02, 0.10), stripe_mat, bevel=0.020, parent=car_g)
            box_obj("Train_Rear_Glass", (-car_len / 2.0 - 0.04, 0.0, 0.42), (0.14, car_w - 0.08, 0.20), M["car_glass"], bevel=0.030, rotation=(0, math.radians(16), 0), parent=car_g)
            for hy in (-0.15, 0.15):
                box_obj(f"Train_Taillight_{hy:.2f}", (-car_len / 2.0 - 0.128, hy, 0.16), (0.025, 0.075, 0.052), M["car_taillight"], bevel=0.006, parent=car_g)
        if c_idx < 2:
            box_obj(f"Train_Gangway_{c_idx}", (-car_len / 2.0 - gap / 2.0, 0.0, 0.34), (gap + 0.06, car_w * 0.80, car_h * 0.78), M["metal_dark"], bevel=0.015, parent=car_g)
    return vg, train_g


def build_city_car(name, location, yaw_deg, lower_mat, upper_mat, M, parent, style="taxi"):
    cg = make_empty(name, location=location, parent=parent)
    cg.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    if style == "taxi":
        L, W = 0.76, 0.41
        box_obj(f"{name}_Lower", (0.0, 0.0, 0.14), (L, W, 0.15), lower_mat, bevel=0.042, segments=3, parent=cg)
        box_obj(f"{name}_Upper", (0.01, 0.0, 0.212), (L - 0.05, W - 0.015, 0.055), upper_mat, bevel=0.018, parent=cg)
        box_obj(f"{name}_Cabin", (-0.05, 0.0, 0.305), (0.40, 0.35, 0.145), M["car_glass"], bevel=0.036, parent=cg)
        box_obj(f"{name}_Roof",  (-0.06, 0.0, 0.382), (0.34, 0.33, 0.038), upper_mat, bevel=0.015, parent=cg)
        box_obj(f"{name}_TaxiSign", (-0.03, 0.0, 0.422), (0.085, 0.14, 0.042), M["taxi_sign_green"], bevel=0.012, parent=cg)
        box_obj(f"{name}_Grille",  ( L / 2.0 + 0.006, 0.0, 0.155), (0.02, 0.16, 0.055), M["metal_dark"], bevel=0.006, parent=cg)
        box_obj(f"{name}_BumperF", ( L / 2.0 + 0.005, 0.0, 0.095), (0.04, W - 0.04, 0.05), M["metal_dark"], bevel=0.01, parent=cg)
        box_obj(f"{name}_BumperR", (-L / 2.0 - 0.005, 0.0, 0.095), (0.04, W - 0.04, 0.05), M["metal_dark"], bevel=0.01, parent=cg)
    else:
        L, W = 0.74, 0.41
        box_obj(f"{name}_Body", (0.0, 0.0, 0.17), (L, W, 0.21), lower_mat, bevel=0.045, segments=3, parent=cg)
        box_obj(f"{name}_Cabin", (-0.02, 0.0, 0.32), (0.58, 0.37, 0.16), M["car_glass"], bevel=0.034, parent=cg)
        box_obj(f"{name}_Roof",  (-0.02, 0.0, 0.405), (0.56, 0.37, 0.045), upper_mat, bevel=0.018, parent=cg)
        box_obj(f"{name}_Grille",( L / 2.0 + 0.006, 0.0, 0.155), (0.02, 0.18, 0.055), M["metal_dark"], bevel=0.006, parent=cg)

    for wx in (-0.22, 0.22):
        for wy in (-W / 2.0 - 0.01, W / 2.0 + 0.01):
            cyl_obj(f"{name}_Wheel_{wx:.2f}_{wy:.2f}", (wx, wy, 0.082), 0.082, 0.055, M["metal_dark"], vertices=16, rotation=(math.radians(90), 0, 0), parent=cg)
            cyl_obj(f"{name}_Hub_{wx:.2f}_{wy:.2f}", (wx, wy + (0.022 if wy > 0 else -0.022), 0.082), 0.042, 0.02, M["metal_light"], vertices=12, rotation=(math.radians(90), 0, 0), parent=cg)
    for ly in (-0.125, 0.125):
        box_obj(f"{name}_HL_{ly:.2f}", ( L / 2.0 + 0.008, ly, 0.170), (0.024, 0.088, 0.054), M["car_headlight"], bevel=0.006, parent=cg)
        box_obj(f"{name}_TL_{ly:.2f}", (-L / 2.0 - 0.008, ly, 0.170), (0.024, 0.088, 0.054), M["car_taillight"], bevel=0.006, parent=cg)
    return cg


def build_standard_street_hardware(root, M, pole_mat=None):
    sg = make_empty("Street_Hardware", parent=root)
    pmat = pole_mat or M["metal_light"]

    def streetlamp(name, loc, yaw_deg):
        lg = make_empty(name, location=loc, parent=sg)
        lg.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
        cyl_obj(f"{name}_Base", (0.0, 0.0, 0.06), 0.052, 0.12, M["metal_dark"], vertices=12, parent=lg)
        pts = [(0.0, 0.0, 0.0), (0.0, 0.0, 1.18), (0.03, 0.0, 1.30), (0.11, 0.0, 1.38), (0.24, 0.0, 1.43), (0.38, 0.0, 1.44)]
        tube_curve(f"{name}_Pole", pts, 0.024, pmat, parent=lg, bevel_res=4)
        box_obj(f"{name}_Head", (0.42, 0.0, 1.445), (0.24, 0.095, 0.052), M["metal_dark"], bevel=0.018, parent=lg)
        box_obj(f"{name}_Glow", (0.43, 0.0, 1.412), (0.17, 0.065, 0.018), M["lamp_glow"], bevel=0.005, parent=lg)

    streetlamp("Streetlamp_Left",  (-3.68, -2.96, 0.0), 90.0)
    streetlamp("Streetlamp_Right", ( 3.12, -0.12, 0.0), 180.0)
    streetlamp("Streetlamp_Back",  (-1.85,  2.42, 0.0), 0.0)

    # Traffic light cleanly at crosswalk corner
    tg = make_empty("Street_Traffic_Light", location=(1.16, -2.96, 0.0), parent=sg)
    cyl_obj("Traffic_Pole", (0.0, 0.0, 0.68), 0.030, 1.36, pmat, vertices=12, parent=tg)
    cyl_obj("Traffic_Base", (0.0, 0.0, 0.04), 0.052, 0.08, M["metal_dark"], vertices=12, parent=tg)
    cyl_obj("Traffic_Arm",  (0.0, 0.24, 1.26), 0.022, 0.52, pmat, vertices=10, rotation=(math.radians(90), 0, 0), parent=tg)
    box_obj("Traffic_Housing", (0.0, 0.34, 1.26), (0.13, 0.38, 0.145), M["metal_dark"], bevel=0.02, parent=tg)
    for side, sfx in ((+0.066, "Front"), (-0.066, "Back")):
        sphere_obj(f"Anim_Traffic_Green_{sfx}", (side, 0.22, 1.26), (0.022, 0.042, 0.042), M["traffic_green"], subdivisions=2, parent=tg)
        sphere_obj(f"Traffic_Amber_{sfx}",      (side, 0.34, 1.26), (0.018, 0.036, 0.036), M["viaduct_dark"], subdivisions=2, parent=tg)
        sphere_obj(f"Anim_Traffic_Red_{sfx}",   (side, 0.46, 1.26), (0.022, 0.042, 0.042), M["traffic_red"], subdivisions=2, parent=tg)

    # Guardrail
    gg = make_empty("Street_Guardrail", location=(-0.64, -2.90, 0.0), parent=sg)
    length, h = 1.48, 0.26
    box_obj("Guardrail_Top", (0.0, 0.0, h), (length, 0.032, 0.032), M["guardrail_white"], bevel=0.008, parent=gg)
    box_obj("Guardrail_Bot", (0.0, 0.0, 0.09), (length, 0.026, 0.026), M["guardrail_white"], bevel=0.006, parent=gg)
    for i in range(8):
        cyl_obj(f"Guardrail_Post_{i}", (-length / 2.0 + 0.03 + i * ((length - 0.06) / 7.0), 0.0, h / 2.0), 0.014, h, M["guardrail_white"], vertices=8, parent=gg)

    # Back-plaza bench
    box_obj("BackPlaza_Bench", (-1.15, 2.30, 0.16), (0.64, 0.20, 0.05), M["planter_stone"], bevel=0.01, parent=sg)
    for dx in (-0.22, 0.22):
        box_obj(f"BackPlaza_BenchLeg_{dx:.2f}", (-1.15 + dx, 2.30, 0.08), (0.05, 0.16, 0.15), M["metal_dark"], bevel=0.006, parent=sg)
    return sg


def build_standard_pedestrians(root, M, show_umbrella=False):
    peds_g = make_empty("Pedestrians", parent=root)
    # Safe open-sidewalk spawns clear of tree pits, bus shelters, vending kiosks & curbs across all cities
    specs = [
        ("Anim_Pedestrian_0", (-3.45, -3.52, 0.0), 15.0,  M["coat_blue"],   M["umb_red"]),
        ("Anim_Pedestrian_1", (-0.92, -3.22, 0.0), -10.0, M["coat_coral"],  M["umb_yellow"]),
        ("Anim_Pedestrian_2", ( 0.56, -1.06, 0.0), 160.0, M["coat_violet"], M["umb_pink"]),
        ("Anim_Pedestrian_3", ( 1.12, -0.96, 0.0), -70.0, M["coat_white"],  M["umb_cyan"]),
        ("Anim_Pedestrian_4", ( 3.10, -0.45, 0.0), 85.0,  M["coat_mint"],   M["umb_yellow"]),
    ]
    for name, loc, yaw_deg, coat_mat, umb_mat in specs:
        pg = make_empty(name, location=loc, parent=peds_g)
        pg.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
        cyl_obj(f"{name}_LegL", (0.0, -0.032, 0.07), 0.024, 0.14, M["metal_dark"], vertices=10, parent=pg)
        cyl_obj(f"{name}_LegR", (0.0,  0.032, 0.07), 0.024, 0.14, M["metal_dark"], vertices=10, parent=pg)
        cyl_obj(f"{name}_Torso", (0.0, 0.0, 0.22), 0.072, 0.20, coat_mat, vertices=14, radius2=0.058, bevel=0.025, parent=pg)
        sphere_obj(f"{name}_Head", (0.0, 0.0, 0.375), 0.062, M["skin"], subdivisions=2, parent=pg)
        sphere_obj(f"{name}_Hair", (-0.012, 0.0, 0.398), (0.064, 0.064, 0.052), M["hair"], subdivisions=2, parent=pg)
        ug = make_empty(f"{name}_Umbrella", location=(0.0, 0.0, 0.0), parent=pg)
        cyl_obj(f"{name}_UmbShaft", (0.02, 0.04, 0.39), 0.009, 0.32, M["metal_dark"], vertices=8, parent=ug)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.21)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02], context="VERTS")
        for v in bm.verts:
            v.co.z *= 0.46
        create_mesh_object(f"{name}_UmbCanopy", bm, umb_mat, location=(0.02, 0.04, 0.50), parent=ug, smooth=True)
        if not show_umbrella:
            ug.scale = (0.001, 0.001, 0.001)
    return peds_g


def build_standard_clouds(root, M, loc1=(-3.95, 1.75, 5.55), loc2=(1.45, 2.45, 4.55)):
    clouds_g = make_empty("Clouds", parent=root)
    for name, loc, scale, variant in (("Anim_Cloud_1", loc1, 0.90, "small"), ("Anim_Cloud_2", loc2, 1.12, "big")):
        cg = make_empty(name, location=loc, parent=clouds_g)
        if variant == "big":
            puffs = [
                (0.00, 0.00, 0.15, 0.45), (-0.35, -0.02, 0.00, 0.35), (0.36, 0.02, 0.00, 0.36),
                (-0.58, -0.04, -0.08, 0.25), (0.60, 0.04, -0.08, 0.26), (-0.15, 0.16, 0.18, 0.32),
                (0.18, -0.14, 0.12, 0.30), (0.00, -0.18, -0.06, 0.28), (0.00, 0.18, -0.06, 0.28),
            ]
        else:
            puffs = [
                (0.00, 0.00, 0.12, 0.40), (-0.30, -0.02, -0.02, 0.31), (0.31, 0.03, -0.03, 0.30),
                (-0.10, 0.15, 0.12, 0.28), (0.12, -0.14, 0.04, 0.26), (-0.48, 0.00, -0.08, 0.21),
                (0.49, 0.02, -0.08, 0.20),
            ]
        for idx, (px, py, pz, r) in enumerate(puffs):
            sphere_obj(f"{name}_Puff_{idx}", (px * scale, py * scale, pz * scale), (r * scale, r * 0.94 * scale, r * 0.92 * scale), M["cloud"], subdivisions=3, parent=cg)
    return clouds_g


def setup_studio_and_export(root, city_slug, opts, sky_top="#88bbe8", sky_mid="#d5e7f5", sky_bot="#efeae0", ortho_scale=13.0, target_z=1.68):
    """Configure studio lighting/camera, save .blend, export .glb, and render diagnostics or final still."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    night_mode = opts["night_preview"]

    world = bpy.data.worlds.new(f"{city_slug}_World")
    scene.world = world
    if not world.node_tree:
        world.use_nodes = True
    wnodes = world.node_tree.nodes
    wlinks = world.node_tree.links
    wnodes.clear()

    out = wnodes.new("ShaderNodeOutputWorld")
    mix_sh = wnodes.new("ShaderNodeMixShader")
    lp = wnodes.new("ShaderNodeLightPath")

    bg_light = wnodes.new("ShaderNodeBackground")
    bg_light.inputs["Color"].default_value = (*hex_col("#dcebfa"), 1.0)
    bg_light.inputs["Strength"].default_value = 0.62

    bg_cam = wnodes.new("ShaderNodeBackground")
    tex_coord = wnodes.new("ShaderNodeTexCoord")
    sep = wnodes.new("ShaderNodeSeparateXYZ")
    ramp = wnodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*hex_col(sky_bot), 1.0)
    e_mid = ramp.color_ramp.elements.new(0.45)
    e_mid.color = (*hex_col(sky_mid), 1.0)
    ramp.color_ramp.elements[2].position = 1.0
    ramp.color_ramp.elements[2].color = (*hex_col(sky_top), 1.0)
    bg_cam.inputs["Strength"].default_value = 1.0

    wlinks.new(tex_coord.outputs["Window"], sep.inputs["Vector"])
    wlinks.new(sep.outputs["Y"], ramp.inputs["Fac"])
    wlinks.new(ramp.outputs["Color"], bg_cam.inputs["Color"])
    wlinks.new(lp.outputs["Is Camera Ray"], mix_sh.inputs["Fac"])
    wlinks.new(bg_light.outputs["Background"], mix_sh.inputs[1])
    wlinks.new(bg_cam.outputs["Background"], mix_sh.inputs[2])
    wlinks.new(mix_sh.outputs["Shader"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=45, location=(0.0, 0.0, -1.65))
    floor = bpy.context.object
    floor.name = "Studio_Floor"
    floor.is_shadow_catcher = True

    bpy.ops.object.light_add(type="SUN", location=(-9.5, -4.5, 13.5))
    sun = bpy.context.object
    sun.name = "City_Sun"
    sun.data.energy = 4.10
    sun.data.color = hex_col("#fff5e6")
    sun.data.angle = math.radians(3.4)
    look_at(sun, (0.6, 0.4, 0.0))

    bpy.ops.object.light_add(type="AREA", location=(10.0, -5.0, 8.5))
    fill = bpy.context.object
    fill.name = "Sky_Fill"
    fill.data.energy = 360.0
    fill.data.color = hex_col("#c8e0ff")
    fill.data.size = 9.0
    look_at(fill, (0.0, 0.0, 1.0))

    bpy.ops.object.light_add(type="AREA", location=(5.0, -9.5, 2.4))
    bounce = bpy.context.object
    bounce.name = "Front_Bounce"
    bounce.data.energy = 175.0
    bounce.data.color = hex_col("#ffeedd")
    bounce.data.size = 7.5
    look_at(bounce, (0.0, 0.0, 1.2))

    bpy.ops.object.light_add(type="AREA", location=(-4.0, 8.5, 9.5))
    rim = bpy.context.object
    rim.name = "Back_Rim"
    rim.data.energy = 320.0
    rim.data.color = hex_col("#edf5ff")
    rim.data.size = 6.0
    look_at(rim, (0.0, 0.0, 1.5))

    bpy.ops.object.camera_add(location=(14.4, -14.4, 12.2))
    hero_cam = bpy.context.object
    hero_cam.name = "Hero_Isometric_Camera"
    hero_cam.data.type = "ORTHO"
    hero_cam.data.ortho_scale = ortho_scale
    look_at(hero_cam, (-0.15, 0.18, target_z))
    scene.camera = hero_cam

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except (TypeError, ValueError):
        pass
    scene.view_settings.exposure = 0.04

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    if hasattr(scene.cycles, "use_denoising"):
        scene.cycles.use_denoising = True
    if hasattr(scene.cycles, "denoiser"):
        try:
            scene.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass

    if opts["fast"]:
        scene.cycles.samples = 24
        scene.render.resolution_x = 800
        scene.render.resolution_y = 800
    elif opts["final"]:
        scene.cycles.samples = 96
        scene.render.resolution_x = 1400
        scene.render.resolution_y = 1400
    else:
        scene.cycles.samples = 48
        scene.render.resolution_x = 1200
        scene.render.resolution_y = 1200

    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    preview_path = MODELS_DIR / f"{city_slug}_preview.png"
    scene.render.filepath = str(preview_path)

    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    bpy.ops.wm.save_as_mainfile(filepath=str(MODELS_DIR / f"{city_slug}.blend"))

    bpy.ops.object.select_all(action="DESELECT")
    for obj in bpy.context.scene.objects:
        if obj.name == "Studio_Floor":
            continue
        if obj.type in ("MESH", "EMPTY", "CURVE"):
            obj.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(
        filepath=str(MODELS_DIR / f"{city_slug}.glb"),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
        export_texcoords=True,
        export_normals=True,
        export_cameras=False,
        export_lights=False,
    )

    if not opts["no_render"]:
        if opts["views_dir"] is not None:
            vdir = opts["views_dir"]
            vdir.mkdir(parents=True, exist_ok=True)
            scene.camera = hero_cam
            scene.render.filepath = str(vdir / "01_hero_iso.png")
            bpy.ops.render.render(write_still=True)

            def snap(fname, loc, target, oscl=6.4):
                bpy.ops.object.camera_add(location=loc)
                c = bpy.context.object
                c.data.type = "ORTHO"
                c.data.ortho_scale = oscl
                look_at(c, target)
                scene.camera = c
                scene.render.filepath = str(vdir / fname)
                bpy.ops.render.render(write_still=True)
                bpy.data.objects.remove(c, do_unlink=True)

            snap("02_closeup_landmarks.png", (6.8, -8.2, 5.8), (-0.95, 0.45, 2.25), 6.6)
            snap("03_closeup_street.png",    (6.8, -8.2, 4.4), ( 0.05, -1.55, 0.65), 6.2)
            snap("04_back_orbit.png",        (-13.5, 13.5, 11.2), (0.0, 0.2, 1.6), ortho_scale)
            scene.camera = hero_cam
        else:
            bpy.ops.render.render(write_still=True)
