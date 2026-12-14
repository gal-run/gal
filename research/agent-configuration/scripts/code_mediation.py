#!/usr/bin/env python3
"""Code measurement M11 of question 006: what reaches an effect.

M11 reads no new text. It codes the 27 agents' documentation as read by question 004's M8 (four dimensions: whether
file and host rules reach shell commands, whether an operating-system boundary limits a shell's files and network,
and whether the documentation names what its boundaries leave out) and the 17 specifications as read by question
005's M10 (two dimensions: what a rule names, and whether the specification addresses one effect reached through
several tools). Codebook: codebook-mediation.md.

The same commands as code_composition.py (show, find, check, code, agree), with a sheet per part:
  python3 scripts/code_mediation.py sheet agents /tmp/m8-text > /tmp/m11-agents.jsonl
  python3 scripts/code_mediation.py sheet proposals /tmp/m10-text > /tmp/m11-proposals.jsonl
  python3 scripts/code_mediation.py code /tmp/m11-agents.jsonl --model claude-sonnet-5-5 > /tmp/m11-agents-coder-b.tsv
  python3 scripts/code_mediation.py agree 006-what-must-a-standard-guarantee/data/mediation-agents-coder-a-20261214.tsv /tmp/m11-agents-coder-b.tsv
  python3 scripts/code_mediation.py check 006-what-must-a-standard-guarantee/data/mediation-agents-coded-20261214.tsv /tmp/m11-agents.jsonl /tmp/m8-text
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import code_composition as study  # noqa: E402
from code_mechanisms import row_id, rows_of, text_of, windows  # noqa: E402
from code_standards import ask  # noqa: E402  (importing it sets question 005's codebook; set 006's below)
from standard_adoption import AGENTS  # noqa: E402
from standards import CANDIDATES  # noqa: E402

study.CODEBOOK = Path(__file__).with_name("codebook-mediation.md")
SANDBOX = ("default", "available")
study.DIMENSIONS = {
    "rules-reach-shell": ((), ("some", "none"), "no-text"),
    "sandbox-files": ((), SANDBOX, "no-text"),
    "sandbox-network": ((), SANDBOX, "no-text"),
    "outside-named": ((), ("names",), "no-text"),
    "vocabulary-level": ((), ("tools", "effects", "both"), "no-text"),
    "channel": ((), ("addresses",), "no-text"),
}
PART = {"agents": ("rules-reach-shell", "sandbox-files", "sandbox-network", "outside-named"),
        "proposals": ("vocabulary-level", "channel")}

SHELL = r"(?:shell|bash|terminal|command|script|subprocess|child process)"
MARKERS = {  # dimension: (the pattern whose windows are shown, the words that rank a window first)
    "rules-reach-shell": (rf"(?:permission|deny|allow|read|edit|fetch) rules?[^.]{{0,200}}{SHELL}"
                          rf"|{SHELL}[^.]{{0,200}}(?:permission|deny) rules?|equivalent shell|bypass",
                          r"rule"),
    "sandbox-files": (r"sandbox[^.]{0,200}(?:file ?system|files?|writ|read|path|folder|director)"
                      r"|landlock|seatbelt|bubblewrap|\bbwrap\b|sandbox-exec|seccomp",
                      rf"{SHELL}|default|enable"),
    "sandbox-network": (r"sandbox[^.]{0,200}(?:network|domain|host|proxy|egress)"
                        rf"|network (?:access|proxy|policy|rules?)[^.]{{0,200}}{SHELL}",
                        rf"{SHELL}|default|enable"),
    "outside-named": (r"(?:not|never|aren't|isn't|doesn't|don't|does not|do not) (?:be )?(?:sandboxed|covered|filtered|"
                      r"confined|isolated|apply)|outside (?:the|this|of the) (?:sandbox|boundary|proxy)"
                      r"|remain outside|not a complete",
                      r"sandbox|rule|proxy"),
    "vocabulary-level": (r"tool_?name|toolName|matcher|\baction(?:s)? (?:vocabulary|kind|type|profile)|kind\b"
                         r"|resource|\bpaths?\b|domain|\bhost|\buri\b|pattern",
                         r"match|rule|polic"),
    "channel": (rf"sandbox|{SHELL}[^.]{{0,160}}(?:file|path|network|host)|bypass|circumvent|indirect",
                r"sandbox|bypass|shell"),
}
KEEP, WIDTH = 6, 220


def sheet(part: str, text_dir: str) -> int:
    """One row per (agent, dimension) or (specification, dimension), with up to six windows of the kept text."""
    subjects = AGENTS if part == "agents" else CANDIDATES
    for subject in subjects:
        text = text_of(text_dir, subject)
        for dim in PART[part]:
            pattern, cue = MARKERS[dim]
            wins = windows(text, pattern, WIDTH)
            wins.sort(key=lambda w: not re.search(cue, w, re.I))  # stable: windows with a cue first, in text order
            print(json.dumps({"row": row_id(subject, dim), "agent": subject, "dimension": dim,
                              "codes": study.codes_of(dim), "002": {}, "count": len(wins), "snippets": wins[:KEEP]},
                             ensure_ascii=False))
    return 0


def code(sheet_file: str, model: str) -> int:
    """Coder B, one agent or specification per call, blind to coder A, as in code_standards.py."""
    book = study.CODEBOOK.read_text(encoding="utf-8")
    by: dict[str, list[dict]] = {}
    for r in rows_of(sheet_file):
        by.setdefault(r["agent"], []).append(r)
    for subj, chunk in by.items():
        lines = "\n\n".join(f"ROW {r['dimension']} (windows: {r['count']})\n" + "\n".join(f"- {s}" for s in r["snippets"])
                            for r in chunk)
        codes = "; ".join(f"{r['dimension']}: {', '.join(c for c in r['codes'] if c != 'no-text')}" for r in chunk)
        prompt = (f"{book}\n\n## Rows to code: {subj} ({len(chunk)} rows)\n\nEach row gives its dimension, how many "
                  f"windows of the text matched its marker, and up to six of them.\n\n{lines}\n\nAnswer with exactly "
                  f"one line per row and nothing else: `dimension<TAB>code`, the dimension written exactly as after "
                  f"ROW, the code one of: {codes}.")

        def key(dim: str, c: str, subj: str = subj) -> str | None:
            dim = dim.split("|")[-1]
            return row_id(subj, dim) if dim in study.DIMENSIONS and c in study.codes_of(dim) else None

        if not ask(subj, chunk, prompt, model, key):
            return 1
    return 0


study.sheet, study.code = sheet, code

if __name__ == "__main__":
    cmd, rest = sys.argv[1:2], sys.argv[2:]
    if cmd == ["sheet"] and len(rest) == 2 and rest[0] in PART:
        sys.exit(sheet(*rest))
    sys.exit(study.main())
