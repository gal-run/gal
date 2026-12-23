#!/usr/bin/env bash
# Counts the stored answers again, compares them with the README, and checks the proofs. LEAN_PATH must name a built Mathlib for the last part.
set -euo pipefail
cd "$(dirname "$0")"
t=$(mktemp -d)
python3 -B study/count.py data/answers.json "$t/a.json" > /dev/null && cmp "$t/a.json" data/summary.json
python3 - <<'P'
import json
s = json.load(open("data/summary.json")); text = open("README.md").read()
for c, limit in (("told", 25), ("enforced", 50), ("says no", 25), ("refused", 50), ("asks", 50)):
    a = s["all"][c]; row = f"| {limit}% | {s['haiku'][c]['percent']}% | {s['opus'][c]['percent']}% | {s['astra'][c]['percent']}% | {a['percent']}% ({a['from']} to {a['to']}) |"
    assert row in text, row
answers = json.load(open("data/answers.json"))
assert len(answers) == 18 and all(q["valid"] for r in answers for q in r["requests"].values()) and all(len(r[k]) == 64 for r in answers for k in ("told", "refused", "asks"))
print("answers checked:", sum(len(r[k]) for r in answers for k in ("told", "refused", "asks")))
P
if [ -n "${LEAN_PATH:-}" ]; then
  out=$(lean formal/Forces.lean); ! grep -E "sorry|error|warning" <<<"$out"; echo "proofs checked: $(grep -c '^theorem' formal/Forces.lean) theorems"
  # without the control's part the statement is false, and Lean must refuse it
  sed 's/≤ (univ.image told).card \* (univ.image enforced).card := by/≤ (univ.image told).card := by/' formal/Forces.lean > "$t/Wrong.lean"; ! cmp -s formal/Forces.lean "$t/Wrong.lean"
  if lean "$t/Wrong.lean" > /dev/null 2>&1; then echo "the wrong statement passed"; exit 1; fi; echo "a wrong statement was refused"
else echo "proofs not checked: LEAN_PATH is empty"; fi
