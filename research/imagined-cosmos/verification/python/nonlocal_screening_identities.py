"""Identities behind the screening test of Deser and Woodard's 2019 nonlocal model (item S).

Registered in private record monorepo#5521 comment 7567112733 .
Usage: nonlocal_screening_identities.py <nonlocal-growth-identities.json> <nonlocal-screening-identities.json>
"""
import json
import sys

import sympy


def main(prev_path, out_path):
    prev = json.load(open(prev_path))
    checks = []

    def record(name, exprs, expected=True):
        exprs = exprs if isinstance(exprs, (list, tuple)) else [exprs]
        holds = all(bool(sympy.simplify(e) == 0) for e in exprs)
        checks.append(dict(name=name, holds=holds, expected=expected))
        return holds

    # 1. (grad X)^2 = lap(X^2 / 2) - X lap X, and a sign-flipped control.
    x, y, z = sympy.symbols("x y z", real=True)
    big_x = sympy.Function("X")(x, y, z)
    lap = lambda f: sum(sympy.diff(f, v, 2) for v in (x, y, z))
    grad2 = sum(sympy.diff(big_x, v) ** 2 for v in (x, y, z))
    record("(grad X)^2 = lap(X^2/2) - X lap X", lap(big_x ** 2 / 2) - big_x * lap(big_x) - grad2)
    record("control: (grad X)^2 = lap(X^2/2) + X lap X", lap(big_x ** 2 / 2) + big_x * lap(big_x) - grad2, expected=False)

    # 2. Deser and Woodard's uniform sphere, R = 1/l^2 inside radius l (their eqs. 11 and 13).
    r, ell, s = sympy.symbols("r ell s", positive=True)
    rad = lambda f: sympy.diff(r ** 2 * sympy.diff(f, r), r) / r ** 2
    x_in = -sympy.Rational(1, 3) * (sympy.Rational(3, 2) - r ** 2 / (2 * ell ** 2))
    x_out = -ell / (3 * r)
    record("eq. 11: lap X = 1/l^2 inside, 0 outside, X and X' continuous",
           [rad(x_in) - 1 / ell ** 2, rad(x_out), (x_in - x_out).subs(r, ell), (sympy.diff(x_in - x_out, r)).subs(r, ell)])
    y_in = -sympy.Rational(1, 18) * (sympy.Rational(3, 2) - r ** 4 / (10 * ell ** 4))
    y_out = -sympy.Rational(1, 18) * (12 * ell / (5 * r) - ell ** 2 / r ** 2)
    record("eq. 13: lap Y = (X')^2 inside and outside, Y and Y' continuous, Y -> 0",
           [rad(y_in) - sympy.diff(x_in, r) ** 2, rad(y_out) - sympy.diff(x_out, r) ** 2, (y_in - y_out).subs(r, ell),
            sympy.diff(y_in - y_out, r).subs(r, ell), sympy.limit(y_out, r, sympy.oo)])
    z_out = -sympy.integrate(x_in.subs(r, s) / ell ** 2 * s ** 2, (s, 0, ell)) / r
    record("outside: Y = X^2/2 - lap^-1(X lap X), the exterior of lap^-1 being -(1/r) int X R s^2 ds", y_out - (x_out ** 2 / 2 - z_out))

    # 3. gamma and the orbital Newton constant from the growth unit's potentials.
    big_f, big_v, f_y, phi, psi, gam = sympy.symbols("F V f_Y Phi Psi gamma")
    loc = dict(F=big_f, V=big_v, f_Y=f_y, Phi=phi, Psi=psi)
    mu_psi = sympy.sympify(prev["mu_psi"], locals=loc)
    mu_phi = sympy.sympify(prev["mu_phi"], locals=loc)
    gamma = sympy.simplify(mu_phi / mu_psi)
    record("gamma = Phi/Psi = (F + 4V)/(F + 8V)", gamma - (big_f + 4 * big_v) / (big_f + 8 * big_v))
    record("1 - gamma = 4V/(F + 8V)", 1 - gamma - 4 * big_v / (big_f + 8 * big_v))
    n = sympy.symbols("N")
    ff, vv = sympy.Function("F")(n), sympy.Function("V")(n)
    lg = sympy.log(mu_psi.subs({big_f: ff, big_v: vv}))
    fp, vp = sympy.diff(ff, n), sympy.diff(vv, n)
    record("d ln G_Psi/dN = (F'+8V')/(F+8V) - F'/F - (F'+6V')/(F+6V)",
           sympy.diff(lg, n) - ((fp + 8 * vp) / (ff + 8 * vv) - fp / ff - (fp + 6 * vp) / (ff + 6 * vv)))

    # 4. Recorded perturbations with Phi = gamma Psi.
    pert = {k: sympy.sympify(v, locals=loc) for k, v in prev["perturbations"].items()}
    sub = {phi: gam * psi}
    record("with Phi = gamma Psi: dX = (4 gamma - 2) Psi, dU = 4 V (1 - 2 gamma) Psi, dV = 2 f_Y (2 gamma - 1) Psi, dY = 0",
           [pert["dX"].subs(sub) - (4 * gam - 2) * psi, pert["dU"].subs(sub) - 4 * big_v * (1 - 2 * gam) * psi,
            pert["dV"].subs(sub) - 2 * f_y * (2 * gam - 1) * psi, pert["dY"]])

    # 5. First integral U' = -2 V X' and the source of U.
    t = sympy.symbols("t")
    a, xt, vt = sympy.Function("a")(t), sympy.Function("X")(t), sympy.Function("V")(t)
    box = lambda f: -sympy.diff(a ** 3 * sympy.diff(f, t), t) / a ** 3
    u_dot = -2 * vt * sympy.diff(xt, t)
    record("U' = -2 V X' gives box U = -2 V box X + 2 V' X'",
           -sympy.diff(a ** 3 * u_dot, t) / a ** 3 - (-2 * vt * box(xt) + 2 * sympy.diff(vt, t) * sympy.diff(xt, t)))

    # 6. Homogeneous kernel G0 = a(eta) a(eta') int ds / a^2.
    eta, eta_p = sympy.symbols("eta eta_p", positive=True)
    af = sympy.Function("a")
    big_c = sympy.Function("C")(eta)                                  # C = int_eta'^eta ds / a(s)^2, C' = 1/a^2
    g0 = af(eta) * af(eta_p) * big_c
    g0pp = sympy.diff(g0, eta, 2).subs(sympy.Derivative(big_c, (eta, 2)), sympy.diff(1 / af(eta) ** 2, eta)).subs(
        sympy.Derivative(big_c, eta), 1 / af(eta) ** 2)
    record("G0'' = (a''/a) G0 for any a", g0pp - sympy.diff(af(eta), eta, 2) / af(eta) * g0)
    g0_matter = sympy.simplify(eta ** 2 * eta_p ** 2 * sympy.integrate(1 / s ** 4, (s, eta_p, eta)))
    d_eta = eta - eta_p
    record("matter era (a = eta^2): G0 = d_eta + d_eta^3/(3 eta eta')", g0_matter - (d_eta + d_eta ** 3 / (3 * eta * eta_p)))
    w_tail = 1 / (4 * sympy.pi * eta * eta_p)
    record("matter era: tail 1/(4 pi eta eta') solves the homogeneous equation, equals its light-cone value, and integrates to G0 - d_eta",
           [sympy.diff(w_tail, eta, 2) - rad(w_tail) - 2 / eta ** 2 * w_tail,
            sympy.integrate(2 / s ** 2, (s, eta_p, eta)) / (8 * sympy.pi * d_eta) - w_tail,
            sympy.integrate(4 * sympy.pi * r ** 2 * w_tail, (r, 0, d_eta)) - (g0_matter - d_eta)])
    g0_rad = sympy.simplify(eta * eta_p * sympy.integrate(1 / s ** 2, (s, eta_p, eta)))
    record("control: the matter-era tail in radiation domination (a = eta)", g0_rad - (d_eta + d_eta ** 3 / (3 * eta * eta_p)), expected=False)

    ok = all(c["holds"] == c["expected"] for c in checks)
    out = dict(sympy=sympy.__version__, established=ok, gamma=str(gamma), required=len(checks),
               holding_as_expected=sum(c["holds"] == c["expected"] for c in checks), checks=checks)
    json.dump(out, open(out_path, "w"), indent=1)
    with open(out_path.replace(".json", ".txt"), "w") as fh:
        fh.write("gamma: %s | established: %s | checks as expected: %d of %d\n" % (gamma, ok, out["holding_as_expected"], len(checks)))
    print("gamma: %s | established: %s | checks as expected: %d of %d" % (gamma, ok, out["holding_as_expected"], len(checks)))


if __name__ == "__main__":
    main(*sys.argv[1:3])
