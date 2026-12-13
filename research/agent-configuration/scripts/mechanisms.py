#!/usr/bin/env python3
"""Find which configuration mechanisms each of the 27 agents documents (measurement M6 of question 002).

Question 001 named the layer and split it in two halves by what the harness does with each item: guidance (text the
model reads) and controls (values the harness enforces), plus tools, the shape of the loop and packaging. Question 002
asks what the parts are, agent by agent. This script reads the same documentation as M4 and M5 of question 001, by the
same procedure (standard_adoption.vendor_corpus), with one change: an agent read through its llms.txt index also gets
the index pages on hooks, permissions, sandboxes, policies, commands, workflows and modes (RELEVANT below), since
question 001 followed only pages on agents, skills, rules, instructions, context and configuration.

In that text it counts a marker for each of the KINDS below and keeps up to KEEP snippets per kind, those with a cue
such as "configure", "file", "define" or "settings" first, so a coder can see whether a mention is the mechanism. It
stores counts, hashes and snippets, not the vendors' pages.

A marker hit is a lead, not evidence of the mechanism: words like "rules", "memory", "permissions" and "plugins" have
other senses. Which agent documents which mechanism, under which name, is coded from the snippets, in
002-what-are-the-parts/data/mechanisms-coded-YYYYMMDD.tsv; "not found" means not found in the documentation read that
day, not "unsupported".

Usage (from research/agent-configuration):
  python3 scripts/mechanisms.py --out 002-what-are-the-parts/data/mechanisms-YYYYMMDD.json
  # the same, keeping each agent's documentation text outside the repository for the coder
  python3 scripts/mechanisms.py --out 002-what-are-the-parts/data/mechanisms-YYYYMMDD.json --keep-text /tmp/m6-text
  # re-read some agents into an earlier file; each re-read agent gets its own time
  python3 scripts/mechanisms.py --update FILE --only "V9 Amp" --why "..."
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from standard_adoption import AGENTS, end_run, now, start_run, vendor_corpus  # noqa: E402

# Question 001's link filter, widened to the controls half and the loop.
RELEVANT = re.compile(r"agent|skill|mcp|model context|plugin|rule|instruction|custom|context|memory|steering|"
                      r"extension|config|setting|hook|permission|sandbox|polic|security|approv|command|prompt|"
                      r"workflow|mode|ignore|exclu|tool", re.I)
MAX_PAGES = 60

# One marker per kind of mechanism, grouped by the part of the harness (question 001, P5) that consumes it. The marker
# is deliberately wide; the coder decides. Matched without regard to case.
KINDS = {
    # T3 context: text that enters the model's window
    "instruction-file": r"\b(?:AGENTS|CLAUDE|GEMINI|QWEN|KIMI|AGENT|CONVENTIONS)\.md\b|copilot-instructions\.md|"
                        r"\.goosehints\b|\binstructions? files?\b|\bcustom instructions\b|\bproject instructions\b",
    "scoped-rule": r"\.cursor/rules\b|\.clinerules\b|\.kilocode/rules\b|\.windsurf/rules\b|\.kiro/steering\b|"
                   r"\.github/instructions\b|\.instructions\.md\b|\bapplyTo\b|\bglobs?:|\bpath-(?:specific|scoped)\b|"
                   r"\bconditional rules?\b|\brules? files?\b|\bsteering files?\b",
    "skill": r"\bSKILL\.md\b|\bagent skills?\b|\bskills?\b",
    "command": r"\bslash commands?\b|\bcustom commands?\b|\.prompt\.md\b|\bprompt files?\b|\bcommands/|"
               r"\bworkflows/|\bsaved prompts?\b|\breusable prompts?\b",
    "memory": r"\bmemor(?:y|ies)\b|/memory\b|/remember\b",
    "system-prompt": r"\bsystem prompts?\b|\bSYSTEM\.md\b|\boutput styles?\b|\bappend-system-prompt\b",
    # T2 tools: what the agent can call
    "mcp-server": r"\bMCP servers?\b|\bModel Context Protocol\b|\bmcp\.json\b|\bmcpServers\b|\bmcp_servers\b",
    "tool-selection": r"\ballowed[_-]?tools\b|\bdisallowed[_-]?tools\b|\b(?:core|exclude|include|enabled|disabled)"
                      r"[_-]?tools\b|\btool (?:allow|deny)\w*|\btools?:\s*\[",
    "lsp-server": r"\bLSP\b|\blanguage servers?\b",
    # T4 control: what the harness enforces whatever the model says
    "settings-file": r"\bsettings\.json\b|\bsettings\.local\.json\b|\bconfig\.(?:toml|ya?ml|jsonc?)\b|"
                     r"\bopencode\.jsonc?\b|\bconfiguration files?\b|\bsettings files?\b",
    "permission": r"\bpermissions?\b|\bapproval(?:s| modes?| polic(?:y|ies))?\b|\bauto-?approv\w*|\byolo\b|"
                  r"\ballow ?lists?\b|\bdeny ?lists?\b|\bdeny rules?\b|\btrusted (?:folders?|commands?)\b",
    "sandbox": r"\bsandbox\w*",
    "hook": r"\bhooks?\b|\bPreToolUse\b|\bPostToolUse\b|\bbefore\w*Execution\b|\blifecycle events?\b",
    "ignore-file": r"\.(?:gemini|cursor|codeium|aider|cline|kilocode|qwen|ai|copilot|roo|kiro)ignore\b|\.aiexclude\b|"
                   r"\bcontent exclusions?\b|\bignore files?\b|\bexcluded files?\b",
    "managed-policy": r"\bmanaged[- ]settings\b|\bmanaged polic(?:y|ies)\b|\benterprise (?:polic(?:y|ies)|settings)\b|"
                      r"\badmin(?:istrator)? (?:polic(?:y|ies)|controls?|settings)\b|\bpolicy files?\b|"
                      r"\borgani[sz]ation (?:polic(?:y|ies)|settings)\b|\bsystem-wide settings\b",
    # T1 loop: further loops with their own context, tools and limits
    "subagent": r"\bsub-?agents?\b|\bcustom agents?\b|\bagent definitions?\b|\.agent\.md\b|\bagents/",
    "mode": r"\bcustom modes?\b|\bchat modes?\b|\bplan mode\b|\bagent modes?\b|\.chatmode\.md\b|\bmodes?:|"
            r"\bapproval modes?\b|\bprofiles?\b",
    "model-choice": r"\bmodel selection\b|\bdefault model\b|--model\b|\"model\"\s*:|\bmodel\s*=|\bmodel:\s|"
                    r"\bswitch(?:ing)? models?\b",
    # packaging
    "plugin": r"\bplugins?\b|\bextensions?\b|\bmarketplaces?\b",
}
PART = {"instruction-file": "T3", "scoped-rule": "T3", "skill": "T3", "command": "T3", "memory": "T3",
        "system-prompt": "T3", "mcp-server": "T2", "tool-selection": "T2", "lsp-server": "T2",
        "settings-file": "T4", "permission": "T4", "sandbox": "T4", "hook": "T4", "ignore-file": "T4",
        "managed-policy": "T4", "subagent": "T1", "mode": "T1", "model-choice": "T1", "plugin": "package"}
assert set(PART) == set(KINDS)

# Words that suggest the snippet describes the mechanism itself (a file, a setting, how to define it); used only to
# order the kept snippets for the coder, never to decide anything.
CUE = re.compile(r"\b(configur\w*|files?|folders?|director(?:y|ies)|defin\w*|creat\w*|settings?|json|toml|yaml|"
                 r"frontmatter|loads?|loaded|reads?|runs?|executes?|enforc\w*|blocks?|allows?|denies|deny|"
                 r"precedence|overrides?|project|user|global|scope\w*)\b", re.I)
KEEP = 5


def snippets(pattern: str, text: str) -> tuple[int, list[str]]:
    """All hits are counted; the kept snippets are the first distinct hits with a cue, then those without."""
    hits = list(re.finditer(pattern, text, re.I))
    windows = list(dict.fromkeys(re.sub(r"\s+", " ", text[max(0, m.start() - 160):m.end() + 160]).strip()
                                 for m in hits))
    ranked = [w for w in windows if CUE.search(w)] + [w for w in windows if not CUE.search(w)]
    return len(hits), ranked[:KEEP]


def keep_text_dir() -> Path | None:
    """--keep-text DIR: also write each agent's documentation text to DIR, for the coder to search. It is the vendors'
    text, so it stays on the coder's machine and is never committed; only counts, hashes and snippets are."""
    if "--keep-text" not in sys.argv:
        return None
    i = sys.argv.index("--keep-text")
    path = Path(sys.argv[i + 1])
    del sys.argv[i:i + 2]
    path.mkdir(parents=True, exist_ok=True)
    return path


def main() -> int:
    keep = keep_text_dir()
    args, out = start_run(__doc__, {"relevant": RELEVANT.pattern, "max_pages": MAX_PAGES,
                                    "kinds": {k: {"part": PART[k], "marker": p} for k, p in KINDS.items()}})
    for agent, info in AGENTS.items():
        if args.only and agent not in args.only:
            continue
        text, pages = vendor_corpus(info, RELEVANT, MAX_PAGES)
        rec = {"docs": info["docs"], "pages": pages, "chars": len(text), "kinds": {}}
        if args.update:
            rec["read_at"] = now()
        for kind, marker in KINDS.items():
            n, snips = snippets(marker, text)
            rec["kinds"][kind] = {"count": n, "snippets": snips}
        out["agents"][agent] = rec
        if keep:
            (keep / (agent.split()[0] + ".txt")).write_text(text, encoding="utf-8")
        print(f"{agent:22} pages {len(pages):3} chars {len(text):9} | "
              + " ".join(f"{k}:{rec['kinds'][k]['count']}" for k in KINDS), file=sys.stderr, flush=True)
    end_run(args, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
