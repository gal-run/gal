#!/usr/bin/env python3
"""Measurement E of study 014: P001's rule on the coded issues. Each category's share is the mean over trackers; the interval is a 95% bootstrap over trackers, then issues.

    python3 problems.py [CODED.tsv]"""
import collections, json, pathlib, random, sys

ORDER = ["LOAD", "FIND", "FOLLOW", "ENFORCE", "PORT", "SHARE", "CHANGE", "WRITE", "OTHER"]


def shares(trackers):
    out = dict.fromkeys(ORDER, 0.0)
    for codes in trackers:
        for c in codes:
            out[c] += 1 / len(codes) / len(trackers)
    return out


def result(rows, draws=4000, seed=20261223):
    by = collections.defaultdict(list)
    for tracker, _, code, *_ in rows:
        by[tracker] += [code] if code != "NONE" else []
    have = [c for c in by.values() if c]
    point, rng = shares(have), random.Random(seed)
    runs = [shares([rng.choices(t, k=len(t)) for t in rng.choices(have, k=len(have))]) for _ in range(draws)]
    table = {}
    for c in ORDER:
        s = sorted(r[c] for r in runs)
        table[c] = {"share": round(point[c], 3), "low": round(s[int(.025 * draws)], 3), "high": round(s[int(.975 * draws)], 3),
                    "issues": sum(t.count(c) for t in have), "trackers": sum(c in t for t in have)}
    first, second = sorted(table, key=lambda c: -table[c]["share"])[:2]
    leads = table[first]["low"] > table[second]["high"] and table[first]["trackers"] >= len(by) / 2
    return {"read": len(rows), "trackers": len(by), "about_configuration": sum(map(len, have)), "trackers_with_one": len(have), "leading": [first, second], "one_problem_leads": leads, "table": table}


if __name__ == "__main__":
    here = pathlib.Path(__file__).resolve().parent.parent / "data"
    rows = [s.split("\t") for s in pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else here / "issues-coded-20261223.tsv").read_text().splitlines()[1:]]
    got = result(rows)
    # a made-up case where one problem must lead, and one where none may
    clear, even = [["a%d" % (i % 10), i, "LOAD" if i % 20 else "FIND"] for i in range(200)], [["a%d" % (i % 10), i, ORDER[i // 10 % 2]] for i in range(200)]
    assert result(clear, 400)["one_problem_leads"] and not result(even, 400)["one_problem_leads"]
    (here / "problems-20261223.json").write_text(json.dumps(got, indent=1) + "\n")
    print({k: v for k, v in got.items() if k != "table"})
    for c in sorted(ORDER, key=lambda c: -got["table"][c]["share"]):
        print(c, got["table"][c])
