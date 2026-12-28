"""Fetch the measured facts about every project in data/projects.toml into data/facts.json.

    python3 scripts/fetch.py             everything (needs the gh CLI, signed in)
    python3 scripts/fetch.py id [id...]  only these projects; the rest keep their facts
"""

import datetime
import json
import pathlib
import re
import subprocess
import sys
import time
import tomllib
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import licences

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGET = ROOT / "data/facts.json"
TODAY = datetime.date.today()
YEAR_AGO = TODAY - datetime.timedelta(days=365)

QUERY = """
query($owner: String!, $name: String!, $since: GitTimestamp!) {
  repository(owner: $owner, name: $name) {
    nameWithOwner url description createdAt stargazerCount isArchived homepageUrl
    licenseInfo { spdxId }
    primaryLanguage { name }
    latestRelease { tagName publishedAt }
    defaultBranchRef { target { ... on Commit {
      committedDate history(since: $since) { totalCount }
    } } }
  }
}"""

BRANCHES = """
query($owner: String!, $name: String!) {
  repository(owner: $owner, name: $name) {
    refs(refPrefix: "refs/heads/", first: 100) {
      nodes { name target { ... on Commit { committedDate } } }
    }
  }
}"""
# A main branch busier than this is active, so there is no need to look at the others.
QUIET = 12
BOT_BRANCH = re.compile(r"dependabot|renovate|mergify|gh-pages|snyk|imgbot|l10n|i18n|crowdin|weblate")


class FetchError(Exception):
    pass


def pause():
    """Seconds to wait when GitHub says we asked too much. Some limits last a minute and some an hour."""
    run = subprocess.run(["gh", "api", "rate_limit"], capture_output=True, text=True, errors="replace")
    try:
        ends = [limit["reset"] for limit in json.loads(run.stdout)["resources"].values() if not limit["remaining"]]
    except (ValueError, KeyError, TypeError):
        ends = []
    return max([65, *(min(3600, end - time.time()) + 5 for end in ends)])


def gh(*args, tries=4):
    for attempt in range(tries):
        run = subprocess.run(["gh", "api", *args], capture_output=True, text=True, errors="replace")
        if run.returncode == 0:
            return run.stdout
        if "Not Found" in run.stderr or "NOT_FOUND" in run.stdout + run.stderr:
            raise FetchError("not found")
        time.sleep(pause() if "rate limit" in run.stderr else 3 * (attempt + 1))
    raise FetchError(run.stderr.strip()[:200] or "gh failed")


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "catalogue-fetch"})
    with urllib.request.urlopen(request, timeout=40) as reply:
        return reply.read().decode("utf-8", "replace")


def read_licences(paths, read):
    """Classify the root licence files and any licence file belonging to a paid part."""
    root, paid = [], []
    found = sorted(p for p in paths if licences.is_root_licence(p))
    found = found or sorted(p for p in paths if licences.is_reuse_licence(p))
    for path in found[:6]:
        kind, name = licences.classify(read(path))
        root.append({"path": path, "kind": kind, "name": name})
    for path in sorted((p for p in paths if licences.is_commercial_licence(p)), key=len)[:4]:
        kind, name = licences.classify(read(path))
        paid.append({"path": path, "kind": kind, "name": name})
    return root, paid


def busiest_branch(full, commits, last):
    """Commits in a year and the last commit date, for the busiest branch people work on.

    Some projects rewrite on a side branch for months, and their main branch looks abandoned.
    """
    owner, name = full.split("/")
    reply = json.loads(gh("graphql", "-f", f"query={BRANCHES}", "-f", f"owner={owner}", "-f",
                          f"name={name}"))
    recent = sorted(((ref["target"]["committedDate"][:10], ref["name"])
                     for ref in reply["data"]["repository"]["refs"]["nodes"]
                     if ref["target"].get("committedDate")
                     and not BOT_BRANCH.search(ref["name"])), reverse=True)
    best = (commits, last, None)
    for date, branch in recent[:4]:
        if date < str(YEAR_AGO):
            break
        found = json.loads(gh(f"repos/{full}/commits?per_page=100&since={YEAR_AGO}T00:00:00Z&sha="
                              + urllib.parse.quote(branch, safe="")))
        if len(found) > best[0]:
            best = (len(found), max(date, last or ""), branch)
    return best


def contributors(full):
    """How many people have committed, counting up to 100. None when GitHub won't say."""
    try:
        return len(json.loads(gh(f"repos/{full}/contributors?per_page=100", tries=2) or "[]"))
    except FetchError:
        return None


def from_github(repo):
    owner, name = repo.split("/")
    reply = json.loads(gh("graphql", "-f", f"query={QUERY}", "-f", f"owner={owner}", "-f",
                          f"name={name}", "-f", f"since={YEAR_AGO}T00:00:00Z"))
    data = reply["data"]["repository"]
    full = data["nameWithOwner"]
    tree = json.loads(gh(f"repos/{full}/git/trees/HEAD?recursive=1"))
    paths = [item["path"] for item in tree["tree"] if item["type"] == "blob"]
    # A symlinked licence file reads as its target's path, so follow it once.
    links = {i["path"] for i in tree["tree"] if i.get("mode") == "120000"}

    def read(path):
        url = f"repos/{full}/contents/{urllib.parse.quote(path)}"
        text = gh(url, "-H", "Accept: application/vnd.github.raw")
        if path in links and len(text) < 200 and text.strip() in paths:
            text = gh(f"repos/{full}/contents/{urllib.parse.quote(text.strip())}", "-H",
                      "Accept: application/vnd.github.raw")
        return text

    root, paid = read_licences(paths, read)
    head = (data["defaultBranchRef"] or {}).get("target") or {}
    release = data["latestRelease"]
    commits = (head.get("history") or {}).get("totalCount") or 0
    last, branch = (head.get("committedDate") or "")[:10] or None, None
    if commits < QUIET and not data["isArchived"]:
        commits, last, branch = busiest_branch(full, commits, last)
    return {
        "repo": full,
        "url": data["url"],
        "description": data["description"],
        "stars": data["stargazerCount"],
        "archived": data["isArchived"],
        "created": data["createdAt"][:10],
        "people": contributors(full),
        "language": (data["primaryLanguage"] or {}).get("name"),
        "homepage": data["homepageUrl"] or None,
        "last_commit": last,
        "commits_year": commits,
        "branch": branch,
        "release": release and {"tag": release["tagName"], "date": (release["publishedAt"] or "")[:10]},
        "host_licence": (data["licenseInfo"] or {}).get("spdxId"),
        "licences": root,
        "paid_licences": paid,
        "tree_truncated": tree.get("truncated", False),
    }


def from_gitlab(address):
    host, path = address.split("/", 1)
    api = f"https://{host}/api/v4/projects/{urllib.parse.quote(path, safe='')}"
    data = json.loads(get(api + "?license=true"))
    branch = urllib.parse.quote(data["default_branch"], safe="")
    paths, page = [], 1
    while listing := json.loads(get(f"{api}/repository/tree?per_page=100&page={page}&ref={branch}")):
        paths += [i["path"] for i in listing if i["type"] == "blob"]
        page += 1
    for folder in ("ee", "enterprise"):
        try:
            listing = json.loads(get(f"{api}/repository/tree?path={folder}&per_page=100&ref={branch}"))
        except urllib.error.HTTPError:
            continue
        paths += [i["path"] for i in listing if i["type"] == "blob"]
    root, paid = read_licences(paths, lambda p: get(
        f"{api}/repository/files/{urllib.parse.quote(p, safe='')}/raw?ref={branch}"))
    recent = f"{api}/repository/commits?since={YEAR_AGO}T00:00:00Z&per_page=100"
    commits, scope = json.loads(get(recent)), ""
    if len(commits) < QUIET:
        commits, scope = json.loads(get(recent + "&all=true")), "&all=true"
    latest = json.loads(get(f"{api}/repository/commits?per_page=1{scope}"))
    people = json.loads(get(f"{api}/repository/contributors?per_page=100"))
    return {
        "repo": address, "url": data["web_url"], "description": data["description"],
        "stars": data["star_count"], "archived": data.get("archived", False), "language": None,
        "created": data["created_at"][:10], "people": len(people),
        "homepage": None, "last_commit": latest[0]["committed_date"][:10],
        "commits_year": len(commits), "release": None,
        "host_licence": (data.get("license") or {}).get("key"),
        "licences": root, "paid_licences": paid, "tree_truncated": False,
    }


def from_codeberg(path):
    return from_gitea(f"codeberg.org/{path}")


def from_gitea(address):
    host, path = address.split("/", 1)
    api = f"https://{host}/api/v1/repos/{path}"
    data = json.loads(get(api))
    branch = data["default_branch"]
    listing = json.loads(get(f"{api}/contents?ref={branch}"))
    if any(i["path"] == "LICENSES" and i["type"] == "dir" for i in listing):
        listing += json.loads(get(f"{api}/contents/LICENSES?ref={branch}"))
    paths = [i["path"] for i in listing if i["type"] == "file"]
    root, paid = read_licences(paths, lambda p: get(f"{api}/raw/{urllib.parse.quote(p)}?ref={branch}"))
    commits = json.loads(get(f"{api}/commits?limit=50&stat=false&verification=false&files=false"))
    dates = [c["commit"]["committer"]["date"][:10] for c in commits]
    return {
        "repo": address, "url": data["html_url"], "description": data["description"],
        "stars": data["stars_count"], "archived": data["archived"], "language": data["language"],
        "created": data["created_at"][:10], "people": None,
        "homepage": data["website"] or None, "last_commit": dates[0],
        "commits_year": sum(d >= str(YEAR_AGO) for d in dates), "release": None,
        "host_licence": (data.get("licenses") or [None])[0],
        "licences": root, "paid_licences": paid, "tree_truncated": False,
    }


def fetch(address):
    if address.startswith("gitlab:"):
        facts = from_gitlab(address.removeprefix("gitlab:"))
    elif address.startswith("codeberg:"):
        facts = from_codeberg(address.removeprefix("codeberg:"))
    elif address.startswith("gitea:"):
        facts = from_gitea(address.removeprefix("gitea:"))
    else:
        facts = from_github(address)
    facts["fetched"] = str(TODAY)
    return facts


def collect(projects, ids):
    """Read these projects. Returns the facts, and what went wrong for the ones that failed."""
    found, failed = {}, {}

    def one(key):
        try:
            return key, fetch(projects[key][1]), None
        except (FetchError, OSError, KeyError, ValueError, TypeError) as error:
            return key, None, f"{type(error).__name__}: {error}"

    with ThreadPoolExecutor(8) as pool:
        for count, (key, result, error) in enumerate(pool.map(one, ids), 1):
            if error:
                failed[key] = error
            else:
                found[key] = result
            if count % 50 == 0:
                print(f"{count}/{len(ids)}", flush=True)
    return found, failed


def write(facts, projects):
    """Keep only projects that are still listed."""
    kept = {key: facts[key] for key in sorted(facts) if key in projects}
    TARGET.write_text(json.dumps(kept, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    return kept


def main(wanted):
    projects = tomllib.loads((ROOT / "data/projects.toml").read_text())["projects"]
    facts = json.loads(TARGET.read_text()) if TARGET.exists() else {}
    unknown = set(wanted) - set(projects)
    if unknown:
        sys.exit(f"not in data/projects.toml: {', '.join(sorted(unknown))}")
    found, failed = collect(projects, wanted or list(projects))
    kept = write(facts | found, projects)
    print(f"{len(found)} fetched, {len(failed)} failed, {len(kept)} in {TARGET.name}")
    for key, error in sorted(failed.items()):
        print(f"  {key} ({projects[key][1]}): {error}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
