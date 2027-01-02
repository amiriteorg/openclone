"""The page /archive/: open projects that nobody works on any more, and what does the same job now.

catalogue.py decides which ones, by the rule in docs/method.md, and calls this.
"""

from html import escape

import webpage


def stopped(projects):
    """The projects in the archive, the one that stopped last first."""
    return sorted((p for p in projects.values() if p["retired"]), key=lambda p: (p["last_commit"] or "", p["id"]), reverse=True)


def line(project, projects, tools):
    """One project, with the paid tools it stood in for and the project to take instead for each."""
    stood = [tools[key] for key in project["retired"]]
    instead = [projects[key] for key in dict.fromkeys(tool["today"] for tool in stood)]
    about = webpage.about(project["name"], project["description"])
    end = webpage.month(project["last_commit"]) + (", closed by its makers" if project["archived"] else "")
    cells = {"Stood in for": webpage.listing([f'<a href="{webpage.path(tool["category"])}#{tool["id"]}">{escape(tool["name"])}</a>' for tool in stood]),
             "Use instead": webpage.listing([webpage.link(other) for other in instead]), "Last change": end}
    return (f'<tr><th scope="row">{webpage.link(project)}' + (f"<small>{escape(about)}</small>" if about else "") + "</th>"
            + "".join(f'<td data-is="{name}">{cell}</td>' for name, cell in cells.items()) + "</tr>")


def page(projects, rows):
    tools, found = {tool["id"]: tool for tool in rows}, stopped(projects)
    return webpage.fill("archive.html", many=len(found), rows="\n".join(line(p, projects, tools) for p in found),
                        checked=webpage.day(max(p["fetched"] for p in projects.values())))
