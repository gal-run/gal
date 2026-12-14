#!/usr/bin/env python3
"""Find what each of the 27 agents documents about reading configuration written for another agent (measurement M8 of
question 004).

Question 002 found the parts and question 003 how they combine. Question 004 asks which parts move between agents: an
item written for one agent (an instruction file, a skill, an MCP server entry, a plugin, a hook, a command) that
another agent reads in place, reads with changes, or converts with an import tool. This script reads the same
documentation as M7 (standard_adoption.vendor_corpus), with the link filter widened to pages on compatibility,
migration and importing, since that is where an agent says what else it reads.

For each ITEM below it finds windows of text where a name of the item (AGENTS.md, .claude/skills, mcpServers) stands
near a word of reading or compatibility, counts them, and keeps up to KEEP, those with a cue first, so a coder can read
what the documentation says. It stores counts, hashes and snippets, not the vendors' pages.

A window is a lead, not evidence. What each agent documents for each item is coded from the snippets and the kept text
in 004-what-is-portable/data/portability-coded-YYYYMMDD.tsv; "not documented" means not found in the documentation read
that day, not "not done".

Usage (from research/agent-configuration):
  python3 scripts/portability.py --out 004-what-is-portable/data/portability-YYYYMMDD.json --keep-text /tmp/m8-text
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from composition import RELEVANT as M7_RELEVANT, windows  # noqa: E402
from mechanisms import keep_text_dir  # noqa: E402
from standard_adoption import AGENTS, end_run, start_run, vendor_corpus  # noqa: E402

RELEVANT = re.compile(M7_RELEVANT.pattern + r"|compat|migrat|import|interop|switch|other (?:tools|agents)|claude|"
                      r"cursor|standard", re.I)
MAX_PAGES = 70

READS = (r"reads?|load(?:s|ed)?|support(?:s|ed)?|recogni[sz]|discover|pick(?:s|ed)? up|also|fall(?:s)? ?back|"
         r"compatib|honou?r|respect|same format|import|migrat|convert|instead of|as well as|in addition")

# item: (anchor, near). A window counts when the anchor matches and `near` matches within the window around it.
ITEMS = {
    "agents-md": (r"\bAGENTS\.md\b", READS),
    "claude-md": (r"\bCLAUDE\.md\b|\.claude/rules", READS),
    "other-instruction-files": (r"\.cursorrules|\.cursor/rules|\bGEMINI\.md\b|copilot-instructions\.md|\.windsurfrules|"
                                r"\.clinerules|\bQWEN\.md\b|\.goosehints|\bCONVENTIONS\.md\b|\.rules\b", READS),
    "skill-format": (r"\bSKILL\.md\b|Agent Skills|agentskills", r"format|standard|spec|compatib|frontmatter|open|same"),
    "foreign-skill-paths": (r"\.claude/skills|\.agents/skills|\.codex/skills|\.github/skills|\.cursor/skills|"
                            r"~/\.claude\b", READS),
    "mcp-config": (r"mcpServers|\bmcp\.json\b|\.mcp\.json|claude_desktop_config",
                   r"format|same|compatib|import|claude|cursor|copy|paste|standard|existing"),
    "plugin-format": (r"plugin\.json|\.claude-plugin|marketplace\.json|Agent Plugins|Claude Code plugins?",
                      r"compatib|format|standard|install|import|same|read"),
    "hook-format": (r"\bhooks?\b", r"Claude Code|compatib|same (?:format|schema|events?)|import|\.claude/settings|"
                                   r"PreToolUse|PostToolUse"),
    "command-agent-files": (r"\.claude/commands|\.claude/agents|\.cursor/commands|\.github/prompts|\.codex/prompts",
                            READS),
    "import-tool": (r"\bimport(?:s|ed|ing)?\b|\bmigrat\w*", r"Claude Code|Cursor|Codex|Copilot|Gemini CLI|Windsurf|Cline|"
                                                         r"from (?:another|other) (?:tool|agent)s?|existing (?:rules|"
                                                         r"config|settings)"),
}


def main() -> int:
    keep = keep_text_dir()
    args, out = start_run(__doc__, {"relevant": RELEVANT.pattern, "max_pages": MAX_PAGES,
                                    "items": {k: {"anchor": a, "near": n} for k, (a, n) in ITEMS.items()}})
    for agent, info in AGENTS.items():
        if args.only and agent not in args.only:
            continue
        text, pages = vendor_corpus(info, RELEVANT, MAX_PAGES)
        rec = {"docs": info["docs"], "pages": pages, "chars": len(text), "items": {}}
        for item, (anchor, near) in ITEMS.items():
            n, snips = windows(anchor, near, text)
            rec["items"][item] = {"count": n, "snippets": snips}
        out["agents"][agent] = rec
        if keep:
            (keep / (agent.split()[0] + ".txt")).write_text(text, encoding="utf-8")
        print(f"{agent:22} pages {len(pages):3} chars {len(text):9} | "
              + " ".join(f"{k}:{rec['items'][k]['count']}" for k in ITEMS), file=sys.stderr, flush=True)
    end_run(args, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
