"""Independent checks of the clock bound on the vacuum term. No expression is copied from the Lean module.

1. SymPy: differentiate the optical equation along the light ray, convert to proper time with d/dchi = -a d/dtau,
   solve for dust, curvature and vacuum, and compare with the claimed formula. Check the flat LCDM limit from H(a).
2. Multiprecision ODE: integrate random universes in proper time, differentiate the solution numerically and test the bound.
"""
import json
import random
from pathlib import Path

import mpmath as mp
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
TOLERANCE = 1e-6


def symbolic():
    a, v, w, j3, s4, x, g, m, k, b = sp.symbols("a v w j3 s4 x g m k b", real=True)
    H, q, j, s = sp.symbols("H q j s", real=True)

    def radial(expr):  # one step along the ray: a'=v, v'=w, x'=-x^2 with x=1/u
        return sp.diff(expr, a)*v + sp.diff(expr, v)*w - sp.diff(expr, x)*x*x

    second = m/2 + 2*b*a**3 - k*a + g*a*x*x
    third = radial(second)
    fourth = radial(third)

    # Clock variables: adot=aH, addot=-q a H^2, third=j a H^3, fourth=s a H^4.
    A, V, W, J, S = sp.symbols("A V W J S", real=True)

    def photon(f):
        return -A*(sp.diff(f, A)*V + sp.diff(f, V)*W + sp.diff(f, W)*J + sp.diff(f, J)*S)

    jets = [A]
    for _ in range(4):
        jets.append(sp.expand(photon(jets[-1])))
    clock = {V: a*H, W: -q*a*H**2, J: j*a*H**3, S: s*a*H**4, A: a}
    r1, r2, r3, r4 = [sp.factor(z.subs(clock, simultaneous=True)) for z in jets[1:]]
    solution = sp.solve([second.subs(v, r1)-r2, third.subs(v, r1)-r3, fourth.subs({v: r1, w: r2})-r4], [m, k, b], dict=True)
    assert len(solution) == 1
    bound = (s + 6*j - 6*q + q*j)/12
    claimed = H**2*bound - g*x**3*(a*H*(1+q) + 3*x)/(6*a**4*H**2)
    assert sp.simplify(solution[0][b]-claimed) == 0

    # Flat LCDM from its Friedmann equation, independently of the horizon model.
    t = sp.symbols("t", real=True)
    om, ol = sp.symbols("om ol", positive=True)
    scale = sp.Function("scale")(t)
    rule = {sp.Derivative(scale, t): scale*sp.sqrt(om/scale**3 + ol)}
    derivs = [scale]
    for _ in range(4):
        derivs.append(sp.diff(derivs[-1], t).subs(rule))
    at = [sp.simplify(d.subs(scale, 1)) for d in derivs]
    h0 = at[1]
    lq, lj, ls = -at[2]/h0**2, at[3]/h0**3, at[4]/h0**4
    lcdm = sp.simplify(bound.subs({q: lq, j: lj, s: ls}, simultaneous=True).subs(om, 1-ol))
    assert sp.simplify(lcdm-ol) == 0
    return dict(vacuum_solution=str(sp.factor(solution[0][b])), claimed=str(claimed), residual="0",
                lcdm_bound=str(lcdm), radial_jets_in_clock_variables=[str(r1), str(r2), str(r3), str(r4)])


def numerical(count=240, seed=20261201):
    mp.mp.dps = 60  # a first run with 40 digits and step 1e-4 had worst equality error 3.4e-6 and no violation
    rng = random.Random(seed)
    rows, worst_equality, violations, with_bound = [], mp.mpf(0), 0, 0
    while len(rows) < count:
        m, k = mp.mpf(rng.uniform(0, 3)), mp.mpf(rng.uniform(-0.5, 0.5))
        g, b = mp.mpf(rng.uniform(0.05, 2)), mp.mpf(rng.uniform(-2, 2))
        u0, H0 = mp.mpf(rng.uniform(0.5, 5)), mp.mpf(rng.uniform(0.3, 2))

        # Unknowns in proper time: a, adot, u = chi + R. dchi/dtau = -1/a.
        # a_chi = -a adot and a_chichi = a(adot^2 + a addot) = F(a, u).
        def rhs(tau, y):
            a, ad, u = y
            force = m/2 + 2*b*a**3 - k*a + g*a/u**2
            return [ad, (force/a - ad**2)/a, -1/a]

        solution = mp.odefun(rhs, 0, [mp.mpf(1), H0, u0])
        event = mp.mpf("0.05")  # an interior event, so the scale factor differs from one
        scale = lambda tau: solution(tau)[0]
        a0, _, u = solution(event)
        d = [mp.diff(scale, event, n, h=mp.mpf("1e-8")) for n in range(1, 5)]
        if d[0] <= 0:
            continue
        H = d[0]/a0
        q, j, s = -d[1]*a0/d[0]**2, d[2]*a0**2/d[0]**3, d[3]*a0**3/d[0]**4
        bound = (s + 6*j - 6*q + q*j)/12
        x = 1/u
        exact = bound - g*x**3*(a0*H*(1+q) + 3*x)/(6*a0**4*H**4)
        error = abs(exact - b/H**2)/max(1, abs(b/H**2))
        worst_equality = max(worst_equality, error)
        applies = q > -1
        with_bound += applies
        if applies and not (b/H**2 < bound):
            violations += 1
        rows.append(dict(k=float(k), b_over_H2=float(b/H**2), q=float(q), j=float(j), s=float(s), bound=float(bound),
                         margin=float(bound - b/H**2), bound_applies=bool(applies), equality_error=float(error)))
    print("WORST", float(worst_equality), "VIOLATIONS", violations, flush=True)
    assert worst_equality < TOLERANCE and violations == 0
    signs = dict(open=sum(r["k"] < 0 for r in rows), closed=sum(r["k"] > 0 for r in rows),
                 negative_vacuum=sum(r["b_over_H2"] < 0 for r in rows), positive_vacuum=sum(r["b_over_H2"] > 0 for r in rows))
    return dict(universes=count, seed=seed, digits=mp.mp.dps, tolerance=TOLERANCE, worst_equality_error=float(worst_equality),
                bound_applies=int(with_bound), violations=violations, coverage=signs,
                first_run=dict(digits=40, step=1e-4, worst_equality_error=3.4133162648752494e-06, violations=0),
                smallest_margin=min(r["margin"] for r in rows if r["bound_applies"]), sample=rows[:6])


def run():
    result = dict(symbolic=symbolic(), numerical=numerical(),
                  scope="Homogeneous Li-Miao optical equation with dust, curvature, positive horizon coupling and positive horizon length all free. "
                        "The bound is one-sided: it cannot exclude any negative vacuum value.")
    out = ROOT/"results/clock-bound.json"
    out.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result["numerical"].items() if k != "sample"}), result["symbolic"]["vacuum_solution"])


if __name__ == "__main__":
    run()
