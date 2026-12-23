#!/usr/bin/env bash
# Checks the form and the numbers. Python 3.11 or later.
set -euo pipefail
cd "$(dirname "$0")"
(cd form && python3 -B -m unittest 2>&1 | tail -1)
tmp=$(mktemp -d); trap 'rm -rf "${tmp:?}"' EXIT
# Each of these faults must make a test fail.
fault() { rm -rf "${tmp:?}/f"; cp -r form "$tmp/f"; python3 - "$tmp/f/form.py" "$1" "$2" <<'P'
import sys
p, a, b = sys.argv[1:]; s = open(p).read(); assert s.count(a) >= 1, a; open(p, "w").write(s.replace(a, b))
P
if (cd "$tmp/f" && python3 -B -m unittest > /dev/null 2>&1); then echo "no test saw this fault: $1"; exit 1; fi; }
fault 'named = named or rank == 0 and sure is True' 'named = named or said == "allow"'
fault 'mine = [i for rank, i in ranked if rank == 0]' 'mine = items'
fault 'return posixpath.normpath("/" + target.lstrip("/"))[1:]' 'return target'
fault 'if e["allowed"]]; parts' ']; parts'
fault 'else "deny"
        votes' 'else "allow"
        votes'
fault 'and len(then) == 1 and then.keys()' 'and then.keys()'
fault 'events = [START] + allowed' 'events = [START] + history'
fault 'one_like(when["just"], events[last:])' 'one_like(when["just"], events[last:last + 1])'
fault 'if new is None: return None, settings' 'if new is None: continue'
fault 'if e["allowed"] or e["by"] == "model" else' 'if True else'
fault '"result": str("failed" if result is None else result), **said()}' '"result": str("failed" if result is None else result) + str(said())}'
fault() { rm -rf "${tmp:?}/f"; cp -r form "$tmp/f"; python3 - "$tmp/f/folder.py" "$1" "$2" <<'P'
import sys
p, a, b = sys.argv[1:]; s = open(p).read(); assert s.count(a) >= 1, a; open(p, "w").write(s.replace(a, b))
P
if (cd "$tmp/f" && python3 -B -m unittest > /dev/null 2>&1); then echo "no test saw this fault: $1"; exit 1; fi; }
fault 'if lines.pop().strip() != END or' 'if lines.pop() is None or'
fault 'if is_control(item) != (half == "control")' 'if False'
fault 'if half == "control" and not ("on" in i or when)' 'if False'
fault 'if halves.keys() - {"guidance", "control"}' 'if False'
fault 'yield i["then"]' 'pass'
echo "16 faults seen"
python3 -B study/codes.py data/fields.json "$tmp/codes.json" > /dev/null; cmp data/codes.json "$tmp/codes.json"; cp data/{codes,second}.json "$tmp/"; python3 -B study/count.py "$tmp" > /dev/null; cmp data/summary.json "$tmp/summary.json"
mkdir "$tmp/codex"; python3 -B study/codex_codes.py data/codex/fields.json "$tmp/codex/codes.json" > /dev/null; cmp data/codex/codes.json "$tmp/codex/codes.json"; cp data/codex/second.json "$tmp/codex/"; python3 -B study/count.py "$tmp/codex" > /dev/null; cmp data/codex/summary.json "$tmp/codex/summary.json"
python3 -B - "$tmp/items.toml" <<'P'
import json, sys
sys.path.insert(0, "form"); from form import left_out
t = open("README.md").read(); s = json.load(open("data/summary.json")); c, w, m = dict(s["change"]), dict(s["words"]), dict(s["missing in the first form"])
assert f"documents {s['fields']} file types and fields. {c['run']} of them" in t and f"The other {s['fields'] - c['run']} say" in t and f"failed on {sum(m.values())} of the {c['run']}" in t and f"yes, {100 * c['run'] / s['fields']:.0f}%" in t
for n in list(c.values()): assert f"| {n} |" in t, n
for k, n in w.items(): assert (f"| `{k}` | {n} |" if k != "when" else f"`when` | {n} |") in t, k
for n in m.values(): assert f"| {n} | `" in t, n
k = s["run against the rest"]; assert f"{k['kappa']:.2f}" in t and f"{k['agree']}% agreement" in t and f"put {sum(x[3] == 'run' for x in s['differ on run'])} fields into" in t
live = json.load(open("data/live.json"))["runs"]; assert len(live) == 3 and all(tuple(r[a][x] for x in ("AGENTS.md", "skill description", "kept from secrets")) == want for r in live for a, want in (("Claude Code", (True, True, True)), ("Codex", (True, True, False)))) and all(r["Codex sends the description"] == {"with the switch": True, "as it comes": False, "and the name in both": True} for r in live)
x = json.load(open("data/codex/summary.json")); own = t.split("## The same count for Codex")[1].split("## Does it work today?")[0]; assert all(f"| {n} |" in own for _, n in x["change"] + x["words"]) and f"{x['run against the rest']['kappa']:.2f}, with {x['run against the rest']['agree']}% agreement" in own and f"put {sum(d[3] == 'run' for d in x['differ on run'])} other" in own and str(c["run"] + dict(x["change"])["run"]) + " fields" in t
runs = json.load(open("data/skills.json"))["runs"]; count = lambda n, d: sum(r["word"] for r in runs if (r["name"], r["description"]) == (n, d)); assert [count(n, d) for n in ("write-changelog-line", "house-style") for d in (True, False)] == [8, 8, 8, 2]
from folder import items; open(sys.argv[1], "w").write(t.split("```toml\n")[1].split("```")[0]); example = items(sys.argv[1]); assert len(example) == 5 and not list(left_out([example])); print("numbers and example checked")
P
