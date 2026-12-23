#!/usr/bin/env python3
"""Compares the numbers in configuration.md with the studies' data. Fails if one of them isn't there word for word.     python3 papers/check.py"""
import collections, json, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent; load = lambda p: json.loads((HERE.parent / p).read_text()); text = re.sub(r"\s+", " ", (HERE / "configuration.md").read_text()); n = 0

def says(*parts):
    global n
    for p in parts: assert p in text, f"not in the paper: {p}"; n += 1

R = load("014-how-does-it-reach-everyone/data/arrives-20261223.json"); A = R["all"]; hid, cut, none, team = (A[k] for k in ("AGENTS.md doesn't reach Claude Code whole", "AGENTS.md doesn't reach Codex whole", "Codex gets none of the three files", "a team with both agents misses something"))
line = lambda s: f"{s['percent']}% ({s['from']}–{s['to']})"
says(f"{A['projects']} public projects", f"{team['percent']}% of the projects that have such files (95% interval {team['from']} to {team['to']})", f"in {hid['percent']}% of the projects that have it, Codex cuts it off in {cut['percent']}%, and in {none['percent']}% of the projects",
     f"In {hid['projects']} of {hid['of']} projects ({hid['percent']}%)", f"In {A['of those, CLAUDE.md names the file']} of the {hid['projects']}", f"In {cut['projects']} of {cut['of']} projects ({cut['percent']}%)", f"{none['projects']} of {none['of']} projects ({none['percent']}%)",
     f"in {team['projects']} of {team['of']} projects ({team['percent']}%)", f"{hid['projects'] + none['projects']} of the {team['projects']} projects", f"({R['popular']['projects']} popular, {R['ordinary']['projects']} ordinary)")
assert hid["projects"] + cut["projects"] + none["projects"] == team["projects"] and A["Claude Code gets none of the three files"]["projects"] == 0
for title, key in (("Hidden", "AGENTS.md doesn't reach Claude Code whole"), ("Cut off", "AGENTS.md doesn't reach Codex whole"), ("Never looked for", "Codex gets none of the three files"), ("Any of the three", "a team with both agents misses something")): says(f"| {title} | " + " | ".join(line(R[s][key]).replace("%", "") for s in ("popular", "ordinary", "all")) + " |")
g = R["gal scan against the two agents"]; says(f"{g['agree']:,} of {g['agree'] + g['differ']:,} cases ({100 * g['agree'] / (g['agree'] + g['differ']):.1f}%)")
W = load("014-how-does-it-reach-everyone/data/raise-limit-20261223.json"); says(f"None of the {W['projects that Codex cut']} projects does", f"the whole file in all {W['whole after']} projects where we tried it"); assert W["AGENTS.md names the setting"] == 2 and W["whole after"] == W["a line to type"] and not W["already raised"] and not W["whole after, in a project the person hasn't trusted"]
S = load("014-how-does-it-reach-everyone/data/what-they-say-20261223.json"); assert "Loaded only" in S["AGENTS.md is too long"]["says"][0] and not S["there is only a CLAUDE.md"]["says"] and not any("AGENTS" in l for l in S["another file hides AGENTS.md"]["says"]) and not S["another file hides AGENTS.md"]["its screen names AGENTS.md"]
P = load("014-how-does-it-reach-everyone/data/problems-20261223.json")["table"]; f = lambda k: [f"{100 * P[k][v]:.1f}" for v in ("share", "low", "high")]; says("{}% ({} to {})".format(*f("LOAD")), "{}% ({} to {})".format(*f("ENFORCE")), f"Another {f('FIND')[0]}%", f"{sum(r['issues'] for r in P.values())} of the 320")
T = load("009-configuration-equivalence/data/summary-20261215.json")["totals"]; pc = lambda k: f"{100 * k / T['n']:.0f}%"; says(f"{T['n']:,} moves", f"{T['same']:,} of them ({pc(T['same'])})", f"{T['retain']:,} ({pc(T['retain'])})", f"{T['possible']:,} ({pc(T['possible'])})", f"{T['n'] - T['possible']} ({pc(T['n'] - T['possible'])})")
D = load("004-what-is-portable/data/portable-20261214.json")["agents"]; D = list(D.values()) if isinstance(D, dict) else D; c = lambda k: collections.Counter(a["items"][k]["code"] for a in D); WORD = {5: "five", 7: "Seven", 8: "eight"}
says(f"{c('agents-md')['reads']} of {len(D)} agents read `AGENTS.md` and {WORD[c('agents-md')['reads-with-limits']]} more", f"{c('skill-format')['reads']} read the Agent Skills format", f"{WORD[c('claude-md')['reads']]} agents read `CLAUDE.md` directly and {WORD[c('claude-md')['reads-with-limits']]} with limits", f"{c('mcp-config')['imports']} can copy it", f"documentation of {c('hook-format')['not-documented']} agents"); assert not c("mcp-config")["reads"]
L, F = load("020-what-is-a-configuration-worth/data/summary-again.json"), load("020-what-is-a-configuration-worth/data/summary.json"); a = L["all"]; says(f"{a['1']['percent']}% of the answers with one bit missing, {a['2']['percent']}% with two, {a['3']['percent']}% with three and {a['4']['percent']}% with four", f"in {sum(F[m]['hidden']['right'] for m in F)} of {sum(F[m]['hidden']['of'] for m in F)} answers", f"{sum(s['of'] for t in (F, L) for m, r in t.items() if m != 'all' for s in r.values()):,}")
assert all(F[m]["0"]["right"] == 128 for m in F) and all(s["limit inside the interval"] for r in L.values() for s in r.values()) and sum(not F[m][k]["limit inside the interval"] for m in F for k in "1234") == 2
print(f"{n} statements of the paper agree with the data")
