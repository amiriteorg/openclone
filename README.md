<img src="assets/icon.svg" width="64" height="64" alt="">

# openclone

Free, open source, self-hosted alternatives to the paid software people use every day.

For most paid tools a good open project already exists. What's missing is an easy install, a way to bring your data across, and someone keeping it updated. openclone finds that project, packages it, writes the importer and sends improvements back upstream. It builds something new only when nothing suitable exists.

**Status:** planning, December 2026. There is nothing to install yet. This repository holds the plan, and work is scheduled to start in January 2027. The website will be at openclone.sh.

## What comes first

These are the first-wave candidates, not commitments. At most three will be in progress at once.

| An open alternative to | Starting from |
|---|---|
| Adobe Photoshop (light use) | GIMP, Krita |
| Microsoft Office | Collabora, ONLYOFFICE |
| Notion | AFFiNE Community Edition or AppFlowy, [licences under review](docs/plan.md#wave-1-candidates-12-months) |
| Figma (light use) | Penpot |
| GitHub (private repositories) | Gitea, Forgejo |
| Tableau, Power BI | Metabase, Superset |
| Jira | OpenProject, plus a Jira importer |
| Zapier | Undecided: [n8n's licence isn't open source](docs/plan.md#wave-1-candidates-12-months) |
| Obsidian | Logseq, or our own Markdown core |

## When a release counts

Each project has to meet all five before it is called released:

1. It installs with one command on a clean Linux, macOS or Windows machine.
2. It imports your data from the paid tool.
3. It covers the paid tool's ten main workflows, checked by five outside testers.
4. It passes a security audit, or automated dependency and container scans.
5. It has a getting started guide, a migration guide and an honest list of what you lose by switching.

Everything is free, with no paid edition.

## Read more

- [Project plan](docs/plan.md): scope, how we choose between adopting and building, architecture, roadmap, funding and risks

To suggest a tool, point out a project we've missed or offer to maintain one, [open an issue](https://github.com/amiriteorg/openclone/issues).

## Licence

[AGPL-3.0](LICENSE) for this repository. Upstream projects keep their own licences.

openclone is not affiliated with or endorsed by the companies whose products are named here. Product names are trademarks of their owners and are used only to say what each project is an alternative to.
