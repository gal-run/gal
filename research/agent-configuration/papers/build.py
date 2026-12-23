#!/usr/bin/env python3
"""Make a paper's PDF from its Markdown, so that the page and the PDF are one text.

  python3 papers/build.py configuration        writes papers/configuration.pdf
  python3 papers/build.py configuration --tex  prints the LaTeX instead

Reads the Markdown that these papers use: headings, paragraphs, lists, tables, figures, bold, italics, code, code blocks, formulas, links and numbered references. It
stops at anything else. A figure is the drawing of figures.py under the same name, for LaTeX. A table or figure is as wide as the page when a row is long or its name ends
in -wide. Relative links become links to the published files on GitHub. Needs tectonic (https://tectonic-typesetting.github.io) for the PDF; TECTONIC names the program if it is not on PATH.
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
         "κ": r"$\kappa$", "−": r"$-$", "–": "--", "·": r"$\cdot$", "é": r"\'e", "ã": r"\~a", "ö": r'\"o', "ü": r'\"u', "×": r"$\times$", "≠": r"$\neq$", "’": "'"}
HEAD = r"""\documentclass[10pt,twocolumn]{article}
\usepackage[letterpaper,margin=0.75in,columnsep=0.3in]{geometry}
\usepackage{newtxtext,newtxmath}
\usepackage{fontspec}
\setsansfont{texgyreheros}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,Scale=0.9]
\setmonofont{Inconsolatazi4}[Extension=.otf,UprightFont=*-Regular,BoldFont=*-Bold,Scale=0.93,Ligatures=TeXOff]
\usepackage{booktabs,tabularx,array,microtype,tikz,caption,titlesec,enumitem,needspace}
\usepackage{hyperref}
\hypersetup{colorlinks=true,linkcolor=ink,urlcolor=ink,citecolor=ink}
\definecolor{ink}{RGB}{42,93,159}
\captionsetup{font=small,labelfont=bf,labelsep=period,skip=5pt}
\titleformat{\section}{\large\bfseries}{\thesection}{0.6em}{}
\titleformat{\subsection}{\normalsize\bfseries}{\thesubsection}{0.6em}{}
\titlespacing*{\section}{0pt}{1.1em plus .3em}{0.4em}
\titlespacing*{\subsection}{0pt}{0.8em plus .2em}{0.3em}
\setlist{leftmargin=1.3em,itemsep=0.15em,topsep=0.25em,parsep=0pt}
\setlength{\parskip}{0pt}\setlength{\parindent}{1em}
\setcounter{topnumber}{3}\setcounter{dbltopnumber}{2}\renewcommand{\topfraction}{.9}\renewcommand{\dbltopfraction}{.9}\renewcommand{\textfraction}{.07}\renewcommand{\floatpagefraction}{.8}\renewcommand{\dblfloatpagefraction}{.8}
\newcommand{\finding}[1]{\par\vspace{0.45em}\noindent\colorbox{ink!8}{\parbox{\dimexpr\columnwidth-2\fboxsep}{\small #1}}\par\vspace{0.45em}}
\begin{document}
"""


def escape(words: str) -> str:
    # quotation marks before accents: \"u twice in a line would look like a pair of them
    parts = re.split(r'"([^"]*)"', words)
    plain = ["".join(PLAIN.get(c, c) for c in part) for part in parts]
    out = "".join(f"``{p}''" if i % 2 else p for i, p in enumerate(plain))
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
    while m := re.search(r"`([^`]+)`|\[(\d+(?:, \d+)*)\](?!\()|\[((?:[^\[\]`]|`[^`]*`)+)\]\(([^)]+)\)|\*\*((?:[^*]|\*(?!\*))+)\*\*|\*([^*]+)\*|\$([^$]+)\$", rest):
        out += escape(rest[:m.start()])
        if m[1]:
            out += rf"\texttt{{{escape(m[1])}}}"
        elif m[2]:
            out += "[" + ", ".join(rf"\hyperlink{{ref{n}}}{{{n}}}" for n in m[2].split(", ")) + "]"
        elif m[3]:
            out += rf"\href{{{target(m[4])}}}{{{inline(m[3])}}}"
        elif m[5]:
            out += rf"\textbf{{{inline(m[5])}}}"
        elif m[6]:
            out += rf"\emph{{{inline(m[6])}}}"
        else:
            out += f"${m[7]}$"
        rest = rest[m.end():]
    assert not re.search(r"[*`$]", rest), f"not read: {rest[:80]}"
    return out + escape(rest)


def table(lines: list[str], caption: str) -> str:
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in lines]
    numbers = [c.endswith(":") for c in rows[1]]
    seen = [[re.sub(r"\]\(.*?\)|[*`\[]", "", c) for c in row] for row in (rows[0], *rows[2:])]
    wide = max(sum(map(len, row)) for row in seen) > 90
    # a column of numbers or short words takes the width it needs; the others share the line
    longest = [max(len(row[i]) for row in seen) for i in range(len(numbers))]
    free = [size for n, size in zip(numbers, longest) if not n and size >= (30 if wide else 17)]
    # two columns that share the line do it by what they hold
    share = lambda size: min(max(2 * size / sum(free), .7), 1.3) if len(free) == 2 else 1
    columns = "".join("r" if n else "l" if size < (30 if wide else 17) else rf">{{\hsize={share(size):.2f}\hsize\raggedright\arraybackslash}}X" for n, size in zip(numbers, longest))
    env = ("tabularx", r"{\linewidth}") if "X" in columns else ("tabular", "")
    body = [" & ".join(map(inline, row)) + r" \\" for row in (rows[0], *rows[2:])]
    star = "*" if wide else ""
    return "\n".join([rf"\begin{{table{star}}}[t]\centering\footnotesize" + ("" if wide else r"\setlength{\tabcolsep}{4.5pt}"), rf"\caption{{{inline(caption)}}}", rf"\begin{{{env[0]}}}{env[1]}{{@{{}}{columns}@{{}}}}", r"\toprule", body[0], r"\midrule", *body[1:], r"\bottomrule", rf"\end{{{env[0]}}}", rf"\end{{table{star}}}"])


def figure(name: str, caption: str) -> str:
    star = "*" if name.endswith("-wide") else ""
    drawing = (HERE / "figures" / f"{name}.tex").read_text(encoding="utf-8")
    return "\n".join([rf"\begin{{figure{star}}}[t]\centering", drawing, rf"\caption{{{inline(caption)}}}", rf"\end{{figure{star}}}"])


def latex(markdown: str) -> str:
    whole = re.sub(r"(?ms)^```.*?^```$", lambda m: m[0].replace("\n\n", "\n\0\n"), markdown.strip())  # an empty line in a code block doesn't end it
    title, byline, *blocks = [b.strip("\n") for b in re.split(r"\n\s*\n", whole)]
    assert title.startswith("# ") and blocks[0] == "## Abstract"
    name, _, sub = title[2:].partition(": ")
    head = rf"\begin{{center}}{{\LARGE\bfseries {inline(name + (':' if sub else ''))}\par}}" + (rf"\vspace{{0.15em}}{{\Large\bfseries {inline(sub)}\par}}" if sub else "") + rf"\vspace{{0.9em}}{{\large {inline(byline)}\par}}\end{{center}}\vspace{{0.8em}}"
    out = [rf"\hypersetup{{pdftitle={{{escape(title[2:])}}},pdfauthor={{GAL Research}}}}", rf"\twocolumn[{head}]", rf"\noindent\textbf{{Abstract.}} {inline(blocks[1].replace(chr(10), ' '))}\par"]
    counts, caption, appendix, heads = {"Table": 0, "Figure": 0}, None, False, [len(out)]

    def numbered(kind: str, words: str) -> str:
        """The caption without its number, which LaTeX sets: the two must be the same."""
        counts[kind] += 1
        start = f"**{kind} {counts[kind]}.** "
        assert words.startswith(start), f"expected {start}: {words[:60]}"
        return words[len(start):]

    for block in blocks[2:]:
        lines = block.split("\n")
        first, text = lines[0], " ".join(line.strip() for line in lines)
        assert caption is None or first.startswith("|"), f"a caption without its table: {caption}"
        if m := re.match(r"(#{2,3}) (?:([\d.]+)\.? )?(.+)$", first):
            assert len(lines) == 1, first
            kind = "section" if m[1] == "##" else "subsection"
            heads.append(len(out))
            out.append((r"\appendix " if m[3].startswith("Appendix") and not appendix else "") + rf"\{kind}{'' if m[2] else '*'}{{{inline(m[3])}}}")
        elif first.startswith("|"):
            drawn = table(lines, numbered("Table", caption))
            # a float as wide as the page appears a page later at the earliest, so it goes in one section before its own
            out.insert(heads[-2] if drawn.startswith(r"\begin{table*}") else len(out), drawn)
            caption = None
        elif first.startswith("**Table "):
            caption = text
        elif m := re.match(r"!\[(.+)\]\(figures/([\w-]+)\.svg\)$", text):
            out.append(figure(m[2], numbered("Figure", m[1])))
        elif first.startswith("> "):
            out.append(rf"\finding{{{inline(' '.join(line[2:] for line in lines))}}}")
        elif text.startswith("$$"):  # in one paragraph with the text before it, or LaTeX leaves a gap
            out[-1] = out[-1].removesuffix(r"\par") + f"\n\\[{text.strip('$')}\\]"
        elif first.startswith("```"):
            assert lines[-1] == "```", f"an open code block: {first}"
            for part in "\n".join(lines[1:-1]).split("\n\0\n"):  # each part stays in one column
                out.append("\\vspace{5pt}\\noindent\\begin{minipage}{\\columnwidth}\\footnotesize\\begin{verbatim}\n" + part + "\n\\end{verbatim}\\end{minipage}\\par\\vspace{3pt}")
        elif re.match(r"\[1\]: ", first) or re.match(r"1\. ", first) and out[-1] == r"\section*{References}":
            items = [re.sub(r"^\d+\. ", "", re.sub(r"\s+", " ", i)) for i in re.split(r"\n(?=\d+\. )", block)]
            out.append("{\\footnotesize\\raggedright\\begin{enumerate}[label={[\\arabic*]},leftmargin=2.2em]\n" + "\n".join(rf"\item \hypertarget{{ref{n}}}{{}}{inline(i)}" for n, i in enumerate(items, 1)) + "\n\\end{enumerate}}")
        elif re.match(r"(- |\d+\. )", first):
            kind = "itemize" if first.startswith("- ") else "enumerate"
            items = [re.sub(r"^(- |\d+\. )", "", re.sub(r"\s+", " ", i)) for i in re.split(r"\n(?=- |\d+\. )", block)]
            out.append(rf"\begin{{{kind}}}" + "\n" + "\n".join(rf"\item {inline(i)}" for i in items) + "\n" + rf"\end{{{kind}}}")
        else:
            assert not re.match(r"[*]\s|#|```|    ", first), f"not read: {first[:80]}"
            out.append((r"\noindent " if out[-1].endswith(r"\]") else "") + inline(text) + r"\par")
    cited = {int(n) for m in re.finditer(r"\[(\d+(?:, \d+)*)\](?!\()", markdown) for n in m[1].split(", ")}
    listed = len(re.findall(r"(?m)^\d+\. ", markdown.split("## References")[1].split("\n## ")[0]))
    assert cited == set(range(1, listed + 1)), f"cited and listed references differ: {sorted(cited ^ set(range(1, listed + 1)))}"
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
