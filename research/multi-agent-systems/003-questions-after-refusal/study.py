"""Reproduce the complete finite enumeration defined in PROTOCOL.md."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import itertools, json
from questions import excluded, remaining


def inputs(n):
    pairs = [(i, j) for i in range(n) for j in range(i)]
    for edges in range(2**len(pairs)):
        graph = [(i, [p for bit, (child, p) in enumerate(pairs)
                      if i == child and edges & (1 << bit)]) for i in range(n)]
        for states in itertools.product(('plain', 'waiting', 'answer', 'refusal'), repeat=n):
            yield edges, graph, states


def walk(graph, refused, v):
    # A separate search backwards. No shared state or forward propagation.
    stack = [v]
    while stack:
        x = stack.pop()
        if x in refused:
            return True
        stack.extend(graph[x][1])
    return False


def controls():
    graph = [('a', []), ('b', ['a']), ('c', ['b']), ('x', []), ('join', ['x', 'b'])]
    off = excluded(graph, {'a'})
    assert 'c' in off, 'transitive follow-up survived a refusal'
    assert off == {'a','b','c','join'}
    groups = {'q': {'owners': {'c':'one', 'x':'two'}, 'due':'2027-01-01'}}
    due = {'c':'2027-01-01','x':'2027-01-03'}
    assert remaining(groups, off, due) == {'q':{'owners':{'x':'two'},'due':'2027-01-03'}}
    assert remaining(groups, excluded(graph, set()), due) == groups
    assert remaining(groups, excluded(graph, {'a','x'}), due) == {}
    assert excluded([('b', []), ('a', []), ('c', ['b'])], {'a'}) == {'a'}
    for bad, refuses in [([('a',['b']),('b',[])],set()),([('a',[]),('a',[])],set()),(graph,{'z'})]:
        try:
            excluded(bad, refuses)
        except ValueError:
            continue
        raise AssertionError('invalid graph or refusal accepted')


def run(stream):
    expected = {}
    for line in stream:
        if line.startswith('case '):
            edges, mask, out = map(int,line.split()[1:])
            expected[edges,mask] = out
    assert len(expected) == 64*16
    rows = []
    for n in range(1,5):
        counts = dict(tasks=n, snapshots=0, all_questions=0, surviving=0, changed=0, newly_proposable=0)
        for edges, graph, states in inputs(n):
            refused = {i for i,x in enumerate(states) if x=='refusal'}
            mask = sum(1<<i for i in refused)
            closed = excluded(graph, refused)
            assert closed == {i for i in range(n) if walk(graph, refused, i)}
            assert sum(1<<i for i in closed)==expected[edges,mask]
            pending = {i for i,x in enumerate(states) if x=='waiting'}
            questions = {v:{'owners':{v:'A'},'due':'2027-01-01'} for v in pending}
            keep = remaining(questions, closed, {v:'2027-01-01' for v in pending})
            assert set(keep)==pending-closed
            ready = {v for v,p in graph if not p and states[v] in ('plain','answer')}
            counts['snapshots']+=1
            counts['all_questions']+=len(pending)
            counts['surviving']+=len(keep)
            counts['changed']+=int(len(keep)<len(pending))
            counts['newly_proposable']+=int(bool(pending and not keep and ready))
        rows.append(counts)
    total = {k:sum(x[k] for x in rows) for k in rows[0] if k!='tasks'}
    total['withheld'] = total['all_questions']-total['surviving']
    return dict(rows=rows,total=total)
if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions required')
    controls()
    print(json.dumps(run(sys.stdin),indent=2))
