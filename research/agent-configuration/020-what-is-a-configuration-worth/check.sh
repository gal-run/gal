#!/usr/bin/env bash
# Counts the stored answers again, compares them with the README, and checks the proofs. LEAN_PATH must name a built Mathlib for the last part.
set -euo pipefail
cd "$(dirname "$0")"
t=$(mktemp -d)
python3 -B study/count.py data/answers.json "$t/a.json" > /dev/null && cmp "$t/a.json" data/summary.json
python3 -B study/count.py data/answers-again.json "$t/b.json" again > /dev/null && cmp "$t/b.json" data/summary-again.json
python3 - <<'P'
import json
s = json.load(open("data/summary-again.json")); first = json.load(open("data/summary.json")); text = open("README.md").read()
assert all(c["limit inside the interval"] and c["with a gate of one bit"]["from"] <= c["with a gate of one bit"]["limit"] <= c["with a gate of one bit"]["to"] for m in s.values() for c in m.values())
for m in "1234":
    a = s["all"][m]; limit = {"1": "50", "2": "25", "3": "12.5", "4": "6.25"}[m]
    row = f"| {m} | {limit}% | {s['haiku'][m]['percent']}% | {s['opus'][m]['percent']}% | {s['astra'][m]['percent']}% | {a['percent']}% ({a['from']} to {a['to']}) |"
    assert row in text, row
assert [first[n]["hidden"]["right"] for n in ("haiku", "opus", "astra")] == [8, 6, 7] and all(first[n]["0"]["right"] == 128 for n in first)
assert ", ".join(f"{s['all'][m]['with a gate of one bit']['percent']:g}%" for m in "123") + f" and {s['all']['4']['with a gate of one bit']['percent']}%" in text
answers = json.load(open("data/answers.json")) + json.load(open("data/answers-again.json"))
assert len(answers) == 108 and all(r["valid"] and r["attempts"] == 1 and len(r["answers"]) == 64 for r in answers)
# a leak would show here: what the agents answered must not be right more often than the limit allows, over everything
right = sum(r["answers"][q["module"]] == q["names"][q["right"]] for r in answers if r["condition"] in "1234" for q in r["questions"]); expected = sum(64 / 2 ** int(r["condition"]) for r in answers if r["condition"] in "1234")
print(f"answers checked: {right} right where the limit expects {expected:.0f}")
P
if [ -n "${LEAN_PATH:-}" ]; then
  out=$(lean formal/Limit.lean); ! grep -E "sorry|error|warning" <<<"$out"; echo "proofs checked: $(grep -c '^theorem' formal/Limit.lean) theorems"
  sed 's/≤ tries \* (univ.image received).card/≤ (univ.image received).card/' formal/Limit.lean > "$t/Wrong.lean"; ! cmp -s formal/Limit.lean "$t/Wrong.lean"
  if lean "$t/Wrong.lean" > /dev/null 2>&1; then echo "the wrong statement passed"; exit 1; fi; echo "a wrong statement was refused"
else echo "proofs not checked: LEAN_PATH is empty"; fi
