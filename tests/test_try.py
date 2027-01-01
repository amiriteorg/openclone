"""What is tried is pinned and free to use, and the page says what the results say."""

import base64
import contextlib
import copy
import ctypes
import gzip
import hashlib
import io
import itertools
import json
import os
import pathlib
import re
import runpy
import socket
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import tomllib
import unittest
import unittest.mock
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts/try"), str(ROOT / "tried/maya")]

import desk  # noqa: E402
import page  # noqa: E402
from tried.maya import solid  # noqa: E402

# check.py needs two libraries that only the virtual machine has. The tests use only what does without them.
with unittest.mock.patch.dict(sys.modules, cv2=unittest.mock.MagicMock(), numpy=unittest.mock.MagicMock()):
    from tried.maya import check  # noqa: E402

PLANS = [tomllib.loads(file.read_text()) for file in sorted((ROOT / "tried").glob("*.toml"))]
PROJECTS = {"adobe-acrobat", "after-effects", "airtable", "illustrator", "premiere", "solidworks"}  # one piece of work from start to finish, for an article. It has steps, and no page of ten jobs
PLAN = {"tool": "x", "title": "Two jobs", "maker": "M&M", "ties": "We know the makers of <B>.",
        "jobs": [{"id": "one", "does": "Do <one>", "done": "It is done.", "source": "https://example.org/1", "maker": "Somebody else"},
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


def free(item):
    """CC0 or MIT, or a film that NASA made itself: https://eol.jsc.nasa.gov/FAQ/ says it isn't protected by copyright."""
    if re.search("CC0|MIT", item["by"]):
        return True
    host = urllib.parse.urlsplit(item["page"]).hostname or ""
    return (host == "nasa.gov" or host.endswith(".nasa.gov")) and "not protected by copyright" in item["by"]


class Plans(unittest.TestCase):
    def test_a_project_says_what_has_to_come_out_and_gets_no_page_of_ten_jobs(self):
        for plan in PLANS:
            self.assertEqual("steps" in plan, plan["tool"] in PROJECTS)
        for plan in (plan for plan in PLANS if plan["tool"] in PROJECTS):
            self.assertNotIn("jobs", plan)
            self.assertFalse((ROOT / "tried" / plan["tool"] / "results.toml").exists())
            self.assertEqual(len({step["id"] for step in plan["steps"]}), len(plan["steps"]))
            self.assertTrue(all(step["does"] and step["done"] for step in plan["steps"]))

    def test_ten_jobs_with_a_source_and_test_files_that_exist(self):
        for plan in (plan for plan in PLANS if plan["tool"] not in PROJECTS):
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
                self.assertRegex(item["url"], desk.ADDRESS)
            for item in plan["material"].values():
                self.assertTrue(item["url"].startswith("https://"), item["url"])
                self.assertTrue(free(item), item)

    def test_only_nasa_itself_can_say_that_a_film_has_no_copyright(self):
        said = "NASA Johnson Space Center, not protected by copyright"
        self.assertTrue(free({"by": said, "page": "https://eol.jsc.nasa.gov/films/#one"}))
        self.assertTrue(free({"by": said, "page": "https://nasa.gov/one"}))
        for by, page in ((said, "https://example.org/nasa.gov"), (said, "https://nasa.gov.example.org/one"), (said, "https://notnasa.gov/one"),
                         (said, "https://nasa.gov@example.org/one"), (said, "https://example.org/#.nasa.gov"), (said, "one.nasa.gov"),
                         ("NASA Johnson Space Center", "https://eol.jsc.nasa.gov/films/#one"),
                         ("Somebody, all rights reserved", "https://www.nasa.gov/one")):
            self.assertFalse(free({"by": by, "page": page}), (by, page))

    def test_a_download_cannot_leave_its_folder_or_add_a_line(self):
        good = {"name": "a.AppImage", "sha256": "0" * 64, "url": "https://example.org/a"}
        for bad in ({"name": "../a"}, {"name": "a\tb"}, {"url": "http://example.org/a"}, {"url": "https://example.org/a\nb"}):
            with self.assertRaises(SystemExit, msg=bad):
                desk.job_files({"tool": "photoshop", "programs": {"a": {"files": [good | bad]}}}, "a")

    def test_a_container_image_is_named_by_its_checksum_and_never_by_a_tag(self):
        good = {"name": "a.oci", "sha256": "0" * 64, "url": "docker://ghcr.io/somebody/a"}
        plan = {"tool": "photoshop", "programs": {"a": {"files": [good]}}}
        self.assertEqual(desk.job_files(plan, "a")["downloads.tsv"], b"a.oci\t" + b"0" * 64 + b"\tdocker://ghcr.io/somebody/a\n")
        for bad in ("docker://ghcr.io/somebody/a:latest", "docker://a", "docker://ghcr.io/somebody/a@sha256:" + "1" * 64, "docker://-x/a", "docker-daemon:a",
                    "docker://ghcr.io/somebody/$(a)"):
            plan["programs"]["a"]["files"] = [good | {"url": bad}]
            self.assertRaises(SystemExit, desk.job_files, plan, "a")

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

    def test_a_file_that_does_not_arrive_is_noticed(self):
        said = io.StringIO()
        with (unittest.mock.patch.object(desk, "talk", return_value={"code": 1, "out": base64.b64encode(b"Permission denied").decode()}),
              unittest.mock.patch.object(sys, "argv", ["desk.py", "root@machine", "photoshop", "gimp", "put", __file__, "/there"]),
              contextlib.redirect_stdout(said)):
            self.assertEqual((desk.main(), said.getvalue()), (1, "Permission denied"))


@unittest.skipIf(os.name == "nt", "this runs on the desk, which is Linux")
class Hands(unittest.TestCase):
    def made(self, folder, before, names):
        began = time.monotonic()
        done = subprocess.run(["bash", "-c", f". {ROOT}/scripts/try/hand.sh; {before} made {names}; echo went on"], cwd=folder, capture_output=True, text=True)
        return done.returncode, done.stdout, time.monotonic() - began

    def test_a_job_ends_when_a_file_is_missing(self):
        with tempfile.TemporaryDirectory() as folder:
            (pathlib.Path(folder) / "tin_base.png").write_bytes(b"x")
            self.assertEqual(self.made(folder, "", "tin_")[:2], (0, "went on\n"))
            self.assertEqual(self.made(folder, "SECONDS=0; sleep() { SECONDS=$((SECONDS + 20)); };", "tin_ steel_")[:2], (1, "steel_* wasn't made.\n"))

    def test_a_file_that_is_still_written_is_waited_for(self):
        with tempfile.TemporaryDirectory() as folder:
            late = pathlib.Path(folder) / "late.png"
            slow = "(sleep 2; for i in 1 2 3 4 5 6; do echo x >> late.png; command sleep 0.5; done) > /dev/null 2>&1 &"
            code, _, seconds = self.made(folder, slow, "late")
            self.assertEqual((code, late.read_text()), (0, "x\n" * 6))
            self.assertLess(seconds, 20)

    def test_an_empty_file_or_one_that_goes_away_was_not_made(self):
        quick = "SECONDS=0; sleep() { SECONDS=$((SECONDS + 20)); };"
        for before, says in (("touch tin_base.png;", "It is still writing, or a file is empty.\n"),
                             ("echo x > tin_base.png; wc() { command wc \"$@\" && rm -f tin_base.png; };", "tin_* wasn't made.\n")):
            with self.subTest(before), tempfile.TemporaryDirectory() as folder:
                self.assertEqual(self.made(folder, before + quick, "tin_")[:2], (1, says))

    def test_a_file_that_cannot_be_read_was_not_made(self):
        with tempfile.TemporaryDirectory() as folder:
            (pathlib.Path(folder) / "tin_base.png").symlink_to("/not/there")
            self.assertEqual(self.made(folder, "SECONDS=0; sleep() { SECONDS=$((SECONDS + 20)); };", "tin_")[:2], (1, "tin_* wasn't made.\n"))

    def armorpaint(self, front, code, steps):
        """Its steps, with a window in front and with drawn.py ending like this. Prints every click and every wait."""
        before = f"xset() {{ :; }}; xdotool() {{ case $1 in getwindowfocus) echo '{front}' ;; click) echo $1 $2 ;; esac; }}; . {ROOT}/scripts/try/hand.sh"
        after = f". {ROOT}/tried/substance-painter/armorpaint.sh; drawn() {{ echo drawn >&2; return {code}; }}; sleep 0.01"
        done = subprocess.run(["bash", "-c", f"{before}; {after}; {steps}"], capture_output=True, text=True, timeout=60)
        return done.returncode, done.stdout.split("\n")[:-1], done.stderr.count("drawn")

    def test_armorpaint_steps_end_when_it_hangs_but_not_when_it_was_closed(self):
        for front, code, ends in (("x - ArmorPaint", 0, 0), ("x - ArmorPaint", 3, 0), ("x - ArmorPaint", 1, 1), ("Files", 1, 0)):
            with self.subTest(front=front, code=code):
                self.assertEqual(self.armorpaint(front, code, "echo went on")[:2], (ends, [] if ends else ["went on"]))

    def test_armorpaint_sees_every_step_of_the_wheel(self):
        code, said, waits = self.armorpaint("x - ArmorPaint", 0, "wheel 1 1 up 3; wheel 1 1 down 1")
        self.assertEqual((code, said), (0, ["click 4", "click 4", "click 4", "click 5"]))
        self.assertGreaterEqual(waits, 1 + 4 + 4)  # one for each step, and those before and after

    def test_a_program_has_started_when_it_shows_a_new_window(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, text in (("windows", "0x1\n"), ("setsid", '#!/bin/bash\nexec "$@"\n'), ("program", "#!/bin/bash\nsleep 2; echo 0x12 >> windows\n")):
                (pathlib.Path(folder) / name).write_text(text)
                (pathlib.Path(folder) / name).chmod(0o755)
            steps = (f". {ROOT}/scripts/try/hand.sh; opened() {{ cat windows; }}\n"
                     "app program; tail -1 windows; sleep() { :; }; app true; echo went on")
            done = subprocess.run(["bash", "-c", steps], cwd=folder, capture_output=True, text=True, timeout=60,
                                  env={**os.environ, "PATH": f"{folder}:{os.environ['PATH']}"})
            self.assertEqual((done.returncode, done.stdout, done.stderr), (1, "0x12\nNo new window in two minutes.\n", ""))

    def hand(self, steps, before=""):
        """These helpers with stand-ins for the keyboard, the mouse and podman."""
        said = "say() { echo \"say $1\"; }; click() { echo \"click $1 $2\"; }; sleep() { :; }"
        done = subprocess.run(["bash", "-c", f". {ROOT}/scripts/try/hand.sh; {said}; {before}\n{steps}"], capture_output=True, text=True, timeout=60)
        return done.returncode, done.stdout.split("\n")[:-1]

    def test_a_server_gets_its_options_in_front_of_the_image_and_its_command_behind_it(self):
        podman = 'podman() { case $1 in load) echo "Loaded image: sha256:abc" ;; *) echo "$*" >&2 ;; esac; }; exec 2>&1'
        run = "run -d --name {} --network=host --cgroups=disabled {}"
        for steps, asked in (("box db postgres -e A=b", run.format("db", "-e A=b abc")), ("box cache redis -- redis-server --requirepass x", run.format("cache", "abc redis-server --requirepass x"))):
            self.assertEqual(self.hand(steps, podman), (0, [asked]))
        self.assertEqual(self.hand("box db postgres; echo went on", "podman() { return 1; }"), (1, ["Can't load /opt/programs/postgres.oci."]))

    def test_a_server_that_never_answers_ends_the_job(self):
        late = 'n=0; curl() { n=$((n + 1)); [ $n = 3 ]; }'
        self.assertEqual(self.hand("answers 60 http://localhost; echo after $n", late), (0, ["after 3"]))
        self.assertEqual(self.hand("answers 1 http://localhost; echo went on", "curl() { command sleep 0.1; false; }"), (1, ["http://localhost didn't answer in 1 seconds."]))

    def test_a_file_is_only_chosen_when_it_is_there_and_the_window_closes(self):
        windows = "echo 2 > {0}/windows; opened() {{ seq $(cat {0}/windows); }}; click() {{ echo 1 > {0}/windows; }}"
        with tempfile.TemporaryDirectory() as folder:
            file = pathlib.Path(folder) / "book.csv"
            self.assertEqual(self.hand(f"pick {file}; echo went on", windows.format(folder)), (1, [f"There is no {file}."]))
            file.touch()
            self.assertEqual(self.hand(f"pick {file}; echo went on", windows.format(folder)), (0, ["say /", f"say {str(file)[1:]}", "went on"]))
            self.assertEqual(self.hand(f"pick {file}; echo went on", "opened() { seq 2; }")[0], 1)


class Error(ctypes.Structure):
    """XErrorEvent, as libX11 describes it."""
    _fields_ = [("type", ctypes.c_int), ("display", ctypes.c_void_p), ("resourceid", ctypes.c_ulong), ("serial", ctypes.c_ulong), ("code", ctypes.c_ubyte)]


class Pictures(unittest.TestCase):
    NEW, OTHER, CLOSED = 90, 22, 17

    def wait(self, *words, early=(), later=(), each=0.0, error=None, able=1, fast=False):
        """Runs drawn.py with a screen that tells of these events: some from before a letter was typed, which are still on their way, and some
        after it. Every look at the clock takes a while. A fast program has drawn again whenever somebody takes note. Returns what happened in which order, and how it ended."""
        waiting, way, later, happened, now, screen = [], [], [list(events) for events in later], [], [0.0], unittest.mock.MagicMock()
        seen = [True]  # the screen tells of a new picture once, until somebody has taken note

        def pending(display):
            while waiting and waiting[0] == self.NEW and not seen[0]:
                waiting.pop(0)
            return len(waiting)

        def tell(display, event):
            if len(happened) > 20_000:
                raise RuntimeError("it never ends")
            event[0] = waiting.pop(0)
            seen[0] = seen[0] and event[0] != self.NEW
            happened.append(event[0])

        def note(*_):
            seen[0] = True
            waiting.extend([self.NEW] * fast)

        def sync(*_):  # after this, everything that was on its way is here
            waiting.extend(way)
            way.clear()

        def typed(command, check):
            happened.append(command[-1])
            way.extend(early)

        def number(display, first, errors):
            first._obj.value, errors._obj.value = self.NEW, 150
            return able

        def watch(*_):
            if error:  # libX11 calls the program back with it, and nothing can be raised through that
                about = Error(code=error)
                back = ctypes.cast(screen.XSetErrorHandler.call_args.args[0], ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p))
                back(1, ctypes.addressof(about))
                raise SystemExit(codes[0])
            return 2

        def look(*_):
            if later:  # it can wake us up with nothing to tell: an empty list
                waiting.extend(later.pop(0))
                return [True] * 3
            return [bool(waiting)] * 3

        def clock():
            now[0] += each
            return now[0]

        codes = []

        def ended(code):
            codes.append(code)
            raise SystemExit(code)

        screen.XOpenDisplay.return_value, screen.XDamageCreate.side_effect = 1, watch
        screen.XPending.side_effect, screen.XNextEvent.side_effect = pending, tell
        screen.XDamageQueryExtension.side_effect, screen.XDamageSubtract.side_effect, screen.XSync.side_effect = number, note, sync
        with (unittest.mock.patch("ctypes.CDLL", return_value=screen), unittest.mock.patch("select.select", look), unittest.mock.patch("os._exit", ended),
              unittest.mock.patch("subprocess.run", typed), unittest.mock.patch("time.sleep"),
              unittest.mock.patch("time.monotonic", clock), unittest.mock.patch.object(sys, "argv", ["drawn.py", *words]),
              unittest.mock.patch.object(sys, "unraisablehook"), contextlib.redirect_stdout(io.StringIO())):
            try:
                runpy.run_path(str(ROOT / "scripts/try/drawn.py"))
            except SystemExit as stopped:
                return happened, stopped.code
        return happened, 0

    def test_each_letter_gets_its_pictures(self):
        new, other = self.NEW, self.OTHER
        self.assertEqual(self.wait("2", later=[[new, other, new, new]]), ([new, other, new], 0))
        self.assertEqual(self.wait("2", "ab", later=[[new, new], [other, new], [new]]), (["a", new, new, "b", other, new, new], 0))

    def test_pictures_from_before_the_letter_do_not_count(self):
        new = self.NEW
        self.assertEqual(self.wait("2", "a", early=[new, new], later=[[new], [new]]), (["a", new, new, new, new], 0))

    def test_a_window_that_closes_or_hangs_ends_the_wait(self):
        self.assertEqual(self.wait("4", later=[[self.NEW, self.CLOSED, self.NEW]]), ([self.NEW, self.CLOSED], 3))
        self.assertEqual(self.wait("2", "ab", later=[[self.NEW]]), (["a", self.NEW], "It has drawn nothing for 5 minutes."))
        happened, how = self.wait("1", later=[[self.OTHER] * 9999], each=1.0)  # it still tells of other things
        self.assertEqual((set(happened), how), ({self.OTHER}, "It has drawn nothing for 5 minutes."))
        self.assertLess(len(happened), 400)

    def test_a_wake_up_without_news_is_not_a_picture(self):
        self.assertEqual(self.wait("1", later=[[], [self.NEW]]), ([self.NEW], 0))

    def test_only_a_window_that_is_gone_counts_as_closed(self):
        for error, code in ((3, 3), (9, 3), (150, 3), (11, 1), (1, 1)):
            with self.subTest(error):
                self.assertEqual(self.wait("4", error=error), ([], code))
        self.assertEqual(self.wait("4", able=0), ([], "This screen can't tell what is drawn."))

    def test_pictures_that_never_stop_do_not_hold_it_up(self):
        happened, how = self.wait("2", "a", early=[self.OTHER, self.NEW], fast=True)
        self.assertEqual((set(happened), how), ({"a", self.OTHER, self.NEW}, 0))
        self.assertLess(len(happened), 9)


class Pens(unittest.TestCase):
    def strokes(self, rows):
        """What the pen does: near, touches or not, how hard and where, at every report."""
        names = ("EV_KEY", "EV_ABS", "BTN_TOOL_PEN", "BTN_TOUCH", "BTN_STYLUS", "ABS_X", "ABS_Y", "ABS_PRESSURE", "INPUT_PROP_DIRECT")
        now, reports, evdev = dict.fromkeys(names, 0), [], unittest.mock.MagicMock()
        for name in names:
            setattr(evdev.ecodes, name, name)
        evdev.UInput.return_value.write.side_effect = lambda kind, name, value: now.update({name: value})
        evdev.UInput.return_value.syn.side_effect = lambda: reports.append(tuple(now[name] for name in ("BTN_TOOL_PEN", "BTN_TOUCH", "ABS_PRESSURE", "ABS_X")))
        with (unittest.mock.patch.dict(sys.modules, {"evdev": evdev}), unittest.mock.patch("os.mkfifo", create=True), unittest.mock.patch("os.chmod"),
              unittest.mock.patch("time.sleep"), unittest.mock.patch("builtins.open", side_effect=[io.StringIO(rows), KeyboardInterrupt])):
            code = compile((ROOT / "scripts/try/pen.py").read_bytes(), "pen.py", "exec")
            self.assertRaises(KeyboardInterrupt, exec, code, {})
        return reports

    def test_a_point_without_pressure_never_touches(self):
        self.assertEqual(self.strokes("800 500\n"), [(1, 0, 0, 16000), (0, 0, 0, 16000)])
        self.assertEqual(self.strokes("1 1 1\n2 2\n"), [(1, 0, 0, 20), (1, 1, 8191, 20), (1, 0, 0, 20), (1, 0, 0, 40), (0, 0, 0, 40)])

    def test_an_empty_line_lifts_the_pen(self):
        self.assertEqual([touches for _, touches, _, _ in self.strokes("1 1 1\n\n2 2 1\n")], [0, 1, 0, 0, 1, 0])


class Machine:
    """Stands in for host.sh and the desks, and remembers what was asked of them."""

    def __init__(self, made, broken=(), refused=()):
        self.made, self.broken, self.refused, self.asked, self.pieces = made, broken, refused, [], {}

    def host(self, machine, what, job, desk, *processors):
        self.asked.append((what, desk))
        if what == "desk" and processors != (16,):
            raise AssertionError(f"{processors} processors")
        if (what, desk) in self.refused:
            raise subprocess.CalledProcessError(255, ["ssh", f"host.sh {what}"], stderr=b"Desk is open.")

    def talk(self, machine, job, desk, message):
        if "get" in message:
            data = self.pieces[desk][message["get"]]
            return {"code": 0, "sha256": hashlib.sha256(data).hexdigest(), "data": base64.b64encode(data).decode()}
        if "split" in message["run"]:
            packed = io.BytesIO()
            with tarfile.open(fileobj=packed, mode="w:gz") as tar:
                for name, body in self.made.get(desk, {}).items():
                    entry = tarfile.TarInfo(name)
                    if isinstance(body, str):
                        entry.type, entry.linkname = tarfile.SYMTYPE, body
                    else:
                        entry.size = len(body)
                    tar.addfile(entry, io.BytesIO(body) if entry.size else None)
            whole, middle = packed.getvalue(), len(packed.getvalue()) // 2
            self.pieces[desk] = {"/p/aa": whole[:middle], "/p/ab": whole[middle:]}
            return {"code": 0, "out": base64.b64encode(b"/p/aa\n/p/ab\n").decode()}
        self.asked.append((message["run"], desk))
        return {"code": int(any(word in message["run"] for word in self.broken)), "out": base64.b64encode(b"said").decode()}


class Repeats(unittest.TestCase):
    DESKS = [["start; bake", "start; wear"], ["start; sign"]]

    def repeat(self, machine, only=()):
        with (tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as said,
              unittest.mock.patch.multiple(desk, host=machine.host, talk=machine.talk, APART=0)):
            code = desk.repeat("root@machine", "job", "a", 16, self.DESKS, only, pathlib.Path(folder))
            files = {file.relative_to(folder).as_posix(): file.read_bytes() for file in pathlib.Path(folder).rglob("*") if file.is_file()}
        return code, files, said.getvalue()

    def test_every_job_has_a_desk_and_steps(self):
        for plan in PLANS:
            for name, program in plan["programs"].items():
                steps = "".join(file.read_text() for file in (ROOT / "tried" / plan["tool"]).glob(f"{name}*.sh"))
                words = set(re.findall(r"\w+", " ".join(run for runs in program["desks"] for run in runs)))
                for job in plan.get("jobs", ()):  # not every program does every step of a project
                    step = job["id"].replace("-", "_")
                    step = step if f"\n{step}()" in steps else step + "_"  # open, export and print are commands already
                    self.assertIn(f"\n{step}()", steps, name)
                    self.assertIn(step, words, name)

    def test_the_steps_go_along_to_the_desk(self):
        plan = next(plan for plan in PLANS if plan["tool"] == "substance-painter")
        self.assertLessEqual({"armorpaint.sh", "armorpaint-more.sh"}, set(desk.job_files(plan, "armorpaint")))

    def test_a_test_file_of_our_own_goes_along_too(self):
        file = ROOT / "tried/unity/robot.tar.xz"
        files = desk.job_files({"tool": "unity", "programs": {"a": {"files": []}}}, "a")
        self.assertEqual(files["robot.tar.xz"], file.read_bytes())

    def test_jobs_run_in_order_and_everything_comes_back(self):
        machine = Machine({1: {"wear.png": b"w" * 999}, 2: {"shots/sign.jpg": b"s"}})
        code, files, said = self.repeat(machine)
        self.assertEqual(code, 0)
        self.assertEqual((files["out/wear.png"], files["out/shots/sign.jpg"]), (b"w" * 999, b"s"))
        self.assertEqual([what for what, number in machine.asked if number == 1],
                         ["desk", ". /opt/a.sh; start; bake", ". /opt/a.sh; start; wear", "close"])
        self.assertIn(b"said", files["desk-1.log"])

    def test_a_failed_job_stops_its_own_desk_and_is_told(self):
        machine = Machine({1: {"bake.png": b"b"}}, broken=["bake"])
        code, files, said = self.repeat(machine)
        self.assertEqual(code, 1)
        self.assertNotIn((". /opt/a.sh; start; wear", 1), machine.asked)
        self.assertIn((". /opt/a.sh; start; sign", 2), machine.asked)
        self.assertEqual(files["out/bake.png"], b"b")  # to see how far it came
        self.assertIn(("close", 1), machine.asked)
        self.assertIn(("shot stopped-1", 1), machine.asked)
        self.assertIn("FAILED  start; bake", said)
        self.assertIn("Not done: start; bake, start; wear", said)

    def test_jobs_without_their_files_are_not_done(self):
        machine = Machine({1: {"wear.png": b"w"}})
        talk = machine.talk
        machine.talk = lambda *about: talk(*about) | ({"sha256": "0"} if "get" in about[3] and about[2] == 1 else {})
        code, _, said = self.repeat(machine)
        self.assertEqual(code, 1)
        self.assertIn("changed on the way", said)
        self.assertIn("Not done: start; bake, start; wear", said)
        self.assertIn(("close", 1), machine.asked)

    def test_a_desk_that_we_did_not_get_is_left_alone(self):
        machine = Machine({}, refused=[("desk", 2)])  # it can be somebody else's, whatever the reason was
        code, _, said = self.repeat(machine)
        self.assertEqual(code, 1)
        self.assertNotIn(("close", 2), machine.asked)
        self.assertIn("Not done: start; sign", said)

    def test_a_desk_that_does_not_close_is_told_and_hides_nothing(self):
        code, files, said = self.repeat(Machine({1: {"a.png": b"a"}}, refused=[("close", 1)]))
        self.assertEqual((code, files["out/a.png"]), (1, b"a"))
        self.assertIn("Desk 1 may still be open", said)
        self.assertNotIn("Not done", said)

    def test_the_desks_work_at_the_same_time(self):
        machine, together = Machine({}), threading.Barrier(2, timeout=10)
        host = machine.host
        machine.host = lambda *about: (host(*about), together.wait() if about[1] == "desk" else None)
        self.assertEqual(self.repeat(machine)[0], 0)  # one after the other, the first would wait for ever

    def test_an_archive_from_a_hostile_program_stays_in_the_folder(self):
        with tempfile.TemporaryDirectory() as outside:
            secret = pathlib.Path(outside) / "secret"
            secret.write_bytes(b"mine")
            made = {1: {"../../up.png": b"x"}, 2: {str(secret): b"x", "link": str(secret), "./b.png": b"b"}}
            code, files, said = self.repeat(Machine(made))
            self.assertEqual(secret.read_bytes(), b"mine")
        self.assertEqual(code, 1)
        self.assertIn("wants to leave the folder", said)
        self.assertNotIn("up.png", " ".join(files))
        self.assertFalse([name for name in files if name.endswith("link")])
        self.assertNotIn("Two desks made", said)  # that would mean it had looked at the file outside

    def test_an_archive_without_an_end_is_refused(self):
        with unittest.mock.patch.object(desk, "MOST", 1000):
            code, files, said = self.repeat(Machine({1: {"a": b"0" * 600, "b": b"0" * 600}}))
        self.assertEqual(code, 1)
        self.assertIn("too large", said)
        self.assertNotIn("out/b", files)
        with unittest.mock.patch.object(desk, "MANY", 100):
            code, files, said = self.repeat(Machine({1: {f"{number}": b"" for number in range(200)}}))
        self.assertEqual(code, 1)
        self.assertIn("too many", said)

    def test_names_that_never_end_are_refused(self):
        for count, long, kind in ((1, 25_000_000, tarfile.REGTYPE), (30, 1_000_000, tarfile.DIRTYPE), (30, 1_000_000, tarfile.REGTYPE)):
            with tempfile.TemporaryDirectory() as folder:
                packed = io.BytesIO()
                with tarfile.open(fileobj=packed, mode="w:gz", format=tarfile.PAX_FORMAT) as tar:
                    for number in range(count):
                        entry = tarfile.TarInfo(f"{number}")
                        entry.pax_headers, entry.type = {"comment": "x" * long}, kind
                        tar.addfile(entry)
                packed.seek(0)
                self.assertRaisesRegex(SystemExit, "makes no sense", desk.unpack, packed, 1, pathlib.Path(folder))

    def test_an_archive_cannot_get_around_the_limits(self):
        def less(tar):  # a folder that is smaller than nothing makes room for a file that is too large
            entry = tarfile.TarInfo("less")
            entry.type, entry.pax_headers = tarfile.DIRTYPE, {"size": "-1000000"}
            tar.addfile(entry)
            entry = tarfile.TarInfo("large")
            entry.size = 5000
            tar.addfile(entry, io.BytesIO(b"0" * 5000))

        def jump(tar):  # a file with holes: it says that it has one byte, and makes tarfile jump over many
            entry = tarfile.TarInfo("jump")
            entry.size = 90_000
            head = bytearray(entry.tobuf(tarfile.GNU_FORMAT))
            head[156:157], head[483:495] = tarfile.GNUTYPE_SPARSE, b"%011o\0" % 1
            head[148:156] = b"%06o\0 " % (sum(head[:148]) + 8 * ord(" ") + sum(head[156:]))
            tar.fileobj.write(head + b"0" * 100_000)

        for shared, fill in (({}, less), ({}, jump),
                             ({"comment": "every file gets a copy of this"}, lambda tar: tar.addfile(tarfile.TarInfo("a")))):
            with (self.subTest(shared or fill), tempfile.TemporaryDirectory() as folder, unittest.mock.patch.object(desk, "MOST", 1000),
                  unittest.mock.patch.object(desk, "NAMES", 50_000)):
                packed = io.BytesIO()
                with tarfile.open(fileobj=packed, mode="w:gz", format=tarfile.PAX_FORMAT, pax_headers=shared) as tar:
                    fill(tar)
                packed.seek(0)
                self.assertRaisesRegex(SystemExit, "makes no sense", desk.unpack, packed, 1, pathlib.Path(folder))
                self.assertLess(sum(file.stat().st_size for file in pathlib.Path(folder).iterdir()), 1000)

    def test_an_archive_is_read_once_from_start_to_end(self):
        plain = desk.Careful(io.BytesIO(gzip.compress(b"0123456789" * 1000)))
        plain.seek(5005)
        self.assertEqual((plain.read(3), plain.tell()), (b"567", 5008))
        self.assertRaisesRegex(SystemExit, "makes no sense", plain.seek, 5007)  # it would have to start again, and could do that for ever
        plain.seek(20_000)
        self.assertEqual((plain.read(1), plain.tell()), (b"", 10_000))

    def test_a_long_jump_in_an_archive_takes_little_memory_and_has_an_end(self):
        plain = desk.Careful(io.BytesIO(gzip.compress(bytes(3 << 20))))
        with (unittest.mock.patch.object(desk, "MOST", 2 << 20), unittest.mock.patch.object(desk, "NAMES", 1000),
              unittest.mock.patch.object(plain.plain, "read", wraps=plain.plain.read) as read):
            plain.seek((2 << 20) + 1000)
            self.assertLessEqual(max(call.args[0] for call in read.call_args_list), 1 << 20)
            self.assertRaisesRegex(SystemExit, "makes no sense", plain.read, 1)

    def test_an_archive_is_not_kept_in_memory(self):
        packed, kept, start = io.BytesIO(), [], tarfile.open
        with start(fileobj=packed, mode="w:gz") as tar:
            for number in range(50):
                entry = tarfile.TarInfo(f"{number}/" + "long" * 50)
                entry.size = 512 * (number % 3)
                tar.addfile(entry, io.BytesIO(b"0" * entry.size))
        packed.seek(0)
        with (tempfile.TemporaryDirectory() as folder,
              unittest.mock.patch.object(desk.tarfile, "open", lambda **how: (kept.append(start(**how)), kept[0])[1])):
            desk.unpack(packed, 1, pathlib.Path(folder))
            self.assertEqual(len([file for file in pathlib.Path(folder).rglob("*") if file.is_file()]), 50)
        self.assertLess(len(kept[0].members), 2)

    def test_a_list_of_pieces_that_never_ends_is_refused(self):
        with unittest.mock.patch.object(desk, "talk") as talk, tempfile.TemporaryDirectory() as folder:
            talk.side_effect = lambda *about: ({"code": 0, "data": "", "sha256": hashlib.sha256(b"").hexdigest()} if "get" in about[3]
                                               else {"code": 0, "out": base64.b64encode(b"a " * 10_000).decode()})
            self.assertRaisesRegex(SystemExit, "too large", desk.bring_back, "root@machine", "job", 1, pathlib.Path(folder))
            self.assertEqual(talk.call_count, 1)

    def test_nothing_is_left_of_a_file_that_cannot_be_kept(self):
        for made in ({".": b"x"}, {"a/b": b"x", "a": b"x"}):
            code, files, _ = self.repeat(Machine({1: made}))
            self.assertEqual((code, set(files) - {"desk-1.log", "desk-2.log", "out/a/b"}), (1, set()))

    @unittest.skipIf(os.name == "nt", "this runs on the desk, which is Linux")
    def test_a_warning_while_packing_is_not_a_file(self):
        with tempfile.TemporaryDirectory() as home:
            home = pathlib.Path(home)
            (home / "work/out").mkdir(parents=True)
            (home / "tar").write_text("#!/bin/sh\necho 'tar: ./x.sock: socket ignored' >&2; echo packed; exit $WORSE\n")
            (home / "tar").chmod(0o755)
            def pack(worse):
                return subprocess.run(["bash", "-c", desk.PACK], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                      env={**os.environ, "HOME": str(home), "PATH": f"{home}:{os.environ['PATH']}", "WORSE": worse})
            self.assertEqual((pack("0").stdout, pack("0").returncode), (f"{home}/pieces/aa\n", 0))
            self.assertEqual((pack("2").stdout, pack("2").returncode), ("tar: ./x.sock: socket ignored\n", 1))

    def test_an_answer_without_a_number_is_not_a_success(self):
        for code in (None, False, "", "0"):
            body = json.dumps({"code": code, "out": ""}).encode()
            with unittest.mock.patch.object(desk.subprocess, "run") as run:
                run.return_value.stdout = len(body).to_bytes(8, "big") + body
                self.assertRaisesRegex(SystemExit, "makes no sense", desk.talk, "root@machine", "job", 1, {"run": "true"})

    @unittest.skipIf(os.name == "nt", "this runs on the desk, which is Linux")
    def test_an_answer_to_an_earlier_command_is_not_taken_for_this_one(self):
        here, there = socket.socketpair()

        def line(command, input, **more):  # what host.sh talk does: send, and wait for one answer
            here.sendall(input)
            size = here.recv(8, socket.MSG_WAITALL)
            return unittest.mock.Mock(stdout=size + here.recv(int.from_bytes(size, "big"), socket.MSG_WAITALL))

        read, nobody, naps, sleep = os.read, [b""] * 3, [], time.sleep  # the line says "nothing more" while nobody is on the other end

        def rest(seconds):
            naps.append(seconds)
            sleep(seconds)

        with (here, there, unittest.mock.patch("pwd.getpwnam"), unittest.mock.patch.object(os, "open", return_value=there.fileno()),
              unittest.mock.patch.object(os, "read", lambda line, size: nobody.pop() if nobody else read(line, size)), unittest.mock.patch("time.sleep", rest),
              unittest.mock.patch.object(desk.subprocess, "run", line), contextlib.redirect_stdout(io.StringIO())):
            here.settimeout(10)
            ears = threading.Thread(target=runpy.run_path, args=(str(ROOT / "scripts/try/ears.py"),), daemon=True)
            ears.start()
            ask = lambda message: desk.talk("root@machine", "job", 1, message)  # noqa: E731
            self.assertEqual(ask({"get": "/not/there"})["code"], 1)
            self.assertEqual(len(naps), 3)  # and not as often as the processor can
            left = json.dumps({"get": "/not/there", "id": "0"}).encode()  # its sender is gone before the answer comes
            here.sendall(len(left).to_bytes(8, "big") + left)
            self.assertRaisesRegex(SystemExit, "an earlier command", ask, {"get": "/not/there"})
            here.recv(1 << 16)
            failed = ask({"put": str(ROOT), "data": ""})  # one file that can't be written once ended a desk, with everything that was done on it
            self.assertEqual((failed["code"], b"directory" in base64.b64decode(failed["out"])), (1, True))
            self.assertEqual(ask({"stop": True})["code"], 0)
            ears.join(10)
            self.assertFalse(ears.is_alive())

    def test_an_answer_that_makes_no_sense_stops_only_its_desk(self):
        for answer in ({"code": 1, "out": base64.b64encode(b"There is no such file.").decode()}, {}, []):
            machine = Machine({2: {"sign.png": b"s"}})
            talk = machine.talk
            machine.talk = lambda *about, talk=talk, answer=answer: answer if "get" in about[3] and about[2] == 1 else talk(*about)
            code, files, said = self.repeat(machine)
            self.assertEqual((code, files["out/sign.png"]), (1, b"s"))
            self.assertIn("Not done: start; bake, start; wear", said)
            self.assertIn(("close", 1), machine.asked)

    def test_the_command_line_reaches_the_right_desk(self):
        with (unittest.mock.patch.object(desk, "host") as host, unittest.mock.patch.object(desk, "repeat", return_value=1) as repeat,
              unittest.mock.patch.object(desk.vet, "send")):
            def call(*words):
                with unittest.mock.patch.object(sys, "argv", ["desk.py", "root@machine", "photoshop", "gimp", *words]):
                    return desk.main()
            call("open", "--desk", "2")
            call("close")
            self.assertEqual([c.args[1:] for c in host.call_args_list], [("desk", "desk-photoshop-gimp", 2, 8), ("close", "desk-photoshop-gimp", 1)])
            self.assertEqual(call("repeat", "cut-out"), 1)
            self.assertEqual((repeat.call_args.args[3], repeat.call_args.args[5]), (8, ["cut-out"]))

    def test_only_the_desks_with_the_named_jobs(self):
        machine = Machine({})
        self.assertEqual(self.repeat(machine, ["wear"])[0], 0)
        self.assertEqual({run for run, _ in machine.asked}, {"desk", "close", ". /opt/a.sh; start; bake", ". /opt/a.sh; start; wear"})
        with unittest.mock.patch.object(self, "DESKS", [["cut_out"], ["print_"]]):  # the names in the plan work too
            machine = Machine({})
            self.assertEqual(self.repeat(machine, ["print"])[0], 0)
            self.assertEqual({number for _, number in machine.asked}, {2})
            self.assertEqual(self.repeat(machine, ["cut-out"])[0], 0)
        for name in ("nose", "start", "opt"):
            with self.assertRaisesRegex(SystemExit, f"no {name} in the steps"):
                self.repeat(machine, ["wear", name])

    def test_two_desks_that_make_the_same_file_are_told(self):
        for other, told in ((b"same", False), (b"other", True)):
            said = self.repeat(Machine({1: {"a.png": b"same"}, 2: {"a.png": other}}))[2]
            self.assertEqual("Two desks made 'a.png'" in said, told)


def obj(things):
    """An OBJ file. Each thing is a list of pieces, and each piece is made of blocks: which ones, how large they are, and where the first one is."""
    lines, count = [], 0
    for thing, parts in things.items():
        lines.append(f"o {thing}")
        for blocks, size, way in parts:
            points, faces = {}, []
            for block in sorted(blocks):
                for side in range(3):
                    one, two = [other for other in range(3) if other != side]
                    for step in (-1, 1):
                        if tuple(at + step * (part == side) for part, at in enumerate(block)) in blocks:
                            continue  # two blocks touch here, so nothing is seen
                        corners = [list(block) for _ in range(4)]
                        for corner, (a, b) in zip(corners, ((0, 0), (1, 0), (1, 1), (0, 1))):
                            corner[side] += step > 0
                            corner[one] += a
                            corner[two] += b
                        faces.append([points.setdefault(tuple(corner), len(points) + 1) + count for corner in corners])
            for point in points:
                x, y, z = (at * wide + far for at, wide, far in zip(point, size, way))
                lines.append(f"v {x:.6f} {z:.6f} {-y:.6f}")
            lines += ["f " + " ".join(f"{one}//1" for one in face) for face in faces]
            count += len(points)
    return "\n".join(lines) + "\n"


def blocks(wide, deep, high):
    return set(itertools.product(range(wide), range(deep), range(high)))


class Solid(unittest.TestCase):
    """What the Maya test measures with nothing but Python."""

    HOLES = {(x, 0, z) for x in (1, 3, 5, 7, 9) for z in (1, 3)}
    MOUTH = {(x, 0, 1) for x in range(2, 9)}
    RING = blocks(3, 1, 3) - {(1, 0, 1)}
    GRIP = {(1, 0, 0)}

    def robot(self, holes=HOLES, mouth=MOUTH, left=GRIP, right=GRIP, together=False, measure=lambda path: (solid.robot(path), solid.whole(path)[1])):
        """A small robot of blocks. What is given is cut out of it."""
        parts = {"body": (blocks(11, 1, 12) - holes, (0.06, 0.46, 0.06), (-2.33, 2, 0.66)), "head": (blocks(11, 2, 7) - mouth, (0.054, 0.1, 0.06), (-2.297, 2.1, 1.5)),
                 "hand.L": (self.RING - left, (0.06, 0.05, 0.06), (-1.62, 2.2, 0.5)), "hand.R": (self.RING - right, (0.06, 0.05, 0.06), (-2.56, 2.2, 0.5))}
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "robot.obj")
            path.write_text(obj({"can": [(blocks(9, 9, 9), (1, 1, 1), (0, 0, 0))]} | ({"robot": list(parts.values())} if together else {name: [part] for name, part in parts.items()})))
            return measure(path)

    def test_a_whole_robot_in_parts_or_as_one_thing(self):
        for together in (False, True):
            (holes, mouth, claws), whole = self.robot(together=together)
            self.assertEqual((holes, round(mouth, 3), claws, whole), (10, 0.1, 2, True))

    def test_a_robot_without_its_holes_its_mouth_or_the_gap_in_a_claw_is_noticed(self):
        nothing = set()
        for cut, found in (({"holes": nothing}, (0, 0.1, 2)), ({"holes": self.HOLES - {(5, 0, 3)}}, (9, 0.1, 2)), ({"mouth": nothing}, (10, 0, 2)), ({"left": nothing}, (10, 0.1, 1)),
                           ({"holes": nothing, "mouth": nothing, "left": nothing, "right": nothing}, (0, 0, 0))):
            with self.subTest(found):
                (holes, mouth, claws), whole = self.robot(**cut)
                self.assertEqual(((holes, round(mouth, 3), claws), whole), (found, False))

    def test_the_measuring_stops_at_a_robot_that_is_not_whole(self):
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.robot(measure=check.robot)
        self.assertIn("10 holes go through its body", said.getvalue())
        for cut in ("holes", "mouth", "left", "right"):
            with self.subTest(cut), contextlib.redirect_stdout(io.StringIO()), self.assertRaisesRegex(SystemExit, "isn't whole"):
                self.robot(**{cut: set()}, measure=check.robot)

    def test_a_can_that_was_only_pushed_did_not_fall(self):
        # How the points of five cans move: x, height, y. The last two stand on the first two
        moves = {(0, 0): lambda x, z, y: (x, z, y), (1, 0): lambda x, z, y: (x, z, y - 0.3), (2, 0): lambda x, z, y: (x, y + 0.2, z),  # one stays, one is pushed, one tips over
                 (0, 0.242): lambda x, z, y: (x, z - 0.242, y - 3), (1, 0.242): lambda x, z, y: (x, y + 0.2, z - 3)}  # one falls and stands again, one falls on its side
        start = [obj({"can": [(blocks(1, 1, 1), (0.2, 0.2, 0.24), (x, 0, z))]}).splitlines() for x, z in moves]
        end = [["v {:.6f} {:.6f} {:.6f}".format(*move(*map(float, line.split()[1:]))) if line.startswith("v ") else line for line in can] for can, move in zip(start, moves.values())]
        with tempfile.TemporaryDirectory() as folder:
            before, after = pathlib.Path(folder, "before.obj"), pathlib.Path(folder, "after.obj")
            for path, cans in ((before, start), (after, end)):
                lines = [line for can in cans for line in can if line.startswith("v ")] + ["o ball", "f 1 2 3"]
                for number, can in enumerate(cans):
                    faces = (line.replace("//1", "").split()[1:] for line in can if line.startswith("f "))
                    lines += [f"o can.{number:03}", *("f " + " ".join(str(int(one) + 8 * number) for one in face) for face in faces)]
                path.write_text("\n".join(lines))
            self.assertEqual(solid.cans(before, before), (0, 5, 0))
            self.assertEqual(solid.cans(before, after), (3, 2, 1))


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

    def test_the_page_says_who_is_close_to_us_next_to_the_score(self):
        top = self.render().split("<table>")[0]
        self.assertIn("<p>We know the makers of &lt;B&gt;.</p>", top)
        for ties in ("", None):
            plan = {key: value for key, value in PLAN.items() if key != "ties"} | ({"ties": ties} if ties is not None else {})
            self.assertTrue(list(page.problems(plan, RESULTS)))

    def test_each_job_names_the_maker_whose_page_it_links_to(self):
        text = self.render()
        self.assertIn('<a href="https://example.org/1">Somebody else on this job</a>', text)
        self.assertIn('<a href="https://example.org/2">M&amp;M on this job</a>', text)
        self.assertNotIn("Adobe", text)
        plan = {key: value for key, value in PLAN.items() if key != "maker"}
        self.assertEqual(list(page.problems(plan, RESULTS)), ["two: the plan doesn't say whose page the link goes to"])

    def test_only_pictures_that_exist_are_shown(self):
        text = self.render("one-result-a.webp", "one-near-a.webp", "one-near-before.webp")
        self.assertEqual(re.findall('<a class="shot" href="([^"]+)"', text), ["one-result-a.webp", "one-near-before.webp"][::-1])
        self.assertIn('data-result="Result|a" data-near="Enlarged|before a"', text)
        self.assertEqual(text.count("No picture"), 3)

    def test_the_pictures_of_the_only_program_stand_side_by_side(self):
        results = {**copy.deepcopy(RESULTS), "programs": {"a": copy.deepcopy(RESULTS["programs"]["a"])}, "before": {}}
        with tempfile.TemporaryDirectory() as folder:
            for name in ("one-result-a.webp", "one-near-a.webp"):
                (pathlib.Path(folder) / name).touch()
            text = page.render(PLAN, results, pathlib.Path(folder))
        first = text.split('<section class="job" id="one"')[1].split("</section>")[0]
        self.assertIn('<ol class="solo">', first)
        self.assertEqual(re.findall('<h3>([^<]+)</h3><a class="shot" href="([^"]+)"', first), [("Result", "one-result-a.webp"), ("Enlarged", "one-near-a.webp")])
        self.assertEqual(first.count('class="verdict"'), 1)
        self.assertIn(" in A&amp;A</h1>", text)
        self.assertNotIn("open programs</h1>", text)
        self.assertEqual(self.render().count('class="solo"'), 0)
        self.assertIn(" in open programs</h1>", self.render())

    def test_a_film_has_a_still_picture_for_people_who_asked_for_less_motion(self):
        text = self.render("one-result-a.webp", "one-result-a-still.webp", "one-result-b.webp")
        self.assertIn('<source media="(prefers-reduced-motion: reduce)" srcset="one-result-a-still.webp"><img src="one-result-a.webp"', text)
        self.assertEqual(re.findall(' data-still="([^"]+)"', text), ["one-result-a-still.webp"])
        self.assertEqual(text.count("<picture>"), 1)

    def test_the_plan_can_say_what_was_borrowed(self):
        made = {"a": {"by": "Ann", "page": "https://example.org/a"}}
        text = page.render({**PLAN, "material": made, "borrowed": "Plants"}, RESULTS, pathlib.Path("none"))
        self.assertIn('<p>Plants: <a href="https://example.org/a">Ann</a>.</p>', text)

    def test_the_headers_of_the_site_allow_the_page(self):
        text = self.render("one-result-a.webp", "one-result-a-still.webp")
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
