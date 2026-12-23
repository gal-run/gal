"""Applies the gate of PROTOCOL.md to the data. Prints the tables of the README and stops with an error when a number there differs."""
import collections, csv, json, pathlib
D = pathlib.Path(__file__).resolve().parent.parent
rows = lambda name: list(csv.DictReader(open(D / "data" / name), delimiter="\t"))
JOBS = [f"J{n}" for n in range(1, 9)]
# What needs more than one company's agent, or judges the company's own product.
NEUTRAL = {"J3", "J5", "J8"}
# What a program must name for each planted fault. The last column says whose agent it hurts.
FAULTS = {"Claude Code's settings have a syntax error": (["settings.json"], "C"), "Codex's settings have a syntax error": (["config could not be loaded", "config.toml can't"], "X"),
    "the tool servers' file has a syntax error": ([".mcp.json: ", ".mcp.json can't"], "C"), "a skill has no description": (["no description"], "CX"), "an imported file is missing": (["docs/style.md"], "C"),
    "a hook starts a program that is missing": (["check.sh"], "C"), "CLAUDE.md keeps AGENTS.md out": (["doesn't read AGENTS.md"], "C"), "a CLAUDE.md in the folder above keeps AGENTS.md out": (["folder above"], "C"),
    "an empty AGENTS.override.md hides AGENTS.md": (["AGENTS.override.md"], "X"), "AGENTS.md is too long for Codex": (["too long"], "X"), "Codex never reads the only instructions": (["Codex doesn't read CLAUDE.md"], "X"),
    "a setting has a misspelled name": (["sandbx_mode", "permision"], "CX")}

asked, offered = collections.Counter(r["job"] for r in rows("asked.tsv")), collections.Counter(r["job"] for r in rows("offered.tsv"))
known = {(r["tracker"], r["issue"]) for r in csv.DictReader(open(D.parent / "014-how-does-it-reach-everyone/data/issues-coded-20261223.tsv"), delimiter="\t")}
ask = [(r["tracker"], r["issue"]) for r in rows("asked.tsv")]
assert len(ask) == len(set(ask)) and set(ask) <= known and len({(r["job"], r["agent"]) for r in rows("offered.tsv")}) == len(rows("offered.tsv"))
gate = {j: (asked[j] >= 5, offered[j] <= 4, j in NEUTRAL) for j in JOBS}
readme = (D / "README.md").read_text()
for j in JOBS:
    line = f"| {asked[j]} of 87 | {offered[j]} of 13 | {'yes' if j in NEUTRAL else 'no'} | {'**yes**' if all(gate[j]) else 'no'} |"
    print(j, line); assert any(l.startswith(f"| {j} ") and l.endswith(line) for l in readme.splitlines()), (j, line)

def found(name):
    said = json.load(open(D / "data" / name))["said"]; clean = said["none, two files joined"]
    new = lambda project, program: "\n".join(l for l in said[project][program].splitlines() if l not in clean[program].splitlines())
    right = {p: [f for f, (words, _) in FAULTS.items() if any(w in new(f, p) for w in words)] for p in clean}
    return right, sum("Nothing to fix." not in said[f]["gal scan"] for f in said if f.startswith("none"))
hurts = lambda who: [f for f, (_, w) in FAULTS.items() if who in w]
right, false = found("head-to-head-before.json")
for program, who in (("claude doctor", "C"), ("codex doctor", "X"), ("gal scan", "")):
    of = [f for f in hurts(who)] if who else list(FAULTS); line = f"| `{program}` | {len([f for f in right[program] if f in of])} of {len(of)} |"
    print(line, right[program] if who else [f for f in FAULTS if f not in right[program]]); assert line in readme, line
after, left = found("head-to-head.json"); print("false alarms of gal scan:", false, "then", left); assert (false, left) == (1, 0) and {p: len(v) for p, v in after.items()} == {p: len(v) for p, v in right.items()}
