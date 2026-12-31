"""The numbers of the Unity test: what a person typed into Godot fits together, and the measuring notices when something is wrong."""

import contextlib
import importlib
import importlib.util
import io
import json
import math
import pathlib
import re
import struct
import sys
import tarfile
import tempfile
import tomllib
import unittest
import unittest.mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT)]

from tried.unity import chain, gait  # noqa: E402

# The measuring and the sounds need libraries that only the virtual machine has, and robot.py runs inside Blender.
NUMPY = importlib.util.find_spec("numpy") is not None
numpy = importlib.import_module("numpy") if NUMPY else unittest.mock.MagicMock()
BLENDER = unittest.mock.MagicMock()
with unittest.mock.patch.dict(sys.modules, cv2=unittest.mock.MagicMock(), numpy=numpy, bpy=BLENDER):
    from tried.unity import check, robot, sounds  # noqa: E402

ARTICLE = (ROOT / "blog/unity.md").read_text(encoding="utf-8")
MEASURED = tomllib.loads((ROOT / "tried/unity/measured.toml").read_text(encoding="utf-8"))
STEPS = (ROOT / "tried/unity/godot.sh").read_text(encoding="utf-8")
FIRST = (ROOT / "tried/unity/godot-first.sh").read_text(encoding="utf-8")

needs_numpy = unittest.skipUnless(NUMPY, "needs numpy, which the virtual machine has")


class Numbers(unittest.TestCase):
    def test_each_plank_begins_where_the_last_one_ends(self):
        planks = [(y, z, math.radians(-angle)) for y, z, angle in chain.planks(14, 0.45, 6.14)]
        ends = [(y - math.sin(a) * 0.225, z - math.cos(a) * 0.225, y + math.sin(a) * 0.225, z + math.cos(a) * 0.225) for y, z, a in planks]
        for (_, _, y, z), (then_y, then_z, _, _) in zip(ends, ends[1:]):
            self.assertAlmostEqual(math.hypot(y - then_y, z - then_z), 0, 9)
        for found, right in zip(ends[0][:2] + ends[-1][2:], (0, -3.07, 0, 3.07)):  # and the bridge reaches from one post to the other
            self.assertAlmostEqual(found, right, 6)
        self.assertLess(min(y for y, _, _ in planks), -0.5)

    def test_a_foot_on_the_ground_moves_back_as_fast_as_the_robot_moves_on(self):
        for name, (step, lift, *_) in gait.GAITS.items():
            places = [gait.foot(part / 100, step, lift) for part in range(51)]
            self.assertEqual({up for up, _, _ in places}, {0})
            for (_, ahead, _), (_, then, _) in zip(places, places[1:]):
                self.assertAlmostEqual((ahead - then) / (gait.LONG / 100), gait.speed(name), 9)

    def test_a_movement_ends_as_it_began(self):
        for name in gait.GAITS:
            rows = {}
            for node, when, kind, *numbers in gait.rows(name):
                rows.setdefault((node, kind), {})[when] = numbers
            for (node, kind), at in rows.items():
                if len(at) > 1 and node != "Key":  # the key in its back makes half a turn, and looks the same then
                    self.assertEqual(at[0], at[gait.LONG], (name, node, kind))

    def test_the_road_is_as_long_as_the_speed_says(self):
        road = gait.road()
        way = sum((then - now) * (pace + next_pace) / 2 for (now, pace, _), (then, next_pace, _) in zip(road, road[1:]))
        self.assertAlmostEqual(road[-1][2], 8, 3)
        self.assertAlmostEqual(way, 8, 2)
        self.assertEqual((road[0][1], road[-1][1], max(pace for _, pace, _ in road)), (0, 0, gait.speed("run")))


class Robot(unittest.TestCase):
    def test_the_file_has_47_parts_and_only_triangles(self):
        with tarfile.open(ROOT / "tried/unity/robot.tar.xz") as packed:
            data = packed.extractfile(next(file for file in packed if file.name.endswith("robot.glb"))).read()
        said = json.loads(data[20: 20 + struct.unpack_from("<I", data, 12)[0]])
        self.assertEqual(sum("mesh" in node for node in said["nodes"]), 47)
        self.assertEqual({piece.get("mode", 4) for mesh in said["meshes"] for piece in mesh["primitives"]}, {4})  # 4 is triangles

    def test_blender_is_asked_to_turn_the_parts_upright_before_it_saves(self):
        BLENDER.reset_mock()
        robot.save("robot.obj", "robot.glb")
        asked = [name for name, _, _ in BLENDER.mock_calls]
        self.assertLess(asked.index("ops.wm.obj_import"), asked.index("ops.object.transform_apply"))
        self.assertLess(asked.index("ops.object.transform_apply"), asked.index("ops.export_scene.gltf"))
        BLENDER.ops.export_scene.gltf.assert_called_once_with(filepath="robot.glb", export_format="GLB")


@needs_numpy
class Measuring(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)
        for name in ("GAME", "OUT"):
            patch = unittest.mock.patch.object(check, name, self.folder)
            patch.start()
            self.addCleanup(patch.stop)

    def said(self, what, code=None):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            if code is None:
                what()
            else:
                with self.assertRaises(SystemExit) as end:
                    what()
                self.assertEqual(end.exception.code, code)
        return out.getvalue()

    def test_a_part_stands_where_its_parents_put_it(self):
        (self.folder / "x.tscn").write_text('[node name="Top" type="Node3D"]\n[node name="Arm" type="Node3D" parent="."]\n'
                                            'transform = Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, 5, 0, 0)\n[node name="Hand" type="CSGBox3D" parent="Arm"]\n'
                                            'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 2, 0, 0)\nsize = Vector3(2, 4, 6)\n')
        nodes = check.scene("x")
        self.assertEqual([round(number, 6) for number in nodes["Arm/Hand"]["at"][:3, 3].tolist()], [5, 0, -2])
        [(_, half)] = check.blocks(nodes, "Hand")
        self.assertEqual(half.tolist(), [1, 2, 3])

    def test_the_way_to_a_wall_is_less_than_nothing_inside_it(self):
        far = check.away(numpy.array([[4, 0, 0], [0, 0, 0], [4, 9, 0]]), [(numpy.eye(4), numpy.array([1, 2, 3]))])
        self.assertEqual(far.round(3).tolist(), [3, -1, round(math.hypot(3, 7), 3)])

    def test_a_log_that_was_cut_off_loses_only_its_last_step(self):
        line = "{} {} [X: (1.0, 0.0, 0.0), Y: (0.0, 1.0, 0.0), Z: (0.0, 0.0, 1.0), O: ({}, 0.0, 0.0)]\n"
        (self.folder / "Way.txt").write_text(line.format(1, "Hero", 1) + line.format(1, "Rusty", 2) + line.format(2, "Hero", 3) + line.format(2, "Rusty", 4) +
                                             line.format(3, "Hero", 5) + line.format(3, "Rusty", 6)[:40])
        steps, _, at = check.log("Way")["Rusty"]
        self.assertEqual((steps.tolist(), at[:, 0].tolist()), ([1, 2], [2, 4]))

    def test_a_number_that_lost_a_letter_is_found(self):
        (self.folder / "x.tscn").write_text("transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 5, 2)\n")
        for typed, code in (("position 0 1.15 2", 1), ("position 0 5 2", 0)):
            (self.folder / "typed.txt").write_text(typed + "\n")
            with unittest.mock.patch.object(check.pathlib.Path, "home", return_value=self.folder):
                self.assertIn("none" if code == 0 else "position 0 1.15 2", self.said(check.typed, code))

    def test_a_map_that_is_shut_in_the_middle_is_noticed(self):
        maze = "vertices = PackedVector3Array({})\npolygons = [{}]\n"
        square = "-5, 0, {0}, 5, 0, {0}, 5, 0, {1}, -5, 0, {1}"
        (self.folder / "maze.tscn").write_text(maze.format(square.format(-5, 5), "PackedInt32Array(0, 1, 2, 3)"))
        self.assertIn("goes through the middle", self.said(check.ways, 0))
        (self.folder / "maze.tscn").write_text(maze.format(square.format(-5, -0.75) + ", " + square.format(0.75, 5),
                                                           "PackedInt32Array(0, 1, 2, 3), PackedInt32Array(4, 5, 6, 7)"))
        self.assertIn("shut from -0.7 to 0.7", self.said(check.ways, 1))

    def test_what_the_camera_looks_at_is_in_the_middle_of_the_picture(self):
        self.assertEqual(check.see((0, 1, -5), (0, 1, 0), 0, 42, (960, 1440)), (720, 480))
        self.assertAlmostEqual(check.see((0, 1 + 5 * math.tan(math.radians(21)), -5), (0, 1, 0), 0, 42, (960, 1440))[1], 0)

    def test_a_quarter_turn_has_90_degrees(self):
        flat, turned = numpy.eye(3)[None], numpy.array([[[0.0, 0, 1], [0, 1, 0], [-1, 0, 0]]])
        self.assertAlmostEqual(check.turned(flat, turned * 2)[0], 90)  # and a size of two doesn't matter

    def test_a_sound_is_found_where_it_was_put(self):
        (self.folder / "sounds").mkdir()
        with unittest.mock.patch.object(sys, "argv", ["sounds.py", str(self.folder / "sounds")]):
            sounds.save("cog", sounds.cog(), 0.6)
            sounds.save("rain", sounds.noise(0.5, 1800, 9000), 0.3, repeats=True)
        tones, rate = check.sound(self.folder / "sounds/cog.wav")
        self.assertEqual((rate, round(abs(tones).max(), 2)), (44100, 0.6))
        self.assertIn(b"smpl", (self.folder / "sounds/rain.wav").read_bytes())
        long = numpy.zeros(4 * rate)
        long[2 * rate: 2 * rate + len(tones)] = tones
        [(at, same)] = check.heard(long, rate, "cog", 1)
        self.assertEqual((round(at, 3), round(same, 3)), (2, 1))


class Article(unittest.TestCase):
    def test_the_article_says_what_was_measured(self):
        bridge, game, light = (MEASURED[key] for key in ("bridge", "game", "light"))
        self.assertEqual((round(bridge["widest_hinge_mm"]["first_try"]), round(bridge["widest_hinge_mm"]["now"])), (29, 15))
        for words in (f"All {MEASURED['robot']['parts']} parts of the robot", f"Its {bridge['planks']} planks hang from {bridge['hinges']} hinges",
                      f"by less than {math.ceil(MEASURED['moves']['foot_slides_at_most_hundredths_of_a_step'])} hundredths of a step",
                      f"In all it ran {MEASURED['chase']['rusty_runs_m']:.0f} metres", "opened by almost 3 centimetres", "opens by more than 1.5 centimetres",
                      f"{bridge['steps_a_second']['first_try']} times a second", f"does so {bridge['steps_a_second']['now']} times",
                      f"falls {MEASURED['rain']['a_drop_falls_in_one_picture_cm']} centimetres", "It took four tries",
                      f"{light['almost_black_of_100_points']['before']} of 100 points", f"has {game['linux_mb']:.0f} MB, and the web page {game['web_page_mb']:.0f}.",
                      f"in {game['minutes_to_draw_the_film']} minutes", f"The whole game in {MEASURED['film']['seconds']:.0f} seconds"):
            self.assertIn(words, ARTICLE)

    def test_the_lines_of_code_are_the_ones_that_were_typed(self):
        typed = {name: sum(bool(line.strip()) for line in text.splitlines()) for name, _, text in re.findall(r"script (\w+\.gd) <<'(\w)'\n(.*?)^\2$", STEPS, re.S | re.M)}
        lines = MEASURED["game"]["lines_of_code"]
        self.assertEqual({name: typed[name] for name in lines}, lines)
        self.assertIn(f"{sum(lines.values())} short lines of code", ARTICLE)
        self.assertIn(f"Our {sum(lines.values())} lines are GDScript", ARTICLE)

    def test_the_first_job_is_the_one_that_we_did(self):
        job = ARTICLE.partition("## A first job for tonight")[2].partition("\n## ")[0]
        self.assertEqual(set(re.findall(r'"(\w+)"', job.partition("- **Begin.**")[2].partition("![")[0])), set(re.findall(r"make (\w+);", FIRST)))
        ball = MEASURED["first"]["ball"]
        for words, typed in (("the x and the z of Size to 20", " 244 20;"), ("Azimuth to 150", " 150;"), (f"Mass to {ball['mass']}", " 214 20;"),
                             (f"z of Velocity to {ball['velocity']}", f" 434 {ball['velocity']};"),
                             ("Position to 2, 3 and 9", " 846 2; put 1458 846 3; put 1545 846 9"),
                             (f"Set Radius to {ball['radius']} and Height to {ball['height']}", " 464 1; put 1490 495 2")):
            self.assertIn(words, job)
            self.assertIn(typed, FIRST)

    def test_the_captions_name_a_sound_when_it_can_be_heard(self):
        film = MEASURED["film"]
        said = re.findall(r"00:00:([\d.]+) --> 00:00:([\d.]+)\n(.+)", (ROOT / "site/public/blog/unity/film.vtt").read_text(encoding="utf-8"))
        times = [(float(start), float(end)) for start, end, _ in said]
        self.assertTrue(all(start < end for start, end in times))
        self.assertTrue(all(end <= then for (_, end), (then, _) in zip(times, times[1:])))
        self.assertLessEqual(times[-1][1], film["seconds"])
        for start, (heard, _) in zip([*film["cogs"], film["last_tune"]], [time for time, words in zip(times, said) if "Ding" in words[2] or "tune" in words[2]], strict=True):
            self.assertAlmostEqual(start, heard, delta=0.1)


if __name__ == "__main__":
    unittest.main()
