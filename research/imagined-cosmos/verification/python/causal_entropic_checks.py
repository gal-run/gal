"""COSMOS-CAUSAL-ENTROPIC-20261211: independent check of causal_entropic.py with mpmath at 30 digits.

Imports nothing from the main script and nothing from SciPy or NumPy. Its own pieces:
  * the conformal time J(u) = int_0^u sinh^(-2/3) by direct mpmath quadrature (not the incomplete-beta form), held on
    Chebyshev nodes as J(u) / (3 u^(1/3)) for u <= u_edge and as tail(u) / w^(1/3), w = e^(-2u), beyond;
  * the star formation fits, the present age, the Hopkins-Beacom floor time and the stellar kernel re-entered from the papers;
  * the entropy rate by fixed Gauss-Legendre panels (own nodes), split at a third of the age (not a half), held on
    Chebyshev panels in log t;
  * rho * DeltaS by Gauss-Legendre panels in log t;
  * the distribution on Gauss-Legendre panels in log10 rho over the registered range, percentiles by bisection.
The same convention as the main script: xi(M) = M^-slope_hi above 0.5 Msun (xi(1) = 1), continuous below; kernel
int xi M^3.5 dM; V_c / t_L as min(J, I - J)^3; weight t_L^-1 int g R dt, t in Gyr, over the same range 1e-6 to T_HI Gyr.

Compared with the main result: geometry constants; rho * DeltaS at 9 values of rho for every case (relative 1e-6);
medians and band edges (1e-3 in log10 rho); q, as the log10 rho at which this CDF reaches the main script's q
(1e-3 from log10 of the observed value); the peak time of entropy production (relative 1e-4); the registered labels.

Usage: python3 causal_entropic_checks.py MAIN.json OUT.json
"""
import json
import sys
import time

import mpmath as mp

mp.mp.dps = 30
mpf = mp.mpf
START = time.time()

T_P, GYR, MPC = mpf("5.391247e-44"), mpf("3.15576e16"), mpf("3.0856775814913673e22")
PLANCK = {"h0": mpf("67.36"), "om": mpf("0.3153"), "ol": mpf("0.6847")}
PAPER = {"h0": mpf(70), "om": mpf("0.3"), "ol": mpf("0.7")}
X_LO, X_HI = mpf(-128), mpf(-118)
CHECK_X = [-126, -125, -124, -123, -122, -121, -120, -119, -118]
PUBLISHED = {"N": {"median": mpf("5.6e-123"), "lo": mpf("4.2e-124"), "hi": mpf("5.8e-122")},
             "H": {"median": mpf("2.1e-123"), "lo": mpf("2.4e-124"), "hi": mpf("1.4e-122")}}
P16, P84 = mpf("0.16"), mpf("0.84")                     # registered percentiles
M_MIN, M_CAP, M_BREAK = mpf("0.08"), mpf(100), mpf("0.5")
DT_CAP = mpf("1e-4")
DT_BREAK = 10 / M_BREAK ** mpf("2.5")
DT_END = 10 / M_MIN ** mpf("2.5")
T_LO, T_HI = mpf("1e-6"), DT_END + 900
T_LIN = mpf("1e-4")            # formation times below this are integrated linearly
IMFS = {"salpeter_mod": (mpf("2.35"), mpf("1.5")), "kroupa": (mpf("2.3"), mpf("1.3"))}
TWO3 = mpf(2) / 3


# ---------------------------------------------------------------- quadrature and interpolation
def gauss_legendre(n):
    xs, ws = [], []
    for i in range(1, n + 1):
        x = mp.cos(mp.pi * (i - mpf(1) / 4) / (n + mpf(1) / 2))
        for _ in range(100):
            p0, p1 = mpf(1), x
            for k in range(2, n + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = n * (x * p1 - p0) / (x * x - 1)
            step = p1 / dp
            x -= step
            if abs(step) < mpf(10) ** (-mp.mp.dps + 4):
                break
        p0, p1 = mpf(1), x
        for k in range(2, n + 1):
            p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
        dp = n * (x * p1 - p0) / (x * x - 1)
        xs.append(x)
        ws.append(2 / ((1 - x * x) * dp * dp))
    return xs, ws


GL20, GL10 = gauss_legendre(20), gauss_legendre(10)


def panels(f, a, b, cuts=(), width=None, rule=GL20):
    """Gauss-Legendre over [a, b] split at the cuts, each piece cut into panels no wider than width."""
    if b <= a:
        return mpf(0)
    edges = sorted({a, b} | {c for c in cuts if a < c < b})
    total = mpf(0)
    for p, q in zip(edges[:-1], edges[1:]):
        m = 1 if width is None else max(1, int(mp.ceil((q - p) / width)))
        h = (q - p) / m
        for j in range(m):
            c, r = p + (j + mpf(1) / 2) * h, h / 2
            total += r * mp.fsum(w * f(c + r * x) for x, w in zip(*rule))
    return total


class Cheb:
    """Barycentric interpolation on Chebyshev points of the first kind (no endpoints) on [a, b]."""

    def __init__(self, f, a, b, n):
        self.a, self.b = a, b
        self.x = [mp.cos((2 * j + 1) * mp.pi / (2 * n)) for j in range(n)]
        self.w = [(-1) ** j * mp.sin((2 * j + 1) * mp.pi / (2 * n)) for j in range(n)]
        self.f = [f(a + (b - a) * (x + 1) / 2) for x in self.x]

    def __call__(self, z):
        s = 2 * (z - self.a) / (self.b - self.a) - 1
        num = den = mpf(0)
        for xj, wj, fj in zip(self.x, self.w, self.f):
            d = s - xj
            if d == 0:
                return fj
            q = wj / d
            num += q * fj
            den += q
        return num / den


# ---------------------------------------------------------------- geometry by direct quadrature
SINH = lambda v: mp.sinh(v) ** (-TWO3)
j_direct = lambda u: mp.quad(lambda s: 3 * s * s * mp.sinh(s ** 3) ** (-TWO3), [0, mp.cbrt(u)])   # v = s^3: smooth at 0
I_DIRECT = j_direct(mpf(1)) + mp.quad(SINH, [1, 5, mp.inf])
tail_direct = lambda u: mp.quad(SINH, [u, u + 1, u + 10, mp.inf])
U_EDGE = mp.findroot(lambda u: j_direct(u) - I_DIRECT / 2, mpf("0.35"))
PHI = Cheb(lambda u: j_direct(u) / (3 * mp.cbrt(u)), mpf(0), U_EDGE, 24)
PSI = Cheb(lambda w: tail_direct(-mp.log(w) / 2) / mp.cbrt(w), mpf(0), mp.exp(-2 * U_EDGE), 30)


def g_of_u(u):
    if u <= U_EDGE:
        return (3 * mp.cbrt(u) * PHI(u)) ** 3
    w = mp.exp(-2 * u)
    return w * PSI(w) ** 3


# ---------------------------------------------------------------- cosmology and star formation
def h_gyr(c):
    return c["h0"] * 1000 / MPC * GYR


def scale(t, c):
    return (c["om"] / c["ol"]) ** (mpf(1) / 3) * mp.sinh(mpf(3) / 2 * mp.sqrt(c["ol"]) * h_gyr(c) * t) ** TWO3


T0_PAPER = mp.findroot(lambda t: scale(t, PAPER) - 1, mpf("13.5"))
T_FLOOR = mp.findroot(lambda t: scale(t, PAPER) - 1 / (1 - mpf("0.0170") / mpf("0.13")), mpf("15.5"))
T_END_H = T_FLOOR + DT_END
NORM1 = mp.quad(lambda t: (t / mpf("1.5")) * mp.exp(-t / mpf("1.5")), [0, T0_PAPER])
NORM2 = mp.quad(lambda t: (t / mpf("4.5")) * mp.exp(-t / mpf("4.5")), [0, T0_PAPER])


def sfr_n(t):
    return (mpf("0.57") * (t / mpf("1.5")) * mp.exp(-t / mpf("1.5")) / NORM1
            + mpf("0.43") * (t / mpf("4.5")) * mp.exp(-t / mpf("4.5")) / NORM2)


def sfr_h(t):
    z = 1 / scale(t, PAPER) - 1
    v = (mpf("0.0170") + mpf("0.13") * z) * mpf("0.7") / (1 + abs(z / mpf("3.3")) ** mpf("5.3"))
    return v if v > 0 else mpf(0)


def sfr_md14(t):
    zp = 1 / scale(t, PLANCK)
    return mpf("0.015") * zp ** mpf("2.7") / (1 + (zp / mpf("2.9")) ** mpf("5.6"))


def sfr_mf17(t):
    zp = 1 / scale(t, PLANCK)
    return mpf("0.01") * zp ** mpf("2.6") / (1 + (zp / mpf("3.2")) ** mpf("6.2"))


def m_max(dt):
    return M_CAP if dt <= DT_CAP else (10 / dt) ** mpf("0.4")


def kernel(dt, imf):
    """int_0.08^M_max xi(M) M^3.5 dM; xi = M^-hi above 0.5 Msun, xi(0.5) (M / 0.5)^-lo below."""
    hi, lo = imf
    m = m_max(dt)
    if m <= M_MIN:
        return mpf(0)
    xi_b = M_BREAK ** (-hi)
    below = lambda top: xi_b * M_BREAK ** lo * (top ** (mpf("4.5") - lo) - M_MIN ** (mpf("4.5") - lo)) / (mpf("4.5") - lo)
    if m <= M_BREAK:
        return below(m)
    return below(M_BREAK) + (m ** (mpf("4.5") - hi) - M_BREAK ** (mpf("4.5") - hi)) / (mpf("4.5") - hi)


def rate(t, sfr, imf, breaks):
    """int_0^t K(t - t') sfr(t') dt': ages up to t/3 in age (linear to DT_CAP, then log), the rest in formation time."""
    third = t / 3
    ages = [t - b for b in breaks if t - b > 0]
    total = panels(lambda d: kernel(d, imf) * sfr(t - d), mpf(0), min(DT_CAP, third), ages)
    if third > DT_CAP:
        total += panels(lambda x: mp.exp(x) * kernel(mp.exp(x), imf) * sfr(t - mp.exp(x)), mp.log(DT_CAP),
                        mp.log(min(third, DT_END)), [mp.log(c) for c in (DT_BREAK, *ages)], width=mpf("0.5"))
    lo, top = max(t - DT_END, mpf(0)), t - third
    times = [c for c in (t - DT_CAP, t - DT_BREAK, *breaks) if c > 0]
    total += panels(lambda tp: kernel(t - tp, imf) * sfr(tp), lo, min(T_LIN, top), times)
    if top > T_LIN:
        total += panels(lambda y: mp.exp(y) * kernel(t - mp.exp(y), imf) * sfr(mp.exp(y)), mp.log(max(lo, T_LIN)),
                        mp.log(top), [mp.log(c) for c in times], width=mpf("0.5"))
    return total


class RateTable:
    """The entropy rate on Chebyshev panels in log t (width <= 0.5), graded after each SFR kink, with edges at DT_BREAK and
    DT_END. Panels hold log R, except on [DT_END, t_end] for an SFR that stops (R ~ (t_end - t)^3 there): they hold R^(1/3)."""

    def __init__(self, sfr, imf, breaks, t_end=None, n=16):
        self.top = t_end if t_end else T_HI
        edges = {mp.log(T_LO), mp.log(self.top)} | {mp.log(c) for c in (DT_BREAK, DT_END) if c < self.top}
        for b in breaks:
            edges |= {mp.log(b), mp.log(b + DT_CAP)} | {mp.log(b * (1 + mpf(10) ** -k)) for k in range(1, 8)}
        edges = sorted(e for e in edges if e <= mp.log(self.top))
        fine = []
        for p, q in zip(edges[:-1], edges[1:]):
            m = max(1, int(mp.ceil((q - p) / mpf("0.5"))))
            fine += [p + (q - p) * j / m for j in range(m)]
        self.edges = fine + [edges[-1]]
        self.pieces = []
        for p, q in zip(self.edges[:-1], self.edges[1:]):
            if t_end and p >= mp.log(DT_END):
                self.pieces.append(("cbrt", Cheb(lambda x: mp.cbrt(rate(mp.exp(x), sfr, imf, breaks)), p, q, n)))
            else:
                self.pieces.append(("log", Cheb(lambda x: mp.log(rate(mp.exp(x), sfr, imf, breaks)), p, q, n)))

    def __call__(self, t):
        if t < T_LO or t >= self.top:
            return mpf(0)
        x = mp.log(t)
        lo, hi = 0, len(self.pieces) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if x > self.edges[mid + 1]:
                lo = mid + 1
            else:
                hi = mid
        kind, cheb = self.pieces[lo]
        v = cheb(x)
        return mp.exp(v) if kind == "log" else max(v, mpf(0)) ** 3


def t_lambda(rho):
    return mp.sqrt(3 / (8 * mp.pi * rho)) * T_P / GYR


def weight(rho, table, breaks):
    tl = t_lambda(rho)
    t_edge = 2 * tl * U_EDGE / 3
    top = min(T_HI, 40 * tl)
    edges = [mp.log(c) for c in (t_edge, *breaks)] + [e for e in table.edges if T_LO < mp.exp(e) < top]
    f = lambda x: mp.exp(x) * g_of_u(3 * mp.exp(x) / (2 * tl)) * table(mp.exp(x))
    return panels(f, mp.log(T_LO), mp.log(top), edges, width=mpf("0.25")) / tl


class Distribution:
    def __init__(self, table, breaks):
        self.panels = []
        edges = [X_LO + mpf("0.5") * k for k in range(21)]
        for a, b in zip(edges[:-1], edges[1:]):
            c, r = (a + b) / 2, (b - a) / 2
            xs = [c + r * x for x in GL10[0]]
            ws = [weight(mpf(10) ** x, table, breaks) for x in xs]
            lam = []
            for j, xj in enumerate(xs):
                prod = mpf(1)
                for m, xm in enumerate(xs):
                    if m != j:
                        prod *= xj - xm
                lam.append(1 / prod)
            self.panels.append((a, b, xs, ws, lam, r * mp.fsum(w * v for w, v in zip(GL10[1], ws))))
        self.total = mp.fsum(p[5] for p in self.panels)

    @staticmethod
    def _interp(xs, ws, lam, z):
        num = den = mpf(0)
        for xj, fj, lj in zip(xs, ws, lam):
            if z == xj:
                return fj
            q = lj / (z - xj)
            num += q * fj
            den += q
        return num / den

    def cdf(self, x):
        acc = mpf(0)
        for a, b, xs, ws, lam, mass in self.panels:
            if x >= b:
                acc += mass
                continue
            if x > a:
                c, r = (a + x) / 2, (x - a) / 2
                acc += r * mp.fsum(w * self._interp(xs, ws, lam, c + r * y) for y, w in zip(*GL10))
            break
        return acc / self.total

    def inverse(self, p):
        lo, hi = X_LO, X_HI
        for _ in range(60):
            mid = (lo + hi) / 2
            if self.cdf(mid) < p:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2


def label_q(q):
    if mpf("0.16") <= q <= mpf("0.84"):
        return "the observed value is typical under the Causal Entropic Principle (central 68%)"
    if mpf("0.025") <= q <= mpf("0.975"):
        return "within the central 95%, outside the central 68%"
    return "the observed value is atypical under the Causal Entropic Principle"


# ---------------------------------------------------------------- comparisons
def main(main_path, out_path):
    res = json.load(open(main_path))
    comps, selfs = [], []

    def compare(name, main_v, check_v, tol, kind="relative"):
        m, c = mpf(str(main_v)), mpf(check_v)
        diff = abs(m / c - 1) if kind == "relative" else abs(m - c)
        comps.append({"name": name, "main": str(main_v), "check": mp.nstr(c, 15), "difference": mp.nstr(diff, 3),
                      "tolerance": tol, "kind": kind, "agree": bool(diff <= mpf(str(tol)))})

    def self_check(name, value, tol):
        selfs.append({"name": name, "value": mp.nstr(value, 3), "tolerance": tol, "ok": bool(value <= mpf(str(tol)))})

    rho_obs = 3 * PLANCK["ol"] * (PLANCK["h0"] * 1000 / MPC * T_P) ** 2 / (8 * mp.pi)
    compare("I = int_0^inf sinh^(-2/3)", res["geometry"]["I_total"], I_DIRECT, 1e-13)
    compare("u_edge", res["geometry"]["u_edge"], U_EDGE, 1e-13)
    compare("conformal lifetime coefficient 2I/3", res["geometry"]["conformal_lifetime_coeff"], 2 * I_DIRECT / 3, 1e-13)
    compare("rho_obs (Planck 2018)", res["inputs"]["rho_obs_planck2018"], rho_obs, 1e-12)
    compare("t0 (paper cosmology)", res["inputs"]["t0_paper_gyr"], T0_PAPER, 1e-12)
    compare("Hopkins-Beacom floor time", res["inputs"]["t_floor_h_gyr"], T_FLOOR, 1e-12)
    for u in (mpf("1e-5"), mpf("0.2"), U_EDGE, mpf(1), mpf(4), mpf(12)):
        direct = (min(j_direct(u), tail_direct(u))) ** 3
        self_check("g(%s): table vs direct quadrature" % mp.nstr(u, 4), abs(g_of_u(u) / direct - 1), 1e-20)
    for imf_name, imf in IMFS.items():
        for dt in (mpf("1e-5"), mpf("0.01"), mpf(3), mpf(100), mpf(3000)):
            hi, lo = imf
            xi = lambda m: m ** (-hi) if m >= M_BREAK else M_BREAK ** (-hi) * (m / M_BREAK) ** (-lo)
            direct = mp.quad(lambda m: xi(m) * m ** mpf("3.5"), [M_MIN, min(M_BREAK, m_max(dt)), m_max(dt)])
            self_check("kernel %s at %s Gyr vs quadrature" % (imf_name, mp.nstr(dt, 3)), abs(kernel(dt, imf) / direct - 1), 1e-20)

    cases = {"N": (sfr_n, IMFS["salpeter_mod"], []), "H": (sfr_h, IMFS["salpeter_mod"], [T_FLOOR]),
             "MD14": (sfr_md14, IMFS["salpeter_mod"], []), "MF17": (sfr_mf17, IMFS["salpeter_mod"], []),
             "MD14_kroupa": (sfr_md14, IMFS["kroupa"], [])}
    grid = [round(-131.0 + 0.025 * k, 6) for k in range(641)]
    mine = {}
    for name, (sfr, imf, breaks) in cases.items():
        t_case = time.time()
        table = RateTable(sfr, imf, breaks, T_END_H if name == "H" else None)
        for t in (mpf("0.002"), mpf("0.7"), mpf("3.1"), mpf("15.6"), mpf(400)):
            self_check("%s rate table vs direct at %s Gyr" % (name, mp.nstr(t, 3)), abs(table(t) / rate(t, sfr, imf, breaks) - 1), 1e-7)
        main_w = res["weights"][name]
        for x in CHECK_X:
            compare("%s rho*DeltaS at log10 rho = %d" % (name, x), main_w[grid.index(float(x))], weight(mpf(10) ** x, table, breaks), 1e-6)
        dist = Distribution(table, breaks)
        d_main = res["distributions"][name]
        med, lo_, hi_ = dist.inverse(mpf("0.5")), dist.inverse(P16), dist.inverse(P84)
        compare("%s median, log10" % name, mp.log10(mpf(str(d_main["median"]))), med, 1e-3, "absolute")
        compare("%s 16th percentile, log10" % name, mp.log10(mpf(str(d_main["lo"]))), lo_, 1e-3, "absolute")
        compare("%s 84th percentile, log10" % name, mp.log10(mpf(str(d_main["hi"]))), hi_, 1e-3, "absolute")
        q_check = dist.cdf(mp.log10(rho_obs))
        compare("%s q: log10 rho where this CDF reaches the main q" % name, mp.log10(rho_obs),
                dist.inverse(mpf(str(d_main["q_planck2018"]))), 1e-3, "absolute")
        peak = mp.findroot(lambda x: mp.diff(lambda y: mp.log(table(mp.exp(y))), x), mp.log(mpf(str(res["peaks_gyr"][name]))))
        compare("%s peak of entropy production (Gyr)" % name, res["peaks_gyr"][name], mp.exp(peak), 1e-4)
        mine[name] = {"median": med, "lo": lo_, "hi": hi_, "q": q_check, "seconds": time.time() - t_case}
        print(name, "median %s q %s (%.0f s)" % (mp.nstr(mpf(10) ** med, 6), mp.nstr(q_check, 6), time.time() - t_case), flush=True)

    labels = {}
    for name in ("N", "H"):
        r = {e: mpf(10) ** mine[name][k] / PUBLISHED[name][e] for e, k in (("median", "median"), ("lo", "lo"), ("hi", "hi"))}
        ok = max(r["median"], 1 / r["median"]) <= mpf("1.5") and all(max(r[e], 1 / r[e]) <= 2 for e in ("lo", "hi"))
        labels["P " + name] = {"main": res["p"][name]["within_tolerance"], "check": bool(ok)}
    p_ok = all(v["check"] for v in labels.values())
    item1 = label_q(mine["MD14"]["q"])
    verdict = item1 if p_ok else "the published distribution is not reproduced; " + item1
    labels["item 1"] = {"main": res["item1"]["label"], "check": item1}
    labels["verdict"] = {"main": res["verdict"], "check": verdict}
    for k, v in labels.items():
        comps.append({"name": "label: " + k, "main": v["main"], "check": v["check"], "agree": v["main"] == v["check"]})

    out = {"mpmath": mp.__version__, "dps": mp.mp.dps, "comparisons": comps, "self_checks": selfs,
           "check_values": {k: {e: mp.nstr(v, 12) if e != "seconds" else round(v, 1) for e, v in d.items()} for k, d in mine.items()},
           "all_agree": all(c["agree"] for c in comps) and all(s["ok"] for s in selfs),
           "count": "%d of %d comparisons agree; %d of %d self-checks pass" % (
               sum(c["agree"] for c in comps), len(comps), sum(s["ok"] for s in selfs), len(selfs)),
           "seconds": round(time.time() - START, 1)}
    with open(out_path, "w") as handle:
        json.dump(out, handle, indent=1)
    for c in comps:
        if not c["agree"]:
            print("DISAGREE", c)
    for s in selfs:
        if not s["ok"]:
            print("SELF-CHECK FAILED", s)
    print("checks:", out["count"], "| all agree:", out["all_agree"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
