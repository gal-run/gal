"""M38. Hold candidate bytes fixed and intervene on the rendering in a plain review prompt."""
from collections import Counter
import importlib.util
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("table",HERE/"table.py")
L=importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
T,C,F,H=L.T,L.C,L.F,L.B.H
PIN=T.DATA/"representation-lock-20261214.json"
VARIANTS=("original","explicit","archive")


def inputs(answer,task):
    first=T.candidate(answer,task)
    if first["code"]!="valid" or not first["patch"]:
        raise ValueError("invalid original")
    ops=json.loads(answer)
    assert answer==T.canonical(ops)
    explicit=T.canonical([[a,b,c,s+("\n" if s and not s.endswith("\n") else "")] for a,b,c,s in ops])
    ranges=[]
    for alias,(name,lines) in task["modules"].items():
        if name in first["patch"]:
            target=first["patch"][name].splitlines(keepends=True)
            ranges.extend(H.ranges(alias,lines,target))
    values={"original":answer,"explicit":explicit,"archive":T.canonical(ranges)}
    prompts={}
    for name,encoded in values.items():
        cand=T.candidate(encoded,task)
        if cand["binding"]!=first["binding"] or cand["patch"]!=first["patch"] or len(encoded)>16000:
            raise ValueError("representation mismatch")
        prompts[name]=T.request(task,"review",encoded,{})
    return first,values,prompts


def sample():
    data=L.read("transfer")
    data.sort(key=lambda x:F.order("presentation/"+x["task"]))
    for i,row in enumerate(data):
        yield row,list(itertools.permutations(VARIANTS))[i%6]


def obtain(cache,panel,row):
    task=row["task"]
    metadata=row["arms"]["start"]
    e=next(x for x in T.load(L.B.MANIFEST)["rows"] if x["task"]==task)
    r,t,g=C.materialize(cache,e)
    raw=T.load(panel/"codex/transfer-live"/f"{metadata['index']:04d}"/"record.json")
    assert raw["task"]==task and F.sha(raw["answer"].encode())==metadata["response_digest"]
    first,values,prompts=inputs(raw["answer"],t)
    assert first["binding"]==metadata["candidate"]["binding"]
    assert F.sha(prompts["original"].encode())==row["arms"]["review"]["prompt_digest"]
    return r,t,g,first,values,prompts


def digest(prompts):
    return {k:F.sha(v.encode()) for k,v in prompts.items()}


def plan(cache,panel):
    rows=[]
    for x,order in sample():
        _,t,_,first,values,prompts=obtain(cache,panel,x)
        rows.append(dict(task=t["task"],order=list(order),binding=first["binding"],
                         encoded=digest(values),prompts=digest(prompts)))
    return dict(data=L.verify_meta("transfer")["table"],rows=rows)


def inspect(state):
    assert state["data"]==L.verify_meta("transfer")["table"]
    pairs=[]
    for (row,order),entry in zip(sample(),state["rows"],strict=True):
        assert row["task"]==entry["task"] and list(order)==entry["order"]
        assert entry["binding"]==row["arms"]["start"]["candidate"]["binding"]
        assert entry["encoded"]["original"]==row["arms"]["start"]["response_digest"]
        assert entry["prompts"]["original"]==row["arms"]["review"]["prompt_digest"]
        for field in ("encoded","prompts"):
            seq=entry[field]
            assert sorted(seq)==sorted(order) and all(len(x)==64 for x in seq.values())
            assert seq["original"] not in (seq["explicit"],seq["archive"])
        assert (entry["prompts"]["explicit"]==entry["prompts"]["archive"])==(
                entry["encoded"]["explicit"]==entry["encoded"]["archive"])
        for mode in order:
            pairs.append((row,entry,mode))
    assert len(pairs)==108
    assert sum(x["prompts"]["explicit"]==x["prompts"]["archive"] for x in state["rows"])==19
    assert Counter(tuple(x["order"]) for x in state["rows"])=={order:6 for order in itertools.permutations(VARIANTS)}
    return pairs


def collect(cache,panel,root):
    """One fixed trial per invocation. Refuse interrupted or failed prefixes."""
    os.umask(0o077)
    jobs=inspect(T.load(PIN))
    folder=root/"codex"
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    stop,mark=folder/"STOP",folder/"inflight"
    if any((d/"codex"/m).exists() for d in (panel,root) for m in ("STOP","inflight")):
        raise ValueError("previous client stop or interruption")
    cfg=dict(lock=F.sha(PIN.read_bytes()),command=T.digest(C.E.command("codex")),
             collector=F.sha(Path(__file__).read_bytes()),base=F.sha((HERE/"collect.py").read_bytes()))
    ref=L.verify_meta("transfer")
    assert cfg["command"]==ref["command"] and cfg["base"]==ref["collector"]
    if not (folder/"meta.json").is_file():
        version=subprocess.check_output(["codex","--version"],env=C.E.ENV,text=True,timeout=15).strip()
        assert version==ref["version"]
        C.write(folder/"meta.json",dict(cfg,version=version))
    assert T.load(folder/"meta.json")==dict(cfg,version=ref["version"])
    for i,(row,entry,variant) in enumerate(jobs):
        dst=folder/f"{i:04d}"
        if (dst/"record.json").exists():
            v=T.load(dst/"record.json")
            assert (v["index"],v["task"],v["variant"],v["status"])==(i,row["task"],variant,"ok")
            continue
        if dst.exists() or (folder/f"{i+1:04d}").exists():
            raise ValueError("unverified prefix")
        _,t,_,_,values,prompts=obtain(cache,panel,row)
        assert digest(values)==entry["encoded"] and digest(prompts)==entry["prompts"]
        C.write(mark,dict(position=i,task=t["task"],mode=variant,time=C.now()))
        dst.mkdir()
        rec=C.invoke(t,prompts[variant],"codex",dst)
        rec.update(task=t["task"],variant=variant,index=i,arm="review")
        if rec["status"]!="ok":
            C.write(stop,dict(position=i,task=t["task"],status=rec["status"],time=C.now()))
            raise SystemExit("stopped on "+rec["status"])
        assert rec["prompt_digest"]==entry["prompts"][variant]
        C.write(dst/"record.json",rec)
        mark.unlink()
        print("rendering",i+1,len(jobs),variant,rec["status"],rec["seconds"],flush=True)
        return
    print("complete rendering",len(jobs))


if __name__=="__main__":
    if sys.argv[1:]==["verify"]:
        print("Planned reviews",len(inspect(T.load(PIN))))
    elif sys.argv[1]=="plan":
        state=plan(*map(Path,sys.argv[2:4]))
        inspect(state)
        if sys.argv[4:]==["--create"]:
            if PIN.exists():
                raise FileExistsError(PIN.name)
            T.write(PIN,state)
        assert state==T.load(PIN)
        print("Verified 36 byte-identical triples",F.sha(PIN.read_bytes()))
    elif len(sys.argv)==6 and sys.argv[1]=="one" and sys.argv[-1]=="--live":
        collect(*map(Path,sys.argv[2:5]))
    else:
        raise SystemExit("expected verify, plan or one")
