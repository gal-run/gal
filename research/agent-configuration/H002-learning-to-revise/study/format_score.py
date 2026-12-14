"""Offline scoring and paired comparisons for alternative presentations of identical edits."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
from pathlib import Path
import statistics
import sys

spec=importlib.util.spec_from_file_location("representation",Path(__file__).with_name("representation.py"))
P=importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
L,T,F,C,V=P.L,P.T,P.F,P.C,P.VARIANTS
ROWS=T.DATA/"presentation-20261214.jsonl"
SUMMARY=T.DATA/"presentation-20261214.json"
TESTS=("gate","probe","audit")


def run_case(j,case,cache,rt,panel,root):
    row,entry=case
    r,t,groups,first,encoded,prompts=P.obtain(cache,panel,row)
    assert P.digest(encoded)==entry["encoded"] and P.digest(prompts)==entry["prompts"]
    # Run every distinct review result once per issue, even when it repeats the first proposal.
    seen={}
    output={}
    for column,v in enumerate(entry["order"]):
        index=j*3+column
        folder=root/"codex"/f"{index:04d}"
        raw=T.load(folder/"record.json")
        assert raw["task"]==row["task"] and raw["index"]==index and raw["variant"]==v
        assert all(raw[k]==x for k,x in T.load(folder/"reply.json").items())
        assert F.sha(raw["answer"].encode())==raw["response_digest"]
        assert raw["prompt_digest"]==entry["prompts"][v]
        original=T.candidate(encoded[v],t)
        assert original["binding"]==first["binding"] and original["patch"]==first["patch"]
        follow=T.candidate(raw["answer"],t,original)
        token=follow["binding"] or follow["code"]
        reused=token in seen
        if not reused:
            seen[token]={stage:T.grade(r,cache,rt,groups[stage],follow)[0] for stage in TESTS}
        info={k:x for k,x in follow.items() if k!="patch"}
        output[v]=dict({k:raw[k] for k in L.S.PUBLIC},candidate=info,checks=seen[token],reused=reused)
    return dict(task=row["task"],reviews=output)


def batch(cache,rt,panel,root,dest,lo,hi,workers):
    P.inspect(T.load(P.PIN))
    rows=[(row,entry) for (row,_),entry in zip(P.sample(),T.load(P.PIN)["rows"],strict=True)]
    assert len(rows)==36
    assert len(list((root/"codex").glob("*/record.json")))==108
    assert not any((root/"codex"/k).exists() for k in ("STOP","inflight"))
    dest.mkdir(parents=True,exist_ok=True)
    def one(j):
        task=rows[j][0]["task"]
        target=dest/(task+".json")
        if not target.exists():
            trial=run_case(j,rows[j],cache,rt,panel,root)
            T.write(target.with_suffix(".tmp"),trial)
            target.with_suffix(".tmp").replace(target)
        return task
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for name in pool.map(one,range(lo,min(hi,len(rows)))):
            print(name,flush=True)


def clean(x):
    return {a:{k:v for k,v in t.items() if k!="seconds"} for a,t in x.items()}


def compact(rows):
    return [[r["task"],v,clean(x["checks"])] for r in rows for v,x in sorted(r["reviews"].items())
            if not x["reused"] and x["candidate"]["binding"]]


def verify(rows):
    frame={r["task"]:r for r in T.load(L.B.MANIFEST)["rows"]}
    tasks={r["task"]:r for r in rows}
    assert len(tasks)==len(rows)==36
    jobs=P.inspect(T.load(P.PIN))
    assert [r["task"] for r in rows]==[v[0]["task"] for v in jobs[::3]]
    for j,(base,entry,v) in enumerate(jobs):
        task=base["task"]
        item=tasks[task]["reviews"]
        assert set(item)==set(V)
        x=item[v]
        assert set(x)==L.S.PUBLIC|{"candidate","checks","reused"}
        assert x["client"]=="codex" and x["requested"]==C.E.MODELS["codex"]
        assert x["index"]==j and x["status"]=="ok" and x["arm"]=="review"
        assert x["exit"]==x["tool_events"]==0 and x["unchanged"] is True
        assert x["seconds"]>0 and x["usage"]["output_tokens"]>0
        assert all(type(m)==int and m>=0 for m in x["usage"].values())
        assert len(x["response_digest"])==64 and x["prompt_digest"]==entry["prompts"][v]
        candidate=x["candidate"]
        assert not candidate["keep"] or candidate["binding"]==entry["binding"]
        assert set(x["checks"])==set(TESTS)
        for a in TESTS:
            L.public_receipt(candidate,frame[task]["tests"][a],x["checks"][a])
        if candidate["binding"]==entry["binding"]:
            assert clean(x["checks"])==clean(base["arms"]["start"]["checks"])
        if j%3==0:
            memo={}
        token=candidate["binding"] or candidate["code"]
        assert x["reused"]==(token in memo)
        assert x["checks"]==memo.setdefault(token,x["checks"])


def facts(first,x):
    trial=dict(arms=dict(start=first,review=x))
    delivery=L.delivered(trial,"review")
    prior=L.delivered(trial,"start")
    before=L.utility(trial,"start")
    after=L.utility(trial,"review")
    identity=lambda a:None if a is None else a["candidate"]["binding"]
    return dict(retain=int(x["candidate"]["keep"]),same=int(identity(first)==identity(x)),
                stable=int(identity(delivery)==identity(prior)),rejected=int(not L.ok(x,"gate")),
                invalid=int(x["candidate"]["code"]!="valid"),withheld=int(delivery is None),
                pass_count=int(after==1),fail=int(after==-1),net=after,change=after-before,
                incomplete=int(L.classify(delivery)=="unresolved"),**L.cost(x))


def pair(group,a,b,key):
    delta=[x[a][key]-x[b][key] for x in group]
    return dict(n=len(group),net=sum(delta),higher=sum(d>0 for d in delta),same=delta.count(0),
                lower=sum(d<0 for d in delta),per100=100*sum(delta)/len(delta))


def analysis(rows):
    verify(rows)
    pin=T.load(P.PIN)
    draws=[]
    for row,(base,order),meta in zip(rows,P.sample(),pin["rows"],strict=True):
        obs={v:facts(base["arms"]["start"],row["reviews"][v]) for v in V}
        obs["same_prompt"]=meta["prompts"]["explicit"]==meta["prompts"]["archive"]
        draws.append(obs)
    effects={}
    for label,group in (("all",draws),("repeat",[x for x in draws if x["same_prompt"]]),
                        ("different",[x for x in draws if not x["same_prompt"]])):
        results={}
        for v in V:
            result=Counter()
            for x in group:
                result.update(x[v])
            assert result["calls"]==result["pass_count"]+result["fail"]+result["withheld"]==len(group)
            assert result["retain"]<=result["same"]<=result["stable"]
            results[v]=dict(result)
        comparisons={}
        for a,b in (("explicit","original"),("archive","original"),("archive","explicit")):
            comparisons[a+"-"+b]={k:pair(group,a,b,k) for k in ("retain","same","stable","net","rejected")}
        effects[label]=dict(n=len(group),totals=results,contrasts=comparisons)
    calls=[x for r in rows for x in r["reviews"].values()]
    times=sorted(x["seconds"] for x in calls)
    price=Counter()
    for t in calls:
        price.update(L.cost(t))
    cost=dict(price,median=statistics.median(times),p95=statistics.quantiles(times,method="inclusive",n=100)[94])
    ledger=compact(rows)
    return dict(groups=effects,cost=cost,collector=F.sha((P.HERE/"representation.py").read_bytes()),
                inputs=F.sha(P.PIN.read_bytes()),first=min(v["started"] for v in calls),
                last=max(v["started"] for v in calls),groups_rerun=len(ledger)*3,proposals=len(ledger),
                outcomes=sum(len(y["outcomes"]) for _,_,v in ledger for y in v.values()),digest=T.digest(ledger))


def export(src,replica,client):
    cfg=T.load(client/"codex/meta.json")
    m=L.verify_meta("transfer")
    assert cfg==dict(command=m["command"],base=m["collector"],version=m["version"],
                     lock=F.sha(P.PIN.read_bytes()),collector=F.sha((P.HERE/"representation.py").read_bytes()))
    rows=[[T.load(folder/(r["task"]+".json")) for r,_ in P.sample()] for folder in (src,replica)]
    for r in rows:
        verify(r)
    first,second=rows
    for a,b in zip(first,second,strict=True):
        for v in V:
            left,right=a["reviews"][v],b["reviews"][v]
            assert all(left[k]==right[k] for k in left if k!="checks")
            assert clean(left["checks"])==clean(right["checks"])
    result=analysis(first)
    result.update(replica=T.digest(compact(second)),version=cfg["version"])
    assert result["replica"]==result["digest"]
    content="".join(T.canonical(x)+"\n" for x in first)
    if not ROWS.exists():
        with ROWS.open("x") as f:
            f.write(content)
    assert ROWS.read_text()==content
    if not SUMMARY.exists():
        T.write(SUMMARY,result)
    assert T.load(SUMMARY)==result


def replay():
    result=analysis([json.loads(x) for x in ROWS.read_text().splitlines()])
    assert T.load(SUMMARY)==dict(result,replica=result["digest"],version=L.verify_meta("transfer")["version"])
    print("M38",result["cost"]["calls"],"reviews,",result["outcomes"],"rerun outcomes")
    print("Explicit vs original",result["groups"]["all"]["contrasts"]["explicit-original"]["retain"])


if __name__=="__main__":
    if sys.argv[1:]==[]:
        replay()
    elif sys.argv[1]=="batch":
        batch(*(Path(p) for p in sys.argv[2:7]),*map(int,sys.argv[7:10]))
    elif sys.argv[1]=="export":
        export(*map(Path,sys.argv[2:5]))
        replay()
    else:
        raise SystemExit("expected batch, export or no arguments")
