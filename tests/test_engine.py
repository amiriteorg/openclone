"""The steam engine of the SolidWorks article: the file that people can take is the engine of the plan, the measuring counts right,
the steps click on the right name, and the article says what was measured."""

import contextlib
import importlib
import importlib.util
import io
import math
import pathlib
import sys
import tempfile
import tomllib
import unittest
import unittest.mock
import xml.etree.ElementTree as xml
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tried.solidworks import plan  # noqa: E402

# The measuring needs two libraries that only the virtual machine has. The tests use what does without them.
NUMPY = importlib.util.find_spec("numpy") is not None
SEES = NUMPY and all(map(importlib.util.find_spec, ("cv2", "PIL"))) and pathlib.Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf").exists()
np = importlib.import_module("numpy") if NUMPY else unittest.mock.MagicMock()
with unittest.mock.patch.dict(sys.modules, cv2=unittest.mock.MagicMock(), numpy=np, plan=plan):
    from tried.solidworks import check  # noqa: E402

PUBLIC = ROOT / "site/public/blog/solidworks"
MEASURED = tomllib.loads((ROOT / "tried/solidworks/measured.toml").read_text(encoding="utf-8"))
ARTICLE = (ROOT / "blog/solidworks.md").read_text(encoding="utf-8")


class Plan(unittest.TestCase):
    def test_the_two_mistakes_are_as_large_as_the_plan_says(self):
        # Counted in small steps, instead of by the formula.
        wide, deep = plan.WRONG_WHEEL / 2, .001
        slices = sum(2 * math.sqrt(wide ** 2 - (plan.SHAFT + (n + .5) * deep) ** 2) for n in range(round((wide - plan.SHAFT) / deep)))
        self.assertAlmostEqual(slices * deep * plan.WIDTH, plan.wheel_in_base(), delta=.01)
        self.assertEqual((plan.wheel_in_base(plan.WHEEL), plan.piston_in_end(plan.CROWN)), (0, 0))

    def test_the_steam_holes_meet_the_hole_of_the_cylinder_when_it_leans(self):
        for crank in (plan.CRANK, plan.LONGER):
            lean = math.radians(plan.lean(crank))
            side, high = plan.ports(crank)
            self.assertAlmostEqual(side, plan.PORT * math.sin(lean))
            self.assertAlmostEqual(high, plan.SHAFT + plan.REACH + plan.PORT * math.cos(lean))


class Engine(unittest.TestCase):
    """The file that people can take."""
    def setUp(self):
        with zipfile.ZipFile(PUBLIC / "engine.FCStd") as box:
            self.inside = {name: box.read(name) for name in box.namelist()}
        self.tree = xml.fromstring(self.inside["Document.xml"])

    def test_it_has_the_six_numbers_of_the_plan(self):
        numbers = next(thing for thing in self.tree.find("ObjectData") if thing.get("name") == "VarSet")
        found = {part.get("name"): float(part[0].get("value")) for part in numbers.iter("Property") if part.get("type") == "App::PropertyLength"}
        self.assertEqual(found, {"crank": plan.CRANK, "reach": plan.REACH, "shaft": plan.SHAFT, "port": plan.PORT, "crown": plan.CROWN, "wheel": plan.WHEEL})

    def test_anybody_may_use_it(self):
        said = {part.get("name"): part[0].get("value") for part in self.tree.find("Properties") if len(part)}
        self.assertEqual(said["License"], "Public Domain")

    def test_the_files_to_take_do_not_say_where_they_were_made(self):
        for name, data in {**self.inside, "frame.pdf": (PUBLIC / "frame.pdf").read_bytes()}.items():
            with self.subTest(name):
                self.assertNotRegex(data, rb"/home/|/Users/|file:")


@unittest.skipUnless(NUMPY, "needs numpy, which the virtual machine has")
class Measuring(unittest.TestCase):
    def test_the_machine_is_followed_around_a_corner(self):
        # A slot of 10 by 10 with one round corner of 2, and then a hole.
        text = "G21 (millimetres)\nT2 M6\nG0 X0 Y0 Z5\nG1 Z-1\nG1 X8\nG3 X10 Y2 I0 J2\nG1 Y10\nG0 Z5\nT3 M6\nG0 X4 Y4\nG81 X4 Y4 Z-9 R1\n"
        with tempfile.TemporaryDirectory() as folder, unittest.mock.patch.object(check, "OUT", pathlib.Path(folder)):
            (pathlib.Path(folder) / "one.nc").write_text(text, encoding="utf-8")
            moves, holes = check.machine("one.nc")
        self.assertEqual([(tool, how) for tool, how, *_ in moves], [(2, "fast"), (2, "cut"), (2, "cut"), (2, "cut"), (2, "cut"), (2, "fast"), (3, "fast")])
        corner = moves[3][4]
        self.assertTrue(np.allclose(np.hypot(corner[:, 0] - 8, corner[:, 1] - 2), 2))
        self.assertLess(corner[:, 1].min(), .001)       # around the outside, not across
        self.assertEqual([(tool, *to) for tool, to in holes], [(3, 4, 4, -9)])

    def test_how_far_a_point_is_from_the_outline(self):
        top = plan.SHAFT + plan.REACH
        spots = np.array([[23, 30], [0, -3], [0, top + 23], [20, 10], [0, 20], [23, -4]])
        self.assertTrue(np.allclose(check.to_outline(spots), [3, 3, 3, 0, -20, 5]))

    def test_a_solid_is_weighed_and_its_middle_found(self):
        points = np.array([[0, 0, 0], [4, 0, 0], [0, 4, 0], [0, 0, 4]], float)
        solid = points, np.array([[0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3]])
        self.assertAlmostEqual(check.volume(solid), 64 / 6)
        self.assertTrue(np.allclose(check.middle(solid), 1))
        self.assertTrue(check.closed(solid))
        self.assertFalse(check.closed((points, solid[1][:3])))


@unittest.skipUnless(SEES, "needs OpenCV, Pillow and the font of the virtual machine")
class Where(unittest.TestCase):
    """The names in FreeCAD's list on the left."""
    def setUp(self):
        from PIL import Image, ImageDraw, ImageFont
        from tried.solidworks import where
        self.where = where
        image = Image.new("L", (where.WIDE, where.TALL), 32)
        draw = ImageDraw.Draw(image)
        self.rows = {"Common001": 60, "Crank001": 80, "Common": 100, "Piston001": 120}
        for name, y in self.rows.items():
            draw.text((83, y), name, 230, ImageFont.truetype(where.FONT % ("-Bold" if name == "Crank001" else ""), 13), anchor="lm")
        draw.text((150, 700), "Wheel001", 230, ImageFont.truetype(where.FONT % "", 13), anchor="lm")      # in the panel below the list
        self.list = np.array(image)

    def test_it_finds_the_row_of_a_name(self):
        for name, y in self.rows.items():
            with self.subTest(name), unittest.mock.patch.object(self.where, "look", return_value=self.list), contextlib.redirect_stdout(io.StringIO()) as said:
                self.where.main(name)
                across, down = map(int, said.getvalue().split())
                self.assertAlmostEqual(down, self.where.TOP + y, delta=4)       # rows are 20 apart
                self.assertGreater(across, 83)

    def test_it_stops_when_the_name_is_not_in_the_list(self):
        for name in ("Cylinder001", "Wheel001"):
            with self.subTest(name), unittest.mock.patch.object(self.where, "look", return_value=self.list), self.assertRaises(SystemExit):
                self.where.main(name)


class Article(unittest.TestCase):
    def test_the_article_says_what_was_measured(self):
        motion, clash, strength, drawing = (MEASURED[key] for key in ("motion", "clash", "strength", "drawing"))
        self.assertLess(motion["farthest_from_plan_mm"], .002)
        self.assertIn("no part was more than 0.002 millimetres", ARTICLE)
        for words in (f"{clash['wheel_in_base_mm3']} cubic millimetres", f"our plan said {plan.wheel_in_base():.1f}",
                      f"bends {strength['bends_mm']} millimetres", f"says {plan.bends():.3f}", f"is {drawing['wide_on_paper_mm']} millimetres wide"):
            self.assertIn(words, ARTICLE)
        self.assertEqual(drawing["measures"], 11)

    def test_everything_came_out_as_planned(self):
        steps = tomllib.loads((ROOT / "tried/solidworks.toml").read_text(encoding="utf-8"))["steps"]
        self.assertEqual({step["id"] for step in steps}, {key for key, part in MEASURED.items() if isinstance(part, dict)})
        self.assertTrue(all(MEASURED[step["id"]]["came_out"] for step in steps))
        self.assertEqual(ARTICLE.count("\ntried = "), len(steps))


if __name__ == "__main__":
    unittest.main()
