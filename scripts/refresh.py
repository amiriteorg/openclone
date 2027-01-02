"""The daily check: read the projects and pages that are due, publish what is certain, set the rest aside.

    python3 scripts/refresh.py [folder]     folder gets message.txt and, if anything needs a person, report.md

Numbers and dates are taken over, so a project that stopped goes to the archive by itself, and comes back when work starts
again. A changed licence, a moved or missing repository and a page that is gone or
says the product is ending keep their old facts until a person accepts the new ones. Nothing is written on a day
when too much fails or too much changes at once, because then the check is more likely wrong than the world.
docs/upkeep.md has the whole routine.
"""

import datetime
import json
import math
import pathlib
import sys

import agents
import catalogue
import fetch
import pages

DAYS = 6  # to get round the whole list, so a week has a day to spare. A project takes 3 or 4 requests and GitHub
# gives a workflow 1,000 an hour, so past 1,800 projects a day's share waits for a second hour.
MOST_CHANGES = 15  # tools that change status in one day, or projects that go to the archive or come back
PATIENCE = datetime.timedelta(days=21)  # how long a project may be unreachable before a person hears of it


def due(found, field, most=None):
    """The ones read longest ago. What was set aside keeps its old date, so it comes back every day."""
    return sorted(found, key=lambda key: (found[key][field], key))[:most or math.ceil(len(found) / DAYS)]


def terms(facts):
    return catalogue.grade(facts), catalogue.licence(facts)


def doubt(old, new):
    """Why a person should look before these facts are used, or None."""
    if new["created"] > old["created"]:
        return f"the repository at this address is a new one, from {new['created']}"
    if new["repo"].lower() != old["repo"].lower():
        return f"moved to {quoted(new['repo'])}"
    if terms(new) != terms(old):
        before, after = (" ".join(word for word in terms(facts) if word) or "unclear" for facts in (old, new))
        return f"its licence was read as {quoted(after)}, and was {quoted(before)}"
    return None


def settle(old, new, failed, today):
    """The facts to keep, and the doubts by project."""
    kept, doubts = dict(old), {}
    for key, facts in new.items():
        reason = doubt(old[key], facts)
        if reason:
            doubts[key] = reason
        else:
            kept[key] = facts
    day = datetime.date.fromisoformat
    for key, error in failed.items():
        if "not found" in error:
            doubts[key] = "its repository is gone, or no longer public"
        elif day(today) - day(old[key]["fetched"]) > PATIENCE:
            doubts[key] = f"couldn't be read since {old[key]['fetched']}"
    return kept, doubts


def keep(known, seen, odd):
    """What to remember about the pages. One in doubt keeps its old date, or stays unread, so it comes back."""
    return known | {url: pages.merged(known.get(url), record) for url, record in seen.items() if url not in odd}


def stop(read, failed, changed, moved=0):
    """Why nothing should be published today, or None."""
    if read < 4 * failed or not read:
        return f"only {read} projects could be read, and {failed} failed"
    if changed > MOST_CHANGES:
        return f"{changed} tools would change status in one day"
    if moved > MOST_CHANGES:
        return f"{moved} projects would go to the archive or come back in one day"
    return None


def quoted(words):
    """Text from a stranger, as plain code: no links, no mentions, no headings."""
    return "`" + " ".join(str(words).replace("`", "'").split())[:200] + "`"


def report(projects, makers):
    """What a person has to settle, or an empty text. projects: {id: (name, address, reason)}."""
    if not projects and not makers:
        return ""
    out = ["The daily check found these and can't settle them. The site keeps showing what was known before. "
           "[How to settle one](https://github.com/amiriteorg/openclone/blob/main/docs/upkeep.md#settling-a-doubt)", ""]
    if projects:
        out += ["## Open projects", ""]
        out += [f"- **{name}** ({url}): {reason}. To accept: `python3 scripts/fetch.py {key}`"
                for key, (name, url, reason) in sorted(projects.items())] + [""]
    if makers:
        out += ["## Pages of paid tools, and proof for our notes", ""]
        out += [f"- **{name}**: {url} {reason}" for name, url, reason in sorted(makers)] + [""]
    return "\n".join(out)


def statuses(projects, tools, overrides, facts):
    described = catalogue.describe(projects, overrides, facts)
    return {key: (tool["name"], catalogue.assess(key, tool, category, described)["status"])
            for category, group in tools.items() for key, tool in group["tools"].items()}


def archive(projects, tools, overrides, facts):
    return set(catalogue.retire(tools, catalogue.describe(projects, overrides, facts), agents.load()))


def moves(before, now, projects):
    """What the archive gained and lost, for the message."""
    return ([f"{projects[key][0]}: stopped, now in the archive" for key in sorted(now - before)]
            + [f"{projects[key][0]}: back from the archive" for key in sorted(before - now)])


def main(folder):
    projects, tools, overrides, facts, makers = catalogue.load()
    issues = catalogue.problems(projects, tools, overrides, facts, makers, agents.load())
    if issues:
        sys.exit("\n".join(issues))
    before, shelved = statuses(projects, tools, overrides, facts), archive(projects, tools, overrides, facts)
    new, failed = fetch.collect(projects, due(facts, "fetched"))
    today = datetime.date.today()
    facts, doubts = settle(facts, new, failed, str(today))
    after = statuses(projects, tools, overrides, facts)
    changed = [f"{name}: {catalogue.STATUS[was]} -> {catalogue.STATUS[after[key][1]]}"
               for key, (name, was) in before.items() if after[key][1] != was]
    moved = moves(shelved, archive(projects, tools, overrides, facts), projects)
    print("\n".join(f"  {key}: {error}" for key, error in sorted(failed.items())))
    reason = stop(len(new), len(failed), len(changed), len(moved))
    if reason:
        sys.exit(f"Nothing was written: {reason}.\n" + "\n".join(changed + moved))

    wanted = pages.listed(makers, tools, overrides)
    known = {url: record for url, record in json.loads(pages.FOUND.read_text()).items() if url in wanted}
    ready = known | {url: {"checked": ""} for url in wanted if url not in known}  # new ones first
    seen = pages.collect({url: wanted[url][1] for url in due(ready, "checked")})
    odd = {url: why for url, record in seen.items() if (why := pages.doubt(url, known.get(url), record))}

    fetch.write(facts, projects)
    pages.write(keep(known, seen, odd), wanted)
    catalogue.main("build")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "message.txt").write_text("\n".join(
        [f"Daily check, {today.day} {today:%B %Y}", "",
         f"Read {len(new)} projects and {sum(map(pages.read, seen.values()))} pages again."]
        + ([""] + changed + moved if changed or moved else [])) + "\n")
    (folder / "report.md").write_text(report(
        {key: (projects[key][0], facts[key]["url"], why) for key, why in doubts.items()},
        [(wanted[url][0], url, quoted(why)) for url, why in odd.items()]))
    print((folder / "message.txt").read_text() + "\n" + (folder / "report.md").read_text())


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".upkeep"))
