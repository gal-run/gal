"""Separate recount of M38 from issue receipts, with exploratory repeat and order diagnostics."""
from collections import Counter
from itertools import combinations
import json
from math import comb,prod
from pathlib import Path

DATA=Path(__file__).resolve().parents[1]/"data"
ARMS=("original","explicit","archive")


def rows(stem):
    return [json.loads(line) for line in (DATA/(stem+"-20261214.jsonl")).read_text().splitlines()]


def get(stem):
    return json.loads((DATA/(stem+"-20261214.json")).read_text())


def passes(answer,name):
    test=answer["checks"][name]
    assert test["binding"]==answer["candidate"]["binding"]
    n=test["regression"]+test["feature"]
    ok=bool(test["binding"]) and n>0 and test["exit"]==0 and test["outcomes"]==n*["passed"]
    assert ok==test["admitted"]
    return ok


def facts(first,revision):
    original=first["candidate"]["binding"]
    edit=revision["candidate"]["binding"]
    accepted=passes(revision,"gate")
    start=original if passes(first,"gate") else None
    delivery=edit if accepted else start
    score=0 if not delivery else 1 if passes(revision if accepted else first,"audit") else -1
    return dict(retain=int(revision["candidate"]["keep"]),same=int(edit==original),stable=int(start==delivery),
                withheld=int(not delivery),rejected=int(not accepted),net=score,pass_count=int(score==1),
                fail=int(score==-1))


def balance(blocks):
    """Post hoc reference. Hold response positions and the archive position fixed per issue."""
    law=Counter({0:1})
    ways=[]
    for block in blocks:
        assert len(block)==12
        local=Counter()
        for early in combinations(range(12),6):
            local[sum(d if i in early else -d for i,d in enumerate(block))]+=1
        combined=Counter()
        for x,n in law.items():
            for y,m in local.items():
                combined[x+y]+=n*m
        law=combined
        # At the maximum, every discordance must favor the same label.
        ways.append(comb(block.count(0),6-block.count(1)))
    discordant=sum(abs(x) for g in blocks for x in g)
    assert max(law)==discordant and min(law)==-discordant
    assert law[discordant]==law[-discordant]==prod(ways)
    assert sum(law.values())==comb(12,6)**3
    assert all(law[k]==law[-k] for k in law)
    return dict(max_gap=discordant,total=sum(law.values()),both_extremes=2*prod(ways),
                slots=[[b.count(1),b.count(-1),b.count(0)] for b in blocks])


def recount():
    original={x["task"]:x["arms"] for x in rows("transfer-live")}
    pin=get("representation-lock")["rows"]
    records=rows("presentation")
    assert len(original)==len(pin)==len(records)==len({x["task"] for x in records})==36
    examples=[]
    blocks=[[] for _ in ARMS]
    transitions=Counter()
    changed=[]
    for n,(row,lock) in enumerate(zip(records,pin,strict=True)):
        assert row["task"]==lock["task"]
        first=original[row["task"]]
        answers=row["reviews"]
        seq=lock["order"]
        assert sorted(seq)==sorted(ARMS)
        assert [answers[k]["index"] for k in seq]==list(range(n*3,n*3+3))
        assert first["start"]["candidate"]["binding"]==lock["binding"]
        assert first["review"]["prompt_digest"]==answers["original"]["prompt_digest"]
        assert all(answers[k]["prompt_digest"]==lock["prompts"][k] for k in seq)
        record={k:facts(first["start"],answers[k]) for k in ARMS}
        record["earlier"]=facts(first["start"],first["review"])
        record["repeat"]=answers["archive"]["prompt_digest"]==answers["explicit"]["prompt_digest"]
        record["original_first"]=seq.index("original")<seq.index("explicit")
        record["reply_match"]=first["review"]["response_digest"]==answers["original"]["response_digest"]
        examples.append(record)
        def delivered(k):
            item=answers[k]
            if passes(item,"gate"):
                return item["candidate"]["binding"]
            return lock["binding"] if passes(first["start"],"gate") else None
        left,right=record["original"],record["explicit"]
        transitions[left["retain"],right["retain"],right["same"],int(delivered("original")==delivered("explicit"))]+=1
        assert left["net"]==right["net"]
        if left["net"]!=record["archive"]["net"]:
            changed.append((row["task"],record["repeat"],right["net"],record["archive"]["net"]))
        earlier,later=[record[k]["retain"] for k in seq if k!="archive"]
        blocks[seq.index("archive")].append(earlier-later)
    assert transitions=={(1,1,1,1):18,(1,0,1,1):6,(1,0,0,0):5,(0,0,0,0):7}
    assert changed==[("mwaskom__seaborn-3069",True,1,-1)]
    summaries=get("presentation")["groups"]
    for key,group in [("all",examples),("repeat",[x for x in examples if x["repeat"]]),
                      ("different",[x for x in examples if not x["repeat"]])]:
        ref=summaries[key]
        assert ref["n"]==len(group)
        for k in ARMS:
            for field in group[0][k]:
                assert ref["totals"][k][field]==sum(x[k][field] for x in group)
        for comparison,cols in ref["contrasts"].items():
            left,right=comparison.split("-")
            for col,pair in cols.items():
                changes=[x[left][col]-x[right][col] for x in group]
                count=Counter((d>0)-(d<0) for d in changes)
                assert (pair["higher"],pair["lower"],pair["same"])==(count[1],count[-1],count[0])
                assert sum(changes)==pair["net"] and pair["n"]==len(group)
                assert abs(pair["per100"]-100*sum(changes)/len(group))<1e-10
    # Same original prompt on both occasions. Also split the newline comparison by display order.
    checks={}
    for key,cohort,left,right in [
        ("repeat_original",examples,"original","earlier"),
        ("original_first",[x for x in examples if x["original_first"]],"explicit","original"),
        ("explicit_first",[x for x in examples if not x["original_first"]],"explicit","original")]:
        assert len(cohort)==(36 if key=="repeat_original" else 18)
        d=[x[left]["retain"]-x[right]["retain"] for x in cohort]
        checks[key]=dict(n=len(cohort),higher=d.count(1),same=d.count(0),lower=d.count(-1),
                         net=sum(x[left]["net"]-x[right]["net"] for x in cohort))
    checks["same_reply"]=sum(x["reply_match"] for x in examples)
    checks["balance"]=balance(blocks)
    obs=summaries["all"]["contrasts"]["explicit-original"]["retain"]
    assert checks["balance"]["max_gap"]==abs(obs["net"])==11
    return checks


if __name__=="__main__":
    print("M38 verified from issue records",recount())
