"""The weekly reading list: what changed, and which new projects are worth a look."""

import contextlib
import datetime
import io
import pathlib
import sys
import unittest
import unittest.mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]  # the scripts import each other by their own names

from scripts import leads


def found(**changes):
    return {"full_name": "acme/draw", "stargazers_count": 0, "created_at": "2026-12-20T10:00:00Z",
            "license": {"spdx_id": "MIT"}, "description": "Open source Photoshop alternative"} | changes


class Names(unittest.TestCase):
    def test_one_search_for_each_product(self):
        for name, expected in {
            "Adobe Photoshop": ["Adobe Photoshop"],
            "Pendo and Appcues": ["Pendo", "Appcues"],
            "Maya, 3ds Max and Cinema 4D": ["Maya", "3ds Max", "Cinema 4D"],
            "Todoist Pro": ["Todoist"],
            "Cleaning up AI-generated 3D models (Magics, Netfabb, Quad Remesher)": ["Magics", "Netfabb", "Quad Remesher"],
            "HP Smart and other printer apps": ["HP Smart"],
        }.items():
            self.assertEqual(leads.names(name), expected)


class Worth(unittest.TestCase):
    def test_new_or_noticed_and_with_a_licence(self):
        self.assertTrue(leads.worth(found(), "Photoshop", "2026-12-17", set()))
        self.assertFalse(leads.worth(found(created_at="2026-11-01T00:00:00Z"), "Photoshop", "2026-12-17", set()))
        self.assertTrue(leads.worth(found(created_at="2026-11-01T00:00:00Z", stargazers_count=50), "Photoshop", "2026-12-17", set()))
        self.assertFalse(leads.worth(found(license=None), "Photoshop", "2026-12-17", set()))

    def test_known_ones_are_left_out(self):
        self.assertFalse(leads.worth(found(full_name="Acme/Draw"), "Photoshop", "2026-12-17", {"acme/draw"}))

    def test_bait_for_people_who_want_a_cracked_copy(self):
        for text in ("Photoshop full version free download", "Portable alternative access build", "Pre-activated",
                     "license key generator", "Adobe crack 2026"):
            self.assertFalse(leads.worth(found(description=text + ". A Photoshop alternative"), "Photoshop", "2026-12-17", set()), text)

    def test_it_must_say_it_replaces_the_product(self):
        for name, text, expected in [
                ("Make", "Make invoices for India. Free alternative", False),
                ("Make", "An open alternative to Zapier and Make", True),
                ("Optimizely", "A solver for optimization, an alternative to the paid ones", False),
                ("CLO", "Cloakbrowser, the Multilogin alternative", False),
                ("3ds Max", "The free 3DS Max alternative", True)]:
            repo = found(description=text)
            self.assertEqual(leads.worth(repo, name, "2026-12-17", set()), expected, text)


def reply(name, **changes):
    return {"nameWithOwner": name, "description": "A text editor", "stargazerCount": 5000, "createdAt": "2015-02-01T10:00:00Z",
            "licenseInfo": {"spdxId": "GPL-3.0"}} | changes


class ByJob(unittest.TestCase):
    """Notepad++ names no paid tool, so only a search for what it does can find it."""

    def test_words_that_belong_together_stay_together(self):
        self.assertEqual(leads.phrases(["Text editor", "text, code & notes", "Recording the screen and making lessons", "ide", "Text editor"]),
                         ['"Text editor"', '"text code notes"', "Recording the screen and making lessons"])

    def test_a_covered_tool_only_needs_the_well_known_ones(self):
        found = {key: query for key, _, query in leads.jobs({"sublime": "exists", "tower": "partial"},
                                                            {"sublime": ["Text editor"], "tower": ["Git client"]}, datetime.date(2027, 1, 4))}
        self.assertIn(f"stars:>={leads.POPULAR} ", found["sublime"])
        self.assertIn(f"stars:>={leads.NOTICED} ", found["tower"])
        self.assertIn('"Git client" in:name,description,topics', found["tower"])
        self.assertIn("pushed:>=2026-10-06", found["tower"])

    def search(self, *replies):
        with unittest.mock.patch.object(leads, "ask", lambda queries: replies[:len(queries)]), contextlib.redirect_stdout(io.StringIO()):
            return leads.by_job([(f"tool{at}", f"words{at}", "") for at in range(len(replies))])

    def test_one_project_gathers_everything_that_found_it(self):
        found = self.search([reply("N/Plus"), reply("b/b")], [reply("N/Plus")])
        self.assertEqual(found["n/plus"]["for"], {"tool0": ["words0"], "tool1": ["words1"]})

    def test_lists_bait_and_projects_without_a_licence_stay_out(self):
        for change in ({"description": "A curated list of text editors"}, {"nameWithOwner": "a/awesome-editors"}, {"licenseInfo": None},
                       {"description": "Text editor full version free download"}):
            self.assertEqual(self.search([reply("a/b") | change, None]), {}, change)

    def test_the_week_begins_with_what_was_not_there_before(self):
        found = {f"{'new' if at % 2 else 'old'}/{at}": {"stars": 10 ** 5 - at, "for": {"t": ["w"]}} for at in range(200)}
        before = [repo for repo in found if repo.startswith("old")]
        shown = list(leads.to_read(found, before, {"new/1"}))
        self.assertEqual(len(shown), leads.MOST)
        self.assertEqual(shown[:2], ["new/3", "new/5"])
        self.assertEqual(sum(repo.startswith("new") for repo in shown), leads.MOST * 2 // 3)
        self.assertEqual(shown[-1], "old/38")
        self.assertEqual(list(leads.to_read(found, None, set()))[:3], ["old/0", "new/1", "old/2"])  # the first time, all are old
        self.assertEqual(len(leads.to_read(found, list(found), set())), leads.MOST)  # and in a week without news

    def test_more_words_for_one_job_count_more_than_a_few_stars(self):
        self.assertGreater(leads.promise({"stars": 5000, "for": {"a": ["x", "y", "z"]}}), leads.promise({"stars": 9000, "for": {"a": ["x"], "b": ["y"]}}))

    def test_one_failed_request_does_not_cost_the_others(self):
        answers = iter([leads.fetch.FetchError("timed out"), [[reply("a/b")]]])
        def ask(queries):
            answer = next(answers)
            if isinstance(answer, Exception):
                raise answer
            return answer
        with (unittest.mock.patch.object(leads, "ask", ask), unittest.mock.patch.object(leads, "TOGETHER", 1),
              contextlib.redirect_stdout(io.StringIO())):
            self.assertEqual(list(leads.by_job([("x", "x", ""), ("y", "y", "")])), ["a/b"])


class Helpers(unittest.TestCase):
    def test_it_names_the_program_and_people_like_it(self):
        good = found(full_name="acme/gimp-mcp", description="MCP server for GIMP", stargazers_count=40)
        self.assertTrue(leads.handy(good, "GIMP", set()))
        for change in ({"stargazers_count": 3}, {"license": None}, {"description": "Plugins for GIMP", "full_name": "acme/gimp"},
                       {"description": "MCP server for GIMPS", "full_name": "acme/primes"}, {"description": "GIMP skill, full version free download"}):
            self.assertFalse(leads.handy(good | change, "GIMP", set()), change)
        self.assertFalse(leads.handy(good, "GIMP", {"acme/gimp-mcp"}))

    def test_programs_that_had_none_come_first(self):
        replies = {"topic:mcp-server": [found(full_name="a/known", stargazers_count=9000), found(full_name="a/liked", stargazers_count=500)],
                   '"GIMP" mcp': [found(full_name="b/gimp-mcp", description="An MCP server for GIMP", stargazers_count=30)]}
        search = lambda query, sort: next((reply for start, reply in replies.items() if query.startswith(start)), [])
        with unittest.mock.patch.object(leads, "search", search), \
             unittest.mock.patch.object(leads.agents, "load", lambda: {"without": {"programs": ["gimp"]}}):
            used = leads.helpers(datetime.date(2026, 12, 28), {"gimp": ("GIMP", "gnome/gimp", "mac")}, {"a/known"})
        self.assertEqual([(repo, entry["for"]) for repo, entry in used.items()], [("b/gimp-mcp", "GIMP"), ("a/liked", "")])


class News(unittest.TestCase):
    def test_a_first_or_next_big_version(self):
        for old, new, expected in [("v0.9", "v1.0", True), ("v1.9.2", "2.0", True), ("v1.2", "v1.3", False),
                                   (None, "v1.0", True), (None, "v0.1", False), ("nightly", "v1.0", True),
                                   ("2025.4", "2026.1", False), ("v2", None, False)]:
            self.assertEqual(leads.big_release(old and {"tag": old}, new and {"tag": new}), expected, (old, new))


if __name__ == "__main__":
    unittest.main()
