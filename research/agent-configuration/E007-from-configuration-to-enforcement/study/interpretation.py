"""M18. Hold out entire repositories. No instruction text or lexical features in published data."""
import csv, hashlib, json, math, re, sys, importlib.util
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("policy",ROOT/"reference/policy.py")
P=importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
def labels(upstream):
    src=next(upstream.glob('E003-*/data/rules-coded-*.tsv'))
    with src.open() as stream:
        return [(row['row'],'I' if row['rule']=='I' else row['form']+row['object']+row['decision'])
                for row in csv.DictReader((r for r in stream if not r.startswith('#')),delimiter='\t')]

def vector(s):
    text=' '+re.sub(r'\s+',' ',s.lower().strip())+' '
    grams=Counter(text[i:i+3] for i in range(len(text)-2))
    norm=math.sqrt(sum(v*v for v in grams.values()))
    return {g:n/norm for g,n in grams.items()}

def derive(upstream,sheet):
    gold=labels(upstream)
    sample=[json.loads(t) for t in sheet.read_text().splitlines()]
    assert [x['row'] for x in sample]==[x[0] for x in gold]
    repos=[row.split('|')[1] for row,_ in gold]
    assert len(gold)==450 and len(set(repos))==150
    vectors=[vector(x['unit']) for x in sample]
    postings=defaultdict(list)
    for j,v in enumerate(vectors):
        for k,y in v.items():postings[k].append((j,y))
    for i,(key,label) in enumerate(gold):
        scores=[0.0]*len(gold)
        for g,w in vectors[i].items():
            for j,y in postings[g]:
                scores[j]+=w*y
        order=sorted((j for j in range(len(gold)) if repos[i]!=repos[j]),key=lambda j:(-scores[j],j))
        base=Counter(gold[j][1] for j in order)
        yield [i+1,label,sorted(base,key=lambda l:(-base[l],l))[0],order[0]+1,
               gold[order[0]][1],round(scores[order[0]],6),P.compile_line(sample[i]['unit'])['status']]

def audit(upstream,table):
    gold=labels(upstream)
    rows=list(csv.DictReader(table.open()))
    assert len(rows)==len(gold)==450
    for i,r in enumerate(rows):
        j=int(r['neighbor'])-1
        assert int(r['row'])==i+1 and gold[i][1]==r['label'] and gold[j][1]==r['predicted']
        assert gold[i][0].split('|')[1]!=gold[j][0].split('|')[1]
    def exact(label):return label!='I' and P.disposition(*label) in ('prevent','history','product')
    observed=Counter(r['label'] for r in rows if r['label']!='I')
    assert set(observed)<={''.join(k) for k in P.triples()} and len(observed)==26
    print('schema',len(P.triples()),'observed',len(observed), 'literal compiler',Counter(r['grammar'] for r in rows))
    print('candidates',sum(exact(r['label']) for r in rows))
    for method in ['majority','predicted']:
        print(method,'full',sum(r[method]==r['label'] for r in rows),'directive detection',
              sum((r[method]=='I')==(r['label']=='I') for r in rows))
        print('rules with full triple',sum(r[method]==r['label']!='I' for r in rows))
        print('exact flag actual,predicted',Counter((exact(r['label']),exact(r[method])) for r in rows))
    for threshold in [0,0.25,0.5,0.75]:
        group=[r for r in rows if exact(r['predicted']) and float(r['score'])>=threshold]
        print('threshold, proposed, exact, matching type',threshold,len(group),
              sum(exact(r['label']) for r in group),sum(r['label']==r['predicted'] for r in group))
    counts=Counter()
    for key in P.triples():
        counts[P.disposition(*key)]+=observed[''.join(key)]
    print('dispositions',dict(counts))
if __name__=='__main__':
    root,table=map(Path,sys.argv[1:3])
    if len(sys.argv)>3:
        with table.open('x',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['row','label','majority','neighbor','predicted','score','grammar'])
            w.writerows(derive(root,Path(sys.argv[3])))
    audit(root,table)
