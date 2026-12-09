# Radar-Sim

A physics-based radar, electronic warfare and stealth simulator: a Python simulation core under a
Qt and PyQtGraph desktop UI. See the README and [docs/design.md](docs/design.md).

## Working here

- Do what was asked, the simplest way. Side work nobody asked for (experiments, tooling,
  refactors) is a proposal with its cost. If the work grows well past the estimate, stop and say
  so.
- Weigh every feature against README → Vision & scope and the stage plan in `docs/design.md`;
  anything outside them is a proposal with its cost, not work to do.
- Before repeating or reversing earlier work, read its history (`git log -- <path>`, `git log -S`).
- Commit small; each commit passes the checks on its own, since PRs merge with a merge commit and
  every commit lands on `main` (CONTRIBUTING.md → How PRs are merged). The subject names what
  changed, in searchable words; the body gives the why, what
  you ruled out, what you ran (with numbers) and what you didn't test.
- Keep each fixed bug's reproduction as a test.
- PRs follow `CONTRIBUTING.md`: the body is written top-down, with evidence, and ends with the
  model and harness that wrote it.
- Code outranks this file: fix the file when they disagree. When something breaks unnoticed, add a
  rule here, with a check.

## Map

- `src/radarsim/core/`: the simulation core. `constants.py` (physical constants), `units.py`
  (dB and wavelength conversions), `radar_equation.py` (two-way and one-way power, noise, SNR,
  detection range), `kinematics.py` (platform motion in a flat local frame, slant range, radial
  velocity).
- `src/radarsim/ui/`: views. `app.py` is the stage 0 window (SNR versus range; a fly-by over time).
- `tests/`: validation tests per physics layer; `test_architecture.py` enforces the rules below.
- `docs/design.md`: the design: views, time model, physics layers, eras, build stages.
- `CHANGELOG.md`: user-visible changes per release. `.github/`: CI, PR and issue templates.

## Rules

- **The core never imports UI code** (Qt, PyQtGraph, matplotlib, `radarsim.ui`). Views read
  simulation state and never compute physics. Check: `pytest tests/test_architecture.py`.
- **SI units and linear values inside the core.** Watts, metres, hertz, square metres, power
  ratios. Convert to dB only at the edges (display, user input) with `radarsim.core.units`.
  Parameter names say their unit when it isn't SI-obvious (`range_m`, `frequency_hz`).
- **Every physics function has a validation test against an independent reference**: a
  hand-worked number, a closed-form result, a standard published figure. A test that recomputes the
  expected value with the code under test proves nothing. Name the reference in the test.
- **Validation tests that show a curve save a plot** to the `plot_dir` fixture (`out/test-plots/`,
  gitignored), so a failure can be read at a glance.
- **All randomness goes through a seeded `numpy.random.Generator` passed in.** No global
  `np.random.*` and no `random` module in the core, so every run replays exactly from its seed.
  Check: `pytest tests/test_architecture.py`.
- **Public sources only** (CONTRIBUTING.md): every parameter of a named real system cites a public
  source next to it; modern systems are generic stand-ins; nothing classified, export-controlled
  or proprietary.
- **Every user-visible change adds a line under `## [Unreleased]` in `CHANGELOG.md`**, in the same
  PR. A change to simulated results goes under **Changed**, with what moves and by how much.
- **The version lives only in `src/radarsim/__init__.py`**, in PEP 440 form; versioning rules are in
  CONTRIBUTING.md → Versioning. Don't bump it outside a release.
- **`docs/design.md` is the plan.** A change to scope, stages or architecture updates it in the
  same PR.

## Checks

| When you touch | Run |
|---|---|
| anything | `ruff check .` and `pytest` |
| `src/radarsim/core/` | the validation tests for that layer; look at its plots in `out/test-plots/` |
| `src/radarsim/ui/` | `pytest tests/test_ui_smoke.py`, then look at `out/test-plots/ui_*.png` or run `radarsim` |
