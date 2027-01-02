"""Where to keep what isn't committed and is still needed next week.

Each agent works in a worktree of its own, which goes when its work is merged. So this is the folder of the main checkout.
"""

import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent


def folder(name, root=ROOT):
    """That folder of the main checkout, whichever worktree asks. Without Git it is the folder here."""
    try:
        git = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=root, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return root / name
    return pathlib.Path(git.stdout.strip()).parent / name
