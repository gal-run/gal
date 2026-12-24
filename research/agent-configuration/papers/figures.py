#!/usr/bin/env python3
"""Draws the figures of the papers from the studies' data: figures/NAME.svg for the page, figures/NAME.tex for the PDF. Python only.

    python3 papers/figures.py
"""
import json, math, pathlib
HERE = pathlib.Path(__file__).resolve().parent; STUDIES = HERE.parent; OUT = HERE / "figures"
load = lambda path: json.loads((STUDIES / path).read_text())
BLUE, PALE, AMBER, RED, INK, SOFT, RULE = "#2a5d9f", "#a9c3e4", "#e69f00", "#b2182b", "#191919", "#5f5f5f", "#c9c9c9"
COLUMN, PAGE = 242, 504  # points


class Drawing:
    """The same shapes twice, once as SVG and once for LaTeX. y grows downwards."""
    def __init__(self, name, width, height, about):
        self.name, self.w, self.h, self.about, self.svg, self.tex, self.face = name, width, height, about, [], [], r"\sffamily"

    def _tex(self, options, path): self.tex.append(rf"\path[{options}] {path};")
    @staticmethod
    def _colour(c): return "{rgb,255:red,%d;green,%d;blue,%d}" % tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))

    def rect(self, x, y, w, h, fill=None, line=None, r=0, width=.6):
        self.svg.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{fill or "none"}"' + (f' stroke="{line}" stroke-width="{width}"' if line else "") + "/>")
        self._tex(",".join(filter(None, [f"fill={self._colour(fill)}" if fill else "", f"draw={self._colour(line)},line width={width}pt" if line else "", f"rounded corners={r}pt" if r else ""])), f"({x:.2f},{-y:.2f}) rectangle ({x + w:.2f},{-y - h:.2f})")

    def shape(self, points, fill):
        self.svg.append(f'<polygon points="{" ".join(f"{x:.2f},{y:.2f}" for x, y in points)}" fill="{fill}"/>'); self._tex(f"fill={self._colour(fill)}", " -- ".join(f"({x:.2f},{-y:.2f})" for x, y in points) + " -- cycle")

    def dot(self, x, y, r, fill):
        self.svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}"/>'); self._tex(f"fill={self._colour(fill)}", f"({x:.2f},{-y:.2f}) circle ({r}pt)")

    def line(self, x1, y1, x2, y2, colour=RULE, width=.6):
        self.svg.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{colour}" stroke-width="{width}"/>'); self._tex(f"draw={self._colour(colour)},line width={width}pt", f"({x1:.2f},{-y1:.2f}) -- ({x2:.2f},{-y2:.2f})")

    def text(self, x, y, words, size=7.5, colour=INK, at="start", bold=False, code=False, turn=0):
        """y is the line on which the letters stand."""
        plain = words.replace("&", "&amp;").replace("<", "&lt;")
        self.svg.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{colour}" text-anchor="{at}"' + (' font-weight="600"' if bold else "") + (' font-family="ui-monospace, Menlo, Consolas, monospace"' if code else "") + (f' transform="rotate({-turn} {x:.2f} {y:.2f})"' if turn else "") + f">{plain}</text>")
        for a, b in (("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"), ("−", "$-$")): words = words.replace(a, b)
        anchor = {"start": "base west", "middle": "base", "end": "base east"}[at]; font = rf"\fontsize{{{size}}}{{{size + 1}}}\selectfont" + (r"\bfseries" if bold else "") + (r"\ttfamily" if code else self.face)
        self.tex.append(rf"\node[anchor={anchor},inner sep=0pt,text={self._colour(colour)}{f',rotate={turn}' if turn else ''}] at ({x:.2f},{-y:.2f}) {{{font} {words}}};")

    def save(self):
        (OUT / f"{self.name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-label="{self.about}" font-family="{"Inter, Helvetica, Arial, sans-serif" if self.face else "Georgia, serif"}">\n<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>\n' + "\n".join(self.svg) + "\n</svg>\n")
        (OUT / f"{self.name}.tex").write_text("\\begin{tikzpicture}[x=1pt,y=1pt]\n" + rf"\useasboundingbox (0,0) rectangle ({self.w},{-self.h});" + "\n" + "\n".join(self.tex) + "\n\\end{tikzpicture}\n")


def steps(real):
    d = Drawing("steps-wide", PAGE, 128, "Four steps from a written file to an agent that acts on it. Two of them are measured, the two in the middle.")
    lost, cut = real["AGENTS.md doesn't reach Claude Code whole"]["percent"], real["AGENTS.md doesn't reach Codex whole"]["percent"]
    boxes = [("1  Written", ["A person writes a file", "for the agent."], ["The text is stale, too long", "or contradicts itself."], "earlier work"), ("2  Found", ["The agent looks for names", "it knows, in its own order."], ["Another file hides it:", f"{lost}% in Claude Code."], None),
             ("3  Sent", ["The text goes to the model,", "up to a limit."], ["The end is cut off:", f"{cut}% in Codex."], None), ("4  Acted on", ["The model follows it, or a", "control enforces it."], ["The model ignores it, or a", "command gets around it."], "other work")]
    w, gap = 114, 16; d.rect(w + gap - 7, 0, 2 * w + gap + 14, 128, "#eef3fa", None, 4); d.text(2 * w + 1.5 * gap, 11, "Does it arrive?", 8, BLUE, "middle", True)
    for i, (title, does, wrong, whose) in enumerate(boxes):
        x = i * (w + gap); ours = whose is None; d.rect(x, 18, w, 46, "#ffffff", BLUE if ours else RULE, 3, .9); d.text(x + 7, 31, title, 8.5, BLUE if ours else INK, bold=True)
        for k, l in enumerate(does): d.text(x + 7, 43 + 10 * k, l, 7.3, SOFT)
        if i < 3: d.line(x + w + 2, 41, x + w + gap - 5, 41, INK, .9); d.shape([(x + w + gap - 6, 38), (x + w + gap - 1, 41), (x + w + gap - 6, 44)], INK)
        d.text(x + 7, 81, "What goes wrong", 6.6, SOFT)
        for k, l in enumerate(wrong): d.text(x + 7, 92 + 10 * k, l, 7.5, INK, bold=ours and k == 1)
        if whose: d.text(x + 7, 118, whose, 7, SOFT)
    d.save()


KINDS = [("agents-md", "AGENTS.md"), ("claude-md", "CLAUDE.md"), ("other-instruction-files", "Other rule files"), ("skill-format", "Skill format"), ("foreign-skill-paths", "Skill folders"), ("mcp-config", "Tool servers"), ("command-agent-files", "Commands"), ("hook-format", "Hooks")]
MARK = {"reads": "yes", "reads-with-limits": "limits", "imports": "copy", "own-format": "no", "same-shape": "no", "other-shape": "no", "none": "no", "not-documented": "silent"}

def mark(d, x, y, s, kind):
    if kind == "yes": d.rect(x, y, s, s, BLUE)
    if kind == "limits": d.rect(x, y, s, s, None, BLUE, 0, .7); d.shape([(x, y), (x, y + s), (x + s, y + s)], BLUE)
    if kind == "copy": d.rect(x + .35, y + .35, s - .7, s - .7, "#ffffff", AMBER, 0, .9); d.dot(x + s / 2, y + s / 2, s / 5, AMBER)
    if kind == "no": d.rect(x + .3, y + .3, s - .6, s - .6, None, RULE, 0, .6)
    if kind == "silent": d.line(x + s * .3, y + s / 2, x + s * .7, y + s / 2, RULE, .8)

def reads():
    agents = load("004-what-is-portable/data/portable-20261214.json")["agents"]; agents = list(agents.values()) if isinstance(agents, dict) else agents
    rows = sorted(((a["name"], [MARK[a["items"][k]["code"]] for k, _ in KINDS]) for a in agents), key=lambda r: (-r[1].count("yes"), -r[1].count("limits"), r[0].lower()))
    s, step, left, top = 6.6, 9.4, 84, 62; d = Drawing("reads", COLUMN, top + len(rows) * step + 27, "What 27 agents say they read of files made for another agent."); across = (COLUMN - left - 34) / (len(KINDS) - 1)
    for i, (_, label) in enumerate(KINDS): d.text(left + i * across + 4, top - 5, label, 6.8, INK, turn=60)
    for j, (name, marks) in enumerate(rows):
        y = top + j * step; d.text(left - 7, y + 5.7, name, 6.9, INK, "end")
        for i, m in enumerate(marks): mark(d, left + i * across, y, s, m)
    y = top + len(rows) * step + 8
    for x, m, label in ((0, "yes", "reads it"), (44, "limits", "with limits"), (97, "copy", "copies it once"), (160, "no", "no"), (184, "silent", "docs silent")): mark(d, x, y, s, m); d.text(x + 9.5, y + 5.6, label, 6.7, SOFT)
    d.save(); return rows


def clients():
    t = load("009-configuration-equivalence/data/summary-20261215.json")["totals"]; total, copy, rename, omit = t["n"], t["same"], t["retain"], t["possible"]
    d = Drawing("clients", COLUMN, 178, "One project, six agents, four different answers, and how often moving the files keeps every reading.")
    d.text(0, 9, "(a) The same two files, read by six agents", 7.6, INK, bold=True); left = 104
    d.text(left + 24, 22, "CLAUDE.md", 6.6, SOFT, "middle", code=True); d.text(left + 24, 30, "in the root", 6.4, SOFT, "middle"); d.text(left + 90, 22, "AGENTS.override.md", 6.6, SOFT, "middle", code=True); d.text(left + 90, 30, "in the folder", 6.4, SOFT, "middle")
    for i, (name, a, b) in enumerate((("Pi", 1, 1), ("OpenHands", 1, 0), ("Codex", 0, 1), ("Kimi, Vibe, Gemini CLI", 0, 0))):
        y = 36 + i * 14; d.line(0, y - .5, COLUMN, y - .5, RULE, .4); d.text(0, y + 9, name, 7.4)
        for x, yes in ((left + 24, a), (left + 90, b)): mark(d, x - 3.5, y + 3, 7, "yes" if yes else "no")
    d.text(0, 109, f"(b) {total:,} moves to another agent: what loses nothing", 7.6, INK, bold=True); x = 0
    parts = [(copy, "copy the files", BLUE, "#ffffff"), (rename - copy, "rename them", PALE, INK), (omit - rename, "drop some", AMBER, INK), (total - omit, "nothing works", RED, "#ffffff")]
    for n, label, fill, ink in parts:
        w = COLUMN * n / total; d.rect(x, 117, w - 1.5, 22, fill); d.text(x + w / 2 - .7, 131, f"{100 * n / total:.0f}%", 7.6, ink, "middle", True); x += w
    for i, (n, label, fill, _) in enumerate(parts): d.rect((i % 2) * 121, 148 + (i // 2) * 12, 7, 7, fill); d.text((i % 2) * 121 + 11, 154 + (i // 2) * 12, f"{label} ({n:,})", 7, SOFT)
    d.save()


def projects(real):
    d = Drawing("projects-wide", PAGE, 112, "What reaches Claude Code and Codex in real projects."); A, B = real["with AGENTS.md"], real["with one of the three files"]
    lost, named, cut = real["AGENTS.md doesn't reach Claude Code whole"]["projects"], real["of those, CLAUDE.md names the file"], real["AGENTS.md doesn't reach Codex whole"]["projects"]; none, team = real["Codex gets none of the three files"]["projects"], real["a team with both agents misses something"]["projects"]
    rows = [("Claude Code", "gets AGENTS.md", A, [(A - lost, BLUE, "whole"), (named, AMBER, "only its name"), (lost - named, RED, "in part or not at all")]), ("Codex", "gets AGENTS.md", A, [(A - cut, BLUE, "whole"), (cut, RED, "cut off")]),
            ("Codex", "gets any instructions", B, [(B - none, BLUE, "some"), (none, RED, "none")]), ("A team with both", "gets everything", B, [(B - team, BLUE, "yes"), (team, RED, "misses something")])]
    left, wide = 104, 318
    for i, (who, what, n, parts) in enumerate(rows):
        y = 4 + i * 27; d.text(left - 10, y + 8, who, 7.8, INK, "end", True); d.text(left - 10, y + 17, what, 7.2, SOFT, "end"); x = left; last = []
        for k, fill, label in parts:
            w = wide * k / n; d.rect(x, y, w - 1.5, 19, fill)
            if fill == BLUE: d.text(x + 7, y + 12.6, f"{k} of {n}  {label}", 7.8, "#ffffff", bold=True)
            else: last.append((k, label, fill))
            x += w
        for j, (k, label, fill) in enumerate(last): yy = y + (12.6 if len(last) == 1 else 7.5 + 10 * j); d.rect(left + wide + 6, yy - 5.6, 6, 6, fill); d.text(left + wide + 15, yy, f"{k}  {label}", 7.6)
    d.save()


NAMES = {"LOAD": "Not loaded, or cut off", "ENFORCE": "A rule is not enforced", "OTHER": "Something else", "PORT": "Moving between agents", "FIND": "What is in effect?", "FOLLOW": "The model ignores it", "CHANGE": "Keeping it up to date", "WRITE": "How to write it", "SHARE": "Sharing with a team"}
def reports():
    table = load("014-how-does-it-reach-everyone/data/problems-20261223.json")["table"]; rows = sorted(table.items(), key=lambda r: -r[1]["share"]); step, left, wide = 14, 104, 112; d = Drawing("reports", COLUMN, 18 + len(rows) * step + 16, "What 87 reports about configuration say."); at = lambda v: left + wide * v / .5
    for v in (0, .1, .2, .3, .4, .5): d.line(at(v), 4, at(v), 4 + len(rows) * step, RULE if v else SOFT, .4); d.text(at(v), 13 + len(rows) * step, f"{100 * v:.0f}%", 6.7, SOFT, "middle")
    for i, (key, r) in enumerate(rows):
        y = 11 + i * step; arrival = key in ("LOAD", "PORT", "FIND"); c = BLUE if arrival else "#8c8c8c"; d.text(left - 8, y + 2.5, NAMES[key], 7.2, INK, "end", arrival); d.line(at(r["low"]), y, at(r["high"]), y, c, 1.2); d.dot(at(r["share"]), y, 2.8, c); d.text(COLUMN, y + 2.5, str(r["issues"]), 7, SOFT, "end")
    d.text(COLUMN / 2, 25 + len(rows) * step, "share of the reports (every tracker weighs the same) and their number", 6.7, SOFT, "middle"); d.save()


FAULTS = [("Settings file with a syntax error", "C"), ("Codex settings with a syntax error", "X"), ("Tool servers with a syntax error", "C"), ("Skill without a description", "CX"), ("Imported file is missing", "C"), ("Hook starts a missing program", "C"), ("CLAUDE.md hides AGENTS.md", "C"),
          ("CLAUDE.md in the folder above hides it", "C"), ("Empty override file hides AGENTS.md", "X"), ("AGENTS.md is too long", "X"), ("Codex reads none of the files", "X"), ("Setting with a misspelled name", "CX")]
def limit():
    """The share that was right against the number of missing bits, counted in halves. The black steps are the limit."""
    data = load("020-what-is-a-configuration-worth/data/summary-again.json"); d = Drawing("limit", COLUMN, 158, "The share of right answers halves with every missing bit, for three models."); left, top, wide, high = 34, 4, COLUMN - 34, 112
    x = lambda m: left + wide * (m - .5) / 4; y = lambda p: top + high * (math.log2(75) - math.log2(p)) / (math.log2(75) - math.log2(4.6))
    models = (("haiku", "Claude Haiku 5.5", BLUE), ("opus", "Claude Opus 5.6", AMBER), ("astra", "GPT-6.3 Astra", RED), ("all", "all three", INK))
    for m, words in enumerate(("50%", "25%", "12.5%", "6.25%"), 1):
        p = 100 / 2 ** m; d.line(left, y(p), left + wide, y(p), RULE, .4); d.text(left - 5, y(p) + 2.5, words, 6.9, SOFT, "end"); d.line(x(m) - 21, y(p), x(m) + 21, y(p), INK, 1.3); d.text(x(m), top + high + 11, str(m), 7, SOFT, "middle")
        for i, (name, _, c) in enumerate(models):
            a, at = data[name][str(m)], x(m) - 15 + 10 * i
            if name == "all": d.line(at, y(a["from"]), at, y(a["to"]), c, 1.1)
            d.dot(at, y(a["percent"]), 2.4, c)
    d.text(left + wide / 2, top + high + 22, "bits that didn't arrive", 7, SOFT, "middle"); place = 4
    for _, label, c in models: d.dot(place, top + high + 35.5, 2.4, c); d.text(place + 6, top + high + 38, label, 6.7, SOFT); place += 24 + 3.35 * len(label)
    d.save()


def faults():
    """The planted faults of question 018, in the order of its count.py."""
    import importlib.util, contextlib, io
    spec = importlib.util.spec_from_file_location("count", STUDIES / "018-better-than-the-labs/study/count.py"); count = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(count)
    right, names = count.right, list(count.FAULTS); assert [count.FAULTS[n][1] for n in names] == [f[1] for f in FAULTS]
    step, left, top = 11.6, 150, 18; d = Drawing("faults", COLUMN, top + 12 * step + 20, "Which program finds which planted fault."); columns = [("claude doctor", "C", 14), ("codex doctor", "X", 46), ("gal scan", "CX", 78)]
    for title, _, x in columns: a, b = title.split(); d.text(left + x, 7, a, 6.7, SOFT, "middle", code=True); d.text(left + x, 14.5, b, 6.7, SOFT, "middle", code=True)
    for i, (label, hurts) in enumerate(FAULTS):
        y = top + i * step; d.line(0, y, COLUMN, y, RULE, .35); d.text(0, y + 8.2, label, 7.1)
        for title, who, x in columns:
            if title == "gal scan" or who in hurts: mark(d, left + x - 3.4, y + 2.4, 6.8, "yes" if names[i] in right[title] else "no")
    y = top + 12 * step + 7; mark(d, 0, y, 6.8, "yes"); d.text(10, y + 5.8, "found", 6.8, SOFT); mark(d, 40, y, 6.8, "no"); d.text(50, y + 5.8, "not found", 6.8, SOFT); d.text(92, y + 5.8, "empty: does not affect that agent", 6.8, SOFT); d.save()


def loop():
    """Every harness is this loop: the agent asks the model and the world, and a person writes the two questions."""
    d = Drawing("loop-wide", PAGE, 137, "What happened so far goes through the guidance to the model. The model's answer goes through the controls to the world. What was asked and what came back is added to what happened so far.")
    boxes = [("What happened", ["every query so far,", "in order"], 92, None, "[[query]]"), ("Guidance", ["instructions, rules, skills,", "memory"], 106, "asks the model", "[[guidance]]"), ("The model", ["whatever", "answers"], 60, None, ""),
             ("Controls", ["permissions, hooks, limits,", "which tools there are"], 108, "ask the world", "[[control]]"), ("The world", ["files, the web, time,", "people, other agents"], 84, None, "")]
    gap = (PAGE - 2 - sum(b[2] for b in boxes)) / 4; x, top, high, ends = 1, 18, 72, []
    for title, words, w, asks, code in boxes:
        d.rect(x, top, w, high, "#eef3fa" if asks else "#ffffff", BLUE if asks else RULE, 3, 1.1 if asks else .9); d.text(x + w / 2, top + 18, title, 8.6, BLUE if asks else INK, "middle", True)
        for k, l in enumerate(words): d.text(x + w / 2, top + 32 + 10.5 * k, l, 7.3, SOFT, "middle")
        if asks: d.text(x + w / 2, top - 6, asks, 7.8, BLUE, "middle", True)
        if code: d.text(x + w / 2, top + 61, code, 7, BLUE if asks else INK, "middle", code=True)
        ends.append((x, x + w)); x += w + gap
    middle = top + high / 2
    for (_, a), (b, _) in zip(ends, ends[1:]): d.line(a + 1.5, middle, b - 5, middle, INK, .9); d.shape([(b - 6, middle - 3), (b - 1, middle), (b - 6, middle + 3)], INK)
    a, b, low = (ends[4][0] + ends[4][1]) / 2, (ends[0][0] + ends[0][1]) / 2, top + high + 24
    d.line(a, top + high + 1, a, low, INK, .9); d.line(a, low, b, low, INK, .9); d.line(b, low, b, top + high + 6, INK, .9); d.shape([(b - 3, top + high + 7), (b, top + high + 2), (b + 3, top + high + 7)], INK)
    d.text((a + b) / 2, low + 12, "what was asked and what came back, and again from the start", 7.8, INK, "middle"); d.save()


def ages():
    """The second paper: what a better model knows by itself, and what it can't know."""
    data = load("023-physical-properties/data/age.json"); names = list(data["real"]); first, last = (data["real"][n]["percent"] for n in (names[0], names[-1])); left, top, wide, high = 28, 6, COLUMN - 28, 116
    d = Drawing("ages", COLUMN, 150, f"Over {len(names)} versions the share of real decisions guessed right rises from {first} to {last} percent. On made-up decisions it stays near 25 percent."); x = lambda i: left + 20 + (wide - 40) * i / (len(names) - 1); y = lambda p: top + high * (100 - p) / 100
    for p in (0, 50, 100): d.line(left, y(p), left + wide, y(p), RULE, .4); d.text(left - 5, y(p) + 2.5, f"{p}%", 6.9, SOFT, "end")
    d.line(left, y(25), left + wide, y(25), SOFT, 1); d.text(left - 5, y(25) + 2.5, "25%", 6.9, SOFT, "end")
    for key, colour in (("real", BLUE), ("made up", AMBER)):
        rows = [data[key][n] for n in names]
        for i, (a, b) in enumerate(zip(rows, rows[1:])): d.line(x(i), y(a["percent"]), x(i + 1), y(b["percent"]), colour, 1.2)
        for i, r in enumerate(rows): d.line(x(i), y(r["from"]), x(i), y(r["to"]), colour, 1.1); d.dot(x(i), y(r["percent"]), 2.6, colour)
        for i in (0, len(rows) - 1): d.text(x(i), y(rows[i]["to"]) - 4 if key == "made up" else y(rows[i]["from"]) + 9, f"{rows[i]['percent']}%", 7, INK, "middle")
    d.text(left + wide / 2, y(64), "real decisions of public projects", 7.3, BLUE, "middle", True); d.text(left + wide / 2, y(8), "decisions that nobody told it", 7.3, INK, "middle", True)
    for i, n in enumerate(names): d.text(x(i), top + high + 12, n.replace("opus", "Opus"), 7, SOFT, "middle")
    d.save()


def wave():
    """The paper: three steps of an agent. Each goes to the model, then to the world, and the list of what happened grows by one."""
    d = Drawing("wave", 372, 172, "Three steps of an agent. From the list of what happened, each step goes through the guidance to the model, through the controls to the world, and back to the list, which has grown by one."); d.face = ""
    d.rect(0, 0, 372, 19, "#f1f1f1", RULE, 2); d.text(186, 13, "the model", 9.5, INK, "middle"); d.rect(0, 146, 372, 19, "#f1f1f1", RULE, 2); d.text(186, 159, "the world", 9.5, INK, "middle")
    def arrow(x1, y1, x2, y2):
        long = math.hypot(x2 - x1, y2 - y1); a, b = (x2 - x1) / long, (y2 - y1) / long; d.line(x1, y1, x2 - 4 * a, y2 - 4 * b, INK, .8); d.shape([(x2, y2), (x2 - 6 * a - 2.6 * b, y2 - 6 * b + 2.6 * a), (x2 - 6 * a + 2.6 * b, y2 - 6 * b - 2.6 * a)], INK)
    for k in range(4):
        x, tall = 25 + 107 * k, 10 * (k + 1)
        for i in range(k + 1): d.rect(x - 4, 82 - tall / 2 + 10 * i, 8, 8, INK if i == k and k else "#8a8a8a", None, 1)
        if k == 3: continue
        arrow(x + 7, 78, x + 38, 21); arrow(x + 42, 21, x + 74, 144); arrow(x + 78, 144, x + 101, 88)
        for word, at, y in (("guidance", x + 20, 49), ("controls", x + 58, 82)): d.rect(at - 22, y - 7.5, 44, 15, "#eef3fa", BLUE, 2, .9); d.text(at, y + 2.8, word, 8.4, BLUE, "middle")
    d.text(25, 101, "what", 8.2, SOFT, "middle"); d.text(25, 110.5, "happened", 8.2, SOFT, "middle"); d.save()


def scales():
    """The full paper: the same two halves from one bit to many agents."""
    c, r = load("027-what-is-possible-at-every-scale/data/scales.json"), load("023-physical-properties/data/scale.json"); w, foot = PAGE / 6, 92
    d = Drawing("scales-wide", PAGE, 150, "Six squares of growing size, each half guidance and half controls: one bit, one rule, one file, one context, one agent, many agents.")
    steps = [("One bit", ["one outcome for one", "action at one moment"], 5), ("One rule", [f"{c['instructions of the compiled rule']} instructions, or a", f"sentence of {c['tokens']} tokens"], 13), ("One file", [f"{r['median bits compressed']:,.0f} bits, for", "the largest of a project"], 26), ("One context", [f"{r['bits that a context can hold'] / 1e6:.1f} million bits", "at most"], 42), ("One agent", ["one loop", ""], 60), ("Many agents", ["one loop. Whose turn it is", "belongs to the context"], 76)]
    for i, (title, words, size) in enumerate(steps):
        x = w * i + w / 2; d.rect(x - size / 2, foot - size, size / 2, size, BLUE); d.rect(x, foot - size, size / 2, size, AMBER)
        if i == 5: [d.line(x - size / 2, foot - size + size * k / 3, x + size / 2, foot - size + size * k / 3, "#ffffff", .8) for k in (1, 2)]; [d.line(x - size / 2 + size * k / 3, foot - size, x - size / 2 + size * k / 3, foot, "#ffffff", .8) for k in (1, 2)]
        d.text(x, foot + 14, title, 8.4, INK, "middle", True)
        for k, l in enumerate(words): d.text(x, foot + 25 + 9.5 * k, l, 6.7, SOFT, "middle")
    d.rect(PAGE / 2 - 128, 142, 7, 7, BLUE); d.text(PAGE / 2 - 117, 148, "guidance: what goes in", 7.2, SOFT); d.rect(PAGE / 2 + 12, 142, 7, 7, AMBER); d.text(PAGE / 2 + 23, 148, "controls: what comes of an answer", 7.2, SOFT); d.save()


def line():
    """What replaces one written line: the share of right answers, and the mistakes that a review finds."""
    s = load("028-a-better-model-more-agents-or-one-line/data/summary.json"); a, b = s["a better model or a line"], s["more agents or a line"]; one = b["one objection is enough"]; told = b["each"]["haiku with the line"]
    d = Drawing("line-wide", PAGE, 150, "The smallest model with 131 lines beats the best model without them, and one agent with the line finds more mistakes than four without it."); high = 92; foot = 112; y = lambda p: foot - high * p / 100
    for left, wide in ((26, 200), (290, PAGE - 290)):
        for p in (0, 50, 100): d.line(left, y(p), left + wide, y(p), RULE if p else INK, .4); d.text(left - 5, y(p) + 2.5, f"{p}%", 6.9, SOFT, "end")
    for i, (key, first, second, c) in enumerate((("alone", "Haiku 5.5,", "the smallest", PALE), ("Opus 5.6 alone", "Opus 5.6,", "the best alone", PALE), ("with lines", "Haiku 5.5", f"with {a['lines']} lines", BLUE))):
        x, r = 26 + 66 * i + 34, a[key]; d.rect(x - 17, y(r["percent"]), 34, foot - y(r["percent"]), c); d.line(x, y(r["from"]), x, y(r["to"]), INK, .9); d.text(x, y(r["to"]) - 4, f"{r['percent']}%", 7.4, INK, "middle", True); d.text(x, foot + 11, first, 7.2, INK, "middle"); d.text(x, foot + 20, second, 7.2, SOFT, "middle")
    for i, (found, lost, first, second, c) in enumerate(((one["1"]["wrong ones found, percent"], one["1"]["right ones rejected, percent"], "one reviewer", "without the line", PALE), (one["4"]["wrong ones found, percent"], one["4"]["right ones rejected, percent"], "four reviewers", "without the line", PALE), (told["wrong ones rejected"]["percent"], told["right ones rejected"]["percent"], "one reviewer", "with the line", BLUE))):
        x = 290 + 71 * i + 36; d.rect(x - 22, y(found), 21, foot - y(found), c); d.rect(x + 1, y(lost), 21, max(foot - y(lost), .1), AMBER); d.text(x - 11.5, y(found) - 4, f"{found}%", 7.2, INK, "middle", True); d.text(x + 11.5, y(lost) - 4, f"{lost:g}%", 7.2, INK, "middle"); d.text(x, foot + 11, first, 7.2, INK, "middle"); d.text(x, foot + 20, second, 7.2, SOFT, "middle")
    d.rect(290, 141, 7, 7, PALE); d.rect(299, 141, 7, 7, BLUE); d.text(310, 147, "mistakes found", 7.2, SOFT); d.rect(376, 141, 7, 7, AMBER); d.text(387, 147, "right answers rejected", 7.2, SOFT); d.text(26, 147, "right answers, of 694 decisions", 7.2, SOFT); d.save()



def order():
    """How far the best model is ahead when both read the same file."""
    d = load("029-is-one-model-better-than-another/data/summary.json")["decisions"]; alone = {m: r[-1] for m, r in d["alone"].items()}; lead = lambda f, m: d["files"][f]["right"]["opus"] - d["files"][f]["right"][m]; D = Drawing("order-wide", PAGE, 118, "The lead of the best model over two others with no file, and with files written for one of the two."); y = 4
    for name, rows in (("over Haiku 5.5", (("no file", alone["opus"] - alone["haiku"]), ("a file written for Haiku 5.5", lead("H", "haiku")), ("a file written for Opus 5.6", lead("O", "haiku")))), ("over Opus 4.5", (("no file", alone["opus"] - alone["old"]), ("a file written for Opus 4.5", lead("V", "old"))))):
        D.text(0, y + 11, name, 7.6, INK, "start", True)
        for i, (words, n) in enumerate(rows): D.text(190, y + 11, words, 7.4, INK, "end"); D.rect(198, y + 2, 2.6 * n, 13, BLUE if i else PALE); D.text(198 + 2.6 * n + 5, y + 11.5, str(n), 7.8, INK, "start", True); y += 20
        y += 9
    D.save()

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True); real = load("014-how-does-it-reach-everyone/data/arrives-20261223.json")["all"]; steps(real); reads(); clients(); projects(real); reports(); limit(); faults(); loop(); wave(); ages(); scales(); line(); order(); print("drew", ", ".join(sorted(p.name for p in OUT.glob("*.svg"))))
