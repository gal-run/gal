#!/usr/bin/env python3
"""Data verdict: run an existing zero-dependency Node eval unchanged and count PASS/FAIL lines.

spec: {"script": "eval/eval.mjs"} (in the checkout) or {"script_from_git": "<commit>:<path>"} (extracted and run as-is),
      "min_pass", optional "exact_pass", optional "needs_tsc" (eval-exact.mjs compiles the TypeScript engine with the
      TypeScript pinned in package-lock.json; if it is not installed the verdict is `not-run`, never a pass).
"""
from __future__ import annotations

import os
import re
import tempfile

from _common import guarded, run, which


def main(ctx) -> None:
    node = which("node", "IC_NODE")
    if not node:
        ctx.finish({"data": "error", "evidence": {"summary": "node not found"}})
        return
    cwd = ctx.repo
    script = ctx.spec.get("script")
    if ctx.spec.get("script_from_git"):
        r = run(["git", "-C", ctx.repo, "show", ctx.spec["script_from_git"]], timeout=60)
        if r["code"] != 0:
            ctx.finish({"data": "error", "evidence": {"summary": f"cannot read {ctx.spec['script_from_git']}: {r['err'].strip()[:200]}"}})
            return
        tmp = tempfile.mkdtemp(prefix="ic-eval-")
        script = os.path.join(tmp, "eval.mjs")
        open(script, "w", encoding="utf8").write(r["out"])
        cwd = tmp
    if ctx.spec.get("needs_tsc") and not os.path.exists(os.path.join(ctx.repo, "node_modules", ".bin", "tsc")):
        ctx.finish({"data": "not-run", "evidence": {"summary": "TypeScript is not installed in research/imagined-cosmos/node_modules (npm ci --ignore-scripts, integrity from package-lock.json)"}})
        return
    r = run([node, script if os.path.isabs(script) else os.path.join(ctx.repo, script)], cwd=cwd, timeout=int(ctx.spec.get("timeout_s", 800)))
    out = r["out"] + "\n" + r["err"]
    logp = ctx.log("eval", out)
    npass = len(re.findall(r"^PASS", out, re.M))
    nfail = len(re.findall(r"^FAIL", out, re.M))
    ev = {"script": ctx.spec.get("script") or ctx.spec.get("script_from_git"), "exit": r["code"], "pass": npass, "fail": nfail, "log": logp, "node": (run([node, "--version"])["out"] or "").strip()}
    exact = ctx.spec.get("exact_pass")
    ok = r["code"] == 0 and nfail == 0 and npass >= ctx.spec.get("min_pass", 1) and (exact is None or npass == exact)
    ev["summary"] = f"{npass} PASS, {nfail} FAIL, exit {r['code']}" + (f" (pinned count {exact})" if exact else "")
    ctx.finish({"data": "reproduced" if ok else "unreproduced", "evidence": ev, "versions": {"node": ev["node"]}})


if __name__ == "__main__":
    guarded(main)
