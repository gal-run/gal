"""Replay precision requirements, rank and numerical stability on the registered output."""

import argparse
import json
from pathlib import Path

import numpy as np


def verify(measured, reference, literature, criteria):
    assert measured["observation"]["verdict"] == "insufficient_observable"
    assert all(not literature["availability"][k] for k in (
        "matched_direct_clock_likelihood", "measured_job_joint_covariance"
    ))
    assert len(criteria["breakthrough"]["requires"]) == 3
    assert len(criteria["solution"]["requires"]) == 4
    near = measured["model"]["point"]
    assert abs(near["R"] - 0.8364786133) < 1e-9
    assert abs(near["R"] * near["A"] - near["W"]) < 5e-15
    numerical = {}
    for sample, row in measured["samples"].items():
        higher = reference["samples"][sample]
        ratio = higher["same_weyl_ratio"]
        assert near["R"] < ratio < 1
        assert higher["z_min"] > near["z"]
        assert abs((1 - np.exp(-3 * higher["log_ratio_error_for_three_sigma"])) - (1 - ratio)) < 5e-15
        assert abs(higher["log_ratio_error_for_three_sigma"] - 3 * higher["bias_allocation"]) < 5e-15
        psi = .27 if sample == "LOWZ" else .32
        for x in higher["reference_benchmarks"]:
            lens = x["weyl_fractional_error"]
            assert x["temporal_fractional_error"] == psi
            # Independent covariance map. Factorization guarantees PSD.
            for index, rho in enumerate((1., 0., -1.)):
                lower = np.array([[lens, 0.0], [rho * psi, psi * np.sqrt(1 - rho**2)]])
                c = lower @ lower.T
                v = np.array([1., -1.])
                sigma = np.sqrt(v @ c @ v)
                np.testing.assert_allclose(sigma, x["log_ratio_error_best_independent_worst"][index], atol=5e-15)
            assert x["separation_sigma_best_independent_worst"][0] < 1
        assert abs(row["same_weyl_ratio"] - ratio) < 5e-6
        assert min(higher["positive_even_weight"], higher["negative_even_weight"]) > 1
        assert abs(higher["positive_even_weight"] - higher["negative_even_weight"]) < .006
        cases = [row["velocity_test"], higher["velocity_test"]]
        for case in cases:
            assert case["coarse_plus_clock_rank"] == case["coarse_rank"] + 1
            assert case["signed_relative_residual_before"] > .1
            assert case["signed_relative_residual_after"] < 5e-14
            assert case["null_odd_max"] < 5e-14 and case["null_even_max"] < 5e-14
            assert case["null_raw_odd_max"] < 5e-14
            assert .03 < case["null_raw_clock_shift"] < .06
            assert abs(case["null_independent_correction"] - case["null_clock_shift"]) < 3e-5
            assert case["discrete_adjoint_error"] < 5e-14
        assert cases[1]["analytic_error"] < 3e-4
        assert cases[1]["finite_difference_error"] < 1e-3
        passed = sum(b["passes_95_percent"] for b in higher["bands"])
        assert passed == (0 if sample == "LOWZ" else 5)
        assert all((b["linear_fraction"] >= .95) == b["passes_95_percent"] for b in higher["bands"])
        numerical[sample] = dict(
            max_ratio_grid_shift=float(abs(row["same_weyl_ratio"] - ratio)),
            finite_difference_error=cases[1]["finite_difference_error"],
            gaussian_noise_requirement=higher["log_ratio_error_for_three_sigma"],
        )
    for row in reference["dipole_support"]["rows"]:
        probs = row["below_inside_above"]
        assert abs(sum(probs) - 1) < 1e-12
        assert 0 < probs[1] < 0.95
        assert 0 < abs(row["signed_to_absolute"]) <= 1
    r = reference["two_sided_clocks"]
    assert abs(r[0]["geometric_mean"] - r[0]["proper_clock_factor"]) < 2e-15
    assert 0 < r[1]["geometric_mean"] - r[1]["proper_clock_factor"] < 1e-4

    # Simple independent forward/backward difference on a nonuniform
    # grid, including a non-zero boundary term to exercise its sign.
    z = np.geomspace(1.01, 2.0, 77) - 1.0
    g, h = np.sin(2*z), (1 + z)**3 * np.cos(z)
    left, right = zip(*(
        ((g[j] - g[j - 1]) * (h[j] + h[j - 1]) / 2,
         (h[j] - h[j - 1]) * (g[j] + g[j - 1]) / 2)
        for j in range(1, len(z))
    ))
    endpoint = h[-1] * g[-1] - h[0] * g[0]
    np.testing.assert_allclose(sum(left) + sum(right), endpoint, atol=3e-15)
    return numerical


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("criteria", type=Path)
    args = parser.parse_args()
    prefixes = ("time-potential-comparison", "time-potential-dense", "time-potential-source-audit")
    runs = [json.loads((args.results / f"{name}.json").read_text()) for name in prefixes]
    print("TIME_POTENTIAL_REPLAY", json.dumps(verify(*runs, json.loads(args.criteria.read_text()))))


if __name__ == "__main__":
    main()
