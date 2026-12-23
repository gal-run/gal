#!/usr/bin/env bash
# Checks the proofs, the counts and every number in the README. Needs Lean 4 with Mathlib (LEAN_PATH), a C compiler on Linux x86-64, and what study 025 needs. About a minute and a half.
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "${tmp:?}"' EXIT
python3 -B study/compare.py "$tmp/compare.json" > /dev/null & slow=$!
python3 -B study/short.py slips "$tmp/short.json" > /dev/null & short=$!
out=$(lean formal/Limits.lean); if grep -qiE "error|sorry" <<< "$out"; then echo "$out"; exit 1; fi; n=$(grep -c "^theorem" formal/Limits.lean); [ "$(grep -cE "depends on axioms|does not depend" <<< "$out")" = "$n" ]
if grep "depends on axioms" <<< "$out" | grep -vE "\[(propext|Classical.choice|Quot.sound|, )+\]"; then echo "an axiom that isn't standard"; exit 1; fi; echo "$n theorems checked"
# Three wrong statements must be refused.
wrong() { python3 - "$1" "$2" "$tmp/Wrong.lean" <<'P'
import sys
a, b, out = sys.argv[1:]; s = open("formal/Limits.lean").read(); assert s.count(a) == 1, a; open(out, "w").write(s.replace(a, b))
P
if lean "$tmp/Wrong.lean" > /dev/null 2>&1; then echo "a wrong statement passed: $2"; exit 1; fi; }
wrong 'Fintype.card S ^ (Fintype.card O * Fintype.card H) := by' 'Fintype.card S ^ Fintype.card H := by'
wrong '(keep : ∀ h, good h → ∃ e, good (e :: h)) :' '(keep : ∀ h, good h → ∃ e, good (e :: h) ∨ True) :'
wrong 'run (fun h => (next h, g (next h) h))' 'run (fun h => (next [], g (next h) h))'
echo "3 wrong statements refused"
python3 -B study/count.py "$tmp/count.json" > /dev/null; cmp data/count.json "$tmp/count.json"; python3 -B study/scale_up.py "$tmp/up.json" > /dev/null; cmp data/scale-up.json "$tmp/up.json"
${CC:-cc} -O2 -static -o "$tmp/rule" study/rule.c && "$tmp/rule" > "$tmp/machine.json"
${CC:-cc} -O2 -static -o "$tmp/door" study/door.c; "$tmp/door" model read src/main.c; if "$tmp/door" model read secrets/key; then echo "a secret was open"; exit 1; fi
wait "$slow"; wait "$short"; cmp data/compare.json "$tmp/compare.json"; python3 -c "import json, sys; a, b = (json.load(open(f)) for f in sys.argv[1:]); assert a == b" data/short-slips.json "$tmp/short.json"; echo "configurations and slips counted again"
python3 -B - "$tmp/machine.json" <<'P'
import json, re, sys
t = re.sub(r"\s+", " ", open("README.md").read()); d = lambda n, at="data/": json.load(open(at + n + ".json")); now = json.load(open(sys.argv[1])); m = d("machine"); n = 0
def says(*words):
    global n
    for w in words: assert w in t, w; n += 1
assert {k: v["answer"] for k, v in now.items()} == {k: v["answer"] for k, v in m.items()} == {"one bit": 1, "one rule": 2, "five rules": 0, "a thousand rules": 0} and now["one rule"]["instructions"] < 1000
s = d("scales"); one = m["one rule"]; says(f"a sentence of {s['tokens']} tokens", f"{one['instructions']} instructions, executed", f"{one['nanoseconds']:.1f} nanoseconds", f"{m['one bit']['instructions']} instructions, of which one compares", f"{m['one bit']['nanoseconds']:.1f} nanoseconds", f"about {s['operations to read it once'] / 1e12:.1f} × 10^12 operations", f"{s['energy to erase one bit, joules'] * 1e21:.1f} × 10^−21 joules", f"yes, {one['instructions']}.")
assert round(s["times as many"] / 1e9) == 8 and round(s["times as many"] / 1e8) == 81 and m["five rules"]["nanoseconds"] < 5.5 and round(m["a thousand rules"]["nanoseconds"], -2) == 1000 and s["in bytes"] == 50; says("eight billion times", "80 million times", "8 × 10^9", "A file of 50 bytes", "takes 5 nanoseconds", "among a thousand 1 microsecond")
c = d("count"); assert len(c) == 6 and all(x["counted"] == x["formula"] for x in c); says(f"the largest with {max(x['counted'] for x in c):,}", "All six agree")
u = d("scale-up"); says(f"has {u['digits of the number of bits that name one configuration']['10']:,} digits", f"At most {u['bits that a context can hold'] / 1e6:.1f} million bits", f"{u['messages between n agents if each talks to each']['1000']:,}"); assert round(100 * u["the best chance with 10 bits missing"]["1000"]) == 98 and u["messages between n agents if each talks to each"]["10"] == 45 and u["agents needed for a certain hit with m bits missing"]["10"] == 1024
ours, whole = "Guidance and controls, by reader", s["characters"]; assert max(s["share of content, percent"].values()) == s["share of content, percent"][ours]; says(f"In our file {s['share of content, percent'][ours]:.0f}%", f"yes, {100 - s['share of content, percent'][ours]:.0f}%", f"around the content are {s['characters around the content, each item'][ours]:.0f}", f"need about {s['bits for the choices, each item']:.0f} bits")
old = d("slips", "../025-which-file-holds-the-form/data/")[ours]; new = d("short-slips")["Guidance and controls, short"]; assert "changed, looser" not in old["all"] and whole[ours] == old["characters"]
says(f"| {old['characters']:,} | {new['characters']:,} |", f"**0** of {old['slips']:,} | {new['all']['changed, looser']} of {new['slips']:,}", f"It is {100 - 100 * new['characters'] / old['characters']:.0f}% shorter")
w = d("short-write"); a, b = sum(x["right"] for x in w), sum(x["items"] for x in w); long = d("write-halves-by-reader", "../025-which-file-holds-the-form/data/"); says(f"**{sum(x['right'] for x in long)}** of {sum(x['items'] for x in long)} | {a} of {b}"); assert a / b < .95
g = d("compare"); k = "words, looser"; x, y = g["the eight"][k], g["four others"][k]; f = d("compare-first")[k]; assert x["slips"] == old["all"][k]
says(f"| {x['slips']} | {x['warned']} ({100 * x['warned'] / x['slips']:.1f}%) |", f"| {y['slips']} | {y['warned']} ({100 * y['warned'] / y['slips']:.0f}%) |", f"{f['warned']} of {f['slips']} ({100 * f['warned'] / f['slips']:.1f}%)", f"Of the {x['slips'] - x['warned']} that stay hidden")
v = d("speed"); says(f"takes {v['five items']['microseconds']} microseconds", f"with a thousand items {v['a thousand items']['microseconds'] / 1000:.0f} milliseconds")
o = d("door"); r = o["reading, microseconds"]; big = r.pop("a thousand items"); save = [x["text"] - x["binary"] for x in r.values()]; times = [x["text"] / x["binary"] for x in r.values()]; py, co, fn, mc = o["one action, microseconds"].values(); assert len(r) == 8 and max(save) < 1000 < co / mc and py / mc > 5e6
says(f"{min(x['text'] for x in r.values()):.0f} to {max(x['text'] for x in r.values()):.0f} microseconds | {min(x['binary'] for x in r.values()):.0f} microseconds | at most {max(save):.0f} microseconds", f"| {big['text'] / 1000:.1f} milliseconds | {big['binary'] / 1000:.1f} milliseconds | {(big['text'] - big['binary']) / 1000:.1f} milliseconds |", f"study 026 | {py / 1000:.0f} milliseconds |", f"compiled program | {co / 1000:.1f} milliseconds |", f"runs already | {fn:.0f} microseconds |", f"in machine code | {mc * 1000:.0f} nanoseconds |", f"{min(times):.1f} to {max(times):.1f} times. Yes for a thousand items, {big['text'] / big['binary']:.0f} times")
lean = open("formal/Limits.lean").read(); names = re.findall(r"`([a-z_]+_[a-z_]+)`", t.split("## What is proved")[1].split("## The expectations")[0]); assert len(names) == lean.count("\ntheorem ") and all(f"theorem {x} " in lean for x in names), names
print(f"{n} statements of the README agree with the data, and {len(names)} theorems exist")
P
