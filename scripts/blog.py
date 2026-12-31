"""Write the blog from the articles in blog/. catalogue.py calls this.

An article is a Markdown file named after its address. It starts with its title, day, summary and first picture between
two lines of +++. This knows only the Markdown that the articles use: paragraphs, ## headings, lists, links, bold, and
pictures on lines of their own, which stand next to each other when their lines do. Anything else ends with an error.
Two pictures that end in -before and -after become one with a line to drag. A film is an .mp4, with a picture (.webp) and
its captions (.vtt) of the same name next to it. card.png is what a link to the article shows on other sites.

An article with [[steps]] is about one paid tool and is named after it. The steps are what people do with that tool, each
with the open projects that do it and the page where their makers say so. "tried" says what came out when we did that step
ourselves. The steps stand where the text says [steps], or on top.

    python3 scripts/blog.py next   the paid tools to write about next
"""

import re
import sys
import tomllib
from html import escape

import webpage

ARTICLES = webpage.ROOT / "blog"
PICTURE = re.compile(r'!\[([^\]]+)\]\((/[^)\s]+\.(?:webp|mp4))(?: "([^"]+)")?\)')
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
STEPS = "[steps]"  # where the steps stand in the text
FEWEST = 4  # steps that make a way of working
APART = 5  # articles before the same field comes again
CARD, HEAVY = (1200, 630), 1_000_000  # the picture of a link: its size, and the most bytes that Bluesky takes


def size(file):
    """How wide and high a WebP picture is, so that the text keeps its place while the picture loads."""
    data = file.read_bytes()[:30]
    kind = data[12:16]
    if kind == b"VP8X":
        return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
    if kind == b"VP8 ":
        return tuple(int.from_bytes(data[at:at + 2], "little") & 0x3fff for at in (26, 28))
    if kind == b"VP8L":
        bits = int.from_bytes(data[21:25], "little")
        return 1 + (bits & 0x3fff), 1 + (bits >> 14 & 0x3fff)
    raise ValueError(f"{file.name} isn't a WebP picture")


def still(address):
    """The picture that stands for a film, for people who asked their system for less motion, and for the list."""
    if address.endswith(".mp4"):
        return address.removesuffix(".mp4") + ".webp"
    other = address.removesuffix(".webp") + "-still.webp"
    return other if (webpage.PUBLIC / other[1:]).is_file() else None


def film(address, about):
    """A film with sound. blog.js plays it, and without that script the browser does."""
    words = address.removesuffix(".mp4") + ".vtt"
    for file in (address, words):
        if not (webpage.PUBLIC / file[1:]).is_file():
            raise ValueError(f"a film needs {file}")
    wide, high = size(webpage.PUBLIC / still(address)[1:])
    return (f'<video controls playsinline preload="none" poster="{escape(still(address))}" width="{wide}" height="{high}" aria-label="{escape(about)}">'
            f'<source src="{escape(address)}" type="video/mp4"><track kind="captions" src="{escape(words)}" srclang="en" label="English" default></video>')


def image(address, about, first=False):
    if address.endswith(".mp4"):
        return film(address, about)
    wide, high = size(webpage.PUBLIC / address[1:])
    when = 'fetchpriority="high"' if first else 'loading="lazy" decoding="async"'
    made = f'<img src="{escape(address)}" alt="{escape(about)}" width="{wide}" height="{high}" {when}>'
    calm = still(address)
    return f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="{escape(calm)}">{made}</picture>' if calm else made


def inline(text):
    """Links and bold words. The text around them is printed as it is."""
    def link(found):
        words, address = found.groups()
        if not re.match(r"https://|/|#", address):
            raise ValueError(f"not an https link: {address}")
        # A drawing of ours is saved and not opened, because the rules in _headers take away its colours.
        return f'<a href="{address}"{" download" if re.match(r"/.*[.]svg$", address) else ""}>{words}</a>'

    made = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", LINK.sub(link, escape(text)))
    if "![" in text or re.search(r"\*\*|`|\]\(", made):
        raise ValueError(f"blog.py doesn't know this Markdown: {text}")
    return made


def compares(shots):
    """Whether these are two pictures of the same thing, before and after. They have to be of one size to lie on each other."""
    names = [shot[2].removesuffix(".webp") for shot in shots]
    if len(names) != 2 or [name.rpartition("-")[2] for name in names] != ["before", "after"] or len({name.rpartition("-")[0] for name in names}) != 1:
        return False
    if len({size(webpage.PUBLIC / shot[2][1:]) for shot in shots}) != 1 or not all(shot[3] for shot in shots):
        raise ValueError(f"{names[0]} and {names[1]} need the same size, and a caption each")
    return True


def block(text):
    """One part of an article, between two empty lines."""
    lines = text.split("\n")
    if text == STEPS:
        return STEPS
    if text.startswith("!["):
        shots = [PICTURE.fullmatch(line) for line in lines]
        if not all(shots):
            raise ValueError(f"not only pictures, or one without a description: {text}")
        def figure(about, address, caption):
            shown = image(address, about)
            linked = shown if address.endswith(".mp4") else f'<a href="{escape(address)}">{shown}</a>'
            return f"<figure>{linked}{f'<figcaption>{inline(caption)}</figcaption>' if caption else ''}</figure>"

        figures = "\n".join(figure(*shot.groups()) for shot in shots)
        return f'<div class="shots{" compare" if compares(shots) else ""}">\n{figures}\n</div>'
    if text.startswith("## ") and len(lines) == 1:
        return f"<h2>{inline(text[3:])}</h2>"
    if text.startswith("- "):
        return "<ul>\n" + "\n".join(f"<li>{inline(item)}</li>" for item in re.split(r"\n- ", text[2:])) + "\n</ul>"
    if re.match(r"[#>|+-]|\*(?!\*)|\d+\. ", text):
        raise ValueError(f"blog.py doesn't know this Markdown: {text}")
    return f"<p>{inline(' '.join(lines))}</p>"


def read(file):
    empty, head, body = file.read_text(encoding="utf-8").split("+++\n", 2)
    if empty:
        raise ValueError(f"{file.name} doesn't start with +++")
    return tomllib.loads(head) | {"id": file.stem, "text": "\n".join(map(block, re.split(r"\n{2,}", body.strip())))}


def articles():
    """All of them, the newest first."""
    return sorted(map(read, sorted(ARTICLES.glob("*.md"))), key=lambda article: article["day"], reverse=True)


def state(step):
    """How far open projects get with a step: they do it, they do part of it, or nothing was found."""
    return "covered" if step.get("full") else "almost" if step.get("part") else "missing"


def check(article, projects, tools):
    """Stop at a step that says something without proof, or that leads to a project the catalogue doesn't have."""
    def stop(why):
        raise ValueError(f"blog/{article['id']}.md: {why}")

    if article["id"] not in tools:
        stop("an article with steps is named after its tool in data/tools.toml")
    if len(article["steps"]) < FEWEST:
        stop(f"fewer than {FEWEST} steps")
    for step in article["steps"]:
        named = [*step.get("full", {}).items(), *step.get("part", {}).items()]
        if not step.get("does") or set(step) - {"does", "full", "part", "note", "tried"}:
            stop(f"a step has does, full, part, note and tried: {step}")
        if state(step) != "covered" and not step.get("note"):
            stop(f"say what is missing: {step['does']}")
        if len(named) != len(dict(named)):
            stop(f"the same project twice: {step['does']}")
        for key, proof in named:
            if key not in projects or projects[key]["grade"] == "restricted":
                stop(f"{key} isn't an open project in data/projects.toml")
            if not proof.startswith("https://"):
                stop(f"{key} needs the https address of the page that says so")


def way(article, projects):
    """The steps, each with its projects. A name leads to the page that says so."""
    def named(found):
        return webpage.listing([f'<a href="{escape(proof)}">{escape(projects[key]["name"])}</a>' for key, proof in found.items()])

    def row(step):
        does, helps = named(step.get("full", {})), named(step.get("part", {}))
        with_part = f"{'<br>' if does else ''}<span>Partly:</span> {helps}" if helps else ""
        note = f"<small>{inline(step['note'])}</small>" if step.get("note") else ""
        note += f'<small class="tried"><b>Tried:</b> {inline(step["tried"])}</small>' if step.get("tried") else ""
        return (f'<li>{webpage.mark(state(step))}<h3>{escape(step["does"])}</h3>'
                f'<p>{does}{with_part or ("" if does else "Nothing open found")}</p>{note}</li>')

    return f'<h2 class="spoken">The steps</h2>\n<ol class="way">\n{chr(10).join(map(row, article["steps"]))}\n</ol>'


def key(article):
    """What the names and the word "Tried" in the steps mean, and who did it."""
    day = webpage.day(article["day"].isoformat())  # a page can change without the makers' pages being read again
    tried = sum("tried" in step for step in article["steps"])
    ours = "We haven't tried these programs for it." if not tried else "It also did " + (
        "all steps itself." if tried == len(article["steps"]) else 'the steps marked "Tried" itself.') + " There, what came out counts, and not what the page says."
    return f'<p class="key">Each name leads to the page where its makers say so. An AI read those pages on {day} and wrote this. {ours}</p>'


def used(article, projects, tag, names):
    """Every project in the steps once, with where it runs. These facts are read again every day."""
    keys = dict.fromkeys(key for step in article["steps"] for fit in ("full", "part") for key in step.get(fit, {}))
    ours = [projects[key]["name"] for key in keys if projects[key]["url"].startswith(webpage.TOOLMAKER)]
    ties = f"<p>The makers of {escape(webpage.listing(ours))} also make Craft Anything, the tool we build with.</p>\n" if ours else ""
    return ("<h2>The programs</h2>\n<ul>\n" + "\n".join(
        f"<li>{webpage.link(projects[key])}{escape(tag(projects[key]))}. {webpage.runs(projects[key]['places'], names)}. {escape(projects[key]['licence'] or 'See its page for the licence')}.</li>"
        for key in keys) + f"\n</ul>\n{ties}")


def card(article):
    """The picture that a link to the article shows in other places. Many of those don't take WebP, so it's a PNG of its own."""
    address = f"/blog/{article['id']}/card.png"
    file = webpage.PUBLIC / address[1:]
    if not file.is_file():
        return '<meta property="og:image" content="https://openclone.sh/social.png">'
    data = file.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or (int.from_bytes(data[16:20]), int.from_bytes(data[20:24])) != CARD or len(data) > HEAVY:
        raise ValueError(f"{address} isn't a PNG of {CARD[0]} by {CARD[1]} and at most {HEAVY} bytes")
    return (f'<meta property="og:image" content="https://openclone.sh{address}">\n'
            f'<meta property="og:image:alt" content="{escape(article["about"])}">')


def time(day):
    return f'<time datetime="{day.isoformat()}">{webpage.day(day.isoformat())}</time>'


def done(article):
    return f"{sum(state(step) == 'covered' for step in article['steps'])} of {len(article['steps'])} steps"


def entry(article, first):
    """An article in the list, with a picture that stands still."""
    picture = still(article["picture"]) or article["picture"]
    return (f'<li><a href="/blog/{article["id"]}/">{image(picture, "", first)}<h2>{escape(article["title"])}</h2></a>'
            f'<p>{escape(article["said"])}</p><p class="day">{webpage.day(article["day"].isoformat())}</p></li>')


def short(article, tools, what):
    """An article about one paid tool, in the list. what is [is] in data/search.toml, which says what a tool is."""
    return (f'<li><a href="/blog/{article["id"]}/">{escape(tools[article["id"]]["name"])}</a><p>{escape(what[article["id"]][0])}</p>'
            f'<p class="day">{done(article)}</p><p class="day">{webpage.day(article["day"].isoformat())}</p></li>')


def pages(projects, rows, tag, names):
    """The list and every article, by the file they go in. tag says what to know about a project before relying on it,
    and names has the places a project can run."""
    found, tools = articles(), {tool["id"]: tool for tool in rows}
    stories, daily = [a for a in found if "picture" in a], [a for a in found if "picture" not in a]
    for article in found:
        if "steps" in article:
            check(article, projects, tools)
    what = tomllib.loads(webpage.SEARCH.read_text(encoding="utf-8"))["is"]
    section = ('<section class="daily">\n<h2>One paid tool at a time</h2>\n<p>What people do with it, step by step, and the open '
               f'programs for each step.</p>\n<ol>\n{chr(10).join(short(a, tools, what) for a in daily)}\n</ol>\n</section>') if daily else ""
    made = {webpage.PUBLIC / "blog" / "index.html":
            webpage.fill("blog.html", articles="\n".join(entry(a, number == 0) for number, a in enumerate(stories)), daily=section)}
    for article in found:
        days = time(article["day"]) + (f". Changed on {time(article['changed'])}" if "changed" in article else "")
        lead, text = "", article["text"]
        if "picture" in article:
            lead = f'<div class="shots lead"><figure>{image(article["picture"], article["about"], first=True)}</figure></div>'
        if "steps" in article:
            steps = (f'<svg class="shapes" aria-hidden="true"><defs>\n{webpage.shapes([])}\n</defs></svg>\n{way(article, projects)}\n{key(article)}')
            text = (text.replace(STEPS, steps) if STEPS in text else f"{steps}\n{text}") + "\n" + used(article, projects, tag, names)
        elif STEPS in text:
            raise ValueError(f"blog/{article['id']}.md has no steps to show")
        made[webpage.PUBLIC / "blog" / article["id"] / "index.html"] = webpage.fill(
            "article.html", id=article["id"], title=escape(article["title"]), said=escape(article["said"]), text=text,
            date=article["day"].isoformat(), days=days, lead=lead, card=card(article))
    return made


def following(rows, found, most=5):
    """The tools to write about next: something open does the job, most people pay for it, and its field wasn't just here."""
    seen, field = {article["id"] for article in found}, {tool["id"]: tool["category"] for tool in rows}
    recent = {field.get(article["id"]) for article in [a for a in found if "steps" in a][:APART]}
    left = [tool for tool in rows if tool["id"] not in seen | webpage.TRIED and webpage.STATE_OF[tool["status"]] != "missing"]
    return sorted(left, key=lambda tool: (tool["category"] in recent, -tool["pain"], not tool["asked"], tool["name"]))[:most]


if __name__ == "__main__":
    if sys.argv[1:] != ["next"]:
        sys.exit(__doc__)
    import catalogue  # it imports this file, so only here
    for tool in following(catalogue.catalogue()[2], articles()):
        print(f"{tool['id']:24}{tool['name']}: {', '.join(f'{key} ({fit})' for key, fit in tool['matches'])}")
