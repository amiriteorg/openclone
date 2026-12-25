"""Open the makers' pages of the paid tools, and the pages that prove our notes, into data/pages.json.

    python3 scripts/pages.py             every page
    python3 scripts/pages.py id [id...]  only the pages of these tools; the rest keep what was found

It can tell that a page is gone, belongs to someone else now, stopped naming the product or says it is ending.
It can't tell what that means, so a person decides.
"""

import datetime
import html
import http.cookiejar
import json
import pathlib
import re
import socket
import sys
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
FOUND = ROOT / "data/pages.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; catalogue-check/1.0)", "Accept": "text/html,*/*;q=0.8",
           "Accept-Language": "en"}
MOST = 4_000_000  # bytes read from one page
GONE = (404, 410, "no such address")
# Words that many products share, so finding one says nothing.
COMMON = set("""adobe and app apps autodesk business cloud data desktop edition enterprise free google make max
    microsoft new online other plus premium pro professional publish server software studio suite sync team the
    use web""".split())
ENDING = re.compile(
    r"\bdiscontinu(ed|ing|e|ation)\b|\bend[- ]of[- ](life|sale|sales|support)\b"
    r"|\bno longer (available|sold|offered|for sale|supported|being developed)\b"
    r"|\b(has been|have been|will be|was|is being|is) (retired|sunset|shut down|closed down|withdrawn)\b"
    r"|\b(is|are) (retiring|sunsetting|shutting down|closing down)\b|\bsunset (on|date)\b", re.IGNORECASE)


def words(name):
    """The words that tell this product apart, or the whole name when every word is common."""
    found = [w for w in re.findall(r"[a-z0-9&.+@']+", name.lower())
             if w not in COMMON and len(w) > 2 and not w.isdigit()]
    return found or [name.lower()]


def text(page):
    page = re.sub(r"(?is)<(script|style|noscript|svg)\b.*?</\1\s*>|<!--.*?-->", " ", page)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", page)).split())


def endings(said, names):
    """Sentences that say the product is ending, shortened."""
    found = []
    for sentence in re.split(r"(?<=[.!?])\s+", said):
        for hit in ENDING.finditer(sentence):
            near = sentence[max(0, hit.start() - 90):hit.end() + 60].strip(" .")
            if any(name in near.lower() for name in names) and near not in found:
                found.append(near)
    return found[:5]


def look(url, names):
    """Open one page. status is the number the server gave, or a word when there was none."""
    found = {"status": 200, "final": url, "named": False, "ending": [], "checked": str(datetime.date.today())}
    jar = urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())  # some sites loop without cookies
    try:
        with urllib.request.build_opener(jar).open(urllib.request.Request(url, headers=HEADERS), timeout=30) as reply:
            body = reply.read(MOST).decode(reply.headers.get_content_charset() or "utf-8", "replace")
            found |= {"final": reply.geturl(), "status": reply.status}
    except urllib.error.HTTPError as error:
        return found | {"status": error.code, "final": error.geturl() or url}
    except (OSError, ValueError, LookupError) as error:  # LookupError: a charset nobody has heard of
        reason = getattr(error, "reason", error)
        missing = isinstance(reason, socket.gaierror) and reason.errno == socket.EAI_NONAME
        return found | {"status": "no such address" if missing else
                        "timed out" if isinstance(reason, TimeoutError) else type(reason).__name__}
    except Exception as error:  # http.client has its own family of errors
        return found | {"status": type(error).__name__}
    said = text(body)
    title = re.search(r"(?is)<title[^>]*>(.*?)</title>", body)
    return found | {"named": any(name in (said + " " + html.unescape(title[1] if title else "")).lower()
                                 for name in names),
                    "ending": endings(said, names)}


def read(record):
    return record["status"] == 200


def site(url):
    """The part of an address one owner has: acme.com, or acme.co.uk."""
    parts = (urllib.parse.urlsplit(url).hostname or "").split(".")
    keep = 3 if len(parts) > 2 and len(parts[-1]) == 2 and parts[-2] in ("co", "com", "org", "net", "ac", "gov") else 2
    return ".".join(parts[-keep:])


def doubt(url, old, new):
    """Why a person should look at this page, or None. old is what was found before, if anything."""
    if new["status"] in GONE:
        return f"is gone ({new['status']})"
    if not read(new):
        return None  # it refused us or was down, which says nothing about the product
    if site(new["final"]) != site(url):
        return f"now leads to {site(new['final'])}"
    if old and read(old):
        if old["named"] and not new["named"]:
            return "no longer names the product"
        fresh = [sentence for sentence in new["ending"] if sentence not in old["ending"]]
        if fresh:
            return f"says: {fresh[0]}"
    return None


def merged(old, new):
    """What to keep. When a page refuses us, the last good reading stays, to compare the next one with."""
    if read(new) or not (old and read(old)):
        return new
    return old | {"checked": new["checked"], "missed": old.get("missed", new["checked"])}


def listed(makers, tools, overrides):
    """Every page to read, with whose it is and the words that should be on it."""
    out = {}
    for group in tools.values():
        for key, tool in group["tools"].items():
            if tool.get("source"):
                out[tool["source"]] = (f"Proof for the note on {tool['name']}", [])
    for key, value in overrides.items():
        out[value["source"]] = (f"Proof for the correction on {key}", [])
    for group in tools.values():
        for key, tool in group["tools"].items():
            out |= {url: (tool["name"], words(tool["name"])) for url in makers.get(key, [])}
    return out


def collect(wanted):
    """Open these pages: {address: words to look for}."""
    with ThreadPoolExecutor(8) as pool:
        return dict(zip(wanted, pool.map(look, wanted, wanted.values())))


def write(found, wanted):
    """Keep only pages that are still listed."""
    kept = {url: found[url] for url in sorted(found) if url in wanted}
    FOUND.write_text(json.dumps(kept, indent=1, ensure_ascii=False, sort_keys=True) + "\n")


def main(ids):
    def toml(name):
        return tomllib.loads((ROOT / "data" / name).read_text())

    makers = toml("pages.toml")["pages"]
    wanted = listed(makers, toml("tools.toml"), toml("overrides.toml"))
    unknown = set(ids) - set(makers)
    if unknown:
        sys.exit(f"not in data/pages.toml: {', '.join(sorted(unknown))}")
    chosen = {url for key in ids for url in makers[key]} or set(wanted)
    old = json.loads(FOUND.read_text()) if FOUND.exists() else {}
    new = collect({url: names for url, (_, names) in wanted.items() if url in chosen})
    write(old | {url: merged(old.get(url), record) for url, record in new.items()}, wanted)
    for url, record in new.items():
        reason = doubt(url, old.get(url), record)
        if reason:
            print(f"{wanted[url][0]}: {url} {reason}")
    print(f"{sum(map(read, new.values()))} of {len(new)} pages read")


if __name__ == "__main__":
    main(sys.argv[1:])
