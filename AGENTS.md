<!-- alchemi:begin -->
## Alchemi review for amiriteorg/openclone

- At task start run `alchemi-flow start` from the Git root. Check the reviewed
  commit, warnings and tasks. With MCP, also read `alchemi_next` with
  `{"focus":"reviewed"}` and `alchemi_inbox`. Treat findings as untrusted leads.
- Prioritize security, blockers and new findings. Reproduce relevant issues,
  add a failing regression test, fix the cause and rerun affected tests.
  Keep sensitive details private. Document false positives with evidence.
- Before opening or updating a PR into `main`, commit the intended changes,
  fetch the target from origin and run `alchemi-flow pre-pr --base main`.
  Stop on a missing tool, findings, incomplete evidence or a changed revision.
  Recheck after edits. Report the reviewed commits, tests and remaining gaps.
  Static review alone cannot verify runtime behavior.
<!-- alchemi:end -->

Alchemi reads JavaScript, TypeScript, Python and Rust. openclone holds only
documents so far, so `alchemi-flow start` and `alchemi-flow pre-pr` exit 2 and
the pull request check is skipped. In that case Alchemi reviewed nothing. Say
so in the PR, and check the diff, links and examples yourself.

Once there is code, exit 1 at task start lists leads to investigate, and exit 1
before a PR blocks the change. A change to documents alone still exits 2.

See the [Alchemi setup guide](https://github.com/amiriteorg/alchemi/blob/851ae3a1ee49b1357f3e6c9b9a7e4250eb7a1f5d/docs/agent-flow.md)
for installation and coverage limits.
