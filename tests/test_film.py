"""The film of the Premiere article: its project file follows the plan, its captions say its words, the raw files are what the
plan says, and the article says what was measured."""

import json
import pathlib
import sys
import tempfile
import tomllib
import unittest
import unittest.mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tried/premiere")]

# These need libraries that only the virtual machine has. The tests use what does without them.
with unittest.mock.patch.dict(sys.modules, {name: unittest.mock.MagicMock() for name in ("numpy", "onnxruntime")}):
    from tried.premiere import check, clips, plan, voice  # noqa: E402

MEASURED = tomllib.loads((ROOT / "tried/premiere/measured.toml").read_text(encoding="utf-8"))
ARTICLE = (ROOT / "blog/premiere.md").read_text(encoding="utf-8")
PLACE = ROOT / "site/public/blog/premiere"


class Film(unittest.TestCase):
    def test_the_plan_adds_up_and_every_clip_is_long_enough(self):
        self.assertEqual((sum(cut["pictures"] for cut in plan.CUTS), plan.RAMP[1] - plan.RAMP[0]), (plan.PICTURES, 128))
        for cut in plan.CUTS:
            _, first, last, *_ = plan.RAW[cut["clip"]]
            self.assertLessEqual(cut["from"] + cut["pictures"] + (12 if cut.get("soft") else 0), last - first + 1, cut["clip"])

    def test_every_cut_in_the_project_file_is_on_the_picture_of_the_plan(self):
        rows, mixes = check.project_cuts(ROOT / "tried/premiere/film.kdenlive")
        shown = {row["file"]: row for row in rows if pathlib.PurePath(row["file"]).stem in plan.RAW}
        self.assertEqual(set(shown), {cut["clip"] + ".mp4" for cut in plan.CUTS})
        before = False
        for cut, start in zip(plan.CUTS, check.cut_starts()):
            row, early, late = shown[cut["clip"] + ".mp4"], 12 * before, 12 * cut.get("soft", False)  # a soft change is half a second on each side of the cut
            self.assertEqual((row["at"], row["from"], row["pictures"]), (start - early, cut["from"] - early, cut["pictures"] + early + late), cut["clip"])
            before = cut.get("soft", False)
        self.assertEqual([mix["from"] for mix in mixes], [start - 12 for cut, start in zip(plan.CUTS, check.cut_starts()[1:]) if cut.get("soft")])

    def test_the_captions_say_every_word_of_the_text_and_no_other(self):
        rows = check.captions(PLACE / "film.vtt")
        self.assertEqual([word for *_, words in rows for word in words], check.WORDS)
        times = [time for begin, end, _ in rows for time in (begin, end)]
        self.assertEqual(times, sorted(times))
        self.assertLess(times[-1], plan.PICTURES / plan.RATE)

    def test_what_kdenlive_heard_at_the_end_is_what_the_article_says(self):
        heard = " ".join(word for *_, words in check.captions(ROOT / "tried/premiere/captions-by-kdenlive.vtt") for word in words)
        said, made_up = heard[:heard.index("today. ") + 6], heard[heard.index("today. ") + 7:]
        said = [right for word in said.split() for right in check.ALSO_RIGHT.get(word.strip(".,"), [word])]
        plain = [[word.strip(".,:").lower() for word in words] for words in (said, check.WORDS)]
        self.assertEqual(*plain)  # "it had every word right"
        self.assertEqual(made_up, MEASURED["captions"]["made_up"])
        self.assertEqual(len(made_up.split()), MEASURED["captions"]["second"]["made_up"])
        self.assertIn(f'For the film above, it wrote: "{made_up}"', ARTICLE)
        self.assertIn(f'For the version before, it was: "{MEASURED["captions"]["made_up_before"][0]}"', ARTICLE)

    def test_the_words_that_a_cut_lets_through_are_counted(self):
        said = [{"word": word, "from": at, "to": at + 1, "sentence": 0, "slip": word == "webs"} for at, word in enumerate(("The", "webs", "are", "cities"))]
        rows = [{"file": "voice.wav", "at": 240, "from": 0, "pictures": 24}, {"file": "voice.wav", "at": 264, "from": 48, "pictures": 42},
                {"file": "music.mp3", "at": 0, "from": 0, "pictures": 999}]
        heard = check.spoken(rows, said)
        self.assertEqual([(word["word"], word["at"], word["cut_off"]) for word in heard], [("The", 10, 0), ("are", 11, 0), ("cities", 12, .25)])


class Raw(unittest.TestCase):
    def test_the_file_from_another_editor_has_the_cuts_of_the_plan(self):
        with tempfile.TemporaryDirectory() as folder:
            file = pathlib.Path(folder, "cuts.otio")
            clips.cuts(file, folder)
            track, = json.loads(file.read_text())["tracks"]["children"]
        ranges = [(clip["name"], clip["source_range"]["start_time"]["value"], clip["source_range"]["duration"]["value"]) for clip in track["children"]]
        self.assertEqual(ranges, [(cut["clip"], cut["from"], cut["pictures"]) for cut in plan.CUTS])

    def test_each_word_of_the_voice_has_its_own_time(self):
        def times(sounds, steps, loud):
            return [[begin // voice.STEP, end // voice.STEP] for begin, end in voice.spans(sounds, steps, loud)]
        # two steps of quiet, "ðə" for 2 and 1, a space of 1, "wɛb" for 1, 3 and 2, the full stop for 4, and one more
        steps = [2, 2, 1, 1, 1, 3, 2, 4, 1]
        self.assertEqual(times("ðə wɛb.", steps, [False] * 2 + [True] * 10 + [False] * 5), [[2, 5], [6, 12]])
        self.assertEqual(times("ðə wɛb.", steps, [False] * 2 + [True] * 13 + [False] * 2), [[2, 5], [6, 15]])  # the "b" can be heard in the full stop
        self.assertEqual(times("ðə wɛb.", steps, [True] * 5 + [False] * 12), [[2, 5], [6, 12]])                # a quiet word doesn't get shorter
        with self.assertRaises(SystemExit):  # a sound without a time must not move the times of all the others
            voice.spans("ðə wɛb.", steps[:-1], [True] * 16)

    def test_the_sounds_of_the_voice_are_as_many_words_as_the_text(self):
        for line in plan.SAID:
            for text, sounds in (("text", "sounds"), ("slip", "slip_sounds")):
                self.assertEqual(len(line.get(text, "").split()), len(line.get(sounds, "").split()), line)


class Article(unittest.TestCase):
    def test_the_article_says_what_was_measured(self):
        bits, black = MEASURED["ten-bit"], MEASURED["black"]
        for words in (f"Kdenlive, preset ProRes HQ: {bits['kdenlive_steps']['ProRes HQ']} of 128 steps left",
                      f"the same preset: all {bits['shotcut_steps']['ProRes HQ']}", f"only {bits['shotcut_as_it_is_set_at_first']['ProRes HQ']} steps left",
                      f"hum and hiss {MEASURED['clean']['second']['hum_and_hiss_quieter_db']:.0f} decibels quieter",
                      f"by {MEASURED['lower']['second']['quieter_db']} under the voice"):
            self.assertIn(words, ARTICLE)
        kept = {name: bits["kdenlive_steps"][name] for name in ("ProRes 444", "x264-high10", "ProRes HQ", "DNxHR-HQ")}
        self.assertEqual(kept, {"ProRes 444": 128, "x264-high10": 126, "ProRes HQ": 32, "DNxHR-HQ": 32})
        self.assertIn("ProRes 444 and x264-high10 keep at least 126 of the 128 steps. ProRes HQ and DNxHR-HQ don't", ARTICLE)
        self.assertEqual((black["film_in_x264_high10"]["corrected_clip"], black["film_in_8_bits"]["corrected_clip"] > .3), (0, True))
        self.assertEqual({MEASURED[film]["second"]["pictures_off"] for film in ("cut", "shotcut_film")}, {0})
        self.assertLess(max(MEASURED["colour"]["second"]["mistake_left"], MEASURED["shotcut_film"]["second"]["mistake_left"]), .2)  # four fifths are gone
        *most, worst = sorted(MEASURED["words"]["before_mending"]["cut_off_seconds"].values())
        self.assertEqual(len(most) + 1, len(plan.SAID))  # "all seven pieces"
        self.assertIn("But all seven pieces lost the end of their last word", ARTICLE)
        self.assertIn(f"most of them {min(most):.1f} to {max(most):.1f} seconds. One lost {worst:.1f}", ARTICLE)
        self.assertIn(f"some captions came up to {MEASURED['captions']['second']['most_seconds_off']:.1f} seconds early or late", ARTICLE)

    def test_the_voice_is_as_the_article_says(self):
        old, new, others = MEASURED["voice"]["sharp_before"], MEASURED["voice"]["sharp_now"], MEASURED["voice"]["compared"]
        self.assertIn("A quarter of the voice", ARTICLE)
        self.assertAlmostEqual(old["all"], 25, delta=2.5)
        self.assertGreater(max(old["sentences"]), 50)  # "in one sentence it was more than half"
        self.assertEqual(sum(share > 50 for share in old["sentences"]), 1)
        self.assertIn(f"the hissing part is {new['all']:.0f} of 100", ARTICLE)
        self.assertIn(f"So {sum(others.values())} other voices read the same text", ARTICLE)
        self.assertEqual([film["words_wrong"] for film in MEASURED["voice"]["in_the_film"]], [0, 0])

    def test_a_step_that_came_out_in_part_is_not_called_done(self):
        steps = {step["does"]: step for step in tomllib.loads(ARTICLE.split("+++")[1])["steps"]}
        for name, does in {"words": "Cut an interview by its words", "captions": "Make captions from what is said", "ten-bit": "Get the colours right"}.items():
            self.assertNotEqual(MEASURED[name]["said"], "yes")
            self.assertNotIn("kdenlive", steps[does].get("full", {}), does)
            self.assertIn("kdenlive", steps[does]["part"], does)
        full, part = (sum("kdenlive" in step.get(fit, {}) for step in steps.values()) for fit in ("full", "part"))
        self.assertEqual((full, part), (4, 5))
        self.assertIn("Kdenlive does four of the ten steps, and part of five more", ARTICLE)


if __name__ == "__main__":
    unittest.main()
