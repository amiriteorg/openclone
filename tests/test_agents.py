"""The servers and skills for AI agents, and the page that shows where help is needed."""

import copy
import json
import re
import shutil
import subprocess
import sys
import unittest
from html import unescape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import agents
import catalogue
import gaps
import webpage

PROJECTS = {"gimp": ("GIMP", "a/gimp", "mac"), "krita": ("Krita", "a/krita", "mac"), "far": ("Far", "codeberg:a/far", "mac"),
            "gimp-mcp": ("GIMP MCP", "b/mcp", "mac")}
GOOD = {"groups": {"making": {"title": "Making things", "items": {"gimp-mcp": {"kind": "server", "does": "Edits pictures", "for": ["gimp"]}}}},
        "own": {"day": "2026-12-28", "at": {"krita": "docs/mcp.md"}}, "without": {"day": "2026-12-28", "programs": ["far"]}}


def broken(change):
    data = copy.deepcopy(GOOD)
    change(data)
    return agents.problems(data, PROJECTS, {"gimp", "krita", "far"})


class Data(unittest.TestCase):
    def test_good_data_has_no_problems(self):
        self.assertEqual(broken(lambda data: None), [])

    def test_catches_mistakes(self):
        entry = lambda data: data["groups"]["making"]["items"]["gimp-mcp"]
        for name, change in {
            "no such project": lambda d: d["groups"]["making"]["items"].update(nope=entry(d)),
            "two groups": lambda d: d["groups"].update(again={"title": "Again", "items": {"gimp-mcp": entry(d)}}),
            "unknown kind": lambda d: entry(d).update(kind="plugin"),
            "says nothing": lambda d: entry(d).update(does=""),
            "says too much": lambda d: entry(d).update(does="x" * (agents.LONGEST + 1)),
            "a full stop": lambda d: entry(d).update(does="Edits pictures."),
            "for something that isn't a program": lambda d: entry(d).update({"for": ["gimp-mcp"]}),
            "a typing mistake": lambda d: entry(d).update(need="GIMP"),
            "its own server, and not a program": lambda d: d["own"]["at"].update({"gimp-mcp": ""}),
            "not on GitHub": lambda d: d["own"]["at"].update(far=""),
            "outside its repository": lambda d: d["own"]["at"].update(krita="../../b/x"),
            "nothing, and still its own": lambda d: d["without"]["programs"].append("krita"),
            "nothing, and still a server": lambda d: d["without"]["programs"].append("gimp"),
            "nothing, and not a program": lambda d: d["without"]["programs"].append("gimp-mcp"),
        }.items():
            with self.subTest(name):
                self.assertTrue(broken(change))

    def test_a_program_leads_to_its_own_server_first(self):
        data = copy.deepcopy(GOOD)
        data["own"]["at"]["gimp"] = ""
        found = agents.ways(data, {key: {"name": name, "url": f"https://github.com/{repo}"} for key, (name, repo, _) in PROJECTS.items()})
        self.assertEqual(found["gimp"], [("its own MCP server", "https://github.com/a/gimp#readme"), ("GIMP MCP", "/agents/#gimp-mcp")])
        self.assertEqual(found["krita"], [("its own MCP server", "https://github.com/a/krita/blob/HEAD/docs/mcp.md")])

    def test_a_tool_says_how_an_agent_can_use_it(self):
        ways = [("its own MCP server", "https://a.example/"), ("B & C", "/agents/#b"), ("D", "/agents/#d")]
        self.assertEqual(webpage.agent({"name": "X", "ways": []}), "")
        self.assertEqual(webpage.agent({"name": "X", "ways": ways}), 'AI agents can use X through <a href="https://a.example/">its own MCP server'
                                                                    '</a> or <a href="/agents/#b">B &amp; C</a>, and <a href="/agents/?q=X">1 more</a>')


class Pages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.projects, cls.categories, cls.rows = catalogue.catalogue()
        cls.data = agents.load()
        site = catalogue.site(cls.projects, cls.categories, cls.rows)
        cls.agents, cls.gaps = (site[webpage.PUBLIC / name / "index.html"] for name in ("agents", "gaps"))

    def test_everything_is_listed_once_and_the_filters_add_up(self):
        listed = re.findall(r'<tr id="([^"]+)" data-kind="([a-z]+)"', self.agents)
        self.assertEqual(sorted(key for key, _ in listed), sorted(agents.entries(self.data)))
        total, *parts = [int(n) for n in re.findall(r'data-kind="[a-z]*" aria-pressed="[a-z]+">\w+ <span>(\d+)<', self.agents)]
        self.assertEqual((total, sum(parts)), (len(listed), len(listed)))

    def test_every_program_with_or_without_a_server_is_named(self):
        for keys, page, address in ((self.data["own"]["at"], self.agents, lambda key: agents.place(self.projects[key], self.data["own"]["at"][key])),
                                    (self.data["without"]["programs"], self.gaps, lambda key: self.projects[key]["url"])):
            part = page.split('<section class="fields" id="')[-1]
            self.assertEqual(sorted(unescape(link) for link in re.findall(r'<li[^>]*><a href="([^"]+)">', part)), sorted(map(address, keys)))

    def test_a_server_is_found_by_the_job_of_its_program(self):
        words = agents.jobs(self.rows)
        self.assertIn("spreadsheet", words["libreoffice"])
        rows = dict(re.findall(r'<tr id="([^"]+)" data-kind="[a-z]+" data-words="([^"]*)"', self.agents))
        self.assertIn(words["gimp"], unescape(rows["gimp-mcp"]))
        self.assertIn("spreadsheet", rows["excel-mcp"].split())

    def page(self, parts, asked=(), address=""):
        """What lists.js shows when the page opens, and after each thing that is typed and pressed."""
        run = subprocess.run([shutil.which("node"), str(Path(__file__).resolve().parent / "lists.mjs")],
                             input=json.dumps({"parts": parts, "asked": asked, "address": address}).encode(), capture_output=True, check=True, timeout=60)
        return json.loads(run.stdout)

    @unittest.skipUnless(shutil.which("node"), "needs Node")
    def test_the_search_finds_the_job_and_not_the_whole_part(self):
        parts = []
        for part in re.findall(r'<section class="part".*?</section>|<section class="fields" id="own">.*?</section>', self.agents, re.DOTALL):
            rows = [{"kind": kind or None, "name": name, "text": unescape(re.sub("<[^>]+>", "", row) + " " + (words or ""))} for kind, words, row, name in
                    re.findall(r'<(?:tr id="[^"]+" data-kind="([a-z]+)"|li)(?: data-words="([^"]*)")?>((?:<th scope="row">)?<a [^>]*>(.*?)</a>.*?)</(?:tr|li)>', part)]
            parts.append({"title": re.search("<h2>(.*?)</h2>", part)[1], "rows": rows})
        self.assertEqual(sum(len(part["rows"]) for part in parts), len(agents.entries(self.data)) + len(self.data["own"]["at"]))
        asked = [["make slides", ""], ["e-mail", ""], ["email", ""], ["email server", "skill"], ["mcp", ""], ["maps", ""], ["zzzz", ""], ["", "skill"]]
        slides, dash, email, by_title, everything, maps, nothing, skills = (
            [row["name"] for part, fit in zip(parts, fits, strict=True) for row, yes in zip(part["rows"], fit, strict=True) if yes] for fits in (state["shown"] for state in self.page(parts, asked)[1:]))
        self.assertIn("PPT Master", slides)
        self.assertIn("Thunderbird MCP", email)
        self.assertLess(len(email), 40)
        self.assertNotIn("Ableton MCP", maps)
        self.assertEqual((dash, nothing, len(everything)), (email, [], sum(len(part["rows"]) for part in parts)))
        self.assertIn("Marketing Skills", by_title)  # no skill says mail, so the ones in "Mail, chat and planning"
        self.assertNotIn("Blender skills", by_title)
        self.assertEqual(len(skills), sum(entry["kind"] == "skill" for entry in agents.entries(self.data).values()))

    @unittest.skipUnless(shutil.which("node"), "needs Node")
    def test_the_page_shows_what_it_was_asked_and_keeps_it_in_the_address(self):
        parts = [{"title": "Pictures", "rows": [{"kind": "server", "text": "GIMP MCP"}, {"kind": "skill", "text": "GIMP skills"}]},
                 {"title": "Music", "rows": [{"kind": "tool", "text": "Ardour"}]}, {"title": "Their own", "rows": [{"kind": None, "text": "Krita"}]}]
        opened, gimp, skill, nothing, all_again = self.page(parts, [["gimp", ""], ["gimp", "skill"], ["zzzz", ""], ["", ""]])
        whole = {"shown": [[True, True], [True], [True]], "parts": [True] * 3, "found": "", "jump": True, "ready": True, "typed": "", "pressed": [""]}
        self.assertEqual({**opened, "pressed": [""]}, whole)
        self.assertEqual(all_again, {**whole, "url": "/agents/"})
        self.assertEqual(gimp, {**whole, "shown": [[True, True], [False], [False]], "parts": [True, False, False], "found": "2 found",
                                "jump": False, "typed": "gimp", "url": "?q=gimp"})
        self.assertEqual((skill["shown"][0], skill["found"], skill["pressed"], skill["url"]), ([False, True], "1 found", ["skill"], "?q=gimp&kind=skill"))
        self.assertEqual((nothing["parts"], nothing["found"]), ([False] * 3, "Nothing found. Try another word."))
        self.assertEqual(self.page(parts, address="?q=gimp&kind=skill")[0], skill)
        self.assertEqual(self.page(parts, address="?kind=server")[0]["shown"], [[True, False], [False], [True]])

    def test_the_field_that_misses_most_comes_first_and_its_bar_adds_up(self):
        fields = re.search(r'<table class="fielded">.*?<tbody>(.*?)</tbody>', self.gaps, re.DOTALL).group(1)
        found = re.findall(r'<a href="([^"]+)">.*?data-is="Missing">(\d+)<.*?data-is="Almost">(\d+)<.*?data-is="Covered">(\d+)<', fields)
        inside = {webpage.path(key): [t for t in self.rows if t["category"] == key] for key in self.categories}
        self.assertEqual({address: sum(map(int, counts)) for address, *counts in found}, {address: len(tools) for address, tools in inside.items()})
        weights = [gaps.weight(inside[address]) for address, *_ in found]
        self.assertEqual(weights, sorted(weights, reverse=True))

    def test_a_bar_is_as_long_as_what_it_counts(self):
        places = {"a": ["mac", "ios"], "b": ["linux"], "c": ["device"], "shut": ["ios"]}
        projects = {key: {"places": where, "grade": "closed" if key == "shut" else "clean"} for key, where in places.items()}
        tool = lambda category, *matches: {"category": category, "status": "exists", "matches": matches}
        rows = [tool("design", ("a", "full")), tool("audio", ("b", "full"), ("a", "part"), ("shut", "full")), tool("office", ("c", "full")),
                {**tool("video", ("a", "full")), "status": "partial"}]
        found = gaps.systems(projects, rows)
        self.assertEqual({key: found[key] for key in ("programs_covered", "on_ios", "making", "making_ios")},
                         {"programs_covered": 2, "on_ios": 1, "making": 2, "making_ios": 1})  # a part, a closed one and a device don't count
        self.assertEqual(re.findall(r'scope="row">([^<]+)<.*?>(\d+)</td></tr>', found["systems"])[:3], [("Linux", "1"), ("Mac", "1"), ("iPhone and iPad", "1")])
        self.assertIn('<rect class="here" width="200.0"', found["systems"])

        drawn = gaps.bar({"missing": 10, "almost": 0, "covered": 30}, 40)
        self.assertEqual(re.findall(r'class="(\w+)" x="([\d.]+)" width="([\d.]+)"', drawn), [("missing", "0.0", "98.0"), ("covered", "100.0", "298.0")])

    def test_the_most_useful_work_comes_first(self):
        queue = catalogue.sort_queue(self.rows)
        for action in webpage.PLAN:
            part = re.search(rf'<section class="part" id="{action}">.*?</section>', self.gaps, re.DOTALL).group()
            wanted = [t["id"] for t in queue if t["action"] == action]
            self.assertEqual(re.findall(r'<th scope="row"><a href="/[^#"]+#([^"]+)">', part), wanted[:gaps.MOST])
            self.assertIn(f"<span>{len(wanted)}</span></h2>", part)


if __name__ == "__main__":
    unittest.main()
