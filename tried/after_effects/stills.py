"""Draws the pictures of blog/after-effects.md that aren't in the film: with something taken away again that we changed on the way.

    blender -b --factory-startup --python-exit-code 1 -P stills.py -- WORK grade|hinge 58,334 [samples=768] [size=100]

grade: the night without the change of colours at the end. hinge: the arms where they were at first. They land in WORK/grade and WORK/hinge."""

import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import scene  # noqa: E402


def no_grade(change=scene.setting):
    def setting(*words):
        change(*words)
        bpy.context.scene.compositing_node_group.nodes["grade"].inputs[0].default_value = 0
    scene.setting = setting


def old_hinge(change=scene.Workshop.build):
    def build(self):
        change(self)
        for side, x in (("L", 0.40), ("R", -0.40)):
            self.arm[side].location.x = x
    scene.Workshop.build = build


if __name__ == "__main__":
    work, what, which, *options = sys.argv[sys.argv.index("--") + 1:]
    {"grade": no_grade, "hinge": old_hinge}[what]()
    scene.main(work, which, {"to": what, **dict(word.split("=", 1) for word in options)})
