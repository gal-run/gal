#!/usr/bin/env python3
"""Independent checks of the diffusion estimate (DIFFUSION-ESTIMATE-PROTOCOL.md, checks 2 to 4).

Nothing is imported from diffusion_estimate.py except, in check 2, the function under test. The thermal integrals
here come from their series, the loss rate from a Monte Carlo of the letter's eq. 2, and the integral of step 5
from an ODE in ln a.

Usage: python3 diffusion_estimate_checks.py <standardmodel.dat> <main result.json> <checks.json>
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import integrate, interpolate, special

M_P = 1.220890e19
LAMBDA_OBS = 3 * 0.6847 * (67.36e3 / 3.0856775814913673e22 / 299792458.0) ** 2 * 1.973269804e-16 ** 2    # GeV^2
# mass in GeV, states, spin, statistics (+1 Fermi-Dirac, -1 Bose-Einstein); the Higgs boson has no spin
FRICTION = [(172.57, 12, 0.5, 1), (4.18, 12, 0.5, 1), (1.27, 12, 0.5, 1), (1.777, 4, 0.5, 1),
            (80.369, 6, 1.0, -1), (91.188, 3, 1.0, -1)]
T_C, T_LOW = 159.5, 1.0


def series(y, sign):
    """(I_trace, I_flux, I_number) from 1/(e^E + sign) = sum_k (-sign)^(k+1) e^(-kE):
    I_trace = sum (y/k) K1(ky),  I_flux = sum (2/k^3)(1 + ky) e^(-ky),  I_number = sum (y^2/k) K2(ky)."""
    k = np.arange(1.0, min(math.ceil(45.0 / y), 60000) + 1.0)
    weight = np.where(k % 2 == 1, 1.0, -1.0) if sign > 0 else np.ones_like(k)
    ky = k * y
    return (float(np.sum(weight * y / k * special.k1(ky))),
            float(np.sum(weight * 2.0 / k ** 3 * (1.0 + ky) * np.exp(-ky))),
            float(np.sum(weight * y * y / k * special.kn(2, ky))))


def massless(sign):
    zeta3 = float(special.zeta(3.0))
    return (math.pi ** 2 / 12.0, 1.5 * zeta3, 1.5 * zeta3) if sign > 0 else (math.pi ** 2 / 6.0, 2.0 * zeta3, 2.0 * zeta3)


def check_thermal():
    """Check 2: the quadrature of the main script against the series."""
    from diffusion_estimate import thermal
    rows, worst = [], 0.0
    for sign in (1, -1):
        for y in (0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0):
            quad_trace, quad_flux = thermal(y, sign)
            ser_trace, ser_flux, _ = series(y, sign)
            d = max(abs(quad_trace / ser_trace - 1.0), abs(quad_flux / ser_flux - 1.0))
            worst = max(worst, d)
            rows.append(dict(statistics=sign, y=y, trace=ser_trace, flux=ser_flux, largest_relative_difference=d))
        quad0 = thermal(0.0, sign)
        d0 = max(abs(quad0[0] / massless(sign)[0] - 1.0), abs(quad0[1] / massless(sign)[1] - 1.0))
        worst = max(worst, d0)
        rows.append(dict(statistics=sign, y=0.0, trace=massless(sign)[0], flux=massless(sign)[1],
                         largest_relative_difference=d0))
    return dict(rows=rows, largest_relative_difference=worst, passed=bool(worst < 1e-9))


def check_loss_rate(samples=1_000_000, seed=20261201):
    """Check 3: Monte Carlo of the letter's eq. 2. A particle of mass m and spin vector s (rest frame, isotropic)
    loses energy at the rate alpha (m^2/m_p^2) |s.xi| R per unit proper time, so (m/E) times that per unit cosmic
    time. In units of alpha m^2 |s| R / m_p^2 the mean over the equilibrium distribution must be <p/E>/2."""
    rng = np.random.default_rng(seed)
    rows, worst_z = [], 0.0
    for sign in (1, -1):
        for y in (0.1, 1.0, 3.0):
            x = np.linspace(0.0, 80.0, 800001)[1:]
            energy = np.sqrt(x * x + y * y)
            density = x * x / (np.exp(energy) + sign)
            cdf = np.cumsum(density)
            p = np.interp(rng.random(samples), cdf / cdf[-1], x)             # |p|/T drawn from the distribution
            E = np.sqrt(p * p + y * y)
            def direction():
                c = rng.uniform(-1.0, 1.0, samples)
                phi = rng.uniform(0.0, 2.0 * math.pi, samples)
                r = np.sqrt(1.0 - c * c)
                return np.stack([r * np.cos(phi), r * np.sin(phi), c], axis=1)
            p_hat, s_rest = direction(), direction()                         # unit momentum, unit rest-frame spin
            gamma, along = E / y, np.sum(p_hat * s_rest, axis=1)
            s0 = (p / y) * along                                             # time component after the boost
            s_vec = s_rest + ((gamma - 1.0) * along)[:, None] * p_hat
            u0, u_vec = gamma, (p / y)[:, None] * p_hat
            orthogonal = float(np.max(np.abs(-s0 * u0 + np.sum(s_vec * u_vec, axis=1)) / gamma ** 2))
            length = float(np.max(np.abs(-s0 * s0 + np.sum(s_vec * s_vec, axis=1) - 1.0) / gamma ** 2))
            rate = (y / E) * np.abs(s0)                                      # loss per unit cosmic time
            mean, error = float(np.mean(rate)), float(np.std(rate, ddof=1) / math.sqrt(samples))
            _, flux, number = series(y, sign)
            expected = 0.5 * flux / number
            z = (mean - expected) / error
            worst_z = max(worst_z, abs(z))
            rows.append(dict(statistics=sign, y=y, monte_carlo=mean, standard_error=error, normalized_expression=expected,
                             standard_errors_away=z,
                             standard_errors_away_from_4pi_times_it=(mean - 4.0 * math.pi * expected) / error,
                             spin_orthogonal_to_velocity=orthogonal, spin_length=length))
    return dict(samples=samples, seed=seed, rows=rows, largest_standard_errors_away=worst_z,
                passed=bool(worst_z < 4.0 and all(r["spin_orthogonal_to_velocity"] < 1e-9 and r["spin_length"] < 1e-9
                                                  for r in rows)))


def check_ode(table_path, main):
    """Check 4: step 5 again, as d(Lambda)/d(ln a) with dT/d(ln a) = -3 c_s^2 T, thermal factors from the series."""
    rows = np.array([[float(v) for v in line.split()] for line in Path(table_path).read_text().splitlines()
                     if line.strip() and not line.startswith("#")])
    T_tab, delta_tab, eps_tab, cs2_tab = rows[:, 0] / 1000.0, rows[:, 2] - 3.0 * rows[:, 1], rows[:, 2], rows[:, 6]
    grid = np.exp(np.linspace(math.log(1e-3), math.log(250.0), 900))
    splines = {}
    for sign in (1, -1):
        flux = np.array([series(y, sign)[1] for y in grid])
        # log of the flux integral against y: smooth, and linear in y at large y
        splines[sign] = (interpolate.CubicSpline(np.concatenate([[0.0], grid]),
                                                 np.log(np.concatenate([[massless(sign)[1]], flux]))))

    def flux(y, sign):
        return math.exp(float(splines[sign](y)))

    def rhs(n, state):
        T = state[0]
        f2 = max(0.0, 1.0 - (T / T_C) ** 2)
        k_sum = sum(spin * g * m * m * f2 * flux(m * math.sqrt(f2) / T, sign) for m, g, spin, sign in FRICTION)
        delta, eps, cs2 = (float(np.interp(T, T_tab, tab)) for tab in (delta_tab, eps_tab, cs2_tab))
        curvature = 8.0 * math.pi * delta * T ** 4 / M_P ** 2                    # R = 8 pi G (e - 3p)
        lost = curvature / M_P ** 2 * T ** 3 * k_sum / (4.0 * math.pi ** 2)      # (R/m_p^2) K, spin average 1/2
        hubble = math.sqrt(8.0 * math.pi * eps / 3.0) * T * T / M_P
        return [-3.0 * cs2 * T, 8.0 * math.pi / M_P ** 2 * lost / hubble / LAMBDA_OBS]

    stop = lambda n, state: state[0] - T_LOW
    stop.terminal = True
    sol = integrate.solve_ivp(rhs, (0.0, 20.0), [T_C, 0.0], method="DOP853", rtol=1e-11, atol=[1e-12, 1e-9],
                              max_step=1e-3, events=stop)
    assert sol.status == 1, sol.message
    value = float(sol.y[1, -1])
    reference = main["steps"][5]["lambda_over_alpha_lambda_obs"]
    return dict(ode=value, quadrature=reference, relative_difference=abs(value / reference - 1.0),
                steps_taken=int(sol.t.size), passed=bool(abs(value / reference - 1.0) < 1e-6))


def run(table_path, main_path, out_path):
    main = json.loads(Path(main_path).read_text())
    result = dict(thermal=check_thermal(), loss_rate=check_loss_rate(), ode=check_ode(table_path, main))
    result["all_passed"] = all(result[k]["passed"] for k in ("thermal", "loss_rate", "ode"))
    Path(out_path).write_text(json.dumps(result, indent=1) + "\n")
    print("thermal: largest relative difference %.3g, passed %s" % (
        result["thermal"]["largest_relative_difference"], result["thermal"]["passed"]))
    print("loss rate: largest distance %.2f standard errors from the normalized average (from 4 pi times it: %.0f), "
          "passed %s" % (result["loss_rate"]["largest_standard_errors_away"],
                         max(r["standard_errors_away_from_4pi_times_it"] for r in result["loss_rate"]["rows"]),
                         result["loss_rate"]["passed"]))
    print("ode: %.9g against %.9g, relative difference %.3g, passed %s" % (
        result["ode"]["ode"], result["ode"]["quadrature"], result["ode"]["relative_difference"], result["ode"]["passed"]))
    print("all passed:", result["all_passed"])
    return 0 if result["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(run(sys.argv[1], sys.argv[2], sys.argv[3]))
