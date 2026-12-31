"""The page /clone/: what the cloning tool does, and the proof of one program that was made with it.

builds/keyshot.toml and builds/keyshot.json are copies of clone.toml and proof.json in Materialism's repository. site/public/clone
has the pictures that the ten jobs made there, one for each job, and the twelve that job 9 saved. catalogue.py calls this.
"""

import importlib.util
import json
import tomllib
from html import escape

import webpage

found = importlib.util.spec_from_file_location("openclone", webpage.ROOT / "skills" / "openclone" / "scripts" / "openclone.py")
tool = importlib.util.module_from_spec(found)
found.loader.exec_module(tool)

PLAN = webpage.ROOT / "builds" / "keyshot.toml"
PROOF = PLAN.with_suffix(".json")
HOME = "https://github.com/amiriteorg/materialism"
# What each picture shows, for people who can't see it.
SHOWS = ["The program with a small radio, and the message that 26 parts kept their material after the file was changed",
         "A ball of orange metal is dragged over the front of the radio, which already shows the new colour",
         "The radio seen from its side, after it was turned with the mouse",
         "A lamp is placed: its reflection fills the brushed front of the radio, where it was clicked",
         "The front of the radio is sharp on the right, and the rest is blurred",
         "The radio alone, in oak and aluminium, without a background",
         "A red round logo lies on the front of the radio",
         "The radio with a white front with red dots, a material from the person's own library",
         "The window that saves twelve pictures at once: three looks from four cameras",
         "The radio comes apart: the handle, its screws and the feet float away from the case"]


def missing(plan, kept):
    """What a release still lacks, in the words of the tool."""
    release = plan["release"]
    now = kept["jobs"]["1"]["version"]
    works = lambda key: bool(release.get(key)) and (record := kept["release"].get(key, {})).get("works", False) and (record["version"], record["asked"]) == (now, tool.ordered(release[key]))
    return [("It installs with one command.", works("install"), "It runs in the browser. Nobody has tried to host it on a clean machine yet."),
            ("It opens your work from KeyShot.", works("import"), "It opens the same CAD files, and not KeyShot's own scenes."),
            ("Its ten jobs work, and five people from outside have used it for their own.", len(release["testers"]) >= 5,
             f"All {len(plan['jobs'])} work. {len(release['testers']) or 'Nobody'} from outside has tested it."),
            ("It passes a check for known security problems.", works("scan"), "npm audit found none."),
            ("It has guides, for starting, for moving over, and for what you lose.", len(release["guides"]) >= 3, "They aren't written yet.")]


def page():
    plan, kept = tomllib.loads(PLAN.read_text(encoding="utf-8")), json.loads(PROOF.read_text(encoding="utf-8"))
    records = [kept["jobs"][str(at)] for at in range(1, len(plan["jobs"]) + 1)]
    same = {(record["commit"], record["version"]) for record in records}
    if len(SHOWS) != len(records) or len(same) != 1 or not all(record["works"] and record["asked"] == tool.asked(job, plan.get("example", "")) for job, record in zip(plan["jobs"], records)):
        raise ValueError(f"{PROOF.name}: ten proofs of one version and of these ten jobs are needed, and a description of each picture")
    cards = [f'<li><a href="/clone/{at}.webp"><img src="/clone/{at}.webp" alt="{escape(shows)}" width="1440" height="900"{"" if at < 4 else " loading=" + chr(34) + "lazy" + chr(34)}></a>'
             f"<h3>{escape(job['does'])}</h3><p><b>Works</b> {round(record['seconds'])} s</p></li>"
             for at, (job, record, shows) in enumerate(zip(plan["jobs"], records, SHOWS), 1)]
    points = [f'<li><b{"" if met else " class=" + chr(34) + "no" + chr(34)}>{"Yes" if met else "Not yet"}</b><span>{escape(point)}</span><small>{escape(why)}</small></li>'
              for point, met, why in missing(plan, kept)]
    return webpage.fill("clone.html", cards="\n".join(cards), points="\n".join(points), commit=records[0]["commit"][:7], home=HOME,
                        address=f"{HOME}/commit/{records[0]['commit']}", day=webpage.day(records[0]["on"][:10]))
