# Replay the halo weighting and matter-residual comparison

This redshift-two experiment keeps both FLAMINGO particle aperture banks, their complementary masks, the halo windows and held-out centres. It matches the sparse box's three halo membership classes overall and separately by spatial block. Two draws reproduce the same per-block occupancy. Replaying the choices reconstructs each membership hash and the weight-based effective count. The mass diagnostic uses the two complementary matter reconstructions on 0.10 h/Mpc support and matches held-out spatial blocks across the two mass intervals.

Run from `research/imagined-cosmos` with the NumPy, SciPy and Numba environment used for the window study.

```sh
python verification/python/halo_weighting_replay.py .
mkdir -p /tmp/halo-weight-replay/answer
python - <<'PY'
import json
from pathlib import Path
p=Path("verification/results/halo-weighting-calibration.json")
release=json.loads(p.read_text())
answer=release["answer"]
Path("/tmp/halo-weight-replay/answer/answer.json").write_text(json.dumps(answer,sort_keys=True)+"\n")
Path("/tmp/halo-weight-replay/potential-lean.json").write_text(json.dumps(release["lean_potential_proof"])+"\n")
PY
python verification/python/halo_weighting_proof.py . /tmp/halo-weight-replay/weight-proof.json
python verification/python/halo_weighting_study.py . /tmp/halo-weight-replay /tmp/halo-weight-replay/answer dense uniform large matched_1 matched_2
python verification/python/halo_velocity_residual.py . /tmp/halo-weight-replay/halo-velocity-residual.json /tmp/halo-weight-replay/answer
python verification/python/potential_closure.py . /tmp/halo-weight-replay/potential-closure.json
python verification/python/halo_weighting_release.py . /tmp/halo-weight-replay /tmp/halo-weight-replay/answer
python verification/python/halo_weighting_replay.py .
```

The dense check uses direct trigonometric evaluation, weighted Jacobians and a separate least-squares solver. The published replay reconstructs the signed quadrature, projected covariance, sampling contrasts and mass intervals independently of the fit. The proof tolerances and the science criterion remain separate.

The light and acceleration calculation uses the archived tuned gravity amplitude at a fixed illustrative matter density. It reconstructs the effective force from a finite-difference derivative of the numerical growing mode and checks the potential relation and covariance algebra. It requires calibrated matter acceleration, matched lensing support and an independent matter normalization for the force contrast. The proof describes what that idealized measurement would constrain. The reserved survey holdouts remain intact.

The accompanying Lean check can be rerun with the project’s pinned Mathlib environment by running the command below from the project’s `verification/lean` directory. The published report records the proof hash and the theorem axioms. The numerical release reads that receipt as `potential-lean.json` alongside the physical diagnostics.

```sh
lake env lean PotentialClosure.lean
```
