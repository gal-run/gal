"""Independent check of nonlocal_lensing.py with mpmath at 30 digits.

Registered in private record monorepo#5518 comment 7566377757 .
Usage: nonlocal_lensing_checks.py <result.json> <checks.json>

Imports nothing from nonlocal_lensing.py or nonlocal_growth.py and nothing from SciPy. Background and growth come from
the merged mpmath reconstruction (nonlocal_growth_checks.Run, its own extrapolation integrator from N = -30), stepped
here along N with the growth equations switched on at z = 99 (delta = a, delta' = delta for both models). Own
Gauss-Legendre rule (6 nodes; steps of about 1/32 in N below z = 99, 48 steps above), own distances by mpmath
quadrature, own transfer function. Above z = 99 both models have delta = a and Sigma = 1.
"""
import json
import sys

import mpmath as mp

import nonlocal_growth_checks as nc

mp.mp.dps = 30
H = nc.H0 / 100
OM = nc.OM
OB_H2, N_S, THETA = mp.mpf("0.02236"), mp.mpf("0.9649"), mp.mpf("2.7255") / mp.mpf("2.7")
C_OVER_H0 = mp.mpf("299792.458") / nc.H0
Z_STAR, Z_SWITCH, Z_SOURCE_MAX, Z_TAIL = mp.mpf(1090), mp.mpf(99), mp.mpf(6), mp.mpf(12)
L_CHECK = (8, 40, 100, 200, 400)
ELL_CHECK = (100, 300, 1000)
MEDIANS = ("0.5", "0.7", "0.9")


def legendre_rule(m):
    """Nodes and weights of the m-point Gauss-Legendre rule on [-1, 1], by Newton iteration on P_m."""
    xs, ws = [], []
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
        xs.append(x)
        ws.append(2 / ((1 - x * x) * dp * dp))
    return xs, ws


RX, RW = legendre_rule(6)


def rule(lo, hi, segments):
    out = []
    width = (hi - lo) / segments
    for j in range(segments):
        a, b = lo + j * width, lo + (j + 1) * width
        out += [((b - a) / 2 * x + (a + b) / 2, (b - a) / 2 * w, a) for x, w in zip(RX, RW)]
    return out


def inv_e(z):
    return 1 / mp.sqrt(nc.e2(-mp.log(1 + z)))


def transfer(k):
    om_h2 = OM * H * H
    fb = OB_H2 / om_h2
    s = mp.mpf("44.5") * mp.log(mp.mpf("9.83") / om_h2) / mp.sqrt(1 + 10 * OB_H2 ** mp.mpf("0.75"))
    alpha = 1 - mp.mpf("0.328") * mp.log(431 * om_h2) * fb + mp.mpf("0.38") * mp.log(mp.mpf("22.3") * om_h2) * fb ** 2
    gamma = OM * H * (alpha + (1 - alpha) / (1 + (mp.mpf("0.43") * k * s) ** 4))
    q = k / H * THETA ** 2 / gamma
    l0 = mp.log(2 * mp.e + mp.mpf("1.8") * q)
    c0 = mp.mpf("14.2") + 731 / (1 + mp.mpf("62.5") * q)
    return l0 / (l0 + c0 * q * q)


def p0(k):
    return k ** N_S * transfer(k) ** 2


class Track:
    """Background plus both growth equations from z = 99 to today, stored at segment edges."""

    def __init__(self, run, segments):
        self.run = run
        self.n0 = -mp.log(1 + Z_SWITCH)
        a0 = mp.exp(self.n0)
        state = list(run.at(self.n0)) + [a0, a0, a0, a0]
        self.width = -self.n0 / segments
        self.edges = [(self.n0, state)]
        n = self.n0
        for j in range(segments):
            nxt = self.n0 + (j + 1) * self.width if j < segments - 1 else mp.mpf(0)
            state = run.advance(n, state, nxt, with_growth=True)
            n = nxt
            self.edges.append((n, state))

    def at(self, n):
        left = max((e for e in self.edges if e[0] <= n), key=lambda e: e[0])
        s = left[1] if left[0] == n else self.run.advance(left[0], left[1], n, with_growth=True)
        y = nc.R * mp.exp(n)
        big_f = 1 + nc.K * y ** 4 * s[3]
        return dict(sigma=1 / big_f, dm=s[9], dl=s[11])


def chi_cumulative(zs):
    order = sorted(range(len(zs)), key=lambda i: zs[i])
    out, prev, acc = [None] * len(zs), mp.mpf(0), mp.mpf(0)
    for i in order:
        acc += mp.quad(inv_e, [prev, zs[i]])
        out[i] = C_OVER_H0 * acc
        prev = zs[i]
    return out


def points(track, n_low, segments_low, n_high_segments):
    """(n, weight, z, chi, sigma, dm, dl, jacobian) for N from n_low to 0."""
    pts = []
    if n_low < track.n0:
        for n, w, _ in rule(n_low, track.n0, segments_low):
            a = mp.exp(n)
            pts.append([n, w, 1, a, a])
    for n, w, _ in rule(max(n_low, track.n0), mp.mpf(0), n_high_segments):
        v = track.at(n)
        pts.append([n, w, v["sigma"], v["dm"], v["dl"]])
    zs = [mp.expm1(-p[0]) for p in pts]
    chis = chi_cumulative(zs)
    return [dict(n=p[0], w=p[1], z=z, chi=c, sigma=p[2], dm=p[3], dl=p[4],
                 jac=C_OVER_H0 * mp.exp(-p[0]) * inv_e(z) * mp.exp(-2 * p[0])) for p, z, c in zip(pts, zs, chis)]


def ratio(pts, kernel, ell):
    num = den = mp.mpf(0)
    for p, g in zip(pts, kernel):
        base = p["w"] * p["jac"] * g * g * p0((ell + mp.mpf(1) / 2) / p["chi"])
        num += base * (p["sigma"] * p["dm"]) ** 2
        den += base * p["dl"] ** 2
    return num / den


def smail(median):
    t_m = mp.findroot(lambda t: 1 - (1 + t) * mp.exp(-t) - mp.mpf(1) / 2, mp.mpf("1.7"))
    z0 = median / t_m ** (mp.mpf(2) / 3)
    n_of = lambda z: z * z * mp.exp(-(z / z0) ** mp.mpf("1.5")) / (2 * z0 ** 3 / 3)
    tail = lambda z: (1 + (z / z0) ** mp.mpf("1.5")) * mp.exp(-(z / z0) ** mp.mpf("1.5"))
    return z0, n_of, tail


def main(result_path, out_path):
    res = json.load(open(result_path))
    run = nc.Run(6)
    segments_high = int(mp.ceil(mp.log(1 + Z_SWITCH) * 32))
    track = Track(run, segments_high)
    checks = []

    def compare(name, mine, theirs, tol):
        diff = abs(mine - mp.mpf(repr(theirs))) / abs(mine)
        checks.append(dict(name=name, mine=mp.nstr(mine, 15), theirs=theirs, relative_difference=mp.nstr(diff, 5), tolerance=tol,
                           agree=bool(diff <= tol)))

    sigma0 = track.at(mp.mpf(0))["sigma"]
    compare("Sigma today", sigma0, res["today"]["Sigma"], 1e-8)
    cmb_pts = points(track, -mp.log(1 + Z_STAR), 48, segments_high)
    chi_star = C_OVER_H0 * mp.quad(inv_e, [0, 1, 10, 100, Z_STAR])
    kernel = [(chi_star - p["chi"]) / chi_star for p in cmb_pts]
    theirs = {d["multipole"]: d["R"] for d in res["cmb"]["ratio"]["at"]}
    for ell in L_CHECK:
        compare("CMB R(L=%d)" % ell, ratio(cmb_pts, kernel, ell), theirs[ell], 1e-6)
    n_src = -mp.log(1 + Z_SOURCE_MAX)
    sh_pts = points(track, n_src, 1, int(mp.ceil(-n_src * 32)))
    zgrid = rule(mp.mpf(0), Z_TAIL, 240)
    zg_chi = chi_cumulative([q[0] for q in zgrid])
    seg_w = Z_TAIL / 240
    partial = []
    for p in sh_pts:
        upper = (int(mp.floor(p["z"] / seg_w)) + 1) * seg_w
        sub = rule(p["z"], upper, 1)
        partial.append((upper, [(zz, w, p["chi"] + C_OVER_H0 * mp.quad(inv_e, [p["z"], zz])) for zz, w, _ in sub]))
    for med in MEDIANS:
        z0, n_of, tail = smail(mp.mpf(med))
        seg_sums = {}
        for (zz, w, a), c in zip(zgrid, zg_chi):
            seg_sums[a] = seg_sums.get(a, mp.mpf(0)) + w * n_of(zz) / c
        edges = sorted(seg_sums)
        kernel = []
        for p, (upper, sub) in zip(sh_pts, partial):
            part = sum((w * n_of(zz) / c for zz, w, c in sub), mp.mpf(0))
            above = sum((seg_sums[e] for e in edges if e >= upper - seg_w / 2), mp.mpf(0))
            kernel.append(tail(p["z"]) - p["chi"] * (part + above))
        theirs = {d["multipole"]: d["R"] for d in res["shear"]["per_median"][med]["at"]}
        for ell in ELL_CHECK:
            compare("shear median %s R(l=%d)" % (med, ell), ratio(sh_pts, kernel, ell), theirs[ell], 1e-6)
    failures = [c["name"] for c in checks if not c["agree"]]
    out = dict(mpmath=mp.__version__, dps=mp.mp.dps, comparisons=len(checks), failures=failures, all_agree=not failures,
               integrator_error_estimate=mp.nstr(run.err, 5), checks=checks)
    json.dump(out, open(out_path, "w"), indent=1)
    print("all agree:", not failures, "| comparisons:", len(checks), "| failures:", failures, "| largest:",
          max(mp.mpf(c["relative_difference"]) for c in checks))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
