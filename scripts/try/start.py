"""Install and start a program on one of GitHub's Windows or Mac machines, and note what a new user would meet.

    python scripts/try/start.py list [program]             every download, as the workflow's list of machines
    python scripts/try/start.py run texturecraft macos     only on GitHub's own machines, which are thrown away

data/starts.toml has the downloads. `run` leaves a picture of the screen and a .json with the facts in starts/. It
fails if the download is wrong, or no window comes. See docs/trying.md.
"""

import ctypes
import hashlib
import json
import os
import pathlib
import platform
import shutil
import subprocess
import sys
import time
import tomllib
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
MACHINES = {"windows": "windows-2025", "macos": "macos-26"}
PATIENCE = 300  # seconds for the first window: the first start is slow on these machines
STAYS = 30  # seconds the window has to stay open
SMALLEST = (400, 300)  # anything smaller is a message
STYLE, FRAME = -16, 0x00C40000  # on Windows: GWL_STYLE, and WS_CAPTION or WS_THICKFRAME, which welcome pictures don't have

# Every window on the screen: its owner, the owner's name, its size, and whether it's an ordinary one. A welcome picture
# can be as big as a window, but it lies on a higher layer. Names of owners need no permission, titles would.
MAC_WINDOWS = """
import CoreGraphics
import Foundation
let all = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]] ?? []
let windows = all.map { w -> [Any] in
    let size = w["kCGWindowBounds"] as? [String: Any] ?? [:]
    return [w["kCGWindowOwnerPID"] ?? 0, w["kCGWindowOwnerName"] ?? "", size["Width"] ?? 0, size["Height"] ?? 0, w["kCGWindowLayer"] as? Int == 0]
}
print(String(data: try! JSONSerialization.data(withJSONObject: windows), encoding: .utf8)!)
"""
WINDOWS_PICTURE = """
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$all = [System.Windows.Forms.SystemInformation]::VirtualScreen
$picture = New-Object System.Drawing.Bitmap $all.Width, $all.Height
[System.Drawing.Graphics]::FromImage($picture).CopyFromScreen($all.Location, [System.Drawing.Point]::Empty, $all.Size)
$picture.Save($env:PICTURE)
"""


def plan():
    return tomllib.loads((ROOT / "data/starts.toml").read_text(encoding="utf-8"))


def listing(only=""):
    """One machine for each download, in the form GitHub wants."""
    found = [{"program": key, "system": system, "machine": MACHINES[system]}
             for key, program in plan().items() for system in MACHINES if system in program and only in ("", key)]
    if not found:
        raise SystemExit(f"data/starts.toml has no {only}")
    return {"include": found}


def said(*command, **more):
    """What a command prints, on both outputs, and whether it was content."""
    done = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=900, **more)
    return done.returncode == 0, (done.stdout + done.stderr).strip()


def fetch(url, sha256, folder):
    """The download, if it is the file its makers published."""
    file = folder / url.rsplit("/", 1)[1]
    request = urllib.request.Request(url, headers={"User-Agent": "openclone-start-check"})
    with urllib.request.urlopen(request, timeout=120) as answer, file.open("wb") as out:
        shutil.copyfileobj(answer, out)
    with file.open("rb") as whole:
        found = hashlib.file_digest(whole, "sha256").hexdigest()
    if found != sha256:
        raise SystemExit(f"{file.name} has another checksum: {found}")
    return file


class Mac:
    def __init__(self, work):
        self.script = work / "windows.swift"
        self.script.write_text(MAC_WINDOWS)

    def install(self, file, download, work):
        """The program from the image, and what macOS thinks of it."""
        box = work / "unpacked"
        if file.suffix == ".dmg":
            fine, words = said("hdiutil", "attach", "-nobrowse", "-readonly", "-mountpoint", str(box), str(file), input="Y\n")
        else:
            fine, words = said("ditto", "-xk", str(file), str(box))
        if not fine:
            raise SystemExit(f"{file.name} doesn't open: {words}")
        app = pathlib.Path("/Applications") / download["app"]
        found = next(box.rglob(download["app"]), None)
        if not found:
            raise SystemExit(f"no {download['app']} in {file.name}, only {sorted(p.name for p in box.iterdir())}")
        said("ditto", str(found), str(app))
        allowed, words = said("spctl", "--assess", "--type", "execute", "--verbose=2", str(app))
        binary = next(iter((app / "Contents/MacOS").iterdir()))
        name = said("plutil", "-extract", "CFBundleExecutable", "raw", str(app / "Contents/Info.plist"))
        if name[0]:
            binary = app / "Contents/MacOS" / name[1]
        chips = said("lipo", "-archs", str(binary))[1].split()
        facts = {"trusted": allowed, "signature": words.replace(f"{app}: ", ""), "gatekeeper": said("spctl", "--status")[1], "chips": chips}
        return ["open", "-n", "-a", str(app)], facts

    def windows(self):
        return [tuple(w) for w in json.loads(said("swift", str(self.script))[1].splitlines()[-1])]

    def picture(self, file):
        said("screencapture", "-x", str(file))


class Windows:
    def install(self, file, download, work):
        """The program where its installer put it, and who signed that installer."""
        ask = ("$s = Get-AuthenticodeSignature -LiteralPath $env:FILE; "
               "ConvertTo-Json @{ status = [string]$s.Status; who = [string]$s.SignerCertificate.Subject }")
        places = [pathlib.Path(os.environ[key]) for key in ("ProgramFiles", "ProgramFiles(x86)")]
        places.append(pathlib.Path(os.environ["LOCALAPPDATA"], "Programs"))
        old = {folder for place in places if place.exists() for folder in place.iterdir()}
        if file.suffix == ".zip":
            places = [work]
            with zipfile.ZipFile(file) as box:
                box.extractall(work / "unpacked")
        else:
            command = (["msiexec", "/i", str(file), "/qn", "/norestart"] if file.suffix == ".msi" else [str(file), *download["quiet"]])
            fine, words = said(*command)
            if not fine:
                raise SystemExit(f"{file.name} doesn't install: {words}")
        new = [folder for place in places if place.exists() for folder in place.iterdir() if folder not in old and folder.is_dir()]
        found = [path for folder in new for path in folder.rglob(download["run"])]
        if not found:
            raise SystemExit(f"no {download['run']} in {[str(folder) for folder in new]} after installing {file.name}")
        checked = found[0] if file.suffix == ".zip" else file
        words = json.loads(said("powershell", "-NoProfile", "-Command", ask, env=os.environ | {"FILE": str(checked)})[1])
        return [str(found[0])], {"trusted": words["status"] == "Valid", "signature": f"{words['status']} {words['who']}".strip()}

    def windows(self):
        user, found = ctypes.windll.user32, []

        @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        def each(window, _):
            if user.IsWindowVisible(ctypes.c_void_p(window)):
                owner, title, size = ctypes.c_ulong(), ctypes.create_unicode_buffer(200), (ctypes.c_long * 4)()
                user.GetWindowThreadProcessId(ctypes.c_void_p(window), ctypes.byref(owner))
                user.GetWindowTextW(ctypes.c_void_p(window), title, 200)
                user.GetWindowRect(ctypes.c_void_p(window), size)
                framed = user.GetWindowLongW(ctypes.c_void_p(window), STYLE) & FRAME
                found.append((owner.value, title.value, size[2] - size[0], size[3] - size[1], framed != 0))
            return True

        user.EnumWindows(each, None)
        return found

    def picture(self, file):
        said("powershell", "-NoProfile", "-Command", WINDOWS_PICTURE, env=os.environ | {"PICTURE": str(file)})


def new_windows(system, before):
    """The windows that weren't there before the start, and are big enough to work in."""
    known = {owner for owner, *_ in before}
    return [w for w in system.windows() if w[0] not in known and w[2] >= SMALLEST[0] and w[3] >= SMALLEST[1] and w[4]]


def run(key, name):
    if os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted":
        raise SystemExit("This installs and starts a stranger's program. It only runs on GitHub's own machines.")
    program, download = plan()[key], plan()[key][name]
    out, work = ROOT / "starts", pathlib.Path(os.environ["RUNNER_TEMP"]) / "start"
    out.mkdir(exist_ok=True)
    work.mkdir()
    system = Mac(work) if name == "macos" else Windows()
    file = fetch(download["url"], download["sha256"], work)
    command, facts = system.install(file, download, work)
    before = system.windows()
    started = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    seen, until = [], time.monotonic() + PATIENCE
    while not seen and time.monotonic() < until:
        time.sleep(3)
        seen = new_windows(system, before)
    time.sleep(STAYS)
    stayed = new_windows(system, before)
    system.picture(out / f"{key}-{name}.png")
    ended = started.poll() if name == "windows" else None
    facts = {"program": key, "version": program["version"], "system": platform.platform(), "file": file.name,
             "day": time.strftime("%Y-%m-%d", time.gmtime()), "opened": bool(seen), "stayed": bool(stayed), "ended": ended,
             "windows": [list(w[1:4]) for w in stayed or seen], **facts}
    (out / f"{key}-{name}.json").write_text(json.dumps(facts, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(facts, indent=1))
    if not stayed:
        raise SystemExit(f"{program['name']} has no window" + (" any more" if seen else ""))


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["list", *only]:
            print(json.dumps(listing(*only)))
        case ["run", key, ("windows" | "macos") as name]:
            run(key, name)
        case _:
            sys.exit(__doc__)
