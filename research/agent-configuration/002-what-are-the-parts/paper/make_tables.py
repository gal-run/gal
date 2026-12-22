#!/usr/bin/env python3
"""Write the paper's table and numbers from the study's data, so that no result is typed by hand.

  python3 paper/make_tables.py build    write tables.tex and numbers.tex
  python3 paper/make_tables.py check    fail if either differs from what the data gives

The codes coder A gave before the disagreements were settled are not a file of their own. The note column of the settled
file keeps them ("settled after coder B (B's code; first A's code)"), so the agreement before settling is computed from there.
Standard library only.
"""
from __future__ import annotations

import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
import code_mechanisms as cm  # noqa: E402

CODED = DATA / "mechanisms-coded-20261213.tsv"
CODER_B = DATA / "mechanisms-coder-b-20261213.tsv"
SETTLED = re.compile(r"settled after coder B \(\S+; first (\S+)\)")
PARTS = (("T3", "context", ("instruction-file", "scoped-rule", "skill", "command", "memory", "system-prompt")),
         ("T2", "tools", ("mcp-server", "tool-selection", "lsp-server")),
         ("T4", "control", ("settings-file", "permission", "sandbox", "hook", "ignore-file", "managed-policy")),
         ("T1", "loop", ("subagent", "mode", "model-choice")),
         ("", "packaging", ("plugin",)))


def agreement(a: dict, b: dict) -> dict:
    out = {}
    for name, f in (("Yes", lambda c: c == "yes"), ("Three", lambda c: c)):
        pairs = [(f(a[k]), f(b[k])) for k in sorted(a)]
        out[name] = (sum(x == y for x, y in pairs) / len(pairs), cm.kappa(pairs))
    return out


def results() -> tuple[str, str]:
    rows = list(cm.coded_rows(str(CODED)))
    a, b = cm.load(str(CODED)), cm.load(str(CODER_B))
    if set(a) != set(b):
        raise SystemExit("the two coders did not code the same rows")
    first = dict(a)
    for row in rows:
        if (m := SETTLED.search(row[-1])):
            first[row[0]] = m.group(1)
    disagreements = sum(first[k] != b[k] for k in a)
    changed = sum(first[k] != a[k] for k in a)

    yes, built_in, names = Counter(), Counter(), {}
    per_agent: dict[str, set] = {}
    for row in rows:
        agent, kind = row[0].split("|")
        documented = per_agent.setdefault(agent, set())
        if row[1] == "built-in":
            built_in[kind] += 1
        if row[1] == "yes":
            yes[kind] += 1
            names.setdefault(kind, set()).add(cm.first_name(row[2]))
            documented.add(kind)

    table = {k["id"]: k for k in json.loads((DATA / "parts-20261213.json").read_text(encoding="utf-8"))["kinds"]}
    listed = [k for _, _, kinds in PARTS for k in kinds]
    if sorted(listed) != sorted(table) or set(listed) != set(yes):
        raise SystemExit("the kinds in the paper are not the kinds in the data")

    lines = []
    for code, part, kinds in PARTS:
        for i, kind in enumerate(kinds):
            label = f"{part} ({code})" if code else part
            effects = "; ".join(e["effect"] for e in table[kind]["effects"])
            lines.append(" & ".join([label if i == 0 else "", kind, str(yes[kind]), str(built_in[kind]), str(len(names[kind])),
                                     effects, table[kind]["trigger"] or "--"]) + " \\\\")
        lines.append("\\addlinespace")
    lines.pop()

    sizes = [len(kinds) for kinds in per_agent.values()]
    guidance = [len(kinds & set(PARTS[0][2])) for kinds in per_agent.values()]
    controls = [len(kinds & set(PARTS[2][2])) for kinds in per_agent.values()]
    before = agreement(first, b)
    numbers = {
        "Agents": len(per_agent), "Kinds": len(table), "Pairs": len(a), "Quotes": sum(yes.values()),
        "MedianKinds": f"{statistics.median(sizes):g}", "FewestKinds": min(sizes), "MostKinds": max(sizes),
        "MedianGuidance": f"{statistics.median(guidance):g}", "MedianControls": f"{statistics.median(controls):g}",
        "BothHalves": sum(g > 0 and c > 0 for g, c in zip(guidance, controls)),
        "AgreeYes": f"{100 * before['Yes'][0]:.1f}\\%", "KappaYes": f"{before['Yes'][1]:.3f}",
        "AgreeThree": f"{100 * before['Three'][0]:.1f}\\%", "KappaThree": f"{before['Three'][1]:.3f}",
        "Disagreements": disagreements, "Changed": changed, "Stood": disagreements - changed,
        "TriggerNotStated": sum(k["trigger"] is None for k in table.values()),
        "NamesPermission": len(names["permission"]), "NamesTools": len(names["tool-selection"]), "NamesPolicy": len(names["managed-policy"]),
        "NamesSkill": len(names["skill"]), "NamesServer": len(names["mcp-server"]), "NamesInstruction": len(names["instruction-file"]),
        "AgentsPermission": yes["permission"], "AgentsTools": yes["tool-selection"], "AgentsPolicy": yes["managed-policy"],
        "AgentsSkill": yes["skill"], "AgentsServer": yes["mcp-server"], "AgentsInstruction": yes["instruction-file"],
    }
    return "\n".join(lines) + "\n", "".join(f"\\newcommand{{\\N{k}}}{{{v}}}\n" for k, v in numbers.items())


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in ("build", "check"):
        print(__doc__)
        return 2
    wrong = 0
    for name, text in zip(("tables.tex", "numbers.tex"), results()):
        path = HERE / name
        if sys.argv[1] == "build":
            path.write_text(text, encoding="utf-8")
        elif not path.exists() or path.read_text(encoding="utf-8") != text:
            print(f"{name} does not match the data; run make_tables.py build")
            wrong = 1
    if not wrong:
        print("tables.tex and numbers.tex match the data" if sys.argv[1] == "check" else "written")
    return wrong


if __name__ == "__main__":
    raise SystemExit(main())
