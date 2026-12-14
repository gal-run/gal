"""Deterministic public issue frame. The upstream evaluation shell field is never used."""

from __future__ import annotations

import collections
import concurrent.futures
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
REV = "78f471bf655a3137b2e8a75af1501690ec009ec3"
SHA = "030cfd7f2a704c4c0226e7f104c725a3b41230b1d3517f9c915ad7ea5be3fa25"
HF = f"https://huggingface.co/datasets/SWE-bench/SWE-bench_Verified/resolve/{REV}/data/test-00000-of-00001.parquet"
REPOS = {
    "django/django": 38, "sympy/sympy": 28, "pytest-dev/pytest": 18,
    "pydata/xarray": 21, "sphinx-doc/sphinx": 26, "psf/requests": 7,
    "pylint-dev/pylint": 6, "pallets/flask": 1, "mwaskom/seaborn": 2,
}
OMIT = re.compile(r"(?i)\b(?:exploit|vulnerability|sql injection|remote code execution|cross.site scripting|cve-\d+|password reset|ssrf|access token|credential theft)\b")


def sha(x):
    return hashlib.sha256(x).hexdigest()


def order(tag):
    return sha(("H002/20261214/" + tag).encode())


def fetch(url, path, digest=None, size=65_000_000):
    if not path.exists():
        path.parent.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            out = Path(tmp) / "download"
            subprocess.run(
                ["curl", "-q", "-fsSL", "--proto", "=https", "--max-time", "65", "--retry", "2",
                 "--max-filesize", str(size), url, "-o", str(out)],
                check=True, capture_output=True, timeout=205,
            )
            if digest and sha(out.read_bytes()) != digest:
                raise ValueError("digest mismatch")
            out.rename(path)
    if path.stat().st_size > size or (digest and sha(path.read_bytes()) != digest):
        raise ValueError("unverified bytes")
    return path


def prepare(cache):
    import duckdb
    path = fetch(HF, cache / "verified.parquet", SHA)
    table = duckdb.read_parquet(str(path))
    rows = [dict(zip(table.columns, row, strict=True)) for row in table.fetchall()]
    assert len(rows) == len({r["instance_id"] for r in rows}) == 500
    (cache / "cases.json").write_text(json.dumps(rows, sort_keys=True))


def files(patch):
    items = re.findall(r"^diff --git a/([^\s]+) b/([^\s]+)$", patch, re.M)
    if not items or any(a != b for a, b in items):
        return []
    return [a for a, _ in items]


def eligible(r):
    src = files(r["patch"])
    if r["repo"] not in REPOS:
        return False
    if not r["FAIL_TO_PASS"] or not r["PASS_TO_PASS"] or not 1 <= len(src) <= 4:
        return False
    if any(not re.fullmatch(r"[\w./-]+\.py", f) or ".." in f or f.startswith("/") or
           re.search(r"(^|/)(tests?|testing|test_[^/]+)(/|$)", f) for f in src):
        return False
    if not files(r["test_patch"]) or set(src).intersection(files(r["test_patch"])):
        return False
    if re.search(r"(?m)^(?:new|deleted) file mode", r["patch"]):
        return False
    if len(r["problem_statement"]) > 7000 or OMIT.search(r["problem_statement"]):
        return False
    if len(r["patch"]) > 11000 or len(r["FAIL_TO_PASS"]) > 32:
        return False
    return True


def frame(cache):
    rows = json.loads((cache / "cases.json").read_text())
    groups = collections.defaultdict(list)
    for r in rows:
        if eligible(r):
            project = r["repo"]
            groups[project].append(r)
    def rank(r):
        return (len(files(r["patch"])) == 1, len(r["FAIL_TO_PASS"]) == 1, order(r["instance_id"]))
    by_project = {repo: sorted(groups[repo], key=rank)[:n] for repo, n in REPOS.items()}
    return {r["instance_id"]: r for k in range(max(REPOS.values()))
            for rs in by_project.values() for r in rs[k:k+1]}


def archive(r, cache, digest=None):
    commit, repo = r["base_commit"], r["repo"]
    assert repo in REPOS and re.fullmatch(r"[a-f0-9]{40}", commit)
    url = f"https://codeload.github.com/{repo}/tar.gz/{commit}"
    target = cache / "sources" / (commit + ".tar.gz")
    return fetch(url, target, digest)


def download(r, cache):
    try:
        f = archive(r, cache)
        with tarfile.open(f) as t:
            assert t.next().name.split("/")[0].endswith(r["base_commit"])
        return r["instance_id"], f.stat().st_size, sha(f.read_bytes())
    except Exception as exc:
        return r["instance_id"], 0, type(exc).__name__


if __name__ == "__main__":
    cache = Path(sys.argv[2]).resolve()
    if sys.argv[1] == "prepare":
        prepare(cache)
    elif sys.argv[1] == "get":
        current = list(frame(cache).values())
        start = int(sys.argv[3]) if len(sys.argv) > 3 else 0
        stop = int(sys.argv[4]) if len(sys.argv) > 4 else len(current)
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            for row in pool.map(lambda r: download(r, cache), current[start:stop]):
                print(*row, flush=True)
    else:
        raise SystemExit("expected prepare CACHE or get CACHE [START [STOP]]")
