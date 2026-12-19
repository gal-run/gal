# Replay the redshift-2 FLAMINGO velocity test

Run from `research/imagined-cosmos` in the released commit or pass that directory to these commands. Use Python with NumPy, SciPy, Numba and h5py. Replaying the released sufficient statistics takes much less time than reading the public simulation again. Those statistics are sufficient for the fits and the numerical decision. The raw field reconstruction needs the public data, and its receipt records the exact product, window and chunk digests.

```bash
python verification/python/large_z2_replay.py .
python verification/python/large_z2_independent.py .
```

The replay verifies the archive hash, reconstructs the normal-equation fits at both halo mass cuts, checks the opened blind response against the published commitment and checks the rank and calibration decisions. It uses the design and frozen quadrature in `verification/results/common-joint.json`.

Use the following commands to rerun the public acquisition. Install the additional `hdfstream` streaming dependency used by the FLAMINGO loader. Read `large_z2_ingest.py` for the registered deterministic seeds and selection. The transport reads ranges from the provider's publicly shared gravity-only simulation. The archive reader tests the coordinate units, native-cell location, velocity finiteness and matching between positions and velocities.

```bash
python verification/python/large_z2_ingest.py /path/to/input matter --rounds 4
python verification/python/large_z2_ingest.py /path/to/input halo
python verification/python/large_z2_study.py . /path/to/input /path/to/statistics 4
```

For independent upstream recovery of the injection, put the published `blind.truth` in `answer.json` using sorted JSON keys, ordinary Python JSON separators and a final newline. Put the exact `blind.commitment` object in a sibling `commitment.json`. Use that directory as the fourth positional path after command when invoking the blind program.

```bash
python verification/python/large_z2_blind.py perform . /path/to/input /path/to/statistics /path/to/answer
python verification/python/large_z2_inverse.py . /path/to/input /path/to/statistics /path/to/answer 4
python verification/python/large_z2_blind.py reveal . /path/to/input /path/to/statistics /path/to/answer
python verification/python/large_z2_empirical.py . /path/to/input /path/to/sahyadri/survey /path/to/statistics /path/to/answer 4
```

The Sahyadri control uses snapshot 25 and the dense measured 96-cell mesh and matched virial halo file acquired by the previous velocity study. For both data products, one simulation phase is insufficient to measure or marginalize a survey covariance. The numerical criterion tests a single node of the full signed calibration moment. Shared field-smoothing and halo-window effects can persist across disjoint matter splits.

Run the optional `large_z2_ingest.py /path/to/finer-halos halo --halo-strata 1024` for the equal-row halo test, using the pilot answer from `pilot.blind.truth` in the released report. The companion `large_z2_finer_halo.py` and `large_z2_halo_window.py` specify the comparisons. The instrumented fit tests independent noise; the standalone Fourier solver uses its stated longitudinal and ridge assumptions. The final evidence labels physical archive reads, known-signal controls and a conditional forecast bound.
