"""A second calculation by exhaustive assignment of every original label, including omissions."""
from itertools import permutations, combinations, product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT.parent / "008-behavioral-conformance" / "data"
A = ("codex", "pi", "kimi", "vibe", "openhands", "gemini")
ORDER = "apd"


def read():
    rows = [json.loads(line) for line in (D / "observations-20261215.jsonl").open()]
    table = {}
    for run in rows:
        name = run["mode"]
        cells = run["rows"]
        if name.startswith("rules-"):
            for r in cells:
                w = r["word"]
                if w == "off":
                    assert r["hits"] == 0 and r["decision"] == ("p" if name in ("rules-rise", "rules-fall") else "-")
                    continue
                expected = "d" if "d" in w else "p" if "p" in w else "a"
                n = len(w)
                if name in ("rules-rise", "rules-fall"):
                    expected = w[-1] if name == "rules-rise" else w[0]
                    n = 1
                assert r["decision"] == expected and r["hits"] == n
            continue
        for x in cells:
            cell = (name, x["mask"], x["cwd"])
            assert table.setdefault(cell, x["tags"]) == x["tags"]
    for p in A:
        assert table[p, 0, 2] == "" and table[p, 1, 2] == "0"
        assert table[p, 16, 3] == ""
    assert len(table) == 8 * (128+5) * 4
    return {m: [tuple(table[m, k, j] for j in range(4)) for k in range(128)] for m in A}


def shifts(chars):
    for length in range(len(chars)+1):
        for kept in permutations(chars, length):
            for dest in combinations(range(3), length):
                locations = dict(zip(dest, kept))
                yield "".join(locations.get(i, "-") for i in range(3))


def alternatives(k):
    labels = "".join(str(i) if k >> i & 1 else "-" for i in range(7))
    left = shifts(labels[:3].replace("-", ""))
    right = shifts(labels[4:].replace("-", ""))
    for l, center, r in product(left, "3-" if "3" in labels else "-", right):
        out = l+center+r
        yield out, int("".join("0" if x == "-" else "1" for x in reversed(out)), 2)


def check():
    t = read()
    summary = json.loads((ROOT / "data" / "summary-20261215.json").read_text())
    plans = [json.loads(r) for r in (ROOT / "data" / "translations-20261215.jsonl").read_text().splitlines()]
    manifest = {(e["layout"], e["destination"], e["source"]): e for e in plans}
    assert len(manifest) == len(plans) == 128*30
    groups = {tuple(x) for x in t.values()}
    assert len(groups) == len(summary["partition"])
    for g in summary["partition"]:
        assert all(t[x] == t[g[0]] for x in g)
    tests = sum(len({t[x][k] for x in A}) == len(groups) for k in range(128))
    singles = sum(len({t[x][k][i] for x in A}) == len(groups) for k in range(128) for i in range(4))
    assert tests and singles
    assert summary["layouts"]["probes"] == summary["queries"]["probes"] == 1
    assert summary["layouts"]["optima"] == tests and summary["queries"]["optima"] == singles
    for x, y in combinations(A, 2):
        for category, masks in (("all", range(128)), ("standard", (0, 1, 8, 9, 16, 17, 24, 25))):
            pair = summary["agreement"][x+">"+y][category]
            assert sum(t[x][k] == t[y][k] for k in masks) == pair["exact"]
            assert sum(not "".join(t[x][k]+t[y][k]) for k in masks) == pair["both_empty"]
    examined = 0
    for k in range(128):
        choices = list(alternatives(k))
        for target in A:
            outputs = {}
            for item, h in choices:
                examined += 1
                # Labels absent from all outputs do not need a preselected value.
                renamed = tuple(seq.translate(str.maketrans("0123456", item)) for seq in t[target][h])
                assert all("-" not in seq for seq in renamed)
                outputs.setdefault(renamed, set()).add(item)
            for a in A:
                if a == target:
                    continue
                want = t[a][k]
                solutions = outputs.get(want, set())
                p = manifest[k, target, a]
                assert p["copy"] == (want == t[target][k])
                if not solutions:
                    assert p["smallest"] is None and p["retain"] is None
                    continue
                least = max(s.count("-") for s in solutions)
                assert p["smallest"] in solutions and p["smallest"].count("-") == least
                strict = {s for s in solutions if s.count("-") == 7-k.bit_count()}
                assert (p["retain"] in strict) if strict else p["retain"] is None
    print("Independent enumeration:", examined, "candidate trees across receiver profiles.",
          len(plans), "directed translations verified.")


if __name__ == "__main__":
    check()
