"""Write the pages of openclone.sh from the catalogue. catalogue.py calls this."""

import datetime
import math
import pathlib
import re
import string
import tomllib
import unicodedata
import urllib.parse
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DRAWINGS = ROOT / "brand" / "drawings"
PUBLIC = SITE / "public"
ADDRESS = "https://openclone.sh/"
NEWS = ROOT / "data" / "news.toml"
SEARCH = ROOT / "data" / "search.toml"
LONGEST = 44  # letters in what a tool is, so that it stays on one line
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
# How much of the paid tool's job a project does. Our judgement, from data/tools.toml.
DOES = {"full": "The whole job", "coming": "Aims for all of it", "part": "Part of it"}
# Sentences that are about the repository and not about the software.
HOUSEKEEPING = re.compile(r"\bmirror\b|pull requests?\b|\bissue tracker\b|bugtracker|\bhiring\b|\bjoin (us|our)\b|moved to|://"
                          r"|^(see|please|visit|for more|check out)\b|\b(this|official|main|git|github|public|core)\W(\w+\W){0,2}repo(sitory)?\b", re.I)
LINES = 'fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"'
START = "photoshop"  # the tool that is open when the page loads
TRIED = {file.parent.name for file in (ROOT / "tried").glob("*/results.toml")}  # scripts/try/page.py writes their pages
ARTICLES = sorted(file.stem for file in (ROOT / "blog").glob("*.md"))  # blog.py writes their pages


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


def told(tools, search):
    """The tools with what each one is, the other words people use for it, and the unlisted tools it can stand in for."""
    known = {t["id"] for t in tools}
    if set(search["is"]) != known:
        raise ValueError(f"data/search.toml: [is] and tools.toml differ in {', '.join(sorted(set(search['is']) ^ known))}")
    for name, others in search["like"].items():
        if not others or not set(others) <= known:
            raise ValueError(f"data/search.toml: {name} leads to a tool that isn't listed")
    for key, (what, *_) in search["is"].items():
        if not what or len(what) > LONGEST:
            raise ValueError(f"data/search.toml: say what {key} is in 1 to {LONGEST} letters")
    if any("|" in word for word in [*search["like"], *(word for words in search["is"].values() for word in words)]):
        raise ValueError("data/search.toml: | separates the words on the page, so none can have one")
    return [t | {"is": search["is"][t["id"]][0], "words": search["is"][t["id"]][1:],
                 "like": [name for name, others in search["like"].items() if t["id"] in others]} for t in tools]


def about(name, text, most=150):
    """What a project says about itself, for a table. Pictures, addresses and notes about the repository are left out."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", re.sub(r":[a-z0-9_+-]+:", " ", text or ""))  # [words](address) and :rocket:
    text = "".join(c for c in text if unicodedata.category(c) not in ("So", "Sk", "Cf", "Cn", "Co", "Cs") and c != "\ufe0f")
    kept = ""
    for part in re.split(r"(?<=[.!?])\s+|\s+[•|]\s+|\s*\n\s*", text):
        said = " ".join(re.sub(r"[\s(\[–—-]*https?://\S+", " ", part).split()).strip(" -–—|•·")
        cut = "://" in part and re.search(r"(\b(of|at|from|here|see|visit|and|for|in|on|to|use|version)|\W)$", said)
        if cut or said.endswith(":") or HOUSEKEEPING.search(said) or kept and len(kept) + len(said) >= most:
            break  # what follows is seldom about the software again
        if " " in said:
            kept += (" " if kept.endswith((".", "!", "?")) else ". " if kept else "") + said
    kept = re.sub(rf"^{re.escape(name)}\s*[:|–—-]\s*", "", kept, flags=re.I)
    kept = re.sub(r"(?<!\.)\.\.(?!\.)", ".", kept).rstrip(" -+=*#")
    letters = [c for c in kept if c.isalpha()]
    if kept.casefold() in name.casefold() or not letters or sum("LATIN" in unicodedata.name(c, "") for c in letters) < .8 * len(letters):
        return ""  # our readers read English
    return kept if len(kept) <= most else kept[:most].rsplit(" ", 1)[0].rstrip(" ,.;:-–—(") + "…"


def many(number):
    """11058 as 11k. Rounded, so that a page only changes when it says something new."""
    if number < 995:
        return str(number if number < 100 else round(number, -1))
    return f"{number / 1000:.1f}".removesuffix(".0") + "k" if number < 9950 else f"{number / 1000:.0f}k"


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


def compare(tool, projects, tag, names):
    """Every open project for a tool, side by side. The one to try comes first."""
    if not tool["matches"]:
        return ""
    names = names | {"web": "browser", "device": "its own device"}
    body = []
    for key, fit in sorted(tool["matches"], key=lambda match: match[0] != tool["today"]):
        project = projects[key]
        words = about(project["name"], project["description"])
        does = "Most of it" if fit == "full" and tool["status"] == "behind" else DOES[fit]
        cells = {"Does": does, "Runs on": ", ".join(names[place] for place in project["places"]),
                 "Licence": project["licence"] or "see its page",
                 "Last change": month(project["last_commit"]), "Stars": many(project["stars"])}
        cells["Runs on"] = cells["Runs on"][0].upper() + cells["Runs on"][1:]
        body.append(f'<tr><th scope="row">{link(project)}{starred(project)}{escape(tag(project))}'
                    + (f"<small>{escape(words)}</small>" if words else "") + "</th>"
                    + "".join(f'<td data-is="{name}">{escape(cell)}</td>' for name, cell in cells.items()) + "</tr>")
    head = "".join(f'<th scope="col">{name}</th>' for name in ("Open project", "Does", "Runs on", "Licence", "Last change", "Stars"))
    return (f'<table><caption class="spoken">Open projects for {escape(tool["name"])}</caption>'
            f"<thead><tr>{head}</tr></thead><tbody>\n" + "\n".join(body) + "\n</tbody></table>")


def agent(project):
    """How an AI agent can use a project, as a sentence. The first way is its own server, when it has one."""
    ways = [f'<a href="{escape(address)}">{escape(name)}</a>' for name, address in project["ways"]]
    rest = f'/agents/?{urllib.parse.urlencode({"q": project["name"]})}'
    more = " or ".join(ways[:2]) + (f', and <a href="{escape(rest)}">{len(ways) - 2} more</a>' if len(ways) > 2 else "")
    return f"AI agents can use {escape(project['name'])} through {more}" if ways else ""


def answer(tool, projects, tag, table=False):
    """What to use instead, and what is wrong with it. With a table below it, the other projects aren't named here."""
    names = [p for p, _ in tool["matches"]]
    first = tool["today"] or (names[0] if names else None)
    text = []
    if first:
        lead = "Closest:" if STATE_OF[tool["status"]] == "missing" else "Try"
        about = escape(tag(projects[first]))
        text.append(f"{lead} {choice(projects[first])}{about}, {escape(projects[first]['licence'])}"
                    f"{starred(projects[first])}. {projects[first]['runs']}")
    more = f'<a href="{path(tool["category"])}#{tool["id"]}">'
    if first and len(names) == 1 and not table:
        text[0] += f". {more}More\u00a0about\u00a0it</a>"
    others = [choice(projects[p]) + starred(projects[p]) + escape(tag(projects[p])) for p in names if p != first]
    if others and not table:
        text.append("Also " + ", ".join(others) + f". {more}Compare\u00a0all\u00a0{len(names)}</a>")
    if first and projects[first]["ways"]:
        text.append(agent(projects[first]))
    if plan(tool, projects):
        text.append("Our plan: " + plan(tool, projects))
    if tool["id"] in TRIED:
        text.append(f'<a href="/{tool["id"]}/">See ten of its jobs done in open programs</a>')
    lines = "".join(f"<p>{line}</p>" for line in text)
    proof = f' <a href="{escape(tool["source"])}">Source</a>' if tool["source"] else ""
    note = f'<p class="note">{escape(tool["note"])}{proof}</p>' if tool["note"] else ""
    return f"<div>{note}{lines}</div>"


def row(tool, projects, tag, table=""):
    """One tool in a list. The front page gets the words its search looks for, a field's page the table."""
    state = STATE_OF[tool["status"]]
    words = "" if table else "".join(f' data-{key}="{escape("|".join(tool[key]))}"' for key in ("words", "like") if tool[key])
    pain = "" if table else f' data-pain="{tool["pain"]}"'
    return (f'<li id="{tool["id"]}" data-state="{state}" data-on="{" ".join(tool["places"])}"{pain}{words}>{mark(state)}'
            f'<h3>{escape(tool["name"])} <small>{escape(tool["is"])}</small></h3>'
            f'<span class="state">{said(tool)}</span>{answer(tool, projects, tag, bool(table))}{table}</li>')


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
    return (f'<details data-field="{key}" data-short="{SHORT[key]}"><summary><span class="count">{exist} of {len(tools)}</span>'
            f"{drawing(key, share(tools))}<h2>{escape(title)}</h2>"
            f'<span class="gaps">{gaps(tools)}</span></summary>\n<ul>\n{rows}\n</ul>\n{alone}</details>')


def picked(tool, title, tools, projects, tag):
    state = STATE_OF[tool["status"]]
    return (f'<div class="figure">{drawing(tool["category"], share(tools))}</div>\n'
            f'<div class="about"><p class="where">{mark(state)}{said(tool)} '
            f"<span>{escape(title)}</span></p>\n<h2 tabindex=\"-1\">{escape(tool['name'])}</h2>\n"
            f"<p class=\"is\">{escape(tool['is'])}</p>\n{answer(tool, projects, tag)}\n"
            '<p class="step" hidden><button type="button" aria-label="Previous tool">'
            '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M10 3 5 8l5 5"/></svg></button>'
            '<button type="button" aria-label="Next tool">'
            '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="m6 3 5 5-5 5"/></svg></button></p></div>')


def day(date):
    date = datetime.date.fromisoformat(date)
    return f"{date.day} {date:%B %Y}"


def month(date):
    return f"{datetime.date.fromisoformat(date):%b %Y}"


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


def field(key, categories, inside, projects, tag, names):
    """One category on a page of its own, which a search engine can find."""
    tools = inside[key]
    used = [projects[p] for t in tools for p, _ in t["matches"]]
    read = [p["fetched"] for p in used]
    star = "* A Creative Commons licence. Anyone may use, change and sell the work, but it isn't made for software."
    others = [f'<li><a href="{path(k)}">{escape(title)}</a> <span>{sum(t["status"] == "exists" for t in inside[k])} of '
              f"{len(inside[k])}</span></li>" for k, title in categories.items() if k != key]
    # People search for one product, so a title takes the first of "SolidWorks and Fusion".
    known = [re.split(", | and ", t["name"])[0] for t in sorted(tools, key=lambda t: -t["pain"]) if "(" not in t["name"]]
    return fill("field.html", title=escape(f"Open source alternatives to {', '.join(known[:3])} and more"),
                heading=escape(categories[key]), summary=summary(tools),
                address=ADDRESS.rstrip("/") + path(key), shapes=shapes([key]), drawing=drawing(key, share(tools)),
                rows="\n".join(row(t, projects, tag, compare(t, projects, tag, names) or " ") for t in tools), since=day(min(read)), checked=day(max(read)),
                creative=f'<p id="creative-commons">{star}</p>' if any(p["creative"] for p in used) else "",
                others="\n".join(others))


def sitemap(categories, changed):
    pages = ["/", "/about/", "/agents/", "/gaps/", "/archive/", "/clone/", "/blog/", *(f"/blog/{article}/" for article in ARTICLES),
             *(f"/{tool}/" for tool in sorted(TRIED)), *map(path, categories)]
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


def best_covered(inside):
    """The fields in the order of the front page."""
    return sorted(inside, key=lambda key: -share(inside[key]))


def room(sizes):
    """The height that the chart will get, so that the page doesn't jump while it opens. These are the sums of layout() in
    app.js. sizes has the number of dots in each field, in the order of the page."""
    def rule(bands, across, below):  # rows of fields, dots side by side in one field, and the space under each row
        each = math.ceil(len(sizes) / bands)
        high = sum(math.ceil(max(sizes[start:start + each]) / across) for start in range(0, len(sizes), each))
        fixed = 24 + bands * (16 + below) + (bands - 1) * 26
        return f"canvas {{ block-size: calc({fixed}px + {high} * min(13px, 100cqi / {each * (across + 1) - 1})); }}"

    return (f"/* Written by scripts/catalogue.py: how high the chart will be. */\n@media (scripting: enabled) {{\n  {rule(3, 3, 12)}\n"
            f"  @container (min-width: 600px) {{ {rule(3, 4, 30)} }}\n  @container (min-width: 1000px) {{ {rule(2, 4, 30)} }}\n}}\n")


def site(projects, categories, rows, queue, tag, creative, names, ways):
    """The pages with the paid tools, by the file they go in. queue is every tool with work to do, best first. tag says
    what to know about a project, creative whether its licence is a Creative Commons one, names has the places a project
    can run, and ways how an AI agent can use it."""
    rows = told(rows, tomllib.loads(SEARCH.read_text()))
    projects = {key: p | {"creative": creative(p), "runs": runs(p["places"], names), "ways": ways.get(key, [])} for key, p in projects.items()}
    inside = {key: [t for t in rows if t["category"] == key] for key in categories}
    changed = max(p["fetched"] for p in projects.values())
    made = {PUBLIC / "index.html": render(projects, categories, rows, queue, tag, names),
            PUBLIC / "about" / "index.html": fill("about.html", projects=f"{len(projects):,}", checked=day(changed),
                                                    tried=tried(rows), theirs=sum(p["url"].startswith(TOOLMAKER) for p in projects.values())),
            PUBLIC / "chart.css": room([len(inside[key]) for key in best_covered(inside)]),
            PUBLIC / "feed.xml": feed(tomllib.loads(NEWS.read_text())["news"]),
            PUBLIC / "sitemap.xml": sitemap(categories, changed)}
    for key in categories:
        made[PUBLIC / path(key).strip("/") / "index.html"] = field(key, categories, inside, projects, tag, names)
    return made


def render(projects, categories, rows, queue, tag, names):
    """The front page."""
    counts = {state: sum(STATE_OF[t["status"]] == state for t in rows) for state in STATES}
    inside = {key: [t for t in rows if t["category"] == key] for key in categories}
    groups = [group(key, categories[key], inside[key], projects, tag) for key in best_covered(inside)]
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
    fields = [f'<option value="{key}">{escape(title)}</option>' for key, title in sorted(categories.items(), key=lambda c: c[1].lower())]
    start = next(t for t in rows if t["id"] == START)
    return fill(
        "template.html", tried=tried(rows), tools=len(rows), projects=f"{len(projects):,}", covered=counts["covered"],
        checked=day(max(p["fetched"] for p in projects.values())), shapes=shapes(dict.fromkeys([*categories, *map(picture, starts)])),
        filters="\n".join(filters), places="\n".join(places), fields="\n".join(fields),
        pick=picked(start, categories[start["category"]], inside[start["category"]], projects, tag),
        groups="\n".join(groups), first="\n".join(first), after="\n".join(after))
