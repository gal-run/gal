"""Replay a causal-light-cone stationarity condition in physical density units."""

from dataclasses import dataclass
from fractions import Fraction
import json
from math import exp, pi, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
from scipy.special import roots_legendre


@dataclass(frozen=True)
class History:
    matter: float
    radiation: float
    curvature: float
    vacuum: float

    def friedmann(self, a):
        return self.radiation + a * (self.matter - a * self.curvature + a**3 * self.vacuum)

    def hubble(self, a):
        return sqrt(self.friedmann(a)) / a**2


def geometric_kernel(time, depth):
    remaining = depth - time
    return remaining**2 * (2 * remaining / 3 + time)


def moments(history, order=128):
    """Integrate conformal time and its vacuum derivative in scale factor."""
    def derivatives(a, state):
        del state
        f = history.friedmann(a)
        inv = 1 / sqrt(f)
        return inv, a**4 * inv / f

    ode = solve_ivp(
        derivatives, (0, 1), (0, 0), method="DOP853",
        rtol=3e-12, atol=3e-14, dense_output=True,
    )
    if not ode.success:
        raise RuntimeError(ode.message)
    depth, endpoint_j = ode.y[:, -1]
    nodes, weights = roots_legendre(order)
    a = (nodes + 1) / 2
    time, j = ode.sol(a)
    remaining = depth - time
    # At fixed time, d(ln a)/dL = sqrt(f) * j / (2a).
    # Multiplying by du = da/sqrt(f) gives the following weights.
    numerator = np.dot(weights, j * remaining**3) / 4
    denominator = np.dot(weights, a * j * geometric_kernel(time, depth)) / 4
    age = np.dot(weights, a / np.sqrt(history.friedmann(a))) / 2
    return {
        "depth": float(depth),
        "numerator": float(numerator),
        "denominator": float(denominator),
        "d_depth_d_vacuum_at_a_1": -float(endpoint_j) / 2,
        "H_unit_times_proper_age": float(age),
    }


def residual(history, source, order=128):
    kernels = moments(history, order)
    return 2 * history.curvature * kernels["denominator"] - source * kernels["numerator"]


def maximum_expanding_curvature(matter, radiation, vacuum):
    def derivative_times_a3(a):
        return 2 * vacuum * a**4 - matter * a - 2 * radiation

    a = 1.0
    if derivative_times_a3(a) > 0:
        a = brentq(derivative_times_a3, 0, 1)
    return radiation / a**2 + matter / a + vacuum * a**2


def for_vacuum(matter, radiation, source, vacuum, order=128):
    if source == 0:
        return History(matter, radiation, 0.0, vacuum)
    maximum = maximum_expanding_curvature(matter, radiation, vacuum)
    upper = min(maximum * 0.85, 0.025)
    while residual(History(matter, radiation, upper, vacuum), source, order) < 0:
        if upper >= maximum * 0.85:
            raise ValueError("The search found no regular branch within the checked curvature bracket.")
        upper = min(maximum * 0.85, 2 * upper)
    root = brentq(
        lambda k: residual(History(matter, radiation, k, vacuum), source, order),
        0, upper, xtol=2e-14, rtol=1e-13,
    )
    return History(matter, radiation, root, vacuum)


def historical_replay(case):
    vacuum = case["Omega_Lambda0"]
    radiation = case["Omega_r0_approximation"]
    source = case["zeta_b"] * case["Omega_b0"]

    def trial(k):
        # The historical H0 unit is local to this legacy reproduction.
        matter = 1 + k - radiation - vacuum
        return History(matter, radiation, k, vacuum)

    k = brentq(lambda k: residual(trial(k), source), 0, 0.02, xtol=1e-14)
    for label in ("published_minus_Omega_k_PRL", "published_minus_Omega_k_PRD"):
        if abs(k - case[label]) > case["absolute_replay_tolerance"]:
            raise ValueError(f"Historical curvature outside tolerance against {label}: {k:.9g}")
    return trial(k)


def action_in_conformal_time(history, source, depth):
    """Independently evaluate the on-shell action, up to a constant prefactor."""
    def derivatives(time, state):
        a, _ = state
        remaining = depth - time
        return (
            sqrt(history.friedmann(a)),
            history.curvature * a**2 * geometric_kernel(time, depth)
            - source * a * remaining**3,
        )

    ode = solve_ivp(
        derivatives, (0, depth), (0, 0), method="DOP853",
        rtol=3e-13, atol=3e-15,
    )
    if not ode.success:
        raise RuntimeError(ode.message)
    return float(ode.y[1, -1])


def conformal_depth(history):
    return quad(lambda a: 1 / sqrt(history.friedmann(a)), 0, 1, epsabs=2e-12, epsrel=2e-12)[0]


def symmetric_derivative(function, value, step):
    values = [function(value + index * step) for index in (-2, -1, 1, 2)]
    return (values[0] - 8 * values[1] + 8 * values[2] - values[3]) / (12 * step)


def derivative_check(history, source, label):
    depth = conformal_depth(history)
    kernels = moments(history)

    def evaluate(vacuum, move_endpoint):
        changed = History(history.matter, history.radiation, history.curvature, vacuum)
        upper = conformal_depth(changed) if move_endpoint else depth
        return action_in_conformal_time(changed, source, upper)

    step = max(1, abs(history.vacuum)) * 5e-4
    fixed = symmetric_derivative(lambda v: evaluate(v, False), history.vacuum, step)
    moved = symmetric_derivative(lambda v: evaluate(v, True), history.vacuum, step)
    positive_term = 2 * history.curvature * kernels["denominator"]
    negative_term = source * kernels["numerator"]
    predicted_end_motion = symmetric_derivative(
        lambda upper: action_in_conformal_time(history, source, upper), depth, depth * 5e-5,
    ) * kernels["d_depth_d_vacuum_at_a_1"]
    reference = max(abs(positive_term), abs(negative_term))
    return {
        "case": label,
        "scale_factor_integral_derivative": positive_term - negative_term,
        "independent_fixed_endpoint_action_derivative": fixed,
        "error_relative_to_larger_action_term": abs(fixed - positive_term + negative_term) / reference,
        "conformal_depth_relative_error": abs(depth - kernels["depth"]) / depth,
        "moving_temperature_endpoint_derivative": moved,
        "boundary_motion_chain_rule_term": predicted_end_motion,
        "boundary_motion_chain_rule_relative_error": abs(moved - fixed - predicted_end_motion) / reference,
        "boundary_motion_as_fraction_of_larger_action_term": (moved - fixed) / reference,
    }


def tide(history, a=1):
    return history.vacuum - history.matter / (2 * a**3) - history.radiation / a**4


def describe(history, source, h_seconds):
    k = history.curvature
    kernels = moments(history)
    return {
        "physical_matter_M": history.matter,
        "physical_radiation_R": history.radiation,
        "physical_curvature_K": k,
        "effective_vacuum_L": history.vacuum,
        "effective_matter_action_source": source,
        "Omega_k": -k / history.friedmann(1),
        "H0_km_per_s_per_Mpc": 100 * history.hubble(1),
        "proper_age_Gyr": kernels["H_unit_times_proper_age"] / (h_seconds * 31_557_600e9),
        "local_tide_per_s2": float(h_seconds**2 * tide(history)),
        "K_times_squared_conformal_depth": k * kernels["depth"]**2,
    }


def units(inputs):
    h = 1000 * inputs["H_unit_km_per_s_per_Mpc"] / inputs["megaparsec_m"]
    light = inputs["light_speed_m_per_s"]
    energy_density = 3 * h**2 * light**2 / (8 * pi * inputs["newton_constant_m3_per_kg_s2"])
    joule_per_GeV = 1e9 * inputs["electronvolt_joule"]
    rho = energy_density * (inputs["hbar_joule_s"] * light)**3 / joule_per_GeV**4
    return h, rho


def exact_shift_controls(histories, offset, shift_signs, unit_density, h_seconds):
    delta_magnitude = Fraction(offset) / Fraction(str(unit_density))
    rows = []
    for history in histories:
        for sign in shift_signs:
            delta = sign * delta_magnitude
            total = Fraction(str(history.vacuum))
            vacuum = Fraction(1, 7)
            bare = total - vacuum
            shifted_bare = bare - delta
            assert shifted_bare + vacuum + delta == total
            assert abs(bare) < 1 and abs(shifted_bare) > 1
            assert abs(shifted_bare) < 2 * delta_magnitude
            rows.append({
                "pre_shift_effective_L": str(total),
                "sign": sign,
                "offset_in_critical_density_units": float(delta),
                "translated_past_cone_effective_L": str(shifted_bare + vacuum + delta),
                "translated_past_cone_tidal_difference_per_s2": 0,
                "fixed_bare_GR_and_smooth_Octic_tidal_difference_per_s2": h_seconds**2 * float(delta),
                "saddle_in_fixed_interval_minus_one_to_one_before": True,
                "translated_saddle_in_same_fixed_interval_after": False,
                "saddle_in_wide_interval_before_and_after": True,
            })
    return rows


def run(config):
    historical = config["historical_replay_only"]
    probe = config["scale_probe"]
    data = config["matched_epoch_and_background"]
    micro = config["microscopic_controls"]
    h_seconds, unit_density = units(config["gravity_and_units"])
    baryon = data["baryon_density_omega"]
    matter = data["total_pressureless_matter_omega_conditional"]
    radiation = data["radiation_omega_approximation"]
    zeta = micro["author_baryon_coefficient"]
    source = zeta * baryon
    historical_history = historical_replay(historical)
    history_grid = [for_vacuum(matter, radiation, source, v) for v in probe["L_values"]]
    below, above = [next(row for row in history_grid if row.vacuum == v) for v in probe["same_curvature_construction_L"]]
    assert tide(below) < 0 < tide(above)
    common_below = History(matter, radiation, above.curvature, below.vacuum)
    common_moments = moments(common_below)
    alternative_zeta = (
        2 * above.curvature * common_moments["denominator"] / (baryon * common_moments["numerator"])
    )
    zeta_grid = micro["author_baryon_coefficient_sensitivity"]
    assert min(zeta_grid) < alternative_zeta < max(zeta_grid)
    reversed_root = brentq(lambda vacuum: residual(
        History(matter, radiation, above.curvature, vacuum), source,
    ), above.vacuum - 0.12, above.vacuum + 0.12, xtol=2e-13)
    assert abs(reversed_root - above.vacuum) < 2e-10
    independent = [
        derivative_check(historical_history, historical["zeta_b"] * historical["Omega_b0"], "historical"),
        derivative_check(common_below, alternative_zeta * baryon, "same curvature deceleration"),
    ]
    for history in history_grid:
        independent.append(derivative_check(history, source, f"scale grid L={history.vacuum:g}"))
    off = History(matter, radiation, 0.72 * above.curvature, above.vacuum)
    independent.append(derivative_check(off, source, "off stationary solution"))
    errors = [row["error_relative_to_larger_action_term"] for row in independent]
    chain_errors = [row["boundary_motion_chain_rule_relative_error"] for row in independent]
    if max(errors + chain_errors) > probe["numerical_relative_agreement_target"]:
        raise ValueError(f"Independent action check failed: {max(errors)=} {max(chain_errors)=}")
    doubled = [for_vacuum(matter, radiation, source, row.vacuum, order=256) for row in history_grid]
    resolution = [abs(one.curvature - two.curvature) / one.curvature for one, two in zip(history_grid, doubled)]
    if max(resolution) > probe["numerical_relative_agreement_target"]:
        raise ValueError("The curvature roots did not converge under doubled quadrature order.")

    def ideal_at(vacuum, zb, zdm):
        weighted_source = zb * baryon + zdm * (matter - baryon)
        return describe(for_vacuum(matter, radiation, weighted_source, vacuum), weighted_source, h_seconds)

    epoch_a = 1 / (1 + probe["reference_redshift_for_early_local_expansion"])
    return {
        "historical_reproduction": describe(
            historical_history, historical["zeta_b"] * historical["Omega_b0"], h_seconds,
        ),
        "scale_grid": [describe(row, source, h_seconds) for row in history_grid],
        "same_early_densities_same_curve_coefficient_opposite_tides": [
            describe(below, source, h_seconds), describe(above, source, h_seconds),
        ],
        "same_early_densities_and_physical_curvature_opposite_tides": [
            {"baryon_action_zeta": alternative_zeta, **describe(common_below, alternative_zeta * baryon, h_seconds)},
            {"baryon_action_zeta": zeta, **describe(above, source, h_seconds)},
        ],
        "same_curvature_matched_pair_early_local_H_fractional_difference": (
            above.hubble(epoch_a) / common_below.hubble(epoch_a) - 1
        ),
        "reverse_solve_at_fixed_physical_curvature_and_fixed_zeta": reversed_root,
        "independent_action_derivative_checks": independent,
        "maximum_action_check_error": max(errors),
        "maximum_endpoint_chain_rule_error": max(chain_errors),
        "maximum_curvature_discrepancy_doubled_quadrature": max(resolution),
        "coefficient_controls_at_unfitted_positive_L": {
            "baryon_action_sensitivity": [{
                "zeta_b": zb, **ideal_at(above.vacuum, zb, micro["author_dark_matter_coefficient"]),
            } for zb in zeta_grid],
            "point_particle_baryons_only": ideal_at(
                above.vacuum, micro["ideal_particle_baryon_coefficient"], micro["author_dark_matter_coefficient"],
            ),
            "point_particle_baryons_and_dark_matter": ideal_at(
                above.vacuum, micro["ideal_particle_baryon_coefficient"], micro["ideal_particle_dark_matter_coefficient"],
            ),
        },
        "background_checks_at_unfitted_positive_L": {
            "matter_scan": [describe(for_vacuum(m, radiation, source, above.vacuum), source, h_seconds)
                            for m in data["matter_omega_sensitivity"]],
            "radiation_scan": [describe(for_vacuum(matter, r, source, above.vacuum), source, h_seconds)
                               for r in data["radiation_omega_sensitivity"]],
        },
        "paired_uniform_shift": exact_shift_controls(
            [below, above], probe["vacuum_density_offset_GeV4"], probe["shift_signs"], unit_density, h_seconds,
        ),
        "units": {"H_unit_per_s": h_seconds, "critical_density_at_unit_GeV4": unit_density},
        "late_time_acceleration_inputs_for_scored_calculation": [],
    }


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def main():
    config = json.loads(Path(sys.argv[1]).read_text())
    result = run(config)
    write_json(sys.argv[2], result)
    print(json.dumps({
        "historical_Omega_k": result["historical_reproduction"]["Omega_k"],
        "same_curvature_pair": result["same_early_densities_and_physical_curvature_opposite_tides"],
        "largest_independent_action_check_error": result["maximum_action_check_error"],
        "largest_boundary_chain_rule_error": result["maximum_endpoint_chain_rule_error"],
        "shift_cases": len(result["paired_uniform_shift"]),
    }, separators=(",", ":")))


if __name__ == "__main__":
    main()
