"""The list sent to the machine is clean, and a report can't look better than what was checked."""

import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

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

    def test_the_vm_downloads_from_the_same_hosts(self):
        self.assertIn(vet.ADDRESS.pattern, (VET / "guest.sh").read_text())
        for host in ("gitlab.gnome.org", "gitea.wildfiregames.com"):
            self.assertEqual(vet.job_list([f"x=https://{host}/a/b"], {}), f"x\thttps://{host}/a/b\n")
        for close in ("https://gitlab.gnome.org.example.org/a/b", "https://gitlabxgnome.org/a/b"):
            with self.assertRaises(SystemExit, msg=close):
                vet.job_list([f"x={close}"], {})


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
