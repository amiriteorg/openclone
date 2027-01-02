"""The archive says what stopped and what to use instead. Descriptions come from strangers, so none may put anything into the page."""

import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

import webpage
from scripts import archive


def project(key, retired=(), last="2025-06-30", **more):
    return {"id": key, "name": key.title(), "url": f"https://github.com/someone/{key}", "description": "", "last_commit": last, "archived": False,
            "retired": list(retired), "fetched": "2027-01-02"} | more


def tool(key, today):
    return {"id": key, "name": key.title(), "category": "design", "today": today}


class Archive(unittest.TestCase):
    TOOLS = {"paint": tool("paint", "brush"), "draw": tool("draw", "brush"), "film": tool("film", "cutter")}

    def line(self, **more):
        projects = {"old": project("old", ["paint", "draw"], **more), "brush": project("brush"), "cutter": project("cutter")}
        return archive.line(projects["old"], projects, self.TOOLS)

    def cell(self, name, **more):
        return re.search(rf'<td data-is="{name}">(.*?)</td>', self.line(**more))[1]

    def test_what_to_use_instead_is_named_once_although_it_replaces_two_tools(self):
        where = webpage.path("design")
        self.assertEqual(self.cell("Stood in for"), f'<a href="{where}#paint">Paint</a> and <a href="{where}#draw">Draw</a>')
        self.assertEqual(self.cell("Use instead"), '<a href="https://github.com/someone/brush">Brush</a>')

    def test_it_says_when_work_ended_and_whether_the_makers_closed_it(self):
        self.assertEqual(self.cell("Last change"), "Jun 2025")
        self.assertEqual(self.cell("Last change", archived=True), "Jun 2025, closed by its makers")

    def test_a_description_cannot_put_anything_into_the_page(self):
        line = self.line(description="Draws <script>alert(1)</script> lines & dots.")
        self.assertIn("&lt;script&gt;", line)
        self.assertNotIn("<script", line)
        self.assertNotIn("<small>", self.line(description=None))

    def test_only_stopped_ones_are_listed_and_the_last_one_to_stop_comes_first(self):
        projects = {key: project(key, retired, last) for key, retired, last in (
            ("first", ["paint"], "2023-01-05"), ("brush", [], "2026-12-31"), ("last", ["draw"], "2025-12-01"), ("cutter", [], "2026-12-30"))}
        self.assertEqual([p["id"] for p in archive.stopped(projects)], ["last", "first"])
        page = archive.page(projects, self.TOOLS.values())
        self.assertEqual(re.findall(r'<th scope="row"><a href="https://github.com/someone/(\w+)"', page), ["last", "first"])
        self.assertIn("2 January 2027", page)


if __name__ == "__main__":
    unittest.main()
