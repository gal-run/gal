#!/usr/bin/env python3
"""List the candidates for each vendor's umbrella word, from the stored navigation (vendor_nav.py).

Part of measurement M3 of question 001. A candidate is a navigation group (a sidebar group, an llms.txt section, or the
tab a page marks as open, whose items are then the page's sidebar) whose label holds a word family, or a page whose h1
holds one. For each it prints every item under the group, or the page's h2 and h3 headings after its h1 (the headings of
a site menu rendered before the h1 are not the page's), and the kinds of mechanism those items name, found by the
patterns in KINDS. A group listed twice with the same items is printed once. The patterns only point; the coder reads
each candidate's items and records the decision, with corrections, in data/umbrella-coded-YYYYMMDD.tsv. Settings,
permissions, models, themes and keys are not kinds: they are what a settings page holds, and a group of them alone is
not the umbrella of the mechanisms. In the output a character nobody sees is written as its escape (\\u200b), and a
heading loses the screen-reader text "Copy Anchor Link" that one site appends to every heading.

Usage (from research/agent-configuration):
  python3 scripts/umbrella_candidates.py 001-what-is-it-called/data/vendor-nav-YYYYMMDD.json > candidates.tsv
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from standard_adoption import is_hidden  # noqa: E402

FAMILIES = {"customize": r"customi[sz]", "configuration": r"configur|\bconfig\b", "extend": r"\bextend",
            "context engineering": r"context engineering"}
KINDS = {
    "instructions": r"AGENTS\.md|CLAUDE\.md|GEMINI\.md|QWEN\.md|\.hermes\.md|instruction|memor(y|ies)\b|context files?"
                    r"|steering|\brules\b|project context",
    "skills": r"\bskills?\b",
    "MCP": r"\bMCP\b|model context protocol|custom tools",
    "hooks": r"\bhooks?\b",
    "subagents": r"sub-?agents?|custom agents|\bagents\b(?!\.md)|\bdroids\b",
    "plugins": r"\bplugins?\b|\bpackages?\b|\bextensions?\b",
    "commands": r"\bcommands?\b(?!-line)|prompt (files|templates)|\bworkflows?\b",
}


def kinds(items: list[str]) -> list[str]:
    return [k for k, p in KINDS.items() if any(re.search(p, i, re.I) for i in items)]


def families(label: str) -> list[str]:
    return [f for f, p in FAMILIES.items() if re.search(p, label, re.I)]


def groups(lines: list[str]):
    """(label, items) for each line followed by more deeply indented lines, or, for a label (a line marked "# ") whose
    links sit at its own depth, as some sidebars render them, by the links that follow it up to the next label."""
    indent = [len(ln) - len(ln.lstrip(" ")) for ln in lines]
    for i, ln in enumerate(lines):
        flat = ln.lstrip().startswith("# ") and i + 1 < len(lines) and indent[i + 1] == indent[i]
        items = []
        for j in range(i + 1, len(lines)):
            if indent[j] < indent[i] or (indent[j] == indent[i] and (not flat or lines[j].lstrip().startswith("# "))):
                break
            items.append(clean(lines[j]))
        if items:
            yield clean(ln), items


def clean(line: str) -> str:
    text = re.sub(r"\s+", " ", line).strip().removeprefix("# ").removeprefix("* ").removesuffix(" Copy Anchor Link")
    while text and (text[-1].isspace() or is_hidden(text[-1])):  # a heading's trailing anchor mark
        text = text[:-1]
    return "".join(json.dumps(c)[1:-1] if is_hidden(c) else c for c in text)


def open_tab(navs: list[dict]):
    """(label, sidebar lines) for a current link in a flat bar of tabs, the sidebar being the page's other navigation
    element that marks a current link (the page itself)."""
    for n in navs:
        flat = len({len(x) - len(x.lstrip(" ")) for x in n["lines"]}) == 1
        for ln in n["lines"] if flat else []:
            if ln.lstrip().startswith("* "):
                side = [m for m in navs if m is not n and m["lines"] != n["lines"]
                        and any(x.lstrip().startswith("* ") for x in m["lines"])]
                if side:
                    yield clean(ln), [clean(x) for x in side[0]["lines"]]


def main() -> int:
    vendors = json.load(open(sys.argv[1], encoding="utf-8"))["vendors"]
    print("vendor\tsource\tlabel\tfamilies\tkinds\tn_items\titems")
    for vendor, rec in vendors.items():
        found = []
        for page in rec.get("pages", []):
            navs = page.get("navs", [])
            found += [("tab", label, items) for label, items in open_tab(navs)]
            found += [("nav", label, items) for n in navs for label, items in groups(n["lines"])]
        found += [("llms.txt", label, items) for label, items in groups(rec.get("llms_txt", {}).get("lines", []))]
        for page in rec.get("pages", []):
            heads = page["headings"]
            first = next((i for i, h in enumerate(heads) if h.startswith("h1 ")), None)
            if first is not None:
                found.append((f"page {page['url']}", clean(heads[first][3:]),
                              [clean(h[3:]) for h in heads[first + 1:] if h[:2] in ("h2", "h3")]))
        seen = set()
        for src, label, items in found:
            fam = families(label)
            if fam and (src, label, tuple(items)) not in seen:
                seen.add((src, label, tuple(items)))
                print(f"{vendor}\t{src}\t{label}\t{', '.join(fam)}\t{', '.join(kinds(items))}\t{len(items)}\t"
                      + " | ".join(items))
    return 0


if __name__ == "__main__":
    sys.exit(main())
