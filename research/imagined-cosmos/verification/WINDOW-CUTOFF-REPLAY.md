# Replay the cutoff and crop-boundary comparison

The report contains the two phase receipts, the independent dense check, the opened commitment, 42 fit profiles and 30 paired factor contrasts. It shares the original FLAMINGO apertures and halo files with the joint velocity calibration. Every arm uses the same ridge. Both FLAMINGO parent boxes are gravity-only at redshift two snapshots with disjoint Panphasia regions. See the peer-reviewed [simulation specification](https://doi.org/10.1093/mnras/stad2419) and [archive release](https://www.sciencedirect.com/science/article/abs/pii/S2213133726001010).

Run from `research/imagined-cosmos` using the numerical environment already used for the preceding joint calibration (Python with NumPy, SciPy and Numba).

```bash
python verification/python/window_cutoff_replay.py .
mkdir -p /tmp/window-fit/answer
python - <<'PY'
import json
from pathlib import Path
result = Path("verification/results/window-cutoff-calibration.json")
answer = json.loads(result.read_text())["answer"]
Path("/tmp/window-fit/answer/answer.json").write_text(json.dumps(answer, sort_keys=True) + "\n")
PY
python verification/python/window_velocity_proof.py . /tmp/window-fit/dense-proof.json --plain
python verification/python/window_velocity_proof.py . /tmp/window-fit/precondition-proof.json
python verification/python/window_cutoff_geometry.py . /tmp/window-fit/window-geometry.json
python verification/python/window_velocity_curl.py /path/to/sahyadri-survey-cache /tmp/window-fit/sahyadri-transverse.json
python verification/python/window_cutoff_study.py . /tmp/window-fit /tmp/window-fit/answer independent
python verification/python/window_cutoff_study.py . /tmp/window-fit /tmp/window-fit/answer large
python verification/python/window_cutoff_refinement.py . /tmp/window-fit/mix-trial.json /tmp/window-fit/answer
python verification/python/window_cutoff_release.py . /tmp/window-fit /tmp/window-fit/answer
python verification/python/window_cutoff_replay.py .
```

The numerical preconditioner uses exact row geometry for up to 32 high-weight halo observations. It accelerates the conjugate-gradient search and does not change the data, weights, regularization, signed threshold or fit certificate. The dense proof independently evaluates aperture phases and affine means, solves the weighted nonlinear problem in a direct trigonometric design and compares the signed response, fitted gradient and profiled curvature. Fits and their seals may be regenerated with a different elapsed time. Individual numerical fits can be resumed from the per-phase result directory. The fresh response was committed before its grades were computed. The controls use built-in seeds and independently sampled exact trigonometric phases. The unmodified FLAMINGO peculiar velocities enter only the four measured reporting roles. The spatial score intervals condition on the model and sampling design.
\nThe Sahyadri velocity audit reuses snapshot 25 on three meshes. The deposited field is momentum divided by mass. The replay compares longitudinal power to the parent spectrum and verifies its separation from the transverse projection.\n