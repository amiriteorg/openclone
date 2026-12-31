"""The badge of the Illustrator article: the file that people can take is the badge of the plan, the measuring counts right,
and the article says what was measured."""

import importlib
import importlib.util
import pathlib
import sys
import tomllib
import unittest
import unittest.mock
import xml.etree.ElementTree as xml

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tried/illustrator")]

from tried.illustrator import badge as plan  # noqa: E402

# The measuring needs two libraries that only the virtual machine has. The tests use what does without them.
NUMPY = importlib.util.find_spec("numpy") is not None
with unittest.mock.patch.dict(sys.modules, cv2=unittest.mock.MagicMock(), numpy=importlib.import_module("numpy") if NUMPY else unittest.mock.MagicMock()):
    from tried.illustrator import check, sketch  # noqa: E402

SVG = "{http://www.w3.org/2000/svg}"
MEASURED = tomllib.loads((ROOT / "tried/illustrator/measured.toml").read_text(encoding="utf-8"))
ARTICLE = (ROOT / "blog/illustrator.md").read_text(encoding="utf-8")


class Here:
    """A place on the page that moves nothing, instead of a matrix."""
    def __matmul__(self, spot):
        return spot


class Badge(unittest.TestCase):
    def setUp(self):
        self.root = xml.parse(ROOT / "site/public/blog/illustrator/badge-to-edit.svg").getroot()
        self.shown = xml.parse(ROOT / "site/public/blog/illustrator/badge.svg").getroot()

    def test_every_circle_and_rectangle_is_where_the_plan_has_it(self):
        self.assertEqual((self.root.get("viewBox"), self.root.get("width")), ("0 0 100 100", "100mm"))
        drawn = [part for part in self.root.iter() if part.tag in (SVG + "circle", SVG + "rect") and not part.get("transform")]
        def has(names, wanted):
            return any(all(abs(float(part.get(name, 0)) - value) < .01 for name, value in zip(names, wanted, strict=True)) for part in drawn)
        for name, wanted in plan.CIRCLES.items():
            self.assertTrue(has(("cx", "cy", "r"), wanted), name)
        for name, wanted in plan.RECTANGLES.items():
            # The body was cut along the ring, and the mouth has its holes, so those two are paths now.
            self.assertEqual(has(("x", "y", "width", "height", "rx"), wanted), name not in ("body", "mouth"), name)

    def test_the_words_can_be_typed_again_and_the_rays_are_copies_of_one(self):
        texts = [text for text in self.root.iter(SVG + "text") if text.find(f".//{SVG}textPath") is not None]
        self.assertEqual([" ".join("".join(text.itertext()).split()) for text in texts], ["TIN ROBOT REPAIR", "OPEN ALL NIGHT"])
        copies = [part.get("{http://www.w3.org/1999/xlink}href") for part in self.root.iter(SVG + "use")]
        self.assertEqual((len(copies), len(set(copies))), (plan.RAYS / 2 - 1, 1))  # two rays, opposite each other, are one shape

    def test_the_badge_that_people_see_needs_no_font(self):
        # A browser draws no words on a circle, and few people have the font. The file with text showed an empty ring.
        self.assertEqual([part.tag for part in self.shown.iter() if part.tag in (SVG + "text", SVG + "textPath")], [])
        letters = [part for part in self.shown.iter(SVG + "path") if part.get("aria-label")]
        self.assertEqual([" ".join(part.get("aria-label").split()) for part in letters], ["TIN ROBOT REPAIR", "OPEN ALL NIGHT"])
        self.assertTrue(all(check.nodes(part.get("d")) > 100 for part in letters))

    def test_the_files_to_take_do_not_say_where_they_were_made(self):
        for name in ("badge.svg", "badge-to-edit.svg", "print.pdf", "poster.pdf"):
            self.assertNotRegex((ROOT / "site/public/blog/illustrator" / name).read_bytes(), rb"/home/|/Users/|file:")


class Measuring(unittest.TestCase):
    def test_every_point_of_a_path_is_counted_and_found(self):
        for path, spots in {
            "M 1 2 L 3 4 z": [(1, 2), (3, 4)],
            "m 1,2 3,4 -1,-1 z m 1 1 h 2 v -3 H 0 V 9": [(1, 2), (4, 6), (3, 5), (2, 3), (4, 3), (4, 0), (0, 0), (0, 9)],
            "M0 0C1 1 2 2 3 3c1 1 2 2 3 3": [(0, 0), (3, 3), (6, 6)],
            "M 5 5 A 35 35 0 0 0 7 8 a 1 1 0 0 1 1e0 -.5": [(5, 5), (7, 8), (8, 7.5)],
        }.items():
            with self.subTest(path):
                self.assertEqual([tuple(spot) for spot in check.points(path, Here())], spots)
                self.assertEqual(check.nodes(path), len(spots))

    def test_the_best_shape_counts_with_its_largest_difference(self):
        away, best = check.nearest((50, 50, 48), [("far", (50, 50, 46)), ("near", (50.25, 50, 48)), ("other", (9, 50, 1.5))])
        self.assertEqual((away, best), (.25, "near"))
        self.assertEqual(check.nearest((1, 1, 1), []), (float("inf"), None))

    @unittest.skipUnless(NUMPY, "needs numpy, which the virtual machine has")
    def test_the_sketch_follows_the_plan(self):
        x, y, r = plan.CIRCLES["ring"]
        for across, down in sketch.circle(x, y, r):
            self.assertAlmostEqual(((across - x) ** 2 + (down - y) ** 2) ** .5, r)
        for left, top, width, height, round_ in plan.RECTANGLES.values():
            line = sketch.rectangle(left, top, width, height, round_)
            ends = [line[:, 0].min(), line[:, 1].min(), line[:, 0].max(), line[:, 1].max()]
            for end, wanted in zip(ends, (left, top, left + width, top + height), strict=True):
                self.assertAlmostEqual(end, wanted, delta=.01)


class Article(unittest.TestCase):
    def test_the_article_says_what_was_measured(self):
        trace, drawn, pattern, sizes = (MEASURED[key] for key in ("trace", "badge", "pattern", "sizes"))
        for words in (f"more than {trace['farthest_from_plan_mm']} millimetres", f"the result has {trace['points']:,} points",
                      f"{trace['points_in_the_head']:,} points in the head", f"{drawn['points_in_the_head']} points.",
                      f"one eye has {trace['points_in_one_eye']} points", f"{pattern['linked_copies']} copies of a robot head and a cog"):
            self.assertIn(words, ARTICLE)
        wide = [[float(side) for side in size.split(" x ")] for size in sizes["pdf_mm"]]
        plan_ = [[float(side) for side in size.split(" x ")] for size in sizes["svg_mm"]]
        self.assertEqual(max(round(a - b, 1) for one, two in zip(wide, plan_, strict=True) for a, b in zip(one, two, strict=True)), .2)
        self.assertIn("up to 0.2 millimetres larger", ARTICLE)

    def test_everything_came_out_as_planned(self):
        steps = tomllib.loads((ROOT / "tried/illustrator.toml").read_text(encoding="utf-8"))["steps"]
        self.assertEqual({step["id"] for step in steps}, {key for key, part in MEASURED.items() if isinstance(part, dict)})
        self.assertTrue(all(MEASURED[step["id"]]["came_out"] for step in steps))
        self.assertEqual(ARTICLE.count("\ntried = "), len(steps))
        self.assertEqual([ink for ink, share in MEASURED["print"]["plates_percent"].items() if share], ["Dark green", "Mint", "Red"])


if __name__ == "__main__":
    unittest.main()
