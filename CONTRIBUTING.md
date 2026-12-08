# Contributing

PRs are welcome, and many of them here are written with coding agents. This page is for you and
your agent; [AGENTS.md](AGENTS.md) holds the rules for the code itself.

## Start from the vision

[README → Vision & scope](README.md#vision--scope) decides what gets merged, and
[docs/design.md](docs/design.md) holds the plan. Work outside them is declined however well it's
built: gameplay, a weapons-employment model, a real-terrain importer, a 3D view ahead of its
stage. If you're unsure whether an idea fits, open an issue or a draft PR and ask before you
build much.

Solve one problem per PR. Split unrelated fixes, and leave drive-by refactors for their own PR.

## Public sources only

This is the rule we can't bend, because the repository is public.

- **Nothing classified, export-controlled or proprietary.** No ITAR or EAR technical data, no
  leaked or "found" documents, no material under a non-disclosure agreement, even if it is
  already circulating online.
- **Cite every real-system parameter.** A number that describes a named, real system (a
  frequency, a PRF, a power, an RCS) carries a citation to a public source next to it, in the
  code comment or the data file. No citation, no merge.
- **Modern systems are representative.** Past roughly 1980, model generic, physically plausible
  systems and label them as such, rather than reconstructing a specific fielded system.
- **3D models and other assets** need a license that allows redistribution under MIT. Record the
  source and license next to the file.

## Use a strong model, and review the work

- Use the most capable model you have, with reasoning effort to match the work's complexity and
  risk.
- Before you open the PR, have a fresh agent review the diff and fix what it finds (or say in the
  PR why you didn't). A reviewer from a different model family tends to catch more; we recommend
  one but don't require it.
- Follow [AGENTS.md](AGENTS.md): the core's rules, the validation tests, and the checks to run.

## Show the change works

Put the evidence in the PR, not in git.

- **Physics**: a validation test against an independent reference (a closed-form result, a
  textbook figure or worked example, a published measurement), never against the code's own
  output. Paste the numbers, attach the plot the test saved under `out/test-plots/`, and name the
  reference (book, edition, page or equation).
- **Views**: before/after screenshots; a short recording when motion or timing matters.
- **Scenarios**: the scenario file, and what it should show.
- **Bug fix**: the reproduction, kept as a test that fails before the fix and passes after.
- Say what you couldn't check.

## Write the PR top-down

Someone who reads only the first screen should know what changed, why, how you know it works, and
what could break. Details go below. Use the sections in the
[PR template](.github/pull_request_template.md), and keep prose short.

- **Title**: the area and what changed, in searchable words, for example
  `Propagation: two-ray multipath over flat sea`.
- **Summary**: two to four sentences. Add a small visual if it makes the point faster: a plot, a
  screenshot, a diff of a file tree.
- **Evidence**: as above.
- **Risk**: is this easy to undo (a two-way door) or hard to undo (one-way: the scenario file
  format, a recorded-run format, a public API)? What else could it break: other physics layers,
  the two simulation levels' agreement, saved scenarios?
- **Details**: design choices, what you ruled out, the checks you ran with their numbers.
- **Attribution**, last line: the model and harness that wrote the code, and the reviewer's model
  if you used one, for example `Written by Claude Opus 5.5 in Claude Code; reviewed by GPT-5 in
  Codex.` Write `No agent` if you wrote it yourself.

## How PRs are merged

PRs merge with a **merge commit**. Squash and rebase merging are turned off. Your commits land on
`main` exactly as you wrote them, and the merge commit marks where the PR begins and ends. So the
commits are part of what gets reviewed.

**Tidy your commits before the PR is merged:**

- **Each commit is one logical change, and stands on its own.** It passes `ruff check .` and
  `pytest`, so `git bisect` works across every commit on `main`.
- **No fix-up commits.** Fold "fix typo", "wip", "address review" and the like into the commit
  they correct. During review, fix-up commits are welcome because they're easier to review; tidy
  them away once review is done and before merge.
- **Messages follow [AGENTS.md](AGENTS.md):** the subject names what changed, in searchable
  words; the body gives the why, what you ruled out, what you ran (with numbers) and what you
  didn't test.
- **Rebase onto `main` to catch up; don't merge `main` into your branch.** A PR contains no merge
  commits of its own.

One way to do it, which also works for agents with no interactive editor: make each correction
with `git commit --fixup=<commit>`, then fold them all in.

```bash
GIT_SEQUENCE_EDITOR=: git rebase -i --autosquash origin/main
```

```bash
git push --force-with-lease
```

Force-push only your own PR branch, never `main`. A maintainer may ask you to tidy before
merging.

## Versioning

Releases follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html): `MAJOR.MINOR.PATCH`,
tagged `vMAJOR.MINOR.PATCH`.

- **Public API.** SemVer needs one declared. Ours is: the scenario and platform-library file
  formats, the recorded-run format, and the `radarsim` command. The Python package's internals are
  not public API until the changelog declares a part of it so.
- **Before 1.0.0** anything may change (SemVer rule 4), but we still bump MINOR for a breaking
  change to the public API and PATCH for fixes, so the number stays meaningful. 1.0.0 comes when
  the scenario format is stable enough to promise.
- **Changed results.** A fix that changes what an existing scenario simulates (a corrected
  formula, a new loss term) is listed under **Changed** in the changelog, saying what moves and by
  how much, even when it ships as a PATCH.
- **Version string.** `src/radarsim/__init__.py` holds the only copy. Python packaging requires
  [PEP 440](https://peps.python.org/pep-0440/) syntax, so pre-releases are written PEP 440's way:
  `0.1.0.dev0`, `1.0.0a1`, `1.0.0rc1` (SemVer `0.1.0-dev.0`, `1.0.0-alpha.1`, `1.0.0-rc.1`). A
  release itself is plain `MAJOR.MINOR.PATCH`, valid in both.
- **Changelog.** Every user-visible change adds a line under `## [Unreleased]` in
  [CHANGELOG.md](CHANGELOG.md), in the same PR. A release renames that heading to the version and
  date.

## License

Contributions are under the [MIT license](LICENSE).
