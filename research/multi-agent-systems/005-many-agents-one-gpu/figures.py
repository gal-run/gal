"""Makes the tables and the figure of the supplement from runs.json, expectations.csv, results.csv and under-way.csv.

  figures.py FOLDER        writes three-runs.tex, expected.tex, beginnings.tex and waves.tex
"""
import csv
import json
import sys
from pathlib import Path

HERE, OUT = Path(__file__).resolve().parent, Path(sys.argv[1])
runs = list(json.loads((HERE / "runs.json").read_text()).values())
number = lambda x, digits=0: "–" if x is None else f"{x:,.{digits}f}"
on = lambda key: [r["rented machine"][key] for r in runs]


def table(columns, head, rows, above=""):
    """A row is a list of cells, or a string that goes in as it is."""
    lines = [*filter(None, [above]), " & ".join(rf"\textbf{{{h}}}" for h in head) + r"\\", r"\midrule", *(r if isinstance(r, str) else " & ".join(r) + r"\\" for r in rows)]
    return "\n".join([r"\begin{center}\small", rf"\begin{{tabular}}{{{columns}}}", r"\toprule", *lines, r"\bottomrule", r"\end{tabular}", r"\end{center}"]) + "\n"


pieces = lambda state: [number(r["pieces"][state]) for r in runs]
first = on("first questions")
three = table("lrrr", ["", "First run", "Second run", "Third run"], [
    ["Agents at once, at most", *(number(r["agents at most"]) for r in runs)],
    ["How they met the rented machine", *(r["how they met the machine"] for r in runs)],
    ["Pieces answered", *pieces("answered")],
    ["Pieces that came back without an answer", *pieces("failed")],
    ["Pieces cut off by the end", *pieces("stopped")],
    ["Pieces never begun", *pieces("never begun")],
    ["Questions, on all machines", *(number(r["questions"]) for r in runs)],
    r"\midrule",
    ["Minutes for which the machine took questions", *(number(x / 60, 1) for x in on("seconds in which it took questions"))],
    ["Full, per cent", *(number(100 * x) for x in on("full"))],
    ["Questions under way, mean", *(number(x, 1) for x in on("questions under way, mean"))],
    ["First answers of 44 agents spread over, seconds", *(number(f["answered_within"]) for f in first)],
    ["Machine seconds of one question", *(number(x, 2) for x in on("machine seconds of a question"))],
    ["Seconds until a question is answered", *(number(x, 1) for x in on("seconds until a question is answered"))],
    ["Seconds from an answer to the next question", *(number(x, 1) for x in on("pause of an agent, mean"))],
    r"\midrule",
    ["Machine seconds for each answer", *(number(r["machine seconds for each answer"], 1) for r in runs)],
    ["Minutes paid for", *(number(x / 60, 1) for x in on("rented seconds"))],
    ["of these before the first question", *(number(x / 60, 1) for x in on("rented seconds before the first question"))],
    ["Seconds paid for each answer begun there", *(number(x, 1) for x in on("rented seconds for each answer begun on it"))],
    ["Processor seconds for each question", *(number(r["processor seconds for each question"], 1) for r in runs)],
    ["Processor seconds for each answer", *(number(r["processor seconds for each answer"]) for r in runs)],
])

with (HERE / "expectations.csv").open(newline="") as f:
    expected = table(r"l>{\RaggedRight}p{5.4cm}>{\RaggedRight}p{5cm}l", ["", "We expected", "We found", "Result"], [list(r.values()) for r in csv.DictReader(f)])

with (HERE / "results.csv").open(newline="") as f:
    made_up = list(csv.DictReader(f))
beginnings = []                                                            # one row for each team or machine, three beginnings in each
for together, door, seldom in zip(*[iter(made_up)] * 3):
    plain = together["machine"] == "plain"
    if not plain and not any(r"multicolumn" in str(r) for r in beginnings):
        beginnings += [r"\midrule", r"\multicolumn{7}{l}{\emph{44 agents on another machine}}\\"]
    beginnings.append([f"{together['agents']} agents" if plain else together["machine"], *(r[k] for k in ("lost", "longest silence, median of the runs") for r in (together, door, seldom))])
beginnings = table("lrrrrrr", ["", "Together", "Door", "Slow door", "Together", "Door", "Slow door"], beginnings,
                   r" & \multicolumn{3}{c}{\textbf{Lost, of 50 runs}} & \multicolumn{3}{c}{\textbf{Silence, seconds}}\\\cmidrule(lr){2-4}\cmidrule(lr){5-7}")

curves = {}
with (HERE / "under-way.csv").open(newline="") as f:
    for r in csv.DictReader(f):
        curves.setdefault(r["run"], []).append(int(r["questions under way"]))


def panel(y, name, values):
    """One step line. 300 seconds are 12 cm wide, and 44 questions are 2.4 cm high."""
    x, h = 12 / 300, 2.4 / 44
    steps = " ".join(f"-- ({t * x:.3f},{y + n * h:.3f}) -- ({(t + 1) * x:.3f},{y + n * h:.3f})" for t, n in enumerate(values[:300]))
    return [rf"\node[anchor=west,font=\small] at (0,{y + 2.85:.2f}) {{{name}}};",
            *(rf"\draw[black!15] (0,{y + n * h:.3f}) -- (12,{y + n * h:.3f}) node[at start,left,black,font=\footnotesize] {{{n}}};" for n in (0, 22, 44)),
            rf"\draw[ink,thick] (0,{y + values[0] * h:.3f}) {steps};",
            *(rf"\node[below,font=\footnotesize] at ({t * x:.2f},{y:.2f}) {{{t}}};" for t in range(0, 301, 60))]


waves = "\n".join([r"\begin{center}\sffamily", r"\begin{tikzpicture}", *panel(4.3, f"Second run: together. The machine was given back after {number(on('seconds in which it took questions')[1])} seconds", curves["second"]),
                   *panel(0, "Third run: at a door, and the machine waited longer", curves["third"]),
                   r"\node[font=\footnotesize] at (6,-.85) {Seconds since the machine was ready};", r"\end{tikzpicture}", r"\end{center}"]) + "\n"

for name, text in (("three-runs", three), ("expected", expected), ("beginnings", beginnings), ("waves", waves)):
    (OUT / f"{name}.tex").write_text(text)
