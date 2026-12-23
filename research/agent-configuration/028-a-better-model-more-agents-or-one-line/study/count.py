#!/usr/bin/env python3
"""Counts what ask.py collected and names no project.     python3 study/count.py ANSWERS.json AGE.json     AGE is study 023's data/age.json. Writes data/summary.json."""
import itertools, json, math, pathlib, sys
OUT = pathlib.Path(__file__).resolve().parents[1] / "data/summary.json"


def share(k, n):
    z = 1.96; p = k / n; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return {"count": k, "of": n, "percent": round(100 * p, 1), "from": round(100 * max(0, c - h), 1), "to": round(100 * min(1, c + h), 1)}


def main(answers, age):
    got, age = (json.loads(pathlib.Path(p).read_text()) for p in (answers, age)); rows, reviews = got["lines"], got["reviews"]; n = len(rows); ok = lambda r, w: r[w] == r["choice"]
    first = [r for r in rows if ok(r, "alone")]; projects = len({r["project"] for r in rows}); opus = age["real"]["opus 5.6"]["right"]; assert n == age["real"]["opus 5.6"]["of"]
    kinds = {k: {"decisions": len(v), "alone": sum(ok(r, "alone") for r in v), "with lines": sum(ok(r, "with lines") for r in v)} for k in dict.fromkeys(r["kind"] for r in rows) for v in [[r for r in rows if r["kind"] == k]]}
    one = {"alone": share(len(first), n), "lines": n - len(first), "projects": projects, "with lines": share(sum(ok(r, "with lines") for r in rows), n), "stayed right": share(sum(ok(r, "with lines") for r in first), len(first)), "Opus 5.6 alone": share(opus, n), "kinds": kinds,
           "characters of the lines": sum(len(r["choice"]) for r in rows if not ok(r, "alone")), "lines between Opus 4.5 and 5.6": age["4.5 against 5.6"]["only 5.6 right"]}
    names = [m for m in reviews if not m.endswith("line")]; key = lambda r: (r["project"], r["kind"]); no = {m: {key(r): r["rejected"] for r in v} for m, v in reviews.items()}; was = {key(r): r["was right"] for r in reviews[names[0]]}; wrong, right = [k for k in was if not was[k]], [k for k in was if was[k]]
    each = {m: {"wrong ones rejected": share(sum(v[k] for k in wrong), len(wrong)), "right ones rejected": share(sum(v[k] for k in right), len(right))} for m, v in no.items()}
    for m in each.values(): m["points apart"] = round(m["wrong ones rejected"]["percent"] - m["right ones rejected"]["percent"], 1)
    votes = {k: sum(no[m][k] for m in names) for k in was}; most = {"wrong ones accepted by at least half": share(sum(votes[k] <= len(names) / 2 for k in wrong), len(wrong)), "wrong ones accepted by all": share(sum(votes[k] == 0 for k in wrong), len(wrong)), "right ones accepted by at least half": share(sum(votes[k] <= len(names) / 2 for k in right), len(right))}
    any_no = {}  # one objection is enough: the mean over all groups of reviewers of this size
    for size in range(1, len(names) + 1): g = list(itertools.combinations(names, size)); any_no[size] = {w: round(100 * sum(any(no[m][k] for m in c) for c in g for k in ks) / len(g) / len(ks), 1) for w, ks in (("wrong ones found, percent", wrong), ("right ones rejected, percent", right))}
    out = {"a better model or a line": one, "more agents or a line": {"each": each, "together": most, "one objection is enough": any_no}}
    OUT.write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))


if __name__ == "__main__": main(*sys.argv[1:])
