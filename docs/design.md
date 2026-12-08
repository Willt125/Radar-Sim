# Radar Simulator — Design Document

Snapshot of 2026-12-08. This file is the versioned copy of the design; change it in the same PR as any change to the plan.

## Purpose and goals

The simulator shows how radar detection, tracking and countermeasures actually work, by computing them from physics rather than from game rules. It steps through radar history era by era. Each era adds one technology and the countermeasure it provoked. Every outcome on screen, a detection, a lost track, a jammer winning, has a cause the user can inspect.

**Goals**

- Model radar from the radar equation up through signal processing and tracking, with the same causal chain a real system has.
- Show three perspectives at once: the radar operator's scope, the target's sensors (RWR, ESM, anti-radiation seekers), and a god's-eye Sensor View.
- Let the user pause any moment and drill down to the raw signal and the processing steps that produced the result.
- Support user-built scenarios: radar and target choice, placement, scripted target behavior, generated terrain.
- Cover air, ground and sea platforms with one entity model.
- Stay faithful where public data allows; label modern systems as generic stand-ins.

**Non-goals**

- Gameplay: no scoring, missions, weapons employment or AI opponents.
- A 3D view before the simulation is settled. It stays a late, optional addition.
- Real-world terrain data. Terrain is procedurally generated.
- Modeling specific modern systems from classified or export-controlled parameters.
- Full-wave electromagnetic accuracy in real time. Expensive EM work happens offline.

## The three views

All three views draw from the same simulation state, so they always agree. A view never computes physics of its own.

**Explanations:** each view and each era carries short in-app annotations, enough to get oriented. Deeper material lives in a separate help book that follows the era structure.

### 1. Operator scope

The display the radar's operator would have used in that era. Each is a different rendering of the same detection and signal data.

| Display | Era | Shows |
| --- | --- | --- |
| A-scope | 1930s–40s | Amplitude versus range along one bearing |
| PPI | 1940s onward | Plan view: range and bearing around the radar |
| B-scope | 1950s onward | Range versus azimuth, typical of airborne fire control |
| Range-Doppler map | 1960s onward | Range versus closing speed, with the clutter ridge |
| MFD symbology | 1980s onward | Processed tracks and symbols, as in a modern cockpit |

### 2. Platform sensors (the target's perspective)

What the illuminated platform's own receivers show. This applies to aircraft, ground vehicles and ships alike.

| Receiver | Display | What it teaches |
| --- | --- | --- |
| Early RWR (Vietnam era) | Bearing strobes and audio tones | Coarse direction from comparing antenna amplitudes; the crew identifies threats by ear |
| Digital RWR | Threat symbols on a circle; search, track and launch states | Threat libraries; ring position shows lethality, not range |
| Ship or ground ESM | Emitter list, precise bearings, bearing-over-time plot | Interferometry; locating an emitter from bearings over time |
| Anti-radiation seeker | Seeker cueing, then homing | Homing on sidelobes; what happens when the radar shuts down mid-flight |

### 3. Sensor View

A god's-eye analysis view with two linked panels:

- **Top-down map:** platforms, terrain, coverage areas, the main beam and its sidelobes as they sweep, and ray paths for direct and multipath propagation.
- **Side profile (range versus altitude):** beam elevation, terrain masking, the radar horizon and look-down geometry. These effects are invisible from above.

The target is drawn with its **scattering pattern**: a lobe plot of where it reflects energy at the current frequency and viewing angle. There is no "return beam". Energy scatters in all directions, and the radar catches only the part that comes back toward it. The lobe plot shows directly what stealth shaping does: it steers the reflected spike away from the radar.

**Stats panels** for the selected radar and target:

- Radar: mode, frequency, PRF, beam position, signal-to-noise ratio, detection probability, clutter level, track quality.
- Target: RCS at the current aspect, closing speed and Doppler, jammer-to-signal ratio, burn-through range, what its own receivers currently report.

## Simulation time model

The simulation runs at two levels of detail: a fast dwell-level scenario simulation, and a pulse-level drill-down on demand. Simulating raw signals for every pulse, target and terrain patch across a whole scenario is too expensive to run interactively, and too fast to watch.

### Scenario level (always running)

- The time step is one **dwell**: the few milliseconds a beam spends on one direction, made up of many pulses (one coherent processing interval).
- Each dwell computes, per target: geometry, aspect-dependent RCS, propagation losses, clutter power, jamming power, then signal-to-noise and detection probability from statistical models (Swerling target fluctuation, CFAR losses).
- A random draw against detection probability produces a detection or a miss. Detections feed the tracker.
- Receivers on other platforms get the radar's emissions for that dwell as a batch of pulse descriptor words.

### Drill-down (on demand)

- Pause on any dwell and regenerate it at full fidelity: complex I/Q samples for every pulse, with targets, clutter, noise and jamming summed coherently.
- Step through the processing chain with a plot at each stage: raw returns, pulse compression, MTI or Doppler filtering, the range-Doppler map, CFAR thresholding, final detection.
- On the receiving side, show the intercepted pulse train, deinterleaving and threat-library matching.

Both levels must agree. A calibration suite runs the drill-down many times (Monte Carlo) and checks its detection rate against the scenario level's statistical prediction.

### Time controls

- Pause, resume, variable speed from slow motion to faster than real time.
- Step one dwell at a time.
- Record every run. Scrub back and forth through the recording, and drill down on any recorded dwell. Runs are deterministic from a saved random seed, so a recording only needs the scenario and the seed.

## Physics layers

Eight layers, each built and tested on its own, stacked into one causal chain from transmitter to display.

### Radar equation

The foundation. Received echo power falls with the fourth power of range:

```latex
P_r = \frac{P_t G^2 \lambda^2 \sigma}{(4\pi)^3 R^4 L}
```

A receiver intercepting the same radar sees one-way propagation, falling only with the square of range. That asymmetry explains burn-through range, why warning receivers usually detect a radar before it detects them, and why halving RCS cuts detection range by only about 16%.

### Radar cross section

RCS depends on aspect angle, frequency and polarization. It is precomputed offline and stored as lookup tables, interpolated at run time.

- **Method:** Shooting and Bouncing Rays (SBR). Rays are traced through multiple bounces on the target mesh, tracking phase and polarization, with a physical-optics integral at the last hit. Contributions add coherently, as complex fields, not as intensities.
- **Edge diffraction:** Physical Theory of Diffraction corrections added on top of SBR.
- **Limit:** SBR assumes the wavelength is much smaller than the target's features. At VHF, where wavelength approaches the size of fins and tails, the result is labeled approximate. A later stage can add a full-wave solver (Method of Moments) for small or 2D cases to show resonance behavior.
- **Materials:** radar-absorbent material as frequency-dependent surface reflection coefficients.
- **Fluctuation:** Swerling models for scan-to-scan variation.

### Propagation

- Earth curvature and the radar horizon, using the 4/3 effective Earth radius model.
- Line-of-sight masking against terrain.
- Multipath: a ground- or sea-reflected path summed coherently with the direct path. This creates lobing and the low-altitude nulls that sea-skimming missiles exploit.
- Atmospheric attenuation by frequency band. Ducting is a later stretch goal.

### Clutter

- Surface clutter as a reflectivity per unit area, by terrain class (sea, forest, farmland, urban, mountain) and grazing angle, using published empirical models.
- Sea clutter set by sea state.
- Clutter has Doppler: from the radar platform's own motion, and from wind on sea and vegetation. This is what produces the clutter ridge on a range-Doppler map, and the notch.
- Volume clutter (rain, chaff clouds) as reflectivity per unit volume.

### Signal processing

Waveforms and processing per era: simple pulses, pulse compression (linear FM, phase codes), MTI cancellers, pulse-Doppler FFT banks, PRF choice and the resulting range and velocity ambiguities, CFAR detection. At scenario level this is represented by its statistics; in drill-down it is run on actual samples.

### Tracking

- Angle measurement: lobe switching, conical scan, monopulse.
- Range and velocity gates.
- Filters: alpha-beta and Kalman.
- Modes: track-while-scan versus single-target track.

### Countermeasures

- Noise jamming: barrage and spot, with burn-through.
- Deception: range-gate and velocity-gate pull-off, inverse-gain jamming against conical scan, later DRFM-based false targets.
- Chaff as a cloud of dipole scatterers with its own blooming, drift and Doppler.
- Towed decoys.
- Platform maneuvers: beaming into the Doppler notch, terrain masking, low-altitude flight in multipath nulls.

### Receivers

- Each radar's full antenna pattern, sidelobes included, since receivers and anti-radiation seekers pick up sidelobes.
- Pulse descriptor words: time of arrival, frequency, pulse width, amplitude, angle of arrival.
- Receiver models per type: sensitivity, bandwidth, direction-finding method and its accuracy.
- Deinterleaving: separating a mixed pulse stream into individual emitters by PRF and frequency.
- Threat-library matching, with realistic ambiguity when two emitters look alike.
- Low-probability-of-intercept (LPI) waveforms, defeating older receivers that the same radar would trip with a simple pulse.

## Entity and scenario model

Every object in a scenario is a **platform** that carries components. A fighter with a radar and an RWR, a ship with a search radar and ESM, and a ground SAM site are the same kind of object with different parts.

### Platform components

| Component | Holds |
| --- | --- |
| Kinematics | Position, velocity, attitude; driven by a behavior script |
| Signature | RCS tables per frequency band; optional RAM material assignments |
| Emitter | Antenna pattern, frequency, waveforms, PRF sets, scan pattern, modes and mode logic |
| Processor | Signal processing chain and tracker for an emitter |
| Receiver | RWR, ESM or anti-radiation seeker model; threat library |
| Countermeasures | Jammers (noise, deception), chaff dispenser, towed decoy |

### Behaviors

Behaviors are scripted, not AI, so every run of a scenario is repeatable.

- Waypoint paths with speed and altitude.
- Named maneuvers: beam (turn perpendicular to the radar), crank, terrain-follow, pop-up, sea-skim.
- Triggers: "when RWR shows track, beam and dispense chaff"; "at t = 120 s, switch radar to single-target track".
- Emitter mode schedules: search, acquisition, track, emission off.

### Terrain

- Procedurally generated heightmap from layered noise, with a seed and size.
- A clutter class per cell (sea, forest, farmland, urban, mountain), generated from elevation and slope, editable by painting.
- Global settings: sea state, wind, rain areas.

### Scenario files

- Plain JSON: terrain seed and settings, platforms with components and behaviors, random seed, duration. The schema is versioned and documented from stage 2, so scenarios can be shared and still load after updates.
- A library of reusable platform and emitter definitions per era, referenced by name.
- A recording is the scenario file plus its seed; replay recomputes it exactly.

### Scenario editor

- Place and move platforms on the top-down map; set altitude in the side profile.
- Draw waypoint paths; attach maneuvers and triggers.
- Pick components from the era library.
- Regenerate or paint terrain.

## Content roadmap by era

Content is organized as six eras. Each adds one radar technology, the countermeasure it provoked, and the displays of the time. Eras 1–4 can be modeled closely from public sources; eras 5–6 use generic, physically plausible stand-ins for classified specifics.

| Era | Radar technology | Countermeasure | Displays and receivers | Example scenario |
| --- | --- | --- | --- | --- |
| 1. Early warning (late 1930s–40s) | VHF floodlight search, e.g. Chain Home | Noise jamming | A-scope | A bomber stream approaching a coastal station, with and without jamming |
| 2. Microwave fire control (1940s) | Microwave tracking, lobe switching and conical scan, e.g. SCR-584 | Chaff (Window) | PPI, tracking scope | A gun-laying radar locking a bomber; chaff breaking the lock |
| 3. Monopulse and MTI (1950s–60s) | Monopulse angle tracking, MTI cancellers, early SAM radars | Range-gate pull-off; first RWRs | Early strobe RWR | A SAM radar searching and tracking a strike aircraft; RWR strobe and tone |
| 4. Pulse-Doppler (1970s) | Airborne pulse-Doppler, look-down/shoot-down | Beaming into the Doppler notch; digital RWR | B-scope, range-Doppler map, digital RWR | Fighter versus fighter over terrain; the target notches and the track drops |
| 5. Stealth (1980s) | Phased arrays; RCS reduction by shaping and RAM | Anti-radiation missiles against emitters | MFD symbology, ESM, ARM seeker | A faceted aircraft against search radars at several bands |
| 6. Modern (1990s–present) | AESA, LPI waveforms, DRFM, low-band counter-stealth, passive and multistatic radar | DRFM false targets; emission control | Modern MFD and ESM | The same LPI radar against an old and a new RWR; a VHF radar seeing a stealthy target |

The vertical slice (see Build stages) starts in era 4, because it exercises the most layers in one scenario. The other eras are filled in afterward, in order.

## Architecture and tooling

The simulator is one Python desktop application with a strict split: the simulation core computes, and the views only display. The core has no UI code, so every physics layer can be tested directly against textbook results.

```mermaid
flowchart TB
    rcs["Offline RCS pipeline<br/>SBR + PTD on target meshes"] -- RCS tables --> core
    eng["Scenario engine<br/>loads JSON scenarios; steps dwells; records, replays"] -- dwell steps --> core
    val["Validation suite<br/>textbook checks per layer"] -- tests --> core
    subgraph core["Simulation core (Python and numpy, no UI code)"]
        prop["Propagation and clutter"]
        emit["Emitters and processing"]
        trk["Tracking"]
        ecm["Countermeasures"]
        rx["Receivers"]
        sig["Signatures"]
    end
    core -- state per dwell --> views
    subgraph views["Views (Qt and PyQtGraph, read-only on sim state)"]
        scopes["Operator scopes"]
        plat["Platform sensors"]
        sv["Sensor View"]
        drill["Drill-down"]
        ed["Scenario editor"]
        tc["Time controls"]
    end
```

The scenario editor writes the same JSON files the scenario engine loads. RCS tables are computed once per target and frequency band, offline, and never in the real-time loop.

### Tooling

| Area | Choice | Why |
| --- | --- | --- |
| Language | Python | One language for everything; fast iteration; familiar from GnuRadio work |
| Numerics | numpy, scipy | FFTs, filtering, linear algebra, statistics |
| Interface | Qt with PyQtGraph | Built for fast-updating scientific plots: scopes, range-Doppler maps, RWR displays |
| Ray intersection for RCS | A mesh library with a fast ray-casting backend (e.g. trimesh with Embree) | Offline SBR without writing a ray-tracing kernel from scratch; a prior custom tracer can serve as a cross-check |
| Speed-ups | numba or CuPy, applied only to measured hot spots | Terrain clutter and drill-down I/Q generation are the likely candidates |
| Testing | pytest, with reference plots saved per check | Runs the validation suite on every change |
| Data | JSON for scenarios and libraries; compressed arrays for RCS tables | Human-readable scenarios; compact tables |

A 3D view, if wanted later, can be added as another view on the same core without changing the physics.

## Validation strategy

Every physics layer is checked against a known answer before anything is built on top of it. A plausible-looking display is not evidence that the physics is right.

| Layer | Checked against |
| --- | --- |
| Radar equation | Worked examples from Skolnik and Mahafza |
| RCS (SBR + PO) | Closed-form RCS of a flat plate, sphere, dihedral and trihedral corner reflector, across angle and frequency |
| Edge diffraction | Published RCS patterns of plates and wedges with PTD |
| Propagation | Analytic two-ray multipath lobing over flat ground; radar horizon formula |
| Detection statistics | Textbook detection-probability curves for each Swerling case, reproduced by Monte Carlo |
| Signal processing | Known outputs: matched-filter peak gain, Doppler bin of a known target, CFAR false-alarm rate on pure noise |
| Tracking | Filter error against a known trajectory with known measurement noise |
| Receivers | Deinterleaving accuracy on synthetic pulse trains with known emitters |
| Two-level agreement | Drill-down detection rate versus scenario-level prediction over many trials |

The checks live in an automated test suite that runs on every change. A plot of each check against its reference is saved, so failures are easy to read.

## Build stages and estimates

The full plan is about 13–20 months of part-time solo work, in six stages. Each stage ends with something usable. Estimates assume coding agents write much of the code; the bottleneck is verifying physics and integrating pieces, which does not speed up the same way.

| Stage | Scope | Done when | Estimate |
| --- | --- | --- | --- |
| 0. Foundations | Project layout, test harness, radar equation, platform kinematics, a single scope plot | Radar equation tests pass; a target moves and its SNR plots over time | 2–4 weeks |
| 1. Vertical slice | One pulse-Doppler radar, one fighter with a digital RWR, flat terrain, statistical clutter, table-based RCS. Range-Doppler map, B-scope, top-down and side-profile views, RWR display, drill-down, time controls | The notch scenario plays end to end in every view, and the two simulation levels agree | 3–4 months |
| 2. Scenarios and terrain | Generated terrain with clutter classes, line-of-sight masking, multipath, scenario editor, behaviors and triggers, save and replay | A user builds a terrain-masking scenario from scratch without editing code | 2–3 months |
| 3. Early eras | Eras 1–3: A-scope, PPI, lobe switching, conical scan, monopulse, MTI, chaff, range-gate pull-off, early strobe RWR | Each era has one working example scenario | 2–3 months |
| 4. RCS pipeline | Offline SBR with PTD on target meshes, RAM materials, scattering lobe display in the Sensor View | Canonical-shape RCS matches closed-form results; a faceted model shows its spikes | 2–4 months |
| 5. Late eras | Eras 5–6: phased arrays, ESM, ARM seeker, LPI, DRFM, low-band radar | Each era has one working example scenario | 2–3 months |

**Stretch goals** after stage 5: a 2D Method of Moments solver to show resonance-region RCS, atmospheric ducting, bistatic and passive radar, the hypersonic glide vehicle scenario below, an optional 3D view.

### The vertical slice scenario

A pulse-Doppler radar searches; the target's RWR shows a search symbol. The radar locks; the RWR goes to track. The target turns to beam the radar and enters the Doppler notch. The track drops on the radar's display, and the RWR shows the lock lost. Every step can be paused and drilled into.

### Stretch scenario: hypersonic glide vehicle

A red-team hypersonic glide vehicle (HGV) attack shows why defenses built around ballistic missiles struggle against a maneuvering glider, and where the response moved. Most of the gap is in the glide phase, which this simulator covers. Boost-phase detection and the main fix, space-based infrared tracking, are infrared, not radar, and enter the scenario only as cues.

**What the scenario can show**

- **Radar horizon.** A glider flies in the upper atmosphere, tens of kilometers up, instead of climbing to a high apogee. By the 4/3-Earth horizon formula, a ground radar sees a target at 40 km altitude only within about 820 km. A ballistic warhead near a 1,000 km apogee is visible from about 4,000 km.
- **Time.** At roughly 2 km/s, 820 km is crossed in about 7 minutes, so detection-to-intercept time is short.
- **Maneuver.** Tracking filters that assume ballistic motion lose the track. The scenario compares a single-model Kalman filter with an interacting multiple model (IMM) filter. The predicted impact point keeps moving, which breaks fire-control handoff.
- **Coverage gaps.** Several radars along the path, each seeing a short segment, with track continuity across handoffs.
- **Plasma sheath and wake.** Ionized flow changes the vehicle's radar signature. Public data is thin, so this is an adjustable, clearly labeled parameter.

**How the response is modeled**

- The real-world response is infrared tracking from orbit. The Missile Defense Agency's [Hypersonic and Ballistic Tracking Space Sensor (HBTSS)](https://www.l3harris.com/newsroom/press-release/2026/04/l3harris-congratulates-mda-for-top-defense-honor-HBTSS) prototype, built by L3Harris, has been on orbit since February 2024 and has [tracked hypersonic test flights](https://www.yahoo.com/news/l3harris-pitches-full-rate-production-134922865.html); the program is [moving to the Space Force](https://aerospaceamerica.aiaa.org/missile-defense-agency-prioritizing-next-generation-programs-for-golden-dome-director-says/). The Space Development Agency's [Tranche 1 Tracking Layer](https://www.airandspaceforces.com/space-development-agency-tranche-1-launch) plans 28 missile warning and tracking satellites in low Earth orbit, built by Northrop Grumman and L3Harris. Its launches were planned to start in early 2026; whether they have flown is not confirmed here.
- The scenario models this layer at one of three levels of detail:

| Level | Models | Teaches | Estimate |
| --- | --- | --- | --- |
| A. Cue only | A track report with fixed position error and latency, handed to ground radars | Cueing shortens radar acquisition | Included in the base estimate |
| B. Geometry and triangulation (recommended) | Satellites on circular orbits; field of regard and Earth-limb visibility; bearing-only measurements; triangulation from two or more satellites; track error that grows with latency and target maneuver | Why a proliferated low-orbit constellation is needed; how cue quality sets the volume a radar must search, and so its time to acquire | 3–5 weeks |
| C. Infrared detection physics | An infrared range equation: target radiant intensity (bright booster plume versus a dimmer, aero-heated glider), Earth and cloud background, sensor sensitivity, atmospheric transmission; detection against background clutter | The "dim target" problem that made HBTSS necessary, in direct parallel to the radar equation | 1–2 months |

- Satellites fit the existing entity model: a platform with orbital kinematics and an infrared sensor component. Detection statistics, thresholding and Kalman tracking are shared with the radar code.
- Out of scope at every level: orbital perturbations, optics and focal-plane design, onboard processing, communication link budgets, plume flow modeling.

**What it requires beyond stage 5**

- Continental-scale geometry on a curved Earth, beyond the local generated terrain.
- A glide trajectory model with lift and drag, and scripted maneuvers.
- IMM tracking and multi-radar handoff.
- Estimate: 2–3 months.

## Risks and open questions

### Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| Scope creep | The project never reaches a usable state | Vertical slice first; each stage ends with something usable; stretch goals stay stretch goals |
| Physics looks right but is wrong | The tool teaches misconceptions | Validation suite against closed-form and textbook results before building on any layer |
| Limited general programming experience | Slow progress on app structure, UI and packaging | One language (Python); established libraries; small, testable modules |
| Performance of terrain clutter and drill-down | Interactive speed suffers on large scenarios | Profile first; numba or CuPy on the hot spots only; cap drill-down to one dwell |
| Two simulation levels disagree | Scenario results contradict the drill-down | Calibration tests that compare them statistically |
| Model content | Each era needs believable radar parameters and usable target meshes | Public historical sources for eras 1–4; generic stand-ins later; simple low-poly meshes, faceted ones built by hand |
| Data sensitivity | Modern system specifics are classified or export-controlled | Use only published, generic parameters; label modern systems as representative |

### Decisions

- **Desktop only.** A 3D view stays on the table as a late, optional addition, once the simulation is settled.
- **Explanations:** in-app annotations for orientation; depth goes in a separate help book.
- **Shareable scenarios:** the scenario format is versioned and documented from stage 2.
- **Satellite layer:** level B (geometry and triangulation) for the HGV scenario. Level C (infrared detection physics) is added when infrared sensing becomes necessary to tell the offense and defense story, which may come before the HGV scenario: for example, space-based launch warning, or airborne infrared search and track as a counter-stealth sensor in era 6.

### Open questions

- None at present.

## Reading list

Standard references, grouped by the stage where each is first needed. Listed from memory: check current editions before buying.

| Stage | Reference | Use |
| --- | --- | --- |
| 0–1 | Merrill Skolnik, *Introduction to Radar Systems* | Radar equation, detection, MTI, pulse-Doppler, tracking basics |
| 0–1 | Mark Richards, *Fundamentals of Radar Signal Processing* | Pulse compression, Doppler processing, CFAR, detection statistics |
| 0–1 | Bassem Mahafza, *Radar Systems Analysis and Design Using MATLAB* | Worked numerical examples to validate against; code translates to numpy |
| 1 | Yaakov Bar-Shalom et al., *Estimation with Applications to Tracking and Navigation* | Kalman filtering and tracking |
| 1, 5 | Richard Wiley, *ELINT: The Interception and Analysis of Radar Signals* | Pulse descriptor words, deinterleaving, receiver design |
| 1, 5 | David Adamy, *EW 101* | Accessible introduction to jamming, burn-through and warning receivers |
| 2 | Maurice Long, *Radar Reflectivity of Land and Sea* | Clutter reflectivity models by terrain type and grazing angle |
| 3 | Louis Brown, *A Radar History of World War II* | Historical systems and countermeasures for eras 1–3 |
| 3, 5 | D. Curtis Schleher, *Electronic Warfare in the Information Age* | Deception jamming, chaff, decoys |
| 4 | Eugene Knott, John Shaeffer and Michael Tuley, *Radar Cross Section* | RCS theory, canonical shapes, RAM, measurement |
| 4 | Ling, Chou and Lee, "Shooting and Bouncing Rays" (IEEE Transactions on Antennas and Propagation, 1989) | The original SBR method paper |
| 4 | Pyotr Ufimtsev, *Fundamentals of the Physical Theory of Diffraction* | Edge diffraction corrections |
| 5 | Phillip Pace, *Detecting and Classifying Low Probability of Intercept Radar* | LPI waveforms and how receivers try to catch them |
