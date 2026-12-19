"""Symbolic derivation of the sub-horizon growth equation of Deser and Woodard's 2019 nonlocal model.

Registered in private record monorepo#5405 comment 7432303455 (item S).
Usage: nonlocal_growth_identities.py <identities.json>

The field equations (eq. 8 of arXiv:1902.08075) and the four scalar equations (eqs. 4 to 7) are perturbed to first
order about flat FLRW in Newtonian gauge, signature (-+++), with one Fourier mode cos(k x). Terms of order k^2 are kept.
"""
import json
import sys

import sympy as sp

assert sp.__version__ == "1.14.0", sp.__version__

t, x, y, z, eps, k = sp.symbols("t x y z epsilon k", real=True)
COORDS = (t, x, y, z)
a = sp.Function("a")(t)
MODE = sp.cos(k * x)
psi, phi = sp.Function("psi")(t), sp.Function("phi")(t)
X0, Y0, U0, V0 = (sp.Function(n)(t) for n in ("X0", "Y0", "U0", "V0"))
X1, Y1, U1, V1 = (sp.Function(n)(t) for n in ("X1", "Y1", "U1", "V1"))
fbar, fY, fYY = sp.Function("fbar")(t), sp.Function("fY")(t), sp.Function("fYY")(t)


def lin(expr):
    """Truncate at first order in epsilon."""
    expr = sp.expand(expr)
    return sp.expand(expr.subs(eps, 0) + eps * sp.diff(expr, eps).subs(eps, 0))


def chain(expr):
    """f depends on time only through Y: d fbar/dt = fY dY0/dt and d fY/dt = fYY dY0/dt."""
    d1, d2 = sp.Derivative(fbar, t), sp.Derivative(fbar, (t, 2))
    y1, y2 = sp.Derivative(Y0, t), sp.Derivative(Y0, (t, 2))
    expr = expr.subs(d2, fYY * y1 ** 2 + fY * y2).subs(d1, fY * y1)
    return sp.expand(expr.subs(sp.Derivative(fY, t), fYY * y1))


g = sp.diag(-(1 + 2 * eps * psi * MODE), *([a ** 2 * (1 - 2 * eps * phi * MODE)] * 3))
# Inverse metric and volume element to first order, written out and checked against the metric just below.
ginv = sp.diag(-(1 - 2 * eps * psi * MODE), *([(1 + 2 * eps * phi * MODE) / a ** 2] * 3))
sqrtg = a ** 3 * (1 + eps * (psi - 3 * phi) * MODE)
sqrtg_inv = (1 - eps * (psi - 3 * phi) * MODE) / a ** 3
assert all(lin(g[i, i] * ginv[i, i]) == 1 for i in range(4))
assert lin(sqrtg ** 2 + g.det()) == 0 and lin(sqrtg * sqrtg_inv) == 1

X = X0 + eps * X1 * MODE
Y = Y0 + eps * Y1 * MODE
U = U0 + eps * U1 * MODE
V = V0 + eps * V1 * MODE
f = fbar + eps * fY * Y1 * MODE           # f(Y) to first order
fprime = fY + eps * fYY * Y1 * MODE       # f'(Y) to first order

gamma = [[[lin(ginv[l, l] * (sp.diff(g[l, n], COORDS[m]) + sp.diff(g[l, m], COORDS[n]) - sp.diff(g[m, n], COORDS[l])) / 2)
           for n in range(4)] for m in range(4)] for l in range(4)]


def ricci(m, n):
    total = 0
    for l in range(4):
        total += sp.diff(gamma[l][m][n], COORDS[l]) - sp.diff(gamma[l][m][l], COORDS[n])
        for s in range(4):
            total += gamma[l][l][s] * gamma[s][m][n] - gamma[l][n][s] * gamma[s][m][l]
    return lin(total)


RIC = [[ricci(m, n) for n in range(4)] for m in range(4)]
RS = lin(sum(ginv[i, i] * RIC[i][i] for i in range(4)))


def box(s):
    return lin(sqrtg_inv * sum(sp.diff(lin(sqrtg * ginv[i, i]) * sp.diff(s, COORDS[i]), COORDS[i]) for i in range(4)))


def hess(s, m, n):
    return lin(sp.diff(s, COORDS[m], COORDS[n]) - sum(gamma[l][m][n] * sp.diff(s, COORDS[l]) for l in range(4)))


def dot(p, q):
    return lin(sum(ginv[i, i] * sp.diff(p, COORDS[i]) * sp.diff(q, COORDS[i]) for i in range(4)))


BIG = 1 + U + f
KIN = lin(dot(X, U) + dot(Y, V) + V * dot(X, X))


def field(m, n):
    """Left side of eq. 8."""
    einstein = RIC[m][n] - g[m, n] * RS / 2
    sym = lambda p, q: (sp.diff(p, COORDS[m]) * sp.diff(q, COORDS[n]) + sp.diff(p, COORDS[n]) * sp.diff(q, COORDS[m])) / 2
    out = einstein * BIG + g[m, n] * box(BIG) - hess(BIG, m, n)
    out += sym(X, U) + sym(Y, V) + V * sp.diff(X, COORDS[m]) * sp.diff(X, COORDS[n]) - g[m, n] * KIN / 2
    return chain(lin(out))


SCALAR = dict(
    X=chain(lin(box(X) - RS)),
    Y=chain(lin(box(Y) - dot(X, X))),
    U=chain(lin(box(U) + 2 * (V * box(X) + dot(V, X)))),
    V=chain(lin(box(V) - RS * fprime)),
)
E_TT, E_XX, E_YY = field(0, 0), field(1, 1), field(2, 2)


def order(expr, n):
    return sp.expand(sp.diff(expr, eps, n).subs(eps, 0)) if n else sp.expand(expr.subs(eps, 0))


def k2(expr):
    """Coefficient of k^2 of the first-order part, on the crest of the mode; the part off the crest must vanish."""
    first = order(expr, 1)
    assert sp.simplify(first.subs(x, sp.pi / (2 * k))) == 0, "first-order part is not proportional to cos(k x)"
    return sp.expand(first.subs(x, 0)).coeff(k, 2)


H = sp.Derivative(a, t) / a
d = lambda s: sp.Derivative(s, t)
lines = []


def record(name, ok, expected=True):
    """expected False marks a comparison with a form that is not supposed to hold; it is reported, not required."""
    lines.append(dict(name=name, holds=bool(ok), expected=expected))
    print(("holds        " if ok else "does not hold ") + name)


# Background: scalar equations and the two field equations.
record("background X: -(X'' + 3H X') = 6(H' + 2H^2)",
       sp.simplify((order(SCALAR["X"], 0) - (-(d(d(X0)) + 3 * H * d(X0)) - 6 * (sp.diff(H, t) + 2 * H ** 2))).doit()) == 0)
record("background Y: -(Y'' + 3H Y') = -X'^2",
       sp.simplify((order(SCALAR["Y"], 0) - (-(d(d(Y0)) + 3 * H * d(Y0)) + d(X0) ** 2)).doit()) == 0)
record("background V: -(V'' + 3H V') = 6(H' + 2H^2) f_Y",
       sp.simplify((order(SCALAR["V"], 0) - (-(d(d(V0)) + 3 * H * d(V0)) - 6 * (sp.diff(H, t) + 2 * H ** 2) * fY)).doit()) == 0)
record("background U: (a^3 U')' = -2 (a^3 V X')'",
       sp.simplify((order(SCALAR["U"], 0) * a ** 3 + sp.diff(a ** 3 * (d(U0) + 2 * V0 * d(X0)), t)).doit()) == 0)

big0 = 1 + U0 + fbar
tt_common = chain(sp.expand((3 * H * (sp.diff(big0, t) + H * big0) + (d(X0) * d(U0) + d(Y0) * d(V0)) / 2).doit()))
tt = order(E_TT, 0).doit()
tt_with_v = sp.simplify(tt - tt_common - (V0 * d(X0) ** 2 / 2).doit()) == 0
tt_without_v = sp.simplify(tt - tt_common - (d(X0) ** 2 / 2).doit()) == 0
record("time-time background equation has V X'^2 / 2 (eq. 17 with the factor V)", tt_with_v)
record("time-time background equation has X'^2 / 2 without V (eq. 17 as converted)", tt_without_v, expected=False)
ss_common = chain(sp.expand((-(sp.diff(big0, t, 2) + 2 * H * sp.diff(big0, t) + (2 * sp.diff(H, t) + 3 * H ** 2) * big0)
                             + (d(X0) * d(U0) + d(Y0) * d(V0)) / 2).doit()))
ss = sp.expand((order(E_XX, 0) / a ** 2).doit())
ss_with_v = sp.simplify(ss - ss_common - (V0 * d(X0) ** 2 / 2).doit()) == 0
record("space-space background equation has V X'^2 / 2 (eq. 18 with the factor V)", ss_with_v)
ss_without_v = sp.simplify(ss - ss_common - (d(X0) ** 2 / 2).doit()) == 0
record("space-space background equation has X'^2 / 2 without V (eq. 18 as converted)", ss_without_v, expected=False)

# First order at k^2.
F, Vb, fy, fyy, A = sp.symbols("F V f_Y f_YY a_s", real=True)
sx, sy, su, sv, sphi, spsi, src = sp.symbols("dX dY dU dV Phi Psi S", real=True)
plain = {X1: sx, Y1: sy, U1: su, V1: sv, phi: sphi, psi: spsi, V0: Vb, fY: fy, fYY: fyy, a: A}


def flat(expr):
    expr = sp.expand(expr.subs(U0, F - 1 - fbar).doit())
    assert not expr.atoms(sp.Derivative), expr          # checked before a(t) becomes a plain symbol
    expr = expr.subs(plain)
    assert not expr.atoms(sp.Function), expr
    return sp.expand(expr)


eq_x, eq_y, eq_u, eq_v = (flat(k2(SCALAR[n])) for n in "XYUV")
eq_tt = flat(k2(E_TT))
eq_ij = flat(k2(E_XX - E_YY))
sol_x = sp.solve(eq_x, sx)[0]
sol_y = sp.solve(eq_y, sy)[0]
sol_v = sp.solve(eq_v.subs({sx: sol_x, sy: sol_y}), sv)[0]
sol_u = sp.solve(eq_u.subs({sx: sol_x, sy: sol_y, sv: sol_v}), su)[0]
record("dX = -2 (Psi - 2 Phi)", sp.simplify(sol_x + 2 * (spsi - 2 * sphi)) == 0)
record("dY = 0", sol_y == 0)
record("dV = f_Y dX", sp.simplify(sol_v - fy * sol_x) == 0)
record("dU = -2 V dX = 4 V (Psi - 2 Phi)", sp.simplify(sol_u - 4 * Vb * (spsi - 2 * sphi)) == 0)

# src is defined by the general-relativity limit: coefficient(E_tt) = src reduces to Psi = Phi = src-normalised potential.
subs_all = {sx: sol_x, sy: sol_y, sv: sol_v, su: sol_u}
solution = sp.solve([sp.Eq(eq_tt.subs(subs_all), src), sp.Eq(eq_ij.subs(subs_all), 0)], [sphi, spsi], dict=True)[0]
gr = sp.solve([sp.Eq(eq_tt.subs(subs_all).subs({F: 1, Vb: 0}), src), sp.Eq(eq_ij.subs(subs_all).subs({F: 1, Vb: 0}), 0)],
              [sphi, spsi], dict=True)[0]
record("general-relativity limit has Psi = Phi", sp.simplify(gr[spsi] - gr[sphi]) == 0)
mu_psi = sp.simplify(solution[spsi] / gr[spsi])
mu_phi = sp.simplify(solution[sphi] / gr[sphi])
candidates = {c: (F + 8 * Vb) / (F * (F + c * Vb)) for c in (2, 6)}
found = [c for c, cand in candidates.items() if sp.simplify(mu_psi - cand) == 0]
record("Psi / Psi_GR = (F + 8V) / [F (F + 6V)]  (Ding and Deng)", found == [6], expected=None)
record("Psi / Psi_GR = (F + 8V) / [F (F + 2V)]  (Jackson and Bufalo)", found == [2], expected=None)
record("Phi / Phi_GR = (F + 4V) / [F (F + 6V)]", sp.simplify(mu_phi - (F + 4 * Vb) / (F * (F + 6 * Vb))) == 0, expected=None)
record("slip (Psi - Phi) / (Psi + Phi) = 2V / (F + 6V)",
       sp.simplify((solution[spsi] - solution[sphi]) / (solution[spsi] + solution[sphi]) - 2 * Vb / (F + 6 * Vb)) == 0, expected=None)

# Radiation-era behaviour of the V equation in scaled form: v'' + 7 v' = 16/5 has v = (16/35) N + c.
N, c0 = sp.symbols("N c0", real=True)
v_early = sp.Rational(16, 35) * N + c0
record("early-time V: v = (16/35) N + c solves v'' + 7 v' = 16/5 for every c", sp.simplify(sp.diff(v_early, N, 2) + 7 * sp.diff(v_early, N) - sp.Rational(16, 5)) == 0)
lam = sp.symbols("lambda")
record("early-time V: homogeneous exponents are 3 and -4", set(sp.solve(lam ** 2 + lam - 12, lam)) == {3, -4})

required = [l for l in lines if l["expected"] is True]
established = len(found) == 1 and all(l["holds"] for l in required) and not tt_without_v and not ss_without_v
out = dict(sympy=sp.__version__, coefficient=found[0] if len(found) == 1 else None, established=bool(established),
           mu_psi=str(mu_psi), mu_phi=str(mu_phi), time_time_has_factor_v=bool(tt_with_v),
           perturbations=dict(dX=str(sol_x), dY=str(sol_y), dV=str(sol_v), dU=str(sol_u)),
           metric_k2=dict(time_time=str(eq_tt), trace_free=str(eq_ij)),
           background=dict(time_time_minus_common=str(sp.simplify(tt - tt_common)), space_space_minus_common=str(sp.simplify(ss - ss_common))),
           required=len(required), required_holding=sum(l["holds"] for l in required), identities=lines)
with open(sys.argv[1], "w") as handle:
    json.dump(out, handle, indent=1)
    handle.write("\n")
print("coefficient:", out["coefficient"], "| established:", established, "| required identities holding:", out["required_holding"], "of", len(required),
      "| Psi/Psi_GR =", mu_psi)
sys.exit(0 if established else 1)
