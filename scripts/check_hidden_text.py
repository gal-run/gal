#!/usr/bin/env python3
"""Find what a person reviewing this repository does not see but an AI agent reads or loads.

Checks every file tracked by git (or the files and folders given) for
  - characters that do not show: format characters (category Cf: zero-width characters, bidirectional controls, the
    Unicode tag block U+E0000 to U+E007F, which can spell out ASCII invisibly), control characters other than tab and
    line breaks (Cc), private-use characters (Co), variation selectors, and the blank letters that render as nothing
    (U+034F, U+115F, U+1160, U+2800, U+3164, U+FFA0). A byte-order mark at the very start of a file is allowed;
  - text that is not valid UTF-8 (binary files, which contain NUL bytes, are skipped);
  - comments in Markdown, HTML and SVG files, which a rendered page does not show: `<!-- ... -->`, including one left
    open at the end of a file, and Markdown's link-reference comments such as `[//]: # (text)`;
  - agent configuration files: files that AI coding agents load by themselves when they open a checkout (instruction
    files such as CLAUDE.md or .cursorrules, settings, hooks, MCP server lists, skills). The only ones allowed are the
    root AGENTS.md and GEMINI.md, which this repository maintains. Anything else of that kind, arriving in a pull
    request, would be loaded as instructions by the next agent that opens the checkout.

Collected data is checked like everything else: a finding in it is evidence to review, not to hide.

Usage, from the repository root (paths are matched from there):
  python3 -I scripts/check_hidden_text.py [PATH ...]   exit 0: clean, 1: findings, 2: a path does not exist
"""
from __future__ import annotations

import re
import subprocess
import sys
import unicodedata
from pathlib import Path

COMMENT = re.compile(r"<!--(?:.*?-->|.*\Z)", re.S)
LINK_COMMENT = re.compile(r"^ {0,3}\[[^\]\n]*\]:[ \t]*(?:#|<>)(?:[ \t].*)?$", re.M)
COMMENT_SUFFIXES = {".md", ".markdown", ".html", ".htm", ".svg"}
BLANK_LETTERS = {0x034F, 0x115F, 0x1160, 0x2800, 0x3164, 0xFFA0}
ALLOWED_CONTROLS = {"\t", "\n", "\r"}

# Files and folders that coding agents load on their own (see question 001's measurement of each agent's files).
AGENT_FILES = {"AGENTS.md", "AGENT.md", "CLAUDE.md", "CLAUDE.local.md", "GEMINI.md", "QWEN.md", "KIMI.md", "MUSE.md",
               ".cursorrules", ".windsurfrules", ".clinerules", ".goosehints", ".rules", ".hermes.md", ".mcp.json",
               "mcp.json", "opencode.json", "opencode.jsonc", "copilot-instructions.md", "CONVENTIONS.md", "SKILL.md",
               ".aider.conf.yml"}
AGENT_DIRS = {".claude", ".codex", ".cursor", ".gemini", ".antigravity", ".github/instructions", ".github/prompts",
              ".github/agents", ".vscode", ".windsurf", ".devin", ".kiro", ".amp", ".zed",
              ".opencode", ".factory", ".pi", ".omp", ".grok", ".vibe", ".qwen", ".kimi", ".muse", ".hermes",
              ".kilocode", ".roo", ".continue", ".junie", ".agents", ".clinerules"}
ALLOWED_AGENT_FILES = {"AGENTS.md", "GEMINI.md"}


def hidden_chars(text: str):
    for i, ch in enumerate(text):
        cat, cp = unicodedata.category(ch), ord(ch)
        if i == 0 and ch == "\ufeff":
            continue
        if (cat in ("Cf", "Co") or (cat == "Cc" and ch not in ALLOWED_CONTROLS) or cp in BLANK_LETTERS
                or 0xFE00 <= cp <= 0xFE0F or 0xE0100 <= cp <= 0xE01EF):
            yield i, f"U+{cp:04X} {unicodedata.name(ch, f'unnamed character, category {cat}')}"


def agent_file(name: str) -> bool:
    if name in ALLOWED_AGENT_FILES:
        return False
    return Path(name).name in AGENT_FILES or any(f"/{d}/" in f"/{name}" for d in AGENT_DIRS)


def findings(name: str):
    if agent_file(name):
        yield 1, "agent configuration file: an agent opening this checkout would load it"
    data = Path(name).read_bytes()
    if b"\x00" in data:
        return  # binary: images, video, fonts
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as e:
        yield data.count(b"\n", 0, e.start) + 1, f"not valid UTF-8 at byte {e.start}"
        text = data.decode("utf-8", "replace")
    for i, what in hidden_chars(text):
        yield text.count("\n", 0, i) + 1, what
    if Path(name).suffix.lower() in COMMENT_SUFFIXES:
        for m in COMMENT.finditer(text):
            yield text.count("\n", 0, m.start()) + 1, f"comment: {m.group(0)[:60]!r}"
        for m in LINK_COMMENT.finditer(text):
            yield text.count("\n", 0, m.start()) + 1, f"link-reference comment: {m.group(0)[:60]!r}"


def files(argv: list[str]) -> list[str]:
    """The paths to check: every file git tracks, or the files given and every file inside the folders given."""
    if not argv:
        out = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True).stdout
        return [n for n in out.decode("utf-8", "surrogateescape").split("\0") if n]
    names = []
    for a in argv:
        p = Path(a)
        names += [str(f) for f in sorted(p.rglob("*")) if f.is_file() and ".git" not in f.parts] if p.is_dir() else [a]
    return names


def main(argv: list[str]) -> int:
    missing = [a for a in argv if not Path(a).exists()]
    if missing:
        print(f"no such file or folder: {', '.join(missing)}", file=sys.stderr)
        return 2
    names = files(argv)
    count = 0
    for name in names:
        if not Path(name).is_file():  # a submodule or a file deleted but not yet staged
            continue
        for line, what in findings(name):
            print(f"{name}:{line}: {what}")
            count += 1
    print(f"{count} finding(s) in {len(names)} file(s)", file=sys.stderr)
    return 1 if count else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
