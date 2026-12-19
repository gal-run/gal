"""Verify the equation-of-state sign for a conservative homogeneous sextic."""

import argparse
import json
from math import cos, exp, sin, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp


MASS_TERM = 0.3
RELATIONAL_ENERGY = 0.2
STRENGTH = 0.7


def lower_terms(log_radius):
    return MASS_TERM*exp(-4*log_radius), 2*RELATIONAL_ENERGY*exp(-6*log_radius)


def evolve(harmonic, displacement, drift):
    def potential(theta):
        return STRENGTH*cos(harmonic*theta), -STRENGTH*harmonic*sin(harmonic*theta)

    def unconstrained(log_radius, state):
        theta, radial, angular = state
        value, gradient = potential(theta)
        stiff, _ = lower_terms(log_radius)
        return np.array([
            angular/radial,
            (6*value+stiff+angular**2-3*radial**2)/radial,
            gradient/radial-4*angular,
        ])

    def constrained(log_radius, state):
        theta, angular = state
        value, gradient = potential(theta)
        stiff, energy_term = lower_terms(log_radius)
        radial = sqrt(2*value + stiff + energy_term - angular**2)
        return angular/radial, gradient/radial-4*angular

    points = np.linspace(0, 8, 401)
    value, _ = potential(displacement)
    radial = sqrt(2*value + sum(lower_terms(0)) - drift**2)
    options = dict(t_eval=points, method="DOP853", rtol=6e-13, atol=1e-14, max_step=.04)
    full = solve_ivp(unconstrained, (points[0], points[-1]), (displacement, radial, drift), **options)
    reduced = solve_ivp(constrained, (points[0], points[-1]), (displacement, drift), **options)
    assert full.success and reduced.success
    assert np.max(abs(full.y[[0, 2]]-reduced.y)) < 3e-10
    dark_values, corrections, identity_residuals = [], [], []
    for log_radius, state in zip(points, full.y.T):
        theta, radial, angular = state
        stiff, energy_term = lower_terms(log_radius)
        dark = radial**2-stiff-energy_term
        radial_derivative = unconstrained(log_radius, state)[1]
        derivative = 2*radial*radial_derivative + 4*stiff + 6*energy_term
        assert dark > 0
        dark_values.append(dark)
        corrections.append(-4*angular**2/dark)
        identity_residuals.append(abs(derivative-8*angular**2))
    assert min(np.diff(dark_values)) > -1e-11
    assert max(identity_residuals) < 1e-9, (harmonic, max(identity_residuals))
    assert min(corrections) < -1e-5 and max(corrections) <= 0

    # An independent finite difference of the predicted density checks the sign and rate.
    difference = -np.gradient(np.log(dark_values), points, edge_order=2)/2
    difference_error = np.max(abs(difference - corrections))
    assert difference_error < 2e-4

    linear = np.array([[0, 1/sqrt(2*STRENGTH)], [-harmonic**2*STRENGTH/sqrt(2*STRENGTH), -4]])
    roots = sorted(np.linalg.eigvals(linear), key=lambda value: (value.real, value.imag))
    expected = [-2 - complex(4 - harmonic**2/2)**0.5, -2 + complex(4 - harmonic**2/2)**0.5]
    predicted = sorted(expected, key=lambda value: (value.real, value.imag))
    assert max(abs(a-b) for a, b in zip(roots, predicted)) < 2e-12
    nh_discriminant = 4 - 3*harmonic
    return {
        "harmonic": harmonic, "displacement": displacement, "angular_drift": drift,
        "hamiltonian_linear_discriminant": 4-harmonic**2/2,
        "selected_single_phase_discriminant_at_negative_m": nh_discriminant,
        "hamiltonian_linear_eigenvalues": [[float(value.real), float(value.imag)] for value in roots],
        "most_negative_w_plus_one": min(corrections),
        "derivative_identity_error": max(identity_residuals),
        "proper_time_equation_of_state_difference_control": float(difference_error),
        "constrained_unconstrained_solution_error": float(np.max(abs(full.y[[0, 2]]-reduced.y))),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    records = [
        evolve(harmonic, offset/harmonic, drift)
        for harmonic in (2, 4, 6)
        for offset, drift in ((.07,.015), (-.07,.018), (.11,-.022))
    ]
    result = {"prefactor": STRENGTH, "mass_term": MASS_TERM, "relational_energy": RELATIONAL_ENERGY,
              "controls": records}
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
