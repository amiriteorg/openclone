"""Check projects for security problems before the catalogue lists them, and again while it does.

    python3 scripts/vet/vet.py root@machine setup                  make the VM image, once per machine
    python3 scripts/vet/vet.py root@machine --since origin/main    check what this branch adds
    python3 scripts/vet/vet.py root@machine weblate new=https://github.com/a/new
                                                                   check these, listed or not
    python3 scripts/vet/vet.py root@machine --due [number]         check listed ones again: those with another owner or a new
                                                                   big version first, then those checked longest ago
    python3 scripts/vet/vet.py --accept JOB id [id...]             you read what the job found in these, and they may stay
    python3 scripts/vet/vet.py root@machine --again JOB            scan an unfinished job's downloads again
    python3 scripts/vet/vet.py --read JOB                          print a finished job again

The machine needs Linux, KVM, QEMU and systemd. Reports land in .vet/, which isn't committed: they can
point at a hole or a leaked key that its owner doesn't know about yet. data/checks.json only says when each project was
checked, and which version. See docs/safety.md.
"""

import argparse
import collections
import datetime
import gzip
import io
import json
import math
import pathlib
import re
import shlex
import subprocess
import sys
import tarfile
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT / "scripts"))

import kept  # noqa: E402

HERE = "/opt/openclone-vet"
OUT = ROOT / ".vet"
CHECKS = ROOT / "data/checks.json"
KNOWN = kept.folder(".vet") / "known.json"  # what the last check of each project found, to compare the next one with
ROUND = 13  # weeks to get round the whole list
SIZE = 25  # projects in one job, so that one that fails doesn't cost the others
# guest.sh has the same line. Add a host by name, so that a list can't send the VM just anywhere.
ADDRESS = re.compile(r"https://(github\.com|gitlab\.com|codeberg\.org|gitlab\.gnome\.org|gitlab\.freedesktop\.org|"
                     r"gitlab\.nura\.eco|gitea\.wildfiregames\.com|git\.deuxfleurs\.fr|source\.mnt\.re|"
                     r"framagit\.org|invent\.kde\.org)/[A-Za-z0-9._/-]+")
TOOLS = {"alchemi": {0, 1}, "gitleaks": {0, 1}, "osv": {0, 1, 128}, "semgrep": {0, 1}, "signals": {0},
         "settings": {0}}
CRITICAL = 9.0
LITTLE = 300  # lines of code, below which a check says little


def listed(text):
    return tomllib.loads(text)["projects"]


def added(since):
    before = subprocess.run(["git", "show", f"{since}:data/projects.toml"], cwd=ROOT, check=True,
                            capture_output=True, text=True).stdout
    return changed(listed(before), listed((ROOT / "data/projects.toml").read_text()))


def changed(before, now):
    """New projects, and those with another address. Where one runs doesn't change what we'd download."""
    return [key for key in now if key not in before or now[key][:2] != before[key][:2]]


def owner(repo):
    return repo.lower().rpartition("/")[0]


def due(facts, checks, most=None):
    """The listed projects to check again, the most urgent first, each with why. A new owner or a rewrite is where a good project
    turns into a bad one. What had no commit since its last check has nothing new to read."""
    import leads  # only this needs it, and it reads half the catalogue's programs

    found = []
    for key, fact in facts.items():
        last = checks.get(key)
        if not last:
            found.append((0, "", key, "never checked"))
        elif owner(fact["repo"]) != owner(last["repo"]):
            found.append((1, last["on"], key, f"it was {last['repo']}, and is {fact['repo']}"))
        elif leads.big_release({"tag": last.get("release")}, fact["release"]):
            found.append((2, last["on"], key, f"version {fact['release']['tag']}"))
        elif (fact["last_commit"] or "") >= last["on"]:
            found.append((3, last["on"], key, f"last checked on {last['on']}"))
    return {key: why for _, _, key, why in sorted(found)[:most or math.ceil(len(facts) / ROUND)]}


def job_list(ids, facts):
    rows = []
    for key in ids:
        key, _, url = key.partition("=")
        if not url and key not in facts:
            raise SystemExit(f"{key} isn't in data/facts.json. Give its address too: {key}=https://…")
        url = url or facts[key]["url"]
        if not re.fullmatch(r"[a-z0-9-]+", key) or not ADDRESS.fullmatch(url):
            raise SystemExit(f"{key}: can't check {url}")
        rows.append(f"{key}\t{url}\n")
    return "".join(rows)


def ssh(machine, command, **more):
    return subprocess.run(["ssh", "-o", "BatchMode=yes", machine, command], check=True, **more)


def send(machine, folder, files):
    packed = io.BytesIO()
    with tarfile.open(fileobj=packed, mode="w") as tar:
        for name, body in files.items():
            entry = tarfile.TarInfo(name)
            entry.size, entry.mode = len(body), 0o644
            tar.addfile(entry, io.BytesIO(body))
    # Beside it first, and then each file in one move: somebody else can be sending, reading or running the same ones.
    there = shlex.quote(folder)
    ssh(machine, f"mkdir -p {there} && new=$(mktemp -d {there}/.new-XXXXXX) && trap 'rm -rf \"$new\"' EXIT && "
                 f"trap 'exit 1' HUP INT TERM && tar xf - --no-same-owner -C \"$new\" && mv -f \"$new\"/* {there}/", input=packed.getvalue())


def scripts():
    here = pathlib.Path(__file__).parent
    return {name: (here / name).read_bytes() for name in ("host.sh", "guest.sh", "signals.py")}


def bring_back(machine, job):
    folder = OUT / job
    raw = folder / "out.gz"
    with raw.open("wb") as file:
        ssh(machine, f"gzip -1 < /var/lib/private/openclone-vet/{job}/out-scan.raw", stdout=file)
    with gzip.open(raw) as stream, tarfile.open(fileobj=stream, mode="r|") as tar:
        tar.extractall(folder, filter="data")  # refuses links and paths that lead out of the folder
    raw.unlink()
    return folder


def read(path, default):
    try:
        return json.loads(path.read_text(errors="replace"))
    except (OSError, ValueError):
        return default


def digest(folder):
    """What the tools said about one project, small enough to compare."""
    status = dict(line.rsplit(" ", 1) for line in (folder / "status").read_text().splitlines() if " " in line)
    signals = read(folder / "signals.json", {})
    osv = read(folder / "osv.json", {}).get("results") or []
    worst = {}
    for source in osv:
        for package in source["packages"]:
            for group in package.get("groups", []):
                score = float(group.get("max_severity") or 0)
                key = (package["package"]["ecosystem"], package["package"]["name"], sorted(group["ids"])[0])
                worst[key] = max(worst.get(key, 0), score)
    unread = folder / "alchemi-unread.txt"
    return {
        "failed": sorted(tool for tool, fine in TOOLS.items() if int(status.get(tool, -1)) not in fine),
        "alchemi": dict(collections.Counter(f["ruleId"] for f in read(folder / "alchemi.json", []))),
        "alchemi_unread": len(unread.read_text(errors="replace").splitlines()) if unread.exists() else 0,
        "semgrep": dict(collections.Counter(r["check_id"].split(".")[-1]
                                            for r in read(folder / "semgrep.json", {}).get("results", []))),
        "secrets": dict(collections.Counter(f["RuleID"] for f in read(folder / "gitleaks.json", None) or [])),
        "no_lockfile": status.get("osv") == "128",
        "vulnerable": len(worst),
        "critical": sum(score >= CRITICAL for score in worst.values()),
        **{key: signals.get(key, []) for key in ("install_steps", "disguises", "programs", "piped_downloads",
                                                 "readme_downloads")},
        "code_lines": signals.get("code_lines", 0),
    }


def hidden(found):
    """What tries not to be seen. In tests and translations some of it is expected, and the words end with a bracket."""
    return [item for item in found["disguises"] if not item["what"].endswith("]")]


def foreign(found, url):
    """Downloads that the readme links to and that aren't the project's own."""
    own = (f"{url}/archive/", f"{url}/releases/", "https://img.shields.io/")
    return [item for item in found["readme_downloads"] if not item["what"].lower().startswith(own)]


def news(found, old, url):
    """What this check found and the last one didn't. Somebody has judged the rest already."""
    why = [f"{tool} didn't finish" for tool in found["failed"] if tool not in old["failed"]]
    for words, here, before in (("installs itself in another way", found["install_steps"], old["install_steps"]),
                                ("disguised", hidden(found), hidden(old)), ("a new bundled program", found["programs"], old["programs"]),
                                ("downloads and runs something", found["piped_downloads"], old["piped_downloads"]),
                                ("the readme links to a download", foreign(found, url), foreign(old, url))):
        seen = [(item["file"], item["what"]) for item in before]
        fresh = [item for item in here if (item["file"], item["what"]) not in seen]
        if fresh:
            more = f", and {len(fresh) - 1} more" if len(fresh) > 1 else ""
            why.append(f"{words}: {fresh[0]['file']}: {fresh[0]['what']}{more}")
    if found["code_lines"] < LITTLE <= old["code_lines"]:
        why.append(f"its code is gone: {found['code_lines']} lines, and it had {old['code_lines']}")
    return why


def reasons(found, url):
    """Why a person should look at this project before it is listed."""
    why = [f"{tool} didn't finish" for tool in found["failed"]]
    downloads = [s for s in found["install_steps"] if "[downloads]" in s["what"] or "coding agent" in s["what"]
                 or "folder is opened" in s["what"]]
    if downloads:
        why.append(f"runs something by itself: {downloads[0]['file']}: {downloads[0]['what']}")
    if disguised := hidden(found):
        why.append(f"{len(disguised)} disguised: {disguised[0]['file']}: {disguised[0]['what']}")
    if links := foreign(found, url):
        why.append(f"the readme links to a download: {links[0]['what']}")
    if found["code_lines"] < LITTLE:
        why.append(f"hardly any code here ({found['code_lines']} lines), so the check says little")
    return why


def settle(folder, ids, found):
    """Write down that these were checked, and keep what was found for the next time. The public file only gets the date and version."""
    facts, checks, known = read(ROOT / "data/facts.json", {}), read(CHECKS, {}), read(KNOWN, {})
    urls = dict(line.split("\t") for line in (folder / "list.tsv").read_text().splitlines())
    commits = {row[0]: row[2] for row in (line.split("\t") for line in (folder / "fetch.tsv").read_text().splitlines()) if row[1] == "ok"}
    day = datetime.datetime.strptime(folder.name[:8], "%Y%m%d").date()
    for key in ids:
        if key not in facts or facts[key]["url"] != urls[key]:
            continue  # not listed, or the list has another address by now
        release = (facts[key]["release"] or {}).get("tag")
        checks[key] = {"on": str(day), "repo": facts[key]["repo"], "commit": commits[key][:12]} | ({"release": release} if release else {})
        known[key] = {"url": urls[key]} | found[key]
    KNOWN.parent.mkdir(parents=True, exist_ok=True)
    for file, body in ((CHECKS, {key: checks[key] for key in sorted(checks) if key in facts}), (KNOWN, known)):
        beside = file.with_suffix(".new")
        beside.write_text("{\n" + ",\n".join(f"{json.dumps(key)}: {json.dumps(value)}" for key, value in body.items()) + "\n}\n")
        beside.replace(file)  # in one move, because another check can be reading it


def report(folder):
    """Print what a job found. Returns everything by project, and the ones somebody has to look at."""
    fetched = [line.split("\t") for line in (folder / "fetch.tsv").read_text().splitlines()]
    found = {row[0]: digest(folder / row[0]) for row in fetched if row[1] == "ok"}
    missing = [row[0] for row in fetched if row[1] != "ok"]
    (folder / "digest.json").write_text(json.dumps(found, indent=1))
    urls = dict(line.split("\t") for line in (folder / "list.tsv").read_text().splitlines())
    known, look = read(KNOWN, {}), {}
    for key, value in found.items():
        url, old = urls[key].lower(), known.get(key)
        look[key] = news(value, old, url) if old and old["url"].lower() == url else reasons(value, url)
    look = {key: why for key, why in look.items() if why}
    print(f"{len(found)} checked, {len(missing)} not downloaded{': ' + ', '.join(missing) if missing else ''}")
    print(f"\nLook at these {len(look)}. For a project that was checked before, this is what is new:")
    for key, why in look.items():
        print(f"  {key}: " + "; ".join(why))
    total = lambda name: sum(bool(value[name]) for value in found.values())
    print("\nProjects with at least one:")
    for name, words in {"critical": "critical known hole in a dependency", "vulnerable": "known hole in a dependency",
                        "secrets": "possible key or password in the code", "alchemi": "finding from Alchemi",
                        "semgrep": "finding from Semgrep", "programs": "bundled program",
                        "alchemi_unread": "file Alchemi couldn't read", "no_lockfile": "no list of dependencies to check"}.items():
        print(f"  {total(name):4} {words}")
    print("\nA finding is a reason to look, not proof. No finding doesn't mean safe.")
    return found, look


def run(machine, ids, facts):
    """One job: download, scan, bring back the reports and print them."""
    rows, job = job_list(ids, facts), datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    (OUT / job).mkdir(parents=True)
    (OUT / job / "list.tsv").write_text(rows)
    send(machine, f"{HERE}/jobs/{job}", {"list.tsv": rows.encode()})
    print(f"Job {job}: {len(ids)} projects", flush=True)
    ssh(machine, f"bash {HERE}/host.sh fetch {job}")
    finish(machine, job)


def finish(machine, job):
    ssh(machine, f"bash {HERE}/host.sh scan {job}")
    folder = bring_back(machine, job)
    ssh(machine, f"bash {HERE}/host.sh clean {job}")
    found, look = report(folder)
    settle(folder, found.keys() - look.keys(), found)
    if look:
        print(f"Read those {len(look)} first. Then, for the ones that may stay:\n  python3 scripts/vet/vet.py --accept {job} {' '.join(look)}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("machine", nargs="?")
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--since", metavar="COMMIT")
    parser.add_argument("--again", metavar="JOB")
    parser.add_argument("--read", metavar="JOB")
    parser.add_argument("--due", metavar="NUMBER", nargs="?", type=int, const=0)
    parser.add_argument("--accept", metavar="JOB")
    args = parser.parse_args()
    if args.read:
        report(OUT / args.read)
        return
    if args.accept:
        ids = [word for word in (args.machine, *args.ids) if word]
        found = read(OUT / args.accept / "digest.json", {})
        if not ids or not set(ids) <= set(found):
            parser.error("name projects of that job, the ones that you read")
        settle(OUT / args.accept, ids, found)
        print(f"{', '.join(ids)}: written down in data/checks.json. Commit that file.")
        return
    if not args.machine or not (args.ids or args.since or args.again or args.due is not None):
        parser.error("name a machine, and then projects, --since, --due or setup")
    if args.machine.startswith("-"):
        parser.error("that isn't a machine")
    if args.ids == ["setup"]:
        send(args.machine, HERE, scripts())
        ssh(args.machine, f"bash {HERE}/host.sh build")
        return
    send(args.machine, HERE, scripts())
    if args.again:
        finish(args.machine, args.again)
        return
    facts, again = json.loads((ROOT / "data/facts.json").read_text()), {}
    if args.due is not None:
        again = due(facts, read(CHECKS, {}), args.due)
        print("\n".join(f"  {key}: {why}" for key, why in again.items() if not why.startswith("last checked")), flush=True)
    ids = list(dict.fromkeys(args.ids + (added(args.since) if args.since else []) + list(again)))
    if not ids:
        print("There is nothing to check.")
        return
    job_list(ids, facts)  # so that a wrong name stops it now, and not after hours
    broken = 0
    for start in range(0, len(ids), SIZE):
        try:
            run(args.machine, ids[start:start + SIZE], facts)
        except subprocess.CalledProcessError as error:
            broken += 1
            print(f"This job stopped: {error.cmd[-1]} failed.", flush=True)
    if broken:
        sys.exit(f"{broken} jobs didn't finish, so their projects are still due.")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        sys.exit(f"Stopped: {error.cmd[-1]} failed.")
