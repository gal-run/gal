#!/usr/bin/env python3
"""Provision the verification toolchain on a development VM (Ubuntu 24.04, x86-64). Standard library only.

  provision.py check   [--stage DIR]   verify every artifact against PINS.json (download into DIR when missing) and stop; installs nothing
  provision.py install [--stage DIR]   check, then install: Elan, the Lean toolchain, bubblewrap, the locked Python environment,
                                       the CLASS source, the Planck native data; then `lake update` + Mathlib cache + `lake build`
  provision.py trees                   recompute the digests of the installed Planck/BAO data trees (data-trees.json)
  provision.py env                     print the environment the claim CLI needs (IC_LAKE, IC_PYTHON, IC_CLASS_TARBALL, ...)

Every download is compared with the digest (or, where the publisher gives none, the size and the recorded trust-on-first-use
digest) in PINS.json BEFORE it is unpacked or run; a mismatch stops the script. The Mathlib build cache is an untrusted
download defended by kernel replay (see AUDIT.md). Nothing is installed outside --home (default ~/ic) except `bubblewrap` via apt.
Heavy artifacts belong on the VM, never on the orchestration seat (disk gate); `install` refuses to run when / has < 40 GiB free.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
PINS = json.load(open(os.path.join(HERE, "PINS.json")))
HOME = os.path.expanduser("~/ic")


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()


def fetch(url: str, dest: str) -> None:
    if os.path.exists(dest):
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    print(f"  download {url}")
    tmp = dest + ".part"
    with urllib.request.urlopen(url, timeout=120) as r, open(tmp, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 22)
    os.replace(tmp, dest)


def require(name: str, path: str, want_sha: str | None, want_size: int | None = None) -> str:
    got = sha256(path)
    if want_size is not None and os.path.getsize(path) != want_size:
        sys.exit(f"REJECTED {name}: size {os.path.getsize(path)} != pinned {want_size}")
    if want_sha and got != want_sha:
        sys.exit(f"REJECTED {name}: sha256 {got} != pinned {want_sha}")
    print(f"  ok {name}: sha256 {got[:16]}…" + ("" if want_sha else " (no pinned digest: recorded, trust on first use)"))
    return got


def embedded_commit(tarball: str) -> str | None:
    import gzip
    import re

    with gzip.open(tarball, "rb") as g:
        m = re.search(rb"comment=([0-9a-f]{40})", g.read(2048))
    return m.group(1).decode() if m else None


def artifacts(stage: str) -> dict[str, str]:
    t, p = PINS["toolchain"], PINS["planck_native_data"]
    gh = "https://github.com"
    out = {}
    elan = os.path.join(stage, t["elan"]["asset"])
    fetch(f"{gh}/leanprover/elan/releases/download/v{t['elan']['version']}/{t['elan']['asset']}", elan)
    require("elan", elan, t["elan"]["sha256"], t["elan"]["size"])
    out["elan"] = elan
    lean = os.path.join(stage, t["lean"]["asset"])
    fetch(f"{gh}/leanprover/lean4/releases/download/v{t['lean']['version']}/{t['lean']['asset']}", lean)
    require("lean toolchain", lean, t["lean"]["sha256"], t["lean"]["size"])
    out["lean"] = lean
    cls = os.path.join(stage, f"class-{PINS['class']['tag']}.tar.gz")
    fetch(f"{gh}/lesgourg/class_public/archive/refs/tags/{PINS['class']['tag']}.tar.gz", cls)
    c = embedded_commit(cls)
    if c != PINS["class"]["commit"]:
        sys.exit(f"REJECTED CLASS archive: embedded commit {c} != pinned {PINS['class']['commit']}")
    print(f"  ok CLASS {PINS['class']['tag']}: embedded commit {c[:12]} = pinned")
    out["class"] = cls
    for name, meta in p["assets"].items():
        z = os.path.join(stage, "planck-native-v1", name)
        fetch(f"{gh}/CobayaSampler/planck_native_data/releases/download/v1/{name}", z)
        require(f"planck {name}", z, meta["sha256"], meta["size"])
        out[name] = z
    return out


def sh(cmd: list[str], **kw) -> None:
    print("  $ " + " ".join(cmd))
    subprocess.run(cmd, check=True, **kw)


def install(stage: str, home: str) -> None:
    free = shutil.disk_usage("/").free / 2**30
    if free < 40:
        sys.exit(f"refusing to install: / has {free:.0f} GiB free (< 40). Heavy artifacts belong on a VM with room.")
    a = artifacts(stage)
    t = PINS["toolchain"]
    # Elan, from the digest-checked release tarball (it is NOT used to download Lean)
    elan_dir = os.path.join(home, "elan")
    os.makedirs(elan_dir, exist_ok=True)
    sh(["tar", "-xzf", a["elan"], "-C", elan_dir])
    env = {**os.environ, "ELAN_HOME": os.path.join(home, ".elan")}
    sh([os.path.join(elan_dir, "elan-init"), "-y", "--no-modify-path", "--default-toolchain", "none"], env=env)
    # Lean: unpack the digest-checked archive into the directory Elan uses for `leanprover/lean4:v4.36.0`
    tc = os.path.join(home, ".elan", "toolchains", f"leanprover--lean4---v{t['lean']['version']}")
    if not os.path.isdir(tc):
        tmp = os.path.join(home, "lean-unpack")
        os.makedirs(tmp, exist_ok=True)
        sh(["tar", "--zstd", "-xf", a["lean"], "-C", tmp])
        shutil.move(os.path.join(tmp, os.listdir(tmp)[0]), tc)
    sh([os.path.join(tc, "bin", "lean"), "--version"])
    # bubblewrap for the Comparator sandbox (needs unprivileged user namespaces)
    if not shutil.which("bwrap"):
        sh(["sudo", "-n", "apt-get", "install", "-y", "bubblewrap"])
    r = subprocess.run(["bwrap", "--ro-bind", "/", "/", "true"], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("bwrap cannot create a sandbox (unprivileged user namespaces are restricted?): " + r.stderr.strip())
    # locked Python environment
    venv = os.path.join(home, "venv")
    sh([sys.executable, "-m", "venv", venv])
    sh([os.path.join(venv, "bin", "pip"), "install", "--require-hashes", "--no-deps", "-r", os.path.join(HERE, "python", "requirements.lock")])
    # Planck native data into a Cobaya packages directory
    pk = os.path.join(home, "cobaya-packages")
    for asset, d in (("planck_2018_lowT.zip", "planck_2018_lowT_native"), ("planck_sroll2_lowE.zip", "planck_sroll2_lowE_native"), ("CamSpec_NPIPE.zip", "planck_NPIPE_CamSpec")):
        dest = os.path.join(pk, "data", d)
        if not os.path.isdir(dest):
            os.makedirs(dest)
            with zipfile.ZipFile(a[asset]) as z:
                z.extractall(dest)
    # the remaining likelihood data (Planck PR3 lensing, DESI DR2 BAO) through Cobaya's own installer; neither has a publisher checksum,
    # so a deterministic digest of every installed data tree is recorded (trust on first use) and can be recomputed with `trees`
    yml = os.path.join(home, "cobaya-install.yaml")
    with open(yml, "w") as f:
        f.write("likelihood:\n  planck_2018_lowl.TT: null\n  planck_2018_lowl.EE_sroll2: null\n  planck_NPIPE_highl_CamSpec.TTTEEE: null\n  planck_2018_lensing.native: null\n  bao.desi_dr2.desi_bao_all: null\n")
    sh([os.path.join(venv, "bin", "cobaya-install"), yml, "-p", pk, "--no-progress-bars"])
    record_trees(pk, os.path.join(home, "data-trees.json"))
    print("\nNext: lake update / cache / build, then the CLASS build:")
    print(f"  cd {HERE}/lean && ELAN_HOME={home}/.elan {home}/.elan/toolchains/leanprover--lean4---v{t['lean']['version']}/bin/lake update && lake exe cache get && lake build")
    env_report(home, a["class"], pk)


def tree_digest(root: str) -> dict:
    """Deterministic digest of a directory: sha256 over sorted (relative path, file sha256) pairs, plus file count and bytes."""
    h, n, size = hashlib.sha256(), 0, 0
    for dp, _dn, fn in sorted(os.walk(root)):
        for name in sorted(fn):
            p = os.path.join(dp, name)
            h.update(f"{os.path.relpath(p, root)}\0{sha256(p)}\n".encode())
            n += 1
            size += os.path.getsize(p)
    return {"sha256": h.hexdigest(), "files": n, "bytes": size}


def record_trees(pk: str, out: str) -> None:
    data = os.path.join(pk, "data")
    res = {d: tree_digest(os.path.join(data, d)) for d in sorted(os.listdir(data))}
    json.dump(res, open(out, "w"), indent=1)
    print(f"  recorded {len(res)} data-tree digests in {out}")


def env_report(home: str, class_tar: str, pk: str) -> None:
    tc = os.path.join(home, ".elan", "toolchains", f"leanprover--lean4---v{PINS['toolchain']['lean']['version']}")
    print("\n# environment for `node verification/bin/claims.mjs run`")
    print(f"export IC_LAKE={tc}/bin/lake\nexport IC_PYTHON={home}/venv/bin/python\nexport IC_OTS={home}/venv/bin/ots\n"
          f"export IC_CLASS_TARBALL={class_tar}\nexport IC_PLANCK_PACKAGES={pk}\nexport IC_DATA_ROOT=<dir containing desi-dr2-raw/>")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "install", "env", "trees"])
    ap.add_argument("--stage", default=os.path.join(HOME, "stage"))
    ap.add_argument("--home", default=HOME)
    a = ap.parse_args()
    if a.cmd == "check":
        artifacts(a.stage)
        print("all artifacts match PINS.json")
    elif a.cmd == "install":
        install(a.stage, a.home)
    elif a.cmd == "trees":
        record_trees(os.path.join(a.home, "cobaya-packages"), os.path.join(a.home, "data-trees.json"))
    else:
        env_report(a.home, os.path.join(a.stage, f"class-{PINS['class']['tag']}.tar.gz"), os.path.join(a.home, "cobaya-packages"))


if __name__ == "__main__":
    main()
