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

`scripts/fetch.py` reads the licence files in each repository and `scripts/licences.py` classifies
the text. Where that is wrong or not enough, `data/overrides.toml` holds the correction with its
reason and source.

## What counts as looked after

| Word | Meaning |
| --- | --- |
| Active | 12 or more commits in the last year, on any branch people work on |
| Quiet | 1 to 11 commits |
| Stopped | None, or the repository is archived |
| New | Less than a year old |

Commits show that someone is working. They don't show that the software is good.

## How a tool gets its status

1. **Exists:** a clean, active project does the job, and is at least a year old.
2. **New, unproven:** a clean, active project does the job or aims to, but is new or unfinished.
3. **Exists, short of people:** a clean project does the job, but is quiet or stopped.
4. **Missing, paid parts only:** only a project with paid parts does the job.
5. **Missing, partly covered:** open projects do some of the job.
6. **Missing:** nothing found.

The status sets the action: use, help, maintain, fork, build. A tool in `data/tools.toml` can set
`do` when the rule picks wrongly.

## What is measured and what is a judgement

**Measured,** from the repositories, on the date in `data/facts.json`: licence, age, commits,
stars, contributors, archived or not.

**Judged,** by reading project pages and not by using the software: whether a project does the
whole job (`full`), aims to (`coming`) or does part of it (`part`), how much a paid tool costs
people (`pain`), how hard the gap is to close (`effort`), and the notes. Nobody has tested these
projects side by side.

## Before calling something missing

Memory and one search aren't enough: many of these projects are months old. Every tool that looked
missing in December 2026 was searched for on GitHub and in the OpenAlternative directory, and about
half also on the web. That still misses projects. If you know one, add it.

GitHub also has many repositories named after paid software that hold installers, not source code.
Those are left out.

## Changing it

```sh
# 1. Add the project to data/projects.toml and use it in data/tools.toml
python3 scripts/fetch.py <project-id>     # needs the gh command, signed in
python3 scripts/catalogue.py build        # writes the pages and data/openclone.db
python3 scripts/catalogue.py check        # fails if anything is inconsistent or out of date
```

`data/openclone.db` is a SQLite copy for asking questions, and isn't committed:

```sh
sqlite3 data/openclone.db "select name, score from tool where action = 'build' order by place"
```
