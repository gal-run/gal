"""Independent checks for the fifth clock derivative. No expression is copied from the Lean module.

SymPy differentiates the optical equation along the ray up to sixth order. The explicit pair is evaluated in exact
rational arithmetic, and the registered 2,000-universe sample (same seed and construction as clock_vacuum_checks.py)
is used to measure the fifth-derivative gap between the two vacua.
"""
import json
import random
from pathlib import Path

import mpmath as mp
import sympy as sp

import clock_vacuum_checks as base

ROOT = Path(__file__).resolve().parents[1]


def derivatives():
    a, v, w, j3, s4, f5, m, k, b, g, x = sp.symbols("a v w j3 s4 f5 m k b g x", real=True)
    chain = [w, j3, s4, f5]

    def radial(expr):  # a'=v, v'=w, w'=j3, j3'=s4, s4'=f5, x'=-x^2
        return (sp.diff(expr, a)*v + sp.diff(expr, v)*w + sp.diff(expr, w)*j3 + sp.diff(expr, j3)*s4
                + sp.diff(expr, s4)*f5 - sp.diff(expr, x)*x*x)

    orders = [m/2 + 2*b*a**3 - k*a + g*a*x*x]
    for _ in range(4):
        orders.append(sp.expand(radial(orders[-1])))
    return (a, v, w, j3, s4, m, k, b, g, x), orders  # orders[n] is the (n+2)-th radial derivative in terms of lower jets


def pair(symbols, orders):
    a, v, w, j3, s4, m, k, b, g, x = symbols
    R = sp.Rational
    common = {a: 1, v: -1, m: R(64, 81), k: 0}
    one = {**common, b: R(20, 81), g: 1, x: R(1, 3)}
    two = {**common, b: R(37, 162), g: R(16, 27), x: R(1, 2)}
    values = []
    for universe in (one, two):
        jet = dict(universe)
        row = []
        for order, name in zip(orders, (w, j3, s4, None, None)):
            value = sp.nsimplify(order.subs(jet))
            row.append(value)
            if name is not None:
                jet[name] = value
        values.append(row)
    first, second = values
    assert first[:4] == second[:4] and first[0] == 1 and first[1] == -R(5, 3)
    H, q = 1, 1 - first[0]
    j = -first[1] - 1 + 4*q
    sigma = sp.Rational(1, 3) + sp.Rational(1, 2)
    assert q == 0 and j == R(2, 3) and sigma*(4*(1+q)) == 4 + 3*q - j and R(1, 6) == sigma - (2-q)*R(1, 3)
    return dict(second=str(first[0]), third=str(first[1]), fourth=str(first[2]), fifth=str(first[3]),
                sixth=[str(first[4]), str(second[4])], sixth_agrees=bool(first[4] == second[4]),
                q=str(q), j=str(j), vacuum_difference=str(R(20, 81) - R(37, 162)))


def sample(symbols, orders, count=2000, seed=20261201):
    a_, v_, w_, j3_, s4_, m_, k_, b_, g_, x_ = symbols
    fifth = sp.lambdify((k_, g_, b_, a_, v_, w_, j3_, x_), orders[3], "mpmath")
    _, coefficients, moment2, moment3, jets = base.elimination()
    mp.mp.dps = 50
    rng = random.Random(seed)
    pairs, smallest, worst_relation, equal = 0, None, mp.mpf(0), 0
    for _ in range(count):
        a, H = mp.mpf(rng.uniform(0.5, 2)), mp.mpf(rng.uniform(0.3, 2))
        m, k = mp.mpf(rng.uniform(0, 3)), mp.mpf(rng.uniform(-0.5, 0.5))
        g, b, x = mp.mpf(rng.uniform(0.05, 2)), mp.mpf(rng.uniform(-2, 2)), mp.mpf(rng.uniform(0.2, 2))
        v = -a*a*H
        w, j3, s4 = jets(m, k, g, b, a, v, x)
        roots = [mp.re(r) for r in base.roots_of(coefficients(a, v, w, j3, s4, m, k))]
        other = max(roots, key=lambda r: abs(r - b))
        p2, p3 = moment2(a, v, w, m, k, other), moment3(a, v, w, j3, m, k, other)
        if not (p2 > 0 and p3 > 0 and abs(other - b) > mp.mpf("1e-20")):
            continue
        y, g2 = p3/p2, p2**3/p3**2
        pairs += 1
        f1, f2 = fifth(k, g, b, a, v, w, j3, x), fifth(k, g2, other, a, v, w, j3, y)
        gap = abs(f2 - f1)/max(1, abs(f1))
        # The registered identity for the gap, evaluated independently of Lean.
        predicted = (4*a*(3*v*w + a*j3)*(other - b) - 24*a*(g2*y**5 - g*x**5))
        worst_relation = max(worst_relation, abs((f2 - f1) - predicted)/max(1, abs(f1)))
        smallest = gap if smallest is None else min(smallest, gap)
        equal += gap < mp.mpf("1e-30")
    assert pairs == 667 and equal == 0 and worst_relation < mp.mpf("1e-40")
    return dict(universes=count, seed=seed, digits=50, two_vacua_pairs=pairs, pairs_with_equal_fifth_derivative=int(equal),
                smallest_relative_fifth_gap=float(smallest), worst_gap_identity_residual=float(worst_relation))


def run():
    symbols, orders = derivatives()
    result = dict(fifth_radial_derivative=str(orders[3]), explicit_pair=pair(symbols, orders), sample=sample(symbols, orders),
                  scope="Homogeneous Li-Miao optical equation; two universes sharing dust, curvature and the clock jet through snap. No data are used.")
    (ROOT/"results/clock-fifth.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    run()
