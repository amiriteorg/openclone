"""Write the pages of openclone.sh from the catalogue. catalogue.py calls this."""

import datetime
import pathlib
import re
import string
import tomllib
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DRAWINGS = ROOT / "brand" / "drawings"
PUBLIC = SITE / "public"
ADDRESS = "https://openclone.sh/"
NEWS = ROOT / "data" / "news.toml"
TOOLMAKER = "https://github.com/storytold/"  # they make Craft Anything, which we build with, and projects on the list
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
# The address of a field's page is its id, unless that says little. Search engines know these addresses, so keep them.
SLUGS = {"threed": "3d", "bundled": "built-in-apps", "platforms": "operating-systems", "smarthome": "smart-home",
         "trades": "clinics-and-trades"}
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


def tried(tools):
    """The tools whose jobs were done in open programs, each with a link to what came out."""
    return listing([f'<a href="/{t["id"]}/">{escape(t["name"])}</a>' for t in tools if t["id"] in TRIED])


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


def path(key):
    return f"/{SLUGS.get(key, key)}/"


def group(key, title, tools, projects, tag):
    exist = sum(t["status"] == "exists" for t in tools)
    rows = "\n".join(row(t, projects, tag) for t in tools)
    alone = f'<a class="alone" href="{path(key)}">Open this list on its own page</a>'
    return (f'<details data-short="{SHORT[key]}"><summary><span class="count">{exist} of {len(tools)}</span>'
            f"{drawing(key, share(tools))}<h2>{escape(title)}</h2>"
            f'<span class="gaps">{gaps(tools)}</span></summary>\n<ul>\n{rows}\n</ul>\n{alone}</details>')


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


def day(date):
    date = datetime.date.fromisoformat(date)
    return f"{date.day} {date:%B %Y}"


def fill(name, **values):
    return string.Template((SITE / name).read_text()).substitute(values)


def summary(tools):
    """How far a field is covered, in words."""
    counts = {state: sum(STATE_OF[t["status"]] == state for t in tools) for state in STATES}
    text = (f"{counts['covered']} of these {len(tools)} paid tools {'has' if counts['covered'] == 1 else 'have'} an open "
            "source alternative that does the job.")
    more = []
    if counts["almost"]:
        more.append(f"{counts['almost']} more {'has' if counts['almost'] == 1 else 'have'} one that is new, falls short "
                    "or is hardly looked after")
    if counts["missing"]:
        more.append(f"{counts['missing']} {'has' if counts['missing'] == 1 else 'have'} nothing open that does it all")
    return text + (f" {', and '.join(more)}." if more else "")


def field(key, categories, inside, projects, tag):
    """One category on a page of its own, which a search engine can find."""
    tools = inside[key]
    used = [projects[p] for t in tools for p, _ in t["matches"]]
    read = [p["fetched"] for p in used]
    star = "* A Creative Commons licence. Anyone may use, change and sell the work, but it isn't made for software."
    others = [f'<li><a href="{path(k)}">{escape(title)}</a> <span>{sum(t["status"] == "exists" for t in inside[k])} of '
              f"{len(inside[k])}</span></li>" for k, title in categories.items() if k != key]
    # People search for one product, so a title takes the first of "SolidWorks and Fusion".
    names = [re.split(", | and ", t["name"])[0] for t in sorted(tools, key=lambda t: -t["pain"]) if "(" not in t["name"]]
    return fill("field.html", title=escape(f"Open source alternatives to {', '.join(names[:3])} and more"),
                heading=escape(categories[key]), summary=summary(tools),
                address=ADDRESS.rstrip("/") + path(key), shapes=shapes([key]), drawing=drawing(key, share(tools)),
                rows="\n".join(row(t, projects, tag) for t in tools), since=day(min(read)), checked=day(max(read)),
                creative=f'<p id="creative-commons">{star}</p>' if any(p["creative"] for p in used) else "",
                others="\n".join(others))


def sitemap(categories, changed):
    pages = ["/", "/about/", *(f"/{tool}/" for tool in sorted(TRIED)), *map(path, categories)]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"<url><loc>{ADDRESS.rstrip('/')}{page}</loc><lastmod>{changed}</lastmod></url>\n" for page in pages)
            + "</urlset>\n")


def feed(news):
    """What is new, for people who follow the site in a feed reader. The newest comes first."""
    if len({item["id"] for item in news}) < len(news) or any(a["day"] < b["day"] for a, b in zip(news, news[1:])):
        raise ValueError("data/news.toml: an id is used twice, or the newest isn't first")
    entries = []
    for item in news:
        if not item["link"].startswith("https://"):
            raise ValueError(f"{item['id']}: not an https link")
        # Readers know an entry by its id, so changing one shows the entry to everybody again.
        entries.append(f"<entry><id>tag:openclone.sh,{item['day']}:{escape(item['id'])}</id><title>{escape(item['title'])}</title>"
                       f"<updated>{item['day']}T00:00:00Z</updated><link href=\"{escape(item['link'])}\"/>"
                       f"<summary>{escape(item['text'])}</summary></entry>\n")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">\n'
            f"<id>{ADDRESS}</id><title>New on openclone</title><updated>{news[0]['day']}T00:00:00Z</updated>\n"
            f'<link href="{ADDRESS}"/><link rel="self" href="{ADDRESS}feed.xml"/><author><name>Amirite</name></author>\n'
            + "".join(entries) + "</feed>\n")


def site(projects, categories, rows, queue, tag, creative, names):
    """Every page that is made from the catalogue, by the file it goes in. queue is every tool with work to do, best
    first. tag says what to know about a project, creative whether its licence is a Creative Commons one, and names has
    the places a project can run."""
    projects = {key: p | {"creative": creative(p), "runs": runs(p["places"], names)} for key, p in projects.items()}
    inside = {key: [t for t in rows if t["category"] == key] for key in categories}
    changed = max(p["fetched"] for p in projects.values())
    made = {PUBLIC / "index.html": render(projects, categories, rows, queue, tag, names),
            PUBLIC / "about" / "index.html": fill("about.html", projects=f"{len(projects):,}", checked=day(changed),
                                                    tried=tried(rows), theirs=sum(p["url"].startswith(TOOLMAKER) for p in projects.values())),
            PUBLIC / "feed.xml": feed(tomllib.loads(NEWS.read_text())["news"]),
            PUBLIC / "sitemap.xml": sitemap(categories, changed)}
    for key in categories:
        made[PUBLIC / path(key).strip("/") / "index.html"] = field(key, categories, inside, projects, tag)
    return made


def render(projects, categories, rows, queue, tag, names):
    """The front page."""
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
    return fill(
        "template.html", tried=tried(rows), tools=len(rows), projects=f"{len(projects):,}", covered=counts["covered"],
        checked=day(max(p["fetched"] for p in projects.values())), shapes=shapes(dict.fromkeys([*categories, *map(picture, starts)])),
        filters="\n".join(filters), places="\n".join(places),
        pick=picked(start, categories[start["category"]], inside[start["category"]], projects, tag),
        groups="\n".join(groups), first="\n".join(first), after="\n".join(after))
