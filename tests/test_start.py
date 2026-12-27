"""The start check only starts what is listed and unchanged, and only on machines that are thrown away."""

import contextlib
import hashlib
import io
import json
import os
import pathlib
import sys
import tempfile
import tomllib
import unittest
import unittest.mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts/try"))

import start  # noqa: E402

HOSTED = {"RUNNER_ENVIRONMENT": "github-hosted"}


class Downloads(unittest.TestCase):
    def test_each_one_is_pinned_and_belongs_to_a_listed_project(self):
        listed = tomllib.loads((ROOT / "data/projects.toml").read_text(encoding="utf-8"))["projects"]
        for key, program in start.plan().items():
            self.assertIn(key, listed)
            for system, needed in (("windows", "run"), ("macos", "app")):
                with self.subTest(program=key, system=system):
                    download = program[system]
                    self.assertRegex(download["url"], r"^https://\S+\.(exe|msi|zip|dmg)$")
                    self.assertRegex(download["sha256"], r"^[0-9a-f]{64}$")
                    self.assertIn(program["version"], download["url"].replace("_", "."))
                    self.assertTrue(download[needed])
                    self.assertEqual(download["url"].endswith(".exe"), "quiet" in download)

    def test_a_download_with_another_checksum_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            source = pathlib.Path(folder, "source.zip")
            source.write_bytes(b"program")
            out = pathlib.Path(folder, "out")
            out.mkdir()
            good = hashlib.sha256(b"program").hexdigest()
            self.assertEqual(start.fetch(source.as_uri(), good, out).read_bytes(), b"program")
            with self.assertRaisesRegex(SystemExit, "another checksum"):
                start.fetch(source.as_uri(), "0" * 64, out)


class Machines(unittest.TestCase):
    def test_every_download_gets_a_machine_of_its_own(self):
        rows = start.listing()["include"]
        self.assertEqual(len(rows), sum(system in program for program in start.plan().values() for system in start.MACHINES))
        self.assertEqual([row["system"] for row in start.listing("krita")["include"]], ["windows", "macos"])
        with self.assertRaises(SystemExit):
            start.listing("nothing-like-it")

    def test_nothing_is_downloaded_on_anybody_elses_machine(self):
        for where in ({}, {"RUNNER_ENVIRONMENT": "self-hosted"}):
            with self.subTest(where=where), unittest.mock.patch.dict(os.environ, where), unittest.mock.patch.object(start, "fetch") as fetch:
                if not where:
                    os.environ.pop("RUNNER_ENVIRONMENT", None)
                with self.assertRaisesRegex(SystemExit, "only runs on GitHub's own machines"):
                    start.run("krita", "macos")
                fetch.assert_not_called()


class Screen:
    """A machine whose windows we decide."""
    def __init__(self, *shown):
        self.shown = list(shown)

    def install(self, file, download, work):
        return ["krita.exe"], {"trusted": True}

    def windows(self):
        return self.shown.pop(0) if len(self.shown) > 1 else self.shown[0]

    def picture(self, file):
        file.write_bytes(b"picture")


class Starting(unittest.TestCase):
    DESKTOP = (1, "Desktop", 1920, 1080, True)
    MESSAGE = (7, "Krita", 300, 200, True)
    WELCOME = (7, "Krita", 960, 480, False)
    WINDOW = (7, "Krita", 1200, 900, True)

    def start(self, *shown):
        with (tempfile.TemporaryDirectory() as folder, unittest.mock.patch.dict(os.environ, HOSTED | {"RUNNER_TEMP": folder}),
              unittest.mock.patch.object(start, "ROOT", pathlib.Path(folder)), unittest.mock.patch.object(start, "PATIENCE", 0.2),
              unittest.mock.patch.object(start.time, "sleep"),
              unittest.mock.patch.object(start, "subprocess", **{"Popen.return_value.poll.return_value": None}), unittest.mock.patch.object(start, "Windows", lambda: Screen(*shown)),
              unittest.mock.patch.object(start, "fetch", lambda url, sha256, work: work / "file.exe"), contextlib.redirect_stdout(io.StringIO())):
            (pathlib.Path(folder) / "data").mkdir()
            (pathlib.Path(folder) / "data/starts.toml").write_bytes((ROOT / "data/starts.toml").read_bytes())
            stopped = None
            try:
                start.run("krita", "windows")
            except SystemExit as error:
                stopped = str(error)
            self.assertTrue(pathlib.Path(folder, "starts/krita-windows.png").exists())
            return stopped, json.loads(pathlib.Path(folder, "starts/krita-windows.json").read_text(encoding="utf-8"))

    def test_a_window_that_stays_is_a_start(self):
        stopped, facts = self.start([self.DESKTOP], [self.DESKTOP, self.WELCOME], [self.DESKTOP, self.WINDOW])
        self.assertIsNone(stopped)
        self.assertEqual((facts["opened"], facts["stayed"], facts["windows"]), (True, True, [["Krita", 1200, 900]]))
        self.assertEqual(facts["version"], start.plan()["krita"]["version"])

    def test_a_welcome_picture_or_a_message_is_not_a_start(self):
        stopped, facts = self.start([self.DESKTOP], [self.DESKTOP, self.WELCOME, self.MESSAGE])
        self.assertEqual(stopped, "Krita has no window")
        self.assertFalse(facts["opened"])

    def test_a_window_that_closes_again_is_not_a_start(self):
        stopped, facts = self.start([self.DESKTOP], [self.DESKTOP, self.WINDOW], [self.DESKTOP])
        self.assertEqual(stopped, "Krita has no window any more")
        self.assertEqual((facts["opened"], facts["stayed"]), (True, False))


if __name__ == "__main__":
    unittest.main()
