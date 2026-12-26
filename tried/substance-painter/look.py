"""Takes the same picture of a robot every time, so that results can be compared. Run with Blender.

    blender -b --factory-startup -P look.py -- picture.png robot.glb [folder] [near]

With a folder, the textures in it are put on: names that contain the material and color, normal, orm and so on.
The words are those that the programs use. Without one, the model keeps what it came with.
"""

import pathlib
import re
import sys

import bpy
from mathutils import Vector

picture, model, *more = sys.argv[sys.argv.index("--") + 1:]
near = "near" in more
folder = next((pathlib.Path(word) for word in more if word != "near"), None)
WORDS = {"Base Color": "base_?colou?r|basecolor|albedo|_base$|_color$", "Normal": "normal|_nor$", "Roughness": "rough", "Metallic": "metal",
         "packed": "occlusionroughnessmetallic|_orm$|occlusion_?roughness_?metal"}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=model)
scene = bpy.context.scene


def textures():
    return sorted(folder.glob("*.png")) + sorted(folder.glob("*.exr"))


def wear(material, named):
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
    found = {}
    for file in textures():
        name = file.stem.lower().replace(" ", "_")
        if named and material.name.split(".")[0].lower() not in name:
            continue
        for what, words in WORDS.items():
            if re.search(words, name) and (what == "packed" or not re.search(WORDS["packed"], name)):
                found.setdefault(what, file)
    print(material.name, {what: file.name for what, file in found.items()})
    for what, file in found.items():
        image = nodes.new("ShaderNodeTexImage")
        image.image = bpy.data.images.load(str(file))
        if what == "Base Color":
            links.new(image.outputs["Color"], shader.inputs[what])
            continue
        image.image.colorspace_settings.name = "Non-Color"
        if what == "Normal":
            turn = nodes.new("ShaderNodeNormalMap")
            links.new(image.outputs["Color"], turn.inputs["Color"])
            links.new(turn.outputs["Normal"], shader.inputs["Normal"])
        elif what == "packed":
            apart = nodes.new("ShaderNodeSeparateColor")
            links.new(image.outputs["Color"], apart.inputs[0])
            links.new(apart.outputs[1], shader.inputs["Roughness"])
            links.new(apart.outputs[2], shader.inputs["Metallic"])
        else:
            links.new(image.outputs["Color"], shader.inputs[what])


if folder:
    # Without a material in any name, there is one set of textures for everything.
    clothes = [material for material in bpy.data.materials if material.node_tree]
    named = any(material.name.split(".")[0].lower() in file.stem.lower() for material in clothes for file in textures())
    for material in clothes:
        wear(material, named)

# A dark room with a large lamp from the left, a small one from the right and a rim from behind.
world = scene.world = bpy.data.worlds.new("room")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.055, 1)
for place, size, power in (((-2.6, -3.2, 3.2), 2.4, 330), ((3.2, -2.2, 1.6), 1.2, 90), ((1.2, 3.2, 3), 1.6, 260)):
    lamp = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "AREA"))
    lamp.data.size, lamp.data.energy, lamp.location = size, power, place
    lamp.rotation_euler = (Vector((0, 0, 0.95)) - Vector(place)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(lamp)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0.04))
floor = bpy.data.materials.new("floor")
floor.use_nodes = True
floor.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.012, 0.013, 1)
floor.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45
bpy.context.object.data.materials.append(floor)

camera = scene.camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
scene.collection.objects.link(camera)
camera.data.lens = 85
camera.location, aim = ((-1.3, -3.4, 1.65), (0, 0, 1.12)) if near else ((-2.35, -5.85, 1.75), (0, 0, 0.9))
camera.rotation_euler = (Vector(aim) - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.render.engine = "CYCLES"
scene.cycles.samples, scene.cycles.use_denoising = 500, False  # Debian's Blender has no denoiser
scene.render.resolution_x, scene.render.resolution_y = 1400, 1050
scene.view_settings.view_transform = "Standard"
scene.render.filepath = picture
bpy.ops.render.render(write_still=True)
