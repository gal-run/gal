#!/usr/bin/env python3
"""Test treatment B against the full Planck PR4 CamSpec likelihood: best-fit chi2 of the exact running-vacuum line.

The model. The conserved-matter H^2 running-vacuum line, E^2 = [Om(1+z)^3 + OL - nu]/(1-nu), is GR with
G_eff = G/(1-nu) and a cosmological constant. `class-g-scale.patch` adds a CLASS input parameter `G_scale` that
multiplies Newton's constant everywhere (Friedmann equation, photon and neutrino densities from T_cmb, baryon
number density in recombination, perturbation equations). With G_scale = 1/(1-nu) and the physical densities
omega_b, omega_c as the sampled parameters, CLASS is that model with its recombination and perturbations: the
input density fractions are G_scale * omega / h^2, H0 is the actual expansion rate, T_cmb the actual temperature.
BBN is not applied (YHe fixed at 0.2454 for every nu), neutrinos are DESI's base setting (N_eff = 3.044, one
0.06 eV species).

Likelihoods (Cobaya native, `planck_native_data` v1): planck_2018_lowl.TT (native low-l TT), planck_2018_lowl.EE_sroll2,
planck_NPIPE_highl_CamSpec.TTTEEE (Planck PR4 CamSpec, 9915 data points), planck_2018_lensing.native (Planck PR3
lensing, a stand-in for DESI's Planck PR4 + ACT DR6 lensing, which needs another package) and DESI DR2 BAO.
The best fit at each nu is a BOBYQA minimisation (no chain), warm-started from the nu = 0 best fit.

Usage:
  planck-geff-profile.py evaluate --packages DIR --nu 0 [--lensing]      chi2 per likelihood at DESI's best-fit point
  planck-geff-profile.py minimize --packages DIR --nu 0.02 --out DIR [--start JSON] [--lensing] [--no-bao]
Needs cobaya, classy (patched), pybobyqa.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

# DESI DR2 + CamSpec (no lensing) LambdaCDM best fit, CAMB: Zenodo 16644577,
# iminuit/base/desi-bao-all_planck2018-lowl-TT-clik_planck2018-lowl-EE-clik_planck-NPIPE-highl-CamSpec-TTTEEE/bestfit.minimum.txt
DESI_FULL_CMB_BESTFIT = {
    "params": {
        "ombh2": 0.022306758, "omch2": 0.11746603, "H0": 68.218599, "logA": 3.0370246, "ns": 0.96751742, "tau_reio": 0.054953596,
        "A_planck": 1.0005792, "amp_143": 18.463002, "amp_217": 12.305996, "amp_143x217": 9.2296523,
        "n_143": 1.0024345, "n_217": 1.4303433, "n_143x217": 1.5529014, "calTE": 0.99793566, "calEE": 0.99864779,
    },
    "chi2": {"bao": 11.970818, "lowl_TT_clik": 22.603413, "lowl_EE_clik": 396.04081, "camspec_TTTEEE": 10547.629, "total": 10978.244},
}
COSMO = ("ombh2", "omch2", "H0", "logA", "ns", "tau_reio")
PROPOSAL = {"ombh2": 1.0e-4, "omch2": 1.0e-3, "H0": 0.5, "logA": 0.01, "ns": 0.004, "tau_reio": 0.005}
# CamSpec NPIPE nuisance parameters: priors and proposal widths as in cobaya's params_*_CamSpec.yaml
_UNI = lambda lo, hi: {"dist": "uniform", "min": lo, "max": hi}  # noqa: E731
CAMSPEC_NUISANCE = {
    "A_planck": ({"dist": "norm", "loc": 1, "scale": 0.0025}, 0.0005),
    "amp_143": (_UNI(0, 50), 1), "amp_217": (_UNI(0, 50), 1), "amp_143x217": (_UNI(0, 50), 1),
    "n_143": (_UNI(0, 5), 0.2), "n_217": (_UNI(0, 5), 0.2), "n_143x217": (_UNI(0, 5), 0.2),
    "calTE": ({"dist": "norm", "loc": 1, "scale": 0.01}, 0.01), "calEE": ({"dist": "norm", "loc": 1, "scale": 0.01}, 0.01),
}
BOUNDS = {"ombh2": (0.019, 0.026), "omch2": (0.09, 0.16), "H0": (50, 95), "logA": (2.5, 3.5), "ns": (0.88, 1.05), "tau_reio": (0.01, 0.2)}


SN_FIXTURES = {"pantheonplus": "sn-pantheonplus.json", "desy5": "sn-desy5.json", "desdovekie": "sn-desdovekie.json", "union3": "sn-union3.json"}


def sn_likelihood(name: str) -> dict:
    """A Cobaya external likelihood from the compressed supernova statistics of data/dr2-exact (chi2 = c - 2 b.f + f.M.f)."""
    import numpy as np

    fx = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "dr2-exact", SN_FIXTURES[name])))
    knots, b, mat, c = np.array(fx["knotsZ"]), np.array(fx["b"]), np.array(fx["M"]), fx["c"]

    def loglike(_self=None):
        da = _self.provider.get_angular_diameter_distance(knots)  # Mpc, flat: D_M = (1 + z) D_A
        f = 5 * np.log10((1 + knots) * da)
        return -0.5 * (c - 2 * b @ f + f @ mat @ f)

    return {"external": loglike, "requires": {"angular_diameter_distance": {"z": knots}}}


def build_info(nu: float, packages: str, start: dict, lensing: bool, bao: bool, output: str | None = None, rhoend: float = 0.02, sn: str | None = None) -> dict:
    f = 1.0 / (1.0 - nu)
    like = {"planck_2018_lowl.TT": None, "planck_2018_lowl.EE_sroll2": None, "planck_NPIPE_highl_CamSpec.TTTEEE": None}
    if lensing:
        like["planck_2018_lensing.native"] = None
    if bao:
        like["bao.desi_dr2.desi_bao_all"] = None
    if sn:
        like["sn_" + sn] = sn_likelihood(sn)
    params: dict = {}
    for k in COSMO:
        params[k] = {"prior": {"min": BOUNDS[k][0], "max": BOUNDS[k][1]}, "ref": start[k], "proposal": PROPOSAL[k]}
    params["ombh2"]["drop"] = params["omch2"]["drop"] = params["logA"]["drop"] = True
    for k, (prior, width) in CAMSPEC_NUISANCE.items():  # the CamSpec NPIPE defaults, with the reference point set to our start
        params[k] = {"prior": prior, "ref": start[k], "proposal": width}
    params["A_planck"]["renames"] = "calPlanck"
    params["A_s"] = {"value": "lambda logA: 1e-10*np.exp(logA)"}
    params["omega_b"] = {"value": f"lambda ombh2: ombh2*{f!r}"}
    params["omega_cdm"] = {"value": f"lambda omch2: omch2*{f!r}"}
    params["rs_drag"] = None
    info = {
        "packages_path": packages,
        "theory": {"classy": {"extra_args": {"N_ur": 2.0308, "N_ncdm": 1, "m_ncdm": 0.06, "T_ncdm": 0.71611, "YHe": 0.2454, "G_scale": f,
                                             "non_linear": "halofit", "lensing": "yes", "output": "tCl,pCl,lCl"}}},
        "likelihood": like,
        "params": params,
    }
    if output:
        info["output"] = output
        info["force"] = True
        info["sampler"] = {"minimize": {"method": "bobyqa", "ignore_prior": False, "best_of": 1, "max_evals": 4000, "override_bobyqa": {"rhoend": rhoend}}}
    return info


def chi2_by_likelihood(model, point: dict) -> dict:
    lp = model.logposterior(point)
    return {k: float(-2 * v) for k, v in zip(model.likelihood.keys(), lp.loglikes)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["evaluate", "minimize"])
    ap.add_argument("--packages", required=True)
    ap.add_argument("--nu", type=float, default=0.0)
    ap.add_argument("--out", default=None)
    ap.add_argument("--start", default=None, help="JSON with a 'params' dict (a previous best fit)")
    ap.add_argument("--lensing", action="store_true")
    ap.add_argument("--no-bao", action="store_true")
    ap.add_argument("--sn", choices=sorted(SN_FIXTURES), default=None, help="add a supernova sample through its compressed statistics (data/dr2-exact/sn-*.json)")
    ap.add_argument("--rhoend", type=float, default=0.02)
    args = ap.parse_args()

    start = dict(DESI_FULL_CMB_BESTFIT["params"])
    ref_nu, ref_h0 = 0.0, start["H0"]
    if args.start:
        prev = json.load(open(args.start))
        start.update(prev["params"])
        ref_nu, ref_h0 = prev["nu"], prev["params"]["H0"]
    # (nu, h) -> (0, h sqrt(1-nu)) is exact for the background: start along that direction
    start["H0"] = ref_h0 * ((1 - ref_nu) / (1 - args.nu)) ** 0.5
    info = build_info(args.nu, args.packages, start, args.lensing, not args.no_bao, args.out if args.mode == "minimize" else None, args.rhoend, args.sn)

    if args.mode == "evaluate":
        from cobaya.model import get_model

        model = get_model(info)
        res = chi2_by_likelihood(model, dict(start))
        print(json.dumps({"nu": args.nu, "chi2": res, "total": sum(res.values()), "desi_camb": DESI_FULL_CMB_BESTFIT["chi2"]}, indent=1))
        return 0

    from cobaya.run import run

    _, sampler = run(info)
    minimum = sampler.products()["minimum"]
    row = {k: float(minimum[k]) for k in minimum.data.columns if k in start or k in ("chi2", "rs_drag", "minuslogpost")}
    out = {"nu": args.nu, "G_scale": 1.0 / (1.0 - args.nu), "lensing": args.lensing, "bao": not args.no_bao, "params": {k: row[k] for k in start if k in row}, "minimum_row": row}
    chis = {c: float(minimum[c]) for c in minimum.data.columns if c.startswith("chi2__")}
    out["chi2"] = chis
    out["chi2_total"] = float(minimum["chi2"]) if "chi2" in minimum.data.columns else sum(chis.values())
    path = os.path.join(os.path.dirname(args.out), f"bestfit_nu{args.nu:+.3f}.json") if args.out else f"bestfit_nu{args.nu:+.3f}.json"
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({"nu": args.nu, "chi2_total": out["chi2_total"], "chi2": chis}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
