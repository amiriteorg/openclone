# How the catalogue works

The question for every paid tool is: can people switch to something that is free, open and looked
after? If not, openclone builds it, forks it, or helps whoever has started.

## What counts as open

| Grade | Meaning |
| --- | --- |
| Clean | Every part of the project's repository is under an open source licence, the server included |
| Paid parts | Mostly open, with some folders or features under a paid licence |
| Not open source | The code can be read, but the licence limits how you use it |

Selling a second, commercial licence for the same code still counts as clean. Limits on business
use, hosting or competing do not. Model weights and content have their own licences, which this
doesn't check.

Circuit boards, machine parts, maps and pictures often come under Creative Commons instead of a software
licence. BY, BY-SA and CC0 count as open, because anyone may use, change and sell the work. The
[Open Definition](https://opendefinition.org/licenses/) lists them too. Versions with NC (no selling) or ND (no
changes) don't count.

These licences aren't made for software: they say nothing about source code or patents. So an asterisk marks every
project that has one.

`scripts/fetch.py` reads the licence files in each repository and `scripts/licences.py` classifies
the text. Where that is wrong or not enough, `data/overrides.toml` holds the correction with its
reason and source.

## Games and hardware

- **Games:** a project does the whole job when you can play it on its own, with its own pictures and levels. If it
  needs the files of the paid game, it does part of the job.
- **Hardware:** a project does the whole job when its design is open and you can build it or buy it. Software that
  frees a device you own from its maker counts too, and the note says that you need the device.

A game's pictures and music can have another licence than its code. The check reads the code's.

## Where a project runs

The third value in `data/projects.toml` says where people can use a project today:

| Word | Meaning |
| --- | --- |
| `mac` `windows` `linux` | A program for it, or a command-line tool or code library that works there |
| `ios` `android` | An app for it |
| `vr` | Made to be used in a headset |
| `web` | Used in a browser, on somebody's server or your own |
| `device` | Something you build or buy, its firmware, or a system you install in place of another |

- What a project only plans doesn't count, and neither does running it through WSL or Wine.
- An app doesn't count when the project's page says that its code is closed.
- A web app is `web`, whatever its server runs on. It gets `mac` or `ios` as well when it has an app for that.
- An add-on has the places of the program it belongs to.

The filter on the site shows a tool when the project that earns it its state runs there. "Covered" on Mac means that
a settled open project runs on a Mac, not that any of the projects named does.

AI read this from each project's page, release files and store links on 25 December 2026, and nobody installed them
to check. We looked twice at the projects the catalogue names first. Of 110 others picked at random, about three were
wrong, so expect a few mistakes. The daily check doesn't look at this.

## What counts as looked after

| Word | Meaning |
| --- | --- |
| Active | 12 or more commits in the last year, on any branch people work on |
| Quiet | 1 to 11 commits |
| Stopped | None, or the repository is archived |
| New | Less than a year old |

Commits show that someone is working. They don't show that the software is good.

## The archive

A stopped project leaves the list by itself when nobody would miss it: for every paid tool it is listed for, another project
does the whole job, is at least as open, is at least a year old, and is active or quiet. Then
[the archive](https://openclone.sh/archive/) has it, with what to use instead. When work starts again, or its replacement
stops, it is back on the list after the next check.

It stays on the list, marked as stopped, when another project only does a part, because that can be a different part. It
stays too when `base` names it as the one to start from, or when AI agents use it. No tool changes its status because of
the archive. `retire` in `scripts/catalogue.py` has the rule. In `data/` nothing moves: a stopped project keeps its lines.

## How a tool gets its status

1. **Exists:** a clean, active project does the job, and is at least a year old.
2. **Exists, falls short:** the same, but it lacks something most people pay the other tool for.
3. **New, unproven:** a clean, active project does the job or aims to, but is new or unfinished.
4. **Exists, short of people:** a clean project does the job, but is quiet or stopped.
5. **Missing, paid parts only:** only a project with paid parts does the job.
6. **Missing, partly covered:** open projects do some of the job.
7. **Missing:** nothing found.

The status sets the action: use, help, maintain, fork, build. A tool in `data/tools.toml` can set
`do` when the rule picks wrongly.

## When an open tool falls short

"Exists" alone doesn't mean good. A tool is marked `short = true` when the open project lacks a main
part of the job, or does it clearly worse. The `note` says what, and `source` links to a page that
proves it: the project's own roadmap, documentation, issue list or website. An opinion isn't enough.

"Exists" without that mark means nobody has shown a problem yet. It doesn't mean somebody checked.

Software that comes free with something you bought counts as a paid tool too, such as the apps for
printers, mice and watches. You paid for the device, and the app is what makes it work.

A service that costs nothing because it shows adverts, sells what it learns about you or keeps your work locked in counts
too, such as Google Maps, Reddit and Discord. You pay for it in another way.

## Servers and skills for AI agents

[openclone.sh/agents](https://openclone.sh/agents/) lists what lets an AI agent use other programs. `data/agents.toml` has
three parts:

- **`groups`:** the servers, skills and tools, by the kind of work. Each one is also a project in `data/projects.toml`, so
  it gets the same licence reading, daily check and security check. `kind` is `server` for an MCP server, `skill` for a
  written guide that an agent reads, and `tool` for anything else an agent runs. `for` names the open programs it works
  with. A server that people hardly use, or one that does what a program already does itself, stays out.
- **`own`:** open programs that come with an MCP server of their own, and the place of the proof in their repository. A
  mention in a plan or a waiting list isn't proof.
- **`without`:** good open programs for which we found no server or skill, or only a first attempt. They are on
  [openclone.sh/gaps](https://openclone.sh/gaps/) as work for whoever wants it.

AI read their pages and files on 28 December 2026. Nobody has installed or tried them. The weekly search looks for new
ones, and for the first good one for each program in `without`.

## What is measured and what is a judgement

**Measured,** from the repositories, on the date in `data/facts.json`: licence, age, commits,
stars, contributors, archived or not. A program reads each project again every week: see
[upkeep.md](upkeep.md).

**Judged,** by reading project pages and not by using the software: whether a project does the
whole job (`full`), aims to (`coming`) or does part of it (`part`), how much a paid tool costs
people (`pain`), how hard the gap is to close (`effort`), and the notes. For a few tools we also did
the same ten jobs in several open programs, side by side: see [trying.md](trying.md). All the others are judged by
reading alone.

## Before calling something missing

Memory and one search aren't enough: many of these projects are months old. Every tool that looked
missing in December 2026 was searched for on GitHub, and most also in the OpenAlternative directory or on
the web.

Search GitHub by recent activity as well as by stars. The one search that found the most was for projects
that call themselves an alternative and were worked on this year:

```sh
gh search repos "Mindbody alternative" --updated ">2026-03-01" --sort updated
```

It found an open project for 24 tools that had looked missing. Of the 61 projects it added, 53 were
started in 2026 and 51 have fewer than 50 stars. Nobody has tested them, so they count as "New, unproven".

Two things are still left out:

- `fetch.py` reads GitHub, GitLab, Codeberg and other Gitea sites. Projects that live on SourceForge
  or their own site aren't listed, such as OmegaT and Sweet Home 3D. The paid tools they replace
  aren't listed as missing either.
- Projects nobody described in English.

If you know one we missed, add it.

GitHub also has many repositories named after paid software that hold installers, not source code.
Those are left out.

## Changing it

```sh
# 1. Add the project to data/projects.toml and use it in data/tools.toml.
#    A new paid tool needs its maker's page in data/pages.toml too, and python3 scripts/pages.py <tool-id>
#    Say what it is, and what else people call it, in data/search.toml.
python3 scripts/fetch.py <project-id>     # needs the gh command, signed in
python3 scripts/vet/vet.py root@machine <project-id>     # security check, see safety.md
python3 scripts/catalogue.py build        # writes the pages and data/openclone.db
python3 scripts/catalogue.py check        # fails if anything is inconsistent or out of date
```

`data/openclone.db` is a SQLite copy for asking questions, and isn't committed:

```sh
sqlite3 data/openclone.db "select name, score from tool where action = 'build' order by place"
```
