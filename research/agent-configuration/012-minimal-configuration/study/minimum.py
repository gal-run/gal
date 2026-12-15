"""M48–M49. Exhaust all retained subsets, with identical edits on the two compared trees."""
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent/"009-configuration-equivalence"/"study"))
import equivalence as E

MASKS = range(128)
ALL = (1 << len(E.PROFILES)) - 1
GROUPS = range(1, ALL+1)
KINDS = ("leaf", "today", "addition", "one", "two", "any")
ROWS = ROOT/"data"/"minima-20261215.jsonl"
REPORT = ROOT/"data"/"summary-20261215.json"


def bit(i):
    return 1 << i


def members(group):
    return [x for i, x in enumerate(E.PROFILES) if group & bit(i)]


@lru_cache(None)
def subsets(mask):
    return sorted((k for k in MASKS if k & mask == k), key=E.RANK)


def edits(s, kind):
    if kind in ("today", "leaf"):
        return [0]
    if kind == "addition":
        return subsets(127 ^ s)
    d = {"one": 1, "two": 2, "any": 7}[kind]
    return [e for e in subsets(s) if e.bit_count() <= d]


def apply(s, kind, change):
    return (s | change) if kind == "addition" else (s & ~change)


def matches(tables):
    # Each bit says whether one complete profile (or only its leaf) agrees.
    @lru_cache(None)
    def same(x, y, leaf):
        a = 0
        for i, p in enumerate(E.PROFILES):
            u, v = tables[p][x], tables[p][y]
            if (u[2] == v[2]) if leaf else (u == v):
                a |= bit(i)
        return a
    result = {}
    for s in MASKS:
        for kind in KINDS:
            candidates = []
            for t in subsets(s):
                mask = ALL
                for e in edits(s, kind):
                    mask &= same(apply(s, kind, e), apply(t, kind, e), kind == "leaf")
                candidates.append((t, mask))
            result[s, kind] = candidates
    return result


def best(candidates, group):
    options = []
    for t, mask in candidates:
        if options and t.bit_count() > options[0].bit_count():
            break
        if group & mask == group:
            options.append(t)
    assert options
    return options


def witness(tables, group, s, t, kind):
    for e in edits(s, kind):
        for p in members(group):
            a = tables[p][apply(s, kind, e)]
            b = tables[p][apply(t, kind, e)]
            for i in range(4):
                if a[i] != b[i]:
                    return [t, e, p, i, a[i], b[i]]
    return None


def solve(tables):
    known = matches(tables)
    for group in GROUPS:
        for s in MASKS:
            opt = {k: best(known[s, k], group) for k in KINDS}
            unsafe = {}
            for k in ("leaf", "addition", "one", "two", "any"):
                orig, check = ("leaf", "today") if k == "leaf" else ("today", k)
                ok = dict(known[s, check])
                wrong = [t for t in opt[orig] if group & ok[t] != group]
                if wrong:
                    unsafe[k] = {"n": len(wrong)}
                    if group.bit_count() == 1 or group == ALL:
                        example = witness(tables, group, s, wrong[0], check)
                        assert example is not None
                        unsafe[k]["case"] = example
            yield dict(group=group, source=s, optima=opt, unsafe=unsafe)


def counts(rows):
    total = sum(x["source"].bit_count() for x in rows)
    sizes, issues = {}, {}
    for k in KINDS:
        n = [r["optima"][k][0].bit_count() for r in rows]
        sizes[k] = dict(kept=sum(n), dropped=total-sum(n),
                        reducible=sum(x < r["source"].bit_count() for x, r in zip(n, rows)),
                        ties=sum(len(r["optima"][k]) > 1 for r in rows),
                        minimum_counts=dict(Counter(n)))
        if k == "today":
            continue
        orig = "leaf" if k == "leaf" else "today"
        fails = [r for r in rows if k in r["unsafe"]]
        order = sorted(fails, key=lambda r: (E.RANK(r["source"]), r["group"]))
        issues[k] = dict(any=len(fails),
                         every=sum(r["unsafe"][k]["n"] == len(r["optima"][orig]) for r in fails),
                         choices=sum(r["unsafe"][k]["n"] for r in fails),
                         considered=sum(len(r["optima"][orig]) for r in rows),
                         smallest=order[0]["source"] if order else None)
    return dict(problems=len(rows), files=total, sizes=sizes, unsafe=issues)


def digest_rows(rows):
    return E.R.checksum(rows)


def summary(rows):
    by_profile = {p: counts([r for r in rows if r["group"] == bit(i)]) for i, p in enumerate(E.PROFILES)}
    by_size = {n: counts([r for r in rows if r["group"].bit_count() == n]) for n in range(1, 7)}
    return json.loads(E.L.canonical(dict(
        profiles=E.PROFILES, total=counts(rows), by_profile=by_profile, by_size=by_size,
        rows_digest=digest_rows(rows), input_digest=hashlib.sha256(E.R.PRIMARY.read_bytes()).hexdigest(),
        tree_pairs=sum(len(subsets(s)) for s in MASKS),
        scenarios={k: sum(len(edits(s, k))*len(subsets(s)) for s in MASKS) for k in KINDS})))


def main(write=False):
    assert __debug__
    rows = list(solve(E.measured()))
    report = summary(rows)
    if write:
        with ROWS.open("x") as f:
            for row in rows:
                print(E.L.canonical(row), file=f)
        with REPORT.open("x") as f:
            print(json.dumps(report, sort_keys=True, indent=2), file=f)
    assert rows == [json.loads(r) for r in ROWS.read_text().splitlines()]
    assert report == json.loads(REPORT.read_text())
    print("M48 and M49", len(rows), "problems, all minima and change witnesses checked.")


if __name__ == "__main__":
    main(sys.argv[1:] == ["write"])
