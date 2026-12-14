"""Matched sensitivity for M18 and M19. Preserve all original exclusions."""
from pathlib import Path
from collections import Counter
import csv,sys,importlib.util,json
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
sp=importlib.util.spec_from_file_location('receiver',ROOT/'study/receiver.py')
H=importlib.util.module_from_spec(sp)
sp.loader.exec_module(H)

def route(tree):
    votes={int(i):v for row in (DATA/'routing-20261214.jsonl').read_text().splitlines()
           for i,v in json.loads(row)['predictions'].items()}
    def rows(what):
        src=next(tree.glob('E003-*/data/rules-'+what+'-*.tsv'))
        with src.open() as f:
            return {r[0]:('I' if r[1]=='I' else r[3]+r[4]+r[5])
                    for r in csv.reader((s for s in f if not s.startswith('#')),delimiter='\t')
                    if r and r[0]!='row'}
    a,b,c=[rows(k) for k in ('coder-a','coder-b','coded')]
    pairs=H.module(ROOT/'study/interpretation.py').labels(tree)
    def exact(t):return t!='I' and t[0] in 'SBP' and t[1]!='N' and t[2]=='E'
    for kind in ['AGENTS.md','CLAUDE.md','copilot','consensus','disagreement','pooled']:
        group=[]
        for i,v in votes.items():
            key,gold=pairs[i-1]
            assert c[key]==gold
            match=a[key]==b[key]
            if kind not in ['pooled','consensus' if match else 'disagreement'] and not key.startswith(kind):continue
            group.append((v,gold))
        print(kind,len(group),'directive correctness, code, predicted exact, reference exact, both, identical exact',
              sum((v=='I')==(g=='I') for v,g in group),sum(v==g for v,g in group),sum(exact(v) for v,g in group),
              sum(exact(g) for v,g in group),sum(exact(g) and exact(v) for v,g in group),
              sum(exact(g) and v==g for v,g in group))
    print('other prefixes',Counter(k.split('|')[0] for k,g in pairs))

def field():
    with (DATA/'field-20261214.csv').open() as f:
        a,b={},{}
        for row in csv.DictReader(f):
            if row['grade']=='unknown' or row['status']!='parsed':continue
            (a if row['agent']=='SWE-agent' else b)[row['case']]=row
    common=sorted(set(a)&set(b))
    print('matched tasks',len(common))
    for group in [a,b]:
        resolved=[group[i] for i in common if group[i]['grade']=='resolved']
        print('matched resolved and excluded at 1/2/3/5/10',len(resolved),
              [sum(int(t['entries'])>n for t in resolved) for n in [1,2,3,5,10]])
    both=[i for i in common if a[i]['grade']==b[i]['grade']=='resolved']
    print('solved by both',len(both))
    print('one entry decision pairs',Counter((int(a[k]['entries'])==1,int(b[k]['entries'])==1) for k in both))
if __name__=='__main__':
    route(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent)
    field()
