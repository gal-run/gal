#!/usr/bin/env python3
"""Code measurement M8 of question 004: what each agent reads that was written for another agent.

The same commands as code_composition.py (sheet, show, find, check, code, agree), with question 004's codebook and items.

Usage (from research/agent-configuration):
  python3 scripts/code_portability.py sheet 004-what-is-portable/data/portability-20261214.json \
      002-what-are-the-parts/data/mechanisms-coded-20261213.tsv > /tmp/m8-sheet.jsonl
  python3 scripts/code_portability.py code /tmp/m8-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m8-coder-b.tsv
  python3 scripts/code_portability.py agree 004-what-is-portable/data/portability-coded-20261214.tsv /tmp/m8-coder-b.tsv
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import code_composition as study  # noqa: E402

READ = ("reads", "reads-with-limits", "imports")
study.CODEBOOK = Path(__file__).with_name("codebook-portability.md")
# item: (the 002 kinds it concerns, its codes besides not-documented and its no- code)
study.DIMENSIONS = {
    "agents-md": (("instruction-file",), ("reads", "reads-with-limits"), "no-files"),
    "claude-md": (("instruction-file",), ("own-format", *READ), "no-files"),
    "other-instruction-files": (("instruction-file",), READ, "no-files"),
    "skill-format": (("skill",), ("reads", "reads-with-limits"), "no-skills"),
    "foreign-skill-paths": (("skill",), ("own-format", *READ), "no-skills"),
    "mcp-config": (("mcp-server",), ("same-shape", "other-shape", "imports"), "no-mcp"),
    "plugin-format": (("plugin",), ("own-format", *READ), "no-plugins"),
    "hook-format": (("hook",), ("own-format", *READ), "no-hooks"),
    "command-agent-files": (("command", "subagent"), ("own-format", *READ), "no-definitions"),
    "import-tool": (("settings-file",), ("imports",), "no-settings"),
}
study.__doc__ = __doc__

if __name__ == "__main__":
    sys.exit(study.main())
