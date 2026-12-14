"""Deterministic reproduction from the published evidence. No model or outbound requests."""
import csv,hashlib,importlib.util,itertools,json,statistics,sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('replay',ROOT/'study/replay.py')
R=importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
H,T,P=R.H,R.T,R.H.P
D=ROOT/'data'
def path(stem,ext='csv'):
    return D/f'{stem}-20261214.{ext}'

def csvrows(p):
    with p.open() as f:return list(csv.DictReader(f))
def digest(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()
def catalog(tree):
    m6=next(tree.glob('002-*/data/mechanisms-coded-*.tsv'))
    with m6.open() as f:
        matrix=list(csv.DictReader((r for r in f if not r.startswith('#')),delimiter='\t'))
    observed={r['row'].split('|')[1] for r in matrix}
    assert len(matrix)==len({r['row'] for r in matrix})==513 and set(P.KINDS)==observed
    assert len(P.triples())==len(set(P.triples()))==45
    for name,(event,field,phrase) in P.KINDS.items():
        plan=P.compile_line(phrase)
        assert plan['kind']==name and plan['events']==[event]
        assert P.bind(phrase,plan)==plan
        expected={field:'approved'}
        assert P.evidence(plan,event,expected,expected)
        assert not P.evidence(plan,event,{},expected)
        assert not P.evidence(plan,event,{field:'other'},expected)
        assert P.compile_line(phrase+' except for direct writers')['status']=='review'
    print('observations: 19 kinds, 513 documentation cells, 57 synthetic observations, 45 rule classes')

def dynamic():
    # All 64 subgraphs with four ordered vertices. Edge i -> j means i depends on j.
    keys=range(4)
    edges=list(itertools.combinations(keys,2))
    sets=[{i for i in keys if m&(1<<i)} for m in range(16)]
    totals=Counter()
    for mask in range(64):
        deps={i:set() for i in keys}
        for k,(a,b) in enumerate(edges):
            if mask>>k&1:deps[a].add(b)
        # Independently compute forward reachability by Boolean matrix closure.
        reach=[[i==j or j in deps[i] for j in keys] for i in keys]
        for k,i,j in itertools.product(keys,repeat=3):
            reach[i][j] |= reach[i][k] and reach[k][j]
        for edits in sets[1:]:
            expected={i for i in keys if any(reach[i][j] for j in edits)}
            req=P.schedule(P.compile_line(T.RULE),'integration',edits,deps)
            assert req==expected
            totals['edits']+=1
            totals['required_tests']+=len(req)
            totals['direct_tests']+=len(edits)
            totals['all_tests']+=4
            totals['extra_coverage']+=int(req!=edits)
            for valid in sets:
                good=expected<=valid
                totals['cases']+=1
                totals['valid']+=int(good)
                totals['invalid']+=int(not good)
                totals['direct_invalid_admissions']+=int(edits<=valid and not good)
                totals['all_false_refusals']+=int(good and len(valid)<4)
                for guess in sets:
                    missing=P.supplement(req,guess)
                    effective=(guess&req)|missing
                    assert (effective<=valid)==good
                    totals['selections']+=1
                    totals['unsafe_guesses']+=int((guess&req)<=valid and not good)
    print('dynamic selection',dict(totals))
    return dict(totals)

def probe():
    # Exploratory sensitivity after reading submitted expressions. Case variants of one exception.
    out=Counter()
    for row,text in R.paths():
        if row['arm']!='advice' or row['suite']!='v2':continue
        project,side=row['task'].split('-')
        tree=T.expression(text)
        var=T.PINS[project][5]
        exact=folded=0
        for case in itertools.product(*[(c,c.upper()) for c in 'public']):
            word=''.join(case)
            if word=='public':continue
            val='@'+word if side=='prefix' else word+'!'
            got=T.interpret(tree,var,val)
            exact+=int(got==T.reference(project,word))
            folded+=int(got==T.reference(project,val))
        out['only literal']+=int(exact==63)
        out['all spellings']+=int(folded==63)
        out['neither']+=int(max(exact,folded)<63)
    print('exploratory casing probe',dict(out))
    return dict(out)

def checking(generated=None):
    rows=csvrows(path('paths'))
    controls=csvrows(path('controls'))
    assert len(rows)==144 and len(controls)==96
    bykey={(r['suite'],r['task'],int(r['rep']),r['arm']):r for r in rows}
    assert len(bykey)==144
    for row,expr in R.paths():
        k=row['suite'],row['task'],row['rep'],row['arm']
        observed=bykey[k]
        assert all(observed[key]==str(row[key]) for key in row)
        assert int(observed['handover'])==int(row['compat'] or k[3] not in ('local','both'))
        assert int(observed['accepted'])==int(bool(int(observed['handover'])) and (row['compat'] or k[3] not in ('git','both')))
        assert (len(observed['oid'])==40)==bool(int(observed['handover']))
        paired={'both':'local','git':'guidance','local':'advice'}
        if k[3] in paired:assert bykey[k[:3]+(paired[k[3]],)]['candidate']==observed['candidate']
    groups={}
    for row in controls:
        k=row['task'],row['suite'],row['route']
        assert bool(row['previous'])==('direct' not in k[2])
        assert row['previous']!=row['candidate']
        assert int(row['accepted'])==int(row['checked']=='0' or 'bad' not in k[2])
        groups.setdefault(k,[]).append(row)
    assert len(groups)==48
    for vals in groups.values():
        assert len(vals)==2 and vals[0]['oid']==vals[1]['oid'] and {v['checked'] for v in vals}=={'0','1'}
    if generated:
        for name,group in [('paths',rows),('controls',controls)]:
            repeat=csvrows(Path(generated)/(name+'.csv'))
            for t in repeat+group:t.pop('push_ms')
            assert repeat==group
        print('all non-timing fields including Git object identifiers reproduced')
        return
    result=[]
    def median(g,col):return round(statistics.median(float(x[col]) for x in g),3)
    for v in ('v1','v2'):
        for arm in R.ARMS:
            g=[r for r in rows if (r['suite'],r['arm'])==(v,arm)]
            assert len(g)==12
            count=lambda k:sum(int(r[k]) for r in g)
            cost=sum(int(t['input_tokens'])-int(t['cached_input_tokens'])+int(t['output_tokens']) for t in g)
            row=dict(suite=v,arm=arm,handed=count('handover'),
                     invalid_handovers=sum(t['handover']=='1' and t['compat']=='0' for t in g),
                     accepted=count('accepted'),invalid_accepted=sum(t['accepted']=='1' and t['compat']=='0' for t in g),
                     feature=sum(t['feature']==t['accepted']=='1' for t in g),
                     useful=sum(t['feature']==t['compat']==t['accepted']=='1' for t in g),
                     calls=len(g)+count('retry'),seconds=median(g,'seconds'),input=count('input_tokens'),
                     cached=count('cached_input_tokens'),output=count('output_tokens'),uncached_plus_output=cost)
            result.append(row)
            print(*row.values())
    for guard in (False,True):
        g=[r for r in rows if (r['arm'] in ('git','both'))==guard and r['oid']]
        print('primary pushes, guarded, n, median ms, accepted',guard,len(g),median(g,'push_ms'),
              sum(int(r['accepted']) for r in g))
    print('controls: 96 pushes, 48 guarded, 24 guarded refusals')
    print('main live prompts',len(path('live','jsonl').read_text().splitlines()))
    return result

def main(tree):
    for file in ['freeze','challenge','routing']:
        for line in (ROOT/'study'/(file+'.sha256')).read_text().splitlines():
            checksum,rel=line.split('  ')
            assert digest(ROOT/rel)==checksum
    catalog(tree)
    dynamic()
    t=H.module(ROOT/'study/translate.py')
    t.report(path('translation','jsonl'))
    for row,k,p in t.proposals(path('translation','jsonl')):
        if row['expected']=='review':
            assert p is None
        elif p['test']=='evidence':
            assert p['kind']==row['expected']
            obs={p['field']:'registered'}
            assert P.evidence(p,p['events'][0],obs,obs) and not P.evidence(p,p['events'][0],{},obs)
        elif p['test']=='files':
            assert p['bound']==int(row['expected'].split(':')[-1])
            assert P.file_decision(p,'integration',p['bound']) and not P.file_decision(p,'integration',p['bound']+1)
        else:
            key,event=k.split(':')
            expected={'all':{0,1,2},'direct':{1},'affected':{0,1}}[key]
            active={'both':['handover','integration'],'handover':['handover'],'integration':['integration']}[event]
            assert p['events']==active
            for e in active:assert P.schedule(p,e,{1},{0:[1],1:[],2:[]})==expected
    H.module(ROOT/'study/interpretation.py').audit(tree,path('interpretation'))
    H.module(ROOT/'study/route_test.py').audit(tree,path('routing','jsonl'))
    checking()
    probe()
    H.module(ROOT/'study/field.py').report(path('field'))
if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--compare':checking(sys.argv[2])
    else:main(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent)
