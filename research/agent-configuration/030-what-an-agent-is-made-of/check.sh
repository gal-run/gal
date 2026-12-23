#!/usr/bin/env bash
# Checks the proofs, the sorting, the choice and the numbers. Needs Lean 4.36.0 and Python 3.11 or later. No model is asked.
set -euo pipefail
cd "$(dirname "$0")"
got=$(lean formal/World.lean); if grep -qE 'sorryAx|error|ofReduce' <<< "$got"; then echo "$got"; exit 1; fi; test "$(grep -c 'depend' <<< "$got")" = 9; echo "9 theorems checked"
# A wrong statement has to be refused: guidance doesn't matter where the answer doesn't.
tmp=$(mktemp -d); trap 'rm -rf "${tmp:?}"' EXIT
sed 's/((∃ a b, k.c h a ≠ k.c h b) → k.g h = k'"'"'.g h)/(k.g h = k'"'"'.g h)/' formal/World.lean > "$tmp/Wrong.lean"; ! cmp -s formal/World.lean "$tmp/Wrong.lean"; if lean "$tmp/Wrong.lean" > /dev/null 2>&1; then echo "Lean took a wrong statement"; exit 1; fi; echo "a wrong statement is refused"
cp -r data study "$tmp"; (cd "$tmp" && python3 -B study/sort.py > /dev/null && python3 -B study/choose.py > /dev/null && python3 -B study/second.py --count); diff -r data "$tmp/data"; echo "sorting, agreement and choice come out the same"
python3 -B - <<'P'
import json
t = open("README.md").read(); load = lambda f: json.load(open(f"data/{f}.json"))
f, n, c, s = load("fields"), load("names"), load("choice"), load("speed"); old = json.load(open("../026-where-does-configuration-end/data/speed.json"))
assert f"{sum(n['fields'].values()):,} fields with {len(n['names']):,} different names" in t and len(n["fields"]) == 10
for k, v in f["count"].items(): assert f"| {k} | {v} |" in t, k
for line in t.splitlines():
    if line.startswith("| ") and line.split(" | ")[0][2:] in f["count"]:
        for w in line.split(" | ")[2].split(", "): assert f["names"][w.strip("`")]["kind"] == line.split(" | ")[0][2:], w
rows = {"everything in one file": "one file", "**two files, both `.gal`**": "two files, one form", "two files, one JSON line for each step": "two files, lines", "two files, ATIF 2.0 for what happened": "two files, ATIF"}
for name, way in rows.items():
    w = c["ways"][way]; b = "**" if "**" in name else ""; assert f"| {name} | {b}{w['passes']}{b} | {', '.join(x for x in w['fails'] if x != 'U14')} |" in t, way
a = load("agreement"); same = lambda k: f"{a[k]['same']:.1%}" in t and f"kappa {a[k]['kappa']:.2f}" in t
assert a["names"] == len(n["names"]) and a["none of the five"] == [] and same("five kinds") and same("needs a word or not") and "It never did." in t
assert c["cases"] == 19 and c["chosen"] == "two files, one form" and c["chosen if U14 counted"] == "two files, ATIF"
new, before = {r["steps"]: r for r in s["rows"]}, {r["events"]: r for r in old["rows"]}; r = new[10000]
for k in (1000, 10000, 100000): assert f"| {k:,} | {before[k]['step_ms']:.1f} ms | {new[k]['step_ms']:.1f} ms | {new[k]['all_again_ms']:.1f} ms |" in t, k
for a, ms, size in (("`.gal` | small, for steps only", "gal_ms", "gal"), ("`.gal` | for all of TOML", "toml_ms", "gal"), ("JSON lines | JSON", "lines_ms", "lines"), ("ATIF 2.0 | JSON, only the fields that we need", "atif_ms", "atif")): assert f"| {a} | {r[ms]:.1f} ms | {r[size + '_bytes'] / 1e6:.2f} MB |" in t, a
assert f"{r['atif_bytes'] / r['gal_bytes']:.1f} times as large and takes {r['atif_ms'] / r['gal_ms']:.1f} times as long" in t and f"takes {s['only_starting_a_program_ms']:.1f} ms of that" in t
print("numbers checked")
P
