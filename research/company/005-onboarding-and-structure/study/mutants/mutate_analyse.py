"""Deliberate breakages of one measurement script: each must make a test fail. Run: python3 -I study/mutants/mutate_analyse.py"""
import os, re, shutil, subprocess, sys, tempfile
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the study/ folder
M = [
 ("H1 readme and licence threshold lowered", '"readme_and_license": 0.95', '"readme_and_license": 0.80'),
 ("H1 guide threshold raised", '"contributing": 0.85', '"contributing": 0.95'),
 ("H1 conduct threshold lowered", '"conduct": 0.60', '"conduct": 0.40'),
 ("H1 needs only some of the five", "h1_ok = all(h1[k] >= v for k, v in t[\"H1\"].items())", "h1_ok = any(h1[k] >= v for k, v in t[\"H1\"].items())"),
 ("H1 uses > instead of >=", "h1_ok = all(h1[k] >= v", "h1_ok = all(h1[k] > v"),
 ("H2 threshold lowered", '"H2_rho": 0.40', '"H2_rho": 0.20'),
 ("H2 uses Pearson-like raw values: no ranks", "rx, ry = ranks(xs), ranks(ys)", "rx, ry = list(xs), list(ys)"),
 ("H2 counts small cohorts", 'if r["flow"]["return_rate"] is not None]', 'if True]'),
 ("H2 supported on any positive rho", "h2_ok = rho is not None and rho >= t[\"H2_rho\"]", "h2_ok = rho is not None and rho > 0"),
 ("H3 uses the mean", "statistics.median(rates) if rates else None", "statistics.fmean(rates) if rates else None"),
 ("H3 threshold raised", '"H3_median_return_max": 0.40', '"H3_median_return_max": 0.60'),
 ("H3 strict", 'h3["median_return_rate"] <= t["H3_median_return_max"]', 'h3["median_return_rate"] < t["H3_median_return_max"]'),
 ("H4 needs only half the projects", '"H4_share_of_projects": 0.90', '"H4_share_of_projects": 0.50'),
 ("H4 strict at half", "c >= t[\"H4_concentration\"]", "c > t[\"H4_concentration\"]"),
 ("H5 gap lowered to 1", '"H5_gap": 2', '"H5_gap": 1'),
 ("H5 compares A below D", 'h5["median_count_D"] <= h5["median_count_A"] - t["H5_gap"]', 'h5["median_count_A"] <= h5["median_count_D"] - t["H5_gap"]'),
 ("ties get the minimum rank", "out[order[k]] = (i + j) / 2 + 1", "out[order[k]] = i + 1"),
 ("bootstrap ignores the seed", "rng = random.Random(seed)", "rng = random.Random()"),
 ("interval uses the wrong tail", "return sorted_stats[int(0.025 * n)], sorted_stats[int(0.975 * n) - 1]", "return sorted_stats[int(0.25 * n)], sorted_stats[int(0.75 * n) - 1]"),
 ("S1 copies the registered count", '"count": sum(1 for v in arts.values() if v)})', '"count": r["count"]})'),
 ("S1 widens every artifact", 'if k in DEEPER_NAMES else None)', 'if True else None)'),
 ("S1 is not applied", '"S1_deeper": evaluate(with_deeper(records, elsewhere)),', '"S1_deeper": evaluate(records),'),
 ("S2 leaves nobody out", 'if r["name"] not in COMMITTER_AUTHORED', 'if True'),
 ("S3 reads the registered flow", '"flow": r["sensitivity_local_part"]', '"flow": r["flow"]'),
]
bad = 0
for name, old, new in M:
    d = tempfile.mkdtemp(prefix="mutfl-")
    try:
        shutil.copytree(SRC, d + "/study", ignore=shutil.ignore_patterns("__pycache__"))
        p = d + "/study/analyse.py"
        t = open(p, encoding="utf-8").read()
        if old not in t:
            print(f"SKIP  {name}: pattern not found"); bad += 1; continue
        open(p, "w", encoding="utf-8").write(t.replace(old, new, 1))
        r = subprocess.run([sys.executable, "-I", d + "/study/test_analyse.py"], capture_output=True, text=True, timeout=120)
        failed = re.findall(r"^(?:FAIL|ERROR): (\S+)", r.stderr, re.M)
        ok = r.returncode != 0
        print(("KILLED " if ok else "SURVIVED ") + f"{name:62} by {failed[0] if failed else '-'}" + ("" if ok else "  <-- NOT CAUGHT"))
        bad += 0 if ok else 1
    finally:
        shutil.rmtree(d, ignore_errors=True)
print("all mutants killed" if not bad else f"{bad} problem(s)")
