"""The list sent to the machine is clean, and a report can't look better than what was checked."""

import concurrent.futures
import contextlib
import io
import json
import os
import pathlib
import re
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import unittest.mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from scripts.vet import vet

VET = pathlib.Path(vet.__file__).parent
CLEAN = {"alchemi.json": [], "gitleaks.json": [], "osv.json": {"results": []}, "semgrep.json": {"results": []},
         "signals.json": {"code_lines": 5000}}
FINE = "signals 0\nsettings 0\ngitleaks 0\nosv 0\nsemgrep 0\nalchemi 0\n"
URL = "https://github.com/a/b"


class Jobs(unittest.TestCase):
    def test_a_listed_and_an_unlisted_project(self):
        self.assertEqual(vet.job_list(["a", "new=https://codeberg.org/x/y"], {"a": {"url": URL}}),
                         f"a\t{URL}\nnew\thttps://codeberg.org/x/y\n")

    def test_what_cannot_be_checked_stops_the_job(self):
        for bad in ("unknown", "a=file:///etc/passwd", "a=https://example.org/a/b", "a=https://github.com/a/b\nx",
                    "A B=https://github.com/a/b", "a=https://github.com/a/b;id"):
            with self.assertRaises(SystemExit, msg=bad):
                vet.job_list([bad], {})

    def test_only_a_new_project_or_address_is_checked_again(self):
        before = {"a": ["A", "a/a"], "b": ["B", "b/b", "mac"], "moved": ["M", "m/old", "web"]}
        now = {"a": ["A", "a/a", "web"], "b": ["B", "b/b", "mac ios"], "moved": ["M", "m/new", "web"], "new": ["N", "n/n", "vr"]}
        self.assertEqual(vet.changed(before, now), ["moved", "new"])

    def test_every_listed_project_can_be_checked(self):
        facts = json.loads((VET.parent.parent / "data/facts.json").read_text(encoding="utf-8"))
        self.assertEqual([key for key, fact in facts.items() if not vet.ADDRESS.fullmatch(fact["url"])], [])

    def test_the_vm_downloads_from_the_same_hosts(self):
        self.assertIn(vet.ADDRESS.pattern, (VET / "guest.sh").read_text())
        for host in ("gitlab.gnome.org", "gitea.wildfiregames.com"):
            self.assertEqual(vet.job_list([f"x=https://{host}/a/b"], {}), f"x\thttps://{host}/a/b\n")
        for close in ("https://gitlab.gnome.org.example.org/a/b", "https://gitlabxgnome.org/a/b"):
            with self.assertRaises(SystemExit, msg=close):
                vet.job_list([f"x={close}"], {})


GB = 1 << 30
SYSTEMD_RUN = """#!/bin/bash
# Stands in for systemd-run: a VM is a file in units, and runs until somebody takes the file away.
for word in "$@"; do case $word in --unit=*) unit=${word#--unit=} ;; MemoryMax=*G) most=${word//[^0-9]/} ;; CPUQuota=*) quota=${word//[^0-9]/}; esac; done
echo "$*" >> "$TOP/started"; mkdir -p "$TOP/cgroup/$unit.service"
echo $((most << 30)) > "$TOP/cgroup/$unit.service/memory.max"; echo "anon $((100 << 20))" > "$TOP/cgroup/$unit.service/memory.stat"
echo "$((quota * 1000)) 100000" > "$TOP/cgroup/$unit.service/cpu.max"
touch "$TOP/units/$unit"; job=${unit#openclone-vet-}; mkdir -p "$TOP/state/${job%-desk-*}"
echo "desk is ready" > "$TOP/state/${job%-desk-*}/console-desk-${job##*-}.log"
while [ -e "$TOP/units/$unit" ]; do sleep 0.1; done; rm -r "$TOP/cgroup/$unit.service"
"""
SYSTEMCTL = """#!/bin/bash
case $* in "-q is-active "*) [ -e "$TOP/units/$3" ] ;; "stop "*) rm "$TOP/units/$2" 2>/dev/null || exit 5 ;; esac
"""


@unittest.skipUnless(shutil.which("tar") and shutil.which("mktemp") and os.name == "posix", "this is for the machine's side")
class Sending(unittest.TestCase):
    def test_two_people_can_send_the_same_files_at_once(self):
        with tempfile.TemporaryDirectory() as folder:
            there, files = f"{folder}/there", {f"{n}.sh": bytes([65 + n]) * 200_000 for n in range(8)}
            with (unittest.mock.patch.object(vet, "ssh", lambda _, command, **more: subprocess.run(["sh", "-c", command], check=True, **more)),
                  concurrent.futures.ThreadPoolExecutor(6) as pool):
                for done in [pool.submit(vet.send, "machine", there, files) for _ in range(60)]:
                    done.result()
            self.assertEqual({file.name: file.read_bytes() for file in pathlib.Path(there).iterdir()}, files)

    def test_a_broken_line_leaves_nothing_behind(self):
        with tempfile.TemporaryDirectory() as folder:
            def half(_, command, input):
                subprocess.run(["sh", "-c", command], input=input[:700], check=True, stderr=subprocess.DEVNULL)
            with unittest.mock.patch.object(vet, "ssh", half), self.assertRaises(subprocess.CalledProcessError):
                vet.send("machine", f"{folder}/there", {"host.sh": b"x" * 5000})
            self.assertEqual(list(pathlib.Path(f"{folder}/there").iterdir()), [])

    def test_a_shell_that_is_ended_leaves_nothing_behind(self):
        with tempfile.TemporaryDirectory() as folder:
            there = pathlib.Path(folder) / "there"
            def ended(_, command, input):
                with subprocess.Popen(["sh", "-c", command], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True,
                                      preexec_fn=lambda: signal.signal(signal.SIGHUP, signal.SIG_DFL)) as shell:  # after nohup it is ignored
                    for _ in range(100):
                        if list(there.glob(".new-*")):
                            break
                        time.sleep(0.05)
                    time.sleep(0.2)
                    os.killpg(shell.pid, signal.SIGHUP)
                    self.assertNotEqual(shell.wait(10), 0)
            with unittest.mock.patch.object(vet, "ssh", ended):
                vet.send("machine", str(there), {"host.sh": b"x"})
            self.assertEqual(list(there.iterdir()), [])


@unittest.skipUnless(shutil.which("flock") and shutil.which("setsid"), "host.sh only runs on Linux")
class Host(unittest.TestCase):
    """The queue on the machine. What is on it besides our VMs must never notice them."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = pathlib.Path(folder.name)
        for name in ("home/jobs/x", "state", "units", "cgroup", "bin"):
            (self.top / name).mkdir(parents=True)
        for name, text in (("systemd-run", SYSTEMD_RUN), ("systemctl", SYSTEMCTL), ("nproc", "#!/bin/bash\necho 32\n")):
            (self.top / "bin" / name).write_text(text)
            (self.top / "bin" / name).chmod(0o755)
        script = (VET / "host.sh").read_text()
        for was, now in (("HOME_DIR=/opt/openclone-vet", f"HOME_DIR={self.top}/home"), ("STATE=/var/lib/private/openclone-vet", f"STATE={self.top}/state"),
                         ("/proc/meminfo", f"{self.top}/meminfo"), ("/sys/fs/cgroup/system.slice", f"{self.top}/cgroup")):
            self.assertIn(was, script)
            script = script.replace(was, now)
        (self.top / "home/host.sh").write_text(script)
        self.free(1000 * GB)
        self.addCleanup(lambda: [self.code("close", "x", str(number)) for number in range(1, 5)])

    def free(self, size):
        (self.top / "meminfo").write_text(f"MemTotal: 1 kB\nMemAvailable: {size // 1024} kB\n")

    def host(self, *words, **more):
        running = subprocess.Popen(["bash", str(self.top / "home/host.sh"), *words], stdout=more.pop("stdout", subprocess.DEVNULL), stderr=subprocess.DEVNULL,
                                   env={**os.environ, "TOP": str(self.top), "PATH": f"{self.top}/bin:{os.environ['PATH']}"}, **more)
        watch = threading.Timer(40, running.kill)  # so that a mistake fails a test and doesn't hang it
        watch.daemon = True
        watch.start()
        self.addCleanup(watch.cancel)
        return running

    def code(self, *words):
        running = self.host(*words)
        try:
            return running.wait(30)
        except subprocess.TimeoutExpired:
            self.fail(f"host.sh {' '.join(words)} never ends")
        finally:
            running.kill()
            running.wait()

    def running(self):
        return sorted(int(file.name.rpartition("-")[2]) for file in (self.top / "units").iterdir())

    def soon(self, desks):
        for _ in range(100):
            if self.running() == desks:
                return
            time.sleep(0.1)
        self.assertEqual(self.running(), desks)

    def test_a_desk_waits_for_room_and_starts_when_there_is_some(self):
        self.free(40 * GB + 16 * GB + GB)
        self.assertEqual(self.code("desk", "x", "1"), 0)
        with self.host("desk", "x", "2") as second:
            time.sleep(3)
            self.assertEqual((self.running(), second.poll()), ([1], None))
            self.assertEqual(self.code("close", "x", "1"), 0)
            self.assertEqual(second.wait(20), 0)
        self.assertEqual(self.running(), [2])
        started = (self.top / "started").read_text()
        self.assertEqual(started.count("OOMScoreAdjust=1000"), 2)
        self.assertEqual(started.count("MemoryMax=16G"), 2)

    def test_a_program_from_before_a_new_base_disk_is_refused(self):
        base, disk = self.top / "home/base.qcow2", self.top / "state/x/root-fetch.qcow2"
        disk.parent.mkdir(exist_ok=True)
        for made, fits in ((None, False), (1000, False), (3000, True)):
            with self.subTest(made=made):
                for file, when in ((base, 2000), (disk, made)):
                    if when:
                        file.touch()
                        os.utime(file, (when, when))
                self.assertEqual((self.code("desk", "x", "1"), self.running()), (0, [1]) if fits else (1, []))

    def test_no_processor_is_promised_twice(self):
        for number in "1234":  # 8 each, of 32
            self.assertEqual(self.code("desk", "x", number), 0)
        with self.host("desk", "x", "5") as fifth:
            time.sleep(3)
            self.assertEqual((self.running(), fifth.poll()), ([1, 2, 3, 4], None))
            self.assertEqual(self.code("close", "x", "2"), 0)
            self.soon([1, 3, 4, 5])
            self.assertEqual(self.code("close", "x", "5"), 0)
            fifth.wait(20)

    def test_a_desk_gets_the_processors_that_its_program_needs(self):
        self.assertEqual(self.code("desk", "x", "1", "16"), 0)
        self.assertEqual(self.code("desk", "x", "2"), 0)
        self.assertEqual(re.findall(r"CPUQuota=(\d+)%.* _inside x desk desk-\d (\d+)", (self.top / "started").read_text()), [("1600", "16"), ("800", "8")])
        with self.host("desk", "x", "3", "16"):
            time.sleep(3)
            self.assertEqual(self.running(), [1, 2])
            self.assertEqual(self.code("desk", "x", "4"), 0)  # there is still room for a small one, and the large one doesn't hold it up
            self.assertEqual(self.running(), [1, 2, 4])
            self.assertEqual(self.code("close", "x", "3"), 0)

    def test_what_a_running_vm_may_still_take_is_not_rounded_down(self):
        self.assertEqual(self.code("desk", "x", "1"), 0)  # it has taken 0.1 GB of its 16
        self.free(int(71.5 * GB))  # so 15.6 are left beside the 40
        with self.host("desk", "x", "2"):
            time.sleep(3)
            self.assertEqual(self.running(), [1])
            self.assertEqual(self.code("close", "x", "2"), 0)

    def test_any_waiting_desk_can_be_closed(self):
        self.free(41 * GB)
        with self.host("desk", "x", "1") as first, self.host("desk", "x", "2") as second:
            time.sleep(1)
            for number, waiting in (("2", second), ("1", first)):
                began = time.monotonic()
                self.assertEqual(self.code("close", "x", number), 0)
                self.assertLess(time.monotonic() - began, 10)
                self.assertEqual(waiting.wait(10), 1)
        self.free(1000 * GB)
        time.sleep(3)
        self.assertFalse((self.top / "started").exists())

    def test_an_open_desk_is_not_opened_again_or_deleted(self):
        self.assertEqual(self.code("desk", "x", "1"), 0)
        self.assertEqual(self.code("desk", "x", "1"), 1)
        self.assertEqual(self.code("clean", "x"), 1)
        self.assertEqual(self.running(), [1])
        self.assertEqual(self.code("close", "x", "1"), 0)
        self.assertEqual(self.code("clean", "x"), 0)
        self.assertFalse((self.top / "home/jobs/x").exists())

    def test_a_desk_ends_when_nobody_waits_for_it_any_more(self):
        self.free(41 * GB)
        with self.host("desk", "x", "1", stdout=subprocess.PIPE) as asked:
            time.sleep(1.5)
            asked.stdout.close()  # the connection is gone
            self.assertEqual(asked.wait(10), 1)
        self.free(1000 * GB)
        time.sleep(3)
        self.assertEqual(self.running(), [])

    def test_a_message_that_was_cut_off_is_not_passed_on(self):
        # The desk would wait for the rest, and take the next message for it.
        (self.top / "state/x").mkdir()
        (self.top / "home/desks").mkdir()
        size, arrived = (5).to_bytes(8, "big"), []

        def answer():
            while True:
                try:
                    line, _ = desk.accept()
                except OSError:
                    return
                with line:
                    line.sendall(size + b"there")
                    arrived.append(line.recv(100))

        with socket.socket(socket.AF_UNIX) as desk:
            desk.bind(str(self.top / "state/x/desk-1.sock"))
            desk.listen()
            desk.settimeout(20)
            desk_works = threading.Thread(target=answer, daemon=True)
            desk_works.start()
            for message, code in ((b"", 1), (size[:4], 1), (size + b"hal", 1), (size + b"hello", 0)):
                with self.subTest(message), tempfile.TemporaryFile() as sent, tempfile.TemporaryFile() as said:
                    sent.write(message)
                    sent.seek(0)
                    self.assertEqual(self.host("talk", "x", "1", stdin=sent, stdout=said).wait(30), code)
                    said.seek(0)
                    self.assertEqual(said.read(), b"" if code else size + b"there")
            desk.shutdown(socket.SHUT_RDWR)  # ends the wait for the next one
            desk_works.join(10)
        self.assertEqual(arrived, [size + b"hello"])

    def test_bad_names_and_numbers_do_nothing(self):
        for words in (("clean", ""), ("clean", "../x"), ("desk", "x", "0"), ("desk", "x", "1;id"), ("close", "x", "100"), ("desk", "x", "1", "0"), ("desk", "x", "1", "8;id"), ()):
            self.assertEqual(self.code(*words), 2, words)
        self.assertTrue((self.top / "home/jobs/x").exists())


class Reports(unittest.TestCase):
    def digest(self, status=FINE, **files):
        with tempfile.TemporaryDirectory() as folder:
            folder = pathlib.Path(folder)
            (folder / "status").write_text(status)
            for name, body in {**CLEAN, **{k.replace("_", "."): v for k, v in files.items()}}.items():
                (folder / name).write_text(json.dumps(body))
            return vet.digest(folder)

    def test_a_clean_project_gives_no_reason_to_look(self):
        found = self.digest()
        self.assertEqual((found["failed"], vet.reasons(found, URL)), ([], []))

    def test_a_tool_that_failed_or_never_ran_is_named(self):
        self.assertEqual(self.digest(FINE.replace("alchemi 0", "alchemi 2"))["failed"], ["alchemi"])
        self.assertEqual(self.digest(FINE.replace("semgrep 0\n", ""))["failed"], ["semgrep"])
        self.assertEqual(self.digest(FINE.replace("settings 0", "settings 1"))["failed"], ["settings"])

    def test_holes_are_counted_once_and_by_how_bad_they_are(self):
        package = {"package": {"ecosystem": "npm", "name": "x"},
                   "groups": [{"ids": ["GHSA-1"], "max_severity": "9.8"}, {"ids": ["GHSA-2"], "max_severity": ""}]}
        found = self.digest(osv_json={"results": [{"packages": [package]}, {"packages": [package]}]})
        self.assertEqual((found["vulnerable"], found["critical"]), (2, 1))

    def test_no_list_of_dependencies_is_said_and_not_passed_as_clean(self):
        self.assertTrue(self.digest(FINE.replace("osv 0", "osv 128"))["no_lockfile"])

    def test_reasons_to_look(self):
        hit = lambda what: [{"file": "f", "what": what}]
        for signal, body in {"install_steps": hit("postinstall: curl x | sh  [downloads]"),
                             "disguises": hit("runs code it unpacks first"),
                             "readme_downloads": hit("https://github.com/other/b/releases/download/1/x.zip")}.items():
            found = self.digest(signals_json={"code_lines": 5000, signal: body})
            self.assertEqual(len(vet.reasons(found, URL)), 1, signal)
        self.assertEqual(len(vet.reasons(self.digest(signals_json={"code_lines": 10}), URL)), 1)

    def test_what_is_expected_where_it_is_found_gives_no_reason(self):
        hit = [{"file": "f", "what": "characters that change the order you read the code in [in tests or translations]"}]
        self.assertEqual(vet.reasons(self.digest(signals_json={"code_lines": 5000, "disguises": hit}), URL), [])

    def test_a_project_may_link_to_its_own_downloads(self):
        links = [{"file": "README.md", "what": f"{URL}/{path}"} for path in ("archive/main.zip", "releases/download/1/x.dmg")]
        self.assertEqual(vet.reasons(self.digest(signals_json={"code_lines": 5000, "readme_downloads": links}), URL), [])


def listed(repo="a/b", changed="2027-01-01", release="v1.2"):
    return {"repo": repo, "url": f"https://github.com/{repo}", "last_commit": changed, "release": release and {"tag": release, "date": changed}}


def checked(on="2026-12-24", repo="a/b", release="v1.2"):
    return {"on": on, "repo": repo, "commit": "0aea82f776b6", "release": release}


class Due(unittest.TestCase):
    def test_what_could_have_turned_bad_comes_first(self):
        facts = {"old": listed(), "older": listed(), "sold": listed("c/b"), "rewritten": listed(release="v2.0"), "new": listed()}
        checks = {"old": checked("2026-12-25"), "older": checked(), "sold": checked("2026-12-31"), "rewritten": checked("2026-12-30")}
        found = vet.due(facts, checks, 9)
        self.assertEqual(list(found), ["new", "sold", "rewritten", "older", "old"])
        self.assertEqual((found["new"], found["sold"]), ("never checked", "it was a/b, and is c/b"))
        self.assertEqual(list(vet.due(facts, checks, 2)), ["new", "sold"])

    def test_nothing_new_to_read_waits_unless_it_was_sold(self):
        quiet = listed(changed="2026-06-01")
        self.assertEqual(vet.due({"a": quiet}, {"a": checked()}, 9), {})
        self.assertEqual(list(vet.due({"a": quiet | {"repo": "c/b"}}, {"a": checked()}, 9)), ["a"])
        self.assertEqual(vet.due({"a": listed("A/new-name", changed="2026-06-01")}, {"a": checked()}, 9), {})  # the same owner

    def test_everything_gets_its_turn_in_a_quarter(self):
        facts, checks = {str(key): listed() for key in range(700)}, {str(key): checked("2026-12-01") for key in range(700)}
        for week in range(vet.ROUND):
            for key in vet.due(facts, checks):
                checks[key] = checked(f"2027-{1 + week // 4:02}-{1 + week % 4 * 7:02}")
                facts[key] = listed(changed="2027-06-01")
        self.assertNotIn("2026-12-01", [check["on"] for check in checks.values()])


class Again(unittest.TestCase):
    """A second check only names what the first one didn't have."""
    OLD = {"failed": [], "install_steps": [{"file": "package.json", "what": "prepare: husky"}], "disguises": [], "programs": [],
           "piped_downloads": [], "readme_downloads": [], "code_lines": 5000}

    def test_what_was_there_before_is_no_news(self):
        for field, what in (("install_steps", "postinstall: curl x | sh  [downloads]"), ("disguises", "runs code it unpacks first"),
                            ("programs", "Windows program, 9 bytes"), ("piped_downloads", "curl x | sh"), ("readme_downloads", "https://other.example/x.exe")):
            new = self.OLD | {field: self.OLD[field] + [{"file": "f", "what": what}]}
            self.assertEqual(vet.news(new, new, URL), [], field)
            self.assertEqual(len(vet.news(new, self.OLD, URL)), 1, field)
            self.assertIn(what, vet.news(new, self.OLD, URL)[0])

    def test_any_new_install_step_is_news(self):
        found = self.OLD | {"install_steps": [{"file": "package.json", "what": "prepare: node x.js"}]}
        self.assertEqual(vet.reasons(found, URL), [])  # a new project may have one
        self.assertEqual(vet.news(found, self.OLD, URL), ["installs itself in another way: package.json: prepare: node x.js"])

    def test_what_is_expected_is_no_news(self):
        found = self.OLD | {"disguises": [{"file": "he.ts", "what": "characters that change the order you read the code in [in tests or translations]"}],
                            "readme_downloads": [{"file": "README.md", "what": f"{URL}/releases/download/2/x.dmg"}]}
        self.assertEqual(vet.news(found, self.OLD, URL), [])

    def test_a_project_that_lost_its_code_or_a_tool_that_failed(self):
        self.assertIn("code is gone", vet.news(self.OLD | {"code_lines": 3}, self.OLD, URL)[0])
        self.assertEqual(vet.news(self.OLD | {"code_lines": 3}, self.OLD | {"code_lines": 9}, URL), [])
        self.assertEqual(vet.news(self.OLD | {"failed": ["alchemi"]}, self.OLD, URL), ["alchemi didn't finish"])


class Settled(unittest.TestCase):
    """What the public file says, and who has to look first."""
    HIDDEN = {"code_lines": 5000, "disguises": [{"file": "x.js", "what": "runs code it unpacks first"}]}

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = pathlib.Path(folder.name)
        (self.top / "data").mkdir()
        self.signals, self.stopped = {"fine": {"code_lines": 5000}, "odd": self.HIDDEN}, set()
        self.list({"fine": listed("a/fine"), "odd": listed("a/odd", release=None)})
        for name, value in {"ROOT": self.top, "OUT": self.top / ".vet", "CHECKS": self.top / "data/checks.json", "KNOWN": self.top / "main/.vet/known.json",
                            "send": lambda *_: None, "ssh": self.ssh, "bring_back": self.bring_back}.items():
            patch = unittest.mock.patch.object(vet, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def list(self, facts):
        (self.top / "data/facts.json").write_text(json.dumps(facts))

    def ssh(self, machine, command, **_):
        job = command.split()[-1]
        if "fetch" in command and self.stopped & {line.split("\t")[0] for line in (vet.OUT / job / "list.tsv").read_text().splitlines()}:
            raise subprocess.CalledProcessError(1, ["ssh", machine, command])

    def bring_back(self, _, job):
        folder = vet.OUT / job
        ids = [line.split("\t")[0] for line in (folder / "list.tsv").read_text().splitlines()]
        (folder / "fetch.tsv").write_text("".join(f"{key}\tok\t{'5' * 40}\t3\n" for key in ids))
        for key in ids:
            (folder / key).mkdir()
            (folder / key / "status").write_text(FINE)
            for name, body in (CLEAN | {"signals.json": self.signals[key]}).items():
                (folder / key / name).write_text(json.dumps(body))
        return folder

    def vet(self, *words):
        said = io.StringIO()
        with unittest.mock.patch.object(sys, "argv", ["vet.py", *words]), contextlib.redirect_stdout(said):
            vet.main()
        return said.getvalue()

    def checks(self):
        return json.loads(vet.CHECKS.read_text()) if vet.CHECKS.exists() else {}

    def test_what_needs_a_look_is_only_settled_after_it(self):
        said = self.vet("root@machine", "--due", "9")
        self.assertEqual(list(self.checks()), ["fine"])
        self.assertEqual(self.checks()["fine"] | {"on": ""}, {"on": "", "repo": "a/fine", "commit": "5" * 12, "release": "v1.2"})
        job = re.search(r"--accept (\S+) odd\n", said)[1]
        self.vet("--accept", job, "odd")
        self.assertEqual(list(self.checks()), ["fine", "odd"])
        self.assertNotIn("unpacks", vet.CHECKS.read_text())  # what was found stays out of the public file
        self.assertIn("unpacks", vet.KNOWN.read_text())

    def test_the_next_check_only_says_what_is_new(self):
        job = re.search(r"--accept (\S+) odd\n", self.vet("root@machine", "odd"))[1]
        self.vet("--accept", job, "odd")
        shutil.rmtree(vet.OUT)  # the job's name is the second it began in
        self.assertIn("Look at these 0", self.vet("root@machine", "odd"))
        self.list({"fine": listed("a/fine"), "odd": listed("b/odd")})  # a new owner starts from nothing
        shutil.rmtree(vet.OUT)
        self.assertIn("Look at these 1", self.vet("root@machine", "odd"))

    def test_only_what_the_job_checked_can_be_accepted(self):
        job = re.search(r"--accept (\S+) odd\n", self.vet("root@machine", "odd"))[1]
        for words in ((), ("fine",), ("odd", "fine")):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                self.vet("--accept", job, *words)
        self.assertEqual(self.checks(), {})
        self.list({"fine": listed("a/fine"), "odd": listed("b/odd")})  # the list has another address by now
        self.vet("--accept", job, "odd")
        self.assertEqual(self.checks(), {})

    def test_a_job_that_stops_does_not_stop_the_others(self):
        self.stopped = {"fine"}
        names = iter(f"20270102-00000{number}" for number in range(9))
        with unittest.mock.patch.object(vet, "SIZE", 1), unittest.mock.patch.object(vet.datetime, "datetime", wraps=vet.datetime.datetime) as clock:
            clock.now.side_effect = lambda: unittest.mock.Mock(strftime=lambda _: next(names))
            self.signals["odd"] = {"code_lines": 5000}
            with self.assertRaisesRegex(SystemExit, "1 jobs didn't finish"):
                self.vet("root@machine", "--due", "9")
        self.assertEqual(list(self.checks()), ["odd"])


@unittest.skipUnless(shutil.which("bash") and os.name == "posix", "guest.sh only runs on Linux")
class Unread(unittest.TestCase):
    """One file that Alchemi can't read must not cost the project its whole report."""

    def scan(self, says, hours=1):
        """The loop of guest.sh, with an Alchemi that says of each file what is in it, until only fine.js is left."""
        guest = (VET / "guest.sh").read_text()
        loop = guest[guest.index("  while :; do\n    as_scan timeout 600 alchemi scan"):]
        loop = loop[:loop.index("\n  done\n")] + "\n  done\n"
        alchemi = """as_scan() {
          local file; file=$(find "$5" -type f ! -name fine.js | sort | head -1)
          [ -z "$file" ] || { cat "$file" >&2; return 2; }
          echo "[]"
        }
        """
        with tempfile.TemporaryDirectory() as folder:
            for name in ("project/sub", "out"):
                (pathlib.Path(folder) / name).mkdir(parents=True)
            for name, text in {"fine.js": "", **says}.items():
                (pathlib.Path(folder) / "project" / name).write_text(text + "\n")
            script = f"set -uo pipefail\nd={shlex.quote(folder)}/project o={shlex.quote(folder)}/out left=300 end=$((SECONDS + {hours} * 3600))\n{alchemi}{loop}exit $code"
            code = subprocess.run(["bash", "-c", script], timeout=30).returncode
            unread = pathlib.Path(folder, "out/alchemi-unread.txt")
            return code, unread.read_text().splitlines() if unread.exists() else [], pathlib.Path(folder, "out/alchemi.json").read_text()

    def test_a_file_is_set_aside_whatever_is_wrong_with_it(self):
        says = {"a b.js": 'alchemi: cannot analyze "a b.js": syntax error or unsupported syntax\n'
                          'cannot analyze "sub/c.js": syntax error or unsupported syntax',
                "latin.ts": 'alchemi: cannot read "latin.ts": expected UTF-8: invalid utf-8 sequence of 1 bytes from index 11',
                "sub/c.js": 'alchemi: cannot analyze "sub/c.js": syntax error or unsupported syntax',
                "sub/huge.ts": 'alchemi: "sub/huge.ts" needs more than 1 GiB of memory to read'}
        self.assertEqual(self.scan(says), (0, list(says), "[]\n"))

    def test_an_error_that_names_no_file_ends_the_check_of_the_project(self):
        for text in ("alchemi: cannot open the project", 'alchemi: cannot read "elsewhere.js": gone', "Killed"):
            self.assertEqual(self.scan({"x.js": text}), (2, [], ""), text)

    def test_a_project_with_too_many_of_them_does_not_keep_the_others_waiting(self):
        broken = {f"{name}.js": f'alchemi: cannot analyze "{name}.js": syntax error' for name in ("a", "b", "c")}
        self.assertEqual(self.scan(broken, hours=0), (2, [], ""))  # 2 is "alchemi didn't finish" in the report


class Isolation(unittest.TestCase):
    """The lines that keep strangers' code in the VM. Changing one should be a decision."""

    def test_the_scripts_are_valid(self):
        for name in ("host.sh", "guest.sh"):
            subprocess.run([shutil.which("bash"), "-n", VET / name], check=True)  # plain "bash" is another one on Windows

    def test_the_vms_are_confined(self):
        host = (VET / "host.sh").read_text()
        for line in ("PrivateNetwork=yes", "RestrictNetworkInterfaces=$card", "IPAddressDeny=$PRIVATE", "DynamicUser=yes",
                     "DevicePolicy=closed", "NoNewPrivileges=yes", "CapabilityBoundingSet= ", "net=(-nic none)", "ipv6=off"):
            self.assertIn(line, host)
        self.assertNotIn("mount ", host.replace("never mounts", ""))

    def test_the_vms_check_themselves_first(self):
        guest = (VET / "guest.sh").read_text()
        self.assertIn('[ "$(ls /sys/class/net)" = lo ] || stop', guest)
        self.assertIn('[ -z "$near" ] || stop', guest)
        self.assertLess(guest.index("\n  bad_sample\n"), guest.index("xargs -P 8"))


if __name__ == "__main__":
    unittest.main()
