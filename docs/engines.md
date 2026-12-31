# How openclone builds

openclone doesn't have an engine of its own. It builds on two that exist:

| What is built | Engine | What it does |
| --- | --- | --- |
| Software | [Craft Anything](https://github.com/storytold/craft-anything), by the ArtCraft team. MIT or Apache-2.0 | Runs a coding agent on a project, checks the result and refines it |
| Hardware | [Bonkbuild](https://github.com/amiriteorg/bonkbuild), by us, at [bonklabs.org](https://bonklabs.org). MIT | Picks real parts, and works out the wiring, case, firmware, drawings and shopping list |

Both are in scope, and software comes first.

openclone adds what they don't have: the [catalogue](catalogue.md), which says what is worth building
and what to start from; a plan of what the alternative has to do; proof that it does it, for one exact
version; and the rules for calling it finished. One script does all four:
[openclone.py](../skills/openclone/scripts/openclone.py). It builds nothing itself.

If an engine lacks something, change it there. Don't build a second one here.

[openclone.sh/clone](https://openclone.sh/clone/) shows it with a real program. `builds/keyshot.toml` and `builds/keyshot.json` are
copies of `clone.toml` and `proof.json` from [Materialism](https://github.com/amiriteorg/materialism), and `site/public/clone/`
has what its ten jobs made. When you copy a newer proof, copy its pictures with it.

## The tool

It needs Python 3.11 and works without a copy of this repository. It then reads the catalogue from
[openclone.sh/catalogue.json](https://openclone.sh/catalogue.json). As a skill, an AI agent can use it too:
`npx skills add amiriteorg/openclone --skill openclone`, or copy [skills/openclone](../skills/openclone) into the folder where your agent
keeps its skills.

| Command | What it does |
| --- | --- |
| `find figma` | Says what to use instead and what it lacks. For a tool we don't list, where to look |
| `next design` | What is missing and most worth building |
| `new nearpod` | Writes `clone.toml`, the plan. It knows the project to start from, its newest version, and the jobs that failed in [our own tests](trying.md). It refuses when a good open one exists |
| `fill` | The text for an AI that reads the paid tool's public pages and fills in the plan. `fill --go` starts your coding agent with it. When the first ten jobs work, the text asks what the paid tool has that your program still lacks |
| `check` | Says what the plan still lacks: ten different jobs, each with a public source and something to check. More than ten only when the first ten have worked |
| `start` | Says what this computer lacks and whether the project you start from has changed, and prints the commands. `start --go` also runs them |
| `brief` | The text for the engine. `brief 3` is only the third job |
| `prove` | Does each job with the command in the plan, and keeps the result in `proof.json`: which version, what it said, and a fingerprint of the files it made. Files from an earlier run are put away first, so they can't count. The jobs run in order, and one may use what the jobs before it made |
| `doubt` | Plants each mistake that the plan names in a copy of its own, does the job there, and says whether the job's proof failed, and why. The job is first done in a copy without a mistake, and once more at the end when a mistake was noticed, so that nothing else made the proof fail. `status` counts them for the version you have now |
| `review` | The text for the second AI. `reviewed ../report.md --by "GPT-6.3"` keeps its check. The report has to end with the line that `review` asks for, and stay outside the program's folder |
| `status` | What is proved for the version you have now. Any change to the program or the job makes the older proof out of date, and so does a changed or missing file, also one from an earlier job |
| `page` | The same as a page with the pictures that the jobs made, `proof.html` |

## Starting a build

1. Take the next tool from the [build list](build-list.md), or ask `openclone.py next`.
2. In an empty folder, run `openclone.py new <tool>`, and fill in the plan until `check` has nothing to say. `fill --go` has your
   coding agent do that. Read what it wrote. Plans that we work on are in [builds](../builds). Use one with `--in builds/expensify.toml`.
3. Run `openclone.py start`, and then the commands that it prints. They make a folder for the program beside this one.
4. In that folder, commit what the engine made, then `prove`, look at the files yourself, and have a second AI check it.

For a tool with a project to start from, the engine changes a fresh copy of that project in place, at the version that was
read, so its history and licence stay.

## The plan

| Field | Meaning |
| --- | --- |
| `tool`, `name` | The tool's id in the catalogue, and its name. Leave `tool` out when we don't list it |
| `engine` | `craft-anything` or `bonkbuild` |
| `made` | Where the program is that was built from this plan, so that nobody builds it again |
| `goal` | One or two sentences: what it is, for whom, and where it runs |
| `example` | One thing that a real person would make with it, with its measures and files. All jobs use it, so that they fit together |
| `later` | What people also pay for, and this version leaves out |
| `searched` | Where you looked for an open one, with which words, and what you found. At least three places. Not needed when you start from a project |
| `[base]` | The project to start from: `name`, `url`, `licence`, and `revision`, the full commit of the version you read |
| `[[jobs]]` | What it has to do. Software lists the paid tool's ten main jobs, and nothing else for the first version. When those work, more may follow, as jobs 11 and up. For a project we help, only what it lacks, most wanted first |
| `does` | One job, in words a user would use |
| `done` | What anybody can check, with a file that a real person could have, and what has to happen when it goes wrong. `check` refuses "Works well" |
| `source` | The public page that describes it, or a list of them |
| `base` | Whether the project you start from does it: `yes`, `part` or `no`. Read its code to find out |
| `proof`, `shows` | A command that does the job and fails when it doesn't work, and the files it makes. It is started without a shell, so more than one step goes in a script that stops at the first mistake, or in `bash -c '...'` with `&&` between the steps. `check` refuses what hides a failure, such as `\|\| true`, a pipe without `pipefail` or a `$(...)` inside another command, but it can't look into your scripts. When the program has to be built, the proof builds it: git ignores the build, so nobody would notice an old one. The builder writes them, and the second AI checks that they prove something. A file has one name (`proof/1.png`, not `./proof/1.png`), and may not be part of the program |
| `mistakes` | Mistakes that a user would notice, each under `[[jobs.mistakes]]`: `file`, a `text` that stands in it once, what to put there `instead`, and `why` it matters. `doubt` breaks a copy of the program with each of them, and the job's proof has to fail. They don't change the job, so its proof stays good |
| `[release]` | What the five points of the [README](../README.md#when-a-release-counts) need: `install`, `import` and `scan` are commands (`import` opens what people can take out of the paid tool, so its own files or what it exports), `guides` are files, and `testers` are five people. For hardware only `guides` and `record` count: the quality record, signed by somebody who built one |

## Rules

- **Clean room, always.** Work from public pages and help texts. Craft Anything also has a deep mode,
  which reads a program's code. It is never used on a paid product.
- **Read a stranger's plan before you prove it.** `prove` runs the commands in it, without a shell and with your rights. `doubt` runs them
  too, on the program with the changes that the plan names. A copy is not a sandbox. `check` lists all the commands and changes, and nothing else in a plan is ever run.
- **A proof is only as honest as its author.** Anybody can write a command that makes a pretty file, or edit `proof.json`. So look at what came out, and let
  the second AI try to break it.
- **Doubt the proof.** A chart program had proved ten of its ten jobs, and 30 difficult tables still found 25 faults, such as 1.234 inhabitants
  shown as 1.2. The proofs had only looked at the examples that the builder knew, and when we planted 17 mistakes, 8 got
  past the proof of the job that they broke. So break the program and see whether they notice, and let one test try hundreds of random inputs.
- **"Ready" is not finished.** An engine that says "Ready" makes a claim. A build is finished
  when it meets the five points in the [README](../README.md#when-a-release-counts), and a person says so.
- **A second AI checks every build.** It comes from another company than the one that built it, because an AI overlooks its
  own mistakes. It starts fresh, in a copy of the project, with the text from `review` and without our opinion. What it
  finds is a lead: repeat it, fix it, and have the fix checked again. Its approval alone doesn't finish a build either.
- **Helping is one job at a time.** The brief asks for the first job the project doesn't do yet, tested and
  described in its own guides. Name another job by its number: `brief 3`. Ask before you contact its owners.
- **Try it on real material.** In our first three builds the engine's own tests missed four faults, which a real file or a look at
  the window showed. Use the files a real person would open, and look at the result in the program itself.
- **A design is not a device.** Nothing Bonkbuild designed has been built yet, by its own account. A
  hardware alternative counts once somebody has built it, done Bonkbuild's bench tests and signed its quality
  record.
- **Approve commands yourself.** `--unattended` still let the agent run commands in our test, so use it
  only on a computer or in a container you can afford to lose.
- **Keep the engine's own files out of commits.** Craft Anything writes its records, transcripts and logs into the project
  folder. The brief lists them.

## What was tried

On 24 and 25 December 2026, on one Mac and a Linux machine inside it:

- Craft Anything 0.7.0 added a smoothing step to Meshwright from
  [our plan](../builds/ai-mesh-cleanup.toml), with Claude Code. It took 36 minutes, in a macOS sandbox
  that could write to that copy, temporary files and its own session files. The change was small, fitted the project and had tests and guides.
  It called itself failed, because two of Meshwright's tests fail on a Mac without the change too.
- On a real AI-made model, that step threw one corner far out of place and folded 17 triangles over. Its
  own tests had missed both. We fixed them by hand.
- Craft Anything built the other two features of that plan the same way, both at once, in about 45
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
