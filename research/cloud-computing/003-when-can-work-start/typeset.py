"""Build the article with the GAL house layout and figures from checked data."""
from pathlib import Path
import importlib.util
import json
import re
import sys

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
from bounds import Counter, witness

spec = importlib.util.spec_from_file_location("layout", D.parents[1]/"agent-configuration/papers/full.py")
fmt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fmt)


def timeline():
    rows = [Counter(i,1,2,2) for i in ("A","B")]
    print(r"\begin{center}\sffamily\small\begin{tikzpicture}[x=.88cm,y=.64cm]")
    for upper, base in [(True,0),(False,7.0)]:
        matrix = witness(4,4,2,rows,upper=upper)
        print(r"\begin{scope}[xshift=" + str(base*.88) + "cm]")
        for i, (label, sequence) in enumerate(matrix.items()):
            print(rf"\node[left] at (-.05,{-i}) {{\small {label}}};")
            for j, available in enumerate(sequence):
                color = "ink" if available else "black!8"
                print(rf"\fill[{color},rounded corners=.8pt] ({j}, {-i-.4}) rectangle +(0.93,.8);")
                if available:
                    print(rf"\node[white] at ({j+.465},{-i}) {{1}};")
        for j in range(4):
            print(rf"\node[black!65] at ({j+.465},.9) {{\footnotesize {j+1}}};")
        hits = sum(sum(x)>=2 for x in zip(*matrix.values()))
        print(rf"\node[ink] at (1.9,-2.18) {{\bfseries {hits} opportunities}};\end{{scope}}")
    print(r"\end{tikzpicture}\par{\footnotesize\textbf{Figure 1.} Each blue square offers one complete place for a start. Columns are ticks.}\end{center}")


def precision():
    r = json.loads((D/"data/summary-20270101.json").read_text())["split"]
    print(r"\begin{center}\sffamily\small\begin{tikzpicture}[x=.88cm,y=.68cm]")
    for y, desc, count in [(1, "One window", r["point_before"]), (0, "Two halves", r["point_after"])]:
        print(rf"\node[left] at (0,{y}) {{{desc}}};")
        print(rf"\fill[ink!11] (0,{y-.35}) rectangle +(8,.7);")
        print(rf"\fill[ink] (0,{y-.35}) rectangle +({8*count/r['inputs']:.5f},.7);")
        print(rf"\node[right] at (8.05,{y}) {{\bfseries {count} of {r['inputs']}}};")
    print(r"\end{tikzpicture}\par{\footnotesize\textbf{Figure 2.} Cases in which the retained data fix the exact number of hits.}\end{center}")


def main():
    title, raw = (D/"paper.md").read_text().split("\n",1)
    title = title.removeprefix("# ")
    sections = re.split(r"(?m)^## ",raw)[1:]
    print(fmt.HEAD)
    print(r"\hypersetup{pdftitle={" + title + r"},pdfauthor={GAL Runtime},pdfsubject={Cloud Computing Research, study 003}}")
    print(r"""\oldpage\hypersetup{urlcolor=ink}
\fancyhead{}\fancyhead[L]{\sffamily\small\color{ink}GAL RUNTIME \enspace / \enspace CLOUD COMPUTING}
\fancyhead[R]{\itshape Study 003\quad\thepage}
\fancyfoot{}\thispagestyle{empty}
\setlength{\parindent}{0pt}\setlength{\parskip}{.62em}
{\centering {\sffamily\bfseries\large\addfontfeature{LetterSpace=10}GAL RUNTIME\par}""")
    print(fmt.mark())
    print(r"""\par{\sffamily\small\color{ink}CLOUD COMPUTING RESEARCH \enspace / \enspace 003}\par}
\noindent\rule{\linewidth}{1.05pt}\par\vspace{-1.45em}\noindent\rule{\linewidth}{.3pt}\par
{\centering\fontsize{20}{24}\selectfont\bfseries """ + title + r"""\par}
{\centering\sffamily\small 1 January 2027\enspace · \enspace 0.3.0\enspace · \enspace Draft for author review\par}
\vspace{.5em}""")
    for i, sec in enumerate(sections):
        heading, text = sec.split("\n",1)
        if i:
            print(r"\clearpage\phantomsection\addcontentsline{toc}{section}{"+heading+"}")
            print(r"{\sffamily\color{ink}\small\bfseries 0"+str(i+1)+r"}\quad{\fontsize{18}{22}\selectfont\bfseries "+heading+r"\par}\vspace{.5em}")
        for part in re.split(r"(?m)^(\[Figure .*)$", text):
            if part.startswith("[Figure 1."):
                timeline()
            elif part.startswith("[Figure 2."):
                precision()
            elif part.strip():
                print(fmt.latex(fmt.quotes(part.strip()),True))
    print(r"\end{document}")


if __name__ == "__main__":
    main()
