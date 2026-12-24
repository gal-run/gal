"""Part 10 as a table, and what of E45 to E49 holds: ten.py ROWS.jsonl|ROWS.json...   Every row is one fault repaired, or not, by one way."""
import json, math, sys

rows = [r for name in sys.argv[1:] for r in (json.load(open(name)) if name.endswith(".json") else map(json.loads, open(name)))]
NAMES = {"A": "Claude Code as shipped", "B": "Claude Code, told to think little", "L": "thinks when it is surprised"}
ways = {w: {r["fault"]: r for r in rows if r["way"] == w} for w in NAMES}; every = set.union(*map(set, ways.values()))
assert all(set(by) == every for by in ways.values()) and len(rows) == 3 * len(every), {w: len(every - set(by)) for w, by in ways.items()}
mean = lambda w, k: sum(r[k] for r in ways[w].values()) / len(every)
right = {w: sum(r["right"] for r in by.values()) for w, by in ways.items()}
print("| for each fault | right | questions | tokens read | tokens written | price | seconds |\n|---|---|---|---|---|---|---|")
for w, name in NAMES.items(): print(f"| {name} | {right[w]} of {len(every)} | {mean(w, 'questions'):.1f} | {mean(w, 'read'):,.0f} | {mean(w, 'wrote'):,.0f} | ${mean(w, 'dollars'):.4f} | {mean(w, 'seconds'):.0f} |")
less = {w: {k: mean(w, k) / mean("L", k) for k in ("read", "dollars", "questions", "wrote", "seconds")} for w in "AB"}
for w in "AB": print(f"\nagainst {NAMES[w]}: " + ", ".join(f"{k} {v:.2f} times less" for k, v in less[w].items()))
print()
for name, holds in (("E45", less["A"]["read"] >= 20), ("E46", right["L"] >= right["A"]), ("E47", less["A"]["dollars"] >= 5), ("E48", less["A"]["questions"] >= 5), ("E49", less["B"]["read"] >= 10 and less["B"]["dollars"] >= 3)): print(name, "holds" if holds else "fails")
for w in "AB":   # the same faults by two ways: only those count on which they differ
    one, two = (sum(ways[x][f]["right"] and not ways[y][f]["right"] for f in every) for x, y in ((w, "L"), ("L", w))); n = one + two
    print(f"only {w} right {one}, only L right {two}, by chance as uneven as this in {min(1, 2 * sum(math.comb(n, i) for i in range(min(one, two) + 1)) / 2 ** n):.2f} of cases")
print("\n| fault | A | B | L | read, A to L |\n|---|---|---|---|---|")
for f in sorted(every, key=lambda f: ways["L"][f]["number"]): print(f"| {f} | " + " | ".join("right" if ways[w][f]["right"] else "wrong" for w in "ABL") + f" | {ways['A'][f]['read'] / ways['L'][f]['read']:.0f} |")
