# Replay the causal-past and stellar-clock calculation

The two decision records are [the absolute-scale protocol](CAUSAL-PAST-PROTOCOL.md) and [the stellar-clock protocol](CAUSAL-PAST-CLOCK-PROTOCOL.md). The first was committed and read back from GitHub before the scale or offset computation. The second was committed after the scale witnesses and before the optical clock fit or BOSS score. The project code uses the original Barrow–Shaw leading-order null-boundary action, a universe filled with pressureless matter and radiation, and several controlled choices for the microscopic matter action. [Barrow and Shaw](https://doi.org/10.1103/PhysRevLett.106.101302) · [Detailed field equations](https://doi.org/10.1103/PhysRevD.83.043518).

Run from the `research/imagined-cosmos` directory with Python 3.12, NumPy and SciPy. On the worker the verified versions were NumPy 2.5.5 and SciPy 1.18.1. The figure uses Matplotlib.

```sh
python verification/python/causal_past.py verification/inputs/causal-past.json /tmp/causal-past.json
cmp verification/results/causal-past.json /tmp/causal-past.json
python verification/python/causal_past_clock.py predict verification/inputs/causal-past.json verification/inputs/causal-past-clock.json /tmp/causal-past-clock.json
cmp verification/results/causal-past-clock.json /tmp/causal-past-clock.json
python verification/python/causal_past_clock.py test verification/inputs/causal-past.json verification/inputs/causal-past-clock.json /tmp/causal-past-clock.json verification/inputs/causal-past-boss/BAO_consensus_results_dM_Hz.txt verification/inputs/causal-past-boss/BAO_consensus_covtot_dM_Hz.txt /tmp/causal-past-boss.json
cmp verification/results/causal-past-boss.json /tmp/causal-past-boss.json
python verification/python/causal_past_figure.py verification/results/causal-past.json verification/results/causal-past-clock.json verification/results/causal-past-boss.json /tmp/causal-past.svg
```

The two BOSS members are the unmodified post-reconstruction BAO-only measurements and covariance from the registered SDSS archive. The solver checks the ordering of the distance and Hubble-rate entries. Statistical and systematic errors are included in the archive covariance. The Alcock–Paczynski product gives three geometry measurements independent of the common sound-horizon scale. Correlations between the overlapping redshift bins are propagated. The code checks its analytic Gaussian product covariance with 250,000 deterministic draws. The interpretation of the BOSS score uses the Gaussian approximation to these three products. [SDSS archive link from the collaboration](https://sdss3.org/science/boss_publications.php) · [Alam and collaborators](https://doi.org/10.1093/MNRAS/stx721).

The scale code solves a pair of ODEs in scale factor, uses Gaussian quadrature for the kernels, and re-evaluates the total action at fixed conformal endpoint with an independent evolution in conformal time. It also checks the effect of moving the endpoint, yields exact signed rational offset controls and reports the local geodesic-deviation observable. Seven algebraic statements can be checked from the project Lean/Mathlib environment with `lake env lean CausalPast.lean`. They concern algebraic consequences of the stated relationships. The field-theory matching and measure assumptions remain physical inputs.

The old-star likelihood is compressed from the published stellar result, with an assumed formation redshift and a separately reported redshift sensitivity. The CMB physical matter density input is conditional. A repeat with a full stellar likelihood and matched early CMB density covariance could refine that calibration. The test uses only purposefully selected products, and the historical Planck–BOSS curvature summary is not included as an additional data likelihood. [Stellar ages](https://doi.org/10.1088/1475-7516/2025/10/030) · [Planck](https://doi.org/10.1051/0004-6361/201833910).
