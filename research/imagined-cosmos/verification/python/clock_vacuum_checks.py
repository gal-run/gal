"""Independent checks for the vacuum term seen by one clock when dust and curvature are known.

No expression is copied from the Lean module. SymPy eliminates the horizon coupling and length from the second,
third and fourth radial derivatives; the sample and the integration then test the registered statements.
"""
import json
import random
from pathlib import Path

import mpmath as mp
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def elimination():
    a, H, q, v, w, j3, s4, m, k, b, g, x, G2, G3 = sp.symbols("a H q v w j3 s4 m k b g x G2 G3", real=True)

    def radial(expr):
        return sp.diff(expr, a)*v + sp.diff(expr, v)*w - sp.diff(expr, x)*x*x

    second = m/2 + 2*b*a**3 - k*a + g*a*x*x
    third = radial(second)
    fourth = radial(third)
    # Horizon moments G2 = g x^2 and G3 = g x^3; then g x^4 = G3^2/G2.
    def moments(expr):
        return sp.expand(expr).subs(g*x**4, G3**2/G2).subs(g*x**3, G3).subs(g*x**2, G2)

    e2, e3, e4 = moments(second - w), moments(third - j3), moments(fourth - s4)
    assert not ({g, x} & (e2.free_symbols | e3.free_symbols | e4.free_symbols))
    m2 = sp.solve(e2, G2)[0]
    m3 = sp.solve(e3.subs(G2, m2), G3)[0]
    poly = sp.Poly(sp.numer(sp.together(e4.subs({G2: m2, G3: m3}, simultaneous=True))), b)
    assert poly.degree() == 2
    lead = sp.factor(poly.LC().subs({v: -a*a*H, w: a**3*H**2*(1-q)}))
    # Proportional to (1+q), with a factor that depends only on the scale factor and the expansion rate.
    assert sp.simplify(lead/(1+q)).free_symbols <= {a, H} and sp.simplify(lead/(1+q)) != 0
    coefficients = sp.lambdify((a, v, w, j3, s4, m, k), poly.all_coeffs(), "mpmath")
    jets = sp.lambdify((m, k, g, b, a, v, x), [second, third.subs(w, second), fourth.subs(w, second)], "mpmath")
    return dict(degree=2, leading_coefficient_in_clock_variables=str(lead)), coefficients, sp.lambdify((a, v, w, m, k, b), m2, "mpmath"), \
        sp.lambdify((a, v, w, j3, m, k, b), m3.subs(G2, m2), "mpmath"), jets


def roots_of(c):
    disc = mp.sqrt(c[1]**2 - 4*c[0]*c[2])
    return [(-c[1] + disc)/(2*c[0]), (-c[1] - disc)/(2*c[0])]


def sample(coefficients, moment2, moment3, jets, count=2000, seed=20261201):
    mp.mp.dps = 50
    rng = random.Random(seed)
    worst_root, worst_rebuild, two, complex_pairs, band, outside = mp.mpf(0), mp.mpf(0), 0, 0, 0, 0
    q_two = []
    for _ in range(count):
        a, H = mp.mpf(rng.uniform(0.5, 2)), mp.mpf(rng.uniform(0.3, 2))
        m, k = mp.mpf(rng.uniform(0, 3)), mp.mpf(rng.uniform(-0.5, 0.5))
        g, b, x = mp.mpf(rng.uniform(0.05, 2)), mp.mpf(rng.uniform(-2, 2)), mp.mpf(rng.uniform(0.2, 2))
        v = -a*a*H
        w, j3, s4 = jets(m, k, g, b, a, v, x)
        q = 1 - w/(a**3*H**2)
        c = coefficients(a, v, w, j3, s4, m, k)
        roots = roots_of(c)
        assert all(abs(mp.im(r)) < mp.mpf("1e-30") for r in roots)  # the true vacuum is a real root, so both are real
        roots = [mp.re(r) for r in roots]
        errors = [abs(r - b)/max(1, abs(b)) for r in roots]
        worst_root = max(worst_root, min(errors))
        other = roots[0] if errors[0] > errors[1] else roots[1]
        p2, p3 = moment2(a, v, w, m, k, other), moment3(a, v, w, j3, m, k, other)
        if p2 > 0 and p3 > 0 and abs(other - b) > mp.mpf("1e-20"):
            x2 = p3/p2; g2 = p2**3/p3**2
            back = jets(m, k, g2, other, a, v, x2)
            worst_rebuild = max(worst_rebuild, max(abs(back[0]-w), abs(back[1]-j3), abs(back[2]-s4))/max(1, abs(s4)))
            two += 1
            q_two.append(float(q))
            band += -1 < q < -mp.mpf(2)/3
            outside += not (-1 < q < -mp.mpf(2)/3)
    assert worst_root < mp.mpf("1e-9") and worst_rebuild < mp.mpf("1e-30")
    return dict(universes=count, seed=seed, digits=50, worst_root_error=float(worst_root), worst_rebuild_residual=float(worst_rebuild),
                two_admissible_vacua=two, fraction=two/count, of_which_q_in_exceptional_band=int(band), of_which_q_outside_band=int(outside),
                q_range_with_two=[min(q_two), max(q_two)] if q_two else None)


def integration(coefficients, count=40, seed=7):
    mp.mp.dps = 60
    rng = random.Random(seed)
    worst = mp.mpf(0)
    done = 0
    while done < count:
        m, k = mp.mpf(rng.uniform(0, 3)), mp.mpf(rng.uniform(-0.5, 0.5))
        g, b = mp.mpf(rng.uniform(0.05, 2)), mp.mpf(rng.uniform(-2, 2))
        u0, H0 = mp.mpf(rng.uniform(0.5, 5)), mp.mpf(rng.uniform(0.3, 2))

        def rhs(tau, y):
            a, ad, u = y
            return [ad, ((m/2 + 2*b*a**3 - k*a + g*a/u**2)/a - ad**2)/a, -1/a]

        solution = mp.odefun(rhs, 0, [mp.mpf(1), H0, u0])
        event = mp.mpf("0.05")
        a0 = solution(event)[0]
        d = [mp.diff(lambda t: solution(t)[0], event, n, h=mp.mpf("1e-8")) for n in range(1, 5)]
        if d[0] <= 0:
            continue
        # Radial derivatives from clock derivatives by repeated d/dchi = -a d/dtau.
        v = -a0*d[0]
        w = a0*(d[0]**2 + a0*d[1])
        j3 = -(a0*d[0]**3 + 4*a0**2*d[0]*d[1] + a0**3*d[2])
        s4 = a0*d[0]**4 + 11*a0**2*d[0]**2*d[1] + 4*a0**3*d[1]**2 + 7*a0**3*d[0]*d[2] + a0**4*d[3]
        roots = roots_of(coefficients(a0, v, w, j3, s4, m, k))
        worst = max(worst, min(abs(r - b) for r in roots)/max(1, abs(b)))
        done += 1
    assert worst < mp.mpf("1e-6")
    return dict(universes=count, digits=60, tolerance=1e-6, worst_root_error=float(worst))


def forecast(coefficients, jets):
    mp.mp.dps = 50
    fid = dict(a=mp.mpf(1), H=mp.mpf(1), m=mp.mpf("0.3"), k=mp.mpf(0), b=mp.mpf("0.69"), g=mp.mpf("0.03"), x=mp.mpf(1))
    v = -fid["a"]**2*fid["H"]
    w, j3, s4 = jets(fid["m"], fid["k"], fid["g"], fid["b"], fid["a"], v, fid["x"])
    H = fid["H"]
    q = 1 - w/H**2; j = -j3/H**3 - 1 + 4*q; s = s4/H**4 - 1 + 11*q - 4*q*q - 7*j

    def vacuum(q_, j_, s_, m_, k_, H_):
        v_ = -H_; w_ = H_**2*(1-q_); t_ = -(H_**3*(1-4*q_+j_)); f_ = H_**4*(1-11*q_+4*q_*q_+7*j_+s_)
        roots = [mp.re(r) for r in roots_of(coefficients(mp.mpf(1), v_, w_, t_, f_, m_, k_))]
        return min(roots, key=lambda r: abs(r - fid["b"]))

    point = [q, j, s, fid["m"], fid["k"], H]
    assert abs(vacuum(*point) - fid["b"]) < mp.mpf("1e-30")
    names = ["q", "j", "s", "m", "k", "H"]
    rows = {}
    for i, name in enumerate(names):
        slope = mp.diff(lambda t: vacuum(*[t if n == i else point[n] for n in range(6)]), point[i], h=mp.mpf("1e-10"))
        rows[name] = dict(db_dtheta=float(slope), sigma_alone_for_sigma_b_0_1=float(mp.mpf("0.1")/abs(slope)))
    roots = [float(mp.re(r)) for r in roots_of(coefficients(mp.mpf(1), v, w, j3, s4, fid["m"], fid["k"]))]
    measured = [457.11304129888765, 512.7976511902554]
    need = rows["s"]["sigma_alone_for_sigma_b_0_1"]
    return dict(fiducial={k_: float(v_) for k_, v_ in fid.items()}, clock=dict(q=float(q), j=float(j), s=float(s)), both_roots=roots,
                sensitivities=rows, measured_pantheon_sigma_s=measured, required_sigma_s=need,
                usable_with_measured_snap=bool(need >= min(measured)), snap_precision_shortfall_factor=float(min(measured)/need))


def run():
    symbolic, coefficients, moment2, moment3, jets = elimination()
    result = dict(symbolic=symbolic, sample=sample(coefficients, moment2, moment3, jets), integration=integration(coefficients),
                  forecast=forecast(coefficients, jets),
                  scope="Homogeneous Li-Miao optical equation with dust and curvature known and horizon coupling, horizon length and vacuum unknown.")
    (ROOT/"results/clock-vacuum.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    run()
