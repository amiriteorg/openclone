"""Write the openclone.sh page from the catalogue. catalogue.py calls this."""

import datetime
import pathlib
import re
import string
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DRAWINGS = ROOT / "brand" / "drawings"
OUTPUT = SITE / "public" / "index.html"
# The site shows three states, which is what a reader can take in. The catalogue page keeps all seven.
STATES = {"covered": ("Covered", "open, looked after, over a year old"),
          "almost": ("Almost covered", "open, but new, short of a main part, or hardly looked after"),
          "missing": ("Missing", "nothing open does the whole job")}
STATE_OF = {"exists": "covered", "behind": "almost", "young": "almost", "at-risk": "almost",
            "open-core": "missing", "partial": "missing", "none": "missing"}
WHY = {"behind": "lacks a main part", "young": "new or unfinished", "at-risk": "hardly looked after"}
DONE = {"covered": 1, "almost": .5, "missing": 0}  # how much of one tool's own picture is drawn
PLAN = {"build": "Build it", "fork": "Fork", "maintain": "Maintain", "help": "Help"}
MEANING = {"build": "Nothing open does the whole job.",
           "fork": "The best project is open except for paid parts.",
           "maintain": "It is good and open, and its owners have stopped or slowed down.",
           "help": "Someone is already building it, or has built it and it falls short."}
# The names under the chart, where the full ones don't fit.
SHORT = {"office": "Office", "notes": "Notes", "communication": "Email", "marketing": "Web",
         "projects": "Tasks", "design": "Design", "threed": "3D", "cad": "CAD", "factory": "Factory",
         "video": "Video", "audio": "Audio", "development": "Code", "hosting": "Hosting", "ai": "AI",
         "business": "Business", "trades": "Trades", "learning": "Schools", "science": "Science",
         "files": "Files", "security": "Security", "desktop": "Desktop", "bundled": "Devices",
         "personal": "Personal", "games": "Games", "simulation": "Sims", "data": "Data",
         "platforms": "Systems", "smarthome": "Home", "vr": "VR", "robots": "Robots",
         "electronics": "Circuits", "biology": "Biology", "space": "Space", "gadgets": "Gadgets"}
# One dot for each paid tool. The states differ in form, so none depends on colour. app.js draws the same.
MARKS = {"covered": '<circle cx="8" cy="8" r="5"/>',
         "almost": '<path d="M8 3a5 5 0 0 0 0 10Z"/><circle cx="8" cy="8" r="4.4" class="ring"/>',
         "missing": '<circle cx="8" cy="8" r="4.4" class="ring"/>'}
WHERE = {"mac": "on Mac", "windows": "on Windows", "linux": "on Linux", "ios": "on iOS", "android": "on Android",
         "vr": "in VR", "web": "in the browser", "device": "as a device or system of its own"}
LINES = 'fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"'
START = "photoshop"  # the tool that is open when the page loads
TRIED = {file.parent.name for file in (ROOT / "tried").glob("*/results.toml")}  # scripts/try/page.py writes their pages


def link(project, more=""):
    if not project["url"].startswith("https://"):
        raise ValueError(f"{project['id']}: not an https link")
    return f'<a href="{escape(project["url"])}"{more}>{escape(project["name"])}</a>'


def choice(project):
    """A link the platform filter can dim."""
    return link(project, f' data-on="{" ".join(project["places"])}"')


def listing(words):
    return " and ".join([", ".join(words[:-1]), words[-1]] if len(words) > 1 else words)


def runs(places, names):
    """Where a project runs, as a sentence."""
    systems = [names[place] for place in places if place not in ("web", "device")]
    where = systems + ["the browser"] * ("web" in places)
    if "device" in places:
        return "Its own device or system" + (f", with software for {listing(where)}" if where else "")
    return "Runs " + (f"on {listing(where)}" if systems else "in the browser")


def shapes(names):
    """What the page draws with: one mark for each state and each picture named."""
    marks = [f'<g id="s-{state}">{drawn}</g>' for state, drawn in MARKS.items()]
    pictures = []
    for key in names:
        # The first path has the outlines, the second the detail. The style sheet sets how heavy they are.
        heavy, fine = re.findall(r' d="([^"]+)"', (DRAWINGS / f"{key}.svg").read_text())
        pictures.append(f'<g id="d-{key}" {LINES}><path class="heavy" d="{heavy}"/>'
                        f'<path class="fine" d="{fine}"/></g>')
    return "\n".join(marks + pictures)


def mark(state):
    return f'<svg class="mark {state}" viewBox="0 0 16 16" aria-hidden="true"><use href="#s-{state}"/></svg>'


def picture(tool):
    """A tool we start with can have its own picture. The rest use their category's."""
    return tool["id"] if (DRAWINGS / f"{tool['id']}.svg").exists() else tool["category"]


def said(tool):
    label = STATES[STATE_OF[tool["status"]]][0]
    return f"{label}: {WHY[tool['status']]}" if tool["status"] in WHY else label


def drawing(key, share):
    """A picture: lines as far as the share that is covered, dots for the rest."""
    edge = round(20 + 160 * share)  # the pictures reach from 20 to 180 on a sheet 200 wide
    use = f'<use href="#d-{key}"/>'
    return (f'<svg class="drawing" viewBox="0 0 200 140" data-edge="{edge}" aria-hidden="true">'
            f'<g class="dots">{use}</g>'
            f'<svg width="{edge}" height="140" viewBox="0 0 {edge} 140">{use}</svg>'
            f'<path class="lamp" d="M{edge} 4V136"/></svg>')


def share(tools):
    return sum(t["status"] == "exists" for t in tools) / len(tools)


def plan(tool, projects):
    if tool["action"] == "use":
        return ""
    base = " and ".join(link(projects[p]) for p in tool["base"])
    if tool["action"] == "build":
        return PLAN["build"] + (f", starting from {base}" if base else "")
    return f"{PLAN[tool['action']]} {base}"


def starred(project):
    return ('<a class="star" href="#creative-commons" aria-label="About this licence" '
            'title="A Creative Commons licence">*</a>') if project["creative"] else ""


def answer(tool, projects, tag):
    """What to use instead, and what is wrong with it."""
    names = [p for p, _ in tool["matches"]]
    first = tool["today"] or (names[0] if names else None)
    text = []
    if first:
        lead = "Closest:" if STATE_OF[tool["status"]] == "missing" else "Try"
        about = escape(tag(projects[first]))
        text.append(f"{lead} {choice(projects[first])}{about}, {escape(projects[first]['licence'])}"
                    f"{starred(projects[first])}. {projects[first]['runs']}")
    others = [choice(projects[p]) + starred(projects[p]) + escape(tag(projects[p])) for p in names if p != first]
    if others:
        text.append("Also " + ", ".join(others))
    if plan(tool, projects):
        text.append("Our plan: " + plan(tool, projects))
    if tool["id"] in TRIED:
        text.append(f'<a href="/{tool["id"]}/">See ten of its jobs done in open programs</a>')
    lines = "".join(f"<p>{line}</p>" for line in text)
    proof = f' <a href="{escape(tool["source"])}">Source</a>' if tool["source"] else ""
    note = f'<p class="note">{escape(tool["note"])}{proof}</p>' if tool["note"] else ""
    return f"<div>{note}{lines}</div>"


def row(tool, projects, tag):
    state = STATE_OF[tool["status"]]
    return (f'<li id="{tool["id"]}" data-state="{state}" data-on="{" ".join(tool["places"])}">{mark(state)}<h3>{escape(tool["name"])}</h3>'
            f'<span class="state">{said(tool)}</span>{answer(tool, projects, tag)}</li>')


def gaps(tools):
    names = [escape(t["name"]) for t in sorted(tools, key=lambda t: -t["pain"])
             if STATE_OF[t["status"]] == "missing"]
    if not names:
        return "Nothing is missing"
    more = f", and {len(names) - 2} more" if len(names) > 2 else ""
    return "Missing: " + ", ".join(names[:2]) + more


def group(key, title, tools, projects, tag):
    exist = sum(t["status"] == "exists" for t in tools)
    rows = "\n".join(row(t, projects, tag) for t in tools)
    return (f'<details data-short="{SHORT[key]}"><summary><span class="count">{exist} of {len(tools)}</span>'
            f"{drawing(key, share(tools))}<h2>{escape(title)}</h2>"
            f'<span class="gaps">{gaps(tools)}</span></summary>\n<ul>\n{rows}\n</ul></details>')


def picked(tool, title, tools, projects, tag):
    state = STATE_OF[tool["status"]]
    return (f'<div class="figure">{drawing(tool["category"], share(tools))}</div>\n'
            f'<div class="about"><p class="where">{mark(state)}{said(tool)} '
            f"<span>{escape(title)}</span></p>\n<h2>{escape(tool['name'])}</h2>\n"
            f"{answer(tool, projects, tag)}\n"
            '<p class="step" hidden><button type="button" aria-label="Previous tool">'
            '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M10 3 5 8l5 5"/></svg></button>'
            '<button type="button" aria-label="Next tool">'
            '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="m6 3 5 5-5 5"/></svg></button></p></div>')


def render(projects, categories, rows, queue, tag, creative, names):
    """queue is every tool with work to do, best first. tag says what to know about a project, creative whether its
    licence is a Creative Commons one, and names has the places a project can run."""
    projects = {key: p | {"creative": creative(p), "runs": runs(p["places"], names)} for key, p in projects.items()}
    counts = {state: sum(STATE_OF[t["status"]] == state for t in rows) for state in STATES}
    inside = {key: [t for t in rows if t["category"] == key] for key in categories}
    order = sorted(categories, key=lambda key: -share(inside[key]))  # best covered first
    groups = [group(key, categories[key], inside[key], projects, tag) for key in order]
    starts = sorted((t for t in rows if t["first"]), key=lambda t: t["first"])
    first = [f"<li>{drawing(picture(t), DONE[STATE_OF[t['status']]])}<h3>{escape(t['name'])}</h3>"
             f"<p>{plan(t, projects)}</p><p>{escape(t['why'])}</p></li>" for t in starts]
    after = []
    for action, label in PLAN.items():
        tools = [t for t in queue if t["action"] == action]
        top = "; ".join([escape(t["name"]) for t in tools if not t["first"]][:2])
        after.append(f"<div><dt>{label.split()[0]} <span>{len(tools)}</span></dt>"
                     f"<dd>{MEANING[action]}</dd><dd>Top of the list: {top}</dd></div>")
    filters = [f'<button type="button" data-state="{state}" data-about="{meaning}" aria-pressed="false">'
               f"{mark(state)}{label} <span>{counts[state]}</span></button>"
               for state, (label, meaning) in STATES.items()]
    places = [f'<option value="{place}" data-about="{WHERE[place]}">{name}</option>' for place, name in names.items()]
    start = next(t for t in rows if t["id"] == START)
    checked = datetime.date.fromisoformat(max(p["fetched"] for p in projects.values()))
    template = string.Template((SITE / "template.html").read_text())
    return template.substitute(
        tools=len(rows), projects=f"{len(projects):,}", covered=counts["covered"],
        checked=f"{checked.day} {checked:%B %Y}", shapes=shapes(dict.fromkeys([*categories, *map(picture, starts)])),
        filters="\n".join(filters), places="\n".join(places),
        pick=picked(start, categories[start["category"]], inside[start["category"]], projects, tag),
        groups="\n".join(groups), first="\n".join(first), after="\n".join(after))
