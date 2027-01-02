"""Write the catalogue for programs: site/public/catalogue.json. catalogue.py calls this.

One line for each tool and each project, so that a day's changes stay easy to read. Numbers that move every day are rounded,
so a line only changes when it says something new. skills/openclone/scripts/openclone.py reads it.
"""

import json
import tomllib

import webpage

FILE = webpage.PUBLIC / "catalogue.json"
TRIED = webpage.ROOT / "tried"
PLANS = webpage.ROOT / "builds"
RAW = "https://raw.githubusercontent.com/amiriteorg/openclone/main/builds/"
MAKERS = webpage.ROOT / "data" / "pages.toml"
FORMAT = 1  # goes up when a program that reads the file would break
ABOUT = ("openclone's catalogue: paid tools and the open projects that can replace them. Free for any use (CC0), except `about`, "
         "which is what each project says about itself. How each word is decided: "
         "https://github.com/amiriteorg/openclone/blob/main/docs/method.md")


def rounded(number):
    """Two figures: 26350 as 26000."""
    return int(float(f"{number:.2g}"))


def jobs(key):
    """The jobs we did in open programs, and what came out of each. A film or a poster has steps, not ten jobs, so those stay out."""
    plan, results = TRIED / f"{key}.toml", TRIED / key / "results.toml"
    if not plan.exists() or not results.exists():
        return []
    came = tomllib.loads(results.read_text(encoding="utf-8"))["programs"]
    return [{"does": job["does"], "done": job["done"], "source": job["source"],
             "in": {program: {"works": found[job["id"]]["verdict"], "note": found[job["id"]]["note"]}
                    for program, found in came.items() if job["id"] in found}}
            for job in tomllib.loads(plan.read_text(encoding="utf-8"))["jobs"]]


def tool(row, makers):
    said = {"id": row["id"], "name": row["name"], "is": row["is"], "words": row["words"], "like": row["like"], "field": row["category"],
            "state": webpage.STATE_OF[row["status"]], "status": row["status"], "do": row["action"], "start": row["base"],
            "use": row["today"], "open": dict(row["matches"]), "runs": row["places"], "note": row["note"], "source": row["source"],
            "pain": row["pain"], "effort": row["effort"], "score": row["score"], "maker": makers[row["id"]],
            "page": f"{webpage.ADDRESS.rstrip('/')}{webpage.path(row['category'])}#{row['id']}"}
    if (PLANS / f"{row['id']}.toml").exists():
        said["plan"] = f"{RAW}{row['id']}.toml"
    if row["id"] in webpage.TRIED:
        said |= {"tried": f"{webpage.ADDRESS}{row['id']}/", "jobs": jobs(row["id"])}
    return {key: value for key, value in said.items() if value not in (None, [], {})}


def project(found):
    said = {"name": found["name"], "url": found["url"], "about": webpage.about(found["name"], found["description"]),
            "licence": found["licence"], "grade": found["grade"], "paid": found["paid"], "health": found["health"], "new": found["young"],
            "runs": found["places"], "stars": rounded(found["stars"]), "changed": found["last_commit"][:7],
            "archive": found["retired"]}  # the tools it stood in for, when it is no longer on the list
    return {key: value for key, value in said.items() if value not in (None, [], "", False)}


def lines(things):
    return ",\n".join(f"{json.dumps(key)}: {json.dumps(value, ensure_ascii=False)}" for key, value in things.items())


def page(projects, categories, rows):
    """The whole file. projects are the described ones, and rows are the tools as catalogue.py assesses them."""
    makers = tomllib.loads(MAKERS.read_text(encoding="utf-8"))["pages"]
    rows = webpage.told(rows, tomllib.loads(webpage.SEARCH.read_text(encoding="utf-8")))
    head = {"about": ABOUT, "format": FORMAT, "checked": max(p["fetched"] for p in projects.values()), "fields": dict(categories)}
    return (f"{{{lines(head)},\n\"tools\": {{\n{lines({row['id']: tool(row, makers) for row in rows})}\n}},\n\"projects\": {{\n"
            f"{lines({key: project(found) for key, found in projects.items()})}\n}}}}\n")
