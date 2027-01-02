"""The weekly reading list: what changed in the catalogue, and new open projects, servers and skills nobody has judged yet.

    python3 scripts/leads.py [days]     looks back this many days (7), and takes about an hour and a half

It searches GitHub twice: for projects that call themselves an alternative to a paid tool, and for what each tool does, in the words
of data/search.toml. Well-known projects often name no paid tool, so the first search alone missed Notepad++ and Drupal.

It writes .leads/<date>.md in the main checkout, which isn't committed. What one week showed isn't shown again. Many projects named
after paid software are bait that carries malware, so never publish this list. Nothing on it has been checked: read a project's page
before anything else.
"""

import datetime
import json
import math
import pathlib
import re
import subprocess
import sys
import time
import tomllib

import agents
import catalogue
import fetch
import kept
import pages
import refresh
import webpage

OUT = kept.folder(".leads")
MOST = 60  # projects to read in one week, and as many servers and skills
NOTICED = 25  # stars that make an older project worth a look
LIKED = 100  # stars that make a new server or skill for AI agents worth a look
POPULAR = 1000  # stars that make a project worth a look for a paid tool that an open one covers already
RECENT = 90  # days in which a project found by its job has to have changed
TOGETHER = 20  # searches in one request
BEST = 12  # results of each search
HELPERS = ("topic:mcp-server", "topic:agent-skills", "topic:claude-skills")  # what those call themselves on GitHub
BAIT = re.compile(r"crack|keygen|activat(ed|or|ion)|portable|full version|free download|licen[sc]e key|unlock(ed|er)"
                  r"|access build|premium free|mod apk", re.IGNORECASE)
LISTS = re.compile(r"\bawesome\b|curated list|tutorial|\bcourse\b|cheat ?sheet|interview|boilerplate|\btemplates?\b|\bexamples?\b", re.IGNORECASE)
EDITION = re.compile(r"\s+(Pro|Premium|Plus|Team|Business|Enterprise|Edition|Professional|Max|apps?|Cloud)$")


def names(tool):
    """The products a tool in the list stands for: 'Pendo and Appcues' is two."""
    inside = re.search(r"\((.+)\)", tool)
    parts = re.split(r",\s*|\s+and\s+", inside[1] if inside else tool)
    return [part if part == "3ds Max" else EDITION.sub("", part) for part in parts
            if part and not part.startswith("other ")]


def worth(repo, name, since, known):
    """Whether a search result is worth reading: an alternative to the product, new or noticed, with a licence,
    and not bait."""
    about = f"{repo['full_name']} {repo['description'] or ''}"
    product = rf"(?<!\w){re.escape(name)}(?!\w)"  # many names are everyday words, such as Make
    said = re.search(rf"{product}\W+(\w+\W+)?alternative|alternative (to|for)\b.*{product}", about, re.IGNORECASE)
    return (bool(said) and repo["full_name"].lower() not in known and bool(repo["license"]) and not BAIT.search(about)
            and (repo["created_at"][:10] >= since or repo["stargazers_count"] >= NOTICED))


def handy(repo, name, known):
    """Whether a search result lets an AI agent use this open program, and is more than a first attempt."""
    about = f"{repo['full_name']} {repo['description'] or ''}"
    return (bool(re.search(rf"(?<!\w){re.escape(name)}(?!\w)", about, re.IGNORECASE)) and bool(re.search(r"\bmcp\b|\bskills?\b", about, re.IGNORECASE))
            and repo["full_name"].lower() not in known and bool(repo["license"]) and not BAIT.search(about) and repo["stargazers_count"] >= NOTICED)


def search(query, sort="updated"):
    reply = fetch.gh("-X", "GET", "search/repositories", "-f", f"q={query} fork:false archived:false", "-f", "per_page=50", "-f", f"sort={sort}")
    time.sleep(2.1)  # GitHub allows 30 searches a minute
    return json.loads(reply)["items"]


def phrases(words):
    """What people call such a tool, ready to search for. Up to three words have to stand together."""
    plain = (" ".join(re.sub(r"[^\w\s.+#-]", " ", word).split()) for word in words)
    return [f'"{word}"' if len(word.split()) <= 3 else word for word in dict.fromkeys(plain) if len(word) > 3]


def jobs(status, words, today):
    """One search for each name of each tool's job. A covered tool needs no small projects: (tool, phrase, query)."""
    since = today - datetime.timedelta(days=RECENT)
    for key, state in status.items():
        least = POPULAR if webpage.STATE_OF[state] == "covered" else NOTICED
        for phrase in phrases(words[key]):
            yield key, phrase, f"{phrase} in:name,description,topics fork:false archived:false stars:>={least} pushed:>={since} sort:stars-desc"


def ask(queries):
    """Several searches in one request, which GitHub counts as one. Returns the results of each."""
    wanted = f"first: {BEST}, type: REPOSITORY"
    fields = "nodes { ... on Repository { nameWithOwner description stargazerCount createdAt licenseInfo { spdxId } } }"
    parts = " ".join(f"s{at}: search({wanted}, query: {json.dumps(query)}) {{ {fields} }}" for at, query in enumerate(queries))
    data = json.loads(fetch.gh("graphql", "-f", f"query=query {{ {parts} }}"))["data"]
    time.sleep(1)
    return [data[f"s{at}"]["nodes"] for at in range(len(queries))]


def by_job(searches):
    """Every project that a search for a tool's job finds, with the tools and the words that found it."""
    found, searches = {}, list(searches)
    for start in range(0, len(searches), TOGETHER):
        batch = searches[start:start + TOGETHER]
        try:
            replies = ask([query for _, _, query in batch])
        except (fetch.FetchError, ValueError, KeyError, TypeError) as error:
            print(f"{', '.join(phrase for _, phrase, _ in batch)}: {error}", flush=True)
            continue
        for (key, phrase, _), repos in zip(batch, replies):
            for repo in filter(None, repos):
                about = f"{repo['nameWithOwner']} {repo['description'] or ''}"
                if repo["licenseInfo"] and not BAIT.search(about) and not LISTS.search(about):
                    entry = found.setdefault(repo["nameWithOwner"].lower(), {
                        "stars": repo["stargazerCount"], "created": repo["createdAt"][:10], "about": repo["description"] or "", "for": {}})
                    entry["for"].setdefault(key, []).append(phrase)
    return found


def promise(entry):
    """How likely a project found by its job is a good one: many people like it, and several words for one job found it. Of the
    rankings we tried on the 409 projects added on 1 January 2027, this one had the most of them among its first 60."""
    return math.log10(entry["stars"] + 1) * max(map(len, entry["for"].values())) ** .5


def to_read(found, before, known):
    """What to show of the projects found by their job. Two thirds are ones that last week's search didn't find, because they are new
    or got well known. The rest are the best of the older ones, so those get their turn as well. before is None the first time."""
    left = sorted((repo for repo in found if repo not in known), key=lambda repo: (-promise(found[repo]), repo))
    fresh = [repo for repo in left if before is not None and repo not in before][:MOST * 2 // 3]
    return {repo: found[repo] for repo in (fresh + [repo for repo in left if repo not in fresh])[:MOST]}


def helpers(today, projects, known):
    """New servers and skills for AI agents that people like, and the first good one for a program that had none."""
    found = {}
    season = today - datetime.timedelta(days=90)
    asked = {query: f"{query} created:>={season} stars:>={LIKED}" for query in HELPERS}
    asked |= {key: f'"{projects[key][0]}" mcp in:name,description' for key in agents.load()["without"]["programs"]}
    for key, query in asked.items():
        try:
            results = search(query, "stars")
        except fetch.FetchError as error:
            print(f"{key}: {error}", flush=True)
            continue
        for repo in results:
            new = key in HELPERS and repo["license"] and repo["full_name"].lower() not in known and not BAIT.search(repo["description"] or "")
            if new or (key not in HELPERS and handy(repo, projects[key][0], known)):
                entry = found.setdefault(repo["full_name"].lower(), {"stars": repo["stargazers_count"], "about": repo["description"] or "", "for": ""})
                entry["for"] = entry["for"] or ("" if key in HELPERS else projects[key][0])
    return dict(sorted(found.items(), key=lambda item: (not item[1]["for"], -item[1]["stars"]))[:MOST])


def big_release(old, new):
    """True for a first 1.0 or the next whole number. Versions that are years don't count."""
    def number(release):
        found = re.search(r"\d+", (release or {}).get("tag") or "")
        return int(found[0]) if found else 0

    return number(old) < number(new) < 1000


def before(days):
    """The facts as they were committed that many days ago, or None when the history is shorter."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=catalogue.ROOT, capture_output=True, text=True, check=True).stdout

    commit = git("rev-list", "-1", f"--before={days} days ago", "HEAD").strip()
    listed = commit and git("ls-tree", "--name-only", commit, "data/facts.json").strip()
    return json.loads(git("show", f"{commit}:data/facts.json")) if listed else None


def news(old, projects, tools, overrides, facts):
    """Changes that may have made a judgement out of date."""
    both = {key for key in projects if key in old}
    was = refresh.statuses(projects, tools, overrides, facts | {key: old[key] for key in both})
    now = refresh.statuses(projects, tools, overrides, facts)
    out = [f"- {name}: {catalogue.STATUS[was[key][1]]} -> {catalogue.STATUS[status]}"
           for key, (name, status) in now.items() if was[key][1] != status]
    for group in tools.values():
        for tool in group["tools"].values():
            for key in both & {p for fit in catalogue.FITS for p in tool.get(fit, [])}:
                if big_release(old[key]["release"], facts[key]["release"]):
                    out.append(f"- {tool['name']}: {projects[key][0]} released {refresh.quoted(facts[key]['release']['tag'])}. "
                               "Read again what we say about it")
    return out


def unread(wanted, known):
    """Pages the daily check can't open, so a person has to look."""
    return [f"- {wanted[url][0]}: {url}" for url, record in sorted(known.items())
            if url in wanted and ("missed" in record or not pages.read(record))]


def main(days):
    today = datetime.date.today()
    since = str(today - datetime.timedelta(days=days))
    projects, tools, overrides, facts, makers = catalogue.load()
    status = {key: state for key, (_, state) in refresh.statuses(projects, tools, overrides, facts).items()}
    known = {address.lower() for _, address, _ in projects.values()} | {f["repo"].lower() for f in facts.values()}
    for path in OUT.glob("20*.json"):  # what earlier weeks showed was read then
        if path.stem != str(today):
            known |= set(json.loads(path.read_text()))
    order = list(catalogue.STATUS)[::-1]  # missing tools first
    listed = sorted(((order.index(status[key]), -tool["pain"], tool["name"])
                     for group in tools.values() for key, tool in group["tools"].items()))
    found = {}
    for place, _, tool in listed:
        for name in names(tool):
            try:
                results = search(f'"{name}" alternative pushed:>={since}')
            except fetch.FetchError as error:
                print(f"{name}: {error}", flush=True)
                continue
            for repo in results:
                if worth(repo, name, since, known):
                    entry = found.setdefault(repo["full_name"].lower(), {
                        "place": place, "stars": repo["stargazers_count"], "created": repo["created_at"][:10],
                        "about": repo["description"] or "", "for": []})
                    entry["for"].append(name)
    chosen = dict(sorted(found.items(), key=lambda item: (item[1]["stars"] < NOTICED, item[1]["place"],
                                                          -item[1]["stars"]))[:MOST])
    work = by_job(jobs(status, tomllib.loads(webpage.SEARCH.read_text())["is"], today))
    last = OUT / "found.json"  # what the search by job found last time, shown or not
    useful = to_read(work, json.loads(last.read_text()) if last.exists() else None, known | chosen.keys())
    used = helpers(today, projects, known | useful.keys())
    old = before(days)
    changes = news(old, projects, tools, overrides, facts) if old else ["- The history doesn't go back that far"]
    closed = unread(pages.listed(makers, tools, overrides), json.loads(pages.FOUND.read_text()))
    OUT.mkdir(exist_ok=True)
    (OUT / f"{today}.json").write_text(json.dumps(sorted(chosen | useful | used)))
    if work:
        last.write_text(json.dumps(sorted(work)))
    page = OUT / f"{today}.md"
    page.write_text("\n".join(
        [f"# To read, {today}", "", "Nothing here has been checked. Don't publish it.", "",
         f"## Changed in {days} days", ""] + (changes or ["- Nothing"])
        + ["", f"## New projects, {len(chosen)} of {len(found)}", ""]
        + [f"- https://github.com/{repo} ({e['stars']} stars, from {e['created']}) for {', '.join(e['for'][:3])}: "
           + refresh.quoted(e["about"]) for repo, e in chosen.items()]
        + ["", f"## Found by what a tool does, {len(useful)} of {len(work)}", "", "These don't say which paid tool they replace. Many are "
           "libraries or something else altogether.", ""]
        + [f"- https://github.com/{repo} ({e['stars']} stars, from {e['created']}) near "
           f"{', '.join(sorted(e['for'], key=lambda key: -len(e['for'][key]))[:3])}: " + refresh.quoted(e["about"]) for repo, e in useful.items()]
        + ["", f"## Servers and skills for AI agents, {len(used)}", ""]
        + [f"- https://github.com/{repo} ({e['stars']} stars){' for ' + e['for'] if e['for'] else ''}: {refresh.quoted(e['about'])}"
           for repo, e in used.items()]
        + ["", "## Pages the daily check can't open", ""] + closed) + "\n")
    print(f"{page}: {len(changes)} changes, {len(chosen)} projects, {len(useful)} by their job, {len(used)} for AI agents, {len(closed)} pages")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
