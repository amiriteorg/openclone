<picture>
<source srcset="brand/logo.svg" media="(prefers-color-scheme: dark)">
<img src="brand/logo-dark.svg" width="320" alt="">
</picture>

# openclone

A free, open source alternative to every paid tool people rely on, both software and hardware. Software comes first.

openclone is two things: a catalogue of what already exists, and a tool that plans what's missing, has AI build it, and keeps the proof that it works.

**Status:** December 2026. The catalogue and the tool are ready to use. No alternative has met [all five conditions](#when-a-release-counts) yet, so none counts as released.

## Find an alternative

[docs/catalogue.md](docs/catalogue.md) covers more than 940 paid tools and 1,900 open projects, with the licence and state of each project. It goes from office software, games and operating systems to robots, smart homes, lab gear and headsets. On [openclone.sh](https://openclone.sh) you can search it and filter it by the system you use.

Two more lists are on the site: [servers and skills for AI agents](https://openclone.sh/agents/), so that an agent can work in your programs, and [what's missing](https://openclone.sh/gaps/), which shows the fields that miss most, the most useful work and the projects that need people.

A tool only counts as covered when a project is open source all the way through and people still work on it. Where one exists and isn't good enough yet, the catalogue says what it lacks. Otherwise the tool is listed as missing. [How that's decided](docs/method.md).

## What openclone will work on

[docs/build-list.md](docs/build-list.md) ranks every gap as something to build, fork, maintain or help finish. Where someone is already building an open version, openclone helps them instead of starting a rival.

First up, six projects to help:

1. **Substance 3D Painter:** [TextureCraft](https://github.com/storytold/texturecraft)
2. **SolidWorks and Fusion:** [SolidCraft](https://github.com/tangency-labs/solidcraft)
3. **Cleaning up AI-generated 3D models:** [Meshwright](https://github.com/GeekatplayStudio/Meshwright)
4. **Photoshop:** [PhotoCraft](https://github.com/storytold/photocraft)
5. **Illustrator:** [VectorCraft](https://github.com/storytold/vectorcraft)
6. **Premiere Pro:** [FilmCraft](https://github.com/storytold/filmcraft)

[What each one still lacks](docs/build-list.md#start-here)

The first one we start ourselves is [Kaputnik](https://github.com/amiriteorg/kaputnik), a desktop game like Kerbal Space Program. An open one for the browser, [Starwright](https://github.com/jsmith0475/Starwright), turned up while we planned it. Kaputnik goes on only if its first playable version offers something Starwright can't.

The second is [Materialism](https://materialism.app), a KeyShot alternative that runs in the browser: open a CAD or 3D file, put materials on it and save a ray-traced picture. It is new, and it hasn't met the five conditions below yet.

## How it builds

One script finds an alternative or plans a new one. It needs Python 3.11 and nothing else:

```sh
curl -o ~/openclone.py https://raw.githubusercontent.com/amiriteorg/openclone/main/skills/openclone/scripts/openclone.py
python3 ~/openclone.py find photoshop       # what to use instead, and what it lacks
```

Nothing open runs a live lesson as Nearpod does yet, for example. So, in a new and empty folder:

```sh
python3 ~/openclone.py new nearpod          # writes the plan of a build, with blanks
python3 ~/openclone.py fill --go            # your coding agent reads the public help pages and fills them in
python3 ~/openclone.py check                # says what is still missing
python3 ~/openclone.py start --go           # builds it with Craft Anything, in a folder beside this one
```

And then, in the folder of the new program, once its work is committed:

```sh
python3 ~/openclone.py prove                # does each job, and keeps what came out
python3 ~/openclone.py doubt                # breaks the program in a copy, and sees whether the proofs notice
python3 ~/openclone.py status               # what is proved for this version, and what is left
```

Both `--go` start a coding agent that runs commands on your computer and usually costs money. Without `--go` you see what would happen.

Your AI agent can use it as a skill: `npx skills add amiriteorg/openclone --skill openclone`.

It builds nothing itself. [Craft Anything](https://github.com/storytold/craft-anything) builds software and [Bonkbuild](https://bonklabs.org) hardware. openclone gives them a plan with ten jobs that anybody can check, starts from the best open project there is, and asks for proof of every job, for one exact version. [How to start a build](docs/engines.md).

## When a release counts

Software has to meet all five before it is called released:

1. It installs with one command on a clean Linux, macOS or Windows machine.
2. It imports your data from the paid tool.
3. It covers the paid tool's ten main workflows, checked by five outside testers.
4. It passes a security audit, or automated dependency and container scans.
5. It has a getting started guide, a migration guide and an honest list of what you lose by switching.

Hardware counts once somebody has built it, done Bonkbuild's bench tests and signed its quality record.

Everything is free, with no paid edition.

## Read more

- [How the catalogue works](docs/method.md): what is measured, what is a judgement and how to change it
- [How it stays up to date](docs/upkeep.md): the daily check and the weekly reading
- [News feed](https://openclone.sh/feed.xml): what is new, for a feed reader
- [Project plan](docs/plan.md): architecture, roadmap, funding and risks
- [Brand kit](brand/README.md): logo, colours, type and the drawings

To suggest a tool, point out a project we've missed or correct a mistake, [open an issue](https://github.com/amiriteorg/openclone/issues).

## Licence

The list is free for any use, without asking or naming us: everything in [`data/`](data), and the two pages made from it, [docs/catalogue.md](docs/catalogue.md) and [docs/build-list.md](docs/build-list.md), are under [CC0](data/LICENSE). What projects say about themselves, such as the descriptions in `data/facts.json`, belongs to them.

The rest of this repository is under the [AGPL-3.0](LICENSE). Upstream projects keep their own licences.

openclone is not affiliated with or endorsed by the companies whose products are named here. Product names are trademarks of their owners and are used only to say what each project is an alternative to.
