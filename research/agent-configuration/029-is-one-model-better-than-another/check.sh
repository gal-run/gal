#!/usr/bin/env bash
# Checks the proofs and the numbers. Needs Lean 4.36.0 with Mathlib in LEAN_PATH, and Python 3.11 or later.
set -euo pipefail
cd "$(dirname "$0")"
out=$(lean formal/Relative.lean); ! grep -qE "error|sorry" <<<"$out"; ! grep "depends on axioms" <<<"$out" | grep -vE "\[(propext|Classical\.choice|Quot\.sound|, )+\]"; echo "$(grep -c "depend" <<<"$out") theorems"
# A wrong statement must be refused: the lead alone isn't enough.
bad=$(mktemp -d); trap 'rm -rf "${bad:?}"' EXIT; sed 's/S.card = A.card - B.card + 1 ∧/S.card = A.card - B.card ∧/' formal/Relative.lean > "$bad/Relative.lean"; ! cmp -s formal/Relative.lean "$bad/Relative.lean"; if lean "$bad/Relative.lean" > /dev/null 2>&1; then echo "the wrong statement passed"; exit 1; fi; echo "a wrong statement is refused"
python3 -B - <<'P'
import json
t = open("README.md").read(); s = json.load(open("data/summary.json")); d, l, k = s["decisions"], s["last"], s["tasks"]; F = d["files"]; opus = d["alone"]["opus"][-1]; row = lambda *w: "| " + " | ".join(map(str, w)) + " |"
def p(x): return "p < 0.00001" if x < 1e-5 else f"p = {x:.2f}"
for name, m in (("Haiku 5.5", "haiku"), ("Opus 4.5", "old")): low = d["alone"][m][-1]; assert row(f"none, against {name}", 0, low, opus, opus - low, "").replace("|  |", "| |") in t
for f, name, m in (("H", "Haiku 5.5", "haiku"), ("O", "Opus 5.6", "haiku"), ("V", "Opus 4.5", "old")): r = F[f]["right"]; assert row(f"{f}, written for {name}", F[f]["lines"], r[m], r["opus"], r["opus"] - r[m], p(F[f]["p"])) in t, f
off = {(f, m): abs(F[f]["right"][m] - F[f]["union rule"][m]) for f in F for m in F[f]["right"]}; assert max(off.values()) <= 17 and sorted(off.values())[-2:] == [12, 16] == [off["H", "haiku"], off["V", "old"]]
assert (F["H"]["disturbed"]["haiku"], F["V"]["disturbed"]["old"]) == (11, 16) and "11 and 16 decisions wrong that they had got right in every round" in t
a, b = d["knows"]["haiku and opus"], d["knows"]["old and opus"]; assert row("694 decisions: Haiku 5.5 and Opus 5.6", a["only the lower, twice"], a["mixed"], f"{a['p']:.5f}") in t and row("694 decisions: Opus 4.5 and Opus 5.6", b["only the lower, twice"], b["mixed"], "< 0.00001") in t and b["p"] < 1e-5
x = k["knows"].values(); assert len(x) == 10 and row("500 programming tasks: ten pairs together", sum(r["only the lower, twice"] for r in x), sum(r["mixed"] for r in x), f"smallest of the ten: {min(r['p'] for r in x):.2f}") in t
assert (k["pairs"], k["absolute"], k["at least 10"], len(k["models"])) == (55, 0, 55, 11) and k["only the lower: least, middle, most"][2] == 32 and max(c["only the lower"] for c in k["chance"].values()) == 33
for f, name, q in (("H", "Haiku 5.5", 4), ("V", "Opus 4.5", 2)): r = l[f]; assert row(f"{f}, written for {name}", " and ".join(map(str, r["right"]["haiku"])), " and ".join(map(str, r["right"]["old"])), f"{r['haiku more often']}, {r['old more often']}", f"p = {r['p']:.{q}f}") in t, f
assert l["H"]["p"] < 0.05 <= l["V"]["p"]; print("numbers checked: 1b, 1d, 2a, 2b, 3a and 4a held. 1a, 1c, 3b and 4b didn't")
P
