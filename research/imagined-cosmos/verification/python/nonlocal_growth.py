"""Growth of structure in Deser and Woodard's 2019 nonlocal model against the SDSS DR16 measurements.

Registered in private record monorepo#5405 comment 7432303455 .
Usage: nonlocal_growth.py <identities.json> <data directory> <result.json>

Time variable N = ln a, prime = d/dN, y = (Om/Or) a, K = OL Or^3 / Om^4. Scaled state:
    x1 = X'/y, y1 = Y'/y^2, q1 = (Fb' + 2 Fb)/(K y^4), F1 = Fb/(K y^4), Xs = X/y, Ys = Y/y^2,
    v = V/(K y^3), u = V'/(K y^3), f1 = f/(K y^4), with Fb = U + f and F = 1 + Fb.
"""
import json
import math
import os
import sys
import warnings

import numpy
import scipy
from scipy import integrate, optimize

N_START = -45.0
RTOL, ATOL = 1e-11, 1e-16
C_KMS = 299792.458
PLANCK = dict(om=0.3166, om_sigma=0.0084, h0=67.27, sigma8=0.8120, r_drag=147.05, or_h2=4.184e-5)
PUBLISHED = dict(
    deser_woodard=dict(om=0.3153, ratio=3403.0, slope=1.1, offset=16.7),
    ding_deng=dict(om=0.315, orad=9.265e-5, slope=2.153, offset=16.97, pole_n=-0.328, gdot=0.717))
LLR = dict(biskupek_2021=(-5.0e-15, 9.6e-15), hofmann_2018=(7.1e-14, 7.6e-14))
BLOCKS = ("sdss_MGS_FSBAO_DVfs8", "sdss_DR12_LRG_FSBAO_DMDHfs8", "sdss_DR16_LRG_FSBAO_DMDHfs8", "sdss_DR16_QSO_FSBAO_DMDHfs8")
ELG = dict(z=0.85, value=0.315, sigma=0.095)
Z_BRANCHES = (-12.0, -16.0, -20.0, -30.0, -45.0)
WINDOWS = (1.0, 5.0, 20.0)


class Cosmos:
    def __init__(self, om, orad):
        self.om, self.orad, self.ol = om, orad, 1.0 - om - orad
        self.r = om / orad
        self.k = self.ol * orad ** 3 / om ** 4

    def e2(self, n):
        return self.orad * math.exp(-4.0 * n) + self.om * math.exp(-3.0 * n) + self.ol

    def xi(self, n):
        return -(4.0 * self.orad * math.exp(-4.0 * n) + 3.0 * self.om * math.exp(-3.0 * n)) / (2.0 * self.e2(n))

    def big_a(self, n):
        """(2 + xi)/y without cancellation."""
        return (0.5 * self.om * math.exp(-3.0 * n) + 2.0 * self.ol) / (self.e2(n) * self.r * math.exp(n))

    def source(self, n):
        """6 OL / (h^2 K y^4)."""
        return 6.0 * self.orad * math.exp(-4.0 * n) / self.e2(n)

    def y(self, n):
        return self.r * math.exp(n)


def base_rhs(cos, n, s):
    x1, y1, q1, f1cap, xs, ys = s[:6]
    xi = cos.xi(n)
    return [-(4.0 + xi) * x1 - 6.0 * cos.big_a(n), -(5.0 + xi) * y1 + x1 * x1, -(7.0 + xi) * q1 - cos.source(n),
            q1 - 6.0 * f1cap, x1 - xs, y1 - 2.0 * ys]


def full_rhs(cos, n, s):
    x1, y1, q1, f1cap = s[:4]
    v, u, f1 = s[6:9]
    p = q1 - 2.0 * f1cap
    a_ = cos.big_a(n)
    return base_rhs(cos, n, s) + [u - 3.0 * v, -(6.0 + cos.xi(n)) * u - 12.0 * a_ * (x1 / y1) * v - 6.0 * a_ * p / y1,
                                  -4.0 * f1 + p + 2.0 * x1 * v]


def solve(rhs, span, start):
    out = integrate.solve_ivp(rhs, span, start, method="DOP853", rtol=RTOL, atol=ATOL, dense_output=True)
    if not out.success:
        raise RuntimeError(out.message)
    return out


class Background:
    """One branch of the reconstruction. kind: 'A' (authors), 'Z' (zero data at n_i), 'S' (eq. 44 imposed at n_i)."""

    def __init__(self, cos, kind, n_i=None):
        self.cos, self.kind, self.n_i = cos, kind, n_i
        base0 = [-1.5, 0.75, -1.2, -0.2, -1.5, 0.375]
        if kind == "A":
            lny = math.log(cos.y(N_START))
            v0 = 16.0 / 35.0 * lny
            self.n_on = N_START
            start = base0 + [v0, 16.0 / 35.0 + 3.0 * v0, -12.0 / 35.0 * lny - 4.0 / 35.0]
        else:
            self.n_on = n_i
            if n_i > N_START:
                first = solve(lambda n, s: base_rhs(cos, n, s), (N_START, n_i), base0)
                base_i = list(first.y[:, -1])
            else:
                base_i = base0
            if kind == "Z":
                start = base_i + [0.0, 0.0, base_i[3]]
            else:
                start = base_i + self.series_44(cos.y(n_i), base_i)
        self.sol = solve(lambda n, s: full_rhs(cos, n, s), (self.n_on, 0.0), start)

    @staticmethod
    def series_44(y, base_i):
        """v, u from eq. 44 of arXiv:1902.08075 (G = 2V) with every printed term; f1 from the same branch at leading orders."""
        gh = lambda w: w ** 3 - 7.0 / 8.0 * w ** 4 + 43.0 / 60.0 * w ** 5 - 85.0 / 144.0 * w ** 6
        big_g = lambda w: 32.0 / 35.0 * gh(w) * math.log(w) + 5.0 / 14.0 * w ** 4 - 1247.0 / 4200.0 * w ** 5 + 71117.0 / 302400.0 * w ** 6
        v = big_g(y) / (2.0 * y ** 3)
        step = 1e-4
        dv = (big_g(y * math.exp(step)) / (2.0 * (y * math.exp(step)) ** 3) - big_g(y * math.exp(-step)) / (2.0 * (y * math.exp(-step)) ** 3)) / (2.0 * step)
        return [v, dv + 3.0 * v, -12.0 / 35.0 * math.log(y) - 4.0 / 35.0]

    def state(self, n):
        return self.sol.sol(n)

    def values(self, n):
        cos = self.cos
        s = self.state(n)
        y = cos.y(n)
        ky3, ky4 = cos.k * y ** 3, cos.k * y ** 4
        p = s[2] - 2.0 * s[3]
        return dict(n=n, z=math.exp(-n) - 1.0, X=y * s[4], Y=y * y * s[5], dX=y * s[0], dY=y * y * s[1], Fb=ky4 * s[3], dFb=ky4 * p,
                    F=1.0 + ky4 * s[3], V=ky3 * s[6], dV=ky3 * s[7], f=ky4 * s[8], U=ky4 * (s[3] - s[8]))

    def constraint(self, n):
        """Residual of 3(Fb' + Fb) + (Y'V' - X'^2 V)/2 + 3 OL/h^2 relative to its largest term."""
        s = self.state(n)
        y = self.cos.y(n)
        terms = (3.0 * (s[2] - s[3]), 0.5 * y * (s[1] * s[7] - s[0] * s[0] * s[6]), 0.5 * self.cos.source(n))
        return abs(sum(terms)) / max(abs(t) for t in terms)

    def zeros(self, func, z_max=99.0, points=20001):
        grid = numpy.linspace(max(-math.log(1.0 + z_max), self.n_on), 0.0, points)
        vals = [func(self.values(n)) for n in grid]
        roots = []
        for a_, b_, fa, fb in zip(grid[:-1], grid[1:], vals[:-1], vals[1:]):
            if fa == 0.0 or fa * fb < 0.0:
                roots.append(optimize.brentq(lambda n: func(self.values(n)), a_, b_, xtol=1e-13, rtol=1e-12))
        return [dict(n=r, z=math.exp(-r) - 1.0) for r in roots]

    def fits(self):
        out = {}
        for z_max in WINDOWS:
            ns = numpy.linspace(-math.log(1.0 + z_max), 0.0, 200)
            pts = [(v["Y"], math.log(v["f"])) for v in (self.values(n) for n in ns) if v["f"] > 0.0]
            if len(pts) < 20:
                out["z<=%g" % z_max] = dict(points=len(pts))
                continue
            slope, intercept = numpy.polyfit([p[0] for p in pts], [p[1] for p in pts], 1)
            out["z<=%g" % z_max] = dict(points=len(pts), slope=float(slope), offset=float(-intercept / slope))
        return out


def growth(cos, bg, coefficient, z_i, n_stop):
    """delta'' + (2 + xi) delta' = (3/2) Om a^-3/h^2 mu delta from z_i with delta = a, delta' = delta. bg None: mu = 1."""
    def rhs(n, s):
        mu = 1.0
        if bg is not None:
            val = bg.values(n)
            mu = (val["F"] + 8.0 * val["V"]) / (val["F"] * (val["F"] + coefficient * val["V"]))
        return [s[1], -(2.0 + cos.xi(n)) * s[1] + 1.5 * cos.om * math.exp(-3.0 * n) / cos.e2(n) * mu * s[0]]
    n0 = -math.log(1.0 + z_i)
    return solve(rhs, (n0, n_stop), [math.exp(n0), math.exp(n0)])


def distances(cos, h0, r_drag, z):
    dh = C_KMS / (h0 * math.sqrt(cos.e2(-math.log(1.0 + z)))) / r_drag
    dm = C_KMS / h0 / r_drag * integrate.quad(lambda zz: 1.0 / math.sqrt(cos.e2(-math.log(1.0 + zz))), 0.0, z, epsabs=0.0, epsrel=1e-12)[0]
    return dict(DM=dm, DH=dh, DV=(z * dm * dm * dh) ** (1.0 / 3.0))


def read_blocks(directory):
    blocks = []
    for name in BLOCKS:
        rows = [line.split() for line in open(os.path.join(directory, name + ".txt")) if line.strip() and not line.startswith("#")]
        cov = numpy.loadtxt(os.path.join(directory, name + "_covtot.txt"))
        assert cov.shape == (len(rows), len(rows)), name
        blocks.append(dict(name=name, z=[float(r[0]) for r in rows], value=[float(r[1]) for r in rows],
                           kind=[r[2].split("_")[0] if not r[2].startswith("f_") else "fs8" for r in rows], cov=cov))
    return blocks


def chi2(blocks, cos, fs8, z_floor, variant):
    """fs8: function z -> f sigma8. Growth bins at z <= z_floor are removed with their rows and columns."""
    total, used = 0.0, []
    for b in blocks:
        keep = [i for i, (z, kind) in enumerate(zip(b["z"], b["kind"])) if not (kind == "fs8" and z <= z_floor)]
        if variant == "growth_only":
            keep = [i for i in keep if b["kind"][i] == "fs8"]
        if not keep:
            continue
        resid = []
        for i in keep:
            z, kind = b["z"][i], b["kind"][i]
            model = fs8(z) if kind == "fs8" else distances(cos, PLANCK["h0"], PLANCK["r_drag"], z)[kind]
            resid.append(b["value"][i] - model)
            if kind == "fs8":
                used.append(z)
        cov = b["cov"][numpy.ix_(keep, keep)]       # deleting rows and columns marginalises over them
        total += float(numpy.dot(resid, numpy.linalg.solve(cov, resid)))
    if variant == "with_elg" and ELG["z"] > z_floor:
        total += ((ELG["value"] - fs8(ELG["z"])) / ELG["sigma"]) ** 2
        used.append(ELG["z"])
    return total, sorted(used)


def branch_report(cos, bg, coefficient, blocks, z_starts):
    today = bg.values(0.0)
    poles = bg.zeros(lambda v: v["F"] + coefficient * v["V"])
    f_zeros = bg.zeros(lambda v: v["F"])
    z_p = max([p["z"] for p in poles + f_zeros], default=None)      # a zero of F is also a pole of the growth equation
    z_floor = -1.0 if z_p is None else z_p + 0.02
    report = dict(today=dict(today, F_plus_cV=today["F"] + coefficient * today["V"], F_plus_6V=today["F"] + 6.0 * today["V"],
                             gdot_over_g_in_h0=-today["dFb"] / today["F"]),
                  fits=bg.fits(), constraint_residual={"z=%g" % z: bg.constraint(-math.log(1.0 + z)) for z in (1000.0, 100.0, 10.0, 1.0, 0.0)},
                  zeros_of_F_plus_cV=poles, zeros_of_F=f_zeros, pole_redshift=z_p, growth={})
    for z_i in z_starts:
        if z_p is not None and z_p + 0.02 >= z_i:
            report["growth"]["z_i=%g" % z_i] = dict(no_prediction="pole at z = %g at or above the start" % z_p, variants={}, fsigma8=[])
            continue
        n_stop = 0.0 if z_p is None else -math.log(1.0 + z_p + 0.01)
        ref = growth(cos, None, coefficient, z_i, 0.0)
        norm = PLANCK["sigma8"] / ref.y[0, -1]
        model = growth(cos, bg, coefficient, z_i, n_stop)
        at_start = bg.values(-math.log(1.0 + z_i))
        fs8_model = lambda z, m=model, k=norm: k * float(m.sol(-math.log(1.0 + z))[1])
        fs8_ref = lambda z, m=ref, k=norm: k * float(m.sol(-math.log(1.0 + z))[1])
        entry = dict(F_minus_1_at_start=at_start["F"] - 1.0, V_at_start=at_start["V"], variants={})
        for variant in ("primary", "with_elg", "growth_only"):
            c_model, bins = chi2(blocks, cos, fs8_model, z_floor, variant)
            c_ref, _ = chi2(blocks, cos, fs8_ref, z_floor, variant)
            entry["variants"][variant] = dict(bins=bins, chi2_model=c_model, chi2_lcdm=c_ref, dchi2=c_model - c_ref)
        zs = sorted(set(z for b in blocks for z, kind in zip(b["z"], b["kind"]) if kind == "fs8") | {ELG["z"]})
        entry["fsigma8"] = [dict(z=z, model=fs8_model(z) if z > z_floor else None, lcdm=fs8_ref(z)) for z in zs]
        report["growth"]["z_i=%g" % z_i] = entry
    return report


def reproduction(a_kind):
    dw, dd = PUBLISHED["deser_woodard"], PUBLISHED["ding_deng"]
    near = lambda fits, ref: any("slope" in w and abs(w["slope"] - ref["slope"]) <= 0.1 and abs(w["offset"] - ref["offset"]) <= 0.2 for w in fits.values())
    a_dw = Background(Cosmos(dw["om"], dw["om"] / dw["ratio"]), *a_kind)
    z_dd = Background(Cosmos(dd["om"], dd["orad"]), "Z", -16.0)
    fits1, fits2 = a_dw.fits(), z_dd.fits()
    poles = z_dd.zeros(lambda v: v["F"] + 6.0 * v["V"])
    today = z_dd.values(0.0)
    gdot = abs(today["dFb"] / today["F"])
    return dict(
        p1=dict(inputs=dw, branch="A (%s)" % a_kind[0], fits=fits1, today=a_dw.values(0.0), reproduced=bool(near(fits1, dw))),
        p2=dict(inputs=dd, branch="Z(-16)", fits=fits2, today=today, reproduced=bool(near(fits2, dd))),
        p3=dict(zeros_of_F_plus_6V=poles, pole_reproduced=bool(any(abs(p["n"] - dd["pole_n"]) <= 0.01 for p in poles)),
                gdot_over_g_in_h0=gdot, gdot_reproduced=bool(abs(gdot - dd["gdot"]) <= 0.02)))


def growth_label(values):
    if any(v is None for v in values):
        return "no growth prediction (pole above every bin or above the start)"
    if all(v >= 25.0 for v in values):
        return "excluded by DR16 growth"
    if all(v >= 9.0 for v in values):
        return "disfavoured"
    if all(v <= -4.0 for v in values):
        return "preferred over a constant"
    return "not distinguished from a constant"


def main(identities_path, data_dir, out_path):
    identities = json.load(open(identities_path))
    if not identities["established"] or not identities["time_time_has_factor_v"]:
        result = dict(unit="COSMOS-NONLOCAL-GROWTH-20261205", verdict=dict(summary="growth equation not established"))
        json.dump(result, open(out_path, "w"), indent=1)
        print("verdict:", result["verdict"]["summary"])
        return 0
    c = float(identities["coefficient"])
    blocks = read_blocks(data_dir)
    h = PLANCK["h0"] / 100.0
    orad = PLANCK["or_h2"] / h ** 2
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        central = Cosmos(PLANCK["om"], orad)
        branches = {"A": Background(central, "A")}
        for n_i in Z_BRANCHES:
            branches["Z(%g)" % n_i] = Background(central, "Z", n_i)
        control = Background(central, "S", -14.0)
        v_start = branches["A"].values(0.0)["V"]
        v_control = control.values(0.0)["V"]
        control_agrees = abs(v_control - v_start) / abs(v_start) <= 1e-6
        a_kind = ("A", None) if control_agrees else ("S", -14.0)      # registered: on disagreement branch A is eq. 44
        if not control_agrees:
            branches["A"] = control
        reports = {name: branch_report(central, bg, c, blocks, (99.0, 49.0, 9.0)) for name, bg in branches.items()}
        v_a = reports["A"]["today"]["V"]
        trio = [v_a, reports["Z(-16)"]["today"]["V"], reports["Z(-30)"]["today"]["V"]]
        spread = (max(trio) - min(trio)) / abs(v_a)
        n_is = list(Z_BRANCHES)
        v_z = [reports["Z(%g)" % n]["today"]["V"] for n in n_is]
        slope, intercept = numpy.polyfit(n_is, v_z, 1)
        fit = numpy.polyval([slope, intercept], n_is)
        r2 = 1.0 - float(numpy.sum((numpy.array(v_z) - fit) ** 2) / numpy.sum((numpy.array(v_z) - numpy.mean(v_z)) ** 2))
        unique = spread <= 0.01
        uniqueness = dict(V_today_A=v_a, V_today_radiation_start=v_start, V_today_eq44_at_N_minus_14=v_control,
                          control_relative_difference=abs(v_control - v_start) / abs(v_start), control_agrees=bool(control_agrees),
                          branch_A_definition="radiation-era start at N = -45" if control_agrees else "eq. 44 imposed at N = -14",
                          spread_relative_to_A=spread, unique=bool(unique),
                          dV_today_dN_i=float(slope), linearity_r2=r2, N_i=n_is, V_today_Z=v_z)

        om_cases = {}
        for label, om in (("om_minus_2sigma", PLANCK["om"] - 2 * PLANCK["om_sigma"]), ("om_plus_2sigma", PLANCK["om"] + 2 * PLANCK["om_sigma"])):
            cos = Cosmos(om, orad)
            om_cases[label] = dict(om=om, report=branch_report(cos, Background(cos, *a_kind), c, blocks, (99.0, 49.0, 9.0)))
        nine = [r["growth"][zi]["variants"].get("primary", {}).get("dchi2") if r["growth"][zi]["variants"].get("primary", {}).get("bins") else None
                for r in [reports["A"]] + [o["report"] for o in om_cases.values()] for zi in ("z_i=99", "z_i=49", "z_i=9")]
        poles_a = [reports["A"]["pole_redshift"]] + [o["report"]["pole_redshift"] for o in om_cases.values()]
        if all(p is not None for p in poles_a):
            dynamics = "linear growth singular at z_p = %.3f in the quasi-static approximation; no prediction below z_p" % reports["A"]["pole_redshift"]
        elif all(p is None for p in poles_a):
            dynamics = "regular"
        else:
            dynamics = "singular for part of the Planck range of the matter density"
        h0_per_year = PLANCK["h0"] / 3.0856775814913673e19 * 3.15576e7
        gdot = reports["A"]["today"]["gdot_over_g_in_h0"]
        llr = dict(gdot_over_g_in_h0=gdot, per_year=gdot * h0_per_year, h0_per_year=h0_per_year,
                   in_sigma={k: (gdot * h0_per_year - m) / s for k, (m, s) in LLR.items()}, bounds=LLR,
                   note="unscreened value; the authors' screening argument is not tested")
        rep = reproduction(a_kind)
        verdict = dict(uniqueness="unique" if unique else "the LambdaCDM requirement does not fix f: a one-parameter family remains, set by the initial value surface",
                       dynamics_branch_A=dynamics, growth_branch_A=growth_label(nine), nine_dchi2=nine,
                       summary=("no unique growth prediction" if not unique else
                                "f is unique; growth verdict withheld until the difference between the published fits is explained"))
        result = dict(unit="COSMOS-NONLOCAL-GROWTH-20261205",
                      versions=dict(python=sys.version.split()[0], numpy=numpy.__version__, scipy=scipy.__version__),
                      inputs=dict(planck=PLANCK, omega_r=orad, coefficient=c, n_start=N_START, rtol=RTOL, atol=ATOL),
                      identities=dict(coefficient=identities["coefficient"], time_time_has_factor_v=identities["time_time_has_factor_v"]),
                      uniqueness=uniqueness, branches=reports, matter_density_cases=om_cases, reproduction=rep, lunar_laser_ranging=llr,
                      verdict=verdict, numerics=dict(warnings=[str(w.message) for w in caught]))
    with open(out_path, "w") as handle:
        json.dump(result, handle, indent=1)
        handle.write("\n")
    print("verdict:", verdict["summary"])
    print("uniqueness:", verdict["uniqueness"], "| spread:", spread, "| control agrees:", uniqueness["control_agrees"])
    print("dynamics (A):", dynamics, "| growth (A):", verdict["growth_branch_A"], "| warnings:", len(caught))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3]))
