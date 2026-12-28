"""The weekly reading list: what changed, and which new projects are worth a look."""

import datetime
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
