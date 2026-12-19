"""Does Deser and Woodard's screening of their 2019 nonlocal model operate in the solar system?

Registered in private record monorepo#5521 comment 7567112733 .
Usage: nonlocal_screening.py <nonlocal-growth-identities.json> <nonlocal-screening-identities.json> <result.json>

Background from the merged nonlocal_growth.py, branch A on the Planck 2018 inputs, unchanged. N = ln a, prime = d/dN,
H in units of H0, c = 1. Quasi-static local fields from the growth unit's recorded perturbations with Phi = gamma Psi:
dX = (4 gamma - 2) Psi, dU = 4 V (1 - 2 gamma) Psi, dV = 2 f_Y (2 gamma - 1) Psi, and at second order
Y_s = X_s^2 / 2 - lap^-1(X_s lap X_s). Item A labels with X_s = 2 Psi (the registered, larger form).
Item C: J(N) = -int dN' a' [Q(N') - Q(N)] a'^2 S(N') / h(N'), Q(N) = int_N^0 dn / (a^3 h), the exact homogeneous
kernel G0(eta, eta') = a a' int ds / a^2; light-cone part d_eta / a, tail G0/a - d_eta / a, taken uniform inside the cone.
"""
import json
import math
import sys
import warnings

import numpy
import scipy
from scipy import integrate, optimize

import nonlocal_growth as ng

UNIT = "COSMOS-NONLOCAL-SCREENING-20261209"
C_M_S = 299792458.0
MPC_M = 3.0856775814913673e22
KPC_M = MPC_M / 1000.0
AU_M = 1.495978707e11
GM_SUN_M = 1.32712440018e20 / C_M_S ** 2
GM_EARTH_M = 3.986004418e14 / C_M_S ** 2
R_SUN_M, R_EARTH_M, EARTH_MOON_M = 6.957e8, 6.371e6, 3.844e8
RHO_CRIT_MSUN_MPC3 = 2.775e11 * (ng.PLANCK["h0"] / 100.0) ** 2
# U = -k G M^2 / R, so the mass-weighted mean of the body's own potential is -2 k G M / R.
BODIES = dict(
    sun=dict(gm=GM_SUN_M, radius=R_SUN_M, k=1.5, note="polytrope n = 3"),
    earth=dict(gm=GM_EARTH_M, radius=R_EARTH_M, k=0.666, note="PREM binding energy 2.49e32 J"),
    neutron_star=dict(gm=1.4 * GM_SUN_M, radius=12000.0, k=0.75, note="polytrope n = 1; weak-field formula extrapolated"))
MILKY_WAY = dict(m200=1.0e12, concentration=10.0, r0_kpc=8.2)
DISTANT = dict(m31=dict(mass=1.5e12, distance_mpc=0.765, k=1.0), virgo=dict(mass=1.2e15, distance_mpc=16.5, k=2.0))
CASSINI = (2.1e-5, 2.3e-5)
LLR = dict(hofmann_2018=(7.1e-14, 7.6e-14), biskupek_2021=(-5.0e-15, 9.6e-15))
R_LIST_MPC = (1.0, 3.0, 10.0, 30.0)
LABEL_R_MPC = 10.0
MARGIN, N_EXCLUDE, INVERSE_EPS = 100.0, 5.0, 1000.0
RECONSTRUCTION_TOL = 1e-6
FD_STEP = 1e-3
FIELDS = ("X", "Y", "U", "V")
GL_X, GL_W = numpy.polynomial.legendre.leggauss(8)
GL16_X, GL16_W = numpy.polynomial.legendre.leggauss(16)
SEGMENT = 1.0 / 8.0
TABLE_STEP = 1.0 / 64.0


def r200_mpc(mass):
    return (3.0 * mass / (4.0 * math.pi * 200.0 * RHO_CRIT_MSUN_MPC3)) ** (1.0 / 3.0)


class Galaxy:
    """NFW halo truncated at r200; lengths in metres, potentials dimensionless (c = 1)."""

    def __init__(self, m200, conc):
        self.gm = m200 * GM_SUN_M
        self.r200 = r200_mpc(m200) * MPC_M
        self.rs, self.c = self.r200 / conc, conc
        self.mc = math.log(1.0 + conc) - conc / (1.0 + conc)
        self.amp = self.gm / (self.rs * self.mc)                     # 4 pi G rho_s r_s^2

    def psi(self, r):
        if r >= self.r200:
            return -self.gm / r
        x = r / self.rs
        return -self.amp * (math.log1p(x) / x - 1.0 / (1.0 + self.c))

    def g_rho(self, r):
        """4 pi G rho(r)."""
        x = r / self.rs
        return self.amp / (self.rs ** 2 * x * (1.0 + x) ** 2) if r < self.r200 else 0.0

    def self_term(self, r):
        """4 G int psi rho / |x - x'| d^3x' at radius r (spherical average of 1/|x - x'|)."""
        f_in = lambda s: self.psi(s) * self.g_rho(s) * s * s
        f_out = lambda s: self.psi(s) * self.g_rho(s) * s
        pts = [self.rs * t for t in (1e-3, 1e-2, 0.1, 1.0) if self.rs * t < r]
        inner = integrate.quad(f_in, 0.0, r, points=pts or None, limit=400, epsabs=0.0, epsrel=1e-12)[0] / r
        outer = integrate.quad(f_out, r, self.r200, limit=400, epsabs=0.0, epsrel=1e-12)[0]
        return 4.0 * (inner + outer)                                  # 4 G * 4 pi int ... / (4 pi) with g_rho = 4 pi G rho


def static_y(location):
    """Y_s with X_s = 2 Psi: 2 Psi^2 + 4 G int Psi rho / |x - x'|, for the Moon's orbit, the Sun's surface or a neutron star."""
    gal = Galaxy(MILKY_WAY["m200"], MILKY_WAY["concentration"])
    r0 = MILKY_WAY["r0_kpc"] * KPC_M
    far = {}
    for name, d in DISTANT.items():
        far[name] = dict(gm=d["mass"] * GM_SUN_M, dist=d["distance_mpc"] * MPC_M, self_mean=-2.0 * d["k"] * d["mass"] * GM_SUN_M / (r200_mpc(d["mass"]) * MPC_M))
    psi_far_here = sum(-v["gm"] / v["dist"] for v in far.values())
    psi_mw_m31 = -gal.gm / far["m31"]["dist"]
    ext = dict(m31=psi_mw_m31 + (-far["virgo"]["gm"] / far["virgo"]["dist"]), virgo=-gal.gm / far["virgo"]["dist"] - far["m31"]["gm"] / far["virgo"]["dist"])
    terms = {}
    if location == "neutron_star":
        b = BODIES["neutron_star"]
        psi_s = -b["gm"] / b["radius"]
        psi_here = psi_s + gal.psi(r0) + psi_far_here
        mean = -2.0 * b["k"] * b["gm"] / b["radius"] + gal.psi(r0) + psi_far_here
        terms["neutron_star"] = -4.0 * psi_s * mean
    else:
        sun, earth = BODIES["sun"], BODIES["earth"]
        d_sun = R_SUN_M if location == "sun_surface" else AU_M
        psi_sun = -sun["gm"] / d_sun
        psi_mw = gal.psi(r0)
        bg_at_sun = psi_mw + psi_far_here
        terms["sun"] = -4.0 * psi_sun * (-2.0 * sun["k"] * sun["gm"] / sun["radius"] + bg_at_sun)
        psi_here = psi_sun + psi_mw + psi_far_here
        if location == "moon_orbit":
            psi_earth = -earth["gm"] / EARTH_MOON_M
            terms["earth"] = -4.0 * psi_earth * (-2.0 * earth["k"] * earth["gm"] / earth["radius"] - sun["gm"] / AU_M + bg_at_sun)
            psi_here += psi_earth
    terms["milky_way_self"] = gal.self_term(r0)
    terms["milky_way_external"] = -4.0 * gal.psi(r0) * psi_far_here
    for name, v in far.items():
        terms[name] = -4.0 * (-v["gm"] / v["dist"]) * (v["self_mean"] + ext[name])
    terms["square"] = 2.0 * psi_here ** 2
    return dict(psi=psi_here, terms=terms, y_s=sum(terms.values()))


class Field:
    def __init__(self, cos, bg):
        self.cos, self.bg = cos, bg
        self.q_func = lambda t: math.exp(-t) / self.w(t)
        self.xi_func = lambda t: math.exp(t) / self.w(t)
        self.q_tab, self.xi_tab = self.table(self.q_func), self.table(self.xi_func)

    def w(self, n):
        c = self.cos
        return math.sqrt(c.orad + c.om * math.exp(n) + c.ol * math.exp(4.0 * n))

    def table(self, func):
        """Cumulative int_grid[k]^0 func by 16-point Gauss-Legendre on cells of width TABLE_STEP."""
        lo = self.bg.n_on
        count = int(round(-lo / TABLE_STEP))
        grid = numpy.linspace(lo, 0.0, count + 1)
        cells = [self.gl16(func, a_, b_) for a_, b_ in zip(grid[:-1], grid[1:])]
        cum = numpy.zeros(count + 1)
        for k in range(count - 1, -1, -1):
            cum[k] = cum[k + 1] + cells[k]
        return grid, cum

    @staticmethod
    def gl16(func, a_, b_):
        mid, half = (a_ + b_) / 2.0, (b_ - a_) / 2.0
        return half * sum(w_ * func(mid + half * x_) for x_, w_ in zip(GL16_X, GL16_W))

    def lookup(self, tab, func, n):
        grid, cum = tab
        k = min(max(int((n - grid[0]) / TABLE_STEP), 0), len(grid) - 2)
        while grid[k] > n:
            k -= 1
        while grid[k + 1] < n:
            k += 1
        return cum[k + 1] + (self.gl16(func, n, grid[k + 1]) if n < grid[k + 1] else 0.0)

    def q(self, n):
        """int_n^0 dn / (a^3 h)."""
        return self.lookup(self.q_tab, self.q_func, n)

    def xi_conf(self, n):
        """Conformal time from n to today, c/H0 units."""
        return self.lookup(self.xi_tab, self.xi_func, n)

    def sources(self, n):
        v = self.bg.values(n)
        h2 = self.cos.e2(n)
        rb = 6.0 * h2 * self.cos.y(n) * self.cos.big_a(n)              # 6 H^2 (2 + xi) without cancellation
        f_y = (v["dFb"] + 2.0 * v["dX"] * v["V"]) / v["dY"]
        return dict(X=rb, Y=-h2 * v["dX"] ** 2, V=rb * f_y, U=-2.0 * v["V"] * rb + 2.0 * h2 * v["dV"] * v["dX"])

    def measure(self, n):
        return math.exp(4.0 * n) / self.w(n)                          # a^2 / h: d_eta' sigma = -dN' a'^2 S / h'

    def weight(self, n):
        return math.exp(5.0 * n) / self.w(n)                          # a^3 / h, first integral

    @staticmethod
    def uniform(lo, hi, width):
        count = max(1, int(math.ceil((hi - lo) / width - 1e-12)))
        edges = numpy.linspace(lo, hi, count + 1)
        return list(zip(edges[:-1], edges[1:]))

    def segments(self, n_obs, n_r, r_c):
        """Uniform segments in the past; below n_r graded geometrically in steps of r_c, where (r_c / d_eta)^3 is steep."""
        n0 = self.bg.n_on
        if n_r is None:
            return self.uniform(n0, n_obs, SEGMENT)
        edges, j = [n_r], 0
        while True:
            nxt = n_r - r_c * (2.0 ** (j + 1) - 1.0)
            if nxt <= -1.0:
                break
            edges.append(nxt)
            j += 1
        edges = edges[::-1]
        return (self.uniform(n0, edges[0], SEGMENT) + list(zip(edges[:-1], edges[1:]))
                + self.uniform(n_r, n_obs, (n_obs - n_r) / 4.0))

    @staticmethod
    def nodes(segs):
        out = []
        for a_, b_ in segs:
            mid, half = (a_ + b_) / 2.0, (b_ - a_) / 2.0
            out += [(mid + half * x, half * wgt) for x, wgt in zip(GL_X, GL_W)]
        return out

    def integrals(self, n_obs, r_c):
        """Full retarded value and the part sourced within comoving r_c (None: full only), for every field."""
        q_obs, xi_obs = self.q(n_obs), self.xi_conf(n_obs)
        a_obs = math.exp(n_obs)
        full = dict.fromkeys(FIELDS, 0.0)
        part = dict.fromkeys(FIELDS, 0.0)
        n_r = None
        if r_c is not None:
            n_r = optimize.brentq(lambda t: self.xi_conf(t) - xi_obs - r_c, n_obs - 10.0 * r_c - 1e-3, n_obs, xtol=1e-15)
        for n, wq in self.nodes(self.segments(n_obs, n_r, r_c)):
            src = self.sources(n)
            kern = math.exp(n) * (self.q(n) - q_obs)
            base = -wq * self.measure(n)
            for k in FIELDS:
                full[k] += base * kern * src[k]
            if r_c is None:
                continue
            if n >= n_r:
                for k in FIELDS:
                    part[k] += base * kern * src[k]
            else:
                d_eta = self.xi_conf(n) - xi_obs
                tail = (kern - d_eta / a_obs) * (r_c / d_eta) ** 3
                for k in FIELDS:
                    part[k] += base * tail * src[k]
        return full, part, n_r

    def first_integral(self, n_obs):
        """J'(n_obs) = -(1 / (a^3 h)) int a^3 S / h dN."""
        tot = dict.fromkeys(FIELDS, 0.0)
        for n, wq in self.nodes(self.uniform(self.bg.n_on, n_obs, SEGMENT)):
            src = self.sources(n)
            for k in FIELDS:
                tot[k] += -wq * self.weight(n) * src[k]
        pref = math.exp(-3.0 * n_obs) / math.sqrt(self.cos.e2(n_obs))
        return {k: pref * v for k, v in tot.items()}


def stencil(vals, step):
    """One-sided fourth-order derivative at the first point from f(0), f(-h), ..., f(-4h)."""
    f0, f1, f2, f3, f4 = vals
    return (25.0 * f0 - 48.0 * f1 + 36.0 * f2 - 16.0 * f3 + 3.0 * f4) / (12.0 * step)


def ode_values(bg, n):
    v = bg.values(n)
    return dict(X=v["X"], Y=v["Y"], U=v["U"], V=v["V"]), dict(X=v["dX"], Y=v["dY"], U=-2.0 * v["dX"] * v["V"], V=v["dV"])


def gamma_of(big_f, big_v):
    return (big_f + 4.0 * big_v) / (big_f + 8.0 * big_v)


def ln_g_psi(big_f, big_v):
    return math.log((big_f + 8.0 * big_v) / (big_f * (big_f + 6.0 * big_v)))


def solar(bg, psi, y_s_gr, forced):
    """gamma and the two rates of G at the Moon's orbit with the static corrections of the recorded perturbations."""
    def local(n):
        v = bg.values(n)
        f_y = (v["dFb"] + 2.0 * v["dX"] * v["V"]) / v["dY"]
        if forced:
            big_f, f_y = 1.0 + v["U"], 0.0
        else:
            big_f = v["F"]
        g0 = gamma_of(big_f, v["V"])
        d_u = 4.0 * v["V"] * (1.0 - 2.0 * g0) * psi
        d_v = 2.0 * f_y * (2.0 * g0 - 1.0) * psi
        y_model = (2.0 * g0 - 1.0) ** 2 * y_s_gr
        return big_f + d_u + f_y * y_model, v["V"] + d_v, dict(dU=d_u, dV=d_v, Y_s_model=y_model, f_Y=f_y)
    steps = [-i * FD_STEP for i in range(5)]
    locs = [local(n) for n in steps]
    big_f, big_v, corr = locs[0]
    gamma = gamma_of(big_f, big_v)
    gdot_psi = stencil([ln_g_psi(a_, b_) for a_, b_, _ in locs], FD_STEP)
    gdot_f = -stencil([math.log(a_) for a_, _, _ in locs], FD_STEP)
    h0_year = ng.PLANCK["h0"] / 3.0856775814913673e19 * 3.15576e7
    n_llr = {"%s_%s" % (k, kind): abs(g * h0_year - m) / s for k, (m, s) in LLR.items() for kind, g in (("psi", gdot_psi), ("F", gdot_f))}
    n_cassini = abs(gamma - 1.0 - CASSINI[0]) / CASSINI[1]
    smallest = min(n_cassini, n_llr["hofmann_2018_psi"], n_llr["hofmann_2018_F"])
    return dict(F=big_f, V=big_v, corrections=corr, gamma=gamma, gdot_psi_in_h0=gdot_psi, gdot_f_in_h0=gdot_f,
                per_year=dict(psi=gdot_psi * h0_year, F=gdot_f * h0_year), h0_per_year=h0_year,
                n=dict(cassini=n_cassini, **n_llr), smallest_n=smallest)


def main(prev_path, identities_path, out_path):
    ident = json.load(open(identities_path))
    if not ident.get("established"):
        raise SystemExit("identities not established")
    prev = json.load(open(prev_path))
    assert prev["mu_psi"] == "(F + 8*V)/(F*(F + 6*V))" and prev["mu_phi"] == "(F + 4*V)/(F*(F + 6*V))"
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        cos = ng.Cosmos(ng.PLANCK["om"], ng.PLANCK["or_h2"] / (ng.PLANCK["h0"] / 100.0) ** 2)
        bg = ng.Background(cos, "A")
        today = bg.values(0.0)
        f_y0 = (today["dFb"] + 2.0 * today["dX"] * today["V"]) / today["dY"]
        today = dict(today, dU=-2.0 * today["dX"] * today["V"], f_Y=f_y0)

        # A. Sign of Y
        locations = {}
        for loc in ("moon_orbit", "sun_surface", "neutron_star"):
            s = static_y(loc)
            g0 = gamma_of(today["F"], today["V"])
            y_model = (2.0 * g0 - 1.0) ** 2 * s["y_s"]
            locations[loc] = dict(psi=s["psi"], terms=s["terms"], Y_s_x_equals_2psi=s["y_s"], Y_s_model=y_model,
                                  Y=today["Y"] + s["y_s"], Y_model=today["Y"] + y_model,
                                  margin=today["Y"] - MARGIN * abs(s["y_s"]),
                                  ratio=abs(s["y_s"]) / today["Y"])
        engages = any(v["margin"] <= 0.0 for v in locations.values())
        a_label = "the authors' switch engages" if engages else "the authors' switch does not engage"

        # B and B'
        moon = locations["moon_orbit"]
        b_un = solar(bg, moon["psi"], moon["Y_s_x_equals_2psi"], forced=False)
        b_fo = solar(bg, moon["psi"], moon["Y_s_x_equals_2psi"], forced=True)
        b_label = "excluded by solar-system tests" if b_un["smallest_n"] >= N_EXCLUDE else "not excluded by solar-system tests"
        bf_label = "the switch alone would not screen" if b_fo["smallest_n"] >= N_EXCLUDE else "the switch alone would screen"

        # C. Feedback bound
        fld = Field(cos, bg)
        eta0 = fld.xi_conf(bg.n_on)
        ode_now, ode_rate = ode_values(bg, 0.0)
        green_now, _, _ = fld.integrals(0.0, None)
        green_rate = fld.first_integral(0.0)
        recon = {k: dict(ode=ode_now[k], green=green_now[k], rel=abs(green_now[k] / ode_now[k] - 1.0),
                         ode_rate=ode_rate[k], green_rate=green_rate[k], rel_rate=abs(green_rate[k] / ode_rate[k] - 1.0)) for k in FIELDS}
        recon_ok = all(v["rel"] <= RECONSTRUCTION_TOL and v["rel_rate"] <= RECONSTRUCTION_TOL for v in recon.values())
        eps = {}
        for r_mpc in R_LIST_MPC:
            r_c = r_mpc / (ng.C_KMS / ng.PLANCK["h0"])
            parts = []
            for i in range(5):
                n_obs = -i * FD_STEP
                _, part, n_r = fld.integrals(n_obs, r_c)
                parts.append(part)
                if i == 0:
                    part0, n_r0 = part, n_r
            entry = {}
            for k in FIELDS:
                rate = stencil([p[k] for p in parts], FD_STEP)
                entry[k] = dict(value=abs(part0[k] / ode_now[k]), rate=abs(rate / ode_rate[k]), part=part0[k], part_rate=rate)
            eps["%g Mpc" % r_mpc] = dict(r_c_over_eta0=r_c / eta0, n_r=n_r0, fields=entry)
        at_label = eps["%g Mpc" % LABEL_R_MPC]["fields"]
        worst = max(max(v["value"], v["rate"]) for v in at_label.values())
        c_label = None
        if recon_ok:
            c_label = ("local feedback cannot remove the cosmological values" if 1.0 / worst >= INVERSE_EPS
                       else "feedback not excluded by this bound")
        warn_log = [str(w.message) for w in caught]

    verdict = None
    if recon_ok:
        if not engages and b_label.startswith("excluded") and c_label.startswith("local feedback cannot"):
            verdict = "the authors' screening does not engage in the solar system; excluded by Cassini and lunar laser ranging"
            if bf_label == "the switch alone would not screen":
                verdict += "; the switch alone would not screen U and V"
        else:
            verdict = "; ".join([a_label, b_label, bf_label, c_label])
    out = dict(unit=UNIT,
               versions=dict(python=sys.version.split()[0], numpy=numpy.__version__, scipy=scipy.__version__),
               inputs=dict(planck=ng.PLANCK, branch="A", bodies=BODIES, milky_way=MILKY_WAY, distant=DISTANT, cassini=CASSINI,
                           llr=LLR, r_list_mpc=R_LIST_MPC, label_r_mpc=LABEL_R_MPC, margin=MARGIN, n_exclude=N_EXCLUDE,
                           inverse_eps=INVERSE_EPS, fd_step=FD_STEP, reconstruction_tol=RECONSTRUCTION_TOL),
               today=today,
               a_sign=dict(locations=locations, label=a_label),
               b_unscreened=dict(b_un, label=b_label),
               b_forced=dict(b_fo, label=bf_label),
               c_feedback=dict(eta0=eta0, eta0_mpc=eta0 * ng.C_KMS / ng.PLANCK["h0"], reconstruction=recon, reconstruction_ok=recon_ok,
                               eps=eps, worst_at_label=worst, inverse_worst_at_label=1.0 / worst, label=c_label),
               verdict=verdict,
               numerics=dict(warnings=warn_log, gl_nodes=len(GL_X), segment=SEGMENT, table_step=TABLE_STEP, table_nodes=len(GL16_X)))
    json.dump(out, open(out_path, "w"), indent=1)
    print("verdict:", verdict)
    print("Y today %.4f | Y_s moon %.3e | gamma %.5f n %.0f | Gdot_psi %.4f H0 | Gdot_F %.4f H0 | forced gamma %.5f | worst eps %.2e"
          % (today["Y"], moon["Y_s_x_equals_2psi"], b_un["gamma"], b_un["n"]["cassini"], b_un["gdot_psi_in_h0"], b_un["gdot_f_in_h0"],
             b_fo["gamma"], worst))


if __name__ == "__main__":
    main(*sys.argv[1:4])
