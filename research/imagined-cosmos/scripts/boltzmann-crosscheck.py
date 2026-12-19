#!/usr/bin/env python3
"""Cross-check the early sector of exact-background.ts against two Boltzmann codes, and test the 1/(1-nu) rescaling in one.

Codes: CAMB (the code DESI used; this script uses the PyPI wheel, version printed) and CLASS v3.4.3 (commit
1542f2c9bf5b) with HyRec recombination, built with `class-g-scale.patch`. The patch adds one input parameter,
`G_scale`, that multiplies Newton's constant everywhere CLASS uses it: the Friedmann equation, the photon and
neutrino densities (which are fixed by T_cmb, so they gravitate with G_eff but stay the physical densities),
the baryon number density in recombination, and the perturbation equations. The running-vacuum H^2 line with
matter conserved is exactly GR with G_eff = G/(1-nu) plus a cosmological constant, so G_scale = 1/(1-nu) with the
input densities Omega = G_scale * omega / h^2 is that model, with its thermodynamics and perturbations.

Part 1 (nu = 0): z_*, z_drag, r_drag, theta_* from CAMB, from CLASS, and from this code, at points around DESI's
LambdaCDM posterior. Part 2 (nu != 0): CLASS with G_scale against this code's "matched" early sector.

Build:  git clone --branch v3.4.3 https://github.com/lesgourg/class_public && cd class_public &&
        git apply <path>/class-g-scale.patch && pip install --no-build-isolation .   (gcc, cython, numpy)
Usage:  boltzmann-crosscheck.py --out data/dr2-exact/boltzmann-crosscheck.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exact_rvm_reference as R  # noqa: E402

# DESI DR2 BAO + compressed CMB, LambdaCDM best fit (Zenodo 16644577, iminuit/base/desi-bao-all_CMB-compressed-theta-ombh2-ombch2)
OB, OC, H0, YHE = 0.022411268, 0.11737435, 68.356641, 0.24541
NEFF, MNU = 3.044, 0.06


def class_run(ob, oc, h0, g_scale=1.0):
    from classy import Class

    p = {
        "output": "", "h": h0 / 100, "omega_b": ob * g_scale, "omega_cdm": oc * g_scale, "G_scale": g_scale, "YHe": YHE,
        "T_cmb": 2.7255, "N_ur": NEFF - 1.0132, "N_ncdm": 1, "m_ncdm": MNU, "T_ncdm": 0.71611, "recombination": "hyrec",
        "reio_parametrization": "reio_none", "A_s": 2.1e-9, "n_s": 0.965,
    }
    m = Class()
    m.set(p)
    m.compute()
    d = m.get_current_derived_parameters(["z_star", "rs_star", "ra_star", "z_d", "rs_d", "100*theta_star"])
    out = {"z_star": d["z_star"], "z_drag": d["z_d"], "r_star": d["rs_star"], "r_drag": d["rs_d"], "dm_star": d["ra_star"], "theta_star": d["100*theta_star"] / 100}
    m.struct_cleanup()
    m.empty()
    return out


def camb_run(ob, oc, h0):
    import camb

    pars = camb.set_params(H0=h0, ombh2=ob, omch2=oc, mnu=MNU, nnu=NEFF, num_massive_neutrinos=1, YHe=YHE, tau=0.054, As=2.1e-9, ns=0.965)
    d = camb.get_background(pars).get_derived_params()
    return {"z_star": d["zstar"], "z_drag": d["zdrag"], "r_star": d["rstar"], "r_drag": d["rdrag"], "theta_star": d["thetastar"] / 100}


def mine(ob, oc, h0, nu=0.0):
    e = R.early_sector(R.Params(nu=nu, omega_b=ob, omega_c=oc, h=h0 / 100), True)
    return {"z_star": e["z_star"], "z_drag": e["z_drag"], "r_star": e["r_star"], "r_drag": e["r_drag"], "theta_star": e["theta_star"]}


def rel(a, b):
    return {k: a[k] / b[k] - 1 for k in a if k in b}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    import camb

    rng = np.random.default_rng(7)
    points = [(OB, OC, H0)] + [(OB + 3.0e-4 * u[0], OC + 2.0e-3 * u[1], H0 + 1.0 * u[2]) for u in rng.uniform(-1, 1, size=(11, 3))]
    part1 = []
    for ob, oc, h0 in points:
        c, k, m = camb_run(ob, oc, h0), class_run(ob, oc, h0), mine(ob, oc, h0)
        part1.append({"omega_b": ob, "omega_c": oc, "H0": h0, "camb": c, "class": k, "this_code": m,
                      "class_over_camb": rel(k, c), "this_over_camb": rel(m, c), "this_over_class": rel(m, k)})
    summary = {}
    for pair in ("class_over_camb", "this_over_camb", "this_over_class"):
        summary[pair] = {q: {"mean": float(np.mean([p[pair][q] for p in part1])), "max_abs": float(np.max(np.abs([p[pair][q] for p in part1])))} for q in ("z_star", "z_drag", "r_drag", "theta_star")}
    part2 = []
    for nu in (-0.02, 0.02, 0.05, 0.1):
        f = 1.0 / (1.0 - nu)
        k0, k1, m = class_run(OB, OC, H0, 1.0), class_run(OB, OC, H0, f), mine(OB, OC, H0, nu)
        base_mine = mine(OB, OC, H0, 0.0)
        part2.append({"nu": nu, "G_scale": f, "class_nu_over_class_0": rel(k1, k0), "this_nu_over_this_0": rel(m, base_mine), "this_nu_over_class_nu": rel(m, k1)})
    out = {"camb_version": camb.__version__, "class": "v3.4.3 (1542f2c9bf5b) + class-g-scale.patch, HyRec", "base": {"omega_b": OB, "omega_c": OC, "H0": H0, "YHe": YHE, "N_eff": NEFF, "m_nu_eV": MNU},
           "part1_nu0": part1, "part1_summary": summary, "part2_g_scale": part2}
    with open(args.out, "w") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    print(json.dumps(summary, indent=1))
    for r in part2:
        print("nu=%+.2f  CLASS(G_scale)/CLASS(1): %s  | this/this0: %s" % (r["nu"], {k: round(v, 6) for k, v in r["class_nu_over_class_0"].items()}, {k: round(v, 6) for k, v in r["this_nu_over_this_0"].items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
