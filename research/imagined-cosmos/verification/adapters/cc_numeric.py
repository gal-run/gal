#!/usr/bin/env python3
"""Data verdicts for the cosmological-constant challenge. Standard library only.

mode sensitivity: one-loop free-field estimate of the vacuum-energy shift of a massive field, |d rho| ~ m^4 / (16 pi^2) (4 d.o.f.,
MS-bar, mu ~ m, log factor O(1) dropped: an ORDER-OF-MAGNITUDE estimate under assumption A1, not a renormalization-scheme
calculation), against the observed vacuum density rho_Lambda = 3 H0^2 Omega_Lambda / (8 pi G). By the proved bound
CC-RADIATIVE-INSTABILITY a correction beyond 2 tau (tau = the observed value) forces the bare term to be re-tuned.
Inputs are rounded to four significant digits (the result is an exponent); constants are CODATA 2022 / SI-exact.
mode observable: reads the committed full-CMB S8 table and profile and reports the discriminating observable of the candidate.
"""
from __future__ import annotations

import json
import math
import os

from _common import guarded

# SI-exact or CODATA 2022
C = 299792458.0
HBAR = 1.054571817e-34
EV = 1.602176634e-19
G = 6.67430e-11
MPC = 3.0856775814913673e22
H0_KMS, OMEGA_L = 67.4, 0.685  # Planck 2018 values the repository's eval.mjs uses
FIELDS_GEV = {"electron": 0.000510999, "muon": 0.105658, "tau": 1.77693, "top": 172.5, "reduced-Planck-scale cutoff": 2.435e18}


def rho_lambda_ev4() -> float:
    h0 = H0_KMS * 1e3 / MPC  # 1/s
    rho_mass = 3 * h0 ** 2 * OMEGA_L / (8 * math.pi * G)  # kg/m^3
    rho_j_m3 = rho_mass * C ** 2
    hbarc_ev_m = HBAR * C / EV  # eV m
    return rho_j_m3 / EV * hbarc_ev_m ** 3  # eV^4


def main(ctx) -> None:
    mode = ctx.spec.get("mode")
    if mode == "sensitivity":
        pinned = ctx.tol["cc"]["sensitivity"]
        rho = rho_lambda_ev4()
        quarter_mev = rho ** 0.25 * 1e3
        rows = {}
        for name, m_gev in FIELDS_GEV.items():
            d = (m_gev * 1e9) ** 4 / (16 * math.pi ** 2)
            rows[name] = round(math.log10(d / rho), 1)
        exp = pinned["expected_log10_ratio"]
        ok = abs(quarter_mev - pinned["rho_lambda_quarter_meV"]["value"]) < 0.03 and all(abs(rows[k] - v) <= 0.05 for k, v in exp.items())
        thr = pinned["min_log10_ratio_for_failure"]["value"]
        forced = [k for k, v in rows.items() if v >= thr]
        ev = {"rho_lambda_quarter_meV": round(quarter_mev, 3), "log10(|d rho| / rho_Lambda_obs)": rows, "needs_retuning_above_log10": thr, "fields_forcing_retuning": forced,
              "inputs": {"masses_GeV (4 sig. digits)": FIELDS_GEV, "H0_km_s_Mpc": H0_KMS, "Omega_Lambda": OMEGA_L},
              "summary": f"rho_Lambda^(1/4) = {quarter_mev:.2f} meV; log10 of the one-loop shift over the observed density: " + ", ".join(f"{k} {v}" for k, v in rows.items()) + f"; every field above log10 {thr} forces re-tuning"}
        ctx.finish({"data": "reproduced" if ok else "unreproduced", "evidence": ev})
    elif mode == "observable":
        d = os.path.join(ctx.repo, "data", "dr2-exact")
        s8 = json.load(open(os.path.join(d, "planck-geff-s8.json")))
        prof = json.load(open(os.path.join(d, "planck-geff-profile.json")))
        at = {round(o["nu"], 4): o["S8_gravitating"] for o in s8}
        shifts = {nu: round(at[nu] - at[0.0], 4) for nu in (0.02, 0.05) if nu in at and 0.0 in at}
        lo, hi = ctx.tol["cc"]["observable"]["s8_shift_range_for_nu_0p02_to_0p05"]
        ok = len(shifts) == 2 and shifts[0.02] > lo and shifts[0.05] < hi and shifts[0.05] > shifts[0.02]
        q = prof["quadratic_fit"]
        ev = {"S8_shift_vs_nu0": shifts, "profile_vertex_nu": round(q["vertex"], 4), "profile_nu_at_delta_1": round(q["nu_at_delta_1"], 4), "sign": "S8 rises with nu: the early-gravity form does not relieve the S8 tension",
              "euclid_prediction": "(w0, wa) within Euclid's 95% region of LCDM and closer to LCDM than to the DESI DR2 point (pre-registered, note stamped; decision rule in D-EUCLID-STAMP)",
              "discriminating_today": "not decided: " + ctx.tol["cc"]["observable"]["current_s8_uncertainty"],
              "summary": f"S8 shift +{shifts.get(0.02)} (nu 0.02) and +{shifts.get(0.05)} (nu 0.05); late-time distances identical to LCDM (proved); Euclid cannot test the RVM itself (note section 2)"}
        ctx.finish({"data": "reproduced" if ok else "unreproduced", "evidence": ev})
    else:
        ctx.finish({"data": "error", "evidence": {"summary": f"unknown mode {mode}"}})


if __name__ == "__main__":
    guarded(main)
