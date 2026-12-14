"""External validity check. Parse patch metadata only, never apply or execute a patch."""
import csv,hashlib,json,subprocess,tempfile,sys,os,importlib.util
from pathlib import Path
from urllib.request import urlopen

spec=importlib.util.spec_from_file_location('policy',Path(__file__).resolve().parents[1]/'reference/policy.py')
P=importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
REV='05ad61feb9c9f334dc340baea7c4f31cf7854274'
FILES={
 'SWE-agent':('20250225_sweagent_claude-3-7-sonnet','5a95ffac58a92bccdef3c4e0c0f97d9cd3f450a1d473368cac836539b3fa5590',
              '495b0f9398f46d766d86935ebfca32a38b0f3fa2e18a1d1209c11ab51dd4db55'),
 'OpenHands':('20250415_openhands','dc690d4a0f8d10ef6216d45b80c6d469195f556cba2ace8cd35c388074c847ea',
              '69e597d2147e519116a870fd482bb06254954894f356618cfdef645b516711d3')
}
def fetch(cache,folder,name,digest):
    file=cache/(folder+Path(name).name)
    if not file.exists():
        url='https://raw.githubusercontent.com/SWE-bench/experiments/'+REV+'/evaluation/verified/'+folder+'/'+name
        b=urlopen(url,timeout=90).read()
        if hashlib.sha256(b).hexdigest()!=digest:raise ValueError('unexpected input digest')
        file.write_bytes(b)
    b=file.read_bytes()
    assert hashlib.sha256(b).hexdigest()==digest
    return b

def field(cache):
    seen=None
    for agent,(folder,d1,d2) in FILES.items():
        raw=fetch(cache,folder,'all_preds.jsonl',d1).splitlines()
        outcomes=json.loads(fetch(cache,folder,'results/results.json',d2))
        preds={v['instance_id']:v['model_patch'] for v in map(json.loads,raw)}
        ids=set(preds)|set(outcomes['no_generation'])
        assert len(raw)==len(preds) and len(ids)==500 and (seen is None or seen==ids)
        seen=ids
        with tempfile.TemporaryDirectory() as directory:
            for i in sorted(ids):
                patch=preds.get(i,'').encode()
                state='missing' if i not in preds else 'empty'
                size=None
                if patch.strip():
                    git=subprocess.run(['git','apply','--numstat','-z'],input=patch,capture_output=True,
                         cwd=directory,env={'PATH':os.environ['PATH'],'GIT_CONFIG_NOSYSTEM':'1',
                                     'GIT_CONFIG_GLOBAL':os.devnull},timeout=10)
                    state='unparsed' if git.returncode or not git.stdout else 'parsed'
                    if state=='parsed':
                        records=git.stdout.split(b'\0')[:-1]
                        assert all(len(t.split(b'\t',2))==3 for t in records)
                        size=len(records)
                grade='unknown' if i in outcomes['no_logs'] else ('resolved' if i in outcomes['resolved'] else 'other')
                yield [agent,i,i.rsplit('-',1)[0],state,size,grade,hashlib.sha256(patch).hexdigest()]

def report(path):
    rows=list(csv.DictReader(path.open()))
    assert len(rows)==1000 and len({(t['agent'],t['case']) for t in rows})==1000
    for group in list(FILES)+['pooled']:
        a=[t for t in rows if group=='pooled' or t['agent']==group]
        r=[t for t in a if t['status']=='parsed' and t['grade']!='unknown']
        print(group,'projects',len({t['project'] for t in a}),'records',len(a),'graded, parsed',len(r),
              'resolved',sum(t['grade']=='resolved' for t in r))
        for limit in [1,2,3,5,10]:
            rule=P.compile_line(f'Before integration, change at most {limit} files.')
            ok=[t for t in r if P.file_decision(rule,'integration',int(t['entries']))]
            print('limit, accepted, resolved accepted, resolved excluded',limit,len(ok),
                  sum(t['grade']=='resolved' for t in ok),
                  sum(t['grade']=='resolved' and int(t['entries'])>limit for t in r))
    from collections import Counter
    print('exclusions',Counter((x['status'],x['grade']) for x in rows if x['status']!='parsed' or x['grade']=='unknown'))
if __name__=='__main__':
    path=Path(sys.argv[1])
    if len(sys.argv)>2:
        cache=Path(sys.argv[2])
        cache.mkdir(exist_ok=True,parents=True)
        rows=list(field(cache))
        with path.open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow('agent case project status entries grade patch_digest'.split())
            w.writerows(rows)
    report(path)
