"""Symbolic rederivation of the exact statements about the complete sequestering universe. Nothing is copied from the Lean module.

Units as in sequester_slope_checks.py. A dot is a proper-time derivative, taken along the flow
    a' = a h,   x' = y,   y' = -3 h y - 3 sig,   h' = acc - h^2,
with the constraint h^2 = F and the acceleration acc.
"""
import math

import sympy as sp

a, h, x, y, sig, r, t, xi, p = sp.symbols("a h x y sigma r tau x_i p", positive=True)
F = 1/a**3 + r/a**4 + y**2/6 + sig*x - 1/a**2
ACC = -sp.Rational(1, 2)/a**3 - r/a**4 - y**2/3 + sig*x
DONE = []


def dot(f, acc=ACC):
    return sp.diff(f, a)*a*h + sp.diff(f, x)*y + sp.diff(f, y)*(-3*h*y - 3*sig) + sp.diff(f, h)*(acc - h**2)


def zero(name, expression):
    assert sp.simplify(expression) == 0, (name, sp.simplify(expression))
    DONE.append(name)
    print("ok   ", name)


def main():
    on_shell = {h**2: F}
    zero("the flow keeps the Friedmann constraint", sp.expand(dot(h**2 - F)).subs(on_shell))
    zero("A1  (a^3 y)' = -3 sig a^3", dot(a**3*y) + 3*sig*a**3)
    zero("A6  (a^3 h)' = 3/2 + r/a + 3 sig a^3 x - 2a", sp.expand(dot(a**3*h)).subs(on_shell) - (sp.Rational(3, 2) + r/a + 3*sig*a**3*x - 2*a))

    # A2: the kinetic stretch of the collapse. y = -p/v with v = a^3, h = -|y|/sqrt 6.
    v = sp.symbols("v", positive=True)
    rate = 3*v*(-(p/v)/sp.sqrt(6))                      # v' = 3 a^3 h
    zero("A2  the volume falls at sqrt(3/2) p", rate + sp.sqrt(sp.Rational(3, 2))*p)
    kinetic = v*(p/v)**2/3                              # (Kin)' = a^3 y^2/3
    log_density = sp.diff(sp.log((p/v)**2/6), v)*rate   # (ln rho)'
    zero("A2  Kin gains p/(3 sqrt 6) per unit of ln rho", kinetic/log_density - p/(3*sp.sqrt(6)))

    # A3 and the two forms of the solving cutoff.
    kin, field, life, q_int, w_int, end, level = sp.symbols("Kin B T Q W E L_e", real=True)
    constraint = kin - 4*sig*field - life
    gain = p/(3*sp.sqrt(6))
    solved = sp.solve(sp.Eq(end, sp.Rational(3, 2)*life + r*q_int + 3*sig*field - 2*w_int), field)[0]
    without = constraint.subs(field, solved).subs(end, -p/sp.sqrt(6))
    zero("A6  the constraint without the potential", without - (kin + 4*p/(3*sp.sqrt(6)) + life + sp.Rational(4, 3)*r*q_int - sp.Rational(8, 3)*w_int))
    first = level - constraint/gain
    zero("A3  ln rho* = L_e - 3 sqrt6 (Kin - 4 sig B - T)/p", first - (level - 3*sp.sqrt(6)*(kin - 4*sig*field - life)/p))
    zero("A3  second form, with the curvature integral",
         first.subs(field, solved).subs(end, -p/sp.sqrt(6))
         - (level - 4 - 3*sp.sqrt(6)*(kin + life + sp.Rational(4, 3)*r*q_int - sp.Rational(8, 3)*w_int)/p))

    # A4: closed dust with a constant vacuum U. Static radius and critical vacuum.
    radius, vacuum = sp.symbols("a_s U", positive=True)
    static = sp.solve([1/radius**3 + vacuum - 1/radius**2, vacuum - 1/(2*radius**3)], [radius, vacuum], dict=True)
    assert static == [{radius: sp.Rational(3, 2), vacuum: sp.Rational(4, 27)}], static
    DONE.append("A4  static radius 3/2, critical vacuum 4/27")
    print("ok   ", DONE[-1])
    turn = sp.symbols("a_t", positive=True)
    zero("A4  acceleration at the turn", (1/turn**2 - 1/turn**3) - 1/(2*turn**3) - (1 - sp.Rational(3, 2)/turn)/turn**2)

    # A5: the regular start and the starting values of the running ratios.
    for era, scale, rate_h, start, expect in [
            ("dust", (3*t/2)**sp.Rational(2, 3), 2/(3*t), xi - sig*t**2/2,
             dict(v=t/3, k=sig**2*t**3/15, b=xi*t/3 - sig*t**3/10, w=sp.Rational(2, 5)/sp.sqrt(a), q=2/a**sp.Rational(5, 2))),
            ("radiation", sp.sqrt(2*sp.sqrt(r)*t), 1/(2*t), xi - 3*sig*t**2/5,
             dict(v=2*t/5, k=8*sig**2*t**3/75, b=2*xi*t/5 - 2*sig*t**3/15, w=1/(3*sp.sqrt(r)), q=1/(sp.sqrt(r)*a**2)))]:
        zero(f"A5  {era}: the expansion rate of the era", sp.diff(scale, t)/scale - rate_h)
        zero(f"A5  {era}: the start solves the field equation", sp.diff(start, t, 2) + 3*rate_h*sp.diff(start, t) + 3*sig)
        s = sp.symbols("s", positive=True)
        cube = scale**3
        ratios = dict(v=sp.integrate(cube.subs(t, s), (s, 0, t))/cube,
                      k=sp.integrate((cube*sp.diff(start, t)**2/3).subs(t, s), (s, 0, t))/cube,
                      b=sp.integrate((cube*start).subs(t, s), (s, 0, t))/cube,
                      w=sp.integrate(scale.subs(t, s), (s, 0, t))/cube,
                      q=sp.integrate((1/scale).subs(t, s), (s, 0, t))/cube)
        for key, value in ratios.items():
            zero(f"A5  {era}: starting value of {key}", value - expect[key].subs(a, scale))

    # The late-time limit: no matter, no curvature.
    zero("limit  (a^3 h)' = 3 sig a^3 x", sp.expand(dot(a**3*h, acc=-y**2/3 + sig*x)).subs(h**2, y**2/6 + sig*x) - 3*sig*a**3*x)
    volume = sp.symbols("Vol", positive=True)
    zero("limit  mean field -1/sqrt 6", (-(3*sig*volume)/sp.sqrt(6))/(3*sig*volume) + 1/sp.sqrt(6))

    # The second route: conformal time, d tau = a d eta, without radiation.
    conformal_a = a*dot(a**2*h).subs(r, 0)               # a_eta = a^2 h
    zero("second route  a_eta_eta", sp.expand(conformal_a).subs(h**2, F.subs(r, 0)) - (sp.Rational(1, 2) - a - a*(a*y)**2/6 + 2*sig*x*a**3))
    zero("second route  x_eta_eta", a*dot(a*y) - (-2*(a*h)*(a*y) - 3*sig*a**2))

    # The four cutoffs, typed again from CODATA 2022.
    hbar_gev_s, mpc_m, planck_gev = 6.582119569e-25, 3.0856775814913673e22, 1.220890e19
    hubble_gev = hbar_gev_s*70e3/mpc_m
    critical = 3*hubble_gev**2*planck_gev**2/(8*math.pi)
    levels = [math.log(value/critical) for value in (1e-12, 1e8, planck_gev**4/(8*math.pi)**2, planck_gev**4)]
    assert [round(value, 2) for value in levels] == [79.21, 125.26, 276.19, 282.64], levels
    print("ok    cutoffs", [round(value, 3) for value in levels])
    print(f"{len(DONE) + 1} symbolic and numerical identities hold.")


if __name__ == "__main__":
    main()
