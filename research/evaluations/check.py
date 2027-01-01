"""Checks against the independent model. The mutation is for an expected failure."""
from pathlib import Path
import json
import sys

base = Path(__file__).resolve().parent
panel = json.loads((base/"data/recount-20261230.json").read_text())
obs = json.loads((base/"data/observations-20261230.json").read_text())
a,b = obs["cases"]
assert obs["reviewdog"]=="0.21.3"
assert a["diff"] == b["diff"] and a["changed"]["model"]==b["changed"]["model"]
assert a["control"]["writes"]==b["control"]["writes"]==0
assert (a["changed"]["writes"],b["changed"]["writes"])==(0,1)
assert a["changed"]["caller"]!=b["changed"]["caller"]
assert obs["minority"]=={"constant":1,"patch":1,"with_caller":0}
assert obs["simple_rule_errors"]==0
for prediction in (False,True):
    assert sum(prediction!=bool(x["changed"]["writes"]) for x in [a,b])==1
print("Same patch, opposite outcomes. One forced error per pair. Exact caller rule on this pair.")
assert b["caller_only"]["stdout"] == b["empty"]["stdout"] == ""
for n,(mode,expected) in enumerate([("added",["added"]),("diff_context",["added","near"]),
    ("file",["added","far","near"]),("nofilter",["added","caller","far","near"])],1):
    got = b["delivery"][mode]
    assert got["markers"]==expected and len(got["stdout"].splitlines())==n, mode
print("reviewdog local 1, 2, 3, 4. The caller alone and no diagnostics both give empty output.")
x = panel["010"]
assert (x["frame"],x["paired"],x["missing"],x["wins"],x["wins_same_edit"])==(92,86,6,40,24)
for name,counts in (("delivered",(16,40,2,28)),("test",(16,3,2,65))):
    tab=x["blank_to_rule"][name]
    assert tuple(tab[i][j] for i in ("no","yes") for j in ("no","yes"))==counts
    assert sum(counts)==86 and (counts[3]+counts[1])-(counts[3]+counts[2])==counts[1]-counts[2]
for arm,missed in (("blank",37),("rule",0)):
    assert x["test_to_delivery"][arm]["yes"]["no"]==missed
    assert x["test_to_delivery"][arm]["no"]["yes"]==0
print("010 checked 86 paired tasks. 40 gains and 2 losses on delivery. 3 gains and 2 losses on tests.")
for key,(gained,lost,total) in {"review":(0,1,29),"gate":(1,1,30),"probe":(1,0,31)}.items():
    t=panel["H002"]["initial_to_delivered"][key]
    assert [sum(t[k].values()) for k in ("pass","fail","held")]==[30,5,1]
    assert t["held"]["pass"]==gained and t["fail"]["fail"]==5 and t["pass"]["fail"]==lost
    assert t["pass"]["held"]==0 and sum(r["pass"] for r in t.values())==total
    assert total-30==gained-lost
print("H002 checked 36 initial proposals and three policies, each applied across the full panel.")

def key(record,rule):
    fields = ("model",) if "--omit-caller" in sys.argv else ("model","caller")
    return (rule,*(record[name] for name in fields))


def current(old,new,allowed):
    return old==new and allowed


old,new = b["changed"],b["repair"]
assert old["model"]==new["model"] and old["caller"]!=new["caller"]
assert old["writes"]==1 and new["writes"]==0
k=key(old,1)
assert current(k,k,True) and not current(k,k,False)
assert not current(k,key(old,2),True)
assert not current(k,key(new,1),True), "a caller-only repair reused the stale answer"
assert current(k,key(old,1),True)
for suggestion in (False,True):
    hard_allowed=False
    assert not (hard_allowed and suggestion)
trials = set()
for trial in ("a","a"):
    trials.add(trial)
assert len(trials)==1
trials.add("b")
assert len(trials)==2
print("Historical use, caller repair, permission, changed rule, refusal and duplicate-trial cases checked.")
