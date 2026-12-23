#!/usr/bin/env python3
"""Checks the numbers of agent-configuration.md. The two older checks read it as they read their own papers. What is new in it comes from the studies 019 and 023 to 027, whose own checks compare them with their data.     python3 papers/check_full.py"""
import pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; NAME = "agent-configuration.md"; raw = (HERE / NAME).read_text(); study = lambda n: re.sub(r"[\s*]+", " ", next(HERE.parent.glob(f"{n}-*/README.md")).read_text())
for c in ("check.py", "check_harness.py"): subprocess.run([sys.executable, "-B", str(HERE / c), NAME], check=True)
NUMBER = r"(?<![\w.])\d[\d,]*(?:\.\d+)?"; found = lambda s: {n.rstrip(",") for n in re.findall(NUMBER, s)}; ORIGIN = {"Where configuration ends, and where context begins": "026", "From one bit to a company of agents": "027 023", "What can be promised, and what can't": "027 019", "The file": "025 026 027", "Every question, and its answer": "001 011 014 016 017 019 020 021 022 023 024 025 026 027"}; total = 0
ROUNDED = {"700", "25,000", "126"}  # 17.6 million by 25,424 bits, those 25,424 bits, and 126.1 MB
for title, studies in ORIGIN.items():
    part = re.split(r"(?m)^## (?:\d+|Appendix \w)\. ", raw)[1:]; text = next(p for p in part if p.startswith(title + "\n")); known = set().union(*(found(study(n)) for n in studies.split()))
    words = re.sub(r"\]\([^)]*\)|\[\d+(?:, \d+)*\]|(?:Theorems?|Sections?|Tables?|Figures?|Result|study|A\.)\s?[\d.]+|```.*?```", " ", text, flags=re.S); mine = {n for n in found(words) if len(re.sub(r"\D", "", n)) > 1}; lost = mine - known - ROUNDED; assert not lost, (title, lost); total += len(mine); print(title, "|", len(mine), "numbers")
theorems = sum(len(re.findall(r"(?m)^theorem ", f.read_text())) for f in HERE.parent.glob("0*/formal/*.lean")); assert f"All {theorems} theorems" in raw
print(f"{total} numbers of the new parts stand in their studies, and {theorems} theorems exist")
