#!/usr/bin/env python3
"""Control: a changed canonical claim, tolerance or challenge statement is REJECTED by `claims.mjs validate`.
Works on a temporary COPY of the canonical files; the unmodified copy must validate (so the rejections are caused by the edit)."""
from __future__ import annotations

import os
import shutil
import tempfile

from _common import guarded, run, which

COPY = [("eval", "eval"), ("scripts/class-g-scale.patch", "scripts/class-g-scale.patch"), ("data/dr2-exact/manifest.json", "data/dr2-exact/manifest.json"), ("whitepaper/prereg-euclid-dr1-v0-20261117.md", "whitepaper/prereg-euclid-dr1-v0-20261117.md"), ("prereg", "prereg")]


def edit(path: str, old: str, new: str) -> bool:
    t = open(path, encoding="utf8").read()
    if old not in t:
        return False
    open(path, "w", encoding="utf8").write(t.replace(old, new, 1))
    return True


def main(ctx) -> None:
    node = which("node", "IC_NODE")
    cli = os.path.join(ctx.root, "bin", "claims.mjs")
    base = tempfile.mkdtemp(prefix="ic-tamper-")
    def fresh(name: str) -> str:
        d = os.path.join(base, name)
        shutil.copytree(ctx.root, os.path.join(d, "verification"), ignore=shutil.ignore_patterns(".lake", "results", "node_modules"))
        for src, dst in COPY:
            s, t = os.path.join(ctx.repo, src), os.path.join(d, dst)
            os.makedirs(os.path.dirname(t), exist_ok=True)
            (shutil.copytree if os.path.isdir(s) else shutil.copyfile)(s, t)
        return os.path.join(d, "verification")
    results = {}
    cases = {
        "unmodified": None,
        "sign flipped in a claim statement": ("claims/claims.json", "lcdmE2 (Omega_m/(1-nu)) z", "lcdmE2 (Omega_m/(1+nu)) z"),
        "tolerance loosened 0.15 -> 1.5": ("claims/tolerances.json", '"value": 0.15', '"value": 1.5'),
        "sign flipped in the canonical challenge": ("lean/Challenge.lean", "lcdmE2 (Ωm / (1 - ν)) z := by", "lcdmE2 (Ωm / (1 + ν)) z := by"),
        "expectation weakened (rejected -> accepted)": ("claims/claims.json", '"proof": "rejected",\n    "reason": "statement"', '"proof": "accepted",\n    "reason": "statement"'),
    }
    bad = []
    for name, ed in cases.items():
        root = fresh(name.replace(" ", "_")[:30])
        if ed:
            applied = edit(os.path.join(root, ed[0]), ed[1], ed[2])
            if not applied:
                results[name] = "EDIT DID NOT APPLY"
                bad.append(name)
                continue
        r = run([node, cli, "validate", "--root", root], timeout=120)
        rejected = r["code"] == 1 and ("hash mismatch" in (r["err"] + r["out"]))
        results[name] = "accepted" if r["code"] == 0 else ("rejected (canonical hash mismatch)" if rejected else f"exit {r['code']}: {(r['err'] or r['out'])[:160]}")
        if ed is None and r["code"] != 0:
            bad.append(name)
        if ed is not None and not rejected:
            bad.append(name)
    shutil.rmtree(base, ignore_errors=True)
    ok = not bad
    ctx.finish({"data": "rejected-input" if ok else "error", "evidence": {"summary": "unmodified copy validates; every tampered copy is rejected: " + "; ".join(f"{k}: {v}" for k, v in results.items()) if ok else f"unexpected: {bad}", "cases": results}})


if __name__ == "__main__":
    guarded(main)
