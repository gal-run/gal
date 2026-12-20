"""Deliberate breakages of one measurement script: each must make a test fail. Run: python3 -I study/mutants/mutate_gal.py"""
import os, re, shutil, subprocess, sys, tempfile
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the study/ folder
M = [
 ("H6a allows five", "MAX_PUBLIC_MAIN = 4", "MAX_PUBLIC_MAIN = 5"),
 ("H6b is strict at the median", '"count"] >= corpus_median', '"count"] > corpus_median'),
 ("the closed repository leaks paths", '{k: bool(v) for k, v in c["artifacts"].items()}', '{k: v for k, v in c["artifacts"].items()}'),
 ("the open pull requests are not applied", "union = sorted(set(main_paths).union(*(paths_of(repo, r) for r in extra)))", "union = sorted(set(main_paths))"),
 ("the guide is read from main only", "reader(repo, extra + [main])", "reader(repo, [main])"),
]
bad = 0
for name, old, new in M:
    d = tempfile.mkdtemp(prefix="mutfl-")
    try:
        shutil.copytree(SRC, d + "/study", ignore=shutil.ignore_patterns("__pycache__"))
        p = d + "/study/measure_gal.py"
        t = open(p, encoding="utf-8").read()
        if old not in t:
            print(f"SKIP  {name}: pattern not found"); bad += 1; continue
        open(p, "w", encoding="utf-8").write(t.replace(old, new, 1))
        r = subprocess.run([sys.executable, "-I", d + "/study/test_measure_gal.py"], capture_output=True, text=True, timeout=120)
        failed = re.findall(r"^(?:FAIL|ERROR): (\S+)", r.stderr, re.M)
        ok = r.returncode != 0
        print(("KILLED " if ok else "SURVIVED ") + f"{name:62} by {failed[0] if failed else '-'}" + ("" if ok else "  <-- NOT CAUGHT"))
        bad += 0 if ok else 1
    finally:
        shutil.rmtree(d, ignore_errors=True)
print("all mutants killed" if not bad else f"{bad} problem(s)")
