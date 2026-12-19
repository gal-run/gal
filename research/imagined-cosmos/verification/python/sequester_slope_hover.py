"""Second route for the hovering universes at the border.

The starting field whose universe just reaches a given largest size is found again by bisection, this time in conformal time with the
second-order equation for a and the LSODA integrator, and compared with the main route of sequester_slope_checks.py. A hovering
universe is unstable, so the two routes cannot be compared at one starting field; they are compared at one largest size.
This check was not registered; it was added because the registered second route covers no hovering universe.
"""
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

from scipy.integrate import solve_ivp

from sequester_slope_checks import S6, tuned

ROOT = Path(__file__).resolve().parents[1]
CASES = [(0.01, 2.0), (0.01, 3.0), (0.01, 5.0), (0.008, 3.0), (0.006, 2.0), (10.0**-1.5, 3.0)]


def conformal_universe(sig, xi, size):
    """One universe in conformal time: dict(escaped=True) once a passes `size`, else its largest size, solving cutoff and acceleration."""
    def f(eta, s):
        a, da, x, dx = s[:4]
        return [da, 0.5 - a - a*dx*dx/6 + 2*sig*x*a**3, dx, -2*da/a*dx - 3*sig*a*a, a, a**4, a*a*dx*dx/3, a**4*x]

    def acceleration(eta, s):                       # sign of the proper-time acceleration: a a_eta_eta - a_eta^2
        a, da, x, dx = s[:4]
        return a*(0.5 - a - a*dx*dx/6 + 2*sig*x*a**3) - da*da

    def apex(eta, s):
        return s[1]

    def escape(eta, s):
        return s[0] - size

    def end(eta, s):
        a, da, x, dx = s[:4]
        return ((1/a**3 + abs(sig*x) + 1/a**2)/((dx/a)**2/6) - 1e-9) if da < 0 else 1.0

    apex.direction, escape.terminal, escape.direction, end.terminal = -1, True, 1, True
    e = 1e-3
    a0, x0, dx0 = e*e/4, xi - sig*e**6/288, -sig*e**5/48
    s0 = [a0, math.sqrt(a0 + a0*a0*dx0*dx0/6 + sig*x0*a0**4 - a0*a0), x0, dx0, e**3/12, e**9/2304, sig*sig*e**15/1658880, xi*e**9/2304]
    sol = solve_ivp(f, (e, 1e6), s0, method="LSODA", rtol=1e-12, atol=1e-18, events=[acceleration, apex, escape, end])
    if len(sol.t_events[2]):
        return dict(escaped=True)
    assert sol.status == 1 and len(sol.t_events[1]), (sig, xi)
    top = sol.t_events[1][0]
    crossings = [math.log(s[0]) for eta, s in zip(sol.t_events[0], sol.y_events[0]) if eta < top]
    assert len(crossings) % 2 == 0, crossings
    a, da, x, dx, t, vol, kin, field = sol.y[:, -1]
    p = abs(a*a*dx)
    return dict(a_max=float(sol.y_events[1][0][0]), n_acc=float(sum(crossings[1::2]) - sum(crossings[0::2])), lifetime=float(t),
                ln_rho_star=float(math.log((da/a**2)**2 + 1/a**2) - 3*S6*(kin - 4*sig*field - t)/p))


def at_size(inside, n, key):
    """`key` on the main route's family at ln(largest size) = n, by linear interpolation between its two nearest universes."""
    (n0, v0), (n1, v1) = ((u["n_turn"], u[key]) for u in sorted(inside, key=lambda u: abs(u["n_turn"] - n))[:2])
    return v0 if n0 == n1 else v0 + (v1 - v0)*(n - n0)/(n1 - n0)


def case(job):
    sig, size = job
    xi, inside = tuned(sig, size)
    lo, hi, last = 0.0, max(30.0, 1/sig), None
    for _ in range(64):
        mid = 0.5*(lo + hi)
        if mid in (lo, hi):
            break
        u = conformal_universe(sig, mid, size)
        if "escaped" in u:
            hi = mid
        else:
            lo, last = mid, u
    main = {key: at_size(inside, math.log(last["a_max"]), key) for key in ("ln_rho_star", "n_acc", "lifetime")}
    return dict(sig=sig, size=size, main_x_start=repr(xi), main_a_max=math.exp(inside[-1]["n_turn"]), main_universes=len(inside),
                second=dict(x_start=repr(lo), **last), main_at_the_size_of_the_second=main,
                relative_difference_of_x_start=abs(lo - xi)/xi, difference_of_ln_rho_star=abs(last["ln_rho_star"] - main["ln_rho_star"]),
                difference_of_n_acc=abs(last["n_acc"] - main["n_acc"]), relative_difference_of_lifetime=abs(last["lifetime"]/main["lifetime"] - 1))


def run(workers=6):
    with Pool(workers) as pool:
        rows = pool.map(case, CASES, chunksize=1)
    result = dict(note="Each route finds by bisection the largest starting field whose universe stays below the size. The sizes reached "
                       "differ, and ln_rho_star falls steeply with the size, so the main route is read at the size the second route "
                       "reached, by linear interpolation between its two nearest universes.", cases=rows)
    (ROOT/"results/sequester-slope-hover.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 6)
