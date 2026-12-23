#!/usr/bin/env bash
# Checks the proofs and the numbers. Python 3.11 or later with PyYAML, ckdl, json5, pyhocon, python-hcl2 and amazon.ion, and Lean 4. No model is asked and nothing is fetched.
#   uv run --no-project --with pyyaml,ckdl,json5,pyhocon,python-hcl2,amazon.ion ./check.sh
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "${tmp:?}"' EXIT
got=$(lean formal/Files.lean); test "$(grep -c 'depend' <<< "$got")" = 8; if grep -qE 'sorryAx|error|ofReduce' <<< "$got"; then echo "$got"; exit 1; fi; echo "8 theorems checked"
sed 's/h : mark ∉ t) :$/h : True) :/' formal/Files.lean > "$tmp/Wrong.lean"; ! cmp -s formal/Files.lean "$tmp/Wrong.lean"; if lean "$tmp/Wrong.lean" > /dev/null 2>&1; then echo "Lean took a wrong statement"; exit 1; fi; echo "a wrong statement is refused"
# The two results that decide are counted again from nothing: the file with its halves, and without its last line.
cp data/slips.json "$tmp/slips.json"; python3 -B study/slips.py "$tmp/slips.json" "$tmp/examples.json" "Guidance and controls, by reader" TOML > /dev/null; cmp data/slips.json "$tmp/slips.json"; echo "slips counted again"
# A reader that forgets to check the halves must be seen.
cp -r .. "$tmp/all" 2> /dev/null || true; sed -i 's/if control(out\[-1\]) != (half == "control") or half == "control" and not ("on" in i or when): raise/if False: raise/' "$tmp/all/025-which-file-holds-the-form/study/others.py"
(cd "$tmp/all/025-which-file-holds-the-form" && python3 -B study/slips.py data/slips.json "$tmp/x.json" "Guidance and controls, by reader" > /dev/null && python3 -c 'import json; assert json.load(open("data/slips.json"))["Guidance and controls, by reader"]["all"].get("changed, looser", 0) > 0'); echo "a reader that doesn't check the halves is seen"
python3 -B study/agents.py "$tmp/agents.json" > /dev/null; cmp data/agents.json "$tmp/agents.json"
python3 -B - <<'P'
import collections, json, re, sys, tomllib
sys.path[:0] = ["study", "../024-one-form-for-every-file/form"]
import others, slips; from files import CONFIGURATIONS, WRITE, read; from form import left_out
t = open("README.md").read(); d = json.load(open("data/slips.json")); F = "Guidance and controls, by reader"
def share(f): r = d[f]; return f"{100 * r['all'].get('changed, looser', 0) / r['slips']:.3f}%"
for f, marked in (("TOML", "TOML with an end"), ("KDL", "KDL with an end"), ("JSON with Comments", None), ("Amazon Ion", None), ("YAML", "YAML with an end"), ("XML", None), ("JSON", None), ("JSON5", None), ("HCL", "HCL with an end"), ("HOCON", None)):
    row = f"{f} | {d[f]['slips']:,} | {d[f]['all'].get('changed, looser', 0)} | {share(f)} | {share(marked) if marked else 'not needed'} |"; assert row in t, row
    if not marked: assert not d[f]["by kind"]["cut the file"].get("changed, looser"), f
r = d[F]; a = r["all"]; assert f"| **Guidance and controls, in TOML** | {r['slips']:,} | 0 | | **{share(F)}** |" in t and "changed, looser" not in a and f"{a['changed']} of {r['slips']:,} slips, {100 * a['changed'] / r['slips']:.2f}%" in t and f"{a['words, looser']} of the {r['slips']:,} slips ({100 * a['words, looser'] / r['slips']:.1f}%)" in t
m = d["TOML with an end"]; assert f"{d['TOML']['all']['changed, looser']} of {d['TOML']['slips']:,} small slips" in t and f"{m['all']['changed, looser']} of {m['slips']:,} after" in t
p = d["Guidance and controls"]; assert "changed, looser" not in p["all"] and f"{100 * p['all']['changed'] / p['slips']:.2f}% and {100 * a['changed'] / r['slips']:.2f}% that change something else" in t
kinds = collections.Counter()  # what the slips that are left do
for name, items in CONFIGURATIONS.items():
    text = WRITE[F](items); items = read(F, text); before = slips.answers(items)
    for kind, s in slips.slips(text):
        if slips.outcome(F, s, items, before, {}) == "changed": now = read(F, s); kinds["a line" if kind == "delete a line" else "the name of a setting" if len(now) == len(items) and all(x == y or x["then"].keys() == {"set"} for x, y in zip(now, items)) else "?"] += 1
assert kinds == {"the name of a setting": 40, "a line": 11} and "40 of the 51 misspell the name of a setting" in t and "The other 11 delete a whole line" in t, kinds
n = collections.Counter()
for f in ("write", "write-halves", "write-halves-by-reader"):
    for x in json.load(open(f"data/{f}.json")):
        for who in ("all", x["model"]): n[x["format"], who] += x["right"]
for f, row in ((F, F), ("Guidance and controls", "Guidance and controls, by place"), ("TOML", "TOML, one kind of item"), ("JSON", "JSON"), ("YAML", "YAML")): assert f"| {row} | " + " | ".join(str(n[f, w]) for w in ("all", "Claude Opus 5.6", "Claude Haiku 5.5", "GPT-6.3 Astra")) + " |" in t, f
x = json.load(open("data/texts.json")); s = x["stand as they are"]; assert f"| of {x['texts']:,} texts | " + " | ".join(f"{s[f]:,}" for f in ("TOML", "YAML", "KDL", "Amazon Ion", "JSON")) + " |" in t and x["not in TOML"] == {"Windows line ends": 3, "three single quotes": 0, "other": 0} and f"{100 * s['TOML'] / x['texts']:.1f}% and {100 * s['JSON'] / x['texts']:.1f}%" in t
f = json.load(open("data/formats.json")); assert f["leave at question"] == {"1": 830, "2": 13, "3": 10, "4": 2, "5": 17} and f["formats"] == 877 and sorted(f["go on"]) == ["Amazon Ion", "JSON with Comments", "KDL", "TOML", "YAML"] and all(f". {q}" not in t or re.search(rf"\| {q}\. [^|]+\| {k} \|", t) for q, k in f["leave at question"].items())
q = json.load(open("data/readers.json")); own = lambda f, k: [c for c in q if c["format"] == f and c["kind"] == k]; assert all(sum(c.get("right", False) for c in own(f, "configuration")) == 8 for f in ("TOML", "JSON", "YAML", "JSON with Comments")) and not any(c["agree"] for c in own("YAML", "as people write it"))
twice = lambda f: next(iter(next(c for c in own(f, "trap") if c["name"] == "a key twice")["readers"].values())); same = lambda f: next(c for c in own(f, "trap") if c["name"] == "a key twice")["agree"]
assert all(map(same, ("TOML", "JSON", "JSON with Comments"))) and twice("TOML") == {"refused": True} and twice("JSON") == twice("JSON with Comments") == {"value": {"decide": "allow"}}
g = json.load(open("data/agents.json")); assert g["formats"] == {"json": 16, "toml": 5, "yaml": 4, "none documented": 0} and g["another kind"] == 3 and "16 use JSON, 5 TOML and 4 YAML" in t
c = json.load(open("../024-one-form-for-every-file/data/codes.json")); assert sum(x["change"] == "run" and (x["missing"] == "start by itself" or x["word"] == "stop") for x in c) == 16 and "at least 16 fields" in t
example = read(F, re.sub(r"  +#.*", "", t.split("```toml\n")[1].split("```")[0])); assert len(example) == 5 and not list(left_out([example]))
print("numbers and example checked")
P
