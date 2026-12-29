"""What lets an AI agent use other programs: servers, skills and tools, and the programs that have a server of their own.

catalogue.py checks data/agents.toml with this and writes the page /agents/.
"""

import tomllib
from html import escape

import webpage

DATA = webpage.ROOT / "data" / "agents.toml"
KINDS = {"server": "Server", "skill": "Skill", "tool": "Tool"}
LONGEST = 75  # letters in what one does, so that it stays on one or two lines
NAMED = 3  # in one sentence
JOBS = 3  # paid tools whose words also find a program


def load():
    return tomllib.loads(DATA.read_text())


def entries(agents):
    """Every server, skill and tool by its id, with the group it is in."""
    return {key: entry | {"group": group} for group, part in agents["groups"].items() for key, entry in part["items"].items()}


def problems(agents, projects, used):
    """What a person has to fix. used has the ids of the projects that stand in for a paid tool."""
    found, listed = [], entries(agents)
    if len(listed) != sum(len(part["items"]) for part in agents["groups"].values()):
        found.append("agents: something is in two groups")
    for key, entry in listed.items():
        if key not in projects:
            found.append(f"agents: {key} is not a project")
        if entry.get("kind") not in KINDS:
            found.append(f"agents: {key} is a server, a skill or a tool")
        if not 0 < len(entry.get("does", "")) <= LONGEST or entry["does"].endswith("."):
            found.append(f"agents: say what {key} does in 1 to {LONGEST} letters, without a full stop")
        found += [f"agents: {key} is for {program}, which stands in for no paid tool" for program in entry.get("for", []) if program not in used]
        if set(entry) - {"kind", "does", "for", "needs", "also", "group"}:
            found.append(f"agents: {key} has an unknown field")
    driven = set(agents["own"]["at"]) | {program for entry in listed.values() for program in entry.get("for", [])}
    for key, path in agents["own"]["at"].items():
        if key not in used:
            found.append(f"agents: {key} has a server, but stands in for no paid tool")
        elif projects[key][1].count("/") != 1 or ":" in projects[key][1]:
            found.append(f"agents: {key} isn't on GitHub, so its server can't be linked")
        if path.startswith("/") or ".." in path or "?" in path:
            found.append(f"agents: {key}: give the place of its server inside its repository")
    without = agents["without"]["programs"]
    found += [f"agents: {key} stands in for no paid tool" for key in without if key not in used]
    found += [f"agents: {key} is said to have nothing, and has something" for key in without if key in driven]
    return found


def ways(agents, projects):
    """How an agent can use each program: its own server first, then what others made for it. {id: [(name, address)]}"""
    out = {key: [("its own MCP server", place(projects[key], path))] for key, path in agents["own"]["at"].items()}
    for key, entry in entries(agents).items():
        for program in entry.get("for", []):
            out.setdefault(program, []).append((projects[key]["name"], f"/agents/#{key}"))
    return out


def place(project, path):
    return f"{project['url']}/blob/HEAD/{path}" if path else f"{project['url']}#readme"


def stands_in(rows):
    """The paid tool that each open project replaces, or the one that costs people most when there are several."""
    out = {}
    for tool in sorted(rows, key=lambda t: -t["pain"]):
        for project, _ in tool["matches"]:
            out.setdefault(project, tool)
    return out


def jobs(rows):
    """What people call the work each program does, from the paid tools it stands in for: spreadsheet, accounting."""
    out = {}
    for tool in sorted(webpage.told(rows, tomllib.loads(webpage.SEARCH.read_text())), key=lambda t: -t["pain"]):
        for project, _ in tool["matches"]:
            out.setdefault(project, []).append(" ".join([tool["name"], tool["is"], *tool["words"]]))
    return {project: " ".join(said[:JOBS]) for project, said in out.items()}


def described(key, entry, projects, called):
    """One row of the table. data-words is only for the search."""
    project = projects[key]
    programs = [webpage.link(projects[program]) for program in entry.get("for", [])]
    more = f" and {len(programs) - NAMED} more" if len(programs) > NAMED else ""
    about = [f"For {', '.join(programs[:NAMED]) + more if more else webpage.listing(programs)}"] if programs else []
    about += [f"Needs {escape(entry['needs'])}"] if entry.get("needs") else []
    cells = {"Kind": KINDS[entry["kind"]], "Licence": project["licence"], "Changed": webpage.month(project["last_commit"]),
             "Stars": webpage.many(project["stars"])}
    words = " ".join([*entry.get("also", []), *(called[program] for program in entry.get("for", [])[:NAMED])])
    return (f'<tr id="{key}" data-kind="{entry["kind"]}"' + (f' data-words="{escape(words)}"' if words else "")
            + f'><th scope="row">{webpage.link(project)}{escape(project["tag"])} <span>{escape(entry["does"])}</span>'
            + (f" <small>{'. '.join(about)}</small>" if about else "") + "</th>"
            + "".join(f'<td data-is="{name}">{escape(cell)}</td>' for name, cell in cells.items()) + "</tr>")


def programs(keys, projects, instead, address, called=None):
    """Open programs with the paid tool each stands in for, by name."""
    def said(key):
        return f' data-words="{escape(called[key])}"' if called else ""

    return "\n".join(f'<li{said(key)}><a href="{escape(address(key))}">{escape(projects[key]["name"])}</a> <span>{escape(instead[key]["name"])}</span></li>'
                     for key in sorted(keys, key=lambda key: projects[key]["name"].lower()))


def page(agents, projects, rows, tag):
    projects = {key: project | {"tag": tag(project)} for key, project in projects.items()}
    listed, instead, called, own = entries(agents), stands_in(rows), jobs(rows), agents["own"]["at"]
    head = "".join(f'<th scope="col">{name}</th>' for name in ("What it does", "Kind", "Licence", "Last changed", "Stars"))
    parts, jump = [], []
    for group, part in agents["groups"].items():
        inside = sorted(part["items"], key=lambda key: -projects[key]["stars"])
        jump.append(f'<li><a href="#{group}">{escape(part["title"])}</a> <span>{len(inside)}</span></li>')
        parts.append(f'<section class="part" id="{group}"><h2>{escape(part["title"])}</h2>\n<table><caption class="spoken">{escape(part["title"])}</caption>'
                     f"<thead><tr>{head}</tr></thead><tbody>\n" + "\n".join(described(key, part["items"][key], projects, called) for key in inside)
                     + "\n</tbody></table></section>")
    counts = {kind: sum(entry["kind"] == kind for entry in listed.values()) for kind in KINDS}
    return webpage.fill("agents.html", servers=counts["server"], skills=counts["skill"], tools=counts["tool"], count=len(listed),
                        jump="\n".join(jump), parts="\n".join(parts), built=len(own), day=webpage.day(str(agents["own"]["day"])),
                        own=programs(own, projects, instead, lambda key: place(projects[key], own[key]), called),
                        checked=webpage.day(max(p["fetched"] for p in projects.values())))

