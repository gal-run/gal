"""M27. Turn calibrated controls into an immutable analysis frame before model collection."""
from __future__ import annotations

import collections
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("history", HERE / "history.py")
H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)
T, F = H.T, H.F
C = T.R.P.load("controls")
MANIFEST = T.DATA / "frame-20261214.json"
PHASE = {
    "django/django": "fit", "sympy/sympy": "fit",
    "sphinx-doc/sphinx": "select", "psf/requests": "select",
    "pydata/xarray": "transfer", "pylint-dev/pylint": "transfer", "pytest-dev/pytest": "transfer",
    "pallets/flask": "transfer", "mwaskom/seaborn": "transfer",
}
# Illustrative subset, coded by issue title before collection. No statistical tests by title.
EXAMPLES = {
    "django__django-15103": "extension", "django__django-14559": "extension",
    "django__django-16560": "extension", "sphinx-doc__sphinx-7590": "extension",
    "sympy__sympy-22914": "extension", "mwaskom__seaborn-3069": "extension",
    "pydata__xarray-3095": "regression", "pytest-dev__pytest-7982": "regression",
    "sympy__sympy-17318": "exception", "sphinx-doc__sphinx-7462": "exception",
}


def quality(entry):
    return entry["reason"] == "qualified" and entry["task"] not in T.OMITTED and entry["recheck"]["accepted"]


def make(cache, control):
    rs = F.frame(cache)
    rows = []
    archived = {tag: H.archive(tag, cache) for tag in H.SOURCES}
    assert set(PHASE) == set(F.REPOS)
    for name, r in rs.items():
        e = T.load(control / (name + ".json"))
        assert e["task"] == name and e["repo"] == r["repo"]
        e["base_commit"] = r["base_commit"]
        if e["reason"] == "qualified":
            e["recheck"] = T.load(control / "recheck" / (name + ".json"))
        if not quality(e):
            if e["reason"] == "qualified":
                e["sample_exclusion"] = "auth_related" if name in T.OMITTED else "group_recheck"
            rows.append(e)
            continue
        t = T.build(r, cache)
        checks = T.parts(r, e, cache)
        phase = PHASE[r["repo"]]
        e.update(phase=phase, pad=t["pad"], ranges=t["blocks"],
                 problem_digest=F.sha(t["issue"].encode()), start=F.sha(T.request(t, "start").encode()),
                 tests={k: dict(counts=list(map(len, z)), digest=T.digest(z)) for k, z in checks.items()})
        if name in EXAMPLES:
            e["example"] = EXAMPLES[name]
        if phase == "transfer":
            e["archives"] = {tag: H.qualify(m.get(name, ""), t)[0] for tag, m in archived.items()}
        rows.append(e)
    return dict(upstream=F.SHA, experiments={k: list(v) for k, v in H.SOURCES.items()}, rows=rows)


def sample(frame, phase, origin="live"):
    if phase not in set(PHASE.values()) or origin not in ("live", *H.SOURCES):
        raise ValueError("schedule")
    if origin != "live" and phase != "transfer":
        raise ValueError("only transfer can have archived proposals")
    return [row for row in frame["rows"] if row.get("phase") == phase and
            (origin == "live" or row["archives"][origin]["reason"] == "qualified")]


def order(entry, tag):
    return F.order("schedule/" + tag + "/" + entry["task"])


def schedule(frame, phase, origin):
    for e in sorted(sample(frame, phase, origin), key=lambda x: order(x, origin)):
        arms = sorted(T.ARMS, key=lambda x: order(e, origin + "/" + x))
        yield from ((e["task"], a) for a in ["start"] + arms)


def stats(frame):
    rows = frame["rows"]
    include = [x for x in rows if "phase" in x]
    def group(part):
        tests = {stage: [sum(x["tests"][stage]["counts"][i] for x in part) for i in (0, 1)]
                 for stage in ("gate", "probe", "audit")}
        return dict(tasks=len(part), projects=dict(collections.Counter(x["repo"] for x in part)),
                    multifile=sum(x["modules"] > 1 for x in part),
                    examples=dict(collections.Counter(x["example"] for x in part if x.get("example"))),
                    tests=tests, gate_target=sum(bool(x["tests"]["gate"]["counts"][0]) for x in part),
                    probe_target=sum(bool(x["tests"]["probe"]["counts"][0]) for x in part))
    return dict(screen=len(rows), reasons=dict(collections.Counter(x["reason"] for x in rows)),
                excluded=dict(collections.Counter(x["sample_exclusion"] for x in rows if x.get("sample_exclusion"))),
                all=group(include), phases={p: group(sample(frame,p)) for p in sorted(set(PHASE.values()))},
                starts={tag: dict(included=group(sample(frame,"transfer",tag)),
                                  reasons=dict(collections.Counter(x["archives"][tag]["reason"]
                                               for x in sample(frame,"transfer")))) for tag in H.SOURCES})


def check(frame):
    rows = frame["rows"]
    assert frame["upstream"] == F.SHA and frame["experiments"] == {k:list(v) for k,v in H.SOURCES.items()}
    assert len(rows) == len({x["task"] for x in rows}) == 147
    for e in rows:
        assert ("phase" in e) == quality(e)
        if not quality(e):
            continue
        assert e["phase"] == PHASE[e["repo"]]
        assert e["exit"] in ([1, 0], [1, 1])
        C.check(e)
        assert e["identified"][0] == e["specified"][0]
        assert e["tests"]["audit"]["counts"][0] and e["tests"]["audit"]["counts"][1] >= 2
        assert e["tests"]["gate"]["counts"][1] and e["tests"]["probe"]["counts"][1]
        groups = e["indices"]
        n = e["identified"][0]
        feature = groups["visible_feature"] + groups["hidden_feature"]
        regression = groups["visible_regression"] + groups["hidden_regression"]
        assert feature == list(range(n)) and len(regression) >= 4 and len(set(regression)) == len(regression)
        assert all(e["base"][i] in ("error", "failed") and e["gold"][i] == "passed" for i in feature)
        assert regression == [j for j in range(n, len(e["base"])) if e["base"][j] == e["gold"][j] == "passed"]
        assert sum(sum(y["counts"]) for y in e["tests"].values()) == len(feature) + len(regression)
    return stats(frame)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        result = make(Path(sys.argv[1]), Path(sys.argv[2]))
        counts = check(result)
        T.write(MANIFEST, result)
        T.write(T.DATA / "controls-20261214.json", counts)
    else:
        counts = check(T.load(MANIFEST))
        assert T.load(T.DATA / "controls-20261214.json") == counts
    print(json.dumps(counts, sort_keys=True))
