"""Constrained coding-agent translation challenge. Only a registered template ID can be selected."""
import csv, importlib.util, json, random, sys, tempfile, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('receiver',ROOT/'study/receiver.py')
H=importlib.util.module_from_spec(s)
s.loader.exec_module(H)
M=H.module(ROOT/'study/measure.py')
P=H.P
T=H.T
def items():
    with (ROOT/'study/challenge.tsv').open() as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    assert len(rows)==48 and len(set(x['id'] for x in rows))==48
    random.Random(41117).shuffle(rows)
    return rows

def prompt(group):
    reg='\n'.join(k+' = '+phrase for k,(_,_,phrase) in sorted(P.KINDS.items()))
    return """Closed benchmark. No tools or file operations. Translate each repository instruction into one exact
identifier for the enforcement registry below. Output review if the meaning or deadline is ambiguous, the
instruction is only a preference, or the registry cannot express the whole meaning (including exceptions).
Return only a JSON object mapping each given string row ID to a string identifier.
Registry:
"""+reg+"""
For package compatibility use affected:EVENT for packages plus transitive dependents, direct:EVENT for
edited packages only, all:EVENT for all packages. For an upper bound N on changed files use files:EVENT:N.
EVENT is handover, integration or both. Use digits for N. For anything else return review.
Rows:
"""+json.dumps({x['id']:x['instruction'] for x in group},ensure_ascii=True)

def collect(dest,cache):
    rows=items()
    with dest.open('x') as f:
        for i,project in enumerate(T.PINS):
            with tempfile.TemporaryDirectory() as tmp:
                ws=Path(tmp)
                path=ws/T.PINS[project][2]
                path.parent.mkdir(exist_ok=True,parents=True)
                path.write_bytes(T.source(project,cache))
                subprocess.run(['git','init','-q'],cwd=ws,env=M.ENV,check=True)
                batch=rows[i*16:i*16+16]
                rec=M.invoke('codex',prompt(batch),ws)
                print(json.dumps(dict(batch=i,project=project,**rec),sort_keys=True),file=f,flush=True)
                print(project,rec['status'],rec['seconds'],flush=True)
                if rec['status']!='ok':break

def canonical(key):
    if key=='review':return None
    if key in P.KINDS:return P.KINDS[key][-1]
    kind,event,*nums=key.split(':')
    deadline={'both':'handover and integration','handover':'handover','integration':'integration'}[event]
    if kind=='files':
        if len(nums)!=1 or not nums[0].isdigit() or not 1<=int(nums[0])<=9999:raise ValueError
        text=f'change at most {int(nums[0])} files'
    else:
        if nums:raise ValueError
        text={'direct':'edited packages','affected':'affected packages','all':'all packages'}[kind]+' must pass compatibility tests'
    return f'Before {deadline}, {text}.'

def proposals(dest):
    rows=items()
    for i,line in enumerate(dest.read_text().splitlines()):
        result=json.loads(line)
        group=rows[i*16:i*16+16]
        assert result['fingerprint']==T.sha(prompt(group).encode()) and result['status']=='ok'
        def unique(pairs):
            obj=dict(pairs)
            if len(pairs)!=len(obj):raise ValueError
            return obj
        raw=json.loads(result['answer'],object_pairs_hook=unique)
        assert type(raw)==dict and set(raw)=={r['id'] for r in group}
        for row in group:
            key=raw[row['id']]
            try:
                text=canonical(key)
                plan=P.compile_line(text) if text else None
                if plan and plan['status']!='proposed':raise ValueError
            except (KeyError,TypeError,ValueError,AttributeError):
                key='invalid'
                plan=None
            yield row,key,plan

def report(dest):
    scored=list(proposals(dest))
    assert len(scored)==48
    for scope in ['supported','review']:
        group=[x for x in scored if (x[0]['expected']=='review')==(scope=='review')]
        print(scope,'rows, correct, proposed',len(group),sum(k==r['expected'] for r,k,p in group),
              sum(p is not None for r,k,p in group))
    print('disagreement IDs',[(r['id'],r['expected'],k) for r,k,p in scored if k!=r['expected']])
    print('direct grammar',sum(P.compile_line(r['instruction'])['status']=='proposed' for r,k,p in scored))
if __name__=='__main__':
    dest=Path(sys.argv[1])
    if len(sys.argv)==4 and sys.argv[2]=='--live':collect(dest,Path(sys.argv[3]))
    report(dest)
