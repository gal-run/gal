"""Set the paper in GAL's shared style, followed by the experimental supplement."""
from pathlib import Path
import importlib.util
import json
import re

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gal", here.parents[1]/"agent-configuration/papers/full.py")
gal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gal)
gal.PAPER = str(here/"paper")


def places():
    print(r"""\begin{center}\sffamily\small\begin{tikzpicture}[x=1cm,y=1cm]
\node[anchor=west] at (0,0) {\textbf{Room by state}};
\foreach \x/\l in {4/Site A,6.2/Site B,8.4/Service,11.35/Placement}{
\node[align=center] at (\x,0) {\l};
}
\foreach \y/\l/\p in {1/First/A,2/Second/B,3/Least room/None}{
\node[anchor=west] at (0,-\y) {\l};
\node at (11.35,-\y) {\p};
\foreach \x in {4,6.2,8.4}{
\draw[fill=black!4,draw=black!18,rounded corners=2pt] (\x-.72,-\y-.32) rectangle (\x+.72,-\y+.32);
\node at (\x,-\y) {0};}}
\foreach \x/\y in {4/1,8.4/1,6.2/2,8.4/2,8.4/3}{
\fill[ink,rounded corners=2pt] (\x-.72,-\y-.32) rectangle (\x+.72,-\y+.32);
\node[white] at (\x,-\y) {1};}
\draw[ink] (0,-2.5) -- (12.5,-2.5);
\end{tikzpicture}\par\footnotesize Figure 1. The third row is a bound. It need never occur.\end{center}""")


def counts():
    data = json.loads((here/"data/summary-20270101.json").read_text())
    print(r"""\begin{center}\small\sffamily
\begin{tabular}{lrrrr}\toprule
Menu & Learning helps & Equal maxima & Shared omitted & First fit \\\midrule""")
    keys = ["information_helps", "equal_counts_disjoint", "shared_omission", "greedy_loss"]
    for name, row in data.items():
        print(" & ".join([name.title()] + [str(row[k]) for k in keys]) + r"\\")
    print(r"\midrule Total & " + " & ".join(str(sum(r[k] for r in data.values())) for k in keys) +
          r"\\\bottomrule\end{tabular}\par\smallskip\footnotesize Table 1. Counts across all pairs of states.\end{center}")


print(gal.HEAD)
main = gal.paper().replace("RESEARCH. 1 JANUARY", "CLOUD COMPUTING. 1 JANUARY")
main = main.replace(r"observation;\par", r"observation\par")
print(main)
print(r"""\studypage\fontsize{11.5}{14.3}\selectfont\setlength{\parskip}{.7em}
\fancyhead{}\fancyhead[L]{\small\textsf{GAL \quad / \quad CLOUD COMPUTING}}
\fancyhead[R]{\small\textsf{STUDY 005 \quad / \quad 0.5.0 \quad / \quad \thepage}}
\renewcommand{\headrulewidth}{.3pt}""")
for number, part in enumerate(re.split(r"(?m)^# ", (here/"supplement.md").read_text())[1:], 1):
    heading, text = part.split("\n", 1)
    print(r"\clearpage\phantomsection\addcontentsline{toc}{part}{" + heading + "}")
    print(r"{\sffamily\small\color{ink}\addfontfeature{LetterSpace=7}SUPPLEMENT " + str(number) +
          r"\par}\vspace{.3em}{\sffamily\bfseries\fontsize{18}{22}\selectfont " + heading + r"\par}\vspace{.55em}")
    for chunk in re.split(r"(?m)^\[\[(\w+)\]\]$", text):
        if chunk in ("places", "counts"):
            {"places": places, "counts": counts}[chunk]()
        elif chunk.strip():
            print(gal.latex(gal.quotes(chunk.strip()), True))
print(r"\end{document}")
