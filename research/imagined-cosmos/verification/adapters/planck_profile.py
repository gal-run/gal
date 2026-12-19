#!/usr/bin/env python3
"""Data verdicts for the full Planck PR4 test, by the repository's own script (unchanged): scripts/planck-geff-profile.py.

mode evaluate: `evaluate --nu 0 --lensing` at DESI's best-fit point -> per-likelihood chi2, compared with DESI's CAMB best-fit
  chi2 (CamSpec to 1, BAO to 0.15; the native low-l likelihoods differ from the clik ones DESI used and are reported, not gated).
mode minimize: for each nu in spec.nus: (a) POINTWISE: re-evaluate the committed best-fit parameter vector of data/dr2-exact/
  planck-geff-profile.json with the same likelihoods and compare each chi2 (deterministic; tol planck.pointwise_chi2_vs_committed_abs);
  (b) BOBYQA: a warm-started minimisation (time-capped); -2 ln post must not fall more than planck.profile_delta_vs_committed_abs
  below the committed value (the committed point is then a reproduced minimum). A point that does not finish inside its cap
  is recorded `unreproduced` for that point, never as reproduced.
Needs: the locked environment with a patched `classy` (see class_hyrec.py), $IC_PLANCK_PACKAGES = a Cobaya packages dir holding
the digest-checked native data (data/planck_2018_lowT_native, planck_sroll2_lowE_native, planck_NPIPE_CamSpec, the lensing and BAO data).
"""
from __future__ import annotations

import json
import os
import sys
import tempfile

from _common import guarded, run


def committed_point(ctx, nu):
    prof = json.load(open(os.path.join(ctx.repo, "data", "dr2-exact", "planck-geff-profile.json")))
    for p in prof["points"]:
        if abs(p["nu"] - nu) < 1e-9:
            return p
    return None


def parse_json_tail(out: str) -> dict:
    """The profile script prints Cobaya log lines before its JSON result; parse the last JSON object in the output."""
    last = None
    for i, ch in enumerate(out):
        if ch == "{":
            try:
                last = json.loads(out[i:])
            except Exception:  # noqa: BLE001
                continue
    if last is None:
        raise ValueError("no JSON object in script output")
    return last


def main(ctx) -> None:
    pk = os.environ.get("IC_PLANCK_PACKAGES")
    if not pk or not os.path.isdir(pk):
        ctx.finish({"data": "not-run", "evidence": {"summary": "set IC_PLANCK_PACKAGES to the Cobaya packages directory with the pinned Planck data"}})
        return
    script = os.path.join(ctx.repo, "scripts", "planck-geff-profile.py")
    T = ctx.tol["planck"]
    mode = ctx.spec["mode"]
    lens = ["--lensing"] if ctx.spec.get("lensing") else []
    if mode == "evaluate":
        r = run([sys.executable, script, "evaluate", "--packages", pk, "--nu", "0"] + lens, cwd=ctx.repo, timeout=int(ctx.spec.get("timeout_s", 3000)))
        logp = ctx.log("evaluate", r["out"] + "\n--- stderr ---\n" + r["err"])
        try:
            j = parse_json_tail(r["out"])
        except Exception:  # noqa: BLE001
            ctx.finish({"data": "unreproduced", "evidence": {"summary": f"evaluate failed (exit {r['code']})", "log": logp, "stderr_tail": r["err"][-1500:]}})
            return
        c = j["chi2"]
        cam = c.get("planck_NPIPE_highl_CamSpec.TTTEEE")
        bao = c.get("bao.desi_dr2.desi_bao_all")
        d_cam = None if cam is None else cam - T["desi_bestfit_chi2"]["camspec_TTTEEE"]
        d_bao = None if bao is None else bao - T["desi_bestfit_chi2"]["bao"]
        ok = d_cam is not None and abs(d_cam) < T["camspec_chi2_vs_desi_abs"]["value"] and d_bao is not None and abs(d_bao) < T["bao_chi2_vs_desi_abs"]["value"]
        ctx.finish({"data": "reproduced" if ok else "unreproduced", "evidence": {"chi2": c, "desi_camb_chi2": j.get("desi_camb"), "d_camspec": d_cam, "d_bao": d_bao, "log": logp, "summary": f"CamSpec chi2 {cam} vs DESI {T['desi_bestfit_chi2']['camspec_TTTEEE']} (diff {d_cam}); BAO {bao} vs {T['desi_bestfit_chi2']['bao']} (diff {d_bao}); native low-l reported in the chi2 table"}})
        return
    rows, bad, unfinished = [], [], []
    for nu in ctx.spec["nus"]:
        pt = committed_point(ctx, nu)
        if pt is None:
            bad.append(f"nu={nu}: no committed point")
            continue
        start = {"nu": nu, "params": {k: v for k, v in pt["params"].items() if k != "rs_drag"}}
        tmp = tempfile.mkdtemp(prefix="ic-planck-")
        sj = os.path.join(tmp, "start.json")
        json.dump(start, open(sj, "w"))
        r = run([sys.executable, script, "evaluate", "--packages", pk, "--nu", str(nu), "--start", sj] + lens, cwd=ctx.repo, timeout=3000)
        ctx.log(f"point-nu{nu}", r["out"] + "\n--- stderr ---\n" + r["err"])
        row = {"nu": nu}
        try:
            j = parse_json_tail(r["out"])
            diffs = {k: round(j["chi2"][k] - pt["chi2"][k], 4) for k in j["chi2"] if k in pt["chi2"]}
            row["pointwise_dchi2"] = diffs
            worst = max(abs(v) for v in diffs.values()) if diffs else None
            if worst is None or worst > T["pointwise_chi2_vs_committed_abs"]["value"]:
                bad.append(f"nu={nu}: pointwise chi2 differs from the committed point by {worst}")
        except Exception:  # noqa: BLE001
            bad.append(f"nu={nu}: pointwise evaluation failed (exit {r['code']})")
        # (b) time-capped warm-started minimisation
        r2 = run([sys.executable, script, "minimize", "--packages", pk, "--nu", str(nu), "--start", sj, "--out", os.path.join(tmp, "mn"), "--rhoend", "0.005"] + lens, cwd=ctx.repo, timeout=int(ctx.spec.get("minimize_timeout_s", 7200)))
        ctx.log(f"minimize-nu{nu}", r2["out"] + "\n--- stderr ---\n" + r2["err"])
        if r2["timeout"]:
            unfinished.append(nu)
            row["minimize"] = "time cap reached: unreproduced"
        else:
            try:
                jj = parse_json_tail(r2["out"])
                row["chi2_total_replay"], row["chi2_total_committed"] = jj["chi2_total"], pt["chi2_total"]
                if jj["chi2_total"] < pt["chi2_total"] - T["profile_delta_vs_committed_abs"]["value"]:
                    bad.append(f"nu={nu}: the replay found a point {pt['chi2_total'] - jj['chi2_total']:.3f} lower than the committed minimum")
            except Exception:  # noqa: BLE001
                bad.append(f"nu={nu}: minimisation failed (exit {r2['code']})")
        rows.append(row)
    verdict = "unreproduced" if (bad or unfinished) else "reproduced"
    ctx.finish({"data": verdict, "evidence": {"rows": rows, "problems": bad, "unfinished_nus": unfinished, "summary": f"{len(rows)} profile point(s) replayed pointwise and by BOBYQA; " + ("all within tolerance" if verdict == "reproduced" else f"problems: {bad}; unfinished (time cap): {unfinished}")}})


if __name__ == "__main__":
    guarded(main)
