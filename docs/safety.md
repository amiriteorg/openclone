# How projects are checked for security

Many projects in the catalogue are new and few people have looked at them. Before a project is listed, its
code is checked for signs that it could harm whoever installs it. The check runs nothing from the project.

## What is checked

| Check | Looks for |
| --- | --- |
| [Alchemi](https://github.com/amiriteorg/alchemi) | Code that runs text as code, unsafe page updates, passwords in the source and weak hashes, in JavaScript and TypeScript |
| [Semgrep](https://github.com/semgrep/semgrep), security-audit rules | Risky calls in many languages. Only the rules marked as errors |
| [Gitleaks](https://github.com/gitleaks/gitleaks) | Keys and passwords left in the files |
| [OSV-Scanner](https://github.com/google/osv-scanner) | Dependencies with known security holes |
| `scripts/vet/signals.py` | Install steps that download something, disguised code, bundled programs, tasks that start when a folder is opened, and readme links to downloads elsewhere |

## Where it runs

Reading a stranger's code can be risky too, because a scanner can have holes of its own. So the work is done in
two virtual machines that are thrown away afterwards:

1. **The first downloads.** It can reach the internet, but not the machine it runs on or any private network
   around it. It tries, and stops if anything answers.
2. **The second scans.** It has no network card. It gets the downloads read-only, and only its reports come out.

The same machines are used to [try programs](trying.md). There the second one does run them, also without a
network card. Only programs that passed this check are tried.

Our machines only run Linux. To see whether a program starts on Windows and macOS, we start its official download on
[GitHub's machines](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners), which are thrown away too.
Those can reach the internet, so the program gets a machine of its own, and nothing there is secret or can write to this
repository. Only programs that passed this check are started, and `start.py` refuses to run anywhere else.

The machine underneath never mounts a disk that a virtual machine wrote. The virtual machines run as an account
that exists only while they do, and can touch only their own folder.

They come last on that machine. Each one waits until it fits into memory with 40 GB to spare, which `LEAVE` in
`scripts/vet/host.sh` changes, and until all of them together need no more processors than there are. If memory runs
out all the same, Linux ends a virtual machine and none of the other programs.

Before the second one scans anything, it scans a sample with planted problems, plus settings that try to hide
them. If a scanner misses one, the check stops. Otherwise a broken scanner would look like good news.

## Running it

You need a Linux machine with KVM, QEMU, systemd, and UEFI files in `/usr/share/OVMF`, which you can reach as
root over SSH. A check takes 36 GB of memory, a desktop 16, and 40 more have to be free. The memory should have error correction:
on one machine without it, a faulty module changed files and nothing said so. Nothing else is installed there.

```sh
python3 scripts/vet/vet.py root@machine setup                  # once: builds the image, a few minutes
python3 scripts/vet/vet.py root@machine --since origin/main    # check what your branch adds
python3 scripts/vet/vet.py --accept JOB id                     # you read what it found in this one, and it may be listed
python3 scripts/vet/vet.py root@machine --due                  # check a thirteenth of the list again
```

Do this after `fetch.py` and before you open the pull request. To remove everything from the machine, delete
`/opt/openclone-vet` and `/var/lib/private/openclone-vet`.

## Reading the result

A finding is a reason to look, not proof. Honest projects have install steps, ship programs and depend on
packages with known holes. Look at every project the summary names, and decide by reading the code:

- **It attacks its users, or hides what it does:** don't list it.
- **It's careless:** list it if it fits, and tell the owner.
- **It ships closed programs that it needs:** it isn't clean. Set the grade in `data/overrides.toml`.

Reports stay in `.vet/`, which isn't committed. Never put a hole or a leaked key in an issue, a pull request or
the catalogue. Tell the project's owner in private first.

## Checking again

A project can turn bad after it was listed: somebody buys it, takes over an account or sends in a change that hides
something. So each listed project is checked again about once a quarter. `--due` takes first the ones that were never
checked, then those with another owner, then those with the next big version, and then the ones checked longest ago. It
leaves out a project without a commit since its last check, because there is nothing new to read. New holes in its
dependencies are missed that way.

The check compares what it finds with the last time, and names only what is new: another way to install itself, something
disguised, a bundled program, a download. Of 39 projects that were checked on two different days, 3 had anything new. Read it,
and then `--accept` the project. Until you do, it stays due. A project without anything new is settled by itself.

- `data/checks.json` is public. It says when each project was checked, and which version. `catalogue.py check` refuses a
  listed project that isn't in it, so don't write a line there by hand.
- `.vet/known.json` in the main checkout has what was found. It isn't committed. Without it, the next check of each project
  counts as its first.

## What it can't show

- No finding doesn't mean safe. Malware that is written to look normal gets through.
- Only the current code is read, not the history, the released downloads or the packages it installs.
- Alchemi's security rules cover JavaScript and TypeScript. For other languages only the other checks apply.
- Alchemi can't read files over 2 MiB, text it can't decode, broken code, or code that takes over 1 GiB of memory to
  read. They are set aside, and the summary counts them. It gets an hour for each project. The summary names a project
  that needs more.
- A project that keeps no list of exact versions can't be checked for known holes.
- It is one look on one day, and the next one can be a quarter later. A project can change in between.
