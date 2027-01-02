"""What one week's agent keeps, the next one finds, although it works in another folder."""

import pathlib
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from scripts import kept


class Folder(unittest.TestCase):
    def test_every_worktree_has_the_folder_of_the_main_checkout(self):
        with tempfile.TemporaryDirectory() as top:
            main, other = pathlib.Path(top).resolve() / "main", pathlib.Path(top).resolve() / "other"
            for words in (["init", "-q", str(main)], ["-C", str(main), "-c", "user.name=x", "-c", "user.email=x@x.example", "commit", "-q", "--allow-empty", "-m", "x"],
                          ["-C", str(main), "worktree", "add", "-q", str(other)]):
                subprocess.run(["git", *words], check=True, capture_output=True)
            self.assertEqual([kept.folder(".leads", root).resolve() for root in (main, other)], [main / ".leads"] * 2)

    def test_a_copy_without_git_keeps_it_beside_its_files(self):
        with tempfile.TemporaryDirectory() as top:
            self.assertEqual(kept.folder(".leads", pathlib.Path(top)), pathlib.Path(top) / ".leads")


if __name__ == "__main__":
    unittest.main()
