# How openclone builds

openclone doesn't have an engine of its own. It builds on two that exist:

| What is built | Engine | What it does |
| --- | --- | --- |
| Software | [Craft Anything](https://github.com/storytold/craft-anything), by the ArtCraft team. MIT or Apache-2.0 | Runs a coding agent on a project, checks the result and refines it |
| Hardware | [Bonkbuild](https://github.com/amiriteorg/bonkbuild), by us, at [bonklabs.org](https://bonklabs.org). MIT | Picks real parts, and works out the wiring, case, firmware, drawings and shopping list |

Both are in scope, and software comes first.

openclone adds what they don't have: the [catalogue](catalogue.md), which says what is worth building
and what to start from; a spec of what the alternative has to do; and the rules for calling it finished.

If an engine lacks something, change it there. Don't build a second one here.

## Starting a build

1. Take the next tool from the [build list](build-list.md). `python3 scripts/brief.py` shows the first ones, and what
   each still needs.
2. Write `builds/<tool id>.toml`. [expensify.toml](../builds/expensify.toml) is an example for something
   we build, [ai-mesh-cleanup.toml](../builds/ai-mesh-cleanup.toml) for a project we help.
3. Print the brief, read it, and run the commands it gives you:

```sh
python3 scripts/brief.py expensify
```

For a tool with a project to start from, the engine changes a fresh copy of that project in place, so
its history and licence stay.

## The spec

| Field | Meaning |
| --- | --- |
| `engine` | `craft-anything` or `bonkbuild` |
| `goal` | One or two sentences: what it is, for whom, and where it runs |
| `jobs` | What it has to do. Software lists the paid tool's ten main jobs, and nothing else for the first version. For a project we help, only what it lacks, most wanted first |
| `does` | One job, in words a user would use |
| `source` | The public page that describes it |
| `base` | Whether the project you start from does it: `yes`, `part` or `no`. Read its code to find out |

## Rules

- **Clean room, always.** Work from public pages and help texts. Craft Anything also has a deep mode,
  which reads a program's code. It is never used on a paid product.
- **"Ready" is not finished.** Craft Anything says "Ready" even when no test ran. A build is finished
  when it meets the five points in the [README](../README.md#when-a-release-counts), and a person says so.
- **A second AI checks every build.** It comes from another company than the one that built it, because an AI overlooks its
  own mistakes. It starts fresh, in a copy of the project, with this brief and without our opinion:
  `python3 scripts/brief.py ai-mesh-cleanup 3 check`. What it finds is a lead: repeat it, fix it, and have the fix checked
  again. Its approval alone doesn't finish a build either.
- **Helping is one job at a time.** The brief asks for the first job the project doesn't do yet, tested and
  described in its own guides. Name another job by its number: `brief.py ai-mesh-cleanup 3`. Ask before you
  contact its owners.
- **Try it on real material.** The engine tests with examples it made up, and those miss things. Use the
  files a real person would open, and look at the result in the program itself.
- **A design is not a device.** Nothing Bonkbuild designed has been built yet, by its own account. A
  hardware alternative counts once somebody has built it, done Bonkbuild's bench tests and signed its quality
  record.
- **Approve commands yourself.** `--unattended` still let the agent run commands in our test, so use it
  only on a computer or in a container you can afford to lose.
- **Keep session logs out of commits.** Craft Anything writes them into the project folder. The brief
  lists them.

## What was tried

On 24 and 25 December 2026, on one Mac and a Linux machine inside it:

- Craft Anything 0.7.0 added a smoothing step to Meshwright from
  [our brief](../builds/ai-mesh-cleanup.toml), with Claude Code. It took 36 minutes, in a macOS sandbox
  that could write to that copy, temporary files and its own session files. The change was small, fitted the project and had tests and guides.
  It called itself failed, because two of Meshwright's tests fail on a Mac without the change too.
- On a real AI-made model, that step threw one corner far out of place and folded 17 triangles over. Its
  own tests had missed both. We fixed them by hand.
- Craft Anything built the other two features of that brief the same way, both at once, in about 45
  minutes: smoothing only a painted area, and a normal map from the detailed shape when a model is made
  lighter. Trying them on the AI-made model and in the window found two more faults its tests had
  missed. The map was read from the wrong side where the model is thin, and a line of text was squeezed
  into a narrow column.
- The Mac and Linux versions of Meshwright are written by hand. They have their own menus, keys, folders and
  packages. Rebuilding in quads works there because we compile the library for it, pyQuadriFlow.
- Alchemi reviewed all of it. Of its five notes, two led to fixes: a failure that was never shown, and a
  script without tests. Using the program on both systems found what it can't see: files that other accounts could
  read, and an old page shown after an update.
- On 25 December the work went to the owners: Smooth in
  [#6](https://github.com/GeekatplayStudio/Meshwright/pull/6) and the normal map in
  [#7](https://github.com/GeekatplayStudio/Meshwright/pull/7), once Meshwright's own tests passed on Windows, and the
  Mac fix for pyQuadriFlow, tried on one Mac, in [#1](https://github.com/satabol/pyQuadriFlow/pull/1).
  [Issue #8](https://github.com/GeekatplayStudio/Meshwright/issues/8) asks whether Meshwright's owner wants the Mac
  and Linux versions. All tests pass there too, on both kinds of processor.
- GitHub's machines found what our own had missed: a busy download site made the installer leave out rebuilding in
  quads.
- Bonkbuild at `b59debe` designed a CO2 monitor from one sentence, with parts, wiring, case and firmware.
  No language model was used and nothing was built.
