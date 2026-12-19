#!/usr/bin/env python3
"""Test the clock range and stability of two shift-symmetric kinetic branches."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq


STATIONARY_X = 1 + math.sqrt(6) / 3
CURVATURE = 6 * STATIONARY_X - 6
STATIONARY_P = STATIONARY_X**2 * (3 - 2 * STATIONARY_X)
STATIONARY_H = math.sqrt(-STATIONARY_P / 3)


def rolling_branch(efolds):
    current = math.exp(-3 * efolds)

    def flux(excess):
        speed = math.sqrt(2 * (STATIONARY_X + excess))
        return speed * excess * (CURVATURE + 3 * excess)

    # Solve for an excess scaled by the current to retain precision near the root.
    scaled_excess = brentq(lambda ratio: flux(ratio * current) / current - 1, 0, 1,
                           xtol=1e-15)
    excess = scaled_excess * current
    x = STATIONARY_X + excess
    speed = math.sqrt(2 * x)
    gradient = excess * (CURVATURE + 3 * excess)
    kinetic = gradient + 2 * x * (CURVATURE + 6 * excess)
    pressure = STATIONARY_P + excess**2 * (CURVATURE / 2 + excess)
    density = 2 * x * gradient - pressure
    return {
        'clock_speed': speed,
        'efolds': efolds,
        'hubble': math.sqrt(density / 3),
        'kinetic': kinetic,
        'relative_current_error': abs(speed * gradient / current - 1),
        'sound_speed_squared': gradient / kinetic,
        'x_excess': excess,
    }


def symmetric_rods(efolds):
    current = math.exp(-3 * efolds)
    rod_gradient_squared = math.exp(-2 * efolds)

    def state(ratio):
        excess = current * ratio
        clock_speed_squared = 2 * (STATIONARY_X + excess) + 3 * rod_gradient_squared
        gradient = excess * (CURVATURE + 3 * excess)
        curvature = CURVATURE + 6 * excess
        return clock_speed_squared, gradient, curvature

    def flux(ratio):
        speed_squared, gradient, _ = state(ratio)
        return math.sqrt(speed_squared) * gradient / current - 1

    ratio = brentq(flux, 0, 1, xtol=1e-15)
    speed_squared, gradient, curvature = state(ratio)
    clock_kinetic = gradient + curvature * speed_squared
    longitudinal_gradient = gradient - curvature * rod_gradient_squared
    speed_squared_slow = longitudinal_gradient / clock_kinetic
    # Evaluate the determinant from the mixed principal matrix at both roots.
    mixing_squared = curvature**2 * speed_squared * rod_gradient_squared
    for characteristic in (1, speed_squared_slow):
        first = (clock_kinetic * characteristic - gradient) * (
            gradient * characteristic - longitudinal_gradient)
        second = mixing_squared * characteristic
        assert math.isclose(first, second, rel_tol=2e-12, abs_tol=1e-45)
    return {
        'efolds': efolds,
        'clock_kinetic': clock_kinetic,
        'clock_speed_squared': speed_squared,
        'rod_kinetic': gradient,
        'physical_rod_gradient_squared': rod_gradient_squared,
        'longitudinal_sound_speed_squared': speed_squared_slow,
        'relative_current_error': abs(flux(ratio)),
    }


def spectral_rods(efolds):
    """Use Tr f(X^AB) with the same cubic f and transverse rod perturbations."""
    clock = rolling_branch(efolds)
    clock_eigenvalue = clock['clock_speed']**2 / 2
    rod_eigenvalue = -0.5 * math.exp(-2 * efolds)
    clock_derivative = math.exp(-3 * efolds) / clock['clock_speed']
    rod_derivative = 1 - 6 * rod_eigenvalue + 3 * rod_eigenvalue**2
    rod_curvature = 6 * rod_eigenvalue - 6
    transverse_kinetic = (clock_derivative * clock_eigenvalue - rod_derivative * rod_eigenvalue) / (
        clock_eigenvalue - rod_eigenvalue)
    transverse_gradient = rod_derivative + rod_curvature * rod_eigenvalue
    assert transverse_kinetic > 0 and transverse_gradient > 0
    if efolds <= 4:
        divided_difference = (clock_derivative - rod_derivative) / (clock_eigenvalue - rod_eigenvalue)
        expanded = rod_derivative + divided_difference * clock_eigenvalue
        assert math.isclose(transverse_kinetic, expanded, rel_tol=3e-12)
    return {
        'efolds': efolds,
        'transverse_kinetic': transverse_kinetic,
        'transverse_gradient': transverse_gradient,
        'transverse_sound_speed_squared': transverse_gradient / transverse_kinetic,
    }


def rate(efolds):
    row = rolling_branch(efolds)
    return row['clock_speed'] / row['hubble']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    arguments = parser.parse_args()
    samples = []
    for efolds in (0, 1, 2, 4, 8, 16, 24):
        row = rolling_branch(efolds)
        row['kinetic_minimum_branch_clock'] = quad(rate, 0, efolds, epsabs=1e-11)[0]
        row['fixed_sound_speed_branch_clock'] = -math.expm1(-efolds)
        assert 0 < row['sound_speed_squared'] < 1 and row['kinetic'] > 0
        assert row['relative_current_error'] < 2e-14
        if 0 < efolds <= 4:
            step = 5e-5
            measured = (math.log(rolling_branch(efolds + step)['clock_speed'])
                        - math.log(rolling_branch(efolds - step)['clock_speed'])) / (2 * step)
            assert math.isclose(measured, -3 * row['sound_speed_squared'], abs_tol=2e-10)
        samples.append(row)
    last = samples[-1]
    assert math.isclose(last['hubble'], STATIONARY_H, rel_tol=2e-14)
    assert math.isclose(rate(24), math.sqrt(2 * STATIONARY_X) / STATIONARY_H, rel_tol=2e-14)
    c_s_decay = math.log(samples[-1]['sound_speed_squared'] / samples[-2]['sound_speed_squared']) / 8
    assert math.isclose(c_s_decay, -3, rel_tol=2e-14)
    # The interpolation from X=0 to the rolling branch crosses both wrong signs.
    x = 0.5
    assert 1 - 6 * x + 3 * x**2 < 0
    assert 1 - 18 * x + 15 * x**2 < 0
    rods = [symmetric_rods(efolds) for efolds in (0, 1, 2, 4, 8, 16, 24)]
    assert min(row['clock_kinetic'] for row in rods) > 17
    assert all(row['longitudinal_sound_speed_squared'] < 0 for row in rods)
    assert max(row['relative_current_error'] for row in rods) < 2e-14
    scaled_speed = rods[-1]['longitudinal_sound_speed_squared'] / rods[-1]['physical_rod_gradient_squared']
    assert math.isclose(scaled_speed, -1 / (2 * STATIONARY_X), rel_tol=2e-11)
    rod_slope = float(np.polyfit([row['efolds'] for row in rods[-3:]],
                                [math.log(row['rod_kinetic']) for row in rods[-3:]], 1)[0])
    assert math.isclose(rod_slope, -3, abs_tol=2e-8)
    spectral = [spectral_rods(efolds) for efolds in (0, 1, 2, 4, 8, 16, 24)]
    final_transverse = spectral[-1]
    scaled_transverse = final_transverse['transverse_sound_speed_squared'] * math.exp(-48)
    assert math.isclose(scaled_transverse, 2 * STATIONARY_X, rel_tol=1e-9)
    assert math.isclose(final_transverse['transverse_gradient'], 1, rel_tol=1e-12)
    result = {
        'asymptotic_clock_per_efold': math.sqrt(2 * STATIONARY_X) / STATIONARY_H,
        'asymptotic_hubble': STATIONARY_H,
        'asymptotic_x': STATIONARY_X,
        'late_sound_speed_squared_decay_per_efold': c_s_decay,
        'power_law_control_total_clock_range': 1,
        'samples': samples,
        'spectral_four_field_rods': spectral,
        'spectral_four_field_scaled_transverse_sound_speed_limit': scaled_transverse,
        'symmetric_four_field_rods': rods,
        'symmetric_four_field_rod_kinetic_decay_per_efold': rod_slope,
        'symmetric_four_field_scaled_longitudinal_sound_speed_limit': scaled_speed,
        'tested_negative_gradient_and_kinetic_at_x': x,
    }
    arguments.output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
