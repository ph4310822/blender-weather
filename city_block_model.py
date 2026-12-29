"""High-craft procedural Shenzhen isometric city block diorama for Blender 5.x (Final Polish).

Iconic Shenzhen Landmarks & Streetscape:
  - Ping An Finance Centre (平安金融中心): slender straight-tapered crystalline spire with 8 faceted silver steel mega-fins,
    curtain-wall mullions, sleek metallic needle spire & Futian CBD night LED light-show strips
  - China Resources Tower "Spring Bamboo" (中国华润大厦「春笋」): parabolic bullet silhouette with continuous full-height
    white helical diagrid lattice & seamless illuminated crystal apex
  - Lingnan Qilou Tea House (深圳东门骑楼茶居): arched colonnade, 4-color Manchu stained-glass windows, stepped Lingnan
    pediment, authentic non-mirrored Chinese neon signage (深圳 / 早茶 / 福田 / 茶居), swaying lanterns, drink-row vending kiosks,
    and fully detailed back elevation for 360° orbiting
  - Elevated Shenzhen Metro Viaduct & Train (深圳地铁高架桥与列车): sleek sloped-nose white-crimson train with gangways,
    headlights/taillights, architectural steel portal arches, and double-sided bougainvillea planters
  - Shenzhen Civic Center Inspired "Dapeng Wings" Transit Pavilion (市民中心「大鹏展翅」候车亭) with glowing transit map
  - Shenzhen Street DNA: Blue-and-white BYD pure electric taxi, green EV shuttle, Shenzhen Metro totem, sculpted royal palms
    with bougainvillea planter, raised coastal greenbelt hedge, sleek yellow/blue shared bikes, smart streetlamps,
    and South China red-ochre earth cross-section with coastal granite pebbles.

Usage:
    blender -b --python city_block_model.py -- --fast --views /tmp/audit
    blender -b --python city_block_model.py -- --final
"""

from pathlib import Path
import math
import random
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Vector


PROJECT_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()


# ---------------------------------------------------------------------------
# Color Conversion (sRGB hex / 0..1 -> Blender Linear RGB)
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
# Scene Reset & Geometry Primitives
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
                # Non-mirrored UVs on both -Y (front) and +Y (back) faces!
                u = ((co.x / max(sx, 1e-4)) + 0.5) if n.y < 0 else (0.5 - (co.x / max(sx, 1e-4)))
                v = (co.z / max(sz, 1e-4)) + 0.5
            else:
                # Non-mirrored UVs on both +X (right) and -X (left) faces!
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
    """Build a crisp illuminated signboard: solid frame body + properly UV-mapped front/back faces (NO edge stretching or mirroring!)."""
    sx, sy, sz = dimensions
    sg = make_empty(name, location=location, parent=parent)
    # Clean solid acrylic/metal housing frame
    box_obj(f"{name}_Housing", (0.0, 0.0, 0.0), (sx, sy, sz), frame_mat, bevel=0.016, parent=sg)
    inset = 0.022
    if face_axis == "y":
        # Wide faces on -Y and +Y
        box_obj(f"{name}_FaceF", (0.0, -sy / 2.0 - 0.004, 0.0), (sx - inset, 0.014, sz - inset), face_mat, bevel=0.004, parent=sg)
        box_obj(f"{name}_FaceB", (0.0,  sy / 2.0 + 0.004, 0.0), (sx - inset, 0.014, sz - inset), face_mat, bevel=0.004, parent=sg)
    else:
        # Wide faces on +X and -X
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
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=vertices,
        radius1=radius,
        radius2=r2,
        depth=depth,
    )
    obj = create_mesh_object(name, bm, mat, location=location, rotation=rotation, parent=parent, smooth=smooth)
    if bevel > 0.0:
        apply_bevel(obj, width=bevel, segments=2)
    return obj


def sphere_obj(
    name,
    location,
    scale,
    mat,
    subdivisions=3,
    rotation=(0.0, 0.0, 0.0),
    parent=None,
    smooth=True,
):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=1.0)
    if isinstance(scale, (int, float)):
        scale = (scale, scale, scale)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    return create_mesh_object(name, bm, mat, location=location, rotation=rotation, parent=parent, smooth=smooth)


def extruded_rounded_poly(
    name,
    pts_2d,
    z_bottom,
    z_top,
    mat,
    parent=None,
    bevel=0.025,
    bevel_segments=3,
    uv_scale=1.0,
):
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
# Procedural Texture Generation (Authentic Chinese Glyphs, Metro Map & Vending!)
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


def draw_char_shen(img, x0, y0, s, fg):
    """Crisp geometric '深'."""
    draw_rounded_rect(img, x0 + 0.04*s, y0 + 0.72*s, x0 + 0.18*s, y0 + 0.82*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.02*s, y0 + 0.48*s, x0 + 0.17*s, y0 + 0.58*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.05*s, y0 + 0.14*s, x0 + 0.18*s, y0 + 0.36*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.28*s, y0 + 0.78*s, x0 + 0.94*s, y0 + 0.88*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.28*s, y0 + 0.64*s, x0 + 0.38*s, y0 + 0.86*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.84*s, y0 + 0.64*s, x0 + 0.94*s, y0 + 0.86*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.36*s, y0 + 0.52*s, x0 + 0.52*s, y0 + 0.66*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.68*s, y0 + 0.52*s, x0 + 0.84*s, y0 + 0.66*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.28*s, y0 + 0.34*s, x0 + 0.94*s, y0 + 0.44*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.56*s, y0 + 0.08*s, x0 + 0.66*s, y0 + 0.52*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.30*s, y0 + 0.12*s, x0 + 0.52*s, y0 + 0.24*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.70*s, y0 + 0.12*s, x0 + 0.92*s, y0 + 0.24*s, 0.01, fg)


def draw_char_zhen(img, x0, y0, s, fg):
    """Crisp geometric '圳'."""
    draw_rounded_rect(img, x0 + 0.05*s, y0 + 0.50*s, x0 + 0.38*s, y0 + 0.60*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.17*s, y0 + 0.20*s, x0 + 0.27*s, y0 + 0.86*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.04*s, y0 + 0.16*s, x0 + 0.40*s, y0 + 0.27*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.48*s, y0 + 0.14*s, x0 + 0.58*s, y0 + 0.84*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.67*s, y0 + 0.22*s, x0 + 0.77*s, y0 + 0.84*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.86*s, y0 + 0.08*s, x0 + 0.96*s, y0 + 0.88*s, 0.01, fg)


def draw_char_zao(img, x0, y0, s, fg):
    """Crisp geometric '早' (日 over 十)."""
    # 日 (top sun box)
    draw_rounded_rect(img, x0 + 0.20*s, y0 + 0.82*s, x0 + 0.80*s, y0 + 0.91*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.20*s, y0 + 0.66*s, x0 + 0.80*s, y0 + 0.74*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.20*s, y0 + 0.50*s, x0 + 0.80*s, y0 + 0.59*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.20*s, y0 + 0.50*s, x0 + 0.30*s, y0 + 0.91*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.70*s, y0 + 0.50*s, x0 + 0.80*s, y0 + 0.91*s, 0.01, fg)
    # 十 (bottom cross)
    draw_rounded_rect(img, x0 + 0.10*s, y0 + 0.28*s, x0 + 0.90*s, y0 + 0.38*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.45*s, y0 + 0.08*s, x0 + 0.55*s, y0 + 0.54*s, 0.01, fg)


def draw_char_cha(img, x0, y0, s, fg):
    """Crisp geometric '茶'."""
    draw_rounded_rect(img, x0 + 0.12*s, y0 + 0.74*s, x0 + 0.88*s, y0 + 0.84*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.28*s, y0 + 0.66*s, x0 + 0.38*s, y0 + 0.92*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.62*s, y0 + 0.66*s, x0 + 0.72*s, y0 + 0.92*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.14*s, y0 + 0.46*s, x0 + 0.86*s, y0 + 0.56*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.44*s, y0 + 0.52*s, x0 + 0.56*s, y0 + 0.66*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.20*s, y0 + 0.28*s, x0 + 0.80*s, y0 + 0.38*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.45*s, y0 + 0.08*s, x0 + 0.55*s, y0 + 0.48*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.18*s, y0 + 0.12*s, x0 + 0.38*s, y0 + 0.22*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.62*s, y0 + 0.12*s, x0 + 0.82*s, y0 + 0.22*s, 0.01, fg)


def draw_char_ju(img, x0, y0, s, fg):
    """Crisp geometric '居' (尸 + 古)."""
    # 尸 outer frame
    draw_rounded_rect(img, x0 + 0.16*s, y0 + 0.80*s, x0 + 0.86*s, y0 + 0.90*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.16*s, y0 + 0.60*s, x0 + 0.86*s, y0 + 0.69*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.76*s, y0 + 0.60*s, x0 + 0.86*s, y0 + 0.90*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.16*s, y0 + 0.10*s, x0 + 0.26*s, y0 + 0.90*s, 0.01, fg)
    # 古 (十 over 口)
    draw_rounded_rect(img, x0 + 0.32*s, y0 + 0.42*s, x0 + 0.88*s, y0 + 0.51*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.55*s, y0 + 0.32*s, x0 + 0.65*s, y0 + 0.60*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.36*s, y0 + 0.10*s, x0 + 0.84*s, y0 + 0.19*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.36*s, y0 + 0.26*s, x0 + 0.84*s, y0 + 0.35*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.36*s, y0 + 0.10*s, x0 + 0.45*s, y0 + 0.35*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.75*s, y0 + 0.10*s, x0 + 0.84*s, y0 + 0.35*s, 0.01, fg)


def draw_char_fu(img, x0, y0, s, fg):
    """Crisp geometric '福'."""
    # Left radical 礻
    draw_rounded_rect(img, x0 + 0.10*s, y0 + 0.76*s, x0 + 0.24*s, y0 + 0.86*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.04*s, y0 + 0.58*s, x0 + 0.28*s, y0 + 0.67*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.13*s, y0 + 0.10*s, x0 + 0.23*s, y0 + 0.66*s, 0.01, fg)
    # Right top 一 + 口
    draw_rounded_rect(img, x0 + 0.36*s, y0 + 0.80*s, x0 + 0.92*s, y0 + 0.89*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.42*s, y0 + 0.54*s, x0 + 0.86*s, y0 + 0.72*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.50*s, y0 + 0.60*s, x0 + 0.78*s, y0 + 0.66*s, 0.01, (0.92, 0.18, 0.48))
    # Right bottom 田
    draw_rounded_rect(img, x0 + 0.36*s, y0 + 0.10*s, x0 + 0.92*s, y0 + 0.19*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.36*s, y0 + 0.26*s, x0 + 0.92*s, y0 + 0.34*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.36*s, y0 + 0.40*s, x0 + 0.92*s, y0 + 0.48*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.36*s, y0 + 0.10*s, x0 + 0.45*s, y0 + 0.48*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.60*s, y0 + 0.10*s, x0 + 0.69*s, y0 + 0.48*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.83*s, y0 + 0.10*s, x0 + 0.92*s, y0 + 0.48*s, 0.01, fg)


def draw_char_tian(img, x0, y0, s, fg):
    """Crisp geometric '田'."""
    draw_rounded_rect(img, x0 + 0.14*s, y0 + 0.78*s, x0 + 0.86*s, y0 + 0.88*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.14*s, y0 + 0.45*s, x0 + 0.86*s, y0 + 0.55*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.14*s, y0 + 0.12*s, x0 + 0.86*s, y0 + 0.22*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.14*s, y0 + 0.12*s, x0 + 0.24*s, y0 + 0.88*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.45*s, y0 + 0.12*s, x0 + 0.55*s, y0 + 0.88*s, 0.01, fg)
    draw_rounded_rect(img, x0 + 0.76*s, y0 + 0.12*s, x0 + 0.86*s, y0 + 0.88*s, 0.01, fg)


def generate_textures():
    textures = {}

    # 1. Shenzhen Metro Roundel Logo Texture
    w, h = 256, 256
    metro = np.zeros((h, w, 4), dtype=np.float32)
    metro[..., :3] = (0.96, 0.97, 0.98)
    metro[..., 3] = 1.0
    red = (0.85, 0.12, 0.18)
    draw_circle(metro, 0.50, 0.50, 0.42, red)
    draw_circle(metro, 0.50, 0.50, 0.28, (0.97, 0.98, 0.99))
    draw_rounded_rect(metro, 0.22, 0.45, 0.78, 0.55, 0.02, red)
    draw_rounded_rect(metro, 0.45, 0.22, 0.55, 0.78, 0.02, (0.97, 0.98, 0.99))
    draw_rounded_rect(metro, 0.26, 0.46, 0.74, 0.54, 0.02, red)
    textures["metro_logo"] = numpy_to_blender_image("Tex_Shenzhen_Metro", metro)

    # 2. Horizontal Qilou Tea House Main Glowing Signboard ('深 圳 · 茶 居')
    w, h = 512, 160
    qsign = np.zeros((h, w, 4), dtype=np.float32)
    qsign[..., :3] = (0.06, 0.36, 0.32)
    qsign[..., 3] = 1.0
    draw_rounded_rect(qsign, 0.02, 0.06, 0.98, 0.94, 0.08, (0.08, 0.44, 0.38))
    draw_rounded_rect(qsign, 0.04, 0.12, 0.96, 0.88, 0.06, (0.96, 0.78, 0.28))
    draw_rounded_rect(qsign, 0.055, 0.17, 0.945, 0.83, 0.04, (0.07, 0.38, 0.33))
    gold = (1.0, 0.86, 0.42)
    cream = (0.99, 0.96, 0.88)
    draw_rounded_rect(qsign, 0.09, 0.26, 0.24, 0.74, 0.03, (0.86, 0.16, 0.22))
    draw_circle(qsign, 0.165, 0.50, 0.14, gold)
    draw_rounded_rect(qsign, 0.30, 0.56, 0.88, 0.72, 0.04, gold)
    draw_rounded_rect(qsign, 0.30, 0.30, 0.74, 0.44, 0.04, cream)
    textures["qilou_sign"] = numpy_to_blender_image("Tex_Qilou_Sign", qsign)

    # 3. Four Authentic Chinese Vertical Neon Signs (NO gibberish! '深圳' / '早茶' / '福田' / '茶居')
    neon_specs = [
        ("sz_neon_cyan",    (0.06, 0.62, 0.88), (0.97, 1.00, 1.00), draw_char_shen, draw_char_zhen),  # 深圳
        ("sz_neon_gold",    (0.96, 0.70, 0.15), (0.20, 0.10, 0.03), draw_char_zao,  draw_char_cha),   # 早茶
        ("sz_neon_magenta", (0.92, 0.18, 0.48), (1.00, 0.96, 0.98), draw_char_fu,   draw_char_tian),  # 福田
        ("sz_neon_emerald", (0.09, 0.64, 0.45), (0.97, 1.00, 0.98), draw_char_cha,  draw_char_ju),    # 茶居
    ]
    for key, bg, fg, fn_top, fn_bot in neon_specs:
        w, h = 256, 512
        img = np.zeros((h, w, 4), dtype=np.float32)
        img[..., :3] = bg
        img[..., 3] = 1.0
        draw_rounded_rect(img, 0.06, 0.03, 0.94, 0.97, 0.06, tuple(min(1.0, c * 1.06) for c in bg))
        fn_top(img[256:512, :, :], 0.12, 0.10, 0.76, fg)
        fn_bot(img[0:256, :, :],   0.12, 0.10, 0.76, fg)
        textures[key] = numpy_to_blender_image(f"Tex_{key}", img)

    # 4. Ping An Finance Centre Podium Emblem Plaque
    w, h = 512, 160
    pa = np.zeros((h, w, 4), dtype=np.float32)
    pa[..., :3] = (0.08, 0.13, 0.24)
    pa[..., 3] = 1.0
    draw_rounded_rect(pa, 0.04, 0.14, 0.96, 0.86, 0.06, (0.95, 0.68, 0.22))
    draw_rounded_rect(pa, 0.055, 0.20, 0.945, 0.80, 0.04, (0.10, 0.16, 0.28))
    draw_rounded_rect(pa, 0.10, 0.30, 0.22, 0.70, 0.04, (0.96, 0.45, 0.14))
    draw_rounded_rect(pa, 0.28, 0.54, 0.86, 0.68, 0.03, (0.98, 0.94, 0.85))
    draw_rounded_rect(pa, 0.28, 0.32, 0.68, 0.44, 0.03, (0.95, 0.76, 0.36))
    textures["pingan_sign"] = numpy_to_blender_image("Tex_PingAn_Sign", pa)

    # 5. Illuminated Shenzhen Metro Transit Map Texture (for Civic Center Wing Shelter!)
    w, h = 384, 256
    tmap = np.zeros((h, w, 4), dtype=np.float32)
    tmap[..., :3] = (0.12, 0.17, 0.28)
    tmap[..., 3] = 1.0
    draw_rounded_rect(tmap, 0.04, 0.06, 0.96, 0.94, 0.05, (0.93, 0.95, 0.98))
    # Header bar (Shenzhen Metro Red)
    draw_rounded_rect(tmap, 0.07, 0.78, 0.93, 0.90, 0.03, (0.85, 0.16, 0.22))
    draw_rounded_rect(tmap, 0.12, 0.82, 0.45, 0.86, 0.015, (0.98, 0.98, 0.99))
    # Colorful Shenzhen Metro network lines (Line 1 Green, Line 2 Orange, Line 3 Blue, Line 4 Red, Line 11 Purple!)
    draw_rounded_rect(tmap, 0.10, 0.56, 0.90, 0.61, 0.01, (0.10, 0.66, 0.38))  # Line 1
    draw_rounded_rect(tmap, 0.14, 0.36, 0.86, 0.41, 0.01, (0.92, 0.52, 0.14))  # Line 2
    draw_rounded_rect(tmap, 0.34, 0.14, 0.39, 0.72, 0.01, (0.14, 0.58, 0.92))  # Line 3
    draw_rounded_rect(tmap, 0.62, 0.14, 0.67, 0.72, 0.01, (0.84, 0.18, 0.24))  # Line 4
    draw_rounded_rect(tmap, 0.16, 0.20, 0.84, 0.25, 0.01, (0.48, 0.24, 0.74))  # Line 11
    for cx, cy in ((0.365, 0.585), (0.645, 0.585), (0.365, 0.385), (0.645, 0.385), (0.645, 0.225)):
        draw_circle(tmap, cx, cy, 0.045, (0.12, 0.16, 0.24))
        draw_circle(tmap, cx, cy, 0.025, (1.0, 1.0, 1.0))
    textures["transit_map"] = numpy_to_blender_image("Tex_Transit_Map", tmap)

    # 6. Colorful Drink-Row Vending Machine Display Texture (NO blinding pure-white rectangle!)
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
        # Dark shelf bar
        draw_rounded_rect(vend, 0.08, y_bot - 0.03, 0.92, y_bot, 0.005, (0.25, 0.30, 0.38))
        for col_i in range(5):
            bx0 = 0.12 + col_i * 0.16
            bcol = bottle_cols[(row_i * 3 + col_i) % len(bottle_cols)]
            draw_rounded_rect(vend, bx0, y_bot + 0.01, bx0 + 0.11, y_bot + 0.19, 0.02, bcol)
            draw_rounded_rect(vend, bx0 + 0.025, y_bot + 0.18, bx0 + 0.085, y_bot + 0.22, 0.01, (0.96, 0.96, 0.98))
    textures["vending_drinks"] = numpy_to_blender_image("Tex_Vending_Drinks", vend)

    # 7. Asphalt Charcoal Slate Texture
    rng = np.random.default_rng(755)
    w, h = 512, 512
    noise = rng.normal(0.0, 0.015, (h, w))
    grain = (noise + np.roll(noise, 1, 0) + np.roll(noise, -1, 0) + np.roll(noise, 1, 1) + np.roll(noise, -1, 1)) / 5.0
    asphalt = np.zeros((h, w, 4), dtype=np.float32)
    asphalt[..., 0] = np.clip(0.265 + grain, 0.18, 0.34)
    asphalt[..., 1] = np.clip(0.295 + grain, 0.21, 0.37)
    asphalt[..., 2] = np.clip(0.350 + grain * 1.1, 0.25, 0.43)
    asphalt[..., 3] = 1.0
    textures["asphalt"] = numpy_to_blender_image("Tex_Asphalt", asphalt)

    # 8. Coastal Granite Sidewalk Pavers
    w, h = 512, 512
    sw = np.zeros((h, w, 4), dtype=np.float32)
    sw_noise = rng.normal(0.0, 0.008, (h, w))
    sw[..., 0] = np.clip(0.80 + sw_noise, 0.73, 0.86)
    sw[..., 1] = np.clip(0.81 + sw_noise, 0.74, 0.87)
    sw[..., 2] = np.clip(0.84 + sw_noise, 0.77, 0.90)
    sw[..., 3] = 1.0
    for step in range(0, 512, 64):
        sw[step:step+2, :, :3] *= 0.92
        sw[:, step:step+2, :3] *= 0.92
    textures["sidewalk"] = numpy_to_blender_image("Tex_Sidewalk", sw)

    return textures


# ---------------------------------------------------------------------------
# Material Factory (Proper sRGB -> Linear Pipeline!)
# ---------------------------------------------------------------------------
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


def create_materials(textures, night_mode=False):
    em_win = 2.2 if night_mode else 0.08
    em_sign = 2.4 if night_mode else 0.25
    em_cbd = 2.6 if night_mode else 0.06  # Clean silver-icy by day, vivid LED light show ONLY at night!

    M = {}
    # South China Lingnan red-ochre earth strata & coastal granite base
    M["soil_dark"] = make_mat("Mat_Soil_Dark", hex_col("#68564c"), roughness=0.90, specular=0.12)
    M["soil_mid"] = make_mat("Mat_Soil_Mid", hex_col("#cf763c"), roughness=0.86, specular=0.14)
    M["pebble_light"] = make_mat("Mat_Pebble_Light", hex_col("#e6d8c5"), roughness=0.75, specular=0.18)
    M["pebble_warm"] = make_mat("Mat_Pebble_Warm", hex_col("#c4ae94"), roughness=0.78, specular=0.15)
    M["sidewalk"] = make_mat("Mat_Sidewalk", hex_col("#d2d6de"), roughness=0.76, specular=0.22, image=textures["sidewalk"])
    M["curb"] = make_mat("Mat_Curb", hex_col("#b4bac6"), roughness=0.78, specular=0.20)
    M["road"] = make_mat(
        "Mat_Road_Asphalt",
        hex_col("#404856"),
        roughness=0.18 if night_mode else 0.82,
        specular=0.80 if night_mode else 0.22,
        coat=0.60 if night_mode else 0.0,
        image=textures["asphalt"],
    )
    M["road_paint"] = make_mat("Mat_Road_Paint", hex_col("#f3f5f9"), roughness=0.62, specular=0.20)
    M["lawn_green"] = make_mat("Mat_Lawn_Green", hex_col("#4c9e47"), roughness=0.76, specular=0.14)

    # Ping An Finance Centre (Clean brushed stainless steel + deep sapphire glass by day; Futian CBD light show at night!)
    M["pa_steel"] = make_mat("Mat_PA_Steel", hex_col("#e2e7ef"), roughness=0.30, metallic=0.60, specular=0.62)
    M["pa_steel_dark"] = make_mat("Mat_PA_Steel_Dark", hex_col("#8b98a8"), roughness=0.38, metallic=0.55)
    M["pa_glass"] = make_mat("Mat_PA_Glass", hex_col("#2a5f88"), roughness=0.15, metallic=0.20, specular=0.78, coat=0.48)
    M["pa_podium"] = make_mat("Mat_PA_Podium", hex_col("#dfe3e8"), roughness=0.55, specular=0.30)
    M["pa_sign"] = make_mat(
        "Mat_PA_Sign",
        hex_col("#162238"),
        roughness=0.28,
        emission_strength=em_sign,
        image=textures["pingan_sign"],
        image_emission=True,
    )
    # Daytime sleek cool steel-silver; transforms into vibrant cyan/gold/magenta Futian CBD light show at night!
    M["cbd_led_cyan"] = make_mat(
        "Mat_CBD_LED_Cyan",
        hex_col("#9bd8f0") if not night_mode else hex_col("#33d6ff"),
        roughness=0.22,
        metallic=0.30,
        emission_color=hex_col("#33d6ff"),
        emission_strength=em_cbd,
    )
    M["cbd_led_gold"] = make_mat(
        "Mat_CBD_LED_Gold",
        hex_col("#c8d6e5") if not night_mode else hex_col("#ffc845"),
        roughness=0.22,
        metallic=0.30,
        emission_color=hex_col("#ffc845"),
        emission_strength=em_cbd,
    )
    M["cbd_led_magenta"] = make_mat(
        "Mat_CBD_LED_Magenta",
        hex_col("#c4d2e4") if not night_mode else hex_col("#ff3d9e"),
        roughness=0.22,
        metallic=0.30,
        emission_color=hex_col("#ff3d9e"),
        emission_strength=em_cbd,
    )

    # China Resources "Spring Bamboo" (春笋)
    M["bamboo_glass"] = make_mat("Mat_Bamboo_Glass", hex_col("#366c91"), roughness=0.14, metallic=0.22, specular=0.80, coat=0.52)
    M["bamboo_grid"] = make_mat("Mat_Bamboo_Grid", hex_col("#eef2f6"), roughness=0.34, metallic=0.36, specular=0.52)
    M["bamboo_crown"] = make_mat(
        "Mat_Bamboo_Crown",
        hex_col("#bfe3f5"),
        roughness=0.20,
        metallic=0.25,
        emission_color=hex_col("#66d9ff"),
        emission_strength=2.6 if night_mode else 0.14,
    )

    # Architectural Windows
    M["window_dark"] = make_mat("Mat_Window_Dark", hex_col("#26415c"), roughness=0.18, specular=0.60, coat=0.30)
    M["window_lit_warm"] = make_mat(
        "Mat_Window_Lit_Warm",
        hex_col("#f5d27a"),
        roughness=0.25,
        emission_color=hex_col("#ffd870"),
        emission_strength=em_win,
    )
    M["window_lit_soft"] = make_mat(
        "Mat_Window_Lit_Soft",
        hex_col("#f7e3a8"),
        roughness=0.28,
        emission_color=hex_col("#ffe59e"),
        emission_strength=em_win * 0.85,
    )
    M["podium_glass"] = make_mat(
        "Mat_Konbini_Glass",
        hex_col("#f5e8c4"),
        roughness=0.20,
        emission_color=hex_col("#ffe6a3"),
        emission_strength=1.8 if night_mode else 0.14,
    )

    # Lingnan Qilou Tea House + 4-Color Manchu Stained Glass!
    M["qilou_cream"] = make_mat("Mat_Qilou_Cream", hex_col("#f0dfc0"), roughness=0.76, specular=0.18)
    M["qilou_terra"] = make_mat("Mat_Qilou_Terra", hex_col("#c76938"), roughness=0.72, specular=0.20)
    M["qilou_jade"] = make_mat("Mat_Qilou_Jade", hex_col("#196b59"), roughness=0.44, coat=0.25)
    M["qilou_roof"] = make_mat("Mat_Qilou_Roof", hex_col("#1c5e4b"), roughness=0.46, coat=0.28)
    M["qilou_trim"] = make_mat("Mat_Qilou_Trim", hex_col("#472b1c"), roughness=0.64)
    M["qilou_interior"] = make_mat(
        "Mat_Ramen_Shoji",
        hex_col("#f7d486"),
        roughness=0.36,
        emission_color=hex_col("#ffbc4d"),
        emission_strength=2.2 if night_mode else 0.18,
    )
    M["manchu_blue"] = make_mat("Mat_Manchu_Blue", hex_col("#2288cc"), roughness=0.24, emission_color=hex_col("#33aaff"), emission_strength=1.4 if night_mode else 0.10)
    M["manchu_gold"] = make_mat("Mat_Manchu_Gold", hex_col("#f2b632"), roughness=0.24, emission_color=hex_col("#ffcc44"), emission_strength=1.6 if night_mode else 0.12)
    M["manchu_ruby"] = make_mat("Mat_Manchu_Ruby", hex_col("#d9324b"), roughness=0.24, emission_color=hex_col("#ff4560"), emission_strength=1.5 if night_mode else 0.10)
    M["manchu_jade"] = make_mat("Mat_Manchu_Jade", hex_col("#22a878"), roughness=0.24, emission_color=hex_col("#2ee0a0"), emission_strength=1.4 if night_mode else 0.10)

    M["qilou_sign"] = make_mat("Mat_Qilou_Sign", hex_col("#126b5c"), roughness=0.30, emission_strength=em_sign, image=textures["qilou_sign"], image_emission=True)
    M["awning_teal"] = make_mat("Mat_Awning_Teal", hex_col("#147864"), roughness=0.58)
    M["awning_cream"] = make_mat("Mat_Awning_Cream", hex_col("#f7f1e3"), roughness=0.60)
    M["lantern_red"] = make_mat("Mat_Lantern_Red", hex_col("#eb3426"), roughness=0.36, emission_color=hex_col("#ff5226"), emission_strength=2.8 if night_mode else 0.28)
    M["stool_red"] = make_mat("Mat_Stool_Red", hex_col("#d9322b"), roughness=0.40)

    # Authentic Shenzhen Neon Signs (Faces + Solid Matching Side Frames!)
    M["neon_cyan"] = make_mat("Mat_Neon_Cyan", hex_col("#12a0e0"), roughness=0.26, emission_strength=em_sign, image=textures["sz_neon_cyan"], image_emission=True)
    M["neon_gold"] = make_mat("Mat_Neon_Yellow", hex_col("#f5ad24"), roughness=0.26, emission_strength=em_sign, image=textures["sz_neon_gold"], image_emission=True)
    M["neon_magenta"] = make_mat("Mat_Neon_Pink", hex_col("#eb2d79"), roughness=0.26, emission_strength=em_sign, image=textures["sz_neon_magenta"], image_emission=True)
    M["neon_emerald"] = make_mat("Mat_Neon_Purple", hex_col("#17a875"), roughness=0.26, emission_strength=em_sign, image=textures["sz_neon_emerald"], image_emission=True)
    M["frame_cyan"] = make_mat("Mat_Frame_Cyan", hex_col("#0c78ad"), roughness=0.38)
    M["frame_gold"] = make_mat("Mat_Frame_Gold", hex_col("#c78814"), roughness=0.38)
    M["frame_magenta"] = make_mat("Mat_Frame_Magenta", hex_col("#bd1c5c"), roughness=0.38)
    M["frame_emerald"] = make_mat("Mat_Frame_Emerald", hex_col("#0e7d56"), roughness=0.38)

    # Shenzhen Metro Viaduct, Train, Portal & Totem
    M["viaduct_concrete"] = make_mat("Mat_Viaduct_Concrete", hex_col("#c9c6bf"), roughness=0.80, specular=0.18)
    M["viaduct_dark"] = make_mat("Mat_Viaduct_Dark", hex_col("#8f8d88"), roughness=0.82, specular=0.14)
    M["metro_body"] = make_mat("Mat_Train_Body", hex_col("#f2f4f7"), roughness=0.28, metallic=0.15, coat=0.30)
    M["metro_crimson"] = make_mat("Mat_Metro_Crimson", hex_col("#d92332"), roughness=0.30, coat=0.35)
    M["metro_roof"] = make_mat("Mat_Train_Roof", hex_col("#9ea5ae"), roughness=0.45, metallic=0.25)
    M["train_window"] = make_mat(
        "Mat_Train_Window",
        hex_col("#f5e8ba") if night_mode else hex_col("#243547"),
        roughness=0.16,
        emission_color=hex_col("#ffeaad"),
        emission_strength=1.8 if night_mode else 0.05,
    )
    M["metro_logo"] = make_mat("Mat_Metro_Logo", hex_col("#f7f8fa"), roughness=0.26, emission_strength=1.6 if night_mode else 0.18, image=textures["metro_logo"], image_emission=True)

    # Civic Center Inspired Wing Pavilion + Glowing Transit Map
    M["wing_red"] = make_mat("Mat_Wing_Red", hex_col("#e03c31"), roughness=0.36, coat=0.25)
    M["wing_gold"] = make_mat("Mat_Wing_Gold", hex_col("#f5b82e"), roughness=0.36, coat=0.25)
    M["wing_blue"] = make_mat("Mat_Wing_Blue", hex_col("#1c7ed6"), roughness=0.36, coat=0.25)
    M["transit_map"] = make_mat("Mat_Transit_Map", hex_col("#eef2f8"), roughness=0.24, emission_strength=1.8 if night_mode else 0.16, image=textures["transit_map"], image_emission=True)

    # Subtropical Shenzhen Greenery (Smooth pale-grey Royal Palm trunks + bright crownshafts + varied Bougainvillea!)
    M["palm_trunk"] = make_mat("Mat_Palm_Trunk", hex_col("#a69c92"), roughness=0.80, specular=0.14)
    M["tree_bark"] = make_mat("Mat_Tree_Bark", hex_col("#6e4c36"), roughness=0.84, specular=0.14)
    M["palm_crownshaft"] = make_mat("Mat_Palm_Crownshaft", hex_col("#4b993a"), roughness=0.58)
    M["palm_frond"] = make_mat("Mat_Palm_Frond", hex_col("#2d8a38"), roughness=0.58, specular=0.20)
    M["palm_frond_hi"] = make_mat("Mat_Palm_Frond_Hi", hex_col("#49ad46"), roughness=0.56, specular=0.20)
    M["foliage_green"] = make_mat("Mat_Foliage_Green", hex_col("#2d7a36"), roughness=0.66)
    M["boug_1"] = make_mat("Mat_Boug_Main", hex_col("#e6297b"), roughness=0.62, specular=0.18)
    M["boug_2"] = make_mat("Mat_Boug_Light", hex_col("#ff5ca4"), roughness=0.60, specular=0.18)
    M["boug_3"] = make_mat("Mat_Boug_Deep", hex_col("#b8165e"), roughness=0.64, specular=0.18)

    # Hardware, Bikes, Vending
    M["metal_dark"] = make_mat("Mat_Metal_Dark", hex_col("#252c38"), roughness=0.40, metallic=0.50)
    M["metal_light"] = make_mat("Mat_Metal_Light", hex_col("#dce1e8"), roughness=0.32, metallic=0.40)
    M["guardrail_white"] = make_mat("Mat_Guardrail_White", hex_col("#eff2f7"), roughness=0.38, metallic=0.15)
    M["planter_stone"] = make_mat("Mat_Planter_Stone", hex_col("#c8ccd4"), roughness=0.72)
    M["bike_yellow"] = make_mat("Mat_Bike_Yellow", hex_col("#fcc419"), roughness=0.32, coat=0.30)
    M["bike_blue"] = make_mat("Mat_Bike_Blue", hex_col("#228be6"), roughness=0.32, coat=0.30)
    M["vending_teal"] = make_mat("Mat_Vending_Blue", hex_col("#12998e"), roughness=0.32, coat=0.28)
    M["vending_orange"] = make_mat("Mat_Vending_Red", hex_col("#f06529"), roughness=0.32, coat=0.28)
    M["vending_display"] = make_mat(
        "Mat_Vending_Display",
        hex_col("#e8f0f7"),
        roughness=0.22,
        emission_strength=1.35 if night_mode else 0.14,
        image=textures["vending_drinks"],
        image_emission=True,
    )
    M["ac_white"] = make_mat("Mat_AC_White", hex_col("#e2e5ea"), roughness=0.50)

    M["lamp_glow"] = make_mat("Mat_Lamp_Glow", hex_col("#fff3d4"), roughness=0.18, emission_color=hex_col("#ffecb8"), emission_strength=3.6 if night_mode else 0.30)
    M["traffic_green"] = make_mat("Mat_Traffic_Green", hex_col("#24f08a"), roughness=0.18, emission_color=hex_col("#24ff92"), emission_strength=3.2 if night_mode else 1.6)
    M["traffic_red"] = make_mat("Mat_Traffic_Red", hex_col("#f02b2b"), roughness=0.18, emission_color=hex_col("#ff2e2e"), emission_strength=0.10)

    # Iconic Shenzhen Vehicles
    M["sz_taxi_blue"] = make_mat("Mat_SZ_Taxi_Blue", hex_col("#1992e8"), roughness=0.24, coat=0.55)
    M["sz_taxi_white"] = make_mat("Mat_SZ_Taxi_White", hex_col("#f5f7fa"), roughness=0.26, coat=0.50)
    M["sz_ev_green"] = make_mat("Mat_SZ_EV_Green", hex_col("#33b889"), roughness=0.26, coat=0.50)
    M["car_glass"] = make_mat("Mat_Car_Glass", hex_col("#182436"), roughness=0.12, coat=0.50)
    M["car_headlight"] = make_mat("Mat_Car_Headlight", hex_col("#fff5d4"), roughness=0.15, emission_color=hex_col("#fff0ba"), emission_strength=3.2 if night_mode else 0.20)
    M["car_taillight"] = make_mat("Mat_Car_Taillight", hex_col("#eb1e1e"), roughness=0.18, emission_color=hex_col("#ff2424"), emission_strength=2.4 if night_mode else 0.12)

    # Pedestrians & Umbrellas
    M["skin"] = make_mat("Mat_Skin", hex_col("#f2c2a2"), roughness=0.58)
    M["hair"] = make_mat("Mat_Hair", hex_col("#221e24"), roughness=0.68)
    M["coat_blue"] = make_mat("Mat_Coat_Blue", hex_col("#2268cf"), roughness=0.60)
    M["coat_coral"] = make_mat("Mat_Coat_Red", hex_col("#e64949"), roughness=0.60)
    M["coat_mint"] = make_mat("Mat_Coat_Teal", hex_col("#24a38c"), roughness=0.60)
    M["coat_white"] = make_mat("Mat_Coat_Cream", hex_col("#f0efe8"), roughness=0.60)
    M["coat_violet"] = make_mat("Mat_Coat_Purple", hex_col("#764ec2"), roughness=0.60)
    M["umb_red"] = make_mat("Mat_Umbrella_Red", hex_col("#e03142"), roughness=0.36, coat=0.25)
    M["umb_yellow"] = make_mat("Mat_Umbrella_Yellow", hex_col("#f5c22c"), roughness=0.36, coat=0.25)
    M["umb_cyan"] = make_mat("Mat_Umbrella_Blue", hex_col("#22a8e6"), roughness=0.36, coat=0.25)
    M["umb_pink"] = make_mat("Mat_Umbrella_Pink", hex_col("#f05998"), roughness=0.36, coat=0.25)

    M["cloud"] = make_mat("Mat_Cloud", hex_col("#3a4478") if night_mode else hex_col("#faf8f5"), roughness=0.88, specular=0.08)

    return M


# ---------------------------------------------------------------------------
# 1. Floating Diorama Base, Shennan Blvd Roads, Raised Sidewalks & Greenbelt Planter
# ---------------------------------------------------------------------------
def build_base_and_roads(root, M):
    base_group = make_empty("Base_And_Roads", parent=root)

    S = 4.0
    R = 0.58

    pts_bot = rounded_rect_points(-S, -S, S, S, R, R, R, R, arc_steps=12)
    extruded_rounded_poly("Base_Soil_Bottom", pts_bot, -0.84, -0.37, M["soil_dark"], parent=base_group, bevel=0.045, bevel_segments=3)

    pts_mid = rounded_rect_points(-S + 0.008, -S + 0.008, S - 0.008, S - 0.008, R, R, R, R, arc_steps=12)
    extruded_rounded_poly("Base_Soil_Mid", pts_mid, -0.38, -0.13, M["soil_mid"], parent=base_group, bevel=0.025, bevel_segments=2)

    pts_road = rounded_rect_points(-S + 0.014, -S + 0.014, S - 0.014, S - 0.014, R, R, R, R, arc_steps=12)
    extruded_rounded_poly("Base_Road_Asphalt", pts_road, -0.14, -0.04, M["road"], parent=base_group, bevel=0.015, bevel_segments=2, uv_scale=2.2)

    # Three raised coastal granite sidewalk slabs
    pts_sw_main = rounded_rect_points(-S - 0.02, -1.18, 1.30, S + 0.02, r_bl=0.0, r_br=0.14, r_tr=0.0, r_tl=R, arc_steps=10)
    extruded_rounded_poly("Sidewalk_Main_Plaza", pts_sw_main, -0.145, 0.0, M["sidewalk"], parent=base_group, bevel=0.018, bevel_segments=2, uv_scale=2.0)

    pts_sw_fl = rounded_rect_points(-S - 0.02, -S - 0.02, 1.30, -2.78, r_bl=R, r_br=0.0, r_tr=0.14, r_tl=0.0, arc_steps=10)
    extruded_rounded_poly("Sidewalk_Front_Left", pts_sw_fl, -0.145, 0.0, M["sidewalk"], parent=base_group, bevel=0.018, bevel_segments=2, uv_scale=2.0)

    pts_sw_fr = rounded_rect_points(2.90, -S - 0.02, S + 0.02, S + 0.02, r_bl=0.0, r_br=R, r_tr=R, r_tl=0.0, arc_steps=10)
    extruded_rounded_poly("Sidewalk_Front_Right", pts_sw_fr, -0.145, 0.0, M["sidewalk"], parent=base_group, bevel=0.018, bevel_segments=2, uv_scale=2.0)

    box_obj("Lip_RoadA_Left",   (-3.98, -1.98, -0.095), (0.08, 1.62, 0.10), M["sidewalk"], bevel=0.015, parent=base_group)
    box_obj("Lip_RoadB_Bottom", ( 2.10, -3.98, -0.095), (1.62, 0.08, 0.10), M["sidewalk"], bevel=0.015, parent=base_group)
    box_obj("Lip_RoadB_Top",    ( 2.10,  3.98, -0.095), (1.62, 0.08, 0.10), M["sidewalk"], bevel=0.015, parent=base_group)

    # Raised Shennan-Blvd-style Coastal Curb Greenbelt Planter (replaces flat green rectangle!)
    box_obj("SZ_Greenbelt_Curb", (-0.64, -3.68, 0.032), (2.28, 0.34, 0.064), M["planter_stone"], bevel=0.012, parent=base_group)
    box_obj("SZ_Greenbelt_Lawn", (-0.64, -3.68, 0.048), (2.16, 0.24, 0.048), M["lawn_green"], bevel=0.008, parent=base_group)
    # Sculpted lush low tropical shrubs & tiny bougainvillea accents inside the greenbelt!
    for idx, (sx, r, smat) in enumerate((
        (-1.45, 0.095, M["foliage_green"]), (-1.28, 0.080, M["palm_frond_hi"]),
        (-0.85, 0.090, M["foliage_green"]), (-0.72, 0.068, M["boug_2"]),
        (-0.22, 0.095, M["foliage_green"]), (-0.08, 0.072, M["boug_1"]),
        ( 0.24, 0.085, M["palm_frond_hi"]),
    )):
        sphere_obj(f"SZ_Greenbelt_Bush_{idx}", (sx, -3.68, 0.115), (r * 1.15, r * 0.92, r * 0.80), smat, subdivisions=2, parent=base_group)

    # Crisp Road Markings
    z_paint = -0.036
    for i in range(6):
        cy = -2.58 + i * 0.24
        box_obj(f"CrosswalkA_{i}", (0.62, cy, z_paint), (0.88, 0.125, 0.008), M["road_paint"], bevel=0.002, parent=base_group)
    for i in range(6):
        cx = 1.50 + i * 0.24
        box_obj(f"CrosswalkB_{i}", (cx, -0.55, z_paint), (0.125, 0.88, 0.008), M["road_paint"], bevel=0.002, parent=base_group)
    for idx, cx in enumerate((-3.45, -2.55, -1.65, -0.75)):
        box_obj(f"LaneDashA_{idx}", (cx, -1.98, z_paint), (0.42, 0.065, 0.007), M["road_paint"], bevel=0.002, parent=base_group)
    for idx, cy in enumerate((0.55, 1.45, 2.35, 3.25)):
        box_obj(f"LaneDashB_{idx}", (2.10, cy, z_paint), (0.065, 0.42, 0.007), M["road_paint"], bevel=0.002, parent=base_group)

    # Organic coastal granite pebbles in Lingnan earth cross-section
    rng = random.Random(755)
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
            if side == "x_neg":
                sphere_obj(f"Soil_Pebble_{pebble_idx}", (-S - 0.005, pos, pz), (0.05, r_maj, rz), mat_p, subdivisions=2, parent=base_group)
            else:
                sphere_obj(f"Soil_Pebble_{pebble_idx}", (pos, S + 0.005, pz), (r_maj, 0.05, rz), mat_p, subdivisions=2, parent=base_group)
            pebble_idx += 1

    return base_group


# ---------------------------------------------------------------------------
# 2. Landmark #1: Ping An Finance Centre (平安金融中心)
# ---------------------------------------------------------------------------
def build_ping_an_tower(root, M):
    """Slender crystalline chamfered supertall with 8 stainless-steel mega-fins & sleek PAFC glass podium."""
    g = make_empty("Landmark_PingAn_Centre", location=(-2.48, 0.64, 0.0), parent=root)

    # Sleek Architectural PAFC Mall Podium (dark steel mullions + cantilevered glass canopy + rooftop chillers!)
    pod_w, pod_d, pod_h = 2.08, 1.90, 0.74
    box_obj("PA_Podium_Frame", (0.0, 0.0, pod_h / 2.0), (pod_w, pod_d, pod_h), M["metal_dark"], bevel=0.02, parent=g)
    for i in range(4):
        bx = -0.72 + i * 0.48
        box_obj(f"PA_Podium_GlassF_{i}", (bx, -pod_d / 2.0 - 0.005, pod_h * 0.48), (0.39, 0.035, pod_h * 0.74), M["podium_glass"], bevel=0.006, parent=g)
        box_obj(f"PA_Podium_GlassB_{i}", (bx,  pod_d / 2.0 + 0.005, pod_h * 0.48), (0.39, 0.035, pod_h * 0.74), M["podium_glass"], bevel=0.006, parent=g)
    for i in range(3):
        by = -0.56 + i * 0.56
        box_obj(f"PA_Podium_GlassR_{i}", ( pod_w / 2.0 + 0.005, by, pod_h * 0.48), (0.035, 0.42, pod_h * 0.74), M["podium_glass"], bevel=0.006, parent=g)
        box_obj(f"PA_Podium_GlassL_{i}", (-pod_w / 2.0 - 0.005, by, pod_h * 0.48), (0.035, 0.42, pod_h * 0.74), M["podium_glass"], bevel=0.006, parent=g)
    # Sleek cantilevered steel entry canopy + illuminated entry lintel strip
    box_obj("PA_Podium_Canopy", (0.0, -0.05, pod_h + 0.052), (pod_w + 0.20, pod_d + 0.16, 0.105), M["pa_steel"], bevel=0.022, parent=g)
    box_obj("PA_Entry_GlowBar", (0.0, -pod_d / 2.0 - 0.12, pod_h + 0.002), (1.72, 0.03, 0.025), M["cbd_led_cyan"], bevel=0.004, parent=g)
    sign_box("PA_Brand_Plaque", (-0.12, -pod_d / 2.0 - 0.12, pod_h + 0.115), (1.06, 0.05, 0.22), M["pa_sign"], M["metal_dark"], face_axis="y", parent=g)
    # Back-side podium rooftop mechanical pods (for rich 360° back-orbit detail!)
    box_obj("PA_Podium_HVAC_0", (-0.72, 0.68, pod_h + 0.18), (0.32, 0.28, 0.16), M["ac_white"], bevel=0.015, parent=g)
    box_obj("PA_Podium_HVAC_1", ( 0.72, 0.68, pod_h + 0.18), (0.32, 0.28, 0.16), M["ac_white"], bevel=0.015, parent=g)

    def chamfer_ring(half_w, cham, z):
        w, c = half_w, cham
        return [
            (-w + c, -w, z), ( w - c, -w, z),
            ( w, -w + c, z), ( w,  w - c, z),
            ( w - c,  w, z), (-w + c,  w, z),
            (-w,  w - c, z), (-w, -w + c, z),
        ]

    def shaft_dims(z):
        # Sleeker, taller Ping An taper (less stubby, refined architectural slenderness!)
        u = max(0.0, min(1.0, (z - 0.74) / (4.48 - 0.74)))
        hw = 0.75 + (0.48 - 0.75) * u
        ch = 0.15 + (0.11 - 0.15) * u
        return hw, ch

    z_levels = [
        (0.74, 0.75, 0.15),
        (4.48, 0.48, 0.11),
        (5.06, 0.18, 0.05),
        (5.32, 0.022, 0.007),
    ]
    bm = bmesh.new()
    rings = [[bm.verts.new(pt) for pt in chamfer_ring(hw, ch, z)] for (z, hw, ch) in z_levels]
    bm.faces.new(list(reversed(rings[0])))
    for r_i in range(len(rings) - 1):
        r0, r1 = rings[r_i], rings[r_i + 1]
        for k in range(8):
            k2 = (k + 1) % 8
            bm.faces.new([r0[k], r0[k2], r1[k2], r1[k]])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("PA_Glass_Shaft", bm, M["pa_glass"], parent=g, smooth=False)

    def build_tapered_fin(name, p0, p1, w0, w1, mat):
        v0, v1 = Vector(p0), Vector(p1)
        axis = (v1 - v0).normalized()
        ref = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
        u_dir = axis.cross(ref).normalized()
        v_dir = axis.cross(u_dir).normalized()
        bm_f = bmesh.new()
        r0 = [bm_f.verts.new(v0 + (su * u_dir + sv * v_dir) * w0) for su, sv in ((-1,-1),(1,-1),(1,1),(-1,1))]
        r1 = [bm_f.verts.new(v1 + (su * u_dir + sv * v_dir) * w1) for su, sv in ((-1,-1),(1,-1),(1,1),(-1,1))]
        bm_f.faces.new(list(reversed(r0)))
        bm_f.faces.new(r1)
        for k in range(4):
            k2 = (k + 1) % 4
            bm_f.faces.new([r0[k], r0[k2], r1[k2], r1[k]])
        bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
        obj = create_mesh_object(name, bm_f, mat, parent=g, smooth=False)
        apply_bevel(obj, width=0.008, segments=2)
        return obj

    for face_idx in range(4):
        ang = face_idx * (math.pi / 2.0)
        ca, sa = math.cos(ang), math.sin(ang)
        for side_sign in (-1.0, 1.0):
            lx0, ly0 = side_sign * (0.75 - 0.14), -(0.75 + 0.024)
            lx1, ly1 = side_sign * (0.48 - 0.10), -(0.48 + 0.022)
            p0 = (lx0 * ca - ly0 * sa, lx0 * sa + ly0 * ca, 0.74)
            p1 = (lx1 * ca - ly1 * sa, lx1 * sa + ly1 * ca, 4.48)
            build_tapered_fin(f"PA_MegaFin_Low_{face_idx}_{int(side_sign)}", p0, p1, 0.042, 0.034, M["pa_steel"])
            lx2, ly2 = side_sign * 0.011, -0.022
            p2 = (lx2 * ca - ly2 * sa, lx2 * sa + ly2 * ca, 5.32)
            build_tapered_fin(f"PA_MegaFin_Top_{face_idx}_{int(side_sign)}", p1, p2, 0.034, 0.014, M["pa_steel"])

        for mul_s in (-0.34, 0.0, 0.34):
            mx0, my0 = mul_s * (0.75 - 0.15) * 2.0, -(0.75 + 0.008)
            mx1, my1 = mul_s * (0.48 - 0.11) * 2.0, -(0.48 + 0.008)
            p0 = (mx0 * ca - my0 * sa, mx0 * sa + my0 * ca, 0.76)
            p1 = (mx1 * ca - my1 * sa, mx1 * sa + my1 * ca, 4.46)
            build_tapered_fin(f"PA_Mullion_{face_idx}_{mul_s:.2f}", p0, p1, 0.010, 0.008, M["pa_steel_dark"])

    led_mats = [M["cbd_led_cyan"], M["cbd_led_gold"], M["cbd_led_magenta"]]
    num_floors = 12
    for fi in range(num_floors):
        z = 0.90 + (fi + 0.5) / num_floors * 3.46
        hw, ch = shaft_dims(z)
        is_mech = (fi in (3, 7, 11))
        sp_h = 0.066 if is_mech else 0.026
        sp_pts = chamfer_ring(hw + 0.018, ch + 0.006, 0.0)
        extruded_rounded_poly(
            f"PA_Spandrel_{fi}",
            [(p[0], p[1]) for p in sp_pts],
            z - sp_h / 2.0,
            z + sp_h / 2.0,
            M["pa_steel"] if is_mech else M["pa_steel_dark"],
            parent=g,
            bevel=0.005,
            bevel_segments=1,
        )

        if fi in (1, 2, 4, 6, 8, 9, 10):
            bay_span = (hw - ch) * 1.44
            for face_idx in range(4):
                ang = face_idx * (math.pi / 2.0)
                ca, sa = math.cos(ang), math.sin(ang)
                ly = -(hw + 0.004)
                for b_idx in range(4):
                    if (fi * 3 + b_idx + face_idx) % 4 == 0:
                        continue
                    wmat = M["window_lit_warm"] if (fi + b_idx) % 2 == 0 else M["window_lit_soft"]
                    bx_loc = (-0.375 + b_idx * 0.25) * bay_span
                    wx = bx_loc * ca - ly * sa
                    wy = bx_loc * sa + ly * ca
                    box_obj(f"PA_WinBay_{fi}_{face_idx}_{b_idx}", (wx, wy, z + 0.115), (bay_span * 0.21, 0.018, 0.13), wmat, bevel=0.003, rotation=(0, 0, ang), parent=g)

        # Clean silver-icy chamfer strips by day -> vivid Futian CBD LED light show at night!
        if fi in (2, 5, 8, 10):
            lmat = led_mats[fi % 3]
            for c_idx in range(4):
                c_ang = math.radians(45.0 + c_idx * 90.0)
                dist = (hw - ch * 0.5) * math.sqrt(2.0) + 0.010
                box_obj(f"PA_LED_{fi}_{c_idx}", (math.cos(c_ang) * dist, math.sin(c_ang) * dist, z + 0.10), (0.14, 0.025, 0.068), lmat, bevel=0.005, rotation=(0, 0, c_ang + math.pi / 2.0), parent=g)

    # Illuminated Free Sky crown band + sleek brushed stainless needle spire (NO pink ball!)
    crown_pts = chamfer_ring(0.495, 0.115, 0.0)
    extruded_rounded_poly("PA_Crown_GlowRing", [(p[0], p[1]) for p in crown_pts], 4.42, 4.54, M["cbd_led_cyan"], parent=g, bevel=0.008, bevel_segments=1)
    cyl_obj("PA_Spire_Tip", (0.0, 0.0, 5.46), 0.024, 0.34, M["pa_steel"], vertices=12, radius2=0.005, parent=g)

    return g


# ---------------------------------------------------------------------------
# 3. Landmark #2: China Resources Tower "Spring Bamboo" (中国华润大厦「春笋」)
# ---------------------------------------------------------------------------
def build_spring_bamboo_tower(root, M):
    """Seamless parabolic bullet tower with full-height helical white diagrid wrapping all the way to the crystal tip!"""
    g = make_empty("Landmark_Spring_Bamboo", location=(0.24, 1.66, 0.0), parent=root)

    H = 3.66
    R_max = 0.77

    def bamboo_radius(t):
        if t < 0.24:
            return R_max * (0.93 + 0.07 * math.sin(t / 0.24 * math.pi * 0.5))
        u = (t - 0.24) / 0.76
        return R_max * max(0.022, (1.0 - (u ** 1.72)))

    # 1) Smooth Curved Glass Core Shell
    n_rings = 22
    n_seg = 30
    bm = bmesh.new()
    rings = []
    for ri in range(n_rings + 1):
        t = ri / n_rings
        z = t * H
        rad = bamboo_radius(t)
        rings.append([bm.verts.new((math.cos(si / n_seg * 2 * math.pi) * rad, math.sin(si / n_seg * 2 * math.pi) * rad, z)) for si in range(n_seg)])
    bm.faces.new(list(reversed(rings[0])))
    for ri in range(n_rings):
        r0, r1 = rings[ri], rings[ri + 1]
        for si in range(n_seg):
            si2 = (si + 1) % n_seg
            bm.faces.new([r0[si], r0[si2], r1[si2], r1[si]])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    create_mesh_object("Bamboo_Glass_Core", bm, M["bamboo_glass"], parent=g, smooth=True)

    # 2) Subtle Recessed Lit Office Window Segments behind the White Diagrid (varied bays, NOT solid beige stripes!)
    for fi in (2, 4, 6, 8):
        t0 = (fi - 0.28) / 10.5
        t1 = (fi + 0.14) / 10.5
        z0, z1 = t0 * H, t1 * H
        r0, r1 = bamboo_radius(t0) + 0.005, bamboo_radius(t1) + 0.005
        wmat = M["window_lit_warm"] if fi in (2, 6) else M["cbd_led_cyan"]
        bm_l = bmesh.new()
        for k in range(30):
            # Subtle architectural breaks between lit office suites!
            if (k + fi * 2) % 5 == 0:
                continue
            a0 = (k / 30) * 2 * math.pi
            a1 = ((k + 1) / 30) * 2 * math.pi
            v00 = bm_l.verts.new((math.cos(a0) * r0, math.sin(a0) * r0, z0))
            v10 = bm_l.verts.new((math.cos(a1) * r0, math.sin(a1) * r0, z0))
            v11 = bm_l.verts.new((math.cos(a1) * r1, math.sin(a1) * r1, z1))
            v01 = bm_l.verts.new((math.cos(a0) * r1, math.sin(a0) * r1, z1))
            bm_l.faces.new([v00, v10, v11, v01])
        bmesh.ops.recalc_face_normals(bm_l, faces=bm_l.faces)
        create_mesh_object(f"Bamboo_LitBand_{fi}", bm_l, wmat, parent=g, smooth=True)

    # 3) Seamless Full-Height White Steel Diagrid Lattice tapering all the way to the apex tip!
    n_helices = 12
    for direction in (-1, 1):
        for hi in range(n_helices):
            base_ang = (hi / n_helices) * 2.0 * math.pi
            pts = []
            radii = []
            steps = 26
            for si in range(steps + 1):
                t = si / steps
                z = t * H
                rad = bamboo_radius(t) + 0.022 * (1.0 - t * 0.45)
                ang = base_ang + direction * t * math.radians(114.0)
                pts.append((math.cos(ang) * rad, math.sin(ang) * rad, z))
                radii.append(max(0.32, 1.0 - t * 0.62))
            tube_curve(f"Bamboo_Diagrid_{direction}_{hi}", pts, 0.019, M["bamboo_grid"], parent=g, bevel_res=2, radii=radii)

    # Structural collar rings including seamless upper crown collar
    for fi in range(1, 11):
        t = fi / 11.0
        z = t * H
        rad = bamboo_radius(t) + 0.016
        pts = [(math.cos(k / 30 * 2 * math.pi) * rad, math.sin(k / 30 * 2 * math.pi) * rad, z) for k in range(31)]
        tube_curve(f"Bamboo_Ring_{fi}", pts, 0.014 * (1.0 - t * 0.3), M["bamboo_grid"], parent=g, bevel_res=2)

    # Seamless illuminated upper crystal crown tucked cleanly INSIDE the upper diagrid + fine stainless needle!
    t_crown = 0.87
    bm_c = bmesh.new()
    c_rings = []
    for k in range(6):
        tc = t_crown + (1.0 - t_crown) * (k / 5.0)
        rc = bamboo_radius(tc) + 0.004
        zc = tc * H
        c_rings.append([bm_c.verts.new((math.cos(s / 24 * 2 * math.pi) * rc, math.sin(s / 24 * 2 * math.pi) * rc, zc)) for s in range(24)])
    for k in range(5):
        r0, r1 = c_rings[k], c_rings[k + 1]
        for s in range(24):
            s2 = (s + 1) % 24
            bm_c.faces.new([r0[s], r0[s2], r1[s2], r1[s]])
    bm_c.faces.new(c_rings[-1])
    bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
    create_mesh_object("Bamboo_Apex_Glow", bm_c, M["bamboo_crown"], parent=g, smooth=True)

    cyl_obj("Bamboo_Needle_Tip", (0.0, 0.0, H + 0.12), 0.015, 0.26, M["pa_steel"], vertices=10, radius2=0.004, parent=g)
    cyl_obj("Bamboo_Base_Plinth", (0.0, 0.0, 0.07), 0.89, 0.14, M["pa_podium"], vertices=28, radius2=0.85, bevel=0.02, parent=g)

    return g


# ---------------------------------------------------------------------------
# 4. Landmark #3: Lingnan Qilou Tea House (深圳东门骑楼茶居) — 360° Crafted!
# ---------------------------------------------------------------------------
def build_lingnan_qilou(root, M):
    """Authentic Cantonese/Shenzhen Qilou with 4-color Manchu glass, crisp non-mirrored Chinese neon & detailed back wall!"""
    g = make_empty("Building_Lingnan_Qilou", location=(0.14, -0.38, 0.0), parent=root)

    W, D = 1.66, 1.38
    h1 = 0.92
    h2 = 0.72

    # Ground floor recessed warm shop core + Qilou colonnade with subtle arched lintel brackets!
    box_obj("Qilou_Inner_Core", (0.0, 0.14, h1 / 2.0), (W - 0.08, D - 0.34, h1), M["qilou_terra"], bevel=0.015, parent=g)
    box_obj("Qilou_Shop_Glow", (0.0, -D / 2.0 + 0.30, 0.45), (1.36, 0.05, 0.62), M["qilou_interior"], bevel=0.008, parent=g)
    for mx in (-0.66, -0.22, 0.22, 0.66):
        box_obj(f"Qilou_Mullion_{mx:.2f}", (mx, -D / 2.0 + 0.28, 0.45), (0.036, 0.04, 0.66), M["qilou_trim"], bevel=0.005, parent=g)

    pillar_xs = (-W / 2.0 + 0.09, -0.26, +0.26, W / 2.0 - 0.09)
    py_front = -D / 2.0 + 0.08
    for idx, px in enumerate(pillar_xs):
        box_obj(f"Qilou_Pillar_{idx}", (px, py_front, h1 / 2.0), (0.14, 0.14, h1), M["qilou_cream"], bevel=0.015, parent=g)
        box_obj(f"Qilou_PillarBase_{idx}", (px, py_front, 0.09), (0.18, 0.18, 0.18), M["qilou_terra"], bevel=0.014, parent=g)
        box_obj(f"Qilou_PillarCap_{idx}", (px, py_front, h1 - 0.16), (0.18, 0.18, 0.055), M["qilou_jade"], bevel=0.010, parent=g)
    box_obj("Qilou_Front_Beam", (0.0, py_front, h1 - 0.06), (W + 0.02, 0.16, 0.14), M["qilou_cream"], bevel=0.015, parent=g)
    box_obj("Qilou_Jade_Cornice", (0.0, 0.0, h1 + 0.035), (W + 0.14, D + 0.14, 0.09), M["qilou_jade"], bevel=0.018, parent=g)

    # 2nd Floor: Cream Plaster + Authentic 4-Color Manchu Stained-Glass Windows (满洲窗: Ruby, Gold, Emerald, Cobalt!)
    z2 = h1 + 0.075
    box_obj("Qilou_2F_Body", (0.0, 0.0, z2 + h2 / 2.0), (W, D, h2), M["qilou_cream"], bevel=0.022, parent=g)
    manchu_pairs = [
        (M["manchu_ruby"], M["manchu_gold"]),
        (M["manchu_gold"], M["manchu_jade"]),
        (M["manchu_blue"], M["manchu_ruby"]),
    ]
    for idx, wx in enumerate((-0.48, 0.0, 0.48)):
        m_left, m_right = manchu_pairs[idx]
        box_obj(f"Qilou_2F_Frame_{idx}", (wx, -D / 2.0 - 0.012, z2 + 0.36), (0.37, 0.05, 0.48), M["qilou_jade"], bevel=0.010, parent=g)
        # Upper stained-glass transoms (2 colorful Manchu panes per window!)
        box_obj(f"Qilou_2F_ManchuL_{idx}", (wx - 0.072, -D / 2.0 - 0.026, z2 + 0.475), (0.13, 0.028, 0.145), m_left, bevel=0.004, parent=g)
        box_obj(f"Qilou_2F_ManchuR_{idx}", (wx + 0.072, -D / 2.0 - 0.026, z2 + 0.475), (0.13, 0.028, 0.145), m_right, bevel=0.004, parent=g)
        # Lower warm glowing tea-room window
        box_obj(f"Qilou_2F_PaneBot_{idx}", (wx, -D / 2.0 - 0.025, z2 + 0.255), (0.28, 0.028, 0.22), M["qilou_interior"], bevel=0.004, parent=g)

    # Detailed Right (+X), Left (-X), AND Back (+Y) Elevations (so 360° back-orbit is equally crafted!)
    for idx, wy in enumerate((-0.28, 0.28)):
        box_obj(f"Qilou_2F_SideWinF_{idx}", (W / 2.0 + 0.012, wy, z2 + 0.36), (0.045, 0.32, 0.44), M["qilou_jade"], bevel=0.008, parent=g)
        box_obj(f"Qilou_2F_SideWin_{idx}",  (W / 2.0 + 0.022, wy, z2 + 0.36), (0.028, 0.25, 0.36), M["qilou_interior"], bevel=0.005, parent=g)
    # Detailed Back Wall (+Y): 2 framed windows + ground service door + 2 wall-mounted AC condenser units!
    for idx, bx in enumerate((-0.42, 0.42)):
        box_obj(f"Qilou_2F_BackFrame_{idx}", (bx, D / 2.0 + 0.012, z2 + 0.36), (0.36, 0.045, 0.44), M["qilou_jade"], bevel=0.008, parent=g)
        box_obj(f"Qilou_2F_BackWin_{idx}",   (bx, D / 2.0 + 0.022, z2 + 0.36), (0.28, 0.028, 0.36), M["qilou_interior"], bevel=0.005, parent=g)
    box_obj("Qilou_Back_Door", (-0.42, D / 2.0 + 0.01, 0.38), (0.34, 0.04, 0.72), M["qilou_trim"], bevel=0.008, parent=g)
    box_obj("Qilou_Back_AC0",  ( 0.42, D / 2.0 + 0.09, 0.62), (0.24, 0.14, 0.16), M["ac_white"], bevel=0.015, parent=g)
    box_obj("Qilou_Back_AC1",  ( 0.42, D / 2.0 + 0.09, 1.15), (0.24, 0.14, 0.16), M["ac_white"], bevel=0.015, parent=g)

    # Lingnan Stepped Pediment Crest (山花女儿墙) + Glazed Jade Eave Skirt
    z_roof = z2 + h2
    box_obj("Qilou_Roof_Slab", (0.0, 0.0, z_roof + 0.02), (W - 0.08, D - 0.08, 0.06), M["viaduct_dark"], bevel=0.005, parent=g)
    box_obj("Qilou_Eave_Front", (0.0, -D / 2.0 - 0.08, z_roof + 0.02), (W + 0.24, 0.26, 0.08), M["qilou_roof"], bevel=0.015, rotation=(math.radians(24), 0, 0), parent=g)
    box_obj("Qilou_Eave_Right", (W / 2.0 + 0.08, 0.0, z_roof + 0.02), (0.26, D + 0.20, 0.08), M["qilou_roof"], bevel=0.015, rotation=(0, math.radians(24), 0), parent=g)
    box_obj("Qilou_Eave_Left",  (-W / 2.0 - 0.08, 0.0, z_roof + 0.02), (0.26, D + 0.20, 0.08), M["qilou_roof"], bevel=0.015, rotation=(0, math.radians(-24), 0), parent=g)
    box_obj("Qilou_Eave_Back",  (0.0, D / 2.0 + 0.08, z_roof + 0.02), (W + 0.24, 0.26, 0.08), M["qilou_roof"], bevel=0.015, rotation=(math.radians(-24), 0, 0), parent=g)

    box_obj("Qilou_Crest_Base", (0.0, -D / 2.0 + 0.06, z_roof + 0.16), (W + 0.02, 0.12, 0.24), M["qilou_cream"], bevel=0.016, parent=g)
    box_obj("Qilou_Crest_Mid",  (0.0, -D / 2.0 + 0.06, z_roof + 0.34), (0.94, 0.13, 0.16), M["qilou_cream"], bevel=0.018, parent=g)
    box_obj("Qilou_Crest_Cap",  (0.0, -D / 2.0 + 0.06, z_roof + 0.44), (0.56, 0.15, 0.09), M["qilou_jade"],  bevel=0.016, parent=g)
    box_obj("Qilou_Crest_Plaque", (0.0, -D / 2.0 - 0.008, z_roof + 0.31), (0.52, 0.03, 0.13), M["qilou_terra"], bevel=0.008, parent=g)
    box_obj("Qilou_Crest_Gold",   (0.0, -D / 2.0 - 0.020, z_roof + 0.31), (0.28, 0.02, 0.05), M["manchu_gold"], bevel=0.005, parent=g)
    for px_c in (-0.48, 0.48):
        box_obj(f"Qilou_Crest_Finial_{px_c:.2f}", (px_c, -D / 2.0 + 0.06, z_roof + 0.32), (0.10, 0.14, 0.24), M["qilou_jade"], bevel=0.014, parent=g)
    box_obj("Qilou_Parapet_B",  (0.0, D / 2.0 - 0.05, z_roof + 0.12), (W, 0.10, 0.18), M["qilou_cream"], bevel=0.012, parent=g)
    box_obj("Qilou_Parapet_L",  (-W / 2.0 + 0.05, 0.0, z_roof + 0.12), (0.10, D - 0.10, 0.18), M["qilou_cream"], bevel=0.012, parent=g)
    box_obj("Qilou_Parapet_R",  ( W / 2.0 - 0.05, 0.0, z_roof + 0.12), (0.10, D - 0.10, 0.18), M["qilou_cream"], bevel=0.012, parent=g)

    # Rooftop Bougainvillea terrace planter
    box_obj("Qilou_Roof_Planter", (0.28, 0.12, z_roof + 0.12), (0.52, 0.44, 0.16), M["qilou_terra"], bevel=0.015, parent=g)
    for idx, (bx, by, bz, r, bm_mat) in enumerate((
        (0.28, 0.12, 0.26, 0.15, M["foliage_green"]),
        (0.16, 0.06, 0.32, 0.11, M["boug_1"]),
        (0.38, 0.18, 0.33, 0.11, M["boug_2"]),
        (0.28, 0.04, 0.38, 0.095, M["boug_3"]),
        (0.22, 0.20, 0.32, 0.095, M["foliage_green"]),
    )):
        sphere_obj(f"Qilou_Roof_Boug_{idx}", (bx, by, z_roof + bz), r, bm_mat, subdivisions=2, parent=g)

    # Horizontal Main Signboard (using sign_box for crisp non-stretched edges!)
    sign_box("Qilou_Main_Sign", (0.0, -D / 2.0 - 0.09, h1 + 0.08), (1.36, 0.075, 0.28), M["qilou_sign"], M["qilou_jade"], face_axis="y", parent=g)

    # Jade & Cream Striped Sloped Awning + 4 Hanging Red Lanterns
    awning_y = -D / 2.0 - 0.26
    awning_z = h1 - 0.10
    n_stripes = 11
    stripe_w = (W + 0.04) / n_stripes
    for i in range(n_stripes):
        sx = -(W + 0.04) / 2.0 + stripe_w * (i + 0.5)
        smat = M["awning_teal"] if i % 2 == 0 else M["awning_cream"]
        box_obj(f"Qilou_Awning_{i}", (sx, awning_y, awning_z), (stripe_w * 0.99, 0.48, 0.062), smat, bevel=0.014, rotation=(math.radians(24), 0, 0), parent=g)
        box_obj(f"Qilou_Valance_{i}", (sx, awning_y - 0.215, awning_z - 0.135), (stripe_w * 0.98, 0.045, 0.085), smat, bevel=0.012, parent=g)

    for idx, lx in enumerate((-0.58, -0.19, 0.19, 0.58)):
        lpivot = make_empty(f"Anim_Lantern_{idx}", location=(lx, awning_y - 0.16, awning_z - 0.13), parent=g)
        cyl_obj(f"Lantern_Cord_{idx}", (0.0, 0.0, -0.04), 0.008, 0.08, M["metal_dark"], vertices=6, parent=lpivot)
        cyl_obj(f"Lantern_CapTop_{idx}", (0.0, 0.0, -0.08), 0.048, 0.022, M["metal_dark"], vertices=14, parent=lpivot)
        sphere_obj(f"Lantern_Body_{idx}", (0.0, 0.0, -0.16), (0.084, 0.084, 0.095), M["lantern_red"], subdivisions=3, parent=lpivot)
        cyl_obj(f"Lantern_CapBot_{idx}", (0.0, 0.0, -0.24), 0.044, 0.022, M["metal_dark"], vertices=14, parent=lpivot)

    # --- Crisp Authentic Vertical Chinese Neon Signs (ZERO collisions, ZERO edge stretching, ZERO mirroring!) ---
    # Left flank: '深圳' (Cyan) & '早茶' (Gold) stacked cleanly ABOVE the awning, clear of left roof eave!
    neon_left = [
        ("Neon_Sign_Cyan",   M["neon_cyan"],    M["frame_cyan"],    z2 + 0.52),
        ("Neon_Sign_Yellow", M["neon_gold"],    M["frame_gold"],    z2 + 0.04),
    ]
    nsx = -W / 2.0 - 0.24
    nsy = -D / 2.0 - 0.02
    for sname, smat, fmat, sz in neon_left:
        box_obj(f"{sname}_Brk1", (nsx + 0.14, nsy + 0.02, sz + 0.11), (0.18, 0.026, 0.024), M["metal_dark"], bevel=0.004, parent=g)
        box_obj(f"{sname}_Brk2", (nsx + 0.14, nsy + 0.02, sz - 0.11), (0.18, 0.026, 0.024), M["metal_dark"], bevel=0.004, parent=g)
        sign_box(sname, (nsx, nsy, sz), (0.21, 0.075, 0.42), smat, fmat, face_axis="y", parent=g)

    # Right flank (+X): '茶居' (Emerald) & '福田' (Magenta) facing cleanly along Road B!
    neon_right = [
        ("Neon_Sign_Purple", M["neon_emerald"], M["frame_emerald"], z2 + 0.42),
        ("Neon_Sign_Pink",   M["neon_magenta"], M["frame_magenta"], h1 - 0.12),
    ]
    rsx = W / 2.0 + 0.16
    rsy = -D / 2.0 + 0.14
    for sname, smat, fmat, sz in neon_right:
        box_obj(f"{sname}_Brk1", (rsx - 0.10, rsy, sz + 0.11), (0.14, 0.026, 0.024), M["metal_dark"], bevel=0.004, parent=g)
        box_obj(f"{sname}_Brk2", (rsx - 0.10, rsy, sz - 0.11), (0.14, 0.026, 0.024), M["metal_dark"], bevel=0.004, parent=g)
        sign_box(sname, (rsx, rsy, sz), (0.075, 0.21, 0.42), smat, fmat, face_axis="x", parent=g)

    # Outdoor Tea Stools
    for idx, sx in enumerate((-0.52, -0.20, 0.12, 0.44)):
        sy = -D / 2.0 - 0.22
        cyl_obj(f"Stool_Seat_{idx}", (sx, sy, 0.19), 0.068, 0.034, M["stool_red"], vertices=16, bevel=0.008, parent=g)
        cyl_obj(f"Stool_Leg_{idx}", (sx, sy, 0.095), 0.017, 0.18, M["metal_dark"], vertices=8, parent=g)
        cyl_obj(f"Stool_Foot_{idx}", (sx, sy, 0.012), 0.045, 0.016, M["metal_dark"], vertices=12, parent=g)

    # Smart Beverage Vending Kiosks with Colorful Drink-Row Textures (NOT blinding white rectangles!)
    for vname, vmat, vy in (("Kiosk_Teal", M["vending_teal"], -0.22), ("Kiosk_Orange", M["vending_orange"], +0.16)):
        vx = W / 2.0 + 0.14
        box_obj(vname, (vx, vy, 0.28), (0.23, 0.31, 0.56), vmat, bevel=0.02, parent=g)
        box_obj(f"{vname}_Display", (vx + 0.112, vy, 0.36), (0.022, 0.24, 0.25), M["vending_display"], bevel=0.004, parent=g)
        box_obj(f"{vname}_Chute",   (vx + 0.112, vy, 0.11), (0.022, 0.21, 0.085), M["metal_dark"], bevel=0.005, parent=g)

    return g


# ---------------------------------------------------------------------------
# 5. Landmark #4: Elevated Shenzhen Metro Viaduct (Double-Sided Bougainvillea & Portals!) & Train
# ---------------------------------------------------------------------------
def build_shenzhen_metro(root, M):
    vg = make_empty("Railway_Viaduct", parent=root)

    vy = 3.06
    deck_z = 1.62
    deck_w = 0.86

    box_obj("Viaduct_Deck_Base", (0.10, vy, deck_z), (7.74, deck_w, 0.24), M["viaduct_concrete"], bevel=0.025, parent=vg)
    box_obj("Viaduct_Wall_Front", (0.10, vy - deck_w / 2.0 + 0.045, deck_z + 0.175), (7.74, 0.09, 0.17), M["viaduct_concrete"], bevel=0.015, parent=vg)
    box_obj("Viaduct_Wall_Back",  (0.10, vy + deck_w / 2.0 - 0.045, deck_z + 0.175), (7.74, 0.09, 0.17), M["viaduct_concrete"], bevel=0.015, parent=vg)
    box_obj("Viaduct_Ballast", (0.10, vy, deck_z + 0.125), (7.70, deck_w - 0.18, 0.05), M["viaduct_dark"], bevel=0.005, parent=vg)

    # Sleek modern Shenzhen Metro Overhead Catenary Portal Frames at both viaduct ends (frames train entry/exit cleanly!)
    for idx, px in enumerate((-3.68, 3.84)):
        box_obj(f"Viaduct_PortalL_{idx}", (px, vy - deck_w / 2.0 + 0.05, deck_z + 0.56), (0.075, 0.085, 0.84), M["metal_light"], bevel=0.012, parent=vg)
        box_obj(f"Viaduct_PortalR_{idx}", (px, vy + deck_w / 2.0 - 0.05, deck_z + 0.56), (0.075, 0.085, 0.84), M["metal_light"], bevel=0.012, parent=vg)
        box_obj(f"Viaduct_PortalTop_{idx}", (px, vy, deck_z + 0.98), (0.09, deck_w + 0.02, 0.075), M["metal_light"], bevel=0.014, parent=vg)
        box_obj(f"Viaduct_PortalAccent_{idx}", (px, vy, deck_z + 1.02), (0.095, deck_w * 0.55, 0.028), M["metro_crimson"], bevel=0.005, parent=vg)

    # Double-sided Shenzhen Bougainvillea (勒杜鹃) planters along BOTH Front (-Y) AND Back (+Y) of viaduct!
    rng = random.Random(7552)
    for side_sign, sfx in ((-1.0, "F"), (1.0, "B")):
        xs = (1.75, 2.55, 3.30, -0.85) if side_sign < 0 else (2.55, 1.75, -0.85, -2.15)
        for seg_x in xs:
            py_box = vy + side_sign * (deck_w / 2.0 + 0.055)
            box_obj(f"Viaduct_Planter_{sfx}_{seg_x:.2f}", (seg_x, py_box, deck_z + 0.12), (0.66, 0.12, 0.11), M["planter_stone"], bevel=0.012, parent=vg)
            # Lush draping emerald leaves
            for k in range(6):
                bx = seg_x - 0.25 + k * 0.10
                sphere_obj(f"Viaduct_Leaf_{sfx}_{seg_x:.1f}_{k}", (bx, py_box + side_sign * 0.02, deck_z + 0.185), (0.082, 0.072, 0.068), M["foliage_green"], subdivisions=2, parent=vg)
            # Varied fuchsia-magenta blossoms draping gracefully
            for k in range(9):
                bx = seg_x - 0.27 + k * 0.068 + rng.uniform(-0.018, 0.018)
                bz = deck_z + 0.22 + rng.uniform(-0.035, 0.038)
                by = py_box + side_sign * (0.042 + rng.uniform(-0.015, 0.02))
                rad = rng.uniform(0.044, 0.078)
                bmat = [M["boug_1"], M["boug_2"], M["boug_3"]][k % 3]
                sphere_obj(f"Viaduct_Boug_{sfx}_{seg_x:.1f}_{k}", (bx, by, bz), (rad, rad * 0.85, rad * 0.88), bmat, subdivisions=2, parent=vg)

    for ry in (vy - 0.165, vy + 0.165):
        box_obj(f"Viaduct_Rail_{ry:.2f}", (0.10, ry, deck_z + 0.172), (7.70, 0.032, 0.04), M["metal_dark"], bevel=0.004, parent=vg)
    for idx in range(28):
        sx = -3.55 + idx * 0.27
        box_obj(f"Viaduct_Sleeper_{idx}", (sx, vy, deck_z + 0.150), (0.075, 0.52, 0.024), M["qilou_trim"], bevel=0.003, parent=vg)

    for idx, px in enumerate((3.44, 1.05, -3.28)):
        box_obj(f"Viaduct_Pier_Col_{idx}", (px, vy, (deck_z - 0.12) / 2.0), (0.34, 0.62, deck_z - 0.10), M["viaduct_concrete"], bevel=0.030, parent=vg)
        box_obj(f"Viaduct_Pier_Foot_{idx}", (px, vy, 0.06), (0.44, 0.72, 0.12), M["viaduct_dark"], bevel=0.018, parent=vg)
        box_obj(f"Viaduct_Pier_Cap_{idx}", (px, vy, deck_z - 0.16), (0.48, deck_w + 0.04, 0.15), M["viaduct_concrete"], bevel=0.022, parent=vg)

    # --- Sleek Aerodynamic White & Crimson Shenzhen Metro Train (3 Connected Cars with Sloped Noses & Gangways!) ---
    # Default static position sits cleanly wholly inside the viaduct span so no car is cut off in still renders!
    train_g = make_empty("Anim_Train", location=(1.18, vy, deck_z + 0.20), parent=root)
    car_len = 1.56
    car_w = 0.54
    car_h = 0.56
    gap = 0.08

    for c_idx in range(3):
        cx = (1 - c_idx) * (car_len + gap)
        car_g = make_empty(f"Train_Car_{c_idx}", location=(cx, 0.0, 0.0), parent=train_g)

        box_obj(f"Train_Bogie_{c_idx}", (0.0, 0.0, 0.06), (car_len - 0.14, car_w - 0.10, 0.12), M["metal_dark"], bevel=0.015, parent=car_g)
        box_obj(f"Train_Body_{c_idx}", (0.0, 0.0, 0.34), (car_len, car_w, car_h - 0.08), M["metro_body"], bevel=0.055, parent=car_g)
        box_obj(f"Train_RedStripe_{c_idx}", (0.0, 0.0, 0.20), (car_len + 0.014, car_w + 0.014, 0.105), M["metro_crimson"], bevel=0.010, parent=car_g)
        box_obj(f"Train_RedTop_{c_idx}", (0.0, 0.0, 0.545), (car_len + 0.008, car_w + 0.010, 0.032), M["metro_crimson"], bevel=0.005, parent=car_g)
        box_obj(f"Train_RoofAC_{c_idx}", (0.0, 0.0, 0.625), (car_len * 0.64, car_w * 0.58, 0.075), M["metro_roof"], bevel=0.022, parent=car_g)

        for w_idx in range(4):
            wx = -0.50 + w_idx * 0.335
            box_obj(f"Train_WinF_{c_idx}_{w_idx}", (wx, -car_w / 2.0 - 0.006, 0.38), (0.24, 0.02, 0.20), M["train_window"], bevel=0.006, parent=car_g)
            box_obj(f"Train_WinB_{c_idx}_{w_idx}", (wx, +car_w / 2.0 + 0.006, 0.38), (0.24, 0.02, 0.20), M["train_window"], bevel=0.006, parent=car_g)

        # Aerodynamic Sloped Cab Nose on Lead (c_idx=0) and Tail (c_idx=2) Cars!
        if c_idx == 0:
            box_obj("Train_Nose_Low",   (car_len / 2.0 + 0.06, 0.0, 0.21), (0.14, car_w - 0.04, 0.24), M["metro_body"], bevel=0.045, parent=car_g)
            box_obj("Train_Nose_Red",   (car_len / 2.0 + 0.07, 0.0, 0.19), (0.13, car_w - 0.02, 0.10), M["metro_crimson"], bevel=0.020, parent=car_g)
            box_obj("Train_Front_Glass",(car_len / 2.0 + 0.04, 0.0, 0.42), (0.14, car_w - 0.08, 0.20), M["car_glass"], bevel=0.030, rotation=(0, math.radians(-16), 0), parent=car_g)
            for hy in (-0.15, 0.15):
                box_obj(f"Train_Headlight_{hy:.2f}", (car_len / 2.0 + 0.128, hy, 0.16), (0.025, 0.075, 0.052), M["car_headlight"], bevel=0.006, parent=car_g)
        elif c_idx == 2:
            box_obj("Train_Tail_Low",   (-car_len / 2.0 - 0.06, 0.0, 0.21), (0.14, car_w - 0.04, 0.24), M["metro_body"], bevel=0.045, parent=car_g)
            box_obj("Train_Tail_Red",   (-car_len / 2.0 - 0.07, 0.0, 0.19), (0.13, car_w - 0.02, 0.10), M["metro_crimson"], bevel=0.020, parent=car_g)
            box_obj("Train_Rear_Glass", (-car_len / 2.0 - 0.04, 0.0, 0.42), (0.14, car_w - 0.08, 0.20), M["car_glass"], bevel=0.030, rotation=(0, math.radians(16), 0), parent=car_g)
            for hy in (-0.15, 0.15):
                box_obj(f"Train_Taillight_{hy:.2f}", (-car_len / 2.0 - 0.128, hy, 0.16), (0.025, 0.075, 0.052), M["car_taillight"], bevel=0.006, parent=car_g)

        # Ribbed flexible accordion gangway bellows connecting the cars seamlessly (NO floating air gap!)
        if c_idx < 2:
            box_obj(f"Train_Gangway_{c_idx}", (-car_len / 2.0 - gap / 2.0, 0.0, 0.34), (gap + 0.06, car_w * 0.80, car_h * 0.78), M["metal_dark"], bevel=0.015, parent=car_g)

    return vg, train_g


# ---------------------------------------------------------------------------
# 6. Shenzhen Metro Totem & Redesigned Civic Center "Dapeng Wings" Transit Pavilion!
# ---------------------------------------------------------------------------
def build_metro_totem_and_wing_pavilion(root, M):
    mg = make_empty("Shenzhen_Metro_Corner", parent=root)

    # 1) Iconic Shenzhen Metro Entrance Totem cleanly placed beside Ping An Mall (clear of Qilou signs!)
    tx, ty = -1.86, -0.98
    box_obj("Metro_Totem_Base", (tx, ty, 0.05), (0.24, 0.24, 0.10), M["metal_dark"], bevel=0.014, parent=mg)
    box_obj("Metro_Totem_Shaft", (tx, ty, 0.62), (0.13, 0.11, 1.06), M["metal_light"], bevel=0.014, parent=mg)
    box_obj("Metro_Totem_Stripe", (tx, ty - 0.058, 0.56), (0.036, 0.012, 0.72), M["metro_crimson"], bevel=0.004, parent=mg)
    sign_box("Metro_Totem_Head", (tx, ty, 1.24), (0.32, 0.11, 0.32), M["metro_logo"], M["metro_crimson"], face_axis="y", parent=mg)

    # 2) Redesigned Architectural Civic Center "大鹏展翅" Transit Shelter (Sweeping White Soffit + Glowing Shenzhen Metro Map!)
    px, py = 3.44, 1.08
    # Sleek architectural white angled V-columns
    for dy in (-0.38, 0.38):
        cyl_obj(f"Wing_PillarA_{dy:.2f}", (px + 0.10, py + dy, 0.44), 0.026, 0.88, M["metal_light"], vertices=12, rotation=(math.radians(9 * (1 if dy > 0 else -1)), 0, 0), parent=mg)
        cyl_obj(f"Wing_PillarB_{dy:.2f}", (px - 0.02, py + dy * 0.72, 0.46), 0.022, 0.90, M["metal_light"], vertices=12, rotation=(0, math.radians(-10), 0), parent=mg)

    # Sweeping gull-wing roof with crisp architectural white structural underside rib + crimson/gold/blue upper wave skin!
    def build_wing_shell(name, y_start, y_end, z_off, thick, x_scale, mat):
        bm_w = bmesh.new()
        steps = 10
        prev_ring = None
        for i in range(steps + 1):
            u = i / steps
            yy = y_start + (y_end - y_start) * u
            y_norm = (yy - py) / 0.78  # wider, sleeker seagull wing!
            z_wing = 0.90 + z_off + 0.06 * math.cos(y_norm * math.pi * 0.5) + 0.17 * (y_norm ** 4)
            x_half = (0.28 + 0.10 * (1.0 - abs(y_norm) * 0.48)) * x_scale
            tilt_z = 0.055
            ring = [
                bm_w.verts.new((px - x_half, yy, z_wing + tilt_z)),
                bm_w.verts.new((px + x_half, yy, z_wing - tilt_z * 0.4)),
                bm_w.verts.new((px + x_half, yy, z_wing - tilt_z * 0.4 - thick)),
                bm_w.verts.new((px - x_half, yy, z_wing + tilt_z - thick)),
            ]
            if prev_ring is not None:
                for k in range(4):
                    k2 = (k + 1) % 4
                    bm_w.faces.new([prev_ring[k], prev_ring[k2], ring[k2], ring[k]])
            else:
                bm_w.faces.new(list(reversed(ring)))
            if i == steps:
                bm_w.faces.new(ring)
            prev_ring = ring
        bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
        return create_mesh_object(name, bm_w, mat, parent=mg, smooth=True)

    # Crisp white architectural structural soffit running continuously underneath the colorful wing!
    build_wing_shell("Wing_Soffit_White", py - 0.78, py + 0.78, -0.028, 0.034, 0.96, M["metal_light"])
    build_wing_shell("Wing_Roof_Red",     py - 0.78, py - 0.24,  0.004, 0.032, 1.00, M["wing_red"])
    build_wing_shell("Wing_Roof_Gold",    py - 0.24, py + 0.24,  0.004, 0.032, 1.00, M["wing_gold"])
    build_wing_shell("Wing_Roof_Blue",    py + 0.24, py + 0.78,  0.004, 0.032, 1.00, M["wing_blue"])

    # Sleek glass windbreak frame + Illuminated Shenzhen Transit Route Map Lightbox + Modern Bench!
    box_obj("Wing_Frame_Top", (px + 0.14, py, 0.76), (0.045, 0.90, 0.035), M["metal_dark"], bevel=0.006, parent=mg)
    box_obj("Wing_Frame_Bot", (px + 0.14, py, 0.14), (0.045, 0.90, 0.035), M["metal_dark"], bevel=0.006, parent=mg)
    sign_box("Wing_Transit_Map", (px + 0.14, py, 0.45), (0.055, 0.78, 0.56), M["transit_map"], M["metal_dark"], face_axis="x", parent=mg)
    box_obj("Wing_Bench_Seat", (px - 0.02, py, 0.19), (0.16, 0.68, 0.040), M["qilou_cream"], bevel=0.010, parent=mg)
    for by in (-0.24, 0.24):
        box_obj(f"Wing_Bench_Leg_{by:.2f}", (px - 0.02, py + by, 0.095), (0.12, 0.035, 0.18), M["metal_dark"], bevel=0.006, parent=mg)

    return mg


# ---------------------------------------------------------------------------
# 7. Subtropical Shenzhen Greenery: Sculpted Royal Palms, Bougainvillea & Sleek Bikes
# ---------------------------------------------------------------------------
def build_royal_palm(name, location, scale, M, parent, with_pit=True):
    """Graceful Shenzhen Royal Palm (大王椰子) with pale-grey bulbous ringed trunk, bright crownshaft & layered fronds!"""
    pg = make_empty(name, location=location, parent=parent)
    if with_pit:
        box_obj(f"{name}_Pit_Rim", (0.0, 0.0, 0.035), (0.76, 0.76, 0.07), M["planter_stone"], bevel=0.014, parent=pg)
        box_obj(f"{name}_Pit_Soil", (0.0, 0.0, 0.045), (0.62, 0.62, 0.05), M["soil_dark"], bevel=0.005, parent=pg)
        for idx, (bx, by, bz, r, mat) in enumerate((
            (-0.18, -0.16, 0.14, 0.12, M["foliage_green"]),
            ( 0.18, -0.15, 0.15, 0.11, M["boug_1"]),
            ( 0.16,  0.17, 0.14, 0.12, M["foliage_green"]),
            (-0.16,  0.16, 0.16, 0.11, M["boug_2"]),
            ( 0.00, -0.22, 0.17, 0.10, M["boug_3"]),
            ( 0.22,  0.00, 0.16, 0.095, M["boug_2"]),
        )):
            sphere_obj(f"{name}_BaseBoug_{idx}", (bx, by, bz), r, mat, subdivisions=2, parent=pg)

    # Signature Royal Palm pale-grey gently bulbous lower trunk tapering cleanly into green crownshaft!
    h = 1.50 * scale
    trunk_pts = [
        (0.0, 0.0, 0.02),
        (0.02 * scale, -0.01 * scale, h * 0.22),
        (0.05 * scale, -0.02 * scale, h * 0.52),
        (0.04 * scale, -0.01 * scale, h * 0.85),
    ]
    tube_curve(f"{name}_Trunk", trunk_pts, 0.090 * scale, M["palm_trunk"], parent=pg, bevel_res=5, radii=[1.12, 1.02, 0.78, 0.60])
    cyl_obj(f"{name}_Crownshaft", (0.04 * scale, -0.01 * scale, h * 0.96), 0.056 * scale, 0.34 * scale, M["palm_crownshaft"], vertices=14, radius2=0.048 * scale, parent=pg)

    # 12 layered V-creased arching tropical palm fronds (inner upright + outer graceful arching tier!)
    top = Vector((0.04 * scale, -0.01 * scale, h * 1.08))
    for i in range(12):
        ang = (i / 12.0) * 2.0 * math.pi + 0.18
        is_upper = (i % 2 == 0)
        lift = (0.34 if is_upper else 0.16) * scale
        reach = (0.64 if is_upper else 0.62) * scale
        droop = (0.26 if is_upper else 0.40) * scale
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


def build_bougainvillea_tree(name, location, scale, M, parent):
    tg = make_empty(name, location=location, parent=parent)
    pts = [
        (0.0, 0.0, 0.0),
        (0.02 * scale, -0.02 * scale, 0.26 * scale),
        (0.05 * scale,  0.02 * scale, 0.54 * scale),
        (0.01 * scale,  0.03 * scale, 0.80 * scale),
    ]
    tube_curve(f"{name}_Trunk", pts, 0.058 * scale, M["tree_bark"], parent=tg, bevel_res=4)
    blobs = [
        ( 0.00,  0.00, 0.94, 0.26, M["foliage_green"]),
        (-0.18, -0.10, 0.88, 0.20, M["foliage_green"]),
        ( 0.18,  0.10, 0.88, 0.20, M["foliage_green"]),
        (-0.14,  0.14, 0.98, 0.18, M["palm_frond"]),
        ( 0.14, -0.14, 0.90, 0.18, M["foliage_green"]),
        (-0.22, -0.04, 0.96, 0.16, M["boug_1"]),
        ( 0.22,  0.06, 0.98, 0.17, M["boug_2"]),
        ( 0.02,  0.20, 1.08, 0.16, M["boug_1"]),
        ( 0.06, -0.20, 0.96, 0.15, M["boug_2"]),
        (-0.08,  0.02, 1.18, 0.17, M["boug_2"]),
        ( 0.14, -0.06, 1.12, 0.15, M["boug_3"]),
        (-0.16,  0.12, 1.08, 0.14, M["boug_1"]),
        ( 0.00, -0.04, 1.24, 0.13, M["boug_1"]),
        ( 0.24, -0.08, 0.92, 0.13, M["boug_3"]),
    ]
    for idx, (bx, by, bz, rad, smat) in enumerate(blobs):
        sphere_obj(f"{name}_Bloom_{idx}", (bx * scale, by * scale, bz * scale), (rad * scale, rad * scale, rad * 0.90 * scale), smat, subdivisions=3, parent=tg)
    return tg


def build_shared_bikes(root, M):
    """Sleek slender Shenzhen yellow (Meituan) & blue (Hello) shared bikes with handlebars & baskets!"""
    bg = make_empty("Street_Shared_Bikes", location=(-1.96, -3.14, 0.0), parent=root)
    box_obj("Bike_Bay_Border", (0.0, 0.0, 0.003), (0.64, 0.38, 0.005), M["road_paint"], bevel=0.001, parent=bg)
    box_obj("Bike_Bay_Inner",  (0.0, 0.0, 0.004), (0.58, 0.32, 0.005), M["sidewalk"], bevel=0.001, parent=bg)

    for idx, (bx, bmat) in enumerate(((-0.19, M["bike_yellow"]), (0.0, M["bike_yellow"]), (0.19, M["bike_blue"]))):
        # Slender tires & hubs
        cyl_obj(f"Bike_WheelF_{idx}", (bx,  0.10, 0.072), 0.068, 0.015, M["metal_dark"], vertices=14, rotation=(0, math.radians(90), 0), parent=bg)
        cyl_obj(f"Bike_WheelR_{idx}", (bx, -0.10, 0.072), 0.068, 0.015, M["metal_dark"], vertices=14, rotation=(0, math.radians(90), 0), parent=bg)
        # Sleek tubular frame (diagonal tube + fork + handlebar + tiny basket!)
        tube_curve(f"Bike_Frame_{idx}", [(bx, -0.10, 0.072), (bx, -0.02, 0.155), (bx, 0.08, 0.185), (bx, 0.10, 0.072)], 0.012, bmat, parent=bg, bevel_res=2)
        cyl_obj(f"Bike_Handlebar_{idx}", (bx, 0.085, 0.215), 0.008, 0.105, M["metal_dark"], vertices=8, rotation=(0, math.radians(90), 0), parent=bg)
        box_obj(f"Bike_Basket_{idx}",    (bx, 0.120, 0.185), (0.055, 0.048, 0.042), bmat, bevel=0.006, parent=bg)
        box_obj(f"Bike_Seat_{idx}",      (bx, -0.035, 0.175), (0.036, 0.058, 0.016), M["metal_dark"], bevel=0.005, parent=bg)
    return bg


def build_streetlamp(name, location, yaw_deg, M, parent):
    lg = make_empty(name, location=location, parent=parent)
    lg.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    cyl_obj(f"{name}_Base", (0.0, 0.0, 0.06), 0.052, 0.12, M["metal_dark"], vertices=12, parent=lg)
    pts = [(0.0, 0.0, 0.0), (0.0, 0.0, 1.18), (0.03, 0.0, 1.30), (0.11, 0.0, 1.38), (0.24, 0.0, 1.43), (0.38, 0.0, 1.44)]
    tube_curve(f"{name}_Pole", pts, 0.024, M["metal_light"], parent=lg, bevel_res=4)
    box_obj(f"{name}_Head", (0.42, 0.0, 1.445), (0.24, 0.095, 0.052), M["metal_dark"], bevel=0.018, parent=lg)
    box_obj(f"{name}_Glow", (0.43, 0.0, 1.412), (0.17, 0.065, 0.018), M["lamp_glow"], bevel=0.005, parent=lg)
    return lg


def build_traffic_light(root, M):
    # Positioned cleanly at the crosswalk corner (1.16, -2.96) — 100% clear of the Qilou awning & lanterns!
    tg = make_empty("Street_Traffic_Light", location=(1.16, -2.96, 0.0), parent=root)
    cyl_obj("Traffic_Pole", (0.0, 0.0, 0.68), 0.030, 1.36, M["metal_light"], vertices=12, parent=tg)
    cyl_obj("Traffic_Base", (0.0, 0.0, 0.04), 0.052, 0.08, M["metal_dark"], vertices=12, parent=tg)
    cyl_obj("Traffic_Arm", (0.0, 0.24, 1.26), 0.022, 0.52, M["metal_light"], vertices=10, rotation=(math.radians(90), 0, 0), parent=tg)
    box_obj("Traffic_Housing", (0.0, 0.34, 1.26), (0.13, 0.38, 0.145), M["metal_dark"], bevel=0.02, parent=tg)
    for side, sfx in ((+0.066, "Front"), (-0.066, "Back")):
        sphere_obj(f"Anim_Traffic_Green_{sfx}", (side, 0.22, 1.26), (0.022, 0.042, 0.042), M["traffic_green"], subdivisions=2, parent=tg)
        sphere_obj(f"Traffic_Amber_{sfx}",      (side, 0.34, 1.26), (0.018, 0.036, 0.036), M["viaduct_dark"], subdivisions=2, parent=tg)
        sphere_obj(f"Anim_Traffic_Red_{sfx}",   (side, 0.46, 1.26), (0.022, 0.042, 0.042), M["traffic_red"], subdivisions=2, parent=tg)
    return tg


def build_guardrail(root, M):
    gg = make_empty("Street_Guardrail", location=(-0.64, -2.90, 0.0), parent=root)
    length = 1.48
    h = 0.26
    box_obj("Guardrail_Top", (0.0, 0.0, h), (length, 0.032, 0.032), M["guardrail_white"], bevel=0.008, parent=gg)
    box_obj("Guardrail_Bot", (0.0, 0.0, 0.09), (length, 0.026, 0.026), M["guardrail_white"], bevel=0.006, parent=gg)
    for i in range(8):
        bx = -length / 2.0 + 0.03 + i * ((length - 0.06) / 7.0)
        cyl_obj(f"Guardrail_Post_{i}", (bx, 0.0, h / 2.0), 0.014, h, M["guardrail_white"], vertices=8, parent=gg)
    return gg


def build_street_furniture(root, M):
    sg = make_empty("Street_Furniture", parent=root)
    # Front Royal Palm cleanly separated from streetlamp!
    build_royal_palm("Tree_RoyalPalm_Front", (-2.78, -3.32, 0.0), 1.04, M, sg, with_pit=True)
    # Back Royal Palm framing the back plaza!
    build_royal_palm("Tree_RoyalPalm_Back",  (-3.42,  1.88, 0.0), 0.90, M, sg, with_pit=True)
    # Vibrant corner Bougainvillea tree
    build_bougainvillea_tree("Tree_Bougainvillea_Corner", (3.38, -3.32, 0.0), 0.74, M, sg)

    # Back-plaza bench & subtle planter beside viaduct (dresses back-orbit view cleanly!)
    box_obj("BackPlaza_Bench", (-1.15, 2.30, 0.16), (0.64, 0.20, 0.05), M["qilou_cream"], bevel=0.01, parent=sg)
    for dx in (-0.22, 0.22):
        box_obj(f"BackPlaza_BenchLeg_{dx:.2f}", (-1.15 + dx, 2.30, 0.08), (0.05, 0.16, 0.15), M["metal_dark"], bevel=0.006, parent=sg)

    build_shared_bikes(sg, M)
    # Left streetlamp cleanly forward-left of the palm fronds (ZERO tangling!)
    build_streetlamp("Streetlamp_Left",  (-3.68, -2.96, 0.0), 90.0, M, sg)
    build_streetlamp("Streetlamp_Right", ( 3.12, -0.12, 0.0), 180.0, M, sg)
    build_streetlamp("Streetlamp_Back",  (-1.85,  2.42, 0.0), 0.0, M, sg)
    build_traffic_light(sg, M)
    build_guardrail(sg, M)
    return sg


# ---------------------------------------------------------------------------
# 8. Iconic Shenzhen Vehicles (Clear Front/Back Silhouette BYD Taxi & Green EV!)
# ---------------------------------------------------------------------------
def build_sz_car(name, location, yaw_deg, M, parent, style="taxi"):
    cg = make_empty(name, location=location, parent=parent)
    cg.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))

    if style == "taxi":
        L, W = 0.76, 0.41
        # Lower sky-blue body
        box_obj(f"{name}_LowerBlue", (0.0, 0.0, 0.14), (L, W, 0.15), M["sz_taxi_blue"], bevel=0.042, segments=3, parent=cg)
        # Signature crisp white hood/belt
        box_obj(f"{name}_UpperWhite", (0.01, 0.0, 0.212), (L - 0.05, W - 0.015, 0.055), M["sz_taxi_white"], bevel=0.018, parent=cg)
        # Sloped forward-set sedan cabin (distinct longer front hood so driving direction is unmistakable!)
        box_obj(f"{name}_Cabin", (-0.05, 0.0, 0.305), (0.40, 0.35, 0.145), M["car_glass"], bevel=0.036, parent=cg)
        box_obj(f"{name}_Roof",  (-0.06, 0.0, 0.382), (0.34, 0.33, 0.038), M["sz_taxi_white"], bevel=0.015, parent=cg)
        # Glowing green/white Shenzhen TAXI roof sign
        box_obj(f"{name}_TaxiSign", (-0.03, 0.0, 0.422), (0.085, 0.14, 0.042), M["traffic_green"], bevel=0.012, parent=cg)
        # Front grille + bumpers
        box_obj(f"{name}_Grille",  ( L / 2.0 + 0.006, 0.0, 0.155), (0.02, 0.16, 0.055), M["metal_dark"], bevel=0.006, parent=cg)
        box_obj(f"{name}_BumperF", ( L / 2.0 + 0.005, 0.0, 0.095), (0.04, W - 0.04, 0.05), M["metal_dark"], bevel=0.01, parent=cg)
        box_obj(f"{name}_BumperR", (-L / 2.0 - 0.005, 0.0, 0.095), (0.04, W - 0.04, 0.05), M["metal_dark"], bevel=0.01, parent=cg)
    else:
        L, W = 0.72, 0.41
        box_obj(f"{name}_Body", (0.0, 0.0, 0.17), (L, W, 0.21), M["sz_ev_green"], bevel=0.045, segments=3, parent=cg)
        box_obj(f"{name}_Cabin", (-0.02, 0.0, 0.32), (0.58, 0.37, 0.16), M["car_glass"], bevel=0.034, parent=cg)
        box_obj(f"{name}_Roof",  (-0.02, 0.0, 0.405), (0.56, 0.37, 0.045), M["sz_taxi_white"], bevel=0.018, parent=cg)
        box_obj(f"{name}_Grille",( L / 2.0 + 0.006, 0.0, 0.155), (0.02, 0.18, 0.055), M["metal_dark"], bevel=0.006, parent=cg)

    for wx in (-0.22, 0.22):
        for wy in (-W / 2.0 - 0.01, W / 2.0 + 0.01):
            cyl_obj(f"{name}_Wheel_{wx:.2f}_{wy:.2f}", (wx, wy, 0.082), 0.082, 0.055, M["metal_dark"], vertices=16, rotation=(math.radians(90), 0, 0), parent=cg)
            cyl_obj(f"{name}_Hub_{wx:.2f}_{wy:.2f}", (wx, wy + (0.022 if wy > 0 else -0.022), 0.082), 0.042, 0.02, M["metal_light"], vertices=12, rotation=(math.radians(90), 0, 0), parent=cg)

    for ly in (-0.125, 0.125):
        box_obj(f"{name}_HL_{ly:.2f}", ( L / 2.0 + 0.008, ly, 0.170), (0.024, 0.088, 0.054), M["car_headlight"], bevel=0.006, parent=cg)
        box_obj(f"{name}_TL_{ly:.2f}", (-L / 2.0 - 0.008, ly, 0.170), (0.024, 0.088, 0.054), M["car_taillight"], bevel=0.006, parent=cg)

    return cg


# ---------------------------------------------------------------------------
# 9. Pedestrians with Dynamic Rain Umbrellas
# ---------------------------------------------------------------------------
def build_pedestrian(name, location, yaw_deg, coat_mat, umb_mat, M, parent, show_umbrella=False):
    pg = make_empty(name, location=location, parent=parent)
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
    to_del = [v for v in bm.verts if v.co.z < -0.02]
    bmesh.ops.delete(bm, geom=to_del, context="VERTS")
    for v in bm.verts:
        v.co.z *= 0.46
    create_mesh_object(f"{name}_UmbCanopy", bm, umb_mat, location=(0.02, 0.04, 0.50), parent=ug, smooth=True)
    if not show_umbrella:
        ug.scale = (0.001, 0.001, 0.001)
    return pg


# ---------------------------------------------------------------------------
# 10. Two Well-Sculpted Plump Coastal Cumulus Clouds (Zero "Peanut" Clouds or Clipping!)
# ---------------------------------------------------------------------------
def build_cloud(name, location, scale, M, parent, variant="big"):
    cg = make_empty(name, location=location, parent=parent)
    if variant == "big":
        puffs = [
            ( 0.00,  0.00, 0.15, 0.45),
            (-0.35, -0.02, 0.00, 0.35),
            ( 0.36,  0.02, 0.00, 0.36),
            (-0.58, -0.04, -0.08, 0.25),
            ( 0.60,  0.04, -0.08, 0.26),
            (-0.15,  0.16, 0.18, 0.32),
            ( 0.18, -0.14, 0.12, 0.30),
            ( 0.00, -0.18, -0.06, 0.28),
            ( 0.00,  0.18, -0.06, 0.28),
        ]
    else:
        puffs = [
            ( 0.00,  0.00, 0.12, 0.40),
            (-0.30, -0.02, -0.02, 0.31),
            ( 0.31,  0.03, -0.03, 0.30),
            (-0.10,  0.15, 0.12, 0.28),
            ( 0.12, -0.14, 0.04, 0.26),
            (-0.48,  0.00, -0.08, 0.21),
            ( 0.49,  0.02, -0.08, 0.20),
        ]
    for idx, (px, py, pz, r) in enumerate(puffs):
        sphere_obj(f"{name}_Puff_{idx}", (px * scale, py * scale, pz * scale), (r * scale, r * 0.94 * scale, r * 0.92 * scale), M["cloud"], subdivisions=3, parent=cg)
    return cg


# ---------------------------------------------------------------------------
# Studio Lighting, Sky Gradient Backdrop & Isometric Camera
# ---------------------------------------------------------------------------
def setup_studio_and_camera(night_mode=False):
    scene = bpy.context.scene

    world = bpy.data.worlds.new("Shenzhen_World")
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
    if night_mode:
        bg_light.inputs["Color"].default_value = (*hex_col("#161d40"), 1.0)
        bg_light.inputs["Strength"].default_value = 0.28
    else:
        bg_light.inputs["Color"].default_value = (*hex_col("#dcebfa"), 1.0)
        bg_light.inputs["Strength"].default_value = 0.62

    bg_cam = wnodes.new("ShaderNodeBackground")
    tex_coord = wnodes.new("ShaderNodeTexCoord")
    sep = wnodes.new("ShaderNodeSeparateXYZ")
    ramp = wnodes.new("ShaderNodeValToRGB")

    if night_mode:
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (*hex_col("#242a56"), 1.0)
        ramp.color_ramp.elements[1].position = 1.0
        ramp.color_ramp.elements[1].color = (*hex_col("#111532"), 1.0)
        bg_cam.inputs["Strength"].default_value = 1.0
    else:
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (*hex_col("#efeae0"), 1.0)
        e_mid = ramp.color_ramp.elements.new(0.45)
        e_mid.color = (*hex_col("#d5e7f5"), 1.0)
        ramp.color_ramp.elements[2].position = 1.0
        ramp.color_ramp.elements[2].color = (*hex_col("#88bbe8"), 1.0)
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

    if night_mode:
        bpy.ops.object.light_add(type="SUN", location=(-6.0, -8.0, 12.0))
        sun = bpy.context.object
        sun.name = "Moon_Light"
        sun.data.energy = 0.35
        sun.data.color = hex_col("#7694ff")
        sun.data.angle = math.radians(10.0)
        look_at(sun, (0.0, 0.0, 0.5))

        bpy.ops.object.light_add(type="POINT", location=(0.14, -1.25, 0.65))
        p1 = bpy.context.object
        p1.name = "Night_Qilou_Glow"
        p1.data.energy = 45.0
        p1.data.color = hex_col("#ff9236")
        p1.data.shadow_soft_size = 0.48

        bpy.ops.object.light_add(type="POINT", location=(-1.15, 0.15, 2.8))
        p2 = bpy.context.object
        p2.name = "Night_CBD_Glow"
        p2.data.energy = 50.0
        p2.data.color = hex_col("#3dd6ff")
        p2.data.shadow_soft_size = 0.80
    else:
        bpy.ops.object.light_add(type="SUN", location=(-9.5, -4.5, 13.5))
        sun = bpy.context.object
        sun.name = "Shenzhen_Sun"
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
    cam = bpy.context.object
    cam.name = "Hero_Isometric_Camera"
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 13.0
    look_at(cam, (-0.15, 0.18, 1.68))
    scene.camera = cam

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except (TypeError, ValueError):
        pass
    scene.view_settings.exposure = 0.04 if not night_mode else 0.25

    return cam


def configure_render(opts):
    scene = bpy.context.scene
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
        scene.cycles.samples = 128
        scene.render.resolution_x = 1600
        scene.render.resolution_y = 1600
    else:
        scene.cycles.samples = 64
        scene.render.resolution_x = 1200
        scene.render.resolution_y = 1200

    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.render.filepath = str(PROJECT_DIR / "city_block_preview.png")


def render_diagnostic_views(views_dir, hero_cam):
    views_dir.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene

    scene.camera = hero_cam
    scene.render.filepath = str(views_dir / "01_hero_iso.png")
    bpy.ops.render.render(write_still=True)

    def snap(fname, loc, target, ortho_scale=6.0):
        bpy.ops.object.camera_add(location=loc)
        c = bpy.context.object
        c.name = f"DiagCam_{fname}"
        c.data.type = "ORTHO"
        c.data.ortho_scale = ortho_scale
        look_at(c, target)
        scene.camera = c
        scene.render.filepath = str(views_dir / fname)
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(c, do_unlink=True)

    snap("02_closeup_landmarks.png",    (6.8, -8.2, 5.8), (-0.95, 0.45, 2.25), ortho_scale=6.4)
    snap("03_closeup_street.png",       (6.8, -8.2, 4.4), ( 0.05, -1.65, 0.55), ortho_scale=6.2)
    snap("04_closeup_bamboo_metro.png", (7.8, -5.8, 5.6), ( 1.15,  2.15, 1.95), ortho_scale=6.2)
    snap("05_back_orbit.png",           (-13.5, 13.5, 11.2), (0.0, 0.2, 1.6), ortho_scale=12.8)

    scene.camera = hero_cam


# ---------------------------------------------------------------------------
# Main Build & Export Pipeline
# ---------------------------------------------------------------------------
def build_scene():
    opts = parse_args()
    clear_scene()

    textures = generate_textures()
    M = create_materials(textures, night_mode=opts["night_preview"])

    root = make_empty("Diorama_Root")

    build_base_and_roads(root, M)
    build_ping_an_tower(root, M)
    build_spring_bamboo_tower(root, M)
    build_lingnan_qilou(root, M)
    build_shenzhen_metro(root, M)
    build_metro_totem_and_wing_pavilion(root, M)
    build_street_furniture(root, M)

    # Animated Shenzhen Vehicles
    vehicles_g = make_empty("Vehicles", parent=root)
    build_sz_car("Anim_Car_Taxi",   (-1.75, -2.32, -0.04), 0.0,   M, vehicles_g, style="taxi")
    build_sz_car("Anim_Car_KeiVan", (-3.15, -1.62, -0.04), 180.0, M, vehicles_g, style="ev")

    # Animated Pedestrians
    peds_g = make_empty("Pedestrians", parent=root)
    show_u = opts["night_preview"]
    build_pedestrian("Anim_Pedestrian_0", (-3.45, -3.55, 0.0), 15.0,  M["coat_blue"],   M["umb_red"],    M, peds_g, show_umbrella=show_u)
    build_pedestrian("Anim_Pedestrian_1", (-2.38, -3.30, 0.0), -10.0, M["coat_coral"],  M["umb_yellow"], M, peds_g, show_umbrella=show_u)
    build_pedestrian("Anim_Pedestrian_2", ( 0.45, -1.14, 0.0), 160.0, M["coat_violet"], M["umb_pink"],   M, peds_g, show_umbrella=show_u)
    build_pedestrian("Anim_Pedestrian_3", ( 1.12, -0.96, 0.0), -70.0, M["coat_white"],  M["umb_cyan"],   M, peds_g, show_umbrella=show_u)
    build_pedestrian("Anim_Pedestrian_4", ( 3.14, -0.65, 0.0), 85.0,  M["coat_mint"],   M["umb_yellow"], M, peds_g, show_umbrella=show_u)

    # Two Plump, Sculpted Coastal Cumulus Clouds (Zero peanut clouds, 360° clearance from all spires & palms!)
    clouds_g = make_empty("Clouds", parent=root)
    build_cloud("Anim_Cloud_1", (-3.92,  1.65, 5.45), 0.92, M, clouds_g, variant="small")
    build_cloud("Anim_Cloud_2", ( 1.42,  2.40, 4.48), 1.12, M, clouds_g, variant="big")

    hero_cam = setup_studio_and_camera(night_mode=opts["night_preview"])
    configure_render(opts)

    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    bpy.ops.wm.save_as_mainfile(filepath=str(PROJECT_DIR / "city_block_model.blend"))

    bpy.ops.object.select_all(action="DESELECT")
    excluded = {"Studio_Floor"}
    for obj in bpy.context.scene.objects:
        if obj.name in excluded:
            continue
        if obj.type in ("MESH", "EMPTY", "CURVE"):
            obj.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(
        filepath=str(PROJECT_DIR / "city_block_model.glb"),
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
            render_diagnostic_views(opts["views_dir"], hero_cam)
        else:
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    build_scene()
