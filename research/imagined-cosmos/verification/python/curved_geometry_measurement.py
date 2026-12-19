"""Survey-range distance-ratio requirements implied by the measured closed-geometry limits."""
import json
from pathlib import Path

from scipy.special import ndtri
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def run():
    designs = (("Pantheon", "curved-optics.json", 1.70),
               ("DES, weighted follow-up", "curved-des-weighted.json", 1.10))
    confidence = .99
    zscore = float(ndtri(confidence))
    rows = []
    for label, name, redshift in designs:
        result = json.loads((ROOT / "results" / name).read_text())
        boundary = result["designs"][0]["signs"]["closed"]["continuous_coverage"]
        delta = boundary["delta_supremum"]
        assert 0 < delta < np.pi / 2 and not boundary["entire_registered_domain"]
        limit = float(np.sin(delta) / delta)
        sigma = float((1-limit) / zscore)
        # Check a ratio just inside and just outside the positive-curvature interval.
        assert np.sinc((delta-1e-7)/np.pi) > limit > np.sinc((delta+1e-7)/np.pi)
        assert np.isclose(1-zscore*sigma, limit)
        rows.append(dict(survey=label, redshift=redshift, envelope_width_m=1.e8,
                         closed_curvature_limit=delta, required_lower_distance_ratio=limit,
                         one_sided_sigma_if_centered_at_unity=sigma))
    result = dict(rows=rows, one_sided_probability=confidence,
                  definition="D_M/chi, with both distances calibrated in the same units, at the stated upper survey redshift. Uses the pre-equator branch for closed geometry.",
                  interpretation="Prospective single Gaussian measurement centered at unity. This precision is conditional on the benchmark, standard photon propagation and foreground floor. Its separate 99% interval cannot be multiplied into the supernova result or described as joint 99%.")
    (ROOT / "results/curved-geometry-measurement.json").write_text(json.dumps(result, indent=2)+"\n")
    for item in rows:
        print(item)


if __name__ == "__main__":
    run()
