"""Test the one-sided density prediction with public DESI DR2 radial BAO."""

import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar


SPEED_OF_LIGHT = 299792.458
RADIATION_DENSITY = 4.18e-5
OMEGA_M = 0.1430
OMEGA_M_SIGMA = 0.0011
RD = 147.09
RD_SIGMA = 0.26
DRAWS = 200_000
RNG_SEED = 20261126


def evaluate(redshift, distance, covariance, omega_m, drag_length):
    one_plus_z = 1+redshift
    matter_radiation = (100*drag_length/SPEED_OF_LIGHT)**2 * (
        omega_m*one_plus_z**3 + RADIATION_DENSITY*one_plus_z**4
    )
    radial_y = distance**(-2)
    residual = radial_y-matter_radiation
    transformed_covariance = (4/distance[:, None]**3/distance[None, :]**3)*covariance
    pair_indices = list(combinations(range(len(redshift)), 2))
    differences = np.zeros((len(pair_indices), len(redshift)))
    for row, (lower, upper) in enumerate(pair_indices):
        differences[row, lower], differences[row, upper] = -1, 1
    errors = np.sqrt(np.diag(differences @ transformed_covariance @ differences.T))
    standard_difference = (differences @ residual)/errors
    test_statistic = np.max(standard_difference)
    strongest = pair_indices[int(np.argmax(standard_difference))]

    # At constant dark density, all pair contrasts have zero means. This is the
    # least-favourable joint mean for the maximum in the linearized Gaussian model.
    rng = np.random.default_rng(RNG_SEED)
    noise = rng.standard_normal((DRAWS, len(redshift)))
    correlation = np.linalg.cholesky(transformed_covariance)
    normal_trials = np.max(((noise @ correlation.T) @ differences.T)/errors, axis=1)
    p_linear = (1 + np.count_nonzero(normal_trials >= test_statistic))/(DRAWS+1)

    precision = np.linalg.inv(covariance)

    def cost(dark):
        difference = distance-(matter_radiation+dark)**-0.5
        return difference @ precision @ difference

    fit = minimize_scalar(cost, method="bounded", bounds=(0, 0.003), options={"xatol": 1e-15})
    assert fit.success and 0 < fit.x < .003
    fitted_distance = (matter_radiation+fit.x)**-0.5
    exact_draws = fitted_distance + noise @ np.linalg.cholesky(covariance).T
    assert np.min(exact_draws) > 0
    trial_residuals = exact_draws**-2 - matter_radiation
    exact_trials = np.max((trial_residuals @ differences.T)/errors, axis=1)
    p_nonlinear = (1 + np.count_nonzero(exact_trials >= test_statistic))/(DRAWS+1)

    return {
        "omega_m_h2": omega_m, "r_drag_mpc": drag_length,
        "max_standardized_violation": float(test_statistic),
        "max_pair_redshifts": [float(redshift[index]) for index in strongest],
        "linearized_global_p": p_linear,
        "nonlinear_constant_density_reference_p": p_nonlinear,
        "constant_density_reference_chi2": float(fit.fun),
        "pair_count": len(pair_indices),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bao", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    catalog = json.loads(args.bao.read_text())
    indices = [index for index, kind in enumerate(catalog["kind"]) if kind == "DH_over_rs"]
    redshift = np.array(catalog["z"])[indices]
    distance = np.array(catalog["value"])[indices]
    covariance = np.array(catalog["cov"])[np.ix_(indices, indices)]
    assert len(redshift) == 6 and np.all(np.diff(redshift) > 0) and np.min(np.linalg.eigvalsh(covariance)) > 0
    calibrations = [
        (OMEGA_M + error*OMEGA_M_SIGMA, RD + error*RD_SIGMA) for error in (-3, 0, 3)
    ]
    profiles = [evaluate(redshift, distance, covariance, *params) for params in calibrations]
    assert all(x["max_standardized_violation"] > y["max_standardized_violation"]
               for x, y in zip(profiles, profiles[1:]))
    assert all(abs(item["nonlinear_constant_density_reference_p"]-item["linearized_global_p"]) < .05
               for item in profiles)
    artifact = {"source_bundle": catalog["source"], "redshifts": redshift.tolist(),
                "seed": RNG_SEED, "trials": DRAWS, "calibration_sweep": profiles}
    args.output.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n")
    print(json.dumps(artifact, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
