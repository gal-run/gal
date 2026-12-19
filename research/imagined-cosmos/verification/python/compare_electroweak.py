#!/usr/bin/env python3
"""Make the late-time comparison using an already frozen prediction."""

import argparse
from hashlib import sha256
import json
import math
from pathlib import Path


def inverse_slow_roll(gain, ascal):
    root_term = 16 * math.pi * math.sqrt(ascal * gain)
    y = 1 + (root_term + math.sqrt(root_term**2 + 4 * root_term)) / 2
    end = 1 + 2 / math.sqrt(3)
    n = 0.75 * (y - end - math.log(y / end))
    epsilon = 4 / (3 * (y - 1)**2)
    eta = 4 * (2 - y) / (3 * (y - 1)**2)
    return n, 1 - 6 * epsilon + 2 * eta


def compare(prediction, spec, late):
    assert not prediction["late_time_cosmic_acceleration_inputs"]
    mass = prediction["reduced_Planck_mass_GeV"]
    hbar = prediction["hbar_GeV_s"]
    benchmark = late["pantheon_plus_shoes"]
    conversion = 1e3 / benchmark["metres_per_Mpc"]
    h_today = benchmark["H0_km_per_second_per_Mpc"] * conversion
    omega_de = 1 - benchmark["Omega_matter"]
    density = 3 * mass**2 * (hbar * h_today)**2 * omega_de
    matter = density * (1 - omega_de) / omega_de
    # Rectangular sensitivity to both reported marginal errors, with no joint coverage claim.
    low_density = (3 * mass**2 * (hbar * conversion *
                   (benchmark["H0_km_per_second_per_Mpc"] - 2 * benchmark["H0_standard_error"]))**2
                   * (omega_de - 2 * benchmark["Omega_matter_standard_error"]))
    ref_density = (late["project_reference_fourth_root_meV"] * 1e-12)**4
    ascal = math.exp(spec["inflation"]["ln_1e10_As"]) * 1e-10
    for row in prediction["inflation_normalizations"]:
        n, _ = inverse_slow_roll(row["A_gain"], ascal)
        assert math.isclose(n, row["N"], rel_tol=3e-13)
    offset = prediction["fixed_action"]["paired_clock_test"]["offset_GeV4"]
    max_gain = max(row["A_gain_amplitude_one_sigma"][1]
                   for row in prediction["inflation_normalizations"])
    measured_tidal = (density - matter/2) / (3 * mass**2 * hbar**2)
    comparisons = []
    for window in prediction["windows"]:
        unit_peak = window["unit_peak_density_GeV4"]
        best_perfect = max_gain * unit_peak
        assert best_perfect < min(ref_density, low_density)
        cap_two = window["capped_schedule"][1]
        ratio = cap_two["best_retention_fraction"]
        minimum_product = ref_density / unit_peak
        n, tilt = inverse_slow_roll(minimum_product, ascal)
        measurements = late["primordial_tilt_sensitivity"]
        comparisons.append({
            "thermal_window_GeV": window["T_bounds_GeV"],
            "peak_temperature_GeV": window["peak_T_GeV"],
            "maximum_fraction_of_project_reference_density_with_perfect_retention": best_perfect / ref_density,
            "worst_case_fraction_of_rectangular_low_Pantheon_density": best_perfect / low_density,
            "maximum_fraction_of_project_reference_density_cap_two": best_perfect * ratio / ref_density,
            "reference_minimum_susceptibility_times_retention": minimum_product,
            "minimum_retention_fraction_at_max_inflation_susceptibility": minimum_product / max_gain,
            "minimum_susceptibility_at_cap_two": minimum_product / ratio,
            "minimum_N_if_perfectly_retained_reference_required": n,
            "ns_at_minimum_N": tilt,
            "ns_discrepancy_in_reported_Planck_marginal_errors":
                (tilt - measurements["ns"]) / measurements["ns_standard_error"],
            "hypothetical_present_tide_at_Pantheon_matter_density_with_perfect_retention_per_s2":
                (best_perfect - matter / 2) / (3 * mass**2 * hbar**2),
            "best_case_integrated_damping_at_cap_two": cap_two["integrated_cap"],
        })
    return {
        "late_time_comparison_only": True,
        "project_reference_density_GeV4": ref_density,
        "Pantheon_flat_LCDM_density_fourth_root_meV": density**0.25 * 1e12,
        "Pantheon_flat_LCDM_rectangular_low_fourth_root_meV": low_density**0.25 * 1e12,
        "Pantheon_inferred_present_relative_tidal_acceleration_per_s2": measured_tidal,
        "fixed_action_tidal_acceleration_at_same_present_matter_density_per_s2":
            -matter / (6 * mass**2 * hbar**2),
        "fixed_action_vacuum_offset_ratio_to_reference_density": offset / ref_density,
        "largest_admissible_transfer_of_offset_for_one_reference_density": ref_density / offset,
        "minimum_integrated_damping_of_preexisting_offset": math.log(offset / ref_density),
        "relative_density_precision_example": spec["test_design"]["precision_example_relative_density"],
        "windows": comparisons,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prediction", type=Path)
    parser.add_argument("input", type=Path)
    parser.add_argument("late_input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    raw = args.prediction.read_bytes()
    result = compare(json.loads(raw), json.loads(args.input.read_text()),
                     json.loads(args.late_input.read_text()))
    result["frozen_prediction_sha256"] = sha256(raw).hexdigest()
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print("COMPARISON", json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
