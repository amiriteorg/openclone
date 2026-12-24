"""Write the openclone.sh page from the catalogue. catalogue.py calls this."""

import datetime
import pathlib
import re
import string
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
TOOLS = ROOT / "brand" / "tools"
OUTPUT = SITE / "public" / "index.html"
# The site shows one kind of "missing". The catalogue page keeps the reasons apart.
STATES = {"exists": ("Exists", "open, looked after, over a year old"),
          "behind": ("Falls short", "open, but lacks a main part"),
          "new": ("New", "under a year old, or unfinished"),
          "people": ("Needs people", "good, but hardly looked after"),
          "missing": ("Missing", "nothing open does the whole job")}
STATE_OF = {"exists": "exists", "behind": "behind", "young": "new", "at-risk": "people",
            "open-core": "missing", "partial": "missing", "none": "missing"}
PLAN = {"build": "Build it", "fork": "Fork", "maintain": "Maintain", "help": "Help"}
# The shape each category hangs on the board: a file in brand/tools.
SHAPES = {"office": "scissors", "notes": "pencil", "communication": "handset", "marketing": "roller",
          "projects": "level", "design": "brush", "threed": "mallet", "cad": "set-square",
          "factory": "caliper", "video": "clapper", "audio": "tuning-fork",
          "development": "screwdriver", "hosting": "pliers", "ai": "magnet", "business": "hammer",
          "trades": "spanner", "learning": "ruler", "science": "dividers", "files": "file",
          "security": "padlock", "desktop": "lens", "bundled": "plug", "personal": "trowel"}


def link(project):
    if not project["url"].startswith("https://"):
        raise ValueError(f"{project['id']}: not an https link")
    return f'<a href="{escape(project["url"])}">{escape(project["name"])}</a>'


def symbol(name):
    drawn = re.search(r' d="([^"]+)"', (TOOLS / f"{name}.svg").read_text())[1]
    return (f'<symbol id="t-{name}" viewBox="0 0 48 48"><path fill-rule="evenodd" d="{drawn}"/>'
            "</symbol>")


def shape(name, state):
    use = f'<use href="#t-{name}"/>'
    return (f'<svg class="tool {state}" viewBox="0 0 48 48" aria-hidden="true">'
            f'{use}{use if state == "behind" else ""}</svg>')


def plan(tool, projects):
    if tool["action"] == "use":
        return ""
    base = " and ".join(link(projects[p]) for p in tool["base"])
    if tool["action"] == "build":
        return PLAN["build"] + (f", starting from {base}" if base else "")
    return f"{PLAN[tool['action']]} {base}"


def row(tool, projects, tag):
    state = STATE_OF[tool["status"]]
    names = [p for p, _ in tool["matches"]]
    first = tool["today"] or (names[0] if names else None)
    text = []
    if first:
        lead = "Closest:" if state == "missing" else "Try"
        about = escape(tag(projects[first]))
        text.append(f"{lead} {link(projects[first])}{about}, {escape(projects[first]['licence'])}")
    others = [link(projects[p]) + escape(tag(projects[p])) for p in names if p != first]
    if others:
        text.append("Also " + ", ".join(others))
    if plan(tool, projects):
        text.append("Our plan: " + plan(tool, projects))
    lines = "".join(f"<p>{line}</p>" for line in text)
    proof = f' <a href="{escape(tool["source"])}">Source</a>' if tool["source"] else ""
    note = f'<p class="note">{escape(tool["note"])}{proof}</p>' if tool["note"] else ""
    return (f'<li id="{tool["id"]}" data-state="{state}">{shape(SHAPES[tool["category"]], state)}'
            f'<h3>{escape(tool["name"])}</h3>'
            f'<span class="state">{STATES[state][0]}</span><div>{note}{lines}</div></li>')


def peg(tool):
    state = STATE_OF[tool["status"]]
    return (f'<a href="#{tool["id"]}" tabindex="-1" data-name="{escape(tool["name"])}">'
            f'{shape(SHAPES[tool["category"]], state)}</a>')


def group(key, title, tools, projects, tag):
    exist = sum(t["status"] == "exists" for t in tools)
    rows = "\n".join(row(t, projects, tag) for t in tools)
    return (f'<details><summary>{shape(SHAPES[key], "exists")}<h2>{escape(title)}</h2>'
            f'<span class="count">{exist} of {len(tools)} exist</span></summary>\n'
            f"<ul>\n{rows}\n</ul></details>")


def render(projects, categories, rows, queue, tag):
    """queue is every tool with work to do, best first. tag says what to know about a project."""
    counts = {state: sum(STATE_OF[t["status"]] == state for t in rows) for state in STATES}
    order = {state: place for place, state in enumerate(STATES)}
    inside = {key: [t for t in rows if t["category"] == key] for key in categories}
    board = "".join(peg(t) for key in categories
                    for t in sorted(inside[key], key=lambda t: order[STATE_OF[t["status"]]]))
    groups = [group(key, title, inside[key], projects, tag) for key, title in categories.items()]
    first = [f"<li>{shape(SHAPES[t['category']], STATE_OF[t['status']])}<h3>{escape(t['name'])}</h3>"
             f"<p>{plan(t, projects)}. {escape(t['why'])}</p></li>"
             for t in sorted((t for t in rows if t["first"]), key=lambda t: t["first"])]
    after = []
    for action, label in PLAN.items():
        tools = [t for t in queue if t["action"] == action]
        names = "; ".join([escape(t["name"]) for t in tools if not t["first"]][:4])
        after.append(f"<div><dt>{label.split()[0]}</dt><dd>{names}</dd>"
                     f"<dd>{len(tools)} in all</dd></div>")
    filters = [f'<button type="button" data-state="{state}" aria-pressed="false">'
               f'{shape("spanner", state)}{label} <span>{counts[state]}</span>'
               f"<small>{meaning}</small></button>" for state, (label, meaning) in STATES.items()]
    checked = datetime.date.fromisoformat(max(p["fetched"] for p in projects.values()))
    template = string.Template((SITE / "template.html").read_text())
    return template.substitute(
        tools=len(rows), projects=f"{len(projects):,}", exists=counts["exists"], board=board,
        shapes="\n".join(symbol(name) for name in SHAPES.values()),
        checked=f"{checked.day} {checked:%B %Y}", filters="\n".join(filters),
        groups="\n".join(groups), first="\n".join(first), after="\n".join(after))
