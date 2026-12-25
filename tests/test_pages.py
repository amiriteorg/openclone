"""The makers' pages are read by a program, so it must not mistake a locked door for a closed shop."""

import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]  # the scripts import each other by their own names

from scripts import pages


def record(**changes):
    return {"status": 200, "final": "https://www.acme.com/draw", "named": True, "ending": [],
            "checked": "2026-12-24"} | changes


class Words(unittest.TestCase):
    def test_only_words_that_tell_a_product_apart(self):
        self.assertEqual(pages.words("Adobe Photoshop"), ["photoshop"])
        self.assertEqual(pages.words("Gerber AccuMark"), ["gerber", "accumark"])
        self.assertEqual(pages.words("Maya, 3ds Max and Cinema 4D"), ["maya", "3ds", "cinema"])

    def test_a_name_of_common_words_is_kept_whole(self):
        self.assertEqual(pages.words("Microsoft 365"), ["microsoft 365"])


class Reading(unittest.TestCase):
    def test_scripts_and_styles_are_not_text(self):
        html = "<title>Acme Draw</title><script>var x='discontinued'</script><style>a{}</style><p>Buy&nbsp;it</p>"
        self.assertEqual(pages.text(html), "Acme Draw Buy it")

    def test_an_ending_counts_only_beside_the_name(self):
        found = pages.endings("Acme Draw will be discontinued on 1 March. Our old mugs are no longer available.",
                              ["draw"])
        self.assertEqual(found, ["Acme Draw will be discontinued on 1 March"])

    def test_ordinary_text_is_not_an_ending(self):
        self.assertEqual(pages.endings("Draw all day. Watch the sunset with Draw. Draw never stops.", ["draw"]), [])


class Compared(unittest.TestCase):
    def test_nothing_new(self):
        self.assertIsNone(pages.doubt("https://acme.com/draw", record(), record(checked="2026-12-31")))

    def test_gone(self):
        for status in (404, 410, "no such address"):
            self.assertIn("gone", pages.doubt("https://acme.com/draw", record(), record(status=status)))

    def test_a_page_that_refuses_us_is_not_gone(self):
        for status in (401, 403, 429, 500, 503, "timed out"):
            self.assertIsNone(pages.doubt("https://acme.com/draw", record(), record(status=status, named=False)))
            self.assertFalse(pages.read(record(status=status)))

    def test_moved_to_someone_else(self):
        moved = record(final="https://www.bigcorp.com/draw")
        self.assertIn("bigcorp.com", pages.doubt("https://acme.com/draw", record(), moved))
        self.assertIn("bigcorp.com", pages.doubt("https://acme.com/draw", None, moved))

    def test_another_part_of_the_same_site_is_fine(self):
        self.assertIsNone(pages.doubt("https://acme.com/draw", record(), record(final="https://shop.acme.com/en/")))
        self.assertIsNone(pages.doubt("https://a.co.uk/", None, record(final="https://www.a.co.uk/")))
        self.assertIsNotNone(pages.doubt("https://a.co.uk/", None, record(final="https://b.co.uk/")))

    def test_the_name_has_left_the_page(self):
        self.assertIn("no longer names", pages.doubt("https://acme.com/", record(), record(named=False)))
        self.assertIsNone(pages.doubt("https://acme.com/", record(named=False), record(named=False)))

    def test_only_a_new_ending_is_news(self):
        ending = ["Draw will be discontinued"]
        self.assertIn(ending[0], pages.doubt("https://acme.com/", record(), record(ending=ending)))
        self.assertIsNone(pages.doubt("https://acme.com/", record(ending=ending), record(ending=ending)))


class Kept(unittest.TestCase):
    def test_a_refusal_keeps_the_last_good_reading(self):
        first = pages.merged(record(), record(status=403, named=False, checked="2026-12-31"))
        self.assertEqual(first, record(checked="2026-12-31", missed="2026-12-31"))
        second = pages.merged(first, record(status=403, named=False, checked="2027-01-07"))
        self.assertEqual((second["checked"], second["missed"]), ("2027-01-07", "2026-12-31"))
        self.assertNotIn("missed", pages.merged(second, record()))


class Listed(unittest.TestCase):
    def test_makers_pages_and_proof_are_both_read(self):
        listed = pages.listed({"draw": ["https://acme.com/"]},
                              {"design": {"tools": {"draw": {"name": "Acme Draw", "source": "https://open.org/plan"}}}},
                              {"open-draw": {"source": "https://open.org/licence"}})
        self.assertEqual(listed["https://acme.com/"], ("Acme Draw", ["acme", "draw"]))
        self.assertEqual(listed["https://open.org/plan"], ("Proof for the note on Acme Draw", []))
        self.assertEqual(listed["https://open.org/licence"], ("Proof for the correction on open-draw", []))


if __name__ == "__main__":
    unittest.main()
