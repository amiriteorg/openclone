"""Check projects for security problems before the catalogue lists them.

    python3 scripts/vet/vet.py root@machine setup                  make the VM image, once per machine
    python3 scripts/vet/vet.py root@machine --since origin/main    check what this branch adds
    python3 scripts/vet/vet.py root@machine weblate new=https://github.com/a/new
                                                                   check these, listed or not
    python3 scripts/vet/vet.py root@machine --again JOB            scan an unfinished job's downloads again
    python3 scripts/vet/vet.py --read JOB                          print a finished job again

The machine needs Linux, KVM, QEMU and systemd. Reports land in .vet/, which isn't committed: they can
point at a hole or a leaked key that its owner doesn't know about yet. See docs/safety.md.
"""

import argparse
import collections
import datetime
import gzip
import io
import json
import pathlib
import re
import shlex
import subprocess
import sys
import tarfile
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
HERE = "/opt/openclone-vet"
OUT = ROOT / ".vet"
# guest.sh has the same line. Add a host by name, so that a list can't send the VM just anywhere.
ADDRESS = re.compile(r"https://(github\.com|gitlab\.com|codeberg\.org|gitlab\.gnome\.org|gitlab\.freedesktop\.org|"
                     r"gitlab\.nura\.eco|gitea\.wildfiregames\.com|git\.deuxfleurs\.fr|source\.mnt\.re|"
                     r"framagit\.org|invent\.kde\.org)/[A-Za-z0-9._/-]+")
TOOLS = {"alchemi": {0, 1}, "gitleaks": {0, 1}, "osv": {0, 1, 128}, "semgrep": {0, 1}, "signals": {0},
         "settings": {0}}
CRITICAL = 9.0


def listed(text):
    return tomllib.loads(text)["projects"]


def added(since):
    before = subprocess.run(["git", "show", f"{since}:data/projects.toml"], cwd=ROOT, check=True,
                            capture_output=True, text=True).stdout
    return changed(listed(before), listed((ROOT / "data/projects.toml").read_text()))


def changed(before, now):
    """New projects, and those with another address. Where one runs doesn't change what we'd download."""
    return [key for key in now if key not in before or now[key][:2] != before[key][:2]]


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


def reasons(found, url):
    """Why a person should look at this project before it is listed."""
    why = [f"{tool} didn't finish" for tool in found["failed"]]
    downloads = [s for s in found["install_steps"] if "[downloads]" in s["what"] or "coding agent" in s["what"]
                 or "folder is opened" in s["what"]]
    if downloads:
        why.append(f"runs something by itself: {downloads[0]['file']}: {downloads[0]['what']}")
    hidden = [d for d in found["disguises"] if not d["what"].endswith("]")]
    if hidden:
        why.append(f"{len(hidden)} disguised: {hidden[0]['file']}: {hidden[0]['what']}")
    own = (f"{url}/archive/", f"{url}/releases/")
    foreign = [d["what"] for d in found["readme_downloads"]
               if not d["what"].lower().startswith((*own, "https://img.shields.io/"))]
    if foreign:
        why.append(f"the readme links to a download: {foreign[0]}")
    if found["code_lines"] < 300:
        why.append(f"hardly any code here ({found['code_lines']} lines), so the check says little")
    return why


def report(folder):
    fetched = [line.split("\t") for line in (folder / "fetch.tsv").read_text().splitlines()]
    found = {row[0]: digest(folder / row[0]) for row in fetched if row[1] == "ok"}
    missing = [row[0] for row in fetched if row[1] != "ok"]
    (folder / "digest.json").write_text(json.dumps(found, indent=1))
    urls = dict(line.split("\t") for line in (folder / "list.tsv").read_text().splitlines())
    look = {key: why for key, value in found.items() if (why := reasons(value, urls[key].lower()))}
    print(f"{len(found)} checked, {len(missing)} not downloaded{': ' + ', '.join(missing) if missing else ''}")
    print(f"\nLook at these {len(look)} before listing them:")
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


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("machine", nargs="?")
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--since", metavar="COMMIT")
    parser.add_argument("--again", metavar="JOB")
    parser.add_argument("--read", metavar="JOB")
    args = parser.parse_args()
    if args.read:
        report(OUT / args.read)
        return
    if not args.machine or not (args.ids or args.since or args.again):
        parser.error("name a machine, and then projects, --since or setup")
    if args.machine.startswith("-"):
        parser.error("that isn't a machine")
    if args.ids == ["setup"]:
        send(args.machine, HERE, scripts())
        ssh(args.machine, f"bash {HERE}/host.sh build")
        return
    send(args.machine, HERE, scripts())
    job = args.again
    if not job:
        ids = list(dict.fromkeys(args.ids + (added(args.since) if args.since else [])))
        if not ids:
            print("Nothing was added.")
            return
        rows = job_list(ids, json.loads((ROOT / "data/facts.json").read_text()))
        job = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        (OUT / job).mkdir(parents=True)
        (OUT / job / "list.tsv").write_text(rows)
        send(args.machine, f"{HERE}/jobs/{job}", {"list.tsv": rows.encode()})
        print(f"Job {job}: {len(ids)} projects", flush=True)
        ssh(args.machine, f"bash {HERE}/host.sh fetch {job}")
    ssh(args.machine, f"bash {HERE}/host.sh scan {job}")
    folder = bring_back(args.machine, job)
    ssh(args.machine, f"bash {HERE}/host.sh clean {job}")
    report(folder)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        sys.exit(f"Stopped: {error.cmd[-1]} failed.")
