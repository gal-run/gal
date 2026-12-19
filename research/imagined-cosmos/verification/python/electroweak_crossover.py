#!/usr/bin/env python3
"""Reproduce the fixed-action and passive electroweak vacuum tests."""

import argparse
from fractions import Fraction
import gzip
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path

import mpmath as mp
import numpy as np
import scipy
from scipy.integrate import quad, solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq


MILLIELECTRONVOLTS_PER_GEV = 1e12


def energy_scale_mev(density_gev4):
    return float(density_gev4**0.25 * MILLIELECTRONVOLTS_PER_GEV)


def constants(spec):
    gravity = spec["gravity"]
    hbar_si = gravity["h_SI"] / (2 * math.pi)
    mass = (
        math.sqrt(hbar_si * gravity["c_SI"]**5 / (8 * math.pi * gravity["Newton_SI"]))
        / gravity["joules_per_GeV"]
    )
    return mass, hbar_si / gravity["joules_per_GeV"]


def inflation_cases(anchor, mass):
    amplitude = math.exp(anchor["ln_1e10_As"]) * 1e-10
    end = 1 + 2 / math.sqrt(3)
    mp.mp.dps = 45
    end_mp = 1 + 2 / mp.sqrt(3)
    rows = []
    for folds in anchor["efold_sensitivity_cases"]:
        y = brentq(lambda x: 0.75 * (x - end - math.log(x / end)) - folds, end, 6 * folds)
        integrated = mp.quad(lambda x: mp.mpf("0.75") * (1 - 1 / x), [end_mp, mp.mpf(y)])
        assert abs(integrated - folds) < mp.mpf("1e-11")
        epsilon = 4 / (3 * (y - 1)**2)
        ms_over_m = math.sqrt(32 * math.pi**2 * amplitude * epsilon) / (1 - 1 / y)
        gain = 1 / (6 * ms_over_m**2)
        error = anchor["ln_1e10_As_standard_error"]
        rows.append({
            "N": folds,
            "scalaron_mass_GeV": mass * ms_over_m,
            "M_scalar_over_M_reduced": ms_over_m,
            "A_gain": gain,
            "A_gain_amplitude_one_sigma": [gain * math.exp(-error), gain * math.exp(error)],
            "leading_large_N_A_gain": folds**2 / (144 * math.pi**2 * amplitude),
        })
    return rows


class ThermalTable:
    """Interpolated fixed input over the entire preregistered range."""

    def __init__(self, rows, mass):
        temperature, p4, e4, s3, c3, w = rows[:, :6].T
        assert np.all(np.diff(temperature) > 0)
        assert np.all(e4 > 0) and np.all(c3 > 0)
        self.temperature = temperature
        self.mass = mass
        grid = np.log(temperature)
        self.columns = PchipInterpolator(grid, rows[:, 1:6], axis=0, extrapolate=False)
        theta = (e4 - 3 * p4) * temperature**4
        self.trace = PchipInterpolator(grid, theta, extrapolate=False)
        alternative = e4 * (1 - 3 * w) * temperature**4
        self.trace_column_fraction = float(np.max(np.abs(theta - alternative) / np.abs(theta)))
        self.entropy_column_fraction = float(np.max(np.abs(s3 - e4 - p4) / s3))
        assert self.trace_column_fraction < 1e-4
        assert self.entropy_column_fraction < 1e-6

    def background(self, log_temperature):
        p4, e4, _, c3, _ = np.moveaxis(self.columns(log_temperature), -1, 0)
        hubble = np.exp(2 * log_temperature) * np.sqrt(e4 / 3) / self.mass
        dt_d_log_cooling = c3 / (3 * hubble * (e4 + p4))
        return hubble, dt_d_log_cooling

    def source(self, log_temperature):
        return 0.5 * (self.trace(log_temperature) / self.mass**2)**2

    def unit_peak(self, low, high):
        # PCHIP stays between adjacent tabulated ordinates. Include both endpoints.
        nodes = self.temperature[(self.temperature > low) & (self.temperature < high)]
        points = np.concatenate(([low], nodes, [high]))
        values = self.source(np.log(points))
        best = int(np.argmax(values))
        return float(points[best]), float(values[best])


def schedule_scan(table, low, high, peak, hubble_c, capsule):
    log_hot = math.log(high)
    span = math.log(high / low)

    def jacobian(u):
        return table.background(log_hot - u)[1] * hubble_c

    def source(u):
        return table.source(log_hot - u) / peak

    internal = table.temperature[(table.temperature > low) & (table.temperature < high)]
    knots = sorted(log_hot - np.log(internal))
    duration = quad(jacobian, 0, span, points=knots, limit=len(knots)+32,
                    epsabs=1e-10, epsrel=1e-9)[0]
    results = []
    for cap in capsule:
        def derivative(u, state):
            return [cap * float(jacobian(u)) * max(float(source(u)) - state[0], 0.0)]

        ivp = solve_ivp(derivative, (0, span), [0.0], method="DOP853",
                        atol=1e-13, rtol=5e-11, max_step=span/192)
        assert ivp.success
        optimal = float(ivp.y[0, -1])
        midpoint_results = []
        for cells in (2048, 8192):
            ds = span / cells
            midpoint = (np.arange(cells) + 0.5) * ds
            weights = -np.expm1(-cap * jacobian(midpoint) * ds)
            response = 0.0
            continuous_cap = 0.0
            for weight, drive in zip(weights, source(midpoint), strict=True):
                response += weight * max(drive - response, 0.0)
                continuous_cap += weight * (drive - continuous_cap)
            midpoint_results.append(float(response))
        rectangle_bound = -math.expm1(-cap * duration)
        assert 0 < continuous_cap <= optimal * (1 + 1e-7)
        assert optimal <= rectangle_bound * (1 + 1e-10)
        assert abs(optimal - midpoint_results[-1]) < 4e-7 * optimal
        results.append({
            "cap_over_H_at_crossover": cap,
            "best_retention_fraction": optimal,
            "constant_cap_retention_fraction": float(continuous_cap),
            "integrated_cap": cap * duration,
            "constant_peak_envelope_fraction": rectangle_bound,
            "resolution_checks": midpoint_results,
            "relative_difference_from_fine_midpoint": abs(optimal-midpoint_results[-1]) / optimal,
        })
    return float(duration), results


def equilibrium_controls():
    """Preserve arbitrary vacuum offsets while subtracting the auxiliary relation exactly."""
    count = 0
    for k0 in map(Fraction, ("1", "3/2", "19/5")):
        for k1 in map(Fraction, ("-2/5", "0", "7/3")):
            for e2 in map(Fraction, ("2/7", "1", "192")):
                for initial, offset in ((0, 0), (0, 2), (1, 0), (1, -3), (8, 7)):
                    curvature = 2 * (initial + offset) / k0
                    qdisplacement = k1 * curvature / e2
                    k = k0 + k1 * qdisplacement
                    vacuum = initial + offset + e2 * qdisplacement**2 / 2
                    assert k * curvature == 2 * vacuum
                    gain = k1**2 / e2
                    lagrangian = k0 * curvature + gain * curvature**2 / 2
                    assert 2 * lagrangian - curvature * k == 2 * (initial + offset)
                    count += 1
    return count


def offset_experiment(spec, mass, hbar, gain):
    design = spec["test_design"]
    offset = design["mH_GeV_rounded"]**2 * design["vEW_GeV_rounded"]**2 / 8
    clock_a_gev2 = offset / (3 * mass**2)
    times = np.array([0.0, 0.01, 0.10, 0.30])
    trajectory = solve_ivp(lambda _, variables: [variables[1], variables[0]],
                           (0, float(times[-1])), [1.0, 0.0], t_eval=times,
                           atol=1e-13, rtol=1e-12, method="DOP853")
    assert trajectory.success
    assert np.max(np.abs(trajectory.y[0] - np.cosh(times))) < 3e-12
    return {
        "offset_GeV4": offset,
        "unshifted_vacuum_tidal_coefficient_per_s2": 0.0,
        "shifted_vacuum_tidal_coefficient_per_s2": clock_a_gev2 / hbar**2,
        "curvature_shift_GeV2": 12 * clock_a_gev2,
        "fractional_shift_of_spin_two_coefficient_at_offset": gain * 12 * clock_a_gev2 / (mass**2 / 2),
        "relative_response_to_GR_at_fixed_Einstein_coefficient": 1.0,
        "geodesic_deviation_samples": [
            {"proper_time_s": float(time * hbar / math.sqrt(clock_a_gev2)),
             "shifted_relative_separation": float(distance),
             "unshifted_relative_separation": 1.0}
            for time, distance in zip(times, trajectory.y[0], strict=True)
        ],
    }


def solve(spec, data):
    assert not spec["late_time_cosmic_acceleration_inputs"]
    assert spec["test_design"]["unit_susceptibility"] == 1
    assert spec["test_design"]["initial_memory_GeV4"] == 0
    contents = data.read_bytes()
    if data.suffix == ".gz":
        contents = gzip.decompress(contents)
    assert sha256(contents).hexdigest() == spec["equation_of_state"]["sha256"]
    table = np.loadtxt(BytesIO(contents))
    table[:, 0] /= 1000  # Upstream MeV to GeV.
    temperatures = table[:, 0]
    left = np.searchsorted(temperatures, 100, side="right") - 1
    right = np.searchsorted(temperatures, 300, side="left")
    assert 0 <= left < right < len(temperatures)
    rows = table[left:right+1]
    assert rows[0, 0] <= 100 and rows[-1, 0] >= 300
    mass, hbar = constants(spec)
    cases = inflation_cases(spec["inflation"], mass)
    thermodynamics = ThermalTable(rows, mass)
    center = spec["crossover"]["center_GeV"]
    hubble_c, _ = thermodynamics.background(math.log(center))
    center_theta = float(thermodynamics.trace(math.log(center)))
    source_at_center = float(thermodynamics.source(math.log(center)))
    windows = []
    for low, high in spec["test_design"]["windows_GeV"]:
        hot_peak, peak = thermodynamics.unit_peak(low, high)
        duration, schedules = schedule_scan(
            thermodynamics, low, high, peak, hubble_c,
            spec["test_design"]["rate_caps_over_H_at_crossover"],
        )
        for schedule in schedules:
            captured = peak * schedule["best_retention_fraction"]
            schedule["max_frozen_unit_scale_meV"] = energy_scale_mev(captured)
            schedule["max_frozen_inflation_scale_meV"] = [
                energy_scale_mev(captured * row["A_gain"]) for row in cases
            ]
        windows.append({
            "T_bounds_GeV": [low, high],
            "peak_T_GeV": hot_peak,
            "duration_in_H_at_crossover_inverse": duration,
            "unit_peak_density_GeV4": peak,
            "unrestricted_unit_scale_meV": energy_scale_mev(peak),
            "unrestricted_inflation_scale_meV": [
                energy_scale_mev(peak * row["A_gain"]) for row in cases
            ],
            "capped_schedule": schedules,
        })
    max_relative_backreaction = float(np.max(cases[-1]["A_gain"] *
        np.abs(thermodynamics.trace(np.log(rows[:, 0]))) / mass**2 / (mass**2 / 2)))
    assert max_relative_backreaction < 1e-38
    return {
        "source_rows_including_interpolation_brackets": len(rows),
        "temperature_bracket_GeV": [float(rows[0, 0]), float(rows[-1, 0])],
        "reduced_Planck_mass_GeV": mass,
        "hbar_GeV_s": hbar,
        "H_at_crossover_GeV": float(hubble_c),
        "theta_at_crossover_over_T4": center_theta / center**4,
        "center_T_GeV": center,
        "unit_drive_at_crossover_GeV4": source_at_center,
        "inflation_normalizations": cases,
        "thermal_data_trace_column_max_relative_difference": thermodynamics.trace_column_fraction,
        "thermal_data_entropy_column_max_relative_difference": thermodynamics.entropy_column_fraction,
        "max_fractional_correction_to_K_on_thermal_grid": max_relative_backreaction,
        "windows": windows,
        "fixed_action": {
            "constant_curvature_solution": "R = 4 * (rho_initial + added_vacuum_density) / M^2",
            "permanent_vacuum_density_at_zero_offset_GeV4": 0.0,
            "exact_rational_controls": equilibrium_controls(),
            "paired_clock_test": offset_experiment(spec, mass, hbar, cases[1]["A_gain"]),
        },
        "late_time_cosmic_acceleration_inputs": [],
        "runtime": {"scipy": scipy.__version__, "numpy": np.__version__, "mpmath": mp.__version__},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("thermal_table", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = solve(json.loads(args.input.read_text()), args.thermal_table)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print("FIXED_INPUT", json.dumps({
        "result": result["fixed_action"]["constant_curvature_solution"],
        "A_gain": [row["A_gain"] for row in result["inflation_normalizations"]],
        "windows": [{key: row[key] for key in (
            "T_bounds_GeV", "unrestricted_unit_scale_meV", "unrestricted_inflation_scale_meV",
        )} | {"cap_two": row["capped_schedule"][1]["max_frozen_inflation_scale_meV"]}
            for row in result["windows"]],
    }, separators=(",", ":")))


if __name__ == "__main__":
    main()
