#!/usr/bin/env python3
"""Data verdict: regenerate the compressed fixtures of data/dr2-exact from the RAW published inputs with the existing
preparation script (unchanged) and compare each fixture's SHA-256 with data/dr2-exact/manifest.json."""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile

from _common import guarded, run, sha256_file


def main(ctx) -> None:
    raw = ctx.data_root
    if not raw:
        ctx.finish({"data": "rejected-input", "evidence": {"summary": "no data root"}})
        return
    raw_dir = os.path.join(raw, "desi-dr2-raw") if os.path.isdir(os.path.join(raw, "desi-dr2-raw")) else raw
    out = tempfile.mkdtemp(prefix="ic-fixtures-")
    py = sys.executable
    r = run([py, os.path.join(ctx.repo, "scripts", "prepare-dr2-exact-data.py"), "--raw", raw_dir, "--out", out], cwd=ctx.repo, timeout=1700)
    logp = ctx.log("prepare", (r["out"] or "") + "\n--- stderr ---\n" + (r["err"] or ""))
    manifest = json.load(open(os.path.join(ctx.repo, "data", "dr2-exact", "manifest.json")))["fixtures"]
    got, diffs = {}, []
    for f, want in manifest.items():
        p = os.path.join(out, f)
        if not os.path.exists(p):
            diffs.append(f"{f}: not regenerated")
            continue
        got[f] = sha256_file(p)
        if got[f] != want:
            diffs.append(f"{f}: sha256 {got[f][:12]} != pinned {want[:12]}")
    # when a hash differs, say how far the numbers are (a rounding difference is not the same finding as a different input)
    numeric = {}
    for f in manifest:
        a, b = os.path.join(out, f), os.path.join(ctx.repo, "data", "dr2-exact", f)
        if os.path.exists(a) and sha256_file(a) != sha256_file(b):
            try:
                ja, jb = json.load(open(a)), json.load(open(b))
                worst = [0.0]
                def walk(x, y):
                    if isinstance(x, (int, float)) and isinstance(y, (int, float)):
                        worst[0] = max(worst[0], abs(x - y) / max(abs(y), 1e-300))
                    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
                        for u, v in zip(x, y):
                            walk(u, v)
                    elif isinstance(x, dict) and isinstance(y, dict):
                        for k in x:
                            if k in y:
                                walk(x[k], y[k])
                walk(ja, jb)
                numeric[f] = f"max relative numeric difference {worst[0]:.2e}"
            except Exception as e:  # noqa: BLE001
                numeric[f] = f"unparseable: {e}"
    shutil.rmtree(out, ignore_errors=True)
    ok = r["code"] == 0 and not diffs
    ctx.finish({"data": "reproduced" if ok else "unreproduced", "evidence": {"summary": f"{len(manifest) - len(diffs)}/{len(manifest)} fixtures byte-identical to the pinned digests" + ("" if ok else f"; differences: {diffs}; {numeric}"), "script_exit": r["code"], "log": logp, "differences": diffs, "numeric": numeric}})


if __name__ == "__main__":
    guarded(main)
