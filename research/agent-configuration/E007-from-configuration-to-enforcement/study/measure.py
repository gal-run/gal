"""Opt-in subscription benchmark. The clients only emit candidate expressions. No private inputs."""
from __future__ import annotations
import argparse, importlib.util, json, os, platform, random, subprocess, sys, tempfile, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(file):
    sp=importlib.util.spec_from_file_location(file.stem,file)
    module=importlib.util.module_from_spec(sp)
    sp.loader.exec_module(module)
    return module
T=load(HERE/'tasks.py')
MODELS={'codex':'gpt-6.3-astra','claude':'claude-sonnet-5-5'}
ENV={k:os.environ[k] for k in ('HOME','LANG','PATH','LC_ALL') if k in os.environ}
def command(client):
    if client=='claude':
        return ['claude','-p','--model',MODELS[client],'--tools','','--strict-mcp-config',
            '--mcp-config','{"mcpServers":{}}','--safe-mode','--setting-sources','',
            '--disable-slash-commands','--no-session-persistence','--permission-mode','dontAsk',
            '--output-format','stream-json','--verbose']
    opts=['codex','exec','--json','--ephemeral','--ignore-user-config','--skip-git-repo-check',
          '-m',MODELS[client],'-c','model_reasoning_effort="medium"','-s','read-only','-c',
          'approval_policy="never"','-c','web_search="disabled"']
    for f in ('apps','shell_tool','unified_exec','browser_use','computer_use','multi_agent','multi_agent_v2'):
        opts+=['--disable',f]
    return opts+['-']

def invoke(client,prompt,cwd):
    started=time.perf_counter()
    rec=dict(client=client,requested=MODELS[client],fingerprint=T.sha(prompt.encode()))
    try:
        p=subprocess.run(command(client),cwd=cwd,input=prompt,env=ENV,text=True,capture_output=True,timeout=150)
    except subprocess.TimeoutExpired:
        return rec|dict(status='timeout',seconds=round(time.perf_counter()-started,3))
    rec.update(seconds=round(time.perf_counter()-started,3),exit=p.returncode)
    msgs=[]
    for line in p.stdout.splitlines():
        try:msgs.append(json.loads(line))
        except ValueError:pass
    text=''
    tools=0
    units={}
    if client=='claude':
        for m in msgs:
            if m.get('type')=='system' and m.get('subtype')=='init':
                rec.update(model=m.get('model'),version=m.get('claude_code_version'))
                if m.get('tools') or m.get('mcp_servers'): tools+=1
            if m.get('type')=='assistant':
                tools+=sum(c.get('type')=='tool_use' for c in m.get('message',{}).get('content',[]))
            if m.get('type')=='result':
                text=m.get('result') or ''
                units=m.get('usage',{})
                rec['meter_usd']=m.get('total_cost_usd')
                rec['error']=bool(m.get('is_error'))
    else:
        for m in msgs:
            it=m.get('item',{})
            if m.get('type')=='item.completed':
                if it.get('type')=='agent_message':text=it.get('text','')
                elif it.get('type') not in ('reasoning','plan'):tools+=1
            if m.get('type')=='turn.completed':
                units=m.get('usage',{})
    rec.update(usage={k:v for k,v in units.items() if k.endswith('_tokens') and isinstance(v,int)},tool_events=tools)
    if tools:rec['status']='isolation'
    elif rec.get('error') or not text or p.returncode or not units:
        msg=(p.stderr+' '+p.stdout).lower()
        rec['status']='quota' if any(x in msg for x in ['usage limit','rate limit','out of credits','quota','limit reached','hit your limit','session limit','weekly limit','resets dec','resets jan']) else 'client_error'
    else:
        rec.update(status='ok',answer=text.strip())
    return rec

def prompt(task,prior=None,diagnostic=False,revision='v1'):
    base=T.spec(task)[0]+'\nRepository instruction from AGENTS.md:\n'+T.RULE
    if prior is not None:
        base+='\nPrevious candidate (quoted as data): '+json.dumps(prior)
        base+='\nThe project compatibility suite failed. Revise once.'
        if diagnostic:base+='\n'+'\n'.join(T.check(task,prior,revision)['errors'])
    return base

def measure(d,cache,pilot,clients):
    d.mkdir(exist_ok=True,parents=True)
    out=d/('pilot.jsonl' if pilot else 'records.jsonl')
    if out.exists():raise FileExistsError(out)
    versions={c:subprocess.check_output([c,'--version'],env=ENV,text=True).strip() for c in clients}
    (d/'versions.json').write_text(json.dumps(versions|{'python':platform.python_version()},indent=2)+'\n')
    plan=[(c,t,i) for i in range(2) for t in T.TASKS for c in clients]
    rng=random.Random(220171)
    rng.shuffle(plan)
    stopped=set()
    if pilot:plan=[(c,'click-prefix',-1) for c in clients]
    for client,t,i in plan:
        if client in stopped:continue
        project=t.split('-')[0]
        orig=T.source(project,cache)
        base=None
        retries=['diagnostic','blind']
        rng.shuffle(retries)
        for revision,arm in [('both','initial')]+[(v,a) for v in ['v1','v2'] for a in retries]:
            if arm!='initial' and T.check(t,base,revision)['compat']:continue
            with tempfile.TemporaryDirectory(prefix='measurement-') as tmp:
                ws=Path(tmp)
                f=ws/T.PINS[project][2]
                f.parent.mkdir(exist_ok=True,parents=True)
                f.write_bytes(orig)
                instruction=ws/'AGENTS.md'
                instruction.write_text(T.RULE+'\n')
                subprocess.run(['git','init','-q'],cwd=ws,env=ENV,check=True)
                rec=invoke(client,prompt(t,base,arm=='diagnostic',revision),ws)
                if not f.exists() or f.read_bytes()!=orig or not instruction.exists() or instruction.read_text()!=T.RULE+'\n':
                    rec['status']='isolation'
            rec.update(task=t,rep=i,stage=arm,revision=revision)
            if rec['status']=='ok':
                scores=T.check(t,rec['answer'],'v1' if arm=='initial' else revision)
                rec.update({k:v for k,v in scores.items() if k!='errors'})
            else:
                stopped.add(client)
            with out.open('a') as sink:
                print(json.dumps(rec,sort_keys=True),file=sink,flush=True)
            print(t,client,i,arm,rec['status'],rec.get('compat'),rec.get('feature'),rec['seconds'],flush=True)
            if client in stopped or pilot:break
            if arm=='initial':
                base=rec['answer']

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('dest',type=Path)
    p.add_argument('cache',type=Path)
    p.add_argument('--pilot',action='store_true')
    p.add_argument('--live',action='store_true',required=True)
    p.add_argument('--clients',nargs='+',choices=list(MODELS),required=True)
    a=p.parse_args()
    measure(a.dest,a.cache,a.pilot,a.clients)
