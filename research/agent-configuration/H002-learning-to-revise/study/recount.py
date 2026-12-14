"""Second implementation of receipt interpretation, feature extraction and route scoring.

No imports from any study module. This is a software cross-check by the same researcher.
"""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import json

DATA=Path(__file__).resolve().parents[1]/"data"
ACTIONS=["probe","gate","review"]


def get(k):
    return json.loads((DATA/(k+"-20261214.json")).read_text())


def valid(receipt):
    expected=receipt["regression"]+receipt["feature"]
    return (receipt["binding"] is not None and expected>0 and len(receipt["outcomes"])==expected
            and set(receipt["outcomes"])=={"passed"} and receipt["state"]=="pass" and receipt.get("exit")==0)


def view(row):
    first=row["arms"]["start"]
    c=first["candidate"]
    q=first["checks"]["gate"]
    split=q["feature"]
    values=q["outcomes"]
    targets=values[:split]
    prev=values[split:]
    passed=valid(q)
    many=row["modules"]>=2
    return [1,not passed,c["binding"] is None,split!=0,
            bool({"failed","error"}&set(targets)),bool({"failed","error"}&set(prev)),
            many,c["count"]>=2,c["files"]>=2,c["added"]+c["removed"]>11,c["added"]<c["removed"],
            row["issue_chars"]>999,row["context_chars"]>9999,
            (c["removed"],c["added"])==(1,1),many and not passed,q["regression"]>=3]


def read(phase,origin="live",folder=DATA):
    items=[]
    for line in (folder/(phase+"-"+origin+"-20261214.jsonl")).read_text().splitlines():
        r=json.loads(line)
        outcome={}
        for name,action in r["arms"].items():
            for test in action["checks"].values():
                assert test["binding"]==action["candidate"]["binding"] and valid(test)==test["admitted"]
            if valid(action["checks"]["gate"]):
                outcome[name]=2*int(valid(action["checks"]["audit"]))-1
        base=outcome.get("start",0)
        order=sha256(("H002/20261214/tie/"+r["task"]).encode()).digest()
        receipts={a:outcome.get(a,base) for a in ACTIONS+["start"]}
        items.append((view(r),order,receipts))
    return items


def run(w,items):
    blocks=(w[0:16],w[16:32],w[32:48])
    ranking=[]
    for i,(x,order,_) in enumerate(items):
        scores=[sum(map(int.__mul__,weights,x)) for weights in blocks]
        pick=max(range(3),key=scores.__getitem__)
        ranking.append((scores[pick],-int.from_bytes(order,"big"),i,ACTIONS[pick]))
    route=["start"]*len(items)
    for _,_,i,arm in sorted(ranking,reverse=True)[:len(items)//2]:
        route[i]=arm
    net=sum(items[i][2][a] for i,a in enumerate(route))
    return net,"".join(a[0] for a in route)


def all_scores(rows,decisions):
    return sum(score["probe" if a=="p" else "gate" if a=="g" else "review" if a=="r" else "start"]
               for (_,_,score),a in zip(rows,decisions,strict=True))


def inspection():
    # Recompute every logged trial, including rejected slots, and compare lexicographic winners.
    fit,dev=read("fit"),read("select")
    lock=get("frozen")
    trace=defaultdict(list)
    cache={}
    with (DATA/"search-20261214.jsonl").open() as f:
        for line in f:
            t=json.loads(line)
            key=tuple(t["policy"])
            if key not in cache:
                cache[key]=run(key,fit)[0],run(key,dev)[0]
            assert (t["fit"],t["select"])==cache[key]
            assert len(t["curve"])==9 and max(t["curve"])==t["fit"]
            assert all(y>=x for x,y in zip(t["curve"],t["curve"][1:]))
            trace[t["seed"],t["method"]].append(t)
    assert len(trace)==32*5 and all(len(t)==32 for t in trace.values())
    for (seed,m),entries in trace.items():
        previous=-1000
        assert [t["slot"] for t in entries]==list(range(32))
        for x in entries:
            assert x["adopt"]==(x["fit"]>=previous)
            previous=max(previous,x["fit"])
        rank=lambda row:(-row["select"],-row["fit"],row["slot"])
        top=sorted(entries,key=rank)[0]
        chosen=lock["runs"][seed]["chosen"][m]
        assert all(top[k]==v for k,v in chosen.items())
    assert all(x["select"]==run(x["policy"],dev)[0] and x["fit"]==run(x["policy"],fit)[0]
               for x in lock["fixed"]["all"])
    print("Recounted",len(trace)*32,"endpoint pairs and",len(trace),"selection decisions")
    return lock


def graders(rows):
    net_by_w={}
    def apply(w):
        k=tuple(w)
        if k not in net_by_w:
            net_by_w[k]=run(w,rows)
        return net_by_w[k]
    return apply


def confirm(rows,result,lock):
    evaluate=graders(rows)
    n=len(rows)
    policies=defaultdict(list)
    arms={x["arm"]:x["policy"] for x in lock["fixed"]["all"]}
    for seed in lock["runs"]:
        for name,trial in seed["chosen"].items():
            policies[name].append(trial["policy"])
        for name,w in arms.items():
            policies[name].append(w)
        policies["constant"].append(arms[lock["fixed"]["chosen"]])
    changes={}
    for name,group in policies.items():
        net,choices=zip(*(evaluate(w) for w in group))
        assert list(net)==result["net_by_seed"][name]
        assert list(choices)==result["decisions"][name]
        assert all(r.count("s")==n-n//2 for r in choices)
        assert all(all_scores(rows,r)==k for r,k in zip(choices,net))
        assert sum(net)/len(net)==result["matched"][name]["net"]
        changes[name]=sum(net)
    for name,out in result["contrasts"].items():
        difference=changes["recursive"]-changes[name]
        assert abs(difference*100/(32*n)-out["per100"])<1e-6
    score_sums=Counter()
    for z in lock["runs"]:
        for start in z["anchors"]:
            for m,trial in start.items():
                score_sums[m]+=evaluate(trial["policy"])[0]
    for m,raw in score_sums.items():
        assert abs(raw/256-result["common"]["policies"][m]["net"])<1e-6
    for key,change in result["common"]["contrasts"].items():
        l,r=key.split("-vs-")
        assert abs((score_sums[l]-score_sums[r])*100/(256*n)-change["per100"])<1e-6
    return evaluate


def run_all():
    lock=inspection()
    data=get("results")
    for origin in ("live","s37","s4"):
        evaluate=confirm(read("transfer",origin),data["panels"][origin],lock)
        print("All fixed-budget and fresh-start effects reproduced for",origin)
        if origin=="live":
            curves=get("generations")
            paths=get("path-lock")
            for path in paths["entries"]:
                j=path["seed"]
                values=[sum(evaluate(w)[0] for w,score in branches) for branches in path["policies"]]
                for name,indices in path["paths"].items():
                    assert [values[h] for h in indices]==curves[name]["seed_steps"][j]["net"]
            print("All incumbent trajectories reproduced")
    for key,work in get("draws")["additional"].items():
        assert key in ("2","3")
        confirm(read("transfer",folder=DATA/"draws"/key),work["panel"],lock)
        print("All effects of the selected policy and optimizer reproduced for response pass",key)


if __name__=="__main__":
    if __import__("sys").argv[1:]==["--before-transfer"]:
        inspection()
    else:
        run_all()
