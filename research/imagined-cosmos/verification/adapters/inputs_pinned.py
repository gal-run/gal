#!/usr/bin/env python3
"""Data verdict: every real published input matches its pinned SHA-256. A missing or changed input is `rejected-input`.

Data root layout (either works): <root>/desi-dr2-raw/<rel> or <root>/<rel>, rel as in PINS.json raw_inputs.
spec.mutate (controls): "remove" or "flip-byte" with spec.target: the check is run on a temporary overlay in which exactly
that one file is absent / differs by one byte, so the control exercises the real file-system path.
"""
from __future__ import annotations

import os
import shutil
import tempfile

from _common import guarded, sha256_file


def locate(root: str, rel: str):
    for base in (os.path.join(root, "desi-dr2-raw"), root):
        p = os.path.join(base, rel)
        if os.path.isfile(p):
            return p
    return None


def verify(root: str, pins: dict) -> tuple[dict, list[str], list[str]]:
    seen, missing, changed = {}, [], []
    for rel, meta in pins.items():
        p = locate(root, rel)
        if p is None:
            missing.append(rel)
            continue
        h = sha256_file(p)
        seen[rel] = h
        if h != meta["sha256"] or os.path.getsize(p) != meta["size"]:
            changed.append(rel)
    return seen, missing, changed


def main(ctx) -> None:
    pins = ctx.pins["raw_inputs"]
    root = ctx.data_root
    mutate, target = ctx.spec.get("mutate"), ctx.spec.get("target")
    if not root or not os.path.isdir(root):
        # For the claim itself an absent root means the inputs are missing (rejected). For a mutation control it means the
        # control was not exercised: that is an ERROR, never a rejection (a rejection must be caused by the named mutation).
        why = "no data root (omitted)" if not root else f"data root {root!r} is not a directory"
        ctx.finish({"data": "error" if mutate else "rejected-input", "evidence": {"summary": (f"control not exercised: {why}" if mutate else f"{why}: set --data-root or IC_DATA_ROOT to the directory holding the raw inputs"), "baseline_ok": False}})
        return
    tmp = None
    if mutate:
        # acceptance control FIRST: the unmutated data root must verify, otherwise a rejection proves nothing
        _seen, b_missing, b_changed = verify(root, pins)
        if b_missing or b_changed:
            ctx.finish({"data": "error", "evidence": {"summary": f"control not exercised: the unmutated baseline is not valid (missing {b_missing}, changed {b_changed})", "baseline_ok": False}})
            return
        tmp = tempfile.mkdtemp(prefix="ic-inputs-")
        for rel in pins:
            src = locate(root, rel)
            if src is None:
                continue
            dst = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if rel == target and mutate == "remove":
                continue
            if rel == target and mutate == "flip-byte":
                b = bytearray(open(src, "rb").read())
                b[len(b) // 2] ^= 0x01
                open(dst, "wb").write(bytes(b))
            else:
                os.symlink(src, dst)
        root = tmp
    seen, missing, changed = verify(root, pins)
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)
    ok = not missing and not changed
    if mutate:
        # the rejection must be caused by exactly the named mutation and nothing else
        want_missing, want_changed = ([target], []) if mutate == "remove" else ([], [target])
        exact = missing == want_missing and changed == want_changed
        ctx.finish({"data": "rejected-input" if exact else "error", "evidence": {"summary": (f"baseline valid ({len(pins)}/{len(pins)}); after '{mutate} {target}' exactly that input is rejected" if exact else f"mutation '{mutate} {target}' did not produce exactly the expected rejection (missing {missing}, changed {changed})"), "baseline_ok": True, "missing": missing, "changed": changed, "mutation": f"{mutate} {target}"}, "inputs": seen})
        return
    summary = f"{len(seen) - len(changed)}/{len(pins)} inputs match their pinned SHA-256" if ok else f"missing: {missing}; changed: {changed}"
    ctx.finish({"data": "reproduced" if ok else "rejected-input", "evidence": {"summary": summary, "missing": missing, "changed": changed, "mutation": mutate and f"{mutate} {target}"}, "inputs": seen})


if __name__ == "__main__":
    guarded(main)
