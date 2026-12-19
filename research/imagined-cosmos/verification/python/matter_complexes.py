"""Enumerate the marked-label Pachner component of the boundary of the five-simplex."""
from collections import Counter, defaultdict
from itertools import combinations, permutations
from math import factorial, perm
import json
import numpy as np

MAX_LABELS = 8
VERTICES = tuple(range(MAX_LABELS))
FACETS = tuple(sum(1 << v for v in item) for item in combinations(VERTICES, 5))
INDEX = {f:i for i,f in enumerate(FACETS)}

def packed(facets):
    return sum(1 << INDEX[f] for f in facets)

def unpacked(code):
    return tuple(f for i,f in enumerate(FACETS) if code >> i & 1)

def bits(mask):
    return [1 << k for k in range(mask.bit_length()) if mask >> k & 1]

def f_vector(facets):
    return [len({sum(s) for f in facets for s in combinations(bits(f), k)}) for k in range(1,6)]

def triangles(facets):
    return Counter(sum(s) for f in facets for s in combinations(bits(f),3))

def moves(facets):
    """All oriented elementary moves. Count separate insertions of each unused label."""
    active=0
    incidence=defaultdict(list)
    for f in facets:
        active |= f
        labels=bits(f)
        for k in range(1,6):
            for part in combinations(labels,k):
                incidence[sum(part)].append(f)
    faces=set(incidence)
    current=set(facets)
    for a,old in incidence.items():
        r=6-a.bit_count()
        if len(old)!=r:
            continue
        if r==1:
            candidates=bits(((1 << MAX_LABELS)-1) ^ active)
        else:
            b=0
            for f in old:
                b |= f ^ a
            if b.bit_count()!=r or b in faces:
                continue
            if set(old)!={a | (b ^ u) for u in bits(b)}:
                continue
            candidates=[b]
        for b in candidates:
            new={b | (a ^ u) for u in bits(a)}
            assert len(new)==6-r and not (new & current)
            yield r,packed((current-set(old))|new)

def label_actions():
    p=np.array(list(permutations(VERTICES)),dtype=np.uint8)
    facet_mask=np.zeros(1<<MAX_LABELS,dtype=np.uint64)
    for i,f in enumerate(FACETS):
        facet_mask[f]=1<<i
    table=np.empty((len(FACETS),len(p)),dtype=np.uint64)
    one=np.uint16(1)
    for i,f in enumerate(FACETS):
        labels=[v for v in VERTICES if f >> v & 1]
        sums=np.left_shift(one,p[:,labels].astype(np.uint16)).sum(axis=1)
        table[i]=facet_mask[sums]
    return table

def enumerate_complexes():
    images=label_actions()
    orbits={}
    rows=[]
    def lookup(code):
        if code in orbits:
            return orbits[code]
        indices=[i for i in range(len(FACETS)) if code >> i & 1]
        image=np.zeros(images.shape[1],dtype=np.uint64)
        for i in indices:
            image |= images[i]
        orbit=np.unique(image)
        index=len(rows)
        orbits.update((int(q),index) for q in orbit)
        representative=unpacked(int(orbit[0]))
        fv=f_vector(representative)
        assert fv[0]-fv[1]+fv[2]-fv[3]+fv[4]==2 and 2*fv[3]==5*fv[4]
        automorphisms=perm(MAX_LABELS,fv[0])//len(orbit)
        assert len(orbit)*automorphisms==perm(MAX_LABELS,fv[0])
        rows.append(dict(facets=list(representative),f=fv,labelled_orbit=len(orbit),automorphisms=automorphisms))
        return index
    base=packed([63 ^ u for u in bits(63)])
    assert lookup(base)==0
    for row in rows:
        pairs=Counter((r,lookup(c)) for r,c in moves(row['facets']))
        row['moves']=[[r,j,n] for (r,j),n in sorted(pairs.items())]
    for i,row in enumerate(rows):
        for r,j,n in row['moves']:
            other=rows[j]
            rev=sum(m for s,d,m in other['moves'] if s==6-r and d==i)
            assert n*row['labelled_orbit']==rev*other['labelled_orbit']
    # Independently construct every join of the boundaries of two simplices on seven vertices.
    expected={}
    full=127
    for size in (2,3):
        ids=set()
        for vertices in combinations(range(7),size):
            a=sum(1 << v for v in vertices);b=full ^ a
            code=packed([full ^ i ^ j for i in bits(a) for j in bits(b)])
            ids.add(orbits[code])
        assert len(ids)==1
        expected[size]=ids.pop()
        assert rows[expected[size]]['automorphisms']==factorial(size)*factorial(7-size)
    assert {i for i,q in enumerate(rows) if q['f'][0]<=7}=={0,*expected.values()}
    return dict(label_pool=MAX_LABELS,scope="Component under all five bistellar moves with at most eight active labels from the boundary of the 5-simplex.",
                classes=rows,closed_through_seven=expected,labelled_states=len(orbits))
if __name__=="__main__":
    print(json.dumps(enumerate_complexes(),indent=2))
