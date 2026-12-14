"""M37. Sharp bounds with one audit label per delivered edit, shared across all uses."""
from collections import Counter
import importlib.util
from itertools import product
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location("draws",Path(__file__).with_name("draws.py"))
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)
Z,T,L,A = D.Z,D.T,D.L,D.A
R = A.R
OUT = T.DATA/"sensitivity-20261214.json"


def bounds(raw, deltas):
    up = sorted((x for x in deltas if x>0),reverse=True)
    down = sorted(x for x in deltas if x<0)
    lo,hi = raw,raw
    path = [[lo,hi]]
    for i in range(len(deltas)):
        if i<len(up):
            hi+=up[i]
        if i<len(down):
            lo+=down[i]
        path.append([lo,hi])
    return dict(path=path,negative=next((i for i,(l,h) in enumerate(path) if l<0),None),
                positive=next((i for i,(l,h) in enumerate(path) if h>0),None))


def cert(table, left, right, expected):
    """Rows index issues. Each pair of sequences gives the actions for one common search seed or start."""
    weights = Counter()
    labels = {}
    changes = replies = 0
    for x,y in zip(left,right,strict=True):
        for m,a,b in zip(table,x,y,strict=True):
            changes+=a!=b
            replies+=m[a][0]!=m[b][0]
            for arm,count in ((a,1),(b,-1)):
                identity,label = m[arm]
                if identity is None:
                    assert label is None
                    continue
                if labels.setdefault(identity,label)!=label:
                    raise ValueError("inconsistent labels for identical delivery",identity)
                weights[identity]+=count
    assert replies<=changes
    units = len(table)*len(left)
    raw,probe,broad,both = [sum(w*labels[k][i] for k,w in weights.items()) for i in range(4)]
    assert abs(A.pct(raw,units)-expected)<1e-6
    effects = [(v,labels[k][0]) for k,v in weights.items() if v!=0]
    all_changes = bounds(raw,[-2*v*y for v,y in effects])
    drop = bounds(raw,[-2*v*y for v,y in effects if y==1])
    width = sum(abs(v) for v,_ in effects)
    assert all_changes["path"][-1]==[-width,width]
    assert max(map(abs,(raw,probe,broad,both)))<=width<=2*replies
    return dict(units=units,changed_action=changes,changed_edit=replies,unique=len(weights),
                nonzero=len(effects),absolute_weight=width,observed=raw,probe=probe,wider=broad,
                combined=both,either=all_changes,downgrades=drop,
                active=[dict(task=k[0],binding=k[1],w=w,labels=list(labels[k])) for k,w in sorted(weights.items()) if w])


def row(r,extra):
    def outcome(a):
        v = L.delivered(r,a)
        if v is None:
            return None,None
        key = (r["task"],v["candidate"]["binding"])
        y = L.utility(r,a)
        p = L.utility(r,a,strict=True)
        observed = extra[r["task"]].get(key[1])
        b = -1 if observed and any(t in ("failed","error") for t in observed["outcomes"]) else y
        return key,(y,p,b,min(p,b))
    return {a:outcome(a) for a in L.ACTIONS}


def panel(rows,lock,extra,ref):
    table = [row(r,extra) for r in rows]
    obs = R.observations(rows)
    end = A.joint_routes(A.models(lock),obs)
    starts = [a for x in lock["runs"] for a in x["anchors"]]
    fresh = A.joint_routes({m:[x[m]["policy"] for x in starts] for m in ("recursive","independent","original")},obs)
    result = {}
    for key,routes,control in (("endpoint",end,"independent"),("simple",end,"constant"),
                               ("fresh",fresh,"independent"),("initial",fresh,"original")):
        if routes is end:
            expected = ref["contrasts"][control]["per100"]
            costs = ref["matched"]
        else:
            expected = ref["common"]["contrasts"]["recursive-vs-"+control]["per100"]
            costs = ref["common"]["policies"]
        v = cert(table,routes["recursive"],routes[control],expected)
        a,b = costs["recursive"],costs[control]
        assert abs(A.pct(v["probe"],v["units"])-(a["strict_per100"]-b["strict_per100"]))<2e-6
        result[key]=v
    return result


def compute():
    lock = T.load(L.C.LOCK)
    main = T.load(Z.RESULT)["panels"]
    extra_draws = T.load(D.DEST)["additional"]
    results = {}
    for key in ("live","s37","s4","2","3"):
        more = key in ("2","3")
        origin = "live" if more else key
        v = D.reader(int(key) if more else 1)
        slate = v.L.read("transfer",origin)
        extra = T.load(v.T.DATA/("extended-"+origin+"-20261214.json"))
        v.X.verify(extra,slate)
        ref = extra_draws[key]["panel"] if more else main[key]
        results[key] = panel(slate,lock,extra,ref)
    return results


def verify():
    for k in range(5):
        for shifts in product((-4,-2,0,2,4),repeat=k):
            x = bounds(1,shifts)
            choices = [(sum(bits),1+sum(s*b for s,b in zip(shifts,bits,strict=True))) for bits in product((0,1),repeat=k)]
            for i in range(k+1):
                reach = [v for budget,v in choices if budget<=i]
                assert x["path"][i]==[min(reach),max(reach)]
    m = {a:(("q",a),(1,1,1,1)) for a in ("x","y")}
    m["z"] = m["x"]
    m["none"] = (None,None)
    # Two differing routes cancel and a third differs only by action, leaving zero influence.
    r = cert([m],["x","y","z"],["y","x","x"],0)
    assert r["changed_action"]==3 and r["changed_edit"]==2 and r["nonzero"]==0
    r = cert([m],[["x"]]*6,[["none"]]*6,100)
    assert r["nonzero"]==1 and r["either"]["path"]==[[6,6],[-6,6]]
    conflict = {"x":m["x"],"y":(m["x"][0],(-1,-1,-1,-1))}
    try:
        cert([conflict],["x"],["y"],0)
    except ValueError:
        return
    raise AssertionError("conflicting labels went undetected")


if __name__=="__main__":
    verify()
    if sys.argv[1:]!=["--test"]:
        data = compute()
        if sys.argv[1:]==["--create"]:
            if OUT.exists():
                raise FileExistsError(OUT.name)
            T.write(OUT,data)
        assert data==T.load(OUT)
        for k,p in data.items():
            print(k,[(name,v["observed"],v["absolute_weight"],v["nonzero"]) for name,v in p.items()])
