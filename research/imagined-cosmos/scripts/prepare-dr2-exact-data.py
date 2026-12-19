#!/usr/bin/env python3
"""Fetch the public DESI DR2 BAO, supernova and CMB-prior inputs, verify their SHA-256, and write the
fixtures in data/dr2-exact/ that the exact-background fit reads.

Sources, all public (every file is pinned by commit and SHA-256):

  BAO    DESI DR2 Gaussian BAO likelihood (13 numbers + covariance), the files DESI's own Cobaya likelihood
         reads, CobayaSampler/bao_data @ bb0c1c9009dc..., desi_bao_dr2/desi_gaussian_bao_ALL_GCcomb_{mean,cov}.txt.
         Values agree with Table IV of DESI Collaboration, arXiv:2503.14738v3 (checked by the eval).
  SN     CobayaSampler/sn_data @ 61d96434cafc... : Pantheon+ (Brout et al. 2022, arXiv:2202.04077, mirror of
         PantheonPlusSH0ES/DataRelease), DES-SN5YR (DES Collaboration 2024, arXiv:2401.02929, the original
         release; the official repository now carries the recalibrated "Dovekie" release instead), Union3
         (Rubin et al. 2023, arXiv:2311.12098, 22 UNITY1.5 bins).
  CMB    DESI DR2's compressed prior on (theta_*, omega_b, omega_bc): the unrounded means and covariance from the
         CMB_standard_compression_PR4 block of bestfit.minimize.updated.yaml in the Zenodo record
         doi:10.5281/zenodo.16644577 (CC BY 4.0); the paper prints the same prior rounded (Eqs. 35-36).

The supernova samples are stored as sufficient statistics (see src/lib/physics/exact-fit.ts): with the offset
marginalised, chi2 = c - 2 b.f + f.M.f for f_k = 5 log10 D_M(z_k) at K knots, 4-point Lagrange in ln z. The
interpolation error against the full likelihood is measured here and written into each fixture.

Usage:  prepare-dr2-exact-data.py --raw DIR --out data/dr2-exact [--fetch]
Needs numpy (preparation only; the TypeScript engine has no dependency).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
import urllib.request

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exact_rvm_reference as R  # noqa: E402

BAO_BASE = "https://raw.githubusercontent.com/CobayaSampler/bao_data/bb0c1c9009dc76d1391300e169e8df38fd1096db/desi_bao_dr2"
SN_BASE = "https://raw.githubusercontent.com/CobayaSampler/sn_data/61d96434cafc2770928322c38e5a750e686368ae"

FILES = {
    "bao/mean": (f"{BAO_BASE}/desi_gaussian_bao_ALL_GCcomb_mean.txt", "9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585"),
    "bao/cov": (f"{BAO_BASE}/desi_gaussian_bao_ALL_GCcomb_cov.txt", "252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509"),
    "PantheonPlus/Pantheon+SH0ES.dat": (f"{SN_BASE}/PantheonPlus/Pantheon+SH0ES.dat", "1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8"),
    "PantheonPlus/Pantheon+SH0ES_STAT+SYS.cov": (f"{SN_BASE}/PantheonPlus/Pantheon+SH0ES_STAT+SYS.cov", "abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc"),
    "DESY5/DES-SN5YR_HD.csv": (f"{SN_BASE}/DESY5/DES-SN5YR_HD.csv", "95ab1e9f5460a056de37d2b4e28df73ce0c7fd471baba9fb37f1667f41b7901c"),
    "DESY5/covsys_000.txt": (f"{SN_BASE}/DESY5/covsys_000.txt", "a9e8deeb219375dcb507eaff261eede8314175729be41dae18235a817f68a474"),
    "DES-Dovekie/DES-Dovekie_HD.csv": (f"{SN_BASE}/DES-Dovekie/DES-Dovekie_HD.csv", "c614821f2108f97279b753d1376b4200006ab0e95ab218d081db733fe7afd372"),
    "DES-Dovekie/covtot_inv_000.npz": (f"{SN_BASE}/DES-Dovekie/covtot_inv_000.npz", "ffd3124b32148b1372bd95fda9299269f0352a9f8eee02d416c610e38495463b"),
    "Union3/lcparam_full.txt": (f"{SN_BASE}/Union3/lcparam_full.txt", "a840fe71c606bda11b869dbfcacc21c0199a5dc393f3790d10a7b58de97deae7"),
    "Union3/mag_covmat.txt": (f"{SN_BASE}/Union3/mag_covmat.txt", "64c79abd24bf5154bc1e38ad0c031e31dd6247cdcc5ca930829698169809a146"),
}

# DESI DR2 compressed CMB prior on (theta_*, omega_b, omega_bc), unrounded (Zenodo 16644577,
# iminuit/base/desi-bao-all_CMB-compressed-theta-ombh2-ombch2/bestfit.minimize.updated.yaml)
CMB_MEAN = [0.01041027, 0.02223208, 0.14207901]
CMB_COV = [
    [6.6209942e-12, 1.24442058e-10, -1.19287532e-09],
    [1.24442058e-10, 2.13441666e-08, -9.40008323e-08],
    [-1.19287532e-09, -9.40008323e-08, 1.48841714e-06],
]
# the same prior as printed in arXiv:2503.14738v3 Eqs. 35-36 (rounded)
CMB_PAPER_MEAN = [0.01041, 0.02223, 0.14208]
CMB_PAPER_COV_1E9 = [[0.006621, 0.12444, -1.1929], [0.12444, 21.344, -94.001], [-1.1929, -94.001, 1488.4]]

KNOTS = {"pantheonplus": 64, "desy5": 64, "desdovekie": 64}


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(raw: str) -> None:
    for rel, (url, want) in FILES.items():
        dest = os.path.join(raw, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if not (os.path.exists(dest) and sha256(dest) == want):
            with urllib.request.urlopen(url, timeout=300) as r, open(dest, "wb") as fh:
                fh.write(r.read())
        if sha256(dest) != want:
            raise SystemExit(f"{rel}: SHA-256 mismatch (got {sha256(dest)}, want {want})")
        print("ok", rel, want[:12])


def verify(raw: str) -> None:
    for rel, (_url, want) in FILES.items():
        got = sha256(os.path.join(raw, rel))
        if got != want:
            raise SystemExit(f"{rel}: SHA-256 mismatch (got {got}, want {want})")
    print("all raw files match their pinned SHA-256")


def lagrange_matrix(z: np.ndarray, knots: np.ndarray) -> np.ndarray:
    """N x K matrix of 4-point Lagrange weights in ln z (rows sum to 1)."""
    x, xk = np.log(z), np.log(knots)
    k = len(knots)
    b = np.zeros((len(z), k))
    for i, xi in enumerate(x):
        j = int(np.clip(np.searchsorted(xk, xi) - 2, 0, k - 4))
        idx = np.arange(j, j + 4)
        for a in idx:
            others = [o for o in idx if o != a]
            b[i, a] = np.prod([(xi - xk[o]) / (xk[a] - xk[o]) for o in others])
    return b


def compress(name: str, z_hd, z_hel, mag, cov) -> dict:
    sn = R.SnFull(z_hd, z_hel, mag, cov)
    if name == "union3":
        knots, b_mat = z_hd.copy(), np.eye(len(z_hd))
    else:
        k = KNOTS[name]
        knots = np.exp(np.linspace(math.log(z_hd.min() * 0.999), math.log(z_hd.max() * 1.001), k))
        b_mat = lagrange_matrix(z_hd, knots)
    m_data = sn.mag
    pm = sn.p_mat
    c = float(m_data @ pm @ m_data)
    bb = b_mat.T @ (pm @ m_data)
    mm = b_mat.T @ pm @ b_mat
    # chi2 = c - 2 b.f + f.M.f ; offset invariance means b sums to 0 and M @ 1 = 0
    diag = {"sum_b": float(bb.sum()), "max_abs_M_times_ones": float(np.abs(mm @ np.ones(len(knots))).max())}
    # interpolation error against the full likelihood for a family of models
    errs = []
    models = [R.Params(), R.Params(nu=0.3, omega_b=0.0223, omega_c=0.1198, h=0.9), R.Params(omega_b=0.02237, omega_c=0.1179, h=0.6815),
              R.Params(omega_b=0.02229, omega_c=0.1190, h=0.667, w0=-0.767, wa=-0.775, model="cpl"),
              R.Params(omega_b=0.02225, omega_c=0.1196, h=0.637, w0=-0.45, wa=-1.64, model="cpl"),
              R.Params(omega_b=0.0224, omega_c=0.1174, h=0.70, w0=-1.2, wa=0.5, model="cpl")]
    for p in models:
        f_full = 5 * np.log10(R.comoving_distance(z_hd, p))
        chi_full = float((m_data - f_full) @ pm @ (m_data - f_full))
        fk = 5 * np.log10(R.comoving_distance(knots, p))
        chi_comp = float(c - 2 * bb @ fk + fk @ mm @ fk)
        errs.append(abs(chi_comp - chi_full))
    return {
        "name": name,
        "n_supernovae": int(len(z_hd)),
        "knots": int(len(knots)),
        "knotsZ": [float(v) for v in knots],
        "c": c,
        "b": [float(v) for v in bb],
        "M": [[float(v) for v in row] for row in mm],
        "compression_check": {**diag, "max_abs_dchi2_vs_full_over_6_models": float(max(errs))},
    }


def write_json(path: str, obj) -> None:
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=False)
        fh.write("\n")


def build(raw: str, out: str) -> None:
    os.makedirs(out, exist_ok=True)
    z, val, kind, cov = R.load_bao(os.path.join(raw, "bao/mean"), os.path.join(raw, "bao/cov"))
    write_json(
        os.path.join(out, "bao.json"),
        {
            "source": "DESI DR2 Gaussian BAO likelihood, CobayaSampler/bao_data @ bb0c1c9009dc76d1391300e169e8df38fd1096db, desi_bao_dr2/desi_gaussian_bao_ALL_GCcomb_{mean,cov}.txt; Table IV of arXiv:2503.14738v3",
            "sha256": {"mean": FILES["bao/mean"][1], "cov": FILES["bao/cov"][1]},
            "z": z.tolist(), "value": val.tolist(), "kind": kind, "cov": cov.tolist(),
        },
    )
    write_json(
        os.path.join(out, "cmb-prior.json"),
        {
            "source": "DESI DR2 compressed prior on (theta_*, omega_b, omega_bc), unrounded: Zenodo doi:10.5281/zenodo.16644577, iminuit/base/desi-bao-all_CMB-compressed-theta-ombh2-ombch2/bestfit.minimize.updated.yaml (CMB_standard_compression_PR4); printed rounded in arXiv:2503.14738v3 Eqs. 35-36",
            "mean": CMB_MEAN, "cov": CMB_COV,
            "paper_rounded": {"mean": CMB_PAPER_MEAN, "cov_times_1e9": CMB_PAPER_COV_1E9},
        },
    )
    prov = {
        "pantheonplus": {"sample": "Pantheon+ (zHD > 0.01, 1590 supernovae), Brout et al. 2022, arXiv:2202.04077", "files": ["PantheonPlus/Pantheon+SH0ES.dat", "PantheonPlus/Pantheon+SH0ES_STAT+SYS.cov"]},
        "desy5": {"sample": "DES-SN5YR (1829 supernovae, original release), DES Collaboration 2024, arXiv:2401.02929", "files": ["DESY5/DES-SN5YR_HD.csv", "DESY5/covsys_000.txt"]},
        "union3": {"sample": "Union3 / UNITY1.5 (22 bins), Rubin et al. 2023, arXiv:2311.12098", "files": ["Union3/lcparam_full.txt", "Union3/mag_covmat.txt"]},
        "desdovekie": {"sample": "DES-Dovekie, the recalibrated DES 5-year sample (1820 supernovae), DES Collaboration 2025, arXiv:2511.07517", "files": ["DES-Dovekie/DES-Dovekie_HD.csv", "DES-Dovekie/covtot_inv_000.npz"]},
    }
    for name in ("union3", "pantheonplus", "desy5", "desdovekie"):
        data = R.load_sn_full(name, raw)
        fx = compress(name, *data)
        fx.update({"sample": prov[name]["sample"], "source": "CobayaSampler/sn_data @ 61d96434cafc2770928322c38e5a750e686368ae",
                   "sha256": {f: FILES[f][1] for f in prov[name]["files"]},
                   "treatment": "D_L = (1 + z_HEL) D_M(z_HD); absolute offset marginalised; covariance as DESI/Cobaya (Pantheon+: STAT+SYS; DES: covsys + diag(MUERR_FINAL^2); Union3: mag_covmat; Dovekie: the shipped inverse of the total covariance)"})
        write_json(os.path.join(out, f"sn-{name}.json"), fx)
        print(name, "N", fx["n_supernovae"], "K", fx["knots"], fx["compression_check"])
    names = sorted(f for f in os.listdir(out) if f in ("bao.json", "cmb-prior.json") or f.startswith("sn-"))
    write_json(os.path.join(out, "manifest.json"), {"fixtures": {f: sha256(os.path.join(out, f)) for f in names}})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", required=True, help="directory for the raw downloads (about 90 MB; delete afterwards)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--fetch", action="store_true", help="download and verify the raw files first")
    args = ap.parse_args()
    if args.fetch:
        fetch(args.raw)
    else:
        verify(args.raw)
    build(args.raw, args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
