"""Builds the workshop, the can and the robot in Blender, lets them act, and draws the pictures.

    blender -b --factory-startup -P scene.py -- WORK FIRST-LAST[,FIRST-LAST...] [samples=96] [size=100] [to=frames] [save=scene.blend]

WORK has the downloads of after-effects.toml in material/, our robot in model/robot.glb and the label in label/label.png."""

import math
import pathlib
import sys
import time

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector, noise

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import plan  # noqa: E402
from plan import CAN, CM, DROP, SHOULDER, soft  # noqa: E402

MM = CM / 10
WALL = 5.2                      # how far the wall is behind the robot
COLD, WARM = (0.25, 0.47, 1.0), (1.0, 0.56, 0.24)
OIL = (0.95, 0.42, 0.03)
TOP = Vector(SHOULDER) + Vector((-0.030, 0, 0.0849))  # where the drop lands: on the ball of the shoulder, a little to the outside
BALL = (TOP - Vector(SHOULDER)).length


# ---- small helpers

def make(name, vertices, faces, material=None, smooth=True):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    if smooth:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(thing)
    if material:
        mesh.materials.append(material)
    return thing


def empty(name, at, parent=None):
    thing = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(thing)
    thing.location = at
    if parent:
        hang(thing, parent)
    return thing


def hang(thing, parent):
    """Make a thing follow another one from where it is now."""
    bpy.context.view_layer.update()
    thing.parent, thing.matrix_parent_inverse = parent, parent.matrix_world.inverted()


def turned(name, profile, material, around=96, closed=True):
    """A body like one from a potter's wheel: `profile` is a list of (radius, height). With `closed`, its last point joins the first one,
    and a radius of nothing is one point."""
    vertices, rings = [], []
    for radius, height in profile:
        if radius == 0:
            rings.append([len(vertices)] * around)
            vertices.append((0, 0, height))
        else:
            rings.append(list(range(len(vertices), len(vertices) + around)))
            vertices += [(radius * math.cos(2 * math.pi * n / around), radius * math.sin(2 * math.pi * n / around), height) for n in range(around)]
    pairs = list(zip(rings, rings[1:] + rings[:1])) if closed else list(zip(rings, rings[1:]))
    faces = []
    for low, high in pairs:
        for n in range(around):
            corners = [low[n], low[(n + 1) % around], high[(n + 1) % around], high[n]]
            corners = [corner for at, corner in enumerate(corners) if corner not in corners[:at]]
            if len(corners) > 2:
                faces.append(corners)
    return make(name, vertices, faces, material)


def look(camera, at, to, roll=0):
    camera.location = at
    camera.rotation_mode = "QUATERNION"
    camera.rotation_quaternion = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), roll)


class Nodes:
    """Writes a material as a few lines instead of a hundred."""

    def __init__(self, name):
        self.material = bpy.data.materials.new(name)
        self.material.use_nodes = True
        self.tree = self.material.node_tree
        self.shader = self.tree.nodes["Principled BSDF"]

    def add(self, kind, socket=0, **inputs):
        settings = {key[1:]: inputs.pop(key) for key in list(inputs) if key[0] == "_"}
        node = self.tree.nodes.new(f"ShaderNode{kind}")
        for key, value in settings.items():
            setattr(node, key, value)
        for key, value in inputs.items():
            self.join(node.inputs[int(key[1:]) if key[1:].isdigit() else key.replace("_", " ")], value)
        return node.outputs[socket]

    def join(self, into, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, into)
        else:
            into.default_value = (*value, 1) if isinstance(value, tuple) and len(value) == 3 and into.type == "RGBA" else value

    def math(self, how, *values, clamp=False):
        return self.add("Math", _operation=how, _use_clamp=clamp, **{f"i{n}": value for n, value in enumerate(values)})

    def step(self, value, low, high):
        return self.add("MapRange", _interpolation_type="SMOOTHSTEP", Value=value, From_Min=low, From_Max=high)

    def mix(self, part, one, two):
        node = self.tree.nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        for into, value in ((node.inputs[0], part), (node.inputs[6], one), (node.inputs[7], two)):
            self.join(into, value)
        return node.outputs[2]

    def blend(self, part, one, two):
        node = self.tree.nodes.new("ShaderNodeMix")
        for into, value in ((node.inputs[0], part), (node.inputs[2], one), (node.inputs[3], two)):
            self.join(into, value)
        return node.outputs[0]

    def picture(self, file, where, data=False, box=True):
        image = bpy.data.images.load(str(file), check_existing=True)
        if data:
            image.colorspace_settings.name = "Non-Color"
        extra = {"_projection": "BOX", "_projection_blend": 0.3} if box else {}
        return self.add("TexImage", _image=image, Vector=where, **extra)

    def end(self, **inputs):
        for key, value in inputs.items():
            self.join(self.shader.inputs[key.replace("_", " ")], value)
        return self.material


# ---- what things are made of

class Workshop:
    def __init__(self, work):
        self.work = work
        self.textures = work / "material/textures"
        self.rusty = bpy.data.node_groups.new("rusty", "ShaderNodeTree")  # one switch for all rust and all oil on the robot
        self.rusty.interface.new_socket("rust", in_out="OUTPUT", socket_type="NodeSocketFloat")
        self.rusty.interface.new_socket("oil", in_out="OUTPUT", socket_type="NodeSocketFloat")
        self.rusty.interface.new_socket("fresh", in_out="OUTPUT", socket_type="NodeSocketFloat")
        out = self.rusty.nodes.new("NodeGroupOutput")
        for name in ("rust", "oil", "fresh"):
            value = self.rusty.nodes.new("ShaderNodeValue")
            value.name = name
            self.rusty.links.new(value.outputs[0], out.inputs[name])

    def paint(self, name, colour, metal=0.0, rough=0.4, coat=0.0, worn=0.0, rusts=1.0):
        """Tin that was painted or not, gets rusty, and has oil spread over it from the top of the shoulder."""
        n = Nodes(name)
        where = n.add("TexCoord", 3)
        switch = n.tree.nodes.new("ShaderNodeGroup")
        switch.node_tree = self.rusty
        rust, oil, fresh = switch.outputs
        far = n.add("VectorMath", 1, _operation="DISTANCE", i0=where, i1=tuple(SHOULDER))
        land = n.add("VectorMath", 1, _operation="DISTANCE", i0=where, i1=tuple(TOP))
        big = n.add("TexNoise", Vector=where, Scale=5.5, Detail=6.0, Roughness=0.62)
        fine = n.add("TexNoise", Vector=where, Scale=34.0, Detail=5.0, Roughness=0.6)
        # oil: everything nearer to the landing place than `oil`, with an uneven edge
        edge = n.math("ADD", land, n.math("MULTIPLY", n.math("SUBTRACT", n.add("TexNoise", Vector=where, Scale=26.0, Detail=2.0), 0.5), 0.07))
        wet = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.step(n.math("SUBTRACT", edge, oil), -0.012, 0.004)), n.math("GREATER_THAN", oil, 0.0005))
        # rust: most of it around the shoulder
        near = n.math("SUBTRACT", 1.0, n.step(far, 0.05, 0.42))
        more = n.math("ADD", n.math("MULTIPLY", near, 0.36), n.math("ADD", n.math("MULTIPLY", big, 0.8), n.math("MULTIPLY", fine, 0.3)))
        spots = n.math("MULTIPLY", n.step(n.math("ADD", more, n.math("MULTIPLY", rust, 0.24)), 0.80, 0.90), n.math("MINIMUM", n.math("MULTIPLY", rust, 3.0), rusts), clamp=True)
        spots = n.math("MULTIPLY", spots, n.math("SUBTRACT", 1.0, wet))
        # its colour: a picture of real rust, and flakes of three browns over it, because the picture is too coarse for a close look
        scaled = n.add("Mapping", Vector=where, Scale=(5.3, 5.3, 5.3), Rotation=(0.5, 0.35, 0.8))
        real = n.add("HueSaturation", Color=n.picture(self.textures / "rusty_metal_03_diff_1k.jpg", scaled), Hue=0.485, Saturation=0.95, Value=1.05)
        grit = n.add("TexNoise", Vector=where, Scale=120.0, Detail=4.0, Roughness=0.7)
        flakes = n.add("TexNoise", Vector=where, Scale=17.0, Detail=7.0, Roughness=0.72, Distortion=0.4)
        brown = n.mix(n.step(flakes, 0.40, 0.58), (0.075, 0.022, 0.010), (0.27, 0.085, 0.022))
        brown = n.mix(n.math("MULTIPLY", n.step(grit, 0.50, 0.68), 0.75), brown, (0.40, 0.155, 0.045))
        rust_colour = n.mix(0.70, real, brown)
        # paint that came off at the edges, and dirt
        geometry = n.add("NewGeometry", 7)
        off = n.math("MULTIPLY", n.step(n.math("ADD", geometry, n.math("MULTIPLY", n.math("SUBTRACT", fine, 0.5), 0.16)), 0.545, 0.60), worn)
        dirt = n.math("MULTIPLY", n.step(big, 0.45, 0.75), 0.22)
        base = n.mix(dirt, n.mix(off, colour, (0.42, 0.42, 0.40)), (0.10, 0.075, 0.05))
        new = n.math("MULTIPLY", wet, fresh)
        rim = n.math("MULTIPLY", new, n.step(n.math("SUBTRACT", edge, oil), -0.045, -0.004))  # the oil is thicker where it ends
        base = n.mix(n.math("MULTIPLY", new, 0.6), base, n.add("HueSaturation", Color=base, Saturation=1.25, Value=0.62))
        base = n.mix(n.math("MULTIPLY", rim, 0.55), base, (0.42, 0.17, 0.01))
        rough_now = n.blend(spots, n.blend(off, n.math("ADD", rough, n.math("MULTIPLY", n.math("SUBTRACT", fine, 0.5), 0.22)), 0.36), 0.88)
        height = n.math("ADD", n.math("MULTIPLY", spots, n.math("ADD", n.math("MULTIPLY", grit, 0.55), n.math("ADD", 0.3, fine))), n.math("MULTIPLY", new, 0.5))
        bump = n.add("Bump", Strength=0.45, Distance=0.012, Height=height)
        return n.end(Base_Color=n.mix(spots, base, rust_colour), Metallic=n.blend(spots, n.blend(off, metal, 1.0), 0.0), Roughness=n.blend(new, rough_now, 0.12),
                     Normal=bump, Coat_Weight=n.blend(new, n.math("MULTIPLY", n.math("SUBTRACT", 1.0, spots), coat), 1.0), Coat_Roughness=n.blend(new, 0.16, 0.03))

    def glow(self):
        """Eyes and lamps: milky glass with a light in it, `eyes` strong."""
        n = Nodes("eyes")
        self.eyes = n.tree.nodes.new("ShaderNodeValue")
        facing = n.add("LayerWeight", 1, Blend=0.35)
        shine = n.math("MULTIPLY", self.eyes.outputs[0], n.blend(facing, 1.0, 0.45))
        return n.end(Base_Color=(0.75, 0.70, 0.55), Roughness=0.2, Coat_Weight=1.0, Emission_Color=(1.0, 0.56, 0.16), Emission_Strength=shine)

    def surface(self, name, start, scale, dark=1.0, bump=1.0, size="1k", turn=0.0, window=False):
        """Wood or bricks, from three pictures."""
        n = Nodes(name)
        where = n.add("Mapping", Vector=n.add("TexCoord", 3), Scale=(scale,) * 3, Rotation=(0, 0, turn))
        picture = lambda what, data=True: n.picture(self.textures / f"{start}_{what}_{size}.jpg", where, data)  # noqa: E731
        colour = n.add("HueSaturation", Color=picture("diff", False), Value=dark)
        normal = n.add("NormalMap", Color=picture("nor_gl"), Strength=bump)
        if not window:
            return n.end(Base_Color=colour, Roughness=n.math("MULTIPLY", picture("rough"), 0.85), Normal=normal)
        # the moon shines through a second window on this wall: six panes, slanting
        self.moonlit = n.tree.nodes.new("ShaderNodeValue")
        parts = n.tree.nodes.new("ShaderNodeSeparateXYZ")
        n.join(parts.inputs[0], n.add("TexCoord", 3))
        up = n.math("SUBTRACT", parts.outputs[2], n.math("MULTIPLY", parts.outputs[0], -0.30))
        light = 1.0
        for value, begin, wide, many in ((parts.outputs[0], -3.75, 1.02, 3), (up, 0.62, 1.30, 2)):
            at = n.math("DIVIDE", n.math("SUBTRACT", value, begin), wide)
            inside = n.math("MULTIPLY", n.step(at, 0.0, 0.05), n.math("SUBTRACT", 1.0, n.step(at, many - 0.05, many)))
            bar = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", at), 0.5))
            light = n.math("MULTIPLY", light, n.math("MULTIPLY", inside, n.math("SUBTRACT", 1.0, n.step(bar, 0.41, 0.46))))
        tint = n.tree.nodes.new("ShaderNodeMix")
        tint.data_type, tint.blend_type = "RGBA", "MULTIPLY"
        for into, value in ((tint.inputs[0], 1.0), (tint.inputs[6], colour), (tint.inputs[7], (0.55, 0.82, 1.6))):
            n.join(into, value)
        blue = tint.outputs[2]
        rough = n.math("ADD", 0.35, n.math("MULTIPLY", n.add("SeparateColor", 1, Color=picture("nor_gl")), 1.2))
        return n.end(Base_Color=colour, Roughness=n.math("MULTIPLY", picture("rough"), 0.85), Normal=normal, Emission_Color=blue,
                     Emission_Strength=n.math("MULTIPLY", n.math("MULTIPLY", light, rough), self.moonlit.outputs[0]))

    def build(self):
        self.bench_and_wall()
        self.tools()
        self.robot()
        self.can()
        self.oil()

    def bench_and_wall(self):
        wood = self.surface("wood", "weathered_brown_planks", 0.24, 0.72, 1.0, "2k", math.pi / 2)
        thick = 0.32
        for n in range(5):  # planks with narrow gaps between them, along the wall
            y = -4.0 + n * 1.72
            box = [(x, y + dy, z) for z in (-thick, 0) for x in (-12, 12) for dy in (0.012, 1.708)]
            plank = make(f"plank-{n}", box, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3), (0, 4, 5, 1), (2, 3, 7, 6)], wood, smooth=False)
            bevel = plank.modifiers.new("edge", "BEVEL")
            bevel.width, bevel.segments = 0.025, 3
        self.wall = make("wall", [(-16, WALL, -3), (16, WALL, -3), (16, WALL, 12), (-16, WALL, 12)], [(0, 1, 2, 3)], self.surface("bricks", "red_brick_03", 0.17, 0.55, 1.2, window=True), smooth=False)

    def load(self, name, at, turn=0.0, scale=100 * CM, tilt=(0, 0)):
        """One of the tools, in its real size next to a robot of 31 centimetres."""
        had = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(self.work / f"material/{name}/{name}_1k.gltf"))
        new = [thing for thing in bpy.data.objects if thing not in had]
        for thing in [thing for thing in new if thing.name.startswith("Icosphere")]:
            new.remove(thing)
            bpy.data.objects.remove(thing)
        holder = empty(f"{name}-holder", (0, 0, 0))
        for thing in new:
            if thing.parent not in new:
                hang(thing, holder)
        holder.location, holder.scale, holder.rotation_euler = at, (scale,) * 3, (*tilt, turn)
        return holder

    def tools(self):
        self.load("bench_vice_01", (-2.75, 2.5, 0), math.radians(24))
        self.load("metal_toolbox", (2.75, 3.35, 0), math.radians(-14))
        self.load("screwdrivers_02", (1.75, 1.25, 0), math.radians(64))
        self.load("adjustable_wrench", (-1.62, 1.05, 0.12), math.radians(74), tilt=(math.pi / 2, 0))
        self.load("wooden_hammer_01", (3.1, 1.2, 0), math.radians(-20))
        self.lamp = self.load("hanging_industrial_lamp", (1.75, 2.3, 12.25), 0)
        n = Nodes("bulb")
        self.bulb = n.tree.nodes.new("ShaderNodeValue")
        self.light = turned("light-bulb", [(0, -0.2)] + [(0.2 * math.sin(a), -0.2 * math.cos(a)) for a in (math.pi * k / 16 for k in range(1, 16))] + [(0, 0.2)],
                            n.end(Base_Color=(0.8, 0.8, 0.75), Roughness=0.25, Emission_Color=(1.0, 0.62, 0.28), Emission_Strength=self.bulb.outputs[0]), 32, closed=False)
        self.light.location = self.lamp.location + Vector((0, 0, -9.25))
        hang(self.light, self.lamp)

    def robot(self):
        bpy.ops.import_scene.gltf(filepath=str(self.work / "model/robot.glb"))
        parts = {thing.name: thing for thing in bpy.data.objects if thing.type == "MESH" and thing.name.split("-")[0].split(".")[0] in ("arm", "body", "foot", "hand", "head", "key", "leg", "neck")}
        self.feet = [parts["foot.L"], parts["foot.R"]]
        made = {"mint": self.paint("mint-paint", (0.105, 0.42, 0.30), 0.0, 0.34, 0.6, 0.9), "steel": self.paint("tin", (0.50, 0.50, 0.49), 1.0, 0.33),
                "red": self.paint("red-paint", (0.62, 0.045, 0.02), 0.0, 0.3, 0.7, 0.5), "brass": self.paint("brass-metal", (0.72, 0.46, 0.14), 1.0, 0.28),
                "white": self.paint("dial", (0.78, 0.74, 0.64), 0.0, 0.4, 0.8, 0.0, 0.35), "rubber": self.paint("arms", (0.035, 0.037, 0.04), 0.0, 0.55, 0.0, 0.0, 0.8),
                "black": self.paint("black-paint", (0.012, 0.012, 0.014), 0.0, 0.2, 0.8, 0.0, 0.0), "glow": self.glow()}
        for part in parts.values():
            for slot in part.material_slots:
                slot.material = made[slot.material.name.split(".")[0]]
            part.data.polygons.foreach_set("use_smooth", [True] * len(part.data.polygons))
            if part.name.split("-")[0].split(".")[0] in ("body", "head", "foot"):
                soften = part.modifiers.new("normals", "WEIGHTED_NORMAL")
                soften.keep_sharp = True
        self.parts = parts
        self.root = empty("robot", (0, 0, 0))
        self.torso = empty("torso", (0, 0, 0.65), self.root)
        self.head = empty("head-turn", (0, 0, 1.44), self.torso)
        self.arm = {side: empty(f"arm-turn.{side}", (x * 0.455, 0, 1.24), self.torso) for side, x in (("L", 1), ("R", -1))}
        self.leg = {side: empty(f"leg-turn.{side}", (x * 0.18, 0, 0.65), self.root) for side, x in (("L", 1), ("R", -1))}
        self.key = empty("key-turn", (0, 0.4, parts["key-shaft"].matrix_world.translation.z), self.torso)
        self.pupils = {x: empty(f"pupil-turn{x}", (float(x), -0.246, 1.745), self.head) for x in ("-.125", ".125")}
        for name, part in parts.items():
            group, side = name.split("-")[0].split(".")[0], name[-1]
            follow = {"head": self.head, "arm": self.arm.get(side), "hand": self.arm.get(side), "leg": self.leg.get(side), "foot": self.leg.get(side), "key": self.key}.get(group, self.torso)
            hang(part, self.pupils[name.removeprefix("head-pupil")] if "pupil" in name else follow)
        centre = sum((parts["key-shaft"].matrix_world @ Vector(corner) for corner in parts["key-shaft"].bound_box), Vector()) / 8
        self.key_axis = centre

    def can(self):
        """A can of 66 millimetres with a cone for a lid and a long spout. Lengths are in millimetres, and made small at the end."""
        tin = Nodes("can-tin").end(Base_Color=(0.62, 0.61, 0.58), Metallic=1.0, Roughness=0.24)
        brass = Nodes("can-brass").end(Base_Color=(0.80, 0.50, 0.15), Metallic=1.0, Roughness=0.2)
        red = Nodes("can-red").end(Base_Color=(0.60, 0.05, 0.018), Roughness=0.3, Coat_Weight=0.8)
        n = Nodes("can-label")
        printed = n.picture(self.work / "label/label.png", n.add("TexCoord", 2), box=False)
        paper = n.end(Base_Color=printed, Roughness=0.42, Coat_Weight=0.55, Coat_Roughness=0.12)
        half = CAN["label_mm"][0] / (2 * math.pi)  # the label's own radius
        out, wall, high = half - 0.1, 0.25, 100
        body = turned("can-body", [(0, 0), (out, 0), (out, high), (out - wall, high), (out - wall, wall), (0, wall)], tin, 192, closed=False)
        lid = turned("can-lid", [(out, high), (6.5, high + 12), (5.2, high + 12), (5.2 - wall, high + 12 - 0.1), (out - wall, high - 0.2)], red, 192)
        tip = high + 12 + SPOUT
        spout = turned("can-spout", [(6.4, high + 11.8), (6.4, high + 15), (4.6, high + 17), (1.7, tip), (1.1, tip), (3.9, high + 17), (4.9, high + 15), (4.9, high + 11.8)], brass, 96)
        rims = [turned(f"can-rim-{n}", [(half + 0.25 + 1.1 * math.cos(a), z + 1.4 * math.sin(a)) for a in (2 * math.pi * k / 16 for k in range(16))], tin, 192) for n, z in enumerate((1.4, high - 0.2))]
        wide, tall = CAN["label_mm"]
        many, low = 256, 2.0
        points = [(half * math.sin(2 * math.pi * (k / many - 0.5)), -half * math.cos(2 * math.pi * (k / many - 0.5)), low + tall * up) for up in (0, 1) for k in range(many + 1)]
        label = make("can-label", points, [(k, k + 1, many + 2 + k, many + 1 + k) for k in range(many)], paper)
        layer = label.data.uv_layers.new(name="label")
        for loop in label.data.loops:
            at = loop.vertex_index
            layer.data[loop.index].uv = ((at % (many + 1)) / many, at // (many + 1))
        self.oilcan = empty("can", (0, 0, 0))
        for part in (body, lid, spout, label, *rims):
            part.data.transform(Matrix.Scale(MM, 4))
            hang(part, self.oilcan)
        for part in (body, lid, spout):
            part.data.set_sharp_from_angle(angle=math.radians(28))
        self.tip = tip * MM

    def oil(self):
        """The drop: a ball that has a tail as long as `tail` says."""
        n = Nodes("oil")
        glass = n.end(Base_Color=(1.0, 0.72, 0.28), Roughness=0.0, IOR=1.47, Transmission_Weight=1.0, Emission_Color=(1.0, 0.36, 0.02), Emission_Strength=0.10)
        absorb = n.add("VolumeAbsorption", Color=(1.0, 0.52, 0.06), Density=14.0)
        self.absorb, self.glass = absorb.node, n.shader
        n.tree.links.new(absorb, n.tree.nodes["Material Output"].inputs["Volume"])
        radius, around, high = DROP["radius_mm"] * MM, 64, 48
        ball = [(math.sin(a) * radius, -math.cos(a) * radius) for a in (math.pi * k / high for k in range(high + 1))]
        ball[0], ball[-1] = (0, -radius), (0, radius)
        self.drop = turned("drop", ball, glass, around, closed=False)
        self.drop.shape_key_add(name="ball")
        tail = self.drop.shape_key_add(name="tail")
        for at, vertex in enumerate(self.drop.data.vertices):
            x, y, z = vertex.co
            up = max(0, z / radius)
            thin = 1 - 0.80 * up ** 1.2
            tail.data[at].co = (x * thin, y * thin, z * (1 + 1.5 * up ** 2))
        self.tail = tail
        self.flat = self.drop.shape_key_add(name="flat")

    def spread(self, since, radius):
        """The drop on the ball of the shoulder: it gets flatter and wider, as much of it as before, and runs down a little. False when it is only a film."""
        flat = 0.74 * 0.62 ** since
        if flat < 0.012:
            return False
        out = (TOP - Vector(SHOULDER)).normalized()
        down = (Vector((0, 0, -1)) + out * out.z).normalized()
        side = down.cross(out)  # not the other way: that turns the drop inside out, and it looks like clear glass
        wide, runs = min(flat ** -0.5, 3), 0.35 * MM * since ** 1.5
        for at, vertex in enumerate(self.drop.data.shape_keys.key_blocks["ball"].data):
            x, y, z = vertex.co
            way = side * (x * wide) + down * (y * wide + runs)
            far = way.length
            turn = Quaternion(out.cross(way).normalized(), far / BALL) if far > 1e-9 else Quaternion()
            self.flat.data[at].co = turn @ out * (BALL + 2 * max(0, z) * flat - 0.8 * MM * (z < 0)) - out * BALL  # nothing of its lower side is seen: it lies on the metal
        self.colour(min(1, flat / 0.15), 84)
        return True

    def colour(self, much, density):
        """How yellow the oil is: a thin film has hardly any colour of its own."""
        self.glass.inputs["Base Color"].default_value = (1, 1 - 0.28 * much, 1 - 0.72 * much, 1)
        self.glass.inputs["Emission Strength"].default_value = 0.10 * much
        self.absorb.inputs["Density"].default_value = density


SPOUT = 58    # millimetres
FOOT = 0.335  # from the middle of the robot to the outer edge of a foot


# ---- what happens in each scene. Every function sets everything for one picture

def shake(picture, seed, much):
    return much * noise.noise(Vector((picture * 0.9, seed * 7.3, 0.5)))


def stand(w, **how):
    """Put the robot into a position: angles in degrees."""
    get = lambda name, usual=0: how.get(name, usual)  # noqa: E731
    r = math.radians
    w.root.location = (get("x"), get("y"), FOOT * math.sin(abs(r(get("roll")))))  # it tips over the outer edge of one foot
    w.root.rotation_euler = (0, r(get("roll")), r(get("turn")))
    w.flat.value = 0
    w.colour(1, 14)
    w.torso.rotation_euler = (r(get("bow")), r(get("lean")), r(get("twist")))
    w.head.rotation_mode = "ZXY"
    w.head.rotation_euler = (r(get("nod")), r(get("tilt")), r(get("see")))
    w.arm["R"].rotation_euler = (0, r(get("right")), 0)
    w.arm["L"].rotation_euler = (r(get("left_swing")), -r(get("left")), 0)
    w.leg["L"].rotation_euler = (r(get("left_leg")), 0, 0)
    w.leg["R"].rotation_euler = (r(get("right_leg")), 0, 0)
    for x, pupil in w.pupils.items():
        pupil.location, pupil.scale = (float(x) + get("eye_x"), -0.246, 1.745 + get("eye_z")), (get("pupil", 1.0), 1, get("pupil", 1.0))
    w.eyes.outputs[0].default_value = get("eyes", 1.0)
    bpy.context.view_layer.update()  # and that edge isn't straight, so put its lowest point on the bench
    w.root.location.z -= min((foot.matrix_world @ vertex.co).z for foot in w.feet for vertex in foot.data.vertices)


def set_rust(w, rust, oil=0.0, fresh=1.0):
    for name, value in (("rust", rust), ("oil", oil), ("fresh", fresh)):
        w.rusty.nodes[name].outputs[0].default_value = value


def stuck(w, p, camera):
    angle = plan.arm(p)
    jolt = 0
    for (first, last), _ in plan.JERKS:
        if first <= p <= last + 5:
            jolt = math.sin((p - first) / (last + 5 - first) * math.pi)
    tries = soft((p - 66) / 4) * (1 - soft((p - 80) / 4))
    droop = soft((p - 76) / 8)
    stand(w, right=angle + shake(p, 1, 1.6) * tries, left=4, lean=1.5 * jolt + shake(p, 2, 1.2) * tries, see=-24 * soft((p - 4) / 8), nod=-3 * jolt + 9 * droop, tilt=-5 * soft((p - 64) / 6),
          pupil=0.85, eye_x=-0.022 * soft((p - 4) / 5), eye_z=-0.012 + 0.012 * soft((p - 16) / 40), eyes=(0.9 + shake(p, 3, 0.4)) * (1 - 0.6 * droop))
    set_rust(w, 1.0)
    w.oilcan.location = (40, 0, 0)
    w.drop.location = (40, 0, 0)
    part = (p - 1) / 83
    look(camera, (0.55 - 0.18 * part, -5.6 + 0.75 * part, 1.35), (-0.12, 0, 1.12))
    camera.data.lens, camera.data.dof.aperture_fstop = 50, 0.9
    camera.data.dof.focus_distance = (camera.location - Vector((-0.2, -0.25, 1.4))).length


def can(w, p, camera):
    first = plan.SCENES["can"][0]
    slide = 1 - (1 - min(1, max(0, (p - first - 4) / 26))) ** 3
    look_at = soft((p - first - 8) / 14)
    stand(w, right=plan.STUCK, left=4, see=30 * look_at, nod=20 * look_at, pupil=0.85 + 0.35 * soft((p - first - 32) / 8), eye_x=0.018 * look_at, eye_z=-0.02 * look_at, eyes=0.4 + 0.6 * soft((p - first - 30) / 10), tilt=6 * soft((p - first - 34) / 8))
    set_rust(w, 1.0)
    goes = max(0, p - plan.CAN_GOES) / (plan.SCENES["can"][1] - plan.CAN_GOES)
    w.oilcan.location = (0.86 + 3.4 * (1 - slide) - 0.35 * goes ** 2, -1.55, 1.05 * goes ** 2)
    w.oilcan.rotation_euler = (0, math.radians(-38 * goes ** 1.6), math.radians(-8 + 235 * (1 - slide)))
    w.drop.location = (40, 0, 0)
    part = (p - first) / 71
    look(camera, (0.36 + 0.08 * part, -4.28 + 0.22 * part, 0.50), (0.36, 0, 0.86))
    camera.data.lens, camera.data.dof.aperture_fstop = 35, 0.5
    camera.data.dof.focus_distance = 2.5 - 0.2 * part


def drop(w, p, camera):
    lands = plan.lands()
    tip = TOP + Vector((0, 0, plan.SPOUT_ABOVE * CM))
    fall = Vector((0, 0, -plan.fallen(p) * MM))
    follow = min(1, plan.fallen(p) / (plan.SPOUT_ABOVE * 10))
    after = max(0, p - lands)
    stand(w, right=plan.STUCK, left=4, see=-46, nod=-4 + 12 * follow, tilt=2, pupil=0.8 + 0.5 * soft((after - 5) / 8), eye_x=-0.012, eye_z=0.030 - 0.058 * follow, eyes=0.9 + 0.7 * soft(after / 8))
    set_rust(w, 1.0, 0.30 * soft((after + 0.6) / 13) if p >= lands else 0.0)
    light(w, 0, 0, 1)
    # the can hangs over the shoulder, with the spout down
    lean = Euler((0, math.radians(180 - 26), 0)).to_matrix().to_4x4()
    w.oilcan.rotation_euler = lean.to_euler()
    w.oilcan.location = tip - lean @ Vector((0, 0, w.tip))
    radius = DROP["radius_mm"] * MM
    grown = soft((p - DROP["grows"] + 2) / (DROP["falls"] - DROP["grows"]))
    if p < DROP["falls"]:
        size = 0.25 + 0.75 * grown
        w.drop.location, w.drop.scale, w.tail.value = tip + Vector((0, 0, -radius * size * 0.9 * (0.4 + grown))), (size,) * 3, 0.3 + 0.7 * grown
    elif p < lands:
        since = p - DROP["falls"]
        wobble = 0.07 * math.exp(-since / 9) * math.cos(since * 1.1)
        w.drop.location, w.drop.scale, w.tail.value = tip + Vector((0, 0, -radius * 1.26)) + fall, (1 - wobble, 1 - wobble, 1 + wobble), max(0, 1 - since / 7)
    else:
        w.drop.location, w.drop.scale, w.tail.value, w.flat.value = TOP, (1, 1, 1), 0, 1
        if not w.spread(after, radius):
            w.drop.location = (40, 0, 0)
    part = (p - 157) / 59
    centre = Vector((-0.30, 0, 1.500 - 0.02 * part))
    look(camera, centre + Vector((-0.80, -0.60, 0.03 - 0.02 * part)) * (2.62 - 0.10 * part), centre)
    camera.data.lens, camera.data.dof.aperture_fstop = 78, 0.5
    camera.data.dof.focus_distance = (camera.location - (TOP + Vector((0, 0, 0.12)))).length


def dance(p):
    """A tin toy goes from one foot to the other, one step for each beat of the tune. Its left arm is still stiff."""
    beat = (p - plan.UP[0][1]) / plan.BEAT
    grow = soft((p - plan.UP[0][1]) / 10) * plan.ends(p)
    side = math.sin(math.pi * beat)
    return {"roll": 6.5 * side * grow, "tilt": -9 * side * grow, "lean": 3 * side * grow, "twist": 7 * side * grow}


def loose(w, p, camera):
    first = plan.SCENES["loose"][0]
    on = soft((p - first - 3) / 3)
    up = soft((p - plan.UP[0][0]) / (plan.UP[0][1] - plan.UP[0][0]))
    how = {"right": plan.arm(p), "left": 4 + 16 * up, "see": -22 * (1 - up), "nod": -8 * up, "eyes": 1.4 + 0.8 * on, "eye_z": 0.012 * up, "pupil": 1.0 + 0.4 * up}
    moves = dance(p)
    how.update({key: how.get(key, 0) + value for key, value in moves.items()})
    stand(w, **how)
    set_rust(w, 0.45, 0.5, 0.12)
    w.oilcan.location = (0.98, -0.42, 0)
    w.oilcan.rotation_euler = (0, 0, math.radians(-5))
    w.drop.location = (40, 0, 0)
    light(w, on, math.radians(2.2) * math.cos((p - first) / 15) * math.exp(-(p - first) / 60))
    part = (p - first) / 83
    look(camera, (0.35 - 0.4 * part, -6.0 + 0.2 * part, 1.05), (0.20, 0, 1.22))
    camera.data.lens, camera.data.dof.aperture_fstop = 42, 1.0
    camera.data.dof.focus_distance = (camera.location - Vector((0, -0.25, 1.4))).length


def end(w, p, camera):
    first = plan.SCENES["end"][0]
    (tries, stops), (low, high) = plan.OTHER
    look_at = soft((p - stops - 1) / 6)
    how = {"right": plan.arm(p), "left": low + (high - low) * min(1, max(0, (p - tries) / (stops - tries))), "see": 24 * look_at, "eye_x": 0.02 * look_at, "nod": -8, "eyes": 2.2, "eye_z": 0.012 - 0.02 * look_at, "pupil": 1.4 - 0.5 * look_at, "x": -0.80}
    moves = dance(p)
    how.update({key: how.get(key, 0) + value for key, value in moves.items()})
    stand(w, **how)
    set_rust(w, 0.45, 0.5, 0.12)
    w.oilcan.location = (0.42, -1.55, 0)
    w.oilcan.rotation_euler = (0, 0, math.radians(-3 + 9 * soft((p - first) / 59)))
    w.drop.location = (40, 0, 0)
    light(w, 1)
    w.warm[1].data.energy *= 0.45
    look(camera, (0.60, -4.45, 0.52), (0.60, 0, 0.86))
    (leaves, there), (back, again) = plan.SHARP
    robot = soft((p - leaves) / (there - leaves)) * (1 - soft((p - back) / (again - back)))
    camera.data.lens, camera.data.dof.aperture_fstop = 36, 0.45
    camera.data.dof.focus_distance = 1 / ((1 - robot) / 2.68 + robot / 4.25)


ACT = {"stuck": stuck, "can": can, "drop": drop, "loose": loose, "end": end}


# ---- light

def lamp(name, kind, at, to, colour, power, size=1.0, **more):
    data = bpy.data.lights.new(name, kind)
    data.color, data.energy = colour, power
    if kind == "AREA":
        data.shape, data.size, data.size_y = "RECTANGLE", size, more.pop("high", size)
    elif kind in ("POINT", "SPOT"):
        data.shadow_soft_size = size
    for key, value in more.items():
        setattr(data, key, value)
    thing = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(thing)
    thing.location = at
    thing.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return thing


def lights(w):
    """The moon through a window on the left, and the lamp of the workshop."""
    world = bpy.data.worlds.new("sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    tree = world.node_tree
    sky = tree.nodes.new("ShaderNodeTexEnvironment")
    sky.image = bpy.data.images.load(str(w.textures / "qwantani_moonrise_puresky_1k.hdr"))
    w.sky = tree.nodes["Background"]
    tree.links.new(sky.outputs[0], w.sky.inputs[0])
    moon_from, moon_to = Vector((-7.5, -4.5, 6.2)), Vector((0.2, 0.3, 0.9))
    w.moon = lamp("moon", "SUN", moon_from, moon_to, COLD, 5.0, angle=math.radians(0.7))
    # the window: a dark wall with six panes in it, square to the moon's light
    way = (moon_to - moon_from).normalized()
    turn = way.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    turn.translation = moon_from + way * 1.0
    dark = Nodes("dark").end(Base_Color=(0.02, 0.02, 0.02), Roughness=1.0)
    across, up = [-20, -2.35, -0.88, -0.72, 0.72, 0.88, 2.35, 20], [-20, -1.75, -0.08, 0.08, 1.75, 20]
    points = [(x, y, 0) for y in up for x in across]
    faces = [(j * 8 + i, j * 8 + i + 1, j * 8 + i + 9, j * 8 + i + 8) for j in range(5) for i in range(7) if not (i in (1, 3, 5) and j in (1, 3))]
    w.window = make("window", points, faces, dark, smooth=False)
    w.window.matrix_world = turn
    w.window.visible_camera = False
    w.cold = [w.moon, lamp("night-fill", "AREA", (4.5, -5.5, 4.5), (0, 0, 1), COLD, 45, 5), lamp("night-rim", "AREA", (3.6, 3.9, 4.6), (0, 0, 1.2), COLD, 170, 2.2)]
    bulb = w.lamp.location + Vector((0, 0, -9.5))
    w.warm = [lamp("bulb", "SPOT", (bulb.x, bulb.y, bulb.z), (0.6, 0.2, 0), WARM, 900, 0.35, spot_size=math.radians(140), spot_blend=0.6),
              lamp("warm-key", "AREA", (3.4, -4.4, 5.2), (0, 0, 1.0), (1.0, 0.70, 0.42), 330, 2.6), lamp("warm-fill", "AREA", (-5.0, -4.0, 2.6), (0, 0, 1.0), (1.0, 0.62, 0.36), 70, 4),
              lamp("warm-rim", "AREA", (-2.6, 4.2, 4.4), (0, 0, 1.3), WARM, 260, 1.8), lamp("warm-wall", "AREA", (1.9, 3.2, 5.4), (1.0, WALL, 1.2), WARM, 160, 1.2)]
    hang(w.warm[0], w.lamp)
    w.near = [lamp("drop-key", "AREA", (-3.0, -2.2, 3.2), TOP, (0.72, 0.84, 1.0), 42, 0.9), lamp("drop-back", "AREA", (0.9, 2.2, 2.1), TOP + Vector((0, 0, 0.15)), (0.80, 0.90, 1.0), 42, 0.7),
              lamp("drop-side", "AREA", (-2.6, 1.6, 1.5), TOP + Vector((0, 0, 0.1)), (0.75, 0.86, 1.0), 26, 0.5)]
    w.power = {thing: thing.data.energy for thing in w.cold + w.warm + w.near}


def light(w, warm, swing=0.0, near=0.0):
    w.lamp.rotation_euler = (0.3 * swing, swing, 0)
    for thing in w.warm:
        thing.data.energy = w.power[thing] * warm
    for thing in w.near:
        thing.data.energy = w.power[thing] * near
    for thing in w.cold:
        thing.data.energy = w.power[thing] * (1 - 0.78 * warm)
    w.sky.inputs[1].default_value = 0.16 * (1 - 0.8 * warm)
    if glow := bpy.context.scene.compositing_node_group:
        glow.nodes["grade"].inputs[7].default_value = (*(1 + part * (1 - warm) for part in (-0.13, -0.02, 0.17)), 1)
    w.moonlit.outputs[0].default_value = 1.6 * (1 - 0.92 * warm)
    w.bulb.outputs[0].default_value = 40 * warm


# ---- drawing

def setting(samples, size):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    preferences = bpy.context.preferences.addons["cycles"].preferences
    preferences.compute_device_type = "METAL"
    preferences.get_devices()
    for device in preferences.devices:
        device.use = device.type == "METAL"
    cycles = scene.cycles
    cycles.device, cycles.samples, cycles.use_adaptive_sampling, cycles.adaptive_threshold = "GPU", samples, True, 0.01
    cycles.use_denoising, cycles.denoiser, cycles.denoising_input_passes, cycles.denoising_prefilter = True, "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL", "ACCURATE"
    cycles.max_bounces, cycles.transmission_bounces, cycles.glossy_bounces, cycles.diffuse_bounces = 8, 8, 4, 3
    cycles.sample_clamp_indirect, cycles.blur_glossy, cycles.caustics_refractive, cycles.caustics_reflective = 6, 0.6, True, False
    scene.render.resolution_x, scene.render.resolution_y = plan.SIZE
    scene.render.resolution_percentage = size
    scene.render.fps = plan.RATE
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_depth = "8"
    scene.render.use_persistent_data = True
    scene.view_settings.view_transform, scene.view_settings.look = "AgX", "AgX - Medium High Contrast"
    scene.frame_start, scene.frame_end = 1, plan.LAST
    cycles.denoising_use_gpu = True
    tree = scene.compositing_node_group = bpy.data.node_groups.new("glow", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    drawn, glare, out = (tree.nodes.new(kind) for kind in ("CompositorNodeRLayers", "CompositorNodeGlare", "NodeGroupOutput"))
    for name, value in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", 1.6), ("Strength", 0.35), ("Size", 0.55)):
        glare.inputs[name].default_value = value
    grade = tree.nodes.new("ShaderNodeMix")  # the night gets bluer here, as the last step
    grade.name, grade.data_type, grade.blend_type = "grade", "RGBA", "MULTIPLY"
    grade.inputs[0].default_value = 1.0
    tree.links.new(drawn.outputs["Image"], grade.inputs[6])
    tree.links.new(grade.outputs[2], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], out.inputs["Image"])


def moving(w):
    things = [w.root, w.torso, w.head, *w.arm.values(), *w.leg.values(), *w.pupils.values(), w.oilcan, w.drop, bpy.context.scene.camera]
    for thing in things:
        yield thing, "location"
        yield thing, "rotation_quaternion" if thing.rotation_mode == "QUATERNION" else "rotation_euler"
        yield thing, "scale"


def blur(w, scene, act, picture, camera):
    """What moves is smeared, as in a film: tell Blender where everything is just before, at and just after this picture."""
    for thing, _ in moving(w):
        thing.animation_data_clear()
    for near in (picture - 1, picture + 1, picture):
        act(w, near, camera)
        for thing, what in moving(w):
            thing.keyframe_insert(what, frame=near)
    for thing, _ in moving(w):
        action = thing.animation_data.action
        for curve in action.layers[0].strips[0].channelbag(thing.animation_data.action_slot).fcurves:
            for key in curve.keyframe_points:
                key.interpolation = "LINEAR"
    scene.render.use_motion_blur, scene.render.motion_blur_shutter = True, 0.5
    scene.frame_set(picture)


def main(work, which, options):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    work = pathlib.Path(work)
    w = Workshop(work)
    w.build()
    lights(w)
    setting(int(options.get("samples", 96)), int(options.get("size", 100)))
    scene = bpy.context.scene
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    bpy.context.collection.objects.link(camera)
    scene.camera = camera
    camera.data.dof.use_dof, camera.data.sensor_width, camera.data.clip_start = True, 36, 0.05
    to = work / options.get("to", "frames")
    to.mkdir(exist_ok=True)
    pictures = [picture for part in which.split(",") for picture in range(int(part.split("-")[0]), int(part.split("-")[-1]) + 1)]
    for picture in pictures:
        file = to / f"{picture:04}.png"
        if file.exists() and options.get("again") != "yes":
            continue
        name = next(name for name, (first, last) in plan.SCENES.items() if first <= picture <= last)
        light(w, 0)
        blur(w, scene, ACT[name], picture, camera)
        ACT[name](w, picture, camera)
        scene.render.filepath = str(file)
        if options.get("save"):
            bpy.ops.wm.save_as_mainfile(filepath=str(work / options["save"]))
        began = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"DRAWN {picture} in {time.time() - began:.1f} s", flush=True)


if __name__ == "__main__":
    given = sys.argv[sys.argv.index("--") + 1:]
    main(given[0], given[1], dict(word.split("=", 1) for word in given[2:]))
