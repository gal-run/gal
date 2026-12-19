#!/usr/bin/env python3
"""Test finite resolution and vanishing acceptance in a normalized clock state."""

import argparse
import json
import math
from pathlib import Path

from scipy.integrate import quad


ROD_VOLUME_SPREAD = 0.1
VOLUME_FACTOR_SECOND_MOMENT = 1 + ROD_VOLUME_SPREAD**2 / 3


def outcome(reading, resolution):
    # Pull the narrow Gaussian to a fixed scale, dropping tails past 14 standard deviations.
    lower = max(-reading / resolution, -14)
    upper = min((1 - reading) / resolution, 14)
    moments = [3 * resolution * quad(
        lambda z: math.exp(-z*z/2) * (reading + resolution*z)**(2-order),
        lower, upper, epsabs=1e-30, epsrel=2e-12,
    )[0] for order in range(3)]
    probability, first, second = moments
    mean = first / probability
    relative = math.sqrt(VOLUME_FACTOR_SECOND_MOMENT * second / probability / mean**2 - 1)
    second_prior_moment = 3 * VOLUME_FACTOR_SECOND_MOMENT
    acceptance_upper = 16 * (1 + relative**2) * second_prior_moment / mean**2
    assert probability <= acceptance_upper
    return {
        'acceptance_probability': probability,
        'acceptance_upper_from_prior_second_moment': acceptance_upper,
        'clock_reading': reading,
        'clock_resolution': resolution,
        'conditional_mean_volume': mean,
        'conditional_relative_volume_standard_deviation': relative,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    arguments = parser.parse_args()
    readings = [1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7]
    fixed = [outcome(reading, 0.02) for reading in readings]
    sharp = [outcome(reading, reading**2) for reading in readings]
    final_fixed, final_sharp = fixed[-1], sharp[-1]
    assert math.isclose(final_fixed['conditional_mean_volume'], math.sqrt(2/math.pi)/0.02,
                        rel_tol=3e-6)
    assert math.isclose(final_sharp['conditional_mean_volume'] * readings[-1], 1,
                        rel_tol=3e-12)
    assert math.isclose(final_sharp['conditional_relative_volume_standard_deviation'],
                        ROD_VOLUME_SPREAD / math.sqrt(3), rel_tol=3e-10)
    assert math.isclose(final_sharp['acceptance_probability'] / readings[-1]**4,
                        3 * math.sqrt(2 * math.pi), rel_tol=3e-12)
    results = {'fixed_resolution': fixed, 'shrinking_resolution': sharp,
               'prior_second_volume_moment': 3 * VOLUME_FACTOR_SECOND_MOMENT}
    arguments.output.write_text(json.dumps(results, indent=2, sort_keys=True) + '\n')
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
