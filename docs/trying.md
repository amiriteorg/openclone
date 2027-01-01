# How programs are tried

Reading about a program doesn't show whether it does the job. So for the tools people ask about most, we do ten
of their jobs in the open programs and look at what comes out.

## The rules

1. **Pick ten jobs people pay the tool for.** Take them from the maker's own pages, and link each one.
2. **Write down what has to come out, before any program is started.** It can be checked by looking at a file or a
   screen. Afterwards it isn't changed to fit a result.
3. **Use the program like a person.** Only its window, with mouse, keyboard and pen. No scripts and no command
   line. Its official manual is allowed.
4. **Use it as it is downloaded,** without plug-ins.
5. **Measure with other software.** `check.py` reads the saved files. A program doesn't judge its own work.
6. **Do it twice.** The steps are written down and run again from a fresh start. The pictures come from that run.
7. **Say who is close to us.** `ties` in the plan names the makers we work with or whose tools we use. It stands next to
   the score.
8. **Look before you say no.** Try up to three ways, and link the page that confirms it.

| Verdict | Means |
| --- | --- |
| Yes | All of what had to come out did |
| Partly | A part is missing, or it took a second program |
| No | The job can't be done |

An AI does the work, and it isn't an expert in these programs. So a page says so, and shows the pictures for
people to judge. Tell us when you know a better way, and we'll try it.

## Where it runs

In the same throwaway virtual machines as the [security check](safety.md), after the project passed it:

1. **One downloads** the programs and the test pictures and compares their checksums. It starts none of them.
2. **The next has a desktop and no network card.** The programs run there. Commands and pictures go through one
   line to the outside. A program that is up to no good reaches nobody, and the machine is thrown away.

There is no graphics card in it, so we don't say how fast a program is.

## Trying a tool

You need the machine from [safety.md](safety.md), set up once.

```sh
python3 scripts/try/desk.py root@machine photoshop gimp fetch       # downloads, once, and again after each `vet.py setup`
python3 scripts/try/desk.py root@machine photoshop gimp open        # a clean desktop, for at most 12 hours
python3 scripts/try/desk.py root@machine photoshop gimp run '. /opt/gimp.sh; web' --seconds 600
python3 scripts/try/desk.py root@machine photoshop gimp see screen.jpg
python3 scripts/try/desk.py root@machine photoshop gimp close
```

Many programs are servers, and come as a container image. Give its address as `docker://ghcr.io/teableio/teable-community` and its checksum as
`sha256`, without a tag, and name `skopeo`, `podman`, `uidmap` and `chromium` in `packages`. `tried/airtable/teable.sh` shows how it goes on:
`box` starts the server, `answers` waits until it is ready, `browser` opens Debian's Chromium, and `pick` chooses a file in the window that
Chromium opens for it. Some servers don't start without a network card, so the desktop has one that leads nowhere.

`open` takes the steps in `tried/photoshop/gimp.sh` along to `/opt`. While you write them, `put` a newer copy there
without starting again. A test file of our own has no address, so pack it as `.xz` and put it next to the steps. It comes
along too. `--desk 2` is a second desktop with the same program, so two people can work at once.
When the connection breaks in the middle of a command, close that desktop and open it again.

## Doing the jobs again

Rule 6 asks for a second run, and each new version of a program gets one too:

```sh
python3 scripts/try/desk.py root@machine photoshop gimp repeat          # all ten
python3 scripts/try/desk.py root@machine photoshop gimp repeat light    # only the desktop with that job
```

`desks` in `tried/photoshop.toml` says which jobs share a desktop. A job that needs another one's file comes after it.
All others get a desktop of their own, and they work side by side, as many as the machine has memory and processors for.
The rest wait until there is room, in no fixed order. On a quiet machine the first list starts first, so put the longest
one there. A desktop has 8 processors, or as many as `processors` says there. The files, the output and the time of each
job land in `.vet/repeats`. The command ends when the last job does, and fails if one of them did or a desktop stayed
open. A failed job leaves a picture of its screen, `shots/stopped-1.jpg`.

It only knows whether the steps ran and the files are there. Measure the files, and look at them, before you believe a
result. Three helpers in `scripts/try/hand.sh` keep the steps honest:

- `steady 30` waits until the screen stops changing and the program stops calculating, for at most 30 seconds. A program that
  never stops calculating needs `RESTLESS=1` at the top of its steps.
- `made ~/work/out/web.jpg` waits until a file that begins like that is there and complete. It ends the job when none comes
  within a minute, or when it is empty. Put it at the end of each job.
- `drawn 4` waits until the program has drawn four more pictures. Some programs look at the mouse and keyboard once for each
  picture, and miss a key that was already up again. `tried/substance-painter/armorpaint.sh` shows how to use it.

| File | Has |
| --- | --- |
| `tried/photoshop.toml` | The jobs, the programs and the test pictures, with checksums, and which jobs share a desktop |
| `tried/photoshop/prepare.sh` | What is made from the test pictures before anything starts |
| `tried/photoshop/gimp.sh` | The steps in GIMP, one function for each job. The others have one too |
| `tried/photoshop/check.py` | The measurements |
| `tried/photoshop/results.toml` | The verdicts and notes |

Then `python3 scripts/try/page.py` writes the page in `site/public/photoshop`.
Its pictures are `job-view-program.webp`, next to it. A film is such a file too, an animated one of at most
1.5 MB, and `job-view-program-still.webp` is the picture for people who asked their system for less motion. When a test
has only one program, all its pictures stand side by side.

Test pictures must be free for everybody: CC0, or a licence that allows changes and business use. NASA's own
films count too, because [NASA says](https://eol.jsc.nasa.gov/FAQ/default.htm#terms) they are "not protected by copyright unless
noted". Use no pictures of people.

## Does it start on Windows and macOS?

The ten jobs are done on Linux. For the other two, a smaller check starts the download that a new user would get:

1. It compares the file with the checksum its makers publish.
2. It installs the program and notes who signed it. On a Mac, it asks macOS whether it would let a new user open it.
3. It starts the program and waits up to five minutes for a window that is big enough to work in. The picture that some
   programs show while they load doesn't count.
4. It waits 30 seconds more, checks that the window is still there, and takes a picture of the screen.

```sh
gh workflow run starts.yml -f program=krita    # or without -f, for all in data/starts.toml
gh run download --name krita-macos             # the picture and the facts
```

It also runs on each pull request that changes `data/starts.toml`. A red one means that something went wrong, not that the
program is bad. These machines have no real graphics card, and some programs can't work without one. So look at the
picture, and find the reason, before you write anything about it.

GitHub's machines are for work that belongs to a project here. So only add programs that openclone tries or helps.
