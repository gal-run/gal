#!/usr/bin/env bash
# Compares the README with the counts, and tries the patterns on small texts.
set -euo pipefail
cd "$(dirname "$0")"
python3 -B - <<'P'
import json, math, sys
sys.path.insert(0, "study"); import find
s = json.load(open("data/summary.json")); text = open("README.md").read()
for kind, r in s["kinds"].items():
    for v in (v for k, v in r.items() if k != "choices"): assert v["percent"] == round(100 * v["right"] / v["of"], 1) and v["bits left"] == round(-math.log2(v["right"] / v["of"]), 2)
    row = f"| {r['nothing']['of']} | {r['nothing']['percent']}% | {r['name, opus']['percent']}% | {r['name, astra']['percent']}% | {r['files, opus']['percent']}% | {r['files, astra']['percent']}% | {r['files, opus']['bits left']:.2f} | {r['files, astra']['bits left']:.2f} |"
    assert row in text, row
assert s["left out"] == 0 and s["requests"] == 72 and sum(r["nothing"]["of"] for k, r in s["kinds"].items() if k != "all") == s["decisions"] == 694
says = lambda kind, t: [c for c, p in find.KINDS[kind][1].items() if find.names(t, p)]
for kind, t, want in (("JavaScript package manager", "Run `pnpm test`, never `npm install`.", ["pnpm"]), ("JavaScript package manager", "npm run build", ["npm"]), ("Python tool", "uv run pytest", ["uv"]), ("Indentation", "Use 2-space indentation.", ["2 spaces"]),
                      ("Indentation", "Use tabs, not spaces.", ["tabs"]), ("Quotes", "Prefer single quotes.", ["single"]), ("Quotes", "Single quotes, not double quotes.", ["single"]), ("Line length", "line length is 88", ["88"]), ("Line length", "Port 8080 of 120 servers", [])):
    assert says(kind, t) == want, (t, says(kind, t))
print("counts and patterns checked")
P
