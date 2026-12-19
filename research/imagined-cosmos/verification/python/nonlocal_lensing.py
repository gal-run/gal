"""Lensing of the microwave background and cosmic shear in Deser and Woodard's 2019 nonlocal model.

Registered in private record monorepo#5518 comment 7566377757 .
Usage: nonlocal_lensing.py <nonlocal-lensing-identities.json> <result.json>

Background, F and growth come from the merged nonlocal_growth.py, unchanged: branch A on the Planck 2018 inputs, both
models started at z_i = 99 with delta = a, delta' = delta. Above z_i both models have delta = a; above z = 99, Sigma = 1.
Limber in linear theory, N = ln a:
    C(L) ~ int dN (c/H0) e^-N / E(N) g(N)^2 e^-2N Sigma^2 delta^2 P0((L + 1/2)/chi),
with g = (chi* - chi)/chi* for the microwave background and g = int_z n(z') (1 - chi/chi') dz' for a source
distribution n(z) ~ z^2 exp[-(z/z0)^1.5]. Every result is a ratio model/LambdaCDM on the identical background,
so the prefactors cancel. P0(k) = k^n_s T(k)^2 with the Eisenstein-Hu no-wiggle T (BBKS as a control).
"""
import json
import math
import sys
import warnings

import numpy
import scipy
from scipy import integrate, interpolate, optimize

import nonlocal_growth as ng

UNIT = "COSMOS-NONLOCAL-LENSING-20261209"
H = ng.PLANCK["h0"] / 100.0
OM = ng.PLANCK["om"]
SIGMA8 = ng.PLANCK["sigma8"]
OB_H2, N_S, T_CMB = 0.02236, 0.9649, 2.7255
C_OVER_H0 = ng.C_KMS / ng.PLANCK["h0"]
Z_SWITCH = 99.0
Z_STAR, Z_STAR_CONTROLS = 1090.0, (1080.0, 1100.0)
L_LIST = numpy.arange(8, 401)
L_REPORT = (8, 40, 100, 200, 400)
ELL_LIST = numpy.arange(100, 1001)
ELL_REPORT = (100, 300, 1000)
MEDIANS = (0.5, 0.7, 0.9)
Z_SOURCE_MAX, Z_TAIL = 6.0, 12.0
CMB = dict(value=0.589, sigma=0.020, prediction_sigma=0.0068)
SHEAR = {"KiDS-1000": (0.759, 0.024), "DES Y3": (0.759, 0.025), "DES Y3 + KiDS-1000": (0.790, 0.018)}
S8_PLANCK_SIGMA = 0.016
REPORT_Z = (0.0, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0)
GL_X, GL_W = numpy.polynomial.legendre.leggauss(8)
SEGMENTS_HIGH, SEGMENT_WIDTH = 64, 1.0 / 64.0


def transfer_eh(k):
    """Eisenstein and Hu (1998) eqs. 26 and 28 to 31, no-wiggle form; k in 1/Mpc."""
    om_h2 = OM * H * H
    fb = OB_H2 / om_h2
    theta = T_CMB / 2.7
    s = 44.5 * math.log(9.83 / om_h2) / math.sqrt(1.0 + 10.0 * OB_H2 ** 0.75)
    alpha = 1.0 - 0.328 * math.log(431.0 * om_h2) * fb + 0.38 * math.log(22.3 * om_h2) * fb * fb
    gamma = OM * H * (alpha + (1.0 - alpha) / (1.0 + (0.43 * k * s) ** 4))
    q = k / H * theta * theta / gamma
    l0 = numpy.log(2.0 * math.e + 1.8 * q)
    c0 = 14.2 + 731.0 / (1.0 + 62.5 * q)
    return l0 / (l0 + c0 * q * q)


def transfer_bbks(k):
    """Bardeen, Bond, Kaiser and Szalay (1986) with Sugiyama's (1995) shape parameter; k in 1/Mpc."""
    ob = OB_H2 / (H * H)
    gamma = OM * H * math.exp(-ob - math.sqrt(2.0 * H) * ob / OM)
    q = k / H / gamma
    return numpy.log(1.0 + 2.34 * q) / (2.34 * q) * (1.0 + 3.89 * q + (16.1 * q) ** 2 + (5.46 * q) ** 3 + (6.71 * q) ** 4) ** -0.25


def p0(k, shape):
    return k ** N_S * shape(k) ** 2


class Model:
    def __init__(self, cos, bg, z_i):
        self.cos, self.bg, self.z_i = cos, bg, z_i
        self.n_i = -math.log(1.0 + z_i)
        self.gm = ng.growth(cos, bg, 6.0, z_i, 0.0)
        self.gl = ng.growth(cos, None, 6.0, z_i, 0.0)

    def sigma(self, n):
        return 1.0 / self.bg.values(n)["F"] if n >= -math.log(1.0 + Z_SWITCH) else 1.0

    def deltas(self, n):
        if n < self.n_i:
            return math.exp(n), math.exp(n)
        return float(self.gm.sol(n)[0]), float(self.gl.sol(n)[0])


def inv_e(cos, z):
    return 1.0 / math.sqrt(cos.e2(-math.log(1.0 + z)))


def chi_of(cos, zs):
    """Comoving distance in Mpc at increasing redshifts, by cumulative adaptive quadrature."""
    out, prev, acc = [], 0.0, 0.0
    for z in zs:
        acc += integrate.quad(lambda zz: inv_e(cos, zz), prev, z, epsabs=0.0, epsrel=1e-13, limit=200)[0]
        out.append(C_OVER_H0 * acc)
        prev = z
    return numpy.array(out)


def nodes(n_low, n_high, width):
    count = max(1, int(math.ceil((n_high - n_low) / width - 1e-9)))
    edges = numpy.linspace(n_low, n_high, count + 1)
    ns, ws = [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        ns.extend(0.5 * (hi - lo) * GL_X + 0.5 * (hi + lo))
        ws.extend(0.5 * (hi - lo) * GL_W)
    return numpy.array(ns), numpy.array(ws)


def tabulate(model, n_low):
    """Gauss-Legendre nodes in N from n_low to 0 with what every integrand needs."""
    n_sw = -math.log(1.0 + Z_SWITCH)
    parts = []
    if n_low < n_sw:
        parts.append(nodes(n_low, n_sw, (n_sw - n_low) / SEGMENTS_HIGH))
    parts.append(nodes(max(n_low, n_sw), 0.0, SEGMENT_WIDTH))
    ns = numpy.concatenate([p[0] for p in parts])
    ws = numpy.concatenate([p[1] for p in parts])
    zs = numpy.expm1(-ns)
    order = numpy.argsort(zs)
    chi = numpy.empty_like(zs)
    chi[order] = chi_of(model.cos, zs[order])
    sig = numpy.array([model.sigma(n) for n in ns])
    dm, dl = numpy.array([model.deltas(n) for n in ns]).T
    jac = numpy.array([C_OVER_H0 * math.exp(-n) * inv_e(model.cos, z) * math.exp(-2.0 * n) for n, z in zip(ns, zs)])
    return dict(n=ns, w=ws, z=zs, chi=chi, sigma=sig, dm=dm, dl=dl, jac=jac)


def ratio(tab, kernel, multipoles, shape):
    """C(model)/C(LambdaCDM) for each multipole."""
    base = tab["w"] * tab["jac"] * kernel ** 2
    model_w = base * (tab["sigma"] * tab["dm"]) ** 2
    lcdm_w = base * tab["dl"] ** 2
    out = []
    for ell in multipoles:
        pk = p0((ell + 0.5) / tab["chi"], shape)
        out.append(float(numpy.sum(model_w * pk) / numpy.sum(lcdm_w * pk)))
    return numpy.array(out)


def cmb_ratio(model, z_star, shape):
    tab = tabulate(model, -math.log(1.0 + z_star))
    chi_star = chi_of(model.cos, [z_star])[0]
    return ratio(tab, (chi_star - tab["chi"]) / chi_star, L_LIST, shape), chi_star


def smail_z0(median):
    t_m = optimize.brentq(lambda t: 1.0 - (1.0 + t) * math.exp(-t) - 0.5, 0.1, 10.0, xtol=1e-15, rtol=1e-15)
    return median / t_m ** (2.0 / 3.0)


def shear_ratio(model, median, shape):
    z0 = smail_z0(median)
    norm = 2.0 * z0 ** 3 / 3.0
    nz = lambda z: z * z * math.exp(-(z / z0) ** 1.5) / norm
    tail = lambda z: (1.0 + (z / z0) ** 1.5) * math.exp(-(z / z0) ** 1.5)          # int_z^inf n
    grid = numpy.linspace(0.0, Z_TAIL, 24001)
    chi_grid = chi_of(model.cos, grid)
    chi_spline = interpolate.CubicSpline(grid, chi_grid)
    tab = tabulate(model, -math.log(1.0 + Z_SOURCE_MAX))
    b = numpy.array([integrate.quad(lambda zz: nz(zz) / chi_spline(zz), z, Z_TAIL, epsabs=0.0, epsrel=1e-12, limit=400)[0]
                     for z in tab["z"]])
    g = numpy.array([tail(z) for z in tab["z"]]) - tab["chi"] * b
    return ratio(tab, g, ELL_LIST, shape), z0


def label(n, probe):
    if n >= 5.0:
        return "excluded by " + probe
    if n >= 3.0:
        return "disfavoured by " + probe
    if n >= 2.0:
        return "in tension with " + probe
    return "consistent with " + probe


def summary_of(rs, ells, report):
    i = int(numpy.argmin(rs))
    return dict(at=[dict(multipole=int(e), R=float(rs[list(ells).index(e)])) for e in report],
                minimum=float(rs[i]), multipole_of_minimum=int(ells[i]), maximum=float(numpy.max(rs)), mean=float(numpy.mean(rs)))


def main(identities_path, out_path):
    identities = json.load(open(identities_path))
    if not identities["established"] or identities["sigma"] != "1/F":
        result = dict(unit=UNIT, verdict=dict(summary="lensing potential not established"))
        json.dump(result, open(out_path, "w"), indent=1)
        print("verdict:", result["verdict"]["summary"])
        return 0
    orad = ng.PLANCK["or_h2"] / H ** 2
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        cos = ng.Cosmos(OM, orad)
        bg = ng.Background(cos, "A")
        model = Model(cos, bg, 99.0)
        dm0, dl0 = model.deltas(0.0)
        table = []
        for z in REPORT_Z:
            n = -math.log(1.0 + z)
            s = model.sigma(n)
            a_, b_ = model.deltas(n)
            table.append(dict(z=z, F=bg.values(n)["F"], Sigma=s, delta_ratio=a_ / b_, lensing_factor=(s * a_ / b_) ** 2))
        f_i = bg.values(-math.log(100.0))
        r_cmb, chi_star = cmb_ratio(model, Z_STAR, transfer_eh)
        cmb = summary_of(r_cmb, L_LIST, L_REPORT)
        p_lcdm = SIGMA8 * OM ** 0.25
        p_model = p_lcdm * math.sqrt(cmb["minimum"])
        sig_tot = math.hypot(CMB["sigma"], CMB["prediction_sigma"])
        n_c = (p_model - CMB["value"]) / sig_tot
        controls = dict(
            bbks=summary_of(cmb_ratio(model, Z_STAR, transfer_bbks)[0], L_LIST, L_REPORT)["minimum"],
            z_star={str(zs): summary_of(cmb_ratio(model, zs, transfer_eh)[0], L_LIST, L_REPORT)["minimum"] for zs in Z_STAR_CONTROLS},
            z_i_49=summary_of(cmb_ratio(Model(cos, bg, 49.0), Z_STAR, transfer_eh)[0], L_LIST, L_REPORT)["minimum"])
        shear = {}
        for med in MEDIANS:
            rs, z0 = shear_ratio(model, med, transfer_eh)
            shear[str(med)] = dict(z0=z0, **summary_of(rs, ELL_LIST, ELL_REPORT))
        r_w = min(v["minimum"] for v in shear.values())
        s8_lcdm = SIGMA8 * math.sqrt(OM / 0.3)
        s8_model = s8_lcdm * math.sqrt(r_w)
        surveys = {name: dict(S8=val, upper_error=err, n=(s8_model - val) / math.hypot(err, S8_PLANCK_SIGMA))
                   for name, (val, err) in SHEAR.items()}
        shear_bbks = min(float(numpy.min(shear_ratio(model, med, transfer_bbks)[0])) for med in MEDIANS)
    cmb_label = label(n_c, "CMB lensing")
    shear_label = label(surveys["DES Y3 + KiDS-1000"]["n"], "cosmic shear in linear theory")
    result = dict(
        unit=UNIT,
        versions=dict(python=sys.version.split()[0], numpy=numpy.__version__, scipy=scipy.__version__),
        inputs=dict(om=OM, h0=ng.PLANCK["h0"], sigma8=SIGMA8, or_h2=ng.PLANCK["or_h2"], ob_h2=OB_H2, n_s=N_S, z_star=Z_STAR,
                    z_i=99.0, branch="A", cmb=CMB, shear=SHEAR, s8_planck_sigma=S8_PLANCK_SIGMA),
        identities=dict(sigma=identities["sigma"], established=identities["established"]),
        today=dict(F=bg.values(0.0)["F"], Sigma=model.sigma(0.0), sigma8_model=SIGMA8 * dm0 / dl0, delta_ratio=dm0 / dl0),
        start=dict(F_minus_1_at_z99=f_i["F"] - 1.0, V_at_z99=f_i["V"]),
        table=table,
        cmb=dict(chi_star=chi_star, ratio=cmb, p_lcdm=p_lcdm, p_model=p_model, sigma_total=sig_tot, n=n_c,
                 n_lcdm=(p_lcdm - CMB["value"]) / sig_tot, controls=controls, label=cmb_label),
        shear=dict(per_median=shear, R_min=r_w, s8_lcdm=s8_lcdm, s8_model=s8_model, surveys=surveys, R_min_bbks=shear_bbks,
                   label=shear_label),
        verdict=dict(summary=cmb_label + "; " + shear_label + ", no screening", validated_alternative=False,
                     reason="f encodes the measured dark-energy fraction; the acceleration scale is an input"),
        numerics=dict(warnings=[str(w.message) for w in caught], gauss_legendre_nodes=len(GL_X), segment_width=SEGMENT_WIDTH),
    )
    json.dump(result, open(out_path, "w"), indent=1)
    print("Sigma today: %.6f | sigma8 model: %.4f | table: %s" % (result["today"]["Sigma"], result["today"]["sigma8_model"],
          [(r["z"], round(r["Sigma"], 4), round(r["delta_ratio"], 4)) for r in table]))
    print("CMB: R min %.5f at L=%d, max %.5f | P model %.4f | n_C %.2f (LCDM %.2f) | %s" % (
        cmb["minimum"], cmb["multipole_of_minimum"], cmb["maximum"], p_model, n_c, result["cmb"]["n_lcdm"], cmb_label))
    print("controls:", controls)
    print("shear: R min %.5f | S8 model %.4f | n %s | %s" % (r_w, s8_model, {k: round(v["n"], 2) for k, v in surveys.items()}, shear_label))
    print("verdict:", result["verdict"]["summary"], "| warnings:", len(caught))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
