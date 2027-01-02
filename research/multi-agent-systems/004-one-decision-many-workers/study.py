"""The two enumerations in PROTOCOL.md, with direct tests against Lean output."""
from collections import Counter
from itertools import product
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import json, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from division import Request, reporters, allowed, Book, assigned, local


def binary(x):
    return {'true': True, 'false': False}[x]


def checked(lines):
    work, questions, permits = {}, {}, 0
    for line in lines:
        tag, *a = line.split()
        if tag == 'work':
            b,p,x,y,target,own = map(int,a)
            work[b,p,x,y] = target,own
        elif tag == 'ask':
            questions[binary(a[0]),binary(a[1])] = int(a[2])
        elif tag == 'admit':
            result = allowed(*map(binary,a[:3]), *map(int,a[3:6]))
            assert result == binary(a[6]), 'admission differs from the independent rule'
            permits += 1
    assert len(questions)==4 and permits == 384
    assert len(work)==sum((b+1)**3 for b in range(1,13))
    return work, questions


def conversations(questions):
    modes = {'lead': (True,True), 'direct':(False,False),
             'agreed':(False,True), 'forward':(True,False), 'unified':(True,True)}
    totals = Counter()
    hist = Counter()
    starts = 0
    # Digits 0 and 1 share one scope. Other digits represent two different scopes.
    outcomes = [(False,False),(True,True), *product((False,True),repeat=2)]
    for seq in product(range(6), repeat=5):
        minimum = 0
        seen = set()
        for page, state in enumerate(seq):
            same = state < 2
            minimum += 1 if same else 2
            pair = Request(page,'original',0), Request(page,'original' if same else 'new',0)
            assert not seen.intersection(pair)
            seen.update(pair)
            truth = outcomes[state]
            starts += sum(truth)
            for name,(lead,group) in modes.items():
                asks = reporters(pair,lead=lead,group=group)
                assert len(asks)==questions[same,group], 'different facts merged or same decision repeated'
                totals[name] += len(asks)
                delivered = {}
                for who,req,members in asks:
                    assert who==('lead' if lead else min(members))
                    answer = truth[members[0]]
                    for w in members:
                        assert w not in delivered and req==pair[w], 'invalid scope'
                        delivered[w]=answer
                assert tuple(delivered[w] for w in range(2))==truth
                # Every positive answer permits a unique unit check. Negative ones admit none.
                book=Book(2,2)
                order = (1,0) if name in ('direct','agreed','unified') else (0,1)
                done={w for w in order if book.claim((page,w),w,0,ready=delivered[w])}
                assert done=={i for i, ok in enumerate(truth) if ok}
        assert len(seen)==minimum
        hist[minimum]+=1
    assert totals['lead']==totals['unified']==totals['agreed']==sum(k*v for k,v in hist.items())
    assert totals['forward']==totals['direct']==10*sum(hist.values())
    return dict(streams=sum(hist.values()), necessary_by_stream=hist, requests=totals,
                permitted_per_arrangement=starts)


def allowances(work):
    rows=[]
    for b in range(1,13):
        missed=full=gap=changed=0
        worst=[]
        for p in range(b+1):
            losses=[]
            for x,y in product(range(b+1),repeat=2):
                demand=x,y
                maximum, isolated=work[b,p,x,y]
                lead=assigned(demand,b,by_lead=True)
                pull=assigned(demand,b)
                back=assigned(demand,b,reverse=True)
                fixed=local(demand,(p,b-p),return_unused=False)
                returned=local(demand,(p,b-p),return_unused=True)
                assert len(lead)==len(pull)==len(back)==len(returned)==maximum
                assert len(fixed)==isolated<=maximum
                losses.append(maximum-isolated)
                gap+=maximum-isolated
                changed+=int(pull!=back)
                if maximum>isolated:
                    missed+=1
                else:
                    full+=1
            worst.append(max(losses))
            assert worst[-1]==max(p,b-p)
        assert min(worst)==worst[b//2]==(b+1)//2
        rows.append(dict(budget=b,cases=full+missed,tie=full,less=missed,unused=gap,
                         different_work=changed,best_worst_loss=min(worst)))
    return dict(rows=rows, totals={k:sum(r[k] for r in rows) for k in
                ('cases','tie','less','unused','different_work')})


def boundaries():
    for a,b in [(1,0),(0,1),(1,1)]:
        assert len(assigned((a,b),1))==1
    # The unsafe alternative would reuse the same last unit at both sites.
    assert sum(min(1,n) for n in (1,1))>1
    for x,y in [(Request(1,'A',0),Request(1,'A',1)),(Request(1,'A',0),Request(1,'B',0)),
                (Request(1,'A',0),Request(1,'A',0,options=('no','yes')))]:
        assert len(reporters([x,y],lead=True,group=True))==2, 'different facts merged or same decision repeated'
    assert not allowed(True,True,True,2,0,None)
    a=Book(5,3)
    assert not a.claim('A',None,0,ready=True) and not a.end('A',None)
    assert a.claim('A',1,0,ready=True) and a.claim('B',2,0,ready=True)
    a.update(limit=1)
    assert not a.claim('C',3,0,ready=True)
    assert a.end('A',1) and not a.claim('C',3,0,ready=True)
    assert a.end('B',2) and not a.claim('C',3,0,ready=False)
    a.update(revise=True)
    assert not a.claim('C',3,0,ready=True)
    assert a.claim('C',3,1,ready=True)
    assert not a.end('C',2) and a.end('C',3)
    assert not a.end('C',3) and not a.claim('C',2,1,ready=True)
    a.update(stop=True)
    assert not a.claim('D',3,1,ready=True) and a.units==2
    for units,same in [(1,False),(8,True)]:
        book=Book(units,8)
        barrier=Barrier(8, timeout=20)
        def attempt(i):
            barrier.wait()
            return book.claim(0 if same else i,i,0,ready=True)
        with ThreadPoolExecutor(8) as pool:
            assert sum(pool.map(attempt,range(8)))==1, 'duplicate task or shared budget overrun'
        assert book.units==units-1

if __name__=='__main__':
    work,questions=checked(sys.stdin)
    boundaries()
    print(json.dumps(dict(decisions=conversations(questions),work=allowances(work)),indent=2))
