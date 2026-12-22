#!/usr/bin/env python3
"""Evaluate hypotheses H1 to H5 of study 005 on the per-project measurements.

  python3 -I study/analyse.py DATA.json OUT.json

DATA.json is the list `run_corpus.py` writes: one record for each project (stratum, artifacts, counts, flow). The thresholds are those of
prereg.md and are the only place they are written down in code. Spearman's rank correlation uses average ranks for ties; the bootstrap
resamples projects 10,000 times with seed 5. Standard library only.
"""
from __future__ import annotations

import json
import random
import statistics
import sys

THRESHOLDS = {"H1": {"readme_and_license": 0.95, "contributing": 0.85, "conduct": 0.60, "owners": 0.60, "environment": 0.60},
              "H2_rho": 0.40, "H3_median_return_max": 0.40, "H4_concentration": 0.50, "H4_share_of_projects": 0.90, "H5_gap": 2}
BOOTSTRAP = 10_000  # resamples; seed 5


def ranks(xs: list[float]) -> list[float]:
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    out = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def spearman(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 3:
        return None
    rx, ry = ranks(xs), ranks(ys)
    mx, my = statistics.fmean(rx), statistics.fmean(ry)
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    if sxx == 0 or syy == 0:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / (sxx * syy) ** 0.5


def percentile_interval(sorted_stats: list[float]) -> tuple[float, float]:
    """The central 95%: from the 2.5th to the 97.5th percentile of an ascending list."""
    n = len(sorted_stats)
    return sorted_stats[int(0.025 * n)], sorted_stats[int(0.975 * n) - 1]


def bootstrap_interval(xs: list[float], ys: list[float], n: int | None = None, seed: int = 5) -> tuple[float, float] | None:
    n = n or BOOTSTRAP
    rng = random.Random(seed)
    stats = []
    for _ in range(n):
        idx = [rng.randrange(len(xs)) for _ in xs]
        r = spearman([xs[i] for i in idx], [ys[i] for i in idx])
        if r is not None:
            stats.append(r)
    if len(stats) < n // 2:
        return None
    return percentile_interval(sorted(stats))


def share(records: list[dict], pred) -> float:
    return sum(1 for r in records if pred(r)) / len(records)


def evaluate(records: list[dict]) -> dict:
    t = THRESHOLDS
    have = lambda name: (lambda r: bool(r["artifacts"][name]))  # noqa: E731
    h1 = {"readme_and_license": share(records, lambda r: r["readme"] and r["license"]), "contributing": share(records, have("contributing")),
          "conduct": share(records, have("conduct")), "owners": share(records, have("owners")), "environment": share(records, have("environment"))}
    h1_ok = all(h1[k] >= v for k, v in t["H1"].items())

    paired = [(r["count"], r["flow"]["return_rate"]) for r in records if r["flow"]["return_rate"] is not None]
    xs, ys = [float(a) for a, _ in paired], [b for _, b in paired]
    rho = spearman(xs, ys)
    h2 = {"projects": len(paired), "rho": rho, "interval95": bootstrap_interval(xs, ys) if rho is not None else None}
    h2_ok = rho is not None and rho >= t["H2_rho"]

    rates = [b for _, b in paired]
    h3 = {"projects": len(rates), "median_return_rate": statistics.median(rates) if rates else None}
    h3_ok = bool(rates) and h3["median_return_rate"] <= t["H3_median_return_max"]

    conc = [r["flow"]["concentration"] for r in records if r["flow"]["concentration"] is not None]
    h4 = {"projects": len(conc), "share_with_top_tenth_at_least_half": (sum(1 for c in conc if c >= t["H4_concentration"]) / len(conc)) if conc else None}
    h4_ok = bool(conc) and h4["share_with_top_tenth_at_least_half"] >= t["H4_share_of_projects"]

    def med(s):
        counts = [r["count"] for r in records if r["stratum"] == s]
        return statistics.median(counts) if counts else None
    h5 = {"median_count_A": med("A"), "median_count_D": med("D")}
    h5_ok = None not in h5.values() and h5["median_count_D"] <= h5["median_count_A"] - t["H5_gap"]
    return {"projects": len(records), "thresholds": t,
            "H1": {**h1, "supported": h1_ok}, "H2": {**h2, "supported": h2_ok}, "H3": {**h3, "supported": h3_ok},
            "H4": {**h4, "supported": h4_ok}, "H5": {**h5, "supported": h5_ok},
            "count_median": statistics.median([r["count"] for r in records]) if records else None}


COMMITTER_AUTHORED = ("postgresql", "httpd")
DEEPER_NAMES = ("contributing", "conduct", "owners", "governance", "security", "architecture")


def with_deeper(records: list[dict], elsewhere: list[dict]) -> list[dict]:
    """S1: each artifact counts if the registered rule or the deeper search found it; the count is recomputed."""
    deeper = {e["name"]: e["elsewhere"] for e in elsewhere}
    out = []
    for r in records:
        arts = {k: (v or (deeper[r["name"]].get(k) if k in DEEPER_NAMES else None)) for k, v in r["artifacts"].items()}
        out.append({**r, "artifacts": arts, "count": sum(1 for v in arts.values() if v)})
    return out


def variants(records: list[dict], elsewhere: list[dict]) -> dict:
    """Amendment 1: the registered verdicts and S1 (deeper), S2 (committer-authored projects left out), S3 (addresses folded)."""
    registered = evaluate(records)
    chosen = {
        "S1_deeper": evaluate(with_deeper(records, elsewhere)),
        "S2_committers_left_out": evaluate([r for r in records if r["name"] not in COMMITTER_AUTHORED]),
        "S3_addresses_folded": evaluate([{**r, "flow": r["sensitivity_local_part"]} for r in records]),
    }
    out = {"registered": registered}
    for name, res in chosen.items():
        out[name] = {**res, "verdict_changes": {h: [registered[h]["supported"], res[h]["supported"]] for h in ("H1", "H2", "H3", "H4", "H5")
                                                 if registered[h]["supported"] != res[h]["supported"]}}
    return out


def main(argv: list[str]) -> int:
    if len(argv) == 4 and argv[0] == "--variants":
        with open(argv[1], encoding="utf-8") as fh:
            records = json.load(fh)
        with open(argv[2], encoding="utf-8") as fh:
            elsewhere = json.load(fh)
        result = variants(records, elsewhere)
        with open(argv[3], "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=1)
            fh.write("\n")
        for name, res in result.items():
            print(name, {h: res[h]["supported"] for h in ("H1", "H2", "H3", "H4", "H5")}, res.get("verdict_changes", ""))
        return 0
    if len(argv) != 2:
        print(__doc__.split("\n")[0] + "   or   --variants DATA.json ELSEWHERE.json OUT.json", file=sys.stderr)
        return 2
    with open(argv[0], encoding="utf-8") as fh:
        records = json.load(fh)
    result = evaluate(records)
    with open(argv[1], "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
        fh.write("\n")
    print({k: result[k]["supported"] for k in ("H1", "H2", "H3", "H4", "H5")})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
