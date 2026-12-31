"""Turn a build spec and the catalogue into the text an engine builds from.

    python3 scripts/brief.py                             what is next on the build list
    python3 scripts/brief.py expensify                   print the brief. How to start goes to stderr
    python3 scripts/brief.py ai-mesh-cleanup 3           only its third job, for a project we help
    python3 scripts/brief.py ai-mesh-cleanup 3 check     the brief for the second AI, which checks what the first one built

builds/<tool id>.toml says what the alternative has to do. docs/engines.md explains it.
Use skills/openclone/scripts/openclone.py instead: it does this and more. This one stays until its removal is decided.
"""

import pathlib
import shlex
import sys
import tomllib

import catalogue

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILDS = ROOT / "builds"
ENGINES = ("craft-anything", "bonkbuild")
BONKBUILD = "bonkbuild[agents] @ git+https://github.com/amiriteorg/bonkbuild"
IN_BASE = {"yes": "does this already", "part": "does part of this", "no": "doesn't do this"}
JOBS = 10
# The README lists the same five. An engine saying "Ready" is not one of them.
DONE = [
    "It installs with one command on a clean Linux, macOS or Windows machine.",
    "It imports your data from the paid tool.",
    "It covers the paid tool's ten main workflows, checked by five outside testers.",
    "It passes a security audit, or automated dependency and container scans.",
    "It has a getting started guide, a migration guide and an honest list of what you lose by "
    "switching.",
]
# A project we help is somebody else's, so it is their release and we finish a change to it.
HELP_DONE = [
    "The job works in the program itself, for the person using it.",
    "It has tests that fail without it, and all the project's own tests and checks still pass.",
    "The project's own guides describe it.",
]


def problems(key, spec, tool, only=None):
    """Everything to fix before an engine may start."""
    if tool is None:
        return [f"{key}: not in the catalogue"]
    found = [f"{key}: unknown field {field}" for field in set(spec) - {"tool", "name", "engine", "goal", "example", "later", "why", "made", "searched", "base", "jobs", "release"}]
    if tool["action"] == "use":
        found.append(f"{key}: an open alternative exists, so there is nothing to build")
    if spec.get("engine") not in ENGINES:
        found.append(f"{key}: engine must be {' or '.join(ENGINES)}")
    if not spec.get("goal", "").strip():
        found.append(f"{key}: goal is missing")
    jobs = spec.get("jobs", [])
    if tool["action"] == "help":
        if not jobs or any(job.get("base") == "yes" for job in jobs):
            found.append(f"{key}: we help this project, so list only the jobs it doesn't do yet")
        if only and not 1 <= only <= len(jobs):
            found.append(f"{key}: there is no job {only}")
    elif only:
        found.append(f"{key}: one job at a time is only for a project we help")
    elif spec.get("engine") == "craft-anything" and len(jobs) != JOBS:
        found.append(f"{key}: list the paid tool's {JOBS} main jobs, not {len(jobs)}")
    for number, job in enumerate(jobs, 1):
        if not job.get("does") or not pages(job) or not all(page.startswith("https://") for page in pages(job)):
            found.append(f"{key}: job {number} needs does and an https source")
        if starts(spec, tool) and job.get("base") not in IN_BASE:
            found.append(f"{key}: job {number} needs base: {', '.join(IN_BASE)}")
    return found


def pages(job):
    found = job.get("source") or []
    return [found] if isinstance(found, str) else found


def starts(spec, tool):
    """Does the build start from a project? A plan that says where we searched starts from nothing."""
    return bool(tool["base"]) and "searched" not in spec


def named(projects):
    return ", ".join(f"{p['name']} ({p['licence']}, {p['url']})" for p in projects)


def software(spec, tool, projects, only=None):
    helping = tool["action"] == "help"
    base = projects[tool["base"][0]] if starts(spec, tool) else None
    others = [projects[p] for p, _ in tool["matches"]
              if p not in tool["base"] and projects[p]["grade"] == "clean"]
    title = f"Improve {base['name']}, for:" if helping else "Build an open alternative to"
    out = [f"# {title} {tool['name']}", "", " ".join(spec["goal"].split()), ""]
    if base:
        out += ["## Start from", "",
                f"This folder is {base['name']} ({base['url']}), under {base['licence']}. Change it in "
                "place. Read its guide for contributors first. Keep its licence, copyright notices, tests and "
                "style.", ""]
    if base and len(tool["base"]) > 1:
        rest = named(projects[p] for p in tool["base"][1:])
        out += [f"Take what {base['name']} lacks from {rest} first, before you write it yourself. Keep "
                "the licence and copyright notices of anything you copy.", ""]
    if others:
        out += ["Other open projects do parts of this. Copy code only where the licence allows it: "
                + named(others) + ".", ""]
    out += ["## What it has to do", ""]
    for number, job in enumerate(spec["jobs"], 1):
        known = f" {base['name']} {IN_BASE[job['base']]}." if base else ""
        out.append(f"{number}. {job['does']}{known} Described at {' and '.join(pages(job))}")
    out += ["", "## Rules", "",
            "- Work from public pages and help texts only. Never read or copy the paid product's code.",
            "- Don't use its name, logo, pictures, wording or look. Design your own.",
            "- Everything is open source, the server included. No paid parts and no tracking.",
            "- Finish one job before you start the next, with tests that fail without it.",
            "- Say plainly which jobs are unfinished or untested.",
            *([f"- {base['name']} is looked after. Do only "
               + (f"job {only} above, " if only else "the first job above that it doesn't do yet, ")
               + "then stop, and keep the change small enough to offer to its owners."] if helping else []),
            "- Never commit agent-session.jsonl, build-activity.log, feed.json, usage.json, craft.json, "
            "capture/, checks/, inbox/ or investigation.cany/.", "",
            "## It is finished when", ""]
    out += [f"{number}. {line}" for number, line in enumerate(HELP_DONE if helping else DONE, 1)]
    return "\n".join(out)


def check(spec, tool, projects, only=None):
    """For an AI of another company than the one that built it. It says nothing about what we think of the result."""
    base = projects[tool["base"][0]] if starts(spec, tool) else None
    out = [f"# Check a build: {tool['name']}", "",
           "Another AI built what is in this folder. You didn't, and that is why you are asked. Its own report says little, so "
           "don't rely on it.", "",
           " ".join(spec["goal"].split()), ""]
    if base:
        out += [f"It started from {base['name']} ({base['url']}, {base['licence']}).", ""]
    out += ["## What it has to do", ""]
    out += [f"{number}. {job['does']} Described at {' and '.join(pages(job))}" for number, job in enumerate(spec["jobs"], 1)]
    if only:
        out += ["", f"Only job {only} was built. Check that one, and that nothing else broke."]
    return "\n".join(out + [
        "", "## How to check it", "",
        "- Do each job in the program itself, the way a user would, with a file that a real person could have. Say whether it works, "
        "partly works or doesn't, and what you saw: the command and what it printed, or the file and what is in it.",
        "- Run its tests. Then look for tests that would pass without the feature too.",
        "- Read the code for mistakes, lost data, security holes, and errors that are never shown.",
        "- Look for anything taken from the paid product: code, name, logo, pictures or wording. Check that the licence and "
        "copyright notices of copied code are still there.",
        "- For everything you find, give the place, how to repeat it and what goes wrong. Leave out matters of taste.",
        "- Say what you couldn't check. Change nothing."])


def queue(rows, tried, written):
    """The tools to start with, in the order of the build list, and what each still needs."""
    return [f"{tool['first']}. {tool['name']} ({tool['id']}): ten jobs {'tried' if tool['id'] in tried else 'not tried'}, "
            f"{'spec written' if tool['id'] in written else 'no spec'}"
            for tool in sorted((row for row in rows if row.get("first")), key=lambda row: row["first"])]


def physical(spec):
    """Bonkbuild reads a goal in plain words and checks every wish it finds in it."""
    return " ".join([" ".join(spec["goal"].split()), *(job["does"] for job in spec["jobs"])])


def start(key, spec, tool, projects, only=None):
    brief = f'"$(python3 scripts/brief.py {key}{f" {only}" if only else ""})"'
    if spec["engine"] == "bonkbuild":
        return [f'uvx --from "{BONKBUILD}" bonkbuild build {brief} --model claude-code -o ../{key}']
    command = f"craft-anything-cli rebuild - {brief} --clean-room"
    if not starts(spec, tool):
        return [command]
    url = shlex.quote(projects[tool["base"][0]]["url"])
    return [f"git clone {url} ../{key}",
            f'{command} --project-folder "$(cd ../{key} && pwd)" --existing edit']


def main(key=None, only=None, checking=False):
    if key is None:
        print(*queue(catalogue.catalogue()[2], {file.parent.name for file in ROOT.glob("tried/*/results.toml")},
                     {file.stem for file in BUILDS.glob("*.toml")}), sep="\n")
        return
    path = BUILDS / f"{key}.toml"
    if path.parent != BUILDS or not path.exists():
        ready = ", ".join(sorted(p.stem for p in BUILDS.glob("*.toml")))
        sys.exit(f"no spec for {key}. There is one for: {ready}")
    projects, _, rows = catalogue.catalogue()
    spec = tomllib.loads(path.read_text())
    tool = next((t for t in rows if t["id"] == key), None)
    issues = problems(key, spec, tool, only)
    if issues:
        sys.exit("\n".join(issues))
    if checking:
        print(check(spec, tool, projects, only))
        return
    print(physical(spec) if spec["engine"] == "bonkbuild" else software(spec, tool, projects, only))
    print("\nTo start:", *start(key, spec, tool, projects, only), sep="\n  ", file=sys.stderr)


if __name__ == "__main__":
    words = sys.argv[1:]
    checking = len(words) > 1 and words[-1] == "check"
    words = words[:-1] if checking else words
    if len(words) > 2 or not all(a.isdigit() and int(a) for a in words[1:]):
        sys.exit(__doc__)
    main(*words[:1], *map(int, words[1:]), checking=checking)
