"""How facts become a status, an action and a place in the queue."""

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))

import catalogue


def facts(kind="open", paid=None, commits=100, archived=False, created="2020-01-01"):
    return {
        "licences": [{"path": "LICENSE", "kind": kind, "name": "MIT"}],
        "paid_licences": [{"path": "ee/LICENSE", "kind": paid, "name": None}] if paid else [],
        "commits_year": commits, "archived": archived, "created": created,
        "fetched": "2026-12-24", "host_licence": "MIT",
    }


def project(grade="clean", health="active", young=False, stars=10):
    return {"grade": grade, "health": health, "young": young, "stars": stars}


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


class Queue(unittest.TestCase):
    def test_score(self):
        self.assertEqual(catalogue.score({"pain": 5, "effort": 1}), 25)
        self.assertEqual(catalogue.score({"pain": 4, "effort": 2, "asked": True}), 21)


class Problems(unittest.TestCase):
    def find(self, tool, overrides=None, page="https://t.example/"):
        tools = {"x": {"title": "X", "tools": {"t": {"name": "T", "pain": 1, "effort": 1, **tool}}}}
        return catalogue.problems({"a": ["A", "a/a"]}, tools, overrides or {}, {"a": facts()},
                                  {"t": [page]} if page else {})

    def test_every_tool_needs_its_makers_page(self):
        for page in (None, "http://t.example/"):
            self.assertTrue(self.find({"full": ["a"]}, page=page), page)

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

    def test_correction_needs_a_source(self):
        self.assertTrue(self.find({"full": ["a"]}, {"a": {"grade": "clean", "why": "Because."}}))


if __name__ == "__main__":
    unittest.main()
