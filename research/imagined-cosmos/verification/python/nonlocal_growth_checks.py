"""Independent check of nonlocal_growth.py with mpmath at 30 digits. It imports nothing from the main script.

Usage: nonlocal_growth_checks.py <result.json> <checks.json>
Own integrator (modified midpoint with Richardson extrapolation, fixed steps), start at N = -30 instead of -45, and the
retarded integrals of X', Y' and U + f (eqs. 25, 26, 30 of arXiv:1902.08075) by quadrature as a cross-check of the
differential equations.
"""
import json
import sys

import mpmath as mp

mp.mp.dps = 30
STEP = mp.mpf(1) / 8
SEQUENCE = (2, 4, 6, 8, 10, 12, 14, 16)
N_BEGIN = mp.mpf(-30)
OM, H0, SIGMA8 = mp.mpf("0.3166"), mp.mpf("67.27"), mp.mpf("0.8120")
ORAD = mp.mpf("4.184e-5") / (H0 / 100) ** 2
OL = 1 - OM - ORAD
R = OM / ORAD
K = OL * ORAD ** 3 / OM ** 4
Z_START = mp.mpf(99)


def e2(n):
    return ORAD * mp.exp(-4 * n) + OM * mp.exp(-3 * n) + OL


def xi(n):
    return -(4 * ORAD * mp.exp(-4 * n) + 3 * OM * mp.exp(-3 * n)) / (2 * e2(n))


def rhs(n, s, on, coefficient, with_growth):
    x1, y1, q1, fcap, xs, ys, v, u, f1 = s[:9]
    w = xi(n)
    big_a = (OM * mp.exp(-3 * n) / 2 + 2 * OL) / (e2(n) * R * mp.exp(n))
    src = 6 * ORAD * mp.exp(-4 * n) / e2(n)
    p = q1 - 2 * fcap
    out = [-(4 + w) * x1 - 6 * big_a, -(5 + w) * y1 + x1 ** 2, -(7 + w) * q1 - src, q1 - 6 * fcap, x1 - xs, y1 - 2 * ys]
    if on:
        out += [u - 3 * v, -(6 + w) * u - 12 * big_a * x1 / y1 * v - 6 * big_a * p / y1, -4 * f1 + p + 2 * x1 * v]
    else:
        out += [mp.mpf(0), mp.mpf(0), q1 - 6 * fcap]
    if with_growth:
        y = R * mp.exp(n)
        big_f, big_v = 1 + K * y ** 4 * fcap, K * y ** 3 * v
        mu = (big_f + 8 * big_v) / (big_f * (big_f + coefficient * big_v))
        pref = mp.mpf(3) / 2 * OM * mp.exp(-3 * n) / e2(n)
        d, dd, dl, ddl = s[9:13]
        out += [dd, -(2 + w) * dd + pref * mu * d, ddl, -(2 + w) * ddl + pref * dl]
    return out


def midpoint(f, n, s, big_h, m):
    h = big_h / m
    z0, z1 = s, [a + h * b for a, b in zip(s, f(n, s))]
    for i in range(1, m):
        z0, z1 = z1, [a + 2 * h * b for a, b in zip(z0, f(n + i * h, z1))]
    return [(a + b + h * c) / 2 for a, b, c in zip(z0, z1, f(n + big_h, z1))]


def step(f, n, s, big_h):
    """One extrapolated step; the difference of the last two extrapolations is returned as an error estimate."""
    table = []
    for j, m in enumerate(SEQUENCE):
        row = [midpoint(f, n, s, big_h, m)]
        for kk in range(1, j + 1):
            ratio = (mp.mpf(m) / SEQUENCE[j - kk]) ** 2
            row.append([a + (a - b) / (ratio - 1) for a, b in zip(row[kk - 1], table[j - 1][kk - 1])])
        table.append(row)
    best, prev = table[-1][-1], table[-2][-1]
    err = max(abs(a - b) / (abs(a) + mp.mpf("1e-25")) for a, b in zip(best, prev))
    return best, err


class Run:
    def __init__(self, coefficient, n_on=None):
        """n_on None: branch A. Otherwise zero data for V at n_on."""
        self.c, self.err = coefficient, mp.mpf(0)
        lny = mp.log(R * mp.exp(N_BEGIN))
        base = [mp.mpf(-3) / 2, mp.mpf(3) / 4, mp.mpf(-6) / 5, mp.mpf(-1) / 5, mp.mpf(-3) / 2, mp.mpf(3) / 8]
        if n_on is None:
            v0 = mp.mpf(16) / 35 * lny
            state, self.n_on = base + [v0, mp.mpf(16) / 35 + 3 * v0, -mp.mpf(12) / 35 * lny - mp.mpf(4) / 35], N_BEGIN
        else:
            state, self.n_on = base + [mp.mpf(0), mp.mpf(0), base[3]], mp.mpf(n_on)
        self.nodes = [(N_BEGIN, state)]
        n = N_BEGIN
        while n < 0:
            nxt = min(n + STEP, mp.mpf(0))
            if n < self.n_on < nxt:
                nxt = self.n_on
            state = self.advance(n, state, nxt)
            n = nxt
            self.nodes.append((n, state))

    def advance(self, n, state, target, with_growth=False):
        on = n >= self.n_on
        f = lambda t_, s_: rhs(t_, s_, on, self.c, with_growth)
        state, err = step(f, n, state, target - n)
        self.err = max(self.err, err)
        return state

    def at(self, n):
        left = max((node for node in self.nodes if node[0] <= n), key=lambda node: node[0])
        return left[1] if left[0] == n else self.advance(left[0], left[1], n)

    def physical(self, n):
        s = self.at(n)
        y = R * mp.exp(n)
        return dict(F=1 + K * y ** 4 * s[3], V=K * y ** 3 * s[6])

    def pole(self):
        """Largest-redshift zero of F + cV for z <= 99, or None."""
        d = lambda n: (lambda q: q["F"] + self.c * q["V"])(self.physical(n))
        edge = -mp.log(1 + Z_START)
        coarse = [edge] + [node[0] for node in self.nodes if node[0] > edge]
        inside = [lo + (hi - lo) * i / 16 for lo, hi in zip(coarse[:-1], coarse[1:]) for i in range(16)] + [coarse[-1]]
        for lo, hi in zip(inside[:-1], inside[1:]):
            if d(lo) * d(hi) < 0:
                for _ in range(90):
                    mid = (lo + hi) / 2
                    lo, hi = (mid, hi) if d(lo) * d(mid) > 0 else (lo, mid)
                return (lo + hi) / 2
        return None

    def growth(self, redshifts, n_stop, n_pole):
        """f sigma8 of the model and of LambdaCDM at the redshifts, both started at z = 99 with delta = a, delta' = delta.
        Steps shrink to a quarter of the distance to the pole, which is a singular point of the growth equation."""
        n0 = -mp.log(1 + Z_START)
        a0 = mp.exp(n0)
        state = list(self.at(n0)) + [a0, a0, a0, a0]
        targets = sorted([-mp.log(1 + mp.mpf(repr(z))) for z in redshifts if -mp.log(1 + mp.mpf(repr(z))) <= n_stop] + [n_stop])
        n, seen = n0, {}
        for target in targets:
            while n < target:
                reach = STEP if n_pole is None else min(STEP, (n_pole - n) / 4)
                nxt = min(n + reach, target)
                state = self.advance(n, state, nxt, with_growth=True)
                n = nxt
            seen[target] = list(state)
        # LambdaCDM alone to today for the normalisation
        ref, m = [a0, a0], n0
        g = lambda t_, s_: [s_[1], -(2 + xi(t_)) * s_[1] + mp.mpf(3) / 2 * OM * mp.exp(-3 * t_) / e2(t_) * s_[0]]
        marks = {}
        for target in sorted([-mp.log(1 + mp.mpf(repr(z))) for z in redshifts] + [mp.mpf(0)]):
            while m < target:
                nxt = min(m + STEP, target)
                ref, err = step(g, m, ref, nxt - m)
                self.err = max(self.err, err)
                m = nxt
            marks[target] = list(ref)
        norm = SIGMA8 / marks[mp.mpf(0)][0]
        out = {}
        for z in redshifts:
            target = -mp.log(1 + mp.mpf(repr(z)))
            out[z] = dict(model=norm * seen[target][10] if target in seen else None, lcdm=norm * marks[target][1])
        return out


def retarded(a):
    """x1, y1, F1 at scale factor a from the retarded integrals."""
    w = lambda s: mp.sqrt(ORAD + OM * s + OL * s ** 4)                 # h s^2
    cuts = lambda top: [mp.mpf(0)] + [c for c in (mp.mpf("1e-8"), mp.mpf("1e-6"), mp.mpf("1e-4"), mp.mpf("1e-2")) if c < top] + [top]
    dx = lambda s: -(s ** 2 / (w(s) * s ** 3)) * mp.quad(lambda r_: (3 * OM + 12 * OL * r_ ** 3) * r_ / w(r_), cuts(s)) if s > 0 else mp.mpf(0)
    dy = (a ** 2 / (w(a) * a ** 3)) * mp.quad(lambda s: w(s) * dx(s) ** 2, cuts(a))
    q = lambda s: -(6 * OL * s ** 2 / (w(s) * s ** 3)) * mp.quad(lambda r_: r_ ** 4 / w(r_), cuts(s)) if s > 0 else mp.mpf(0)
    fb = mp.quad(lambda s: s * q(s), cuts(a)) / a ** 2
    y = R * a
    return dict(x1=dx(a) / y, y1=dy / y ** 2, F1=fb / (K * y ** 4))


def main(result_path, out_path):
    r = json.load(open(result_path))
    if "inputs" not in r or not r["uniqueness"]["control_agrees"]:
        why = r["verdict"]["summary"] if "inputs" not in r else "branch A was redefined by eq. 44, which this check does not implement"
        json.dump(dict(skipped=why, all_agree=False), open(out_path, "w"), indent=1)
        print("skipped:", why)
        return 0 if "inputs" not in r else 1
    c = mp.mpf(repr(r["inputs"]["coefficient"]))
    rows = []

    def compare(name, mine, theirs, tol, relative):
        if mine is None or theirs is None:
            rows.append(dict(name=name, check=str(mine), main=str(theirs), agrees=bool(mine is None and theirs is None)))
            return
        d = abs(mine - mp.mpf(repr(theirs)))
        if relative:
            d = d / abs(mp.mpf(repr(theirs)))
        rows.append(dict(name=name, check=mp.nstr(mine, 18), main=repr(theirs), difference=mp.nstr(d, 5), tolerance=mp.nstr(tol, 3), agrees=bool(d <= tol)))

    tol = mp.mpf("1e-6")
    worst = mp.mpf(0)
    for label, n_on in (("A", None), ("Z(-16)", -16)):
        run = Run(c, n_on)
        main_branch = r["branches"][label]
        today = run.physical(mp.mpf(0))
        compare(label + " V today", today["V"], main_branch["today"]["V"], tol, True)
        compare(label + " F today", today["F"], main_branch["today"]["F"], tol, True)
        n_p = run.pole()
        z_p = None if n_p is None else mp.exp(-n_p) - 1
        compare(label + " pole redshift", z_p, main_branch["pole_redshift"], tol, True)
        table = main_branch["growth"]["z_i=99"]["fsigma8"]
        n_stop = mp.mpf(0) if z_p is None else -mp.log(1 + z_p + mp.mpf("0.01"))
        mine = run.growth([row["z"] for row in table], n_stop, n_p)
        for row in table:
            if row["model"] is not None:
                compare(label + " f sigma8 at z=%g" % row["z"], mine[row["z"]]["model"], row["model"], tol, False)
            compare(label + " LambdaCDM f sigma8 at z=%g" % row["z"], mine[row["z"]]["lcdm"], row["lcdm"], tol, False)
        worst = max(worst, run.err)
        if label == "A":
            own = []
            for a in (mp.mpf("1e-3"), mp.mpf("0.1"), mp.mpf(1)):
                s = run.at(mp.log(a))
                with mp.workdps(20):
                    ret = retarded(a)
                for key, idx in (("x1", 0), ("y1", 1), ("F1", 3)):
                    own.append(dict(name="retarded integral against differential equation: %s at a=%s" % (key, mp.nstr(a, 3)),
                                    difference=mp.nstr(abs(ret[key] - s[idx]) / abs(ret[key]), 5)))
    ok_own = all(mp.mpf(o["difference"]) < mp.mpf("1e-9") for o in own) and worst < mp.mpf("1e-12")
    ok = all(x["agrees"] for x in rows) and ok_own
    json.dump(dict(mpmath=mp.__version__, digits=mp.mp.dps, all_agree=bool(ok), failures=[x["name"] for x in rows if not x["agrees"]],
                   comparisons=len(rows), largest_step_error_estimate=mp.nstr(worst, 5), own_checks=own, rows=rows), open(out_path, "w"), indent=1)
    print("all agree:", ok, "| comparisons:", len(rows), "| failures:", [x["name"] for x in rows if not x["agrees"]],
          "| step error:", mp.nstr(worst, 5), "| own:", [(o["name"][-16:], o["difference"]) for o in own])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
