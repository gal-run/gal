#!/usr/bin/env python3
"""Collect the best fits written by planck-geff-profile.py (one `mn.minimum.txt` per nu) into one JSON.

For each nu: -2 log posterior (what is minimised, including the Gaussian priors on the calibration parameters),
chi2 per likelihood, the best-fit parameters, and the differences to nu = 0. Also a quadratic fit of the profile
(coefficients, vertex, and the nu at which Delta(-2 log post) = 1 and 4) so the result can be compared with the
compressed-prior profile of whitepaper/dr2-exact-fit-20261117.md.

Usage: planck-profile-summary.py --runs DIR --out data/dr2-exact/planck-geff-profile.json [--tag NAME]
       DIR contains nuXXX/mn.minimum.txt
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re

import numpy as np


def read_minimum(path: str) -> dict:
    lines = [l for l in open(path) if l.strip()]
    hdr = lines[0].lstrip("#").split()
    return {h: float(v) for h, v in zip(hdr, lines[1].split())}


def collect(runs: str) -> list[dict]:
    """Best fits of every nu in one or several run directories (comma separated, successive passes); the lowest
    -2 log posterior of a nu is kept, and every pass is listed so the convergence can be read."""
    best: dict[float, dict] = {}
    for run_dir in runs.split(","):
        for row in collect_one(run_dir):
            row["passes"] = best.get(row["nu"], {}).get("passes", {}) | {os.path.basename(run_dir.rstrip("/")): row["m2logpost"]}
            if row["nu"] not in best or row["m2logpost"] < best[row["nu"]]["m2logpost"]:
                best[row["nu"]] = row
            else:
                best[row["nu"]]["passes"] = row["passes"]
    return sorted(best.values(), key=lambda r: r["nu"])


def collect_one(runs: str) -> list[dict]:
    rows = []
    for d in sorted(glob.glob(os.path.join(runs, "nu*"))):
        m = re.search(r"nu([+-]?[0-9.]+)$", d)
        f = os.path.join(d, "mn.minimum.txt")
        if not (m and os.path.exists(f)):
            continue
        t = read_minimum(f)
        chi = {k.replace("chi2__", ""): v for k, v in t.items() if k.startswith("chi2__")}
        rows.append({
            "nu": float(m.group(1)), "minuslogpost": t["minuslogpost"], "m2logpost": 2 * t["minuslogpost"], "chi2_total": t["chi2"], "chi2": chi,
            "params": {k: t[k] for k in ("ombh2", "omch2", "H0", "logA", "ns", "tau_reio", "A_planck", "amp_143", "amp_217", "amp_143x217", "n_143", "n_217", "n_143x217", "calTE", "calEE", "rs_drag", "omegam") if k in t},
        })
    return sorted(rows, key=lambda r: r["nu"])


def relative_to(rows: list[dict], base: dict) -> None:
    for r in rows:
        r["delta_m2logpost"] = r["m2logpost"] - base["m2logpost"]
        r["delta_chi2"] = {k: v - base["chi2"][k] for k, v in r["chi2"].items() if k in base["chi2"]}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", required=True, help="run directory, or several separated by commas (successive passes; the best per nu is kept)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--extra", action="append", default=[], help="NAME=DIR of another set of runs (a tighter rerun, or another likelihood set)")
    ap.add_argument("--tag", default="planck_PR4_CamSpec+lowl+lensing_PR3+DESI_DR2_BAO")
    args = ap.parse_args()
    rows = collect(args.runs)
    base = next(r for r in rows if abs(r["nu"]) < 1e-12)
    relative_to(rows, base)
    extras = {}
    for spec in args.extra:
        name, _, runs = spec.partition("=")
        ex = collect(runs)
        b0 = next((r for r in ex if abs(r["nu"]) < 1e-12), base)  # a nu = 0 run in the same set, else the main baseline
        relative_to(ex, b0)
        extras[name] = {"baseline": "own nu = 0 run" if b0 is not base else "main nu = 0 run", "points": ex}
    inner = [r for r in rows if abs(r["nu"]) <= 0.05 + 1e-12]  # the quadratic is fitted where the profile is smooth, |nu| <= 0.05
    nus = np.array([r["nu"] for r in inner])
    dy = np.array([r["delta_m2logpost"] for r in inner])
    fit = None
    if len(inner) >= 3:
        c2, c1, c0 = np.polyfit(nus, dy, 2)
        vertex = -c1 / (2 * c2) if c2 > 0 else None
        fit = {"c2": float(c2), "c1": float(c1), "c0": float(c0), "vertex": float(vertex) if vertex is not None else None,
               "min_delta": float(c0 - c1 * c1 / (4 * c2)) if c2 > 0 else None,
               "nu_at_delta_1": float(np.sqrt(1.0 / c2)) if c2 > 0 else None, "nu_at_delta_4": float(np.sqrt(4.0 / c2)) if c2 > 0 else None}
    out = {"tag": args.tag, "note": "BOBYQA best fits, nu fixed; Delta is relative to nu = 0; chi2 per likelihood excludes the Gaussian nuisance priors", "points": rows, "quadratic_fit": fit, "extra": extras}
    with open(args.out, "w") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    for r in rows:
        print("nu=%+.3f  dm2logpost=%+8.2f  " % (r["nu"], r["delta_m2logpost"]) + "  ".join("%s %+6.2f" % (k.split(".")[-1][:18], v) for k, v in r["delta_chi2"].items()) + "  H0=%.2f" % r["params"].get("H0", float("nan")))
    print("quadratic:", fit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
