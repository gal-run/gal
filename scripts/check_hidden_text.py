#!/usr/bin/env python3
"""Find what a person reviewing this repository does not see but an AI agent reads or loads.

Checks every file tracked by git, every file of one commit (--rev, which also checks the commit's message and names,
and those of every annotated tag REV leads through), or the files and folders given, for
  - characters that do not show, or that move text: format characters (category Cf: zero-width characters,
    bidirectional controls, the Unicode tag block U+E0000 to U+E007F, which can spell out ASCII invisibly), control
    characters other than tab and line breaks (Cc), a carriage return without a line feed (a terminal writes what
    follows over the line), line and paragraph separators (Zl, Zp), private-use characters (Co), variation selectors
    (U+FE00 to U+FE0F, U+E0100 to U+E01EF, and the Mongolian ones), the letters that render as nothing (U+034F,
    U+115F, U+1160, U+17B4, U+17B5, U+2800, U+3164, U+FFA0), the unassigned code points that fonts and browsers
    ignore (U+2065, U+FFF0 to U+FFF8), and anything in plane 14 (tags, variation selectors and the unassigned code
    points around them). A byte-order mark at the very start of a file is allowed, and so is U+FE0F right after a
    character that has an emoji form (a warning sign, a check mark, a digit that U+20E3 encloses), so that such an
    emoji shows as one; an emoji joined with a zero-width joiner is flagged. A run of 200 or more columns of white
    space, which pushes what follows out of view, is flagged too: a tab counts up to the next multiple of 8, and in
    Markdown, HTML and SVG so do references such as `&nbsp;`, `&#160;` and `&emsp;`. File names are checked for the
    same characters, for tabs and line breaks, and for a dot or a space at the end of a name or of a folder name
    (Windows drops it, so `CLAUDE.md.` is `CLAUDE.md` there);
  - text that is not valid UTF-8, and NUL bytes in any file but an image, video, font, PDF, audio, data or archive file
    (UTF-16 text has them). Files with those suffixes are not opened by this check unless they hold text: no NUL in
    the first 8 KiB and valid UTF-8 means a viewer shows a broken file while an agent reads the words, so that is
    flagged and the text is read like any other;
  - symbolic links, which can point outside the checkout, and submodules, whose files this check does not see;
  - in Markdown, HTML and SVG files: comments (`<!-- ... -->`, also one left open at the end of a file) and character
    references to the characters above, such as `&#x200B;`, or to no character at all (`&#0;`, `&#xD800;`, a number
    too long to read);
  - in Markdown and HTML files, what a rendered page runs or does not show: declarations other than `<!DOCTYPE
    html>`, CDATA sections, processing instructions and other bogus comments (`<!x ...>`, `<?x ...>`, `</ x>`), link
    reference definitions (`[label]: url "title"`, and the `[//]: # (text)` comment idiom: a page shows none of it, so
    links are written inline; a line such as `[INFO]: Server started` is plain text, not a definition, and is not
    flagged), code fence info strings other than a language name from a short list, the elements script, style, link,
    template, iframe, object, embed, noscript, head, title, meta, base, frame, frameset and applet, inline svg and
    math (drawings belong in .svg files, which this check reads strictly), every other element of HTML that is not on
    a short list of ordinary visible ones (so rp, noembed, noframes, datalist, dialog, area, map, param, canvas,
    video, audio, select, textarea, bdo and the rest are flagged; a name that is not an HTML element, such as a
    placeholder `<number>`, shows as text and is not), and the attributes hidden, popover, inert, style (CSS has too
    many ways to hide text to list them, and this repository uses none), event handlers such as onload, and
    `javascript:` links, in HTML and in Markdown links. Files in the other markup formats GitHub renders or draws
    (MDX, reStructuredText, also as .rst.txt and .rest.txt, AsciiDoc, Org, Textile, notebooks, and the diagram, map
    and 3D formats .mmd, .mermaid, .geojson, .topojson and .stl) are flagged, since this check does not read them;
    a Markdown file is one whose name ends in .md, .markdown, .litcoffee or another Markdown suffix, and that
    includes a file named just `.md`;
  - SVG files, read with an XML parser as a browser reads them and held to what this repository's drawings use: one
    svg element at the root, holding g, defs, title, path, rect, circle, ellipse, line, polyline, polygon, text,
    tspan, linearGradient, radialGradient and stop, their geometry and paint attributes with plain values, and aria-
    and data- attributes. Everything else is flagged: other elements (desc, metadata, script, foreignObject, switch,
    use, a nested svg, set, animate and the rest), other attributes (style, href, clip-path, mask, filter,
    textLength, dx, letter-spacing, xml:space, event handlers, systemLanguage and the rest), values this check
    cannot read (calc(), var(), escapes, !important, a skew or matrix transform, a transform function with the wrong
    number of values or not written in lower case, a list of positions, a word where only a few keywords are valid:
    text-anchor takes start, middle, end or inherit and nothing else), a file that is not well-formed XML, DOCTYPEs
    and processing instructions. So is text the image does not draw visibly: text outside a text element, text where
    SVG does not draw it (inside defs, a shape, a gradient or another text element), a run of three or more
    non-breaking or other Unicode spaces anywhere in the text of one text element (counted after references such as
    `&#160;` are decoded, across line breaks, CDATA sections and tspan elements, and with ordinary spaces between
    them), and text with display none, visibility hidden, an opacity near 0 (0.1 or less), no visible fill or stroke
    (a dashed outline does not count), a gradient fill, or a drawn size, after every transform and the viewBox, under
    4 px or over 1000 px, counting what it inherits from the elements around it; an outline counts as visible from
    0.5 px. The image's own size counts: given in px, pt, pc, in, cm, mm or q, or in em, ex, ch or rem (counted
    against the root's own font size, 16 px unless it sets one), both or one of them (the other then follows the
    viewBox); otherwise the page that shows it sets it, anywhere from a browser's default of 300 by 150 px fitted to
    the viewBox (or the viewBox's own size, if smaller) to the viewBox fitted to 1000 px. An image drawn under 4 px
    wide or high shows no text;
  - agent configuration files: files and folders that AI coding agents load by themselves when they open a checkout
    (instruction files such as CLAUDE.md or .cursorrules, settings, hooks, MCP server lists, skills), matched without
    regard to case and without a trailing dot or space, as macOS and Windows checkouts match them. The list holds the
    files and folders the agents of question 001 document, and the further ones named in AGENT_FILES and AGENT_DIRS
    below. The only ones allowed are the root AGENTS.md and GEMINI.md, which this repository maintains. An agent that
    is on neither list is not caught until its names are added.

A finding in collected data is evidence to review, not to hide. What this does not find, so that a reviewer must:
  - text drawn so that it cannot be seen by other means: white on white, under another shape, on top of other text, a
    position off the page (`x="-9999"`, a far translate), more text than the image is wide, a font that draws
    nothing, a text size or an opacity just above the thresholds;
  - words in attributes such as alt, aria-label, class, id, font-family and data-*, in an SVG's title element, in the
    titles of Markdown links and images, and in the destination of a link (`[a](https://example.org/?q=words)`);
  - the content of a collapsed details element, and text that pushes other text out of view without a run of 200
    columns: several shorter gaps on one line, or a very long line, which scrolls sideways in a code block;
  - what a renderer does with Markdown text: math (`$\\phantom{words}$`, `\\color{white}`) and the diagrams of mermaid
    fences are drawn, not shown as written;
  - how GitHub shows a change: a .gitattributes file can mark files generated or vendored, which collapses their
    diff, so a reviewer opens such a file instead of trusting the diff;
  - a Git LFS pointer in place of a file, the inside of images, PDFs, fonts and archives, unassigned characters that
    are not ignored (fonts draw them as a box, or not at all), and meaning hidden in plain words.

A reviewer still reads every changed line.

Run the copy on main, never the one in a branch under review (SECURITY.md says why), from the repository root:
  git show origin/main:scripts/check_hidden_text.py | python3 -I - [PATH ...]
  git show origin/main:scripts/check_hidden_text.py | python3 -I - --rev COMMIT   a commit, read from git, not disk
At most 200 findings of one file are printed, then how many more (a file is not read on after 1000: that is finding
enough). Run outside a git repository, name the files or folders to check.
Exit 0: clean, 1: findings (a file the check cannot read is a finding), 2: a path or a commit does not exist, or git
cannot be read.
"""
from __future__ import annotations

import bisect
import html
import math
import re
import subprocess
import sys
import unicodedata
from codecs import getincrementaldecoder
from functools import lru_cache
from html.entities import html5
from html.parser import HTMLParser
from itertools import islice
from pathlib import Path
from xml.parsers import expat

# Suffixes of files that are not text. A name that ends in one of them but holds text is flagged (see text_like).
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".tif", ".tiff", ".mp4", ".webm", ".mov",
                   ".avi", ".mkv", ".mp3", ".wav", ".ogg", ".flac", ".m4a", ".woff", ".woff2", ".ttf", ".otf", ".eot",
                   ".pdf", ".zip", ".gz", ".tgz", ".xz", ".bz2", ".7z", ".tar", ".blend", ".npy", ".npz", ".parquet"}
# Zero-width and other code points that render as nothing; U+2065 and U+FFF0 to U+FFF8 are unassigned, and ignored.
INVISIBLE = ({0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x180B, 0x180C, 0x180D, 0x180F, 0x2065, 0x2800, 0x3164, 0xFFA0}
             | set(range(0xFFF0, 0xFFF9)))
BOM = chr(0xFEFF)
# The characters with an emoji form (emoji-variation-sequences.txt of Unicode 16): U+FE0F after one of them is an emoji.
EMOJI_BASES = (
    0xA9, 0xAE, 0x203C, 0x2049, 0x2122, 0x2139, (0x2194, 0x2199), (0x21A9, 0x21AA), (0x231A, 0x231B), 0x2328, 0x23CF,
    (0x23E9, 0x23F3), (0x23F8, 0x23FA), 0x24C2, (0x25AA, 0x25AB), 0x25B6, 0x25C0, (0x25FB, 0x25FE), (0x2600, 0x2604),
    0x260E, 0x2611, (0x2614, 0x2615), 0x2618, 0x261D, 0x2620, (0x2622, 0x2623), 0x2626, 0x262A, (0x262E, 0x262F),
    (0x2638, 0x263A), 0x2640, 0x2642, (0x2648, 0x2653), (0x265F, 0x2660), 0x2663, (0x2665, 0x2666), 0x2668, 0x267B,
    (0x267E, 0x267F), (0x2692, 0x2697), 0x2699, (0x269B, 0x269C), (0x26A0, 0x26A1), 0x26A7, (0x26AA, 0x26AB),
    (0x26B0, 0x26B1), (0x26BD, 0x26BE), (0x26C4, 0x26C5), 0x26C8, (0x26CE, 0x26CF), 0x26D1, (0x26D3, 0x26D4),
    (0x26E9, 0x26EA), (0x26F0, 0x26F5), (0x26F7, 0x26FA), 0x26FD, 0x2702, 0x2705, (0x2708, 0x270D), 0x270F, 0x2712,
    0x2714, 0x2716, 0x271D, 0x2721, 0x2728, (0x2733, 0x2734), 0x2744, 0x2747, 0x274C, 0x274E, (0x2753, 0x2755), 0x2757,
    (0x2763, 0x2764), (0x2795, 0x2797), 0x27A1, 0x27B0, 0x27BF, (0x2934, 0x2935), (0x2B05, 0x2B07), (0x2B1B, 0x2B1C),
    0x2B50, 0x2B55, 0x3030, 0x303D, 0x3297, 0x3299, 0x1F004, (0x1F170, 0x1F171), (0x1F17E, 0x1F17F), 0x1F202, 0x1F21A,
    0x1F22F, 0x1F237, (0x1F30D, 0x1F30F), 0x1F315, 0x1F31C, 0x1F321, (0x1F324, 0x1F32C), 0x1F336, 0x1F378, 0x1F37D,
    0x1F393, (0x1F396, 0x1F397), (0x1F399, 0x1F39B), (0x1F39E, 0x1F39F), 0x1F3A7, (0x1F3AC, 0x1F3AE), 0x1F3C2, 0x1F3C4,
    0x1F3C6, (0x1F3CA, 0x1F3CE), (0x1F3D4, 0x1F3E0), 0x1F3ED, 0x1F3F3, 0x1F3F5, 0x1F3F7, 0x1F408, 0x1F415, 0x1F41F,
    0x1F426, 0x1F43F, (0x1F441, 0x1F442), (0x1F446, 0x1F449), (0x1F44D, 0x1F44E), 0x1F453, 0x1F46A, 0x1F47D, 0x1F4A3,
    0x1F4B0, 0x1F4B3, 0x1F4BB, 0x1F4BF, 0x1F4CB, 0x1F4DA, 0x1F4DF, (0x1F4E4, 0x1F4E6), (0x1F4EA, 0x1F4ED), 0x1F4F7,
    (0x1F4F9, 0x1F4FB), 0x1F4FD, 0x1F508, 0x1F50D, (0x1F512, 0x1F513), (0x1F549, 0x1F54A), (0x1F550, 0x1F567),
    (0x1F56F, 0x1F570), (0x1F573, 0x1F579), 0x1F587, (0x1F58A, 0x1F58D), 0x1F590, 0x1F5A5, 0x1F5A8, (0x1F5B1, 0x1F5B2),
    0x1F5BC, (0x1F5C2, 0x1F5C4), (0x1F5D1, 0x1F5D3), (0x1F5DC, 0x1F5DE), 0x1F5E1, 0x1F5E3, 0x1F5E8, 0x1F5EF, 0x1F5F3,
    0x1F5FA, 0x1F610, 0x1F687, 0x1F68D, 0x1F691, 0x1F694, 0x1F698, 0x1F6AD, 0x1F6B2, (0x1F6B9, 0x1F6BA), 0x1F6BC,
    0x1F6CB, (0x1F6CD, 0x1F6CF), (0x1F6E0, 0x1F6E5), 0x1F6E9, 0x1F6F0, 0x1F6F3)
EMOJI_RANGES = sorted((b, b) if isinstance(b, int) else b for b in EMOJI_BASES)
EMOJI_STARTS = [lo for lo, _ in EMOJI_RANGES]
KEYCAP_BASES = "#*0123456789"  # U+FE0F then U+20E3 makes a keycap such as 1 in a box

# Markdown, HTML and SVG.
COMMENT = re.compile(r"<!--(?:.*?-->|.*\Z)", re.S)
LONG_NUMBER_REF = re.compile(r"&#(?:[xX][0-9a-fA-F]{9,}|[0-9]{9,})")

# Markdown and HTML. A link reference definition, or a code fence, may sit in a block quote or a list item.
MARKDOWN_SUFFIXES = {".md", ".markdown", ".mdown", ".mkdn", ".mkd", ".mdwn", ".mkdown", ".ronn", ".scd", ".workbook",
                     ".livemd", ".litcoffee"}
HTML_SUFFIXES = {".html", ".htm", ".xhtml"}
# Formats GitHub renders as something other than their text, which this check does not read (see its docstring).
UNREAD_MARKUP = {".mdx", ".rst", ".rest", ".rst.txt", ".rest.txt", ".adoc", ".asciidoc", ".asc", ".org", ".textile",
                 ".rdoc", ".creole", ".mediawiki", ".wiki", ".pod", ".pod6", ".rmd", ".qmd", ".ipynb", ".mmd",
                 ".mermaid", ".geojson", ".topojson", ".stl"}
DECLARATION = re.compile(r"<!(?!--)|<\?|</(?![A-Za-z])")
DOCTYPE_HTML = re.compile(r"<!doctype\s+html\s*>", re.I)
# A label may break lines, and holds no unescaped bracket, so each scan ends at the next one.
LINK_DEFINITION = re.compile(r"^[ \t>*+\-\d.)]*\[(?:[^\[\]\\]|\\[\s\S]){0,999}\]:", re.M)
# What follows `]:` in a line like `[INFO]: Server started`: a destination and then a word that is no title, so that
# CommonMark does not read a definition, and the line is shown as written. Spaces are the ASCII ones, as in CommonMark.
NOT_A_DEFINITION = re.compile(r"[ \t]*(?:<[^<>\n]*>|[^ \t\n\r\f\v<][^ \t\n\r\f\v]*)[ \t]+(?![\"'(])[^ \t\n\r\f\v]")
FENCE = re.compile(r"^[ \t>*+\-\d.)]*(?:`{3,}|~{3,})(.*)$", re.M)
FENCE_LANGUAGES = {"sh", "bash", "shell", "console", "zsh", "text", "txt", "python", "json", "jsonc", "yaml", "yml",
                   "toml", "ini", "diff", "tex", "bibtex", "csv", "tsv", "html", "xml", "markdown", "hcl", "dockerfile",
                   "sql", "js", "javascript", "ts", "typescript", "go", "rust", "c", "cpp", "java", "ruby", "makefile"}
HIDING_TAGS = {"script", "style", "link", "template", "iframe", "object", "embed", "noscript", "head", "title", "meta",
               "base", "frame", "frameset", "applet", "svg", "math"}
# Every element of HTML, with the obsolete ones, as of 2026. A name that is not here (a placeholder such as <number>)
# is an unknown element: a browser shows what it holds, and GitHub drops the tag and keeps the text.
HTML_ELEMENTS = set("""
    a abbr acronym address applet area article aside audio b base basefont bdi bdo bgsound big blink blockquote body br
    button canvas caption center cite code col colgroup data datalist dd del details dfn dialog dir div dl dt em embed
    fieldset figcaption figure font footer form frame frameset h1 h2 h3 h4 h5 h6 head header hgroup hr html i iframe
    image img input ins isindex kbd keygen label legend li link listing main map mark marquee math menu menuitem meta
    meter multicol nav nextid nobr noembed noframes noscript object ol optgroup option output p param picture plaintext
    portal pre progress q rb rp rt rtc ruby s samp script search section select selectedcontent slot small source spacer
    span strike strong style sub summary sup svg table tbody td template textarea tfoot th thead time title tr track tt
    u ul var video wbr xmp""".split())
# The ordinary elements of a page that shows what they hold: text, lists, tables, links, images. An element that is
# not here but is in HTML_ELEMENTS is flagged; so is any attribute that hides text (see Page).
VISIBLE_ELEMENTS = set("""
    a abbr address article aside b big blockquote body br caption center cite code col colgroup dd del details dfn div
    dl dt em figcaption figure footer h1 h2 h3 h4 h5 h6 header hgroup hr html i img ins kbd li main mark nav ol p
    picture pre q s samp section small source span strike strong sub summary sup table tbody td tfoot th thead time tr
    tt u ul var wbr""".split())
HIDING_ATTRIBUTES = {"hidden", "style", "popover", "inert"}
SCRIPT_URL = re.compile(r"(?:java|vb)script:|data:text/html")
# A Markdown link's target: [text](url), [text](<url>) and <scheme:url>.
LINK_TARGET = re.compile(r"\]\(\s*(?:<([^<>\n]*)>|([^\s)]*))|<([a-z][\w+.-]*:[^<>\s]*)>", re.I)
GAP = 200  # columns of white space that push what follows out of view
WHITE_SPACE = re.compile(rf"\s{{{GAP},}}")
NO_TAG = re.compile(r"<(?![A-Za-z/!?])")  # a `<` that starts no tag is text; the HTML parser need not step over it
# Spaces SVG does not collapse (all white space except the ASCII kind), three or more in a row, with ordinary spaces
# between them allowed: the text of an element is joined and its ASCII white space collapsed before this is searched.
SPACE_RUN = re.compile("(?: ?[\u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]){3,}")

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
# A transform list as SVG reads it: names in lower case (it ignores the whole list otherwise), each with the number of
# values it takes; matched without lower-casing the value.
TRANSFORM_FUNCTION = (rf"(?:translate|scale)\s*\(\s*{NUMBER}(?:{SEP}{NUMBER})?\s*\)"
                      rf"|rotate\s*\(\s*{NUMBER}(?:{SEP}{NUMBER}{SEP}{NUMBER})?\s*\)")
TRANSFORM = rf"\s*(?:(?:{TRANSFORM_FUNCTION})(?:\s*(?:,\s*)?(?:{TRANSFORM_FUNCTION}))*)?\s*"
CASE_SENSITIVE = {"transform", "gradientTransform"}
# Attributes whose value is one of a few keywords (matched in lower case), so that no other word fits in them.
KEYWORD_ATTRIBUTES = {
    "text-anchor": r"start|middle|end|inherit",
    "dominant-baseline": r"auto|text-bottom|alphabetic|ideographic|middle|central|mathematical|hanging|text-top"
                         r"|no-change|reset-size|use-script|inherit",
    "alignment-baseline": r"auto|baseline|before-edge|text-before-edge|middle|central|after-edge|text-after-edge"
                          r"|ideographic|alphabetic|hanging|mathematical|inherit",
    "stroke-linecap": r"butt|round|square|inherit",
    "stroke-linejoin": r"miter|miter-clip|round|bevel|arcs|inherit",
    "fill-rule": r"nonzero|evenodd|inherit",
    "clip-rule": r"nonzero|evenodd|inherit",
    "visibility": r"visible|hidden|collapse|inherit",
    "display": r"inline|block|none|inherit",
    "gradientUnits": r"userspaceonuse|objectboundingbox",
    "spreadMethod": r"pad|reflect|repeat",
    "preserveAspectRatio": r"(?:defer\s+)?(?:none|x(?:min|mid|max)y(?:min|mid|max))(?:\s+(?:meet|slice))?",
    "font-style": r"normal|italic|oblique|inherit",
    "font-variant": r"normal|small-caps|inherit",
    "vector-effect": r"none|non-scaling-stroke",
    "shape-rendering": r"auto|optimizespeed|crispedges|geometricprecision|inherit",
    "text-rendering": r"auto|optimizespeed|optimizelegibility|geometricprecision|inherit",
    "paint-order": r"normal|(?:fill|stroke|markers)(?:\s+(?:fill|stroke|markers)){0,2}",
    "role": r"img|presentation|none|graphics-document|graphics-symbol|group|figure",
}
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
    **KEYWORD_ATTRIBUTES,
    f"{XML_NS} lang": r"[a-z]{2,3}(?:-[a-z0-9]{2,8})*",
}
FAINT = 0.1  # an opacity or alpha at or below this leaves text unreadable
MIN_SIZE, MAX_SIZE = 4, 1000  # px: text drawn smaller or larger than this cannot be read
MIN_STROKE = 0.5  # px: an outline drawn thinner than this does not show the letters
DISPLAY = 1000  # px: the box an image without an absolute width and height is assumed to be fitted into
DEFAULT_IMAGE = (300, 150)  # px: the size a browser gives an image that has a viewBox but no width and height
OF_FONT = {"em": 1, "ex": 0.5, "ch": 0.5}  # lengths relative to the font size
OF_PARENT = {"%": 0.01, **OF_FONT}  # font-size units relative to the parent's size
PX = {"pt": 4 / 3, "pc": 16, "in": 96, "cm": 96 / 2.54, "mm": 96 / 25.4, "q": 96 / 101.6}
ROOT = {"fill": "black", "fill-opacity": 1.0, "stroke": "none", "stroke-opacity": 1.0, "stroke-width": 1.0,
        "color": "black", "visibility": "visible", "font-size": 16.0, "rem": 16.0, "opacity": 1.0, "scale": (1.0, 1.0),
        "gone": "", "dashed": False, "reported": False}

# Files and folders that coding agents load on their own (question 001 measures which files each agent documents,
# the rest are agents outside its sample). Matched in lower case, wherever they are in the tree.
AGENT_FILES = {n.lower() for n in (
    "AGENTS.md", "AGENTS.override.md", "AGENTS.local.md", "AGENT.md", "CLAUDE.md", "CLAUDE.local.md", "GEMINI.md",
    "QWEN.md", "KIMI.md", "MUSE.md", "CRUSH.md", "WARP.md", "codex.md", "replit.md", ".cursorrules", ".windsurfrules",
    ".clinerules", ".goosehints", ".rules", ".roorules", ".kilocoderules", ".augment-guidelines", "HERMES.md",
    ".openhands_instructions", ".hermes.md", ".roomodes", ".kilocodemodes", ".mcp.json", "mcp.json", "opencode.json",
    "opencode.jsonc", ".opencode.json", "crush.json", ".crush.json", "kilo.json", "kilo.jsonc", ".continuerc.json",
    "copilot-instructions.md", "CONVENTIONS.md", "SKILL.md", ".aider.conf.yml", ".aider.model.settings.yml",
    ".aider.model.metadata.json", "RULES.md", "MEMORY.md", "REVIEW.md", "KNOWLEDGE.md", "SOUL.md")}
AGENT_PREFIXES = (".roorules",)  # .roorules-code and the other modes' files
AGENT_DIRS = {d.lower() for d in (
    ".agent", ".agents", ".aider", ".aiassistant", ".amazonq", ".amp", ".antigravity", ".antigravity-plugin",
    ".augment", ".claude", ".claude-plugin", ".cline", ".clinerules", ".codex", ".codex-plugin", ".cursor-plugin",
    ".continue", ".copilot", ".crush", ".cursor", ".devin", ".dsh", ".factory", ".gemini", ".github/agents",
    ".github/chatmodes", ".github/hooks", ".github/instructions", ".github/prompts", ".github/skills", ".goose",
    ".grok", ".hermes", ".junie", ".kilo", ".kilocode", ".kimi", ".kiro", ".muse", ".omp", ".opencode", ".openhands",
    ".pi", ".qwen", ".roo", ".trae", ".vibe", ".vscode", ".warp", ".windsurf", ".zcode", ".zed")}
ALLOWED_AGENT_FILES = {"AGENTS.md", "GEMINI.md"}
MAX_SHOWN = 200  # findings printed per file
MAX_FOUND = 1000  # findings counted per file: a file with more is a finding enough, and not read on


def is_hidden(ch: str) -> bool:
    """True for a character that renders as nothing, or that moves or hides text, on a page or in a terminal."""
    cat, cp = unicodedata.category(ch), ord(ch)
    return (cat in ("Cf", "Co", "Cs", "Zl", "Zp") or (cat == "Cc" and ch not in "\t\n\r") or cp in INVISIBLE
            or 0xFE00 <= cp <= 0xFE0F or 0xE0000 <= cp <= 0xE0FFF)


def names_of(keep) -> list[str]:
    """The names (without the semicolon) of the character references whose characters `keep` accepts."""
    return sorted({k.rstrip(";") for k, v in html5.items() if keep(v)}, key=len, reverse=True)


# A reference that can name a character that does not show: a number (any but one to printable ASCII, written in
# decimal or hexadecimal), the name of such a character, or `&shy` (a name browsers read without its semicolon).
PRINTABLE_ASCII = r"(?:[xX]0*(?:[2-6][0-9a-fA-F]|7[0-9a-eA-E])|0*(?:3[2-9]|[4-9][0-9]|1[01][0-9]|12[0-6]))"
HIDDEN_REF = re.compile("&(?:#(?!" + PRINTABLE_ASCII + ";)(?:[xX][0-9a-fA-F]+|[0-9]+);?|(?:"
                        + "|".join(names_of(lambda v: any(map(is_hidden, v)))) + ");|shy)")
# A reference to a character of white space (and to a tab, which counts to the next multiple of 8).
SPACES = [cp for cp in range(0x3001) if chr(cp).isspace()]
WHITE_REF = re.compile("&(?:" + "|".join(names_of(lambda v: len(v) == 1 and v.isspace())) + "|#0*("
                       + "|".join(map(str, SPACES)) + ")(?![0-9])|#[xX]0*(?i:" + "|".join(f"{c:x}" for c in SPACES)
                       + ")(?![0-9a-fA-F]));?")
TAB_REF = re.compile(r"&(?:Tab|#0*9(?![0-9])|#[xX]0*9(?![0-9a-fA-F]));?")


def describe(ch: str) -> str:
    return f"U+{ord(ch):04X} {unicodedata.name(ch, f'unnamed character, category {unicodedata.category(ch)}')}"


def emoji_selector(text: str, i: int) -> bool:
    """True when text[i] is U+FE0F that makes an emoji of the character before it, or a keycap with U+20E3 after it."""
    if text[i] != "\ufe0f" or i == 0:
        return False
    before = text[i - 1]
    if before in KEYCAP_BASES:
        return text[i + 1:i + 2] == "\u20e3"
    n = bisect.bisect_right(EMOJI_STARTS, ord(before)) - 1
    return n >= 0 and ord(before) <= EMOJI_RANGES[n][1]


def hidden_chars(text: str, bom_ok: bool = True):
    for i, ch in enumerate(text):
        if is_hidden(ch) and not (bom_ok and i == 0 and ch == BOM) and not emoji_selector(text, i):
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
        elif tag in HTML_ELEMENTS and tag not in VISIBLE_ELEMENTS:
            self.flag(f"<{tag}>: not an ordinary element of text; a browser may not show what it holds as written")
        for name, value in attrs:
            value = re.sub(r"[\s\x00-\x1f]", "", value or "").lower()
            if (name in HIDING_ATTRIBUTES or name.startswith("on") or SCRIPT_URL.match(value)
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


def font_size(value: str, parent: float, rem: float) -> float:
    """A font size in pixels; a negative one is invalid, and the parent's size stays. `rem` is the root's font size."""
    if value in FONT_SIZES:
        return FONT_SIZES[value]
    if value in ("smaller", "larger"):
        return parent / 1.2 if value == "smaller" else parent * 1.2
    n, unit = number(value), value[re.match(NUMBER, value).end():]
    if n < 0:
        return parent
    return n * parent * OF_PARENT[unit] if unit in OF_PARENT else n * rem if unit == "rem" else n * PX.get(unit, 1)


def absolute(value: str, font: float) -> float | None:
    """A length in pixels when it does not depend on the page that shows the image: a number, px, pt, pc, in, cm, mm,
    q, and em, ex, ch and rem against the font size of the root element; None for a percentage."""
    m = re.fullmatch(rf"({NUMBER})(px|pt|pc|in|cm|mm|q|em|ex|ch|rem)?", value)
    if not m:
        return None
    unit = m.group(2) or ""
    factor = font * OF_FONT[unit] if unit in OF_FONT else font if unit == "rem" else PX.get(unit, 1)
    return float(m.group(1)) * factor


def image_size(props: dict, font: float) -> tuple[float | None, float | None]:
    """The root's drawn width and height in pixels, None where the page that shows the image decides it. One absolute
    dimension and a viewBox give the other, which keeps the viewBox's proportions."""
    w, h = absolute(props.get("width", ""), font), absolute(props.get("height", ""), font)
    box = [float(n) for n in re.findall(NUMBER, props.get("viewBox", ""))]
    if box and box[2] > 0 and box[3] > 0 and (w is None) != (h is None):
        w, h = (w, w * box[3] / box[2]) if h is None else (h * box[2] / box[3], h)
    return w, h


def scale(props: dict, root: bool, font: float) -> tuple[float, float]:
    """The least and the most an element can scale what it holds: from each scale() in its transform, the smaller and
    the larger factor and, for the root, its viewBox fitted to its drawn size. Where the page that shows the image sets
    its size, anywhere from a browser's default image (DEFAULT_IMAGE, or the viewBox's own size if that is smaller)
    to fitted to a DISPLAY box."""
    lo = hi = 1.0
    for args in re.findall(r"scale\s*\(([^)]*)\)", props.get("transform", "")):
        n = [abs(float(x)) for x in re.findall(NUMBER, args)]
        lo, hi = lo * min(n), hi * max(n)
    if root and "viewBox" in props:
        box = [float(n) for n in re.findall(NUMBER, props["viewBox"])]
        if box[2] <= 0 or box[3] <= 0:  # an empty viewBox draws nothing
            return 0.0, 0.0
        w, h = image_size(props, font)
        if w is not None and h is not None:
            fx, fy = w / box[2], h / box[3]
            lo, hi = lo * min(fx, fy), hi * max(fx, fy)
        else:
            fit = min(DISPLAY / box[2], DISPLAY / box[3])
            default = min(DEFAULT_IMAGE[0] / box[2], DEFAULT_IMAGE[1] / box[3])
            lo, hi = lo * min(1.0, default), hi * fit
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
        s["font-size"] = font_size(props["font-size"], parent["font-size"], parent["rem"])
    if tag == "svg":  # the root element: what rem means below it
        s["rem"] = s["font-size"]
    s["opacity"] = parent["opacity"] * fraction(props.get("opacity", "1"))
    lo, hi = scale(props, tag == "svg", s["font-size"])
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
        self.text = None  # (chunks of character data, first line) of the text element being read
        self.parser = expat.ParserCreate(namespace_separator=" ")
        self.parser.StartElementHandler = self.start
        self.parser.EndElementHandler = self.end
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
        size = image_size(props, s["font-size"]) if tag == "svg" else ()
        if any(d is not None and not d >= MIN_SIZE for d in size):
            w, h = ("?" if d is None else f"{d:.3g}" for d in size)
            self.flag(f"<svg> drawn {w} by {h} px: too small to show text")
            s["reported"] = True
        if tag in ("text", "tspan") and (why := not_drawn(s)):
            self.flag(f"<{tag}> not drawn visibly: {why}")
            s["reported"] = True
        if tag == "text" and not s["reported"] and self.text is None:
            self.text = ([], self.parser.CurrentLineNumber)
        self.open.append((tag, s))

    def end(self, name: str) -> None:
        tag, s = self.open.pop()
        if tag == "text" and self.text is not None and not s["reported"]:  # the outermost text element that is read
            chunks, line = self.text
            self.text = None
            text = "".join(chunks)  # its whole text: expat splits it at references, line breaks and CDATA sections
            if text.strip() and SPACE_RUN.search(re.sub(r"[ \t\r\n]+", " ", text)):
                self.found.append((line, "a run of non-breaking or other Unicode spaces in text: it can push the "
                                         "words out of the image"))

    def data(self, text: str) -> None:
        tag, s = self.open[-1]
        if s["reported"]:
            return
        if tag in ("text", "tspan"):
            if self.text is not None:
                self.text[0].append(text)
        elif text.strip() and tag != "title":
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


def page_findings(text: str, markdown: bool):
    """(index, finding) for what a rendered Markdown or HTML page does not show, found in its source text."""
    for m in DECLARATION.finditer(text):
        if not DOCTYPE_HTML.match(text, m.start()):
            yield m.start(), f"declaration, processing instruction or bogus comment: {text[m.start():m.start() + 60]!r}"
    if markdown:
        for m in LINK_DEFINITION.finditer(text):
            if not NOT_A_DEFINITION.match(text, m.end()):
                yield m.start(), f"link reference definition, which a page does not show: {m.group(0)[:60]!r}"
        for m in FENCE.finditer(text):
            if (info := m.group(1).strip()) and info.lower() not in FENCE_LANGUAGES:
                yield m.start(), f"code fence info string, which a page does not show: {info[:60]!r}"
        for m in LINK_TARGET.finditer(text):
            url = next(g for g in m.groups() if g is not None)  # as CommonMark reads it: references and escapes
            url = re.sub(r"\\(?=[!-/:-@\[-`{-~])", "", html.unescape(LONG_NUMBER_REF.sub("", url)))
            if SCRIPT_URL.match(re.sub(r"[\s\x00-\x1f]", "", url).lower()):
                yield m.start(), f"a link that runs code: {m.group(0)[:60]!r}"


def ref_char(ref: str) -> tuple[str, str]:
    """(the character a character reference names, "") or ("", why it names none)."""
    if ref.startswith("&#"):
        digits = ref[2:].rstrip(";")
        hexa = digits[:1] in "xX"
        if len(digits) > 8:
            return "", "a number too long to read"
        cp = int(digits[1:] if hexa else digits, 16 if hexa else 10)
        if cp == 0 or 0xD800 <= cp <= 0xDFFF or cp > 0x10FFFF:
            return "", "no character (a page shows a replacement mark or nothing)"
        return chr(cp), ""
    return html.unescape(ref), ""


@lru_cache(maxsize=4096)  # a page that repeats one reference a million times is read once
def char_ref(ref: str) -> str:
    """Why a character reference hides something, or "" when it names a character that shows."""
    ch, why = ref_char(ref)  # a name may stand for more than one character: `&shyx` is U+00AD and then x
    if why:
        return why
    hidden = next((c for c in ch if is_hidden(c)), "")
    return f"for {describe(hidden)}" if hidden else ""


def wide_gaps(text: str, refs: bool):
    """(line, columns) of each run of GAP or more columns of white space. A tab counts up to the next multiple of 8;
    with `refs` set (Markdown, HTML and SVG), so does a reference to white space such as `&nbsp;` or `&#9;`."""
    for n, line in enumerate(text.split("\n"), 1):
        if len(line) < GAP // 8:  # a tab is the widest white space, 8 columns
            continue
        if refs and "&" in line:
            line = WHITE_REF.sub(" ", TAB_REF.sub("\t", line))
        for m in WHITE_SPACE.finditer(line.expandtabs(8)):
            yield n, len(m.group(0))


def agent_file(name: str) -> bool:
    if name in ALLOWED_AGENT_FILES:
        return False
    low = "/".join(p.rstrip(". ") for p in name.lower().split("/"))  # Windows drops a dot or a space at a name's end
    base = low.rsplit("/", 1)[-1]
    return (base in AGENT_FILES or base.startswith(AGENT_PREFIXES) or any(f"/{d}/" in f"/{low}" for d in AGENT_DIRS))


def text_like(data: bytes) -> bool:
    """True when data is text: no NUL in its first 8 KiB, and valid UTF-8 as far as that goes (a character cut off by
    the end of those bytes is not an error)."""
    head = data[:8192]
    try:
        getincrementaldecoder("utf-8")().decode(head)
    except UnicodeDecodeError:
        return False
    return b"\x00" not in head


def findings(name: str, mode: str | None, read):
    """What `name` hides. `mode` is its git file mode (None if unknown); read() returns its bytes, None if absent."""
    base = name.rsplit("/", 1)[-1].lower()

    def ends(suffixes) -> bool:  # GitHub tells a file's kind from the end of its name, and `.md` is a Markdown file
        return base.endswith(tuple(suffixes))

    bad = [describe(ch) for i, ch in enumerate(name)
           if (is_hidden(ch) and not emoji_selector(name, i)) or ch in "\t\n\r"]
    if bad:
        yield 1, f"file name holds {', '.join(bad)}"
    if any(p not in (".", "..") and p != p.rstrip(". ") for p in name.split("/")):
        yield 1, "a name ends in a dot or a space: Windows drops it, so the file is another one there"
    if agent_file(name):
        yield 1, "agent configuration file: an agent opening this checkout would load it"
    if mode == "160000":
        yield 1, "submodule: its files are not checked here"
        return
    if mode == "120000":
        yield 1, "symbolic link: it can point outside the checkout"
        return
    if ends(UNREAD_MARKUP):
        yield 1, "a markup format that GitHub renders and this check does not read: write it in Markdown"
        return
    data = read()
    if data is None:  # deleted but not yet staged
        return
    if ends(BINARY_SUFFIXES):  # images, audio, video, fonts, data files, archives: opened to see if they are text
        if not text_like(data):
            return
        yield 1, "the name says a binary file but it holds text: a viewer shows a broken file, an agent reads the words"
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

    markdown, page, svg = ends(MARKDOWN_SUFFIXES), ends(MARKDOWN_SUFFIXES | HTML_SUFFIXES), base.endswith(".svg")
    for i, what in hidden_chars(text):
        yield at(i), what
    for n, columns in wide_gaps(text, page or svg):
        yield n, f"a run of {columns} columns of white space: it pushes what follows out of view"
    if page or svg:
        for m in COMMENT.finditer(text):
            yield at(m.start()), f"comment: {m.group(0)[:60]!r}"
        for m in HIDDEN_REF.finditer(text):
            if why := char_ref(m.group(0)):
                yield at(m.start()), f"character reference {m.group(0)[:40]}: {why}"
    if svg:
        yield from svg_findings(data)
    elif page:
        for i, what in page_findings(text, markdown):
            yield at(i), what
        parser = Page()
        parser.feed(NO_TAG.sub(" ", LONG_NUMBER_REF.sub("\ufffd", text)))  # flagged above: too many digits to convert
        parser.close()
        yield from parser.found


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


def guarded(found):
    """The findings of one file; whatever breaks the check is reported as a finding, never skipped."""
    try:
        yield from found
    except Exception as e:  # noqa: BLE001
        yield 1, f"the check could not read all of this file ({type(e).__name__}: {str(e)[:80]})"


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
    try:
        names = files(argv)
    except (subprocess.CalledProcessError, OSError) as e:
        why = e.stderr.decode("utf-8", "replace").strip() if isinstance(e, subprocess.CalledProcessError) else e
        print(f"cannot list the files with git ({why or 'not in a git repository'}): run from the repository root, "
              "or name the files and folders to check", file=sys.stderr)
        return 2
    count, capped = 0, False
    for name, mode, read in names:
        found = list(islice(guarded(findings(name, mode, read)), MAX_FOUND + 1))  # one more than counted: any left?
        for line, what in found[:MAX_SHOWN]:
            print(printable(f"{name}:{line}: {what}"))
        if len(found) > MAX_SHOWN:
            more = f"{len(found) - MAX_SHOWN} more" if len(found) <= MAX_FOUND else f"{MAX_FOUND - MAX_SHOWN}+ more"
            print(printable(f"{name}: {more} finding(s) not shown"))
        count += min(len(found), MAX_FOUND)
        capped = capped or len(found) > MAX_FOUND
    print(f"{count}{'+' if capped else ''} finding(s) in {len(names)} file(s)", file=sys.stderr)
    return 1 if count else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
