"""Print GAL article and linked tables from the observations and trial results."""
from pathlib import Path
import importlib.util
import json
import re

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gal", here.parents[1]/"agent-configuration/papers/full.py")
gal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gal)
gal.PAPER = str(here/"paper")


def sources():
    print(r"""\begin{center}\sffamily\fontsize{9.5}{12}\selectfont
\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.14}
\begin{tabular}{@{}p{4.4cm}p{1.6cm}p{7cm}@{}}\toprule
Source and release & Language & Decision site \\\midrule""")
    last = ""
    for r in json.loads((here/"observations.json").read_bytes()):
        if r["group"] != last:
            last = r["group"]
            print(r"\addlinespace\multicolumn{3}{l}{\textbf{"+last+r"}}\\")
        name = r["component"] + " " + r["release"].replace("release-", "").replace("slurm-", "")
        symbol = r["symbol"].replace("_",r"\_")
        print(r"\href{" + r["source"] + "}{" + name + "} & " + r["language"] + " & " +
              r"{\fontsize{8}{10}\selectfont\ttfamily " + symbol + r"}\\")
    print(r"\bottomrule\end{tabular}\end{center}")


def times():
    print(r"""\begin{center}\sffamily\small
\begin{tabular}{lrrrrr}\toprule
Batch & Count & C++ & Go & Python & Go / C++ \\\midrule""")
    for name, row in json.loads((here/"data/timings-20270101.json").read_bytes()).items():
        m = row["median_ns"]
        ms = [f"{m[k]/1e6:.3f}" for k in ("C++", "Go", "Python")]
        print(" & ".join([name.title(), str(row["count"]), *ms, f"{m['Go']/m['C++']:.2f}"]) + r"\\")
    print(r"\bottomrule\end{tabular}\end{center}")


print(gal.HEAD)
main = gal.paper().replace("RESEARCH. 1 JANUARY", "CLOUD COMPUTING. 1 JANUARY")
main = main.replace("scheduler?;", "scheduler?").replace("scheduler?.", "scheduler?")
print(main)
print(r"""\studypage\fontsize{11.5}{14.3}\selectfont\setlength{\parskip}{.7em}
\fancyhead{}\fancyhead[L]{\small\textsf{GAL \quad / \quad CLOUD COMPUTING}}
\fancyhead[R]{\small\textsf{STUDY 006 \quad / \quad 0.6.0 \quad / \quad \thepage}}
\renewcommand{\headrulewidth}{.3pt}""")
for number, part in enumerate(re.split(r"(?m)^# ", (here/"supplement.md").read_text())[1:], 1):
    heading, text = part.split("\n", 1)
    print(r"\clearpage\phantomsection\addcontentsline{toc}{part}{" + heading + "}")
    print(r"{\sffamily\small\color{ink}\addfontfeature{LetterSpace=7}SUPPLEMENT " + str(number) +
          r"\par}\vspace{.3em}{\sffamily\bfseries\fontsize{18}{22}\selectfont " + heading + r"\par}\vspace{.55em}")
    for chunk in re.split(r"(?m)^\[\[(\w+)\]\]$", text):
        if chunk in ("sources", "times"):
            {"sources": sources, "times": times}[chunk]()
        elif chunk.strip():
            print(gal.latex(gal.quotes(chunk.strip()), True))
print(r"\end{document}")
