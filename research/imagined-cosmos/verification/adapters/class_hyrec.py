#!/usr/bin/env python3
"""Data verdict: rebuild CLASS v3.4.3 (HyRec) with class-g-scale.patch from the PINNED source and rerun the repository's
Boltzmann cross-check; compare with the committed data/dr2-exact/boltzmann-crosscheck.json.

Source: $IC_CLASS_TARBALL (a v3.4.3 archive; its embedded commit id must equal the pin) or $IC_CLASS_SRC (an unpacked tree).
Environment: the locked Python environment (numpy, cython, camb) on PATH as sys.executable, gcc and make. The build is
`git apply`-equivalent (patch -p1) then `pip install --no-build-isolation` into the active environment, as the script header says.
Runs in a scratch directory; the committed fixture is only read.
"""
from __future__ import annotations

import gzip
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile

from _common import guarded, run, sha256_file


def main(ctx) -> None:
    pin = ctx.pins["class"]
    work = tempfile.mkdtemp(prefix="ic-class-")
    tar = os.environ.get("IC_CLASS_TARBALL")
    src = os.environ.get("IC_CLASS_SRC")
    ev: dict = {}
    if tar:
        with gzip.open(tar, "rb") as g:
            head = g.read(2048)
        m = re.search(rb"comment=([0-9a-f]{40})", head)
        ev["archive_commit"] = m.group(1).decode() if m else None
        if ev["archive_commit"] != pin["commit"]:
            ctx.finish({"data": "rejected-input", "evidence": {"summary": f"CLASS archive commit {ev['archive_commit']} != pinned {pin['commit']}"}})
            return
        with tarfile.open(tar) as t:
            t.extractall(work, filter="data")
        src = os.path.join(work, os.listdir(work)[0])
    if not src or not os.path.isdir(src):
        ctx.finish({"data": "not-run", "evidence": {"summary": "set IC_CLASS_TARBALL (v3.4.3 archive) or IC_CLASS_SRC"}})
        return
    patch = os.path.join(ctx.repo, "scripts", "class-g-scale.patch")
    ph = sha256_file(patch)
    if ph != pin["patch_sha256"]:
        ctx.finish({"data": "rejected-input", "evidence": {"summary": f"patch sha256 {ph[:12]} != pinned {pin['patch_sha256'][:12]}"}})
        return
    hy = os.path.isdir(os.path.join(src, "hyrec"))
    r1 = run(["patch", "-p1", "--forward", "-i", patch], cwd=src, timeout=120)
    steps = [("patch", r1)]
    if r1["code"] == 0:
        r2 = run(["make", "-j", str(os.cpu_count() or 2), "class"], cwd=src, timeout=3000)
        steps.append(("make", r2))
        if r2["code"] == 0:
            r3 = run([sys.executable, "-m", "pip", "install", "--no-build-isolation", "--no-deps", "."], cwd=src, timeout=3000)
            steps.append(("pip", r3))
    logp = ctx.log("build", "\n".join(f"### {n} exit={s['code']} {s['seconds']}s\n{s['out'][-3000:]}\n{s['err'][-3000:]}" for n, s in steps))
    ev.update({"hyrec_present": hy, "build_log": logp, "steps": {n: s["code"] for n, s in steps}})
    if any(s["code"] != 0 for _, s in steps):
        ctx.finish({"data": "unreproduced", "evidence": {**ev, "summary": "CLASS did not build from the pinned source: " + ", ".join(f"{n}={s['code']}" for n, s in steps)}})
        return
    out = os.path.join(work, "crosscheck.json")
    r4 = run([sys.executable, os.path.join(ctx.repo, "scripts", "boltzmann-crosscheck.py"), "--out", out], cwd=ctx.repo, timeout=3000)
    ctx.log("crosscheck", (r4["out"] or "") + (r4["err"] or ""))
    if r4["code"] != 0 or not os.path.exists(out):
        ctx.finish({"data": "unreproduced", "evidence": {**ev, "summary": f"boltzmann-crosscheck.py failed (exit {r4['code']})", "stderr_tail": (r4["err"] or "")[-1200:]}})
        return
    new = json.load(open(out))
    old = json.load(open(os.path.join(ctx.repo, "data", "dr2-exact", "boltzmann-crosscheck.json")))
    tol = ctx.tol["class_hyrec"]
    worst = 0.0
    n = 0
    def walk(x, y):
        nonlocal worst, n
        if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool):
            n += 1
            worst = max(worst, abs(x - y) / max(abs(y), 1e-30))
        elif isinstance(x, list) and isinstance(y, list):
            for u, v in zip(x, y):
                walk(u, v)
        elif isinstance(x, dict) and isinstance(y, dict):
            for k in x:
                if k in y:
                    walk(x[k], y[k])
    for part in ("part1_nu0", "part1_summary", "part2_g_scale"):
        walk(new.get(part), old.get(part))
    co = new["part1_summary"]["class_over_camb"]
    sci = max(co[q]["max_abs"] for q in ("z_star", "z_drag", "r_drag", "theta_star"))
    ok = worst <= tol["rebuild_vs_committed_rel"]["value"] and sci < tol["class_over_camb_max_abs"]["value"]
    ev.update({"numbers_compared": n, "max_rel_diff_vs_committed": float(f"{worst:.3e}"), "class_over_camb_max_abs": float(f"{sci:.3e}"), "class_version": new.get("class"), "camb_version": new.get("camb_version")})
    ev["summary"] = f"CLASS v3.4.3 + patch + HyRec rebuilt; {n} numbers vs the committed cross-check: max relative difference {worst:.2e} (tol {tol['rebuild_vs_committed_rel']['value']}); CLASS vs CAMB {sci:.2e} (tol {tol['class_over_camb_max_abs']['value']})"
    ctx.finish({"data": "reproduced" if ok else "unreproduced", "evidence": ev, "versions": {"class": pin["tag"] + " " + pin["commit"][:12]}})
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    guarded(main)
