"""Write the blog from the articles in blog/. catalogue.py calls this.

An article is a Markdown file named after its address. It starts with its title, day, summary and first picture between
two lines of +++. This knows only the Markdown that the articles use: paragraphs, ## headings, lists, links, bold, and
pictures on lines of their own, which stand next to each other when their lines do. Anything else ends with an error.
"""

import re
import tomllib
from html import escape

import webpage

ARTICLES = webpage.ROOT / "blog"
PICTURE = re.compile(r'!\[([^\]]+)\]\((/[^)\s]+\.webp)(?: "([^"]+)")?\)')
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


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
    other = address.removesuffix(".webp") + "-still.webp"
    return other if (webpage.PUBLIC / other[1:]).is_file() else None


def image(address, about, first=False):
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
        return f'<a href="{address}">{words}</a>'

    made = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", LINK.sub(link, escape(text)))
    if "![" in text or re.search(r"\*\*|`|\]\(", made):
        raise ValueError(f"blog.py doesn't know this Markdown: {text}")
    return made


def block(text):
    """One part of an article, between two empty lines."""
    lines = text.split("\n")
    if text.startswith("!["):
        shots = [PICTURE.fullmatch(line) for line in lines]
        if not all(shots):
            raise ValueError(f"not only pictures, or one without a description: {text}")
        return '<div class="shots">\n' + "\n".join(
            f'<figure><a href="{escape(address)}">{image(address, about)}</a>'
            f'{f"<figcaption>{inline(caption)}</figcaption>" if caption else ""}</figure>'
            for about, address, caption in (shot.groups() for shot in shots)) + "\n</div>"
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


def entry(article, first):
    """An article in the list, with a picture that stands still."""
    picture = still(article["picture"]) or article["picture"]
    return (f'<li><a href="/blog/{article["id"]}/">{image(picture, "", first)}<h2>{escape(article["title"])}</h2></a>'
            f'<p>{escape(article["said"])}</p><p class="day">{webpage.day(article["day"].isoformat())}</p></li>')


def pages():
    """The list and every article, by the file they go in."""
    found = articles()
    made = {webpage.PUBLIC / "blog" / "index.html":
            webpage.fill("blog.html", articles="\n".join(entry(article, number == 0) for number, article in enumerate(found)))}
    for article in found:
        made[webpage.PUBLIC / "blog" / article["id"] / "index.html"] = webpage.fill(
            "article.html", id=article["id"], title=escape(article["title"]), said=escape(article["said"]), text=article["text"],
            date=article["day"].isoformat(), day=webpage.day(article["day"].isoformat()),
            picture=image(article["picture"], article["about"], first=True))
    return made
