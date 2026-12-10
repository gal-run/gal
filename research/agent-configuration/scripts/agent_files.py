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
  settings     a JSON, JSONC, TOML or YAML file whose name holds settings or config, or is the agent's own name
               (settings.json, config.toml, opencode.json).

For each agent it counts every name and keeps up to four snippets for each of its most frequent names, those with a cue
such as "reads", "loads" or "default" first. It stores counts and snippets, not the vendors' pages. Which file is each
agent's own is coded from the snippets, in 001-what-is-it-called/data/agent-files-coded-YYYYMMDD.tsv.

Usage (from research/agent-configuration):
  python3 scripts/agent_files.py --out 001-what-is-it-called/data/agent-files-YYYYMMDD.json
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from standard_adoption import AGENTS, now, vendor_corpus, write_json  # noqa: E402

PATH = r"(?:~/|\./)?(?:[\w.-]+/)*"
KINDS = {
    "instruction": re.compile(PATH + r"(?:[A-Z][A-Z_-]*[A-Z]\.md|[\w.-]*(?:rules|hints|instructions|steering)"
                              r"(?:[\w.-]*\.md\b|/|\b))"),
    "settings": re.compile(PATH + r"[\w.-]*(?:settings|config|opencode|goose)[\w.-]*\.(?:jsonc?|toml|ya?ml)\b"),
}
CUE = re.compile(r"\b(reads?|loads?|loaded|looks? for|by default|default|automatically|picks? up|discover\w*|"
                 r"stored?|located|lives?|in your project|at the root|global|user-level|precedence)\b", re.I)
TOP, KEEP = 8, 4


def names(kind: str, text: str) -> Counter:
    found = Counter(m.group(0).rstrip(".") for m in KINDS[kind].finditer(text))
    # a bare word such as "rules/" or "instructions" is a topic, not a file name
    return Counter({n: c for n, c in found.items() if re.search(r"[./]|[A-Z]\.md$", n) and len(n) > 3})


def snippets(name: str, text: str) -> list[str]:
    hits = re.finditer(r"(?<![\w.-])" + re.escape(name) + r"(?![\w-])", text)
    windows = list(dict.fromkeys(re.sub(r"\s+", " ", text[max(0, m.start() - 140):m.end() + 140]).strip()
                                 for m in hits))
    return ([w for w in windows if CUE.search(w)] + [w for w in windows if not CUE.search(w)])[:KEEP]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = {"started": now(), "patterns": {k: p.pattern for k, p in KINDS.items()}, "agents": {}}
    for agent, info in AGENTS.items():
        text, pages = vendor_corpus(info)
        rec = {"docs": info["docs"], "pages": pages, "chars": len(text)}
        for kind in KINDS:
            counted = names(kind, text)
            rec[kind] = [{"name": n, "count": c, "snippets": snippets(n, text)} for n, c in counted.most_common(TOP)]
        out["agents"][agent] = rec
        print(f"{agent:20} pages {len(pages):3} chars {len(text):9} | "
              + " | ".join(", ".join(f"{d['name']}:{d['count']}" for d in rec[k][:4]) for k in KINDS), file=sys.stderr)
    out["finished"] = now()
    write_json(out, args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
