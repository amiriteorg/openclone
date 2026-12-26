"""Use a program on a desktop inside a throwaway VM, with mouse, keyboard and pen, as a person would.

    python3 scripts/try/desk.py root@machine photoshop gimp fetch           download it and the test files, once
    python3 scripts/try/desk.py root@machine photoshop gimp open            start a clean desktop. It keeps running
    python3 scripts/try/desk.py root@machine photoshop gimp run 'key ctrl+o'    hand.sh has the commands
    python3 scripts/try/desk.py root@machine photoshop gimp see shot.jpg    a picture of the screen
    python3 scripts/try/desk.py root@machine photoshop gimp put here there
    python3 scripts/try/desk.py root@machine photoshop gimp get there here
    python3 scripts/try/desk.py root@machine photoshop gimp close           end the desktop
    python3 scripts/try/desk.py root@machine photoshop gimp clean           delete the downloads too

The jobs are in tried/photoshop.toml. The machine is one that vet.py has set up. The programs run without a
network. See docs/trying.md.
"""

import argparse
import base64
import hashlib
import json
import pathlib
import subprocess
import sys
import tomllib
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "scripts/vet"))
import vet  # noqa: E402

LINK = ["-o", "BatchMode=yes", "-o", "ControlMaster=auto", "-o", f"ControlPath={ROOT}/.vet/%C", "-o", "ControlPersist=300"]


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


def job_files(plan, program):
    program = plan["programs"][program]
    # A file is pinned by its checksum, a repository by its commit.
    downloads = [(file["name"], file.get("sha256") or file["commit"], file["url"]) for file in program["files"]]
    for row in downloads:
        if any(set(value) & set("\t\n") for value in row) or not row[2].startswith("https://") or "/" in row[0]:
            raise SystemExit(f"Can't download {row}")
    files = {name: (HERE / name).read_bytes() for name in ("desk.sh", "ears.py", "pen.py", "hand.sh")}
    files.update({file.name: file.read_bytes() for file in (ROOT / "tried" / plan["tool"]).glob("*.py")})
    files["prepare.sh"] = (ROOT / "tried" / plan["tool"] / "prepare.sh").read_bytes()
    files["build.sh"] = (program.get("build", "") + "\n").encode()
    files["downloads.tsv"] = "".join("\t".join(row) + "\n" for row in downloads).encode()
    files["packages.txt"] = "".join(f"{package}\n" for package in program.get("packages", [])).encode()
    return files


def talk(machine, job, message):
    body = json.dumps(message).encode()
    done = subprocess.run(["ssh", *LINK, machine, f"bash {vet.HERE}/host.sh talk {job}"], check=True,
                          input=len(body).to_bytes(8, "big") + body, capture_output=True).stdout
    return json.loads(done[8:])


def whole(data, reply):
    """A bad memory chip once changed a file on its way, and nothing said so."""
    if hashlib.sha256(data).hexdigest() != reply["sha256"]:
        raise SystemExit("The file changed on the way. Test the machine's memory.")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("machine")
    parser.add_argument("tool")
    parser.add_argument("program")
    parser.add_argument("what", choices=["fetch", "open", "run", "see", "put", "get", "close", "clean"])
    parser.add_argument("rest", nargs="*")
    parser.add_argument("--seconds", type=int, default=120)
    args = parser.parse_args()
    if args.machine.startswith("-"):
        parser.error("that isn't a machine")
    job = f"desk-{args.tool}-{args.program}"
    if args.what in ("fetch", "open"):
        plan = tomllib.loads((ROOT / f"tried/{args.tool}.toml").read_text())
        vet.send(args.machine, vet.HERE, vet.scripts())
        files = job_files(plan, args.program) | (material(plan) if args.what == "fetch" else {})
        vet.send(args.machine, f"{vet.HERE}/jobs/{job}", files)
        if args.what == "fetch":
            vet.ssh(args.machine, f"bash {vet.HERE}/host.sh fetch {job}")
        else:  # it keeps running after this command, and for at most 12 hours
            vet.ssh(args.machine, f"rm -f /var/lib/private/openclone-vet/{job}/console-desk.log; "
                                  f"setsid nohup bash {vet.HERE}/host.sh desk {job} > {vet.HERE}/jobs/{job}/desk.log 2>&1 < /dev/null &")
            vet.ssh(args.machine, f"bash {vet.HERE}/host.sh ready {job}")
    elif args.what == "clean":
        vet.ssh(args.machine, f"bash {vet.HERE}/host.sh clean {job}")
    elif args.what == "close":
        talk(args.machine, job, {"stop": True})
    elif args.what == "put":
        data = pathlib.Path(args.rest[0]).read_bytes()
        whole(data, talk(args.machine, job, {"put": args.rest[1], "data": base64.b64encode(data).decode()}))
    else:
        if args.what == "see":
            shown = talk(args.machine, job, {"run": "import -window root -quality 85 /run/desk/see.jpg"})
            args.rest = ["/run/desk/see.jpg", *args.rest]
        if args.what in ("see", "get"):
            shown = talk(args.machine, job, {"get": args.rest[0]})
            if "data" in shown:
                pathlib.Path(args.rest[1]).write_bytes(whole(base64.b64decode(shown["data"]), shown))
        else:
            shown = talk(args.machine, job, {"run": " ".join(args.rest), "seconds": args.seconds})
        sys.stdout.write(base64.b64decode(shown.get("out", "")).decode(errors="replace"))
        return shown["code"]


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        sys.stderr.write((error.stderr or b"").decode(errors="replace"))
        sys.exit(f"Stopped: {error.cmd[-1]} failed.")
