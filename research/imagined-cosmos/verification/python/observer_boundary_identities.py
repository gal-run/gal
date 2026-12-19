"""SymPy identities for item 3 of the test of Stenflo's boundary condition. It does not read the Lean module.

Usage: observer_boundary_identities.py   (prints one line per identity; exit 1 if any fails)
"""
import sys

import sympy as sp

DONE = []


def check(name, expr):
    ok = sp.simplify(expr) == 0
    DONE.append(ok)
    print(("holds  " if ok else "FAILS  ") + name)


def ricci(metric, coords):
    n = len(coords)
    inv = metric.inv()
    gam = [[[sum(inv[i, l] * (sp.diff(metric[l, j], coords[k]) + sp.diff(metric[l, k], coords[j]) - sp.diff(metric[j, k], coords[l]))
                 for l in range(n)) / 2 for k in range(n)] for j in range(n)] for i in range(n)]
    def r(j, k):
        return sum(sp.diff(gam[i][j][k], coords[i]) - sp.diff(gam[i][j][i], coords[k])
                   + sum(gam[i][i][l] * gam[l][j][k] - gam[i][k][l] * gam[l][j][i] for l in range(n)) for i in range(n))
    return [[r(j, k) for k in range(n)] for j in range(n)]


def main():
    x, y, z, eps, k, A, B = sp.symbols("x y z epsilon k A B", real=True)
    r, t = sp.symbols("r t", positive=True)
    th, ph = sp.symbols("theta phi", real=True)

    # (a) the gradient of a function of distance alone
    f = sp.Function("f")
    rad = sp.sqrt(x ** 2 + y ** 2 + z ** 2)
    g = f(rad)
    norm2 = sum(sp.diff(g, v) ** 2 for v in (x, y, z))
    check("3(a) squared gradient of f(|x|) is f'(r)^2", norm2 - sp.diff(f(r), r).subs(r, rad).doit() ** 2)
    a = sp.Function("a")
    eta0, a0 = sp.symbols("eta0 a0", positive=True)
    red = a0 / a(eta0 - r) - 1
    check("3(a) redshift gradient at the observer is a0 a'(eta0)/a(eta0)^2",
          sp.diff(red, r).subs(r, 0).doit() - a0 * sp.Derivative(a(eta0), eta0) / a(eta0) ** 2)

    # (b) the constant as a share of H0^2
    E, d = sp.symbols("E d", positive=True)
    check("3(b) with H0^2 = 3E the constant is 2/3 of H0^2", (3 * E - E) / (3 * E) - sp.Rational(2, 3))
    check("3(b) with d directions the constant is (d-1)/d", (d * E - E) / (d * E) - (d - 1) / d)

    # (c) ages
    t0, H0, OL = sp.symbols("t0 H0 Omega_Lambda", positive=True)
    scale = (t / t0) ** sp.Rational(2, 3)
    check("3(c) for a = (t/t0)^(2/3), t0 (da/dt)/a at t0 is 2/3", (t0 * sp.diff(scale, t) / scale).subs(t, t0) - sp.Rational(2, 3))
    check("3(c) age with H_F = H0 sqrt(1-OL)", sp.Rational(2, 3) / (H0 * sp.sqrt(1 - OL)) * H0 * sp.sqrt(1 - OL) - sp.Rational(2, 3))
    check("3(c) age with H_F = H0/sqrt(3) is 2/(sqrt(3) H0)", sp.Rational(2, 3) / (H0 / sp.sqrt(3)) - 2 / (sp.sqrt(3) * H0))

    # (d) the metric of eq. 6 of arXiv:2302.13820 to first order in h
    h = sp.Function("h")
    sc = sp.Function("a")(t)
    conf = sc ** 2 * (1 + eps * h(r))
    metric = sp.diag(-1, conf, conf * r ** 2, conf * r ** 2 * sp.sin(th) ** 2)
    ric = ricci(metric, (t, r, th, ph))
    first = lambda e: sp.series(sp.simplify(e), eps, 0, 2).removeO()
    lap = sp.diff(h(r), r, 2) + 2 * sp.diff(h(r), r) / r
    back = sc * sp.diff(sc, t, 2) + 2 * sp.diff(sc, t) ** 2
    r_thth = first(ric[2][2])
    r_rr = first(ric[1][1])
    check("3(d) R_theta_theta = g_theta_theta (a'' /a + 2 a'^2/a^2) - eps (r^2 lap h + r h')/2",
          r_thth - first(conf * r ** 2 * back / sc ** 2) + eps * (r ** 2 * lap + r * sp.diff(h(r), r)) / 2)
    check("3(d) R_rr = g_rr (a''/a + 2 a'^2/a^2) - eps (h'' + lap h)/2",
          r_rr - first(conf * back / sc ** 2) + eps * (sp.diff(h(r), r, 2) + lap) / 2)
    paper = first(conf * r ** 2 * back / sc ** 2) - eps * r ** 2 * lap / 2
    check("3(d) the paper's eq. 9 differs from R_theta_theta by -eps r h'/2", r_thth - paper + eps * r * sp.diff(h(r), r) / 2)
    check("3(d) R_tt = -3 a''/a at first order", first(ric[0][0]) + 3 * sp.diff(sc, t, 2) / sc)
    check("3(d) R_tr = 0 at first order", first(ric[0][1]))
    # mixed components R^r_r - R^theta_theta at first order: an isotropic source needs it to vanish
    aniso = first(sp.simplify(ric[1][1] / conf - ric[2][2] / (conf * r ** 2)))
    check("3(d) R^r_r - R^theta_theta = -eps (h'' - h'/r) / (2 a^2)", aniso + eps * (sp.diff(h(r), r, 2) - sp.diff(h(r), r) / r) / (2 * sc ** 2))
    quad_h = A + B * r ** 2
    check("3(d) h = A + B r^2 has h'' = h'/r", sp.diff(quad_h, r, 2) - sp.diff(quad_h, r) / r)
    sol = sp.dsolve(sp.Eq(sp.diff(h(r), r, 2), sp.diff(h(r), r) / r), h(r)).rhs
    c1, c2 = sp.symbols("C1 C2")
    check("3(d) the general solution of h'' = h'/r is C1 + C2 r^2", sol - (c1 + c2 * r ** 2))
    wave = sp.sin(k * r) / r
    check("3(d) sin(kr)/r solves lap h + k^2 h = 0", lap.subs(h(r), wave).doit() + k ** 2 * wave)
    defect = sp.simplify((sp.diff(wave, r, 2) - sp.diff(wave, r) / r) * r ** 3)
    check("3(d) for sin(kr)/r, r^3 (h'' - h'/r) = (3 - k^2 r^2) sin(kr) - 3 k r cos(kr)",
          defect - ((3 - k ** 2 * r ** 2) * sp.sin(k * r) - 3 * k * r * sp.cos(k * r)))
    lead = sp.series(defect, r, 0, 6).removeO()
    check("3(d) that expression starts at k^5 r^5 / 15, so it vanishes identically only for k = 0", lead - k ** 5 * r ** 5 / 15)

    # (e) light in the unperturbed metric
    check("3(e) on a null ray of -dt^2 + a^2 dr^2, d(1/a)/dr = (da/dt)/a for dr = -dt/a",
          sp.diff(1 / a(t), t) * (-a(t)) - sp.diff(a(t), t) / a(t))

    print("%d identities hold (SymPy %s)" % (sum(DONE), sp.__version__) if all(DONE) else "%d of %d identities FAIL" % (DONE.count(False), len(DONE)))
    return 0 if all(DONE) else 1


if __name__ == "__main__":
    sys.exit(main())
