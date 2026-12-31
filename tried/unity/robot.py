"""Saves our robot from the Maya test as .glb, with Blender. Godot's manual recommends that format, and it only has triangles.

    blender -b --factory-startup --python robot.py -- robot.obj robot.glb
"""
import sys

import bpy


def save(source, target):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.obj_import(filepath=source)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    bpy.ops.export_scene.gltf(filepath=target, export_format="GLB")


if __name__ == "__main__":
    save(*sys.argv[-2:])
