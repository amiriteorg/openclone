"""Use a program on a desktop inside a throwaway VM, with mouse, keyboard and pen, as a person would.

    python3 scripts/try/desk.py root@machine photoshop gimp fetch           download it and the test files, once
    python3 scripts/try/desk.py root@machine photoshop gimp open            start a clean desktop. It keeps running
    python3 scripts/try/desk.py root@machine photoshop gimp run 'key ctrl+o'    hand.sh has the commands
    python3 scripts/try/desk.py root@machine photoshop gimp see shot.jpg    a picture of the screen
    python3 scripts/try/desk.py root@machine photoshop gimp put here there
    python3 scripts/try/desk.py root@machine photoshop gimp get there here
    python3 scripts/try/desk.py root@machine photoshop gimp close           end the desktop
    python3 scripts/try/desk.py root@machine photoshop gimp repeat          do all written jobs again, side by side
    python3 scripts/try/desk.py root@machine photoshop gimp repeat light    only the desktop with that job
    python3 scripts/try/desk.py root@machine photoshop gimp clean           delete the downloads too

The jobs are in tried/photoshop.toml. The machine is one that vet.py has set up. The programs run without a
network. --desk 2 is a second desktop with the same program. See docs/trying.md.
"""

import argparse
import base64
import concurrent.futures
import datetime
import filecmp
import gzip
import hashlib
import json
import os
import pathlib
import re
import secrets
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import tomllib
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "scripts/vet"))
import vet  # noqa: E402

# macOS allows 104 letters for the path of such a line, and a worktree's own path can be too long for that.
LINK = ["-o", "BatchMode=yes", "-o", "ControlMaster=auto", "-o", "ControlPath=~/.ssh/openclone-%C", "-o", "ControlPersist=300",
        "-o", "ServerAliveInterval=30"]
# A file, or a container image without a tag, because a tag can mean another image tomorrow. Its checksum says which one.
ADDRESS = re.compile(r"https://\S+|docker://[a-z0-9][a-z0-9.-]*\.[a-z]+(/[a-z0-9][a-z0-9._-]*)+")
UNPACKING = threading.Lock()
APART = 1  # second
MOST, MANY = 20_000_000_000, 10_000  # bytes and files from one desk. A program in there could send back an archive that never ends
NAMES = 20_000_000  # bytes for all names in an archive
PACK = ("rm -rf ~/pieces; mkdir -p ~/pieces ~/work/out; set -o pipefail; "
        "{ tar c -C ~/work/out . | gzip -1 | split -b 150M - ~/pieces/; } 2> ~/pieces.txt || { cat ~/pieces.txt; exit 1; }; ls ~/pieces/*")


def material(plan):
    """The test files. They are downloaded once and kept in .vet/material, however many programs are tried."""
    files = {}
    for item in plan["material"].values():
        kept = vet.OUT / "material" / item["sha256"]
        if not kept.exists():
            request = urllib.request.Request(item["url"], headers={"User-Agent": "test-material/1.0"})
            with urllib.request.urlopen(request, timeout=300) as answer:
                body = answer.read()
            if hashlib.sha256(body).hexdigest() != item["sha256"]:
                raise SystemExit(f"{item['file']} isn't the file it was. Look at {item['page']}")
            kept.parent.mkdir(parents=True, exist_ok=True)
            kept.write_bytes(body)
        files[f"material-{pathlib.PurePath(item['file']).name}"] = kept.read_bytes()
    return files


def job_files(plan, name):
    program = plan["programs"][name]
    # A file is pinned by its checksum, a repository by its commit.
    downloads = [(file["name"], file.get("sha256") or file["commit"], file["url"]) for file in program["files"]]
    for row in downloads:
        if any(set(value) & set("\t\n") for value in row) or not ADDRESS.fullmatch(row[2]) or "/" in row[0]:
            raise SystemExit(f"Can't download {row}")
    files = {name: (HERE / name).read_bytes() for name in ("desk.sh", "ears.py", "pen.py", "drawn.py", "hand.sh")}
    for own in ("*.py", "*.xz", f"{name}*.sh"):  # a test file of our own has no address, so it is packed and comes along
        files.update({file.name: file.read_bytes() for file in (ROOT / "tried" / plan["tool"]).glob(own)})
    files["prepare.sh"] = (ROOT / "tried" / plan["tool"] / "prepare.sh").read_bytes()
    files["build.sh"] = (program.get("build", "") + "\n").encode()
    files["downloads.tsv"] = "".join("\t".join(row) + "\n" for row in downloads).encode()
    files["packages.txt"] = "".join(f"{package}\n" for package in program.get("packages", [])).encode()
    return files


def host(machine, *words):
    subprocess.run(["ssh", *LINK, machine, " ".join(["bash", f"{vet.HERE}/host.sh", *map(str, words)])], check=True, capture_output=True)


def talk(machine, job, desk, message):
    number = secrets.token_hex(8)
    body = json.dumps(message | {"id": number}).encode()
    done = subprocess.run(["ssh", *LINK, machine, f"bash {vet.HERE}/host.sh talk {job} {desk}"], check=True,
                          input=len(body).to_bytes(8, "big") + body, capture_output=True).stdout
    reply = json.loads(done[8:])
    if not isinstance(reply, dict) or type(reply.get("code")) is not int:
        raise SystemExit(f"The answer of desk {desk} makes no sense.")
    if reply.get("id") != number:  # the one who sent that message was gone before the desk had done it
        raise SystemExit(f"Desk {desk} answered an earlier command, not this one. Close it and open it again.")
    return reply


def whole(data, reply):
    """A bad memory chip once changed a file on its way, and nothing said so."""
    if hashlib.sha256(data).hexdigest() != reply["sha256"]:
        raise SystemExit("The file changed on the way. Test the machine's memory.")
    return data


def bring_back(machine, job, desk, folder):
    """Everything in ~/work/out, in pieces that fit through the line. Whatever runs in the VM could have written the answer."""
    listed = talk(machine, job, desk, {"seconds": 1800, "run": PACK})
    said = base64.b64decode(listed.get("out", "")).decode(errors="replace")
    if listed["code"]:
        raise SystemExit(f"Can't pack its files: {said!r:.300}")
    pieces = said[:100_000].split()
    if len(pieces) > 200:
        raise SystemExit("Its files are too large.")
    with tempfile.TemporaryFile() as packed:
        for piece in pieces:
            reply = talk(machine, job, desk, {"get": piece})
            if "data" not in reply:
                raise SystemExit(f"Can't get {piece!r:.100}")
            packed.write(whole(base64.b64decode(reply["data"]), reply))
            if packed.tell() > MOST:
                raise SystemExit("Its files are too large.")
        packed.seek(0)
        with UNPACKING:
            unpack(packed, desk, folder)


class Careful:
    """The unpacked archive, for tarfile. Outside the files there are only names, and it reads those into memory before anybody can look at
    them. It jumps over what it doesn't want, and that has to be unpacked too. So there is a limit for both, and this only goes forward."""

    def __init__(self, packed):
        self.plain, self.left, self.at = gzip.GzipFile(fileobj=packed, mode="rb"), NAMES, 0

    def tell(self):
        return self.at

    def read(self, size=-1):
        data = self.plain.read(self.left + 1 if size < 0 else min(size, self.left + 1))
        self.at += len(data)
        self.left -= len(data)
        if self.left < 0 or self.at > MOST + NAMES:
            raise SystemExit("Its archive makes no sense.")
        return data

    def seek(self, offset):
        if not self.at <= offset <= MOST + NAMES:
            raise SystemExit("Its archive makes no sense.")
        while self.at < offset:
            data = self.plain.read(min(offset - self.at, 1 << 20))
            if not data:
                break
            self.at += len(data)


def unpack(packed, desk, folder):
    """Plain files only, inside the folder, and no more than fits."""
    size = 0
    plain = Careful(packed)
    with tarfile.open(fileobj=plain, mode="r:") as tar, tempfile.TemporaryDirectory(dir=folder) as beside:
        for number, entry in enumerate(tar):
            size += entry.size
            if size > MOST or number >= MANY:
                raise SystemExit("Its files are too large, or too many.")
            if entry.size < 0 or tar.pax_headers:  # tar never writes these here. They get around the limits
                raise SystemExit("Its archive makes no sense.")
            tar.members.clear()  # it keeps them all otherwise
            if not entry.isfile():
                continue
            there = pathlib.Path(folder, *(part for part in entry.name.split("/") if part not in ("", ".")))
            if ".." in there.relative_to(folder).parts or there == pathlib.Path(folder):
                raise SystemExit(f"A file wants to leave the folder: {entry.name!r:.100}")
            there.parent.mkdir(parents=True, exist_ok=True)
            copy = pathlib.Path(beside, "copy")
            names, plain.left = plain.left, plain.left + entry.size
            with tar.extractfile(entry) as inside, copy.open("wb") as outside:
                shutil.copyfileobj(inside, outside)
            plain.left = names
            if there.is_file() and not filecmp.cmp(copy, there, shallow=False):
                print(f"Two desks made {str(there.relative_to(folder))!r}. The one of desk {desk} is kept.", flush=True)
            os.replace(copy, there)


def sit(machine, job, desk, program, processors, runs, folder):
    """One desk: its jobs in their order, and then what they made. Returns the jobs that worked, with their seconds, and whether it is closed."""
    did, ours, closed = {}, False, True
    try:
        host(machine, "desk", job, desk, processors)  # if this fails, host.sh ends what it began, and the desk can be somebody else's
        ours = True
        for run in runs:
            began = time.monotonic()
            reply = talk(machine, job, desk, {"run": f". /opt/{program}.sh; {run}", "seconds": 7200})
            seconds = time.monotonic() - began
            with (folder / f"desk-{desk}.log").open("ab") as log:
                log.write(f"\n== {run}: {seconds:.0f} s, code {reply['code']}\n".encode() + base64.b64decode(reply["out"]))
            print(f"{datetime.datetime.now():%H:%M:%S}  desk {desk}  {seconds:5.0f} s  {'FAILED  ' if reply['code'] else ''}{run}", flush=True)
            if reply["code"]:
                talk(machine, job, desk, {"run": f"shot stopped-{desk}"})
                break  # the next ones need what this one makes
            did[run] = seconds
        bring_back(machine, job, desk, folder / "out")
    except (Exception, SystemExit) as error:  # the other desks go on, whatever it is
        did.clear()  # without its files a job is worth nothing
        why = (getattr(error, "stderr", None) or b"").decode(errors="replace").strip() or f"{type(error).__name__}: {error}"
        print(f"Desk {desk}: {why}", flush=True)
    finally:
        try:
            if ours:
                host(machine, "close", job, desk)
        except subprocess.CalledProcessError:
            closed = False
            print(f"Desk {desk} may still be open. Close it with --desk {desk} close.", flush=True)
    return did, closed


def repeat(machine, job, program, processors, desks, only, folder):
    """Do the written jobs again. Every list in "desks" gets a clean desktop of its own, and they all work at once."""
    only = {name.replace("-", "_").strip("_") for name in only}
    named = {number: {run.split()[-1].strip("_") for run in runs} for number, runs in enumerate(desks, 1)}
    if only - set().union(*named.values()):
        raise SystemExit(f"There is no {', '.join(sorted(only - set().union(*named.values())))} in the steps.")
    desks = {number: runs for number, runs in enumerate(desks, 1) if not only or only & named[number]}
    (folder / "out").mkdir(parents=True, exist_ok=True)
    began = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(len(desks)) as pool:
        work = {}
        for number, runs in desks.items():
            work[number] = pool.submit(sit, machine, job, number, program, processors, runs, folder)
            time.sleep(APART)  # the first lists are the longest, so they get the first places
    did, missing, all_closed = {}, [], True
    for number, runs in desks.items():
        did[number], closed = work[number].result()
        missing += [run for run in runs if run not in did[number]]
        all_closed = all_closed and closed
    alone = sum(seconds for done in did.values() for seconds in done.values())
    print(f"{(time.monotonic() - began) / 60:.1f} minutes. One after the other, the jobs alone take {alone / 60:.1f}. Everything is in {folder}")
    if missing:
        print("Not done: " + ", ".join(missing))
    return int(bool(missing) or not all_closed)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("machine")
    parser.add_argument("tool")
    parser.add_argument("program")
    parser.add_argument("what", choices=["fetch", "open", "run", "see", "put", "get", "close", "repeat", "clean"])
    parser.add_argument("rest", nargs="*")
    parser.add_argument("--seconds", type=int, default=120)
    parser.add_argument("--desk", type=int, default=1, choices=range(1, 100), metavar="N")
    args = parser.parse_args()
    if args.machine.startswith("-"):
        parser.error("that isn't a machine")
    job = f"desk-{args.tool}-{args.program}"
    if args.what in ("fetch", "open", "repeat"):
        plan = tomllib.loads((ROOT / f"tried/{args.tool}.toml").read_text())
        processors = int(plan["programs"][args.program].get("processors", 8))
        vet.send(args.machine, vet.HERE, vet.scripts())
        files = job_files(plan, args.program) | (material(plan) if args.what == "fetch" else {})
        vet.send(args.machine, f"{vet.HERE}/jobs/{job}", files)
        if args.what == "fetch":
            vet.ssh(args.machine, f"bash {vet.HERE}/host.sh fetch {job}")
        elif args.what == "open":  # it keeps running after this command, and for at most 12 hours
            host(args.machine, "desk", job, args.desk, processors)
        else:
            folder = vet.OUT / "repeats" / f"{args.tool}-{args.program}-{datetime.datetime.now():%Y%m%d-%H%M%S}"
            return repeat(args.machine, job, args.program, processors, plan["programs"][args.program]["desks"], args.rest, folder)
    elif args.what == "clean":
        vet.ssh(args.machine, f"bash {vet.HERE}/host.sh clean {job}")
    elif args.what == "close":
        host(args.machine, "close", job, args.desk)
    else:
        if args.what == "see":
            shown = talk(args.machine, job, args.desk, {"run": "import -window root -quality 85 /run/desk/see.jpg"})
            args.rest = ["/run/desk/see.jpg", *args.rest]
        if args.what in ("see", "get"):
            shown = talk(args.machine, job, args.desk, {"get": args.rest[0]})
            if "data" in shown:
                pathlib.Path(args.rest[1]).write_bytes(whole(base64.b64decode(shown["data"]), shown))
        elif args.what == "put":
            data = pathlib.Path(args.rest[0]).read_bytes()
            shown = talk(args.machine, job, args.desk, {"put": args.rest[1], "data": base64.b64encode(data).decode()})
            if not shown["code"]:
                whole(data, shown)
        else:
            shown = talk(args.machine, job, args.desk, {"run": " ".join(args.rest), "seconds": args.seconds})
        sys.stdout.write(base64.b64decode(shown.get("out", "")).decode(errors="replace"))
        return shown["code"]


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        sys.stderr.write((error.stderr or b"").decode(errors="replace"))
        sys.exit(f"Stopped: {error.cmd[-1]} failed.")
