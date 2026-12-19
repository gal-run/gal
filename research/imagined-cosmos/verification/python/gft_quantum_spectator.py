#!/usr/bin/env python3
"""Check the normalized ground-state response of a stable timelike spectator."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.linalg import eigh_tridiagonal
from scipy.optimize import brentq


def ground_energy(positive_source, power, regulator, points):
    # Rescale the positive-source quartic oscillator before discretizing its Hamiltonian.
    source = positive_source
    length = source**(-1/6)
    units = source**(1/3)
    grid = np.linspace(-8, 8, points+2)[1:-1]
    step = grid[1]-grid[0]
    potential = grid**4 + length**2*grid**2/(2*units) + regulator*length**power*grid**power/units
    eig = eigh_tridiagonal(potential+step**-2, np.full(points-1, -0.5/step**2),
                           select='i', select_range=(0, 0), eigvals_only=True)[0]
    assert eig > 0
    return float(eig*units)


def gaussian_bound(negative_magnitude, power, regulator):
    source = negative_magnitude
    scale = (4*source/(power*regulator))**(1/(power-4))
    action_scale = source*scale**4
    peak = brentq(lambda x: 4*action_scale*(x*x-x**(power-2))-scale**2, 0.65, 1)
    position = scale*peak
    minimum = position**2/2 + regulator*position**power - source*position**4
    curvature = 1 + regulator*power*(power-1)*position**(power-2) - 12*source*position**2
    assert minimum < 0 and curvature > 0
    sigma_squared = 1/(2*math.sqrt(curvature))

    def even_gaussian_moment(k):
        return math.prod(range(1,k,2)) * sigma_squared**(k/2)

    correction = 1/(8*sigma_squared) + sigma_squared/2
    for degree, coupling in ((4, -source),(power,regulator)):
        for k in range(2, degree+1, 2):
            correction += coupling*math.comb(degree,k)*position**(degree-k)*even_gaussian_moment(k)
    assert correction > 0
    return {'classical_lower':minimum, 'gaussian_upper':minimum+correction,
            'relative_squeeze_width':correction/(-minimum),
            'classical_asymptote':-(1-4/power)*action_scale}


def moderate_gap(source, power, regulator):
    grid = np.linspace(-8,8,4002)[1:-1]
    step = grid[1]-grid[0]
    potential = grid**2/2 + regulator*grid**power + source*grid**4
    energies = eigh_tridiagonal(potential+step**-2, np.full(len(grid)-1,-0.5/step**2),
                                select='i', select_range=(0,2), eigvals_only=True)
    assert np.all(np.diff(energies)>0)
    return {'lowest_even':energies[0], 'first_odd_gap':energies[1]-energies[0],
            'intrasector_even_gap':energies[2]-energies[0]}


def examine(power):
    regulator = 0.125
    sources = (10,100,1000,10000)
    positive = [ground_energy(source,power,regulator,1800) for source in sources]
    refined = ground_energy(sources[-1],power,regulator,3600)
    assert abs(refined/positive[-1]-1) < 2e-4
    exponent_positive = math.log(positive[-1]/positive[-2])/math.log(10)
    assert abs(exponent_positive-1/3) < 0.01
    negative = [gaussian_bound(source,power,regulator) for source in sources]
    alpha = power/(power-4)
    numerical = math.log(negative[-1]['classical_lower']/negative[-2]['classical_lower'])/math.log(10)
    assert abs(numerical-alpha) < 0.005
    assert abs(negative[-1]['classical_lower']/negative[-1]['classical_asymptote']-1) < 0.002
    moderate = moderate_gap(-0.8,power,regulator)
    compare = gaussian_bound(0.8,power,regulator)
    assert compare['classical_lower'] < moderate['lowest_even'] < compare['gaussian_upper']+0.002
    return {'regulator_power':power, 'positive_source_energy':positive, 'positive_power':exponent_positive,
            'positive_grid_refinement_relative_difference':abs(refined/positive[-1]-1),
            'negative_source_ground_bounds':negative, 'negative_asymptotic_power':alpha,
            'negative_power_in_classical_lower':numerical, 'moderate_source_gaps':moderate}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    arguments = parser.parse_args()
    result = {'source_magnitudes':[10,100,1000,10000], 'controls':[examine(p) for p in (6,8,12)]}
    arguments.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__ == '__main__':
    main()
