#!/usr/bin/env python3
"""Find what a person reviewing this repository does not see but an AI agent reads or loads.

Checks every file tracked by git, every file of one commit (--rev), or the files and folders given, for
  - characters that do not show, or that move text: format characters (category Cf: zero-width characters,
    bidirectional controls, the Unicode tag block U+E0000 to U+E007F, which can spell out ASCII invisibly), control
    characters other than tab and line breaks (Cc), a carriage return without a line feed (a terminal writes what
    follows over the line), line and paragraph separators (Zl, Zp), private-use characters (Co), variation selectors
    (U+FE00 to U+FE0F, U+E0100 to U+E01EF, and the Mongolian ones) and the letters that render as nothing (U+034F,
    U+115F, U+1160, U+17B4, U+17B5, U+2800, U+3164, U+FFA0). A byte-order mark at the very start of a file is
    allowed. File names are checked for the same characters;
  - text that is not valid UTF-8, and NUL bytes in any file but an image, video, font or archive (UTF-16 text has
    them);
  - symbolic links, which can point outside the checkout, and submodules, whose files this check does not see;
  - in Markdown, HTML and SVG files, what a rendered page does not show: comments (`<!-- ... -->`, also one left open
    at the end of a file, and Markdown's link-reference comments such as `[//]: # (text)`), the elements a page runs
    or does not draw (script, style, template, iframe, object, embed, noscript, foreignObject, and SVG's desc and
    metadata), the hidden attribute, event handler attributes such as onload, styles that hide (display: none,
    visibility: hidden, opacity: 0, font-size: 0), and SVG text without a visible fill;
  - agent configuration files: files that AI coding agents load by themselves when they open a checkout (instruction
    files such as CLAUDE.md or .cursorrules, settings, hooks, MCP server lists, skills), matched without regard to
    case, as macOS and Windows checkouts match them. The only ones allowed are the root AGENTS.md and GEMINI.md,
    which this repository maintains. Anything else of that kind, arriving in a pull request, would be loaded as
    instructions by the next agent that opens the checkout.

Collected data is checked like everything else: a finding in it is evidence to review, not to hide. What this does
not find: text drawn so that it cannot be seen by other means (white on white, a box of zero height, a position off
the page) and meaning hidden in plain words. A reviewer still reads every changed line.

Run the copy on main, never the one in a branch under review (SECURITY.md says why), from the repository root:
  git show origin/main:scripts/check_hidden_text.py | python3 -I - [PATH ...]
  git show origin/main:scripts/check_hidden_text.py | python3 -I - --rev COMMIT   a commit, read from git, not disk
Exit 0: clean, 1: findings, 2: a path or commit does not exist.
"""
from __future__ import annotations

import re
import subprocess
import sys
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

COMMENT = re.compile(r"<!--(?:.*?-->|.*\Z)", re.S)
LINK_COMMENT = re.compile(r"^ {0,3}\[[^\]\n]*\]:[ \t]*(?:#|<>)(?:[ \t].*)?$", re.M)
MARKUP_SUFFIXES = {".md", ".markdown", ".html", ".htm", ".svg"}
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".mp4", ".webm", ".mov", ".woff", ".woff2",
                   ".ttf", ".otf", ".pdf", ".zip", ".gz", ".xz", ".blend"}
INVISIBLE = {0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x180B, 0x180C, 0x180D, 0x180F, 0x2800, 0x3164, 0xFFA0}
BOM = chr(0xFEFF)
HIDING_TAGS = {"script", "style", "template", "iframe", "object", "embed", "noscript", "foreignobject", "desc",
               "metadata"}
TEXT_TAGS = {"text", "tspan", "textpath"}
ZERO = r"[0.]+(?:px|pt|em|rem|%)?"
HIDING_STYLE = re.compile(rf"(?:^|;)\s*(?:display\s*:\s*none|visibility\s*:\s*hidden|(?:opacity|font-size)\s*:\s*{ZERO}"
                          r"\s*(?:;|$))", re.I)

# Files and folders that coding agents load on their own (question 001 measures which files each agent documents).
AGENT_FILES = {n.lower() for n in (
    "AGENTS.md", "AGENTS.override.md", "AGENT.md", "CLAUDE.md", "CLAUDE.local.md", "GEMINI.md", "QWEN.md", "KIMI.md",
    "MUSE.md", ".cursorrules", ".windsurfrules", ".clinerules", ".goosehints", ".rules", ".hermes.md", ".roomodes",
    ".kilocodemodes", ".mcp.json", "mcp.json", "opencode.json", "opencode.jsonc", "copilot-instructions.md",
    "CONVENTIONS.md", "SKILL.md", ".aider.conf.yml")}
AGENT_DIRS = {d.lower() for d in (
    ".agent", ".agents", ".aider", ".amp", ".antigravity", ".claude", ".claude-plugin", ".clinerules", ".codex",
    ".continue", ".cursor", ".devin", ".factory", ".gemini", ".github/agents", ".github/chatmodes",
    ".github/instructions", ".github/prompts", ".github/skills", ".goose", ".grok", ".hermes", ".junie", ".kilocode",
    ".kimi", ".kiro", ".muse", ".omp", ".opencode", ".openhands", ".pi", ".qwen", ".roo", ".vibe", ".vscode",
    ".windsurf", ".zed")}
ALLOWED_AGENT_FILES = {"AGENTS.md", "GEMINI.md"}


def is_hidden(ch: str) -> bool:
    """True for a character that renders as nothing, or that moves or hides text, on a page or in a terminal."""
    cat, cp = unicodedata.category(ch), ord(ch)
    return (cat in ("Cf", "Co", "Cs", "Zl", "Zp") or (cat == "Cc" and ch not in "\t\n\r") or cp in INVISIBLE
            or 0xFE00 <= cp <= 0xFE0F or 0xE0100 <= cp <= 0xE01EF)


def describe(ch: str) -> str:
    return f"U+{ord(ch):04X} {unicodedata.name(ch, f'unnamed character, category {unicodedata.category(ch)}')}"


def hidden_chars(text: str):
    for i, ch in enumerate(text):
        if is_hidden(ch) and not (i == 0 and ch == BOM):
            yield i, describe(ch)
    for m in re.finditer("\r(?!\n)", text):
        yield m.start(), "carriage return without a line feed: a terminal writes what follows over the line"


def hiding_attribute(tag: str, name: str, value: str | None) -> bool:
    v = (value or "").strip().lower()
    zero = re.fullmatch(ZERO, v) is not None
    return (name == "hidden" or name.startswith("on") or (name == "style" and bool(HIDING_STYLE.search(v)))
            or (name == "display" and v == "none") or (name == "visibility" and v == "hidden")
            or (name in ("opacity", "font-size") and zero)
            or (tag in TEXT_TAGS and (name == "fill" and v in ("none", "transparent")
                                      or name == "fill-opacity" and zero)))


class Markup(HTMLParser):
    """Collects the elements and attributes of a page that it runs or does not show."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.found: list[tuple[int, str]] = []

    def handle_starttag(self, tag, attrs):
        line = self.getpos()[0]
        if tag in HIDING_TAGS:
            self.found.append((line, f"{tag} element: a rendered page runs it or does not show it"))
        for name, value in attrs:
            if hiding_attribute(tag, name, value):
                self.found.append((line, f"{name} attribute on a {tag} element: a rendered page hides or runs it"))

    handle_startendtag = handle_starttag


def agent_file(name: str) -> bool:
    if name in ALLOWED_AGENT_FILES:
        return False
    low = name.lower()
    return low.rsplit("/", 1)[-1] in AGENT_FILES or any(f"/{d}/" in f"/{low}" for d in AGENT_DIRS)


def findings(name: str, mode: str | None, read):
    """What `name` hides. `mode` is its git file mode (None if unknown); read() returns its bytes, None if absent."""
    bad = [describe(ch) for ch in name if is_hidden(ch)]
    if bad:
        yield 1, f"file name holds {', '.join(bad)}"
    if agent_file(name):
        yield 1, "agent configuration file: an agent opening this checkout would load it"
    if mode == "160000":
        yield 1, "submodule: its files are not checked here"
        return
    if mode == "120000":
        yield 1, "symbolic link: it can point outside the checkout"
        return
    if Path(name).suffix.lower() in BINARY_SUFFIXES:  # images, video, fonts, archives
        return
    data = read()
    if data is None:  # deleted but not yet staged
        return
    if b"\x00" in data:
        yield data.count(b"\n", 0, data.index(b"\x00")) + 1, "NUL byte: binary data, or UTF-16 text, where text belongs"
        return
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as e:
        yield data.count(b"\n", 0, e.start) + 1, f"not valid UTF-8 at byte {e.start}"
        text = data.decode("utf-8", "replace")
    for i, what in hidden_chars(text):
        yield text.count("\n", 0, i) + 1, what
    if Path(name).suffix.lower() in MARKUP_SUFFIXES:
        for m in COMMENT.finditer(text):
            yield text.count("\n", 0, m.start()) + 1, f"comment: {m.group(0)[:60]!r}"
        for m in LINK_COMMENT.finditer(text):
            yield text.count("\n", 0, m.start()) + 1, f"link-reference comment: {m.group(0)[:60]!r}"
        page = Markup()
        page.feed(text)
        page.close()
        yield from page.found


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout


def entries(out: bytes):
    """(fields, path) for each entry of `git ls-files -s -z` (mode, object, stage) or `git ls-tree -z` (mode, type,
    object)."""
    for e in out.decode("utf-8", "surrogateescape").split("\0"):
        if e:
            meta, name = e.split("\t", 1)
            yield meta.split(), name


def disk_file(name: str, mode: str | None):
    path = Path(name)
    if path.is_symlink():
        mode = "120000"
    return name, mode, lambda: path.read_bytes() if path.is_file() else None


def files(argv: list[str]) -> list:
    """(path, git file mode, reader) for every file git tracks, for every file of the commit given with --rev, or for
    the files given and every file in the folders given."""
    if argv[:1] == ["--rev"]:
        return [(name, f[0], lambda obj=f[2]: git("cat-file", "blob", obj))
                for f, name in entries(git("ls-tree", "-r", "-z", "--full-tree", argv[1]))]
    if not argv:  # dict.fromkeys: a file in a merge conflict is listed once per stage
        listed = dict.fromkeys((name, f[0]) for f, name in entries(git("ls-files", "-s", "-z")))
        return [disk_file(name, mode) for name, mode in listed]
    found = []
    for a in argv:
        p = Path(a)
        paths = [f for f in sorted(p.rglob("*")) if ".git" not in f.parts and (f.is_symlink() or f.is_file())] \
            if p.is_dir() and not p.is_symlink() else [p]
        found += [disk_file(str(f), None) for f in paths]
    return found


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(errors="backslashreplace")  # a file name that is not valid UTF-8 still prints
    if argv[:1] == ["--rev"]:
        if len(argv) != 2 or subprocess.run(["git", "rev-parse", "--verify", "--quiet", argv[1] + "^{commit}"],
                                            capture_output=True).returncode:
            print(f"no such commit: {' '.join(argv[1:])}", file=sys.stderr)
            return 2
    else:
        missing = [a for a in argv if not (Path(a).exists() or Path(a).is_symlink())]
        if missing:
            print(f"no such file or folder: {', '.join(missing)}", file=sys.stderr)
            return 2
    names = files(argv)
    count = 0
    for name, mode, read in names:
        for line, what in findings(name, mode, read):
            print(f"{name}:{line}: {what}")
            count += 1
    print(f"{count} finding(s) in {len(names)} file(s)", file=sys.stderr)
    return 1 if count else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
