#!/usr/bin/env python3
"""Render a term-usage JSON file (from term_usage.py) as the Markdown table used in the research text.

Usage (from research/agent-configuration):
  python3 scripts/usage_table.py 001-what-is-it-called/data/term-usage-20261210.json
"""
from __future__ import annotations

import json
import sys

GROUPS = [
    ("Umbrella candidates", ["agent configuration", "agentic configuration", "harness configuration",
                             "agent customization", "agent extensions", "agent setup", "AI configuration"]),
    ("Practice words", ["harness engineering", "context engineering", "agent harness"]),
    ("One mechanism", ["context files", "custom instructions", "agent instructions", "rules files", "agent rules",
                       "agent manifest", "agentic coding manifest", "agent skills", "agent plugins", "agent settings"]),
]


def cell(row: dict, *path: str) -> str:
    node = row
    for key in path:
        node = node.get(key, {}) if isinstance(node, dict) else {}
    value = node.get("count") if isinstance(node, dict) else None
    return "n/a" if value is None else f"{value:,}"


def main() -> int:
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    print("| Term | arXiv 2024 | arXiv 2025 | arXiv 2026 | HN 2024 | HN 2025 | HN 2026 | GitHub repos |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for title, terms in GROUPS:
        print(f"| *{title}* | | | | | | | |")
        for term in terms:
            row = data["terms"].get(term)
            if row is None:
                continue
            print(f"| {term} | {cell(row, 'arxiv', '2024')} | {cell(row, 'arxiv', '2025')} "
                  f"| {cell(row, 'arxiv', '2026')} "
                  f"| {cell(row, 'hn', '2024')} | {cell(row, 'hn', '2025')} | {cell(row, 'hn', '2026')} "
                  f"| {cell(row, 'github_repos')} |")
    print()
    print(f"Measured {data['started']} to {data['finished']}. arXiv: computer-science categories, by submission year; "
          "HN: stories and comments, by year; GitHub: repositories whose name, description or README contains "
          "the phrase.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
