#!/usr/bin/env python3
"""Second implementation, replayed on the RAW published inputs (needs numpy, scipy, camb, mpmath from the locked environment).

It shares no code with `src/lib/physics/*.ts` or `scripts/exact_rvm_reference.py`:
  * the background is CAMB 2.0.5 (comoving distance, H(z), r_drag), an established Boltzmann code;
  * the likelihoods are written here from the published files: DESI DR2 BAO (13 numbers + covariance, the files DESI's own
    Cobaya likelihood reads) and the supernova samples (Pantheon+, Union3, DES-SN5YR) with the absolute-magnitude offset
    marginalised analytically, chi2 = d^T C^-1 d - (1^T C^-1 d)^2 / (1^T C^-1 1);
  * the model parameters are DESI's own published LambdaCDM best fits (Zenodo 16644577, recorded in data/dr2-exact/desi-bestfits.json).
Claim: chi2_BAO and chi2_SN at those points equal DESI's recorded values to the pinned tolerances (tolerances.json second_impl),
and r_drag equals DESI's to 20 ppm.

mode theorem_link: the first checked theorem, E^2(z; nu, Om) = E^2(z; 0, Om/(1-nu)), and its all-species form, evaluated at DESI's
real best-fit parameters in mpmath at 50 digits.
"""
from __future__ import annotations

import json
import os
import sys

from _common import guarded, sha256_file

C_KMS = 299792.458


def load_raw(ctx, rel: str) -> str:
    root = ctx.data_root
    for base in (os.path.join(root or "", "desi-dr2-raw"), root or ""):
        p = os.path.join(base, rel)
        if os.path.isfile(p):
            return p
    raise FileNotFoundError(f"raw input {rel} not found under {root}")


def camb_background(h, ombh2, omch2, zs):
    import camb
    import numpy as np

    pars = camb.set_params(H0=100 * h, ombh2=ombh2, omch2=omch2, mnu=0.06, nnu=3.044, num_massive_neutrinos=1, YHe=0.24541, tau=0.054, As=2.1e-9, ns=0.965)
    res = camb.get_background(pars)
    zs = np.asarray(zs, dtype=float)
    dm = res.comoving_radial_distance(zs)
    hz = res.hubble_parameter(zs)
    return res, dm, C_KMS / hz, res.get_derived_params()["rdrag"]


def bao_chi2(ctx, h, ob, oc):
    import numpy as np

    rows = [l.split() for l in open(load_raw(ctx, "bao/mean")) if l.strip() and not l.startswith("#")]
    z = np.array([float(r[0]) for r in rows])
    obs = np.array([float(r[1]) for r in rows])
    kind = [r[2] for r in rows]
    cov = np.loadtxt(load_raw(ctx, "bao/cov"))
    res, dm, dh, rd = camb_background(h, ob, oc, z)
    th = np.empty_like(obs)
    for i, k in enumerate(kind):
        if k == "DM_over_rs":
            th[i] = dm[i] / rd
        elif k == "DH_over_rs":
            th[i] = dh[i] / rd
        elif k == "DV_over_rs":
            th[i] = (z[i] * dm[i] ** 2 * dh[i]) ** (1 / 3) / rd
        else:
            raise ValueError(f"unknown BAO quantity {k}")
    d = obs - th
    return float(d @ np.linalg.solve(cov, d)), rd, len(rows)


def marginal_chi2(delta, cov):
    import numpy as np
    from scipy.linalg import cho_factor, cho_solve

    cf = cho_factor(cov, lower=True, check_finite=False)
    one = np.ones_like(delta)
    ci_d = cho_solve(cf, delta, check_finite=False)
    ci_1 = cho_solve(cf, one, check_finite=False)
    s_d, s_1 = one @ ci_d, one @ ci_1  # 1^T C^-1 d and 1^T C^-1 1
    return float(delta @ ci_d - s_d ** 2 / s_1)


def read_cov(path):
    import numpy as np

    vals = np.loadtxt(path)
    n = int(vals[0])
    return vals[1:].reshape(n, n)


def sn_chi2(ctx, sample, h, ob, oc):
    import numpy as np

    if sample == "pantheonplus":
        rows = [l.split() for l in open(load_raw(ctx, "PantheonPlus/Pantheon+SH0ES.dat")) if l.strip()]
        head, body = rows[0], rows[1:]
        col = {c: i for i, c in enumerate(head)}
        zhd = np.array([float(r[col["zHD"]]) for r in body])
        zhel = np.array([float(r[col["zHEL"]]) for r in body])
        m = np.array([float(r[col["m_b_corr"]]) for r in body])
        cov = read_cov(load_raw(ctx, "PantheonPlus/Pantheon+SH0ES_STAT+SYS.cov"))
        # DESI's published likelihood (Cobaya sn.pantheonplus, PantheonPlus._apply_mask / configure): keep zHD > 0.01 and the matching covariance block
        keep = zhd > 0.01
        zhd, zhel, m, cov = zhd[keep], zhel[keep], m[keep], cov[np.ix_(keep, keep)]
    elif sample == "union3":
        rows = [l.split() for l in open(load_raw(ctx, "Union3/lcparam_full.txt")) if l.strip() and not l.startswith("#")]
        zhd = np.array([float(r[1]) for r in rows])
        zhel = np.array([float(r[2]) for r in rows])
        m = np.array([float(r[4]) for r in rows])
        cov = read_cov(load_raw(ctx, "Union3/mag_covmat.txt"))
    elif sample == "desy5":
        import csv

        with open(load_raw(ctx, "DESY5/DES-SN5YR_HD.csv")) as f:
            rd = list(csv.DictReader(f))
        zhd = np.array([float(r["zHD"]) for r in rd])
        zhel = np.array([float(r["zHEL"]) for r in rd])
        m = np.array([float(r["MU"]) for r in rd])
        err = np.array([float(r["MUERR_FINAL"]) for r in rd])
        cov = read_cov(load_raw(ctx, "DESY5/covsys_000.txt")) + np.diag(err ** 2)
    else:
        raise ValueError(sample)
    res, dm, _dh, _rd = camb_background(h, ob, oc, zhd)
    mu = 5 * np.log10((1 + zhel) * dm) + 25  # D_M in Mpc -> D_L in Mpc -> distance modulus
    delta = m - mu
    return marginal_chi2(delta, cov), len(m)


def second_impl(ctx) -> None:
    fits = json.load(open(os.path.join(ctx.repo, "data", "dr2-exact", "desi-bestfits.json")))["best_fits"]
    tol = ctx.tol["second_impl"]
    rows, bad = [], []
    inputs = {}
    for key, sample in (("lcdm:desi_cmb", None), ("lcdm:desi_cmb_pantheonplus", "pantheonplus"), ("lcdm:desi_cmb_union3", "union3"), ("lcdm:desi_cmb_desy5", "desy5")):
        f = fits[key]
        c_bao, rd, nbao = bao_chi2(ctx, f["h"], f["omega_b"], f["omega_c"])
        row = {"combo": key, "bao_chi2": round(c_bao, 4), "desi_bao_chi2": f["chi2_bao"], "d_bao": round(c_bao - f["chi2_bao"], 4), "r_drag": round(rd, 5), "desi_rdrag": f["rdrag"], "rel_rdrag": float(f"{abs(rd / f['rdrag'] - 1):.2e}")}
        if abs(row["d_bao"]) >= tol["bao_chi2_vs_desi_bestfit_abs"]["value"]:
            bad.append(f"{key}: BAO chi2 differs from DESI's by {row['d_bao']}")
        if row["rel_rdrag"] >= tol["r_drag_rel_vs_camb"]["value"]:
            bad.append(f"{key}: r_drag differs from DESI's by {row['rel_rdrag']}")
        if sample:
            c_sn, n = sn_chi2(ctx, sample, f["h"], f["omega_b"], f["omega_c"])
            row.update({"sn_chi2": round(c_sn, 4), "desi_sn_chi2": f["chi2_sn"], "d_sn": round(c_sn - f["chi2_sn"], 4), "n_sn": n})
            if abs(row["d_sn"]) >= tol["sn_chi2_vs_desi_bestfit_abs"]["value"]:
                bad.append(f"{key}: SN chi2 differs from DESI's by {row['d_sn']}")
        rows.append(row)
    for rel in ("bao/mean", "bao/cov", "PantheonPlus/Pantheon+SH0ES.dat", "PantheonPlus/Pantheon+SH0ES_STAT+SYS.cov", "Union3/lcparam_full.txt", "Union3/mag_covmat.txt", "DESY5/DES-SN5YR_HD.csv", "DESY5/covsys_000.txt"):
        inputs[rel] = sha256_file(load_raw(ctx, rel))
    import camb
    import numpy
    import scipy

    worst_bao = max(abs(r["d_bao"]) for r in rows)
    worst_sn = max([abs(r["d_sn"]) for r in rows if "d_sn" in r] or [0])
    ev = {"rows": rows, "problems": bad, "summary": f"CAMB {camb.__version__} + own likelihoods on raw files: worst |BAO chi2 - DESI| {worst_bao:.3f} (tol {tol['bao_chi2_vs_desi_bestfit_abs']['value']}), worst |SN chi2 - DESI| {worst_sn:.4f} (tol {tol['sn_chi2_vs_desi_bestfit_abs']['value']})"}
    ctx.finish({"data": "reproduced" if not bad else "unreproduced", "evidence": ev, "inputs": inputs, "versions": {"camb": camb.__version__, "numpy": numpy.__version__, "scipy": scipy.__version__, "python": sys.version.split()[0]}})


def theorem_link(ctx) -> None:
    import mpmath as mp

    mp.mp.dps = 50
    fits = json.load(open(os.path.join(ctx.repo, "data", "dr2-exact", "desi-bestfits.json")))["best_fits"]
    tl = ctx.tol["theorem_link"]
    worst = mp.mpf(0)
    n = 0
    for key, f in fits.items():
        om = mp.mpf(str(f["omega_m"]))
        h2 = mp.mpf(str(f["h"])) ** 2
        for nu in tl["nu_grid"]:
            nu = mp.mpf(str(nu))
            if nu == 1:
                continue
            for z in tl["z_grid"]:
                z = mp.mpf(str(z))
                s = (1 + z) ** 3
                rvm = (om * s + (1 - om) - nu) / (1 - nu)
                lcdm = (om / (1 - nu)) * s + (1 - om / (1 - nu))
                # all-species form: S(z) = matter + radiation (1+z)^4 at DESI's physical densities
                S = lambda x: (om * h2) * (1 + x) ** 3 + mp.mpf("4.18e-5") * (1 + x) ** 4  # noqa: E731
                rvmH = (S(z) + (h2 * (1 - nu) - S(0))) / (1 - nu)
                lcdmH = S(z) / (1 - nu) + (h2 - S(0) / (1 - nu))
                for a, b in ((rvm, lcdm), (rvmH, lcdmH)):
                    worst = max(worst, abs(a - b) / abs(a))
                n += 1
    ok = worst < mp.mpf(str(tl["max_rel_err"]["value"]))
    ctx.finish({"data": "reproduced" if ok else "unreproduced", "evidence": {"points": n, "max_rel_err": mp.nstr(worst, 5), "tolerance": tl["max_rel_err"]["value"], "summary": f"{n} (best-fit, nu, z) points at 50 digits: max relative difference {mp.nstr(worst, 3)} (matter-only and all-species forms)"}, "versions": {"mpmath": mp.__version__}})


def main(ctx) -> None:
    (theorem_link if ctx.spec.get("mode") == "theorem_link" else second_impl)(ctx)


if __name__ == "__main__":
    guarded(main)
