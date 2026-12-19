"""SymPy identities for the test of Barrow and Shaw's curvature prediction. It does not read the Lean module.

Usage: causal_variation_curvature_identities.py   (prints one line per identity; exit 1 if any fails)
"""
import sys

import sympy as sp

DONE = []


def check(name, expr):
    ok = sp.simplify(expr) == 0
    DONE.append(ok)
    print(("holds  " if ok else "FAILS  ") + name)


def main():
    a, s, tau, tau0, L, J, Or, Om, Ok, OL, zeta, Ob = sp.symbols("a s tau tau0 Lambda J Omega_r Omega_m Omega_k Omega_Lambda zeta Omega_b", positive=True)
    f = sp.Function("f")
    check("4 (tau0 - tau) + 6 tau = 4 tau0 + 2 tau", 4 * (tau0 - tau) + 6 * tau - (4 * tau0 + 2 * tau))
    H = sp.sqrt(L / 3 + f(a))
    check("d/dLambda of 1/(a^2 H) at fixed a is -1/(6 a^2 H^3), so delta tau = -(delta Lambda/6) J and delta ln a = a H J delta Lambda/6",
          sp.diff(1 / (a ** 2 * H), L) + 1 / (6 * a ** 2 * H ** 3))
    g = Or + Om * s ** 2 + Ok * s ** 4 + OL * s ** 8
    E = sp.sqrt(Or / a ** 4 + Om / a ** 3 + Ok / a ** 2 + OL)
    Es = sp.sqrt(g) / s ** 4
    check("E(a = s^2) = sqrt(g)/s^4", sp.simplify(E.subs(a, s ** 2) ** 2 - Es ** 2))
    check("d tau = da/(a^2 E) = 2 s ds/sqrt(g)", 2 * s / (s ** 4 * Es) - 2 * s / sp.sqrt(g))
    check("dJ = da/(a^2 E^3) = 2 s^9 ds/g^(3/2)", 2 * s / (s ** 4 * Es ** 3) - 2 * s ** 9 / g ** sp.Rational(3, 2))
    A = s ** 2 * Es * J / 6
    dtau = 2 * s / sp.sqrt(g)
    check("numerator integrand (tau0-tau)^3 a A dtau = (tau0-tau)^3 J s ds/3", s ** 2 * A * dtau - J * s / 3)
    check("denominator integrand a^2 A dtau = s^3 J ds/3", s ** 4 * A * dtau - s ** 3 * J / 3)
    check("kappa rho_b a^4 = 3 Omega_b a in units of H0 with a0 = 1", (3 * Ob / a ** 3) * a ** 4 - 3 * Ob * a)
    # matter only: g = s^2, tau = 2 s, J = 2 s^7/7, tau0 = 2
    t = 2 * s
    j = sp.integrate(2 * s ** 9 / (s ** 2) ** sp.Rational(3, 2), s)
    check("matter only: J = 2 s^7/7", j - 2 * s ** 7 / 7)
    top = sp.integrate((2 - t) ** 3 * j * s, (s, 0, 1))
    bottom = sp.integrate(s ** 3 * (2 - t) ** 2 * (8 + 2 * t) * j, (s, 0, 1))
    check("matter only: numerator integral = 4/3465", top - sp.Rational(4, 3465))
    check("matter only: denominator integral = 8/539", bottom - sp.Rational(8, 539))
    check("matter only: ratio = 7/90, so -Omega_k = (7/30) zeta Omega_b", 3 * zeta * Ob * top / bottom - sp.Rational(7, 30) * zeta * Ob)
    print("%d identities hold (SymPy %s)" % (sum(DONE), sp.__version__) if all(DONE) else "%d of %d identities FAIL" % (DONE.count(False), len(DONE)))
    return 0 if all(DONE) else 1


if __name__ == "__main__":
    sys.exit(main())
