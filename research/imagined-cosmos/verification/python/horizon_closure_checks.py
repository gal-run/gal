"""Independent checks of whether the Li-Miao horizon model fixes the expansion rate. No expression is copied from the Lean module.

1. SymPy: the first integral's derivative, the scaling symmetry and the exact de Sitter solution, from the optical equation.
2. SciPy: with no external vacuum (flat), impose the past boundary condition (the radiation constant at a = 0) and list every horizon
   length that meets it on the registered grid; report the present deceleration and the future behaviour of each solution.
"""
import json
from pathlib import Path

import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
OMEGA_R = 9.0e-5
# Near the edge of the bang region the scale factor dips below zero and comes back within a ray distance of about 4 sqrt(OMEGA_R)/m
# (0.042 at m = 0.9). A larger step can jump over both crossings and miss the bang, as the first run of this file did.
MAX_STEP = 0.005
GAMMAS = [0.3, 0.5, 0.7, 1.0, 1.5]
OMEGAS = [round(0.1*i, 1) for i in range(1, 10)]


def symbolic():
    chi, R, m, k, b, g, s, H = sp.symbols("chi R m k b g s H", positive=True)
    a = sp.Function("a")
    u = chi + R
    rhs = lambda f, mm, kk, bb, uu: mm/2 + 2*bb*f**3 - kk*f + g*f/uu**2
    # 1. the first integral, with a'' replaced by the equation
    f = a(chi)
    r = sp.diff(f, chi)**2 - (m*f + b*f**4 - k*f**2 + g*f**2/u**2)
    dr = sp.diff(r, chi).subs(sp.Derivative(f, (chi, 2)), rhs(f, m, k, b, u))
    first = sp.simplify(dr - 2*g*f**2/u**3)
    # 2. scaling: A(chi) = a(chi/s) with (m, k, b, R) -> (m/s^2, k/s^2, b/s^2, s R)
    y = sp.symbols("y", positive=True)
    A2 = sp.diff(a(y), (y, 2)).subs(sp.Derivative(a(y), (y, 2)), rhs(a(y), m, k, b, y + R))/s**2   # d2/dchi2 of a(chi/s) at y = chi/s
    scaled = sp.simplify(A2 - rhs(a(y), m/s**2, k/s**2, b/s**2, s*y + s*R))
    # 3. de Sitter: a = 1/(H u), no dust or curvature
    ds = 1/(H*u)
    condition = sp.factor(sp.simplify((sp.diff(ds, (chi, 2)) - rhs(ds, 0, 0, b, u))*H**3*u**3))
    constant = sp.simplify((sp.diff(ds, chi)**2 - (b*ds**4 + g*ds**2/u**2)).subs(b, (2-g)*H**2/2)*u**4)
    assert first == 0 and scaled == 0
    assert sp.simplify(condition - ((2-g)*H**2 - 2*b)) == 0 and sp.simplify(constant + g/(2*H**2)) == 0
    return dict(first_integral_residual=str(first), scaling_residual=str(scaled), de_sitter_condition=str(condition) + " = 0",
                de_sitter_constant_times_u4=str(constant))


def bang(gamma, m, u0, method="DOP853"):
    """Integrate into the past from a = 1, a' = -1 (H0 = 1). Returns a'^2 where a reaches zero, or None when it never does."""
    def rhs(chi, y):
        return [y[1], m/2 + gamma*y[0]/(chi + u0)**2]
    hit = lambda chi, y: y[0]
    hit.terminal, hit.direction = True, -1
    turn = lambda chi, y: y[1]
    turn.terminal, turn.direction = True, 1
    sol = solve_ivp(rhs, [0, 400], [1.0, -1.0], method=method, rtol=1e-11, atol=1e-13, events=[hit, turn], max_step=MAX_STEP)
    if sol.t_events[0].size:
        return float(sol.y_events[0][0][1]**2)
    return None


def signed(gamma, m, u0):
    """a'^2 at the bang minus the target, continued through the edge of the bang region: a universe that turns around before
    a = 0 (no bang) counts as below the target by its smallest scale factor. Both branches tend to -OMEGA_R at the edge."""
    def rhs(chi, y):
        return [y[1], m/2 + gamma*y[0]/(chi + u0)**2]
    hit = lambda chi, y: y[0]
    hit.terminal, hit.direction = True, -1
    turn = lambda chi, y: y[1]
    turn.terminal, turn.direction = True, 1
    sol = solve_ivp(rhs, [0, 400], [1.0, -1.0], method="DOP853", rtol=1e-11, atol=1e-13, events=[hit, turn], max_step=MAX_STEP)
    if sol.t_events[0].size:
        return float(sol.y_events[0][0][1]**2) - OMEGA_R
    if sol.t_events[1].size:
        return -OMEGA_R - float(sol.y_events[1][0][0])
    raise RuntimeError("neither a bang nor a turnaround within the integration range")


def future(gamma, m, u0):
    """Integrate toward the future (u decreasing). True when a stays finite down to u = 1e-4 u0 and follows the horizon power law there."""
    p = (1 - np.sqrt(1 + 4*gamma))/2
    def rhs(t, y):   # t = log(u0/u), so u = u0 exp(-t); a' = da/dchi
        u = u0*np.exp(-t)
        return [-u*y[1], -u*(m/2 + gamma*y[0]/u**2)]
    sol = solve_ivp(rhs, [0, np.log(1e4)], [1.0, -1.0], method="Radau", rtol=1e-10, atol=1e-12, dense_output=True)
    if not sol.success or not np.all(np.isfinite(sol.y[0])):
        return dict(finite=False)
    a3, a4 = sol.sol(np.log(1e3))[0], sol.sol(np.log(1e4))[0]
    slope = float(np.log(a4/a3)/np.log(1e-1))   # d log a / d log u between u0/1e3 and u0/1e4
    return dict(finite=True, a_at_u0_over_1e4=float(a4), log_slope=slope, horizon_exponent=float(p), follows_power_law=bool(abs(slope - p) < 0.02))


def point(args):
    gamma, m = args
    starts = np.logspace(np.log10(0.05), np.log10(50), 400)
    values = [bang(gamma, m, u) for u in starts]
    f = [signed(gamma, m, u) for u in starts]
    roots = []
    for i in range(len(starts) - 1):
        if f[i]*f[i+1] < 0:
            roots.append(brentq(lambda u: signed(gamma, m, u), starts[i], starts[i+1], xtol=1e-14, rtol=1e-13))
    solutions = [dict(u0=float(u0), bang_constant=bang(gamma, m, u0), bang_constant_second_integrator=bang(gamma, m, u0, method="LSODA"),
                      q0=float(1 - m/2 - gamma/u0**2), radiation_constant_today=float(1 - m - gamma/u0**2),
                      horizon_fraction_today=float(gamma/u0**2), future=future(gamma, m, u0)) for u0 in roots]
    bangs = [v for v in values if v is not None]
    return dict(gamma=gamma, omega_m=m, starts_with_a_bang=len(bangs), smallest_bang_constant_on_the_starts=min(bangs) if bangs else None,
                largest_bang_constant_on_the_starts=max(bangs) if bangs else None, solutions=solutions)


def grid():
    from multiprocessing import Pool
    with Pool(15) as pool:   # the 45 grid points are independent; the order of the results is the order of the grid
        rows = pool.map(point, [(gamma, m) for gamma in GAMMAS for m in OMEGAS])
    cross = [dict(gamma=r["gamma"], omega_m=r["omega_m"], u0=s_["u0"], dop853=s_["bang_constant"], lsoda=s_["bang_constant_second_integrator"])
             for r in rows for s_ in r["solutions"]][:5]
    worst = max((abs(s_["bang_constant"] - OMEGA_R) for r in rows for s_ in r["solutions"]), default=None)
    worst_second = max((abs(s_["bang_constant_second_integrator"] - OMEGA_R) for r in rows for s_ in r["solutions"]), default=None)
    assert worst is not None and worst < 1e-9 and worst_second < 1e-7
    summary = {}
    for gamma in GAMMAS:
        mine = [r for r in rows if r["gamma"] == gamma]
        with_solution = [r for r in mine if r["solutions"]]
        q = [s["q0"] for r in with_solution for s in r["solutions"]]
        summary[str(gamma)] = dict(grid_points_with_a_solution=len(with_solution), most_solutions_at_one_point=max((len(r["solutions"]) for r in mine), default=0),
                                   q0_min=min(q) if q else None, q0_max=max(q) if q else None, q0_range=(max(q) - min(q)) if q else None,
                                   accelerating_solutions=int(sum(v < 0 for v in q)),
                                   all_futures_follow_the_horizon_power_law=bool(all(s["future"].get("follows_power_law") for r in with_solution for s in r["solutions"])))
    return dict(omega_r=OMEGA_R, units="H0 = 1, a0 = 1, flat, no external vacuum", max_step=MAX_STEP, rows=rows, summary=summary,
                integrator_cross_check=cross, worst_bang_constant_error=worst, worst_bang_constant_error_second_integrator=worst_second)


def run():
    result = dict(symbolic=symbolic(), boundary_value_problem=grid(),
                  scope="Homogeneous Li-Miao optical equation. No observational data are used.")
    (ROOT/"results/horizon-closure.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(dict(symbolic=result["symbolic"], summary=result["boundary_value_problem"]["summary"],
                          cross=result["boundary_value_problem"]["integrator_cross_check"]), indent=1))


if __name__ == "__main__":
    run()
