"""Independent check of nonlocal_screening.py with mpmath at 30 digits. It imports nothing from the main script or SciPy.

Registered in private record monorepo#5521 comment 7567112733 .
Usage: nonlocal_screening_checks.py <nonlocal-screening.json> <nonlocal-screening-checks.json>
Background from the merged mpmath reconstruction (nonlocal_growth_checks.Run, branch A, start N = -30). Own 6-point
Gauss-Legendre rule, own grading (ratio 3) below the light-cone boundary, own finite-difference step (5e-4), kernels by
mpmath quadrature at 30 digits, and own NFW integrals.
"""
import json
import sys

import mpmath as mp

import nonlocal_growth_checks as nc

mp.mp.dps = 30
C = mp.mpf(299792458)
MPC = mp.mpf("3.0856775814913673e22")
KPC = MPC / 1000
AU = mp.mpf("1.495978707e11")
GM_SUN = mp.mpf("1.32712440018e20") / C ** 2
GM_EARTH = mp.mpf("3.986004418e14") / C ** 2
R_SUN, R_EARTH, MOON = mp.mpf("6.957e8"), mp.mpf("6.371e6"), mp.mpf("3.844e8")
H0 = mp.mpf("67.27")
C_KMS = mp.mpf("299792.458")
RHO200 = 200 * mp.mpf("2.775e11") * (H0 / 100) ** 2
K_SUN, K_EARTH, K_NS = mp.mpf("1.5"), mp.mpf("0.666"), mp.mpf("0.75")
NS_GM, NS_R = mp.mpf("1.4") * GM_SUN, mp.mpf(12000)
MW_M, MW_C, MW_R0 = mp.mpf("1.0e12"), mp.mpf(10), mp.mpf("8.2") * KPC
FAR = dict(m31=(mp.mpf("1.5e12"), mp.mpf("0.765"), mp.mpf(1)), virgo=(mp.mpf("1.2e15"), mp.mpf("16.5"), mp.mpf(2)))
STEP = mp.mpf("5e-4")
R_LIST = (1, 3, 10, 30)
FIELDS = ("X", "Y", "U", "V")


def legendre(m):
    nodes = []
    for i in range(1, m + 1):
        x = mp.cos(mp.pi * (i - mp.mpf(1) / 4) / (m + mp.mpf(1) / 2))
        for _ in range(100):
            p0, p1 = mp.mpf(1), x
            for k in range(2, m + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = m * (x * p1 - p0) / (x * x - 1)
            dx = p1 / dp
            x -= dx
            if abs(dx) < mp.mpf(10) ** -32:
                break
        nodes.append((x, 2 / ((1 - x * x) * dp * dp)))
    return nodes


GL6 = legendre(6)


def r200(mass):
    return (3 * mass / (4 * mp.pi * RHO200)) ** (mp.mpf(1) / 3) * MPC


def nfw_self(r):
    """4 G int psi rho / |x - x'| inside the truncated NFW halo, at radius r."""
    gm, big_r = MW_M * GM_SUN, r200(MW_M)
    rs = big_r / MW_C
    amp = gm / (rs * (mp.log(1 + MW_C) - MW_C / (1 + MW_C)))
    psi = lambda u: -amp * (mp.log(1 + u) / u - 1 / (1 + MW_C))
    rho4 = lambda u: amp / (rs ** 2 * u * (1 + u) ** 2)          # 4 pi G rho
    x = r / rs
    inner = mp.quad(lambda u: psi(u) * rho4(u) * (rs * u) ** 2 * rs, [0, x / 100, x / 10, x]) / r
    outer = mp.quad(lambda u: psi(u) * rho4(u) * rs * u * rs, [x, 1, MW_C])
    return 4 * (inner + outer), psi(x)


def y_static(location):
    far = {k: dict(gm=m * GM_SUN, d=d * MPC, mean=-2 * kk * m * GM_SUN / r200(m)) for k, (m, d, kk) in FAR.items()}
    psi_far = sum(-v["gm"] / v["d"] for v in far.values())
    mw_self, psi_mw = nfw_self(MW_R0)
    mw_gm = MW_M * GM_SUN
    ext = dict(m31=-mw_gm / far["m31"]["d"] - far["virgo"]["gm"] / far["virgo"]["d"],
               virgo=-mw_gm / far["virgo"]["d"] - far["m31"]["gm"] / far["virgo"]["d"])
    total = mw_self - 4 * psi_mw * psi_far + sum(-4 * (-v["gm"] / v["d"]) * (v["mean"] + ext[k]) for k, v in far.items())
    if location == "neutron_star":
        ps = -NS_GM / NS_R
        here = ps + psi_mw + psi_far
        total += -4 * ps * (-2 * K_NS * NS_GM / NS_R + psi_mw + psi_far)
    else:
        d = R_SUN if location == "sun_surface" else AU
        ps = -GM_SUN / d
        here = ps + psi_mw + psi_far
        total += -4 * ps * (-2 * K_SUN * GM_SUN / R_SUN + psi_mw + psi_far)
        if location == "moon_orbit":
            pe = -GM_EARTH / MOON
            here += pe
            total += -4 * pe * (-2 * K_EARTH * GM_EARTH / R_EARTH - GM_SUN / AU + psi_mw + psi_far)
    return total + 2 * here ** 2, here


class Bg:
    def __init__(self):
        self.run = nc.Run(6)
        self.cache = {}

    def vals(self, n):
        n = mp.mpf(n)
        if n not in self.cache:
            s = self.run.at(n)
            y = nc.R * mp.exp(n)
            ky3, ky4 = nc.K * y ** 3, nc.K * y ** 4
            v = dict(X=y * s[4], dX=y * s[0], Y=y * y * s[5], dY=y * y * s[1], Fb=ky4 * s[3], dFb=ky4 * (s[2] - 2 * s[3]),
                     V=ky3 * s[6], dV=ky3 * s[7], f=ky4 * s[8])
            v["U"], v["dU"] = v["Fb"] - v["f"], -2 * v["dX"] * v["V"]
            v["f_Y"] = (v["dFb"] + 2 * v["dX"] * v["V"]) / v["dY"]
            h2 = nc.e2(n)
            big_r = 6 * h2 * (2 + nc.xi(n))
            v["S"] = dict(X=big_r, Y=-h2 * v["dX"] ** 2, V=big_r * v["f_Y"], U=-2 * v["V"] * big_r + 2 * h2 * v["dV"] * v["dX"])
            self.cache[n] = v
        return self.cache[n]


def w(n):
    return mp.sqrt(nc.ORAD + nc.OM * mp.exp(n) + nc.OL * mp.exp(4 * n))


def q(n):
    if n == 0:
        return mp.mpf(0)
    pts = mp.linspace(n, 0, int(max(2, abs(float(n)) * 2)) + 1)
    return mp.quad(lambda t: mp.exp(-t) / w(t), pts)


def conf(n):
    if n == 0:
        return mp.mpf(0)
    pts = mp.linspace(n, 0, int(max(2, abs(float(n)) * 2)) + 1)
    return mp.quad(lambda t: mp.exp(t) / w(t), pts)


class Node:
    cache = {}

    @classmethod
    def get(cls, bg, n):
        if n not in cls.cache:
            cls.cache[n] = dict(v=bg.vals(n), q=q(n), xi=conf(n), m=mp.exp(4 * n) / w(n))
        return cls.cache[n]


def gl(segs):
    for a_, b_ in segs:
        mid, half = (a_ + b_) / 2, (b_ - a_) / 2
        for x, wt in GL6:
            yield mid + half * x, half * wt


def uniform(lo, hi, width):
    count = max(1, int(mp.ceil((hi - lo) / width)))
    return [(lo + (hi - lo) * i / count, lo + (hi - lo) * (i + 1) / count) for i in range(count)]


DEEP = uniform(nc.N_BEGIN, mp.mpf(-1), mp.mpf(1) / 2)


def green(bg, n_obs, r_c):
    q_obs, xi_obs, a_obs = q(n_obs), conf(n_obs), mp.exp(n_obs)
    full, part = {k: mp.mpf(0) for k in FIELDS}, {k: mp.mpf(0) for k in FIELDS}
    if r_c is None:
        segs = DEEP + uniform(mp.mpf(-1), n_obs, mp.mpf(1) / 8)
        n_r = None
    else:
        lo, hi = n_obs - 2 * r_c, n_obs - r_c / 2                     # conf(lo) - xi_obs > r_c > conf(hi) - xi_obs
        for _ in range(120):
            mid = (lo + hi) / 2
            if conf(mid) - xi_obs > r_c:
                lo = mid
            else:
                hi = mid
        n_r = (lo + hi) / 2
        edges, j = [n_r], 1
        while n_r - r_c * (3 ** j - 1) / 2 > -1:
            edges.append(n_r - r_c * (3 ** j - 1) / 2)
            j += 1
        edges = edges[::-1]
        segs = DEEP + uniform(mp.mpf(-1), edges[0], mp.mpf(1) / 8) + list(zip(edges[:-1], edges[1:])) + uniform(n_r, n_obs, (n_obs - n_r) / 2)
    for n, wq in gl(segs):
        nd = Node.get(bg, n)
        kern = mp.exp(n) * (nd["q"] - q_obs)
        base = -wq * nd["m"]
        for k in FIELDS:
            full[k] += base * kern * nd["v"]["S"][k]
        if r_c is None:
            continue
        if n >= n_r:
            for k in FIELDS:
                part[k] += base * kern * nd["v"]["S"][k]
        else:
            d_eta = nd["xi"] - xi_obs
            tail = (kern - d_eta / a_obs) * (r_c / d_eta) ** 3
            for k in FIELDS:
                part[k] += base * tail * nd["v"]["S"][k]
    return full, part


def stencil(f):
    return (25 * f[0] - 48 * f[1] + 36 * f[2] - 16 * f[3] + 3 * f[4]) / (12 * STEP)


def solar(bg, psi, y_gr, forced):
    lf, lg = [], []
    gam0 = None
    for i in range(5):
        v = bg.vals(-i * STEP)
        if forced:
            big_f, f_y = 1 + v["U"], mp.mpf(0)
        else:
            big_f, f_y = 1 + v["Fb"], v["f_Y"]
        g = (big_f + 4 * v["V"]) / (big_f + 8 * v["V"])
        big_f_loc = big_f + 4 * v["V"] * (1 - 2 * g) * psi + f_y * (2 * g - 1) ** 2 * y_gr
        big_v_loc = v["V"] + 2 * f_y * (2 * g - 1) * psi
        if i == 0:
            gam0 = (big_f_loc + 4 * big_v_loc) / (big_f_loc + 8 * big_v_loc)
        lf.append(mp.log(big_f_loc))
        lg.append(mp.log((big_f_loc + 8 * big_v_loc) / (big_f_loc * (big_f_loc + 6 * big_v_loc))))
    return gam0, stencil(lg), -stencil(lf)


def main(result_path, out_path):
    r = json.load(open(result_path))
    bg = Bg()
    comps = []

    def compare(name, mine, theirs, tol):
        mine, theirs = mp.mpf(mine), mp.mpf(repr(theirs))
        rel = abs(mine / theirs - 1)
        comps.append(dict(name=name, check=mp.nstr(mine, 15), main=float(theirs), relative_difference=mp.nstr(rel, 3), tolerance=tol, agree=bool(rel <= tol)))

    today = bg.vals(0)
    compare("F today", 1 + today["Fb"], r["today"]["F"], 1e-8)
    ys = {}
    for loc in ("moon_orbit", "sun_surface", "neutron_star"):
        ys[loc] = y_static(loc)
        compare("Y_s at %s (X_s = 2 Psi)" % loc, ys[loc][0], r["a_sign"]["locations"][loc]["Y_s_x_equals_2psi"], 1e-6)
    psi, y_gr = ys["moon_orbit"][1], ys["moon_orbit"][0]
    for forced, key in ((False, "b_unscreened"), (True, "b_forced")):
        g, gp, gf = solar(bg, psi, y_gr, forced)
        compare("gamma (%s)" % key, g, r[key]["gamma"], 1e-6)
        compare("dln G_Psi/dN (%s)" % key, gp, r[key]["gdot_psi_in_h0"], 1e-6)
        compare("-dln F/dN (%s)" % key, gf, r[key]["gdot_f_in_h0"], 1e-6)
    full0, _ = green(bg, mp.mpf(0), None)
    recon = {k: mp.nstr(abs(full0[k] / today[k] - 1), 3) for k in FIELDS}
    rates = {k: today["d" + k] for k in FIELDS}
    for r_mpc in R_LIST:
        r_c = mp.mpf(r_mpc) / (C_KMS / H0)
        parts = [green(bg, -i * STEP, r_c)[1] for i in range(5)]
        main_eps = r["c_feedback"]["eps"]["%g Mpc" % r_mpc]["fields"]
        for k in FIELDS:
            compare("eps value %s, %g Mpc" % (k, r_mpc), abs(parts[0][k] / today[k]), main_eps[k]["value"], 1e-6)
            compare("eps rate %s, %g Mpc" % (k, r_mpc), abs(stencil([p[k] for p in parts]) / rates[k]), main_eps[k]["rate"], 1e-6)
    ok = all(c["agree"] for c in comps)
    out = dict(mpmath=mp.__version__, dps=mp.mp.dps, all_agree=ok, comparisons=len(comps), integrator_error=mp.nstr(bg.run.err, 3),
               green_reconstruction_relative=recon, checks=comps)
    json.dump(out, open(out_path, "w"), indent=1)
    worst = max(mp.mpf(c["relative_difference"]) for c in comps)
    print("all agree: %s | comparisons %d | largest relative difference %s" % (ok, len(comps), mp.nstr(worst, 3)))


if __name__ == "__main__":
    main(*sys.argv[1:3])
