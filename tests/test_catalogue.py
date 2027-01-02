"""How facts become a status, an action and a place in the queue."""

import pathlib
import sys
import unittest
import unittest.mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))

import catalogue


def facts(kind="open", paid=None, commits=100, archived=False, created="2020-01-01"):
    return {
        "licences": [{"path": "LICENSE", "kind": kind, "name": "MIT"}],
        "paid_licences": [{"path": "ee/LICENSE", "kind": paid, "name": None}] if paid else [],
        "commits_year": commits, "archived": archived, "created": created,
        "fetched": "2026-12-24", "host_licence": "MIT",
    }


def project(grade="clean", health="active", young=False, stars=10, places="mac"):
    return {"grade": grade, "health": health, "young": young, "stars": stars, "places": places.split()}


def assess(projects, **tool):
    projects = {key: {"id": key, **value} for key, value in projects.items()}
    return catalogue.assess("tool", {"name": "Tool", "pain": 3, "effort": 2, **tool}, "x", projects)


class Grade(unittest.TestCase):
    def test_grades(self):
        self.assertEqual(catalogue.grade(facts()), "clean")
        self.assertEqual(catalogue.grade(facts("mixed")), "open-core")
        self.assertEqual(catalogue.grade(facts(paid="unknown")), "open-core")
        self.assertEqual(catalogue.grade(facts("restricted")), "restricted")

    def test_unclear_licence_needs_a_person(self):
        self.assertIsNone(catalogue.grade(facts("unknown")))
        self.assertEqual(catalogue.grade(facts("unknown"), {"grade": "clean"}), "clean")


class Health(unittest.TestCase):
    def test_commit_limits(self):
        for commits, expected in [(12, "active"), (11, "quiet"), (1, "quiet"), (0, "dormant")]:
            self.assertEqual(catalogue.health(facts(commits=commits)), expected)

    def test_archived_is_stopped_however_busy_it_was(self):
        self.assertEqual(catalogue.health(facts(commits=500, archived=True)), "dormant")

    def test_young(self):
        self.assertTrue(catalogue.is_young(facts(created="2025-12-25")))
        self.assertFalse(catalogue.is_young(facts(created="2025-12-24")))
        self.assertFalse(catalogue.is_young(facts(created="2026-12-01"), {"created": "2020-01-01"}))


class Assess(unittest.TestCase):
    def outcome(self, projects, **tool):
        found = assess(projects, **tool)
        return found["status"], found["action"], found["base"]

    def test_settled_clean_project_is_enough(self):
        self.assertEqual(self.outcome({"a": project()}, full=["a"]), ("exists", "use", ["a"]))

    def test_young_project_gets_help_not_a_rival(self):
        self.assertEqual(self.outcome({"a": project(young=True)}, full=["a"]), ("young", "help", ["a"]))

    def test_unfinished_project_gets_help_even_when_paid_one_is_done(self):
        found = self.outcome({"a": project(), "b": project("open-core")}, coming=["a"], full=["b"])
        self.assertEqual(found, ("young", "help", ["a"]))

    def test_stalled_clean_project_needs_a_maintainer(self):
        found = self.outcome({"a": project(health="quiet")}, full=["a"])
        self.assertEqual(found, ("at-risk", "maintain", ["a"]))

    def test_paid_parts_mean_fork(self):
        found = self.outcome({"a": project("open-core")}, full=["a"])
        self.assertEqual(found, ("open-core", "fork", ["a"]))

    def test_restricted_or_partial_means_build(self):
        self.assertEqual(self.outcome({"a": project("restricted")}, full=["a"]), ("partial", "build", []))
        self.assertEqual(self.outcome({"a": project()}, part=["a"]), ("partial", "build", []))
        self.assertEqual(self.outcome({}), ("none", "build", []))

    def test_never_suggests_a_restricted_or_stopped_project(self):
        found = assess({"a": project("restricted", stars=999), "b": project(health="dormant"),
                        "c": project()}, part=["a", "b", "c"])
        self.assertEqual(found["today"], "c")

    def test_existing_but_not_good_enough_gets_help(self):
        found = self.outcome({"a": project()}, full=["a"], short=True)
        self.assertEqual(found, ("behind", "help", ["a"]))

    def test_short_changes_nothing_that_is_already_a_gap(self):
        for grade, status in (("clean", "young"), ("open-core", "open-core")):
            found = self.outcome({"a": project(grade, young=grade == "clean")}, full=["a"], short=True)
            self.assertEqual(found[0], status)

    def test_hand_picked_action_wins(self):
        found = self.outcome({"a": project(), "b": project(young=True)}, full=["a", "b"], do="help",
                             base=["b"])
        self.assertEqual(found, ("exists", "help", ["b"]))


class Places(unittest.TestCase):
    def test_only_what_earned_the_state_counts(self):
        projects = {"good": project(places="linux"), "new": project(young=True, places="mac"),
                    "paid": project("open-core", places="ios"), "bit": project(places="web")}
        found = assess(projects, full=["good", "new", "paid"], part=["bit"])
        self.assertEqual((found["status"], found["places"]), ("exists", ["linux"]))
        found = assess(projects, full=["new", "paid"], part=["bit"])
        self.assertEqual((found["status"], found["places"]), ("young", ["mac"]))
        found = assess(projects, full=["paid"], part=["bit"])
        self.assertEqual((found["status"], found["places"]), ("open-core", ["ios"]))

    def test_a_missing_tool_has_the_places_of_what_does_a_part(self):
        projects = {"a": project(places="windows vr"), "b": project(places="mac"), "off": project("restricted", places="ios")}
        self.assertEqual(assess(projects, part=["a", "b", "off"])["places"], ["mac", "windows", "vr"])
        self.assertEqual(assess({})["places"], [])

    def test_a_creative_commons_licence_that_counts_as_open_is_marked(self):
        for licence, grade, marked in (("CC-BY-SA-4.0", "clean", True), ("CC0-1.0", "clean", True), ("MIT", "clean", False),
                                       ("CC BY-NC 4.0", "restricted", False), (None, "clean", False)):
            self.assertIs(catalogue.creative({"licence": licence, "grade": grade}), marked, licence)


class Archive(unittest.TestCase):
    def gone(self, projects, tools, helpers=None):
        projects = {key: {"id": key, **value} for key, value in projects.items()}
        return catalogue.retire({"x": {"title": "X", "tools": tools}}, projects, helpers or HELPERS)

    def test_a_stopped_project_goes_when_a_settled_one_does_the_whole_job(self):
        projects = {"old": project(health="dormant"), "new": project()}
        self.assertEqual(self.gone(projects, {"t": {"full": ["old", "new"]}}), {"old": ["t"]})
        self.assertEqual(self.gone(projects, {"t": {"full": ["new"], "part": ["old"]}, "u": {"full": ["new"], "coming": ["old"]}}), {"old": ["t", "u"]})

    def test_it_stays_while_somebody_would_miss_it(self):
        old = {"old": project(health="dormant")}
        for other, tools in (
                ({}, {"t": {"full": ["old"]}}),  # nothing else does it
                ({"new": project()}, {"t": {"full": ["old"], "part": ["new"]}}),  # the other one does less
                ({"new": project()}, {"t": {"part": ["old", "new"]}}),  # the other one may do another part
                ({"new": project()}, {"t": {"full": ["old"], "coming": ["new"]}}),
                ({"new": project()}, {"t": {"full": ["old", "new"]}, "u": {"part": ["old"]}}),  # the only one for another tool
                ({"new": project(young=True)}, {"t": {"full": ["old", "new"]}}),
                ({"new": project(health="dormant")}, {"t": {"full": ["old", "new"]}}),
                ({"new": project("open-core")}, {"t": {"full": ["old", "new"]}}),  # less open
                ({"new": project("restricted")}, {"t": {"full": ["old", "new"]}}),
                ({"new": project()}, {"t": {"full": ["old", "new"], "base": ["old"]}})):  # picked by hand
            self.assertEqual(self.gone(old | other, tools), {}, tools)

    def test_what_is_still_worked_on_never_goes(self):
        for health in ("active", "quiet"):
            self.assertEqual(self.gone({"a": project(health=health), "b": project()}, {"t": {"full": ["a", "b"]}}), {})

    def test_what_ai_agents_use_stays(self):
        projects, tools = {"old": project(health="dormant"), "new": project()}, {"t": {"full": ["old", "new"]}}
        for part in ({"groups": {"g": {"items": {"old": {"kind": "server"}}}}}, {"groups": {"g": {"items": {"s": {"for": ["old"]}}}}},
                     {"own": {"at": {"old": "mcp"}}}, {"without": {"programs": ["old"]}}):
            self.assertEqual(self.gone(projects, tools, HELPERS | part), {}, part)

    def test_it_leaves_the_list_and_no_tool_changes_its_status(self):
        projects, tools, overrides, facts, _ = catalogue.load()
        described = catalogue.describe(projects, overrides, facts)
        before = {key: catalogue.assess(key, tool, "x", described) for group in tools.values() for key, tool in group["tools"].items()}
        listed, _, rows = catalogue.catalogue()
        archive = {key for key, found in listed.items() if found["retired"]}
        for tool in rows:
            self.assertFalse(archive & {key for key, _ in tool["matches"]}, tool["id"])
            for field in ("status", "action", "base", "today"):
                self.assertEqual(tool[field], before[tool["id"]][field], tool["id"])


class Queue(unittest.TestCase):
    def test_score(self):
        self.assertEqual(catalogue.score({"pain": 5, "effort": 1}), 25)
        self.assertEqual(catalogue.score({"pain": 4, "effort": 2, "asked": True}), 21)


HELPERS = {"groups": {}, "own": {"at": {}}, "without": {"programs": []}}  # no servers or skills for AI agents


class Problems(unittest.TestCase):
    def find(self, tool, overrides=None, page="https://t.example/", project=("A", "a/a", "mac web")):
        tools = {"x": {"title": "X", "tools": {"t": {"name": "T", "pain": 1, "effort": 1, **tool}}}}
        return catalogue.problems({"a": project}, tools, overrides or {}, {"a": facts()},
                                  {"t": [page]} if page else {}, HELPERS)

    def test_every_tool_needs_its_makers_page(self):
        for page in (None, "http://t.example/"):
            self.assertTrue(self.find({"full": ["a"]}, page=page), page)

    def test_every_project_says_where_it_runs(self):
        for project in (("A", "a/a"), ("A", "a/a", ""), ("A", "a/a", "amiga"), ("A", "a/a", "web mac"), ("A", "a/a", "mac mac")):
            self.assertIn("say where it runs", " ".join(self.find({"full": ["a"]}, project=project)), project)

    def test_good_data_has_none(self):
        self.assertEqual(self.find({"full": ["a"]}), [])

    def test_short_needs_a_note_and_a_source(self):
        good = {"full": ["a"], "short": True, "note": "Slow.", "source": "https://a.example/issue"}
        self.assertEqual(self.find(good), [])
        for missing in ("note", "source"):
            self.assertTrue(self.find({k: v for k, v in good.items() if k != missing}), missing)
        self.assertTrue(self.find({**good, "source": "http://a.example"}))
        self.assertTrue(self.find({**good, "short": "yes"}))

    def test_catches_mistakes(self):
        for tool in ({"full": ["a", "nope"]}, {"full": ["a"], "pain": 6}, {"full": ["a"], "part": ["a"]},
                     {"full": ["a"], "do": "fork"}, {"full": ["a"], "typo": 1}, {"full": ["a"], "first": 1},
                     {}):
            self.assertTrue(self.find(tool), tool)

    def test_every_project_is_used_by_a_paid_tool_or_an_agent(self):
        self.assertIn("a: project not used by any tool", self.find({}))
        for_agents = {"g": {"title": "G", "items": {"a": {"kind": "server", "does": "Something"}}}}
        with unittest.mock.patch.dict(HELPERS, groups=for_agents):
            self.assertEqual(self.find({}), [])

    def test_a_project_is_only_listed_after_its_security_check(self):
        self.assertEqual(catalogue.unchecked({"a": (), "b": ()}, {"a": {"on": "2027-01-02"}, "gone": {}}), ["b: no security check yet, see docs/safety.md"])

    def test_correction_needs_a_source(self):
        self.assertTrue(self.find({"full": ["a"]}, {"a": {"grade": "clean", "why": "Because."}}))


if __name__ == "__main__":
    unittest.main()
