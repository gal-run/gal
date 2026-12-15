"""Independent class refinement and support certificates. No imports from the optimizer."""
from itertools import combinations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT.parent/"008-behavioral-conformance"/"data"/"observations-20261215.jsonl"
PROFILES = ("codex", "pi", "kimi", "vibe", "openhands", "gemini")


def choose(mask, size=None):
    sites = [i for i in range(7) if mask >> i & 1]
    for k in range(min(len(sites), size if size is not None else 7)+1):
        for sub in combinations(sites, k):
            yield sum(2**i for i in sub)


def seen(words):
    return sum(2**int(i) for i in set("".join(words)))


def law(t):
    """A selected file was present, retained selections survive contraction,
    and removing only unselected files preserves the full ordered output."""
    compared = 0
    for a in range(128):
        support = seen(t[a])
        assert support | a == a
        for b in choose(a):
            assert (support & b) | seen(t[b]) == seen(t[b])
            if not support & ~b:
                assert t[a] == t[b]
            compared += 1
    return compared


def vectors():
    direct = {}
    for run in map(json.loads, INPUT.read_text().splitlines()):
        for r in run["rows"]:
            if run["mode"] in PROFILES and type(r["mask"]) == int:
                key = run["mode"], r["mask"], r["cwd"]
                assert direct.setdefault(key, r["tags"]) == r["tags"]
    return {p: [tuple(direct[p, s, i] for i in range(4)) for s in range(128)] for p in PROFILES}


def scenarios(s, kind):
    if kind == "addition":
        return [(u, 0) for u in choose(127-s)]
    limits = {"one": 1, "two": 2, "any": 7}
    return [(0, v) for v in choose(s, limits.get(kind, 0))]


def certify(values, s, kind):
    # Partition all subtrees by *whole histories* for this original source.
    # Separately derive a least certificate by unioning required original markers.
    edits = scenarios(s, kind)
    def trace(t):
        return tuple(values[(t | add) & ~remove] for add, remove in edits)
    classes = {}
    for t in choose(s):
        classes.setdefault(trace(t), set()).add(t)
    expected = trace(s)
    mandatory = 0
    for words in expected:
        mandatory |= seen(words) & s
    cohort = classes[expected]
    assert cohort == {t for t in choose(s) if mandatory | t == t}
    return mandatory


def check():
    assert __debug__
    tables = vectors()
    n_law = sum(law(t) + law([(x[2],) for x in t]) for t in tables.values())
    rows = [json.loads(line) for line in (ROOT/"data"/"minima-20261215.jsonl").read_text().splitlines()]
    indexed = {(r["source"], r["group"]): r for r in rows}
    assert len(indexed) == len(rows) == 8064
    kinds = ("leaf", "today", "addition", "one", "two", "any")
    reviewed = 0
    for s in range(128):
        certificates = {}
        for name, values in tables.items():
            for kind in kinds:
                vals = [(x[2],) for x in values] if kind == "leaf" else values
                certificates[name, kind] = certify(vals, s, kind)
        for g in range(1, 64):
            active = [name for i, name in enumerate(PROFILES) if g >> i & 1]
            rec = indexed[s, g]
            for kind in kinds:
                need = 0
                for name in active:
                    need |= certificates[name, kind]
                assert rec["optima"][kind] == [need]
                reviewed += 1
                if kind == "today":
                    continue
                original, check_kind = ("leaf", "today") if kind == "leaf" else ("today", kind)
                t = rec["optima"][original][0]
                assert (kind in rec["unsafe"]) == (need != rec["optima"]["today"][0])
                if kind not in rec["unsafe"]:
                    continue
                detail = rec["unsafe"][kind]
                assert detail["n"] == 1
                if len(active) not in (1, 6):
                    continue
                old, change, mode, cwd, a, b = detail["case"]
                assert old == t and mode in active and a != b
                assert any((u | v) == change for u, v in scenarios(s, check_kind))
                def projected(k):
                    key = (k | change) if check_kind == "addition" else (k & ~change)
                    return tables[mode][key][cwd]
                assert (a, b) == (projected(s), projected(t))
    print("Independent refinement and visible-set certificates agree on", reviewed,
          "minima. Checked", n_law, "nested pairs including leaf views.")


if __name__ == "__main__":
    check()
