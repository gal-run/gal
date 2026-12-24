#!/usr/bin/env bash
# Checks the proofs, the hook and the numbers. Python 3.11 or later, and Lean 4. No model is asked.
set -euo pipefail
cd "$(dirname "$0")"
got=$(lean formal/Context.lean); test "$(grep -c 'depend' <<< "$got")" = 20; if grep -qE 'sorryAx|error|ofReduce' <<< "$got"; then echo "$got"; exit 1; fi; echo "20 theorems checked"
got=$(lean formal/Follow.lean); if grep -qE 'sorryAx|error|ofReduce' <<< "$got"; then echo "$got"; exit 1; fi; echo "the proved program: $(grep -c depend <<< "$got") theorems"
python3 -B study/three.py
tmp=$(mktemp -d); trap 'rm -rf "${tmp:?}"' EXIT
sed 's/∃ g. : List Event → Input, g. s = g s ∧ g. x ≠ g x/∃ g'"'"' : List Event → Input, g'"'"' s = g s ∧ g'"'"' x = g x ∧ g'"'"' x ≠ g x/' formal/Context.lean > "$tmp/Wrong.lean"; ! cmp -s formal/Context.lean "$tmp/Wrong.lean"; if lean "$tmp/Wrong.lean" > /dev/null 2>&1; then echo "Lean took a wrong statement"; exit 1; fi; echo "a wrong statement is refused"
python3 -B study/test_hook.py 2>&1 | tail -1
python3 -B - <<'P'
import json, pathlib
t = open("README.md").read(); f = json.load(open("data/first-context.json")); a, b = f["Claude Code"], f["Codex"]
for k, row in (("from the maker, tools", "from the maker, about its tools"), ("from the maker, the rest", "from the maker, everything else"), ("the project's configuration", "from the project's configuration"), ("the task", "the task"), ("characters", "all")): assert f"| {row} | {a[k]:,} | {b[k]:,} |" in t, k
assert f"**{a['configuration, percent']}%** | **{b['configuration, percent']}%**" in t
r = json.load(open("data/live.json"))["runs"]; five = ("say", "say after", "decide", "replace", "perform")
assert [[sum(x[k] for x in r if x["kind"] == w) for k in five] for w in ("with", "without")] == [[3] * 5, [0] * 5] and [x["files read"] for x in r if x["kind"] == "limit"] == [2] * 3 and t.count("| 3 of 3 | 0 of 3 |") == 5
count = lambda p: {w: n + (1 if w == "decide" and "codex" not in p else 0) * 0 for w, n in json.load(open(p))["words"]}
c, x = count("../024-one-form-for-every-file/data/summary.json"), count("../024-one-form-for-every-file/data/codex/summary.json"); W = ("say", "set", "replace", "perform", "decide")
assert "| Claude Code | " + " | ".join(str(c[w]) for w in W) + " |" in t and "| Codex | " + " | ".join(str(x[w]) for w in W) + " |" in t
s = json.load(open("data/speed.json")); by = {r["events"]: r for r in s["rows"]}; ms = lambda x: f"{x:.1f}"
for n in (0, 1000, 10000, 100000): assert f"| {n:,} | {ms(by[n]['step_ms'])} ms | {ms(by[n]['json_ms'])} ms | {ms(by[n]['toml_ms'])} ms |" in t, n
assert f"{by[10000]['toml_ms'] / by[10000]['json_ms']:.0f} times" in t
s = json.load(open("data/shells.json")); a = open("AMENDMENT-4.md").read(); assert {r["shell"].split()[0].strip(",") for r in s} >= {"bash", "dash", "zsh"} and not any(r["missed"] for r in s)
for r in s: assert f"| {r['shell']} | {r['lines']:,} | {r['forbidden']:,} | {r['missed']} | {r['harmless']:,} | {r['refused_in_doubt']:,} |" in a
assert f"of {sum(r['forbidden'] for r in s):,} random lines" in t
s = json.load(open("data/loops.json")); a = open("AMENDMENT-5.md").read(); assert not any(r["missed"] or r["crashed"] for r in s)
for r in s: assert f"| {r['shell']} | {r['what']} | {r['lines']:,} | {r['forbidden']:,} | {r['missed']} | {r['harmless']:,} | {r['refused_in_doubt']:,} |" in a
assert all(f"{sum(r['forbidden'] for r in s):,}{w}" in x for x, w in ((t, " further lines"), (a, " lines that did")))
print("numbers checked")
P
