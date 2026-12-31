"""Makes the whole film from an empty folder, on a Mac with Blender and Inkscape: make.py WORK [samples=96] [size=100]

It gets what after-effects.toml pins, and stops when a file isn't what it was. Then it draws the label, makes the sound, draws the 360
pictures, puts the film together and measures it. Pictures that are there already aren't drawn again, so it can go on after a stop."""

import hashlib
import os
import pathlib
import subprocess
import sys
import tarfile
import tomllib
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
BLENDER = os.environ.get("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender")
INKSCAPE = os.environ.get("INKSCAPE", "/Applications/Inkscape.app/Contents/MacOS/inkscape")
FONTS = """<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><dir>{0}</dir><cachedir>{0}/cache</cachedir></fontconfig>"""


def places(plan):
    """Where each file goes. A model finds its pictures in a folder beside it."""
    for item in plan["material"].values():
        name = item["page"].rsplit("/", 1)[1]
        if "/Models/" not in item["url"]:
            yield item, f"material/textures/{item['file']}"
        else:
            yield item, f"material/{name}/{'' if item['file'].endswith(('.gltf', '.bin')) else 'textures/'}{item['file']}"
    yield next(file for file in plan["programs"]["inkscape"]["files"] if file["name"].endswith(".ttf")), "font/BebasNeue-Regular.ttf"


def get(item, file):
    if not file.exists():
        file.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(item["url"], headers={"User-Agent": "test-material/1.0"}), timeout=60) as answer:
            data = answer.read()
        if hashlib.sha256(data).hexdigest() != item["sha256"]:
            sys.exit(f"{item['url']} isn't the file it was")
        file.write_bytes(data)


def blender(script, *words):
    subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(script), "--", *map(str, words)], check=True)


def main(work, *options):
    work = pathlib.Path(work).resolve()
    for folder in ("label", "model", "out"):
        (work / folder).mkdir(parents=True, exist_ok=True)
    for item, place in places(tomllib.loads((HERE.parent / "after-effects.toml").read_text(encoding="utf-8"))):
        get(item, work / place)
    with tarfile.open(HERE.parent / "unity/robot.tar.xz") as packed:  # the robot of the game
        packed.extractall(work / "model", filter="data")
    (work / "font/fonts.conf").write_text(FONTS.format(work / "font"))
    subprocess.run([sys.executable, HERE / "label.py", work / "label/label.svg"], check=True)
    subprocess.run([INKSCAPE, work / "label/label.svg", "--export-type=png", "--export-dpi=500", f"--export-filename={work / 'label/label.png'}"], check=True,
                   env={**os.environ, "FONTCONFIG_FILE": str(work / "font/fonts.conf")})
    blender(HERE / "sounds.py", work / "sound.wav")
    for first in range(1, 361, 20):  # one Blender for all of them keeps something of each picture, and had taken 23 GB after 150
        blender(HERE / "scene.py", work, f"{first}-{first + 19}", *options)
    blender(HERE / "film.py", work)
    samples = next((int(word[8:]) for word in options if word.startswith("samples=")), 96)
    blender(HERE / "scene.py", work, "58,130,190,262,350", *(word for word in options if not word.startswith("samples=")), f"samples={8 * samples}", "to=best")
    for part in ("scene", "film"):
        blender(HERE / "check.py", work, part)


if __name__ == "__main__":
    main(*sys.argv[1:])
