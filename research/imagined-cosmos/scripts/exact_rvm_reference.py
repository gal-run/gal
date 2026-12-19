#!/usr/bin/env python3
"""Independent Python (numpy/scipy) reference for the exact running-vacuum background fit.

This is the cross-check for `src/lib/physics/exact-fit.ts`. It is written from the physics, not from
the TypeScript, and it reads the FULL supernova samples (1701 / 1829 supernovae with their full
covariance), where the TypeScript engine reads a compressed, sufficient-statistic form. Agreement of the
two is an eval check (`eval/eval.mjs` check 7); the Python numbers are pinned in
`data/dr2-exact/python-reference.json`.

Model (the one in `src/lib/physics/theory.ts`, extended with radiation and neutrinos):

    E^2(z) = [ sum_i Om_i f_i(z) + OL0 - nu ] / (1 - nu),      OL0 = 1 - sum_i Om_i

i.e. rho_Lambda(H) = rho_Lambda0 + 3 nu (H^2 - H0^2) / 8 pi G with every conserved species gravitating
as in the Friedmann line. nu = 0 is flat LambdaCDM. The map (nu, Om) -> (0, Om/(1-nu)) shows E(z) of the
late universe is exactly LambdaCDM's: nu is visible only through the early universe (sound horizons).

Needs numpy and scipy (data preparation and cross-checking only; the TypeScript engine has no dependency).
"""
from __future__ import annotations

import json
import math
import os
import sys
from dataclasses import dataclass

import numpy as np
from scipy.optimize import least_squares

C_KMS = 299792.458
T_CMB = 2.7255
K_B_EV = 8.617333262e-5  # eV / K
A_RAD = 7.565733e-16  # J m^-3 K^-4
C_SI = 299792458.0
MPC_M = 3.0856775814913673e22
G_SI = 6.6743e-11
RHO_CRIT_H2 = 3 * (1e5 / MPC_M) ** 2 / (8 * math.pi * G_SI)  # kg m^-3 for h = 1
OMEGA_GAMMA_H2 = A_RAD * T_CMB**4 / C_SI**2 / RHO_CRIT_H2
NEFF = 3.044
M_NU_EV = 0.06  # one massive species, as in the DESI base model
NU_REL = 7.0 / 8.0 * (4.0 / 11.0) ** (4.0 / 3.0)  # per unit N_eff, relative to photons
T_NU0_EV = (4.0 / 11.0) ** (1.0 / 3.0) * T_CMB * K_B_EV
G_PER_SPECIES = NEFF / 3.0
OMEGA_NU_REL_ML_H2 = 2.0 * G_PER_SPECIES * NU_REL * OMEGA_GAMMA_H2  # two massless species
OMEGA_NU_REL_MASSIVE_H2 = G_PER_SPECIES * NU_REL * OMEGA_GAMMA_H2  # massive species if it were massless

# --- massive neutrino density table: rho(a)/rho_massless(a) = I(mu)/I(0), mu = m a / (k T_nu0) ---------
_LN_MU0, _LN_MU1, _D_LN_MU = math.log(1e-3), math.log(400.0), 0.05


def _fd_integral(mu: float, n: int = 6000, xmax: float = 60.0) -> float:
    x = np.linspace(0.0, xmax, n + 1)
    f = x**2 * np.sqrt(x**2 + mu**2) / (np.exp(x) + 1.0)
    h = xmax / n
    return float(h / 3.0 * (f[0] + f[-1] + 4 * f[1:-1:2].sum() + 2 * f[2:-1:2].sum()))


_I0 = 7.0 * math.pi**4 / 120.0
_N_TAB = int(round((_LN_MU1 - _LN_MU0) / _D_LN_MU)) + 1
_TAB = np.array([_fd_integral(math.exp(_LN_MU0 + i * _D_LN_MU)) / _I0 for i in range(_N_TAB)])


def nu_ratio(a: np.ndarray) -> np.ndarray:
    """rho_nu_massive(a) / rho_nu_massless(a) for the table above (4-point Lagrange in ln mu)."""
    a = np.asarray(a, dtype=float)
    mu = M_NU_EV / T_NU0_EV * a
    out = 1.0 + 5.0 / (7.0 * math.pi**2) * mu**2  # series below the table
    lm = np.log(np.maximum(mu, 1e-300))
    inside = (lm >= _LN_MU0) & (lm <= _LN_MU1)
    t = (lm - _LN_MU0) / _D_LN_MU
    i0 = np.clip(np.floor(t).astype(int) - 1, 0, _N_TAB - 4)
    s = t - i0  # in [1, 2] for interior points
    w = [-(s - 1) * (s - 2) * (s - 3) / 6, s * (s - 2) * (s - 3) / 2, -s * (s - 1) * (s - 3) / 2, s * (s - 1) * (s - 2) / 6]
    val = sum(w[k] * _TAB[np.clip(i0 + k, 0, _N_TAB - 1)] for k in range(4))
    out = np.where(inside, val, out)
    return out


@dataclass(frozen=True)
class Params:
    nu: float = 0.0
    omega_b: float = 0.02237
    omega_c: float = 0.1200
    h: float = 0.6736
    w0: float = -1.0  # only used when model == "cpl"
    wa: float = 0.0
    model: str = "rvm"  # "rvm" (nu), "cpl" (w0wa)


def _omega_nu_massive_today_h2() -> float:
    return float(G_PER_SPECIES * NU_REL * OMEGA_GAMMA_H2 * nu_ratio(np.array([1.0]))[0])


def omega_sum_today(p: Params) -> float:
    return p.omega_b + p.omega_c + OMEGA_GAMMA_H2 + OMEGA_NU_REL_ML_H2 + _omega_nu_massive_today_h2()


def s_of_a(a: np.ndarray, p: Params) -> np.ndarray:
    """H^2 / (100 km/s/Mpc)^2 for the model at scale factor a (RVM: includes the 1/(1-nu))."""
    a = np.asarray(a, dtype=float)
    matter = (p.omega_b + p.omega_c) / a**3
    rad = (OMEGA_GAMMA_H2 + OMEGA_NU_REL_ML_H2) / a**4
    nu_m = OMEGA_NU_REL_MASSIVE_H2 * nu_ratio(a) / a**4
    if p.model == "cpl":
        ode_today = p.h**2 - omega_sum_today(p)
        de = ode_today * a ** (-3 * (1 + p.w0 + p.wa)) * np.exp(-3 * p.wa * (1 - a))
        return matter + rad + nu_m + de
    vac = p.h**2 * (1 - p.nu) - omega_sum_today(p)  # = h^2 OL0 - nu h^2
    return (matter + rad + nu_m + vac) / (1 - p.nu)


def e_of_z(z: np.ndarray, p: Params) -> np.ndarray:
    return np.sqrt(s_of_a(1.0 / (1.0 + np.asarray(z, dtype=float)), p)) / p.h


# Gauss-Legendre nodes
_GL32 = np.polynomial.legendre.leggauss(32)
_GL64 = np.polynomial.legendre.leggauss(64)
_GL48 = np.polynomial.legendre.leggauss(48)


def comoving_distance(z: np.ndarray, p: Params) -> np.ndarray:
    """D_M(z) in Mpc (flat), by Gauss-Legendre: [0, min(z, 2.5)] in z (32 nodes), beyond that in ln(1+z) (64 nodes)."""
    z = np.atleast_1d(np.asarray(z, dtype=float))
    nodes, wts = _GL32
    z1 = np.minimum(z, 2.5)
    zz = 0.5 * z1[:, None] * (nodes[None, :] + 1)
    tot = 0.5 * z1 * np.sum(wts[None, :] / np.sqrt(s_of_a(1 / (1 + zz), p)), axis=1)
    far = z > 2.5
    if np.any(far):
        xa, xb = math.log1p(2.5), np.log1p(z[far])
        n2, w2 = _GL64
        xx = 0.5 * (xb - xa)[:, None] * (n2[None, :] + 1) + xa
        z2 = np.expm1(xx)
        tot[far] += 0.5 * (xb - xa) * np.sum(w2[None, :] * (1 + z2) / np.sqrt(s_of_a(1 / (1 + z2), p)), axis=1)
    return C_KMS / 100.0 * tot


def sound_horizon(z_x: float, p: Params) -> float:
    """r_s(z_x) in Mpc: integral of c_s / H from z_x to infinity, in the model's own H(z)."""
    a_x = 1.0 / (1.0 + z_x)
    nodes, wts = _GL48
    a = 0.5 * a_x * (nodes + 1)
    r_b = 0.75 * p.omega_b / OMEGA_GAMMA_H2 * a
    cs = C_KMS / np.sqrt(3.0 * (1.0 + r_b))
    # c_s / (a^2 H) da with a^2 H = 100 sqrt(a^4 S): finite and smooth at a = 0
    integrand = cs / (100.0 * np.sqrt(a**4 * s_of_a(a, p)))
    return 0.5 * a_x * float(np.sum(wts * integrand))


def z_star_fit(omega_b: float, omega_m: float) -> float:
    """Hu & Sugiyama (1996) fit, times KAPPA_Z_STAR, which calibrates it to CAMB's tau = 1 redshift.

    KAPPA_Z_STAR was inferred from DESI's own best-fit files (`iminuit/base/*CMB-compressed*`): the
    chi2_CMB_compressed value of each fit fixes theta_*, and with it the z_* that CAMB used, to within
    about 0.1 in z (see scripts/calibrate-early-sector.py). The fit formula is 0.17 % high.
    """
    g1 = 0.0783 * omega_b**-0.238 / (1 + 39.5 * omega_b**0.763)
    g2 = 0.560 / (1 + 21.1 * omega_b**1.81)
    return KAPPA_Z_STAR * 1048.0 * (1 + 0.00124 * omega_b**-0.738) * (1 + g1 * omega_m**g2)


KAPPA_Z_STAR = 0.99830

# CAMB's drag redshift is a very weak function of the densities. Regression of ln(zdrag) on ln(ombh2) and
# ln(omch2) over the 11,534 rows of DESI's own LCDM chain (DESI DR2 BAO + compressed CMB,
# cobaya/base/desi-bao-all_CMB-compressed-theta-ombh2-ombch2/chain.1.txt, Zenodo 16644577): rms residual 0.7 ppm.
Z_DRAG_REF = {"z": 1059.8371323, "omega_b": 0.0224092044, "omega_c": 0.1174093867, "a_b": 0.0489492426, "a_c": 0.0080356707}


def z_drag_fit(omega_b: float, omega_c_grav: float) -> float:
    """z_drag as CAMB gives it near the DESI posterior; omega_c_grav is the gravitating CDM density."""
    r = Z_DRAG_REF
    return r["z"] * (omega_b / r["omega_b"]) ** r["a_b"] * (omega_c_grav / r["omega_c"]) ** r["a_c"]


def early_sector(p: Params, match_h: bool = True) -> dict:
    """z_*, z_d, r_*, r_d, D_M(z_*) and theta_* of the model, in the model's own H(z) (exact integrals)."""
    om = p.omega_b + p.omega_c
    # An RVM universe expands 1/sqrt(1-nu) faster at fixed densities; to the (CAMB-calibrated) LCDM
    # fit formulas that looks like gravitating density om/(1-nu) with the thermodynamic omega_b unchanged.
    om_grav = om / (1 - p.nu) if (match_h and p.model == "rvm") else om
    zs = z_star_fit(p.omega_b, om_grav)
    zd = z_drag_fit(p.omega_b, om_grav - p.omega_b)
    rs = sound_horizon(zs, p)
    rd = sound_horizon(zd, p)
    dm_star = float(comoving_distance(np.array([zs]), p)[0])
    return {"z_star": zs, "z_drag": zd, "r_star": rs, "r_drag": rd, "dm_star": dm_star, "theta_star": rs / dm_star}


# --- data --------------------------------------------------------------------------------------------
# DESI DR2's compressed early-universe prior on (theta_*, omega_b, omega_bc): the unrounded means and
# covariance from the `likelihood: ...CMB_standard_compression_PR4` block of
# `bestfit.minimize.updated.yaml` in the Zenodo record 16644577 (CamSpec PR4). The paper prints the same
# prior rounded in Eqs. 35-36 (theta_* mean 0.01041, i.e. 2 sigma of rounding in theta_*).
CMB_MEAN = np.array([0.01041027, 0.02223208, 0.14207901])
CMB_COV = np.array(
    [
        [6.6209942e-12, 1.24442058e-10, -1.19287532e-09],
        [1.24442058e-10, 2.13441666e-08, -9.40008323e-08],
        [-1.19287532e-09, -9.40008323e-08, 1.48841714e-06],
    ]
)


def load_bao(mean_path: str, cov_path: str):
    rows = [l.split() for l in open(mean_path) if l.strip() and not l.startswith("#")]
    z = np.array([float(r[0]) for r in rows])
    val = np.array([float(r[1]) for r in rows])
    kind = [r[2] for r in rows]
    cov = np.loadtxt(cov_path)
    return z, val, kind, cov


def bao_model(z, kind, p: Params, r_d: float):
    dm = comoving_distance(z, p)
    hz = 100.0 * np.sqrt(s_of_a(1.0 / (1.0 + z), p))
    dh = C_KMS / hz
    out = np.empty_like(z)
    for i, k in enumerate(kind):
        if k == "DV_over_rs":
            out[i] = (z[i] * dm[i] ** 2 * dh[i]) ** (1 / 3) / r_d
        elif k == "DM_over_rs":
            out[i] = dm[i] / r_d
        elif k == "DH_over_rs":
            out[i] = dh[i] / r_d
        else:
            raise ValueError(k)
    return out


def load_sn_full(name: str, root: str):
    """Return (z_hd, z_hel, mag, cov) for the full sample with the Cobaya/DESI cuts and covariance."""
    if name == "pantheonplus":
        rows = [l.split() for l in open(os.path.join(root, "PantheonPlus", "Pantheon+SH0ES.dat"))]
        hdr = rows[0]
        ix = {k: hdr.index(k) for k in ("zHD", "zHEL", "m_b_corr")}
        z_hd = np.array([float(r[ix["zHD"]]) for r in rows[1:]])
        z_hel = np.array([float(r[ix["zHEL"]]) for r in rows[1:]])
        mag = np.array([float(r[ix["m_b_corr"]]) for r in rows[1:]])
        raw = np.loadtxt(os.path.join(root, "PantheonPlus", "Pantheon+SH0ES_STAT+SYS.cov"))
        n = int(raw[0])
        cov = raw[1:].reshape(n, n)
        m = z_hd > 0.01
        return z_hd[m], z_hel[m], mag[m], cov[np.ix_(m, m)]
    if name == "desy5":
        import csv

        rd = list(csv.DictReader(open(os.path.join(root, "DESY5", "DES-SN5YR_HD.csv"))))
        z_hd = np.array([float(r["zHD"]) for r in rd])
        z_hel = np.array([float(r["zHEL"]) for r in rd])
        mag = np.array([float(r["MU"]) for r in rd])
        err = np.array([float(r["MUERR_FINAL"]) for r in rd])
        raw = np.loadtxt(os.path.join(root, "DESY5", "covsys_000.txt"))
        n = int(raw[0])
        cov = raw[1:].reshape(n, n) + np.diag(err**2)
        return z_hd, z_hel, mag, cov
    if name == "desdovekie":
        # DES-Dovekie (DES Collaboration 2025, arXiv:2511.07517): Cobaya ships the INVERSE of the total covariance
        # (upper triangle in an npz) and uses zHD for D_M and zHEL for (1 + z_HEL); no redshift cut.
        import csv

        rd = list(csv.DictReader(open(os.path.join(root, "DES-Dovekie", "DES-Dovekie_HD.csv"))))
        z_hd = np.array([float(r["zHD"]) for r in rd])
        z_hel = np.array([float(r["zHEL"]) for r in rd])
        mag = np.array([float(r["MU"]) for r in rd])
        d = np.load(os.path.join(root, "DES-Dovekie", "covtot_inv_000.npz"))
        n = int(d[d.files[0]][0])
        inv = np.zeros((n, n))
        inv[np.triu_indices(n)] = d[d.files[1]]
        lower = np.tril_indices(n, -1)
        inv[lower] = inv.T[lower]
        return z_hd, z_hel, mag, ("inverse", inv)
    if name == "union3":
        rows = [l.split() for l in open(os.path.join(root, "Union3", "lcparam_full.txt")) if not l.startswith("#")]
        z = np.array([float(r[1]) for r in rows])
        mag = np.array([float(r[4]) for r in rows])
        raw = np.loadtxt(os.path.join(root, "Union3", "mag_covmat.txt"))
        n = int(raw[0])
        return z, z.copy(), mag, raw[1:].reshape(n, n)
    raise ValueError(name)


class SnFull:
    """Full-covariance SN likelihood with the absolute offset marginalised (Cobaya's treatment)."""

    def __init__(self, z_hd, z_hel, mag, cov):
        self.z_hd = z_hd
        self.mag = mag - 5 * np.log10(1 + z_hel)  # D_L = (1 + z_hel) D_M(z_hd); (1+z_hel) is model independent
        inv = cov[1] if isinstance(cov, tuple) else np.linalg.inv(cov)
        ones = np.ones_like(mag)
        w = inv @ ones
        self.p_mat = inv - np.outer(w, w) / (ones @ w)
        self.n = len(mag)

    def chi2(self, p: Params) -> float:
        f = 5 * np.log10(comoving_distance(self.z_hd, p))
        d = self.mag - f
        return float(d @ self.p_mat @ d)


# --- fit ---------------------------------------------------------------------------------------------
PARAM_SCALE = {"nu": 0.01, "omega_b": 1e-4, "omega_c": 1e-3, "h": 3e-3, "w0": 0.1, "wa": 0.3}
START = {"nu": 0.0, "omega_b": 0.02235, "omega_c": 0.1180, "h": 0.68, "w0": -0.9, "wa": -0.3}


def whiten(cov: np.ndarray) -> np.ndarray:
    return np.linalg.inv(np.linalg.cholesky(cov))


class Fit:
    """chi2 = BAO (13, full covariance) + compressed CMB prior (3) + one SN sample (offset marginalised).

    cmb_variant "A": the prior's omega_bc is the model's conserved matter density today (the CMB fixes
    density-to-photon ratios, which a change of the expansion rate does not move).
    cmb_variant "B": the prior's omega_bc is the *gravitating* density omega_bc/(1-nu), i.e. the CMB is
    taken to see the Friedmann-line density (sensitivity check; makes the CMB prior constrain nu directly).
    """

    def __init__(self, bao, sn: SnFull | None, match_h=True, cmb_variant="A", use_cmb=True, cmb_mean=CMB_MEAN):
        self.z, self.val, self.kind, cov = bao
        self.wb, self.wc = whiten(cov), whiten(CMB_COV)
        self.sn, self.match_h, self.variant, self.use_cmb, self.cmb_mean = sn, match_h, cmb_variant, use_cmb, cmb_mean
        self._pw = None
        if sn is not None:
            ev, evec = np.linalg.eigh(sn.p_mat)
            keep = ev > 1e-12 * ev.max()
            self._pw = np.sqrt(ev[keep])[:, None] * evec[:, keep].T

    def _bao_cmb_resid(self, p: Params) -> tuple[np.ndarray, np.ndarray | None]:
        e = early_sector(p, self.match_h)
        bao = self.wb @ (bao_model(self.z, self.kind, p, e["r_drag"]) - self.val)
        if not self.use_cmb:
            return bao, None
        om = p.omega_b + p.omega_c
        om_cmb = om / (1 - p.nu) if (self.variant == "B" and p.model == "rvm") else om
        return bao, self.wc @ (np.array([e["theta_star"], p.omega_b, om_cmb]) - self.cmb_mean)

    def resid(self, p: Params) -> np.ndarray:
        bao, cmb = self._bao_cmb_resid(p)
        res = [bao] + ([cmb] if cmb is not None else [])
        if self.sn is not None:
            res.append(self._pw @ (self.sn.mag - 5 * np.log10(comoving_distance(self.sn.z_hd, p))))
        return np.concatenate(res)

    def parts(self, p: Params) -> dict:
        bao, cmb = self._bao_cmb_resid(p)
        out = {"bao": float(bao @ bao), "cmb": float(cmb @ cmb) if cmb is not None else 0.0, "sn": self.sn.chi2(p) if self.sn is not None else 0.0}
        out["total"] = out["bao"] + out["cmb"] + out["sn"]
        return out

    def minimise(self, model="rvm", fixed=None, start=None):
        fixed = dict(fixed or {})
        names = [n for n in x_names(model) if n not in fixed]
        x0 = {**START, **(start or {})}

        def f(x):
            d = {**fixed, **dict(zip(names, x))}
            return self.resid(Params(**d, model=model))

        sol = least_squares(f, [x0[n] for n in names], x_scale=[PARAM_SCALE[n] for n in names], xtol=1e-13, ftol=1e-13, gtol=1e-13)
        d = {**fixed, **{k: float(v) for k, v in zip(names, sol.x)}}
        return d, float(2 * sol.cost)

    def profile_nu(self, grid):
        out, start = [], {}
        for nu in grid:
            d, c = self.minimise("rvm", {"nu": float(nu)}, start)
            start = {k: d[k] for k in ("omega_b", "omega_c", "h")}
            out.append((float(nu), c, d))
        return out


def x_names(model):
    return ("nu", "omega_b", "omega_c", "h") if model == "rvm" else ("omega_b", "omega_c", "h", "w0", "wa")


# --- report ------------------------------------------------------------------------------------------
GRID = [-0.1, -0.05, -0.02, -0.01, 0.0, 0.01, 0.02, 0.05, 0.1]
DOMAIN = (-0.1, 0.1)  # the project's |nu| <= 0.1 guardrail (theory.ts LINEARIZED_NU_MAX_ABS)


def nu_report(fit: Fit, domain=DOMAIN) -> dict:
    """LambdaCDM, w0waCDM and the RVM (nu confined to `domain`, and unrestricted), fitted the same way."""
    from scipy.optimize import brentq, minimize_scalar

    dl, cl = fit.minimise("rvm", {"nu": 0.0})
    dw, cw = fit.minimise("cpl")
    prof = fit.profile_nu(GRID)
    cache = {}

    def at(nu):
        key = round(nu, 12)
        if key not in cache:
            cache[key] = fit.minimise("rvm", {"nu": nu}, {k: dl[k] for k in ("omega_b", "omega_c", "h")})
        return cache[key]

    res = minimize_scalar(lambda nu: at(nu)[1], bounds=domain, method="bounded", options={"xatol": 1e-9})
    nu_star = float(res.x)
    d_star, c_star = at(nu_star)
    edge = min(abs(nu_star - domain[0]), abs(nu_star - domain[1])) < 1e-6
    # compare with the boundary values (bounded search can stop short of an edge)
    for edge_nu in domain:
        d_e, c_e = at(edge_nu)
        if c_e < c_star:
            nu_star, d_star, c_star, edge = edge_nu, d_e, c_e, True
    target = c_star + 1.0

    def crossing(a, b):
        fa, fb = at(a)[1] - target, at(b)[1] - target
        if fa * fb > 0:
            return None
        return float(brentq(lambda x: at(x)[1] - target, a, b, xtol=1e-9))

    interval = {"lo": crossing(domain[0], nu_star) if nu_star > domain[0] else None, "hi": crossing(nu_star, domain[1]) if nu_star < domain[1] else None}
    dg, cg = fit.minimise("rvm", None, {"nu": 0.3, "h": 0.8})
    return {
        "lcdm": {"chi2": cl, "h": dl["h"], "omega_b": dl["omega_b"], "omega_c": dl["omega_c"], "parts": {k: v for k, v in fit.parts(Params(**dl)).items() if k != "early"}},
        "cpl": {"chi2": cw, "w0": dw["w0"], "wa": dw["wa"], "h": dw["h"], "delta_chi2_vs_lcdm": cl - cw},
        "rvm_domain": {"nu": nu_star, "chi2": c_star, "delta_chi2_vs_lcdm": cl - c_star, "at_boundary": bool(edge), "h": d_star["h"], "interval_dchi2_1": interval},
        "rvm_unrestricted": {"nu": dg["nu"], "chi2": cg, "delta_chi2_vs_lcdm": cl - cg, "h": dg["h"]},
        "profile": [{"nu": nu, "dchi2": c - cl} for nu, c, _ in prof],
    }


def main() -> int:
    import argparse

    ap = argparse.ArgumentParser(description="Python reference fits (full supernova samples) for exact-fit.ts")
    ap.add_argument("--raw", required=True, help="raw data directory written by scripts/prepare-dr2-exact-data.py --fetch")
    ap.add_argument("--out", required=True, help="output JSON")
    args = ap.parse_args()
    bao = load_bao(os.path.join(args.raw, "bao/mean"), os.path.join(args.raw, "bao/cov"))
    out = {"generated_by": "scripts/exact_rvm_reference.py (numpy/scipy, full supernova samples)", "domain": list(DOMAIN), "grid": GRID, "combinations": {}}
    for key, snn in (("desi_cmb", None), ("desi_cmb_pantheonplus", "pantheonplus"), ("desi_cmb_union3", "union3"), ("desi_cmb_desy5", "desy5"), ("desi_cmb_desdovekie", "desdovekie")):
        sn = SnFull(*load_sn_full(snn, args.raw)) if snn else None
        row = {}
        for variant, match in (("A", True), ("B", True), ("B_nomatch", False), ("A_nomatch", False)):
            v = variant[0]
            row[variant] = nu_report(Fit(bao, sn, match_h=match, cmb_variant=v))
            print(key, variant, "nu*=%.5f dchi2=%.4f" % (row[variant]["rvm_domain"]["nu"], row[variant]["rvm_domain"]["delta_chi2_vs_lcdm"]), flush=True)
        out["combinations"][key] = row
    with open(args.out, "w") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
