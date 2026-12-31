#!/usr/bin/env python3
"""openclone finds the open alternative to a paid tool. When there is none, it plans a new one, has it built, and keeps
the proof that it works.

    openclone.py find figma                what to use instead, and what it lacks
    openclone.py next                      what is missing and most worth building
    openclone.py new electric-quilt        write the plan of a build, clone.toml, into this folder
    openclone.py check                     what the plan still lacks
    openclone.py start                     what this computer needs, and the commands that start the build. --go runs them
    openclone.py brief [JOB]               the text that the engine builds from
    openclone.py prove [JOB]               do the jobs, and keep what came out of them in proof.json
    openclone.py review [JOB]              the text for a second AI, which checks the build
    openclone.py reviewed REPORT --by WHO  keep that check, with the version that it is about
    openclone.py status                    what is proved for the version you have now, and what is left
    openclone.py page                      the same as a page with pictures, proof.html

It builds nothing itself. Software is built by Craft Anything and hardware by Bonkbuild. It needs Python 3.11, and git for
a build. The catalogue comes from openclone.sh once a day, and nothing is sent there.
"""

import argparse
import contextlib
import datetime
import difflib
import functools
import hashlib
import json
import os
import pathlib
import platform
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import tomllib
import unicodedata
import urllib.parse
import urllib.request
from html import escape

ADDRESS = "https://openclone.sh/catalogue.json"
FORMAT = 1  # of the catalogue and of proof.json
DAY = 24 * 60 * 60
PLAN, PROOF, PAGE = "clone.toml", "proof.json", "proof.html"
ENGINES = {"craft-anything": "https://github.com/storytold/craft-anything/releases",
           "bonkbuild": "https://github.com/amiriteorg/bonkbuild"}
BONKBUILD = "bonkbuild[agents] @ git+https://github.com/amiriteorg/bonkbuild"
IN_BASE = {"yes": "does this already", "part": "does part of this", "no": "doesn't do this"}
JOBS = 10
SEARCHES = 3  # places to look before anything is built from nothing
FIELDS = {"tool", "name", "engine", "goal", "why", "made", "searched", "base", "jobs", "release"}
JOB_FIELDS = {"does", "done", "source", "base", "proof", "shows"}
# openclone's README lists the same five. An engine saying "Ready" is not one of them.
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
# A design isn't a device.
HARD_DONE = [
    "Every job is proved in the design.",
    "Somebody has built one, done Bonkbuild's bench tests and signed its quality record.",
    "It has a guide for building it.",
]
RELEASE = {"install", "import", "scan", "guides", "testers"}
HELP_RELEASE = {"tests", "guides"}
COMMANDS = ("install", "import", "scan", "tests")  # the only parts of [release] that are ever run
NOTHING = {"true", ":", "exit", "echo", "printf", "false"}  # commands that say nothing about a program


class Stop(Exception):
    """Something a person has to settle. Its text is all they see."""


def clean(text):
    """Text from strangers, without what could steer a terminal."""
    return "".join(c for c in str(text) if c in "\n\t" or unicodedata.category(c)[0] != "C")


def say(*lines):
    print(*map(clean, lines), sep="\n", flush=True)


# The catalogue

def fetched(path, address=ADDRESS):
    """The catalogue as it was put in path, fetched again when that is a day old. Without a connection, the old one will do."""
    if path.exists() and time.time() - path.stat().st_mtime < DAY:
        return path.read_bytes()
    try:
        asked = urllib.request.Request(address, headers={"User-Agent": "openclone"})
        with urllib.request.urlopen(asked, timeout=30) as answer:  # nosemgrep: a fixed https address, see ADDRESS
            found = answer.read(20_000_000)
        json.loads(found)
    except (OSError, ValueError) as error:
        if path.exists():
            print(f"openclone.sh can't be reached, so this is the list of {when(path.stat().st_mtime)}.", file=sys.stderr)
            return path.read_bytes()
        raise Stop(f"The catalogue at {address} can't be read: {error}") from None
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(found)
    return found


def catalogue(place=None):
    """From a file, from the copy of openclone this script is in, or from the site."""
    beside = pathlib.Path(__file__).resolve().parents
    own = beside[3] / "site" / "public" / "catalogue.json" if len(beside) > 3 else None
    if place:
        found = pathlib.Path(place).read_bytes()
    elif own and own.exists():
        found = own.read_bytes()
    else:
        found = fetched(pathlib.Path(os.environ.get("XDG_CACHE_HOME") or pathlib.Path.home() / ".cache") / "openclone" / "catalogue.json")
    data = json.loads(found)
    if data.get("format") != FORMAT:
        raise Stop("The catalogue has a new form. Get the newest openclone.py.")
    return data


def put(path, text):
    """Write a file in its place. A link of that name is replaced, and what it points to stays as it is."""
    fresh = path.with_name(path.name + ".new")
    fresh.unlink(missing_ok=True)
    with fresh.open("x", encoding="utf-8", newline="\n") as out:
        out.write(text)
    os.replace(fresh, path)


def when(seconds):
    return f"{datetime.datetime.fromtimestamp(seconds):%Y-%m-%d}"


# Finding a tool

AROUND = set("a an the my to for of on in with like instead similar alternative alternatives replacement replace best good free open source".split())


@functools.cache
def plain(text):
    text = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))
    return re.sub(r"[\W_]+", " ", text).strip()


def tight(text):
    return plain(text).replace(" ", "")


def named(tool):
    """ "Maya, 3ds Max and Cinema 4D" is three names, and the whole. """
    return [tool["id"], tool["name"], *(part for part in re.split(r", | and |[()]", tool["name"]) if part.strip())]


def rank(tool, asked, projects):
    """How well a tool fits what somebody typed. 0 is its name, None is not at all."""
    short, words = tight(asked), plain(asked).split()
    names = [tight(name) for name in named(tool)]
    said = [tool["is"], *tool.get("words", [])]
    opens = [projects[key]["name"] for key in tool.get("open", {})]
    has = lambda text: all(f" {word}" in f" {plain(text)}" for word in words)  # from the start of a word: "word" isn't "password"
    exact = lambda text: f" {' '.join(words)} " in f" {plain(text)} "
    tests = (short in names, any(tight(text) == short for text in said), any(tight(text) == short for text in tool.get("like", [])),
             any(name.startswith(short) for name in names), has(tool["name"]), any(map(has, tool.get("like", []))),
             any(map(exact, said)), any(map(has, said)), any(tight(text) == short for text in opens), has(" ".join([tool["name"], *said, *opens])))
    return next((at for at, fits in enumerate(tests) if fits), None)


def search(data, asked):
    """The tools that fit, best first: [(rank, tool)]."""
    core = " ".join(word for word in plain(asked).split() if word not in AROUND) or plain(asked)
    if not core:
        return []
    for words in dict.fromkeys((plain(asked), core)):
        found = [(at, tool) for tool in data["tools"].values() if (at := rank(tool, words, data["projects"])) is not None]
        if found:
            return sorted(found, key=lambda fit: (fit[0], -fit[1]["pain"], fit[1]["name"]))
    return []


def close(data, asked):
    """Names that look like what was typed: "fotoshop"."""
    names = {tight(name): tool for tool in data["tools"].values() for name in named(tool)}
    return list({names[near]["id"]: names[near] for near in difflib.get_close_matches(tight(asked), names, 3, .75)}.values())


def one(data, asked):
    """The one listed tool that somebody means, or None when it isn't listed."""
    found = [tool for at, tool in search(data, asked) if at == 0]
    if len(found) > 1:
        exact = [tool for tool in found if tool["id"] == asked]
        if not exact:
            raise Stop("Which one? " + ", ".join(tool["id"] for tool in found))
        found = exact
    return found[0] if found else None


def runs(project):
    names = {"mac": "Mac", "windows": "Windows", "linux": "Linux", "ios": "iPhone", "android": "Android", "vr": "headset",
             "web": "browser", "device": "its own device"}
    return ", ".join(names.get(place, place) for place in project.get("runs", []))


def licence(project):
    paid = f", but {', '.join(project['paid'])} is under a paid licence" if project.get("paid") else ""
    return project.get("licence", "licence not clear") + (paid or (", with paid parts" if project["grade"] == "open-core" else "")
                                                          or (", which limits how you use it" if project["grade"] == "restricted" else ""))


def line(project):
    state = [project["health"] if project["health"] != "dormant" else "nobody works on it", *["new"] * bool(project.get("new"))]
    return f"{project['name']} ({licence(project)}; {runs(project)}; {', '.join(state)}) {project['url']}"


def card(tool, data):
    """What to do about one paid tool."""
    projects, use = data["projects"], tool.get("use")
    out = [f"{tool['name']}: {tool['is'][0].lower() + tool['is'][1:]}"]
    lead = {"covered": "Use", "almost": "Try", "missing": "Closest"}[tool["state"]]
    if use:
        out.append(f"  {lead}: {line(projects[use])}")
    if tool["state"] == "missing":
        out.append("  Nothing open does the whole job yet.")
    if tool.get("note"):
        out.append(f"  {tool['note']}" + (f" {tool['source']}" if tool.get("source") else ""))
    others = [key for key in tool.get("open", {}) if key != use]
    if others:
        out.append("  Also: " + ", ".join(projects[key]["name"] for key in others[:6]) + (f" and {len(others) - 6} more" if len(others) > 6 else ""))
    if tool.get("plan"):
        out.append(f"  There is a plan for building it: {tool['plan']}")
    if tool.get("tried"):
        out.append(f"  We did ten of its jobs in open programs: {tool['tried']}")
    start = " and ".join(projects[key]["name"] for key in tool.get("start", []))
    todo = {"build": f"Build it{', starting from ' + start if start else ''}", "fork": f"Fork {start} without its paid parts",
            "maintain": f"Look after {start}, which is short of people", "help": f"Help {start}"}.get(tool["do"])
    if todo:
        out.append(f"  To make it better: {todo}. openclone.py new {tool['id']}")
    return "\n".join([*out, f"  {tool['page']}"])


def unlisted(asked):
    """Memory and one search aren't enough, so this says where to look. docs/method.md has the reasons."""
    since = datetime.date.today() - datetime.timedelta(days=270)
    typed = urllib.parse.quote_plus(asked)
    return "\n".join([
        f"openclone doesn't list {asked}. That doesn't mean that nothing open exists. Look before you build:",
        f"  gh search repos {shlex.quote(asked + ' alternative')} --updated {shlex.quote('>' + str(since))} --sort updated",
        "  gh search repos " + shlex.quote("what it does, in two or three words") + " --sort stars",
        f"  https://codeberg.org/explore/repos?q={typed}",
        f"  https://alternativeto.net/browse/search/?q={typed}   (choose Open Source)",
        f"  https://openalternative.co/?q={typed}",
        "Found nothing? openclone.py new " + shlex.quote(asked) + " writes the plan of a build.",
        "Either way, tell us, so that the next person finds it: https://github.com/amiriteorg/openclone/issues"])


def find(options):
    data = catalogue(options.catalogue)
    asked = " ".join(options.words)
    found = search(data, asked)
    if options.json:
        print(json.dumps({"asked": asked, "tools": [tool for _, tool in found[:10]], "projects": {
            key: data["projects"][key] for _, tool in found[:10] for key in tool.get("open", {})}}, ensure_ascii=False, indent=1))
        return 0 if found else 1
    if not found:
        near = close(data, asked)
        if near:
            say("Did you mean " + " or ".join(f"{tool['name']} ({tool['id']})" for tool in near) + "?", "")
        say(unlisted(asked))
        return 1
    best, first = found[0]
    if best == 2:
        say(f"openclone doesn't list {asked} itself. This does the same kind of work:", "")
    if best <= 1 or len(found) == 1:
        sure = [tool for at, tool in found if at == best]
        say("\n\n".join(card(tool, data) for tool in sure[:3]))
        rest = [tool for at, tool in found if tool not in sure[:3]]
    else:
        say(card(first, data))
        rest = [tool for _, tool in found[1:]]
    if rest:
        say("", "Also about this: " + ", ".join(f"{tool['name']} ({tool['id']})" for tool in rest[:8]))
    return 0


def upcoming(options):
    """What is most worth doing. The score is openclone's: what it costs people, against the work."""
    data = catalogue(options.catalogue)
    tools = [tool for tool in data["tools"].values() if tool["do"] != "use"]
    if options.words:
        fits = {tool["id"] for _, tool in search(data, " ".join(options.words))}
        asked = plain(" ".join(options.words))
        tools = [tool for tool in tools if tool["id"] in fits or asked in plain(data["fields"][tool["field"]])]
    tools.sort(key=lambda tool: (-tool["score"], -tool["pain"], tool["name"]))
    if not tools:
        raise Stop("Nothing on the list fits that.")
    say(f"{len(tools)} paid tools need work. The first {min(options.most, len(tools))}:", "")
    for tool in tools[:options.most]:
        start = ", ".join(data["projects"][key]["name"] for key in tool.get("start", []))
        say(f"  {tool['id']}: {tool['do']}{' ' + start if start else ''}. {tool.get('note', tool['is'])}")
    return 0


# The plan

def quoted(text):
    """A TOML string. JSON writes the same ones, once the control characters are gone."""
    return json.dumps(" ".join(clean(text).split()), ensure_ascii=False)


def newest(url):
    """The version of a project that is out now, so that the plan names the one that was read."""
    if not address(url):
        return ""
    try:
        done = subprocess.run(["git", "ls-remote", "--", url, "HEAD"], capture_output=True, text=True, timeout=30,
                              env=os.environ | {"GIT_TERMINAL_PROMPT": "0"})
    except (OSError, subprocess.TimeoutExpired):
        return ""
    found = done.stdout[:40]
    return found if done.returncode == 0 and re.fullmatch(r"[0-9a-f]{40}", found) else ""


def template(tool, name, data, why=""):
    """A plan with everything the catalogue knows filled in. A blank is work for whoever builds."""
    start = data["projects"][tool["start"][0]] if tool and tool.get("start") else None
    out = [f"# What an open alternative to {clean(name)} has to do. `openclone.py check` says what is missing here.",
           "# https://github.com/amiriteorg/openclone/blob/main/docs/engines.md explains the fields.", ""]
    out += [f"tool = {quoted(tool['id'])}"] if tool else []
    out += [f"name = {quoted(name)}", 'engine = "craft-anything"  # or "bonkbuild", for something you can hold',
            'goal = ""  # one or two sentences: what it is, for whom, and where it runs']
    out += [f"why = {quoted(why)}  # an open one exists already"] if why else []
    helping = bool(tool) and tool["do"] == "help"
    if not start:
        out += ["", f"# Where you looked for an open one, with which words, and what you found. At least {SEARCHES} places.", "searched = []"]
    else:
        out += ["", "[base]  # the project to start from. Read its code at this version, to say what it does", f"name = {quoted(start['name'])}",
                f"url = {quoted(start['url'])}", f"licence = {quoted(licence(start))}", f'revision = "{newest(start["url"])}"']
    known = tool.get("jobs", []) if tool else []
    lacks = []
    for job in known:
        works = job["in"].get(tool["start"][0], {}) if start else {}
        if not (helping and works.get("works") == "yes"):
            lacks.append((job, works))
    maker = tool.get("maker", []) if tool else []
    if known:
        out += ["", f"# We did ten jobs of {clean(name)} in open programs. " + ("These are the ones that didn't fully work: " if helping else "Here they are: ")
                + tool["tried"]]
    else:
        out += ["", "# " + ("Only what it doesn't do yet, most wanted first." if helping else
                            f"The ten jobs that people pay for. Read them from its maker's public pages{': ' + ' '.join(maker) if maker else ''}")]
    for job, works in lacks or [({}, {})] * (1 if helping else JOBS):
        out += ["", "[[jobs]]", f"does = {quoted(job.get('does', ''))}" + ("" if job else "  # one job, in words that a user would use"),
                f"done = {quoted(job.get('done', ''))}" + ("" if job else "  # what anybody can check, with a file that a real person could have"),
                f"source = {quoted(job.get('source', ''))}" + ("" if job else "  # the public page that describes it")]
        if start:
            state = {"yes": "yes", "partly": "part"}.get(works.get("works"), "no" if works else "")
            out.append(f'base = "{state}"' + (f"  # {clean(works['note'])}" if works.get("note") else "  # does the project do it? yes, part or no"))
        out += ['proof = ""' + ("" if job else "  # a command that does the job, and fails when it doesn't work"),
                "shows = []" + ("" if job else "  # the files that it makes, for somebody to look at")]
    out += ["", "# What a release needs. Fill it in when the jobs work.", "[release]"]
    out += (['tests = ""  # the command for the project\'s own tests', "guides = []  # the pages of its guide that describe the change"] if helping else
            ['install = ""  # a command that installs it on a clean machine', 'import = ""  # a command that opens real data from the paid tool',
             'scan = ""  # a command that checks its dependencies and code for security problems',
             "guides = []  # getting started, moving over, and what you lose by switching",
             "testers = []  # five people from outside who did their own work with it, and where they say so",
             '# for something you can hold, only: record = "", the quality record that somebody signed who built one, and guides'])
    return "\n".join(out) + "\n"


def new(options):
    data = catalogue(options.catalogue)
    asked = " ".join(options.words)
    tool = one(data, asked)
    if not tool and not options.unlisted:
        near = [found for _, found in search(data, asked)[:3]] or close(data, asked)
        if near:
            raise Stop("Did you mean " + " or ".join(found["id"] for found in near) + f"? If not: openclone.py new {shlex.quote(asked)} --unlisted")
    if tool and tool["do"] == "use" and not options.why:
        raise Stop(card(tool, data) + "\n\nAn open one exists, so there is nothing to build. To build another one all the same, say why: --why \"...\"")
    path = options.place / PLAN if options.place.is_dir() else options.place
    if tool and tool.get("plan") and not options.why:
        raise Stop(f"There is a plan for {tool['name']} already, so that nobody does the same work twice. Go on with that one:\n"
                   f"  curl -o {PLAN} {tool['plan']}\nTo write another all the same, say why: --why \"...\"")
    if path.exists():
        raise Stop(f"{path} exists already. openclone.py check says what it lacks.")
    put(path, template(tool, tool["name"] if tool else asked, data, options.why or ""))
    say(*([] if tool else [unlisted(asked), ""]), f"Wrote {path}. Fill it in, then: openclone.py check")
    return 0


def address(text):
    """An https address that a person could open."""
    try:
        parts = urllib.parse.urlsplit(text)
    except (TypeError, ValueError, AttributeError):
        return False
    return parts.scheme == "https" and "." in (parts.hostname or "") and not re.search(r"\s", text)


def shape(spec):
    """Fields of the wrong kind. They come first, because a list that is a sentence, or a guide that is a command, would be used as what it isn't."""
    kinds = {str: "text in quotes", list: "a list", dict: "a part of its own, in [brackets]"}
    def wrong(where, part, wanted):
        return [f"{where}{field} must be {kinds[kind]}" for field, kind in wanted.items() if field in part and not isinstance(part[field], kind)]
    texts = lambda where, part, fields: [f"{where}{field} must hold only text" for field in fields if isinstance(part.get(field), list)
                                         and not all(isinstance(item, str) for item in part[field])]
    found = wrong("", spec, dict.fromkeys(("tool", "name", "engine", "goal", "why", "made"), str) | {"searched": list, "base": dict, "jobs": list, "release": dict})
    if found or not all(isinstance(job, dict) for job in spec.get("jobs", [])):
        return found or ["jobs must be parts of their own, each under [[jobs]]"]
    found += texts("", spec, ["searched"]) + wrong("base: ", spec.get("base", {}), dict.fromkeys(("name", "url", "licence", "revision"), str))
    for number, job in enumerate(spec.get("jobs", []), 1):
        found += wrong(f"job {number}: ", job, dict.fromkeys(("does", "done", "source", "base", "proof"), str) | {"shows": list}) + texts(f"job {number}: ", job, ["shows"])
    release = spec.get("release", {})
    return found + wrong("release: ", release, dict.fromkeys((*COMMANDS, "record"), str) | {"guides": list, "testers": list}) + texts("release: ", release, ["guides", "testers"])


def problems(spec, helping=False, only=None):
    """Everything to settle before an engine may start."""
    found = [f"unknown field {field}" for field in sorted(set(spec) - FIELDS)]
    blank = lambda value: not isinstance(value, str) or not value.strip()
    empty = lambda command: (words := split(command)) and words[0] in NOTHING
    found += [f"{field} is missing" for field in ("name", "goal") if blank(spec.get(field))]
    if spec.get("engine") not in ENGINES:
        found.append(f"engine must be {' or '.join(ENGINES)}")
    base, jobs = spec.get("base"), spec.get("jobs", [])
    if base:
        found += [f"base: {field} is missing" for field in ("name", "licence") if blank(base.get(field))]
        if not address(base.get("url")):
            found.append("base: url must be an https address")
        if not re.fullmatch(r"[0-9a-f]{40}", str(base.get("revision", ""))):
            found.append("base: revision must be the full commit of the version you read, 40 characters")
        if not base.get("name", "").isprintable() or base.get("name", "").startswith("-"):
            found.append("base: name must be a plain name")
    elif len([place for place in spec.get("searched", []) if not blank(place)]) < SEARCHES:
        found.append(f"searched: name at least {SEARCHES} places where you looked for an open one, and what you found")
    if helping:
        if not base:
            found.append("base is missing: which project do you help?")
        if not jobs or any(job.get("base") == "yes" for job in jobs):
            found.append("you help this project, so list only the jobs that it doesn't do yet")
    elif spec.get("engine") == "craft-anything" and len(jobs) != JOBS:
        found.append(f"list the paid tool's {JOBS} main jobs, not {len(jobs)}")
    elif not jobs:
        found.append("list at least one job")
    if only is not None and not 1 <= only <= len(jobs):
        found.append(f"there is no job {only}")
    seen = {}
    for number, job in enumerate(jobs, 1):
        found += [f"job {number}: unknown field {field}" for field in sorted(set(job) - JOB_FIELDS)]
        found += [f"job {number}: {field} is missing" for field in ("does", "done") if blank(job.get(field))]
        if not address(job.get("source")):
            found.append(f"job {number}: source must be the https address of a public page")
        if base and job.get("base") not in IN_BASE:
            found.append(f"job {number}: base must be {', '.join(IN_BASE)}")
        said = plain(job["does"]) if not blank(job.get("does")) else ""
        if said and said in seen:
            found.append(f"job {number}: the same as job {seen[said]}")
        seen.setdefault(said, number)
        shows = job.get("shows", [])
        if not all(map(inside, shows)) or len(set(shows)) < len(shows) or {PLAN, PROOF, PAGE} & set(shows):
            found.append(f"job {number}: shows must be files in this folder that the proof makes, each named once")
        if job.get("proof", "").strip():
            if not shows:
                found.append(f"job {number}: a proof has to make a file that somebody can look at. Name it in `shows`")
            if empty(job["proof"]):
                found.append(f"job {number}: this proof does nothing: {job['proof']}")
    release = spec.get("release", {})
    known = HELP_RELEASE if helping else RELEASE | {"record"} if spec.get("engine") == "bonkbuild" else RELEASE
    found += [f"release: unknown field {field}" for field in sorted(set(release) - known)]
    found += [f"release: {field} does nothing: {release[field]}" for field in COMMANDS if release.get(field) and empty(release[field])]
    named = [*release.get("guides", []), *([release["record"]] if release.get("record") else [])]
    if not all(map(inside, named)) or len(set(named)) < len(named):
        found.append("release: guides and record must be files in this folder, each named once")
    if spec.get("made") and not address(spec["made"]):
        found.append("made must be the https address of what was built from this plan")
    return found


def inside(name):
    """A file in the project's own folder."""
    path = pathlib.PurePosixPath(name) if isinstance(name, str) and name.strip() else None
    return bool(path) and not path.is_absolute() and ".." not in path.parts and "\\" not in name and ":" not in name


def read(options):
    """The plan, the folder it is about, and what the catalogue says of its tool."""
    path = options.place / PLAN if options.place.is_dir() else options.place
    if not path.exists():
        raise Stop(f"There is no {path}. openclone.py new TOOL writes one.")
    try:
        spec = tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise Stop(f"{path}: {error}") from None
    wrong = shape(spec)
    if wrong:
        raise Stop("\n".join(f"{path}: {issue}" for issue in wrong))
    tool = None
    if spec.get("tool"):
        data = catalogue(options.catalogue)
        tool = data["tools"].get(spec["tool"])
        if not tool:
            raise Stop(f"{path}: {spec['tool']} isn't in the catalogue. Leave `tool` out for one that openclone doesn't list.")
        near = {key: data["projects"][key] for key in [*tool.get("start", []), *tool.get("open", {})]}
        base = next((key for key, project in near.items() if project["url"] == spec.get("base", {}).get("url")), None)
        rest = {key: project for key, project in near.items() if project["grade"] == "clean" and key != base}
        spec |= {"paid": near[base].get("paid", []) if base else [], "first": [rest.pop(key) for key in tool.get("start", []) if key in rest]}
        spec["others"] = list(rest.values())
    return spec, path, bool(tool) and tool["do"] == "help" and bool(spec.get("base"))


def ready(options, only=None):
    spec, path, helping = read(options)
    asked = {key: value for key, value in spec.items() if key not in ("others", "paid", "first")}
    issues = problems(asked, helping, only)
    if issues:
        raise Stop("\n".join(f"{path}: {issue}" for issue in issues))
    return spec, path, helping


def left(spec, path, only=None):
    """An engine that gets a plan with nothing in it builds something all the same."""
    if spec.get("made"):
        raise Stop(f"{spec['name']}: this plan was built already, at {spec['made']}. Go on there. In a copy of it, openclone.py status says what is left.")
    if only and spec["engine"] == "bonkbuild":
        raise Stop("Bonkbuild designs the whole thing at once, so leave out the job.")
    if spec.get("base") and all(job["base"] == "yes" for job in spec["jobs"]):
        raise Stop(f"{path}: {spec['base']['name']} does every job already, so there is nothing to build. openclone.py prove shows whether they work.")


def check(options):
    spec, path, _ = ready(options)
    proofs = sum(bool(job.get("proof")) for job in spec["jobs"])
    say(f"{path} is complete: {len(spec['jobs'])} jobs, {proofs} with a proof.")
    todo = proofs_of(spec)
    if todo:
        say("openclone.py prove runs these commands on this computer. Read them first when the plan is somebody else's:", *(f"  {command}" for _, _, command, _, _ in todo))
    say("Next: openclone.py " + ("status" if proofs or spec.get("made") else "start"))
    return 0


# The texts

def software(spec, helping=False, only=None):
    base, jobs = spec.get("base"), spec["jobs"]
    out = [f"# {'Improve ' + base['name'] + ', for:' if helping else 'Build an open alternative to'} {spec['name']}", "", " ".join(spec["goal"].split()), ""]
    if base:
        out += ["## Start from", "", f"This folder is {base['name']} ({base['url']}), under {base['licence']}. Change it in place. Read its guide for "
                "contributors first. Keep its licence, copyright notices, tests and style.", ""]
        if spec.get("paid"):
            out += [f"These parts of it are under another licence: {', '.join(spec['paid'])}. Leave them out, and don't copy from them.", ""]
    listed = lambda projects: ", ".join(f"{p['name']} ({p['licence']}, {p['url']})" for p in projects)
    if spec.get("first") and base:
        out += [f"Take what {base['name']} lacks from {listed(spec['first'])} first, before you write it yourself. Keep the licence and copyright "
                "notices of anything you copy.", ""]
    if spec.get("others"):
        out += [f"Other open projects do parts of this. Copy code only where the licence allows it: {listed(spec['others'])}.", ""]
    out += ["## What it has to do", ""]
    for number, job in enumerate(jobs, 1):
        known = f" {base['name']} {IN_BASE[job['base']]}." if base else ""
        if only in (None, number):
            out.append(f"{number}. {job['does']} Done when: {job['done']}{known} Described at {job['source']}")
    if only and len(jobs) > 1:
        out += ["", "Later, and not now: " + " ".join(f"{number}. {job['does']}" for number, job in enumerate(jobs, 1) if number != only)]
    out += ["", "## Rules", "",
            "- Work from public pages and help texts only. Never read or copy the paid product's code.",
            "- Don't use its name, logo, pictures, wording or look. Design your own.",
            "- Everything is open source, the server included. No paid parts and no tracking.",
            "- Finish one job before you start the next, with tests that fail without it.",
            f"- For each job, make a command that does it with a file that a real person could have, and fails when it doesn't work. Write the command in "
            f"{PLAN} as the job's `proof`, and the files that it makes in `shows`. Leave the other fields as they are.",
            "- Say plainly which jobs are unfinished or untested.",
            *([f"- {base['name']} is looked after. Do only " + (f"job {only} above, " if only else "the first job above that it doesn't do yet, ")
               + "then stop, and keep the change small enough to offer to its owners."] if helping else
              [f"- This time, do only job {only} above."] if only else []),
            "- Never commit agent-session files, *.log, feed.json, usage.json, craft.json, capture/, checks/, inbox/ or investigation.cany/.", "",
            "## It is finished when", ""]
    out += [f"{number}. {point}" for number, point in enumerate(HELP_DONE if helping else DONE, 1)]
    return "\n".join(out)


def physical(spec):
    """Bonkbuild reads a goal in plain words and checks every wish it finds in it."""
    return " ".join([" ".join(spec["goal"].split()), *(job["does"] for job in spec["jobs"])])


def second(spec, commit="", only=None):
    """For an AI of another company than the one that built it. It says nothing about what we think of the result."""
    base, jobs = spec.get("base"), [(at, job) for at, job in enumerate(spec["jobs"], 1) if only in (None, at)]
    out = [f"# Check a build: {spec['name']}", "",
           "Another AI built what is in this folder. You didn't, and that is why you are asked. Its own report says little, so don't rely on it.", "",
           " ".join(spec["goal"].split()), ""]
    if base:
        out += [f"It started from {base['name']} ({base['url']}, {base['licence']}).", ""]
    out += ["## What it has to do", ""]
    out += [f"{at}. {job['does']} Done when: {job['done']} Described at {job['source']}" for at, job in jobs]
    if only:
        out += ["", "Only this job was built now. Check it, and that nothing else broke."]
    out += ["", "## How to check it", "",
            "- Do each job in the program itself, the way a user would, with a file that a real person could have. Say whether it works, "
            "partly works or doesn't, and what you saw: the command and what it printed, or the file and what is in it.",
            f"- {PLAN} names a command that proves each job. Would it still pass if the job didn't work? Break the job in a copy, and see.",
            "- Run its tests. Then look for tests that would pass without the feature too.",
            "- Read the code for mistakes, lost data, security holes, and errors that are never shown.",
            "- Look for anything taken from the paid product: code, name, logo, pictures or wording. Check that the licence and "
            "copyright notices of copied code are still there.",
            "- For everything you find, give the place, how to repeat it and what goes wrong. Leave out matters of taste.",
            "- Say what you couldn't check. Change nothing."]
    if commit:
        out += ["", f"End your report with this line: Checked at {commit}"]
    return "\n".join(out)


def brief(options):
    spec, path, helping = ready(options, options.job)
    left(spec, path, options.job)
    say(text_for(spec, helping, options.job))
    return 0


def text_for(spec, helping, only):
    return physical(spec) if spec["engine"] == "bonkbuild" else software(spec, helping, only)


def review(options):
    spec, path, _ = ready(options, options.job)
    commit = git(path.parent, "rev-parse", "--short=12", "HEAD", quiet=True)
    say(second(spec, commit, options.job))
    return 0


# Starting a build

def commands(spec, place, folder, me="openclone.py", only=None):
    """What to type, in order. place is the plan, folder is where the project will be."""
    text = f'"$({me} brief {f"{only} " if only else ""}--in {shlex.quote(str(place))})"'
    if spec["engine"] == "bonkbuild":
        return [f'uvx --from "{BONKBUILD}" bonkbuild build {text} --model claude-code -o {shlex.quote(str(folder))}']
    build = f'craft-anything-cli rebuild - {text} --clean-room --project-folder "$(cd {shlex.quote(str(folder))} && pwd)" --existing edit'
    if not spec.get("base"):
        return [f"git init {shlex.quote(str(folder))}", f"cp {shlex.quote(str(place))} {shlex.quote(str(folder / PLAN))}", build]
    base = spec["base"]
    return [f"git clone {shlex.quote(base['url'])} {shlex.quote(str(folder))}",
            f"git -C {shlex.quote(str(folder))} switch -c open-alternative {base['revision']}",
            f"cp {shlex.quote(str(place))} {shlex.quote(str(folder / PLAN))}", build]


def go(spec, place, folder, text):
    """The same commands, one after the other and without a shell. The engine asks before it runs something, so it keeps this terminal."""
    if folder.exists() and any(folder.iterdir()):
        raise Stop(f"{folder} isn't empty. Name another one with --folder.")
    where, base = str(folder), spec.get("base")
    if spec["engine"] == "bonkbuild":
        todo = [["uvx", "--from", BONKBUILD, "bonkbuild", "build", text, "--model", "claude-code", "-o", where]]
    else:
        todo = [["git", "clone", "--", base["url"], where], ["git", "-C", where, "switch", "-c", "open-alternative", base["revision"]]] if base else [["git", "init", where]]
        todo.append(["craft-anything-cli", "rebuild", "-", text, "--clean-room", "--project-folder", str(folder.resolve()), "--existing", "edit"])
    for words in todo:
        if words[0] == "craft-anything-cli":
            put(folder / PLAN, place.read_text(encoding="utf-8"))
        say(f"> {' '.join(words[:3])} ...")
        if call(words):
            raise Stop(f"{words[0]} stopped with an error, so what comes after it wasn't done.")
    say("", f"{words[0]} is ready, it says. That is a claim. Look at {folder}, commit the work, then: openclone.py prove --in {folder}")
    return 0


def call(words):
    return subprocess.run([shutil.which(words[0]) or words[0], *words[1:]]).returncode


def start(options):
    spec, path, helping = ready(options, options.job)
    left(spec, path, options.job)
    engine = {"craft-anything": "craft-anything-cli", "bonkbuild": "uvx"}[spec["engine"]]
    needs = {"git": "https://git-scm.com/downloads", engine: ENGINES[spec["engine"]] if engine != "uvx" else "https://docs.astral.sh/uv/",
             "claude": "https://code.claude.com/docs (the coding agent that the engine uses. Others work too, see its guide)"}
    say("This computer:")
    missing = [name for name in needs if not shutil.which(name)]
    say(*(f"  {'missing' if name in missing else 'ready  '} {name}{': ' + where if name in missing else ''}" for name, where in needs.items()))
    if spec.get("base"):
        now = newest(spec["base"]["url"])
        if not now:
            say(f"  {spec['base']['name']} can't be reached, so whether it changed is unknown")
        elif now != spec["base"]["revision"]:
            say(f"  {spec['base']['name']} has changed since you read it. See what is new, then correct `base` and `revision` in {path.name}:",
                f"  {spec['base']['url']}/compare/{spec['base']['revision'][:12]}...{now[:12]}")
    folder = pathlib.Path(options.folder or "../" + (spec.get("tool") or plain(spec["name"]).replace(" ", "-")))
    if options.go:
        if missing:
            raise Stop(f"{' and '.join(missing)} is missing, so nothing was started.")
        return go(spec, path, folder, text_for(spec, helping, options.job))
    if os.name == "posix":  # another shell quotes in another way
        say("", "Then:", *(f"  {command}" for command in commands(spec, path, folder, shlex.join([pathlib.Path(sys.executable).name, sys.argv[0]]), options.job)))
    say("", f"openclone.py start --go does {'all of that' if os.name == 'posix' else 'the rest'}, in {folder}.")
    say("", "The engine starts a coding agent that runs commands as you. Approve them yourself, or use a computer that you can afford to lose.",
        *(["Ask the project's owners before you offer them the change."] if helping else []),
        "When it says that it is ready, that is a claim. Commit its work, then: openclone.py prove")
    return 1 if missing else 0


# The proof

def git(folder, *words, quiet=False):
    done = subprocess.run(["git", "-C", str(folder), *words], capture_output=True, text=True, encoding="utf-8")
    if done.returncode and not quiet:
        raise Stop(done.stderr.strip() or "git failed")
    return done.stdout.strip("\n") if done.returncode == 0 else ""


def aside(spec):
    """What a proof writes itself, which says nothing about the program."""
    return {PLAN, PROOF, PAGE, *(name for job in spec["jobs"] for name in job.get("shows", []))}


def version(folder, spec):
    """The program's own files, as one short number. A new number means that the old proofs are about something else."""
    skip = aside(spec)
    listed = [entry for entry in git(folder, "ls-files", "-s", "-z").split("\0") if entry and entry.partition("\t")[2] not in skip]
    return hashlib.sha256("\0".join(listed).encode()).hexdigest()[:16]


def loose(folder, spec):
    """Files that no commit holds yet, or not in this form."""
    skip = aside(spec)
    status = git(folder, "status", "--porcelain", "-z", "--untracked-files=all", "--no-renames", "--", ".").split("\0")
    top = git(folder, "rev-parse", "--show-prefix")  # git names files from the top of the repository
    names = [entry[3:].removeprefix(top) for entry in status if entry]
    return [name for name in names if name not in skip]


def asked(job):
    """A changed job needs a new proof."""
    return hashlib.sha256(json.dumps([job.get(field) for field in ("does", "done", "proof", "shows")]).encode()).hexdigest()[:16]


def split(command, posix=os.name == "posix"):
    """The words of a command. On Windows a backslash is part of a path."""
    try:
        words = shlex.split(command, posix=posix)
    except ValueError:  # a quote that never ends
        return []
    return words if posix else [word[1:-1] if len(word) > 1 and word[0] == word[-1] and word[0] in "\"'" else word for word in words]


def program(name, folder):
    """Where a program is. Windows looks for npm and not for npm.cmd, and in this folder instead of the project's."""
    beside = folder / name
    return str(beside.resolve()) if re.search(r"[\\/]", name) and beside.is_file() else shutil.which(name) or name


def run(command, folder, minutes):
    """One command, without a shell: (seconds, whether it passed, the end of what it said)."""
    began = time.monotonic()
    with tempfile.TemporaryFile() as said:
        try:
            words = split(command)
            if not words:
                return 0, False, f"This isn't a command: {command}"
            going = subprocess.Popen([program(words[0], folder), *words[1:]], cwd=folder, stdin=subprocess.DEVNULL, stdout=said, stderr=subprocess.STDOUT, start_new_session=True)
        except (OSError, ValueError) as error:
            return 0, False, str(error)
        try:
            passed, note = going.wait(minutes * 60) == 0, ""
        except subprocess.TimeoutExpired:
            if os.name == "posix":
                os.killpg(going.pid, signal.SIGKILL)  # what it started too
            going.kill()
            going.wait()
            passed, note = False, f"\nStopped after {minutes} minutes."
        said.seek(max(0, said.seek(0, os.SEEK_END) - 2000))
        text = said.read().decode("utf-8", "replace") + note
    return round(time.monotonic() - began, 1), passed, clean(text).strip().replace(str(pathlib.Path.home()), "~")


def fingerprint(folder, name):
    """A number that only this content has. "" when the file isn't there, is empty, or lies outside the project behind a link."""
    path = folder / name
    if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(folder.resolve()) or not path.stat().st_size:
        return ""
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


@contextlib.contextmanager
def cleared(folder, names):
    """What an earlier run made is put away first, so that it can't pass for the work of this one. What isn't made again comes back."""
    with tempfile.TemporaryDirectory() as away:
        old = {name: pathlib.Path(away) / str(at) for at, name in enumerate(names) if (folder / name).is_file() or (folder / name).is_symlink()}
        for name, kept in old.items():
            shutil.move(folder / name, kept)
        try:
            yield
        finally:
            for name, kept in old.items():
                if not (folder / name).exists():
                    (folder / name).parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(kept, folder / name)


def proved(folder):
    path = folder / PROOF
    if not path.exists():
        return {"format": FORMAT, "jobs": {}, "release": {}, "reviews": []}
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
        records = [*found["jobs"].values(), *found["release"].values()]
        whole = found["format"] == FORMAT and all(isinstance(record["shows"], dict) and all(map(inside, record["shows"])) and {"works", "asked", "version", "commit", "on",
                                                  "seconds", "system"} <= record.keys() for record in records) and isinstance(found["reviews"], list)
    except (ValueError, KeyError, TypeError, AttributeError):
        whole = False
    if not whole:
        raise Stop(f"{path} isn't a proof that this openclone.py can read. Move it away, and prove the jobs again.")
    return found


def keep(folder, found):
    put(folder / PROOF, json.dumps(found, ensure_ascii=False, indent=1) + "\n")


def proofs_of(spec, only=None):
    """Every command that `prove` runs: [(part, key, command, files, fingerprint of the job)]. No other field of a plan is ever run."""
    todo = [("jobs", str(at), job["proof"], job.get("shows", []), asked(job)) for at, job in enumerate(spec["jobs"], 1)
            if job.get("proof", "").strip() and only in (None, at)]
    release = spec.get("release", {})
    return todo + [("release", key, release[key], [], ordered(release[key])) for key in COMMANDS if only is None and release.get(key, "").strip()]


def ordered(command):
    return hashlib.sha256(command.encode()).hexdigest()[:16]


def planned(spec, only=None):
    """What a second AI was asked to check. When that changes, its answer is about something else."""
    return hashlib.sha256(json.dumps([spec["goal"], [[asked(job), job["source"]] for at, job in enumerate(spec["jobs"], 1) if only in (None, at)]]).encode()).hexdigest()[:16]


def prove(options):
    """Do the jobs one by one. Only for a program that you would run anyway: the commands are the project's own."""
    spec, path, _ = ready(options, options.job)
    folder = path.parent
    if not git(folder, "rev-parse", "HEAD", quiet=True):
        raise Stop("Commit the program first. A proof belongs to one version of it.")
    changed = loose(folder, spec)
    if changed:
        raise Stop("A proof belongs to one version, so commit these first: " + ", ".join(changed[:8]) + (f" and {len(changed) - 8} more" if len(changed) > 8 else ""))
    now, commit = version(folder, spec), git(folder, "rev-parse", "--short=12", "HEAD")
    todo = proofs_of(spec, options.job)
    if not todo:
        raise Stop(f"No `proof` in {path.name} yet: a command that does the job, and fails when it doesn't work.")
    kept, failed = proved(folder), 0
    for part, key, command, names, about in todo:
        say(f"{'job ' if part == 'jobs' else ''}{key}: {command}")
        with cleared(folder, names):
            seconds, passed, text = run(command, folder, options.minutes)
            made = {name: number for name in names if (number := fingerprint(folder, name))}
        wrong = [f"it made no {name}, or an empty one" for name in names if name not in made]
        wrong += [f"it changed {name}, which is part of the program" for name in loose(folder, spec)]
        works = passed and not wrong
        failed += not works
        kept[part][key] = {"works": works, "command": command, "asked": about, "version": now, "commit": commit,
                           "on": f"{datetime.datetime.now():%Y-%m-%d %H:%M}", "seconds": seconds, "system": f"{platform.system()} {platform.machine()}",
                           "shows": made, "said": "\n".join([text, *wrong]).strip()}
        keep(folder, kept)
        say(f"  {'works' if works else 'FAILED'}, {seconds} s" + (f", made {', '.join(made)}" if made else ""), *(f"  {why}" for why in wrong))
        if not passed:
            say(*(f"  | {part}" for part in text.splitlines()[-12:]))
    say("", f"{len(todo) - failed} of {len(todo)} work, at {commit}. Look at what they made yourself. Then: openclone.py status")
    return 1 if failed else 0


def reviewed(options):
    spec, path, _ = ready(options, options.job)
    folder = path.parent
    text = options.report.read_text(encoding="utf-8", errors="replace") if options.report.is_file() else ""
    ours = {line.strip() for only in (None, options.job) for line in second(spec, only=only).splitlines()}
    if len(" ".join(line for line in text.splitlines() if line.strip() not in ours).split()) < 50:
        raise Stop(f"{options.report} isn't a report. It has to say what the second AI did and saw.")
    said = re.findall(r"Checked at ([0-9a-f]{7,40})", text)
    if not said:
        raise Stop('The report has to say which version it is about: "Checked at" and the commit. openclone.py review asks for that.')
    commit = git(folder, "rev-parse", "--short=12", f"{said[-1]}^{{commit}}", quiet=True)
    if not commit:
        raise Stop(f"There is no commit {said[-1]} here.")
    if commit != git(folder, "rev-parse", "--short=12", "HEAD") or loose(folder, spec):
        if git(folder, "diff", "--name-only", "--relative", commit, "--", ".", *(f":(exclude,literal){name}" for name in sorted(aside(spec)))):
            raise Stop(f"The program has changed since {commit}, so that report is about another version.")
    kept = proved(folder)
    kept["reviews"].append({"by": options.by, "job": options.job, "on": f"{datetime.date.today()}", "commit": commit, "version": version(folder, spec),
                            "plan": planned(spec, options.job), "report": hashlib.sha256(text.encode()).hexdigest()})
    keep(folder, kept)
    say(f"Kept: {options.by} checked {'job ' + str(options.job) if options.job else 'it'} at {commit}. What it found is for you to repeat and to fix.")
    return 0


def state(record, about, now, folder):
    """What one proof is worth today."""
    if not record:
        return "no proof yet"
    if record["asked"] != about:
        return "the job changed"
    if record["version"] != now:
        return "out of date"
    if not record["works"]:
        return "failed"
    seen = [fingerprint(folder, name) for name in record["shows"]]
    return "works" if seen == list(record["shows"].values()) else "files changed" if all(seen) else "files are gone"


def guides(folder, names):
    """The guides that are there. A page of a few words isn't one."""
    return [name for name in names if fingerprint(folder, name) and len((folder / name).read_text(encoding="utf-8", errors="replace").split()) >= 100]


def points(spec, folder, kept, now, states, helping):
    """Each point of the release, whether it is met, and why."""
    release = spec.get("release", {})
    command = lambda key: state(kept["release"].get(key), ordered(release[key]), now, folder) if release.get(key) else "not filled in"
    works, there = sum(found == "works" for found in states), guides(folder, release.get("guides", []))
    if helping:
        return [(HELP_DONE[0], works == len(states), f"{works} of {len(states)} work"), (HELP_DONE[1], command("tests") == "works", command("tests")),
                (HELP_DONE[2], bool(there), f"{len(there)} pages")]
    if spec["engine"] == "bonkbuild":
        signed = guides(folder, [release["record"]] if release.get("record") else [])
        return [(HARD_DONE[0], works == len(states), f"{works} of {len(states)} work"), (HARD_DONE[1], bool(signed), "in " + signed[0] if signed else "no `record` yet"),
                (HARD_DONE[2], bool(there), f"{len(there)} pages")]
    people = [name for name in release.get("testers", []) if isinstance(name, str) and name.strip()]
    return [(DONE[0], command("install") == "works", command("install")), (DONE[1], command("import") == "works", command("import")),
            (DONE[2], works == len(states) and len(set(people)) >= 5, f"{works} of {len(states)} work, {len(set(people))} of 5 testers"),
            (DONE[3], command("scan") == "works", command("scan")), (DONE[4], len(there) >= 3, f"{len(there)} of 3 guides")]


def today(options):
    """Everything there is to say about the version in the folder now."""
    spec, path, helping = ready(options)
    folder = path.parent
    if not git(folder, "rev-parse", "HEAD", quiet=True):
        raise Stop(f"{folder} holds no commit yet, so nothing is built. Next: openclone.py start")
    kept, now, changed = proved(folder), version(folder, spec), loose(folder, spec)
    now = "" if changed else now  # what no commit holds has no proof
    states = [state(kept["jobs"].get(str(at)), asked(job), now, folder) for at, job in enumerate(spec["jobs"], 1)]
    met = points(spec, folder, kept, now, states, helping)
    checked = [found["by"] for found in kept["reviews"] if found["version"] == now and not found["job"] and found.get("plan") == planned(spec)]
    title = (f"{spec['base']['name']}, for {spec['name']}" if helping else f"An open alternative to {spec['name']}")
    at = git(folder, "rev-parse", "--short=12", "HEAD") + (f" with {len(changed)} files not committed" if changed else "")
    return spec, folder, kept, states, met, checked, title, at


def status(options):
    spec, _, _, states, met, checked, title, at = today(options)
    say(f"{title}, at {at}", "")
    say(*(f"  {found:<15} {number}. {job['does']}" for number, (found, job) in enumerate(zip(states, spec["jobs"]), 1)))
    say("", "It is finished when:", *(f"  {'yes' if yes else 'no ':<15} {point} ({why})" for point, yes, why in met))
    say("", f"Second AI: {', '.join(checked)} checked this version" if checked else "Second AI: nobody has checked this version. openclone.py review")
    done = all(yes for _, yes, _ in met) and bool(checked)
    say("", "Finished, as far as this can tell. A person still has to say so." if done else "Not finished.")
    return 0 if done else 1


STYLE = """:root { color-scheme: light dark; --line: light-dark(#ddd, #2a2a2e); --quiet: light-dark(#5c5c63, #a3a3a9); --yes: light-dark(#0a7a4b, #86f7c5); }
body { max-width: 76rem; margin: 0 auto; padding: 3rem 1.5rem; background: light-dark(#fff, #0b0b0c); font: 1rem/1.5 system-ui, sans-serif; }
h1 { margin: 0; font-size: 2.2rem; line-height: 1.15; } p { margin: .5rem 0; color: var(--quiet); } b { color: var(--yes); } b.no { color: inherit; }
ol, ul { margin: 2rem 0; padding: 0; list-style: none; } ol { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 22rem), 1fr)); gap: 2rem 1.5rem; }
ul li { padding: .6rem 0; border-top: 1px solid var(--line); } h2 { margin: .7rem 0 0; font-size: 1.05rem; line-height: 1.35; }
img, video { display: block; width: 100%; aspect-ratio: 16 / 10; object-fit: contain; border: 1px solid var(--line); border-radius: .4rem; } code, a { overflow-wrap: anywhere; font-size: .85rem; }
"""


def picture(name):
    """A file that a job made, as a person can look at it."""
    where, kind = urllib.parse.quote(name), pathlib.PurePosixPath(name).suffix.lower()
    if kind in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".avif"):
        return f'<a href="{where}"><img src="{where}" alt="" loading="lazy"></a>'
    if kind in (".mp4", ".webm"):
        return f'<video src="{where}" controls preload="metadata"></video>'
    return f'<a href="{where}">{escape(name)}</a>'


def page(options):
    """The jobs with what each made, for somebody who wants to look instead of read."""
    spec, folder, kept, states, met, checked, title, at = today(options)
    cards = []
    for number, (found, job) in enumerate(zip(states, spec["jobs"]), 1):
        record = kept["jobs"].get(str(number), {})
        when_ = f"{record['on']}, {record['seconds']} s, {record['system']}, at {record['commit']}" if record else ""
        cards.append(f"<li>{''.join(map(picture, record.get('shows', {})))}<h2>{number}. {escape(job['does'])}</h2>\n<p><b{'' if found == 'works' else ' class=no'}>{found}</b> "
                     f"{escape(when_)}</p>\n<p>Done when: {escape(job['done'])}</p>\n<p><code>{escape(job.get('proof', ''))}</code></p></li>")
    points_ = [f"<li><b{'' if yes else ' class=no'}>{'Yes' if yes else 'Not yet'}</b> {escape(point)} <span>({escape(why)})</span></li>" for point, yes, why in met]
    points_.append(f"<li><b{'' if checked else ' class=no'}>{'Yes' if checked else 'Not yet'}</b> An AI from another company checked this version{escape(': ' + ', '.join(checked) if checked else '')}.</li>")
    text = (f'<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{escape(title)}</title>\n'
            f"<style>\n{STYLE}</style>\n<h1>{escape(title)}</h1>\n<p>{escape(' '.join(spec['goal'].split()))}</p>\n"
            f"<p>{states.count('works')} of {len(states)} jobs work at {escape(at)}. Written by openclone.py from {PROOF}.</p>\n<ol>\n"
            + "\n".join(cards) + "\n</ol>\n<h2>It is finished when</h2>\n<ul>\n" + "\n".join(points_) + "\n</ul>\n</html>\n")
    put(folder / PAGE, clean(text))
    say(f"Wrote {folder / PAGE}. Open it in a browser. It shows the files that the jobs made, so keep it beside them.")
    return 0


def main(words=None):
    parser = argparse.ArgumentParser(prog="openclone.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--catalogue", metavar="FILE", help="a catalogue.json of your own, instead of the one from openclone.sh")
    parts = parser.add_subparsers(title="commands", metavar="COMMAND", required=True)
    where = argparse.ArgumentParser(add_help=False)
    where.add_argument("--in", dest="place", type=pathlib.Path, default=pathlib.Path("."), metavar="PLACE", help=f"the project's folder, or a plan. Without it, {PLAN} in this folder")

    def command(name, does, about, *parents):
        part = parts.add_parser(name, help=about, description=about, parents=parents)
        part.set_defaults(does=does)
        return part

    part = command("find", find, "What to use instead of a paid tool, and what it lacks.")
    part.add_argument("words", nargs="+", metavar="TOOL")
    part.add_argument("--json", action="store_true", help="for a program")
    part = command("next", upcoming, "What is missing and most worth building.")
    part.add_argument("words", nargs="*", metavar="FIELD", help="only these, such as: design")
    part.add_argument("--most", type=int, default=10, metavar="NUMBER")
    part = command("new", new, f"Write the plan of a build, {PLAN}.", where)
    part.add_argument("words", nargs="+", metavar="TOOL")
    part.add_argument("--unlisted", action="store_true", help="it isn't one of the tools with a similar name")
    part.add_argument("--why", help="why to build another one, when an open one exists")
    command("check", check, "What the plan still lacks.", where)
    part = command("start", start, "What this computer needs, and the commands that start the build. It runs them only with --go.", where)
    part.add_argument("job", nargs="?", type=int)
    part.add_argument("--folder", help="where the project will be")
    part.add_argument("--go", action="store_true", help="run the commands. The engine starts a coding agent, which usually costs money")
    part = command("brief", brief, "The text that the engine builds from.", where)
    part.add_argument("job", nargs="?", type=int, help="only this one")
    part = command("prove", prove, f"Do the jobs with the commands in the plan, and keep what came out in {PROOF}.", where)
    part.add_argument("job", nargs="?", type=int, help="only this one")
    part.add_argument("--minutes", type=int, default=30, help="the most that one command may take")
    part = command("review", review, "The text for a second AI, from another company than the one that built it.", where)
    part.add_argument("job", nargs="?", type=int, help="only this one")
    part = command("reviewed", reviewed, "Keep a second AI's check, with the version that it is about.", where)
    part.add_argument("report", type=pathlib.Path)
    part.add_argument("--by", required=True, metavar="WHO", help="the model that checked")
    part.add_argument("--job", type=int, help="only this one was checked")
    command("status", status, "What is proved for the version you have now, and what is left.", where)
    command("page", page, f"The same as a page with the pictures and films that the jobs made, {PAGE}.", where)
    options = parser.parse_args(words)
    try:
        return options.does(options)
    except Stop as stop:
        print(clean(stop), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
