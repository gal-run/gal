"""Shared plumbing for the claim adapters (standard library only).

An adapter is run as:  <python> adapters/<name>.py --claim ID --spec FILE --out FILE --root VERIFICATION_DIR [--data-root DIR]
and writes one JSON object to --out:
  {"proof": accepted|rejected|error|not-run|None, "data": reproduced|unreproduced|pending|rejected-input|error|not-run|None,
   "reason": optional (for rejections), "evidence": {...incl. "summary"...}, "versions": {...}, "inputs": {path: sha256}}
It must never turn a failure into a pass: an exception becomes "error", a time-out is "unreproduced" (the CLI sets it).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import time
import traceback


class Ctx:
    def __init__(self) -> None:
        ap = argparse.ArgumentParser()
        ap.add_argument("--claim", required=True)
        ap.add_argument("--spec", required=True)
        ap.add_argument("--out", required=True)
        ap.add_argument("--root", required=True)
        ap.add_argument("--data-root", default=os.environ.get("IC_DATA_ROOT"))
        a = ap.parse_args()
        self.claim = a.claim
        self.spec = json.load(open(a.spec))
        self.out = a.out
        self.root = os.path.abspath(a.root)  # research/imagined-cosmos/verification
        self.repo = os.path.dirname(self.root)  # research/imagined-cosmos
        self.data_root = a.data_root
        self.pins = json.load(open(os.path.join(self.root, "PINS.json")))
        self.tol = json.load(open(os.path.join(self.root, "claims", "tolerances.json")))
        self.logdir = os.path.join(os.path.dirname(os.path.dirname(self.out)), "logs")
        os.makedirs(self.logdir, exist_ok=True)

    def log(self, name: str, text: str) -> str:
        p = os.path.join(self.logdir, f"{self.claim}.{name}.log")
        with open(p, "w", encoding="utf8") as f:
            f.write(text)
        return os.path.relpath(p, self.root)

    def finish(self, result: dict) -> None:
        os.makedirs(os.path.dirname(self.out), exist_ok=True)
        result = {**result, "_nonce": self.spec.get("_nonce")}  # the CLI refuses a result that does not carry this run's nonce
        with open(self.out, "w", encoding="utf8") as f:
            json.dump(result, f, indent=1, ensure_ascii=False, default=str)
            f.write("\n")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd: list[str], cwd: str | None = None, timeout: int | None = None, env: dict | None = None) -> dict:
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
        return {"code": p.returncode, "out": p.stdout, "err": p.stderr, "seconds": round(time.time() - t0, 1), "timeout": False}
    except subprocess.TimeoutExpired as e:
        return {"code": None, "out": (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), "err": (e.stderr or b"").decode() if isinstance(e.stderr, bytes) else (e.stderr or ""), "seconds": round(time.time() - t0, 1), "timeout": True}
    except FileNotFoundError as e:
        return {"code": 127, "out": "", "err": str(e), "seconds": 0.0, "timeout": False, "missing": True}


def which(name: str, env_var: str | None = None) -> str | None:
    if env_var and os.environ.get(env_var):
        return os.environ[env_var]
    return shutil.which(name)


def guarded(main) -> None:
    ctx = Ctx()
    try:
        main(ctx)
    except SystemExit:
        raise
    except Exception:  # an adapter bug is an error verdict, never a pass
        ctx.finish({"proof": "error", "data": "error", "evidence": {"summary": "adapter exception", "traceback": traceback.format_exc()[-3000:]}})
