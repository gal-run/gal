"""Deliberate breakages of one measurement script: each must make a test fail. Run: python3 -I study/mutants/mutate_flow.py"""
import os, re, shutil, subprocess, sys, tempfile
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the study/ folder
M = [
 ("a second commit is not needed to count as returned", ">= 2", ">= 1"),
 ("commits after the pin are read", "if ts <= pin_time:", "if True:"),
 ("window edge: 365 days back is inside the last year", "ts[-1] > recent_from", "ts[-1] >= recent_from"),
 ("newcomer edge: first commit at the window start counts as new", "first[w] > recent_from", "first[w] >= recent_from"),
 ("cohort edge: 730 days back is in", "old_from < f <= recent_from", "old_from <= f <= recent_from"),
 ("cohort is the wrong year", "old_from < f <= recent_from", "recent_from < f <= pin_time"),
 ("return window is two years", "first[w] + YEAR) >= 2", "first[w] + 2 * YEAR) >= 2"),
 ("return window is half a year", "first[w] + YEAR) >= 2", "first[w] + YEAR // 2) >= 2"),
 ("small cohorts get a rate", "if len(cohort) >= MIN_NEWCOMERS else None", "if cohort else None"),
 ("top tenth is always one author", "top = max(1, math.ceil(0.1 * len(counts)))", "top = 1"),
 ("top tenth rounds down", "math.ceil(0.1 * len(counts))", "int(0.1 * len(counts))"),
 ("bots are kept", "return bool(BOT.search(name.strip()) or BOT.search(email))", "return False"),
 ("merges are read", '"--no-merges", ', ""),
 ("the mailmap is not read", "%aE", "%ae"),
 ("median is the mean", "statistics.median(gaps)", "statistics.mean(gaps)"),
 ("git output is decoded strictly", '.stdout.decode("utf-8", "replace")', '.stdout.decode("utf-8")'),
]
bad = 0
for name, old, new in M:
    d = tempfile.mkdtemp(prefix="mutfl-")
    try:
        shutil.copytree(SRC, d + "/study", ignore=shutil.ignore_patterns("__pycache__"))
        p = d + "/study/measure_flow.py"
        t = open(p, encoding="utf-8").read()
        if old not in t:
            print(f"SKIP  {name}: pattern not found"); bad += 1; continue
        open(p, "w", encoding="utf-8").write(t.replace(old, new, 1))
        r = subprocess.run([sys.executable, "-I", d + "/study/test_measure_flow.py"], capture_output=True, text=True, timeout=120)
        failed = re.findall(r"^(?:FAIL|ERROR): (\S+)", r.stderr, re.M)
        ok = r.returncode != 0
        print(("KILLED " if ok else "SURVIVED ") + f"{name:62} by {failed[0] if failed else '-'}" + ("" if ok else "  <-- NOT CAUGHT"))
        bad += 0 if ok else 1
    finally:
        shutil.rmtree(d, ignore_errors=True)
print("all mutants killed" if not bad else f"{bad} problem(s)")
