"""Offline reconstruction of a curated public base and its separate upstream test and solution layers."""
from __future__ import annotations

import concurrent.futures
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import tarfile
import tempfile


def load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


F = load("source")
MAX_FILE = 8_000_000


def relative(name):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or any(ord(x) < 32 for x in name):
        raise ValueError("path")
    return Path(*path.parts)


def extract(r, cache, path, digest):
    archive = F.archive(r, cache, digest)
    size = count = 0
    with tarfile.open(archive, "r:gz") as src:
        for entry in src:
            if not entry.isfile() or entry.size > MAX_FILE:
                continue
            raw = relative(entry.name)
            if raw.parts[0] != r["repo"].split("/")[-1] + "-" + r["base_commit"]:
                raise ValueError("source prefix")
            name = Path(*raw.parts[1:])
            if any(x in (".git", ".github", "node_modules", ".venv") for x in name.parts):
                continue
            if name.parts[0] in ("doc", "docs", "examples", "benchmarks", "asv_bench", "locale"):
                continue
            if name.name in ("AGENTS.md", "CLAUDE.md", ".env") or name.suffix in (".key", ".pem"):
                continue
            size += entry.size
            count += 1
            if size > 250_000_000 or count > 22_000:
                raise ValueError("oversize source")
            dst = path / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            with dst.open("xb") as f:
                data = src.extractfile(entry).read(MAX_FILE + 1)
                if len(data) != entry.size:
                    raise ValueError("member")
                f.write(data)
    if r["repo"] == "pytest-dev/pytest":
        # The generated distribution version is not present in the development checkout.
        v = path / "src/_pytest/_version.py"
        if not v.exists() and v.parent.exists():
            tag = r["version"] + ".0"
            assert re.fullmatch(r"\d+\.\d+\.\d+", tag)
            v.write_text(f"version = __version__ = {tag!r}\nversion_tuple = __version_tuple__ = {tuple(map(int, tag.split('.')))!r}\n")
    return size


def apply(tree, patch):
    names = F.files(patch)
    if not names:
        raise ValueError("no paths")
    for f in names:
        relative(f)
    env = {"PATH": "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "LC_ALL": "C"}
    # A scratch tree outside all checkouts. No hooks, no working-copy git metadata.
    subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "apply", "--whitespace=nowarn", "-"],
                   input=patch.encode(), env=env, cwd=tree, timeout=12, capture_output=True, check=True)
    for name in names:
        p = tree / name
        if p.is_symlink() or (p.exists() and not stat.S_ISREG(p.stat().st_mode)):
            raise ValueError("non-file")


def build(r, cache, digest=None):
    dest = cache / "trees" / r["instance_id"]
    marker = dest / "ready.json"
    if marker.is_file():
        info = json.loads(marker.read_text())
        if not digest or digest == info["sha256"]:
            return info
        raise ValueError("pin")
    dest.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        root = Path(tmp) / "fixture"
        base = root / "base"
        gold = root / "gold"
        base.mkdir(parents=True)
        gold.mkdir()
        pin = digest or F.sha(F.archive(r, cache).read_bytes())
        size = extract(r, cache, base, pin)
        apply(base, r["test_patch"])
        for filename in F.files(r["patch"]):
            if not (base / filename).is_file():
                raise ValueError("missing source")
            p = gold / filename
            p.parent.mkdir(exist_ok=True, parents=True)
            p.write_bytes((base / filename).read_bytes())
        apply(gold, r["patch"])
        info = dict(task=r["instance_id"], sha256=pin, bytes=size)
        (root / "ready.json").write_text(json.dumps(info, sort_keys=True))
        root.rename(dest)
    return info


def prep(r, cache):
    try:
        return build(r, cache)
    except Exception as exc:
        return dict(task=r["instance_id"], error=type(exc).__name__)


if __name__ == "__main__":
    cache = Path(sys.argv[1]).resolve()
    rows = list(F.frame(cache).values())
    lo, hi = map(int, sys.argv[2:4])
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for d in pool.map(lambda r: prep(r, cache), rows[lo:hi]):
            print(d["task"], d.get("error", d.get("bytes")), flush=True)
