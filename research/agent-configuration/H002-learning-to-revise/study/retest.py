"""Post-collection stability check. Reconstruct archived starts directly or replay locally retained answers."""
from __future__ import annotations

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import importlib.util
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location("broader",Path(__file__).with_name("broader.py"))
X = importlib.util.module_from_spec(spec)
spec.loader.exec_module(X)
L,B,T,F = X.L,X.B,X.T,X.F
PANELS = (("fit","live"),("select","live"),("transfer","live"),("transfer","s37"),("transfer","s4"))
FILE = T.DATA/"retest-20261214.json"


def payload(check):
    return {k:v for k,v in check.items() if k!="seconds"}


def ledger(phase,origin,archive_only):
    rows = L.read(phase,origin)
    for row in rows:
        for arm,x in row["arms"].items():
            if archive_only and x["client"]!="archive":
                continue
            if x["reused"] or not x["candidate"]["binding"]:
                continue
            for stage,info in x["checks"].items():
                yield (row["task"],arm,stage),payload(info)


def attempt(cache,rt,raw,entry,r,slate,archived,public):
    t = T.build(r,cache)
    assert F.sha(T.request(t,"start").encode()) == entry["start"]
    groups = T.parts(r,entry,cache)
    first = None
    out = {}
    for arm in L.ACTIONS:
        old = slate["arms"][arm]
        if old["client"]=="archive":
            text = B.H.translate(archived[entry["task"]],t)
        elif public:
            continue
        else:
            reply = T.load(raw/f"{old['index']:04d}"/"reply.json")
            text = reply["answer"]
        assert old["response_digest"]==F.sha(text.encode())
        current = T.candidate(text,t,first)
        if arm=="start":
            first = current
        assert old["candidate"]=={k:v for k,v in current.items() if k!="patch"}
        if old["reused"] or not current["binding"]:
            continue
        results = {}
        for name,group in groups.items():
            checks,_ = T.grade(r,cache,rt,group,current)
            results[name] = payload(checks)
        out[arm] = results
    return out


def batch(cache,rt,source,target,phase,origin,lo,hi,workers):
    public = source.name=="public"
    if public and origin=="live":
        raise ValueError("public replay reconstructs archived first proposals only")
    raw = source/"codex"/(phase+"-"+origin)
    entries = B.sample(T.load(B.MANIFEST),phase,origin)
    rs = F.frame(cache)
    slates = {r["task"]:r for r in L.read(phase,origin)}
    archive = B.H.archive(origin,cache) if origin!="live" else {}
    def one(e):
        name = e["task"]
        path = target/(phase+"-"+origin)/(name+".json")
        if not path.exists():
            r = rs[name]
            T.R.P.build(r,cache,e["archive_sha256"])
            results = attempt(cache,rt,raw,e,r,slates[name],archive,public)
            T.write(path.with_suffix(".tmp"),results)
            path.with_suffix(".tmp").replace(path)
        return name
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for name in pool.map(one,entries[lo:hi]):
            print(name,flush=True)


def summary(target,phase,origin,archive_only):
    ref = dict(ledger(phase,origin,archive_only))
    if target is None:
        done = ref
    else:
        done = {}
        for e in B.sample(T.load(B.MANIFEST),phase,origin):
            name = e["task"]
            results = T.load(target/(phase+"-"+origin)/(name+".json"))
            for arm,checks in results.items():
                for stage,p in checks.items():
                    done[name,arm,stage] = p
    assert set(ref)==set(done)
    differences = []
    for k in sorted(ref):
        if ref[k]!=done[k]:
            differences.append(dict(where=k,observed=done[k]))
    def sig(matrix):
        return T.digest([[k,matrix[k]] for k in sorted(matrix)])
    return dict(phase=phase,origin=origin,records=len(ref),cases=sum(len(v["outcomes"]) for v in done.values()),
                proposals=len(ref)//3,expected=sig(ref),found=sig(done),differences=differences)


def validate(items):
    assert [(x["phase"],x["origin"]) for x in items]==list(PANELS)
    for item in items:
        phase,origin = item["phase"],item["origin"]
        base = dict(ledger(phase,origin,False))
        expected = T.digest([[k,base[k]] for k in sorted(base)])
        assert expected == item["expected"]
        for v in item["differences"]:
            key = tuple(v["where"])
            assert key in base and v["observed"]!=base[key]
            base[key] = v["observed"]
        assert item["records"]==len(base)==item["proposals"]*3
        assert item["cases"]==sum(len(p["outcomes"]) for p in base.values())
        assert T.digest([[k,base[k]] for k in sorted(base)])==item["found"]
    return [sum(i[k] for i in items) for k in ("proposals","records","cases")]+[sum(len(i["differences"]) for i in items)]


if __name__ == "__main__":
    if sys.argv[1]=="batch":
        batch(*(Path(x) for x in sys.argv[2:6]),*sys.argv[6:8],*map(int,sys.argv[8:11]))
    elif sys.argv[1]=="public":
        for name in B.H.SOURCES:
            result = summary(Path(sys.argv[2]),"transfer",name,True)
            print(name, result["proposals"], "archived proposals,", len(result["differences"]), "group differences")
            assert not result["differences"]
    elif sys.argv[1]=="collect":
        data = [summary(Path(sys.argv[2]),a,b,False) for a,b in PANELS]
        if not FILE.exists():
            T.write(FILE,data)
        assert T.canonical(T.load(FILE))==T.canonical(data)
        print(validate(data))
    elif sys.argv[1]=="verify":
        print("proposals, groups, observations, differences",validate(T.load(FILE)))
    else:
        raise SystemExit("unknown command")
