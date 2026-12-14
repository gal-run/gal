"""Post-analysis inspection of specific failures. Store no upstream text, source edits or traces."""
from pathlib import Path
import importlib.util
import sys

spec=importlib.util.spec_from_file_location("table",Path(__file__).with_name("table.py"))
L=importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
T,C = L.T,L.C
FILE = T.DATA/"cases-20261214.json"
# Labels for the three discrepant behaviors discussed in the text. Separate from the primary estimator.
CASES = (
    ("transfer","mwaskom__seaborn-3069","review","audit",0,"test_nominal_y_axis_tweaks",
     "(2.1, -1.0) == (-1, 2.1)",dict(observed=[2.1,-1.0],expected=[-1,2.1],quantity="explicit y limits")),
    ("transfer","pydata__xarray-6992","gate","probe",1,"test_reset_index_drop_dims",
     "1 == 0",dict(observed=1,expected=0,quantity="remaining dimensions")),
    ("fit","django__django-16263","probe","probe",0,"test_unused_aliased_aggregate_pruned",
     "2 != 1",dict(observed=2,expected=1,quantity="query SELECT occurrences")),
)


def cases(replay=None):
    frame={r["task"]:r for r in T.load(L.B.MANIFEST)["rows"]}
    out=[]
    for phase,task,arm,stage,index,function,fingerprint,measurement in CASES:
        row=next(x for x in L.read(phase) if x["task"]==task)
        start=row["arms"]["start"]
        a=row["arms"][arm]
        receipt=a["checks"][stage]
        assert L.ok(a,"gate") and not L.ok(a,stage)
        assert receipt["outcomes"][index]=="failed" and index<receipt["feature"]
        if stage=="probe":
            assert L.ok(a,"audit")
        if replay is not None:
            panel,cache,rt=replay
            def source(record):
                raw=panel/"codex"/(phase+"-live")/f"{record['index']:04d}"/"reply.json"
                ans=T.load(raw)["answer"]
                assert L.F.sha(ans.encode())==record["response_digest"]
                return ans
            r,t,groups=C.materialize(cache,frame[task])
            candidate=T.candidate(source(a),t,T.candidate(source(start),t))
            assert candidate["binding"]==a["candidate"]["binding"]
            assert groups[stage][0][index].endswith(function)
            new,feedback=T.grade(r,cache,rt,groups[stage],candidate)
            assert all(v==new[k] for k,v in receipt.items() if k!="seconds")
            detail=feedback["tests"][index]
            assert function in detail["test"] and fingerprint in detail["detail"]
        out.append(dict(task=task,arm=arm,group=stage,case_index=index,label=function,
                        binding=receipt["binding"],group_digest=receipt["checks"],measurement=measurement))
    return out


if __name__=="__main__":
    if sys.argv[1:]:
        assert sys.argv[1]=="--replay" and len(sys.argv)==5
        evidence=cases(tuple(map(Path,sys.argv[2:])))
        if not FILE.exists():
            T.write(FILE,evidence)
    assert T.load(FILE)==cases()
    print("Three selected failure descriptions matched to the original receipts")
