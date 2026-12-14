"""M32. A separately declared test-function-disjoint audit. These observations never enter fitting."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import importlib.util
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location("table", Path(__file__).with_name("table.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
T, F, B, C = L.T, L.F, L.B, L.C
PIN = T.DATA/"extended-controls-20261214.json"
LIMIT = 24


def family(name):
    return name.split("[",1)[0]


def more(r, cache):
    assert r["repo"] in {k for k,v in B.PHASE.items() if v=="transfer"}
    f,p = T.R.case_names(r,cache)
    used = {family(i) for i in f+p}
    output = []
    # These five projects use pytest identifiers. Discard all parameter siblings of the original pool.
    for label in sorted(set(r["PASS_TO_PASS"]),key=lambda z:F.order("extra/"+r["instance_id"]+"/"+z)):
        if family(label) in used:
            continue
        _, names = T.R.case_names(dict(r,PASS_TO_PASS=[label]),cache)
        if names != [label]:
            continue
        used.add(family(label))
        output.append(label)
        if len(output)==LIMIT:
            break
    return output


def calibrate(r,cache,rt):
    cases = more(r,cache)
    record = dict(pool=len(cases),sample=T.digest(cases),indices=[],task=r["instance_id"])
    if not cases:
        return record | dict(state="no_other_family")
    def run(ids,reference):
        raw = T.R.execute(r,cache,rt,ids,reference)
        return dict(exit=raw["exit"],complete=raw["complete"],passed=raw["passed"],
                    outcomes=[raw["outcomes"][t] for t in ids])
    a,b = [run(cases,g) for g in (None,"gold")]
    record.update(base=a,gold=b)
    ids = [i for i in range(len(cases)) if a["outcomes"][i] == b["outcomes"][i] == "passed"]
    record["indices"] = ids
    if not ids:
        return record | dict(state="no_stable_case")
    selected = [cases[i] for i in ids]
    recheck = [run(selected,g) for g in (None,"gold")]
    status = "ready" if all(x["passed"] for x in recheck) else "group_failure"
    return record | dict(state=status,confirm=recheck,checks=T.digest(([],selected)))


def pin(records):
    assert set(records) == {x["task"] for x in B.sample(T.load(B.MANIFEST),"transfer")}
    for name,x in records.items():
        assert x["task"] == name and 0<=x["pool"]<=LIMIT
        if x["pool"]:
            assert x["indices"] == [j for j in range(x["pool"])
                                    if x["base"]["outcomes"][j]==x["gold"]["outcomes"][j]=="passed"]
        if x["state"]=="ready":
            assert x["indices"] and len(x["confirm"])==2
            for run in x["confirm"]:
                assert run["complete"] and run["passed"] and run["exit"]==0
                assert run["outcomes"] == ["passed"] * len(x["indices"])
    return records


def audit_one(r,entry,ct,cache,rt,root,origin,positions):
    slate = T.load(root / "codex" / ("transfer-"+origin) / "scored" / (entry["task"]+".json"))
    assert entry["task"]==slate["task"]==ct["task"]
    output = {}
    if ct["state"]!="ready":
        return output
    t = T.build(r,cache)
    cases = more(r,cache)
    assert len(cases)==ct["pool"] and T.digest(cases)==ct["sample"]
    group = ([],[cases[j] for j in ct["indices"]])
    assert T.digest(group)==ct["checks"]
    first = None
    for arm in L.ACTIONS:
        info = slate["arms"][arm]
        path = root / "codex" / ("transfer-"+origin) / f"{positions[entry['task'],arm]:04d}" / "record.json"
        raw = T.load(path)
        assert F.sha(raw["answer"].encode()) == info["response_digest"]
        current = T.candidate(raw["answer"],t,first)
        if arm == "start":
            first = current
        assert all(current[k]==v for k,v in info["candidate"].items())
        binding = current["binding"]
        if L.ok(info,"gate") and L.ok(info,"audit") and binding not in output:
            output[binding], _ = T.grade(r,cache,rt,group,current)
    return output


def run(cache,rt,root,dest,origin,lo,hi,workers):
    manifest = T.load(B.MANIFEST)
    sampling = origin=="screen"
    records = None if sampling else pin(T.load(PIN))
    tag = "live" if sampling else origin
    positions = {pair:i for i,pair in enumerate(B.schedule(manifest,"transfer",tag))}
    samples = B.sample(manifest,"transfer",tag)
    rows = F.frame(cache)
    def one(entry):
        name = entry["task"]
        r = rows[name]
        path = dest / origin / (name+".json")
        if not path.exists():
            d = calibrate(r,cache,rt) if sampling else audit_one(r,entry,records[name],cache,rt,root,origin,positions)
            T.write(path.with_suffix(".tmp"),d)
            path.with_suffix(".tmp").replace(path)
        return name
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for name in pool.map(one,samples[lo:hi]):
            print(name,flush=True)


def finish(dest,origin,date):
    sampling = origin=="screen"
    tag = "live" if sampling else origin
    d = {e["task"]:T.load(dest/origin/(e["task"]+".json"))
         for e in B.sample(T.load(B.MANIFEST),"transfer",tag)}
    if sampling:
        pin(d)
        out = PIN
    else:
        out = T.DATA/f"extended-{origin}-{date}.json"
        verify(d,L.read("transfer",origin))
    if out.exists():
        assert T.load(out)==d
    else:
        T.write(out,d)
    print(out.name,F.sha(out.read_bytes()))


def verify(extra,slates):
    controls = pin(T.load(PIN))
    assert set(extra)=={r["task"] for r in slates}
    for row in slates:
        name = row["task"]
        spec = controls[name]
        if spec["state"]!="ready":
            assert extra[name]=={}
            continue
        relevant = {x["candidate"]["binding"]:x for x in row["arms"].values()
                    if L.ok(x,"gate") and L.ok(x,"audit")}
        assert set(relevant)==set(extra[name])
        for digest,x in relevant.items():
            L.public_receipt(x["candidate"],dict(digest=spec["checks"],counts=[0,len(spec["indices"])]),
                             extra[name][digest])
    return controls


if __name__ == "__main__":
    if sys.argv[1] == "finish":
        finish(Path(sys.argv[2]),*sys.argv[3:5])
    else:
        run(*(Path(x) for x in sys.argv[1:5]),sys.argv[5],*map(int,sys.argv[6:9]))
