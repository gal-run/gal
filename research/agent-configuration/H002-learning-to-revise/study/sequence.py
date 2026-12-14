"""Later research milestones and the ordering of panel requests. No inference or network."""
from pathlib import Path
import datetime as dt
import hashlib
import importlib.util
import json
import sys

spec=importlib.util.spec_from_file_location("chronology",Path(__file__).with_name("order.py"))
O=importlib.util.module_from_spec(spec)
spec.loader.exec_module(O)
FILE=O.ROOT/"data/later-order-20261214.json"
STAGES=[
    ("dff177f","Repeat panel implementation",["study/draws.py","study/test_draws.py"]),
    ("33e74f4","First chronology and second implementation",["study/recount.py","study/order.py",
          "data/order-20261214.json"]),
    ("0f66eb2","Sonnet 3.7 starts with original review evidence",["data/transfer-s37-20261214.jsonl",
          "data/replica-s37-20261214.json"]),
    ("270a652","Paired rendering intervention",["REPRESENTATION.md"]),
    ("cc341bb","Prompt commitments and collection procedure",["data/representation-lock-20261214.json",
          "study/representation.py"]),
    ("402aeab","Equivalence and delivery outcomes",["study/format_score.py","study/test_format.py"]),
    ("ea57783","Sonnet 4 starts with original review evidence",["data/transfer-s4-20261214.jsonl"]),
    ("c4faddf","Blocked response mixtures",["RECOMBINATION.md"]),
    ("fab8872","Mixture computation and enumeration checks",["study/recombine.py","study/test_recombine.py"]),
    ("93e4ca3","Analysis of the original five panels",["data/results-20261214.json",
          "data/retest-20261214.json","data/support-20261214.json","data/opportunity-20261214.json",
          "data/memory-20261214.json"]),
]


def relative():
    state=O.STAGES
    try:
        O.STAGES=STAGES
        return O.ledger()
    finally:
        O.STAGES=state


def files(records):
    times={}
    for p,(short,title,paths) in zip(records,STAGES,strict=True):
        assert p["commit"].startswith(short) and len(p["commit"])==40
        assert p["description"]==title and set(paths)==set(p["files"])
        for k,v in p["files"].items():
            assert hashlib.sha256((O.ROOT/k).read_bytes()).hexdigest()==v
        times[short]=dt.datetime.fromisoformat(p["time"])
    assert sorted(times.values())==list(times.values())
    assert O.observations("transfer")[0]<times["dff177f"]<O.observations("transfer")[-1]
    return times


def times(name):
    seq=[]
    for row in (O.ROOT/"data"/(name+"-20261214.jsonl")).read_text().splitlines():
        obj=json.loads(row)
        for x in obj.get("arms",obj.get("reviews")).values():
            if x["client"]=="codex":
                seq.append(dt.datetime.fromisoformat(x["started"]))
    assert seq and len(seq)==len(set(seq))
    return sorted(seq)


def check(t):
    panels=["fit-live","select-live","transfer-live","transfer-s37","transfer-s4",
            "draws/2/transfer-live","draws/3/transfer-live","presentation"]
    groups=list(map(times,panels))
    assert list(map(len,groups))==[160,64,144,87,90,144,144,108]
    assert all(a[-1]<b[0] for a,b in zip(groups,groups[1:]))
    early={p["commit"][:7]:dt.datetime.fromisoformat(p["time"]) for p in json.loads(O.FILE.read_text())}
    assert early["2b2edf0"]<=t["dff177f"]<groups[3][0]
    assert groups[3][-1]<t["0f66eb2"]<t["270a652"]
    assert groups[4][0]<t["270a652"]<t["cc341bb"]<t["402aeab"]<groups[4][-1]
    assert groups[4][-1]<t["ea57783"]<t["c4faddf"]
    assert groups[5][0]<t["c4faddf"]<t["fab8872"]<t["93e4ca3"]<groups[5][-1]
    assert t["cc341bb"]<groups[-1][0]
    print("Verified the order of",sum(map(len,groups)),"call starts in",len(panels),"panels")


if __name__=="__main__":
    if sys.argv[1:]==["--create"]:
        data=relative()
        files(data)
        with FILE.open("x") as f:
            print(json.dumps(data,sort_keys=True,indent=2),file=f)
    record=json.loads(FILE.read_text())
    stamps=files(record)
    print("Verified",sum(len(r["files"]) for r in record),"file commitments at",len(stamps),"additional milestones")
    if sys.argv[1:]==["--git"]:
        assert record==relative()
        assert O.git("merge-base","--is-ancestor",record[-1]["commit"],"HEAD")==b""
        print("Verified later historical contents in Git")
    if sys.argv[1:]!=["--create"]:
        check(stamps)
