"""Replay the neutral sextic loop with one scalar clock and three scalar rods."""

import argparse
from fractions import Fraction
import json
from math import asinh, exp, expm1, hypot, log, log1p, pi, sqrt
from pathlib import Path

from numpy import euler_gamma
from scipy.integrate import quad

from gft_six_point_clock import compact_projection, frequency_integrand


def integrate(function, lower, upper):
    return quad(function, lower, upper, epsabs=2e-12, epsrel=2e-12, limit=300)[0]


def sharp_static(gap, alpha, z, cutoff):
    """Zero-frequency bubble with a sharp cut in rod momentum."""
    ratio = sqrt(alpha) * cutoff / gap
    slope = 1 / (8 * pi**2 * z**2 * alpha**1.5)
    return slope * (asinh(ratio) - ratio / hypot(1, ratio))


def static_shell(k, gap, alpha, z, length=0):
    energy_squared = gap**2 + alpha * k**2 * (1 + (length * k)**2)
    return k**2 / (8 * pi**2 * z**2 * energy_squared**1.5)


def gaussian_offset(gap, alpha, z, cutoff):
    """Integrate the smooth-minus-sharp difference before taking the UV limit."""
    def shell(y):
        return cutoff * static_shell(y * cutoff, gap, alpha, z)

    inside = integrate(lambda y: expm1(-y**2) * shell(y), 0, 1)
    outside = integrate(lambda y: exp(-y**2) * shell(y), 1, float("inf"))
    return inside + outside


def subtracted_shell(k, gap, alpha, z, frequency):
    energy_squared = gap**2 + alpha * k**2
    return -static_shell(k, gap, alpha, z) * frequency**2 / (frequency**2 + 4 * energy_squared)


def subtracted_analytic(gap, alpha, z, frequency):
    slope = 1 / (8 * pi**2 * z**2 * alpha**1.5)
    return -slope / 2 * integrate(
        lambda x: log1p(x * (1 - x) * (frequency / gap)**2), 0, 1
    )


def check_cell_projection():
    clock_density, density_sextic = Fraction(2, 5), Fraction(9, 7)
    z, v, gravitational_constant = Fraction(3, 4), Fraction(5, 2), Fraction(8, 3)
    base = 4 * gravitational_constant * clock_density**2 * density_sextic / (3 * v**2 * z)
    cells = []
    for cell in (Fraction(1, 7), Fraction(2, 5), Fraction(1), Fraction(7, 3), Fraction(37)):
        charge = clock_density * cell
        coefficient = density_sextic / cell**2
        observed = 4 * gravitational_constant * charge**2 * coefficient / (3 * v**2 * z)
        frozen_coefficient = 4 * gravitational_constant * charge**2 * density_sextic / (3 * v**2 * z)
        assert observed == base
        assert frozen_coefficient / base == cell**2
        cells.append(str(cell))

    second = 4 * gravitational_constant * clock_density**2 * (2 * density_sextic) / (3 * v**2 * z)
    assert second == 2 * base
    return {"cell_volumes": cells, "fixed_density_g_lambda": str(base),
            "doubled_finite_matching_g_lambda": str(second)}


def regulator_controls():
    p = 2**14
    clock_errors, sharp_errors, running_errors, offset_errors = [], [], [], []
    spectral_errors, spectral_cutoff_errors = [], []
    cases = ((1, 1.0, 1.0), (2, 0.5, 1.7), (0.7, 2.3, 0.9))
    for gap, alpha, z in cases:
        slope = 1 / (8 * pi**2 * z**2 * alpha**1.5)
        for limit in (1, 8, 128):
            integral = integrate(lambda k: static_shell(k, gap, alpha, z), 0, limit)
            sharp_errors.append(abs(integral / sharp_static(gap, alpha, z, limit) - 1))
        sharp = [sharp_static(gap, alpha, z, limit) for limit in (p, 2*p)]
        offsets = [gaussian_offset(gap, alpha, z, limit) for limit in (p, 2*p)]
        for step in (sharp[1] - sharp[0], sharp[1] - sharp[0] + offsets[1] - offsets[0]):
            running_errors.append(abs(step / (slope * log(2)) - 1))
        offset_errors.extend(abs(offset / slope + euler_gamma / 2) for offset in offsets)
        for frequency in (0, 0.3, 1.6, 4.0):
            for k in (0, 0.4, 3):
                energy = hypot(gap, sqrt(alpha) * k)
                integral = integrate(lambda w: frequency_integrand(w, energy, frequency), 0, float("inf")) / pi
                clock_errors.append(abs(integral * energy * (frequency**2 + 4*energy**2) - 1))
            expected = subtracted_analytic(gap, alpha, z, frequency)
            def shell(k):
                return subtracted_shell(k, gap, alpha, z, frequency)

            spectral_errors.append(abs(integrate(shell, 0, float("inf")) - expected) / slope)
            # Split the sharp integral at the gap scale to resolve the low-k contribution.
            sharp_difference = integrate(shell, 0, 1) + integrate(shell, 1, p)
            gaussian_difference = integrate(lambda k: exp(-(k/p)**2) * shell(k), 0, float("inf"))
            spectral_cutoff_errors.extend(abs(value - expected) / slope for value in (sharp_difference, gaussian_difference))
    assert max(clock_errors) < 2e-10
    assert max(sharp_errors) < 2e-10
    assert max(running_errors) < 2e-6
    assert max(offset_errors) < 2e-6
    assert max(spectral_errors) < 2e-10
    assert max(spectral_cutoff_errors) < 2e-6
    return {
        "parameter_cases_gap_alpha_z": cases,
        "rod_cutoffs_for_uv_check": [p, 2*p],
        "max_clock_integral_relative_error": max(clock_errors),
        "max_sharp_static_relative_error": max(sharp_errors),
        "max_log_slope_relative_error": max(running_errors),
        "max_regulator_offset_error_in_slope_units": max(offset_errors),
        "max_subtracted_spectrum_error_in_slope_units": max(spectral_errors),
        "max_finite_cutoff_spectrum_error_in_slope_units": max(spectral_cutoff_errors),
        "counts": {"clock_integral": len(clock_errors), "sharp_static": len(sharp_errors),
                   "log_slope": len(running_errors), "regulator_offset": len(offset_errors),
                   "subtracted_spectrum": len(spectral_errors),
                   "finite_cutoff_spectrum": len(spectral_cutoff_errors)},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    half, mixed, _ = compact_projection()
    weights = [Fraction(str(sum(entry**2 for entry in block))) for block in (half, mixed)]
    gaps = (1, 2)
    assert weights == [Fraction(1, 16), Fraction(5, 64)]
    no_rods = sum(weight / (2 * gap**3) for gap, weight in zip(gaps, weights))
    assert no_rods == Fraction(37, 1024)
    assert sum(weights) / 4 == Fraction(9, 256)
    controls = regulator_controls()

    completions = []
    for length in (0.125, 0.25, 0.5, 1.0, 2.0, 4.0):
        strength = sum(
            2 * float(weight) * integrate(lambda k: static_shell(k, gap, 1, 1, length), 0, float("inf"))
            for gap, weight in zip(gaps, weights)
        )
        completions.append({"length": length, "loop_density_per_g_squared": strength})
    assert all(
        left["loop_density_per_g_squared"] > right["loop_density_per_g_squared"] > 0
        for left, right in zip(completions, completions[1:])
    )

    result = {
        "benchmark": "SU(2) BF spectators with one clock and three Gaussian scalar rods",
        "gaps": gaps,
        "spectator_weights": list(map(str, weights)),
        "no_rods_c6_per_g_squared": str(no_rods),
        "graph_log_slope_in_units_of_g_squared_over_pi2_z2_alpha3halves": str(sum(weights) / 4),
        "gaussian_minus_sharp_in_units_of_graph_log_slope": -euler_gamma / 2,
        "controls": controls,
        "cell": check_cell_projection(),
        "quartic_dispersion_checks_at_alpha_and_z_equal_one": completions,
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
