"""Verify proper-time growth and mixed-sector stability in the two-mode BC truncation."""

import argparse
import json
from math import atan2, cos, exp, sin, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from sympy import Matrix, cos as sym_cos, diff, discriminant, expand, lambdify, sin as sym_sin, symbols


a, b, coupling_g, coupling_h = symbols("a b g h", real=True)
coefficient_a, coefficient_b, coefficient_c = symbols("A B C", real=True)
angle = symbols("theta", real=True)
bare = coupling_g * a * b**4 + coupling_h * b**5
sextic = coefficient_a * a**2 * b**4 + coefficient_b * a * b**5 + coefficient_c * b**6
direction = {a: sym_cos(angle), b: sym_sin(angle)}
bare_angle = bare.subs(direction)
sextic_angle = sextic.subs(direction)
bare_data = lambdify((angle, coupling_g, coupling_h), (bare_angle, diff(bare_angle, angle)))
sextic_data = lambdify(
    (angle, coefficient_a, coefficient_b, coefficient_c),
    (sextic_angle, diff(sextic_angle, angle), diff(sextic_angle, angle, 2)),
)
m2a, m2b = symbols("m2a m2b", real=True)
quadratic = (m2a*a**2 + m2b*b**2) / 2
mass_angle = quadratic.subs(direction)
mass_data = lambdify((angle, m2a, m2b), (mass_angle, diff(mass_angle, angle)))
hessian = Matrix(2, 2, lambda i, j: diff(bare, (a, b)[i], (a, b)[j]))
assert hessian.det() == -16 * b**6 * coupling_g**2
bare_hessian = lambdify((a, b, coupling_g, coupling_h), hessian)


def integrate_growth(degree, initial, parameters, lower, start=0):
    """Evolve in log radius, with radial and angular clock velocities scaled by radius."""
    def rhs(log_radius, state):
        theta, velocity, angular_velocity = state
        if degree == 5:
            value, slope = bare_data(theta, *parameters)
        else:
            value, slope, _ = sextic_data(theta, *parameters)
        radial_force = degree * value
        angular_force = slope
        for lower_degree, potential, inputs in lower:
            value, slope = potential(theta, *inputs)
            factor = exp((lower_degree - degree) * log_radius)
            radial_force += factor * lower_degree * value
            angular_force += factor * slope
        return [
            angular_velocity / velocity,
            (radial_force + angular_velocity**2 - degree * velocity**2 / 2) / velocity,
            angular_force / velocity - (degree/2 + 1) * angular_velocity,
        ]

    radii = np.linspace(start, start + 24, 121)
    solution = solve_ivp(
        rhs, (radii[0], radii[-1]), initial, t_eval=radii,
        method="DOP853", rtol=1e-10, atol=1e-12, max_step=0.2,
    )
    assert solution.success and solution.y.shape == (3, len(radii))
    theta, velocity, angular_velocity = solution.y
    assert np.min(velocity) > 0
    hubble = (
        (2/3) * np.exp((degree/2 - 3) * radii)
        * (velocity * np.cos(theta) - angular_velocity * np.sin(theta)) / np.cos(theta)**3
    )
    assert np.min(hubble) > 0
    return radii, theta, velocity, angular_velocity, hubble


def bare_controls():
    theta_exact = atan2(2, 1)
    height, slope = bare_data(theta_exact, 1.0, 0.0)
    radial_speed = sqrt(2 * height)
    assert abs(slope) < 1e-14
    radius, theta, speed, _, hubble = integrate_growth(
        5, (theta_exact, radial_speed, 0.0), (1.0, 0.0), ()
    )
    expected = 2 * radial_speed / (3 * cos(theta_exact)**2) * np.exp(-radius / 2)
    agreement = float(np.max(np.abs(hubble / expected - 1)))
    assert agreement < 2e-8, agreement
    _, final_theta, _, _, varied_h = integrate_growth(
        5, (theta_exact + 0.06, radial_speed * 0.91, -0.015), (1.0, 0.0),
        ((2, mass_data, (0.07, -0.11)),),
    )
    assert abs(final_theta[-1] - theta_exact) < 1e-7
    slope = float(np.log(varied_h[-1] / varied_h[-11]) / (radius[-1] - radius[-11]))
    assert abs(slope + 0.5) < 1e-7
    return {
        "exact_b_over_a": 2,
        "exact_clock_exponent": "2/3",
        "exact_proper_time_power": "4/3",
        "maximum_hubble_relative_error": agreement,
        "varied_solution_final_log_hubble_slope_vs_log_radius": slope,
    }


def mixed_direction(A, B, C):
    candidates = np.roots([-4*A, -5*B, 2*A-6*C, B])
    real = [candidate.real for candidate in candidates if abs(candidate.imag) < 1e-10]
    root = max(real, key=lambda t: (A*t*t + B*t + C) / (1+t*t)**3)
    theta = atan2(1, root)
    height, slope, curvature = sextic_data(theta, A, B, C)
    assert height > 0 and abs(slope / height) < 1e-12 and curvature < 0
    return theta, height, curvature


def gaussian_boundary(theta, g, h):
    matrix = bare_hessian(cos(theta), sin(theta), g, h)
    k_plus, k_minus = 1.0, 2.0
    off_diagonal, diagonal = matrix[0, 1], matrix[1, 1]
    positive_root = (
        k_plus * diagonal + sqrt((k_plus * diagonal)**2 + 4 * off_diagonal**2 * k_plus * k_minus)
    ) / (2 * off_diagonal**2)
    radius = positive_root**(1/3)
    scales = np.diag((1/sqrt(k_plus), 1/sqrt(k_minus)))
    eigenvalues = np.linalg.eigvalsh(scales @ matrix @ scales)
    independent_radius = (-1/eigenvalues[0])**(1/3)
    assert abs(radius / independent_radius - 1) < 1e-12
    min_eigenvalue = lambda value: np.min(np.linalg.eigvalsh(np.diag((k_plus, k_minus)) + value**3 * matrix))
    assert min_eigenvalue(0.99 * radius) > 0 > min_eigenvalue(1.01 * radius)
    return radius


def mixed_controls():
    cases = []
    for g, h in ((1.0, 1.0), (1.0, -1.0), (1.0, 0.45), (1.0, 0.0)):
        # Illustration in the sign where the interaction drives growth, with unit bubbles.
        A, B, C = (36*g*g, 120*g*h, 100*h*h + 8*g*g)
        theta, height, angular_curvature = mixed_direction(A, B, C)
        velocity = sqrt(2*height)
        expected = 2 * velocity / (3 * cos(theta)**2)
        angle_errors, hubble_errors = [], []
        for delta, multiplier, drift in ((0.03, 0.92, -0.08), (-0.03, 1.08, 0.08), (0.01, 0.98, 0.07)):
            _, recovered, _, _, hubble = integrate_growth(
                6, (theta + delta, velocity * multiplier, drift), (A, B, C),
                ((5, bare_data, (g, h)), (2, mass_data, (0.2, -0.1))),
            )
            angle_errors.append(abs(recovered[-1] - theta))
            hubble_errors.append(abs(hubble[-1] / expected - 1))
        assert max(angle_errors) < 2e-6
        assert max(hubble_errors) < 2e-6
        rescaled_theta, rescaled_height, _ = mixed_direction(4*A, 4*B, 4*C)
        rescaled_hubble = 2 * sqrt(2*rescaled_height) / (3 * cos(rescaled_theta)**2)
        assert abs((rescaled_hubble / expected)**2 - 4) < 1e-12
        cases.append({
            "g": g, "h": h, "sextic": [A, B, C], "a_over_b": cos(theta)/sin(theta),
            "angular_curvature": angular_curvature, "expected_hubble_unit_clock_and_volume": expected,
            "max_hubble_relative_error": max(hubble_errors), "max_angular_error": max(angle_errors),
            "illustrative_gaussian_instability_radius": gaussian_boundary(theta, g, h),
            "curvature_ratio_on_quadrupling_sextic": (rescaled_hubble / expected)**2,
            "preparations": len(hubble_errors),
        })
    return cases


def symmetric_threshold():
    """Check the mixed stationary direction at and around C=A/3."""
    t = symbols("t")
    profile = (coefficient_a * t**2 + coefficient_c) / (1+t**2)**3
    factor = 2*t*(coefficient_a - 3*coefficient_c - 2*coefficient_a*t**2)
    assert (diff(profile, t) - factor / (1+t**2)**4).cancel() == 0
    theta, _, _ = mixed_direction(36, 0, 8)
    expected = sqrt((36 - 3*8) / 72)
    assert abs(abs(cos(theta)/sin(theta)) - expected) < 1e-12
    assert diff(profile, t, 2).subs({t: 0, coefficient_a: 36, coefficient_c: 12}) == 0
    assert diff(profile, t, 2).subs({t: 0, coefficient_a: 36, coefficient_c: 16}) < 0
    return {"A": 36, "B": 0, "strict_mixed_below_C": 12, "mixed_control_abs_a_over_b": expected}


def spacelike_dominant_control():
    """Resolve the second attractor for the unit-bubble coefficient family."""
    x, h_symbol = symbols("x h")
    polynomial = 6*x**3 + 25*h_symbol*x**2 + (25*h_symbol**2 - 1)*x - 5*h_symbol
    discriminant_polynomial = 15625*h_symbol**6 - 11250*h_symbol**4 - 11975*h_symbol**2 + 24
    assert expand(discriminant(polynomial, x) - discriminant_polynomial) == 0
    assert expand(polynomial.subs(x, -1) + 5 * (5*h_symbol**2 - 4*h_symbol + 1)) == 0
    thresholds = sorted(
        sqrt(root.real) for root in np.roots([15625, -11250, -11975, 24])
        if abs(root.imag) < 1e-12 and root.real > 0
    )
    assert len(thresholds) == 2 and thresholds[0] < 0.1 < 1 < thresholds[1] < 1.3

    h = 1.8
    A, B, C = 36.0, 120*h, 100*h*h + 8
    roots = np.roots([6, 25*h, 25*h*h - 1, -5*h])
    assert np.max(np.abs(roots.imag)) < 1e-12
    root = float(np.min(roots.real))
    assert root < -1
    theta = atan2(1, root)
    height, gradient, curvature = sextic_data(theta, A, B, C)
    assert height > 0 and abs(gradient / height) < 1e-11 and curvature < 0
    velocity = sqrt(2*height)
    predicted = 2 * velocity / (3 * cos(theta)**2)

    errors = []
    for shift in (-0.004, 0.004):
        _, _, _, _, hubble = integrate_growth(
            6, (theta + shift, velocity * 1.02, shift), (A, B, C),
            ((5, bare_data, (1.0, h)), (2, mass_data, (0.2, -0.1))), start=6,
        )
        errors.append(abs(hubble[-1] / predicted - 1))
    assert max(errors) < 2e-6
    return {
        "unit_bubble_h_over_g_thresholds": thresholds,
        "test_h_over_g": h,
        "a_over_b": root,
        "spacelike_to_timelike_squared_amplitude": root**2,
        "max_hubble_relative_error": max(errors),
        "illustrative_gaussian_instability_radius": gaussian_boundary(theta, 1.0, h),
        "preparations": len(errors),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    record = {
        "problem": "two real clock-local modes of the (4,1) and (3,2) Lorentzian Barrett–Crane interaction",
        "bare_pure_spacelike_volume_controls": bare_controls(),
        "local_sextic_mixed_ray_controls": mixed_controls(),
        "gaussian_control_stiffness_at_origin": [1.0, 2.0],
        "symmetric_local_sextic_threshold": symmetric_threshold(),
        "spacelike_dominant_local_ray_control": spacelike_dominant_control(),
        "time_dictionary": "dot(chi) = pi_chi / V, V = v * a**2",
    }
    args.output.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
