"""What is tried is pinned and free to use, and the page says what the results say."""

import base64
import copy
import hashlib
import pathlib
import re
import sys
import tempfile
import tomllib
import unittest
import unittest.mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts/try"))

import desk  # noqa: E402
import page  # noqa: E402

PLANS = [tomllib.loads(file.read_text()) for file in sorted((ROOT / "tried").glob("*.toml"))]
PLAN = {"tool": "x", "title": "Two jobs",
        "jobs": [{"id": "one", "does": "Do <one>", "done": "It is done.", "source": "https://example.org/1"},
                 {"id": "two", "does": "Do two", "done": "It is done.", "source": "https://example.org/2"}],
        "programs": {"a": {"name": "A&A", "version": "1"}, "b": {"name": "B", "version": "2"}},
        "material": {"m": {"by": "Somebody, CC0", "page": "https://example.org/m"}}}
RESULTS = tomllib.loads("""
day = 2026-12-26
said = "A does more."
[before]
one = { name = "The start", note = "The photo." }
[views.one]
result = "Result"
near = "Enlarged"
[views.two]
result = "Result"
[programs.a]
one = { verdict = "yes", note = "All of it." }
two = { verdict = "partly", note = "Half <of> it." }
[programs.b]
one = { verdict = "no", note = "It can't." }
two = { verdict = "yes", note = "Fine." }
""")


class Plans(unittest.TestCase):
    def test_ten_jobs_with_a_source_and_test_files_that_exist(self):
        for plan in PLANS:
            self.assertEqual(len({job["id"] for job in plan["jobs"]}), 10)
            for job in plan["jobs"]:
                self.assertTrue(job["done"] and job["source"].startswith("https://"), job["id"])
                self.assertLessEqual(set(job["uses"]), set(plan["material"]), job["id"])

    def test_everything_downloaded_is_pinned_and_free(self):
        for plan in PLANS:
            files = [file for program in plan["programs"].values() for file in program["files"]]
            for item in files + list(plan["material"].values()):
                pin, long = ("commit", 40) if "commit" in item else ("sha256", 64)
                self.assertRegex(item[pin], f"^[0-9a-f]{{{long}}}$")
                self.assertTrue(item["url"].startswith("https://"), item["url"])
            for item in plan["material"].values():
                self.assertRegex(item["by"], "CC0|MIT")

    def test_a_download_cannot_leave_its_folder_or_add_a_line(self):
        good = {"name": "a.AppImage", "sha256": "0" * 64, "url": "https://example.org/a"}
        for bad in ({"name": "../a"}, {"name": "a\tb"}, {"url": "http://example.org/a"}, {"url": "https://example.org/a\nb"}):
            with self.assertRaises(SystemExit, msg=bad):
                desk.job_files({"tool": "photoshop", "programs": {"a": {"files": [good | bad]}}}, "a")

    def test_a_file_that_is_sent_whole_fits_through_the_line(self):
        largest = int(re.search(r"^LARGEST = ([\d_]+)", (ROOT / "scripts/try/ears.py").read_text(), re.M)[1])
        self.assertIn("1 << 28", (ROOT / "scripts/vet/host.sh").read_text())
        self.assertLess(largest * 4 / 3 + 100, 1 << 28)

    def test_a_file_that_changed_on_the_way_is_noticed(self):
        with tempfile.TemporaryDirectory() as folder:
            file = pathlib.Path(folder) / "file"
            file.write_bytes(b"whole")
            for arrived, stops in ((b"whole", False), (b"whule", True)):
                reply = {"code": 0, "sha256": hashlib.sha256(arrived).hexdigest(), "data": base64.b64encode(b"whole").decode()}
                for what, rest in (("put", [str(file), "/there"]), ("get", ["/there", str(file)])):
                    with (unittest.mock.patch.object(desk, "talk", return_value=reply),
                          unittest.mock.patch.object(sys, "argv", ["desk.py", "root@machine", "photoshop", "gimp", what, *rest])):
                        if stops:
                            self.assertRaisesRegex(SystemExit, "changed on the way", desk.main)
                        else:
                            self.assertFalse(desk.main())


class Page(unittest.TestCase):
    def render(self, *pictures):
        with tempfile.TemporaryDirectory() as folder:
            for name in pictures:
                (pathlib.Path(folder) / name).touch()
            return page.render(PLAN, RESULTS, pathlib.Path(folder))

    def test_the_count_and_the_words_come_from_the_results(self):
        text = self.render("one-result-a.webp")
        self.assertIn("A&amp;A<span>1 of 2</span>", text)
        self.assertEqual([text.count(f"</svg>{word}</span>") for word in ("Yes", "Partly", "No")], [4, 2, 2])
        self.assertIn("Half &lt;of&gt; it.", text)
        self.assertNotIn("<of>", text)

    def test_the_footer_says_who_made_the_test_files(self):
        made = {"a": {"by": "Ann", "page": "https://example.org/a"}}
        for material, said in ((made, 'Test pictures: <a href="https://example.org/a">Ann</a>.'), ({}, "We made the test files ourselves.")):
            self.assertIn(f"<p>{said}</p>", page.render({**PLAN, "material": material}, RESULTS, pathlib.Path("none")))

    def test_only_pictures_that_exist_are_shown(self):
        text = self.render("one-result-a.webp", "one-near-a.webp", "one-near-before.webp")
        self.assertEqual(re.findall('<a class="shot" href="([^"]+)"', text), ["one-result-a.webp", "one-near-before.webp"][::-1])
        self.assertIn('data-result="Result|a" data-near="Enlarged|before a"', text)
        self.assertEqual(text.count("No picture"), 3)

    def test_the_headers_of_the_site_allow_the_page(self):
        text = self.render("one-result-a.webp")
        self.assertNotRegex(text, r"<style|<script>| style=| on[a-z]+=")

    def test_results_with_a_gap_are_refused(self):
        self.assertEqual(list(page.problems(PLAN, RESULTS)), [])
        for change in (lambda r: r["programs"]["a"].pop("two"), lambda r: r["programs"]["a"]["one"].update(verdict="good"),
                       lambda r: r["programs"]["a"]["one"].update(note=""), lambda r: r["views"].update(three={}),
                       lambda r: r["programs"].update(c=r["programs"]["a"])):
            results = copy.deepcopy(RESULTS)
            change(results)
            self.assertTrue(list(page.problems(PLAN, results)))

    def test_the_pages_are_up_to_date(self):
        for file, text in page.pages():
            self.assertEqual(file.read_text(), text, "Run python3 scripts/try/page.py")


if __name__ == "__main__":
    unittest.main()
