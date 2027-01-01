"""The secret file of the Acrobat article: the files that people can take are the ones of the story, the measuring counts right, the steps in the
programs are the ones of the plan, and the article says what was measured."""

import importlib.util
import pathlib
import re
import sys
import tomllib
import unittest
import unittest.mock
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
HERE, PUBLIC = ROOT / "tried/adobe-acrobat", ROOT / "site/public/blog/adobe-acrobat"
TRIED = tomllib.loads((ROOT / "tried/adobe-acrobat.toml").read_text(encoding="utf-8"))
MEASURED = tomllib.loads((HERE / "measured.toml").read_text(encoding="utf-8"))
ARTICLE = (ROOT / "blog/adobe-acrobat.md").read_text(encoding="utf-8")


def load(name, **others):
    """One of our programs for the virtual machine. The libraries that only the machine has are stand-ins here."""
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    with unittest.mock.patch.dict(sys.modules, others), unittest.mock.patch.object(sys, "path", sys.path[:]):
        spec.loader.exec_module(module)
    return module


plan = load("plan")
check = load("check", plan=plan, **{name: unittest.mock.MagicMock() for name in ("cv2", "numpy", "pikepdf", "pymupdf")})


def inside(name):
    """The file, and everything in it that is packed."""
    data = (PUBLIC / name).read_bytes()
    yield data
    for hit in re.finditer(rb"stream\r?\n", data):
        try:
            yield zlib.decompressobj().decompress(data[hit.end():])
        except zlib.error:  # a picture
            continue


class Plan(unittest.TestCase):
    def test_the_word_is_in_19_places(self):
        kinds = [kind for kind, _ in plan.PLACES.values()]
        self.assertEqual((kinds.count("seen"), kinds.count("hidden")), (7, 12))
        seen = " ".join([plan.LETTER, plan.CARD[2][0], plan.BY_HAND[0], *plan.ORDER_BELOW[:1], plan.OLD_LABEL[1]]).lower()
        self.assertEqual(seen.count(plan.SECRET), 6)        # and the seventh is cut in two
        self.assertIn(plan.SECRET, "".join(line.replace("-", "") for line in plan.ORDER_BELOW[1:]))

    def test_the_two_scans_have_as_many_words_as_the_article_says(self):
        card = " ".join([plan.CARD_LINE, *(f"{name} {much}" for name, much in plan.CARD), *plan.CARD_BELOW])
        self.assertEqual(len(plan.words(plan.LETTER)) + len(plan.words(card)), MEASURED["scan"]["words"])

    def test_every_job_that_a_desk_does_has_its_steps(self):
        for name, program in TRIED["programs"].items():
            steps = (HERE / f"{name}.sh").read_text(encoding="utf-8")
            for job in sum(program["desks"], []):
                with self.subTest(name, job=job):
                    self.assertRegex(steps, rf"(?m)^{job}\(\)")


class Measuring(unittest.TestCase):
    def test_it_knows_the_word_in_every_way_to_write_it(self):
        for text in (b"Marmalade", "marmalade".encode("utf-16-be"), "marmalade".encode("utf-16-le"), b"<6D61726D616C616465>", "marmalade".encode("utf-16-be").hex().encode()):
            with self.subTest(text):
                self.assertTrue(check.has(b"before " + text + b" after"))
        self.assertFalse(check.has(b"marma-lade, jam"))

    def test_it_counts_the_words_that_are_wrong_in_their_order(self):
        # "ml" stands further down, too. Without the order, the one that was misread would count as found.
        self.assertEqual(check.lost("oil 323 ml castor 18 ml".split(), "oil 323 m1 castor 18 ml".split()), ["ml"])
        self.assertEqual(check.lost("one two".split(), "zero one and two".split()), [])
        self.assertEqual(check.lost("one two".split(), []), ["one", "two"])


class Files(unittest.TestCase):
    """What people can take."""
    def test_the_secret_is_in_both(self):
        for name in ("secret.pdf", "boxes.pdf"):
            with self.subTest(name):
                self.assertTrue(any(map(check.has, inside(name))))

    def test_they_do_not_say_where_they_were_made(self):
        for name in ("secret.pdf", "boxes.pdf"):
            for part in inside(name):
                self.assertNotRegex(part, rb"/home/|/Users/|file:")


class Article(unittest.TestCase):
    def test_everything_that_came_out_is_written_down(self):
        self.assertTrue(all("came_out" in MEASURED[step["id"]] for step in TRIED["steps"]))
        self.assertEqual([step["id"] for step in TRIED["steps"] if not MEASURED[step["id"]]["came_out"]], ["scan"])
        self.assertEqual(ARTICLE.count("\ntried = "), len(TRIED["steps"]) + 1)       # blacking out is two steps in the article

    def test_the_places_exist_and_the_chart_tells_their_number(self):
        programs = {one["program"]: one for one in MEASURED["same"]}
        self.assertEqual(set(programs), set(TRIED["programs"]))
        for one in programs.values():
            self.assertLessEqual({place for key in ("bars", "sanitized", "cleaned") for place in one.get(key, [])}, set(plan.PLACES))
        self.assertEqual(programs["pdfcraft"]["bars"], programs["pdfcraft-test"]["bars"])   # the chart shows them once
        said = {key: [len(one[part]) for part in ("bars", "sanitized", "cleaned", "flattened") if part in one] for key, one in programs.items()}
        for name, key in (("KillerPDF", "killerpdf"), ("Stirling PDF", "stirling-pdf"), ("PdfCraft", "pdfcraft"), ("Open PDF Studio", "open-pdf-studio")):
            self.assertIn(f"{name}: {', then '.join(map(str, said[key]))}", ARTICLE)

    def test_it_says_what_was_measured(self):
        scan, black, same = MEASURED["scan"], MEASURED["black"], MEASURED["same"][0]
        self.assertEqual((len(scan["wrong_words"]), scan["wrong_with_the_usual_model"], max(scan["degrees_off"])), (7, 9, 1 / 20))
        self.assertEqual((black["found_by_the_search"], black["by_hand"], same["bars"]), (10, 2, ["bookmark", "attachment", "link"]))
        for words in (f"read {scan['words'] - 7} of {scan['words']} words right", "it made seven", "there were nine mistakes", "a twentieth of a degree",
                      f"It was still in all {MEASURED['boxes']['places_left']} places", "It found ten",
                      f"Of the {black['words_left'][1]} other words, {same['words_left']} were still there",
                      "from {} to {} megabytes".format(*black["megabytes"])):
            self.assertIn(words, ARTICLE)


if __name__ == "__main__":
    unittest.main()
