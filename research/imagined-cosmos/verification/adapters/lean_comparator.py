#!/usr/bin/env python3
"""Proof verdicts: judge a solution module against a challenge module with `lake comparator` (sandboxed by bwrap),
Lean's own kernel plus the independent kernels (nanoda via the config, all bundled checkers with --paranoid).

spec: {"config": "lean/comparator.json", "theorem": "Ns.name" (optional: restrict the run to one theorem), "paranoid": bool}

Verdict mapping (Lake's documented exit codes): 0 accepted; 1 rejected; 2 could not start (an `error`, never a rejection).
A REJECTION is reported with the cause read from Comparator's exact messages: statement | axiom | kernel | build | tool | other. For expected rejections the claim also needs the solution module to have
BUILT: a rejection caused by a failed build or a missing tool is reported as reason `build`/`tool`, which the manifest
treats as NOT attributable (status fail).
"""
from __future__ import annotations

import json
import os
import re

from _common import guarded, run, sha256_file, which


def classify(text: str) -> str:
    """Cause of a rejection, from the exact messages of Lake's comparator (src/lake/Lake/Check/Compare.lean and Check.lean, Lean 4.36.0):
    statement: "theorem statement do not match", "Const does not match between challenge and target", "Const not found in solution",
               "constant kind don't match"
    axiom:     "Axiom '<name>' is not permitted; it is used by '<decl>'"
    kernel:    "<name> kernel rejected the solution"
    build:     "Child exited with N" (a sandboxed build/export step failed)  -> NOT an attributable rejection
    tool:      the sandbox or an external kernel could not run               -> NOT an attributable rejection"""
    if re.search(r"theorem statement do not match|Const does not match between challenge and target|Const not found in (solution|challenge)|constant kind don't match", text):
        return "statement"
    if re.search(r"Axiom '[^']+' is not permitted|Illegal axiom detected", text):
        return "axiom"
    if re.search(r"kernel rejected the solution", text):
        return "kernel"
    if re.search(r"Error while interacting with .* kernel|bwrap|bubblewrap|unprivileged|Operation not permitted|No such file or directory", text):
        return "tool"
    if re.search(r"Child exited with \d+|error: .*\.lean", text):
        return "build"
    return "other"


def main(ctx) -> None:
    lean_dir = os.path.join(ctx.root, "lean")
    cfg_rel = ctx.spec["config"]
    cfg = json.load(open(os.path.join(ctx.root, cfg_rel)))
    if ctx.spec.get("theorem"):
        cfg["theorem_names"] = [ctx.spec["theorem"]]
    cfg_dir = os.path.join(os.path.dirname(os.path.dirname(ctx.out)), "lean-configs")
    os.makedirs(cfg_dir, exist_ok=True)
    cfg_path = os.path.join(cfg_dir, f"{ctx.claim}.json")
    json.dump(cfg, open(cfg_path, "w"), indent=1)
    lake = which("lake", "IC_LAKE")
    if not lake:
        ctx.finish({"proof": "error", "evidence": {"summary": "lake not found (set IC_LAKE or put the pinned toolchain on PATH)"}})
        return
    versions = {}
    for name, cmd in (("lake", [lake, "--version"]), ("bwrap", [which("bwrap", "COMPARATOR_BWRAP") or "bwrap", "--version"])):
        r = run(cmd, cwd=lean_dir, timeout=60)
        versions[name] = (r["out"] or r["err"]).strip().splitlines()[0] if (r["out"] or r["err"]) else f"unavailable (exit {r['code']})"
    lean = os.path.join(os.path.dirname(lake), "lean")
    if os.path.exists(lean):
        versions["lean"] = (run([lean, "--version"], timeout=60)["out"] or "").strip()
    manifest = os.path.join(lean_dir, "lake-manifest.json")
    if os.path.exists(manifest):
        versions["lake_manifest_sha256"] = sha256_file(manifest)
    cmd = [lake, "comparator", "--config", cfg_path] + (["--paranoid"] if ctx.spec.get("paranoid") else [])
    r = run(cmd, cwd=lean_dir, timeout=int(ctx.spec.get("timeout_s", 3300)))
    text = (r["out"] or "") + "\n--- stderr ---\n" + (r["err"] or "")
    logp = ctx.log("comparator", f"$ {' '.join(cmd)}\nexit={r['code']} seconds={r['seconds']}\n\n{text}")
    ev = {"command": " ".join(cmd[:2] + ["--config", cfg_rel] + cmd[4:]), "exit": r["code"], "seconds": r["seconds"], "log": logp, "theorems": cfg["theorem_names"], "challenge": cfg["challenge_module"], "solution": cfg["solution_module"], "external_kernels": list(cfg.get("external_kernels", {})), "paranoid": bool(ctx.spec.get("paranoid"))}
    if r["timeout"]:
        ctx.finish({"proof": "error", "evidence": {**ev, "summary": "comparator timed out"}, "versions": versions})
        return
    if r["code"] == 0:
        ctx.finish({"proof": "accepted", "evidence": {**ev, "summary": f"accepted {len(cfg['theorem_names'])} theorem(s) in {r['seconds']}s" + (" through every bundled kernel (--paranoid)" if ev["paranoid"] else "")}, "versions": versions})
    elif r["code"] == 1:
        reason = classify(text)
        ctx.finish({"proof": "rejected", "reason": reason, "evidence": {**ev, "summary": f"rejected, attributed to: {reason}"}, "versions": versions})
    else:
        ctx.finish({"proof": "error", "evidence": {**ev, "summary": f"comparator could not run (exit {r['code']})"}, "versions": versions})


if __name__ == "__main__":
    guarded(main)
