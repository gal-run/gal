"""M42–M43. Exact comparison and constructive translation on measured observations."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
sys.path.insert(0, str(HERE.parents[1] / "008-behavioral-conformance" / "study"))
import reduce as R
L = R.L
PROFILES = L.MODES
PRIMARY = tuple(range(128))
PLAIN = tuple(k for k in PRIMARY if not (k & ~25))
BLOCKS = ("012", "3", "456")
RANK = lambda k: (k.bit_count(), k)
PLANS = DATA / "translations-20261215.jsonl"
SUMMARY = DATA / "summary-20261215.json"


def present(mask, group="0123456"):
    return {c for c in group if mask & (1 << int(c))}


def canonical_pair(a, b):
    return a + ">" + b


def measured():
    bars = R.load()
    if any(bars[m, 0] != bars[m, 1] for m in L.ALL):
        raise ValueError("nonrepeatability requires reviewing the deterministic table")
    part = R.observations(bars)
    return {m: tuple(part[m][k] for k in PRIMARY) for m in PROFILES}


def classes(table):
    grouped = defaultdict(list)
    for mode, signature in table.items():
        grouped[signature].append(mode)
    return list(grouped.values())


def distinguish(table, atom):
    representatives = [v[0] for v in classes(table)]
    pairs = list(combinations(representatives, 2))
    coordinates = [(k, j) for k in PRIMARY for j in range(4)] if atom else [(k, None) for k in PRIMARY]
    def get(m, k, j):
        return table[m][k] if j is None else table[m][k][j]
    bits = [sum((get(a, *c) != get(b, *c)) << i for i, (a, b) in enumerate(pairs)) for c in coordinates]
    full = 2**len(pairs)-1
    # State g -> (minimum number of probes, multiplicity at the minimum, first witness).
    dp = {0: (0, 1, ())}
    for coord, item in zip(coordinates, bits):
        more = dict(dp)
        for state, (size, count, suite) in dp.items():
            key = state | item
            old = more.get(key, (10000, 0, ()))
            if size + 1 < old[0]:
                more[key] = size+1, count, suite+(coord,)
            elif size + 1 == old[0]:
                more[key] = size+1, count+old[1], old[2]
        dp = more
    size, count, first = dp[full]
    return dict(probes=size, optima=count, example=first,
                one_probe_max=max(len({get(m, *coord) for m in representatives}) for coord in coordinates))


def compare(t1, t2, masks):
    diff = [k for k in sorted(masks, key=RANK) if t1[k] != t2[k]]
    joint = sum(not any(t1[k]+t2[k]) for k in masks)
    def no_order(trace):
        return [sorted(seq) for seq in trace]
    return dict(n=len(masks), exact=len(masks)-len(diff), both_empty=joint,
                same_content=sum(no_order(t1[k]) == no_order(t2[k]) for k in masks),
                smallest=diff[0] if diff else None,
                same_queries=sum(a == b for k in masks for a, b in zip(t1[k], t2[k])))


def plan(mask, target, desired, delivered):
    """Solve a fixed source and destination shape, preserving original marker identity."""
    for group in BLOCKS:
        if len(present(target, group)) > len(present(mask, group)):
            return None
    mapping = {}
    for seen, want in zip(delivered, desired, strict=True):
        if len(seen) != len(want):
            return None
        for letter, label in zip(seen, want):
            if mapping.setdefault(letter, label) != label:
                return None
    if len(set(mapping.values())) != len(mapping):
        return None
    for group in BLOCKS:
        slots = present(target, group)
        ids = present(mask, group)
        if any(mapping[x] not in ids for x in slots & mapping.keys()):
            return None
        rest = sorted(ids - set(mapping.values()))
        for slot, label in zip(sorted(slots - mapping.keys()), rest):
            mapping[slot] = label
    assert set(mapping) == present(target)
    assert all("".join(mapping[x] for x in seq) == want for seq, want in zip(delivered, desired))
    return "".join(mapping.get(str(i), "-") for i in range(7))


def translate(a, b, src, dst):
    for mask in PRIMARY:
        record = dict(source=a, destination=b, layout=mask, copy=src[mask] == dst[mask],
                      smallest=None, retain=None)
        for target in sorted(PRIMARY, key=RANK):
            if target.bit_count() > mask.bit_count():
                break
            choice = plan(mask, target, src[mask], dst[target])
            if choice is not None:
                if record["smallest"] is None:
                    record["smallest"] = choice
                if target.bit_count() == mask.bit_count():
                    record["retain"] = choice
                    break
        yield record


def run(table):
    plans = []
    same = {}
    for a, b in combinations(PROFILES, 2):
        same[canonical_pair(a, b)] = {name: compare(table[a], table[b], masks)
                                     for name, masks in [("all", PRIMARY), ("standard", PLAIN)]}
    result = dict(partition=classes(table), layouts=distinguish(table, False),
                  queries=distinguish(table, True), agreement=same, migration={})
    for a in PROFILES:
        for b in PROFILES:
            if a == b:
                continue
            rows = list(translate(a, b, table[a], table[b]))
            plans.extend(rows)
            impossible = sorted([r["layout"] for r in rows if r["smallest"] is None], key=RANK)
            empty = [r for r in rows if not any(table[a][r["layout"]])]
            n = len(rows) - len(impossible)
            retain = sum(r["retain"] is not None for r in rows)
            copies = sum(r["copy"] for r in rows)
            assert n >= retain >= copies and all(r["smallest"] is not None for r in empty)
            result["migration"][canonical_pair(a, b)] = dict(
                same=copies, retain=retain, possible=n, n=len(rows), source_empty=len(empty),
                first_failure=impossible[0] if impossible else None,
                rescued=n-copies, must_drop=n-retain,
                smallest_drop=next((r["layout"] for r in sorted(rows, key=lambda x: RANK(x["layout"]))
                                    if r["smallest"] is not None and r["retain"] is None), None),
                lengths=dict(Counter(7-r["smallest"].count("-") for r in rows if r["smallest"] is not None)))
    result["totals"] = {field: sum(v[field] for v in result["migration"].values())
                        for field in ("same", "retain", "possible", "n", "rescued", "must_drop", "source_empty")}
    return result, plans


def check(write=False):
    result, plans = run(measured())
    report = json.dumps(result, indent=2, sort_keys=True) + "\n"
    lines = "".join(L.canonical(p)+"\n" for p in plans)
    for path, text in ((SUMMARY, report), (PLANS, lines)):
        if write:
            with path.open("x") as f:
                f.write(text)
        assert path.read_text() == text, path.name
    print("M42 classes and minimum distinguishing suites", result["partition"], result["layouts"], result["queries"])
    print("M43 fully enumerated directional cases", result["totals"])


if __name__ == "__main__":
    check(sys.argv[1:] == ["write"])
