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
  - in Markdown, HTML and SVG files: comments (`<!-- ... -->`, also one left open at the end of a file, and Markdown's
    link-reference comments such as `[//]: # (text)`) and character references to the characters above, such as
    `&#x200B;`;
  - in Markdown and HTML files, what a rendered page runs, loads or does not show: declarations other than
    `<!DOCTYPE html>`, processing instructions and CDATA sections (a page shows none of them), the elements script,
    style, link, template, iframe, object, embed and noscript, inline svg and math (drawings belong in .svg files,
    which this check reads strictly), and the attributes hidden, style (CSS has too many ways to hide text to list
    them, and this repository uses none), event handlers such as onload, and `javascript:` links;
  - SVG files, read with an XML parser as a browser reads them and held to what this repository's drawings use: the
    elements svg, g, defs, title, path, rect, circle, ellipse, line, polyline, polygon, text, tspan, linearGradient,
    radialGradient and stop, their geometry and paint attributes with plain values, and aria- and data- attributes.
    Everything else is flagged: other elements (desc, metadata, script, foreignObject, switch, use, set, animate and
    the rest), other attributes (style, href, clip-path, mask, filter, event handlers, systemLanguage and the rest),
    values this check cannot read (calc(), var(), escapes, !important), a file that is not well-formed XML,
    DOCTYPEs and processing instructions. So is text the image does not draw visibly: text outside a text element,
    text where SVG does not draw it (inside defs, a shape, a gradient or another text element), and text with display
    none, visibility hidden, an opacity, fill or font size near 0, a gradient fill, or a transform or textLength that
    shrinks it to nothing, counting what it inherits from the elements around it;
  - agent configuration files: files that AI coding agents load by themselves when they open a checkout (instruction
    files such as CLAUDE.md or .cursorrules, settings, hooks, MCP server lists, skills), matched without regard to
    case, as macOS and Windows checkouts match them. The only ones allowed are the root AGENTS.md and GEMINI.md,
    which this repository maintains. Anything else of that kind, arriving in a pull request, would be loaded as
    instructions by the next agent that opens the checkout.

Collected data is checked like everything else: a finding in it is evidence to review, not to hide. What this does
not find: text drawn so that it cannot be seen by other means (white on white, under another shape, a position off
the page), words in attributes such as alt, title and aria-label, the content of a collapsed details element, and
meaning hidden in plain words. A reviewer still reads every changed line.

Run the copy on main, never the one in a branch under review (SECURITY.md says why), from the repository root:
  git show origin/main:scripts/check_hidden_text.py | python3 -I - [PATH ...]
  git show origin/main:scripts/check_hidden_text.py | python3 -I - --rev COMMIT   a commit, read from git, not disk
Exit 0: clean, 1: findings, 2: a path or commit does not exist.
"""
from __future__ import annotations

import html
import re
import subprocess
import sys
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from xml.parsers import expat

COMMENT = re.compile(r"<!--(?:.*?-->|.*\Z)", re.S)
LINK_COMMENT = re.compile(r"^ {0,3}\[[^\]\n]*\]:[ \t]*(?:#|<>)(?:[ \t].*)?$", re.M)
CHAR_REF = re.compile(r"&(?:#[xX][0-9a-fA-F]+|#[0-9]+|[A-Za-z][A-Za-z0-9]*);?")
MARKUP_SUFFIXES = {".md", ".markdown", ".html", ".htm", ".svg"}
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".mp4", ".webm", ".mov", ".woff", ".woff2",
                   ".ttf", ".otf", ".pdf", ".zip", ".gz", ".xz", ".blend"}
INVISIBLE = {0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x180B, 0x180C, 0x180D, 0x180F, 0x2800, 0x3164, 0xFFA0}
BOM = chr(0xFEFF)

# Markdown and HTML.
HIDING_TAGS = {"script", "style", "link", "template", "iframe", "object", "embed", "noscript", "svg", "math"}
SCRIPT_URL = re.compile(r"(?:java|vb)script:|data:text/html")

# SVG: what this repository's drawings use, and the plain values they take. Values are matched in lower case.
SVG_NS = "http://www.w3.org/2000/svg"
XML_NS = "http://www.w3.org/XML/1998/namespace"
SVG_ELEMENTS = {"svg", "g", "defs", "title", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon", "text",
                "tspan", "linearGradient", "radialGradient", "stop"}
NUMBER = r"[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?"
NUMBERS = rf"{NUMBER}(?:(?:\s+|\s*,\s*){NUMBER})*"
LENGTH = rf"{NUMBER}(?:px|pt|pc|in|cm|mm|q|em|ex|ch|rem|%)?"
LENGTHS = rf"{LENGTH}(?:(?:\s+|\s*,\s*){LENGTH})*"
COLOR = (r"#(?:[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})|none|transparent|currentcolor|black|white"
         rf"|(?:rgb|hsl)a?\(\s*{NUMBER}(?:%|deg)?(?:\s*[,/]?\s*{NUMBER}%?){{2,3}}\s*\)")
FONT_SIZES = {"xx-small": 9, "x-small": 10, "small": 13, "medium": 16, "large": 18, "x-large": 24, "xx-large": 32}
KEYWORDS = r"[a-z]+(?:[ -][a-z]+)*"
DRAWN_IN = {"svg": {"", "svg", "g"}, "g": {"svg", "g"}, "text": {"svg", "g"}, "tspan": {"text", "tspan"}}  # parents
SVG_ATTRIBUTES = {
    **dict.fromkeys(("x", "y", "dx", "dy", "rotate"), LENGTHS),
    **dict.fromkeys(("width", "height", "rx", "ry", "cx", "cy", "r", "x1", "y1", "x2", "y2", "fx", "fy", "fr",
                     "stroke-width", "stroke-miterlimit", "stroke-dashoffset", "textLength"), LENGTH),
    **dict.fromkeys(("letter-spacing", "word-spacing"), rf"normal|{LENGTH}"),
    "stroke-dasharray": rf"none|{LENGTHS}",
    "font-size": rf"{LENGTH}|{'|'.join(FONT_SIZES)}|smaller|larger",
    **dict.fromkeys(("fill", "stroke"), rf"{COLOR}|url\(\s*#[\w.-]+\s*\)(?:\s+(?:{COLOR}))?"),
    **dict.fromkeys(("color", "stop-color"), COLOR),
    **dict.fromkeys(("opacity", "fill-opacity", "stroke-opacity", "stop-opacity", "offset"), rf"{NUMBER}%?"),
    **dict.fromkeys(("transform", "gradientTransform"),
                    rf"(?:(?:matrix|translate|scale|rotate|skewx|skewy)\s*\(\s*{NUMBERS}\s*\)\s*,?\s*)*"),
    "d": r"[mzlhvcsqta0-9e.,+\-\s]*",
    "points": r"[0-9e.,+\-\s]*",
    "viewBox": rf"{NUMBER}(?:(?:\s+|\s*,\s*){NUMBER}){{3}}",
    "font-family": r"[\w\s,'\"-]+",
    "font-weight": rf"normal|bold|bolder|lighter|{NUMBER}",
    "id": r"[a-z_][\w.-]*",
    "class": r"[\w\s-]*",
    "version": NUMBER,
    **dict.fromkeys(("text-anchor", "dominant-baseline", "alignment-baseline", "stroke-linecap", "stroke-linejoin",
                     "fill-rule", "clip-rule", "visibility", "display", "gradientUnits", "spreadMethod",
                     "lengthAdjust", "preserveAspectRatio", "font-style", "font-variant", "vector-effect",
                     "shape-rendering", "text-rendering", "paint-order", "role"), KEYWORDS),
    **dict.fromkeys((f"{XML_NS} space", f"{XML_NS} lang"), r"[a-z-]*"),
}
FAINT = 0.1  # an opacity or alpha at or below this leaves text unreadable
OF_PARENT = {"%": 0.01, "em": 1, "ex": 0.5, "ch": 0.5}  # font-size units relative to the parent's size
PX = {"pt": 4 / 3, "pc": 16, "in": 96, "cm": 96 / 2.54, "mm": 96 / 25.4, "q": 96 / 101.6, "rem": 16}
ROOT = {"fill": "black", "fill-opacity": 1.0, "color": "black", "visibility": "visible", "font-size": 16.0,
        "opacity": 1.0, "area": 1.0, "gone": "", "reported": False}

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


class Page(HTMLParser):
    """Collects what a rendered Markdown or HTML page runs, loads or does not show."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.found: list[tuple[int, str]] = []

    def flag(self, what: str) -> None:
        self.found.append((self.getpos()[0], what))

    def handle_starttag(self, tag, attrs):
        if tag in HIDING_TAGS:
            self.flag(f"<{tag}>: " + ("drawings belong in .svg files, which this check reads strictly"
                                      if tag in ("svg", "math") else
                                      "a rendered page runs it, loads it or does not show what it holds"))
        for name, value in attrs:
            if (name in ("hidden", "style") or name.startswith("on")
                    or SCRIPT_URL.match(re.sub(r"[\s\x00-\x1f]", "", value or "").lower())):
                self.flag(f"{name} attribute on <{tag}>: a page can hide text or run code with it")

    handle_startendtag = handle_starttag

    def handle_decl(self, decl):
        if decl.lower() != "doctype html":
            self.flag(f"declaration: {decl[:60]!r}")

    def unknown_decl(self, data):  # CDATA sections and the like: a page shows none of them
        self.flag(f"declaration: {data[:60]!r}")

    def handle_pi(self, data):  # a page shows none of it
        self.flag(f"processing instruction: {data[:60]!r}")


def fraction(value: str) -> float:
    """An opacity or alpha, clamped to 0..1 as CSS does."""
    n = float(re.match(NUMBER, value).group(0))
    return max(0.0, min(1.0, n / 100 if value.endswith("%") else n))


def alpha(color: str) -> float:
    """How much of a colour shows: 0 for none and transparent, else its alpha."""
    if color in ("none", "transparent"):
        return 0.0
    if color.startswith("#") and len(color) in (5, 9):
        digits = color[4:] if len(color) == 5 else color[7:]
        return int(digits, 16) / (15 if len(digits) == 1 else 255)
    parts = re.findall(rf"{NUMBER}%?", color[color.find("(") + 1:]) if "(" in color else []
    return fraction(parts[3]) if len(parts) == 4 else 1.0


def font_size(value: str, parent: float) -> float:
    """A font size in pixels; a negative one is invalid, and the parent's size stays."""
    if value in FONT_SIZES:
        return FONT_SIZES[value]
    if value in ("smaller", "larger"):
        return parent / 1.2 if value == "smaller" else parent * 1.2
    m = re.fullmatch(rf"({NUMBER})(%|[a-z]*)", value)
    n, unit = float(m.group(1)), m.group(2)
    if n < 0:
        return parent
    return n * parent * OF_PARENT[unit] if unit in OF_PARENT else n * PX.get(unit, 1)


def area(transform: str) -> float:
    """How much a transform scales area: the product of its scale factors and matrix determinants."""
    a = 1.0
    for name, args in re.findall(r"(scale|matrix)\s*\(([^)]*)\)", transform):
        n = [float(x) for x in re.findall(NUMBER, args)]
        if name == "scale":
            a *= n[0] * n[-1] if len(n) > 1 else n[0] ** 2
        elif len(n) >= 4:
            a *= n[0] * n[3] - n[1] * n[2]
    return abs(a)


def presentation(parent: dict, tag: str, parent_tag: str, props: dict) -> dict:
    """What an element draws with: its own presentation attributes and what it inherits from the elements around it."""
    s = dict(parent)
    for k in ("fill", "color", "visibility"):  # inherit, and currentColor as a colour, keep the parent's value
        if k in props and props[k] != "inherit" and not (k == "color" and props[k] == "currentcolor"):
            s[k] = props[k]
    if "fill-opacity" in props:
        s["fill-opacity"] = fraction(props["fill-opacity"])
    if "font-size" in props:
        s["font-size"] = font_size(props["font-size"], parent["font-size"])
    s["opacity"] = parent["opacity"] * fraction(props.get("opacity", "1"))
    s["area"] = parent["area"] * area(props.get("transform", ""))
    s["gone"] = (parent["gone"] or ("display: none" if props.get("display") == "none" else "")
                 or ((f"inside <{parent_tag}>, where SVG does not draw it" if parent_tag else "outside an svg element")
                     if tag in DRAWN_IN and parent_tag not in DRAWN_IN[tag] else ""))
    return s


def not_drawn(s: dict, props: dict) -> str:
    """Why a text element draws nothing a reader can see, or "" when it does."""
    paint = s["color"] if s["fill"] == "currentcolor" else s["fill"]
    length = props.get("textLength")
    return (s["gone"]
            or (f"visibility: {s['visibility']}" if s["visibility"] in ("hidden", "collapse") else "")
            or ("an opacity near 0" if s["opacity"] <= FAINT else "")
            or (f"a fill of {paint}, which this check cannot see through" if paint.startswith("url(") else "")
            or ("no visible fill" if s["opacity"] * s["fill-opacity"] * alpha(paint) <= FAINT else "")
            or ("a font size near 0" if s["font-size"] <= 1 else "")
            or ("a transform that shrinks it to nothing" if s["area"] <= FAINT ** 2 else "")
            or ("a textLength near 0" if length and float(re.match(NUMBER, length).group(0)) <= 1 else ""))


class Svg:
    """Reads an SVG file with an XML parser, as a browser does, and collects what it does not draw visibly and what
    this check cannot read."""

    def __init__(self) -> None:
        self.found: list[tuple[int, str]] = []
        self.open = [("", ROOT)]
        self.parser = expat.ParserCreate(namespace_separator=" ")
        self.parser.StartElementHandler = self.start
        self.parser.EndElementHandler = lambda name: self.open.pop()
        self.parser.CharacterDataHandler = self.data
        self.parser.ProcessingInstructionHandler = lambda target, data: self.flag(f"processing instruction: {target}")

    def flag(self, what: str) -> None:
        self.found.append((self.parser.CurrentLineNumber, what))

    def start(self, name: str, attrs: dict) -> None:
        ns, _, tag = name.rpartition(" ")
        parent_tag, parent = self.open[-1]
        if parent["reported"]:  # already flagged: one finding per subtree
            self.open.append((tag, parent))
            return
        if ns != SVG_NS or tag not in SVG_ELEMENTS:
            self.flag(f"<{tag}>: an element this check does not accept; it can run, load or hide content")
            self.open.append((tag, dict(parent, reported=True)))
            return
        props = {}
        for key, value in attrs.items():
            accepted = SVG_ATTRIBUTES.get(key, r".*" if key.startswith(("aria-", "data-")) else None)
            v = value.strip().lower()
            if accepted is None:
                self.flag(f"{key.rpartition(' ')[2]} attribute on <{tag}>: an attribute this check does not accept")
            elif not re.fullmatch(accepted, v, re.S):
                self.flag(f"{key} attribute on <{tag}> holds {value[:40]!r}, a value this check cannot read")
            else:
                props[key] = v
        s = presentation(parent, tag, parent_tag, props)
        if tag in ("text", "tspan") and (why := not_drawn(s, props)):
            self.flag(f"<{tag}> not drawn visibly: {why}")
            s["reported"] = True
        self.open.append((tag, s))

    def data(self, text: str) -> None:
        tag, s = self.open[-1]
        if text.strip() and tag not in ("text", "tspan", "title") and not s["reported"]:
            self.flag("text outside a text element: the image does not draw it")


def svg_findings(data: bytes):
    if m := re.search(rb"<!doctype|<!entity", data, re.I):  # not parsed: entities can expand without bound
        yield data.count(b"\n", 0, m.start()) + 1, "declaration: a DOCTYPE or entity, which this check does not read"
        return
    svg = Svg()
    try:
        svg.parser.Parse(data, True)
    except expat.ExpatError as e:
        svg.found.append((e.lineno, f"not well-formed XML ({e}): no image shows, but an agent reads the text"))
    yield from svg.found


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
    suffix = Path(name).suffix.lower()
    if suffix in BINARY_SUFFIXES:  # images, video, fonts, archives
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

    def at(i: int) -> int:  # the line that character i is on
        return text.count("\n", 0, i) + 1

    for i, what in hidden_chars(text):
        yield at(i), what
    if suffix in MARKUP_SUFFIXES:
        for m in COMMENT.finditer(text):
            yield at(m.start()), f"comment: {m.group(0)[:60]!r}"
        for m in LINK_COMMENT.finditer(text):
            yield at(m.start()), f"link-reference comment: {m.group(0)[:60]!r}"
        for m in CHAR_REF.finditer(text):
            if len(ch := html.unescape(m.group(0))) == 1 and is_hidden(ch):
                yield at(m.start()), f"character reference {m.group(0)} for {describe(ch)}"
        if suffix == ".svg":
            yield from svg_findings(data)
        else:
            page = Page()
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
