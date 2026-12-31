"""An engine builds whatever the brief says, so a spec has to be complete before it starts."""

import pathlib
import subprocess
import sys
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

import catalogue
from scripts import brief

SOURCE = "https://example.org/help"


def spec(engine="craft-anything", jobs=10, **changes):
    job = {"does": "Add a thing.", "base": "no", "source": SOURCE}
    return {"engine": engine, "goal": "A thing.", "jobs": [dict(job) for _ in range(jobs)], **changes}


def tool(**changes):
    return {"id": "x", "name": "Paid X", "action": "build", "base": ["b"],
            "matches": [("b", "part"), ("c", "part"), ("d", "part")], **changes}


def project(key, licence, grade="clean"):
    return {"name": key.upper(), "url": f"https://example.org/{key}", "licence": licence,
            "grade": grade}


PROJECTS = {"b": project("b", "MIT"), "c": project("c", "GPL-3.0"),
            "d": project("d", "PolyForm", "restricted")}


class Specs(unittest.TestCase):
    def test_every_spec_in_builds_is_ready(self):
        projects, _, rows = catalogue.catalogue()
        tools = {t["id"]: t for t in rows}
        paths = sorted(brief.BUILDS.glob("*.toml"))
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(path.stem):
                read = tomllib.loads(path.read_text())
                self.assertEqual(brief.problems(path.stem, read, tools.get(path.stem)), [])

    def test_a_complete_spec_has_no_problems(self):
        self.assertEqual(brief.problems("x", spec(), tool()), [])
        self.assertEqual(brief.problems("x", spec("bonkbuild", 2), tool()), [])
        self.assertEqual(brief.problems("x", spec(jobs=1), tool(action="help")), [])

    def test_what_stops_an_engine(self):
        for said, broken, about in [
            ("not in the catalogue", spec(), None),
            ("nothing to build", spec(), tool(action="use")),
            ("engine must be", spec("magic"), tool()),
            ("goal is missing", spec(goal=" "), tool()),
            ("10 main jobs", spec(jobs=9), tool()),
            ("https source", spec(jobs=9) | {"jobs": [{"does": "x", "base": "no"}] * 10}, tool()),
            ("needs base", spec() | {"jobs": [{"does": "x", "source": SOURCE}] * 10}, tool()),
            ("unknown field", spec(extra=1), tool()),
            ("doesn't do yet", spec(jobs=0), tool(action="help")),
            ("doesn't do yet", {**spec(jobs=1), "jobs": [{"does": "x", "base": "yes", "source": SOURCE}]},
             tool(action="help")),
        ]:
            with self.subTest(said):
                self.assertIn(said, "\n".join(brief.problems("x", broken, about)))


class Text(unittest.TestCase):
    def test_software_names_the_base_and_leaves_out_what_is_not_open(self):
        text = brief.software(spec(), tool(), PROJECTS)
        self.assertIn("This folder is B (https://example.org/b), under MIT", text)
        self.assertIn("C (GPL-3.0", text)
        self.assertNotIn("PolyForm", text)
        self.assertNotIn("offer to its owners", text)

    def test_a_second_project_to_start_from_is_named_too(self):
        text = brief.software(spec(), tool(base=["b", "c"]), PROJECTS)
        self.assertIn("This folder is B", text)
        self.assertIn("Take what B lacks from C (GPL-3.0, https://example.org/c) first", text)

    def test_helping_a_project_is_one_small_change_to_it(self):
        text = brief.software(spec(jobs=1), tool(action="help"), PROJECTS)
        self.assertIn("# Improve B, for: Paid X", text)
        self.assertIn("offer to its owners", text)
        self.assertIn(brief.HELP_DONE[0], text)
        self.assertNotIn(brief.DONE[0], text)

    def test_one_job_can_be_named(self):
        helped = spec(jobs=3)
        text = brief.software(helped, tool(action="help"), PROJECTS, 2)
        self.assertIn("Do only job 2 above, then stop", text)
        self.assertNotIn("the first job above", text)
        self.assertIn('brief.py x 2)"', brief.start("x", helped, tool(action="help"), PROJECTS, 2)[-1])
        self.assertEqual(brief.problems("x", helped, tool(action="help"), 3), [])
        self.assertIn("there is no job 4", brief.problems("x", helped, tool(action="help"), 4)[0])
        self.assertIn("only for a project we help", brief.problems("x", spec(), tool(), 2)[0])

    def test_software_is_always_built_in_a_clean_room(self):
        for base in (["b"], []):
            command = brief.start("x", spec(), tool(base=base), PROJECTS)[-1]
            self.assertIn("--clean-room", command)
            self.assertNotIn("--deep", command)
            self.assertEqual("--existing edit" in command, bool(base))

    def test_physical_things_go_to_bonkbuild_in_plain_words(self):
        read = spec("bonkbuild", 2)
        self.assertEqual(brief.physical(read), "A thing. Add a thing. Add a thing.")
        self.assertIn(" bonkbuild build ", brief.start("x", read, tool(base=[]), {})[0])

    def test_the_second_ai_gets_the_jobs_and_no_opinion(self):
        text = brief.check(spec(jobs=2), tool(), PROJECTS)
        self.assertIn("2. Add a thing. Described at " + SOURCE, text)
        self.assertIn("B (https://example.org/b, MIT)", text)
        self.assertNotRegex(text, "doesn't do this|does this already")  # what the builder's side thinks
        self.assertNotIn("Work from public pages", text)
        one = brief.check(spec(jobs=2), tool(action="help"), PROJECTS, 2)
        self.assertIn("Only job 2 was built", one)

    def test_only_a_real_job_can_be_named(self):
        for words, code in ((["expensify", "0", "check"], 1), (["ai-mesh-cleanup", "0"], 1), (["ai-mesh-cleanup", "1", "check"], 0), ([], 0)):
            done = subprocess.run([sys.executable, str(ROOT / "scripts/brief.py"), *words], capture_output=True, text=True)
            self.assertEqual(done.returncode, code, words)

    def test_a_plan_that_starts_from_nothing_names_no_project_to_start_from(self):
        plan = spec(searched=["GitHub: x"], jobs=1) | {"jobs": [{"does": "Add a thing.", "source": [SOURCE, "https://example.org/2"]}] * 10}
        self.assertEqual(brief.problems("x", plan, tool()), [])
        self.assertNotIn("Start from", brief.software(plan, tool(), PROJECTS))
        self.assertIn(f"{SOURCE} and https://example.org/2", brief.software(plan, tool(), PROJECTS))
        self.assertEqual(len(brief.start("x", plan, tool(), PROJECTS)), 1)

    def test_what_is_next_follows_the_build_list(self):
        rows = [tool(id="c", name="C", first=2), tool(id="a", name="A", first=1), tool(id="z", name="Z")]
        self.assertEqual(brief.queue(rows, {"a"}, {"c"}),
                         ["1. A (a): ten jobs tried, no spec", "2. C (c): ten jobs not tried, spec written"])

    def test_finished_means_what_the_readme_promises(self):
        readme = (ROOT / "README.md").read_text()
        for line in brief.DONE:
            self.assertIn(line, readme)


if __name__ == "__main__":
    unittest.main()
