#!/usr/bin/env python3
"""Find the files each of the 27 agents documents for its own configuration (measurement M5 of question 001).

M4 (standard_adoption.py) asked which open standards each agent reads. This asks what each agent reads of its own: its
instruction file (the text it puts into the model's context) and its settings file (the values the harness itself
enforces). The script reads the same documentation as M4, by the same procedure (the vendor's llms-full.txt, or its
llms.txt and the linked pages on agents, rules, instructions, context or configuration, or the Markdown documentation in
the agent's own repository), and finds every file name of two kinds:

  instruction  a Markdown file named in capitals (CLAUDE.md, AGENTS.md, GEMINI.md), or a file or folder whose name
               holds rules, hints, instructions or steering (.clinerules, .goosehints, copilot-instructions.md,
               .kiro/steering/);
  settings     a JSON, JSONC, TOML or YAML file whose name holds settings or config or the agent's name
               (settings.json, config.toml, opencode.json), or is the agent's short name (OWN_NAME: mini.yaml).

For each agent it counts every name and keeps the eight most frequent names of each kind, with up to four snippets for
each, those with a cue such as "reads", "loads" or "default" first. It stores counts and snippets, not the vendors'
pages. Which file is each agent's own is coded from the snippets, in
001-what-is-it-called/data/agent-files-coded-YYYYMMDD.tsv.

Usage (from research/agent-configuration):
  python3 scripts/agent_files.py --out 001-what-is-it-called/data/agent-files-YYYYMMDD.json
  # re-read some agents into an earlier file; each re-read agent gets its own time
  python3 scripts/agent_files.py --update FILE --only "V23 mini-swe-agent" --why "..."
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from standard_adoption import AGENTS, end_run, now, start_run, vendor_corpus  # noqa: E402

PATH = r"(?:~/|\./)?(?:[\w.-]+/)*"
KINDS = {
    "instruction": re.compile(PATH + r"(?:[A-Z][A-Z_-]*[A-Z]\.md|[\w.-]*(?:rules|hints|instructions|steering)"
                              r"(?:[\w.-]*\.md\b|/|\b))"),
    "settings": re.compile(PATH + r"[\w.-]*(?:settings|config|opencode|goose)[\w.-]*\.(?:jsonc?|toml|ya?ml)\b"),
}
# A settings file named after the agent alone, which the general pattern cannot know (mini-swe-agent: mini.yaml).
OWN_NAME = {"V23 mini-swe-agent": "mini"}
CUE = re.compile(r"\b(reads?|loads?|loaded|looks? for|by default|default|automatically|picks? up|discover\w*|"
                 r"stored?|located|lives?|in your project|at the root|global|user-level|precedence)\b", re.I)
TOP, KEEP = 8, 4


def pattern(kind: str, agent: str) -> re.Pattern:
    if kind == "settings" and agent in OWN_NAME:
        return re.compile(KINDS[kind].pattern + "|" + PATH + re.escape(OWN_NAME[agent]) + r"\.(?:jsonc?|toml|ya?ml)\b")
    return KINDS[kind]


def names(kind: str, agent: str, text: str) -> Counter:
    found = Counter(m.group(0).rstrip(".") for m in pattern(kind, agent).finditer(text))
    # a bare word such as "rules/" or "instructions" is a topic, not a file name
    return Counter({n: c for n, c in found.items() if re.search(r"[./]|[A-Z]\.md$", n) and len(n) > 3})


def snippets(name: str, text: str) -> list[str]:
    hits = re.finditer(r"(?<![\w.-])" + re.escape(name) + r"(?![\w-])", text)
    windows = list(dict.fromkeys(re.sub(r"\s+", " ", text[max(0, m.start() - 140):m.end() + 140]).strip()
                                 for m in hits))
    return ([w for w in windows if CUE.search(w)] + [w for w in windows if not CUE.search(w)])[:KEEP]


def main() -> int:
    args, out = start_run(__doc__, {"patterns": {k: p.pattern for k, p in KINDS.items()}})
    for agent, info in AGENTS.items():
        if args.only and agent not in args.only:
            continue
        text, pages = vendor_corpus(info)
        rec = {"docs": info["docs"], "pages": pages, "chars": len(text)}
        if args.update:
            rec["read_at"] = now()
        if agent in OWN_NAME:
            rec["settings_pattern"] = pattern("settings", agent).pattern
        for kind in KINDS:
            counted = names(kind, agent, text)
            rec[kind] = [{"name": n, "count": c, "snippets": snippets(n, text)} for n, c in counted.most_common(TOP)]
        out["agents"][agent] = rec
        print(f"{agent:20} pages {len(pages):3} chars {len(text):9} | "
              + " | ".join(", ".join(f"{d['name']}:{d['count']}" for d in rec[k][:4]) for k in KINDS), file=sys.stderr)
    end_run(args, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
