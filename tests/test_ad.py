"""The commercial for After Effects: its plan fits together, its numbers are what the plan asked for, and the measuring notices a mistake."""

import importlib
import importlib.util
import math
import pathlib
import sys
import tomllib
import unittest
import unittest.mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
FOLDER = ROOT / "tried/after-effects"


def load(name):
    spec = importlib.util.spec_from_file_location(f"ad_{name}", FOLDER / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The measuring needs numpy, which Blender brings along.
NUMPY = importlib.util.find_spec("numpy") is not None
numpy = importlib.import_module("numpy") if NUMPY else unittest.mock.MagicMock()
plan = load("plan")
with unittest.mock.patch.dict(sys.modules, numpy=numpy, plan=plan), unittest.mock.patch.object(sys, "path", list(sys.path)):
    check = load("check")

ARTICLE = (ROOT / "blog/after-effects.md").read_text(encoding="utf-8")
ASKED = {step["id"]: step["done"] for step in tomllib.loads((ROOT / "tried/after-effects.toml").read_text(encoding="utf-8"))["steps"]}
MEASURED = tomllib.loads((FOLDER / "measured.toml").read_text(encoding="utf-8"))

needs_numpy = unittest.skipUnless(NUMPY, "needs numpy, which Blender has")


class Plan(unittest.TestCase):
    def test_the_label_goes_once_around_the_can(self):
        self.assertAlmostEqual(plan.CAN["label_mm"][0], math.pi * plan.CAN["across_mm"], 2)

    def test_the_scenes_follow_each_other_without_a_gap(self):
        ends = [last for _, last in plan.SCENES.values()]
        self.assertEqual([first for first, _ in plan.SCENES.values()], [1, *(last + 1 for last in ends[:-1])])
        self.assertEqual(ends[-1], plan.LAST)

    def test_the_drop_falls_as_everything_falls_only_ten_times_slower(self):
        self.assertEqual(plan.fallen(plan.DROP["falls"]), 0)
        lowest = [plan.DROP["radius_mm"] * 2.26 + 9810 / 2 * ((picture - plan.DROP["falls"]) / plan.RATE / plan.DROP["slower"]) ** 2
                  for picture in (plan.lands() - 1, plan.lands())]  # its lower end, below the spout: the drop hangs there before it falls
        self.assertLess(lowest[0], plan.SPOUT_ABOVE * 10)
        self.assertGreaterEqual(lowest[1], plan.SPOUT_ABOVE * 10)  # 4 centimetres lower is the shoulder

    def test_the_rusty_arm_moves_in_jerks_and_the_oiled_one_in_one_go(self):
        rusty = [plan.arm(picture) for picture in range(1, 85)]
        starts = [n for n in range(1, 83) if rusty[n + 1] > rusty[n] and rusty[n] == rusty[n - 1]]
        self.assertEqual(len(starts), len(plan.JERKS))
        self.assertEqual(rusty[-1], plan.STUCK)
        first, last = plan.UP[0]
        oiled = [plan.arm(picture) for picture in range(first, last + 1)]
        self.assertEqual(oiled, sorted(set(oiled)))

    def test_the_last_cut_is_on_a_beat(self):
        self.assertEqual((plan.CUTS[-1] - 1 - plan.UP[0][1] + 1) % plan.BEAT, 0)


class Numbers(unittest.TestCase):
    """What came out is what the plan had asked for before anything was drawn, and the article says the same."""

    def test_what_was_asked_came_out(self):
        can, act, drop, light, words, sound, film = (MEASURED[key] for key in ("can", "act", "drop", "light", "words", "sound", "film"))
        for found, right in zip(can["label_mm"], plan.CAN["label_mm"]):
            self.assertAlmostEqual(found, right, delta=0.02)
        self.assertLessEqual(can["label_ends_apart_mm"], 0.1)
        self.assertLessEqual(abs(can["holds_ml"] / plan.CAN["says_ml"] - 1), 1 / 20)
        self.assertEqual(can["open_edges"], 0)
        self.assertGreaterEqual(act["jerks"], 4)
        self.assertGreater(act["hand_over_the_head_mm"], 0)
        self.assertGreater(act["hand_below_the_shoulder_when_stuck_mm"], 0)
        self.assertEqual(act["pictures_with_an_arm_in_something"], 0)
        self.assertLessEqual(drop["off_mm_at_most"], 0.5)
        self.assertEqual(drop["not_found_in_pictures"], [])
        self.assertLessEqual(drop["in_the_scene_off_mm_at_most"], 0.5)  # also in the picture where its light hides where it ends
        self.assertEqual(list(drop["ends_in_its_light"]), [str(plan.lands() - 1)])
        self.assertGreaterEqual(light["blue_to_red_before_at_least"], 1.25)
        self.assertGreaterEqual(light["red_to_blue_after_at_least"], 1.25)
        self.assertLessEqual(light["white_of_100_at_most"], 1)
        self.assertLessEqual(light["black_of_100_at_most"], 5)
        self.assertGreaterEqual((plan.LAST - plan.WORDS_STAND + 1) / plan.RATE, 1.5)
        self.assertTrue(-18 <= sound["loudness_lufs"] <= -14)
        self.assertLessEqual(sound["peak_db"], -1)
        self.assertLessEqual(max(map(abs, sound["late_in_pictures"].values())), 1)
        self.assertEqual((film["pictures"], film["size"], film["rate"], film["cuts"]), (360, [1920, 1080], 24, plan.CUTS))
        self.assertGreaterEqual(min(film["like_the_best_db"].values()), 38)
        self.assertLessEqual(film["megabytes"], 8)
        for word in ("JOINT", "OIL"):
            self.assertIn(word, words["read_at_the_end"])

    def test_the_article_says_what_was_measured(self):
        can, drop, light, film = (MEASURED[key] for key in ("can", "drop", "light", "film"))
        for words in (f"never more than {drop['off_mm_at_most']} millimetres from", f"in the {plan.lands() - plan.DROP['falls']} pictures before it lands", f"is {plan.CAN['label_mm'][0]} millimetres long", f"it holds {can['holds_ml']:.0f}", f"It's {plan.CAN['across_mm']} millimetres wide",
                      f"promises {plan.CAN['says_ml']} millilitres", f"we got {light['with_blue_light_only'][0]} to {light['with_blue_light_only'][1]} percent more",
                      f"needed {film['said_in_the_article']} to draw 15 seconds", f"in all {film['pictures']} pictures"):
            self.assertIn(words, ARTICLE)
        for gap in ("OFF", "HOURS"):
            self.assertNotIn(f" {gap} ", ARTICLE)

    def test_the_lines_of_the_program_are_counted(self):
        lines = sum(len((FOLDER / f"{name}.py").read_text(encoding="utf-8").splitlines()) for name in MEASURED["program"]["files"])
        self.assertEqual(lines, MEASURED["program"]["lines"])
        self.assertIn(f"about {round(lines, -2):,} lines", ARTICLE)

    def test_the_plan_is_the_one_from_before(self):
        self.assertEqual(set(ASKED), {"label", "can", "act", "drop", "light", "words", "sound", "film"})
        self.assertIn("at least 38 dB", ASKED["film"])
        self.assertIn("within half a millimetre", ASKED["drop"])


@needs_numpy
class Measuring(unittest.TestCase):
    def sound(self, start, pitch=800):
        time = numpy.arange(check.RATE) / check.RATE
        return numpy.where(time >= start, numpy.sin(2 * math.pi * pitch * time), 0) + numpy.random.default_rng(1).normal(0, 0.003, len(time))

    def test_it_finds_when_a_sound_begins(self):
        for start in (0.5, 0.54, 0.48):
            self.assertAlmostEqual(check.starts(self.sound(start), 0.5, 300, 3000), start, delta=0.006)
        for wrong in (0.44, 0.57):  # more than one picture away from where it should be
            self.assertGreater(abs(check.starts(self.sound(wrong), 0.5, 300, 3000) - 0.5), 1 / plan.RATE)

    def drop(self, picture, wrong=0):
        """A yellow ball on dark, where gravity has it, and `wrong` millimetres lower."""
        full, line = numpy.full((1080, 1920, 3), 20.0), [900, 300, 900, 700]
        lowest = 300 + (plan.fallen(picture) + wrong + plan.DROP["radius_mm"] * 2.26) * 10
        across, down = numpy.meshgrid(numpy.arange(1920), numpy.arange(1080))
        full[(across - 900) ** 2 + (down - lowest + 36) ** 2 <= 36 ** 2] = (230, 150, 20)
        return check.drop_off(full, line, picture)

    def test_it_finds_a_drop_that_is_too_low(self):
        for picture in (178, 186, 192):
            self.assertAlmostEqual(self.drop(picture), 0, delta=0.15)
            self.assertAlmostEqual(self.drop(picture, 0.8), 0.8, delta=0.15)

    def test_a_drop_that_is_not_there_is_said(self):
        self.assertIsNone(check.drop_off(numpy.full((1080, 1920, 3), 20.0), [900, 300, 900, 700], 180))


if __name__ == "__main__":
    unittest.main()
