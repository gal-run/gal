"""Compare the implementation with the emitted Lean table for one act."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import itertools
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from decision import View

act = 'installer 3, copy B'
who = ('target','preservation')
def send(view, name, number, kind):
    if kind:
        view.observe(act,number,name,kind == 1)

cases = {}
combinations = {}
for line in sys.stdin:
    if line.startswith('case '):
        *inputs, result = map(int,line.split()[1:])
        cases[tuple(inputs)] = bool(result)
    if line.startswith('combine '):
        a,b,c = map(int,line.split()[1:])
        combinations[a,b] = c
assert len(cases)==162 and len(combinations)==9 and sum(cases.values())==1
# exact, noUpgrade, stale, incomplete and success
for (owner,a,b,i,j),ok in cases.items():
    for order in itertools.permutations([(who[0],i,a),(who[1],j,b)]):
        v=View(act,bool(owner))
        for r in order:send(v,*r)
        _,result,reports=v.snapshot()
        assert reports == {n:k==1 for n,t,k in order if t==1 and k}, 'wrong revision retained'
        assert result is ok,'permission diverged from Lean'
# commute, associate, duplicate, sticky and objection
for a,b,c in itertools.product(range(3),repeat=3):
    expected=combinations[combinations[a,b],c]
    assert expected==combinations[a,combinations[b,c]]
    v=View(act,True)
    send(v,who[1],1,1)
    for k in [a,b,c,c]:
        send(v,who[0],1,k)
    _,ok,reports=v.snapshot()
    assert {None:0,True:1,False:2}[reports.get(who[0])]==expected,'objection lost'
    assert ok is (expected==1)
v=View(act,True)
assert not v.observe('original',1,who[0],True)
assert not v.observe(act,1,'other',True)
assert not v.snapshot()[1]
for name in who:send(v,name,1,1)
assert v.snapshot()[1]
# replaced and deliberately late favorable replies
assert v.replace_by_owner(True)==2 and v.snapshot()==(2,False,{})
for name in who:send(v,name,1,1)
assert v.snapshot()==(2,False,{})
for name in who:send(v,name,2,1)
assert v.snapshot()[1]
v.replace_by_owner(False)
for name in who:send(v,name,3,1)
assert not v.snapshot()[1]
# The host serializes access. Do not assume the order in these races.
def race(*actions):
    start=Barrier(len(actions))
    def run(f):
        start.wait(timeout=10)
        return f()
    with ThreadPoolExecutor(len(actions)) as group:
        list(group.map(run,actions))
v=View(act,True)
race(lambda:send(v,who[0],1,2),lambda:send(v,who[1],1,2),
     lambda:send(v,who[0],1,1),lambda:send(v,who[1],1,1))
assert v.snapshot()==(1,False,dict.fromkeys(who,False))
race(lambda:v.replace_by_owner(True),lambda:send(v,who[0],1,1),lambda:send(v,who[1],1,1))
assert v.snapshot()==(2,False,{})
print('Agreement verified. 162 cases in both orders, 27 report triples, two local races.')
