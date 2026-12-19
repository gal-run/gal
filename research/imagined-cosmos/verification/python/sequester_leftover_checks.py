"""Independent checks of the leftover that sequestering forces with ordinary matter. Nothing is copied from the Lean module.

Closed universe with dust, radiation and leftover -lam, normalized at the turning point: s = a/a_max, beta = lam/rho_m and
r = rho_r/rho_m there. The constraint lam = <rho_m>/4 becomes beta = 1/(4 J), J the time average of s^3.
Route 1: quadrature after s = sin^2(phi). Route 2: the Friedmann equation integrated in conformal time.
"""
import json
from pathlib import Path

import mpmath as mp
import sympy as sp
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[1]
RADIATION = [0.0, 1e-4, 1e-2, 0.1, 1.0]
mp.mp.dps = 30


def average_cube(beta, r):
    """Time average of s^3 from bang to turning point (the collapse mirrors the expansion)."""
    def moment(n):
        def f(phi):
            s = mp.sin(phi)**2
            q = r + (1 + r)*s + beta*s**2 + beta*s**3
            return 2*mp.sin(phi)**(2*n + 3)/mp.sqrt(q)   # s^(n+1) (1-s)^(-1/2) q^(-1/2) ds
        return mp.quad(f, [0, mp.pi/4, mp.pi/2])
    return moment(3)/moment(0)


def gap(beta, r):
    return beta - 1/(4*average_cube(beta, r))


def roots(r, points=240):
    top = 1 + r
    grid = [top*(i + mp.mpf(1)/2)/points for i in range(points)]
    values = [gap(b, r) for b in grid]
    found = []
    for i in range(points - 1):
        if values[i]*values[i + 1] < 0:
            found.append(mp.findroot(lambda b: gap(b, r), (grid[i], grid[i + 1]), solver="anderson", tol=1e-22))
    increasing = all(values[i] < values[i + 1] for i in range(points - 1))
    return found, increasing, float(values[0]), float(values[-1])


def conformal(beta, r):
    """<rho_m>/(4 lam) from a'' = (M - 6 k a - 4 lam a^3)/6 with a_max = 1, M = 1."""
    lam, rad, k3 = beta, r, 1 + r - beta          # lam, rho_r a^4, 3k
    def rhs(eta, y):
        a, v, t, vol = y
        return [v, (1 - 2*k3*a - 4*lam*a**3)/6, a, a**4]
    turn = lambda eta, y: y[1]
    turn.terminal, turn.direction = True, -1
    v0 = (rad/3)**0.5
    eps = 1e-6                                     # series start: a = v0 eta + eta^2/12
    y0 = [v0*eps + eps*eps/12, v0 + eps/6, v0*eps**2/2 + eps**3/36, 0.0]
    sol = solve_ivp(rhs, [eps, 50], y0, events=turn, rtol=1e-12, atol=1e-14, method="DOP853")
    a, _, t, vol = sol.y_events[0][0]
    return dict(a_at_turn=float(a), ratio=float((t/vol)/(4*lam)))


def symbolic():
    s, b, r, t, u, p = sp.symbols("s b r t u p", positive=True)
    n = (p + 1)/3                                              # 3n - 1 = p > 0, so both past integrals converge
    assert sp.expand(r + s - (1 + r - b)*s**2 - b*s**4 - (1 - s)*(r + (1 + r)*s + b*s**2 + b*s**3)) == 0
    past = sp.simplify(sp.integrate(u**(p - 1), (u, 0, t))/sp.integrate(u**(p + 1), (u, 0, t))*t**2)
    assert sp.simplify(past - (3*n + 1)/(3*n - 1)) == 0
    c = sp.symbols("c", real=True)
    quadratic = sp.expand(4*c*(1 - 2*c) - (3 - 2*c))          # 3n - 1 = 1 - 2c and 3n + 1 = 3 - 2c
    assert sp.discriminant(quadratic, c) < 0
    return dict(past_average_over_present_density=str(past), causal_quadratic=str(quadratic), discriminant=int(sp.discriminant(quadratic, c)))


def run():
    assert abs(average_cube(1, 0) - mp.mpf(1)/2) < mp.mpf("1e-20")
    assert abs(average_cube(0, 0) - mp.mpf(35)/64) < mp.mpf("1e-20")
    rows = []
    for r in RADIATION:
        found, increasing, low, high = roots(mp.mpf(r))
        entry = dict(radiation_over_matter_at_turn=r, solutions=len(found), gap_increasing_on_grid=increasing, gap_at_low_end=low, gap_at_high_end=high)
        if len(found) == 1:
            beta = found[0]
            check = conformal(float(beta), r)
            assert abs(check["a_at_turn"] - 1) < 1e-8 and abs(check["ratio"] - 1) < 1e-8, check
            entry.update(beta=float(beta), curvature_share_at_turn=float(1 + r - beta), time_average_of_cube=float(average_cube(beta, mp.mpf(r))),
                         conformal_time_check=check, fraction_relation_coefficient=float(beta/(1 + r - beta)**3))
        rows.append(entry)
    counts = {row["solutions"] for row in rows}
    verdict = "fixed" if counts == {1} else "absent" if counts == {0} else "free"
    result = dict(rows=rows, verdict=verdict, leftover_sign="negative", symbolic=symbolic(),
                  exact_checks=dict(flat_average="1/2", no_leftover_average="35/64"),
                  scope="Closed FRW universe with dust, radiation and the sequestering leftover only; whole-history average with weight a^3 dt.")
    (ROOT/"results/sequester-leftover.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    run()
