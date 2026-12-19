#!/usr/bin/env python3
"""Independent checks of the Planck-mass-variation unit (PLANCK-MASS-VARIATION-PROTOCOL.md, checks 1 to 3).

Nothing is imported from planck_mass_variation.py. Check 1 integrates the second-order equation of motion and
compares the constraint integral computed from the metric form of the Ricci scalar with the trace form. Check 2
integrates the letter's own equation for y (its eq. 11). Check 3 repeats the near-critical cells with mpmath.

Usage: python3 planck_mass_variation_checks.py <main result.json> <checks.json>
"""
import json
import math
import sys
from pathlib import Path

import mpmath as mp
import numpy as np
from scipy import integrate, optimize

B_S = 0.5 ** (1.0 / 3.0)
KAPPA_C = 3.0 * B_S ** 2


# ---------------------------------------------------------------- check 1: metric form against trace form

def constraint_forms(label, k, lam, t_stop=None, a_start=1e-4, samples=400001, C=1.0):
    """Integrate a'' = -C/(2 a^2) + lam a/3 from just after the bang, where a' follows from the first-order
    equation, either to the time t_stop or until a returns to a_start. With u = a^(3/2), the metric form is
        a^3 R = 6 (a^2 a'' + a a'^2 + k a) = 4 u u'' + (4/3) u'^2 + 6 k u^(2/3),
    and u'' is taken from the integrated solution by finite differences, not from the equation. The trace form is
    a^3 R = 4 lam a^3 + 3C. Both give the constraint integrand after subtracting 2 lam a^3."""
    v_start = math.sqrt(C / a_start - k + lam * a_start ** 2 / 3.0)
    t_start = 2.0 / 3.0 * a_start ** 1.5 / math.sqrt(C)          # leading order; the correction is of order k a_start

    def rhs(_t, s):
        return [s[1], -C / (2.0 * s[0] ** 2) + lam * s[0] / 3.0]

    def back(_t, s):
        return s[0] - a_start
    back.terminal, back.direction = True, -1.0
    if t_stop is None:
        sol = integrate.solve_ivp(rhs, (t_start, 1e3), [a_start, v_start], method="DOP853", rtol=1e-12, atol=1e-15,
                                  dense_output=True, events=back)
        assert sol.status == 1, label
        t_end, caps = float(sol.t_events[0][0]), 2
    else:
        sol = integrate.solve_ivp(rhs, (t_start, t_stop), [a_start, v_start], method="DOP853", rtol=1e-12,
                                  atol=1e-15, dense_output=True)
        assert sol.status == 0, label
        t_end, caps = t_stop, 1
    t = np.linspace(t_start, t_end, samples)
    a, v = sol.sol(t)
    u, du = a ** 1.5, 1.5 * np.sqrt(a) * v
    ddu = np.gradient(du, t, edge_order=2)
    volume = integrate.simpson(a ** 3, x=t)
    matter = 3.0 * C * (t_end - t_start) + caps * 3.0 * C * t_start          # integral of rho a^3 / M^2
    metric = integrate.simpson(4.0 * u * ddu + 4.0 / 3.0 * du ** 2 + 6.0 * k * u ** (2.0 / 3.0), x=t) \
        - 2.0 * lam * volume + caps * 3.0 * C * t_start
    parts = 4.0 * (u[-1] * du[-1] - u[0] * du[0]) - 8.0 / 3.0 * integrate.simpson(du ** 2, x=t) \
        + 6.0 * k * integrate.simpson(a, x=t) - 2.0 * lam * volume + caps * 3.0 * C * t_start
    trace = 2.0 * lam * volume + matter
    curvature = 4.0 * k * (integrate.simpson(a, x=t) + caps * 0.6 * a_start * t_start)
    return dict(case=label, k=k, Lambda=lam, t_end=t_end, steps_taken=int(sol.t.size),
                metric_form_over_matter=metric / matter, by_parts_over_matter=parts / matter,
                trace_form_over_matter=trace / matter, four_k_integral_of_a_over_matter=curvature / matter,
                metric_minus_trace_over_matter=(metric - trace) / matter,
                by_parts_minus_trace_over_matter=(parts - trace) / matter)


def check_constraint():
    today = 2.0 / 3.0 * math.atanh(math.sqrt(0.685))
    rows = [constraint_forms("flat background, Lambda > 0, up to today", 0.0, 3.0, t_stop=today),
            constraint_forms("flat dust, Lambda < 0, whole history", 0.0, -3.0),
            constraint_forms("closed dust, Lambda < 0, whole history", 1.0, -3.0),
            constraint_forms("near-critical cell, Lambda > 0, whole history", KAPPA_C + 1e-3, 3.0)]
    tol = 1e-6
    agree = all(abs(r["metric_minus_trace_over_matter"]) < tol for r in rows)
    flat_vanishes = abs(rows[1]["metric_form_over_matter"]) < tol and abs(rows[1]["trace_form_over_matter"]) < tol
    closed_matches = abs(rows[2]["metric_form_over_matter"] - rows[2]["four_k_integral_of_a_over_matter"]) < tol
    return dict(rows=rows, tolerance=tol, metric_and_trace_forms_agree=bool(agree),
                flat_dust_integral_vanishes=bool(flat_vanishes),
                closed_dust_integral_is_four_k_integral_of_a=bool(closed_matches),
                positive_for_positive_lambda=bool(rows[0]["trace_form_over_matter"] > 0
                                                  and rows[3]["trace_form_over_matter"] > 0),
                passed=bool(agree and flat_vanishes and closed_matches))


# ---------------------------------------------------------------- check 2: the letter's eq. 11

def eq11(delta_i, a_i=1e-3, n_max=30.0, stop_at_y=None):
    """y'' + (2 + H'/H) y' + (1/2) Omega_m(a) (y^-3 - 1) y = 0 in N = ln a, a in units of its value at equality,
    with y = 1 - delta_i/3, y' = -delta_i/3 at a_i. Also carried: the time t and J = integral of a^3 y^3 dt.
    Stops at the turn (y' + y = 0) unless stop_at_y is given; then it stops where y falls to that value."""
    def rhs(n, s):
        a3 = math.exp(3.0 * n)
        om = 1.0 / (1.0 + a3)
        hubble = math.sqrt(1.0 + 1.0 / a3)
        y, dy = s[0], s[1]
        return [dy, -(2.0 - 1.5 * om) * dy - 0.5 * om * (y ** -3 - 1.0) * y, 1.0 / hubble, a3 * y ** 3 / hubble]

    if stop_at_y is None:
        def event(_n, s):
            return s[0] + s[1]
    else:
        def event(_n, s):
            return s[0] - stop_at_y
    event.terminal, event.direction = True, -1.0
    t_i = 2.0 / 3.0 * math.asinh(a_i ** 1.5)
    start = [1.0 - delta_i / 3.0, -delta_i / 3.0, t_i, 0.75 * t_i ** 3]
    return integrate.solve_ivp(rhs, (math.log(a_i), n_max), start, method="DOP853", rtol=1e-12, atol=1e-14,
                               events=event)


def omega_at_half(delta_i):
    sol = eq11(delta_i, stop_at_y=0.5)
    assert sol.status == 1
    a3 = math.exp(3.0 * sol.t_events[0][0])
    return a3 / (1.0 + a3), float(sol.y_events[0][0][2])


def check_eq11(main):
    a_i = 1e-3
    lo, hi = 0.5 * 0.6 * KAPPA_C * a_i, 2.0 * 0.6 * KAPPA_C * a_i       # around the linear estimate 3 kappa a/5
    assert eq11(lo).status == 0 and eq11(hi).status == 1
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mid == lo or mid == hi:
            break
        if eq11(mid).status == 1:                   # it turns: above critical
            hi = mid
        else:
            lo = mid
    omega, t0 = omega_at_half(lo)
    reference = main["item3_omega_lambda"]["letter"]["omega_lambda"]

    # Added check, not in the registration: the precursor's number by the same route.
    def lifetime_ratio(delta_i):
        up = eq11(delta_i)
        assert up.status == 1
        t_turn = float(up.y_events[0][0][2])
        return t_turn / float(up.y_events[0][0][3]), t_turn
    scale = optimize.brentq(lambda s: lifetime_ratio(hi * s)[0] - 4.0, 1.0 + 1e-7, 1.5, xtol=1e-15, rtol=1e-14)
    delta_4 = hi * scale
    ratio_4, t_turn_4 = lifetime_ratio(delta_4)
    omega_p, t0_p = omega_at_half(delta_4)
    main_p = main["item3_omega_lambda"]["precursor"]
    tol = 5e-4
    return dict(a_i=a_i, critical_delta_i=lo, bisection_width=hi - lo, linear_estimate=0.6 * KAPPA_C * a_i,
                omega_lambda=omega, time=t0, main=reference, difference=omega - reference, tolerance=tol,
                added_precursor=dict(delta_i=delta_4, ratio=ratio_4, omega_lambda=omega_p,
                                     t_max_over_t0=2.0 * t_turn_4 / t0_p, main=main_p["omega_lambda"],
                                     difference=omega_p - main_p["omega_lambda"],
                                     difference_t_max_over_t0=2.0 * t_turn_4 / t0_p - main_p["t_max_over_t0"]),
                passed=bool(abs(omega - reference) < tol))


# ---------------------------------------------------------------- check 3: near-critical cells with mpmath

def mp_cell(dk):
    """t_turn and the integral of b^3 dt from the polynomial 1 - kappa b + b^3 itself, with b = b_t - s^2. About the
    turn the polynomial is exactly s^2 (slope + 3 b_t s^2 - s^4), slope = kappa - 3 b_t^2, so that
    dt = 2 sqrt(b / (slope + 3 b_t s^2 - s^4)) ds has no 0/0 at s = 0."""
    kappa = 3 * mp.mpf(1) / mp.mpf(2) ** (mp.mpf(2) / 3) + dk

    def cubic(b):
        return 1 - kappa * b + b ** 3
    bs = mp.mpf(1) / mp.mpf(2) ** (mp.mpf(1) / 3)
    bt = mp.findroot(cubic, bs - mp.sqrt(dk / 3))
    assert 0 < bt < bs and abs(cubic(bt)) < mp.mpf(10) ** (-mp.mp.dps + 20)
    width = mp.sqrt(2 * (bs - bt))                  # the integrand turns over near s^2 = b_2 - b_t
    points, s = [mp.sqrt(bt)], mp.mpf(1) / 10
    while s > width / 100:
        if s < points[-1]:
            points.append(s)
        s /= 10
    points.append(mp.mpf(0))
    points.reverse()

    slope, top = kappa - 3 * bt ** 2, mp.sqrt(bt)

    def radius(s):
        return (top - s) * (top + s)

    def dt(s):
        s2 = s * s
        return 2 * mp.sqrt(radius(s) / (slope + 3 * bt * s2 - s2 * s2))
    t_turn = mp.quad(dt, points)
    cube = mp.quad(lambda s: radius(s) ** 3 * dt(s), points)
    return t_turn, cube


def check_mpmath(main):
    mp.mp.dps = 120
    limit = 4 * mp.quad(lambda r: (1 + r ** 2 + r ** 4) * r ** 2 / mp.sqrt(r ** 2 + 2), [0, 1])
    rows, worst = [], 0.0
    reference = {round(-math.log10(r["kappa_minus_critical"])): r for r in main["item2_cells"]["rows"]}
    for exponent in (2, 4, 6, 8, 10, 12, 20, 30, 40, 50, 60):
        t_turn, cube = mp_cell(mp.mpf(10) ** -exponent)
        ratio = t_turn / cube
        row = dict(kappa_minus_critical="1e-%d" % exponent, t_turn=float(t_turn), ratio_minus_2=float(ratio - 2),
                   ratio_minus_2_times_t_turn=float((ratio - 2) * t_turn),
                   four_times_deficit=float(4 * (t_turn / 2 - cube)))
        if exponent in reference:
            row["relative_difference_from_main"] = abs(float(ratio - 2) / reference[exponent]["ratio_minus_2"] - 1.0)
            worst = max(worst, row["relative_difference_from_main"])
        rows.append(row)
    tol = 1e-8
    return dict(digits=mp.mp.dps, rows=rows, limit_of_ratio_minus_2_times_t_turn=float(limit),
                main_limit=main["item2_cells"]["limit_of_ratio_minus_2_times_t_turn"],
                all_ratios_exceed_2=bool(all(r["ratio_minus_2"] > 0 for r in rows)),
                ratio_minus_2_falls_monotonically=bool(all(rows[i + 1]["ratio_minus_2"] < rows[i]["ratio_minus_2"]
                                                           for i in range(len(rows) - 1))),
                largest_relative_difference_from_main=worst, tolerance=tol,
                passed=bool(worst < tol and all(r["ratio_minus_2"] > 0 for r in rows)
                            and abs(float(limit) / main["item2_cells"]["limit_of_ratio_minus_2_times_t_turn"] - 1) < 1e-10))


def run(main_path, out_path):
    main = json.loads(Path(main_path).read_text())
    result = dict(constraint=check_constraint())
    Path(out_path).write_text(json.dumps(result, indent=1) + "\n")
    result["eq11"] = check_eq11(main)
    Path(out_path).write_text(json.dumps(result, indent=1) + "\n")
    result["mpmath"] = check_mpmath(main)
    result["all_passed"] = all(result[k]["passed"] for k in ("constraint", "eq11", "mpmath"))
    Path(out_path).write_text(json.dumps(result, indent=1) + "\n")
    for r in result["constraint"]["rows"]:
        print("constraint  %-48s metric %+.9f  trace %+.9f  difference %.2e  (by parts %.2e)" % (
            r["case"], r["metric_form_over_matter"], r["trace_form_over_matter"],
            r["metric_minus_trace_over_matter"], r["by_parts_minus_trace_over_matter"]))
    print("constraint: passed", result["constraint"]["passed"])
    e = result["eq11"]
    print("eq. 11: critical delta_i %.12g, Omega_Lambda %.9f against %.9f, difference %.2e, passed %s" % (
        e["critical_delta_i"], e["omega_lambda"], e["main"], e["difference"], e["passed"]))
    p = e["added_precursor"]
    print("eq. 11, precursor (added): Omega_Lambda %.9f against %.9f, t_max/t0 %.6f" % (
        p["omega_lambda"], p["main"], p["t_max_over_t0"]))
    m = result["mpmath"]
    for r in m["rows"]:
        print("mpmath  kappa - kappa_c = %s  t_turn %.6f  ratio - 2 = %.9e  (ratio - 2) t_turn = %.6f" % (
            r["kappa_minus_critical"], r["t_turn"], r["ratio_minus_2"], r["ratio_minus_2_times_t_turn"]))
    print("mpmath: limit %.12f, largest relative difference from the main run %.2e, passed %s" % (
        m["limit_of_ratio_minus_2_times_t_turn"], m["largest_relative_difference_from_main"], m["passed"]))
    print("all passed:", result["all_passed"])
    return 0 if result["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(run(sys.argv[1], sys.argv[2]))
