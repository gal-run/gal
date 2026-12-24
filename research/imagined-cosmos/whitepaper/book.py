#!/usr/bin/env python3
"""Makes the whole paper on dark energy as one PDF: the paper, its supplement, and all 108 studies with their figures.

    python3 whitepaper/book.py          writes whitepaper/energy-of-empty-space.pdf
    python3 whitepaper/book.py --tex    writes the LaTeX to standard output instead

The look is that of our other papers (HOW-WE-WRITE.md in agent-configuration/papers), and so is most of the code. Nothing is written twice: the studies come from mono-whitepaper.md.
Needs pandoc 3 and tectonic. PANDOC and TECTONIC name the programs if they aren't on PATH.
"""
import json, os, pathlib, posixpath, re, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; NAME = "energy-of-empty-space"; FOLDER = "research/imagined-cosmos/whitepaper"; PUBLISHED = "https://github.com/gal-run/gal/blob/main/"
sys.path.insert(0, str(HERE.parents[1] / "agent-configuration/papers"))
from full import HEAD, latex, mark, outside_code, quotes

# Signs that the letters of the text don't have.
SIGNS = {**dict(zip("αβγδεζηθκλμνξπρσςτυφχψωΓΔΘΛΞΠΣΦΨΩ", "alpha beta gamma delta varepsilon zeta eta theta kappa lambda mu nu xi pi rho sigma varsigma tau upsilon varphi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Phi Psi Omega".split())),
         **dict(zip("ℓ→⇒←↔√∝∫≃≈≠≡≤≥≲≳∞∂∇∈∑±×", "ell to Rightarrow gets leftrightarrow surd propto int simeq approx ne equiv le ge lesssim gtrsim infty partial nabla in sum pm times".split()))}
SIGNS["Ḣ"] = "dot H"
LOW = {**dict(zip("₀₁₂₃₄₅₆₇₈₉₊₋", "0123456789+−")), "ₐ": "a", "ₘ": "m", "ᵢ": "i", "ⱼ": "j", "ₙ": "n", "ₖ": "k", "ₓ": "x"}; HIGH = dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ᵀ", "0123456789+−T"))
HEAD = HEAD.replace(r"\begin{document}", r"\providecommand{\square}{\text{\itshape q.\,e.\,d.}}\def\Box{\mdlgwhtsquare}" + "\n" + r"\graphicspath{{./}}" + "\n" + r"\begin{document}")


def signs(text):
    """The signs become formulas in the text, not in LaTeX: there ∫ would call \\int, and \\int calls ∫."""
    def run(table, mark): return lambda m: mark + "".join(table[c] for c in m[0]) + mark
    def change(s):
        s = re.sub(f"([{''.join(SIGNS)}])([0-9]*)", lambda m: rf"$\{SIGNS[m[1]]} {m[2]}".rstrip() + "$", s)
        s = re.sub(f"[{''.join(HIGH)}]+", run(HIGH, "^"), re.sub(f"[{''.join(LOW)}]+", run(LOW, "~"), s))
        return re.sub(r"(?<=[$^~])_(?=\w)", r"\\_", s)  # χ²_min isn't the beginning of italics
    return outside_code(text, change)


def slug(title): return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def links(text, places):
    """A link to a study stays in the PDF. Every other relative link goes to the published file."""
    def one(m):
        url = m[2]
        if re.match(r"[a-z]+:", url): return m[0]
        path, _, part = url.partition("#")
        if path in ("", "mono-whitepaper.md"): return f"]({m[1]}#{places[part]})" if part in places else "]" + "(" + PUBLISHED + FOLDER + "/mono-whitepaper.md" + ("#" + part if part else "") + ")"
        return f"]({m[1]}{PUBLISHED}{posixpath.normpath(posixpath.join(FOLDER, path))}{'#' + part if part else ''})"
    return re.sub(r"\]\((<?)([^)\s>]+)>?\)", one, text)


def text_of(markdown, places):
    """The LaTeX of a study. Pictures go where they stand in the text."""
    names = re.findall(r"(?m)^!\[[^\n]*\]\(figures/([\w-]+)\.png\)$", markdown); count = iter(range(len(names)))
    markdown = re.sub(r"(?m)^!\[[^\n]*\]\(figures/[\w-]+\.png\)$", lambda m: f"PICTURE{next(count)}END", markdown)
    made = re.sub(r"(\\\]\n\n)(?=[a-z])", r"\1\\noindent ", latex(links(signs(quotes(markdown)), places), True))
    made, n = re.subn(r"PICTURE(\d+)END", lambda m: rf"\begin{{center}}\adjustbox{{max width=.94\linewidth,max height=.42\textheight}}{{\includegraphics{{{names[int(m[1])]}.png}}}}\end{{center}}", made); assert n == len(names)
    return made


def paper():
    title, byline, text = (HERE / f"{NAME}.md").read_text().split("\n\n", 2); name, _, sub = title[2:].partition(": "); person, house, mail, day, version = byline.strip().split(" · "); out, n = [], 0
    notes = dict(re.findall(r"(?m)^\[\^(\w+)\]: (.+)$", text)); text = re.sub(r"(?m)^\[\^\w+\]: .+\n?", "", text); assert set(notes) == set(re.findall(r"\[\^(\w+)\]", text))
    for piece in re.split(r"(?m)^(?=#{1,2} )", text):
        head, words = re.match(r"(?:(#+ [^\n]+)\n)?(.*)", piece, re.S).groups(); used = {k: notes[k] for k in re.findall(r"\[\^(\w+)\]", words)}
        if m := re.match(r"## § (\d+)\. (.+)", head or ""): n += 1; assert int(m[1]) == n, head; out.append(rf"\oldsection{{{n}}}{{{quotes(m[2])}}}")
        elif head: out.append(rf"\oldpart{{{head[2:]}.}}")
        out.append(re.sub(r"(\\\]\n\n)(?=[a-z])", r"\1\\noindent ", latex(quotes(words + "".join(f"\n[^{k}]: {v}\n" for k, v in used.items())), True)))
    top = (rf"{{\centering{{\Large\addfontfeature{{LetterSpace=14}}GAL RUNTIME\par}}\vspace{{.7em}}{mark()}\par\vspace{{.55em}}{{\small\addfontfeature{{LetterSpace=6}}RESEARCH. {day.upper()}. {version.upper()}.\par}}}}\vspace{{.7em}}\noindent\rule{{\linewidth}}{{1.1pt}}\par\vspace{{-9.5pt}}\noindent\rule{{\linewidth}}{{.3pt}}\par\vspace{{1.9em}}"
           rf"{{\centering{{\fontsize{{19}}{{24}}\selectfont\bfseries {name}:\par}}\vspace{{.35em}}{{\fontsize{{14}}{{18}}\selectfont\bfseries {sub.rstrip('?')}?\par}}\vspace{{.35em}}{{\fontsize{{14}}{{18}}\selectfont\bfseries by {person}.\par}}\vspace{{1em}}\rule{{4em}}{{.4pt}}\par}}\vspace{{1.1em}}")
    end = rf"\par\vspace{{1.1em}}\noindent\hspace*{{1.5em}}{house}, {day.split(' ', 1)[1]}.\hfill\href{{mailto:{mail}}}{{{mail}}}\par\vspace{{1.6em}}{{\centering\rule{{6em}}{{.4pt}}\par}}"
    return rf"\hypersetup{{pdftitle={{{title[2:]}}},pdfauthor={{{person}}}}}\begingroup\oldpage\phantomsection\addcontentsline{{toc}}{{part}}{{The paper}}\thispagestyle{{empty}}\fancyhead{{}}\fancyhead[C]{{\ifodd\value{{page}}{{\itshape {name}.}}\else{{\itshape {person[0]}. {person.split()[-1]}.}}\fi}}\fancyhead[R]{{\ifodd\value{{page}}\thepage\fi}}\fancyhead[L]{{\ifodd\value{{page}}\else\thepage\fi}}" + top + "\n" + "\n\n".join(out) + end + r"\clearpage\endgroup\restoregeometry\setcounter{footnote}{0}"


def supplement(places):
    text = (HERE / f"{NAME}-supplement.md").read_text(); ideas = json.load(open(HERE.parent / "simulation/ideas.json")); tests = json.load(open(HERE.parent / "simulation/facts.json"))["points"]["tests"]
    numbers = subprocess.run([sys.executable, HERE / "check_paper.py", "--table"], capture_output=True, text=True, check=True).stdout
    ours = "| No. | Idea | Result | Why |\n|---:|---|---|---|\n" + "".join(f"| {i['number']} | {i['name']} | {i['group']} | {i['why']} |\n" for i in ideas)
    passed = "| Test | Value | Allowed |\n|---|---:|---:|\n" + "".join(f"| {t['test']} | {t['value']} | {t['low']} to {t['high']} |\n" for t in tests); assert all(t["ok"] for t in tests)
    for word, table in (("NUMBERS", numbers), ("IDEAS", ours), ("TESTS", passed)): assert text.count(f"\n{word}\n") == 1; text = text.replace(f"\n{word}\n", f"\n{table}\n")
    out = [r"\studypage\thispagestyle{empty}{\centering{\LARGE\bfseries Supplement\par}\vspace{.4em}{\large\itshape Everything behind the paper\par}}\vspace{1.2em}\tableofcontents", r"\newpart{Part A. What stands behind the paper}{The numbers and their sources, the two derivations in full, the forty-eight ideas, the computed universes and their tests, and what we had to correct.}"]
    for piece in re.split(r"(?m)^(?=## )", text)[1:]:
        head, _, words = piece.partition("\n"); n, title = re.match(r"## (\d+)\. (.+)", head).groups()
        out += [rf"\needspace{{8\baselineskip}}\section*{{{n}. {title}}}\piece{{{title}}}{{A{n}. {title}}}", text_of(words, places)]
    return "\n".join(out)


def studies(front, chapters, places):
    out = [r"\newpart{Part B. The earlier article}{The article of November 2026 as it stood before this paper, with its abstract. Where it differs from the paper, the paper is meant.}", rf"\section*{{Finite six-point matching and the cosmological constant in group field theory}}\piece{{The earlier article}}{{Finite six-point matching and the cosmological constant}}", text_of(raise_heads(front), places),
           r"\newpart{Part C. The 108 studies}{Every study in full, in the order in which they were done. Each says what it asked, what it found and what it leaves open. They are working texts and were written for specialists. A study that was corrected by a later one is printed as it is.}"]
    for n, (title, words) in enumerate(chapters, 1):
        name = latex(signs(quotes(title)), True).strip(); out.append(rf"\needspace{{10\baselineskip}}\section*{{Study {n}. {name}}}\piece{{Study {n}}}{{Study {n}. {name}}}\label{{study-{n}}}" + "\n" + text_of(raise_heads(words), places))
    return "\n".join(out)


def raise_heads(text): return outside_code(re.sub(r"(?m)^---$", "", text), lambda s: re.sub(r"(?m)^#(#{2,})(?= )", r"\1", s))


if __name__ == "__main__":
    front, archive = (HERE / "mono-whitepaper.md").read_text().split("\n## Archived studies\n", 1)
    front = "## Abstract\n" + front.split("## Abstract\n", 1)[1].split("## Contents\n", 1)[0] + "## Introduction\n" + front.split("\n## Introduction\n", 1)[1]
    chapters = [tuple(p.split("\n", 1)) for p in re.split(r"(?m)^## ", archive)[1:]]; assert len(chapters) == 108
    places = {slug(h): f"study-{n}" for n, (title, words) in enumerate(chapters, 1) for h in [title, *re.findall(r"(?m)^#{3,} (.+)$", words)]}
    tex = HEAD + "\n".join((paper(), supplement(places), studies(front.replace("\n## ", "\n### ").replace("## Abstract", "### Abstract", 1), chapters, places))) + "\n\\end{document}\n"
    if sys.argv[1:] == ["--tex"]: sys.exit(print(tex))
    with tempfile.TemporaryDirectory() as folder:
        folder = pathlib.Path(folder); (folder / f"{NAME}.tex").write_text(tex)
        for name in set(re.findall(r"\\includegraphics\{([\w-]+\.png)\}", tex)): shutil.copy(HERE / "figures" / name, folder / name)
        made = subprocess.run([os.environ.get("TECTONIC", "tectonic"), "-X", "compile", "--untrusted", "--keep-logs", f"{NAME}.tex"], cwd=folder, capture_output=True, text=True)
        if made.returncode: sys.exit(made.stderr[-3000:])
        lost = sorted(set(re.findall(r"Missing character: There is no (.) ", (folder / f"{NAME}.log").read_text(errors="replace")))); assert not lost, f"signs without a letter: {lost}"
        shutil.copy(folder / f"{NAME}.pdf", HERE / f"{NAME}.pdf")
