#!/usr/bin/env python3
"""Checks the numbers of agent-configuration.md. The two other checks compare most of them with the data. The rest comes from the studies 019 and 023 to 030, whose own checks compare them with their data.     python3 papers/check_full.py"""
import json, pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; NAME = "agent-configuration.md"; raw = (HERE / NAME).read_text(); study = lambda n: re.sub(r"[\s*]+", " ", next(HERE.parent.glob(f"{n}-*/README.md")).read_text())
for c in ("check.py", "check_harness.py"): subprocess.run([sys.executable, "-B", str(HERE / c)], check=True)
NUMBER = r"(?<![\w.])\d[\d,]*(?:\.\d+)?"; found = lambda s: {n.rstrip(",") for n in re.findall(NUMBER, s)}; ORIGIN = {"Introduction": "014 024 030", "Where configuration ends, and where context begins": "026 030", "From one bit to a company of agents": "027 023", "What can be promised, and what can't": "027 019", "The file": "025 026 027 030", "What replaces one line": "028 023", "Is one model better than another?": "029", "Every question, and its answer": "001 005 011 014 016 017 019 020 021 022 023 024 025 026 027 028 029 030"}; total = 0
ROUNDED = {"700", "25,000", "126", "1,016", "372", "185", "167", "161", "220"}  # 17.6 million by 25,424 bits, those 25,424 bits, and 126.1 MB. check_harness.py checks the fourth, and the lines below the last five
for title, studies in ORIGIN.items():
    part = re.split(r"(?m)^## (?:(?:\d+|Appendix \w)\. )?", raw)[1:]; text = next(p for p in part if p.startswith(title + "\n")); known = set().union(*(found(study(n)) for n in studies.split()))
    words = re.sub(r"\]\([^)]*\)|\[\d+(?:, \d+)*\]|(?:Theorems?|§§?|Tables?|Figures?|Results?|[Ss]tudy|A\.)\s?[\d.]+|```.*?```", " ", text, flags=re.S); mine = {n for n in found(words) if len(re.sub(r"\D", "", n)) > 1}; lost = mine - known - ROUNDED; assert not lost, (title, lost); total += len(mine); print(title, "|", len(mine), "numbers")
seen = {}; json.loads((HERE.parent / "001-what-is-it-called/data/arxiv-entries-20261210.json").read_text(), object_hook=lambda d: seen.update({d["title"]: re.sub(r"\s+", " ", f"{d['title']} . {d['abstract']}").lower()}) if "abstract" in d else d)
agent, agentic = (sum(bool(re.search(rf"\b{w} configurations?\b", t)) for t in seen.values()) for w in ("agent", "agentic")); assert f"Of the {len(seen)} papers that [study 001](../001-what-is-it-called/) collected, {agent} write *agent configuration* and {agentic} *agentic configuration*" in raw
assert len((HERE.parent / "024-one-form-for-every-file/form/form.py").read_text().splitlines()) == 161
theorems = sum(len(re.findall(r"(?m)^theorem ", f.read_text())) for f in HERE.parent.glob("0*/formal/*.lean") if f.parts[-3] < "031"); assert f"All {theorems} theorems" in raw
print(f"{total} numbers of the new parts stand in their studies, and {theorems} theorems exist")
