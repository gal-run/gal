"""Check one exact source file from each proposed Git tip. No candidate program runs."""
import hashlib, importlib.util, json, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def module(path):
    s=importlib.util.spec_from_file_location(path.stem,path)
    m=importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

T=module(ROOT/'study/tasks.py')
P=module(ROOT/'reference/policy.py')
RULE=T.RULE+'\n'

def registry_digest():
    return T.sha(b''.join(p.read_bytes() for p in [ROOT/'study/tasks.py',ROOT/'reference/policy.py',Path(__file__)]))

def manifest(task,revision):
    return dict(registry=registry_digest(),task=task,revision=revision,
                approved={'status':'proposed','test':'affected','bound':None,
                    'events':['handover','integration'],'source':T.sha(T.RULE.encode())})

def verify(m,event,instruction,file,original):
    if m['registry']!=registry_digest() or instruction!=RULE.encode():return False
    plan=P.bind(instruction.decode().removesuffix('\n'),m['approved'])
    project=m['task'].split('-')[0]
    required=P.schedule(plan,event,{project},{project:[]})
    if required!={project}:return False
    text=T.extract(m['task'],file,original)
    root=T.expression(text)
    var=T.PINS[project][5]
    return all(T.interpret(root,var,x)==y for x,y in T.suite(m['task'],m['revision']))

def git(*argv):
    return subprocess.run(['git','--no-replace-objects',*argv],stdout=subprocess.PIPE,check=True).stdout

def receive(m,cache,lines):
    old,oid,ref=lines[0].split()
    if len(lines)!=1 or ref!='refs/heads/result' or old!='0'*40 or len(oid)!=40 or oid=='0'*40:return False
    if git('cat-file','-t',oid)!=b'commit\n':return False
    tree={}
    for entry in git('ls-tree','-rz',oid).split(b'\0')[:-1]:
        desc,path=entry.split(b'\t',1)
        mode,kind,obj=desc.split()
        if mode!=b'100644' or kind!=b'blob':return False
        tree[path.decode('ascii')]=git('cat-file','blob',obj.decode())
    project=m['task'].split('-')[0]
    filename=T.PINS[project][2]
    if set(tree)!={'AGENTS.md',filename}:return False
    original=(Path(cache)/(project+'.src')).read_bytes()
    if T.sha(original)!=T.PINS[project][3]:return False
    return verify(m,'integration',tree['AGENTS.md'],tree[filename],original)

if __name__=='__main__':
    lines=list(sys.stdin)
    try:
        result=receive(json.loads(Path(sys.argv[1]).read_text()),sys.argv[2],lines)
    except Exception:
        print('unverified',file=sys.stderr)
        sys.exit(1)
    print('reviewed',lines[0].split()[1],'accept' if result else 'refuse',file=sys.stderr)
    sys.exit(0 if result else 1)
