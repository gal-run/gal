#!/usr/bin/env python3
"""Find what each of the 27 agents documents about how its configuration composes (measurement M7 of question 003).

Question 002 found the parts: nine effects, five triggers. Question 003 asks how parts that apply at the same time
combine: several instruction files, the same setting at several scopes, an allow rule against a deny rule, several hooks
on one event, two skills with one name. This script reads the same documentation as M6 (standard_adoption.vendor_corpus),
with the link filter widened once more to pages on precedence, scopes and administration, since that is where the rules
of combination are written.

For each DIMENSION below it finds windows of text where a word of combination (precedence, merged, overrides, first
match) stands near a word for the parts concerned (settings, instruction files, hooks), counts them, and keeps up to
KEEP, those with a cue first, so a coder can read what the documentation says. It stores counts, hashes and snippets,
not the vendors' pages.

A window is a lead, not evidence. What each agent documents for each dimension is coded from the snippets and the kept
text in 003-how-do-the-parts-compose/data/composition-coded-YYYYMMDD.tsv; "not documented" means not found in the
documentation read that day, not "not done".

Usage (from research/agent-configuration):
  python3 scripts/composition.py --out 003-how-do-the-parts-compose/data/composition-YYYYMMDD.json --keep-text /tmp/m7-text
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from mechanisms import RELEVANT as M6_RELEVANT, keep_text_dir  # noqa: E402
from standard_adoption import AGENTS, end_run, start_run, vendor_corpus  # noqa: E402

RELEVANT = re.compile(M6_RELEVANT.pattern + r"|precedence|priorit|hierarch|scope|location|order|merg|overrid|level|"
                      r"enterprise|admin|managed", re.I)
MAX_PAGES = 60
WIDTH = 220  # characters on each side of the anchor word
KEEP = 6

INSTRUCTION = (r"AGENTS\.md|CLAUDE\.md|GEMINI\.md|QWEN\.md|copilot-instructions|\.goosehints|instructions?|rules?\b|"
               r"steering|memory files?|context files?")
SETTINGS = r"settings?|config(?:uration)?\b|\.json\b|\.toml\b|\.ya?ml\b|scopes?\b"
DEFINITIONS = r"skills?|commands?|subagents?|agents?\b|prompts?|workflows?|MCP|servers?|plugins?|modes?"

# dimension: (anchor, near). A window counts when the anchor matches and `near` matches within WIDTH characters of it.
DIMENSIONS = {
    "instruction-load": (r"concatenat|combin|merg|append|together|hierarch|nearest|closest|parent director|subdirector|"
                         r"nested|walk|from the root|all (?:of )?(?:the|these) files", INSTRUCTION),
    "instruction-conflict": (r"conflict|contradict|inconsisten|takes? precedence|overrid|\bwins?\b|later in|appear later|"
                             r"follow either", INSTRUCTION),
    "settings-precedence": (r"precedence|priorit|overrid|hierarch|\bwins?\b|takes? effect|higher|lower|in (?:this|the "
                            r"following) order", SETTINGS),
    "list-merge": (r"merg|concatenat|union|combin|append|replac",
                   r"arrays?|lists?|allow|deny|permissions?|mcpServers|servers|tools"),
    "permission-conflict": (r"\bdeny\b|denied|\bblock|disallow|forbid|refus",
                            r"precedence|priorit|overrid|\bwins?\b|first match|match(?:es|ing)? first|in order|"
                            r"evaluat|most specific|regardless|always"),
    "managed-precedence": (r"managed|enterprise|organi[sz]ation(?:al)? (?:polic|settings)|admin(?:istrator)?s?\b|"
                           r"system-?wide|/etc/", r"overrid|precedence|cannot be|can ?not be|highest|priorit|locked|"
                                                  r"enforced|\bwins?\b|take effect"),
    "hook-combination": (r"\bhooks?\b", r"multiple|several|all matching|each matching|parallel|sequen|in order|in turn|"
                                        r"any (?:hook|of them)|chain|merged|combined|both|first"),
    "name-collision": (r"same name|duplicate|conflict|collision|shadow|namespac|takes? precedence|overrid|priorit",
                       DEFINITIONS),
}
CUE = re.compile(r"precedence|overrid|\bwins?\b|merged|concatenat|in order|first match|regardless|cannot be|same name|"
                 r"conflict|highest|lowest", re.I)


def windows(anchor: str, near: str, text: str) -> tuple[int, list[str]]:
    """Every anchor hit with `near` inside its window is counted; the kept windows are distinct, those with a cue first."""
    found = []
    for m in re.finditer(anchor, text, re.I):
        w = text[max(0, m.start() - WIDTH):m.end() + WIDTH]
        if re.search(near, w, re.I):
            found.append(re.sub(r"\s+", " ", w).strip())
    distinct = list(dict.fromkeys(found))
    ranked = [w for w in distinct if CUE.search(w)] + [w for w in distinct if not CUE.search(w)]
    return len(found), ranked[:KEEP]


def main() -> int:
    keep = keep_text_dir()
    args, out = start_run(__doc__, {"relevant": RELEVANT.pattern, "max_pages": MAX_PAGES, "width": WIDTH,
                                    "dimensions": {k: {"anchor": a, "near": n} for k, (a, n) in DIMENSIONS.items()}})
    for agent, info in AGENTS.items():
        if args.only and agent not in args.only:
            continue
        text, pages = vendor_corpus(info, RELEVANT, MAX_PAGES)
        rec = {"docs": info["docs"], "pages": pages, "chars": len(text), "dimensions": {}}
        for dim, (anchor, near) in DIMENSIONS.items():
            n, snips = windows(anchor, near, text)
            rec["dimensions"][dim] = {"count": n, "snippets": snips}
        out["agents"][agent] = rec
        if keep:
            (keep / (agent.split()[0] + ".txt")).write_text(text, encoding="utf-8")
        print(f"{agent:22} pages {len(pages):3} chars {len(text):9} | "
              + " ".join(f"{k}:{rec['dimensions'][k]['count']}" for k in DIMENSIONS), file=sys.stderr, flush=True)
    end_run(args, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
