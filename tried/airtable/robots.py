"""Draw the 24 robots of the shop, each with its own fault. Blender runs this, on a test machine:

    blender --background --python robots.py -- robot.glb folder [name …]

The robot is the one from openclone.sh/maya. It comes in 47 parts, so an arm can come off and a head can face the wrong way.
"""

import math
import pathlib
import sys

import bpy
from mathutils import Matrix, Vector

PAINT = {  # red, green and blue as a screen shows them, and the wall behind
    "Bolt": ("3fae86", "f3e3c8"), "Null": ("e9e7e0", "b9cbd8"), "Nan": ("c9a3cf", "f2e6ec"), "True": ("2f6fb3", "f1dcc0"), "Rusty": ("7d8f6b", "d9d2c5"),
    "Pepper": ("b3352b", "f4dfd3"), "Mabel": ("e8b23a", "cfe3e6"), "Otto": ("7b8450", "efe4cf"), "Biscuit": ("dcb98a", "cddfd6"), "Duke": ("2b3f63", "e9dcc9"),
    "Fig": ("6a4580", "f0e2b8"), "Gus": ("a5a9ad", "e7d3c6"), "Hazel": ("8a5a3b", "dfe7d2"), "Ivo": ("1f8a8a", "f5dcc9"), "Juno": ("e07b35", "cfe0ec"),
    "Kit": ("c93a4b", "dfe9e2"), "Lottie": ("e99ab0", "d5e6df"), "Moss": ("3f6b3d", "efe3cc"), "Nib": ("86b9dd", "f4e4d4"), "Olive": ("9a9b3c", "ecdfe6"),
    "Pip": ("f1d24a", "d8dff0"), "Queenie": ("d9a520", "e6dbe9"), "Tock": ("b06a3c", "d3e3e0"), "Echo": ("4d5b78", "f2e2c6")}


def light(text):
    """A colour from a screen, as the light that Blender counts with."""
    return [((int(text[at:at + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for at in (0, 2, 4)] + [1]


class Robot:
    """The parts of one robot, in metres, with z up. It looks towards -y."""

    def __init__(self, file):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=file)
        self.parts = {part.name: part for part in bpy.data.objects if part.type == "MESH"}
        if len(self.parts) != 47:
            raise SystemExit(f"The robot has {len(self.parts)} parts, not 47.")
        for part in self.parts.values():
            part.parent, part.matrix_world = None, part.matrix_world.copy()

    def some(self, *starts):
        return [part for name, part in self.parts.items() if name.startswith(starts)]

    def head(self):
        return self.some("head")

    def arm(self, side):
        return self.some(f"arm.{side}", f"hand.{side}", f"hand-cuff.{side}")

    def leg(self, side):
        return self.some(f"leg.{side}", f"foot.{side}", f"foot-cuff.{side}")

    def all(self):
        return list(self.parts.values())

    def hide(self, parts):
        for part in parts:
            part.hide_render = True

    def turn(self, parts, degrees, axis, at):
        """Turn parts around a point. Positive is against the clock when the axis points at you."""
        place = Matrix.Translation(Vector(at))
        self.change(parts, place @ Matrix.Rotation(math.radians(degrees), 4, axis) @ place.inverted())

    def move(self, parts, *by):
        self.change(parts, Matrix.Translation(Vector(by)))

    def scale(self, parts, by, at, axis=None):
        place = Matrix.Translation(Vector(at))
        grow = Matrix.Scale(by, 4) if axis is None else Matrix.Scale(by, 4, Vector(axis))
        self.change(parts, place @ grow @ place.inverted())

    def change(self, parts, by):
        for part in parts:
            part.matrix_world = by @ part.matrix_world

    def box(self, parts):
        """The smallest and the largest corner of the parts that can be seen."""
        bpy.context.view_layer.update()
        points = [part.matrix_world @ Vector(corner) for part in parts if not part.hide_render for corner in part.bound_box]
        return [min(point[axis] for point in points) for axis in range(3)], [max(point[axis] for point in points) for axis in range(3)]

    def down(self, parts):
        """Let them fall until they lie on the floor."""
        bpy.context.view_layer.update()
        self.move(parts, 0, 0, -min((part.matrix_world @ point.co).z for part in parts for point in part.data.vertices))

    def paint(self, parts, colour, rough=0.35, metal=0.0, glow=0.0):
        new = bpy.data.materials.new("own")
        new.use_nodes = True
        shader = new.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = light(colour)
        shader.inputs["Roughness"].default_value, shader.inputs["Metallic"].default_value = rough, metal
        shader.inputs["Emission Color"].default_value, shader.inputs["Emission Strength"].default_value = light(colour), glow
        for part in parts:
            part.data = part.data.copy()
            for slot in part.material_slots:
                slot.material = new
        return new

    def rust(self, parts):
        """Patches of rust that eat the paint."""
        new = self.paint(parts, "7d8f6b", rough=0.8)
        nodes, links = new.node_tree.nodes, new.node_tree.links
        where, noise, ramp, grain = (nodes.new(kind) for kind in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeBump"))
        noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 5, 12
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.44, light("6e3212")
        ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.56, light("7d8f6b")
        ramp.color_ramp.elements.new(0.5).color = light("a9571f")
        grain.inputs["Strength"].default_value = 0.35
        links.new(where.outputs["Object"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        links.new(noise.outputs["Fac"], grain.inputs["Height"])
        links.new(ramp.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
        links.new(grain.outputs["Normal"], nodes["Principled BSDF"].inputs["Normal"])

    def hole(self, at, radius):
        """A dark round hole in the front, where something is missing."""
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=radius, depth=0.012, location=at, rotation=(math.pi / 2, 0, 0))
        hole = bpy.context.object
        hole.data.materials.append(bpy.data.materials.new("hole"))
        self.paint([hole], "0b0b0b", rough=0.9)
        self.parts[f"body-hole{len(self.parts)}"] = hole


EYES = ((-0.125, "-.125"), (0.125, ".125"))  # the one on the left of the picture comes first
NECK, SHOULDER, FLOOR = (0, 0, 1.44), (0.45, 0, 1.24), (0, 0, 0)


def fault(name, robot):
    """What is wrong with it, as plan.py says. Returns how high the picture has to reach."""
    r = robot
    if name == "Bolt":
        r.turn(r.arm("L"), 90, "Y", (0.47, 0, 0.98))
        r.move(r.arm("L"), 0.38, -0.2, 0)
        r.down(r.arm("L"))
    elif name == "Null":
        r.hide(r.some("head-pupil"))
        r.paint(r.some("head-eye-.125", "head-eye.125"), "0b0b0b", rough=0.15)
    elif name == "Nan":
        r.turn(r.head(), 158, "Z", NECK)
    elif name == "True":
        r.turn(r.some("head-aerial", "head-ball"), 62, "Y", (0, 0, 1.95))
    elif name == "Rusty":
        clean = ("head-eye-.125", "head-eye.125", "head-pupil", "head-mouth", "head-ball", "body-gauge-face", "body-gauge-hand", "body-gauge-hub", "body-lamp", "body-knob")
        r.rust([part for part in r.some("body", "head") if not part.name.startswith(clean)])
    elif name == "Pepper":
        r.hide(r.some("head-pupil.125"))
        r.paint(r.some("head-eye.125"), "0b0b0b", rough=0.9)
    elif name == "Mabel":
        r.turn(r.some("body-gauge-hand"), 75, "Y", (-0.13, 0, 1.18))
        for x, y, z, size in ((0.05, 0, 2.1, 0.09), (-0.12, 0.05, 2.17, 0.11), (0.16, 0.03, 2.2, 0.1), (0.02, -0.02, 2.28, 0.12), (-0.2, 0, 2.3, 0.07), (0.25, 0, 2.33, 0.06)):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=size, location=(x, y, z))
            bpy.ops.object.shade_smooth()
            steam = bpy.context.object
            steam.data.materials.append(bpy.data.materials.new("steam"))
            r.paint([steam], "ffffff", rough=1)
            r.parts[f"steam{z}{x}"] = steam
        r.hide(r.some("head-aerial", "head-ball"))
        return 2.5
    elif name == "Otto":
        r.turn(r.all(), -90, "X", FLOOR)
        r.turn(r.all(), 74, "Z", FLOOR)
        r.down(r.all())
    elif name == "Biscuit":
        r.turn(r.head(), -24, "Y", NECK)
        r.turn(r.head(), -16, "Z", NECK)
        r.move(r.head(), 0.86, -0.3, 0)
        r.down(r.head())
    elif name == "Duke":
        r.hide(r.leg("L"))
        r.turn(r.all(), 5, "Y", FLOOR)
    elif name == "Fig":
        r.move(r.some("head-pupil-.125"), 0.045, 0, -0.012)
        r.move(r.some("head-pupil.125"), -0.045, 0, -0.012)
    elif name == "Gus":
        r.paint([part for part in r.some("body", "head") if part.name in ("body", "head")], "b4b7ba", rough=0.42, metal=1)
    elif name == "Hazel":
        r.hide(r.some("head-tooth"))
    elif name == "Ivo":
        r.turn(r.arm("L"), 162, "Y", SHOULDER)
        r.turn(r.arm("R"), -162, "Y", (-0.45, 0, 1.24))
    elif name == "Juno":
        r.hide(r.some("head-ear.L", "head-ear-pin.L"))
    elif name == "Kit":
        r.hide(r.some("key"))
        r.hole((0, 0.236, 1.05), 0.045)
        r.turn(r.all(), 180, "Z", FLOOR)
    elif name == "Lottie":
        r.scale(r.some("neck"), 5.2, (0, 0, 1.36), (0, 0, 1))
        r.move(r.head(), 0, 0, 0.48)
        r.turn(r.head(), 7, "Y", (0, 0, 1.9))
        return 2.8
    elif name == "Moss":
        r.scale(r.some("leg"), 0.14, (0, 0, 0.17), (0, 0, 1))
        r.move([part for part in r.all() if not part.name.startswith(("leg", "foot"))], 0, 0, -0.4)
        for side in "LR":
            r.turn(r.arm(side), 20 if side == "R" else -20, "Y", (0.45 if side == "L" else -0.45, 0, 0.84))
    elif name == "Nib":
        r.paint(r.some("head-eye-.125", "head-eye.125"), "ff3b1f", glow=1.2)
        r.move(r.some("head-pupil"), 0.045, 0, -0.03)
    elif name == "Olive":
        r.turn(r.all(), 11, "Y", (0.3, 0, 0))
    elif name == "Pip":
        r.scale(r.all(), 0.5, FLOOR)
    elif name == "Queenie":
        r.paint([part for part in r.some("body", "head") if part.name in ("body", "head")], "c8962a", rough=0.5, metal=1)
    elif name == "Tock":
        r.hide(r.some("body-gauge"))
        r.hole((-0.13, -0.232, 1.18), 0.1)
    elif name == "Echo":
        r.turn(r.head(), 32, "X", NECK)
        r.turn(r.head(), 20, "Y", NECK)
        r.move(r.head(), 0.04, -0.1, -0.04)
    else:
        raise SystemExit(f"plan.py has no {name}.")
    return 2.3


def room(wall, high, low, top):
    """A wall that runs into the floor, three soft lights, and a camera a little to the left, as in the first picture of this robot.
    The robot fills the same space in the middle, wherever it lies. "low" and "top" are the corners of its box."""
    bpy.ops.mesh.primitive_plane_add(size=1)
    floor = bpy.context.object
    floor.data.clear_geometry()
    bend = [(-8.0, 0.0)] + [(2.2 + 1.5 * math.sin(a * math.pi / 32), 1.5 - 1.5 * math.cos(a * math.pi / 32)) for a in range(17)] + [(3.7, 9.0)]
    points = [(x, y, z) for y, z in bend for x in (-14, 14)]
    floor.data.from_pydata(points, [], [(at, at + 1, at + 3, at + 2) for at in range(0, len(points) - 2, 2)])
    for face in floor.data.polygons:
        face.use_smooth = True
    paint = bpy.data.materials.new("wall")
    paint.use_nodes = True
    paint.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = light(wall)
    paint.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    floor.data.materials.append(paint)
    for place, size, power in (((-3, -3.5, 4.2), 3, 260), ((3.6, -2.5, 2.2), 2.4, 70), ((1.5, 2, 3.8), 1.6, 110)):
        lamp = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "AREA"))
        lamp.data.size, lamp.data.energy, lamp.location = size, power, place
        lamp.rotation_euler = (Vector((0, 0, 1.1)) - Vector(place)).to_track_quat("-Z", "Y").to_euler()
        bpy.context.collection.objects.link(lamp)
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    bpy.context.scene.world = world
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    camera.data.lens, camera.data.sensor_width = 70, 36
    away, middle = high * 1.16 * 4 / 3 * 70 / 36, high / 2 - 0.02
    aim = Vector(((low[0] + top[0]) / 2, (low[1] + top[1]) / 2, middle))
    camera.location = aim + Vector((math.sin(math.radians(24)) * away, -math.cos(math.radians(24)) * away, 0.35))
    camera.rotation_euler = (aim - camera.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(camera)
    bpy.context.scene.camera = camera


def draw(file, folder, names):
    for name in names or PAINT:
        robot = Robot(file)
        paint, wall = PAINT[name]
        bpy.data.materials["mint"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = light(paint)
        high = fault(name, robot)
        room(wall, high, *robot.box(robot.all()))
        scene = bpy.context.scene
        scene.render.engine, scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.seed = "CYCLES", 96, True, 1
        scene.render.resolution_x, scene.render.resolution_y = 960, 720
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look, scene.view_settings.exposure = "AgX - Medium High Contrast", 0.55
        scene.render.image_settings.file_format, scene.render.image_settings.quality = "JPEG", 88
        scene.render.filepath = str(pathlib.Path(folder) / f"{name.lower()}.jpg")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    own = sys.argv[sys.argv.index("--") + 1:]
    draw(own[0], own[1], own[2:])
