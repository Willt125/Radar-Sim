# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html) as described in
[CONTRIBUTING.md](CONTRIBUTING.md#versioning).

## [Unreleased]

### Added

- Radar equation: two-way echo power, one-way intercept power, thermal noise, SNR and maximum
  detection range, with validation tests against independent references.
- Platform motion (constant velocity) and radar-target geometry: slant range and radial velocity,
  validated against the closed-form fly-by.
- Stage 0 window plotting single-pulse SNR versus range, and SNR and radial velocity over time for
  a target flying past the radar.
- Project rules, design document, CI, and issue and PR templates.
