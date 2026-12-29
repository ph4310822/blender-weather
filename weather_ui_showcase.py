"""Procedural Blender scene for the three-card weather UI showcase.

Run from the project directory with Blender 3.6+ or 4.x.

Example:
    blender -b --python weather_ui_showcase.py

The three cropped MP4 files in assets/ are used as animated screen textures.
Set USE_MOVIE_TEXTURES to False to render a still preview using the PNG files.
"""

from pathlib import Path
import math

import bpy
from mathutils import Vector


USE_MOVIE_TEXTURES = True
PROJECT_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
ASSET_DIR = PROJECT_DIR / "assets"


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for datablock in list(datablocks):
            datablocks.remove(datablock)


def set_input(node, names, value):
    for name in names:
        socket = node.inputs.get(name)
        if socket is not None:
            socket.default_value = value
            return socket
    return None


def make_principled_material(name, color, roughness=0.45, metallic=0.0):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    set_input(bsdf, ("Base Color",), (*color, 1.0))
    set_input(bsdf, ("Roughness",), roughness)
    set_input(bsdf, ("Metallic",), metallic)
    return material


def make_screen_material(name, media_path):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    nodes.clear()

    output = nodes.new("ShaderNodeOutputMaterial")
    shader = nodes.new("ShaderNodeBsdfPrincipled")
    texture = nodes.new("ShaderNodeTexImage")
    image = bpy.data.images.load(str(media_path), check_existing=True)
    texture.image = image
    texture.interpolation = "Linear"

    if image.source == "MOVIE":
        texture.image_user.use_auto_refresh = True
        texture.image_user.frame_start = 1
        if hasattr(image, "frame_duration"):
            texture.image_user.frame_duration = image.frame_duration
        if hasattr(texture.image_user, "use_cyclic"):
            texture.image_user.use_cyclic = True

    links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    emission_socket = shader.inputs.get("Emission Color") or shader.inputs.get("Emission")
    if emission_socket is not None:
        links.new(texture.outputs["Color"], emission_socket)
    set_input(shader, ("Roughness",), 0.28)
    set_input(shader, ("Emission Strength",), 0.12)
    links.new(shader.outputs["BSDF"], output.inputs["Surface"])
    return material


def bevelled_cube(name, location, dimensions, material, bevel=0.15, segments=6):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    modifier = obj.modifiers.new("Rounded corners", "BEVEL")
    modifier.width = bevel
    modifier.segments = segments
    modifier.limit_method = "ANGLE"
    obj.data.materials.append(material)
    return obj


def screen_plane(name, location, width, height, material):
    bpy.ops.mesh.primitive_plane_add(
        size=2,
        location=location,
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = (width / 2.0, height / 2.0, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    return obj


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def animate_float(parent, start_z, yaw_degrees, phase):
    parent.location.z = start_z
    parent.rotation_euler[2] = math.radians(yaw_degrees)
    parent.keyframe_insert(data_path="location", frame=1)
    parent.keyframe_insert(data_path="rotation_euler", frame=1)

    parent.location.z = start_z + 0.18
    parent.rotation_euler[2] = math.radians(yaw_degrees + 0.7)
    parent.keyframe_insert(data_path="location", frame=45 + phase)
    parent.keyframe_insert(data_path="rotation_euler", frame=45 + phase)

    parent.location.z = start_z - 0.12
    parent.rotation_euler[2] = math.radians(yaw_degrees - 0.45)
    parent.keyframe_insert(data_path="location", frame=90 + phase)
    parent.keyframe_insert(data_path="rotation_euler", frame=90 + phase)

    parent.location.z = start_z
    parent.rotation_euler[2] = math.radians(yaw_degrees)
    parent.keyframe_insert(data_path="location", frame=180)
    parent.keyframe_insert(data_path="rotation_euler", frame=180)

    # Blender 5.x changed the Action API and no longer exposes `fcurves`
    # directly on the action. Keyframe insertion already uses smooth Bezier
    # interpolation by default, so no compatibility-specific traversal is
    # needed here.


def build_phone_card(index, x, yaw, media_path, float_phase):
    parent = bpy.data.objects.new(f"Weather Card {index:02d}", None)
    bpy.context.collection.objects.link(parent)
    parent.location = (x, 0.0, 0.0)

    shell_material = make_principled_material(
        f"Phone shell {index:02d}",
        (0.90, 0.92, 0.94),
        roughness=0.24,
    )
    screen_material = make_screen_material(f"Screen texture {index:02d}", media_path)

    shell = bevelled_cube(
        f"Phone body {index:02d}",
        (0.0, 0.0, 0.0),
        (4.54, 0.34, 9.28),
        shell_material,
        bevel=0.40,
        segments=10,
    )
    shell.parent = parent

    screen = screen_plane(
        f"Animated screen {index:02d}",
        (0.0, -0.205, 0.0),
        4.37,
        9.15,
        screen_material,
    )
    screen.parent = parent

    # A thin glossy lip catches the light around the outside of the display.
    lip_material = make_principled_material(
        f"Display lip {index:02d}",
        (0.98, 0.98, 1.0),
        roughness=0.16,
        metallic=0.05,
    )
    lip = bevelled_cube(
        f"Display lip {index:02d}",
        (0.0, -0.18, 0.0),
        (4.43, 0.04, 9.20),
        lip_material,
        bevel=0.38,
        segments=10,
    )
    lip.parent = parent

    # Put the actual display back on top of the lip.
    screen.location.y = -0.245
    animate_float(parent, 0.0, yaw, float_phase)
    return parent


def setup_world_and_lights():
    world = bpy.data.worlds.new("Warm studio world") if not bpy.data.worlds else bpy.data.worlds[0]
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.92, 0.93, 0.98, 1.0)
    bg.inputs["Strength"].default_value = 0.55

    floor_material = make_principled_material("Warm matte floor", (0.91, 0.91, 0.95), 0.62)
    bpy.ops.mesh.primitive_plane_add(size=45, location=(0.0, 0.8, -5.05))
    floor = bpy.context.object
    floor.name = "Studio floor"
    floor.data.materials.append(floor_material)

    wall_material = make_principled_material("Soft lavender backdrop", (0.88, 0.89, 0.95), 0.75)
    bpy.ops.mesh.primitive_plane_add(
        size=2,
        location=(0.0, 3.2, 7.0),
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    wall = bpy.context.object
    wall.name = "Studio backdrop"
    wall.scale = (22.5, 15.0, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    wall.data.materials.append(wall_material)

    bpy.ops.object.light_add(type="AREA", location=(-5.0, -8.0, 9.0))
    key = bpy.context.object
    key.name = "Large softbox"
    key.data.energy = 900.0
    key.data.shape = "DISK"
    key.data.size = 7.0
    look_at(key, (0.0, 0.0, 0.0))

    bpy.ops.object.light_add(type="AREA", location=(8.0, -4.0, 1.5))
    fill = bpy.context.object
    fill.name = "Cool fill"
    fill.data.energy = 420.0
    fill.data.size = 6.0
    look_at(fill, (0.0, 0.0, 0.0))

    bpy.ops.object.light_add(type="AREA", location=(0.0, 4.0, 6.0))
    rim = bpy.context.object
    rim.name = "Top rim"
    rim.data.energy = 520.0
    rim.data.size = 4.0
    look_at(rim, (0.0, 0.0, 1.0))


def setup_camera():
    bpy.ops.object.camera_add(location=(0.0, -26.0, 0.35))
    camera = bpy.context.object
    camera.name = "Showcase camera"
    camera.data.lens = 55.0
    camera.data.sensor_width = 36.0
    look_at(camera, (0.0, 0.0, 0.35))
    bpy.context.scene.camera = camera


def configure_render():
    scene = bpy.context.scene
    # The execution environment may not expose a Metal device in background
    # mode. Cycles CPU keeps the same materials and shadows without requiring
    # GPU initialization.
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    if hasattr(scene.cycles, "use_denoising"):
        scene.cycles.use_denoising = True
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1440
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.render.filepath = str(PROJECT_DIR / "preview.png")
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 180
    scene.render.image_settings.color_mode = "RGBA"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except (TypeError, ValueError):
        pass


def main():
    clear_scene()
    configure_render()
    setup_world_and_lights()
    setup_camera()

    suffix = ".mp4" if USE_MOVIE_TEXTURES else ".png"
    for index, (x, yaw, phase, stem) in enumerate(
        [(-5.25, 7.0, 0, "weather_left"), (0.0, 0.0, 8, "weather_center"), (5.25, -7.0, 16, "weather_right")],
        start=1,
    ):
        media_path = ASSET_DIR / f"{stem}{suffix}"
        if not media_path.exists():
            raise FileNotFoundError(f"Missing asset: {media_path}")
        build_phone_card(index, x, yaw, media_path, phase)

    scene = bpy.context.scene
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(PROJECT_DIR / "weather_ui_showcase.blend"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
