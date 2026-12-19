#!/usr/bin/env python3
"""Does a causal boundary with zero flux give Omega_Lambda ~ 0.70?
(Gaztanaga, MNRAS 494, 2766, arXiv:2003.11544, "G20"; MNRAS 502, 436, arXiv:2101.07368, "G21")

Registered in ZERO-ACTION-BOUNDARY-PROTOCOL.md. Units c = H0 = 1, flat space.

    E(a)^2 = Om a^-3 + Or a^-4 + OL,   Om = 1 - OL - Or,
    eta(a) = integral_0^a da / (a^2 E) = integral_0^a g da,   g = (Or + Om a + OL a^4)^(-1/2).

The rule rho_Lambda = <rho_m/2 + rho_r> reads, for a weight w(a), F(a_entry) = N - OL D = 0 with
    N = integral_0^a_entry w (Om a^-3 + 2 Or a^-4) da,   D = integral_0^a_entry 2 w da.
Measures, written as the weight per unit eta, w a^2 E:
    A   eta^2 a^3            the published cone integral, G20 eq. 22
    B   eta^3 a^4            the four-volume inside the cone
    C   a^4                  the four-volume of the comoving ball
    H   eta^2 a^3 (a^2 E^2 eta^2 - 1)        the companion paper's form, arXiv:1911.13199 eq. 25 (item 6, Amendment 4)
    A'  eta^2 a^3 (1 - cos(chi_entry/eta))       G21 eq. 31 as printed
    A'' the same with the factor held at 2 where chi_entry/eta >= pi
All integrals are carried in the variable s = sqrt(a) as one system of ordinary differential equations.

Usage: python3 zero_action_boundary.py <result.json>
"""
import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np
import scipy
from scipy import integrate, optimize

OMEGA_R = 4.2e-5                                    # G20 and G21
A_STAR = 9.2e-4                                     # G20, last scattering
PLANCK_OL = 0.6847                                  # Planck 2018, TT,TE,EE+lowE+lensing
ANGLE_G20, ANGLE_G20_SIGMA = 60.0, 3.0              # G20, read from its figure 3
ANGLE_CG22, ANGLE_CG22_SIGMA = 65.9, 9.2            # Camacho-Quevedo and Gaztanaga, JCAP 04 (2022) 044, eq. 4.2
RTOL, ATOL = 1e-12, 1e-16
S_FLOOR = 0.05                                      # sqrt(a) below which a sign change of N - OL D is not an entry
MEASURES = {"A": (1, 2), "B": (3, 4), "C": (5, 6), "H": (7, 8)}  # indices of N and D in the state vector
NAMES = ("A", "B", "C")                             # the registered measures; (H) belongs to item 6 only
COUNT = {"nfev": 0, "solves": 0, "quad_calls": 0, "quad_err": 0.0}


def rhs_factory(ol, orad):
    om = 1.0 - ol - orad

    def rhs(s, y):
        if s <= 0.0:
            return [0.0 if orad > 0.0 else 2.0 / math.sqrt(om)] + [0.0] * 8
        a = s * s
        a3 = a * a * a
        q = 2.0 / math.sqrt(orad / a + om + ol * a3)          # d eta / d s
        eta = y[0]
        e2 = q * eta * eta
        src_a = om + 2.0 * orad / a
        src_b = om * a + 2.0 * orad
        e2h = e2 * (eta * eta * 4.0 / (q * q * a) - 1.0)      # (H): times a^2 E^2 eta^2 - 1, and a^2 E^2 = 4/(q^2 a)
        return [q, e2 * src_a, e2 * 2.0 * a3, e2 * eta * src_b, e2 * eta * 2.0 * a3 * a, q * src_b, q * 2.0 * a3 * a,
                e2h * src_a, e2h * 2.0 * a3]

    return rhs


def solve(ol, orad, s_end, dense=False, events=None):
    sol = integrate.solve_ivp(rhs_factory(ol, orad), (0.0, s_end), [0.0] * 9, method="DOP853", rtol=RTOL, atol=ATOL,
                              dense_output=dense, events=events)
    if not sol.success:
        raise RuntimeError("integration failed: " + sol.message)
    COUNT["nfev"] += sol.nfev
    COUNT["solves"] += 1
    return sol


def eta_quad(ol, orad, a):
    """eta(a) by adaptive quadrature in s = sqrt(a), independent of the differential equations."""
    om = 1.0 - ol - orad

    def f(s):
        if s <= 0.0:
            return 0.0 if orad > 0.0 else 2.0 / math.sqrt(om)
        return 2.0 / math.sqrt(orad / (s * s) + om + ol * s ** 6)

    top = math.sqrt(a)
    knee = math.sqrt(orad / om) if orad > 0.0 else 0.0
    pts = [knee] if 0.0 < knee < top else None
    val, err = integrate.quad(f, 0.0, top, epsabs=0.0, epsrel=1e-12, limit=400, points=pts)
    COUNT["quad_calls"] += 1
    COUNT["quad_err"] = max(COUNT["quad_err"], abs(err / val))
    return val


def e_squared(ol, orad, a):
    return (1.0 - ol - orad) / a ** 3 + orad / a ** 4 + ol


def entries(ol, orad, names=("A", "B", "C")):
    """Entry point of each measure: the root of N - OL D after its maximum, polished by Newton steps on
    integrations that end exactly at the trial point."""
    rhs = rhs_factory(ol, orad)
    events = []
    for name in names:
        i_n, i_d = MEASURES[name]

        def ev(s, y, i_n=i_n, i_d=i_d):
            return y[i_n] - ol * y[i_d]

        ev.direction = -1.0
        events.append(ev)
    s_end, sol = math.sqrt(3.0), None
    while True:
        sol = solve(ol, orad, s_end, dense=True, events=events)
        # In the first steps every integral is far below ATOL and its sign is not controlled: a sign change there
        # is not an entry. Every entry point lies far above S_FLOOR.
        if all(len(t) > 0 and t[-1] > S_FLOOR for t in sol.t_events):
            break
        s_end *= 2.0
        if s_end > 400.0:
            raise RuntimeError("no entry point below a = 160000 for Omega_Lambda = %r" % ol)
    out = {}
    for name, t_ev in zip(names, sol.t_events):
        i_n, i_d = MEASURES[name]
        s = float(t_ev[-1])
        steps = []
        for _ in range(8):
            y = solve(ol, orad, s).y[:, -1]
            d = rhs(s, y)
            step = float((y[i_n] - ol * y[i_d]) / (d[i_n] - ol * d[i_d]))
            s -= step
            steps.append(abs(step))
            if abs(step) < 1e-13 * s:
                break
        y = solve(ol, orad, s).y[:, -1]
        a = s * s
        out[name] = {"a_entry": a, "chi_entry": float(y[0]), "fraction_at_entry": ol / e_squared(ol, orad, a),
                     "residual_over_N": float((y[i_n] - ol * y[i_d]) / y[i_n]), "last_newton_step": steps[-1],
                     "eta_ode_minus_quad": float(y[0]) - eta_quad(ol, orad, a)}
    return out


def universe(ol, orad, names=("A", "B", "C")):
    chi0 = eta_quad(ol, orad, 1.0)
    chi_cmb = chi0 - eta_quad(ol, orad, A_STAR)
    res = {"omega_lambda": ol, "omega_r": orad, "omega_m": 1.0 - ol - orad, "chi_0": chi0, "chi_cmb": chi_cmb,
           "measures": entries(ol, orad, names)}
    for m in res["measures"].values():
        m["theta_deg"] = math.degrees(m["chi_entry"] / chi_cmb)
    return res


def theta(ol, orad, name):
    return universe(ol, orad, (name,))["measures"][name]["theta_deg"]


def branch(grid, angles):
    """The stretch of the grid around 0.70 on which the angle falls as Omega_Lambda rises."""
    i = j = grid.index(0.7)
    while i > 0 and angles[i - 1] > angles[i]:
        i -= 1
    while j < len(grid) - 1 and angles[j + 1] < angles[j]:
        j += 1
    return grid[i], grid[j], angles[i], angles[j]


def omega_at_angle(angle, name, ends):
    """Omega_Lambda at which the boundary subtends the angle, on the monotone branch through 0.69."""
    lo, hi, t_lo, t_hi = ends
    if not (min(t_lo, t_hi) <= angle <= max(t_lo, t_hi)):
        return {"angle_deg": angle, "omega_lambda": None, "note": "outside the range of the branch, %.4f to %.4f degrees"
                % (min(t_lo, t_hi), max(t_lo, t_hi)), "beyond": "low" if angle > max(t_lo, t_hi) else "high"}
    root = optimize.brentq(lambda ol: theta(ol, OMEGA_R, name) - angle, lo, hi, xtol=1e-12, rtol=1e-13)
    return {"angle_deg": angle, "omega_lambda": root, "theta_check_deg": theta(root, OMEGA_R, name)}


# ---------------------------------------------------------------- G21, eq. 31

def g21_setup(ol, orad):
    """Smooth quantities of one universe: a dense solution for eta and the (A) integrals."""
    return solve(ol, orad, math.sqrt(3.3), dense=True)


def g21_integrals(ol, orad, base, a_entry, a_min):
    """N - OL D for (A') and (A'') at a trial entry point. Below a_min the oscillating factor of (A') is replaced by
    its mean, 1; the returned bound is the largest error this can make."""
    om = 1.0 - ol - orad
    s_e = math.sqrt(a_entry)
    chi = eta_quad(ol, orad, a_entry)

    def rhs(s, y):
        a = s * s
        a3 = a * a * a
        q = 2.0 / math.sqrt(orad / a + om + ol * a3)
        w = q * y[0] * y[0] * (1.0 - math.cos(chi / y[0]))
        return [q, w * (om + 2.0 * orad / a), w * 2.0 * a3]

    def run(s_lo, eta_lo):
        sol = integrate.solve_ivp(rhs, (s_lo, s_e), [eta_lo, 0.0, 0.0], method="DOP853", rtol=1e-11, atol=1e-16)
        if not sol.success:
            raise RuntimeError("integration failed: " + sol.message)
        COUNT["nfev"] += sol.nfev
        COUNT["solves"] += 1
        return float(sol.y[1, -1]), float(sol.y[2, -1])

    # (A'): mean head below a_min, then the printed factor
    s_min = math.sqrt(a_min)
    head = base.sol(s_min)
    n1, d1 = run(s_min, eta_quad(ol, orad, a_min))
    f_printed = (head[1] + n1) - ol * (head[2] + d1)
    bound = abs(head[1]) + ol * abs(head[2])
    # (A''): the cap is the whole sphere where chi/eta >= pi, that is below the point where eta = chi/pi
    target = chi / math.pi
    s_k = optimize.brentq(lambda s: base.sol(s)[0] - target, 0.0, s_e, xtol=1e-15, rtol=1e-15)
    for _ in range(4):
        a_k = s_k * s_k
        s_k -= (eta_quad(ol, orad, a_k) - target) * math.sqrt(orad / a_k + om + ol * a_k ** 3) / 2.0
    full = base.sol(s_k)
    n2, d2 = run(s_k, target)
    f_capped = (2.0 * full[1] + n2) - ol * (2.0 * full[2] + d2)
    scale = head[1] + n1
    return {"printed": f_printed, "capped": f_capped, "bound": bound, "scale": scale, "chi": chi, "a_kink": s_k * s_k}


def g21_roots(ol, orad):
    base = g21_setup(ol, orad)
    grid = [0.30 + 0.01 * i for i in range(271)]
    scan = [g21_integrals(ol, orad, base, a, 1e-4) for a in grid]
    chi0 = eta_quad(ol, orad, 1.0)
    chi_cmb = chi0 - eta_quad(ol, orad, A_STAR)
    out = {"omega_lambda": ol, "chi_0": chi0, "chi_cmb": chi_cmb}
    for key in ("printed", "capped"):
        roots = []
        for i in range(len(grid) - 1):
            f0, f1 = scan[i][key], scan[i + 1][key]
            if f0 == 0.0 or f0 * f1 < 0.0:
                coarse = optimize.brentq(lambda a: g21_integrals(ol, orad, base, a, 1e-4)[key], grid[i], grid[i + 1],
                                         xtol=1e-9, rtol=1e-12)
                fine = bracketed(lambda a: g21_integrals(ol, orad, base, a, 1e-5)[key], coarse)
                at = g21_integrals(ol, orad, base, fine, 1e-5)
                roots.append({"a_entry": fine, "chi_entry": at["chi"], "theta_deg": math.degrees(at["chi"] / chi_cmb),
                              "a_entry_with_head_below_1e-4": coarse, "head_bound_over_scale": at["bound"] / abs(at["scale"]),
                              "a_where_cap_is_full_sphere": at["a_kink"], "direction": "down" if f0 > 0.0 else "up"})
        out[key] = {"roots_between_0.3_and_3": roots, "scan_first": scan[0][key], "scan_last": scan[-1][key]}
    return out


# ---------------------------------------------------------------- run

def within(value, target, tol):
    return bool(abs(value - target) <= tol)


def plain(value):
    """numpy scalars as plain Python values for the result file."""
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(repr(value))


def bracketed(f, centre):
    """Root of f near centre, widening the bracket until the sign changes."""
    for half in (2e-4, 2e-3, 2e-2):
        lo, hi = centre - half, centre + half
        f_lo, f_hi = f(lo), f(hi)
        if f_lo * f_hi < 0.0:
            return optimize.brentq(f, lo, hi, xtol=1e-11, rtol=1e-13)
    raise RuntimeError("no sign change within 0.02 of %r" % centre)


def run(out_path):
    result = {"unit": "COSMOS-ZERO-ACTION-BOUNDARY-20261201",
              "versions": {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__},
              "inputs": {"omega_r": OMEGA_R, "a_star": A_STAR, "planck_omega_lambda": PLANCK_OL,
                         "angle_g20_deg": [ANGLE_G20, ANGLE_G20_SIGMA], "angle_cg22_deg": [ANGLE_CG22, ANGLE_CG22_SIGMA]}}
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")

        # item 1: G20, measure (A)
        item1 = {"with_radiation": [universe(ol, OMEGA_R) for ol in (0.68, 0.69, 0.70)],
                 "without_radiation": universe(0.69, 0.0)}
        mid = item1["with_radiation"][1]
        a_mid, chi_mid = mid["measures"]["A"]["a_entry"], mid["measures"]["A"]["chi_entry"]
        ratio = chi_mid / mid["chi_cmb"]
        item1["precondition_P"] = {"a_entry": a_mid, "a_entry_published": 0.933, "ratio": ratio,
                                   "ratio_published": 3.149 / 3.145,
                                   "holds": within(a_mid, 0.933, 0.01) and within(ratio, 3.149 / 3.145, 0.01)}
        item1["reported_against_0.03"] = {"chi_entry": [chi_mid, 3.149, within(chi_mid, 3.149, 0.03)],
                                          "chi_0": [mid["chi_0"], 3.200, within(mid["chi_0"], 3.200, 0.03)],
                                          "chi_cmb": [mid["chi_cmb"], 3.145, within(mid["chi_cmb"], 3.145, 0.03)]}
        lo, hi = item1["with_radiation"][0]["measures"]["A"], item1["with_radiation"][2]["measures"]["A"]
        item1["half_spread_for_0.01"] = {"a_entry": abs(hi["a_entry"] - lo["a_entry"]) / 2.0,
                                         "chi_entry": abs(hi["chi_entry"] - lo["chi_entry"]) / 2.0}
        norad = item1["without_radiation"]["measures"]["A"]
        item1["statement_without_radiation"] = {"a_entry": norad["a_entry"], "a_entry_published": 0.86,
                                                "chi_entry": norad["chi_entry"], "chi_entry_published": 3.081,
                                                "holds": within(norad["a_entry"], 0.86, 0.01)
                                                and within(norad["chi_entry"], 3.081, 0.03)}
        result["item1_g20"] = item1

        # items 2 and 3: the angle against the fraction, three measures
        grid = [round(0.02 * i, 2) for i in range(1, 50)]
        table, table_h = {name: [] for name in NAMES}, []
        for ol in grid:
            u = universe(ol, OMEGA_R, NAMES + ("H",))
            for name in NAMES:
                table[name].append(u["measures"][name]["theta_deg"])
            table_h.append(u["measures"]["H"]["theta_deg"])
        monotone = {name: all(t1 < t0 for t0, t1 in zip(table[name], table[name][1:])) for name in NAMES}
        tenths = {name: {("%.1f" % ol): table[name][grid.index(ol)] for ol in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)}
                  for name in NAMES}
        angles_a = [57.0, 60.0, 63.0] + [ANGLE_CG22 + k * ANGLE_CG22_SIGMA for k in (-2, -1, 0, 1, 2)]
        ends = {name: branch(grid, table[name]) for name in NAMES}
        inv = {"A": [omega_at_angle(x, "A", ends["A"]) for x in angles_a],
               "B": [omega_at_angle(x, "B", ends["B"]) for x in (ANGLE_G20, ANGLE_CG22)],
               "C": [omega_at_angle(x, "C", ends["C"]) for x in (ANGLE_G20, ANGLE_CG22)]}
        by_angle = {round(r["angle_deg"], 6): r for r in inv["A"]}

        def end(angle):
            r = by_angle[round(angle, 6)]
            return r["omega_lambda"], r.get("beyond")

        i68 = (end(ANGLE_CG22 + ANGLE_CG22_SIGMA), end(ANGLE_CG22 - ANGLE_CG22_SIGMA))
        i95 = (end(ANGLE_CG22 + 2 * ANGLE_CG22_SIGMA), end(ANGLE_CG22 - 2 * ANGLE_CG22_SIGMA))

        def bounds(interval):
            (low, low_b), (high, high_b) = interval
            return (ends["A"][0] if low is None else low, ends["A"][1] if high is None else high, low_b, high_b)

        l68, h68, l68b, h68b = bounds(i68)
        l95, h95, l95b, h95b = bounds(i95)
        planck_in_95 = bool((l95 <= PLANCK_OL or l95b is not None) and (PLANCK_OL <= h95 or h95b is not None))
        half68 = (h68 - l68) / 2.0
        g20_low, g20_high = end(63.0)[0], end(57.0)[0]
        limits = {"with_radiation": {("%.3f" % ol): theta(ol, OMEGA_R, "A") for ol in (0.95, 0.98, 0.99, 0.995)},
                  "without_radiation": {("%.4f" % ol): theta(ol, 0.0, "A") for ol in (0.9, 0.99, 0.999, 0.9999)}}
        # without radiation chi_entry/chi_0 tends to a pure number as Omega_Lambda -> 1, h(x_entry)/h(infinity) with
        # eta = sqrt(a_L/Om) h(a/a_L), a_L^3 = Om/OL, and h(infinity) = Gamma(1/6) Gamma(1/3) / (3 Gamma(1/2))
        h_inf = math.gamma(1.0 / 6.0) * math.gamma(1.0 / 3.0) / (3.0 * math.gamma(0.5))
        bare = item1["without_radiation"]
        stretch = math.sqrt((bare["omega_m"] / bare["omega_lambda"]) ** (1.0 / 3.0) / bare["omega_m"])
        pure_angle = {name: math.degrees(bare["measures"][name]["chi_entry"] / stretch / h_inf) for name in NAMES}
        tenths_bare = {("%.1f" % ol): theta(ol, 0.0, "A") for ol in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)}
        result["item2_angle"] = {"grid": grid, "theta_deg": table, "monotone_decreasing": monotone, "at_tenths": tenths,
                                 "omega_lambda_at_angle": inv["A"], "I68": [l68, h68], "I95": [l95, h95],
                                 "I68_beyond": [l68b, h68b], "I95_beyond": [l95b, h95b], "I68_half_width": half68,
                                 "planck_inside_I95": planck_in_95,
                                 "theta_at_planck_deg": theta(PLANCK_OL, OMEGA_R, "A"),
                                 "g20_reading_57_to_63": [g20_low, g20_high],
                                 "g20_reading_inside_0.6_to_0.8": bool(g20_low is not None and g20_high is not None
                                                                       and 0.6 <= g20_low and g20_high <= 0.8),
                                 "branch_through_0.69": {name: list(ends[name]) for name in NAMES},
                                 "towards_one": limits, "at_tenths_without_radiation": tenths_bare,
                                 "limit_of_chi_entry_over_chi_0_without_radiation_deg": pure_angle}
        pure = {}
        for ol in (0.3, 0.69, 0.9):
            u = universe(ol, 0.0)
            pure["%.2f" % ol] = {name: u["measures"][name]["fraction_at_entry"] for name in NAMES}
        at60 = {name: (inv[name][0] if name != "A" else by_angle[60.0])["omega_lambda"] for name in NAMES}
        at659 = {name: (inv[name][1] if name != "A" else by_angle[round(ANGLE_CG22, 6)])["omega_lambda"] for name in NAMES}
        diff60 = {name: (None if at60[name] is None or at60["A"] is None else at60[name] - at60["A"]) for name in ("B", "C")}
        result["item3_measure"] = {"at_0.69": mid["measures"], "at_0.69_without_radiation": item1["without_radiation"]["measures"],
                                   "omega_lambda_at_60": at60, "omega_lambda_at_65.9": at659,
                                   "difference_from_A_at_60": diff60,
                                   "fraction_at_entry_without_radiation": pure,
                                   "largest_spread_of_pure_numbers": max(
                                       max(pure[k][name] for k in pure) - min(pure[k][name] for k in pure) for name in NAMES)}

        # item 4(b): the comoving ball in closed form
        t_root = optimize.brentq(lambda t: math.sinh(2.0 * t) - 4.0 * t, 0.5, 1.5, xtol=1e-15, rtol=1e-15)
        ball = universe(0.685, 0.0, ("C",))["measures"]["C"]
        a_closed = (0.315 / 0.685) ** (1.0 / 3.0) * math.sinh(t_root) ** (2.0 / 3.0)
        result["item4_ball"] = {"T": t_root, "fraction_at_entry": math.tanh(t_root) ** 2, "lambda_t_squared": 4.0 * t_root ** 2 / 3.0,
                                "measure_C_minus_closed_form": pure["0.69"]["C"] - math.tanh(t_root) ** 2,
                                "entry_at_omega_m_0.315": {"a_entry": ball["a_entry"], "closed_form": a_closed,
                                                           "earlier_unit_collapse_epoch": 0.9273}}

        # item 5: G21
        item5 = {"runs": [g21_roots(ol, OMEGA_R) for ol in (0.6, 0.7, 0.8)]}
        mid5 = item5["runs"][1]
        roots = mid5["printed"]["roots_between_0.3_and_3"]
        if roots:
            best = min(roots, key=lambda r: abs(r["a_entry"] - 1.08))
            item5["reproduced"] = (within(best["a_entry"], 1.08, 0.02) and within(best["chi_entry"], 3.34, 0.03)
                                   and within(mid5["chi_0"], 3.26, 0.03))
            item5["judged_root"] = best
        else:
            item5["reproduced"] = False
            item5["judged_root"] = None
        result["item5_g21"] = item5

        # item 6 (Amendment 4): the companion paper's form of the rule, arXiv:1911.13199 eq. 25, measure (H)
        item6 = {"with_radiation": [universe(ol, OMEGA_R, ("H",)) for ol in (0.68, 0.69, 0.70)],
                 "without_radiation": universe(0.69, 0.0, ("H",)),
                 "at_planck_with_radiation": universe(PLANCK_OL, OMEGA_R, ("A", "H")),
                 "at_planck_without_radiation": universe(PLANCK_OL, 0.0, ("A", "H"))}
        mid_h = item6["with_radiation"][1]["measures"]["H"]
        bare_h = item6["without_radiation"]["measures"]["H"]
        item6["published"] = {"a_entry": 0.85, "chi_entry": 3.034, "chi_0": 3.200, "a_entry_without_radiation": 0.86,
                              "chi_entry_without_radiation": 3.081, "without_the_factor": {"a_entry": 0.94, "chi_entry": 3.138},
                              "theta_deg_at_0.7_and_0.5": [56.0, 62.0], "omega_lambda_from_60_pm_2_deg": [0.6, 0.1]}
        item6["reproduced"] = within(mid_h["a_entry"], 0.85, 0.01) and within(mid_h["chi_entry"], 3.034, 0.03)
        item6["statement_without_radiation_holds"] = (within(bare_h["a_entry"], 0.86, 0.01)
                                                      and within(bare_h["chi_entry"], 3.081, 0.03))
        item6["without_the_factor_minus_published"] = {"a_entry": a_mid - 0.94, "chi_entry": chi_mid - 3.138}
        ends_h = branch(grid, table_h)
        item6["theta_deg_on_the_grid"] = table_h
        item6["monotone_decreasing"] = all(t1 < t0 for t0, t1 in zip(table_h, table_h[1:]))
        item6["branch_through_0.69"] = list(ends_h)
        item6["theta_deg_at_0.5_and_0.7"] = [table_h[grid.index(0.5)], table_h[grid.index(0.7)]]
        item6["omega_lambda_at_angle"] = [omega_at_angle(x, "H", ends_h) for x in (58.0, 60.0, 62.0)]
        item6["fraction_at_entry_without_radiation"] = bare_h["fraction_at_entry"]
        result["item6_companion"] = item6

        # verdict
        if not item1["precondition_P"]["holds"]:
            verdict = "not reproduced"
        elif not planck_in_95:
            verdict = "excluded by the measured angle"
        elif (half68 <= 0.1 and all(diff60[name] is not None and abs(diff60[name]) <= 0.1 for name in ("B", "C"))
              and l68b is None and h68b is None):
            verdict = "predicts the fraction"
        else:
            verdict = "consistent with the measured angle, and not a prediction of the fraction"
        result["verdict"] = verdict
        result["numerics"] = {"rtol": RTOL, "atol": ATOL, "rhs_evaluations": COUNT["nfev"], "integrations": COUNT["solves"],
                              "quadratures": COUNT["quad_calls"], "largest_quadrature_error_estimate": COUNT["quad_err"],
                              "warnings": [str(w.message) for w in caught]}
    Path(out_path).write_text(json.dumps(result, indent=1, default=plain) + "\n")

    for u in item1["with_radiation"] + [item1["without_radiation"]]:
        m = u["measures"]["A"]
        print("G20  Omega_Lambda %.2f  Omega_r %.1e  a_entry %.5f  chi_entry %.5f  chi_0 %.5f  chi_CMB %.5f  theta %.3f deg  fraction at entry %.5f"
              % (u["omega_lambda"], u["omega_r"], m["a_entry"], m["chi_entry"], u["chi_0"], u["chi_cmb"], m["theta_deg"], m["fraction_at_entry"]))
    print("precondition P:", item1["precondition_P"]["holds"], " statement without radiation:", item1["statement_without_radiation"]["holds"])
    print("theta (A) at 0.1 ... 0.9:", " ".join("%.2f" % tenths["A"][k] for k in sorted(tenths["A"])), " monotone:", monotone)
    for r in inv["A"]:
        print("angle %.2f deg -> Omega_Lambda %s" % (r["angle_deg"], "%.5f" % r["omega_lambda"] if r["omega_lambda"] is not None else r["note"]))
    print("theta (A) towards one:", limits, " pure limit of chi_entry/chi_0:", pure_angle)
    print("I68 %.4f to %.4f (half-width %.4f)  I95 %.4f to %.4f  Planck inside I95: %s  theta at Planck %.3f deg"
          % (l68, h68, half68, l95, h95, planck_in_95, result["item2_angle"]["theta_at_planck_deg"]))
    for name in NAMES:
        m = mid["measures"][name]
        print("measure %s at 0.69: a_entry %.5f  chi_entry %.5f  theta %.3f deg  fraction at entry %.5f  Omega_Lambda(60) %s  Omega_Lambda(65.9) %s"
              % (name, m["a_entry"], m["chi_entry"], m["theta_deg"], m["fraction_at_entry"], at60[name], at659[name]))
    print("pure numbers without radiation:", pure["0.69"], " spread", result["item3_measure"]["largest_spread_of_pure_numbers"])
    print("ball: T %.12f  fraction %.12f  Lambda t^2 %.9f  (C) minus closed form %.2e"
          % (t_root, math.tanh(t_root) ** 2, 4.0 * t_root ** 2 / 3.0, result["item4_ball"]["measure_C_minus_closed_form"]))
    for r5 in item5["runs"]:
        for key in ("printed", "capped"):
            print("G21 %s  Omega_Lambda %.1f  chi_0 %.5f  roots:" % (key, r5["omega_lambda"], r5["chi_0"]),
                  [(round(r["a_entry"], 6), round(r["chi_entry"], 5), round(r["theta_deg"], 3)) for r in r5[key]["roots_between_0.3_and_3"]])
    print("G21 reproduced:", item5["reproduced"])
    for u in item6["with_radiation"] + [item6["without_radiation"], item6["at_planck_with_radiation"],
                                         item6["at_planck_without_radiation"]]:
        m = u["measures"]["H"]
        print("companion form (H)  Omega_Lambda %.4f  Omega_r %.1e  a_entry %.5f  chi_entry %.5f  chi_0 %.5f  theta %.3f deg"
              % (u["omega_lambda"], u["omega_r"], m["a_entry"], m["chi_entry"], u["chi_0"], m["theta_deg"]))
    print("companion form reproduced:", item6["reproduced"], " its statement without radiation:",
          item6["statement_without_radiation_holds"], " theta at 0.5 and 0.7:", item6["theta_deg_at_0.5_and_0.7"],
          " Omega_Lambda at 58, 60, 62 deg:", [r["omega_lambda"] for r in item6["omega_lambda_at_angle"]])
    print("verdict:", verdict)
    print("numerics: %d integrations, %d right-hand sides, %d quadratures (largest error estimate %.2g), %d warnings"
          % (COUNT["solves"], COUNT["nfev"], COUNT["quad_calls"], COUNT["quad_err"], len(result["numerics"]["warnings"])))


if __name__ == "__main__":
    run(sys.argv[1])
