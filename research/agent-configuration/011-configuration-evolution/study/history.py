"""M47. Public history fetch is opt-in. All analysis can run on the compact path records."""
from collections import Counter
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import time
from urllib.request import urlopen
from urllib.error import HTTPError, URLError

HERE = Path(__file__).resolve().parent
FRAME = HERE.parents[1]/"E003-what-are-the-use-cases"/"data"/"rules-sample-20261214.json"
NAMES = ("AGENTS.md", "CLAUDE.md", "AGENTS.override.md")
DATA = HERE.parent / "data"
PATHS = DATA / "history-20261215.jsonl"
REPORT = DATA / "summary-20261215.json"
LIMIT = 32768
SHA = re.compile("[0-9a-f]{40}")


def canon(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=True, separators=(",", ":"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def frame():
    items = [f for f in json.loads(FRAME.read_text())["files"] if f["kind"] in NAMES[:2]]
    assert Counter(f["kind"] for f in items) == Counter({n: 50 for n in NAMES[:2]})
    for f in items:
        assert f["path"] == f["kind"] and SHA.fullmatch(f["commit"])
        assert re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", f["repository"])
    return items


def api(path):
    for attempt in range(4):
        p = subprocess.run(["gh", "api", "-X", "GET", path], capture_output=True, timeout=100)
        if p.returncode == 0:
            return json.loads(p.stdout)
        if re.search(b"HTTP (404|409|410|451)", p.stderr+p.stdout):
            return None
        time.sleep(2 + 3*attempt)
    raise RuntimeError("unable to retrieve a pinned API response")


def blob(f, commit, store):
    assert SHA.fullmatch(commit)
    target = store / (commit + ".blob")
    if target.exists():
        return target.read_bytes()
    url = f'https://raw.githubusercontent.com/{f["repository"]}/{commit}/{f["path"]}'
    for attempt in range(4):
        try:
            with urlopen(url, timeout=35) as response:
                data = response.read()
            with target.open("xb") as out:
                out.write(data)
            return data
        except HTTPError as e:
            if e.code in (404, 410, 451):
                return None
        except (OSError, URLError):
            pass
        time.sleep(2 + 3*attempt)
    raise RuntimeError("unable to retrieve a pinned blob")


def resolve(f, commit, store):
    """Keep path bytes apart from the text E003 read through the contents API."""
    raw = blob(f, commit, store)
    if raw is None:
        return None, None
    # Git links store a single path. Compare short single-line blobs with the public
    # contents representation, including short ordinary files. Never follow a local link.
    if len(raw) > 4096 or b"\n" in raw:
        return raw, None
    target = store / (commit + ".contents")
    if not target.exists():
        meta = api(f'repos/{f["repository"]}/contents/{f["path"]}?ref={commit}')
        if meta is None or meta.get("type") != "file" or meta.get("encoding") != "base64":
            return None, None
        with target.open("xb") as out:
            out.write(base64.b64decode(meta["content"]))
    body = target.read_bytes()
    if body == raw:
        return raw, None
    return body, len(raw)


def compact_tree(entries):
    # Replace directory names with within-tree ordinal indices. Preserve parent links.
    sizes = {}
    for v in entries:
        p = PurePosixPath(v["path"])
        if v["type"] == "blob" and v["mode"] in ("100644", "100755") and p.name in NAMES:
            sizes.setdefault(p.parent, [None]*3)[NAMES.index(p.name)] = v["size"]
    paths = sorted(sizes, key=lambda p: p.as_posix())
    ids = {p: i for i, p in enumerate(paths)}
    items = []
    for p in paths:
        parent = next((ids[t] for t in p.parents if t in ids), None)
        items.append([parent, *sizes[p]])
    return items


def structure(items):
    if items is None:
        return None
    chains = []
    on = []
    for i, (parent, size, _, _) in enumerate(items):
        assert parent is None or 0 <= parent < i
        length, total = (0, 0) if parent is None else chains[parent]
        if size is not None:
            length += 1
            total += size
            on.append((length, total, -i))
        chains.append((length, total))
    length, total, rev = max(on, default=(0, 0, 0))
    return dict(counts=[sum(row[j] is not None for row in items) for j in (1, 2, 3)],
                collisions=sum(sum(x is not None for x in row[1:]) > 1 for row in items),
                nested=sum(d >= 2 for d, b, i in on), over=sum(b > LIMIT for d, b, i in on),
                depth=length, bytes=total, position=-rev if on else None)


def read(path):
    return json.loads(path.read_text())


def lines(data):
    return Counter(x.strip() for x in data.decode("utf-8", errors="replace").splitlines() if x.strip())


def gather(i, f, cache):
    store = cache / f"{i:03d}"
    store.mkdir(exist_ok=True, parents=True)
    digest = store / "record.json"
    if digest.exists():
        return read(digest)
    base = f'repos/{f["repository"]}'
    anchor = f["commit"]
    latest, alias = resolve(f, anchor, store)
    if latest is not None:
        assert sha(latest) == f["sha256"]
    selection = store / "window.json"
    if not selection.exists():
        if latest is not None:
            # A public raw response is required before requesting any commit history.
            listing = api(f'{base}/commits?path={f["path"]}&sha={anchor}&per_page=20')
            history = [x["sha"] for x in reversed(listing)] if listing else []
            tree = api(f"{base}/git/trees/{anchor}?recursive=1")
            status = "missing" if tree is None else "truncated" if tree["truncated"] else "complete"
            dirs = compact_tree(tree["tree"]) if status == "complete" else None
            if status == "complete":
                match = next(x for x in tree["tree"] if x["path"] == f["path"])
                assert (match["mode"] == "120000") == (alias is not None)
        else:
            history, status, dirs = [], "missing", None
        with selection.open("x") as out:
            print(canon(dict(history=history, tree=status, dirs=dirs)), file=out)
    window = read(selection)
    chosen = window["history"]
    assert len(chosen) == len(set(chosen)) <= 20
    assert not chosen or chosen[-1] == anchor
    with ThreadPoolExecutor(max_workers=3) as pool:
        bodies = list(pool.map(lambda c: resolve(f, c, store), chosen))
    states = []
    first, prior = None, None
    for j, (commit, (body, alias)) in enumerate(zip(chosen, bodies, strict=True)):
        row = {"rev": commit}
        if alias is not None:
            row["reference_bytes"] = alias
        current = lines(body) if body is not None else None
        if j == 0:
            first = current
        if current is not None:
            row.update(bytes=len(body), digest=sha(body), lines=current.total(),
                       initial=None if first is None else (current & first).total(),
                       prior=None if prior is None else (current & prior).total())
        prior = current
        states.append(row)
    result = dict(index=i, repository=f["repository"], family=f["kind"], anchor=anchor, states=states,
                  tree=window["tree"], dirs=window["dirs"])
    validate(result, i, f)
    with digest.open("x") as out:
        print(canon(result), file=out)
    return result


def validate(row, i, f):
    assert (row["index"], row["repository"], row["family"], row["anchor"]) == (
        i, f["repository"], f["kind"], f["commit"])
    seq = row["states"]
    assert len(seq) == len(set(v["rev"] for v in seq)) <= 20
    if seq:
        assert seq[-1]["digest"] == f["sha256"] and seq[-1]["rev"] == f["commit"]
    for j, s in enumerate(seq):
        assert SHA.fullmatch(s["rev"])
        if "bytes" not in s:
            assert set(s) == {"rev"}
            continue
        assert re.fullmatch("[a-f0-9]{64}", s["digest"])
        assert 0 <= s["lines"] <= s["bytes"]
        for key, q in (("initial", 0), ("prior", j-1)):
            if q < 0 or "bytes" not in seq[q]:
                assert s[key] is None
            else:
                assert 0 <= s[key] <= min(s["lines"], seq[q]["lines"])
    assert row["tree"] in ("complete", "missing", "truncated")
    assert (row["tree"] == "complete") == (row["dirs"] is not None)
    if row["dirs"] is not None:
        dirs = row["dirs"]
        if dirs:
            assert dirs[0][0] is None
        if seq and "reference_bytes" not in seq[-1]:
            assert dirs[0][1+NAMES.index(f["kind"])] == seq[-1]["bytes"]
        for d in dirs:
            assert all(v is None or (type(v) is int and v >= 0) for v in d[1:])
        structure(dirs)


def fetch(cache):
    if not __debug__:
        raise ValueError("assertions required")
    os.umask(0o077)
    for i, f in enumerate(frame()):
        row = gather(i, f, cache)
        print(i+1, row["family"], len(row["states"]), row["tree"], flush=True)


if __name__ == "__main__" and sys.argv[1:2] == ["fetch"]:
    fetch(Path(sys.argv[2]).resolve())
