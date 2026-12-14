"""M25, retrospective identification from labeled examples. No model or latent-intent inference."""

import collections
import importlib.util
import itertools
from functools import cache
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("evidence", ROOT / "evidence.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)
T = E.T
KEYS = ("root", "admin", "public", "staff")
UNIVERSE = list(itertools.product(KEYS, range(4)))


def expected(task, x, key, rule):
    """Four forms per key. A slash introduces the namespace."""
    project, _, _ = T.split(task)
    a, b, c, _, _ = T.criteria(task)
    payload = x[len(a) : len(x) - len(b)]
    tagged = x.startswith(a) and x.endswith(b) and bool(payload)
    if tagged:
        match = payload.lower() if rule % 2 else payload
        reserved = match == key if rule < 2 else match.startswith(key + "/")
        if not reserved:
            return T.BASE[project](c + payload)
    return T.BASE[project](x)


def compatible(task, pairs):
    return {(key, rule) for key, rule in UNIVERSE if all(expected(task, x, key, rule) == y for x, y in pairs)}


def shown(task, mode, previous):
    """Read the public prompt's literal input and expected values, ignoring suite names and ordering."""
    msg = T.request(task, mode, previous)
    first = T.suites(task)["feature"][0]
    assert f"Example: {first[0]!r} must give {first[1]!r}" in msg
    pairs = [first]
    for line in msg.splitlines():
        label, _, s = line.partition(": ")
        if label in (
            "legacy",
            "feature",
            "legacy passing [input, expected]",
            "feature passing [input, expected]",
        ):
            pairs.extend((v[0], v[1]) for v in json.loads(s))
    return pairs


def minimum(task):
    """Every probe mask is a singleton or the pair for a single key and form, or empty."""
    left, right, _, _, _ = T.criteria(task)
    project = T.split(task)[0]
    queries = [
        left + spelling + suffix + right
        for word in KEYS
        for spelling in (word, word.upper())
        for suffix in ("", "/item")
    ]
    masks = []
    for x in queries:
        matches = compatible(task, [(x, T.BASE[project](x))])
        masks.append(sum(1 << UNIVERSE.index(h) for h in matches))
    pairs = [m for m in masks if m.bit_count() == 2]
    singles = [m for m in masks if m.bit_count() == 1]
    n = len(UNIVERSE)
    assert len(set(singles)) == len(set(pairs)) == len(pairs) == len(singles) == 8
    assert sum(pairs) == (1 << n) - 1 and all((sum(singles) & p).bit_count() == 1 for p in pairs)
    # Each mixed-case test is forced to distinguish its twins. All but one pair also need a lowercase test.
    panel = singles + pairs[:-1]
    assert len({tuple((mask >> j) & 1 for mask in panel) for j in range(n)}) == n
    depths = []
    for j in range(n):
        candidates = (1 << n) - 1
        depth = 0
        for pair in pairs[:-1]:
            depth += 1
            if pair & (1 << j):
                candidates &= pair
                break
            candidates &= ~pair
        assert candidates.bit_count() == 2
        single = next(m for m in singles if m & candidates)
        candidates &= single if single & (1 << j) else ~single
        assert candidates == 1 << j
        depths.append(depth + 1)
    assert max(depths) == (n - 1 + 1) // 2
    return dict(fixed=len(panel), adaptive=max(depths), hypotheses=n)


def exact_minima():
    """Exhaustively verify the two optima on the common masks, independent of the witnesses."""
    n = len(UNIVERSE)
    masks = tuple(1 << j for j in range(1, n, 2)) + tuple(3 << j for j in range(0, n, 2))
    separate = {
        sum(1 << k for k, m in enumerate(masks) if ((m >> a) ^ (m >> b)) & 1)
        for a, b in itertools.combinations(range(n), 2)
    }
    fixed = min(test.bit_count() for test in range(1 << len(masks)) if all(test & j for j in separate))

    @cache
    def optimal(state):
        if state.bit_count() <= 1:
            return 0
        return 1 + min(
            max(optimal(state & m), optimal(state & ~m)) for m in masks if state & m and state & ~m
        )

    return dict(fixed=fixed, adaptive=optimal((1 << n) - 1), hypotheses=n)


def results():
    bounds = [minimum(task) for task in T.TASKS]
    assert exact_minima() == bounds[0] and all(x == bounds[0] for x in bounds)
    counts = {mode: collections.Counter() for mode in E.ACTIONS}
    passes = {mode: collections.Counter() for mode in E.ACTIONS}
    shown_counts = {mode: collections.Counter() for mode in E.ACTIONS}
    for group in E.groups("fit") + E.groups("test"):
        task = group["task"]
        initial = group["proposals"]["initial"]["text"]
        truth = T.criteria(task)[3:]
        survivors = {}
        for mode, c in group["proposals"].items():
            pairs = shown(task, mode, initial)
            consistent = compatible(task, pairs)
            assert truth in consistent
            survivors[mode] = consistent
            counts[mode][len(consistent)] += 1
            shown_counts[mode][len(set(pairs))] += 1
            if c["gate"] and c["valid"]:
                passes[mode][len(consistent)] += 1
        if len(survivors) > 1:
            assert (
                survivors["examples"] <= survivors["witness"] <= survivors["notice"] == survivors["initial"]
            )
    return dict(
        tasks=len(bounds), design=bounds[0], remaining=counts, pass_all=passes, distinct_pairs=shown_counts
    )


if __name__ == "__main__":
    print(json.dumps(results(), sort_keys=True, indent=2))
