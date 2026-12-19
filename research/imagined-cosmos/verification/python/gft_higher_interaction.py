#!/usr/bin/env python3
"""Check pure-spacelike higher-vertex counting and the stabilized static spectator integral."""

import argparse
from fractions import Fraction
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq


def wick_cumulants(order):
    moments = [math.prod(range(1, 4*n, 2)) for n in range(order+1)]
    cumulants = [0]
    for n in range(1, order+1):
        subtraction = sum(math.comb(n-1,k-1)*cumulants[k]*moments[n-k] for k in range(1,n))
        cumulants.append(moments[n]-subtraction)
    coefficients = [Fraction(0)]
    weight = [Fraction((-1)**n*moments[n], math.factorial(n)) for n in range(order+1)]
    # Reconstruct -log W using W*(-log W)' = -W'.
    for n in range(1, order+1):
        derivative = sum((k*coefficients[k]*weight[n-k] for k in range(1,n)), Fraction(0))
        coefficients.append(-weight[n]-derivative/n)
    for n in range(1, order+1):
        assert coefficients[n] == Fraction((-1)**(n+1)*cumulants[n], math.factorial(n))
    return coefficients, cumulants


def topology(external):
    pairs = {tuple(sorted((i, (i+step) % external))) for i in range(external) for step in (1,2)}
    assert len(pairs) == 2*external
    assert all(sum(i in pair for pair in pairs) == 4 for i in range(external))
    # Connectivity follows from the included cycle, and each cut has even degree.
    assert all(tuple(sorted((i,(i+1) % external))) in pairs for i in range(external))
    return {'single_external_leg_vertices': external, 'timelike_internal_lines': len(pairs),
            'loop_count': len(pairs)-external+1}


def beyond_window(radius_power, bare_strength):
    suppression = (radius_power-6)/2
    # Choose unit regulator-independent overlap factors and A=1 for the scaling control.
    sextic = bare_strength**6
    high_order = bare_strength**radius_power
    minimum_volume_ratio = sextic**-0.5
    correction = high_order * minimum_volume_ratio**suppression / sextic
    assert math.isclose(correction, bare_strength**-suppression, rel_tol=1e-14)
    return correction


def spectator_free_energy(coupling, power, regulator):
    reference = 2*quad(lambda x: math.exp(-x*x/2-regulator*x**power), 0, np.inf, epsabs=1e-12)[0]
    if coupling > 0:
        stretch = coupling**-0.25
        integral = 2*stretch*quad(lambda x: math.exp(-x**4-stretch**2*x*x/2
                                                    -regulator*(stretch*x)**power),
                                  0, np.inf, epsabs=1e-12)[0]
        return -math.log(integral/reference), integral/stretch

    absolute = -coupling
    stretch = (4*absolute/(power*regulator))**(1/(power-4))
    magnitude = absolute*stretch**4
    peak = brentq(lambda x: 4*magnitude*(x*x-x**(power-2))-stretch**2, 0.5, 1)

    def exponent(x):
        return magnitude*(x**4 - 4*x**power/power) - stretch**2*x*x/2

    top = exponent(peak)
    curvature = magnitude*(12*peak**2 - 4*(power-1)*peak**(power-2))-stretch**2
    width = 1/math.sqrt(-curvature)
    points = sorted({max(0.0, peak-16*width), peak, min(3.0, peak+16*width)}-{0.0,3.0})
    coefficients = np.zeros(power+1)
    for k in range(2, power+1):
        quartic = math.comb(4,k)*peak**(4-k) if k <= 4 else 0
        coefficients[k] = magnitude*(quartic - 4*math.comb(power,k)*peak**(power-k)/power)
    coefficients[2] -= stretch**2 / 2

    def normalized(x):
        return math.exp(float(np.polynomial.polynomial.polyval(x-peak, coefficients)))

    integral = 2*stretch*quad(normalized, 0, 3, points=points, epsabs=1e-11, epsrel=1e-10)[0]
    return -top-math.log(integral/reference), magnitude*(1-4/power)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    arguments = parser.parse_args()
    coefficients, cumulants = wick_cumulants(12)
    assert coefficients[6] == -418185216
    assert all(coefficients[n] < 0 for n in (6,8,10,12))
    topologies = []
    for external in (6,8,10,12):
        ratio = [beyond_window(external, coupling) for coupling in (1e-2,1e-3,1e-4)]
        topologies.append({'external_spacelike_legs': external, **topology(external),
                           'connected_wick_pairings': cumulants[external],
                           'unit_variance_effective_coefficient': str(coefficients[external]),
                           'correction_relative_to_sextic_at_stiff_equality': ratio})
    scans = []
    for power in (6,8,12):
        grid = (10,100,1000,10000)
        negative = [spectator_free_energy(-value, power, 0.125) for value in grid]
        positive = [spectator_free_energy(value, power, 0.125) for value in grid]
        expected = power/(power-4)
        measured = math.log(negative[-1][0]/negative[-2][0])/math.log(10)
        assert math.isclose(measured, expected, abs_tol=0.01)
        assert math.isclose(negative[-1][0], -negative[-1][1], rel_tol=0.004)
        growth = (positive[-1][0]-positive[-2][0])/math.log(10)
        assert math.isclose(growth, 0.25, abs_tol=0.005)
        scans.append({'timelike_regulator_degree': power, 'expected_negative_source_power': expected,
                      'measured_negative_source_power': measured,
                      'measured_positive_source_log_coefficient': growth,
                      'negative_source_saddle_relative_error': abs(negative[-1][0]/negative[-1][1]+1)})
    result = {'bare_couplings_for_scaling_control': [0.01,0.001,0.0001],
              'perturbative_orders': topologies, 'static_resummation': scans}
    arguments.output.write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
