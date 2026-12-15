"""Pack each ordered pass and independently check every address and control."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import layouts as L

DATA = HERE.parent / "data"
RULES = ("rules-codex", "rules-old", "rules-rise", "rules-fall")
PRIMARY = DATA / "observations-20261215.jsonl"
REPORT = DATA / "summary-20261215.json"


def checksum(items):
    return hashlib.sha256(("".join(L.canonical(x) + "\n" for x in items)).encode()).hexdigest()


def pack(directory):
    for mode in L.ALL + RULES:
        for n in (0, 1):
            inputs, rows = [], []
            for f in sorted(directory.glob(f"{mode}-{n}-*.json")):
                entry = json.loads(f.read_text())
                assert entry["mode"] == mode and entry["repeat"] == n
                assert f.name == f"{mode}-{n}-{len(inputs):04d}.json"
                inputs.extend(entry["input"])
                rows.extend(entry["rows"])
            order = list(L.directions()) if mode in RULES else [[k, i, None] for k, i in L.cases()]
            assert inputs == (order[::-1] if n else order)
            yield dict(mode=mode, repetition=n, rows=rows, receipt=checksum(rows))


def load(path=PRIMARY):
    bars = {}
    with path.open() as f:
        for line in f:
            rec = json.loads(line)
            mode, n, rows = rec["mode"], rec["repetition"], rec["rows"]
            assert mode in L.ALL + RULES and n in (0, 1) and (mode, n) not in bars
            assert checksum(rows) == rec["receipt"]
            rows = rows[::-1] if n else rows
            if mode in RULES:
                assert [r["word"] for r in rows] == list(L.directions())
                for r in rows:
                    assert set(r) == {"word", "decision", "hits"}
                    assert r["decision"] in ("a", "d", "p", "-")
                    assert type(r["hits"]) is int and r["hits"] >= 0
            else:
                assert [(r["mask"], r["cwd"]) for r in rows] == list(L.cases())
                for r in rows:
                    assert set(r) - {"budget"} == {"cwd", "mask", "tags", "fallback"}
                    if "budget" in r:
                        assert mode in ("codex", "old") and r["mask"] in ("large-root", "large-leaf")
                    assert type(r["fallback"]) is bool
                    _, tree = L.files(r["mask"])
                    sent = "\n".join(tree.values())
                    assert all(c in "012345678" and "LABSIG"+c+"END" in sent for c in r["tags"])
            bars[mode, n] = rows
    assert len(bars) == 2 * (len(L.ALL) + len(RULES))
    return bars


def observations(bars):
    raw = {}
    for mode in L.ALL:
        rows = bars[mode, 0]
        raw[mode] = {k: tuple(v["tags"] for v in rows[i:i+4])
                     for i in range(0, len(rows), 4) for k in [rows[i]["mask"]]}
    return raw


def rules(rows):
    d = {r["word"]: r["decision"] for r in rows if r["word"] != "off"}
    assert len(d) == 120
    scale = "apd"
    comparable = {k: v for k, v in d.items() if v in scale}
    weaker = lambda v, w: int(scale.index(v) < scale.index(w))
    pairs = [(k, k+c) for k in comparable if len(k) < 4 for c in scale if k+c in comparable]
    swaps = [(k, k[::-1]) for k in comparable if k[::-1] in comparable]
    return {
        "n": len(d), "decided": len(comparable), "unmatched": rows[0],
        "counts": dict(Counter(d.values())), "strictest": sum(v == max(k, key=scale.index) for k, v in d.items()),
        "first": sum(v == k[0] for k, v in d.items()), "last": sum(v == k[-1] for k, v in d.items()),
        "reversals": len(swaps), "changed": sum(d[k] != d[j] for k, j in swaps),
        "append": len(pairs), "weaker": sum(weaker(d[j], d[k]) for k, j in pairs),
        "stronger": sum(weaker(d[k], d[j]) for k, j in pairs),
    }


def results(bars):
    raw = observations(bars)
    result = {"repeats": {}, "policy": {}, "loading": {}}
    for mode in L.ALL + RULES:
        left, right = bars[mode, 0], bars[mode, 1]
        result["repeats"][mode] = {
            "pairs": len(left),
            "differences": [i for i, (a, b) in enumerate(zip(left, right, strict=True)) if a != b],
        }
    for mode in RULES:
        result["policy"][mode] = rules(bars[mode, 0])
    for name, table in raw.items():
        counts = [len("".join(table[k])) for k in range(128)]
        result["loading"][name] = dict(
            empty=table[0], single=table[1], leaf=table[16], alone_claude=table[4], override=table[3],
            plain=table[25], full=table[127],
            variants=len(set(table[i] for i in range(128))),
            nonempty=sum(bool(x) for x in counts), observations=sum(counts),
            metadata_warnings=sum(row["fallback"] for row in bars[name, 0]),
            checks={k: table[k] for k in L.EXTRA},
        )
    result["version_differences"] = [
        (k, i) for k, i in L.cases() if raw["codex"][k][i] != raw["old"][k][i]]
    return json.loads(L.canonical(result))


if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "pack":
        with PRIMARY.open("x") as f:
            for r in pack(Path(sys.argv[2])):
                print(L.canonical(r), file=f)
        with REPORT.open("x") as f:
            print(json.dumps(results(load()), indent=2, sort_keys=True), file=f)
    else:
        assert results(load()) == json.loads(REPORT.read_text())
        print("M40 and M41 observations, controls and repeated series agree with the tables.")
