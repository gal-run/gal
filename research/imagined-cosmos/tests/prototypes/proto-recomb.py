"""Cross-implementation prototype (fixed-step Simpson; agreement with the TS adaptive path is discretization-limited to ~2e-5 observed, pinned at 1e-4): recombination-consistent early sector for the
matter-exchange running-vacuum variant.

An independent *implementation* of the same equations and fitting formulas
(not an independent derivation): it cross-checks the TypeScript arithmetic
and wiring, not the physics choices, which are shared by construction.
Committed as the cross-check artifact for the exchange early sector in
src/lib/physics/early.ts (values pinned in tests/physics-regression.test.cjs
at 1e-4 relative; observed agreement <= 2e-5). The regression suite
executes this prototype and diffs stdout against
tests/prototypes/proto-recomb.expected.txt (captured 2026-11-08), so
prototype/TS drift fails the build; run manually:

    python3 tests/prototypes/proto-recomb.py | diff - tests/prototypes/proto-recomb.expected.txt

Expected (excerpt):
    nu=+0.000 z*=1091.915 ... rs*=144.4078 rd=147.0416 R=1.74944 lA=301.6230
    nu=+0.010 z*=1096.140 ... rs*=154.5558 rd=159.3743 R=1.79072 lA=288.4680

Exchange background (radiation-extended):
  E^2 = [Or(1+z)^4 + Om(1+z)^{3(1-nu)} + OL - nu] / (1-nu),  flatness.

Method (ratio-anchored):
- z*, z_d from HS96/EH98 fitting formulas evaluated at *locally matched*
  effective densities om_eff = om * (1+z_ref)^{-3 nu}/(1-nu) (same for wb),
  solved by fixed point in z_ref. At nu=0 this is the plain formula.
- r_s*, r_d = calibrated nu=0 fit values times the ratio of exact sound-
  horizon integrals (exchange / standard), so nu=0 anchors exactly to the
  Cuesta/EH98 calibrated pair and only the nu-dependence rides on integrals.
- chi(z*) from the true exchange E(z); R, l_A as in the TS pipeline.
"""
import math

C = 299792.458
WG_H2 = 2.469e-5
WR_H2 = WG_H2 * (1 + 0.2271 * 3.046)
WNU_H2 = 0.000645


def simpson(f, a, b, n=20000):
    if n % 2:
        n += 1
    h = (b - a) / n
    s = f(a) + f(b)
    s += 4 * sum(f(a + h * i) for i in range(1, n, 2))
    s += 2 * sum(f(a + h * i) for i in range(2, n, 2))
    return s * h / 3


def z_star(wm, wb):
    g1 = 0.0783 * wb**-0.238 / (1 + 39.5 * wb**0.763)
    g2 = 0.56 / (1 + 21.1 * wb**1.81)
    return 1048 * (1 + 0.00124 * wb**-0.738) * (1 + g1 * wm**g2)


def z_drag(wm, wb):
    b1 = 0.313 * wm**-0.419 * (1 + 0.607 * wm**0.674)
    b2 = 0.238 * wm**0.223
    return 1291 * wm**0.251 / (1 + 0.659 * wm**0.828) * (1 + b1 * wb**b2)


def eff_factor(nu, zref):
    return (1 + zref) ** (-3 * nu) / (1 - nu)


def z_star_ex(nu, wm, wb):
    z = z_star(wm, wb)
    for _ in range(100):
        f = eff_factor(nu, z)
        zn = z_star(wm * f, wb * f)
        if abs(zn - z) < 1e-10:
            return zn
        z = zn
    raise RuntimeError(f"z_star_ex did not converge (nu={nu}, wm={wm}, wb={wb})")


def z_drag_ex(nu, wm, wb):
    z = z_drag(wm, wb)
    for _ in range(100):
        f = eff_factor(nu, z)
        zn = z_drag(wm * f, wb * f)
        if abs(zn - z) < 1e-10:
            return zn
        z = zn
    raise RuntimeError(f"z_drag_ex did not converge (nu={nu}, wm={wm}, wb={wb})")


def _e2_checked(value, nu):
    # Mirror the TS fail-closed guards: never clamp an invalid E^2.
    if not (1 - nu > 0):
        raise ValueError(f"requires 1 - nu > 0 (got nu={nu})")
    if not (math.isfinite(value) and value > 0):
        raise ValueError(f"E^2 <= 0 (nu={nu})")
    return value


def exch_E(z, nu, om0, h):
    or0 = WR_H2 / h**2
    ol0 = 1 - om0 - or0
    zp1 = 1 + z
    return math.sqrt(_e2_checked((or0 * zp1**4 + om0 * zp1 ** (3 * (1 - nu)) + ol0 - nu) / (1 - nu), nu))


def rs_integral(z, nu, om0, h, wb, exchange):
    or0 = WR_H2 / h**2
    ol0 = 1 - om0 - or0
    rb_pre = 3 * wb / (4 * WG_H2)
    pw = 1 + 3 * nu if exchange else 1.0

    def integrand(a):
        cs = 1 / math.sqrt(3 * (1 + rb_pre * a**pw))
        a2e = math.sqrt(_e2_checked((or0 + om0 * a**pw + (ol0 - nu) * a**4) / (1 - nu), nu))
        return cs / a2e

    return simpson(integrand, 0.0, 1 / (1 + z))


def rd_fit(wm, wb):
    wcb = wm - WNU_H2
    wbe = wb
    wnu = WNU_H2
    # division by exp(+x^2) == published exp(-72.3*(wnu+0.0006)^2) numerator (1/0.1176^2 = 72.3)
    return 55.154 / (wcb**0.25351 * wbe**0.12807 * math.exp(((wnu + 0.0006) / 0.1176) ** 2))


def rs_star_fit(wm, wb):
    T = 2.7255
    zeq = 2.5e4 * wm * (T / 2.7) ** -4
    keq = 7.46e-2 * wm * (T / 2.7) ** -2
    zs = z_star(wm, wb)
    r_star = 31.5 * wb * (T / 2.7) ** -4 * (1e3 / zs)
    r_eq = 31.5 * wb * (T / 2.7) ** -4 * (1e3 / zeq)
    return (2 / 3 / keq) * math.sqrt(6 / r_eq) * math.log(
        (math.sqrt(1 + r_star) + math.sqrt(r_star + r_eq)) / (1 + math.sqrt(r_eq))
    )


def predictions_ex(nu, om0, h, wb):
    wm = om0 * h * h
    zs = z_star_ex(nu, wm, wb)
    zd = z_drag_ex(nu, wm, wb)
    zs0 = z_star(wm, wb)
    zd0 = z_drag(wm, wb)
    chi = simpson(lambda z: 1 / exch_E(z, nu, om0, h), 0.0, zs, n=4000)
    cH0 = C / (100 * h)
    rs_star = rs_star_fit(wm, wb) * rs_integral(zs, nu, om0, h, wb, True) / rs_integral(zs0, 0, om0, h, wb, False)
    rd = rd_fit(wm, wb) * rs_integral(zd, nu, om0, h, wb, True) / rs_integral(zd0, 0, om0, h, wb, False)
    return {
        "zStar": zs, "zDrag": zd, "rsStar": rs_star, "rd": rd,
        "R": math.sqrt(om0) * chi, "lA": math.pi * chi * cH0 / rs_star,
        "beta": cH0 / rd,
    }


# Planck prior chi2 (Chen+2019 LCDM row)
PRIOR = (1.7502, 301.471, 0.02236)
SIG = (0.0046, 0.09, 0.00015)
CORR = ((1, 0.46, -0.66), (0.46, 1, -0.33), (-0.66, -0.33, 1))


def cmb_chi2(pred, wb):
    r = [pred["R"] - PRIOR[0], pred["lA"] - PRIOR[1], wb - PRIOR[2]]
    cov = [[CORR[i][j] * SIG[i] * SIG[j] for j in range(3)] for i in range(3)]
    # 3x3 solve via Cramer
    def det3(m):
        return sum(m[0][i] * (m[1][(i + 1) % 3] * m[2][(i + 2) % 3] - m[1][(i + 2) % 3] * m[2][(i + 1) % 3]) for i in range(3))

    d = det3(cov)
    x = []
    for k in range(3):
        m = [[r[i] if j == k else cov[i][j] for j in range(3)] for i in range(3)]
        x.append(det3(m) / d)
    return sum(r[i] * x[i] for i in range(3))


if __name__ == "__main__":
    om0, h, wb = 0.315, 0.674, 0.02237
    for nu in (-0.02, -0.01, 0.0, 0.005, 0.01, 0.02):
        p = predictions_ex(nu, om0, h, wb)
        print(
            f"nu={nu:+.3f} z*={p['zStar']:.3f} zd={p['zDrag']:.3f} "
            f"rs*={p['rsStar']:.4f} rd={p['rd']:.4f} R={p['R']:.5f} "
            f"lA={p['lA']:.4f} beta={p['beta']:.4f} cmbChi2={cmb_chi2(p, wb):.3f}"
        )
