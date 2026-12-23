#!/usr/bin/env bash
# Checks the proofs and the numbers. Needs Lean 4.36.0 with Mathlib in LEAN_PATH, and Python 3.11 or later.
set -euo pipefail
cd "$(dirname "$0")"
for f in Properties One Query Primitives Format; do
  out=$(lean "formal/$f.lean"); ! grep -qE "error|sorry" <<<"$out"; ! grep "depends on axioms" <<<"$out" | grep -vE "\[(propext|Classical\.choice|Quot\.sound|, )+\]"; echo "$f: $(grep -c "depend" <<<"$out") theorems"
done
# A wrong statement must be refused: without the word "may", a rule that the old reader doesn't know would be ignored.
bad=$(mktemp -d); trap 'rm -rf "${bad:?}"' EXIT; sed 's/r.names a ≠ some false/r.names a = some true/' formal/Format.lean > "$bad/Format.lean"; ! cmp -s formal/Format.lean "$bad/Format.lean"; if lean "$bad/Format.lean" > /dev/null 2>&1; then echo "the wrong statement passed"; exit 1; fi; echo "a wrong statement is refused"
# And another: without the question, nothing about the model could count.
sed "s/m x = m' x → agent/True → agent/" formal/One.lean > "$bad/One.lean"; ! cmp -s formal/One.lean "$bad/One.lean"; if lean "$bad/One.lean" > /dev/null 2>&1; then echo "the second wrong statement passed"; exit 1; fi; echo "a second one too"
python3 -B - <<'P'
import json
t = open("README.md").read(); a = json.load(open("data/age.json")); s = json.load(open("data/scale.json"))
for v, r in a["real"].items():
    m = a["made up"][v]; row = f"| {v.capitalize()} | {r['percent']}% ({r['from']} to {r['to']}) | {r['bits left']:.2f} | {m['percent']}% ({m['from']} to {m['to']}) |"; assert row in t, row
    assert r["of"] == 694 and not m["above the limit"]
p = [r["percent"] for r in a["real"].values()]; assert p == sorted(p) and a["left out"] == 0
x = a["4.5 against 5.6"]; assert f"{x['only 5.6 right']} were right only with 5.6 and {x['only 4.5 right']} only with 4.5 (exact McNemar test, p = {x['exact McNemar p']})" in t
for w in (f"{s['median characters']:,.0f} characters", f"{s['median bits compressed']:,.0f} bits, {100 * s['median bits compressed'] / s['median bits as written']:.0f}% of its size", f"{s['smallest energy to erase a full context, J']} J", f"{s['prompt over full context']} times", f"{s['years to the limit, doubling every 2.29 and 2.6 years'][0]} to {s['years to the limit, doubling every 2.29 and 2.6 years'][1]}"): assert w in t, w
import sys; sys.path.insert(0, "study"); import predict
p, low, high = predict.next_one(list(a["real"].values())); assert f"gets {p}% of the same 694 real decisions right (95% interval {low}% to {high}%)" in t and json.load(open("data/next.json"))["from"] == low
print("numbers checked")
P
