"""Makes the test model: a tin robot. Run with Blender, before any of the programs is started.

    blender -b --factory-startup -P model.py -- folder

robot.glb and robot.fbx   the light model, with a UV map and three materials: tin, steel and rubber
robot-fine.glb and .fbx   the same shape with rounded edges, rivets and grooves, for baking
robot-bare.glb            the light model without a UV map
robot-old.glb             the light model with a finished texture that has a scratch across the chest
Our own work, CC0.
"""

import math
import pathlib
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

OUT = pathlib.Path(sys.argv[sys.argv.index("--") + 1])
PARTS = {}


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PARTS.clear()
    for name, colour, metal, rough in (("tin", (0.05, 0.32, 0.36), 0, 0.45), ("steel", (0.55, 0.55, 0.57), 1, 0.35),
                                       ("rubber", (0.03, 0.03, 0.03), 0, 0.8)):
        material = bpy.data.materials.new(name)
        material.use_nodes = True
        shader = material.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = (*colour, 1)
        shader.inputs["Metallic"].default_value = metal
        shader.inputs["Roughness"].default_value = rough
        PARTS[name] = material


def part(name, material, build, at=(0, 0, 0), turn=(0, 0, 0), round_=0.0, steps=1):
    """One piece of the robot. round_ takes the sharp edges off, as wide as it says."""
    mesh = bpy.data.meshes.new(name)
    shape = bmesh.new()
    build(shape)
    if round_:
        edges = [edge for edge in shape.edges if len(edge.link_faces) == 2 and edge.calc_face_angle() > math.radians(35)]
        bmesh.ops.bevel(shape, geom=edges, offset=round_, segments=steps, affect="EDGES", profile=0.5, clamp_overlap=True)
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    shape.to_mesh(mesh)
    shape.free()
    mesh.materials.append(PARTS[material])
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(thing)
    thing.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(turn[2], 4, "Z") @ Matrix.Rotation(turn[1], 4, "Y") @ Matrix.Rotation(turn[0], 4, "X")
    return thing


def box(x, y, z):
    return lambda shape: bmesh.ops.create_cube(shape, size=1, matrix=Matrix.Diagonal((x, y, z, 1)))


def tube(radius, high, sides, top=None):
    return lambda shape: bmesh.ops.create_cone(shape, cap_ends=True, segments=sides, radius1=radius,
                                               radius2=radius if top is None else top, depth=high)


def ball(radius, sides):
    return lambda shape: bmesh.ops.create_uvsphere(shape, u_segments=sides, v_segments=sides // 2, radius=radius)


def robot(fine):
    """Metres, but 1.7 high like a person, because some programs expect that. fine adds what the baked map has to show."""
    side, soft = (96, 4) if fine else (32, 1)
    edge = dict(round_=0.018 if fine else 0.012, steps=soft)
    front = -0.2  # the robot looks along -y
    part("chest", "tin", box(0.62, 0.4, 0.6), (0, 0, 0.98), **edge)
    part("belly", "tin", tube(0.21, 0.16, side), (0, 0, 0.6), **edge)
    part("head", "tin", tube(0.24, 0.32, side), (0, 0, 1.5), **edge)
    part("cap", "steel", tube(0.24, 0.07, side, 0.13), (0, 0, 1.695), **edge)
    part("neck", "steel", tube(0.11, 0.08, side), (0, 0, 1.31), **edge)
    part("knob", "tin", ball(0.045, 24 if not fine else 64), (0, 0, 1.775))
    for x in (-0.095, 0.095):
        part("eye", "steel", tube(0.062, 0.07, side), (x, -0.225, 1.54), (math.pi / 2, 0, 0), **edge)
    part("mouth", "steel", box(0.2, 0.04, 0.045), (0, -0.235, 1.41), **edge)
    for way in (-1, 1):
        part("shoulder", "steel", tube(0.085, 0.1, side), (way * 0.35, 0, 1.17), (0, math.pi / 2, 0), **edge)
        part("arm", "tin", tube(0.07, 0.42, side), (way * 0.43, 0, 0.95), (0, way * -0.1, 0), **edge)
        part("hand", "rubber", tube(0.09, 0.12, side), (way * 0.455, 0, 0.69), (0, way * -0.1, 0), **edge)
        part("leg", "steel", tube(0.075, 0.34, side), (way * 0.15, 0, 0.37), **edge)
        part("foot", "rubber", box(0.22, 0.36, 0.16), (way * 0.15, -0.05, 0.12), **edge)
    if not fine:
        return
    # Only on the fine model: a raised plate with rivets, slits to breathe, rings around arms and head, treads.
    part("plate", "tin", box(0.44, 0.02, 0.3), (0, front, 1.07), round_=0.006, steps=3)
    for x in (-0.19, -0.063, 0.063, 0.19):
        for z in (0.95, 1.19):
            part("rivet", "tin", ball(0.013, 24), (x, front - 0.011, z))
    for x in (-0.27, 0.27):
        for z in (0.74, 0.86, 0.98, 1.1, 1.22):
            part("rivet", "tin", ball(0.012, 24), (x, front, z))
    for number in range(5):
        part("slit", "tin", box(0.3, 0.018, 0.012), (0, front, 0.74 + number * 0.032), round_=0.005, steps=3)
    for z in (1.4, 1.6):
        part("ring", "tin", lambda shape: torus(shape, 0.241, 0.007), (0, 0, z))
    for way in (-1, 1):
        for step in (-0.1, 0, 0.1):
            part("ring", "tin", lambda shape: torus(shape, 0.071, 0.007), (way * (0.43 - step * 0.1 * way * way), 0, 0.95 + step), (0, way * -0.1, 0))
        for step in range(4):
            part("tread", "rubber", box(0.226, 0.012, 0.03), (way * 0.15, -0.18 + step * 0.085, 0.06), round_=0.004, steps=2)


def torus(shape, radius, thick, around=96, along=12):
    rings = []
    for i in range(around):
        turn = Matrix.Rotation(2 * math.pi * i / around, 4, "Z")
        rings.append([shape.verts.new(turn @ Vector((radius + thick * math.cos(a), 0, thick * math.sin(a))))
                      for a in (2 * math.pi * j / along for j in range(along))])
    for i in range(around):
        for j in range(along):
            shape.faces.new((rings[i][j], rings[i - 1][j], rings[i - 1][j - 1], rings[i][j - 1]))


def join(name):
    for thing in bpy.context.collection.objects:
        thing.select_set(True)
        bpy.context.view_layer.objects.active = thing
    bpy.ops.object.join()
    whole = bpy.context.object
    whole.name = whole.data.name = name
    bpy.ops.object.transform_apply()
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
    return whole


def unwrap(whole):
    """A separate UV map for each material, because each gets its own set of textures."""
    whole.data.uv_layers.new(name="UVMap")
    for index in range(len(whole.data.materials)):
        for face in whole.data.polygons:
            face.select = face.material_index == index
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_mode(type="FACE")
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.01)
        bpy.ops.object.mode_set(mode="OBJECT")


def save(name, fbx=True):
    bpy.ops.export_scene.gltf(filepath=str(OUT / f"{name}.glb"), export_format="GLB", export_yup=True)
    if fbx:
        bpy.ops.export_scene.fbx(filepath=str(OUT / f"{name}.fbx"), mesh_smooth_type="FACE", apply_scale_options="FBX_SCALE_ALL")


def scratched(material):
    """Orange paint with a pattern, and a thin black line that slopes across the front of the chest."""
    nodes, links = material.node_tree.nodes, material.node_tree.links

    def node(kind, *values, operation=None):
        new = nodes.new(f"ShaderNode{kind}")
        if operation:
            new.operation = operation
        for index, value in enumerate(values):
            if hasattr(value, "node"):
                links.new(value, new.inputs[index])
            elif value is not None:
                new.inputs[index].default_value = value
        return new.outputs[0]

    place = nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    x, y, z = node("SeparateXYZ", place).node.outputs
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 14, 8
    links.new(place, noise.inputs["Vector"])
    pattern = node("MixRGB", noise.outputs[0], (0.42, 0.16, 0.05, 1), (0.75, 0.38, 0.12, 1))
    line = node("Math", z, node("Math", x, 0.35, 1.0, operation="MULTIPLY_ADD"), 0.008, operation="COMPARE")
    front = node("Math", y, -0.19, operation="LESS_THAN")
    return node("MixRGB", node("Math", line, front, operation="MULTIPLY"), pattern, (0.01, 0.01, 0.01, 1))


def old(whole, size=2048):
    """Turn the materials into finished textures."""
    bpy.context.scene.render.engine = "CYCLES"
    bpy.context.scene.cycles.samples = 1
    images, metals = {}, {}
    for material in whole.data.materials:
        shader = material.node_tree.nodes["Principled BSDF"]
        if material.name == "tin":
            material.node_tree.links.new(scratched(material), shader.inputs["Base Color"])
        images[material] = material.node_tree.nodes.new("ShaderNodeTexImage")
        images[material].image = bpy.data.images.new(f"robot-old-{material.name}", size, size)
        material.node_tree.nodes.active = images[material]
        metals[material] = shader.inputs["Metallic"].default_value
        shader.inputs["Metallic"].default_value = 0  # metal has no plain colour to bake
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=16)
    for material, image in images.items():
        shader = material.node_tree.nodes["Principled BSDF"]
        shader.inputs["Metallic"].default_value = metals[material]
        image.image.pack()
        material.node_tree.links.new(image.outputs["Color"], shader.inputs["Base Color"])


fresh()
robot(fine=True)
join("robot-fine")
save("robot-fine")
fresh()
robot(fine=False)
light = join("robot")
save("robot-bare", fbx=False)
unwrap(light)
save("robot")
print("faces", len(light.data.polygons))
old(light)
save("robot-old", fbx=False)
