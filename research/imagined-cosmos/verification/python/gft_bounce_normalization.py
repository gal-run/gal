#!/usr/bin/env python3
"""Verify the bounce degeneracy and the finite accelerating window of a stabilized condensate."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


def physical_rate(volume, stiff, charge, plateau, stabilizer=0):
    inverse = 1 / volume
    return (plateau * (1 - inverse**3) + stiff * (inverse**2 - inverse**3)
            + charge * (inverse**3 - inverse**4) - stabilizer * (volume - inverse**3))


def match_bounce(sextic, octic=0):
    radius, volume_weight, mass, scalar_charge = 1.2, 0.7, 0.9, 0.65
    energy = (-mass**2 * radius**2 + scalar_charge**2 / radius**2
              + sextic * radius**6 / 3 + octic * radius**8 / 4) / 2
    multiplier = 4 * scalar_charge**2 / (9 * volume_weight**2)
    stiff = multiplier * mass**2 / radius**4
    charge = multiplier * scalar_charge**2 / radius**8
    plateau = -multiplier * sextic / 3
    stabilizer = multiplier * octic * radius**2 / 4

    def radial_acceleration(r):
        return mass**2 * r + scalar_charge**2 / r**3 - sextic * r**5 - octic * r**7

    def dynamics(_, state):
        r, speed, proper_time = state
        return speed, radial_acceleration(r), volume_weight * r**2 / scalar_charge

    trajectory = solve_ivp(dynamics, (0, 0.04), (radius, 0, 0), method='DOP853',
                           t_eval=np.linspace(0, 0.04, 12), rtol=2e-12, atol=2e-14)
    assert trajectory.success
    r, dr, proper_time = trajectory.y
    physical_time_rate = multiplier * dr**2 / r**6
    reconstructed = physical_rate((r / radius)**2, stiff, charge, plateau, stabilizer)
    trajectory_residual = float(np.max(abs(physical_time_rate - reconstructed)))
    assert trajectory_residual < 2e-12
    first_integral = (dr**2 - mass**2 * r**2 + scalar_charge**2 / r**2
                      + sextic * r**6 / 3 + octic * r**8 / 4) / 2
    assert np.max(abs(first_integral - energy)) < 2e-12
    ricci_from_field = 4 * scalar_charge**2 * radial_acceleration(radius) / (volume_weight**2 * radius**5)
    ricci_from_flrw = 9 * (stiff + charge + 3 * plateau - 4 * stabilizer)
    assert math.isclose(ricci_from_field, ricci_from_flrw, rel_tol=2e-14)
    assert math.isclose(physical_time_rate[-1] / proper_time[-1]**2,
                        (ricci_from_flrw / 6)**2, rel_tol=0.015)
    return {
        'bounce_volume': volume_weight * radius**2,
        'clock_density_at_bounce': scalar_charge**2 / (2 * (volume_weight * radius**2)**2),
        'energy': energy,
        'H2_plateau_coefficient': plateau,
        'initial_volume_curvature_ricci': ricci_from_flrw,
        'stabilizer_coefficient': stabilizer,
        'stiff_coefficient': stiff,
        'negative_charge_coefficient_magnitude': charge,
        'sextic': sextic,
        'trajectory_rate_error': trajectory_residual,
    }


def cell_scaling(factor):
    ratio, radius, volume_weight, mass, charge, energy = 2.1, 1.2, 0.7, 0.9, 0.65, 0.14
    sextic, octic = -0.4, 0.012

    def evaluate(r, q, e, lam, mu):
        rate = mass**2 * r**2 + 2 * e - q**2 / r**2 - lam * r**6 / 3 - mu * r**8 / 4
        return 4 * q**2 * rate / (9 * volume_weight**2 * r**6)

    fixed = evaluate(ratio * radius, charge, energy, sextic, octic)
    moved = evaluate(math.sqrt(factor) * ratio * radius, factor * charge, factor * energy,
                     sextic / factor**2, octic / factor**3)
    assert math.isclose(fixed, moved, rel_tol=2e-14)
    return {'fiducial_cell_factor': factor, 'matched_H2': moved,
            'late_sextic_rate_factor_if_coupling_kept_fixed': factor**2}


def window(near_de_sitter_eos, stiff_fraction, required_efolds):
    km_per_mpc = 3.0856775814913673e19
    planck_time_seconds = 5.391247e-44
    planck_h0 = 67.4 / km_per_mpc * planck_time_seconds
    benchmark_cosmological_constant = 3 * (1 - 0.315) * planck_h0**2
    plateau = benchmark_cosmological_constant / 3
    # A=1 is a Planck-curvature comparison, with the allowed window expressed in ratios.
    start_log_x = -0.5 * math.log10(stiff_fraction * plateau)
    end_log_x = start_log_x + 3 * required_efolds / math.log(10)
    max_log_stabilizer = math.log10(near_de_sitter_eos / (1 + near_de_sitter_eos)) + math.log10(
        plateau) - end_log_x
    return {'benchmark_cosmological_constant_in_planck_units': benchmark_cosmological_constant,
            'stiff_fraction_at_window_start': stiff_fraction,
            'maximum_log10_stabilizer_for_unit_stiff_coefficient': max_log_stabilizer,
            'maximum_one_plus_w': near_de_sitter_eos,
            'minimum_log10_expansion_volume_factor_from_bounce': start_log_x,
            'required_scale_factor_efolds': required_efolds}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    arguments = parser.parse_args()
    solutions = [match_bounce(lam) for lam in (-1e-8, -1e-5, -0.1, -0.4)]
    assert len({row['bounce_volume'] for row in solutions}) == 1
    assert len({row['clock_density_at_bounce'] for row in solutions}) == 1
    assert solutions[-1]['H2_plateau_coefficient'] / solutions[0]['H2_plateau_coefficient'] > 1e7
    octic = match_bounce(-0.4, 1e-4)
    a, b, c, d = (octic[key] for key in ('stiff_coefficient', 'negative_charge_coefficient_magnitude',
                                        'H2_plateau_coefficient', 'stabilizer_coefficient'))
    turnaround = brentq(lambda x: physical_rate(x, a, b, c, d), 2, 2*c/d)
    assert math.isclose(turnaround, c/d, rel_tol=3e-6)
    x = c / (10*d)
    step = 1e-4
    numerical = -(math.log(c - d*x*math.exp(step)) - math.log(c - d*x*math.exp(-step))) / (2*step)
    assert math.isclose(numerical, d*x/(c-d*x), rel_tol=4e-9)
    result = {'matched_bounce_solutions': solutions, 'stabilized_bounce_solution': octic,
              'turnaround_volume_ratio': turnaround, 'leading_turnaround_volume_ratio': c/d,
              'cell_scaling': [cell_scaling(factor) for factor in (0.2, 1, 4, 32)],
              'planck_curvature_comparison': window(0.05, 0.1, 1)}
    arguments.output.write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
