<picture>
<source srcset="brand/logo-light.svg" media="(prefers-color-scheme: dark)">
<img src="brand/logo.svg" width="360" alt="">
</picture>

# openclone

A free, open source alternative to every paid tool people rely on, both software and hardware. Software comes first.

openclone is two things: a catalogue of what already exists, and the skills and systems for building what's missing with AI.

**Status:** December 2026. The catalogue is ready to read, and the first two builds have a spec. No alternative has been released.

## Find an alternative

[docs/catalogue.md](docs/catalogue.md) covers almost 500 paid tools and more than 1,000 open projects, sorted by category, with the licence and state of each project. It lists only software so far.

A tool only counts as covered when a project is open source all the way through and people still work on it. Where one exists and isn't good enough yet, the catalogue says what it lacks. Otherwise the tool is listed as missing. [How that's decided](docs/method.md).

## What openclone will work on

[docs/build-list.md](docs/build-list.md) ranks every gap as something to build, fork, maintain or help finish. Where someone is already building an open version, openclone helps them instead of starting a rival.

First up:

1. **Cleaning up AI-generated 3D models:** help [Meshwright](https://github.com/GeekatplayStudio/Meshwright) run on the Mac, and add smoothing.
2. **Expenses, like Expensify:** build it, starting from [ExpenseStuff](https://github.com/JoshuaStorm1017/expensestuff) for teams and approval, and [TaxHacker](https://github.com/vas3k/TaxHacker) for reading receipts.

## How it builds

openclone builds software with [Craft Anything](https://github.com/storytold/craft-anything) and hardware with [Bonkbuild](https://bonklabs.org). What it adds is the catalogue, a spec of what each alternative has to do, and the rules below. [How to start a build](docs/engines.md).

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
- [Project plan](docs/plan.md): architecture, roadmap, funding and risks
- [Brand kit](brand/README.md): logo, colours, type and the tool shapes

To suggest a tool, point out a project we've missed or correct a mistake, [open an issue](https://github.com/amiriteorg/openclone/issues).

## Licence

[AGPL-3.0](LICENSE) for this repository. Upstream projects keep their own licences.

openclone is not affiliated with or endorsed by the companies whose products are named here. Product names are trademarks of their owners and are used only to say what each project is an alternative to.
