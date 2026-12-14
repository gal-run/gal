"""Replay the extra regression groups from a second installation. Ignore only elapsed seconds."""
from pathlib import Path
import importlib.util
import sys

spec=importlib.util.spec_from_file_location("draws",Path(__file__).with_name("draws.py"))
D=importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)
T=D.T


def clean(data):
    return {k:{b:{q:v for q,v in x.items() if q!="seconds"} for b,x in rows.items()} for k,rows in data.items()}


def replay(index,origin,root=None):
    reader=D.reader(index)
    source=reader.T.DATA/("extended-"+origin+"-20261214.json")
    dest=reader.T.DATA/("replica-"+origin+"-20261214.json")
    observed=T.load(source)
    reader.X.verify(observed,reader.L.read("transfer",origin))
    control=clean(observed)
    if root:
        fresh={k:T.load(root/origin/(k+".json")) for k in control}
        reader.X.verify(fresh,reader.L.read("transfer",origin))
        normalized=clean(fresh)
        assert normalized==control
        record=dict(panel=origin,draw=index,original=T.digest(control),replica=T.digest(normalized),
                    groups=sum(map(len,normalized.values())),
                    observations=sum(len(x["outcomes"]) for r in normalized.values() for x in r.values()))
        if not dest.exists():
            T.write(dest,record)
        assert record==T.load(dest)
    check=T.load(dest)
    assert check["original"]==T.digest(control)==check["replica"]
    assert (check["panel"],check["draw"])==(origin,index)
    assert check["groups"]==sum(map(len,control.values()))
    assert check["observations"]==sum(len(x["outcomes"]) for r in control.values() for x in r.values())
    print(index,origin,check["groups"],check["observations"])


if __name__=="__main__":
    if len(sys.argv)>1:
        replay(int(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
    else:
        for v in D.Z.PANELS:
            replay(1,v)
        for n in (2,3):
            replay(n,"live")
