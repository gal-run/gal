"""Reconstruct the call ledger and the token-constrained routes separately from study/readout.py."""
from collections import Counter
import importlib.util
import json
from pathlib import Path
import sys

spec=importlib.util.spec_from_file_location("recount",Path(__file__).with_name("recount.py"))
C=importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)


def plan():
    config=C.get("frozen")
    for seed in config["runs"]:
        rules={k:v["policy"] for k,v in seed["chosen"].items()}
        rules.update({q["arm"]:q["policy"] for q in config["fixed"]["all"]})
        rules["constant"]=rules[config["fixed"]["chosen"]]
        yield rules


def millis(seconds):
    assert abs(1000*seconds-round(1000*seconds))<1e-6
    return round(1000*seconds)


def tokens(a):
    if a["client"]=="archive":
        assert a["usage"] is None
        return 0
    u=a["usage"]
    return u["input_tokens"]+u["output_tokens"]


def account(row,arm):
    start=row["arms"]["start"]
    request=row["arms"][arm]
    checks=[start["checks"]["gate"]]
    calls=[start]
    if arm!="start":
        calls.append(request)
        if arm=="probe":
            checks.append(start["checks"]["probe"])
        if request["candidate"]["binding"]!=start["candidate"]["binding"]:
            checks.append(request["checks"]["gate"])
    receipt=Counter(tokens=sum(map(tokens,calls)),check_ms=sum(millis(x["seconds"]) for x in checks),
                    revised=int(arm!="start"))
    for a in calls:
        if a["client"]=="archive":
            continue
        assert a["client"]=="codex"
        u=a["usage"]
        receipt.update(calls=1,input=u["input_tokens"],output=u["output_tokens"],
                       cached=u["cached_input_tokens"],model_ms=millis(a["seconds"]))
    assert receipt["tokens"]==receipt["input"]+receipt["output"]
    delivered=next((x for x in (request,start) if C.valid(x["checks"]["gate"])),None)
    strict=next((x for x in (request,start) if C.valid(x["checks"]["gate"]) and C.valid(x["checks"]["probe"])),None)
    score=lambda x:0 if x is None else 2*int(C.valid(x["checks"]["audit"]))-1
    receipt.update(net=score(delivered),new_net=score(strict),
                   strict_net=1 if score(delivered)==1 and C.valid(delivered["checks"]["probe"]) else -abs(score(delivered)))
    return receipt


def order(w,view):
    def rates(j):
        x,tie,_=view[j]
        values=[sum(w[i+16*b] for i in range(16) if x[i]) for b in range(3)]
        best=max(values)
        return -best,tie,j,C.ACTIONS[values.index(best)]
    return [(j,k) for _,_,j,k in sorted(map(rates,range(len(view))))[:len(view)//2]]


def verify(name,source,path,panel):
    rows=[json.loads(s) for s in (path/("transfer-"+source+"-20261214.jsonl")).read_text().splitlines()]
    assert panel["order"]==[r["task"] for r in rows]
    view=C.read("transfer",source,path)
    charges=[{k:account(r,k) for k in r["arms"]} for r in rows]
    for page,(_,_,score) in zip(charges,view,strict=True):
        assert all(v["net"]==score[k] for k,v in page.items())
    rank=[{key:order(w,view) for key,w in seed.items()} for seed in plan()]
    price={(i,k):tokens(a) for i,row in enumerate(rows) for k,a in row["arms"].items() if k!="start"}
    budget=min(sum(price[x] for x in route) for seed in rank for route in seed.values())
    assert budget==panel["caps"]["cap"]
    checked=0
    for key in panel["matched"]:
        for capped in (False,True):
            totals=Counter()
            expenses=[]
            for seed,offers in enumerate(rank):
                spent=0
                positions=["start"]*len(rows)
                for pair in offers[key]:
                    if capped and spent+price[pair]>budget:
                        break
                    spent+=price[pair]
                    positions[pair[0]]=pair[1]
                expenses.append(spent)
                if not capped:
                    assert "".join(a[0] for a in positions)==panel["decisions"][key][seed]
                assert len(positions)-positions.count("start")<=len(rows)//2
                for page,k in zip(charges,positions,strict=True):
                    totals.update(page[k])
                checked+=1
            summary=(panel["caps"]["policies"] if capped else panel["matched"])[key]
            if capped:
                assert (min(expenses),max(expenses))==(summary["minimum"],summary["maximum"])
                assert sum(expenses)==summary["mean_revision_tokens"]*len(rank)
            for k,total in totals.items():
                assert total==summary[k]*len(rank),(name,key,k,total,summary[k])
    print(name,checked,"routes at both budgets,",budget,"review tokens")
    return checked


def main():
    report=C.get("results")
    checks=sum(verify(k,k,C.DATA,panel) for k,panel in report["panels"].items())
    if sys.argv[1:]==["--primary"]:
        assert checks==1728
        return
    for tag in ("2","3"):
        panel=C.get("draws")["additional"][tag]["panel"]
        checks+=verify(tag,"live",C.DATA/"draws"/tag,panel)
    assert checks==2880
    print("Verified",checks,"route totals including both budget rules and changed admission criteria")


if __name__=="__main__":
    main()
