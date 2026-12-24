"""Write the openclone.sh page from the catalogue. catalogue.py calls this."""

import datetime
import pathlib
import string
from html import escape

SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
OUTPUT = SITE / "public" / "index.html"
# The site shows one kind of "missing". The catalogue page keeps the reasons apart.
STATES = {"exists": "Exists", "behind": "Falls short", "new": "New", "people": "Needs people",
          "missing": "Missing"}
STATE_OF = {"exists": "exists", "behind": "behind", "young": "new", "at-risk": "people",
            "open-core": "missing", "partial": "missing", "none": "missing"}
PLAN = {"build": "Build it", "fork": "Fork", "maintain": "Maintain", "help": "Help"}


def link(project):
    if not project["url"].startswith("https://"):
        raise ValueError(f"{project['id']}: not an https link")
    return f'<a href="{escape(project["url"])}">{escape(project["name"])}</a>'


def ring(state, title=None):
    shape = "missing" if state == "missing" else "open"
    inside = f"<title>{escape(title)}</title>" if title else ""
    return (f'<svg class="ring {state}" viewBox="0 0 20 20" aria-hidden="true">{inside}'
            f'<use href="#{shape}"/></svg>')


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
    return (f'<li data-state="{state}">{ring(state)}<h3>{escape(tool["name"])}</h3>'
            f'<span class="state">{STATES[state]}</span><div>{lines}{note}</div></li>')


def group(title, tools, projects, tag):
    rings = "".join(ring(STATE_OF[t["status"]], f"{t['name']}: {STATES[STATE_OF[t['status']]]}")
                    for t in sorted(tools, key=lambda t: list(STATES).index(STATE_OF[t["status"]])))
    exist = sum(t["status"] == "exists" for t in tools)
    rows = "\n".join(row(t, projects, tag) for t in tools)
    return (f'<details><summary><h2>{escape(title)}</h2>'
            f'<span class="rings" aria-hidden="true">{rings}</span>'
            f'<span class="count">{exist} of {len(tools)} exist</span></summary>\n'
            f"<ul>\n{rows}\n</ul></details>")


def render(projects, categories, rows, queue, tag):
    """queue is every tool with work to do, best first. tag says what to know about a project."""
    counts = {state: sum(STATE_OF[t["status"]] == state for t in rows) for state in STATES}
    groups = [group(title, [t for t in rows if t["category"] == key], projects, tag)
              for key, title in categories.items()]
    first = [f"<li><h3>{escape(t['name'])}</h3><p>{plan(t, projects)}. {escape(t['why'])}</p></li>"
             for t in sorted((t for t in rows if t["first"]), key=lambda t: t["first"])]
    after = []
    for action, label in PLAN.items():
        tools = [t for t in queue if t["action"] == action]
        names = "; ".join([escape(t["name"]) for t in tools if not t["first"]][:4])
        after.append(f"<div><dt>{label.split()[0]}</dt><dd>{names}</dd>"
                     f"<dd>{len(tools)} in all</dd></div>")
    filters = [f'<button type="button" data-state="{state}" aria-pressed="false">{ring(state)}'
               f"{label} <span>{counts[state]}</span></button>" for state, label in STATES.items()]
    checked = datetime.date.fromisoformat(max(p["fetched"] for p in projects.values()))
    template = string.Template((SITE / "template.html").read_text())
    return template.substitute(
        tools=len(rows), projects=len(projects), exists=counts["exists"],
        checked=f"{checked.day} {checked:%B %Y}", filters="\n".join(filters),
        groups="\n".join(groups), first="\n".join(first), after="\n".join(after))
