"""Render the paper and study with the shared GAL layout. Print TeX to stdout."""
import importlib.util
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
source = HERE.parent / "agent-configuration/papers/full.py"
spec = importlib.util.spec_from_file_location("layout", source)
layout = importlib.util.module_from_spec(spec)
spec.loader.exec_module(layout)


def render(body):
    print(layout.latex(layout.quotes(body), True))


def paper():
    title, subtitle, text = (HERE / "paper.md").read_text().split("\n\n", 2)
    if (title, subtitle) != ("# Cloud Computing Research", "*When can work begin?*"):
        raise ValueError("Update the title and metadata together")
    print(layout.HEAD.replace(r"\footnotesize\RaggedRight",
                              r"\fontsize{9.6}{12}\selectfont\RaggedRight"))
    print(r"""\hypersetup{pdftitle={When can work begin?},pdfauthor={GAL Runtime},
pdfsubject={Cloud Computing Research, study 001}}
\begingroup\oldpage\thispagestyle{empty}
\fancyhead{}\fancyhead[C]{\itshape When can work begin?}\fancyhead[R]{\thepage}
{\centering{\Large\addfontfeature{LetterSpace=14}GAL RUNTIME\par}\vspace{.65em}""")
    print(layout.mark())
    print(r"""\par\vspace{.55em}{\small\addfontfeature{LetterSpace=4}CLOUD COMPUTING RESEARCH · 1 JANUARY 2027\par}}
\vspace{.7em}\noindent\rule{\linewidth}{1.1pt}\par\vspace{-9.5pt}\noindent\rule{\linewidth}{.3pt}\par\vspace{1.25em}
{\centering{\fontsize{22}{26}\selectfont\bfseries When can work begin?\par}
\vspace{.65em}{\fontsize{13}{17}\selectfont Shay Panuilov\par}
\vspace{.3em}{\small Study 001 · Version 0.1.0 · Draft for author review\par}
\vspace{.45em}\rule{4em}{.4pt}\par}\vspace{.8em}""")
    notes = dict(re.findall(r"(?m)^\[\^(\w+)\]: (.+)$", text))
    text = re.sub(r"(?m)^\[\^\w+\]: .+\n?", "", text)
    for index, part in enumerate(re.split(r"(?m)^(?=## § )", text)):
        if index:
            header, part = part.split("\n", 1)
            number, heading = header[5:].split(". ", 1)
            if index != int(number):
                raise ValueError("section order")
            print(r"\oldsection{" + number + "}{" + heading + "}")
        refs = re.findall(r"\[\^(\w+)\]", part)
        render(part.rstrip() + "\n\n" + "\n".join(f"[^{k}]: {notes.pop(k)}" for k in refs))
    if notes:
        raise ValueError("unused references")
    print(r"""\par\vspace{.8em}{\centering\rule{5em}{.4pt}\par}\clearpage\endgroup
\studypage
\fontsize{11.5}{14.3}\selectfont\setlength{\parskip}{.74em}
\fancyhead{}\fancyhead[L]{\small\textsf{GAL \quad / \quad CLOUD COMPUTING RESEARCH}}
\fancyhead[R]{\small\textsf{0.1.0 \quad / \quad \thepage}}\renewcommand{\headrulewidth}{.3pt}""")
    for section in re.split(r"(?m)^# ", (HERE / "supplement.md").read_text())[1:]:
        title, body = section.split("\n", 1)
        print(r"\clearpage\phantomsection\addcontentsline{toc}{part}{" + title + "}")
        print(r"{\sffamily\small\color{ink}\addfontfeature{LetterSpace=7}SUPPLEMENT\par}\vspace{.3em}")
        print(r"{\sffamily\fontsize{19}{23}\selectfont\bfseries " + title + r"\par}\vspace{.7em}")
        render(body)
    print(r"\end{document}")


if __name__ == "__main__":
    paper()
