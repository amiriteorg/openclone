---
name: openclone
description: Finds the free, open source alternative to a paid tool or subscription, and builds one with AI when none exists. Use when someone wants to replace, cancel, self-host or stop paying for a product such as Figma, Photoshop, Notion or Zapier, asks for an open source or private alternative, or asks to clone, rebuild or recreate a paid app as open source.
license: AGPL-3.0
---

# openclone

First find out whether an open alternative exists. Most of the time it does, and building another one wastes everybody's work. Only build when
nothing does the job.

The tool is `scripts/openclone.py`, next to this file. It needs Python 3.11 and nothing else, and git for a build. The commands below run in other
folders than this one, so give the script its full path each time: `openclone.py` stands for `python3 <this folder>/scripts/openclone.py`. It fetches the
catalogue from openclone.sh once a day and sends nothing. `openclone.py --help` lists every command.

## 1. Look for one that exists

```sh
openclone.py find nearpod
```

- **It names one to use or try:** tell the person what it is, what it lacks, its licence and where it runs. Say whether it is new or hardly looked after.
  Stop there, unless they want more.
- **"Closest", and nothing does the whole job:** say what is missing. Often the closest one is enough for that person, so ask what they use the paid tool
  for.
- **It isn't listed:** that isn't proof that nothing exists. Search GitHub with the words for the job, not only the product's name, then Codeberg, the web
  and a directory. Many good projects are months old, so also sort by last update. Read a project's own page before you name it. A repository named after
  a paid product that only holds an installer is often malware.

What the catalogue says about licences, dates and activity is measured. What a project does is mostly read from its page, not tried. Say so.

## 2. Write the plan

Only when the person wants it built:

```sh
mkdir nearpod-plan && cd nearpod-plan               # a new, empty folder
openclone.py new nearpod            # writes clone.toml here
openclone.py fill                   # says how to fill it in. Follow that yourself
openclone.py check                  # says what it still lacks
```

`new` fills in what the catalogue knows: the project to start from, or the jobs that failed in openclone's own tests. You fill in the rest, from the
maker's public help pages. `check` sees whether everything is there, and not whether it is right.

Show the plan to the person before you build. Ten jobs is a first version. Leave the rest out until those ten work.

**Clean room, always.** Work from public pages and help texts. Never read, decompile or copy the paid product's code, and don't use its name, logo,
pictures, wording or look.

## 3. Build it

```sh
openclone.py start                  # what is missing here, and the commands to run
openclone.py start --go             # the same, and run them
```

[Craft Anything](https://github.com/storytold/craft-anything) builds software and
[Bonkbuild](https://github.com/amiriteorg/bonkbuild) hardware. Both start a coding agent that runs commands as the person and usually costs money, so ask
before you use `--go`, and take a container or a spare machine when you can. Without an engine, you can follow the text from `openclone.py brief` yourself.

The program gets a folder of its own beside the plan, named after the tool, with a copy of clone.toml in it. Work in that folder from here on.

One job at a time. Give each job a `proof` in clone.toml: a command that does the job and fails when it doesn't work, and in `shows` the files it makes. The file has to be
made by the program itself, from a file that a real person could have. The command is started without a shell, so put several steps in a script that stops at
the first mistake. When the program has to be built first, the command builds it, or an old build
could pass. A job may use what the jobs before it made.

## 4. Prove it

```sh
cd ../nearpod                                                       # the program's own folder
git add <files> && git commit                                       # a proof belongs to one version
openclone.py prove                                  # does the jobs, keeps the result in proof.json
openclone.py doubt                                  # breaks the program in a copy, and says which mistakes the proofs missed
openclone.py status                                 # what is proved for this version, and what isn't
```

`prove` runs the commands in clone.toml, and `doubt` also runs the program with the changes that the plan names. A copy is not a sandbox. `check` lists
the commands and the changes. When somebody else wrote the plan, show them to the person first.

- A proof that passes when the program is broken looks at too little. For each job, name two mistakes that a user would notice, under `[[jobs.mistakes]]` in clone.toml:
  `file`, a `text` that stands in it once, what to put there `instead`, and a `why` that no other one has. `doubt` plants each in a copy of its own and says why the proof failed. Read that:
  a proof that stopped for another reason hasn't noticed anything.
- Open the files that a job made, and look at them. A command that passes can still make an ugly or empty picture.
- An engine or an agent that says "ready" proves nothing. `status` decides, and any change to the program makes the old proofs out of date. "input changed"
  means that an earlier job has made another file since, so prove that job again.
- Then have an AI from another company check it, in a fresh copy: `openclone.py review` prints its instructions. Repeat what it finds
  before you believe it, fix it, and keep the check with `openclone.py reviewed ../report.md --by "<model>"`. The report stays outside the
  program's folder, where it would count as a change, and has to end with the line that `review` asks for.

Report what `status` says, with the jobs that aren't proved. Never call the result finished, or a full replacement, before it is.

## 5. Go on

When the first ten jobs work and the person wants more, or asks how close it is to the paid tool, `openclone.py fill` prints other instructions: go through the maker's whole
list of help pages, say for each thing whether the program does it, and add the most wanted missing ones to clone.toml as jobs 11 and up. `openclone.py brief 11` is the text
for one of them. `prove` then does all jobs, the old ones too, so nothing that worked can break unseen.

## Ask first

Ask the person before you publish anything, offer a change to somebody else's project, write to its owners, or spend money.
