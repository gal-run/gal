"""Deliberate breakages of one measurement script: each must make a test fail. Run: python3 -I study/mutants/mutate_tables.py"""
import os, re, shutil, subprocess, sys, tempfile
SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "paper")  # the paper/ folder
M = [
 ("percentages are not scaled", 'f"{100 * x:.{places}f}\\\\%"', 'f"{x:.{places}f}\\\\%"'),
 ("a missing value is printed as a number", '"n/a" if x is None else f"{x:.{places}f}"', 'f"{x or 0:.{places}f}"'),
 ("underscores are not escaped", '.replace("_", "\\\\_")', ''),
 ("rows are not sorted", 'sorted(records, key=lambda r: (r["stratum"], r["name"]))', 'list(records)'),
 ("arrival counts exactly half as above", 'sum(1 for a in arrivals if a > 0.5)', 'sum(1 for a in arrivals if a >= 0.5)'),
 ("the lowest return is the highest", "lo, hi = min(rates), max(rates)", "lo, hi = max(rates), min(rates)"),
]
bad = 0
for name, old, new in M:
    d = tempfile.mkdtemp(prefix="mutfl-")
    try:
        shutil.copytree(SRC, d + "/paper", ignore=shutil.ignore_patterns("__pycache__"))
        p = d + "/paper/make_tables.py"
        t = open(p, encoding="utf-8").read()
        if old not in t:
            print(f"SKIP  {name}: pattern not found"); bad += 1; continue
        open(p, "w", encoding="utf-8").write(t.replace(old, new, 1))
        r = subprocess.run([sys.executable, "-I", d + "/paper/test_make_tables.py"], capture_output=True, text=True, timeout=120)
        failed = re.findall(r"^(?:FAIL|ERROR): (\S+)", r.stderr, re.M)
        ok = r.returncode != 0
        print(("KILLED " if ok else "SURVIVED ") + f"{name:62} by {failed[0] if failed else '-'}" + ("" if ok else "  <-- NOT CAUGHT"))
        bad += 0 if ok else 1
    finally:
        shutil.rmtree(d, ignore_errors=True)
print("all mutants killed" if not bad else f"{bad} problem(s)")
