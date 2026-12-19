"""Replay the archived calculations, checking every reported numerical artifact."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "python"
RESULTS = ROOT / "results"
STUDIES = [
    ("curved_sources.py", [], "curved-survey-identity.json"),
    ("curved_optics.py", [], "curved-optics.json"),
    ("curved_checks.py", [], "curved-checks.json"),
    ("des_science.py", [], "curved-des.json"),
    ("des_science.py", ["--weighted"], "curved-des-weighted.json"),
    ("vacuum_shift_checks.py", [], "vacuum-shift.json"),
    ("tidal_checks.py", [], "tidal-derivatives.json"),
    ("curved_geometry_measurement.py", [], "curved-geometry-measurement.json"),
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run():
    env = {**os.environ, "OPENBLAS_NUM_THREADS":"1", "OMP_NUM_THREADS":"1",
           "PYTHONDONTWRITEBYTECODE":"1"}
    historical = {name:digest(RESULTS/name) for _, _, name in STUDIES}
    receipts = {}
    for source, arguments, name in STUDIES:
        with tempfile.TemporaryFile(mode="w+") as stream:
            proc = subprocess.run([sys.executable, str(SOURCES/source), *arguments],
                                  env=env, stdout=stream, stderr=subprocess.STDOUT)
            if proc.returncode:
                stream.seek(0)
                raise RuntimeError(stream.read())
        receipts[name] = digest(RESULTS/name)
        assert receipts[name] == historical[name], (name, historical[name], receipts[name])
    result = {"one_thread":True, "recomputed_sha256":receipts,
              "coverage":"Source membership, Pantheon envelope, 48-decimal and ODE controls, DES primary and weighted tests, vacuum shift, tidal derivatives and prospective curvature measurement."}
    (RESULTS/"curved-numeric-audit.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    run()
