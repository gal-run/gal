"""Render the article and plots from the checked forty-place decisions."""
from pathlib import Path
import csv
import importlib.util
import re

D = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("layout", D.parents[1]/"agent-configuration/papers/full.py")
fmt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fmt)
with (D/"data/frontier-20270101.csv").open() as f:
    points = [(int(r["peak"]),int(r["min_at_best_split"])) for r in csv.DictReader(f)]


def split():
    print(r"\begin{center}\sffamily\small\begin{tikzpicture}[x=.195cm,y=.72cm]")
    for y, (d,started) in [(1,points[0]),(0,points[-1])]:
        print(rf"\node[left] at (0,{y}) {{Demand {d} / {40-d}}};")
        print(rf"\fill[black!10] (0,{y-.33}) rectangle +(40,.66);")
        print(rf"\fill[ink] (0,{y-.33}) rectangle +({started},.66);")
        print(rf"\node[right] at (40,{y}) {{\bfseries {started} start}};")
    print(r"""\draw[very thick,white] (20,-.4) -- (20,1.4);
\end{tikzpicture}\par{\footnotesize\textbf{Figure 1.} Each scheduler holds twenty rights. Only the blue places start work.}\end{center}""")


def frontier():
    print(r"""\begin{center}\sffamily\small\begin{tikzpicture}[x=.48cm,y=.173cm]
\foreach \y in {20,25,30,35,40}{
  \draw[black!12] (20,\y) -- (40,\y);
  \node[left] at (20,\y) {\y};
}
\foreach \x in {20,22,25,30,35,40}{\node[below] at (\x,19) {\x};}
\node[rotate=90] at (17.75,30) {Guaranteed starts};
\node at (30,13.6) {Maximum local demand};
\draw[dashed,ink!70] (20,38) -- (40,38);
\node[anchor=south east,ink] at (40,38) {Target of 38};""")
    coords = " ".join(f"({x},{y})" for x,y in points)
    print(r"\draw[very thick,ink] plot[mark=*,mark size=1.3pt] coordinates {"+coords+"};")
    print(r"""\draw[ink!70,dashed] (22,38) -- (22,20);
\fill[white,draw=ink,very thick] (22,38) circle[radius=2.8pt];
\end{tikzpicture}\par{\footnotesize\textbf{Figure 2.} Minimum service at the best fixed split, for forty requests.}\end{center}""")


def main():
    title, raw = (D/"paper.md").read_text().split("\n",1)
    title = title[2:]
    print(fmt.HEAD)
    print(r"\hypersetup{pdftitle={" + title + r"},pdfauthor={GAL Runtime},pdfsubject={Distributed scheduling, study 004}}")
    print(r"""\oldpage\hypersetup{urlcolor=ink}
\fancyhead{}\fancyhead[L]{\sffamily\small\color{ink}GAL RUNTIME \enspace / \enspace CLOUD COMPUTING}
\fancyhead[R]{\itshape Study 004\quad\thepage}
\fancyfoot{}\thispagestyle{empty}
\setlength{\parindent}{0pt}\setlength{\parskip}{.62em}
{\centering {\sffamily\bfseries\large\addfontfeature{LetterSpace=10}GAL RUNTIME\par}""")
    print(fmt.mark())
    print(r"""\par{\sffamily\small\color{ink}DISTRIBUTED SCHEDULING \enspace / \enspace CLOUD COMPUTING 004}\par}
\noindent\rule{\linewidth}{1.05pt}\par\vspace{-1.45em}\noindent\rule{\linewidth}{.3pt}\par
{\centering\fontsize{20}{24}\selectfont\bfseries """ + title + r"""\par}
{\centering\sffamily\small 1 January 2027\enspace · \enspace 0.4.0\enspace · \enspace Draft for author review\par}
\vspace{.5em}""")
    for i, sec in enumerate(re.split(r"(?m)^## ",raw)[1:]):
        heading, text = sec.split("\n",1)
        if i:
            print(r"\clearpage\phantomsection\addcontentsline{toc}{section}{"+heading+"}")
            print(r"{\sffamily\color{ink}\small\bfseries 0"+str(i+1)+r"}\quad{\fontsize{18}{22}\selectfont\bfseries "+heading+r"\par}\vspace{.5em}")
        for part in re.split(r"(?m)^(\[Figure .*)$",text):
            if part.startswith("[Figure 1."):
                split()
            elif part.startswith("[Figure 2."):
                frontier()
            elif part.strip():
                print(fmt.latex(fmt.quotes(part.strip()),True))
    print(r"\end{document}")


if __name__ == "__main__":
    main()
