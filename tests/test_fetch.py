"""GitHub stops answering for a while when it is asked too much. Giving up then would lose projects without a word."""

import json
import pathlib
import sys
import time
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]  # the scripts import each other by their own names

from scripts import fetch


def reply(code=0, stdout="", stderr=""):
    return mock.Mock(returncode=code, stdout=stdout, stderr=stderr)


class Limits(unittest.TestCase):
    def ask(self, *replies):
        with (mock.patch.object(fetch.subprocess, "run", side_effect=replies),
              mock.patch.object(fetch.time, "sleep") as slept):
            try:
                return fetch.gh("search/repositories"), slept
            except fetch.FetchError as error:
                return error, slept

    def left(self, remaining, seconds):
        core = {"remaining": remaining, "reset": time.time() + seconds}
        return reply(stdout=json.dumps({"resources": {"core": core, "search": {"remaining": 9, "reset": 0}}}))

    def test_it_waits_a_minute_when_it_asked_too_fast(self):
        answer, slept = self.ask(reply(1, stderr="gh: You have exceeded a secondary rate limit"),
                                 self.left(700, 1800), reply(stdout="{}"))
        self.assertEqual(answer, "{}")
        self.assertEqual(slept.call_args.args[0], 65)

    def test_it_waits_for_the_next_hour_when_this_one_is_used_up(self):
        answer, slept = self.ask(reply(1, stderr="gh: API rate limit exceeded"), self.left(0, 1800),
                                 reply(stdout="{}"))
        self.assertEqual(answer, "{}")
        self.assertTrue(1800 <= slept.call_args.args[0] < 1900, slept.call_args)

    def test_no_answer_about_the_limit_still_means_a_minute(self):
        answer, slept = self.ask(reply(1, stderr="gh: API rate limit exceeded"), reply(1), reply(stdout="{}"))
        self.assertEqual((answer, slept.call_args.args[0]), ("{}", 65))

    def test_a_missing_repository_is_not_asked_for_again(self):
        answer, slept = self.ask(reply(1, stderr="gh: Not Found (HTTP 404)"))
        self.assertEqual(str(answer), "not found")
        slept.assert_not_called()


if __name__ == "__main__":
    unittest.main()
