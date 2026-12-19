"""Independent homogeneous Klein–Gordon evolution and field-derivative checks.

Run with Python, NumPy, SciPy and mpmath. All inputs are dimensionless synthetic
examples in one consistent system of natural units. No survey inputs are used.
"""
import json
import math

import mpmath as mp
import numpy as np
from scipy.integrate import solve_ivp


def evolve(offset, amplitude, dust, planck, radiation, velocity_factor, tolerance):
    """Evolve the cosine force with only the initial state taken from the Octic branch."""
    c = 4 * offset
    d = 4 * (amplitude**2 - 9 * offset**2) / (9 * dust)
    start, stop = 0.5, 1.1
    period = planck / math.sqrt(3)
    phi0 = period * math.acos((c - 1.5 * d * start**3 - offset) / amplitude)
    speed0 = math.sqrt(d * start**3) * velocity_factor

    def potential(phi):
        return offset + amplitude * np.cos(phi / period)

    def rhs(log_a, state):
        phi, speed = state
        a = math.exp(log_a)
        total = speed**2 / 2 + potential(phi) + dust / a**3 + radiation / a**4
        hubble = math.sqrt(total / (3 * planck**2))
        return speed / hubble, -3 * speed + amplitude * math.sin(phi / period) / (period * hubble)

    grid = np.linspace(math.log(start), math.log(stop), 81)
    sol = solve_ivp(rhs, (grid[0], grid[-1]), (phi0, speed0), t_eval=grid,
                    method="DOP853", rtol=tolerance, atol=tolerance / 100)
    if not sol.success:
        raise RuntimeError(sol.message)
    density = sol.y[1]**2 / 2 + potential(sol.y[0])
    expected = c - d * np.exp(3 * grid)
    return float(np.max(np.abs(density - expected) / expected))


def inverse_range_by_field_derivatives(c, d, dust, radiation, planck, a):
    """Differentiate V(a) with respect to the reconstructed field three times."""
    def dphi_da(x):
        total = c - d*x**3 + dust/x**3 + radiation/x**4
        return mp.sqrt(d*x**3) / (x * mp.sqrt(total/(3*planck**2)))

    def field_derivative(function):
        return lambda x: mp.diff(function, x) / dphi_da(x)

    potential = lambda x: c - 3*d*x**3/2
    gradient = field_derivative(potential)
    third = field_derivative(field_derivative(gradient))
    return -planck**2 * third(a) / gradient(a)


def main():
    cases = [(1.25, 4.5, 1.5, 1.0), (0.7, 2.4, 2.2, 1.7), (1.0, 3.3, 0.85, 0.8)]
    evolution = []
    for offset, amplitude, dust, planck in cases:
        def run(rad, speed, tol):
            return evolve(offset, amplitude, dust, planck, rad, speed, tol)
        row = dict(offset=offset, amplitude=amplitude, dust=dust, reduced_planck=planck,
                   dust_rtol_1e_9=run(0, 1, 1e-9), dust_rtol_1e_12=run(0, 1, 1e-12),
                   radiation_0p02_residual=run(0.02, 1, 1e-12),
                   speed_times_1p2_residual=run(0, 1.2, 1e-12))
        assert row["dust_rtol_1e_9"] < 1e-7 and row["dust_rtol_1e_12"] < 1e-10
        assert row["radiation_0p02_residual"] > 1e-5 and row["speed_times_1p2_residual"] > 1e-4
        evolution.append(row)

    mp.mp.dps = 60
    checks = 0
    max_error = mp.mpf(0)
    sample = []
    for c0, d0, m0, planck0 in [(5, 1, 2, 1), (3, "0.37", "0.8", "1.6")]:
        c, d, dust, planck = map(mp.mpf, (c0, d0, m0, planck0))
        for radiation in map(mp.mpf, (0, "0.0002", "0.02")):
            for a in map(mp.mpf, ("0.5", "0.7", "0.85", 1)):
                actual = inverse_range_by_field_derivatives(c, d, dust, radiation, planck, a)
                predicted = 3 - 2 * radiation / (3 * d * a**7)
                max_error = max(max_error, abs(actual - predicted))
                checks += 1
                if c0 == 5 and radiation == mp.mpf("0.02") and a in (mp.mpf("0.5"), 1):
                    sample.append(dict(a=float(a), inverse_range_times_planck_squared=float(actual)))
    assert max_error < mp.mpf("1e-45")
    print(json.dumps(dict(
        scope="Synthetic inputs. Relative DOP853 density residuals over 81 scale factors in [0.5, 1.1].",
        evolution=evolution, field_derivative_checks=checks, max_absolute_derivative_error=float(max_error),
        sample_radiation_0p02_C5_D1=sample), indent=2))


if __name__ == "__main__":
    main()
