"""The secret file of the Acrobat article: it is drawn as planned, the files that people can take are the ones of the story, the measuring counts
right, the pictures show what was measured, the steps in the programs are the ones of the plan, and the article says what came out."""

import importlib.util
import re
import sys
import tomllib
import unittest
import zlib
from pathlib import Path
from types import SimpleNamespace as Thing
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "tried" / "adobe-acrobat"
PUBLIC = ROOT / "site/public/blog/adobe-acrobat"
TRIED = tomllib.loads((ROOT / "tried/adobe-acrobat.toml").read_text(encoding="utf-8"))
MEASURED = tomllib.loads((HERE / "measured.toml").read_text(encoding="utf-8"))
ARTICLE = (ROOT / "blog/adobe-acrobat.md").read_text(encoding="utf-8")


# Our four programs for the virtual machine, each by its own path, because the folder's name can't be imported. The libraries that only the
# machine has are stand-ins here.
LIBRARIES = ("cv2", "numpy", "pikepdf", "pymupdf", "PIL", "reportlab", "reportlab.lib", "reportlab.lib.utils", "reportlab.pdfbase", "reportlab.pdfbase.ttfonts", "reportlab.pdfgen")
STANDINS = mock.patch.dict(sys.modules, {name: mock.MagicMock() for name in LIBRARIES})
FOLDERS = mock.patch.object(sys, "path", sys.path[:])
began = STANDINS.start(), FOLDERS.start()
plan_file = importlib.util.spec_from_file_location("plan", HERE / "plan.py")
plan = importlib.util.module_from_spec(plan_file)
sys.modules[plan_file.name] = plan
plan_file.loader.exec_module(plan)
check_file = importlib.util.spec_from_file_location("check", HERE / "check.py")
check = importlib.util.module_from_spec(check_file)
sys.modules[check_file.name] = check
check_file.loader.exec_module(check)
papers_file = importlib.util.spec_from_file_location("papers", HERE / "papers.py")
papers = importlib.util.module_from_spec(papers_file)
papers_file.loader.exec_module(papers)
pictures_file = importlib.util.spec_from_file_location("pictures", HERE / "pictures.py")
pictures = importlib.util.module_from_spec(pictures_file)
pictures_file.loader.exec_module(pictures)
STANDINS.stop(), FOLDERS.stop()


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


class Drawing(unittest.TestCase):
    """papers.py, which draws the secret file."""
    def setUp(self):
        wide = mock.patch.object(papers.pdfmetrics, "stringWidth", lambda words, name, size: len(words) * size / 2)
        label = mock.patch.object(papers, "old_label", lambda: (None, [0, 0, 1, 1]))
        wide.start(), label.start()
        self.addCleanup(wide.stop), self.addCleanup(label.stop)

    def order(self, second):
        """The words and the areas of sheet 3, and the address of its link."""
        sheet = papers.Sheet(mock.MagicMock())
        papers.order(sheet, second)
        page, pdf = Thing(Resources=Thing(), contents_coalesce=lambda: None, obj=None), mock.MagicMock()
        pdf.pages, pdf.make_indirect = [page, None], lambda thing: thing
        with mock.patch.multiple(papers, Array=list, Dictionary=lambda **parts: Thing(**parts), String=str):
            papers.hide(pdf, 0, second)
        return [call.args[2] for call in sheet.c.drawString.call_args_list], [call.args for call in sheet.c.rect.call_args_list], page.Annots[0].A.URI

    def test_the_second_order_has_the_four_changes_and_no_others(self):
        (words, areas, link), (new_words, new_areas, new_link) = self.order(False), self.order(True)
        self.assertEqual(new_words, [line.replace("500 labels", "600 labels").replace("before Friday", "before Monday") for line in words])
        self.assertEqual(sum(a != b for a, b in zip(words, new_words, strict=True)), 2)
        self.assertEqual([area for area in areas if area not in new_areas], [(0, papers.HIGH - 79 - 3, papers.WIDE, 3)])
        self.assertEqual(len(areas) - len(new_areas), 1)
        self.assertEqual((link, new_link), ("https://example.com/marmalade/jars", "https://example.com/jars"))

    def test_saving_again_leaves_the_earlier_version_in_the_file(self):
        before = b"%PDF-1.7\nthe file as it was\nstartxref\n31\n%%EOF\n"
        page = Thing(Contents=Thing(objgen=(7, 0), read_bytes=lambda: b"Sheet 3. /Earlier BMC the secret EMC\nThe end."))
        pdf = Thing(pages=[None, page], Root=Thing(objgen=(1, 0)), trailer=Thing(Size=9, Info=Thing(objgen=(2, 0)), ID=[b"\x0a\x0b"]))
        with mock.patch.object(papers.pikepdf, "open") as opened:
            opened.return_value.__enter__.return_value = pdf
            after = papers.add_version(before, 1)
        self.assertTrue(after.startswith(before))
        table = int(re.findall(rb"startxref\n(\d+)\n%%EOF\n", after)[-1])
        self.assertTrue(after[table:].startswith(b"xref\n7 1\n"))
        place = int(re.match(rb"xref\n7 1\n(\d{10}) 00000 n \n", after[table:])[1])
        self.assertTrue(after[place:].startswith(b"7 0 obj\n"))
        self.assertIn(b"/Prev 31 ", after[table:])
        new = zlib.decompressobj().decompress(after[after.index(b"stream\n", place) + 7:])
        self.assertEqual(new, b"Sheet 3. The end.")

    def test_the_words_under_a_scan_lie_where_the_eye_sees_them_and_do_not_show(self):
        out = mock.MagicMock()
        papers.scan_page(out, None, [["marmalade", 100, 200, 190, 218.5]])
        text = out.beginText.return_value
        text.setTextRenderMode.assert_called_once_with(3)       # 3 is: paint nothing
        size = text.setFont.call_args.args[1]
        self.assertAlmostEqual(len("marmalade") * size / 2 * text.setHorizScale.call_args.args[0] / 100, 90)
        left, up = text.setTextOrigin.call_args.args
        self.assertAlmostEqual(left, 100)
        self.assertAlmostEqual(up + .718 * size, papers.HIGH - 200)
        self.assertAlmostEqual(up - .207 * size, papers.HIGH - 218.5)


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


class Pictures(unittest.TestCase):
    """pictures.py, which shows what came out."""
    def test_the_chart_has_an_orange_square_for_each_place_that_is_left(self):
        left = {"bookmark", "link", "letter-1"}
        with mock.patch.object(pictures, "save"), mock.patch("builtins.print"), \
                mock.patch.object(pictures.check, "places", lambda *_: ({place: ["proof"] * 2 if place in left else [] for place in plan.PLACES}, [])), \
                mock.patch.object(pictures.ImageDraw, "Draw") as draw:
            pictures.chart(None, [("A program", [("Blacked out", mock.MagicMock())])])
        pen = draw.return_value
        colours = [call.args[2] for call in pen.rounded_rectangle.call_args_list]
        self.assertEqual([place for place, colour in zip(plan.PLACES, colours, strict=True) if colour == pictures.TELLS], ["letter-1", "bookmark", "link"])
        self.assertEqual([call.args[1] for call in pen.text.call_args_list], ["7 on the page", "12 hidden", "A program", "Blacked out", "3"])
        sides = [(call.args[0][0], call.args[0][2]) for call in pen.rounded_rectangle.call_args_list]
        self.assertTrue(all(right < left for (_, right), (left, _) in zip(sides, sides[1:])))       # none covers another

    def test_only_black_areas_are_lifted_off(self):
        def step(sign, *values):
            return Thing(operator=sign, operands=values)
        steps = [step("rg", 0, 0, 0), step("re", 1, 2, 3, 4), step("f"), step("Tj", "black words"), step("rg", 1, 0, 0), step("f"), step("k", 0, 0, 0, 1), step("f*"), step("g", .5), step("B")]
        page, pdf = mock.MagicMock(), mock.MagicMock()
        page.obj.Resources.get.return_value, pdf.pages = {}, [page]
        library = Thing(open=mock.MagicMock(), parse_content_stream=lambda _: steps, unparse_content_stream=lambda kept: [one.operator for one in kept], Name=type("Name", (), {}),
                        Stream=type("Stream", (), {}), Operator=str, ContentStreamInstruction=lambda values, sign: step(sign, *values))
        library.open.return_value.__enter__.return_value = pdf
        with mock.patch.object(pictures, "pikepdf", library):
            pictures.without_boxes(b"")
        pdf.make_stream.assert_called_once_with(["rg", "re", "n", "Tj", "rg", "f", "k", "n", "g", "B"])

    def test_the_bars_are_found_where_the_picture_shows_them(self):
        class Rect:
            def __init__(self, *sides):
                self.x0, self.y0, self.x1, self.y1 = sides[0] if len(sides) == 1 else sides

            def intersects(self, other):
                return self.x0 < other.x1 and other.x0 < self.x1 and self.y0 < other.y1 and other.y0 < self.y1
        black, library = (0.0, 0.0, 0.0), Thing(Rect=Rect, open=mock.MagicMock())
        page = Thing(get_drawings=lambda: [{"rect": (50, 120, 70, 130), "fill": black}, {"rect": (50, 140, 70, 150), "fill": (1.0, 0.0, 0.0)},
                                           {"rect": (50, 900, 70, 910), "fill": black}, {"rect": (60, 150, 80, 160)}])
        library.open.return_value.__enter__.return_value = [page]
        with mock.patch.object(pictures, "pymupdf", library):
            self.assertEqual(pictures.bars(b"", 0, (40, 100, 140, 200), 1000), [(100, 200, 300, 300)])

    def test_the_bars_start_on_the_word_and_are_gone_at_the_end(self):
        with mock.patch.multiple(pictures, sheet=mock.DEFAULT, without_boxes=mock.DEFAULT, titled=mock.DEFAULT, bars=lambda *_: [(10, 100, 60, 120)]), \
                mock.patch.object(pictures.ImageDraw, "Draw") as draw:
            times = [long for _, long in pictures.lift(b"", "left", "right", "red")]
        shown = [call.args for call in draw.return_value.rectangle.call_args_list]
        self.assertEqual(times, [1900, *[60] * 8, 3200])
        self.assertEqual((shown[0], shown[-1]), (((10, 100, 60, 120), (0, 0, 0, 255)), ((10, 54, 60, 74), (0, 0, 0, 0))))
        heights = [box[1] for box, _ in shown]
        self.assertEqual(heights, sorted(heights, reverse=True))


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
