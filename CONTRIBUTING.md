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

## License

Contributions are under the [MIT license](LICENSE).
