"""Calibrate the clock with old stars, then evaluate frozen BOSS AP predictions."""

from hashlib import sha256
import json
from math import hypot, sin, sinh, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import brentq

from causal_past import History, describe, for_vacuum, symmetric_derivative, units, write_json


SECONDS_PER_GYR = 31_557_600e9


def elapsed_since_formation(history, z_form, h_seconds):
    a_form = 1 / (1 + z_form)
    dimensionless = quad(
        lambda a: a / sqrt(history.friedmann(a)), a_form, 1,
        epsabs=1e-11, epsrel=1e-11,
    )[0]
    return dimensionless / (h_seconds * SECONDS_PER_GYR)


def age_to_history(baryon, matter, radiation, zeta, starting_z, measured_age, h_seconds):
    def at(vacuum):
        if zeta == 0:
            return History(matter, radiation, 0, vacuum)
        return for_vacuum(matter, radiation, zeta * baryon, vacuum)

    vacuum = brentq(
        lambda v: elapsed_since_formation(at(v), starting_z, h_seconds) - measured_age,
        0, 1, xtol=5e-13,
    )
    root = at(vacuum)
    assert abs(elapsed_since_formation(root, starting_z, h_seconds) - measured_age) < 1e-9
    return root


def transverse_chi(chi, k):
    if k == 0:
        return chi
    sigma = sqrt(abs(k))
    if k > 0:
        return sin(sigma * chi) / sigma
    return sinh(sigma * chi) / sigma


def ap_vector(history, redshifts):
    values = []
    crosscheck = []
    for z in redshifts:
        a = 1 / (1 + z)
        from_redshift = quad(
            lambda zz: 1 / history.hubble(1 / (1 + zz)), 0, z,
            epsabs=5e-13, epsrel=5e-13,
        )[0]
        from_scale = quad(
            lambda aa: 1 / sqrt(history.friedmann(aa)), a, 1,
            epsabs=5e-13, epsrel=5e-13,
        )[0]
        rate = history.hubble(a)
        values.append(rate * transverse_chi(from_redshift, history.curvature))
        crosscheck.append(rate * transverse_chi(from_scale, history.curvature))
    assert np.max(np.abs(np.array(values) - np.array(crosscheck))) < 5e-12
    return values


def predict(protocol, clock_protocol):
    bg = protocol["matched_epoch_and_background"]
    micro = protocol["microscopic_controls"]
    h_seconds, unit_density = units(protocol["gravity_and_units"])
    observed = clock_protocol["globular_cluster_clock"]
    baryon = bg["baryon_density_omega"]
    matter = bg["total_pressureless_matter_omega_conditional"]
    radiation = bg["radiation_omega_approximation"]
    stellar_age = observed["stellar_age_Gyr"]
    star_sigma = hypot(observed["stellar_age_statistical_std_Gyr"], observed["stellar_age_systematic_std_Gyr"])
    matter_sigma = clock_protocol["early_physical_density_control"]["conditional_matter_sigma"]
    baryon_sigma = hypot(bg["baryon_measurement_std"], bg["baryon_BBN_calculation_std"])
    z_form = observed["formation_redshift_center"]
    redshifts = clock_protocol["geometry_only_comparison"]["z"]

    def one(zeta, b=baryon, m=matter, z=z_form, age=stellar_age):
        h = age_to_history(b, m, radiation, zeta, z, age, h_seconds)
        model = describe(h, zeta * b, h_seconds)
        return {
            "baryon_action_coefficient": zeta,
            "formation_redshift_assumed": z,
            "stellar_age_input_Gyr": age,
            "formation_delay_Gyr": model["proper_age_Gyr"] - age,
            "density_fourth_root_meV": (unit_density * h.vacuum)**0.25 * 1e12,
            "F_AP": ap_vector(h, redshifts),
            **model,
        }

    def calibration(zeta):
        return {
            "central": one(zeta),
            "formation_sensitivity": [one(zeta, z=z) for z in observed["formation_redshift_sensitivity"]],
            "one_sigma_shifts": {
                "stellar_clock": [one(zeta, age=stellar_age + sign * star_sigma) for sign in (-1, 1)],
                "conditional_matter": [one(zeta, m=matter + sign * matter_sigma) for sign in (-1, 1)],
                "primordial_baryon": [one(zeta, b=baryon + sign * baryon_sigma) for sign in (-1, 1)],
            },
        }

    return {
        "redshifts": redshifts,
        "baryon_action_central": micro["author_baryon_coefficient"],
        "curved_causal_action_families": [calibration(zeta) for zeta in micro["author_baryon_coefficient_sensitivity"]],
        "flat_constant_vacuum_control": calibration(0),
        "calibration": "Stellar age, conditional physical early-time densities and explicit formation-redshift assumptions.",
        "BOSS_vectors_read_in_calibration": 0,
        "late_acceleration_benchmarks_read_in_calibration": 0,
    }


def ap_product_covariance(x, cov, light_kms):
    products = np.array([x[2*i] * x[2*i+1] - cov[2*i, 2*i+1] for i in range(3)]) / light_kms
    jacobian = np.zeros((3, 6))
    for i in range(3):
        jacobian[i, 2*i] = x[2*i+1] / light_kms
        jacobian[i, 2*i+1] = x[2*i] / light_kms
    linear = jacobian @ cov @ jacobian.T
    second = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            second[i, j] = (
                cov[2*i, 2*j]*cov[2*i+1, 2*j+1]
                + cov[2*i, 2*j+1]*cov[2*i+1, 2*j]
            ) / light_kms**2
    return products, linear + second


def stellar_calibration_covariance(model):
    values = [(np.array(plus["F_AP"]) - np.array(minus["F_AP"])) / 2
              for minus, plus in model["one_sigma_shifts"].values()]
    return sum(np.outer(x, x) for x in values)


def sigmas(difference, matrix):
    vector = np.asarray(difference)
    return float(sqrt(vector @ cho_solve(cho_factor(matrix), vector)))


def required_precision(protocol, clock_protocol):
    bg = protocol["matched_epoch_and_background"]
    probe = protocol["scale_probe"]
    zeta = protocol["microscopic_controls"]["author_baryon_coefficient"]
    h_seconds, unit_density = units(protocol["gravity_and_units"])
    baryon = bg["baryon_density_omega"]
    matter = bg["total_pressureless_matter_omega_conditional"]
    radiation = bg["radiation_omega_approximation"]
    reference = clock_protocol["geometry_only_comparison"]["other_observations_unused_in_clock_calibration"]
    vacuum = (reference["late_density_reference_fourth_root_meV_for_design"] * 1e-12)**4 / unit_density
    permitted_density_error = probe["relative_density_design_target"] * vacuum
    baseline = for_vacuum(matter, radiation, zeta * baryon, vacuum)

    def k_at(vacuum_value, source):
        return for_vacuum(matter, radiation, source, vacuum_value).curvature

    def k_of_l(value):
        return k_at(value, zeta * baryon)

    def k_of_source(value):
        return k_at(vacuum, value)

    step = 2e-4
    dk_dl = symmetric_derivative(k_of_l, vacuum, step)
    finer = symmetric_derivative(k_of_l, vacuum, step / 2)
    assert abs(dk_dl - finer) < 6e-8 * abs(dk_dl)
    dk_dsource = symmetric_derivative(k_of_source, zeta * baryon, 2e-6)
    sigma_k = abs(dk_dl) * permitted_density_error
    sigma_source = sigma_k / abs(dk_dsource)
    z_form = clock_protocol["globular_cluster_clock"]["formation_redshift_center"]

    def elapsed_at(value):
        history = for_vacuum(matter, radiation, zeta * baryon, value)
        return elapsed_since_formation(history, z_form, h_seconds)

    clock_error = abs(symmetric_derivative(elapsed_at, vacuum, step)) * permitted_density_error
    baryon_sigma = hypot(bg["baryon_measurement_std"], bg["baryon_BBN_calculation_std"])
    return {
        "design_fractional_density_error": probe["relative_density_design_target"],
        "reference_density_L": vacuum,
        "relation_at_reference": describe(baseline, zeta * baryon, h_seconds),
        "dK_dL_along_fixed_source_curve": dk_dl,
        "change_in_dK_dL_after_halving_step": abs(dk_dl - finer),
        "dK_d_effective_matter_action_source": dk_dsource,
        "required_physical_K_std_if_source_exact": sigma_k,
        "equivalent_Omega_k_std_if_H0_fixed": sigma_k / baseline.friedmann(1),
        "required_action_source_std_if_K_exact": sigma_source,
        "required_fractional_action_source_precision_if_K_exact": sigma_source / (zeta * baryon),
        "required_baryon_coefficient_std_if_K_and_rest_exact": sigma_source / baryon,
        "one_sigma_BBN_error_contribution_to_L_if_zeta_fixed": abs(dk_dsource * zeta * baryon_sigma / dk_dl),
        "conditional_stellar_clock_std_Gyr_for_target": clock_error,
        "published_conditional_marginal_Omega_k_std_for_orientation": reference["std_joint_Planck_BOSS_curved_LCDM_Omega_k"],
    }


def read_boss(vector_filename, covariance_filename, redshifts):
    rows = [line.split() for line in Path(vector_filename).read_text().splitlines()
            if line.strip() and not line.lstrip().startswith("#")]
    covariance = np.loadtxt(covariance_filename)
    assert covariance.shape == (6, 6) and np.allclose(covariance, covariance.T, rtol=0, atol=1e-8)
    assert len(rows) == 6 and all(len(row) == 3 for row in rows)
    assert np.allclose([float(z) for z, _, _ in rows], np.repeat(redshifts, 2), rtol=0, atol=1e-8)
    assert [label for _, label, _ in rows] == ["dM(rsfid/rs)", "Hz(rs/rsfid)"] * 3
    vector = np.array([float(value) for _, _, value in rows])
    diag = np.sqrt(np.diag(covariance))
    assert np.all((15 < diag[::2]) & (diag[::2] < 50))
    assert np.all((1 < diag[1::2]) & (diag[1::2] < 4))
    return vector, covariance


def evaluate(protocol, clock_protocol, frozen, vector_filename, covariance_filename):
    redshifts = frozen["redshifts"]
    x, cov = read_boss(vector_filename, covariance_filename, redshifts)
    light_kms = protocol["gravity_and_units"]["light_speed_m_per_s"] / 1000
    observed, ap_cov = ap_product_covariance(x, cov, light_kms)
    rng = np.random.default_rng(20261127)
    draws = rng.multivariate_normal(x, cov, size=250_000)
    empirical = np.cov((draws[:, ::2] * draws[:, 1::2] / light_kms).T)
    empirical_error = float(np.max(np.abs(empirical - ap_cov) / np.sqrt(np.outer(np.diag(ap_cov), np.diag(ap_cov)))))
    assert empirical_error < 0.02

    def one(model):
        y = np.array(model["central"]["F_AP"])
        calibration_cov = stellar_calibration_covariance(model)
        return {
            "baryon_action_coefficient": model["central"]["baryon_action_coefficient"],
            "AP_prediction": y.tolist(),
            "approximate_chi_squared_BOSS_covariance": sigmas(observed - y, ap_cov)**2,
            "approximate_chi_squared_including_calibration_covariance": sigmas(observed - y, ap_cov + calibration_cov)**2,
        }

    control = frozen["flat_constant_vacuum_control"]
    controls = one(control)
    central, = [m for m in frozen["curved_causal_action_families"]
                   if m["central"]["baryon_action_coefficient"] == frozen["baryon_action_central"]]
    difference = np.array(central["central"]["F_AP"]) - np.array(control["central"]["F_AP"])
    near_z = int(np.argmax(np.abs(difference / np.asarray(control["central"]["F_AP"]))))
    target = clock_protocol["geometry_only_comparison"]["target_separation_in_sigma"]
    precision = required_precision(protocol, clock_protocol)
    reference = clock_protocol["geometry_only_comparison"]["other_observations_unused_in_clock_calibration"]
    return {
        "frozen_prediction_digest": frozen["file_sha256"],
        "redshifts": redshifts,
        "BOSS_input_byte_hashes": {Path(path).name: sha256(Path(path).read_bytes()).hexdigest()
                                   for path in (vector_filename, covariance_filename)},
        "BOSS_AP_estimate": observed.tolist(),
        "BOSS_AP_covariance": ap_cov.tolist(),
        "Gaussian_covariance_MC_max_standardized_disagreement": empirical_error,
        "causal_models_without_BOSS_calibration": [one(row) for row in frozen["curved_causal_action_families"]],
        "flat_control_without_BOSS_calibration": controls,
        "AP_separation_sigma_perfect_calibration": sigmas(difference, ap_cov),
        "AP_separation_sigma_propagating_causal_model_calibration": sigmas(
            difference, ap_cov + stellar_calibration_covariance(central),
        ),
        "AP_vector_causal_minus_flat": difference.tolist(),
        "single_bin_precision_design": {
            "z": redshifts[near_z],
            "required_fractional_std_for_target": float(abs(difference[near_z] / controls["AP_prediction"][near_z]) / target),
            "measured_fractional_std": float(sqrt(ap_cov[near_z, near_z]) / observed[near_z]),
            "target_sigma": target,
        },
        "inverse_scale_measurement_design": precision,
        "published_Pantheon_SH0ES_flat_LCDM_fourth_root_density_meV": reference["Pantheon_plus_SH0ES_flat_LCDM_reference_fourth_root_meV"],
        "published_curved_LCDM_joint_Planck_BOSS_Omega_k_for_orientation": reference["joint_Planck_BOSS_curved_LCDM_Omega_k"],
    }


def main():
    mode, protocol_path, clock_protocol_path, *paths = sys.argv[1:]
    protocol = json.loads(Path(protocol_path).read_text())
    clock_protocol = json.loads(Path(clock_protocol_path).read_text())
    if mode == "predict":
        result = predict(protocol, clock_protocol)
        write_json(paths[0], result)
        print("CLOCK_PREDICTION", json.dumps({
            "comparison": [row["central"] for row in result["curved_causal_action_families"]],
            "flat_control": result["flat_constant_vacuum_control"]["central"],
        }, separators=(",", ":")))
    elif mode == "test":
        frozen_path, vector, covariance, out = paths
        data = Path(frozen_path).read_bytes()
        frozen = json.loads(data)
        frozen["file_sha256"] = sha256(data).hexdigest()
        result = evaluate(protocol, clock_protocol, frozen, vector, covariance)
        write_json(out, result)
        print("BOSS_COMPARISON", json.dumps(result, separators=(",", ":")))
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main()
