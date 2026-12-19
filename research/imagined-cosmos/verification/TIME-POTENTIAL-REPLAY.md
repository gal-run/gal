# Reproduce the matched time-potential experiment

Run from `research/imagined-cosmos` with the project's existing NumPy, SciPy and CAMB environment. Choose an output directory outside the immutable checkout.

```bash
study_dir=$(mktemp -d)
python verification/python/time_potential.py . "$study_dir/time-potential-comparison.json"
python verification/python/time_potential.py . "$study_dir/time-potential-dense.json" --high-resolution
cp verification/results/time-potential-source-audit.json "$study_dir/"
python verification/python/time_potential_replay.py "$study_dir" verification/discovery-criteria.json
python verification/python/time_potential_scale.py "$study_dir/time-potential-scale-audit.json"
```

The study reads the archived public BOSS weighted counts, the preceding angular support results and the fixed designer amplitude. It uses no external likelihood or held-out survey file. The journal evidence and the prospective precision benchmark are listed in the source audit. Both grids integrate a 2D redshift–wavenumber response. The replay independently checks the Gaussian covariance bounds, the exact discrete product rule with boundary terms, the two-sided clock identity, the rank of the velocity observations, and the stability of the model contrast under redshift and scale refinement.

Use the existing comparator Lean environment and its `lean-toolchain` and Mathlib packages to check `verification/lean/ClockPotential.lean`. The four theorems certify the radial Doppler product, the invariance of the odd signal along a velocity–potential perturbation, the exact linear matched-window correction, and the covariance range. The continuous estimator derivation and the conditions on tracer velocity, geometry, and calibration are in the collected whitepaper.

The separate scale audit reuses the Octic distance and growth functions at fixed dimensionless inputs. The measured acceleration is absent from the calculation. It tests the existing background's freedom under changing the acoustic ruler and Hubble scale together.
