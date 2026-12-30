"""Emit the evaluation monograph as TeX with the existing GAL paper design."""
import importlib.util
import re
from pathlib import Path

here = Path(__file__).resolve().parent
lib = here.parent/"agent-configuration/papers/full.py"
spec = importlib.util.spec_from_file_location("layout",lib)
layout = importlib.util.module_from_spec(spec)
spec.loader.exec_module(layout)
paper = (here/"paper.md").read_text()
title, subtitle, text = paper.split("\n\n",2)
assert title=="# Evaluations Research"
print(layout.HEAD.replace(r"\footnotesize\RaggedRight", r"\fontsize{9.6}{12}\selectfont\RaggedRight"))
print(r"""\hypersetup{pdftitle={Evaluations Research},pdfauthor={Shay Panuilov},pdfsubject={Who decided to save the appointment?}}
\begingroup\oldpage\thispagestyle{empty}
\fancyhead{}\fancyhead[C]{\itshape Evaluations Research}
\fancyhead[R]{\thepage}
{\centering{\Large\addfontfeature{LetterSpace=14}GAL RUNTIME\par}\vspace{.7em}""")
print(layout.mark())
print(r"""\par\vspace{.55em}{\small\addfontfeature{LetterSpace=5}RESEARCH · 30 DECEMBER 2026 · VERSION 0.2.0 · DRAFT\par}}
\vspace{.7em}\noindent\rule{\linewidth}{1.1pt}\par\vspace{-9.5pt}\noindent\rule{\linewidth}{.3pt}\par\vspace{1.3em}
{\centering{\fontsize{21}{24}\selectfont\bfseries Evaluations Research\par}
\vspace{.3em}{\fontsize{15}{18}\selectfont\itshape """+subtitle.strip("*")+r"""\par}
\vspace{.9em}{\fontsize{13}{17}\selectfont by Shay Panuilov\par}\vspace{.6em}\rule{4em}{.4pt}\par}\vspace{.85em}""")
notes = dict(re.findall(r"(?m)^\[\^(\w+)\]: (.+)$",text))
text = re.sub(r"(?m)^\[\^\w+\]: .+\n?","",text)
for n,part in enumerate(re.split(r"(?m)^(?=## § )",text)):
    if n:
        header,part = part.split("\n",1)
        number,heading = header[5:].split(". ",1)
        assert n==int(number)
        print(r"\oldsection{"+str(n)+"}{"+layout.quotes(heading).rstrip(".")+"}")
    refs = re.findall(r"\[\^(\w+)\]",part)
    joined = part.rstrip()+"\n\n"+"\n".join(f"[^{k}]: {notes.pop(k)}" for k in refs)
    print(layout.latex(layout.quotes(joined),True))
assert not notes
print(r"""\par\vspace{1em}{\centering\rule{5em}{.4pt}\par}\clearpage\endgroup
\studypage
\fontsize{11.5}{14.3}\selectfont
\setlength{\parskip}{.78em}
\fancyhead{}\fancyhead[L]{\small\textsf{GAL \quad / \quad EVALUATIONS RESEARCH}}\fancyhead[R]{\small\textsf{0.2.0 \quad / \quad \thepage}}
\renewcommand{\headrulewidth}{.3pt}
\renewcommand{\arraystretch}{1.18}""")
def supplement(heading,body):
    print(r"\clearpage\phantomsection\addcontentsline{toc}{part}{"+heading+r"}")
    print(r"{\sffamily\small\color{ink}\addfontfeature{LetterSpace=7}SUPPLEMENT\par}\vspace{.2em}")
    print(r"{\sffamily\fontsize{19}{22}\selectfont\bfseries "+heading+r"\par}\vspace{.65em}")
    print(layout.latex(layout.quotes(body),True))
for part in re.split(r"(?m)^# ",(here/"supplement.md").read_text())[1:]:
    heading,body=part.split("\n",1)
    supplement(heading,body)
print(r"\end{document}")
