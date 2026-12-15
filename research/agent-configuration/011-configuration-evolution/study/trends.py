"""M47 changes, preservation of normalized lines and structural pressure on a fixed window."""
from itertools import pairwise
import json
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import history as H


def between(pairs, field):
    delta, kept = [], []
    before = after = entries = exits = identical = same_lines = both = 0
    for a, b in pairs:
        if "bytes" not in a or "bytes" not in b:
            continue
        delta.append(b["bytes"] - a["bytes"])
        same_lines += a["lines"] == b["lines"] == b[field]
        identical += a["digest"] == b["digest"]
        before += a["lines"]
        after += b[field]
        if a["lines"]:
            kept.append(b[field] / a["lines"])
        entries += a["bytes"] <= H.LIMIT < b["bytes"]
        exits += b["bytes"] <= H.LIMIT < a["bytes"]
        both += min(a["bytes"], b["bytes"]) > H.LIMIT
    return dict(n=len(delta), growth=sum(d > 0 for d in delta), shrink=sum(d < 0 for d in delta),
                unchanged_size=delta.count(0), identical=identical, same_lines=same_lines,
                median_delta=median(delta) if delta else None, sum_delta=sum(delta),
                over_both=both, entries=entries, exits=exits, initial_lines=before, retained_lines=after,
                median_retained=round(median(kept), 6) if kept else None, defined=len(kept))


def path_metrics(record):
    seq = record["states"]
    sizes = [s.get("bytes") for s in seq]
    at_risk = [None if s is None else s > H.LIMIT for s in sizes]
    changes = [v-u for u, v in pairwise(sizes) if u is not None and v is not None]
    digests = set()
    prior = None
    returns = intervals = 0
    for i, state in enumerate(seq):
        if "bytes" not in state:
            # Do not connect intervals, moves or restorations across gaps.
            digests.clear()
            prior = None
            continue
        now = state["digest"]
        if now != prior and now in digests:
            returns += 1
        prior = now
        digests.add(now)
        intervals += at_risk[i] and (not i or not at_risk[i-1])
    complete = bool(seq) and None not in sizes
    return dict(complete=complete, n=len(seq), restores=returns, runs=intervals,
                both=any(d < 0 for d in changes) and any(d > 0 for d in changes),
                reference=any("reference_bytes" in s for s in seq), over=sum(bool(v) for v in at_risk),
                final_over=bool(seq and at_risk[-1]), tree=H.structure(record["dirs"]))


def results(items):
    series = [path_metrics(v) for v in items]
    frames = [v["states"] for v in items]
    eligible = [i for i, x in enumerate(series) if x["complete"] and x["n"] >= 2]
    trees = [x["tree"] for x in series if x["tree"] is not None]
    def compare(indices):
        return between(((frames[i][0], frames[i][-1]) for i in indices), "initial")
    return dict(
        paths=len(items), projects=len({x["repository"] for x in items}),
        singleton=sum(x["n"] == 1 for x in series), absent=sum(not x["n"] for x in series),
        capped=sum(x["n"] == 20 for x in series), complete=sum(x["complete"] for x in series),
        snapshots=sum(map(len, frames)), missing=sum("bytes" not in s for seq in frames for s in seq),
        references=sum("reference_bytes" in s for seq in frames for s in seq),
        reference_paths=sum(x["reference"] for x in series),
        endpoint=compare(eligible),
        no_references=compare(i for i in eligible if not series[i]["reference"]),
        shorter_windows=compare(i for i in eligible if series[i]["n"] < 20),
        adjacent=between((pair for seq in frames for pair in pairwise(seq)), "prior"),
        reversals=sum(x["both"] for x in series), reversals_complete=sum(series[i]["both"] for i in eligible),
        returns=sum(x["restores"] for x in series), paths_returning=sum(x["restores"] > 0 for x in series),
        above=sum(x["over"] for x in series), intervals=sum(x["runs"] for x in series),
        ever_over=sum(x["over"] > 0 for x in series), currently_over=sum(x["final_over"] for x in series),
        trees=dict(n=len(trees), truncated=sum(r["tree"] == "truncated" for r in items),
                   ordinary=[sum(x["counts"][j] for x in trees) for j in range(3)],
                   projects=[sum(x["counts"][j] > 0 for x in trees) for j in range(3)],
                   collisions=sum(x["collisions"] for x in trees),
                   multiple=sum(x["collisions"] > 0 for x in trees),
                   nested=sum(x["nested"] for x in trees), has_nested=sum(x["nested"] > 0 for x in trees),
                   max_depth=max((x["depth"] for x in trees), default=0),
                   deepest_over=sum(x["bytes"] > H.LIMIT for x in trees),
                   all_chains_over=sum(x["over"] for x in trees),
                   has_over=sum(x["over"] > 0 for x in trees)),
    )


def analyze(rows):
    for i, (item, source) in enumerate(zip(rows, H.frame(), strict=True)):
        H.validate(item, i, source)
        assert all(v["prior"] is None or v["prior"] <= v["lines"]
                   for v in item["states"] if "bytes" in v)
    return dict(frame_sha256=H.sha(H.FRAME.read_bytes()),
                history_sha256=H.sha("".join(H.canon(x)+"\n" for x in rows).encode()),
                all=results(rows), by_family={n: results([r for r in rows if r["family"] == n])
                                             for n in H.NAMES[:2]},
                paths=[path_metrics(r) for r in rows])


def run(cache=None):
    if cache:
        rows = [H.read(cache/f"{i:03d}"/"record.json") for i in range(len(H.frame()))]
    else:
        rows = [json.loads(line) for line in H.PATHS.read_text().splitlines()]
    report = analyze(rows)
    if cache:
        if not H.PATHS.exists():
            with H.PATHS.open("x") as f:
                for row in rows:
                    print(H.canon(row), file=f)
        if not H.REPORT.exists():
            with H.REPORT.open("x") as f:
                print(json.dumps(report, sort_keys=True, indent=2), file=f)
    assert H.sha(H.PATHS.read_bytes()) == report["history_sha256"]
    assert H.read(H.REPORT) == report
    r = report["all"]
    print("M47", r["paths"], "windows,", r["snapshots"] - r["missing"], "available versions,",
          r["endpoint"]["n"], "complete changing or stable paths,", r["trees"]["n"], "complete trees.")


if __name__ == "__main__":
    assert __debug__
    run(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
