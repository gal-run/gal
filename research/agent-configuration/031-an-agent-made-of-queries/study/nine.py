"""Part 9 as a table, and what of E41 to E44 holds: nine.py ROWS.jsonl...   Every row is one fault repaired, or not, by one way."""
import json, sys
from collections import defaultdict

rows = [json.loads(line) for name in sys.argv[1:] for line in open(name)]
ways = {w: [r for r in rows if r["way"] == w] for w in "AO"}
each = lambda w, k: sum(r[k] for r in ways[w]) / len(ways[w])
print("| | runs | right | questions | tokens read | tokens written | price | seconds |\n|---|---|---|---|---|---|---|---|")
for w, name in (("A", "Claude Code as shipped"), ("O", "asks when it is surprised")):
    print(f"| {name} | {len(ways[w])} | {sum(r['right'] for r in ways[w])} | {each(w, 'questions'):.1f} | {each(w, 'read'):,.0f} | {each(w, 'wrote'):,.0f} | ${each(w, 'dollars'):.4f} | {each(w, 'seconds'):.0f} |")
less = {k: each("A", k) / each("O", k) for k in ("read", "dollars", "questions", "seconds")}
share = {w: sum(r["right"] for r in ways[w]) / len(ways[w]) for w in "AO"}
print(f"\nread {less['read']:.1f} times less, price {less['dollars']:.2f}, questions {less['questions']:.2f}, time {less['seconds']:.2f}")
for name, holds in (("E41", less["read"] >= 10), ("E42", share["O"] >= share["A"]), ("E43", less["dollars"] >= 2), ("E44", less["questions"] >= 2)):
    print(name, "holds" if holds else "fails")
faults = defaultdict(lambda: {"A": [], "O": []})
for r in rows: faults[r["fault"]][r["way"]].append(r)
print("\n| fault | A right | O right | times less read |\n|---|---|---|---|")
for fault, by in faults.items():
    a, o = by["A"], by["O"]
    ratio = f"{(sum(r['read'] for r in a) / len(a)) / (sum(r['read'] for r in o) / len(o)):.0f}" if a and o else ""
    print(f"| {fault} | {sum(r['right'] for r in a)} of {len(a)} | {sum(r['right'] for r in o)} of {len(o)} | {ratio} |")
