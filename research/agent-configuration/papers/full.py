#!/usr/bin/env python3
"""Makes the full paper: agent-configuration.md, then every study with its rules, its sources and its proofs, in one PDF.

    python3 papers/full.py          writes papers/agent-configuration.pdf
    python3 papers/full.py --tex    writes the LaTeX to standard output instead

The paper itself is set as HOW-WE-WRITE.md says. Nothing is written twice: the studies come from their own folders. A link to something that the PDF holds stays in the PDF, and every other relative link goes to the published file on GitHub.
Needs pandoc 3 and tectonic. PANDOC and TECTONIC name the programs if they aren't on PATH.
"""
import os, pathlib, posixpath, re, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; NAME = "agent-configuration"; PUBLISHED = "https://github.com/gal-run/gal/blob/main/"; FOLDER = "research/agent-configuration"
STUDIES = sorted(p for p in ROOT.iterdir() if re.match(r"\d{3}-", p.name))
RULES = ("PROTOCOL", "AMENDMENT-1", "AMENDMENT-2", "AMENDMENT-3", "AMENDMENT-4", "ANALYSIS", "PATHS", "REPRODUCE", "example", "predictions", "registry", "spec/SPEC", "sources")  # what a study has beside its answer, in this order
HEAD = r"""\documentclass[10pt,openany]{article}
\usepackage[a4paper,margin=1in,headheight=14pt]{geometry}
\usepackage{newtxmath}
\usepackage[no-math]{fontspec}
\setmainfont{texgyretermes}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic]
\setsansfont{texgyreheros}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,Scale=0.9]
\setmonofont{DejaVuSansMono}[Extension=.ttf,Scale=0.78]
\usepackage{microtype,longtable,booktabs,array,calc,etoolbox,xcolor,tikz,caption,titlesec,enumitem,fancyhdr,fvextra,needspace,xurl,ragged2e,adjustbox,tocloft}
\usepackage[most]{tcolorbox}
\usepackage{newunicodechar}\newfontfamily\signs{DejaVuSans}[Extension=.ttf,Scale=0.78]\newunicodechar{⋃}{{\signs\symbol{"22C3}}}\newunicodechar{⊔}{{\signs\symbol{"2294}}}
\usepackage[bookmarksnumbered,hidelinks]{hyperref}
\definecolor{ink}{RGB}{42,93,159}\hypersetup{colorlinks=true,linkcolor=ink,urlcolor=ink,citecolor=ink}
\captionsetup{font=small,labelfont=bf,labelsep=period,skip=5pt,justification=raggedright,singlelinecheck=false}
\setlength{\LTpre}{0.7em}\setlength{\LTpost}{0.7em}\setlength{\emergencystretch}{3em}
\AtBeginEnvironment{longtable}{\footnotesize\RaggedRight\setlength{\tabcolsep}{4pt}\renewcommand{\arraystretch}{1.12}\setlength{\parskip}{0pt}}
\DefineVerbatimEnvironment{verbatim}{Verbatim}{breaklines,breakanywhere,fontsize=\small,breaksymbolleft={},frame=leftline,framerule=1.2pt,rulecolor=\color{ink!25},framesep=8pt}
\renewenvironment{quote}{\par\needspace{3\baselineskip}\vspace{0.7em}\begin{list}{}{\leftmargin2.2em\rightmargin2.2em\parsep0pt}\item[]}{\end{list}\vspace{0.3em}}
\setlist{leftmargin=1.5em,itemsep=0.15em,topsep=0.2em,parsep=0.1em}
\providecommand{\tightlist}{}\providecommand{\pandocbounded}[1]{#1}\newcounter{none}
\titleformat{\part}[display]{\centering\Huge\bfseries}{}{0pt}{}
\titleformat{\section}{\centering\large\bfseries}{\S\,\thesection.}{0.5em}{}\titlespacing*{\section}{0pt}{2.2em}{0.9em}\titleformat{\subsection}{\large\bfseries}{}{0pt}{}\titleformat{\subsubsection}{\normalsize\bfseries}{}{0pt}{}\titleformat{\paragraph}[block]{\normalsize\itshape}{}{0pt}{}
\AddToHook{cmd/subsection/before}{\Needspace{11\baselineskip}}\AddToHook{cmd/subsubsection/before}{\Needspace{6\baselineskip}}
\setcounter{secnumdepth}{1}\setcounter{tocdepth}{1}
\setlength{\cftbeforesecskip}{1.5pt}\setlength{\cftbeforepartskip}{9pt}\renewcommand{\cftsecfont}{\normalfont}\renewcommand{\cftsecpagefont}{\normalfont}\renewcommand{\cftsecleader}{\cftdotfill{\cftdotsep}}\renewcommand{\cftpartfont}{\bfseries}\renewcommand{\cftpartpagefont}{\bfseries}\renewcommand{\cfttoctitlefont}{\Large\bfseries}
\renewcommand{\topfraction}{.9}\renewcommand{\textfraction}{.07}\renewcommand{\floatpagefraction}{.8}
\pagestyle{fancy}\fancyhf{}\fancyhead[R]{\small\thepage}\renewcommand{\headrulewidth}{.3pt}
\newcommand{\newpart}[2]{\clearpage\phantomsection\addcontentsline{toc}{part}{#1}\thispagestyle{empty}\vspace*{0.2\textheight}{\Huge\bfseries #1\par}\vspace{1.2em}{\large #2\par}\clearpage}
\newcommand{\piece}[2]{\phantomsection\addcontentsline{toc}{section}{#2}\markboth{#1}{}}
\usetikzlibrary{svg.path}
% the paper: a narrower column, larger letters and paragraphs that begin with a small space. The studies after it: as many words on a page as possible
\newcommand{\paperpage}{\newgeometry{left=1.2in,right=1.2in,top=1.05in,bottom=1.05in,headheight=14pt}\setlength{\headwidth}{\textwidth}\fontsize{11}{14.2}\selectfont\setlength{\parindent}{1.4em}\setlength{\parskip}{0pt plus .5pt}}
\newcommand{\studypage}{\clearpage\restoregeometry\setlength{\headwidth}{\textwidth}\fontsize{10}{12}\selectfont\setlength{\parindent}{0pt}\setlength{\parskip}{0.55em plus .1em}\titleformat{\section}{\Large\bfseries}{\thesection}{0.6em}{}\titlespacing*{\section}{0pt}{3.5ex plus 1ex}{2.3ex plus .2ex}\renewenvironment{quote}{\begin{tcolorbox}[enhanced,breakable,colback=ink!7,colframe=ink!7,boxrule=0pt,arc=1pt,left=6pt,right=6pt,top=4pt,bottom=4pt]}{\end{tcolorbox}}\fancyhead[L]{\small\itshape\nouppercase{\leftmark}}\fancyhead[C]{}}
\newcommand{\onepart}[2]{\par\vspace{2.6em}\needspace{9\baselineskip}\phantomsection\addcontentsline{toc}{part}{#1. #2}{\centering{\LARGE\bfseries #1}\par\vspace{0.35em}{\Large\itshape #2}\par}\vspace{0.4em}}
\begin{document}
"""


def mark():
    """The GAL mark, drawn from logo.svg."""
    svg = (ROOT.parents[1] / "logo/logo.svg").read_text(); value = lambda tag, k: (re.search(rf'\b{k}="([^"]*)"', tag) or [0, None])[1]; out = []
    color = lambda c: "{rgb,255:red,%d;green,%d;blue,%d}" % tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    for tag in re.findall(r"<path[^>]*/>", svg): out.append(rf"\draw[draw={color(value(tag, 'stroke'))},line width={float(value(tag, 'stroke-width')) * 0.4}pt]" if value(tag, "stroke") else rf"\fill[fill={color(value(tag, 'fill'))}]"); out[-1] += rf" svg {{{value(tag, 'd')}}};"
    return r"\resizebox{!}{25pt}{\begin{tikzpicture}[yscale=-1]\fill[fill=" + color("#0e0e11") + r",rounded corners=48pt] (0,0) rectangle (256pt,256pt);\begin{scope}[shift={(128pt,128pt)},scale=0.4,shift={(-599.5pt,-459pt)}]" + "".join(out) + r"\end{scope}\end{tikzpicture}}"


def anchor(path):
    """The place in this PDF that holds a file of the studies, or None."""
    m = re.match(r"(\d{3})-[\w-]+(?:/(.*))?$", path)
    if not m or not (ROOT / path).exists(): return None
    rest = m[2] or "README.md"
    if rest == "README.md": return f"study-{m[1]}"
    if rest.endswith(".md") and rest[:-3] in RULES: return f"rule-{m[1]}-{rest[:-3].replace('/', '-')}"
    return f"proof-{m[1]}-{pathlib.Path(rest).stem}" if rest.startswith("formal/") and rest.endswith(".lean") else None


FIXED = r"(?ms)(^```.*?^```$|^\$\$.*?\$\$|`[^`\n]+`|(?<!\$)\$[^$\n]+\$(?!\$))"


def outside_code(text, change):
    """Applies a change to everything that isn't code or a formula."""
    return "".join(p if i % 2 else change(p) for i, p in enumerate(re.split(FIXED, text)))


def links(text, folder):
    def one(m):
        url = m[2]
        if re.match(r"[a-z]+:", url): return m[0]
        path, _, part = url.partition("#"); path = posixpath.normpath(posixpath.join(folder, path)) if path else folder
        return f"]({m[1]}#{anchor(path)})" if anchor(path) else f"]({m[1]}{PUBLISHED}{posixpath.normpath(posixpath.join(FOLDER, path))}{'#' + part if part else ''})"
    return re.sub(r"\]\((<?)([^)\s>]+)>?\)", one, text)


def short(m):
    """A short table of the paper as one block. A longtable beside a figure at the top of a page can run off its bottom."""
    return rf"{m[1]}\par\vspace{{0.7em}}{{\footnotesize\setlength{{\tabcolsep}}{{4pt}}\renewcommand{{\arraystretch}}{{1.12}}\setlength{{\parindent}}{{0pt}}\captionof{{table}}{{{m[3]}}}\centering\begin{{tabular}}{m[2]}" + "\n" + m[4] + m[5] + r"\bottomrule\end{tabular}\par}\vspace{0.7em}"


def latex(markdown, math):
    """Pandoc's LaTeX of a text whose links are done. The studies are read as GitHub reads them, and the paper with formulas and captions."""
    kinds = "markdown-auto_identifiers-smart-citations-raw_tex-yaml_metadata_block-example_lists-fancy_lists" if math else "gfm-tex_math_dollars-gfm_auto_identifiers"
    line = {**os.environ, "LINE": "96" if math else "104"}  # letters of a table that fit beside each other
    made = subprocess.run([os.environ.get("PANDOC", "pandoc"), "-f", kinds, "-t", "latex", "--wrap=none", "--syntax-highlighting=none", "--lua-filter", str(HERE / "full.lua")], input=markdown, env=line, capture_output=True, text=True, check=True).stdout
    if math: made = re.sub(r"(\\Needspace\{\d+\\baselineskip\})\n\n\\begin\{longtable\}\[\](.*?)\n\\caption\{(.*?)\}\\tabularnewline\n(.*?)\\endfirsthead\n.*?\\endlastfoot\n(.*?)\\end\{longtable\}", short, made, flags=re.S)
    return made.replace("\\bottomrule\\noalign{}\n\\endlastfoot", "\\bottomrule\\noalign{}\n\\endfoot\n\\bottomrule\\noalign{}\n\\endlastfoot")  # a table that goes on ends with a line on every page


def quotes(text):
    """Printed quotation marks. One opens after a space or a bracket if a word follows."""
    def one(m): return m[0] if m[1] else "’" if m[0] == "'" else "“" if re.search(r"(?:^|[\s(\[*_|/])$", text[max(0, m.start() - 1):m.start()]) and re.match(r"[\w*`$(\[<.–-]", text[m.end():]) else "”"
    return re.sub(FIXED + "|[\"']", one, text)


def main_text():
    text = (HERE / f"{NAME}.md").read_text(); title, byline, rest = text.split("\n\n", 2); count = {"Table": 0, "Figure": 0, "section": 0}
    def numbered(kind, n): count[kind] += 1; assert int(n) == count[kind], (kind, n, count[kind])
    def caption(m): numbered("Table", m[1]); return f"{m[3]}\n\n: {m[2]}\n"
    text = re.sub(r"(?m)^\*\*Table (\d+)\.\*\* (.+)\n\n((?:\|.*\n)+)", caption, rest + "\n")
    def drawn(m): numbered("Figure", m[1]); return f"![{m[2]}]({m[3]})"
    text = re.sub(r"!\[\*\*Figure (\d+)\.\*\* (.+)\]\((figures/[\w-]+\.svg)\)", drawn, text); assert "**Table" not in text and "**Figure" not in text
    body, listed = text.split("## References\n\n"); listed, after = re.split(r"(?=\n## Appendix)", listed, maxsplit=1)
    cite = lambda s: re.sub(r"\[(\d+(?:, \d+)*)\](?![(\[])", lambda m: "\\[" + ", ".join(f"[{n}](#ref-{n})" for n in m[1].split(", ")) + "\\]", s)
    body, after = outside_code(body, cite), outside_code(after, cite); listed = re.sub(r"(?m)^(\d+)\. ", r"\1. []{#ref-\1}", listed)
    out = []
    for piece in re.split(r"(?m)^(?=#{1,2} )", body + "## References\n\n" + listed + "\n" + after):
        if not piece.strip(): continue
        head, _, words = piece.partition("\n"); made = latex(links(quotes(words), "papers"), True)
        if m := re.match(r"# (Part \w+)\. (.+)", head): out.append(rf"\onepart{{{m[1]}}}{{{m[2]}}}")
        elif m := re.match(r"## (\d+)\. (.+)", head): numbered("section", m[1]); out.append(rf"\section{{{m[2].replace(chr(39), '’')}}}\markboth{{{m[1]}. {m[2]}}}{{}}")
        elif head == "## Abstract": out.append(r"\begin{list}{}{\leftmargin2.2em\rightmargin2.2em}\item[]\fontsize{9.5}{12.2}\selectfont{}" + made + r"\par\vspace{0.6em}{\itshape The contents of the whole document, with every study and every proof, are on page \pageref{contents}.}\end{list}\vspace{0.9em}"); continue
        elif head == "## Introduction": out.append(r"\phantomsection\addcontentsline{toc}{section}{Introduction}")
        else: name = head[3:]; out.append((r"\clearpage" if name.startswith("Appendix A") else "") + rf"\section*{{{name}}}\piece{{{name}}}{{{name}}}")
        if head == "## References": made = r"{\fontsize{9.5}{11.8}\selectfont " + made + r"\par}"
        out.append(re.sub(r"(?m)^(?=\\textbf\{Theorem \d)", lambda m: r"\smallskip ", re.sub(r"(\\\]\n\n)(?=[A-Za-z])", r"\1\\noindent ", made)))
    name, _, sub = title[2:].partition(": "); person, house, mail, day = byline.split(" · ")
    top = rf"\noindent {mark()}\hspace{{8pt}}\raisebox{{8pt}}{{\sffamily\bfseries\Large {house}}}\hfill\raisebox{{8pt}}{{\small\itshape {day}}}\par\vspace{{-2pt}}\noindent\rule{{\linewidth}}{{.4pt}}\par\vspace{{1.5em}}"
    first = rf"{{\centering{{\fontsize{{23}}{{27}}\selectfont\bfseries {name}\par}}\vspace{{0.5em}}{{\Large\itshape {sub}\par}}\vspace{{1.1em}}{{\large By {person}\par}}\vspace{{0.3em}}{{\small {house} · \href{{mailto:{mail}}}{{{mail}}}\par}}}}\vspace{{1.1em}}"
    return rf"\hypersetup{{pdftitle={{{title[2:]}}},pdfauthor={{{person}}}}}\paperpage\thispagestyle{{empty}}\fancyhead[L]{{\small {person[0]}. {person.split()[-1]}}}\fancyhead[C]{{\small\itshape {name}}}" + top + first + "\n" + "\n\n".join(out) + r"\studypage\label{contents}\tableofcontents"


def heading(short, full, label): return rf"\needspace{{8\baselineskip}}\section*{{{full}}}\piece{{{short}}}{{{full}}}\label{{{label}}}" + "\n"


def file(path, short, level):
    """One file of a study as a piece of the PDF. Its own title becomes the heading, and its headings go down by the level."""
    text = (ROOT / path).read_text().strip() + "\n"; title, _, rest = text.partition("\n"); assert title.startswith("# "), path
    title = re.sub(r"^\d{3}\. ", "", title[2:]).strip()
    rest = outside_code(rest, lambda s: re.sub(r"(?m)^(#+)(?= )", lambda m: m[1] + "#" * level, s))
    head = latex(quotes(title), False).strip()
    return heading(short, f"Study {path[:3]}. {head}", anchor(path)) + latex(links(quotes(rest), posixpath.dirname(path)), False)


def studies():
    out = [r"\newpart{Part V. The studies}{Every study in full, in the order in which they were done. Each opens with its question and its answer. A study that was corrected by a later one is printed as it is, and says so.}"]
    for p in STUDIES: out += [r"\clearpage", file(f"{p.name}/README.md", f"Study {p.name[:3]}", 0)]
    return "\n".join(out)


def rules():
    out = [r"\newpart{Part VI. The rules, written down before}{Each study since 008 wrote down its questions, its rules and its expectations before it measured, and every change of them is here with its date and its reason. The sources of the earlier studies, the first draft of a specification and other notes follow in the same order.}"]
    for p in STUDIES:
        for r in RULES:
            if (p / f"{r}.md").exists(): out.append(file(f"{p.name}/{r}.md", f"Study {p.name[:3]}: rules and sources", 1))
    return "\n".join(out)


def proofs():
    out = [r"\newpart{Part VII. The proofs}{Every theorem of the studies as Lean 4 has checked it. The lines that begin with \texttt{/--} say in words what the next statement means. No proof has a gap, and none uses more than the standard axioms.}"]
    for p in STUDIES:
        for f in sorted((p / "formal").glob("*.lean")) if (p / "formal").exists() else []:
            n = p.name[:3]; t = f"Study {n}: {f.stem}"; code = f.read_text().rstrip(); assert r"\end{Verbatim}" not in code
            out.append(heading(t, t, f"proof-{n}-{f.stem}") + "\\begin{Verbatim}[breaklines,breakanywhere,fontsize=\\footnotesize,breaksymbolleft={},breakindent=1.5em]\n" + code + "\n\\end{Verbatim}")
    return "\n".join(out)


if __name__ == "__main__":
    tex = HEAD + "\n".join((main_text(), studies(), rules(), proofs())) + "\n\\end{document}\n"
    known = set(re.findall(r"\\label\{([^}]+)\}", tex)); lost = set(re.findall(r"\\hyperref\[([^\]]+)\]", tex)) - known; assert not lost, lost
    if sys.argv[1:] == ["--tex"]: sys.exit(print(tex))
    with tempfile.TemporaryDirectory() as folder:
        folder = pathlib.Path(folder); (folder / f"{NAME}.tex").write_text(tex)
        for f in (HERE / "figures").glob("*.tex"): (folder / f.name).write_text(f.read_text())
        subprocess.run([os.environ.get("TECTONIC", "tectonic"), "-X", "compile", "--untrusted", f"{NAME}.tex"], cwd=folder, check=True); (HERE / f"{NAME}.pdf").write_bytes((folder / f"{NAME}.pdf").read_bytes())
