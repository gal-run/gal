#!/usr/bin/env python3
"""Find what a person reviewing this repository does not see but an AI agent reads or loads.

Checks every file tracked by git, every file of one commit (--rev, which also checks the commit's message and names,
and those of every annotated tag REV leads through), or the files and folders given, for
  - characters that do not show, or that move text: format characters (category Cf: zero-width characters,
    bidirectional controls, the Unicode tag block U+E0000 to U+E007F, which can spell out ASCII invisibly), control
    characters other than tab and line breaks (Cc), a carriage return without a line feed (a terminal writes what
    follows over the line), line and paragraph separators (Zl, Zp), private-use characters (Co), variation selectors
    (U+FE00 to U+FE0F, U+E0100 to U+E01EF, and the Mongolian ones) and the letters that render as nothing (U+034F,
    U+115F, U+1160, U+17B4, U+17B5, U+2800, U+3164, U+FFA0), and anything in plane 14 (tags, variation selectors and
    the unassigned code points around them). A byte-order mark at the very start of a file is allowed. Also flagged:
    a run of 200 or more spaces, which pushes what follows out of view. File names are checked for the same
    characters, and for tabs and line breaks;
  - text that is not valid UTF-8, and NUL bytes in any file but an image, video, font, PDF or archive (UTF-16 text has
    them); files with those suffixes are not read at all, and a reviewer opens them;
  - symbolic links, which can point outside the checkout, and submodules, whose files this check does not see;
  - in Markdown, HTML and SVG files: comments (`<!-- ... -->`, also one left open at the end of a file) and character
    references to the characters above, such as `&#x200B;`, or to no character at all (`&#0;`, `&#xD800;`, a number
    too long to read);
  - in Markdown and HTML files, what a rendered page runs or does not show: declarations other than `<!DOCTYPE
    html>`, CDATA sections, processing instructions and other bogus comments (`<!x ...>`, `<?x ...>`, `</ x>`), link
    reference definitions (`[label]: url "title"`, and the `[//]: # (text)` comment idiom: a page shows none of it,
    so links are written inline), code fence info strings other than a language name from a short list, the elements
    script, style, link, template, iframe, object, embed, noscript, head, title, meta, base, frame, frameset and
    applet, inline svg and math (drawings belong in .svg files, which this check reads strictly), hidden inputs, and
    the attributes hidden, style (CSS has too many ways to hide text to list them, and this repository uses none),
    event handlers such as onload, and `javascript:` links, in HTML and in Markdown links. Files in the other markup
    formats GitHub renders (MDX, reStructuredText, AsciiDoc, Org, notebooks and the rest) are flagged, since this
    check does not read them;
  - SVG files, read with an XML parser as a browser reads them and held to what this repository's drawings use: one
    svg element at the root, holding g, defs, title, path, rect, circle, ellipse, line, polyline, polygon, text,
    tspan, linearGradient, radialGradient and stop, their geometry and paint attributes with plain values, and aria-
    and data- attributes. Everything else is flagged: other elements (desc, metadata, script, foreignObject, switch,
    use, a nested svg, set, animate and the rest), other attributes (style, href, clip-path, mask, filter,
    textLength, dx, letter-spacing, xml:space, event handlers, systemLanguage and the rest), values this check
    cannot read (calc(), var(), escapes, !important, a skew or matrix transform, a transform function with the wrong
    number of values or not written in lower case, a list of positions), a file that is not well-formed XML,
    DOCTYPEs and processing instructions. So is text the image does not draw visibly: text outside a text element,
    text where SVG does not draw it (inside defs, a shape, a gradient or another text element), text after a run of
    non-breaking spaces, and text with display none, visibility hidden, an opacity near 0, no visible fill or stroke
    (a dashed outline does not count), a gradient fill, or a drawn size, after every transform and the viewBox, under
    4 px or over 1000 px, counting what it inherits from the elements around it; an outline counts as visible from
    0.5 px. The image's own size counts: given in px, pt, pc, in, cm or mm, both or one of them (the other then
    follows the viewBox); otherwise the page that shows it sets it, anywhere from the viewBox's own size, shrunk to
    fit 1000 px, to fitted to 1000 px. An image drawn under 4 px wide or high shows no text;
  - agent configuration files: files that AI coding agents load by themselves when they open a checkout (instruction
    files such as CLAUDE.md or .cursorrules, settings, hooks, MCP server lists, skills), matched without regard to
    case, as macOS and Windows checkouts match them. The only ones allowed are the root AGENTS.md and GEMINI.md,
    which this repository maintains. Anything else of that kind, arriving in a pull request, would be loaded as
    instructions by the next agent that opens the checkout.

Collected data is checked like everything else: a finding in it is evidence to review, not to hide. What this does
not find: text drawn so that it cannot be seen by other means (white on white, under another shape, on top of other
text, a position off the page, a font that draws nothing), words in attributes such as alt, aria-label, class, id,
role, font-family and data-*, in an SVG's title element and in the titles of Markdown links and images, the content
of a collapsed details element, a Git LFS pointer in place of a file, the inside of images, PDFs and archives, and
meaning hidden in plain words. A reviewer still reads every changed line.

Run the copy on main, never the one in a branch under review (SECURITY.md says why), from the repository root:
  git show origin/main:scripts/check_hidden_text.py | python3 -I - [PATH ...]
  git show origin/main:scripts/check_hidden_text.py | python3 -I - --rev COMMIT   a commit, read from git, not disk
Exit 0: clean, 1: findings (a file the check cannot read is a finding), 2: a path or commit does not exist.
"""
from __future__ import annotations

import bisect
import html
import math
import re
import subprocess
import sys
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from xml.parsers import expat

BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".mp4", ".webm", ".mov", ".woff", ".woff2",
                   ".ttf", ".otf", ".pdf", ".zip", ".gz", ".xz", ".blend"}
INVISIBLE = {0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x180B, 0x180C, 0x180D, 0x180F, 0x2800, 0x3164, 0xFFA0}
BOM = chr(0xFEFF)

# Markdown, HTML and SVG.
COMMENT = re.compile(r"<!--(?:.*?-->|.*\Z)", re.S)
CHAR_REF = re.compile(r"&(?:#[xX][0-9a-fA-F]+|#[0-9]+|[A-Za-z][A-Za-z0-9]*);?")
LONG_NUMBER_REF = re.compile(r"&#(?:[xX][0-9a-fA-F]{9,}|[0-9]{9,})")

# Markdown and HTML. A link reference definition, or a code fence, may sit in a block quote or a list item.
MARKDOWN_SUFFIXES = {".md", ".markdown", ".mdown", ".mkdn", ".mkd", ".mdwn", ".mkdown", ".ronn", ".scd", ".workbook",
                     ".livemd"}
HTML_SUFFIXES = {".html", ".htm", ".xhtml"}
PAGE_SUFFIXES = MARKDOWN_SUFFIXES | HTML_SUFFIXES
UNREAD_MARKUP = {".mdx", ".rst", ".rest", ".adoc", ".asciidoc", ".asc", ".org", ".textile", ".rdoc", ".creole",
                 ".mediawiki", ".wiki", ".pod", ".pod6", ".rmd", ".qmd", ".ipynb"}
DECLARATION = re.compile(r"<!(?!--)|<\?|</(?![A-Za-z])")
DOCTYPE_HTML = re.compile(r"<!doctype\s+html\s*>", re.I)
# A label may break lines, and holds no unescaped bracket, so each scan ends at the next one.
LINK_DEFINITION = re.compile(r"^[ \t>*+\-\d.)]*\[(?:[^\[\]\\]|\\[\s\S]){0,999}\]:", re.M)
FENCE = re.compile(r"^[ \t>*+\-\d.)]*(?:`{3,}|~{3,})(.*)$", re.M)
FENCE_LANGUAGES = {"sh", "bash", "shell", "console", "text", "python", "json", "yaml", "toml", "diff", "tex", "bibtex",
                   "csv", "tsv", "html", "xml", "markdown", "hcl"}
HIDING_TAGS = {"script", "style", "link", "template", "iframe", "object", "embed", "noscript", "head", "title", "meta",
               "base", "frame", "frameset", "applet", "svg", "math"}
SCRIPT_URL = re.compile(r"(?:java|vb)script:|data:text/html")
# A Markdown link's target: [text](url), [text](<url>) and <scheme:url>.
LINK_TARGET = re.compile(r"\]\(\s*(?:<([^<>\n]*)>|([^\s)]*))|<([a-z][\w+.-]*:[^<>\s]*)>", re.I)
WIDE_GAP = re.compile(r"[^\S\n]{200,}")  # spaces that push what follows out of view
NBSP_RUN = re.compile("[\u00a0\u2000-\u200a\u202f\u205f\u3000]{3,}")  # spaces SVG does not collapse

# SVG: what this repository's drawings use, and the plain values they take, matched in lower case. Every pattern
# matches in linear time: separators are required between numbers, so no run of digits splits more than one way.
SVG_NS = "http://www.w3.org/2000/svg"
XML_NS = "http://www.w3.org/XML/1998/namespace"
SVG_ELEMENTS = {"svg", "g", "defs", "title", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon", "text",
                "tspan", "linearGradient", "radialGradient", "stop"}
DRAWN_IN = {"g": {"svg", "g"}, "text": {"svg", "g"}, "tspan": {"text", "tspan"}}  # the parents SVG draws them in
NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?"
SEP = r"(?:\s*,\s*|\s+)"
LENGTH = rf"{NUMBER}(?:px|pt|pc|in|cm|mm|q|em|ex|ch|rem|%)?"
COLOR = (r"#(?:[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})|none|transparent|currentcolor|black|white"
         rf"|(?:rgb|hsl)a?\(\s*{NUMBER}(?:%|deg)?(?:(?:\s*[,/]\s*|\s+){NUMBER}%?){{2,3}}\s*\)")
FONT_SIZES = {"xx-small": 9, "x-small": 10, "small": 13, "medium": 16, "large": 18, "x-large": 24, "xx-large": 32}
KEYWORDS = r"[a-z]+(?:[ -][a-z]+)*"
# A transform list as SVG reads it: names in lower case (it ignores the whole list otherwise), each with the number of
# values it takes; matched without lower-casing the value.
TRANSFORM_FUNCTION = (rf"(?:translate|scale)\s*\(\s*{NUMBER}(?:{SEP}{NUMBER})?\s*\)"
                      rf"|rotate\s*\(\s*{NUMBER}(?:{SEP}{NUMBER}{SEP}{NUMBER})?\s*\)")
TRANSFORM = rf"\s*(?:(?:{TRANSFORM_FUNCTION})(?:\s*(?:,\s*)?(?:{TRANSFORM_FUNCTION}))*)?\s*"
CASE_SENSITIVE = {"transform", "gradientTransform"}
SVG_ATTRIBUTES = {
    **dict.fromkeys(("x", "y", "width", "height", "rx", "ry", "cx", "cy", "r", "x1", "y1", "x2", "y2", "fx", "fy",
                     "fr", "stroke-width", "stroke-miterlimit", "stroke-dashoffset"), LENGTH),
    "stroke-dasharray": rf"none|{LENGTH}(?:{SEP}{LENGTH})*",
    "font-size": rf"{LENGTH}|{'|'.join(FONT_SIZES)}|smaller|larger",
    **dict.fromkeys(("fill", "stroke"), rf"{COLOR}|url\(\s*#[\w.-]+\s*\)(?:\s+(?:{COLOR}))?"),
    **dict.fromkeys(("color", "stop-color"), COLOR),
    **dict.fromkeys(("opacity", "fill-opacity", "stroke-opacity", "stop-opacity", "offset"), rf"{NUMBER}%?"),
    **dict.fromkeys(("transform", "gradientTransform"), TRANSFORM),
    "d": r"[mzlhvcsqta0-9e.,+\-\s]*",
    "points": r"[0-9e.,+\-\s]*",
    "viewBox": rf"{NUMBER}(?:{SEP}{NUMBER}){{3}}",
    "font-family": r"[\w\s,'\"-]+",
    "font-weight": rf"normal|bold|bolder|lighter|{NUMBER}",
    "id": r"[a-z_][\w.-]*",
    "class": r"[\w\s-]*",
    "version": NUMBER,
    **dict.fromkeys(("text-anchor", "dominant-baseline", "alignment-baseline", "stroke-linecap", "stroke-linejoin",
                     "fill-rule", "clip-rule", "visibility", "display", "gradientUnits", "spreadMethod",
                     "preserveAspectRatio", "font-style", "font-variant", "vector-effect", "shape-rendering",
                     "text-rendering", "paint-order", "role"), KEYWORDS),
    f"{XML_NS} lang": r"[a-z-]*",
}
FAINT = 0.1  # an opacity or alpha at or below this leaves text unreadable
MIN_SIZE, MAX_SIZE = 4, 1000  # px: text drawn smaller or larger than this cannot be read
MIN_STROKE = 0.5  # px: an outline drawn thinner than this does not show the letters
DISPLAY = 1000  # px: the box an image without an absolute width and height is assumed to be fitted into
OF_PARENT = {"%": 0.01, "em": 1, "ex": 0.5, "ch": 0.5}  # font-size units relative to the parent's size
PX = {"pt": 4 / 3, "pc": 16, "in": 96, "cm": 96 / 2.54, "mm": 96 / 25.4, "q": 96 / 101.6, "rem": 16}
ROOT = {"fill": "black", "fill-opacity": 1.0, "stroke": "none", "stroke-opacity": 1.0, "stroke-width": 1.0,
        "color": "black", "visibility": "visible", "font-size": 16.0, "opacity": 1.0, "scale": (1.0, 1.0), "gone": "",
        "dashed": False, "reported": False}

# Files and folders that coding agents load on their own (question 001 measures which files each agent documents).
AGENT_FILES = {n.lower() for n in (
    "AGENTS.md", "AGENTS.override.md", "AGENTS.local.md", "AGENT.md", "CLAUDE.md", "CLAUDE.local.md", "GEMINI.md",
    "QWEN.md", "KIMI.md", "MUSE.md", ".cursorrules", ".windsurfrules", ".clinerules", ".goosehints", ".rules",
    ".hermes.md", ".roomodes", ".kilocodemodes", ".mcp.json", "mcp.json", "opencode.json", "opencode.jsonc",
    "kilo.json", "kilo.jsonc", "copilot-instructions.md", "CONVENTIONS.md", "SKILL.md", ".aider.conf.yml",
    "RULES.md", "MEMORY.md", "REVIEW.md", "KNOWLEDGE.md", "SOUL.md")}
AGENT_DIRS = {d.lower() for d in (
    ".agent", ".agents", ".aider", ".amp", ".antigravity", ".antigravity-plugin", ".claude", ".claude-plugin",
    ".cline", ".clinerules", ".codex", ".codex-plugin", ".cursor-plugin", ".continue", ".copilot", ".cursor",
    ".devin", ".dsh", ".factory", ".gemini", ".github/agents", ".github/chatmodes", ".github/instructions",
    ".github/prompts", ".github/skills", ".goose", ".grok", ".hermes", ".junie", ".kilo", ".kilocode", ".kimi",
    ".kiro", ".muse", ".omp", ".opencode", ".openhands", ".pi", ".qwen", ".roo", ".vibe", ".vscode", ".windsurf",
    ".zcode", ".zed")}
ALLOWED_AGENT_FILES = {"AGENTS.md", "GEMINI.md"}


def is_hidden(ch: str) -> bool:
    """True for a character that renders as nothing, or that moves or hides text, on a page or in a terminal."""
    cat, cp = unicodedata.category(ch), ord(ch)
    return (cat in ("Cf", "Co", "Cs", "Zl", "Zp") or (cat == "Cc" and ch not in "\t\n\r") or cp in INVISIBLE
            or 0xFE00 <= cp <= 0xFE0F or 0xE0000 <= cp <= 0xE0FFF)


def describe(ch: str) -> str:
    return f"U+{ord(ch):04X} {unicodedata.name(ch, f'unnamed character, category {unicodedata.category(ch)}')}"


def hidden_chars(text: str):
    for i, ch in enumerate(text):
        if is_hidden(ch) and not (i == 0 and ch == BOM):
            yield i, describe(ch)
    for m in re.finditer("\r(?!\n)", text):
        yield m.start(), "carriage return without a line feed: a terminal writes what follows over the line"


class Page(HTMLParser):
    """Collects the elements and attributes with which a rendered Markdown or HTML page runs code or hides text."""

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
            value = re.sub(r"[\s\x00-\x1f]", "", value or "").lower()
            if (name in ("hidden", "style") or name.startswith("on") or SCRIPT_URL.match(value)
                    or (tag == "input" and name == "type" and value == "hidden")):
                self.flag(f"{name} attribute on <{tag}>: a page can hide text or run code with it")

    handle_startendtag = handle_starttag


def number(value: str) -> float:
    return float(re.match(NUMBER, value).group(0))


def fraction(value: str) -> float:
    """An opacity or alpha, clamped to 0..1 as CSS does."""
    n = number(value)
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
    n, unit = number(value), value[re.match(NUMBER, value).end():]
    if n < 0:
        return parent
    return n * parent * OF_PARENT[unit] if unit in OF_PARENT else n * PX.get(unit, 1)


def absolute(value: str) -> float | None:
    """A length in pixels when it is absolute (a number, px, pt, pc, in, cm, mm or q), else None."""
    m = re.fullmatch(rf"({NUMBER})(px|pt|pc|in|cm|mm|q)?", value)
    return float(m.group(1)) * PX.get(m.group(2) or "", 1) if m else None


def image_size(props: dict) -> tuple[float | None, float | None]:
    """The root's drawn width and height in pixels, None where the page that shows the image decides it. One absolute
    dimension and a viewBox give the other, which keeps the viewBox's proportions."""
    w, h = absolute(props.get("width", "")), absolute(props.get("height", ""))
    box = [float(n) for n in re.findall(NUMBER, props.get("viewBox", ""))]
    if box and box[2] > 0 and box[3] > 0 and (w is None) != (h is None):
        w, h = (w, w * box[3] / box[2]) if h is None else (h * box[2] / box[3], h)
    return w, h


def scale(props: dict, root: bool) -> tuple[float, float]:
    """The least and the most an element can scale what it holds: from each scale() in its transform, the smaller and
    the larger factor and, for the root, its viewBox fitted to its drawn size. Where the page that shows the image sets
    its size, anywhere from the viewBox's own size (shrunk to fit a DISPLAY box) to fitted to a DISPLAY box."""
    lo = hi = 1.0
    for args in re.findall(r"scale\s*\(([^)]*)\)", props.get("transform", "")):
        n = [abs(float(x)) for x in re.findall(NUMBER, args)]
        lo, hi = lo * min(n), hi * max(n)
    if root and "viewBox" in props:
        box = [float(n) for n in re.findall(NUMBER, props["viewBox"])]
        if box[2] <= 0 or box[3] <= 0:  # an empty viewBox draws nothing
            return 0.0, 0.0
        w, h = image_size(props)
        if w is not None and h is not None:
            fx, fy = w / box[2], h / box[3]
            lo, hi = lo * min(fx, fy), hi * max(fx, fy)
        else:
            fit = min(DISPLAY / box[2], DISPLAY / box[3])
            lo, hi = lo * min(1.0, fit), hi * fit
    return tuple(f if math.isfinite(f) else math.inf for f in (lo, hi))


def presentation(parent: dict, tag: str, parent_tag: str, props: dict) -> dict:
    """What an element draws with: its own presentation attributes and what it inherits from the elements around it."""
    s = dict(parent)
    for k in ("fill", "stroke", "color", "visibility"):  # inherit, and currentColor as a colour, keep the parent's
        if k in props and props[k] != "inherit" and not (k == "color" and props[k] == "currentcolor"):
            s[k] = props[k]
    for k in ("fill-opacity", "stroke-opacity"):
        if k in props:
            s[k] = fraction(props[k])
    if "stroke-width" in props:
        s["stroke-width"] = number(props["stroke-width"])
    if "stroke-dasharray" in props:  # a dash pattern can draw nothing at all (zero-length dashes)
        s["dashed"] = props["stroke-dasharray"] != "none"
    if "font-size" in props:
        s["font-size"] = font_size(props["font-size"], parent["font-size"])
    s["opacity"] = parent["opacity"] * fraction(props.get("opacity", "1"))
    lo, hi = scale(props, tag == "svg")
    s["scale"] = (parent["scale"][0] * lo, parent["scale"][1] * hi)
    s["gone"] = (parent["gone"] or ("display: none" if props.get("display") == "none" else "")
                 or (f"inside <{parent_tag}>, where SVG does not draw it"
                     if tag in DRAWN_IN and parent_tag not in DRAWN_IN[tag] else ""))
    return s


def not_drawn(s: dict) -> str:
    """Why a text element draws nothing a reader can see, or "" when it does."""
    def paint(k: str) -> str:
        return s["color"] if s[k] == "currentcolor" else s[k]

    def shows(k: str) -> bool:
        return not paint(k).startswith("url(") and s["opacity"] * s[f"{k}-opacity"] * alpha(paint(k)) > FAINT

    small, large = (s["font-size"] * f for f in s["scale"])  # at the least and the most it can be scaled
    return (s["gone"]
            or (f"visibility: {s['visibility']}" if s["visibility"] in ("hidden", "collapse") else "")
            or ("an opacity near 0" if s["opacity"] <= FAINT else "")
            or ("" if shows("fill") or (s["stroke-width"] * s["scale"][0] >= MIN_STROKE and not s["dashed"]
                                        and shows("stroke")) else
                f"a fill of {paint('fill')}, which this check cannot see through" if paint("fill").startswith("url(")
                else "no visible fill or stroke")
            or ("" if MIN_SIZE < small and large < MAX_SIZE else  # written so that NaN is flagged too
                f"drawn {small:.3g} px high, too small to read" if not MIN_SIZE < small else
                f"drawn up to {large:.3g} px high, too large to read"))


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
        known = ns == SVG_NS and tag in SVG_ELEMENTS
        if not known or (tag == "svg") != (parent_tag == ""):  # one svg element, at the root
            self.flag(f"<{tag}>: an element this check does not accept{'' if not known else ' here'}; "
                      "it can run, load or hide content")
            self.open.append((tag, dict(parent, reported=True)))
            return
        props = {}
        for key, value in attrs.items():
            accepted = SVG_ATTRIBUTES.get(key, r".*" if key.startswith(("aria-", "data-")) else None)
            v = value.strip() if key in CASE_SENSITIVE else value.strip().lower()
            if accepted is None:
                self.flag(f"{key.rpartition(' ')[2]} attribute on <{tag}>: an attribute this check does not accept")
            elif not re.fullmatch(accepted, v, re.S):
                self.flag(f"{key} attribute on <{tag}> holds {value[:40]!r}, a value this check cannot read")
            else:
                props[key] = v
        s = presentation(parent, tag, parent_tag, props)
        size = image_size(props) if tag == "svg" else ()
        if any(d is not None and not d >= MIN_SIZE for d in size):
            w, h = ("?" if d is None else f"{d:.3g}" for d in size)
            self.flag(f"<svg> drawn {w} by {h} px: too small to show text")
            s["reported"] = True
        if tag in ("text", "tspan") and (why := not_drawn(s)):
            self.flag(f"<{tag}> not drawn visibly: {why}")
            s["reported"] = True
        self.open.append((tag, s))

    def data(self, text: str) -> None:
        tag, s = self.open[-1]
        if text.strip() and tag not in ("text", "tspan", "title") and not s["reported"]:
            self.flag("text outside a text element: the image does not draw it")
        elif tag in ("text", "tspan") and not s["reported"] and NBSP_RUN.search(text) and text.strip():
            self.flag("a run of non-breaking spaces in text: it can push the words out of the image")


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


def page_findings(text: str, markdown: bool):
    """(index, finding) for what a rendered Markdown or HTML page does not show, found in its source text."""
    for m in DECLARATION.finditer(text):
        if not DOCTYPE_HTML.match(text, m.start()):
            yield m.start(), f"declaration, processing instruction or bogus comment: {text[m.start():m.start() + 60]!r}"
    if markdown:
        for m in LINK_DEFINITION.finditer(text):
            yield m.start(), f"link reference definition, which a page does not show: {m.group(0)[:60]!r}"
        for m in FENCE.finditer(text):
            if (info := m.group(1).strip()) and info.lower() not in FENCE_LANGUAGES:
                yield m.start(), f"code fence info string, which a page does not show: {info[:60]!r}"
        for m in LINK_TARGET.finditer(text):
            url = next(g for g in m.groups() if g is not None)  # as CommonMark reads it: references and escapes
            url = re.sub(r"\\(?=[!-/:-@\[-`{-~])", "", html.unescape(LONG_NUMBER_REF.sub("", url)))
            if SCRIPT_URL.match(re.sub(r"[\s\x00-\x1f]", "", url).lower()):
                yield m.start(), f"a link that runs code: {m.group(0)[:60]!r}"


def char_ref(ref: str) -> str:
    """Why a character reference hides something, or "" when it names a character that shows."""
    if ref.startswith("&#"):
        digits = ref[2:].rstrip(";")
        hexa = digits[:1] in "xX"
        if len(digits) > 8:
            return "a number too long to read"
        cp = int(digits[1:] if hexa else digits, 16 if hexa else 10)
        if cp == 0 or 0xD800 <= cp <= 0xDFFF or cp > 0x10FFFF:
            return "no character (a page shows a replacement mark or nothing)"
        ch = chr(cp)
    else:
        ch = html.unescape(ref)
    return f"for {describe(ch)}" if len(ch) == 1 and is_hidden(ch) else ""


def agent_file(name: str) -> bool:
    if name in ALLOWED_AGENT_FILES:
        return False
    low = name.lower()
    return low.rsplit("/", 1)[-1] in AGENT_FILES or any(f"/{d}/" in f"/{low}" for d in AGENT_DIRS)


def findings(name: str, mode: str | None, read):
    """What `name` hides. `mode` is its git file mode (None if unknown); read() returns its bytes, None if absent."""
    bad = [describe(ch) for ch in name if is_hidden(ch) or ch in "\t\n\r"]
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
    if suffix in UNREAD_MARKUP:
        yield 1, "a markup format that GitHub renders and this check does not read: write it in Markdown"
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
    newlines = [m.start() for m in re.finditer("\n", text)]

    def at(i: int) -> int:  # the line that character i is on
        return bisect.bisect_left(newlines, i) + 1

    for i, what in hidden_chars(text):
        yield at(i), what
    for m in WIDE_GAP.finditer(text):
        yield at(m.start()), f"a run of {len(m.group(0))} spaces: it pushes what follows out of view"
    if suffix in PAGE_SUFFIXES | {".svg"}:
        for m in COMMENT.finditer(text):
            yield at(m.start()), f"comment: {m.group(0)[:60]!r}"
        for m in CHAR_REF.finditer(text):
            if why := char_ref(m.group(0)):
                yield at(m.start()), f"character reference {m.group(0)[:40]}: {why}"
    if suffix == ".svg":
        yield from svg_findings(data)
    elif suffix in PAGE_SUFFIXES:
        for i, what in page_findings(text, suffix in MARKDOWN_SUFFIXES):
            yield at(i), what
        page = Page()
        page.feed(LONG_NUMBER_REF.sub("\ufffd", text))  # flagged above; Python cannot convert so many digits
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


def objects(rev: str) -> list:
    """The commit that `rev` names, and every annotated tag on the way to it, as (label, mode, reader): their messages
    and names are checked like the text of a file."""
    found, sha = [], git("rev-parse", "--verify", rev).decode().strip()
    while git("cat-file", "-t", sha).strip() == b"tag":  # a tag can point to another tag
        body = git("cat-file", "tag", sha)
        found.append((f"tag object {sha}", None, lambda body=body: body))
        sha = body.split(b"\n", 1)[0].split()[1].decode()  # its first line: object <sha>
    commit = git("rev-parse", "--verify", rev + "^{commit}").decode().strip()
    return found + [(f"commit object {commit}", None, lambda: git("cat-file", "commit", commit))]


def files(argv: list[str]) -> list:
    """(path, git file mode, reader) for every file git tracks, for every file of the commit given with --rev, or for
    the files given and every file in the folders given."""
    if argv[:1] == ["--rev"]:
        return objects(argv[1]) + [(name, f[0], lambda obj=f[2]: git("cat-file", "blob", obj))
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


def printable(s: str) -> str:
    """s with every character that would move or hide text in a terminal written as an escape."""
    if s.isascii() and s.isprintable():  # most lines: nothing to escape
        return s
    return "".join(ch.encode("unicode_escape").decode() if is_hidden(ch) or ch in "\t\n\r" else ch for ch in s)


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
        found = []
        try:
            found.extend(findings(name, mode, read))  # keeps what was found before a failure
        except Exception as e:  # noqa: BLE001  whatever breaks the check is reported, never skipped
            found.append((1, f"the check could not read all of this file ({type(e).__name__}: {str(e)[:80]})"))
        for line, what in found:
            print(printable(f"{name}:{line}: {what}"))
            count += 1
    print(f"{count} finding(s) in {len(names)} file(s)", file=sys.stderr)
    return 1 if count else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
