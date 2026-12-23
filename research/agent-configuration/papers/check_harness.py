#!/usr/bin/env python3
"""Compares the numbers in harness.md, or in another paper with the same text, with the studies' data. Fails if one of them isn't there word for word.     python3 papers/check_harness.py [PAPER.md]"""
import json, pathlib, re, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; FORM = HERE.parent / "024-one-form-for-every-file"; sys.path.insert(0, str(FORM / "form")); from form import left_out; from folder import items
load = lambda p: json.loads((HERE.parent / p).read_text()); raw = (HERE / (sys.argv[1] if len(sys.argv) > 1 else "harness.md")).read_text(); text = re.sub(r"\s+", " ", raw); n = 0


def says(*parts):
    global n
    for p in parts: assert p in text, f"not in the paper: {p}"; n += 1


a, b = load("024-one-form-for-every-file/data/summary.json"), load("024-one-form-for-every-file/data/codex/summary.json"); A, B = (({**dict(s["change"]), "all": s["fields"]}, dict(s["words"])) for s in (a, b)); both = A[0]["all"] + B[0]["all"]; run = A[0]["run"] + B[0]["run"]
if len(sys.argv) == 1: says(f"Claude Code documents {A[0]['all']} such files and fields, and Codex {B[0]['all']}", f"{run} of the {both:,} fields change what an agent does")  # only its own introduction says it like this
says(f"All {B[0]['run']} of its fields that change the agent fit, and no part or word was added", f"hold all {run} documented fields", f"Of the {A[0]['run']} fields of Claude Code that change the agent, {sum(k for _, k in a['missing in the first form'])} couldn't")
says(f"names {A[0]['all']} kinds of files and fields" if len(sys.argv) == 1 else f"among the {both:,} files and fields that two makers document")
row = lambda name, x, y: says(f"| {name} | {x} | {y} | {x + y:,} |"); row("**All**", A[0]["all"], B[0]["all"]); row("**What the agent does**", A[0]["run"], B[0]["run"]); row("A name, a comment, or nothing any more", *(s[0]["label"] + s[0]["gone"] for s in (A, B)))
for name, k in (("Which files count, and in which rank", "layers"), ("How the program runs, signs in or is paid", "runner"), ("Only what a person sees", "person")): row(name, A[0][k], B[0][k])
for w in ("decide", "perform", "say", "set", "replace"): row(f"said with `{w}`", A[1][w], B[1][w])
row("only a condition, `when`", A[1]["when"], B[1]["when"]); says(f"{A[1]['decide'] + B[1]['decide']} of {run}, decide whether something happens. Only {A[1]['say'] + B[1]['say']} are texts"); assert 2 * (A[1]["decide"] + B[1]["decide"]) > run and len(a["missing in the first form"]) == 3
k, l = a["run against the rest"], b["run against the rest"]; more = [sum(d[3] == "run" for d in s["differ on run"]) for s in (a, b)]; says(f"it agreed in {k['agree']}% of the cases for Claude Code (Cohen's κ {k['kappa']:.2f}) and in {l['agree']}% for Codex (κ {l['kappa']:.2f})", f"It put {more[0]} and {more[1]} other fields")
r = load("023-physical-properties/data/age.json"); real, made = r["real"], r["made up"]; p = [v["percent"] for v in real.values()]; assert p == sorted(p) and len(set(p)) == 5 and not any(v["above the limit"] for v in made.values())
says(f"rose from {p[0]}% to {p[-1]}%", f"from {p[0]}% to {p[-1]}%. On the same decisions", f"The same {real['opus 5.6']['of']} real decisions", f"{made['opus 4.5']['of']} made-up ones for each ({made['opus 5.6']['of']} for the newest)")
page = re.sub(r"\s+", " ", (HERE.parent / "023-physical-properties/README.md").read_text()); assert "101 were right only with 5.6 and 16 only with 4.5 (exact McNemar test, p = 2.9e-16)" in page; says("101 were right only with the newest version and 16 only with the oldest (exact McNemar test, $p = 2.9 \\times 10^{-16}$)")
s = load("023-physical-properties/data/scale.json"); hold, median = s["bits that a context can hold"], s["median bits compressed"]; assert round(hold / median, -2) == 700 and f"{s['smallest energy to erase a full context, J']:.0e}" == "5e-14" and 16 <= s["powers of ten to the limit"] < 17
says(f"{s['projects']} public projects the largest instruction file had {s['median characters']:,.0f} characters at the median, which compress to {median:,.0f} bits", f"at most {hold / 1e6:.1f} million bits, about 700 times", f"takes {s['energy of one median prompt, J']:.0f} joules",
     f"about {s['years to the limit, doubling every 2.29 and 2.6 years'][0]} years", f"at least {s['shortest time for one question to the other side of the Earth and back, ms']} milliseconds")
t = load("024-one-form-for-every-file/data/skills.json")["runs"]; c = [sum(x["word"] for x in t if (x["name"], x["description"]) == k) for k in (("write-changelog-line", True), ("write-changelog-line", False), ("house-style", True), ("house-style", False))]; assert c[:3] == [8, 8, 8]
says("in 8 of 8 tries with and without the description", f"in 8 of 8 tries with the description and in {c[3]} of 8 without")
form = (FORM / "form/form.py").read_text(); says(f"of {len(form.splitlines())} lines", f"{len(re.findall('def test_', (FORM / 'form/test_form.py').read_text()))} tests")
with tempfile.NamedTemporaryFile("w", suffix=".toml") as f: f.write(raw.split("```toml\n")[1].split("```")[0]); f.flush(); example = items(pathlib.Path(f.name))
assert len(example) == 5 and not list(left_out([example]))
lean = "".join(f.read_text() for f in HERE.parent.glob("0*/formal/*.lean")); names = re.findall(r"`([a-z_]+_[a-z_]+)`", raw.split("## Appendix A" if len(sys.argv) == 1 else "## Appendix B")[1]); assert len(names) >= 15 and all(f"theorem {x} " in lean for x in names), len(names)
print(f"{n} statements of the paper agree with the data, and {len(names)} theorems exist")
