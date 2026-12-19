"""Verify the boundary ambiguity of the attractive quintic half-line Hamiltonian."""

import argparse
import json
from math import gamma, pi, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import jv, jvp


ORDER = 1/7
PLUS_SCALE = gamma(1 + ORDER) * 7**ORDER
MINUS_SCALE = gamma(1 - ORDER) * 7**(-ORDER)
WALLS = (2.5, 3.5, 5, 7, 9, 11)


def zero_basis(radius):
    if radius == 0:
        return 0.0, 1.0
    argument = 2 * radius**3.5 / 7
    return (
        PLUS_SCALE * sqrt(radius) * jv(ORDER, argument),
        MINUS_SCALE * sqrt(radius) * jv(-ORDER, argument),
    )


def derivative_basis(radius):
    argument = 2 * radius**3.5 / 7
    terms = [
        scale * (jv(order, argument)/(2*sqrt(radius)) + radius**3*jvp(order, argument))
        for scale, order in ((PLUS_SCALE, ORDER), (MINUS_SCALE, -ORDER))
    ]
    return terms


def nearby_zero(order, radius):
    argument = 2 * radius**3.5 / 7
    root_index = round(argument/pi - order/2 + 1/4)
    center = pi*(root_index + order/2 - 1/4)
    root = brentq(lambda phase: jv(order, phase), center-pi/3, center+pi/3, xtol=1e-13)
    wall = (7*root/2)**(2/7)
    assert abs(jv(order, root)) < 2e-12
    return wall


def transfer(z, outer_edge, tolerance):
    """Evolve the slowly varying coefficients in the zero energy Bessel basis."""
    def rhs(radius, flat):
        plus, minus = zero_basis(radius)
        coefficients = flat.reshape(2, 2)
        values = plus*coefficients[0] + minus*coefficients[1]
        return np.stack((-z*minus*values, z*plus*values)).reshape(-1)

    solution = solve_ivp(
        rhs, (0, outer_edge), np.eye(2, dtype=complex).ravel(), method="DOP853",
        rtol=tolerance, atol=tolerance/20, max_step=0.05, dense_output=True,
    )
    assert solution.success
    return lambda radius: solution.sol(radius).reshape(2, 2)


def wall_value(basis, radius, family):
    matrix = basis(radius)
    # Each family sets y=0 where the other Bessel basis function is nonzero.
    surviving_row = matrix[1] if family == "plus" else matrix[0]
    return -surviving_row[1] / surviving_row[0]


def scalar_pair(value):
    return [float(value.real), float(value.imag)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    reference_walls = {
        "plus": [nearby_zero(ORDER, radius) for radius in WALLS],
        "minus": [nearby_zero(-ORDER, radius) for radius in WALLS],
    }
    edge = max(max(radii) for radii in reference_walls.values())
    fine = transfer(1j, edge, 3e-10)
    coarse = transfer(1j, edge, 2e-8)
    matrix_error = max(abs(np.linalg.det(fine(radius))-1) for radii in reference_walls.values() for radius in radii)
    wronskian_error = 0.0
    for radius in (0.01, 0.1, 0.5, 2, 5, 9, 11):
        plus, minus = zero_basis(radius)
        plus_prime, minus_prime = derivative_basis(radius)
        wronskian_error = max(wronskian_error, abs(plus*minus_prime - plus_prime*minus + 1))
    assert wronskian_error < 1e-11 and matrix_error < 1e-7

    results = {}
    for name, radii in reference_walls.items():
        values = [wall_value(fine, radius, name) for radius in radii]
        solver_error = max(abs(value-wall_value(coarse, radius, name)) for value, radius in zip(values, radii))
        assert min(value.imag for value in values) > 0
        assert solver_error < 1e-6
        results[name] = {
            "wall_radii": radii, "m_of_i": [scalar_pair(value) for value in values],
            "last_two_gap": abs(values[-1]-values[-2]), "solver_tolerance_error": solver_error,
        }
    for values in results.values():
        assert values["last_two_gap"] < 0.01
    gap = abs(complex(*results["plus"]["m_of_i"][-1]) - complex(*results["minus"]["m_of_i"][-1]))
    assert gap > 0.1 and gap > 30 * max(row["last_two_gap"] for row in results.values())
    outcome = {
        "benchmark": "Dirichlet origin; attractive radial Hamiltonian -d²/dr² - r⁵ with positive r",
        "reference_endpoints": results,
        "m_of_i_gap_at_last_discrete_walls": gap,
        "max_zero_energy_wronskian_error": wronskian_error,
        "max_transfer_determinant_error": matrix_error,
    }
    args.output.write_text(json.dumps(outcome, indent=2, sort_keys=True) + "\n")
    print(json.dumps(outcome, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
