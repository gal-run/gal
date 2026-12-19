#!/usr/bin/env python3
"""Replay an exactly unitary example with accelerating mean and bounded median."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import quad


def scaled_integral(tau, power):
    """Return tau**(power-3) times the moment of (x+tau)**(-power)."""
    def integrand(u):
        taper = 1 - tau * u / (1 - u)
        return 30 * u**2 * (1 - u)**(power - 4) * taper**2

    return quad(integrand, 0, 1 / (1 + tau), epsabs=2e-12, epsrel=2e-12)[0]


def probability_below(x):
    x = min(1.0, max(0.0, x))
    return x**3 * (10 - 15 * x + 6 * x**2)


def packet(x):
    if 0 < x < 1:
        return math.sqrt(30) * x * (1 - x)
    return 0.0


def measure(tau):
    mean = scaled_integral(tau, 4) / tau
    second = scaled_integral(tau, 8) / tau**5
    negative_derivative = 4 * scaled_integral(tau, 5) / tau**2
    relative_variance = second / mean**2 - 1
    threshold = (0.5 * mean)**(-0.25)
    endpoint_tail = probability_below(threshold)
    actual_tail = probability_below(threshold - tau)
    norm_distance = math.sqrt(quad(
        lambda x: (packet(x - tau) - packet(x))**2,
        0, 1 + tau, points=(tau, 1), epsabs=1e-25, epsrel=1e-9,
    )[0])
    lower = 0.25 / (1 + relative_variance)
    upper = (math.sqrt(endpoint_tail) + norm_distance)**2
    assert lower < actual_tail <= upper
    assert norm_distance <= math.sqrt(10) * tau * (1 + 1e-8)
    return {
        "endpoint_distance": norm_distance,
        "half_mean_probability": actual_tail,
        "hubble_for_unit_clock_charge": negative_derivative / (3 * mean**2),
        "mean_volume": mean,
        "median_volume": (tau + 0.5)**(-4),
        "paley_zygmund_lower_probability": lower,
        "relative_volume_standard_deviation": math.sqrt(relative_variance),
        "scaled_mean": tau * mean,
        "scaled_second_moment": tau**5 * second,
        "spectral_projection_upper_probability": upper,
        "tau": tau,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    taus = [1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7]
    samples = [measure(tau) for tau in taus]
    for sample in samples[:4]:
        tau = sample["tau"]
        direct = quad(lambda x: packet(x)**2 / (x + tau)**4, 0, 1,
                      points=(tau,), epsrel=2e-11)[0]
        assert math.isclose(direct, sample["mean_volume"], rel_tol=3e-10)
    final = samples[-1]
    assert math.isclose(final["scaled_mean"], 10, rel_tol=3e-5)
    assert math.isclose(final["scaled_second_moment"], 2 / 7, rel_tol=3e-6)
    assert math.isclose(final["hubble_for_unit_clock_charge"], 1 / 30, rel_tol=3e-5)
    assert math.isclose(final["median_volume"], 16, rel_tol=1e-6)
    relative_sd = [row["relative_volume_standard_deviation"] for row in samples]
    slope = float(np.polyfit(np.log(taus[-3:]), np.log(relative_sd[-3:]), 1)[0])
    assert math.isclose(slope, -1.5, abs_tol=2e-4)
    assert math.isclose(quad(lambda x: packet(x)**2, 0, 1)[0], 1)
    assert math.isclose(quad(lambda x: 30 * (1 - 2 * x)**2, 0, 1)[0], 10)
    results = {
        "analytic_hubble_limit_for_unit_clock_charge": 1 / 30,
        "analytic_median_limit": 16,
        "analytic_relative_sd_log_slope": -1.5,
        "measured_last_three_relative_sd_log_slope": slope,
        "momentum_second_moment": 10,
        "samples": samples,
    }
    arguments.output.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
