"""Use the GAL paper layout and its shared pandoc filter. Write TeX to stdout."""
import re
from pathlib import Path
import importlib.util
here = Path(__file__).resolve().parent
source = here.parent / 'agent-configuration/papers/full.py'
spec = importlib.util.spec_from_file_location('gal',source)
gal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gal)
gal.PAPER = str(here / 'paper')
title = 'Governed Coding Swarm: Unifying the centralized and decentralized properties of multi agent systems'
assert (here/'paper.md').read_text().startswith('# '+title+'\n')
print(gal.HEAD.replace(r'\footnotesize\RaggedRight',r'\fontsize{9.6}{12}\selectfont\RaggedRight'))
main = gal.paper()
# The masthead and subtitle use separate lines.
main = main.replace(r'\bfseries Governed Coding Swarm:\par',r'\bfseries Governed Coding Swarm\par')
main = main.replace(r'systems;\par',r'systems\par')
main = main.replace('RESEARCH. 2 JANUARY 2027. DRAFT 0.6.0.', 'MULTI-AGENT SYSTEMS. 2 JANUARY 2027. DRAFT 0.6.0.')
main = main.replace(r'\hypersetup{pdftitle=',r'\hypersetup{pdfsubject={Multi-Agent Systems. Studies 001 to 005. Draft for author review.},pdftitle=')
# Start the comparison of the three arrangements on a fresh page.
assert main.count(r'\oldsection{3}') == 1
main = main.replace(r'\oldsection{3}', r'\clearpage\oldsection{3}')
main = main.replace(r"\oldsection{14}", r"\clearpage\oldsection{14}")
main = main.replace(r'\oldsection{16}',r'\clearpage\oldsection{16}').replace(r'\oldsection{17}',r'\clearpage\oldsection{17}')
main = main.replace(r'\bfseries Unifying the centralized and decentralized properties of multi agent systems\par',r'\bfseries Unifying the centralized and decentralized\\properties of multi agent systems\par')
print(main)
extra = here/'supplement.md'
if extra.exists():
    print(r"""\studypage
\fontsize{11.5}{14.3}\selectfont\setlength{\parskip}{.7em}
\fancyhead{}\fancyhead[L]{\small\textsf{GAL \quad / \quad MULTI-AGENT SYSTEMS}}
\fancyhead[R]{\small\textsf{2 JANUARY 2027 \quad / \quad 0.6.0 \quad / \quad \thepage}}
\renewcommand{\headrulewidth}{.3pt}""")
    for part in re.split(r"(?m)^# ",extra.read_text())[1:]:
        heading, content = part.split('\n',1)
        print(r'\clearpage\phantomsection\addcontentsline{toc}{part}{'+heading+'}')
        print(r'{\sffamily\small\color{ink}\addfontfeature{LetterSpace=7}SUPPLEMENT\par}\vspace{.3em}')
        print(r'{\sffamily\fontsize{19}{23}\selectfont\bfseries '+heading+r'\par}\vspace{.7em}')
        for section in re.split(r"(?m)^\[\[([a-z-]+)\]\]\s*$", content):
            if section in ['clock','grid','losses','branches','division','counts','budget','three-runs','expected','beginnings','waves','rulings','readers']:
                print((here/'figures'/(section+'.tex')).read_text())
            elif section.strip():
                print(gal.latex(gal.quotes(section.strip()), True))
print(r'\end{document}')
