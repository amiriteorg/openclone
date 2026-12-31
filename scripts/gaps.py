"""The page /gaps/: which fields miss most, what is most worth doing, and which open projects need people.

It shows the same work as docs/build-list.md, for somebody who wants to choose where to help. catalogue.py calls this.
"""

from html import escape

import agents as agent_list
import webpage

MOST = 10  # tools in each list
TIRED = 20  # projects short of people
WIDE, HIGH, GAP = 400, 12, 2  # of a field's bar
SYSTEMS = {"linux": "Linux", "windows": "Windows", "mac": "Mac", "web": "In a browser", "android": "Android", "ios": "iPhone and iPad"}
MAKING = {"design", "audio", "video", "cad"}  # fields whose work people like to do on a tablet


def weight(tools):
    """How much is missing in a field: what the missing tools cost people, added up."""
    return sum(t["pain"] for t in tools if webpage.STATE_OF[t["status"]] == "missing")


def bar(counts, most):
    """One field: missing, almost and covered, side by side. All bars share one scale, so their lengths compare."""
    drawn, x = [], 0.0
    for state in ("missing", "almost", "covered"):
        wide = counts[state] * WIDE / most
        if wide:
            drawn.append(f'<rect class="{state}" x="{x:.1f}" width="{max(wide - GAP, 1):.1f}" height="{HIGH}" rx="2"/>')
        x += wide
    return f'<svg class="bar" viewBox="0 0 {WIDE} {HIGH}" aria-hidden="true">{"".join(drawn)}</svg>'


def fields(categories, rows):
    inside = {key: [t for t in rows if t["category"] == key] for key in categories}
    most, out = max(map(len, inside.values())), []
    for key in sorted(categories, key=lambda key: (-weight(inside[key]), categories[key])):
        counts = {state: sum(webpage.STATE_OF[t["status"]] == state for t in inside[key]) for state in webpage.STATES}
        out.append(f'<tr><th scope="row"><a href="{webpage.path(key)}">{escape(categories[key])}</a></th><td class="wide">{bar(counts, most)}</td>'
                   + "".join(f'<td data-is="{name}">{counts[state]}</td>' for state, name in
                             (("missing", "Missing"), ("almost", "Almost"), ("covered", "Covered"))) + "</tr>")
    return "\n".join(out)


def reached(projects, rows):
    """Each covered paid program, with the systems that its open alternatives run on. Paid things that need a device of their own are left out."""
    for tool in rows:
        places = {place for key, fit in tool["matches"] if fit == "full" and projects[key]["grade"] == "clean" for place in projects[key]["places"]}
        if webpage.STATE_OF[tool["status"]] == "covered" and places & SYSTEMS.keys():
            yield tool, places


def systems(projects, rows):
    """On how many systems the covered programs have an open alternative. All bars share one scale: every covered program."""
    found = list(reached(projects, rows))
    out = []
    for place, name in sorted(SYSTEMS.items(), key=lambda pair: -sum(pair[0] in places for _, places in found)):
        many = sum(place in places for _, places in found)
        wide = f'<rect class="here" width="{many * WIDE / len(found):.1f}" height="{HIGH}" rx="2"/>'
        out.append(f'<tr><th scope="row">{name}</th><td class="wide"><svg class="bar" viewBox="0 0 {WIDE} {HIGH}" aria-hidden="true">'
                   f'<rect class="rest" width="{WIDE}" height="{HIGH}" rx="2"/>{wide}</svg></td><td data-is="Paid tools">{many}</td></tr>')
    making = [places for tool, places in found if tool["category"] in MAKING]
    return {"programs_covered": len(found), "systems": "\n".join(out), "on_ios": sum("ios" in places for _, places in found),
            "making": len(making), "making_ios": sum("ios" in places for places in making)}


def work(action, queue, projects, tag):
    """The tools most worth building, forking, taking over or helping."""
    tools = [t for t in queue if t["action"] == action]
    body = []
    for tool in tools[:MOST]:
        near = tool["base"] or [key for key in [tool["today"]] if key]
        named = webpage.listing([webpage.link(projects[key]) + escape(tag(projects[key])) for key in near])
        note = f"<small>{escape(tool['note'])}</small>" if tool["note"] else ""
        body.append(f'<tr><th scope="row"><a href="{webpage.path(tool["category"])}#{tool["id"]}">{escape(tool["name"])}</a>{note}</th>'
                    f'<td data-is="Open so far">{named or "Nothing"}</td><td data-is="Cost to people">{tool["pain"]} of 5</td>'
                    f'<td data-is="Work">{tool["effort"]} of 5</td></tr>')
    head = "".join(f'<th scope="col">{name}</th>' for name in ("Paid tool", "Open so far", "Cost to people", "Work"))
    label = webpage.PLAN[action].split()[0]
    return (f'<section class="part" id="{action}"><h2>{label} <span>{len(tools)}</span></h2>\n<p>{webpage.MEANING[action]}</p>\n'
            f'<table><caption class="spoken">{label}: the {min(MOST, len(tools))} most worth doing</caption><thead><tr>{head}</tr></thead><tbody>\n'
            + "\n".join(body) + "\n</tbody></table></section>")


def tired(projects, rows, tag):
    """Good open projects that hardly anybody works on. The best liked come first."""
    uses = {}
    for tool in sorted(rows, key=lambda t: -t["pain"]):
        for project, _ in tool["matches"]:
            uses.setdefault(project, []).append(tool["name"])
    some = sorted((p for p in projects.values() if p["id"] in uses and p["grade"] == "clean" and p["health"] != "active"),
                  key=lambda p: -p["stars"])
    body = [f'<tr><th scope="row">{webpage.link(p)}{escape(tag(p))}<small>{escape(webpage.about(p["name"], p["description"]))}</small></th>'
            f'<td data-is="Stands in for">{escape(webpage.listing(uses[p["id"]][:2]))}</td><td data-is="Changed">{webpage.month(p["last_commit"])}</td>'
            f'<td data-is="Stars">{webpage.many(p["stars"])}</td></tr>' for p in some[:TIRED]]
    return len(some), "\n".join(body)


def page(agents, projects, categories, rows, queue, tag):
    counts = {state: sum(webpage.STATE_OF[t["status"]] == state for t in rows) for state in webpage.STATES}
    without, instead = agents["without"], agent_list.stands_in(rows)
    short, people = tired(projects, rows, tag)
    return webpage.fill("gaps.html", tools=len(rows), **counts, fields=fields(categories, rows), **systems(projects, rows),
                        work="\n".join(work(action, queue, projects, tag) for action in webpage.PLAN), short=short, people=people,
                        without=len(without["programs"]), day=webpage.day(str(without["day"])),
                        programs=agent_list.programs(without["programs"], projects, instead, lambda key: projects[key]["url"]),
                        checked=webpage.day(max(p["fetched"] for p in projects.values())))
