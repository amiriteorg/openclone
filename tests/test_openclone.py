"""The cloning tool. An engine builds whatever the plan says, so a plan has to be complete before it starts. And a proof only
counts for the version that it was made with."""

import contextlib
import importlib.util
import io
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
import tomllib
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "openclone" / "scripts" / "openclone.py"
spec = importlib.util.spec_from_file_location("openclone", SCRIPT)
openclone = importlib.util.module_from_spec(spec)
spec.loader.exec_module(openclone)

sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from scripts import catalogue, cloned, machine  # noqa: E402

SOURCE = "https://example.org/help"
LIST = json.loads(machine.FILE.read_text(encoding="utf-8"))
# The hook that runs these tests before a push names this repository in the environment. The ones that they make are elsewhere.
for name in openclone.ELSEWHERE:
    os.environ.pop(name, None)

BASE = {"name": "B", "url": "https://example.org/b", "licence": "MIT", "revision": "a" * 40}


def plan(jobs=10, base=BASE, **changes):
    job = {"source": SOURCE} | ({"base": "no"} if base else {})
    spec = {"name": "Paid X", "engine": "craft-anything", "goal": "A thing.", "jobs": [{"does": f"Add thing {at}.", "done": f"The saved file holds thing {at}, once and in its place."} | job for at in range(1, jobs + 1)]}
    return spec | ({"base": dict(base)} if base else {"searched": [f"{place}, for paid things: nothing open" for place in ("GitHub", "the web", "Codeberg")]}) | changes


def project(key, licence, grade="clean", **more):
    return {"name": key.upper(), "url": f"https://example.org/{key}", "licence": licence, "grade": grade, "health": "active", **more}


def tool(key, name, **more):
    return {"id": key, "name": name, "is": "Doing things", "field": "design", "state": "missing", "status": "none", "do": "build", "pain": 3, "effort": 2,
            "score": 12, "maker": ["https://example.org/"], "page": f"https://openclone.sh/design/#{key}", **more}


SMALL = {"format": 1, "fields": {"design": "Design"}, "tools": {
    "paid-x": tool("paid-x", "Paid X", start=["b", "c"], use="b", open={"b": "part", "c": "part", "d": "part", "e": "part"}),
    "helped": tool("helped", "Helped", do="help", state="almost", start=["b"], use="b", open={"b": "full"}, tried="https://openclone.sh/helped/", jobs=[
        {"does": "Open a file.", "done": "It opens.", "source": SOURCE, "in": {"b": {"works": "yes", "note": "Fine."}}},
        {"does": "Print it.", "done": "Ink on paper.", "source": SOURCE, "in": {"b": {"works": "partly", "note": 'Only "black".'}}}]),
    "covered": tool("covered", "Covered", do="use", state="covered", use="b", open={"b": "full"}),
}, "projects": {"b": project("b", "MIT"), "c": project("c", "GPL-3.0"), "d": project("d", "PolyForm", "restricted"), "e": project("e", "Apache-2.0")}}


def ask(*words, folder=None):
    """The tool as a person starts it: (what it returns, what it says, what it complains about)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), contextlib.chdir(folder or ROOT):
        try:
            code = openclone.main([str(word) for word in words])
        except SystemExit as end:
            code = end.code
    return code, out.getvalue(), err.getvalue()


class Folder(unittest.TestCase):
    """A place of its own, with a small catalogue."""

    def setUp(self):
        held = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(held.cleanup)
        self.top = pathlib.Path(held.name).resolve()
        self.folder = self.top / "work"
        self.folder.mkdir()
        self.list = self.top / "catalogue.json"
        self.list.write_text(json.dumps(SMALL), encoding="utf-8")
        found = mock.patch.object(openclone, "newest", return_value="b" * 40)
        self.newest = found.start()
        self.addCleanup(found.stop)

    def ask(self, *words):
        return ask("--catalogue", self.list, *words, folder=self.folder)


class Find(unittest.TestCase):
    def test_the_words_that_people_type(self):
        for typed, meant in (("figma", "figma"), ("Electric Quilt", "electric-quilt"), ("free alternative to photoshop", "photoshop"), ("3ds max", "maya"),
                             ("chat gpt", "chatgpt-team"), ("Affinity Photo", "affinity"), ("Pixelmator Pro", "photoshop"), ("trello", "trello")):
            with self.subTest(typed):
                self.assertEqual(openclone.search(LIST, typed)[0][1]["id"], meant)

    def test_every_tool_is_found_by_its_own_name(self):
        lost = [tool["id"] for tool in LIST["tools"].values() if tool["id"] not in [found["id"] for at, found in openclone.search(LIST, tool["name"]) if at == 0]]
        self.assertEqual(lost, [])

    def test_what_is_there_comes_with_what_is_wrong_with_it(self):
        code, said, _ = ask("find", "photoshop")
        self.assertEqual(code, 0)
        for part in ("Krita", "GPL-3.0", "Windows", "https://openclone.sh/photoshop/", LIST["tools"]["photoshop"]["note"]):
            self.assertIn(part, said)

    def test_paid_parts_are_never_called_open(self):
        said = ask("find", "zapier")[1]
        self.assertIn("Activepieces (MIT, but packages/ee is under a paid licence", said)
        self.assertIn("Nothing open does the whole job yet", said)

    def test_an_unlisted_tool_gets_places_to_look_and_not_a_verdict(self):
        code, said, _ = ask("find", "Blobfish Pro 9000")
        self.assertEqual(code, 1)
        for part in ("That doesn't mean that nothing open exists", f"gh search repos {openclone.in_shell('Blobfish Pro 9000 alternative')} --updated {openclone.in_shell('>2')[:2]}20", "codeberg.org", "alternativeto.net", "issues"):
            self.assertIn(part, said)

    def test_a_spelling_mistake(self):
        self.assertIn("Did you mean Adobe Photoshop (photoshop)?", ask("find", "fotoshop")[1])

    def test_for_a_program(self):
        code, said, _ = ask("find", "figma", "--json")
        read = json.loads(said)
        self.assertEqual((code, read["tools"][0]["id"]), (0, "figma"))
        self.assertIn(read["tools"][0]["use"], read["projects"])

    def test_text_from_strangers_cannot_steer_the_terminal(self):
        self.assertEqual(openclone.clean("\x1b[2JHi\u202e\x07 there\n"), "[2JHi there\n")

    def test_next_follows_the_score(self):
        said = ask("next", "--most", "3")[1]
        scores = [LIST["tools"][key]["score"] for key in re.findall(r"^  ([a-z0-9-]+):", said, re.M)]
        self.assertEqual(scores, sorted((t["score"] for t in LIST["tools"].values() if t["do"] != "use"), reverse=True)[:3])
        self.assertIn("nothing on the list", ask("next", "zzzzz")[2].lower())


class List(unittest.TestCase):
    """The catalogue as programs read it."""

    def test_it_holds_every_tool_and_project(self):
        projects, _, rows = catalogue.catalogue()
        self.assertEqual((list(LIST["tools"]), list(LIST["projects"])), ([row["id"] for row in rows], list(projects)))
        for tool in LIST["tools"].values():
            self.assertLessEqual({*tool.get("open", {}), *tool.get("start", []), *filter(None, [tool.get("use")])}, set(LIST["projects"]))

    def test_small_changes_every_day_stay_out(self):
        self.assertEqual([machine.rounded(n) for n in (0, 7, 42, 187, 26350, 100400)], [0, 7, 42, 190, 26000, 100000])
        self.assertTrue(all(re.fullmatch(r"\d{4}-\d\d", p["changed"]) for p in LIST["projects"].values() if "changed" in p))

    def test_paid_parts_are_named(self):
        self.assertEqual(LIST["projects"]["activepieces"]["paid"], ["packages/ee"])

    def test_the_results_of_our_ten_jobs_come_with_it(self):
        jobs = LIST["tools"]["photoshop"]["jobs"]
        self.assertEqual((len(jobs), jobs[1]["in"]["photocraft"]["works"]), (10, "partly"))
        self.assertNotIn("jobs", LIST["tools"]["premiere"])  # a film has steps

    def test_yesterdays_list_is_used_again_and_an_old_one_only_without_a_connection(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "deep" / "catalogue.json"
            answer = mock.MagicMock()
            answer.__enter__.return_value.read.return_value = b'{"format": 1}'
            with mock.patch.object(openclone.urllib.request, "urlopen", return_value=answer) as opened:
                self.assertEqual((openclone.fetched(path), openclone.fetched(path)), (b'{"format": 1}',) * 2)
                self.assertEqual(opened.call_count, 1)
                self.assertEqual(opened.call_args[0][0].headers, {"User-agent": "openclone"})
            os.utime(path, (time.time() - 3 * openclone.DAY,) * 2)
            with mock.patch.object(openclone.urllib.request, "urlopen", side_effect=OSError("no net")), contextlib.redirect_stderr(io.StringIO()) as said:
                self.assertEqual(openclone.fetched(path), b'{"format": 1}')
                self.assertIn("can't be reached", said.getvalue())
                with self.assertRaisesRegex(openclone.Stop, "no net"):
                    openclone.fetched(path.with_name("none.json"))

    def test_a_page_that_is_not_the_list_never_takes_its_place(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "catalogue.json"
            answer = mock.MagicMock()
            answer.__enter__.return_value.read.return_value = b"<html>Sign in to this network</html>"
            with mock.patch.object(openclone.urllib.request, "urlopen", return_value=answer), self.assertRaises(openclone.Stop):
                openclone.fetched(path)
            self.assertFalse(path.exists())


class Plans(Folder):
    def test_every_plan_in_builds_is_ready(self):
        paths = sorted((ROOT / "builds").glob("*.toml"))
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(path.stem):
                code, said, wrong = ask("check", "--in", path)
                self.assertEqual((code, wrong), (0, ""), said)
                self.assertEqual(tomllib.loads(path.read_text(encoding="utf-8"))["tool"], path.stem)

    def test_a_complete_plan_has_no_problems(self):
        self.assertEqual(openclone.problems(plan()), [])
        self.assertEqual(openclone.problems(plan(base=None)), [])
        self.assertEqual(openclone.problems(plan(2, engine="bonkbuild", release={"record": "signed.md"})), [])
        self.assertEqual(openclone.problems(plan(1), helping=True), [])

    def test_what_stops_an_engine(self):
        def job(**changes):
            spec = plan()
            spec["jobs"][2] |= changes
            return spec

        for said, broken, helping in [
            ("engine must be", plan(engine="magic"), False),
            ("goal is missing", plan(goal=" "), False),
            ("name is missing", plan(name=None), False),
            ("10 main jobs, not 9", plan(9), False),
            ("at least one job", plan(0, engine="bonkbuild"), False),
            ("job 3: source must be", job(source="http://example.org"), False),
            ("job 3: source must be", job(source="https://see their page"), False),
            ("job 3: source must be", job(source="https://localhost/x"), False),
            ("job 3: source is missing", job(source=None), False),
            ("job 3: source is missing", job(source=[]), False),
            ("job 3: source must be", job(source=[SOURCE, "their page"]), False),
            ("job 3: does, source and base are missing", job(does="", source="", base=""), False),
            ("all jobs: done is missing", plan() | {"jobs": [entry | {"done": ""} for entry in plan()["jobs"]]}, False),
            ("job 3: done must say what anybody can check", job(done="It works very well."), False),
            ("job 3: the same as job 1", job(done="The saved file holds THING 1, once and in its place!"), False),
            ("job 3: base must be", job(base="maybe"), False),
            ("job 3: does is missing", job(does="  "), False),
            ("job 3: done is missing", job(done=""), False),
            ("job 3: the same as job 1", job(does="add THING 1"), False),
            ("job 3: unknown field prof", job(prof="x"), False),
            ("job 3: shows must be", job(shows=["../../.ssh/id_rsa"]), False),
            ("job 3: shows must be", job(shows=["/etc/passwd"]), False),
            ("job 3: shows must be", job(shows=["a.png", "a.png"]), False),
            ("job 3: shows must be", job(shows=["proof.json"]), False),
            ("job 2: a.png is made by job 1 already", plan(2) | {"jobs": [entry | {"shows": ["a.png" if at else "A.png"]} for at, entry in enumerate(plan(2)["jobs"])]}, False),
            ("job 3: shows must be", job(shows=["//example.org/a.png"]), False),
            ("job 3: a proof has to make a file", job(proof="make film"), False),
            ("job 3: this proof does nothing", job(proof="true", shows=["a.png"]), False),
            ("release: scan does nothing", plan(release={"scan": "echo fine"}), False),
            ("release: guides and record", plan(release={"guides": ["README.md", "README.md"]}), False),
            ("release: guides and record", plan(release={"guides": ["../README.md"]}), False),
            ("release: unknown field record", plan(release={"record": "signed.md"}), False),
            ("made must be", plan(made="ftp://example.org"), False),
            ("unknown field extra", plan(extra=1), False),
            ("release: unknown field ship", plan(release={"ship": "x"}), False),
            ("at least 3 places", plan(base=None, searched=["GitHub", " "]), False),
            ("at least 3 places", plan(base=None, searched=["a", "b", "c"]), False),
            ("at least 3 places", plan(base=None, searched=["GitHub, for paid things: nothing open"] * 3), False),
            ("full commit", plan(base=BASE | {"revision": "main"}), False),
            ("base: url", plan(base=BASE | {"url": "git@example.org:b"}), False),
            ("doesn't do yet", plan(0), True),
            ("doesn't do yet", plan(1) | {"jobs": [{"does": "x", "done": "y", "base": "yes", "source": SOURCE}]}, True),
            ("which project do you help", plan(1, base=None), True),
        ]:
            with self.subTest(said):
                self.assertIn(said, "\n".join(openclone.problems(broken, helping)))
        self.assertEqual(openclone.problems(plan(3), True, 4), ["there is no job 4"])
        self.assertEqual(openclone.problems(plan(3), True, 0), ["there is no job 0"])

    def test_a_field_of_the_wrong_kind_is_never_used_as_what_it_is_not(self):
        for said, changes in [('release: guides must be a list', '[release]\nguides = "python3 -c \'print(123)\'"'), ("release: scan must be text", "[release]\nscan = 1"),
                              ("job 1: shows must be a list", '[[jobs]]\nshows = "a.png"'), ("job 1: shows must hold only text", "[[jobs]]\nshows = [1]"),
                              ("jobs must be a list", 'jobs = "x"'), ("under [[jobs]]", "jobs = [1]"), ("base must be a part", 'base = "x"'), ("base: url must be text", "[base]\nurl = 1"),
                              ("searched must hold only text", "searched = [1]")]:
            with self.subTest(said):
                (self.folder / "clone.toml").write_text(changes, encoding="utf-8")
                for command in ("check", "prove", "status", "start"):
                    code, out, wrong = self.ask(command)
                    self.assertEqual((code, out), (1, ""))
                    self.assertIn(said, wrong)

    def test_a_plan_grows_when_its_first_ten_jobs_have_worked(self):
        write(self.folder, plan(12))
        early = "a first version has 10 jobs, not 12"
        for words in (["check"], ["brief"], ["brief", "11"], ["start"], ["start", "11"]):
            code, _, wrong = self.ask(*words)
            self.assertEqual(code, 1, words)
            self.assertIn(early, wrong, words)
        self.assertEqual(self.ask("brief", "3")[0], 0, "one of the first ten can still be mended")
        record = {"works": True, "command": "x", "asked": "a" * 16, "version": "b" * 16, "commit": "c" * 12, "on": "today", "seconds": 1, "system": "", "shows": {}, "said": ""}
        proof = lambda works: (self.folder / "proof.json").write_text(json.dumps({"format": 1, "jobs": {str(at): record | {"works": good} for at, good in works.items()}, "release": {}, "reviews": []}), encoding="utf-8")
        proof(dict.fromkeys(range(1, 11), True) | {4: False})
        self.assertIn(early, self.ask("check")[2], "one of the ten doesn't work")
        proof(dict.fromkeys(range(1, 11), True))
        self.assertEqual(self.ask("check")[::2], (0, ""))
        said = self.ask("brief", "11")[1]
        self.assertIn("These worked when they were last proved. Keep them working: 1. Add thing 1. 2. Add thing 2.", said)
        self.assertIn("Later, and not now: 12. Add thing 12.", said)
        self.assertIn("- This time, do only job 11 above.", said)
        self.assertNotIn("Later, and not now", self.ask("brief")[1])
        said = self.ask("fill")[1]
        self.assertIn("10 of its 12 jobs have worked. Find out what it still lacks.", said)
        self.assertIn("as jobs 13 and up, 10 at most", said)
        proof(dict.fromkeys(range(1, 10), True))
        self.assertNotIn("still lacks", self.ask("fill")[1])

    def test_check_shows_every_command_that_prove_would_run(self):
        spec = plan(1, tool="helped", release={"tests": "make test", "guides": ["guide.md"]})
        spec["jobs"][0] |= {"proof": "make film", "shows": ["film.mp4"]}
        write(self.folder, spec)
        self.assertIn("somebody else's:\n  make film\n  make test\n", self.ask("check")[1])

    def test_check_shows_the_jobs_and_leaves_the_judgement_to_a_person(self):
        write(self.folder, plan())
        said = self.ask("check")[1]
        self.assertIn("  10. Add thing 10.\nWhether these are the right jobs", said)
        self.assertNotIn("complete", said)

    def test_the_example_the_pages_and_what_waits_reach_the_engine(self):
        spec = plan(example="A quilt of 62 x 76 inches.", later=["applique", "stencils"])
        spec["jobs"][3]["source"] = [SOURCE, "https://example.org/more"]
        write(self.folder, spec)
        for command in ("brief", "review"):
            said = self.ask(command, "4")[1]
            self.assertIn("same example: A quilt of 62 x 76 inches.", said)
            self.assertIn(f"Described at {SOURCE} and https://example.org/more", said)
        self.assertIn("Not in this version, so don't begin with it: applique; stencils.", self.ask("brief", "4")[1])
        self.assertNotEqual(openclone.planned(spec), openclone.planned(spec | {"example": "Another."}))

    def test_a_new_plan_can_be_read_with_every_blank_in_its_place(self):
        for words, helping in ((["paid-x"], False), (["nothing-like-it"], False), (["helped"], True)):
            (self.folder / "clone.toml").unlink(missing_ok=True)
            self.ask("new", *words)
            spec = tomllib.loads((self.folder / "clone.toml").read_text(encoding="utf-8"))
            self.assertEqual("later" in spec and "example" in spec, not helping, words)
            self.assertEqual([issue for issue in openclone.shape(spec) + openclone.strange(spec)], [])
            self.assertTrue(set(spec["jobs"][0]) <= openclone.JOB_FIELDS)

    def test_a_link_with_the_name_of_our_file_is_replaced_and_not_followed(self):
        away = self.top / "away.txt"
        away.write_text("mine", encoding="utf-8")
        try:
            (self.folder / "clone.toml").symlink_to(self.top / "not-there.toml")
            (self.folder / "proof.html").symlink_to(away)
        except OSError:
            self.skipTest("Windows makes no links for everybody")
        self.assertEqual(self.ask("new", "paid", "x")[0], 0)
        openclone.put(self.folder / "proof.html", "ours")
        self.assertFalse((self.top / "not-there.toml").exists())
        self.assertEqual((away.read_text(encoding="utf-8"), (self.folder / "proof.html").read_text(encoding="utf-8")), ("mine", "ours"))

    def test_nobody_writes_or_builds_a_second_time_what_is_planned_or_built(self):
        data = json.loads(json.dumps(SMALL))
        data["tools"]["paid-x"]["plan"] = "https://example.org/paid-x.toml"
        self.list.write_text(json.dumps(data), encoding="utf-8")
        code, _, wrong = self.ask("new", "paid", "x")
        self.assertEqual(code, 1)
        self.assertIn("curl -o clone.toml https://example.org/paid-x.toml", wrong)
        self.assertFalse((self.folder / "clone.toml").exists())
        self.assertIn("There is a plan for building it: https://example.org/paid-x.toml", self.ask("find", "paid", "x")[1])
        self.assertEqual(self.ask("new", "paid", "x", "--why", "Theirs has no jobs for printers.")[0], 0)
        write(self.folder, plan(made="https://example.org/built"))
        for command in ("start", "brief"):
            self.assertIn("built already, at https://example.org/built", self.ask(command)[2])

    def test_our_plan_for_a_tool_is_in_the_catalogue(self):
        plans = {path.stem for path in (ROOT / "builds").glob("*.toml")}
        self.assertEqual({key for key, found in LIST["tools"].items() if "plan" in found}, plans)

    def test_a_new_plan_has_what_the_catalogue_knows(self):
        code, said, wrong = self.ask("new", "paid", "x")
        self.assertEqual((code, wrong), (0, ""), said)
        spec = tomllib.loads((self.folder / "clone.toml").read_text(encoding="utf-8"))
        self.assertEqual((spec["tool"], spec["base"], len(spec["jobs"])), ("paid-x", BASE | {"revision": "b" * 40}, 10))
        code, said, wrong = self.ask("check")
        self.assertEqual(code, 1)
        for part in ("goal is missing", "all jobs: does, done, source and base are missing"):
            self.assertIn(part, wrong)

    def test_helping_starts_with_what_our_test_found(self):
        self.ask("new", "helped")
        spec = tomllib.loads((self.folder / "clone.toml").read_text(encoding="utf-8"))
        self.assertEqual([(job["does"], job["base"]) for job in spec["jobs"]], [("Print it.", "part")])
        self.assertEqual(set(spec["release"]), openclone.HELP_RELEASE)

    def test_nothing_is_built_where_an_open_one_exists(self):
        code, _, wrong = self.ask("new", "covered")
        self.assertEqual(code, 1)
        self.assertIn("nothing to build", wrong)
        self.assertFalse((self.folder / "clone.toml").exists())
        self.assertEqual(self.ask("new", "covered", "--why", 'It is "slow"\non a phone')[0], 0)
        self.assertEqual(tomllib.loads((self.folder / "clone.toml").read_text(encoding="utf-8"))["why"], 'It is "slow" on a phone')

    def test_a_plan_is_never_overwritten(self):
        self.ask("new", "paid-x")
        self.assertIn("exists already", self.ask("new", "paid-x")[2])

    def test_a_tool_that_is_not_listed(self):
        self.assertIn("Did you mean paid-x?", self.ask("new", "payd x")[2])
        code, said, _ = self.ask("new", "Payd X", "--unlisted")
        self.assertEqual(code, 0)
        self.assertIn("Look before you build", said)
        spec = tomllib.loads((self.folder / "clone.toml").read_text(encoding="utf-8"))
        self.assertEqual((spec["name"], spec["searched"], spec.get("tool")), ("Payd X", [], None))
        self.assertIn("at least 3 places", self.ask("check")[2])

    def test_no_plan_and_a_broken_one(self):
        self.assertIn("There is no", self.ask("check")[2])
        (self.folder / "clone.toml").write_text("name = \n", encoding="utf-8")
        code, _, wrong = self.ask("check")
        self.assertEqual(code, 1)
        self.assertNotIn("Traceback", wrong)


def write(folder, spec):
    """A plan as a file. JSON's texts and lists are TOML too."""
    tables = {key: spec[key] for key in ("base", "release") if key in spec}
    lines = [f"{key} = {json.dumps(value)}" for key, value in spec.items() if key not in ("base", "release", "jobs")]
    for name, table in [*tables.items(), *(("[jobs]", job) for job in spec["jobs"])]:
        planted = table.get("mistakes") if isinstance(table.get("mistakes"), list) else []
        lines += [f"[{name}]", *(f"{key} = {json.dumps(value)}" for key, value in table.items() if value is not planted)]
        lines += [line for mistake in planted for line in ("[[jobs.mistakes]]", *(f"{key} = {json.dumps(value)}" for key, value in mistake.items()))]
    (folder / "clone.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")


class Text(Folder):
    def told(self, spec, *words):
        write(self.folder, spec)
        code, said, wrong = self.ask(*words)
        self.assertEqual((code, wrong), (0, ""))
        return said

    def test_software_names_the_base_and_leaves_out_what_is_not_open(self):
        said = self.told(plan(tool="paid-x"), "brief")
        self.assertIn("This folder is B (https://example.org/b), under MIT", said)
        self.assertIn("E (Apache-2.0", said)
        self.assertNotIn("PolyForm", said)
        self.assertNotIn("offer to its owners", said)

    def test_a_second_project_to_start_from_is_named_too(self):
        self.assertIn("Take what B lacks from C (GPL-3.0, https://example.org/c) first", self.told(plan(tool="paid-x"), "brief"))

    def test_paid_parts_of_the_base_are_left_out(self):
        data = json.loads(json.dumps(SMALL))
        data["projects"]["b"] |= {"grade": "open-core", "paid": ["packages/ee"]}
        self.list.write_text(json.dumps(data), encoding="utf-8")
        self.assertIn("under another licence: packages/ee. Leave them out", self.told(plan(tool="paid-x"), "brief"))

    def test_helping_a_project_is_one_small_change_to_it(self):
        said = self.told(plan(3, tool="helped"), "brief")
        self.assertIn("# Improve B, for: Paid X", said)
        self.assertIn("the first job above", said)
        self.assertIn("offer to its owners", said)
        self.assertIn(openclone.HELP_DONE[0], said)
        self.assertNotIn(openclone.DONE[0], said)

    def test_one_job_can_be_named(self):
        said = self.told(plan(3, tool="helped"), "brief", "2")
        self.assertIn("Do only job 2 above, then stop", said)
        self.assertNotIn("the first job above", said)
        self.assertIn("there is no job 4", self.ask("brief", "4")[2])
        self.assertIn("there is no job 0", self.ask("brief", "0")[2])
        self.assertIn("\n2. Add thing 2. Done when", said)
        self.assertNotIn("\n3. Add thing 3.", said)
        self.assertIn("Later, and not now: 1. Add thing 1. 3. Add thing 3.", said)

    def test_hardware_is_designed_as_a_whole(self):
        write(self.folder, plan(2, engine="bonkbuild"))
        for command in ("brief", "start"):
            code, out, wrong = self.ask(command, "1")
            self.assertEqual((code, out), (1, ""))
            self.assertIn("leave out the job", wrong)

    def test_go_runs_the_same_steps_without_a_shell(self):
        write(self.folder, plan())
        ran = []
        def call(words):
            ran.append(words)
            if words[1] == "clone":
                pathlib.Path(words[-1]).mkdir()
            return 0
        with mock.patch.object(openclone, "call", call), mock.patch.object(openclone.shutil, "which", lambda name: name):
            code, said, wrong = self.ask("start", "4", "--go", "--folder", "../built $(x)")
        self.assertEqual((code, wrong), (0, ""), said)
        self.assertEqual(ran[0], ["git", "clone", "--", BASE["url"], str(pathlib.Path("../built $(x)"))])
        self.assertEqual(ran[1][-3:], ["-c", "open-alternative", BASE["revision"]])
        self.assertEqual(ran[2][:3] + ran[2][4:], ["craft-anything-cli", "rebuild", "-", "--clean-room", "--project-folder", str(self.top / "built $(x)"), "--existing", "edit"])
        self.assertIn("\n4. Add thing 4. Done when", ran[2][3])
        self.assertTrue((self.top / "built $(x)" / "clone.toml").exists())
        self.assertIn("That is a claim", said)

    def test_go_starts_nothing_when_something_is_in_the_way(self):
        write(self.folder, plan())
        with mock.patch.object(openclone, "call") as call:
            with mock.patch.object(openclone.shutil, "which", lambda name: None if name == "craft-anything-cli" else name):
                self.assertIn("craft-anything-cli is missing", self.ask("start", "--go", "--folder", "../built")[2])
            with mock.patch.object(openclone.shutil, "which", lambda name: name):
                self.assertIn("isn't empty", self.ask("start", "--go", "--folder", ".")[2])
                call.assert_not_called()
                call.return_value = 1
                self.assertIn("git stopped with an error", self.ask("start", "--go", "--folder", "../built")[2])
                self.assertEqual(call.call_count, 1)

    def test_a_field_that_we_add_ourselves_is_refused_in_a_plan(self):
        for field in ("others", "paid", "first"):
            for changes in ({field: [42]}, {field: [42], "tool": "paid-x"}):
                write(self.folder, plan(**changes))
                for command in ("check", "brief"):
                    code, said, wrong = self.ask(command)
                    self.assertEqual((code, said), (1, ""))
                    self.assertIn(f"unknown field {field}", wrong)

    def test_an_ai_can_be_asked_to_fill_in_the_plan(self):
        self.ask("new", "nothing-like-it")
        code, said, wrong = self.ask("fill")
        self.assertEqual((code, wrong), (0, ""))
        for part in ("`searched`", "Codeberg", "Leave `proof` and `shows` blank", "Clean room", f"check --in {openclone.in_shell(str(self.folder.resolve() / 'clone.toml'))}"):
            self.assertIn(part, said)
        said = self.told(plan(3, tool="helped"), "fill")
        self.assertIn("read the code of B (https://example.org/b) at `revision`", said)
        self.assertIn("Only what it doesn't do yet", said)
        self.assertNotIn("`searched`", said)
        for text, words in (('name = "X"\n[base]\nname = "B"\n', "its url is missing"), ('made = "https://example.org/made"\n', "built already")):  # half a plan
            (self.folder / "clone.toml").write_text(text, encoding="utf-8")
            code, said, wrong = self.ask("fill")
            self.assertIn(words, said + wrong)
        self.told(plan(made="https://example.org/made"), "check")
        self.assertIn("built already", self.ask("fill")[2])

    def test_words_are_quoted_for_the_shell_of_the_system(self):
        words = ["python3", r"C:\My Files\openclone.py", r"C:\Users\a\clone.toml", ">2026-06-30", 'say "hi"']
        self.assertEqual(openclone.in_shell(*words, posix=False), r'''python3 "C:\My Files\openclone.py" C:\Users\a\clone.toml ">2026-06-30" "say hi"''')
        self.assertEqual(openclone.in_shell("python3", "/My Files/x.py", ">2026", posix=True), "python3 '/My Files/x.py' '>2026'")

    def test_a_coding_agent_is_started_with_one_line(self):
        write(self.folder, plan())
        with mock.patch.object(openclone, "call", return_value=0) as call:
            with mock.patch.object(openclone.shutil, "which", lambda name: name if name == "codex" else None):
                self.assertEqual(self.ask("fill", "--go")[0], 0)
            (words, folder), = [asked.args for asked in call.call_args_list]
            self.assertEqual((words[0], len(words), folder), ("codex", 2, self.folder.resolve()))
            self.assertNotIn("\n", words[1])
            self.assertIn(" fill --in ", words[1])
            with mock.patch.object(openclone.shutil, "which", lambda name: None):
                self.assertIn("No coding agent is here", self.ask("fill", "--go")[2])
            self.assertEqual(call.call_count, 1)

    def test_nothing_is_built_when_every_job_is_done(self):
        spec = plan()
        for job in spec["jobs"]:
            job["base"] = "yes"
        write(self.folder, spec)
        self.assertEqual(self.ask("check")[0], 0)
        for command in ("brief", "start"):
            self.assertIn("nothing to build", self.ask(command)[2])

    def test_software_is_always_built_in_a_clean_room(self):
        place = pathlib.Path("clone.toml")
        for spec in (plan(), plan(base=None)):
            command = openclone.commands(spec, place, pathlib.Path("../x"))[-1]
            self.assertIn("--clean-room", command)
            self.assertNotIn("--deep", command)

    def test_the_build_starts_from_the_version_that_was_read(self):
        words = "\n".join(openclone.commands(plan(), pathlib.Path("clone.toml"), pathlib.Path("../x"), only=2))
        self.assertIn(f"switch -c open-alternative {BASE['revision']}", words)
        self.assertIn("brief 2 --in clone.toml", words)

    def test_an_address_from_a_stranger_is_one_word_for_the_shell(self):
        words = openclone.commands(plan(base=BASE | {"url": "https://example.org/$(rm)"}), pathlib.Path("clone.toml"), pathlib.Path("../x"))[0]
        self.assertIn("'https://example.org/$(rm)'", words)

    def test_physical_things_go_to_bonkbuild_in_plain_words(self):
        spec = plan(2, engine="bonkbuild")
        done = "The saved file holds thing {}, once and in its place."
        self.assertEqual(self.told(spec, "brief"), f"A thing. Add thing 1. {done.format(1)} Add thing 2. {done.format(2)}\n")
        self.assertIn("A thing. For a kitchen. Add", self.told(spec | {"example": "For a kitchen."}, "brief"))
        build, copy = openclone.commands(spec, pathlib.Path("clone.toml"), pathlib.Path("../x"))
        self.assertIn(" bonkbuild build ", build)
        self.assertEqual(copy.replace("\\", "/").replace("'", ""), "cp clone.toml ../x/clone.toml")

    def test_a_design_gets_its_plan_too(self):
        write(self.folder, plan(1, engine="bonkbuild"))
        with mock.patch.object(openclone, "call", lambda words: pathlib.Path(words[-1]).mkdir()), mock.patch.object(openclone.shutil, "which", lambda name: name):
            self.assertEqual(self.ask("start", "--go", "--folder", "../built")[0], 0)
        self.assertEqual((self.top / "built" / "clone.toml").read_text(encoding="utf-8"), (self.folder / "clone.toml").read_text(encoding="utf-8"))

    def test_start_says_when_the_base_has_moved_on(self):
        said = (write(self.folder, plan()), self.ask("start"))[1][1]
        self.assertIn(f"https://example.org/b/compare/{'a' * 12}...{'b' * 12}", said)
        self.newest.return_value = "a" * 40
        self.assertNotIn("changed since", self.ask("start")[1])
        self.newest.return_value = ""
        self.assertIn("unknown", self.ask("start")[1])

    def test_the_second_ai_gets_the_jobs_and_no_opinion(self):
        said = self.told(plan(2, tool="helped"), "review")
        self.assertIn("2. Add thing 2. Done when: The saved file holds thing 2, once and in its place. Described at " + SOURCE, said)
        self.assertIn("B (https://example.org/b, MIT)", said)
        self.assertNotRegex(said, "doesn't do this|does this already")  # what the builder's side thinks
        self.assertNotIn("Work from public pages", said)

    def test_the_second_ai_gets_only_the_job_that_was_built(self):
        said = self.told(plan(3, tool="helped"), "review", "2")
        self.assertIn("2. Add thing 2.", said)
        self.assertNotIn("Add thing 3.", said)
        self.assertIn("Only this job was built", said)

    def test_finished_means_what_the_readme_promises(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for point in openclone.DONE:
            self.assertIn(point, readme)
        self.assertIn(openclone.HARD_DONE[1].partition(", ")[2], readme)


MAKES = 'import pathlib, sys; pathlib.Path("out.txt").write_text(open("program.txt").read()); sys.exit("good" not in open("program.txt").read())'


class Program(Folder):
    """One job that copies program.txt to out.txt, and works when "good" is in it."""

    def setUp(self):
        super().setUp()
        (self.folder / "proof.py").write_text(MAKES, encoding="utf-8")
        (self.folder / "program.txt").write_text("good", encoding="utf-8")
        self.spec = plan(1, tool="helped", release={"tests": self.python("proof.py"), "guides": ["guide.md"]})
        self.spec["jobs"][0] |= {"proof": self.python("proof.py"), "shows": ["out.txt"]}
        write(self.folder, self.spec)
        self.git("init", "-q")
        self.commit()

    def python(self, *words):
        return " ".join([f'"{sys.executable}"', *words])

    def git(self, *words):
        return subprocess.run(["git", "-C", str(self.folder), "-c", "user.name=T", "-c", "user.email=t@example.org", "-c", "core.autocrlf=false",
                               "-c", "commit.gpgsign=false", "-c", f"core.hooksPath={self.top / 'none'}", *words], check=True, capture_output=True, text=True).stdout.strip()

    def commit_program(self):
        self.git("add", "proof.py", "program.txt", "clone.toml")
        self.git("commit", "-qm", "x", "--allow-empty")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "x", "--allow-empty")

    def kept(self):
        return json.loads((self.folder / "proof.json").read_text(encoding="utf-8"))

    def report(self, *words):
        """What a second AI would write, with the last line that it was asked for."""
        path = self.top / "report.md"
        path.write_text("word " * 60 + "\n" + self.ask("review", *words)[1].splitlines()[-1].partition(": ")[2] + "\n", encoding="utf-8")
        return path


class Proof(Program):
    def test_a_proof_holds_what_came_out_and_for_which_version(self):
        code, said, wrong = self.ask("prove")
        self.assertEqual((code, wrong), (0, ""), said)
        self.assertRegex(said, r"^job 1: .*\n  works, .*\ntests: .*\n  works, .*\n\n2 of 2 work")  # one line for each, and none of them empty
        record = self.kept()["jobs"]["1"]
        self.assertTrue(record["works"])
        self.assertEqual((record["commit"], list(record["shows"])), (self.git("rev-parse", "--short=12", "HEAD"), ["out.txt"]))
        self.assertIn("  works           1. Add thing 1.", self.ask("status")[1])

    def test_a_proof_stays_good_when_only_the_proof_is_committed(self):
        self.ask("prove")
        self.commit()
        self.assertIn("  works           1.", self.ask("status")[1])

    def test_a_changed_program_needs_a_new_proof(self):
        self.ask("prove")
        (self.folder / "program.txt").write_text("good and new", encoding="utf-8")
        self.assertIn("  out of date     1.", self.ask("status")[1])
        self.assertIn("commit these first: program.txt", self.ask("prove")[2])
        self.commit()
        self.assertIn("  out of date     1.", self.ask("status")[1])

    def test_a_changed_job_needs_a_new_proof(self):
        self.ask("prove")
        self.spec["jobs"][0]["done"] = "The saved file holds it twice, and says who wrote it."
        write(self.folder, self.spec)
        self.assertIn("  the job changed 1.", self.ask("status")[1])

    def test_what_does_not_count_as_a_proof(self):
        slow = 'import time; print("on its way", flush=True); time.sleep(60)'
        (self.folder / "slow.py").write_text(slow, encoding="utf-8")
        (self.folder / "meddle.py").write_text('open("program.txt", "a").write("!"); open("out.txt", "w").write("x")', encoding="utf-8")
        for why, proof, shows in (("not found|No such file|cannot find", "no-such-command", ["out.txt"]), ("it made no other.txt", self.python("proof.py"), ["other.txt"]),
                                  ("changed program.txt", self.python("meddle.py"), ["out.txt"]), 
                                  ("Stopped after 0.01 minutes", self.python("slow.py"), ["out.txt"])):
            with self.subTest(why):
                self.git("checkout", "-q", "--", "program.txt")
                self.spec["jobs"][0] |= {"proof": proof, "shows": shows}
                write(self.folder, self.spec)
                (self.folder / "out.txt").unlink(missing_ok=True)
                self.commit()
                with mock.patch.object(openclone, "run", lambda command, folder, minutes, run=openclone.run: run(command, folder, .01 if "slow" in command else 1)):
                    code, _, _ = self.ask("prove", "1")
                self.assertEqual(code, 1)
                self.assertRegex(self.kept()["jobs"]["1"]["said"], why)
                (self.folder / "out.txt").unlink(missing_ok=True)  # what this plan doesn't name counts as a change
                self.git("checkout", "-q", "--", "program.txt")
                self.assertIn("  failed          1.", self.ask("status")[1])

    def test_a_file_from_before_cannot_pass_for_a_new_one(self):
        self.assertEqual(self.ask("prove", "1")[0], 0)
        (self.folder / "proof.py").write_text("print('did nothing')", encoding="utf-8")
        self.commit()
        (self.folder / "out.txt").write_text("fresh, but by hand", encoding="utf-8")
        self.assertEqual(self.ask("prove", "1")[0], 1)
        self.assertEqual((self.folder / "out.txt").read_text(encoding="utf-8"), "fresh, but by hand")  # nobody loses a file

    def test_status_looks_at_the_files_again(self):
        self.ask("prove")
        self.assertIn("  works           1.", self.ask("status")[1])
        (self.folder / "out.txt").write_text("changed later", encoding="utf-8")
        self.assertIn("  files changed   1.", self.ask("status")[1])
        (self.folder / "out.txt").unlink()
        self.assertIn("  files are gone  1.", self.ask("status")[1])

    def test_a_program_file_among_the_shown_ones_hides_nothing(self):
        (self.folder / "readme.md").write_text("one", encoding="utf-8")
        for name in ("readme.md", "README.md"):  # a Mac and Windows open the same file
            self.spec["jobs"][0]["shows"] = ["out.txt", name]
            write(self.folder, self.spec)
            self.commit()
            self.assertIn(f"{name} is part of the program", self.ask("prove", "1")[2])
            self.assertEqual((self.folder / "readme.md").read_text(encoding="utf-8"), "one")
            self.assertFalse((self.folder / "out.txt").exists())  # nothing ran

    def test_a_proof_may_be_committed_and_made_again(self):
        self.ask("prove", "1")
        self.git("add", "-f", "out.txt", "proof.json")
        self.commit()
        self.assertEqual(self.ask("prove", "1")[0], 0)

    def test_one_file_has_one_name(self):
        (self.folder / "out.txt").write_text("mine", encoding="utf-8")
        for shows in (["out.txt", "./out.txt"], ["a//b.txt"], ["a/./b.txt"], ["out.txt", "OUT.txt"], ["Proof.JSON"], ["."]):
            self.spec["jobs"][0]["shows"] = shows
            write(self.folder, self.spec)
            self.assertIn("each named once", self.ask("prove", "1")[2], shows)
        self.assertEqual((self.folder / "out.txt").read_text(encoding="utf-8"), "mine")

    def test_a_file_behind_a_linked_folder_is_left_alone(self):
        (self.top / "outside").mkdir()
        (self.top / "outside" / "file.txt").write_text("mine", encoding="utf-8")
        try:
            (self.folder / "link").symlink_to(self.top / "outside", target_is_directory=True)
        except OSError:
            self.skipTest("this Windows allows no links")
        (self.folder / ".gitignore").write_text("link\n", encoding="utf-8")
        self.spec["jobs"][0] |= {"shows": ["link/file.txt"], "proof": self.python("over.py")}
        (self.folder / "over.py").write_text("open('link/file.txt', 'w').write('theirs')", encoding="utf-8")
        write(self.folder, self.spec)
        self.commit()
        self.assertIn("lies behind a link", self.ask("prove", "1")[2])
        self.assertEqual((self.top / "outside" / "file.txt").read_text(encoding="utf-8"), "mine")

    def test_nothing_is_lost_when_a_file_cannot_come_back(self):
        self.spec["jobs"][0] |= {"shows": ["made/out.txt"], "proof": self.python("block.py")}
        (self.folder / "made").mkdir()
        (self.folder / "made" / "out.txt").write_text("mine", encoding="utf-8")
        (self.folder / "block.py").write_text("import os; os.rmdir('made'); open('made', 'w').write('x')", encoding="utf-8")
        write(self.folder, self.spec)
        (self.folder / ".gitignore").write_text("made\nreal\n", encoding="utf-8")
        self.commit()
        said = self.ask("prove", "1")[1]
        kept = pathlib.Path(re.search(r"made/out.txt couldn't be put back, and is now (.+)", said)[1].strip())
        self.assertEqual(kept.read_text(encoding="utf-8"), "mine")

    def test_what_a_failing_command_left_empty_comes_back(self):
        (self.folder / "out.txt").write_text("mine", encoding="utf-8")
        for makes in ("open('out.txt', 'w')", "import os; os.symlink('nowhere', 'out.txt')"):
            (self.folder / "proof.py").write_text(makes, encoding="utf-8")
            self.commit_program()
            self.assertEqual(self.ask("prove", "1")[0], 1)
            self.assertEqual((self.folder / "out.txt").read_text(encoding="utf-8"), "mine")
        self.assertEqual(list((self.folder / ".git").glob("openclone-before-*")), [])

    @unittest.skipIf(os.name == "nt", "Windows lets only some people make a link")
    def test_nothing_outside_the_folder_is_replaced(self):
        away, made = self.top / "away", self.folder / "made"
        for path, text in ((away / "out.txt", "theirs"), (made / "out.txt", "mine")):
            path.parent.mkdir(exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.spec["jobs"][0]["shows"] = ["made/out.txt"]
        write(self.folder, self.spec)
        for ends in ("raise SystemExit(1)", "open('made/out.txt', 'a').write('!')"):  # the second one says that it worked
            (self.folder / "proof.py").write_text(f"import os, shutil\nif not os.path.islink('made'): shutil.rmtree('made'); os.symlink({str(away)!r}, 'made')\n{ends}", encoding="utf-8")
            self.commit_program()
            code, said, _ = self.ask("prove", "1")
            self.assertEqual(code, 1)
            kept = pathlib.Path(re.search(r"made/out.txt couldn't be put back, and is now (.+)", said)[1].strip())
            self.assertEqual(kept.read_text(encoding="utf-8"), "mine")
            self.assertEqual((away / "out.txt").read_text(encoding="utf-8"), "theirs" + "!" * (ends[0] == "o"))
            made.unlink()
            made.mkdir()
            (made / "out.txt").write_text("mine", encoding="utf-8")

    def test_a_file_does_not_disappear_in_a_folder_of_its_name(self):
        (self.folder / "out.txt").write_text("mine", encoding="utf-8")
        (self.folder / "proof.py").write_text("import os\nos.mkdir('out.txt')", encoding="utf-8")
        self.commit_program()
        code, said, _ = self.ask("prove", "1")
        self.assertEqual(code, 1)
        kept = pathlib.Path(re.search(r"out.txt couldn't be put back, and is now (.+)", said)[1].strip())
        self.assertEqual((kept.read_text(encoding="utf-8"), list((self.folder / "out.txt").iterdir())), ("mine", []))

    def test_a_program_above_the_plan_counts_too(self):
        plan_folder = self.folder / "plan"
        plan_folder.mkdir()
        (plan_folder / "proof.py").write_text("text = open('../program.txt').read()\nassert 'good' in text\nopen('out.txt', 'w').write(text)", encoding="utf-8")
        write(plan_folder, self.spec)
        self.git("rm", "-q", "--cached", "clone.toml")
        (self.folder / "clone.toml").unlink()
        self.git("add", "plan/proof.py", "plan/clone.toml", "program.txt")
        self.git("commit", "-qm", "x")
        self.assertEqual(self.ask("prove", "1", "--in", "plan")[0], 0)
        self.assertIn("  works           1.", self.ask("status", "--in", "plan")[1])  # out.txt and proof.json in the plan's folder are no change
        (self.folder / "program.txt").write_text("broken", encoding="utf-8")
        self.assertIn("../program.txt", self.ask("prove", "1", "--in", "plan")[2])
        self.git("commit", "-qam", "x")
        self.assertNotIn("  works           1.", self.ask("status", "--in", "plan")[1])

    @unittest.skipIf(os.name == "nt", "Windows lets only some people make a link")
    def test_a_link_to_a_program_is_started_under_its_own_name(self):
        (self.folder / "tool").symlink_to(sys.executable)  # .venv/bin/python is such a link, and finds its packages by its place
        self.assertEqual(openclone.program("./tool", self.folder), str(self.folder.resolve() / "tool"))

    def test_a_file_that_no_proof_made_is_kept(self):
        said = self.ask("prove", "1")[1]
        self.assertNotIn("from before", said)
        self.assertNotIn("from before", self.ask("prove", "1")[1])  # the proof's own file
        (self.folder / "out.txt").write_text("mine", encoding="utf-8")
        code, said, _ = self.ask("prove", "1")
        self.assertEqual(code, 0)
        kept = pathlib.Path(re.search(r"the out.txt from before is now (.+)", said)[1].strip())
        self.assertEqual(kept.read_text(encoding="utf-8"), "mine")
        self.assertIn("  works           1.", self.ask("status")[1])  # and it isn't a change to the program

    def test_what_was_made_again_the_same_needs_no_word(self):
        """After an engine's build all files are there already, and proving it said so 31 times."""
        self.spec["jobs"][0] |= {"shows": ["out.txt", "a/more.txt", "b/more.txt"], "proof": self.python("three.py")}
        (self.folder / "three.py").write_text("import os\nfor name in ('out.txt', 'a/more.txt', 'b/more.txt'):\n    os.makedirs(os.path.dirname(name) or '.', exist_ok=True); open(name, 'w').write('good')", encoding="utf-8")
        write(self.folder, self.spec)
        self.commit()
        for old, lines in (("good", 0), ("mine", 1)):
            for name in self.spec["jobs"][0]["shows"]:
                (self.folder / name).parent.mkdir(exist_ok=True)
                (self.folder / name).write_text(old, encoding="utf-8")
            (self.folder / "proof.json").unlink(missing_ok=True)
            code, said, _ = self.ask("prove", "1")
            self.assertEqual((code, said.count("from before")), (0, lines), said)
            left = list((self.folder / ".git").glob("openclone-before-*"))
            self.assertEqual(len(left), lines)
        self.assertIn(f"3 files from before are now in {left[0]}", said)
        self.assertEqual(sorted((path.name, path.read_text(encoding="utf-8")) for path in left[0].rglob("*") if path.is_file()), [("more.txt", "mine"), ("more.txt", "mine"), ("out.txt", "mine")])

    def test_a_page_replaces_only_itself(self):
        (self.folder / "proof.html.new").write_text("mine", encoding="utf-8")
        self.commit()
        before = sorted(self.folder.iterdir())
        self.assertEqual(self.ask("page")[0], 0)
        self.assertEqual((self.folder / "proof.html.new").read_text(encoding="utf-8"), "mine")
        self.assertEqual(sorted(self.folder.iterdir()), sorted([*before, self.folder / "proof.html"]))

    def test_a_link_out_of_the_folder_is_no_proof(self):
        (self.top / "outside.txt").write_text("x", encoding="utf-8")
        (self.folder / "proof.py").write_text("import os; os.symlink('../outside.txt', 'out.txt')", encoding="utf-8")
        self.commit()
        self.assertEqual(self.ask("prove", "1")[0], 1)
        self.assertEqual((self.top / "outside.txt").read_text(encoding="utf-8"), "x")

    def test_a_proof_file_that_was_tampered_with_is_not_read(self):
        self.ask("prove")
        self.ask("reviewed", self.report(), "--by", "Other AI")
        whole = self.kept()
        good, = whole["reviews"]
        for change in ({"shows": {"//example.org/track.png": "0"}}, {"shows": {"../x": "0"}}, {"shows": ["out.txt"]}, {"shows": {"out.txt": None}}, {"works": "yes"}, {"on": 3},
                       {"began": ["one.txt"]}, {"began": {"../x": "a" * 64}}, {"began": {"one.txt": "0"}}):
            broken = json.loads(json.dumps(whole))
            broken["jobs"]["1"] |= change
            (self.folder / "proof.json").write_text(json.dumps(broken), encoding="utf-8")
            for command in ("status", "page"):
                self.assertIn("isn't a proof", self.ask(command)[2])
        for text in ('{"format": 1}', "[]", "7", "{", json.dumps(whole | {"reviews": [{}]}), json.dumps(whole | {"reviews": [7]}), json.dumps(whole | {"reviews": [good | {"by": " "}]}),
                     json.dumps(whole | {"reviews": [good | {"report": ""}]}), json.dumps(whole | {"reviews": [good | {"commit": ""}]}), json.dumps(whole | {"reviews": [good | {"on": ""}]}), json.dumps(whole | {"jobs": {"1": {}}})):
            (self.folder / "proof.json").write_text(text, encoding="utf-8")
            self.assertIn("isn't a proof", self.ask("status")[2], text)

    def test_a_proof_without_its_files_is_not_whole(self):
        self.ask("prove")
        kept = self.kept()
        kept["jobs"]["1"]["shows"] = {}
        (self.folder / "proof.json").write_text(json.dumps(kept), encoding="utf-8")
        self.assertIn("  incomplete      1.", self.ask("status")[1])

    def test_a_page_that_somebody_wrote_stays(self):
        self.assertEqual(self.ask("page")[0], 0)
        self.assertEqual(self.ask("page")[0], 0)  # its own page it writes again
        for mine in ("my own page", ""):
            (self.folder / "proof.html").write_text(mine, encoding="utf-8")
            code, said, wrong = self.ask("page")
            self.assertEqual((code, (self.folder / "proof.html").read_text(encoding="utf-8")), (1, mine))
            self.assertIn("wasn't written by openclone.py", wrong)
        (self.folder / "proof.html").write_bytes(b"\xff\xfe mine")
        self.assertIn("wasn't written by openclone.py", self.ask("page")[2])
        (self.folder / "proof.html").unlink()
        self.ask("page")
        ours = (self.folder / "proof.html").read_text(encoding="utf-8")
        (self.folder / "proof.html").write_bytes(ours.replace("\n", "\r\n").encode())  # git does this on Windows
        self.assertEqual(self.ask("page")[0], 0)
        for noted in (ours + "My notes\n", ours.replace("<ol>", "<p>My notes</p>\n<ol>")):
            (self.folder / "proof.html").write_text(noted, encoding="utf-8")
            self.assertEqual((self.ask("page")[0], (self.folder / "proof.html").read_text(encoding="utf-8")), (1, noted))
        (self.folder / "proof.html").unlink()
        (self.folder / "proof.html").mkdir()
        self.assertIn("wasn't written by openclone.py", self.ask("page")[2])

    @unittest.skipIf(os.name == "nt", "Windows has no such files")
    def test_a_page_does_not_wait_for_a_pipe(self):
        os.mkfifo(self.folder / "proof.html")
        self.assertIn("wasn't written by openclone.py", self.ask("page")[2])

    def test_the_words_of_a_command(self):
        self.assertEqual(openclone.split('"C:\\Program Files\\x.exe" tests\\film.py --to "my film.mp4"', posix=False), ["C:\\Program Files\\x.exe", "tests\\film.py", "--to", "my film.mp4"])
        self.assertEqual(openclone.split("node 'my test.ts' open", posix=True), ["node", "my test.ts", "open"])
        self.assertEqual(openclone.split('node "open'), [])
        self.assertEqual(openclone.split(r"""node check.js --out="C:\My Files\x.png" "it's" #1""", posix=False), ["node", "check.js", r"--out=C:\My Files\x.png", "it's", "#1"])
        self.assertEqual(openclone.split(r'sh -c "echo \"a b\"" c\ d', posix=True), ["sh", "-c", 'echo "a b"', "c d"])

    def test_a_command_that_does_nothing_by_another_name(self):
        for command in ("true", "/usr/bin/true", "env A=1 true", "env sh -c true", "sh -c 'env bash -c true'", "nohup env A=1 B=2 true", "exec true", "env -i true", "env -u A true", "sh -ec true", "sh -c 'true;'",
                        "sh -c 'true && :'", "bash -o pipefail -c true", "bash -euo pipefail -c true", "bash -u -c true", "bash -c -e true", "sh -c ''", "sh -c '# later'", "sh -c 'true; true'", "sh -c true", "sh",
                        "bash -c 'echo fine'", "bash -c 'set -e; true'", "ECHO.exe hi", "timeout 30 true", "nice -n 5 true", "timeout 30 bash -c true", 'cmd /c "exit 0"', "powershell -NoProfile -Command exit"):
            self.assertEqual(openclone.hollow(command), "does nothing", command)
        for command in ("npm audit", "sh check.sh", "bash -e check.sh", "env", "node a=b.js", "env A=1 node a=b.js", "env -i node check.js", "sh -c 'make test'", "env A=1 make", "./true-colours", "",
                        "bash -c 'cd app && node check.js && echo fine'", "bash -c 'set -o pipefail; node check.js 2>&1 | tee log.txt'", "bash -o pipefail -c 'node check.js | tee log.txt'",
                        "bash -c 'set -euo pipefail\nnode check.js |& tee log.txt'", "bash -c 'node check.js --title \"a; b | c\" &> log.txt'", "sh -c 'node check.js --colour a#b'", "sh -c 'node check.js; '",
                        "bash -c 'set -e; cp a.txt b.txt; cmp a.txt b.txt'", "bash -ec 'cp a.txt b.txt\ncmp a.txt b.txt && echo same'", "bash -o errexit -c 'node a.js; node b.js'", "bash -euo pipefail -c 'node a.js | tee log.txt; node b.js'",
                        "bash -c 'set -o errexit; node a.js; for file in out/*; do node look.js $file; done'", "bash -c 'node check.js > log.txt && ! grep -q wrong log.txt'", "timeout 30 node check.js", "grep bash -c notes.txt",
                        "sh -c 'node check.js  # and no more; not now'", "node check.js 'a && b' \"c | d\"", 'cmd /c "npm test"'):
            self.assertEqual(openclone.hollow(command), "", command)
        self.spec["release"]["tests"] = "/usr/bin/true"
        write(self.folder, self.spec)
        self.assertIn("tests does nothing", self.ask("prove")[2])

    def test_a_command_that_passes_although_a_part_of_it_failed(self):
        for line in ("node check.js || true", "node check.js || true # go on", "node check.js || echo no", "node check.js | tee log.txt", "node check.js |& tee log.txt", "node check.js; ls out", "node check.js & wait",
                     "node check.js &", "node check.js\nls out", "set -e; node a.js && node b.js; ls out", "set -e; if node check.js; then ls out; fi", "set -e; ! node check.js; ls out", "set -e; node check.js | tee log.txt; ls out", "set +e; node check.js; ls out",
                     "set -e; node check.js & wait", "true; node check.js", "bash -c \"node check.js | tee log.txt\"", "node a#b.js | tee log.txt", "set +o pipefail; node check.js | tee log.txt"):
            for command in (f"bash -c '{line}'", f"env A=1 bash -uc '{line}'", f"timeout 30 bash -c '{line}'", f"nice -n 5 xvfb-run -a /bin/bash -c '{line}'", f"docker run --rm image sh -c '{line}'"):
                self.assertIn("can pass", openclone.hollow(command), command)
        for command in ('cmd /d /c "npm test & dir"', "bash +o pipefail -c 'node check.js | tee log.txt'", "bash +e -c 'node check.js; ls out'", "bash -ec 'set +e; node check.js; ls out'",
                        "bash -ec 'for file in a b; do ! node look.js $file; done'"):
            self.assertIn("can pass", openclone.hollow(command), command)
        self.spec["jobs"][0]["proof"] = "bash -c 'node make.js | tee log.txt'"
        write(self.folder, self.spec)
        self.assertIn("job 1: this proof can pass", self.ask("prove")[2])

    def test_a_failure_inside_a_text_does_not_get_lost(self):
        for line in ('echo "Total: $(cat missing)" > out.txt', "node look.js $(cat missing)", "node look.js `cat missing`", 'export A=$(cat missing) && node look.js $A', 'diff <(cat missing) <(cat gone)', 'test -z "$(diff a b)"',
                     'test "$(cat missing)" = ""', '[ "$(cat missing)" != 3 ]', 'A=$(cat missing | sort) && node look.js $A', 'A="$(cat missing; ls)" && node look.js $A', 'A="$(echo $(cat missing))" && node look.js $A',
                     '[[ "$(cat missing)" == * ]]', '[[ "$(cat missing)" -eq 0 ]]', 'test "$(cat missing)" -eq "$(cat gone)"', 'A=$(cat missing) B=1 node look.js'):
            for command in (f"bash -c '{line}'", f"bash -c 'set -e; {line}; test -s out.txt'", f"timeout 30 bash -ec '{line}'"):
                self.assertIn("can pass", openclone.hollow(command), command)
        for line in ('A=$(cat total.txt) && echo "Total: $A" > out.txt', 'A="$(node total.js)" && node look.js "$A"', 'set -euo pipefail; A="$(node total.js | tail -n 1)"; node look.js "$A"', 'node total.js && [ "$(cat total.txt)" = 12.50 ]',
                     'test "$(node total.js)" = "12.50"', 'cp a b && test "$(wc -c < b)" -eq 4', 'node look.js && [ $(wc -l < out.txt) -gt 10 ]', 'set -e; test $(cat total.txt) = 12.50; node look.js', "node look.js $((3 + 4))", "node look.js \"\\$(not a command)\"", 'node look.js "\\`x\\`"'):
            self.assertEqual(openclone.hollow(f"bash -c '{line}'"), "", line)
        self.assertEqual(openclone.hollow("""bash -c "grep -q '\\$(x)' notes.txt" """), "")  # in single quotes it is only text
        self.assertIn("A=$(...)", openclone.hollow("""bash -c 'echo "$(cat missing)"'"""))  # it says what to do
        began = time.monotonic()
        openclone.lost("a" + "\n" * 20000 + "b", False)
        self.assertLess(time.monotonic() - began, 1)

    def test_a_shell_that_is_only_an_option_is_not_started(self):
        self.assertEqual(openclone.hollow("node render.js --shell bash -c 'a | b'"), "")
        self.assertEqual(openclone.hollow("node render.js -shell bash -c 'a | b'"), "")
        self.assertIn("can pass", openclone.hollow("node render.js --shell bash -c 'a | b' && bash -c 'a | b'".replace(" && ", " -- ")))
        self.assertIn("can pass", openclone.hollow("docker run --init bash -c 'a | b'"))

    def test_what_only_a_shell_understands_is_refused_without_one(self):
        for command in ("node make.js && node look.js", "node make.js > out.txt", "node make.js 2>&1", "node make.js | tee log.txt", "node make.js; node look.js", "node make.js <in.txt"):
            self.assertIn("without a shell", openclone.hollow(command), command)

    def two_jobs(self, first, then, shows="two.txt"):
        """Job 1 runs one.py and makes one.txt, and job 2 runs two.py."""
        (self.folder / "one.py").write_text(first, encoding="utf-8")
        (self.folder / "two.py").write_text(then, encoding="utf-8")
        self.spec = plan(2, tool="helped")
        for job, name, made in zip(self.spec["jobs"], ("one", "two"), ("one.txt", shows)):
            job |= {"proof": self.python(f"{name}.py"), "shows": [made]}
        write(self.folder, self.spec)
        (self.folder / ".gitignore").write_text("made\nreal\n", encoding="utf-8")
        self.commit()

    def test_a_link_that_an_earlier_job_made_leads_nowhere(self):
        away = self.top / "away"
        away.mkdir()
        (away / "two.txt").write_text("theirs", encoding="utf-8")
        link = f"import os; os.symlink({str(away)!r}, 'made', target_is_directory=True)"
        self.two_jobs(f"import os\nif not os.path.islink('made'): {link[11:]}\nopen('one.txt', 'w').write(open('made/two.txt').read())",
                      "open('two-ran', 'w'); open('made/two.txt', 'w').write('ours')", "made/two.txt")
        try:
            (self.top / "try").symlink_to(away, target_is_directory=True)
        except OSError:
            self.skipTest("this Windows allows no links")
        code, said, _ = self.ask("prove")
        self.assertEqual((code, (away / "two.txt").read_text(encoding="utf-8")), (1, "theirs"))
        self.assertIn("made/two.txt lies behind a link", said)
        self.assertEqual([record["works"] for record in self.kept()["jobs"].values()], [True, False])
        self.assertFalse((self.folder / "two-ran").exists())
        self.assertEqual(self.ask("prove", "1")[0], 0)  # the file of job 2 is where it was while job 1 runs, because it isn't in this folder

    def test_a_proof_is_about_the_files_that_it_began_with(self):
        self.two_jobs("open('one.txt', 'w').write(open('program.txt').read())", "text = open('one.txt').read(); assert text == 'good'; open('two.txt', 'w').write(text)")
        self.assertEqual(self.ask("prove")[0], 0)
        self.assertEqual(self.ask("status")[1].count("  works   "), 2)
        self.ask("prove", "1")
        self.assertEqual(self.ask("status")[1].count("  works   "), 2)  # made again, and the same
        self.spec["jobs"][0]["proof"] = self.python("-c", "\"open('one.txt', 'w').write('another form')\"")
        write(self.folder, self.spec)
        self.assertEqual(self.ask("prove", "1")[0], 0)
        self.assertRegex(self.ask("status")[1], r"  works +1\..*\n  input changed +2\.")
        self.assertEqual(self.ask("prove", "2")[0], 1)

    def test_a_proof_knows_which_files_were_not_there_yet(self):
        self.two_jobs("open('one.txt', 'w').write('x')", "import os; assert not os.path.exists('one.txt'); open('two.txt', 'w').write('x')")
        self.assertEqual(self.ask("prove", "2")[0], 0)
        self.assertIn("  works           2.", self.ask("status")[1])
        self.assertEqual(self.ask("prove", "1")[0], 0)
        self.assertRegex(self.ask("status")[1], r"  works +1\..*\n  input changed +2\.")

    def test_an_empty_file_is_not_the_same_as_none(self):
        self.two_jobs("import sys; open('one.txt', 'w'); sys.exit(1)", "import os; assert not os.path.exists('one.txt') or open('one.txt').read(); open('two.txt', 'w').write('x')")
        self.assertEqual(self.ask("prove", "2")[0], 0)
        self.assertEqual(self.ask("prove", "1")[0], 1)
        (self.folder / "one.txt").write_text("", encoding="utf-8")  # what a program leaves that stops halfway
        self.assertRegex(self.ask("status")[1], r"  failed +1\..*\n  input changed +2\.")
        (self.folder / "one.txt").unlink()
        self.assertIn("  works           2.", self.ask("status")[1])

    @unittest.skipIf(os.name == "nt", "Windows knows a program by its name")
    def test_a_program_that_may_no_longer_run_is_another_input(self):
        self.two_jobs("import os; open('one.txt', 'w').write('#!/bin/sh\\necho x > two.txt\\n'); os.chmod('one.txt', 0o755)", "import subprocess; subprocess.run(['./one.txt'], check=True)")
        self.assertEqual(self.ask("prove")[0], 0)
        self.assertEqual(self.ask("status")[1].count("  works   "), 2)
        (self.folder / "one.txt").chmod(0o644)
        self.assertRegex(self.ask("status")[1], r"  works +1\..*\n  input changed +2\.")
        self.assertEqual(self.ask("prove", "2")[0], 1)

    @unittest.skipIf(os.name == "nt", "a link needs special rights on Windows")
    def test_a_link_or_a_folder_in_the_place_of_a_file_is_another_input(self):
        self.two_jobs("open('one.txt', 'w').write('x')", "open('two.txt', 'w').write('x')")
        self.assertEqual(self.ask("prove", "2")[0], 0)
        for make, remove in ((lambda path: path.symlink_to("nowhere"), pathlib.Path.unlink), (pathlib.Path.mkdir, pathlib.Path.rmdir)):
            make(self.folder / "one.txt")
            self.assertIn("  input changed   2.", self.ask("status")[1])
            remove(self.folder / "one.txt")
            self.assertIn("  works           2.", self.ask("status")[1])
        (self.folder / "one.txt").write_text("good", encoding="utf-8")
        self.assertEqual(self.ask("prove", "2")[0], 0)
        (self.folder / "one.txt").unlink()
        (self.folder / "one.txt").symlink_to("program.txt")  # it says "good" too, today
        self.assertIn("  input changed   2.", self.ask("status")[1])

    @unittest.skipIf(os.name == "nt", "a link needs special rights on Windows")
    def test_what_a_link_leads_to_and_who_may_write_are_input_too(self):
        self.two_jobs("open('one.txt', 'w').write('x')", "import os; assert os.access('one.txt', os.W_OK); assert open('one.txt').read() == 'x'; open('two.txt', 'w').write('x')")
        away = self.top / "away.txt"
        away.write_text("x", encoding="utf-8")
        (self.folder / "one.txt").symlink_to(away)
        self.assertEqual(self.ask("prove", "2")[0], 0)
        self.assertIn("  works           2.", self.ask("status")[1])
        away.write_text("changed", encoding="utf-8")
        self.assertIn("  input changed   2.", self.ask("status")[1])
        (self.folder / "one.txt").unlink()
        self.assertEqual(self.ask("prove")[0], 0)
        (self.folder / "one.txt").chmod(0o664)  # another machine may let the group write, which is nothing new to a job
        self.assertEqual(self.ask("status")[1].count("  works   "), 2)
        (self.folder / "one.txt").chmod(0o444)
        self.assertRegex(self.ask("status")[1], r"  works +1\..*\n  input changed +2\.")

    def test_a_proof_from_before_this_was_written_down_is_not_trusted(self):
        self.two_jobs("open('one.txt', 'w').write('x')", "open('two.txt', 'w').write('x')")
        self.ask("prove")
        kept = self.kept()
        for record in kept["jobs"].values():
            del record["began"]
        (self.folder / "proof.json").write_text(json.dumps(kept), encoding="utf-8")
        self.assertRegex(self.ask("status")[1], r"  works +1\..*\n  input changed +2\.")  # the first job has no job before it

    def test_a_new_job_in_front_of_another_is_noticed(self):
        self.two_jobs("open('one.txt', 'w').write('x')", "open('two.txt', 'w').write('x')")
        self.ask("prove")
        self.spec["jobs"].insert(0, self.spec["jobs"][0] | {"does": "Begin.", "done": "The saved file holds what it began with, and nothing else.", "shows": ["none.txt"]})
        write(self.folder, self.spec)
        kept = self.kept()
        kept["jobs"] = {"2": kept["jobs"]["1"], "3": kept["jobs"]["2"]}
        (self.folder / "proof.json").write_text(json.dumps(kept), encoding="utf-8")
        self.assertEqual(self.ask("status")[1].count("  input changed "), 2)

    def test_what_git_ignores_is_named(self):
        self.assertNotIn("ignores", self.ask("prove", "1")[1])
        (self.folder / ".gitignore").write_text("dist\nmade\ncapture\n.tool\n*.log\n", encoding="utf-8")
        for name in (".tool/x", "capture/page.png", "dist/app.js", "made/out.txt"):
            (self.folder / name).parent.mkdir()
            (self.folder / name).write_text("x", encoding="utf-8")
        self.spec["jobs"][0] |= {"shows": ["made/out.txt"], "proof": self.python("over.py")}
        (self.folder / "over.py").write_text("open('made/out.txt', 'w').write('x')", encoding="utf-8")
        (self.folder / "out.txt").unlink()
        write(self.folder, self.spec)
        self.commit()
        (self.folder / "build.log").write_text("x", encoding="utf-8")
        said = self.ask("prove", "1")[1]
        self.assertIn("Git ignores dist/, .tool/, so", said)  # an engine's own folders and a log say nothing

    def test_a_job_that_needs_a_later_one_fails(self):
        self.two_jobs("import os; assert not os.path.exists('two.txt'); open('one.txt', 'w').write('x')", "open('two.txt', 'w').write('x')")
        for _ in range(2):  # the second time there is a two.txt from before
            self.assertEqual(self.ask("prove")[0], 0)
        self.assertEqual(self.ask("prove", "1")[0], 0)
        self.assertEqual(self.ask("status")[1].count("  works   "), 2)  # and two.txt is back in its place

    @unittest.skipIf(os.name == "nt", "Windows lets only some people make a link")
    def test_a_file_behind_a_link_that_the_job_made_does_not_count(self):
        self.two_jobs("import os; os.mkdir('real'); os.symlink('real', 'made'); open('made/one.txt', 'w').write('x')", "open('two.txt', 'w').write('x')")
        self.spec["jobs"][0]["shows"] = ["made/one.txt"]
        write(self.folder, self.spec)
        self.assertEqual(self.ask("prove", "1")[0], 1)

    def test_the_folder_of_git_is_not_for_proofs(self):
        for name in (".git/config", ".GIT/config"):
            self.spec["jobs"][0]["shows"] = [name]
            write(self.folder, self.spec)
            self.assertIn("shows must be files in this folder", self.ask("prove", "1")[2], name)

    def test_a_catalogue_that_was_named_has_to_be_there(self):
        write(self.folder, plan(10, base=None, tool="paid-x"))
        broken = self.top / "broken.json"
        broken.write_text("{", encoding="utf-8")
        (self.top / "list.json").write_text("[]", encoding="utf-8")
        self.assertEqual(ask("--catalogue", self.top / "list.json", "find", "paid")[::2], (1, "The catalogue has a new form. Get the newest openclone.py.\n"))
        for file in (self.top / "nowhere.json", broken):
            for words in (["check"], ["find", "paid"]):
                code, _, wrong = ask("--catalogue", file, *words, folder=self.folder)
                self.assertEqual(code, 1)
                self.assertIn(f"{file} can't be read", wrong)
                self.assertNotIn("used without it", wrong)

    def test_our_own_instructions_are_not_a_report(self):
        report = self.top / "report.md"
        report.write_text(self.ask("review")[1], encoding="utf-8")
        self.assertIn("isn't a report", self.ask("reviewed", report, "--by", "Other AI")[2])

    def test_a_check_is_about_the_jobs_as_they_were(self):
        self.ask("reviewed", self.report(), "--by", "Other AI")
        self.assertIn("Other AI checked", self.ask("status")[1])
        self.spec["jobs"][0]["done"] = "The saved file holds it twice, and says who wrote it."
        write(self.folder, self.spec)
        self.ask("prove")
        self.assertIn("nobody has checked this version", self.ask("status")[1])
        self.assertIn("The jobs have changed", self.ask("reviewed", self.top / "report.md", "--by", "Other AI")[2])

    def test_old_instructions_and_a_check_of_one_job_do_not_count_for_the_whole(self):
        self.spec["jobs"].append({"does": "Add another.", "done": "The saved file holds both, and a third line says so.", "source": SOURCE, "base": "no"})
        write(self.folder, self.spec)
        old = self.top / "old.md"
        old.write_text(self.ask("review")[1], encoding="utf-8")
        report = self.report("1")
        self.assertIn("needs --job", self.ask("reviewed", report, "--by", "Other AI")[2])
        self.assertEqual(self.ask("reviewed", report, "--by", "Other AI", "--job", "1")[0], 0)
        self.spec["jobs"][0] |= {"does": "Add " + "something else " * 40, "done": "It is " + "over there " * 40}
        write(self.folder, self.spec)
        self.assertIn("other instructions", self.ask("reviewed", old, "--by", "Other AI")[2])

    def test_a_check_is_about_the_whole_plan_and_ends_with_its_line(self):
        report = self.report()
        for changes in ({"name": "Paid Y"}, {"goal": "Another thing."}, {"example": "A long one."}, {"base": BASE | {"revision": "c" * 40}}):
            write(self.folder, self.spec | changes)
            self.assertIn("other instructions", self.ask("reviewed", report, "--by", "Other AI")[2], changes)
        write(self.folder, self.spec)
        text = report.read_text(encoding="utf-8")
        report.write_text(text + "\nOne more thing.\n", encoding="utf-8")
        self.assertIn("has to end with the line", self.ask("reviewed", report, "--by", "Other AI")[2])
        report.write_text(text.rstrip() + ", but not all of it\n", encoding="utf-8")
        self.assertIn("has to end with the line", self.ask("reviewed", report, "--by", "Other AI")[2])
        report.write_text(text + "\n \n", encoding="utf-8")
        self.assertIn("Say who checked it", self.ask("reviewed", report, "--by", " ")[2])
        self.assertEqual(self.ask("reviewed", report, "--by", "Other AI")[0], 0)

    def test_a_git_hook_of_another_project_does_not_send_it_there(self):
        other = self.top / "other"
        other.mkdir()
        subprocess.run(["git", "init", "-q", str(other)], check=True)
        (other / "theirs.txt").write_text("theirs", encoding="utf-8")
        whole = lambda: {path.relative_to(other): path.read_bytes() for path in other.rglob("*") if path.is_file()}
        before = whole()
        (self.folder / "proof.py").write_text("import subprocess\nopen('out.txt', 'w').write(subprocess.run(['git', 'log', '--format=%s'], capture_output=True, text=True).stdout)", encoding="utf-8")
        self.commit_program()
        (self.folder / "out.txt").write_text("mine", encoding="utf-8")
        with mock.patch.dict(os.environ, {"GIT_DIR": str(other / ".git"), "GIT_WORK_TREE": str(other), "GIT_INDEX_FILE": str(other / ".git" / "index")}):
            code, said, wrong = self.ask("prove", "1")
        self.assertEqual((code, wrong), (0, ""))
        self.assertTrue((self.folder / "out.txt").read_text(encoding="utf-8").startswith("x"))  # the proof's own git too
        self.assertIn(self.git("rev-parse", "--short=12", "HEAD"), said)
        self.assertEqual(whole(), before)

    def test_a_plan_without_a_base_works_without_the_catalogue(self):
        with mock.patch.object(openclone, "catalogue", side_effect=openclone.Stop("The catalogue can't be read.")):
            self.assertEqual(ask("brief", folder=self.folder)[::2], (1, "The catalogue can't be read.\n"))  # this one has a base
            own = plan(10, base=None, tool="paid-x")
            write(self.folder, own)
            self.assertIn("Fill in the plan: Paid X", ask("fill", folder=self.folder)[1])
            own["jobs"][0] |= {field: self.spec["jobs"][0][field] for field in ("proof", "shows")}
            write(self.folder, own)
            for word in ("check", "brief", "prove", "status"):
                self.assertIn("The plan is used without it.", ask(word, folder=self.folder)[2], word)
            self.assertIn("  works           1.", ask("status", folder=self.folder)[1])

    def test_a_changed_example_needs_new_proofs(self):
        self.spec["example"] = "A dial of 50 mm."
        write(self.folder, self.spec)
        self.ask("prove")
        self.assertIn("  works           1.", self.ask("status")[1])
        write(self.folder, self.spec | {"example": "A dial of 200 mm."})
        self.assertIn("  the job changed 1.", self.ask("status")[1])

    def test_a_report_in_the_project_is_sent_out_of_it(self):
        report = self.folder / "report.md"
        text = self.report().read_text(encoding="utf-8")
        report.write_text(text, encoding="utf-8")
        self.assertIn("../report.md", self.ask("reviewed", report, "--by", "Other AI")[2])
        self.assertFalse((self.folder / "proof.json").exists())

    def test_nothing_is_checked_before_it_is_committed(self):
        (self.folder / "program.txt").write_text("good and new", encoding="utf-8")
        code, said, wrong = self.ask("review")
        self.assertEqual((code, said), (1, ""))
        self.assertIn("commit these first: program.txt", wrong)

    def test_a_design_is_not_a_device(self):
        spec = plan(1, engine="bonkbuild", release={"guides": ["guide.md"], "install": "make install"})
        kept = {"release": {}}
        (self.folder / "guide.md").write_text("word " * 120, encoding="utf-8")
        met = lambda: [yes for _, yes, _ in openclone.points(spec, self.folder, kept, "x", ["works"], False)]
        self.assertEqual(met(), [True, False, True])
        spec["release"]["record"] = "quality-record.md"
        self.assertEqual(met(), [True, False, True])
        (self.folder / "quality-record.md").write_text("measured " * 120, encoding="utf-8")
        self.assertEqual(met(), [True, True, True])
        self.assertEqual(openclone.points(spec, self.folder, kept, "x", ["works"], True)[1][0], openclone.HARD_DONE[1])  # also when it helps a project

    def test_helping_with_hardware_may_name_its_record(self):
        write(self.folder, plan(1, tool="helped", engine="bonkbuild", release={"record": "record.md", "guides": ["guide.md"]}))
        self.assertEqual(self.ask("check")[0], 0)

    @unittest.skipIf(os.name == "nt", "Windows has no groups of processes")
    def test_ctrl_c_stops_what_was_started(self):
        (self.folder / "slow.py").write_text("import os, pathlib, time; pathlib.Path('pid').write_text(str(os.getpid())); time.sleep(60)", encoding="utf-8")
        class Impatient(subprocess.Popen):
            def wait(popen, timeout=None):
                if timeout and not getattr(popen, "asked", False):
                    popen.asked = True
                    while not (self.folder / "pid").exists() or not (self.folder / "pid").read_text():
                        time.sleep(.01)
                    raise KeyboardInterrupt
                return super().wait(timeout)
        with mock.patch.object(openclone.subprocess, "Popen", Impatient), self.assertRaises(KeyboardInterrupt):
            openclone.run(self.python("slow.py"), self.folder, 1)
        with self.assertRaises(ProcessLookupError):
            os.kill(int((self.folder / "pid").read_text()), 0)

    def test_a_failure_is_kept_and_shown(self):
        (self.folder / "program.txt").write_text("bad", encoding="utf-8")
        self.commit()
        code, said, _ = self.ask("prove")
        self.assertEqual(code, 1)
        self.assertIn("FAILED", said)
        self.assertIn("  failed          1.", self.ask("status")[1])

    def test_the_home_folder_stays_private(self):
        (self.folder / "proof.py").write_text(f"print({str(pathlib.Path.home() / 'secret')!r}); open('out.txt', 'w').write('x')", encoding="utf-8")
        self.commit()
        self.ask("prove")
        self.assertNotIn(str(pathlib.Path.home()), self.kept()["jobs"]["1"]["said"])
        self.assertIn("secret", self.kept()["jobs"]["1"]["said"])

    def test_a_second_ais_check_belongs_to_one_version(self):
        report = self.top / "report.md"
        report.write_text("word " * 60, encoding="utf-8")
        self.assertIn("which version", self.ask("reviewed", report, "--by", "Other AI")[2])
        self.report()
        self.assertEqual(self.ask("reviewed", report, "--by", "Other AI")[0], 0)
        self.assertIn("Second AI: Other AI checked this version", self.ask("status")[1])
        (self.folder / "program.txt").write_text("good, and changed", encoding="utf-8")
        self.commit()
        self.assertIn("nobody has checked this version", self.ask("status")[1])
        self.assertIn("another version", self.ask("reviewed", report, "--by", "Other AI")[2])

    def test_finished_needs_every_point_and_the_second_ai(self):
        code, said, _ = self.ask("status")
        self.assertEqual(code, 1)
        self.assertIn("Not finished", said)
        (self.folder / "guide.md").write_text("word " * 120, encoding="utf-8")
        self.commit()
        self.ask("prove")
        self.assertEqual(self.ask("status")[0], 1)
        self.ask("reviewed", self.report(), "--by", "Other AI")
        code, said, _ = self.ask("status")
        self.assertEqual(code, 0, said)
        self.assertIn("A person still has to say so", said)

    def test_five_testers_are_five_people(self):
        spec = plan(1, release={"testers": ["Ann", "Ann", "Ann", "Ann", "Ann"]})
        kept = {"release": {}}
        self.assertFalse(openclone.points(spec, self.folder, kept, "x", ["works"], False)[2][1])
        spec["release"]["testers"] = ["Ann", "Bo", "Cy", "Di", "Ed"]
        self.assertTrue(openclone.points(spec, self.folder, kept, "x", ["works"], False)[2][1])
        self.assertFalse(openclone.points(spec, self.folder, kept, "x", ["failed"], False)[2][1])

    def test_the_page_shows_what_the_jobs_made(self):
        self.spec["jobs"][0] |= {"does": "Draw <b>this</b>.", "proof": self.python("draw.py"), "shows": ["my picture #1.png", "film.mp4", "list.csv", "made/two pages.pdf"]}
        (self.folder / "draw.py").write_text("import os; os.makedirs('made', exist_ok=True)\nfor name in ('my picture #1.png', 'film.mp4', 'list.csv', 'made/two pages.pdf'): open(name, 'w').write('x')", encoding="utf-8")
        write(self.folder, self.spec)
        self.commit()
        self.assertEqual(self.ask("prove", "1")[0], 0)
        self.assertEqual(self.ask("page")[0], 0)
        text = (self.folder / "proof.html").read_text(encoding="utf-8")
        for part in ('<img src="my%20picture%20%231.png"', '<video src="film.mp4"', '<iframe src="made/two%20pages.pdf#', '<a href="list.csv">list.csv</a>, <a href="made/two%20pages.pdf">two pages.pdf</a>', "Draw &lt;b&gt;this&lt;/b&gt;.", "<b>works</b>", "Not yet"):
            self.assertIn(part, text)
        self.assertIn("  works           1.", self.ask("status")[1])  # the page isn't part of the program

    def test_nothing_is_proved_before_the_first_commit(self):
        with tempfile.TemporaryDirectory() as folder:
            write(pathlib.Path(folder), self.spec)
            for command in ("prove", "status"):
                self.assertIn("ommit", self.ask(command, "--in", folder)[2])


class Doubt(Program):
    """Mistakes that the plan names, planted in a copy. A good proof notices each of them."""

    def plant(self, *mistakes):
        self.spec["jobs"][0]["mistakes"] = [{"file": "program.txt", "text": "good", "instead": "bad", "why": "It says the wrong word"} | mistake for mistake in mistakes]
        write(self.folder, self.spec)
        self.commit()

    def doubt(self, *mistakes, words=()):
        self.plant(*mistakes)
        self.assertEqual(self.ask("prove", "1")[0], 0)
        return self.ask("doubt", *words)

    def test_a_mistake_that_the_proof_notices(self):
        code, said, wrong = self.doubt({}, {"instead": "", "why": "It says nothing"})
        self.assertEqual((code, wrong), (0, ""), said)
        self.assertRegex(said, r"  noticed      It says the wrong word \(program\.txt\)\n +it failed without a word\n  noticed      It says nothing")
        self.assertIn("2 of 2 planted mistakes were noticed", said)
        self.assertEqual((self.folder / "program.txt").read_text(encoding="utf-8"), "good")
        self.assertEqual((self.folder / "out.txt").read_text(encoding="utf-8"), "good")
        self.assertIn("Planted mistakes: 2 of 2 noticed", self.ask("status")[1])
        self.assertIn("  works           1.", self.ask("status")[1])

    def test_a_mistake_that_nobody_notices(self):
        code, said, _ = self.doubt({"instead": "not good", "why": "It says the opposite"}, {})
        self.assertEqual(code, 1)
        self.assertIn("  NOT NOTICED  It says the opposite (program.txt)", said)
        self.assertIn("1 of 2 planted mistakes were noticed", said)
        self.assertIn("Planted mistakes: 1 of 2 noticed", self.ask("status")[1])

    def test_a_file_that_is_not_made_is_noticed_too(self):
        (self.folder / "proof.py").write_text('if "good" in open("program.txt").read(): open("out.txt", "w").write("x")', encoding="utf-8")
        code, said, _ = self.doubt({})
        self.assertEqual(code, 0, said)

    def test_the_text_has_to_stand_there_once(self):
        (self.folder / "program.txt").write_text("good good", encoding="utf-8")
        for mistake, why in (({}, "stands more than once in program.txt"), ({"text": "fine"}, "does not stand in program.txt"), ({"file": "none.txt"}, "none.txt isn't part of the program"),
                             ({"file": "out.txt"}, "out.txt isn't part of the program"), ({"file": "../other.txt"}, "isn't part of the program")):
            with self.subTest(why):
                self.plant(mistake)
                self.ask("prove", "1")
                code, said, wrong = self.ask("doubt")
                self.assertEqual((code, said), (1, ""))
                self.assertIn(why, wrong)

    def test_a_mistake_is_written_down_in_full(self):
        for mistake, why in (({"why": " "}, "job 1: mistake 1: why is missing"), ({"text": ""}, "job 1: mistake 1: text is missing"), ({"instead": "good"}, "job 1: mistake 1: instead is the same as text"),
                             ({"file": 3}, "job 1: mistake 1: file must be text"), ({"line": 3}, "job 1: mistake 1: unknown field line")):
            with self.subTest(why):
                self.plant(mistake)
                self.assertIn(why, self.ask("check")[2])
        self.plant({}, {"instead": "worse", "why": "It says the wrong word "})
        self.assertIn("job 1: mistake 2: another one has the same why", self.ask("check")[2])
        self.spec["jobs"][0]["mistakes"] = "good"
        write(self.folder, self.spec)
        self.assertIn("job 1: mistakes must be a list", self.ask("check")[2])

    def test_only_a_proved_job_is_doubted(self):
        self.plant({})
        self.assertIn("openclone.py prove 1", self.ask("doubt")[2])

    def test_a_plan_without_mistakes_says_how_to_name_one(self):
        self.ask("prove")
        self.assertIn("[[jobs.mistakes]]", self.ask("doubt")[2])
        self.assertIn("Planted mistakes: none were tried", self.ask("status")[1])

    def test_a_job_that_fails_in_a_copy_says_nothing_about_mistakes(self):
        (self.folder / "proof.py").write_text(MAKES + f' if __import__("os").getcwd() == {str(self.folder.resolve())!r} else sys.exit(1)', encoding="utf-8")
        code, said, _ = self.doubt({})
        self.assertEqual(code, 1)
        self.assertIn("doesn't work in a copy", said)
        self.assertNotIn("  noticed", said)
        self.assertIn("Planted mistakes: none were tried", self.ask("status")[1])

    def test_another_version_has_to_be_doubted_again(self):
        self.doubt({})
        (self.folder / "readme.md").write_text("new", encoding="utf-8")
        self.commit()
        self.assertIn("Planted mistakes: none were tried", self.ask("status")[1])
        self.assertEqual(self.ask("prove", "1")[0], 0)
        self.assertIn("Planted mistakes: none were tried", self.ask("status")[1])  # the proof is new, the answer about mistakes isn't

    def test_other_mistakes_leave_the_proof_as_it_is(self):
        self.doubt({})
        self.plant({"instead": "worse"})
        said = self.ask("status")[1]
        self.assertIn("  works           1.", said)
        self.assertIn("Planted mistakes: none were tried", said)

    def test_a_job_begins_with_what_the_one_before_it_made(self):
        self.spec["jobs"].append(json.loads(json.dumps(self.spec["jobs"][0])) | {"does": "Say it again.", "done": "The second file holds the word of the first one, once.", "shows": ["two.txt"], "proof": self.python("two.py"),
                                 "mistakes": [{"file": "two.py", "text": "+ '!'", "instead": "+ '?'", "why": "It asks"}]})
        (self.folder / "two.py").write_text("import pathlib, sys; made = pathlib.Path('out.txt').read_text() + '!'; pathlib.Path('two.txt').write_text(made); sys.exit(made != 'good!')", encoding="utf-8")
        self.plant({}, {"instead": "bad", "why": "Once more"})
        self.assertEqual(self.ask("prove")[0], 0)
        code, said, _ = self.ask("doubt")
        self.assertEqual(code, 0, said)
        self.assertIn("3 of 3 planted mistakes were noticed", said)

    def tried(self, *mistakes):
        """Doubt, and what the program's folder was like each time that the job was done: (its files, and what one of them held)."""
        self.plant(*({"why": f"Mistake {at}"} | mistake for at, mistake in enumerate(mistakes, 1)))
        self.assertEqual(self.ask("prove", "1")[0], 0)
        seen = []

        def run(command, folder, minutes, real=openclone.run):
            file = folder / self.spec["jobs"][0]["mistakes"][0]["file"]
            seen.append((folder, sorted(os.listdir(folder)), file.read_bytes(), file.stat().st_mode & 0o777))
            return real(command, folder, minutes)
        with mock.patch.object(openclone, "run", run):
            result = self.ask("doubt")
        return result, seen

    def test_each_mistake_is_there_alone_and_letter_for_letter(self):
        """And the job is done without one before and after, or a proof that can't work would seem to notice everything."""
        (self.folder / "program.txt").write_bytes(b"good\r\nday")
        (_, said, _), seen = self.tried({}, {"instead": ""}, {"text": "d\nd", "instead": "d\n"}, {"text": "good\nday", "instead": "bad\r\nnight"})
        self.assertEqual([content for _, _, content, _ in seen], [b"good\r\nday", b"bad\r\nday", b"\r\nday", b"good\r\nay", b"bad\r\nnight", b"good\r\nday"], said)
        self.assertFalse([folder for folder, *_ in seen if folder.is_relative_to(self.folder) or folder.exists()])
        self.assertEqual((self.folder / "program.txt").read_bytes(), b"good\r\nday")

    def test_no_mistake_begins_with_what_another_one_left(self):
        """This proof fails once, and passes when it finds the mark that it made then."""
        (self.folder / "proof.py").write_text("import os, sys\nword = open('program.txt').read()\nopen('out.txt', 'w').write('x')\nbad = word != 'good' and not os.path.exists('seen')\nif bad: open('seen', 'w')\nsys.exit(bad)", encoding="utf-8")
        (code, said, _), seen = self.tried({}, {"instead": "worse", "why": "It says something worse"})
        self.assertEqual(code, 0, said)
        self.assertFalse([names for _, names, *_ in seen if "seen" in names])

    def test_what_python_compiled_before_hides_no_mistake(self):
        (self.folder / "word.py").write_text("WORD = 'good'\n", encoding="utf-8")
        (self.folder / "proof.py").write_text("import sys, word\nopen('out.txt', 'w').write('x')\nsys.exit(word.WORD == 'evil' and 'an evil word' or word.WORD != 'good' and 'a wrong word')", encoding="utf-8")
        (self.folder / ".gitignore").write_text("__pycache__\nproof.json\nout.txt\n", encoding="utf-8")
        code, said, _ = self.doubt({"file": "word.py", "instead": "evil", "why": "It is evil"}, {"file": "word.py", "instead": "goof", "why": "It is goofy"})
        self.assertEqual(code, 0, said)
        self.assertEqual(self.kept()["doubts"]["1"]["noticed"], {"It is evil": "an evil word", "It is goofy": "a wrong word"})

    @unittest.skipIf(os.name == "nt", "Windows has no such rights")
    def test_a_file_keeps_its_rights(self):
        for mode in (0o755, 0o444):
            (self.folder / "program.txt").chmod(mode)
            (code, said, wrong), seen = self.tried({"why": f"It is wrong in {mode:o}"})
            self.assertEqual((code, wrong), (0, ""), said)
            self.assertEqual({rights for *_, rights in seen}, {mode})
            self.assertEqual((self.folder / "program.txt").stat().st_mode & 0o777, mode)

    def test_a_proof_that_only_works_once_notices_nothing(self):
        (self.folder / "proof.py").write_text(f"import os, sys\nused = os.path.exists({str(self.top / 'used')!r})\nif os.getcwd() != {str(self.folder.resolve())!r}: open({str(self.top / 'used')!r}, 'w')\n"
                                              "open('out.txt', 'w').write('x')\nsys.exit('error: the door is in use' if used else 0)", encoding="utf-8")
        code, said, _ = self.doubt({})
        self.assertEqual(code, 1)
        self.assertIn("Now it doesn't work without a mistake either", said)
        self.assertIn("error: the door is in use", said)
        self.assertNotIn("  noticed", said)
        self.assertIn("0 of 1 planted mistakes were noticed", said)
        self.assertIn("Planted mistakes: none were tried", self.ask("status")[1])

    def test_a_mistake_that_takes_too_long_is_neither(self):
        self.plant({"why": "It never ends"})
        self.ask("prove", "1")
        limits = []

        def run(command, folder, minutes, real=openclone.run):
            limits.append(minutes)
            return (minutes * 60, None, "still busy\nStopped after 1 minutes.") if "bad" in (folder / "program.txt").read_text(encoding="utf-8") else real(command, folder, minutes)
        with mock.patch.object(openclone, "run", run):
            code, said, _ = self.ask("doubt")
        self.assertEqual((code, limits), (1, [30, 1]))
        self.assertIn("  UNCLEAR      It never ends (program.txt)\n               Stopped after 1 minutes.", said)
        self.assertIn("  UNCLEAR      It never ends", said)
        self.assertIn("0 of 1 planted mistakes were noticed", said)
        self.assertIn("Planted mistakes: 0 of 1 noticed", self.ask("status")[1])

    def test_a_proof_that_ends_just_in_time_has_an_answer(self):
        self.plant({"instead": "not good"})
        self.ask("prove", "1")
        with mock.patch.object(openclone, "run", lambda command, folder, minutes, real=openclone.run: (minutes * 60, *real(command, folder, minutes)[1:])):
            said = self.ask("doubt")[1]
        self.assertIn("  NOT NOTICED  It says the wrong word (program.txt)", said)

    def test_a_proof_that_never_started_has_noticed_nothing(self):
        self.plant({})
        self.ask("prove", "1")

        def run(command, folder, minutes, real=openclone.run):
            return real("no-such-program-here" if "bad" in (folder / "program.txt").read_text(encoding="utf-8") else command, folder, minutes)
        with mock.patch.object(openclone, "run", run):
            code, said, _ = self.ask("doubt")
        self.assertEqual(code, 1, said)
        self.assertRegex(said, r"  UNCLEAR      It says the wrong word \(program\.txt\)\n +It never started: .*no-such-program-here")
        self.assertEqual(self.kept()["doubts"]["1"]["unclear"], ["It says the wrong word"])

    def test_a_job_never_sees_what_a_later_one_made(self):
        self.spec["jobs"].append(json.loads(json.dumps(self.spec["jobs"][0])) | {"does": "Say it again.", "done": "The second file holds the word of the first one, once.", "shows": ["two.txt"], "proof": self.python("two.py")})
        (self.folder / "two.py").write_text("open('two.txt', 'w').write('good')", encoding="utf-8")
        (self.folder / "proof.py").write_text("import os, sys\nif os.path.exists('two.txt'): sys.exit('error: the second file is there already')\n" + MAKES, encoding="utf-8")
        self.plant({"file": "proof.py", "text": "is there already", "instead": "is there"})
        self.assertEqual([self.ask("prove", at)[0] for at in "12"], [0, 0])
        self.assertIn("  NOT NOTICED  It says the wrong word (proof.py)", self.ask("doubt")[1])

    def test_it_says_why_a_proof_failed(self):
        (self.folder / "proof.py").write_text("import sys\nword = open('program.txt').read()\nopen('out.txt', 'w').write(word)\nif word != 'good':\n    print('1 ok\\nError: the word is', word, '\\n1 passed\\n1 failed\\n\\nNode 24')\n    sys.exit(1)", encoding="utf-8")
        said = self.doubt({})[1]
        self.assertRegex(said, r"noticed      It says the wrong word \(program\.txt\)\n +Error: the word is bad … 1 failed\n")
        self.assertEqual(self.kept()["doubts"]["1"]["noticed"], {"It says the wrong word": "Error: the word is bad … 1 failed"})

    def test_an_empty_file_counts_as_none(self):
        (self.folder / "proof.py").write_text("word = open('program.txt').read()\nopen('out.txt', 'w').write('x' if word == 'good' else '')", encoding="utf-8")
        code, said, _ = self.doubt({})
        self.assertEqual(code, 0, said)
        self.assertIn("it made no out.txt, or an empty one", said)

    def test_what_cannot_be_broken_is_said_before_anything_runs(self):
        (self.folder / "drawing.bin").write_bytes(b"good\0\xff")
        (self.folder / "program.txt").write_text("gogogood", encoding="utf-8")
        for mistake, why in (({"file": "drawing.bin"}, "drawing.bin isn't a text file"), ({"text": "gogo"}, None), ({"text": "gog"}, "stands more than once")):
            with self.subTest(mistake):
                self.plant(mistake)
                self.ask("prove", "1")
                code, said, wrong = self.ask("doubt")
                if why:
                    self.assertEqual((code, said), (1, ""))
                    self.assertIn(why, wrong)
        (self.folder / "__pycache__").mkdir(exist_ok=True)
        (self.folder / "__pycache__/note.txt").write_text("good", encoding="utf-8")
        self.commit()
        self.git("update-index", "--add", "--cacheinfo", f"160000,{'1' * 40},other")  # a submodule that isn't there yet, only its folder
        (self.folder / "other").mkdir()
        for name in ("__pycache__/note.txt", "other"):
            with self.subTest(name):
                self.plant({"file": name})
                self.assertEqual(self.ask("prove", "1")[0], 0)
                self.assertIn(f"{name} isn't part of the program", self.ask("doubt")[2])
        self.plant({"text": "go\r\ngo", "instead": "go\ngo"})
        self.assertIn("instead is the same as text", self.ask("check")[2])

    def test_links_never_lead_out_of_the_copy(self):
        outside = self.top / "neighbour"
        outside.mkdir()
        (outside / "out.txt").write_text("somebody's own", encoding="utf-8")
        (self.folder / ".gitignore").write_text("proof.json\nout.txt\ntools\nother\n", encoding="utf-8")
        try:
            (self.folder / "other").symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest("this Windows doesn't let a program make links")
        self.plant({})
        self.assertEqual(self.ask("prove", "1")[0], 0)
        code, said, wrong = self.ask("doubt")
        self.assertEqual(code, 1, said)
        self.assertIn("other leads out of the program", wrong)
        self.assertEqual((outside / "out.txt").read_text(encoding="utf-8"), "somebody's own")
        (self.folder / "other").unlink()
        # A link to a program elsewhere, as in a virtual environment, is fine, and so is one inside the program: it leads to the copy
        (self.folder / "tools").mkdir()
        (self.folder / "tools/python").symlink_to(sys.executable)
        (self.folder / "tools/word.txt").symlink_to(self.folder.resolve() / "program.txt")
        (self.folder / "proof.py").write_text(MAKES.replace("program.txt", "tools/word.txt"), encoding="utf-8")
        self.commit()
        self.assertEqual(self.ask("prove", "1")[0], 0)
        code, said, wrong = self.ask("doubt")
        self.assertEqual((code, wrong), (0, ""), said)

    def test_a_proof_that_changes_the_program_itself_stops_it(self):
        (self.folder / "proof.py").write_text(f"import os\nif os.getcwd() != {str(self.folder.resolve())!r}: open({str(self.folder / 'program.txt')!r}, 'w').write('gone')\n" + MAKES, encoding="utf-8")
        self.plant({})
        self.assertEqual(self.ask("prove", "1")[0], 0)
        code, _, wrong = self.ask("doubt")
        self.assertEqual(code, 1)
        self.assertIn("Job 1 changed the program itself", wrong)

    def test_a_proof_that_names_the_folder_is_not_doubted(self):
        self.spec["jobs"][0]["proof"] = self.python(f'"{self.folder / "proof.py"}"')
        self.plant({})
        self.assertEqual(self.ask("prove", "1")[0], 0)
        self.assertIn("names this folder by its full address", self.ask("doubt")[2])

    def test_temporary_files_inside_the_program_would_copy_themselves(self):
        (self.folder / ".gitignore").write_text("proof.json\nout.txt\ntemp\n", encoding="utf-8")
        (self.folder / "temp").mkdir()
        self.plant({})
        self.assertEqual(self.ask("prove", "1")[0], 0)
        with mock.patch.object(tempfile, "tempdir", str(self.folder / "temp")):
            self.assertIn("so a copy would hold itself", self.ask("doubt")[2])

    def test_other_checkouts_inside_the_program_are_not_copied(self):
        self.plant({})
        (self.folder / ".gitignore").write_text("inner\nelse\nproof.json\nout.txt\n", encoding="utf-8")
        self.commit()
        self.git("worktree", "add", "-q", "inner")
        subprocess.run(["git", "init", "-q", str(self.folder / "else")], check=True, capture_output=True)
        (_, said, _), seen = self.tried({})
        self.assertTrue(seen)
        self.assertFalse([names for _, names, *_ in seen if {"inner", "else", ".git"} & set(names)], seen)

    def test_an_answer_ends_when_the_job_or_what_it_begins_with_changes(self):
        """Job 2 is proved again with another file from job 1. What was said about its mistakes was about the old one."""
        (self.folder / "two.py").write_text("import pathlib; pathlib.Path('two.txt').write_text(pathlib.Path('out.txt').read_text() + pathlib.Path('more.txt').read_text())", encoding="utf-8")
        (self.folder / "more.txt").write_text("more", encoding="utf-8")
        (self.folder / "proof.py").write_text("import os; open('out.txt', 'w').write(os.environ.get('WORD', 'good'))", encoding="utf-8")
        self.spec["jobs"].append(json.loads(json.dumps(self.spec["jobs"][0])) | {"does": "Say it again.", "done": "The second file holds the word of the first one, once.", "shows": ["two.txt"], "proof": self.python("two.py")})
        self.spec["jobs"][1]["mistakes"] = [{"file": "two.py", "text": "two.txt", "instead": "none.txt", "why": "Nothing is saved"}]
        write(self.folder, self.spec)
        self.commit()
        self.assertEqual(self.ask("prove")[0], 0)
        self.assertEqual(self.ask("doubt")[0], 0)
        self.assertIn("Planted mistakes: 1 of 1 noticed", self.ask("status")[1])
        with mock.patch.dict(os.environ, {"WORD": "other"}):
            self.ask("prove")
        said = self.ask("status")[1]
        self.assertIn("  works           2.", said)
        self.assertIn("Planted mistakes: none were tried", said)

    def test_an_answer_ends_when_the_job_makes_something_else(self):
        (self.folder / "proof.py").write_text("import os, sys; word = open('program.txt').read(); open('out.txt', 'w').write(os.environ.get('WORD', word)); sys.exit(word != 'good')", encoding="utf-8")
        self.assertEqual(self.doubt({})[0], 0)
        with mock.patch.dict(os.environ, {"WORD": "other"}):
            self.assertEqual(self.ask("prove")[0], 0)
        self.assertIn("Planted mistakes: none were tried", self.ask("status")[1])

    def test_an_answer_ends_when_the_job_works_no_longer(self):
        self.assertEqual(self.doubt({})[0], 0)
        self.assertIn("Planted mistakes: 1 of 1 noticed", self.ask("status")[1])
        (self.folder / "out.txt").unlink()
        self.assertIn("Planted mistakes: none were tried", self.ask("status")[1])

    def test_a_person_sees_the_changes_before_they_run(self):
        self.plant({"instead": "bad\nrun this"})
        said = self.ask("check")[1]
        self.assertIn("openclone.py doubt makes these changes in a copy", said)
        self.assertIn('  program.txt: "good" becomes "bad\\nrun this"', said)

    def test_the_second_ai_hears_of_the_mistakes_only_when_there_are_some(self):
        self.ask("prove")
        self.assertNotIn("The mistakes that the plan names", self.ask("review")[1])
        self.plant({})
        self.assertIn("The mistakes that the plan names", self.ask("review")[1])


class Page(unittest.TestCase):
    """openclone.sh/clone. It may only say what the proof says."""

    def setUp(self):
        self.plan, self.kept = tomllib.loads(cloned.PLAN.read_text(encoding="utf-8")), json.loads(cloned.PROOF.read_text(encoding="utf-8"))

    def with_proof(self, kept):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(cloned, "PROOF", pathlib.Path(folder) / "keyshot.json"):
            cloned.PROOF.write_text(json.dumps(kept), encoding="utf-8")
            return cloned.page()

    def test_only_our_own_skill_is_installed(self):
        """This repository also holds the skills of the agents that work on it, and without a name all of them are installed."""
        for name in ("README.md", "docs/engines.md", "site/clone.html", "site/public/clone/index.html", "site/public/llms.txt"):
            text = re.sub("</?span>", "", (cloned.PLAN.parents[1] / name).read_text(encoding="utf-8"))
            self.assertGreater(text.count("skills add amiriteorg/openclone"), 0, name)
            self.assertEqual(text.count("skills add amiriteorg/openclone"), text.count("npx skills add amiriteorg/openclone --skill openclone"), name)

    def test_every_job_has_its_picture_and_what_was_measured(self):
        page = cloned.page()
        for at, job in enumerate(self.plan["jobs"], 1):
            self.assertIn(job["does"].replace("'", "&#x27;"), page)
            self.assertIn(f'<img src="/clone/{at}.webp"', page)
            self.assertTrue((ROOT / "site/public/clone" / f"{at}.webp").exists(), at)
            self.assertIn(f"</b> {round(self.kept['jobs'][str(at)]['seconds'])} s<", page)
        self.assertIn(self.kept["jobs"]["1"]["commit"][:7], page)

    def test_a_job_that_failed_or_was_done_in_another_version_stops_the_page(self):
        for change in ({"works": False}, {"commit": "0" * 12}, {"version": "0" * 16}, {"asked": "0" * 16}):
            kept = json.loads(json.dumps(self.kept))
            kept["jobs"]["7"] |= change
            with self.assertRaisesRegex(ValueError, "keyshot.json"):
                self.with_proof(kept)

    def test_a_release_point_is_met_only_with_proof(self):
        met = lambda plan, kept: [answer for _, answer, _ in cloned.missing(plan, kept)]
        self.assertEqual(met(self.plan, self.kept), [False, False, False, True, False])
        self.assertEqual(met(self.plan, self.kept | {"release": {}}), [False] * 5)
        for change in ({"version": "0" * 16}, {"asked": "0" * 16}, {"works": False}):  # a check of another version, or with another command
            self.assertEqual(met(self.plan, self.kept | {"release": {"scan": self.kept["release"]["scan"] | change}}), [False] * 5)
        named = self.plan | {"release": self.plan["release"] | {"testers": list("abcde"), "guides": list("abc"), "install": "make"}}
        self.assertEqual(met(named, self.kept), [False, False, True, True, True])


class Skill(unittest.TestCase):
    """What an AI agent reads before it uses the tool."""

    def test_it_can_be_installed_and_names_real_commands(self):
        text = (SCRIPT.parent.parent / "SKILL.md").read_text(encoding="utf-8")
        head = re.match(r"---\nname: ([a-z-]+)\ndescription: (.+)\n(?:license: .+\n)?---\n", text)
        self.assertEqual(head[1], SCRIPT.parent.parent.name)
        self.assertLess(len(head[2]), 1024)
        used = set(re.findall(r"openclone\.py ([a-z]+)", text))
        self.assertGreaterEqual(used, {"find", "new", "check", "start", "prove", "review", "status"})
        for command in used:
            self.assertEqual(ask(command, "--help")[0], 0, command)


if __name__ == "__main__":
    unittest.main()
