"""Sort paid tools by whether an open alternative exists, and rank what openclone should do.

    python3 scripts/catalogue.py build   write data/openclone.db, the pages in docs/ and the site
    python3 scripts/catalogue.py check   fail if the data is inconsistent, the pages are stale or a project had no security check
"""

import datetime
import json
import pathlib
import sqlite3
import sys
import tomllib

import agents
import archive
import blog
import cloned
import gaps
import machine
import webpage

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA, DOCS = ROOT / "data", ROOT / "docs"

GRADES = {
    "clean": "Open source throughout",
    "open-core": "Open source, with paid parts",
    "restricted": "Not an open source licence",
}
HEALTH = ["active", "quiet", "dormant"]
FITS = ["full", "coming", "part"]
STATUS = {
    "exists": "Exists",
    "behind": "Exists, falls short",
    "young": "New, unproven",
    "at-risk": "Exists, short of people",
    "open-core": "Missing: paid parts only",
    "partial": "Missing: partly covered",
    "none": "Missing",
}
MEANING = {
    "exists": "An open project does the job and is at least a year old",
    "behind": "An open project covers the job, but something people pay for is missing or worse",
    "young": "An open project does the job or aims to, but is new or unfinished",
    "at-risk": "An open project does the job, but almost nobody works on it",
    "open-core": "The best project keeps some features for paying customers",
    "partial": "Open projects do some of the job",
    "none": "Nothing open found",
}
# Where people use a project. data/projects.toml says which apply.
PLACES = {"mac": "Mac", "windows": "Windows", "linux": "Linux", "ios": "iOS", "android": "Android",
          "vr": "VR headsets", "web": "Web browser", "device": "Its own device"}
ACTIONS = ["use", "help", "maintain", "fork", "build"]
PLANS = {
    "build": ("Build", "Nothing open does the whole job. Start from the project named, if there is "
              "one."),
    "fork": ("Fork", "The best project is open except for paid parts. Take the open part, and build "
             "the rest."),
    "maintain": ("Maintain", "The software is good and open, and its owners have stopped or slowed "
                 "down."),
    "help": ("Help", "Someone is already building it in the open, or has built it and it falls "
             "short. Test it, fix what fails, and send the fixes back. A second version would "
             "split the work."),
}
GENERATED = "<!-- Written by scripts/catalogue.py from data/. Edit the data, not this page. -->\n"
ACTIVE_COMMITS = 12
YOUNG_DAYS = 365


def load():
    def read(name):
        return tomllib.loads((DATA / name).read_text())

    return (read("projects.toml")["projects"], read("tools.toml"), read("overrides.toml"),
            json.loads((DATA / "facts.json").read_text()), read("pages.toml")["pages"])


def grade(facts, override=None):
    """How open a project is: clean, open-core, restricted, or None when a person must look."""
    override = override or {}
    if "grade" in override:
        return override["grade"]
    kinds = [item["kind"] for item in facts["licences"]]
    if "restricted" in kinds:
        return "restricted"
    if "mixed" in kinds or any(item["kind"] != "open" for item in facts["paid_licences"]):
        return "open-core"
    return "clean" if "open" in kinds else None


def licence(facts, override=None):
    override = override or {}
    if "licence" in override:
        return override["licence"]
    found = facts["licences"]
    for kind in ("restricted", "mixed"):
        for item in found:
            if item["kind"] == kind:
                return item["name"]
    host = facts["host_licence"]
    if host and host not in ("NOASSERTION", "other") and host[0].isupper():
        return host
    return next((item["name"] for item in found if item["kind"] == "open"), None)


def health(facts, override=None):
    """active: 12 or more commits in a year. quiet: fewer. dormant: none, or archived."""
    archived = (override or {}).get("archived", facts["archived"])
    commits = facts["commits_year"] or 0
    if archived or commits == 0:
        return "dormant"
    return "active" if commits >= ACTIVE_COMMITS else "quiet"


def created(facts, override=None):
    return (override or {}).get("created", facts["created"])


def is_young(facts, override=None):
    """True when the project started less than a year before the facts were fetched."""
    day = datetime.date.fromisoformat
    age = day(facts["fetched"]) - day(created(facts, override))
    return age.days < YOUNG_DAYS


def describe(projects, overrides, facts):
    out = {}
    for key, (name, _, places) in projects.items():
        fact, override = facts[key], overrides.get(key)
        out[key] = {
            "id": key, "name": name, "url": fact["url"], "description": fact["description"],
            "homepage": fact["homepage"], "language": fact["language"],
            "licence": licence(fact, override), "grade": grade(fact, override),
            "health": health(fact, override), "young": is_young(fact, override),
            "created": created(fact, override),
            "people": fact["people"], "stars": fact["stars"],
            "archived": (override or {}).get("archived", fact["archived"]),
            "last_commit": fact["last_commit"], "commits_year": fact["commits_year"],
            "why": (override or {}).get("why"), "source": (override or {}).get("source"),
            "fetched": fact["fetched"], "places": places.split(),
            "paid": sorted({item["path"].rpartition("/")[0] or item["path"] for item in fact["paid_licences"]}),
        }
    return out


def retire(tools, projects, helpers):
    """The archive: stopped projects that nobody would miss on the list, each with the paid tools it stood in for.

    For each of those tools, a project that is worked on, at least a year old and as open has to do the whole job. One that does a part
    isn't enough, because it can be another part. So no tool changes its status when one goes, and it is back as soon as work starts
    again. What somebody picked to start from stays, and so does what AI agents use. helpers is data/agents.toml."""
    every = {key: tool for group in tools.values() for key, tool in group["tools"].items()}
    entries = agents.entries(helpers)
    kept = {p for tool in every.values() for p in tool.get("base", [])} | set(entries) | set(helpers["own"]["at"])
    kept |= {p for entry in entries.values() for p in entry.get("for", [])} | set(helpers["without"]["programs"])
    settled = {key for key, p in projects.items() if p["health"] != "dormant" and p["grade"] != "restricted" and not p["young"]}

    def replaced(key, tool):
        grades = list(GRADES)
        return any(other in settled and grades.index(projects[other]["grade"]) <= grades.index(projects[key]["grade"])
                   for other in tool.get("full", []))

    uses = {}
    for name, tool in every.items():
        for fit in FITS:
            for key in tool.get(fit, []):
                if projects[key]["health"] == "dormant" and key not in kept:
                    uses.setdefault(key, {})[name] = replaced(key, tool)
    return {key: list(found) for key, found in uses.items() if all(found.values())}


def order(match, projects):
    project = projects[match[0]]
    return (FITS.index(match[1]), list(GRADES).index(project["grade"]),
            HEALTH.index(project["health"]), project["young"], -project["stars"])


def assess(key, tool, category, projects):
    """Decide one tool's status and what openclone should do about it."""
    matches = sorted([(p, fit) for fit in FITS for p in tool.get(fit, []) if not projects[p].get("retired")],
                     key=lambda match: order(match, projects))
    full = [projects[p] for p, fit in matches if fit == "full"]
    coming = [projects[p] for p, fit in matches if fit == "coming"]
    clean = [p for p in full if p["grade"] == "clean"]
    paid = [p for p in full if p["grade"] == "open-core" and p["health"] != "dormant"]
    lively = [p for p in clean + coming if p["grade"] == "clean" and p["health"] == "active"]
    proven = [p for p in clean if p["health"] == "active" and not p["young"]]
    if proven:
        behind = tool.get("short")
        status, action = ("behind", "help") if behind else ("exists", "use")
        base = clean[:1]
    elif lively:
        status, action, base = "young", "help", lively[:1]
    elif clean:
        status, action, base = "at-risk", "maintain", clean[:1]
    elif paid:
        status, action, base = "open-core", "fork", paid[:1]
    else:
        status, action, base = "partial" if matches else "none", "build", []
    if "do" in tool:
        action = tool["do"]
        base = [projects[p] for p in tool.get("base", [])]
    open_now = [p for p, _ in matches if projects[p]["grade"] != "restricted"
                and projects[p]["health"] != "dormant"]
    if status == "partial":  # no part is better than another, so prefer the one to start from
        open_now.sort(key=lambda p: p not in tool.get("base", []))
    earned = {"exists": proven, "behind": proven, "young": lively, "at-risk": clean, "open-core": paid,
              "partial": [projects[p] for p in open_now], "none": []}[status]
    return {
        "id": key, "name": tool["name"], "category": category, "status": status,
        "action": action, "base": [p["id"] for p in base], "matches": matches,
        "today": open_now[0] if open_now else None,
        "places": [place for place in PLACES if any(place in p["places"] for p in earned)], "pain": tool["pain"],
        "effort": tool["effort"], "asked": tool.get("asked", False), "note": tool.get("note"),
        "source": tool.get("source"),
        "first": tool.get("first"), "why": tool.get("why"),
        "score": 0 if action == "use" else score(tool),
        "stars": max((projects[p]["stars"] for p, _ in matches), default=0),
    }


def score(tool):
    return tool["pain"] * (6 - tool["effort"]) + (5 if tool.get("asked") else 0)


def sort_queue(tools):
    return sorted((t for t in tools if t["action"] != "use"),
                  key=lambda t: (-t["score"], -t["pain"], -t["stars"], t["name"]))


def problems(projects, tools, overrides, facts, makers, helpers):
    """Everything a person has to fix before the catalogue can be trusted. helpers is data/agents.toml."""
    found, seen = [], set()
    for key in projects:
        places = projects[key][2].split() if len(projects[key]) == 3 else []
        if not places or places != [place for place in PLACES if place in places]:
            found.append(f"{key}: say where it runs, in this order: {' '.join(PLACES)}")
        if key not in facts:
            found.append(f"{key}: no facts yet, run scripts/fetch.py {key}")
        elif grade(facts[key], overrides.get(key)) not in GRADES:
            found.append(f"{key}: licence unclear, read it and add it to data/overrides.toml")
    for key, value in overrides.items():
        if key not in projects:
            found.append(f"overrides: {key} is not a project")
        if not value.get("source", "").startswith("https://") or not value.get("why"):
            found.append(f"overrides: {key} needs why and source")
    for group in tools.values():
        for key, tool in group["tools"].items():
            if key in seen:
                found.append(f"{key}: listed twice")
            seen.add(key)
            listed = [p for fit in FITS for p in tool.get(fit, [])]
            if len(listed) != len(set(listed)):
                found.append(f"{key}: the same project twice")
            for project in listed + tool.get("base", []):
                if project not in projects:
                    found.append(f"{key}: unknown project {project}")
            for field in ("pain", "effort"):
                if tool.get(field) not in range(1, 6):
                    found.append(f"{key}: {field} must be 1 to 5")
            if tool.get("do", "build") not in ACTIONS[1:]:
                found.append(f"{key}: do must be {', '.join(ACTIONS[1:])}")
            if tool.get("do", "build") != "build" and not tool.get("base"):
                found.append(f"{key}: {tool['do']} needs a base")
            if bool(tool.get("first")) != bool(tool.get("why")):
                found.append(f"{key}: first and why go together")
            if not makers.get(key) or not all(url.startswith("https://") for url in makers[key]):
                found.append(f"{key}: needs its maker's page in data/pages.toml, as an https address")
            if tool.get("short", True) is not True:
                found.append(f"{key}: short is true or left out")
            if "short" in tool and not (tool.get("note") and tool.get("source")):
                found.append(f"{key}: short needs a note and a source")
            if not tool.get("source", "https://").startswith("https://"):
                found.append(f"{key}: source must be an https address")
            unknown = set(tool) - {"name", "pain", "effort", *FITS, "note", "source", "short",
                                   "asked", "do", "base", "first", "why"}
            if unknown:
                found.append(f"{key}: unknown field {', '.join(sorted(unknown))}")
    used = {p for g in tools.values() for t in g["tools"].values()
            for fit in FITS for p in t.get(fit, [])}
    listed = agents.entries(helpers)
    found += [f"{key}: project not used by any tool" for key in projects if key not in used and key not in listed]
    return found + agents.problems(helpers, projects, used)


def unchecked(projects, checks):
    """Listed projects without a security check. scripts/vet/vet.py writes data/checks.json."""
    return [f"{key}: no security check yet, see docs/safety.md" for key in projects if key not in checks]


def catalogue():
    projects, tools, overrides, facts, makers = load()
    helpers = agents.load()
    issues = problems(projects, tools, overrides, facts, makers, helpers)
    if issues:
        sys.exit("\n".join(issues))
    described = describe(projects, overrides, facts)
    gone = retire(tools, described, helpers)
    described = {key: project | {"retired": gone.get(key, [])} for key, project in described.items()}
    rows = [assess(key, tool, category, described)
            for category, group in tools.items() for key, tool in group["tools"].items()]
    return described, {key: group["title"] for key, group in tools.items()}, rows


SCHEMA = """
CREATE TABLE category (id TEXT PRIMARY KEY, title TEXT NOT NULL);
CREATE TABLE project (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, url TEXT NOT NULL, homepage TEXT, description TEXT,
  language TEXT, licence TEXT, grade TEXT NOT NULL, health TEXT NOT NULL, stars INTEGER NOT NULL,
  last_commit TEXT, commits_year INTEGER, created TEXT NOT NULL, young INTEGER NOT NULL,
  archived INTEGER NOT NULL, people INTEGER, why TEXT, source TEXT, fetched TEXT NOT NULL);
CREATE TABLE runs_on (
  project TEXT NOT NULL REFERENCES project(id), place TEXT NOT NULL, PRIMARY KEY (project, place));
CREATE TABLE tool (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL REFERENCES category(id),
  status TEXT NOT NULL, action TEXT NOT NULL, today TEXT REFERENCES project(id),
  pain INTEGER NOT NULL, effort INTEGER NOT NULL, asked INTEGER NOT NULL, score INTEGER NOT NULL,
  place INTEGER, first INTEGER, note TEXT, why TEXT, source TEXT);
CREATE TABLE alternative (
  tool TEXT NOT NULL REFERENCES tool(id), project TEXT NOT NULL REFERENCES project(id),
  fit TEXT NOT NULL, place INTEGER NOT NULL, PRIMARY KEY (tool, project));
CREATE TABLE archive (
  project TEXT NOT NULL REFERENCES project(id), tool TEXT NOT NULL REFERENCES tool(id), PRIMARY KEY (project, tool));
CREATE TABLE agent_tool (
  project TEXT PRIMARY KEY REFERENCES project(id), kind TEXT NOT NULL, topic TEXT NOT NULL, does TEXT NOT NULL, needs TEXT);
CREATE TABLE agent_way (
  project TEXT NOT NULL REFERENCES project(id), name TEXT NOT NULL, address TEXT NOT NULL, PRIMARY KEY (project, address));
CREATE TABLE start_from (
  tool TEXT NOT NULL REFERENCES tool(id), project TEXT NOT NULL REFERENCES project(id),
  PRIMARY KEY (tool, project));
"""


def write_database(path, projects, categories, rows):
    path.unlink(missing_ok=True)
    places = {tool["id"]: place for place, tool in enumerate(sort_queue(rows), 1)}
    db = sqlite3.connect(path)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO category VALUES (?, ?)", categories.items())
    db.executemany(f"INSERT INTO project VALUES ({', '.join('?' * 19)})", [
        [p[k] for k in ("id", "name", "url", "homepage", "description", "language", "licence",
                        "grade", "health", "stars", "last_commit", "commits_year", "created",
                        "young", "archived", "people", "why", "source", "fetched")] for p in projects.values()])
    db.executemany("INSERT INTO runs_on VALUES (?, ?)",
                   [(p["id"], place) for p in projects.values() for place in p["places"]])
    for t in rows:
        db.execute(f"INSERT INTO tool VALUES ({', '.join('?' * 15)})", [
            t["id"], t["name"], t["category"], t["status"], t["action"], t["today"], t["pain"],
            t["effort"], t["asked"], t["score"], places.get(t["id"]), t["first"], t["note"],
            t["why"], t["source"]])
        db.executemany("INSERT INTO alternative VALUES (?, ?, ?, ?)", [
            (t["id"], p, fit, place) for place, (p, fit) in enumerate(t["matches"], 1)])
        db.executemany("INSERT INTO start_from VALUES (?, ?)", [(t["id"], p) for p in t["base"]])
    db.executemany("INSERT INTO archive VALUES (?, ?)", [(p["id"], tool) for p in projects.values() for tool in p["retired"]])
    helpers = agents.load()
    db.executemany("INSERT INTO agent_tool VALUES (?, ?, ?, ?, ?)", [
        (key, entry["kind"], entry["group"], entry["does"], entry.get("needs")) for key, entry in agents.entries(helpers).items()])
    db.executemany("INSERT INTO agent_way VALUES (?, ?, ?)", [
        (key, name, address) for key, found in agents.ways(helpers, projects).items() for name, address in found])
    db.commit()
    db.close()


def link(project):
    return f"[{project['name']}]({project['url']})"


def tag(project):
    """What to know about a project before relying on it, in a word or two."""
    words = {"open-core": "paid parts", "restricted": "not open source"}
    found = [words[project["grade"]]] if project["grade"] in words else []
    if project["health"] != "active":
        found.append("quiet" if project["health"] == "quiet" else "stopped")
    if project["young"]:
        found.append("new")
    return f" ({', '.join(found)})" if found else ""


def creative(project):
    """True for a Creative Commons licence that counts as open. It gets an asterisk: it isn't made for software."""
    return project["grade"] == "clean" and (project["licence"] or "").startswith("CC")


def remark(tool):
    source = f" ([source]({tool['source']}))" if tool["source"] else ""
    return tool["note"] and tool["note"] + source


def table(headings, rows):
    lines = ["| " + " | ".join(headings) + " |", "|" + " --- |" * len(headings)]
    lines += ["| " + " | ".join(str(cell or "") for cell in row) + " |" for row in rows]
    return "\n".join(lines)


def catalogue_page(projects, categories, rows):
    counts = {status: sum(t["status"] == status for t in rows) for status in STATUS}
    out = [GENERATED, "# Paid tools and their open alternatives", "",
           f"{len(rows)} paid tools, checked against {len({p for t in rows for p, _ in t['matches']})} open projects.", "",
           table(["Status", "Tools", "Meaning"],
                 [(STATUS[s], n, MEANING[s]) for s, n in counts.items() if n]), "",
           "[method.md](method.md) explains how this is worked out and what nobody has tested.",
           "[build-list.md](build-list.md) says what openclone should do about each gap.", "",
           "Notes beside a project: *new* is under a year old, *quiet* had fewer than "
           f"{ACTIVE_COMMITS} commits in a year, *stopped* had none, *paid parts* and *not open "
           "source* are about the licence. An asterisk marks a Creative Commons licence: anyone may use, "
           "change and sell the work, but it isn't made for software. *Runs on* is about the project to try "
           "first.", ""]
    for category, title in categories.items():
        body = []
        for tool in (t for t in rows if t["category"] == category):
            today = tool["today"] and projects[tool["today"]]
            others = [link(projects[p]) + "\\*" * creative(projects[p]) + tag(projects[p]) for p, _ in tool["matches"]
                      if p != tool["today"]]
            body.append((f"**{tool['name']}**", STATUS[tool["status"]],
                         today and link(today) + tag(today), today and today["licence"] + "\\*" * creative(today),
                         today and ", ".join(PLACES[place] for place in today["places"]),
                         ", ".join(others), remark(tool)))
        out += [f"## {title}", "",
                table(["Paid tool", "Status", "Try first", "Licence", "Runs on", "Others", "Note"], body), ""]
    names = {t["id"]: t["name"] for t in rows}
    out += ["## Archive", "", "Nobody works on these any more, and another project on the list does the whole job. One comes back by "
            "itself when work starts again. [method.md](method.md#the-archive) has the rule.", "",
            table(["Project", "Stood in for", "Last commit", "Licence"],
                  [(link(p), ", ".join(names[tool] for tool in p["retired"]), p["last_commit"], p["licence"]) for p in archive.stopped(projects)]), ""]
    return "\n".join(out)


def build_page(projects, rows):
    out = [GENERATED, "# What openclone should do", "",
           "Each list runs from the most worth doing to the least. The score is pain x (6 - "
           "effort), plus 5 if someone asked for it. Pain and effort are judgements from 1 to 5.", "",
           "## Start here", ""]
    first = sorted((t for t in rows if t["first"]), key=lambda t: t["first"])
    out += [f"{t['first']}. **{t['name']}** ({t['action']}). {t['why']}" for t in first] + [""]
    for action, (title, text) in PLANS.items():
        body = []
        for tool in (t for t in sort_queue(rows) if t["action"] == action):
            start = [projects[p] for p in tool["base"]]
            body.append((f"**{tool['name']}**", tool["score"], tool["pain"], tool["effort"],
                         ", ".join(link(p) + tag(p) for p in start), remark(tool)))
        out += [f"## {title}", "", text, "",
                table(["Paid tool", "Score", "Pain", "Effort", "Start from", "Note"], body), ""]
    out += ["## Open projects short of people", "",
            "Open throughout and useful to a tool in the catalogue, but archived, or with fewer than "
            f"{ACTIVE_COMMITS} commits in the last year on any branch. Some are simply finished. Ask "
            "the owners before taking anything over.", ""]
    uses = {}
    for tool in rows:
        for project, _ in tool["matches"]:
            uses.setdefault(project, []).append(tool["name"])
    tired = sorted((p for p in projects.values() if p["id"] in uses
                    and p["grade"] == "clean" and p["health"] != "active"), key=lambda p: -p["stars"])
    out += [table(["Project", "Last commit", "Commits in a year", "Archived", "Stars", "Useful for"],
                  [(link(p), p["last_commit"], p["commits_year"] or "0", p["archived"] and "yes",
                    f"{p['stars']:,}", ", ".join(uses[p["id"]])) for p in tired]), ""]
    return "\n".join(out)


def site(projects, categories, rows):
    """Every page of openclone.sh, by the file it goes in."""
    helpers, queue = agents.load(), sort_queue(rows)
    return {**webpage.site(projects, categories, rows, queue, tag, creative, PLACES, agents.ways(helpers, projects)), **blog.pages(projects, rows, tag, PLACES),
            webpage.PUBLIC / "agents" / "index.html": agents.page(helpers, projects, rows, tag),
            webpage.PUBLIC / "gaps" / "index.html": gaps.page(helpers, projects, categories, rows, queue, tag),
            webpage.PUBLIC / "archive" / "index.html": archive.page(projects, rows),
            webpage.PUBLIC / "clone" / "index.html": cloned.page(),
            machine.FILE: machine.page(projects, categories, rows)}


def pages(projects, categories, rows):
    return {DOCS / "catalogue.md": catalogue_page(projects, categories, rows),
            DOCS / "build-list.md": build_page(projects, rows), **site(projects, categories, rows)}


def main(command):
    projects, categories, rows = catalogue()
    wanted = pages(projects, categories, rows)
    if command == "build":
        write_database(DATA / "openclone.db", projects, categories, rows)
        for path, text in wanted.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
    else:
        stale = [str(path.relative_to(ROOT)) for path, text in wanted.items()
                 if not path.exists() or path.read_text() != text]
        if stale:
            sys.exit(f"out of date: {', '.join(stale)}. Run python3 scripts/catalogue.py build")
        if missing := unchecked(projects, json.loads((DATA / "checks.json").read_text())):
            sys.exit("\n".join(missing))
    print(f"{len(rows)} paid tools, {len(projects)} projects, {len(archive.stopped(projects))} of them in the archive")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("build", "check"):
        sys.exit(__doc__)
    main(sys.argv[1])
