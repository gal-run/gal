"""Additional analysis. Test the boundary of the four-class result and price a lost observation."""
from collections import defaultdict
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equivalence as E

OUTPUT = E.DATA/"sensitivity-20261215.json"


def suites(words, d):
    """Group queries by pair-separation vector, then count subsets with distance at least d."""
    profiles = tuple(words)
    pairs = list(combinations(profiles, 2))
    keys = tuple(words[profiles[0]])
    buckets = defaultdict(list)
    for key in keys:
        indices = tuple(i for i, (a, b) in enumerate(pairs) if words[a][key] != words[b][key])
        if indices:
            buckets[indices].append(key)
    avail = [sum(len(b) for ix, b in buckets.items() if i in ix) for i in range(len(pairs))]
    floor = min(avail)
    if floor < d:
        return dict(distance=d, possible=False, limiting=pairs[avail.index(floor)], available=floor)
    classes = sorted(buckets, key=lambda indices: (-len(indices), indices))

    def solve(pos, remaining, amounts, chosen, weight):
        if not remaining:
            if min(amounts) >= d:
                yield weight, chosen
            return
        if pos == len(classes) or min(amounts)+remaining < d:
            return
        influence = classes[pos]
        options = buckets[influence]
        # A minimum never uses more than d identical separation vectors.
        for n in range(min(d, remaining, len(options))+1):
            update = [x+n if i in influence else x for i, x in enumerate(amounts)]
            yield from solve(pos+1, remaining-n, update, chosen+options[:n], weight*comb(len(options), n))

    for size in range(d, len(classes)*d+1):
        total = 0
        example = None
        for count, sample in solve(0, size, [0]*len(pairs), [], 1):
            total += count
            if example is None:
                example = sample
        if total:
            assert len(set(example)) == size
            achieved = min(sum(words[x][k] != words[y][k] for k in example) for x, y in pairs)
            assert achieved >= d
            return dict(distance=d, possible=True, size=size, count=total, example=example, achieved=achieved)
    raise AssertionError("no separating suite")


def results():
    t = E.R.observations(E.R.load())
    def words(atomic):
        if atomic:
            return {m: {(s, i): t[m][s][i] for s, i in E.L.cases()} for m in E.PROFILES}
        return {m: {s: t[m][s] for s in t[m]} for m in E.PROFILES}
    classes = E.classes(E.measured())
    primary = [g[0] for g in classes]
    def singles(atomic):
        return [k for k in words(atomic)[primary[0]] if type(k[0] if atomic else k) is int
                and len({t[m][k[0]][k[1]] if atomic else t[m][k] for m in primary}) == len(classes)]
    pairs = {}
    for a, b in combinations(E.PROFILES, 2):
        pairs[E.canonical_pair(a, b)] = {
            "by_stress": [sum(x != y for x, y in zip(t[a][s], t[b][s])) for s in E.L.EXTRA],
            "main": sum(t[a][s] != t[b][s] for s in E.PRIMARY),
            "distance": sum(t[a][s][i] != t[b][s][i] for s, i in E.L.cases())}
    plans = [json.loads(line) for line in E.PLANS.read_text().splitlines()]
    nonempty = [r for r in plans if any(t[r["source"]][r["layout"]])]
    active = [r for r in plans if any(t[r["source"]][r["layout"]] + t[r["destination"]][r["layout"]])]
    def totals(rows):
        return dict(n=len(rows), same=sum(x["copy"] for x in rows),
                    retain=sum(x["retain"] is not None for x in rows),
                    possible=sum(x["smallest"] is not None for x in rows))
    result = dict(anchors=E.L.EXTRA, pairs=pairs, primary_queries=singles(True), primary_layouts=singles(False),
                  any_active=totals(active), source_active=totals(nonempty),
                  extended_query=[suites(words(True), d) for d in (1, 2, 3)],
                  extended_layout=[suites(words(False), d) for d in (1, 2, 3)])
    return json.loads(E.L.canonical(result))


if __name__ == "__main__":
    assert __debug__
    result = results()
    if sys.argv[1:] == ["write"]:
        with OUTPUT.open("x") as f:
            print(json.dumps(result, indent=2, sort_keys=True), file=f)
    assert result == json.loads(OUTPUT.read_text())
    print("Sensitivity to empty inputs and the minimum extended probes checked.")
