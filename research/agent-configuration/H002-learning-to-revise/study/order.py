"""Verify local sequencing of immutable inputs using the record or a full Git checkout."""
from pathlib import Path
import datetime as dt
import hashlib
import json
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
FILE=ROOT/"data/order-20261214.json"
PREFIX="research/agent-configuration/H002-learning-to-revise/"
STAGES=[
    ("4b5daad","Protocol, case controls and collection",["PROTOCOL.md","data/frame-20261214.json",
        "data/controls-20261214.json","study/collect.py","study/history.py","study/source.py",
        "study/tasks.py","study/inside.py","study/runner.py"]),
    ("517c47f","Proposal evaluation and policy search",["study/score.py","study/table.py",
        "study/router.py","study/freeze.py","formal/Choice.lean"]),
    ("2d69ed5","Wider controls",["data/extended-controls-20261214.json","study/broader.py"]),
    ("7b41382","Paired contrasts and reports",["study/readout.py","study/report.py"]),
    ("06e2b92","Path diagnostic",["ADDITIONAL-CHECKS.md","study/generations.py"]),
    ("659f94b","Fitting data and schedule counts",["data/fit-live-20261214.jsonl",
        "study/opportunity.py","study/support.py"]),
    ("be428a3","Selection, program trace, evaluation policies and paths",[
        "data/select-live-20261214.jsonl","data/frozen-20261214.json","data/search-20261214.jsonl",
        "data/path-lock-20261214.json","data/mechanism-20261214.json"]),
    ("d096c77","Offer-specific diagnostic",["LIMITS.md","formal/Offered.lean","study/identity.py"]),
    ("e7c7990","Edit history",["EDIT-HISTORY.md","data/memory-lock-20261214.jsonl","study/memory.py"]),
    ("2b2edf0","Repeated responses",["REPEATED-RESPONSES.md"]),
    ("47665d3","Sensitivity to audit labels",["AUDIT-SENSITIVITY.md"]),
    ("a5af2eb","Label sensitivity calculation",["study/sensitivity.py"]),
    ("77928ce","Label proof",["formal/Labels.lean"]),
    ("2a1a3da","First transfer results",["data/transfer-live-20261214.jsonl","data/generations-20261214.json"]),
]


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)


def ledger():
    records=[]
    for rev,title,names in STAGES:
        full=git("rev-parse",rev+"^{commit}").decode().strip()
        assert full.startswith(rev)
        if records:
            assert git("merge-base","--is-ancestor",records[-1]["commit"],full)==b""
        checks={}
        for name in names:
            original=git("show",full+":"+PREFIX+name)
            assert original==(ROOT/name).read_bytes(),name
            checks[name]=hashlib.sha256(original).hexdigest()
        stamp=git("show","-s","--format=%cI",full).decode().strip()
        records.append(dict(commit=full,description=title,time=stamp,files=checks))
    return records


def observations(phase):
    return sorted(dt.datetime.fromisoformat(item["started"]) for row in
        (ROOT/"data"/(phase+"-live-20261214.jsonl")).read_text().splitlines()
        for item in json.loads(row)["arms"].values())


def check(records):
    times={}
    for entry,(rev,title,names) in zip(records,STAGES,strict=True):
        assert entry["commit"].startswith(rev) and len(entry["commit"])==40
        assert entry["description"]==title and set(entry["files"])==set(names)
        times[rev]=dt.datetime.fromisoformat(entry["time"])
        for f,d in entry["files"].items():
            assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==d
    assert list(times.values())==sorted(times.values())
    f,d,t=map(observations,("fit","select","transfer"))
    assert (len(f),len(d),len(t))==(160,64,144)
    assert times["4b5daad"]<f[0]<times["06e2b92"]<f[-1]<=d[0]
    assert f[-1]<times["659f94b"]<d[-1]<times["be428a3"]<t[0]
    assert t[0]<times["d096c77"]<times["77928ce"]<t[-1]<times["2a1a3da"]
    print("Verified",sum(len(x["files"]) for x in records),"file commitments at",len(records),"local checkpoints")


if __name__=="__main__":
    if sys.argv[1:]==["--create"]:
        new=ledger()
        check(new)
        with FILE.open("x") as f:
            print(json.dumps(new,indent=2,sort_keys=True),file=f)
    data=json.loads(FILE.read_text())
    check(data)
    if sys.argv[1:]==["--git"]:
        assert ledger()==data
        assert git("merge-base","--is-ancestor",data[-1]["commit"],"HEAD")==b""
        print("Verified historical contents in Git")
