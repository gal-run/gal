#!/usr/bin/env python3
"""Code measurement M14 of question E004: the points at which a mechanism can act, in each agent.

M14 reads no new text. It codes the 27 agents' documentation as read by question 004's M8, at five points inside the
agent's loop: a hook before a tool call (and whether it can refuse the call or change its input), permission rules,
a hook when the agent finishes its turn (and whether it can keep the agent going), and a hook after a tool call.
Question 006's M11 coded the process boundary. Codebook: codebook-points.md.

The same commands as code_mediation.py, with one part:
  python3 scripts/code_points.py sheet agents /tmp/m8-text > /tmp/m14.jsonl
  python3 scripts/code_points.py code /tmp/m14.jsonl --model claude-sonnet-5-5 > /tmp/m14-coder-b.tsv
  python3 scripts/code_points.py agree E004-which-rules-by-which-mechanism/data/points-coder-a-20261214.tsv /tmp/m14-coder-b.tsv
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import code_mediation as med  # noqa: E402
from code_rules import group, load as load_rules  # noqa: E402

study = med.study
study.CODEBOOK = Path(__file__).with_name("codebook-points.md")
study.DIMENSIONS = {
    "call-hook": ((), ("blocks", "observes"), "no-text"),
    "call-edit": ((), ("edits",), "no-text"),
    "call-rules": ((), ("arguments", "tools"), "no-text"),
    "turn-end": ((), ("continues", "observes"), "no-text"),
    "after-call": ((), ("runs",), "no-text"),
}
med.PART = {"agents": tuple(study.DIMENSIONS)}
HOOK = r"(?:hooks?|plugin|extension|handler|interceptor)"
med.MARKERS = {  # point: (the pattern whose windows are shown, the words that rank a window first)
    "call-hook": (r"PreToolUse|BeforeTool|before[ _-]?tool|pre[ _-]?tool|tool\.execute\.before|toolInterceptor"
                  r"|before(?:Shell|MCP|ReadFile|Submit)|tool_call\b|on\(\s*['\"]tool",
                  r"block|deny|exit code 2|decision|cancel|prevent|reject|throw"),
    "call-edit": (r"updatedInput|modif(?:y|ies|ied) (?:the )?(?:tool(?:'s)? )?(?:input|arguments|args|parameters|command)"
                  r"|(?:rewrite|mutate|change|replace)s? (?:the )?(?:tool(?:'s)? )?(?:input|arguments|args|parameters)"
                  r"|tool_input|input rewrit",
                  HOOK),
    "call-rules": (r"(?:allow|deny|ask|permission|approv|prefix_rule|always_allow|policy)[^.]{0,160}"
                   r"(?:pattern|glob|prefix|path|domain|host|wildcard|regex|\*\*|Bash\(|Read\(|Write\()",
                   r"deny|rule|pattern"),
    "turn-end": (r"\bStop\b|SubagentStop|AfterAgent|agent_?end|session\.idle|stop hook|on_?stop|turn[ _-]?end"
                 r"|(?:finish|end)(?:es|ed|s)? (?:its|the|a|their) (?:turn|task|response)|task_?complete",
                 rf"{HOOK}|block|continue|decision"),
    "after-call": (r"PostToolUse|AfterTool|after[ _-]?tool|post[ _-]?tool|tool\.execute\.after|after(?:FileEdit|Shell"
                   r"|MCP)|tool_result",
                   rf"{HOOK}|format|run"),
}


POINTS = {("call-hook", "blocks"): ("call", "call-hook"), ("call-rules", "arguments"): ("call",),
          ("after-call", "runs"): ("after",), ("turn-end", "continues"): ("end",),
          **{(d, c): ("process",) for d in ("sandbox-files", "sandbox-network") for c in ("default", "available")}}


def points_of(points_coded: str, mediation_coded: str) -> dict[str, set[str]]:
    """Each agent's points at which a mechanism can decide and act (section 2 of question E004):
    `call` (a hook that can refuse a call, or rules on its arguments), `call-hook` (a hook that sees the run and can
    refuse), `after` (a hook after a call, which can run a command), `end` (a hook that can keep the agent going) and
    `process` (an operating-system boundary on a shell's files or network, from question 006's M11)."""
    pts: dict[str, set[str]] = {}
    for path in (points_coded, mediation_coded):
        for row, c in study.load(path).items():
            agent, dim = row.split("|")
            pts.setdefault(agent, set()).update(POINTS.get((dim, c), ()))
    return pts


def needs(form: str, obj: str, merge: bool = False) -> list[set[str]]:
    """The points, any one of which enforces an exact rule of this form and object (question E004, section 3).
    `server` is the repository's host, outside every agent; with `merge`, it also gates the files handed over there."""
    if obj == "H":
        return [{"server"}]
    if obj in ("F", "U"):  # a rule on the files or the reply handed over: a gate at the end of the turn
        return [{"end"}, {"server"}] if merge and obj == "F" else [{"end"}]
    if obj == "A":
        return [{"process"}] if form == "S" else [{"call-hook"}]
    return [{"call"}] if form in ("S", "P") else [{"call-hook"}, {"after"}]  # commands


def agent_points(points_coded: str, mediation_coded: str, caps: str) -> tuple[dict[str, set[str]], set[str]]:
    """Each agent's points, and the agents whose documentation caps how often a turn-end hook keeps the agent going
    (`caps`). After the cap the end of the turn is not controlled (question E002, anchored_to_an_uncontrolled_event),
    so it is not a gate and is removed."""
    pts = points_of(points_coded, mediation_coded)
    capped = {ln.split("\t")[0] for ln in open(caps, encoding="utf-8") if ln[:1] == "V"}
    for agent in capped:
        pts[agent].discard("end")
    return pts, capped


def table(points_coded: str, mediation_coded: str, rules_coded: str, caps: str) -> int:
    pts, capped = agent_points(points_coded, mediation_coded, caps)
    print(f"turn-end gates capped: {' '.join(sorted(capped, key=lambda a: int(a[1:])))}")
    codes = study.load(points_coded)
    for dim in study.DIMENSIONS:
        cnt = Counter(c for r, c in codes.items() if r.endswith("|" + dim))
        print(f"{dim}: " + ", ".join(f"{k} {v}" for k, v in cnt.most_common()))
    for p in ("call", "call-hook", "after", "end", "process"):
        print(f"point {p}: {sum(p in s for s in pts.values())} of {len(pts)} agents")
    exact = [v for v in load_rules(rules_coded).values() if v["rule"] == "R" and group(v).startswith("exact")]
    print(f"exact rules (E003): {len(exact)}")
    cells = Counter((v["form"], v["object"]) for v in exact)
    for cell, k in sorted(cells.items(), key=lambda x: -x[1]):
        print(f"  {''.join(cell)} {k}: " + " or ".join("+".join(sorted(n)) for n in needs(*cell)))
    rows = []
    for agent in sorted(pts, key=lambda a: int(a[1:])):
        have = pts[agent] | {"server"}
        covered = sum(k for (f, o), k in cells.items() if any(n <= have for n in needs(f, o)))
        merged = sum(k for (f, o), k in cells.items() if any(n <= have for n in needs(f, o, merge=True)))
        rows.append((agent, covered, merged))
        print(f"  {agent}: {' '.join(sorted(pts[agent])) or '-'}; exact rules with a point: {covered}, "
              f"counting the merge for files: {merged} of {len(exact)}")
    for i, what in ((1, "a point"), (2, "a point, counting the merge for files,")):
        print(f"agents with {what} for every exact rule: {sum(1 for r in rows if r[i] == len(exact))} of {len(rows)}")
    return 0


if __name__ == "__main__":
    cmd, rest = sys.argv[1:2], sys.argv[2:]
    if cmd == ["sheet"] and len(rest) == 2 and rest[0] in med.PART:
        sys.exit(med.sheet(*rest))
    if cmd == ["table"] and len(rest) == 4:
        sys.exit(table(*rest))
    sys.exit(study.main())
