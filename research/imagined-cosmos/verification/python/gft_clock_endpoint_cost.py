#!/usr/bin/env python3
"""Replay a singular clock generator and a singular volume with equal statistics."""

import argparse
import json
import math
from pathlib import Path

from scipy.integrate import quad


def normal_density(x, mean, sigma):
    return math.exp(-0.5 * ((x - mean) / sigma)**2) / (math.sqrt(2 * math.pi) * sigma)


def assess(sigma):
    fluctuation = math.sqrt(math.expm1(sigma**2))
    paley = 1 / (4 * (1 + fluctuation**2))
    ratio = 4 / paley
    distance_floor = math.asin(paley / 2)
    overlap = math.exp(-math.log(ratio)**2 / (8 * sigma**2))
    measured_overlap = quad(lambda x: math.sqrt(normal_density(x, 0, sigma)
                                                * normal_density(x, math.log(ratio), sigma)),
                            -12 * sigma, math.log(ratio) + 12 * sigma, epsabs=1e-13)[0]
    assert math.isclose(overlap, measured_overlap, abs_tol=2e-13)
    samples = []
    for index in (0, 1, 2, 4, 8):
        shift = (index + 0.125) * math.log(ratio)
        tau = math.exp(-shift)
        # Integrate the moments in centred coordinates and scale by tau to avoid overflow.
        scaled = []
        for order in (1, 2):
            scaled_moment = quad(lambda x: math.exp(order * x) * normal_density(x, 0, sigma),
                                 -12 * sigma, 12 * sigma, epsabs=1e-13)[0]
            scaled.append(scaled_moment)
        numerical_relative_sd = math.sqrt(scaled[1] / scaled[0]**2 - 1)
        assert math.isclose(numerical_relative_sd, fluctuation, rel_tol=2e-13)
        resolvent = quad(lambda x: normal_density(x, 0, sigma) / (math.exp(2 * x) + tau**2),
                         -12 * sigma, 12 * sigma, epsabs=1e-13)[0]
        energy_variance_length = shift / (2 * sigma)
        assert energy_variance_length >= distance_floor * index
        samples.append({
            'clock_distance': tau,
            'generator_standard_deviation': 1 / (2 * sigma * tau),
            'generator_variance_length': energy_variance_length,
            'hubble_for_unit_clock_charge': 1 / (3 * scaled[0]),
            'length_lower_bound': distance_floor * index,
            'mean_volume': scaled[0] / tau,
            'relative_volume_standard_deviation': numerical_relative_sd,
            'singular_volume_resolvent_norm': math.sqrt(resolvent) * tau,
        })
    return {
        'distance_floor': distance_floor,
        'log_volume_width': sigma,
        'overlap_at_geometric_volume_ratio': measured_overlap,
        'samples': samples,
        'volume_ratio': ratio,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    arguments = parser.parse_args()
    results = {'gaussian_controls': [assess(sigma) for sigma in (0.125, 0.25, 0.5)]}
    arguments.output.write_text(json.dumps(results, indent=2, sort_keys=True) + '\n')
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
