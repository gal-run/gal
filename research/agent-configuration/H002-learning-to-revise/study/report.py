"""Generate the research tables from public slates, the training lock and independent receipt checks."""
from __future__ import annotations

from collections import Counter
import importlib.util
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location("readout",Path(__file__).with_name("readout.py"))
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
R,L,T,X = A.R,A.L,A.T,A.X
PANELS = ("live",*L.B.H.SOURCES)
RESULT = T.DATA/"results-20261214.json"


def accounting(rows):
    entries = [z for r in rows for z in r["arms"].values()]
    calls = [x for x in entries if x["client"]!="archive"]
    stats = dict(A.combine(L.cost(x) for x in calls))
    stats.update(issues=len(rows),logged=len(entries),archived=len(entries)-len(calls),
                 changed=sum(not x["unchanged"] for x in calls),tools=sum(x["tool_events"] for x in calls),
                 distinct_prompts=len({x["prompt_digest"] for x in calls}),
                 seconds=A.dispersion([x["seconds"] for x in calls]),
                 p95_seconds=A.quantile([x["seconds"] for x in calls],.95),
                 unique_answers=len({x["response_digest"] for x in calls}),
                 first=min(x["started"] for x in calls),last_start=max(x["started"] for x in calls))
    for stage in ("gate","probe","audit"):
        actual = [x["checks"][stage] for x in entries if not x["reused"] and x["candidate"]["binding"]]
        stats[stage] = dict(groups=len(actual),seconds=sum(q["seconds"] for q in actual),
                            states=dict(Counter(q["state"] for q in actual)),
                            tests=dict(Counter(t for q in actual for t in q["outcomes"])))
    stats["arms"] = {}
    for arm in L.ACTIONS:
        records = [x for x in entries if x["arm"]==arm]
        issued = [z for z in records if z["client"]!="archive"]
        details = dict(A.combine(L.cost(x) for x in issued))
        details.update(n=len(records),kept=sum(x["candidate"]["keep"] for x in records),
                       code=dict(Counter(x["candidate"]["code"] for x in records)),
                       multiple=sum(x["candidate"]["files"]>1 for x in records),
                       rejected=sum(not L.ok(x,"gate") for x in records),
                       rejected_passing_audit=sum(not L.ok(x,"gate") and L.ok(x,"audit") for x in records),
                       passed=sum(L.ok(x,"gate") and L.ok(x,"audit") for x in records),
                       incomplete=sum(x["checks"]["audit"]["state"]=="incomplete" for x in records))
        if issued:
            details.update(latency=A.dispersion([x["seconds"] for x in issued]))
        stats["arms"][arm] = details
    return stats


def paired_feedback(rows):
    # Comparisons over all arms use the same start, including the same external fallback.
    summary = {}
    matrix = [{a:L.summarize(r,a) for a in L.ACTIONS} for r in rows]
    for panel,jobs in {
        "all":list(range(len(rows))),
        "optional_target":[j for j,r in enumerate(rows) if r["arms"]["start"]["checks"]["probe"]["feature"]],
        "regressions_only":[j for j,r in enumerate(rows) if not r["arms"]["start"]["checks"]["probe"]["feature"]],
        "refused":[j for j,r in enumerate(rows) if not L.ok(r["arms"]["start"],"gate")],
        "accepted":[j for j,r in enumerate(rows) if L.ok(r["arms"]["start"],"gate")],
        "multifile":[j for j,r in enumerate(rows) if r["modules"]>1],
        "singlefile":[j for j,r in enumerate(rows) if r["modules"]==1],
    }.items():
        if not jobs:
            continue
        groups = {a:dict(A.combine(matrix[i][a] for i in jobs)) for a in L.ACTIONS}
        changes = {}
        for a,b in [("gate","review"),("probe","gate"),("probe","review")]+[(n,"start") for n in L.ORDER]:
            delta = [matrix[i][a]["net"]-matrix[i][b]["net"] for i in jobs]
            changes[a+"-vs-"+b] = A.dispersion(delta)
        summary[panel] = dict(n=len(jobs),arms=groups,changes=changes)
    return summary


def learning(lock):
    fixed = lock["fixed"]
    result = {}
    for name in R.METHODS:
        ws = [x["chosen"][name] for x in lock["runs"]]
        result[name] = dict(slot=A.dispersion([x["slot"] for x in ws]),rule_count=len({T.canonical(x["rule"]) for x in ws}),
                            initial_rule=sum(x["rule"]==R.START for x in ws),
                            composite=sum(R.nodes(x["rule"])>1 for x in ws),
                            fit=A.dispersion([x["fit"] for x in ws]),selection=A.dispersion([x["select"] for x in ws]))
    return dict(selected=fixed["chosen"],fixed=[{k:x[k] for k in ("arm","fit","select")} for x in fixed["all"]],
                learned=result)


def broad_summary(controls,extras):
    sample = [x for x in controls.values() if x["state"]=="ready"]
    records = [c for m in extras.values() for case in m.values() for c in case.values()]
    return dict(pool=sum(x["pool"] for x in controls.values()),covered=len(sample),
                tests=sum(len(x["indices"]) for x in sample),states=dict(Counter(x["state"] for x in controls.values())),
                evaluations=len(records),groups=dict(Counter(x["state"] for x in records)),
                outcomes=dict(Counter(y for x in records for y in x["outcomes"])),seconds=sum(x["seconds"] for x in records))


def check_panel(p):
    n = p["n"]
    for name,s in list(p["matched"].items())+list(p["universal"].items()):
        assert s["useful"] + s["incorrect"] + s["unresolved"] + s["refused"] == n
        assert s["delivered"] + s["refused"] == n
        assert s["net"] == s["useful"]-s["incorrect"]-s["unresolved"]
        assert s["new_net"] == s["new_useful"]-s["new_incorrect"]-s["new_unresolved"]
        assert s["useful"] == p["universal"]["start"]["useful"] + s["gained"] - s["lost"]
        assert s["extended_seen"] == s["extended_pass"]+s["extended_fail"]+s["extended_incomplete"]
        assert s["extended_seen"] <= s["useful"]
        assert s["new_refused"] >= s["refused"]
        assert s["strict_net"] <= s["net"]
    for name,v in p["contrasts"].items():
        a,b = p["matched"]["recursive"],p["matched"][name]
        assert abs(a["per100"]-b["per100"]-v["per100"])<1e-8
        assert v["per100"]==v["penalty"]["1"]
        assert sum(v["routes"].values()) == sum(v["transitions"].values()) == n*len(R.SEEDS)
    return p


def result():
    lock = T.load(L.C.LOCK)
    meta = {ph:L.verify_meta(ph) for ph in ("fit","select")}
    rows = {ph:L.read(ph) for ph in ("fit","select")}
    extras = {}
    tests = {}
    for origin in PANELS:
        tag = "transfer-"+origin
        meta[tag] = L.verify_meta("transfer",origin)
        rows[tag] = tests[origin] = L.read("transfer",origin)
        matches = list(T.DATA.glob(f"extended-{origin}-????????.json"))
        assert len(matches)==1
        extras[origin] = T.load(matches[0])
        controls = X.verify(extras[origin],tests[origin])
    assert set(v["client"] for v in meta.values())=={"codex"}
    for ph in ("fit","select"):
        assert meta[ph]["table"]==lock["data"][ph]
    live = rows["fit"]+rows["select"]+tests["live"]
    logged = sum(rows.values(),[])
    overlap = set.intersection(*({r["task"] for r in tests[k]} for k in PANELS))
    common = {k:[x for x in v if x["task"] in overlap] for k,v in tests.items()}
    analyses = {k:check_panel(A.panel(v,lock,extras[k])) for k,v in tests.items()}
    shared = {k:check_panel(A.panel(v,lock,extras[k],full=False)) for k,v in common.items()}
    return A.rounded(dict(learning=learning(lock),versions=sorted({v["version"] for v in meta.values()}),
                     accounting={k:accounting(v) for k,v in dict(rows,live=live,total=logged).items()},
                     feedback={k:paired_feedback(v) for k,v in dict(tests,pooled_live=live).items()},
                     wider=broad_summary(controls,extras),panels=analyses,overlap=shared))


if __name__ == "__main__":
    summary = result()
    if sys.argv[1:]==["--create"]:
        if RESULT.exists():
            raise FileExistsError(RESULT.name)
        T.write(RESULT,summary)
    assert T.load(RESULT)==summary
    for name,panel in summary["panels"].items():
        print(name,panel["n"],"issues",panel["contrasts"]["independent"]["per100"],panel["sufficient"])
    print("replayed",summary["accounting"]["total"]["calls"],"recorded calls")
