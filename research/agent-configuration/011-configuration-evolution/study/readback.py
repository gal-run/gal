"""Optional second data path using GitHub's contents API at every revision, without storing text."""
import argparse
import base64
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import history as H

OUTPUT = H.DATA/"readback-20261215.jsonl"


def get(path):
    for attempt in range(4):
        response = subprocess.run(["gh", "api", "-X", "GET", path], capture_output=True, timeout=150)
        if response.returncode == 0:
            return json.loads(response.stdout)
        if b"HTTP 404" in response.stderr:
            return None
        time.sleep(2**attempt)
    raise RuntimeError("unavailable readback")


def from_body(data):
    if data is None:
        return None
    return sorted(t for line in data.decode(errors="replace").splitlines() if (t := line.strip()))


def overlap(a, b):
    if a is None or b is None:
        return None
    left = right = common = 0
    while left < len(a) and right < len(b):
        u, v = a[left], b[right]
        left += u <= v
        right += u >= v
        common += u == v
    return common


def independent_tree(tree):
    found = {}
    for file in tree:
        if file["mode"] not in ("100644", "100755"):
            continue
        parent, _, name = file["path"].rpartition("/")
        if name in H.NAMES:
            found.setdefault(parent, {})[name] = file["size"]
    places = sorted(found, key=lambda path: path or ".")
    result = []
    for name in places:
        # Deliberately use a prefix scan rather than the original parent traversal.
        parents = [p for p in places if p != name and (not p or name.startswith(p+"/"))]
        parent = places.index(max(parents, key=len)) if parents else None
        result.append([parent] + [found[name].get(key) for key in H.NAMES])
    return result


def git_object(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()


def check(row, raw=None):
    root = f'repos/{row["repository"]}'
    name = row["family"]
    anchor = row["anchor"]
    if raw is None:
        seq = get(f"{root}/commits?sha={anchor}&per_page=20&path={name}")
        assert [s["sha"] for s in seq] == [s["rev"] for s in row["states"][::-1]]
        tree = get(f"{root}/git/trees/{anchor}?recursive=1")
        if tree["truncated"]:
            assert row["tree"] == "truncated"
        else:
            assert row["tree"] == "complete" and independent_tree(tree["tree"]) == row["dirs"]
    start = prior = None
    good = missing = 0
    reread = []
    for j, state in enumerate(row["states"]):
        rev = state["rev"]
        if raw is None:
            data = get(f"{root}/contents/{name}?ref={rev}")
            if data is not None:
                assert data["type"] == "file" and data["encoding"] == "base64"
                oid = data["sha"]
                assert re.fullmatch("[a-f0-9]{40}", oid)
                data = base64.b64decode(data["content"])
                if git_object(data) != oid:
                    # A contents response can recode non-UTF-8 data. Never silently accept that.
                    obj = get(f"{root}/git/blobs/{oid}")
                    source = base64.b64decode(obj["content"])
                    assert git_object(source) == oid
                    if "reference_bytes" in state:
                        # For links the identifier can refer to the path object, while the API
                        # returns the associated document. Never follow a local or external link.
                        assert len(source) == state["reference_bytes"] and source != data
                    else:
                        data = source
                    reread.append(j)

        else:
            path = raw/(rev+".contents")
            if not path.exists():
                path = raw/(rev+".blob")
            data = path.read_bytes() if path.exists() else None
        current = from_body(data)
        if j == 0:
            start = current
        if data is None:
            assert "digest" not in state
            missing += 1
        else:
            assert len(data) == state["bytes"] and hashlib.sha256(data).hexdigest() == state["digest"]
            assert state["lines"] == len(current)
            assert state["initial"] == overlap(current, start) and state["prior"] == overlap(prior, current)
            good += 1
        prior = current
    return dict(index=row["index"], available=good, missing=missing, blob_reads=reread,
                record_sha256=hashlib.sha256(H.canon(row).encode()).hexdigest())


def main(args):
    assert __debug__
    os.umask(0o077)
    rows = list(map(json.loads, H.PATHS.read_text().splitlines()))
    results = []
    if args.fetch:
        args.fetch.mkdir(mode=0o700, exist_ok=True, parents=True)
    for i, (row, f) in enumerate(zip(rows, H.frame(), strict=True)):
        H.validate(row, i, f)
        if args.fetch:
            target = args.fetch/f"{i:03d}.json"
            if not target.exists():
                result = check(row)
                with target.open("x") as out:
                    print(H.canon(result), file=out)
            results.append(H.read(target))
        elif args.original:
            results.append(check(row, args.original/f"{i:03d}"))
        else:
            good = sum("digest" in s for s in row["states"])
            results.append(dict(index=i, available=good, missing=len(row["states"])-good,
                                record_sha256=H.sha(H.canon(row).encode())))
        if args.fetch:
            print(i+1, "windows checked", flush=True)
    if args.fetch and not OUTPUT.exists():
        with OUTPUT.open("x") as out:
            for r in results:
                print(H.canon(r), file=out)
    if not args.original or OUTPUT.exists():
        receipts = list(map(json.loads, OUTPUT.read_text().splitlines()))
        for r, t, row in zip(results, receipts, rows, strict=True):
            if args.fetch:
                assert r == t
            indices = t.pop("blob_reads")
            assert indices == sorted(set(indices))
            assert all(0 <= i < len(row["states"]) and "digest" in row["states"][i] for i in indices)
            r.pop("blob_reads", None)
            assert r == t
    print("Matched", len(results), "window commitments and", sum(r["available"] for r in results), "snapshots.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--fetch", type=Path)
    source.add_argument("--original", type=Path)
    main(parser.parse_args())
