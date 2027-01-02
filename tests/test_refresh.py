"""The daily check publishes on its own, so it must set aside whatever could be wrong or needs judgement."""

import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]  # the scripts import each other by their own names

from scripts import refresh


def facts(repo="acme/draw", kind="open", name="MIT", **changes):
    return {"repo": repo, "url": f"https://github.com/{repo}", "created": "2020-01-01", "archived": False,
            "licences": [{"path": "LICENSE", "kind": kind, "name": name}], "paid_licences": [],
            "host_licence": None, "commits_year": 50, "stars": 10, "fetched": "2026-12-24"} | changes


class Doubt(unittest.TestCase):
    def test_numbers_may_change_on_their_own(self):
        self.assertIsNone(refresh.doubt(facts(), facts(stars=90, commits_year=0, archived=True, fetched="2026-12-31")))

    def test_a_licence_change_is_for_a_person(self):
        for new in (facts(kind="restricted", name="Business Source License"), facts(name="GPL-3.0"),
                    facts(paid_licences=[{"path": "ee/LICENSE", "kind": "unknown", "name": None}])):
            self.assertIn("licence", refresh.doubt(facts(), new))

    def test_an_unreadable_licence_is_for_a_person(self):
        self.assertIn("licence", refresh.doubt(facts(), facts(licences=[])))

    def test_a_licence_a_person_already_settled_is_left_alone(self):
        unclear = facts(kind="unknown", name=None)
        self.assertIsNone(refresh.doubt(unclear, unclear | {"stars": 11}))

    def test_a_move_is_for_a_person(self):
        self.assertIn("other/draw", refresh.doubt(facts(), facts("other/draw")))
        self.assertIsNone(refresh.doubt(facts("acme/draw"), facts("Acme/Draw")))

    def test_someone_else_took_the_address(self):
        self.assertIn("2026-12-30", refresh.doubt(facts(), facts(created="2026-12-30")))


class Due(unittest.TestCase):
    def test_the_oldest_come_first_and_what_was_set_aside_comes_back(self):
        found = {"b": {"fetched": "2026-12-24"}, "a": {"fetched": "2026-12-31"}, "c": {"fetched": "2026-12-25"}}
        self.assertEqual(refresh.due(found, "fetched", 2), ["b", "c"])
        self.assertEqual(refresh.due(found, "fetched", 9), ["b", "c", "a"])

    def test_a_week_is_enough_however_long_the_list_gets(self):
        for size in (1, 708, 1400, 5000):
            found = {str(key): {"fetched": "2026-12-24"} for key in range(size)}
            for day in range(25, 31):
                for key in refresh.due(found, "fetched"):
                    found[key] = {"fetched": f"2026-12-{day}"}
            self.assertNotIn("2026-12-24", [facts["fetched"] for facts in found.values()])


class Settled(unittest.TestCase):
    def test_what_is_in_doubt_keeps_its_old_facts(self):
        old = {"good": facts(), "sold": facts(), "gone": facts(), "down": facts()}
        new = {"good": facts(stars=99), "sold": facts("other/draw", stars=99)}
        failed = {"gone": "FetchError: not found", "down": "FetchError: timed out"}
        kept, doubts = refresh.settle(old, new, failed, "2026-12-31")
        self.assertEqual({key: value["stars"] for key, value in kept.items()},
                         {"good": 99, "sold": 10, "gone": 10, "down": 10})
        self.assertEqual(set(doubts), {"sold", "gone"})  # down is tried again tomorrow
        self.assertIn("gone", doubts["gone"])


    def test_weeks_without_an_answer_are_reported(self):
        failed = {"down": "FetchError: timed out"}
        self.assertEqual(refresh.settle({"down": facts()}, {}, failed, "2027-01-14")[1], {})
        self.assertIn("2026-12-24", refresh.settle({"down": facts()}, {}, failed, "2027-01-15")[1]["down"])

    def test_pages_in_doubt_keep_their_date_so_they_come_back(self):
        good, moved = {"checked": "2026-12-24", "status": 200}, {"checked": "2026-12-31", "status": 200}
        known = refresh.keep({"a": good, "b": good}, {"a": moved, "b": moved, "new": moved}, {"b": "", "new": ""})
        self.assertEqual({url: record["checked"] for url, record in known.items()},
                         {"a": "2026-12-31", "b": "2026-12-24"})


class Stop(unittest.TestCase):
    def test_a_bad_day_publishes_nothing(self):
        self.assertIsNone(refresh.stop(read=140, failed=10, changed=5))
        self.assertIn("read", refresh.stop(read=90, failed=60, changed=0))
        self.assertIn("read", refresh.stop(read=0, failed=0, changed=0))
        self.assertIn("status", refresh.stop(read=150, failed=0, changed=refresh.MOST_CHANGES + 1))
        self.assertIn("archive", refresh.stop(read=150, failed=0, changed=0, moved=refresh.MOST_CHANGES + 1))


class Archive(unittest.TestCase):
    PROJECTS = {"old": ("Old", "a/old", "mac"), "new": ("New", "a/new", "mac")}
    TOOLS = {"x": {"title": "X", "tools": {"t": {"name": "T", "pain": 1, "effort": 1, "full": ["old", "new"]}}}}

    def archive(self, **old):
        known = {"description": None, "homepage": None, "language": None, "people": 1, "last_commit": "2025-06-01"}
        return refresh.archive(self.PROJECTS, self.TOOLS, {}, {"old": facts() | known | old, "new": facts() | known})

    def test_a_project_goes_when_it_stops_and_comes_back_when_work_starts_again(self):
        working, stopped, closed = self.archive(), self.archive(commits_year=0), self.archive(archived=True)
        self.assertEqual((working, stopped, closed), (set(), {"old"}, {"old"}))
        self.assertEqual(refresh.moves(working, stopped, self.PROJECTS), ["Old: stopped, now in the archive"])
        self.assertEqual(refresh.moves(stopped, working, self.PROJECTS), ["Old: back from the archive"])
        self.assertEqual(refresh.moves(stopped, closed, self.PROJECTS), [])


class Report(unittest.TestCase):
    def test_strangers_text_cannot_become_a_link_or_a_mention(self):
        line = refresh.quoted("@someone [free](https://bad.example) `x`\n# Title <img src=x>")
        self.assertEqual(line, "`@someone [free](https://bad.example) 'x' # Title <img src=x>`")

    def test_nothing_to_judge_is_an_empty_report(self):
        self.assertEqual(refresh.report({}, []), "")

    def test_the_report_names_the_project_and_the_way_to_accept(self):
        said = refresh.report({"draw": ("Draw", "https://github.com/acme/draw", "is gone")},
                              [("Acme Draw", "https://acme.com/", "is gone (404)")])
        self.assertIn("Draw", said)
        self.assertIn("scripts/fetch.py draw", said)
        self.assertIn("https://acme.com/", said)


if __name__ == "__main__":
    unittest.main()
