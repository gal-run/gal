"""Deliberate breakages of paper/make_numbers.py: each must make a test fail. Run: python3 -I paper/mutate_numbers.py"""
import os, re, shutil, subprocess, sys, tempfile
SRC = os.path.dirname(os.path.abspath(__file__))
M = [
 ("a range of one value is printed twice", 'if pct(lo, places) == pct(hi, places) else', 'if False else'),
 ("thousands are not grouped", 'return f"{n:,}".replace(",", "{,}")', 'return str(n)'),
 ("verdicts are inverted", 'return "supported" if b else "not supported"', 'return "not supported" if b else "supported"'),
 ("the kernel table is not in cycle order", "rows.sort(key=lambda r: tuple(int(x) for x in re.findall(r\"\\d+\", r[0])))", "pass"),
 ("a missing amended column is printed as zero", 'pct(c["H2p"], 1) if "H2p" in c else "--"', 'pct(c.get("H2p", 0), 1)'),
 ("H8 holds if any cycle does", 'yes(amended2("H8"))', 'yes(kf["supported_amended2"]["H8"] or k2["supported_amended2"]["H8"])'),
 ("H3p reads the H2p flag", 'yes(amended("H3p"))', 'yes(amended("H2p"))'),
 ("H4q reads the H4p flag", 'yes(ga["enough"] and ga["supported_amended"]["H4q"])', 'yes(ga["enough"] and ga["supported_amended"]["H4p"])'),
 ("too few merges still count for H4p", 'yes(ga["enough"] and ga["supported_amended"]["H4p"])', 'yes(ga["supported_amended"]["H4p"])'),
 ("H2p holds if either file holds", 'amended = lambda key: kf["supported_amended"][key] and k2["supported_amended"][key]', 'amended = lambda key: kf["supported_amended"][key] or k2["supported_amended"][key]'),
 ("the proved theorems are counted by the word", 'int(re.search(r"(\\d+) theorems", proofs).group(1))', 'len(re.findall(r"theorem", proofs))'),
 ("the later cycles leave out the fresh ones", "later = kf[\"cycles\"] + k2[\"cycles\"]", "later = k2[\"cycles\"]"),
]
bad = 0
for name, old, new in M:
    d = tempfile.mkdtemp(prefix="mutnum-")
    try:
        shutil.copytree(SRC, d + "/paper", ignore=shutil.ignore_patterns("__pycache__", "*.pdf", "*.aux"))
        shutil.copytree(os.path.join(SRC, "..", "data"), d + "/data")
        p = d + "/paper/make_numbers.py"
        t = open(p, encoding="utf-8").read()
        if old not in t:
            print(f"SKIP  {name}: pattern not found"); bad += 1; continue
        open(p, "w", encoding="utf-8").write(t.replace(old, new, 1))
        r = subprocess.run([sys.executable, "-I", d + "/paper/test_make_numbers.py"], capture_output=True, text=True, timeout=120)
        failed = re.findall(r"^(?:FAIL|ERROR): (\S+)", r.stderr, re.M)
        ok = r.returncode != 0
        print(("KILLED " if ok else "SURVIVED ") + f"{name:56} by {failed[0] if failed else '-'}" + ("" if ok else "  <-- NOT CAUGHT"))
        bad += 0 if ok else 1
    finally:
        shutil.rmtree(d, ignore_errors=True)
print("all mutants killed" if not bad else f"{bad} problem(s)")
