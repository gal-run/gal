#!/usr/bin/env python3
"""Calibrate the early sector against CAMB through DESI's own public files, and write data/dr2-exact/desi-bestfits.json.

Inputs (from fetch-dr2-bestfits.py, Zenodo 16644577):
  * DESI's eight CAMB-based best fits with the compressed CMB prior (LambdaCDM and w0waCDM, without and with
    Pantheon+, Union3, DES-SN5YR): parameters, chi2 per likelihood, r_drag, z_drag.
  * DESI's LambdaCDM chain with that prior: CAMB's zdrag and rdrag at 11,535 points.

What this establishes (every number is printed and written to the JSON):
  1. ln z_drag is linear in ln omega_b and ln omega_c near the posterior (rms 0.7 ppm), with tiny exponents
     (0.049, 0.008): the drag epoch hardly responds to the expansion rate. This is the z_drag used in
     src/lib/physics/exact-background.ts.
  2. With CAMB's own z_drag, this code's exact sound-horizon integral reproduces CAMB's rdrag to 1 ppm
     (std 0.3 ppb) over the chain, i.e. the radiation, neutrino and integration physics are right.
  3. DESI's chi2_CMB_compressed at each best fit fixes theta_* (two roots, 2e-5 apart), hence the z_* CAMB used;
     the Hu & Sugiyama fit is 0.17 % high, a constant factor KAPPA_Z_STAR = 0.9983 to within 0.01 %.

Usage: calibrate-early-sector.py --files DIR --raw RAWDIR --out data/dr2-exact   (needs numpy, scipy)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import brentq, minimize_scalar

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exact_rvm_reference as R  # noqa: E402

CMB_FOLDER = "CMB-compressed-theta-ombh2-ombch2"
COMBOS = {"desi_cmb": "", "desi_cmb_pantheonplus": "pantheonplus_", "desi_cmb_union3": "union3_", "desi_cmb_desy5": "desy5sn_"}


def load_table(path: str) -> dict:
    lines = [l for l in open(path) if l.strip()]
    hdr = lines[0].lstrip("#").split()
    rows = np.array([[float(x) for x in l.split()] for l in lines[1:]])
    return {h: rows[:, i] for i, h in enumerate(hdr)}


def theta_star_roots(p: R.Params, target_chi2: float):
    ci = np.linalg.inv(R.CMB_COV)

    def theta(zs):
        return R.sound_horizon(zs, p) / R.comoving_distance(np.array([zs]), p)[0]

    def chi(zs):
        r = np.array([theta(zs), p.omega_b, p.omega_b + p.omega_c]) - R.CMB_MEAN
        return float(r @ ci @ r)

    zmin = minimize_scalar(chi, bounds=(1085, 1095), method="bounded", options={"xatol": 1e-9}).x
    if chi(zmin) >= target_chi2:
        return None
    lo = brentq(lambda z: chi(z) - target_chi2, zmin - 1.0, zmin)
    hi = brentq(lambda z: chi(z) - target_chi2, zmin, zmin + 1.0)
    return float(lo), float(hi)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--files", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out: dict = {
        "source": "DESI Collaboration, DESI DR2 Results II: Supplementary data, Zenodo doi:10.5281/zenodo.16644577 (CC BY 4.0), cosmology_chains/{iminuit,cobaya}/...",
        "best_fits": {},
    }

    # (1) z_drag regression and (2) r_d check on DESI's LambdaCDM chain
    chain = load_table(os.path.join(args.files, "cobaya/base", f"desi-bao-all_{CMB_FOLDER}", "chain.1.txt"))
    w, wb, wc = chain["weight"], np.log(chain["ombh2"]), np.log(chain["omch2"])
    x = np.column_stack([np.ones_like(wb), wb - wb.mean(), wc - wc.mean()])
    sw = np.sqrt(w)[:, None]
    beta, *_ = np.linalg.lstsq(x * sw, np.log(chain["zdrag"]) * sw[:, 0], rcond=None)
    rms = math.sqrt(np.average((np.log(chain["zdrag"]) - x @ beta) ** 2, weights=w))
    reg = {"z": math.exp(beta[0]), "omega_b": math.exp(wb.mean()), "omega_c": math.exp(wc.mean()), "a_b": float(beta[1]), "a_c": float(beta[2]), "rms_ppm": 1e6 * rms, "rows": int(len(w))}
    print("z_drag regression:", reg)
    idx = np.random.default_rng(1).choice(len(w), 300, replace=False)
    ratios = np.array([R.sound_horizon(chain["zdrag"][i], R.Params(omega_b=chain["ombh2"][i], omega_c=chain["omch2"][i], h=chain["H0"][i] / 100)) / chain["rdrag"][i] for i in idx])
    rd = {"mean": float(ratios.mean()), "std": float(ratios.std()), "n": 300}
    print("r_d(this code, CAMB z_drag) / CAMB rdrag:", rd)
    out["z_drag_regression"] = reg
    out["r_drag_check_at_camb_zdrag"] = rd

    # (3) z_* from DESI's best-fit chi2_CMB
    kappas = []
    for model, sub in (("lcdm", "base"), ("cpl", "base_w_wa")):
        for combo, tag in COMBOS.items():
            path = os.path.join(args.files, "iminuit", sub, f"desi-bao-all_{tag}{CMB_FOLDER}", "bestfit.minimum.txt")
            t = {k: float(v[0]) for k, v in load_table(path).items()}
            sn_key = next((k for k in t if k.startswith("chi2__") and k.split("__")[1] in ("SN",)), None)
            entry = {
                "file": os.path.relpath(path, args.files),
                "chi2": t["chi2"], "chi2_bao": t["chi2__BAO"], "chi2_cmb": t["chi2__CMB_compressed"], "chi2_sn": t.get(sn_key) if sn_key else None,
                "h": t["H0"] / 100, "omega_b": t["ombh2"], "omega_c": t["omch2"], "omega_m": t["omegam"], "rdrag": t["rdrag"], "zdrag": t["zdrag"],
            }
            if model == "cpl":
                entry["w0"], entry["wa"] = t["w"], t["wa"]
            p = R.Params(omega_b=t["ombh2"], omega_c=t["omch2"], h=t["H0"] / 100, w0=t.get("w", -1.0), wa=t.get("wa", 0.0), model="cpl" if model == "cpl" else "rvm")
            roots = theta_star_roots(p, t["chi2__CMB_compressed"])
            if roots:
                zhs = R.z_star_fit(p.omega_b, p.omega_b + p.omega_c) / R.KAPPA_Z_STAR
                entry["z_star_roots"] = list(roots)
                entry["kappa_z_star"] = [r / zhs for r in roots]
                kappas.append(0.5 * (roots[0] + roots[1]) / zhs)
            out["best_fits"][f"{model}:{combo}"] = entry
            print(model, combo, "chi2", t["chi2"], "z* roots", roots)
    out["kappa_z_star"] = {"mean": float(np.mean(kappas)), "min": float(min(kappas)), "max": float(max(kappas)), "adopted": R.KAPPA_Z_STAR, "n": len(kappas)}
    print("kappa_z*:", out["kappa_z_star"])
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "desi-bestfits.json"), "w") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
