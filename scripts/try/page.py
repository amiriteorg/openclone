"""Write the page that shows what came out of the ten jobs, for each paid tool in tried/ that has results.

    python3 scripts/try/page.py          write site/public/photoshop/index.html
    python3 scripts/try/page.py check    fail if a page isn't what the results say

tried/photoshop.toml has the jobs, and tried/photoshop/results.toml what came out. The pictures are next to the
page, named job-view-who.webp. A film is such a file too, and job-view-who-still.webp next to it is what people see
who asked their system for less motion. When only one program was tried, its views stand side by side. See docs/trying.md.
"""

import pathlib
import string
import sys
import tomllib
from html import escape

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import webpage  # noqa: E402

SITE = ROOT / "site/public"
VERDICTS = {"yes": ("covered", "Yes"), "partly": ("almost", "Partly"), "no": ("missing", "No")}


def verdict(word):
    state, label = VERDICTS[word]
    return f'<span class="verdict">{webpage.mark(state)}{label}</span>'


def views(job, results, folder):
    """The pictures of a job: for each view its name, and who has one."""
    found = {}
    for key, name in results["views"][job["id"]].items():
        who = [w for w in ("before", *results["programs"]) if (folder / f"{job['id']}-{key}-{w}.webp").exists()]
        if who:
            found[key] = (name, who)
    return found


def shot(job, who, key, about, folder):
    """A picture that opens large. A film has a still picture for people who don't want things to move."""
    name = f"{job['id']}-{key}-{who}"
    image = f'<img src="{name}.webp" alt="{escape(about)}" width="1400" height="933" loading="lazy" decoding="async">'
    still = ""
    if (folder / f"{name}-still.webp").exists():
        still = f' data-still="{name}-still.webp"'
        image = f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="{name}-still.webp">{image}</picture>'
    return f'<a class="shot" href="{name}.webp" data-who="{who}" data-view="{key}"{still}>{image}</a>'


def figure(job, who, name, seen, results, folder):
    """One program's result, or the picture it started from."""
    came = results["programs"].get(who, {}).get(job["id"])
    if came is None and not any(who in has for _, has in seen.values()):
        return ""
    key = next((key for key, (_, has) in seen.items() if who in has), None)
    text = (verdict(came["verdict"]) if came else "") + f"<p>{escape((came or results['before'][job['id']])['note'])}</p>"
    shown = '<p class="empty">No picture</p>'
    if key:
        shown = shot(job, who, key, f"{name}: {seen[key][0]}", folder)
    return f'<li><h3>{escape(name)}</h3>{shown}<div>{text}</div></li>'


def alone(job, who, name, seen, results, folder):
    """All pictures of the only program, one for each view. The first one is the largest and has the verdict."""
    came = results["programs"][who][job["id"]]
    text = f"<div>{verdict(came['verdict'])}<p>{escape(came['note'])}</p></div>"
    if not seen:
        return f'<li><h3>{escape(name)}</h3><p class="empty">No picture</p>{text}</li>'
    return "\n".join(f"<li><h3>{escape(view)}</h3>{shot(job, who, key, f'{name}: {view}', folder)}{text if first else ''}</li>"
                     for first, (key, (view, _)) in zip([True] + [False] * len(seen), seen.items()))


def maker(job, plan):
    """Who made the paid tool that the job is from. A plan about tools of several makers names one for each job."""
    return job.get("maker") or plan.get("maker")


def section(job, plan, results, folder):
    seen = views(job, results, folder)
    names = {key: plan["programs"][key]["name"] for key in results["programs"]}
    shape = ""
    if len(names) == 1:
        shape = ' class="alone"'
        figures = alone(job, *next(iter(names.items())), seen, results, folder)
    else:
        names = {"before": results["before"].get(job["id"], {}).get("name", "Before")} | names
        figures = "\n".join(filter(None, (figure(job, who, name, seen, results, folder) for who, name in names.items())))
    choices = " ".join(f'data-{key}="{escape(name)}|{" ".join(who)}"' for key, (name, who) in seen.items())
    return (f'<section class="job" id="{job["id"]}" {choices}>\n<header><h2>{escape(job["does"])}</h2>'
            f'<p>{escape(job["done"])} <a href="{escape(job["source"])}">{escape(maker(job, plan))} on this job</a></p></header>\n'
            f"<ol{shape}>\n{figures}\n</ol>\n</section>")


def score(plan, results):
    """The table at the top: one row for each job, one column for each program."""
    heads = []
    for key, came in results["programs"].items():
        words = [came[job["id"]]["verdict"] for job in plan["jobs"]]
        heads.append(f'<th scope="col">{escape(plan["programs"][key]["name"])}<span>{words.count("yes")} of {len(words)}</span></th>')
    rows = [f'<tr><th scope="row"><a href="#{job["id"]}">{escape(job["does"])}</a></th>'
            + "".join(f"<td>{verdict(came[job['id']]['verdict'])}</td>" for came in results["programs"].values()) + "</tr>"
            for job in plan["jobs"]]
    return f'<table>\n<thead><tr><td></td>{"".join(heads)}</tr></thead>\n<tbody>\n' + "\n".join(rows) + "\n</tbody>\n</table>"


def credits(plan):
    """Who made the test files. Several from one page are named once."""
    if not plan["material"]:
        return "We made the test files ourselves."
    seen = {}
    for item in plan["material"].values():
        seen.setdefault((item["by"], item["page"]), None)
    return plan.get("borrowed", "Test pictures") + ": " + ". ".join(f'<a href="{escape(page)}">{escape(by)}</a>' for by, page in seen) + "."


def render(plan, results, folder):
    names = [f'{plan["programs"][key]["name"]} {plan["programs"][key]["version"]}' for key in results["programs"]]
    where = plan["programs"][next(iter(results["programs"]))]["name"] if len(names) == 1 else "open programs"
    return string.Template((ROOT / "site/tried.html").read_text()).substitute(
        shapes=webpage.shapes([]), title=escape(plan["title"]), where=escape(where), said=escape(results["said"]), ties=escape(plan["ties"]), score=score(plan, results),
        jobs="\n".join(section(job, plan, results, folder) for job in plan["jobs"]), tool=plan["tool"],
        versions=escape(webpage.listing(names)), day=f'{results["day"].day} {results["day"]:%B %Y}', credits=credits(plan))


def problems(plan, results):
    """What is missing, or can't be right."""
    jobs = [job["id"] for job in plan["jobs"]]
    if not plan.get("ties"):
        yield "the plan doesn't say which makers are close to us"
    for job in plan["jobs"]:
        if not maker(job, plan):
            yield f"{job['id']}: the plan doesn't say whose page the link goes to"
    for key, came in results["programs"].items():
        if key not in plan["programs"]:
            yield f"{key} isn't in the plan"
        if list(came) != jobs:
            yield f"{key} doesn't have all jobs, in the order of the plan"
        for job, result in came.items():
            if result.get("verdict") not in VERDICTS or not result.get("note"):
                yield f"{key}, {job}: no verdict or no note"
    for part in ("views", "before"):
        if set(results[part]) - set(jobs):
            yield f"{part} names a job that isn't in the plan"


def pages():
    for file in sorted((ROOT / "tried").glob("*/results.toml")):
        plan = tomllib.loads(file.parent.with_suffix(".toml").read_text())
        results = tomllib.loads(file.read_text())
        wrong = list(problems(plan, results))
        if wrong:
            raise SystemExit("\n".join(wrong))
        folder = SITE / plan["tool"]
        yield folder / "index.html", render(plan, results, folder)


if __name__ == "__main__":
    for page, text in pages():
        if sys.argv[1:] == ["check"]:
            if not page.exists() or page.read_text() != text:
                sys.exit(f"{page.relative_to(ROOT)} is old. Run python3 scripts/try/page.py")
        else:
            page.write_text(text)
