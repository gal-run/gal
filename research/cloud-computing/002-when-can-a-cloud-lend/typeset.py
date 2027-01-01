"""Typeset the article and evidence. Render the maps from the archived cases."""
import csv
import importlib.util
from pathlib import Path
import re

D = Path(__file__).resolve().parent
source = D.parents[1] / "agent-configuration/papers/full.py"
spec = importlib.util.spec_from_file_location("layout", source)
fmt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fmt)
CHART = "[Read all the plotted states as a table](data/pairs-20270101.csv)"


def text(part):
    print(fmt.latex(fmt.quotes(part.strip()), True))


def maps():
    with (D/"data/pairs-20270101.csv").open() as f:
        rows = list(csv.DictReader(f))
    print(r"\begin{center}\sffamily\small\begin{tikzpicture}[x=.46cm,y=.46cm]")
    style = {(True, True): ("ink", "white", "B"), (True, False): ("ink!18", "black", "J"),
             (False, True): ("black!11", "black", "U"), (False, False): ("white", "black", r"$\cdot$")}
    for t, offset in ((1,0), (2,14)):
        print(r"\begin{scope}[xshift=" + str(offset*.46) + "cm]")
        title = "One tick" if t == 1 else "Two ticks"
        print(r"\node[font=\sffamily\bfseries] at (4.5,10) {" + title + "};")
        for i in range(9):
            print(rf"\node at ({i+.5},-.6) {{{i}}}; \node at (-.6,{i+.5}) {{{i}}};")
        print(r"\node at (4.5,-1.65) {Demand on A}; \node[rotate=90] at (-1.65,4.5) {Demand on B};")
        seen = set()
        for row in rows:
            if int(row["ticks"]) != t or row["eligible"] != "AB":
                continue
            x, y = int(row["a"]), int(row["b"])
            j, u = int(row["jobs"]) >= 40, int(row["busy"])*100 >= 95*48
            if (j and u) != (row["joint"] == "true") or (x,y) in seen:
                raise ValueError("bad map data")
            seen.add((x,y))
            color, fg, value = style[j,u]
            print(rf"\filldraw[fill={color},draw=black!26,line width=.2pt] ({x},{y}) rectangle ++(1,1);")
            print(rf"\node[text={fg}] at ({x+.5},{y+.5}) {{{value}}};")
        if seen != {(a,b) for a in range(9) for b in range(9)}:
            raise ValueError("incomplete map")
        print(r"\end{scope}")
    print(r"""\end{tikzpicture}\par\vspace{.35em}
\textbf{B} Both targets\quad \textbf{J} Jobs only\quad \textbf{U} Busy only\quad $\cdot$ Neither
\end{center}""")


def main():
    _, subtitle, body = (D/"paper.md").read_text().split("\n\n", 2)
    title = subtitle.strip("*")
    print(fmt.HEAD.replace(r"\footnotesize\RaggedRight",r"\fontsize{9.6}{12}\selectfont\RaggedRight"))
    print(r"\hypersetup{pdftitle={" + title + r"},pdfauthor={GAL Runtime},pdfsubject={Cloud Computing Research, study 002}}")
    print(r"""\begingroup\oldpage\thispagestyle{empty}
\fancyhead{}\fancyhead[C]{\itshape When can a cloud lend capacity safely?}\fancyhead[R]{\thepage}
{\centering{\Large\addfontfeature{LetterSpace=14}GAL RUNTIME\par}\vspace{.6em}""")
    print(fmt.mark())
    print(r"""\par\vspace{.55em}{\small\addfontfeature{LetterSpace=4}CLOUD COMPUTING RESEARCH · 1 JANUARY 2027\par}}
\vspace{.7em}\noindent\rule{\linewidth}{1.1pt}\par\vspace{-9.5pt}\noindent\rule{\linewidth}{.3pt}\par\vspace{1.15em}
{\centering{\fontsize{19}{22}\selectfont\bfseries """ + title + r"""\par}
\vspace{.65em}{\fontsize{13}{17}\selectfont Shay Panuilov\par}
\vspace{.25em}{\small Study 002 · Version 0.2.0 · Draft for author review\par}
\vspace{.4em}\rule{4em}{.4pt}\par}\vspace{.75em}""")
    notes = dict(re.findall(r"(?m)^\[\^(\w+)\]: (.+)$",body))
    body = re.sub(r"(?m)^\[\^\w+\]: .+\n?","",body)
    for i, section in enumerate(re.split(r"(?m)^(?=## § )",body)):
        if i:
            header, section = section.split("\n",1)
            number, heading = header[5:].split(". ",1)
            if int(number) != i:
                raise ValueError(header)
            print(r"\oldsection{" + number + "}{" + heading + "}")
        refs = re.findall(r"\[\^(\w+)\]",section)
        text(section.rstrip() + "\n\n" + "\n".join(f"[^{k}]: {notes.pop(k)}" for k in refs))
    if notes:
        raise ValueError("unused note")
    print(r"""\par\vspace{.7em}{\centering\rule{5em}{.4pt}\par}\clearpage\endgroup
\studypage
\fontsize{11.5}{14.3}\selectfont\setlength{\parskip}{.75em}
\fancyhead{}\fancyhead[L]{\small\textsf{GAL \quad / \quad CLOUD COMPUTING RESEARCH}}
\fancyhead[R]{\small\textsf{0.2.0 \quad / \quad \thepage}}\renewcommand{\headrulewidth}{.3pt}""")
    for part in re.split(r"(?m)^# ",(D/"supplement.md").read_text())[1:]:
        heading, body = part.split("\n",1)
        print(r"\clearpage\phantomsection\addcontentsline{toc}{part}{" + heading + "}")
        print(r"{\sffamily\small\color{ink}\addfontfeature{LetterSpace=7}SUPPLEMENT\par}\vspace{.3em}")
        print(r"{\sffamily\fontsize{19}{23}\selectfont\bfseries " + heading + r"\par}\vspace{.7em}")
        pieces = body.split(CHART)
        text(pieces[0])
        if len(pieces) > 1:
            maps()
            text(pieces[1])
    print(r"\end{document}")


if __name__ == "__main__":
    main()
