# Radar-Sim

A desktop simulator that shows how radar detection, tracking, electronic warfare and stealth
actually work, computed from physics instead of game rules. It steps through radar history era
by era, from 1930s early warning to modern AESA, LPI and counter-stealth, and lets you pause any
moment to see why a target was or wasn't detected.

**Status:** stage 0 (foundations). The radar equation and its validation tests exist; nothing
else does yet. See the [design document](docs/design.md) for the full plan.

## Vision & scope

This list decides what gets merged (see [CONTRIBUTING.md](CONTRIBUTING.md)).

1. **Physics first.** Every outcome on screen, a detection, a lost track, a jammer winning, has a
   physical cause the user can inspect. No scripted "notch = invisible" rules.
2. **Three perspectives at once:** the radar operator's scope; the target's own sensors (RWR,
   ESM, anti-radiation seekers); and a god's-eye Sensor View with a side profile.
3. **Two levels of detail:** a fast, dwell-level scenario simulation, and a pulse-level
   drill-down into the raw signal and each processing step.
4. **Eras as the structure.** Each era adds one radar technology, the countermeasure it
   provoked, and the displays of its time.
5. **User-built, shareable scenarios** on procedurally generated terrain, with scripted (not AI)
   behaviors, deterministic replay, and a versioned file format.
6. **Air, ground, sea and space platforms** share one entity model.
7. **Public sources only.** Historical systems are modeled from published data; modern systems
   are generic, labeled stand-ins. Nothing classified, export-controlled or proprietary.
8. **Not now:** gameplay (scoring, missions, weapons employment, AI opponents), real-world
   terrain data, a 3D view (a possible late addition once the simulation is settled), web or
   mobile versions.

## Quick start

Requires Python 3.11 or newer.

```bash
python -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install -e ".[ui,dev]"
```

```bash
pytest
```

```bash
radarsim
```

`pytest` saves each validation check's reference plot to `out/test-plots/`. `radarsim` opens
the stage 0 window: single-pulse SNR versus range for an example radar.

On Linux without a desktop (or in CI), set `QT_QPA_PLATFORM=offscreen`; Qt also needs system
libraries such as `libegl1` and `libxkbcommon0`.

## Layout

- `src/radarsim/core/`: the simulation core. Physics only, SI units, no UI imports.
- `src/radarsim/ui/`: views (Qt and PyQtGraph). They display simulation state and never
  compute physics.
- `tests/`: validation tests against independent references, plus architecture rules.
- `docs/design.md`: the design document: views, time model, physics layers, eras, stages.
- `CHANGELOG.md`: changes per release ([Semantic Versioning](https://semver.org/)).

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md).

## License

[MIT](LICENSE).
