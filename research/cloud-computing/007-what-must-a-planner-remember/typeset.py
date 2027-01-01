"""Render the GAL article and its two data supplements."""
from pathlib import Path
import csv
import importlib.util
import re

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gal", here.parents[1]/"agent-configuration/papers/full.py")
gal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gal)
gal.PAPER = str(here/"paper")


def rows(name):
    with (here/"data"/(name+"-20270101.csv")).open() as f:
        yield from csv.DictReader(f)


def pairs():
    print(r"""\begin{center}\sffamily\small\begin{tikzpicture}[x=.87cm,y=.9cm]
\foreach \y/\labeltext in {0/Adjacent,1/Interleaved}{
\node[anchor=east] at (0,-\y) {\labeltext};}
\foreach \n/\hi/\lo in {1/A/A,2/A/B,3/B/C,4/B/D,5/C/A,6/C/B,7/D/C,8/D/D}{
\foreach \y/\letter in {0/\hi,1/\lo}{
\draw[rounded corners=2pt,fill=black!4,draw=black!22] (1.1*\n-.44,-\y-.32) rectangle (1.1*\n+.44,-\y+.32);
\node at (1.1*\n,-\y) {\letter};}}
\draw[ink,thick] (4.95,.48) -- (4.95,-1.48);
\node[anchor=west] at (9.8,0) {0 hosts left open};
\node[anchor=west] at (9.8,-1) {4 hosts left open};
\end{tikzpicture}\par\smallskip\footnotesize
Figure 1. Four hosts, eight requests. Only a host appearing on both sides of the line can carry a choice across it. The shared service can still constrain both orders.\end{center}""")


def table():
    scale = {r["case"]: r for r in rows("scale")}
    print(r"""\begin{center}\sffamily\small
\begin{tabular}{rrrrrr}\toprule
Shared & Count & Adjacent & Interleaved & Grouped & Attempts \\\midrule""")
    for r in rows("order"):
        if r["states"] == "1" and r["case"].startswith("rounds"):
            t = r["case"].split("-")[1]
            peaks = []
            for label in ("adjacent-", "rounds-"):
                s = scale[label+t]
                peaks.append(s["clipped_width"] if s["clipped_status"] == "exact" else "---")
            print(" & ".join([t, r["count"], *peaks, r["width"], r["work"]]) + r"\\")
    print(r"\bottomrule\end{tabular}\par\smallskip\footnotesize Table 1. Peak records and work for the same pairs of requests.\end{center}")


def summary():
    cases = list(rows("small"))
    print(r"\begin{center}\sffamily\small\begin{tabular}{lrrr}\toprule")
    print(r"Measurement & Lower & Same & Higher \\\midrule")
    for key, label in (("width", "Peak records"), ("work", "Attempted extensions")):
        diff = [int(r["clipped_"+key])-int(r["full_"+key]) for r in cases]
        print(f"{label} & {sum(x<0 for x in diff):,} & {diff.count(0):,} & {sum(x>0 for x in diff):,}" + r"\\")
    print(r"\bottomrule\end{tabular}\par\smallskip\footnotesize Table 2. Comparing clipped and full records on all "
          + f"{len(cases):,}" + r" small inputs in the original order.\end{center}")


print(gal.HEAD)
main = gal.paper().replace("RESEARCH. 1 JANUARY", "CLOUD COMPUTING. 1 JANUARY")
print(main.replace("remember?;", "remember?").replace("remember?.", "remember?"))
print(r"""\studypage\fontsize{11.5}{14.3}\selectfont\setlength{\parskip}{.7em}
\fancyhead{}\fancyhead[L]{\small\textsf{GAL \quad / \quad CLOUD COMPUTING}}
\fancyhead[R]{\small\textsf{STUDY 007 \quad / \quad 0.7.0 \quad / \quad \thepage}}
\renewcommand{\headrulewidth}{.3pt}""")
figures = {"table": table, "pairs": pairs, "summary": summary}
for number, part in enumerate(re.split(r"(?m)^# ", (here/"supplement.md").read_text())[1:], 1):
    heading, text = part.split("\n", 1)
    print(r"\clearpage\phantomsection\addcontentsline{toc}{part}{" + heading + "}")
    print(r"{\sffamily\small\color{ink}\addfontfeature{LetterSpace=7}SUPPLEMENT " + str(number) +
          r"\par}\vspace{.3em}{\sffamily\bfseries\fontsize{18}{22}\selectfont " + heading + r"\par}\vspace{.55em}")
    for chunk in re.split(r"(?m)^\[\[(\w+)\]\]$", text):
        if chunk in figures:
            figures[chunk]()
        elif chunk.strip():
            print(gal.latex(gal.quotes(chunk.strip()), True))
print(r"\end{document}")
