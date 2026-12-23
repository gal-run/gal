#!/usr/bin/env python3
"""Make a paper's PDF from its Markdown, so that the page and the PDF are one text.

  python3 papers/build.py configuration        writes papers/configuration.pdf
  python3 papers/build.py configuration --tex  prints the LaTeX instead

Reads the Markdown that these papers use: headings, paragraphs, tables, bold, code and links. It stops at anything else. Relative links become links to the
published files on GitHub. Needs tectonic (https://tectonic-typesetting.github.io) for the PDF; TECTONIC names the program if it is not on PATH.
"""
from __future__ import annotations

import os
import posixpath
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = "research/agent-configuration/papers"
PUBLISHED = "https://github.com/gal-run/gal/blob/main/"
PLAIN = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
         "κ": r"$\kappa$", "∨": r"$\vee$", "−": r"$-$", "—": "---", "–": "--", "·": r"$\cdot$"}
HEAD = r"""\documentclass[11pt]{article}
\usepackage[margin=1in]{geometry}
\usepackage{booktabs,tabularx,array,microtype}
\usepackage{hyperref}
\hypersetup{colorlinks=true,linkcolor=black,urlcolor=blue}
\setlength{\parindent}{0pt}\setlength{\parskip}{0.6em}
\begin{document}
\sloppy
"""


def escape(words: str) -> str:
    out = "".join(PLAIN.get(c, c) for c in words)
    out = re.sub(r'"([^"]*)"', r"``\1''", out)
    odd = [c for c in out if ord(c) > 127]
    assert not odd, f"no LaTeX for {odd}"
    return out


def target(href: str) -> str:
    if not re.match(r"[a-z]+:", href):
        path, _, part = href.partition("#")
        href = PUBLISHED + posixpath.normpath(posixpath.join(FOLDER, path)) + (f"#{part}" if part else "")
    return href.replace("%", r"\%").replace("#", r"\#").replace("_", r"\_")


def inline(text: str) -> str:
    out, rest = "", text
    while m := re.search(r"`([^`]+)`|\[((?:[^\[\]`]|`[^`]*`)+)\]\(([^)]+)\)|\*\*([^*]+)\*\*", rest):
        out += escape(rest[:m.start()])
        if m[1]:
            out += rf"\texttt{{{escape(m[1])}}}"
        elif m[2]:
            out += rf"\href{{{target(m[3])}}}{{{inline(m[2])}}}"
        else:
            out += rf"\textbf{{{escape(m[4])}}}"
        rest = rest[m.end():]
    assert not re.search(r"[*`\[\]]", rest), f"not read: {rest[:80]}"
    return out + escape(rest)


def table(lines: list[str]) -> str:
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in lines]
    numbers = [c.endswith(":") for c in rows[1]]
    # columns of numbers and a short first column take the width they need; the others share the line
    short = max(len(re.sub(r"\]\(.*?\)", "", row[0])) for row in rows) < 40
    columns = "".join("r" if n else "l" if short and i == 0 else r">{\raggedright\arraybackslash}X" for i, n in enumerate(numbers))
    env = ("tabularx", r"{\textwidth}") if "X" in columns else ("tabular", "")
    body = [" & ".join(map(inline, row)) + r" \\" for row in (rows[0], *rows[2:])]
    return "\n".join([r"\begin{center}\small", rf"\begin{{{env[0]}}}{env[1]}{{@{{}}{columns}@{{}}}}", r"\toprule", body[0], r"\midrule", *body[1:], r"\bottomrule",
                      rf"\end{{{env[0]}}}", r"\end{center}"])


def latex(markdown: str) -> str:
    title, subtitle, byline, *blocks = [b.strip("\n") for b in re.split(r"\n\s*\n", markdown.strip())]
    assert title.startswith("# ") and subtitle.startswith("**")
    out = [rf"\hypersetup{{pdftitle={{{escape(title[2:])}}},pdfauthor={{GAL Research}}}}", rf"\begin{{center}}{{\LARGE {inline(title[2:])}\par}}\vspace{{0.7em}}{{\large {inline(subtitle.strip('*'))}\par}}\vspace{{0.7em}}{inline(byline)}\end{{center}}"]
    for block in blocks:
        first, *more = block.split("\n")
        if m := re.match(r"(#{2,3}) (?:(\d+)\. )?(.+)$", first):
            assert not more, first
            kind = "section" if m[1] == "##" else "subsection"
            out.append(rf"\{kind}{'' if m[2] else '*'}{{{inline(m[3])}}}")
        elif first.startswith("|"):
            # a line that introduces the table stays on its page
            out.append(("\\nopagebreak\n" if out[-1].endswith(":") else "") + table(block.split("\n")))
        else:
            assert not re.match(r"[-*>]\s|\d+\. |#|```|    ", first), f"not read: {first[:80]}"
            out.append(inline(" ".join(line.strip() for line in block.split("\n"))))
    return HEAD + "\n\n".join(out) + "\n\\end{document}\n"


if __name__ == "__main__":
    name = sys.argv[1]
    tex = latex((HERE / f"{name}.md").read_text(encoding="utf-8"))
    if sys.argv[2:] == ["--tex"]:
        sys.exit(print(tex))
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / f"{name}.tex").write_text(tex, encoding="utf-8")
        subprocess.run([os.environ.get("TECTONIC", "tectonic"), "-X", "compile", "--untrusted", f"{name}.tex"], cwd=folder, check=True)
        (HERE / f"{name}.pdf").write_bytes((Path(folder) / f"{name}.pdf").read_bytes())
