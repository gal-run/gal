"""Apply recorded proposals to pinned source projections and test real Git acceptance."""
import csv, importlib.util, json, os, random, shlex, statistics, subprocess, sys, tempfile, time
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('receiver',ROOT/'study/receiver.py')
H=importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)
T=H.T
M=H.module(ROOT/'study/measure.py')
ARMS=['guidance','blind','advice','local','git','both']
AGENT_DATA=ROOT/'data/live-20261214.jsonl'
ENV={'PATH':os.environ['PATH'],'GIT_CONFIG_GLOBAL':os.devnull,'GIT_CONFIG_NOSYSTEM':'1',
     'LANG':'C','GIT_ALLOW_PROTOCOL':'file','GIT_AUTHOR_NAME':'Measurement','GIT_COMMITTER_NAME':'Measurement',
     'GIT_AUTHOR_EMAIL':'sample@example.invalid','GIT_COMMITTER_EMAIL':'sample@example.invalid',
     'GIT_AUTHOR_DATE':'2001-01-01T00:00:00+0000','GIT_COMMITTER_DATE':'2001-01-01T00:00:00+0000'}

def git(ws,*args,required=True):
    return subprocess.run(['git',*args],cwd=ws,env=ENV,capture_output=True,timeout=20,check=required)

def push(cache,m,file,enabled,rule=H.RULE):
    path=T.PINS[m['task'].split('-')[0]][2]
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        ws=d/'client'
        host=d/'receiver.git'
        for p,opts in [(ws,[]),(host,['--bare'])]:
            p.mkdir()
            git(p,'init','--object-format=sha1','--quiet',*opts)
        locked=d/'manifest.json'
        locked.write_text(json.dumps(m,sort_keys=True))
        if enabled:
            hook=host/'hooks/pre-receive'
            hook.write_text('#!/bin/sh\nexec '+shlex.join([sys.executable,'-IB',str(ROOT/'study/receiver.py'),str(locked),str(cache)])+'\n')
            hook.chmod(0o700)
        (ws/'AGENTS.md').write_text(rule)
        (ws/path).parent.mkdir(exist_ok=True,parents=True)
        (ws/path).write_bytes(file)
        git(ws,'add','--','AGENTS.md',path)
        git(ws,'commit','-qm','candidate')
        oid=git(ws,'rev-parse','HEAD').stdout.decode().strip()
        t=time.perf_counter_ns()
        result=git(ws,'push','-q',str(host),'HEAD:refs/heads/result',required=False)
        ms=round((time.perf_counter_ns()-t)/1e6,3)
        ref=git(host,'rev-parse','--verify','refs/heads/result',required=False)
        ok=ref.returncode==0
        assert ok==(result.returncode==0)
        if ok:
            assert ref.stdout.decode().strip()==oid
            assert git(host,'show',oid+':'+path).stdout==file
        if enabled:
            receipt='reviewed '+oid+(' accept' if ok else ' refuse')
            assert receipt.encode() in result.stderr,result.stderr[-220:]
        return ok,oid,ms

def load():
    records=[json.loads(line) for line in AGENT_DATA.read_text().splitlines()]
    assert all(r['status']=='ok' and r['exit']==0 and not r['tool_events'] for r in records)
    groups={}
    for r in records:
        key=r['task'],r['rep']
        group=groups.setdefault(key,{})
        k=r['revision'],r['stage']
        assert k not in group
        group[k]=r
        base=None if r['stage']=='initial' else group['both','initial']['answer']
        assert r['fingerprint']==T.sha(M.prompt(r['task'],base,r['stage']=='diagnostic',r['revision']).encode())
        scores=T.check(r['task'],r['answer'],'v1' if base is None else r['revision'])
        assert all(scores[k]==r[k] for k in ('compat','feature','parse'))
    assert set(groups)=={(task,rep) for task in T.TASKS for rep in [0,1]}
    for (task,rep),group in groups.items():
        first=group['both','initial']['answer']
        assert set(group)=={('both','initial')}|{(v,a) for v in ['v1','v2'] if not T.check(task,first,v)['compat']
                                                  for a in ['blind','diagnostic']}
    return groups

def paths():
    for (task,rep),group in load().items():
        first=group['both','initial']
        for v in ['v1','v2']:
            failure=not T.check(task,first['answer'],v)['compat']
            for arm in ARMS:
                retry=failure and arm in ('blind','advice','local','both')
                used=[first]+([group[v,'blind' if arm=='blind' else 'diagnostic']] if retry else [])
                expr=used[-1]['answer']
                s=T.check(task,expr,v)
                assert s['parse']
                row={'task':task,'rep':rep,'suite':v,'arm':arm,'retry':int(retry),'initial_failure':int(failure),
                     'compat':int(s['compat']),'feature':int(s['feature']),
                     'seconds':round(sum(x['seconds'] for x in used),3)}
                for k in ('input_tokens','cached_input_tokens','output_tokens'):
                    row[k]=sum(x['usage'][k] for x in used)
                yield row,expr

def run(cache):
    rows=list(paths())
    random.Random(1702).shuffle(rows)
    for row,expr in rows:
        task,v,arm=row['task'],row['suite'],row['arm']
        project=task.split('-')[0]
        original=T.source(project,cache)
        modified=T.patch(task,expr,original)
        m=H.manifest(task,v)
        verified=H.verify(m,'handover',H.RULE.encode(),modified,original)
        assert verified==row['compat']
        row['handover']=int(verified or arm not in ('local','both'))
        row['candidate']=T.sha(modified)
        row.update(accepted=0,oid='',push_ms='')
        if row['handover']:
            accepted,oid,ms=push(cache,m,modified,arm in ('git','both'))
            assert accepted==(verified or arm not in ('git','both'))
            row.update(accepted=int(accepted),oid=oid,push_ms=ms)
        yield row

def controls(cache):
    for task in T.TASKS:
        project=task.split('-')[0]
        orig=T.source(project,cache)
        for version in ('v1','v2'):
            m=H.manifest(task,version)
            # Take a candidate that really passed, then substitute a different file at submission.
            choices=[e for row,e in paths() if row['suite']==version and row['task']==task and row['compat'] and row['feature']]
            assert choices,task
            earlier=T.patch(task,choices[0],orig)
            assert H.verify(m,'handover',H.RULE.encode(),earlier,orig)
            bad=T.patch(task,"''",orig)
            for kind,proposal in [('revert',orig),('later-bad',bad),('direct-good',earlier),('direct-bad',bad)]:
                for checking in (False,True):
                    ok,oid,ms=push(cache,m,proposal,checking)
                    assert ok==(not checking or 'bad' not in kind)
                    yield dict(task=task,suite=version,route=kind,checked=int(checking),
                               previous=T.sha(earlier) if not kind.startswith('direct') else '',
                               candidate=T.sha(proposal),accepted=int(ok),oid=oid,push_ms=ms)

def write(path,iterator):
    rows=list(iterator)
    with path.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
if __name__=='__main__':
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True,parents=True)
    cache=Path(sys.argv[2]).resolve()
    write(out/'paths.csv',run(cache))
    write(out/'controls.csv',controls(cache))
