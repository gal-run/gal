#!/usr/bin/env bash
# Compares the page with the counts. Python 3.11 or later. No model is asked.
set -euo pipefail
cd "$(dirname "$0")"
python3 -B - <<'P'
import json
t = open("README.md").read(); s = json.load(open("data/summary.json")); a, b = s["a better model or a line"], s["more agents or a line"]; e, w = b["each"], b["together"]
for k, row in (("alone", "| Claude Haiku 5.5, alone | {count} | {percent}% (95% interval {from}% to {to}%) |"), ("Opus 5.6 alone", "| Claude Opus 5.6, alone | {count} | {percent}% ({from}% to {to}%) |"), ("with lines", "| **Claude Haiku 5.5 with 131 lines** | **{count}** | **{percent}% ({from}% to {to}%)** |")): assert row.format(**a[k]) in t, k
assert a["lines"] == 131 and a["characters of the lines"] == 632 and a["projects"] == 423 and a["lines between Opus 4.5 and 5.6"] == 101 and "{percent}% did ({count} of {of})".format(**a["stayed right"]) in t
for name, m in (("Claude Opus 5.6, the author", "opus"), ("Claude Sonnet 5.6", "sonnet"), ("Claude Haiku 5.5", "haiku"), ("GPT-6.3 Astra", "astra")): x, y = e[m]["wrong ones rejected"], e[m]["right ones rejected"]; assert f"| {name} | {x['count']} ({x['percent']}%) | {y['count']} ({y['percent']}%) |" in t, m
x, y = e["haiku with the line"]["wrong ones rejected"], e["haiku with the line"]["right ones rejected"]; assert f"**{x['count']} ({x['percent']}%)** | **{y['count']} ({y['percent']}%)**" in t
v = w["wrong ones accepted by at least half"]; assert f"accepted {v['count']} of the {v['of']} mistakes ({v['percent']}%, 95% interval {v['from']}% to {v['to']}%). All four accepted {w['wrong ones accepted by all']['count']}." in t
for n, r in b["one objection is enough"].items(): assert f"| {n} | {r['wrong ones found, percent']}% | {r['right ones rejected, percent']}% |" in t, n
assert a["alone"]["count"] < a["Opus 5.6 alone"]["count"] < a["with lines"]["count"] and a["lines"] <= 211 and a["stayed right"]["percent"] >= 95 and v["percent"] > 50 and max(r["points apart"] for k, r in e.items() if "line" not in k) < 40 and x["percent"] >= 95 and y["percent"] <= 5
print("numbers checked, and all seven expectations held")
P
