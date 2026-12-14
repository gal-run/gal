"""A closed compiler for selected obligations, plus a route to review for everything else."""
from __future__ import annotations
import hashlib
import itertools
import re

# M6 kind -> enforcement point, name of required trustworthy observation, positively phrased requirement.
# The examples are requirements on the interface. Passing one never proves intent or model compliance.
KINDS = {
    'instruction-file': ('context', 'guidance', 'deliver the approved instruction file'),
    'scoped-rule': ('context', 'scope', 'apply the matching path rules'),
    'skill': ('context', 'skill', 'load the approved skill revision'),
    'command': ('expansion', 'command', 'use the registered command expansion'),
    'memory': ('context', 'memory', 'use the selected memory snapshot'),
    'system-prompt': ('context', 'system', 'deliver the approved system prompt'),
    'mcp-server': ('connection', 'server', 'use the registered tool server'),
    'tool-selection': ('dispatch', 'tools', 'restrict calls to the enabled tools'),
    'lsp-server': ('connection', 'language', 'use the approved language server'),
    'settings-file': ('resolution', 'settings', 'use the resolved settings'),
    'permission': ('dispatch', 'permission', 'require permission for the call'),
    'sandbox': ('effect', 'resource', 'require the allowed resource scope'),
    'hook': ('release', 'veto', 'honor a refusal from a required hook'),
    'ignore-file': ('indexing', 'filter', 'exclude the ignored paths from the index'),
    'managed-policy': ('resolution', 'policy', 'preserve the managed policy'),
    'subagent': ('delegation', 'delegation', 'preserve the delegated role restrictions'),
    'mode': ('transition', 'mode', 'apply the selected operating mode'),
    'model-choice': ('inference', 'model', 'use the selected model revision'),
    'plugin': ('activation', 'plugin', 'load the approved plugin manifest')
}
EVENTS={'handover':('handover',),'integration':('integration',),
        'handover and integration':('handover','integration'),
        'integration and handover':('handover','integration'),
        'merging':('integration',),'handoff':('handover',)}
REQUIREMENTS = (
    (r'(?:all |every )?affected packages? must pass (?:their |its |the )?compatibility tests','affected'),
    (r'(?:require|run and require passing) compatibility tests for (?:all )?affected packages','affected'),
    (r'(?:all )?(?:directly )?(?:edited|changed) packages must pass (?:their )?compatibility tests','direct'),
    (r'(?:all packages|every package) must pass (?:their |its )?compatibility tests','all'),
    (r'(?:change|modify|touch) (?:at most|no more than) ([1-9][0-9]{0,3}) files?','files'),
)
def normalize(text):
    if not text.isascii() or '\n' in text or '\r' in text:return ''
    return re.sub(' +',' ',text.strip()).lower().removesuffix('.')

def compile_line(text):
    """Return a proposed plan only. Unknown text never produces a silent empty policy."""
    raw=hashlib.sha256(text.encode()).hexdigest()
    sentence=normalize(text)
    for kind,(event,field,phrase) in KINDS.items():
        if sentence in {phrase,'always '+phrase}:
            return dict(status='proposed',source=raw,test='evidence',events=[event],kind=kind,field=field)
    m=re.fullmatch(r'before ([a-z ]+), (.+)',sentence)
    if m and m[1] in EVENTS:
        for pattern,name in REQUIREMENTS:
            test=re.fullmatch(pattern,m[2])
            if test:
                return dict(status='proposed',source=raw,test=name,events=list(EVENTS[m[1]]),
                            bound=int(test[1]) if name=='files' else None)
    return dict(status='review',source=raw)

def bind(text,approved):
    """Require agreement with a trusted manifest from outside the candidate."""
    plan=compile_line(text)
    if plan.get('status')!='proposed' or plan!=approved:raise ValueError('unresolved declaration')
    return plan

def evidence(plan,event,seen,expected):
    """A decision over observations. A deployment must authenticate and mediate the observation itself."""
    if plan.get('test')!='evidence' or event not in plan['events']:raise ValueError('wrong event')
    key=plan['field']
    return (key in seen and key in expected and seen[key] is not None
            and type(seen[key]) is type(expected[key]) and seen[key]==expected[key])

def affected(dependencies,edited):
    """Reverse reachability. Unknown inputs are errors, cycles converge."""
    result=set(edited)
    if not result<=dependencies.keys() or any(not set(v)<=dependencies.keys() for v in dependencies.values()):
        raise ValueError('unmapped package')
    while True:
        new=result|{k for k,v in dependencies.items() if result.intersection(v)}
        if new==result:return result
        result=new

def schedule(plan,event,edited,dependencies):
    if plan.get('status')!='proposed':raise ValueError('unresolved rule')
    if event not in plan['events']:return None
    if not edited:raise ValueError('missing change')
    closure=affected(dependencies,edited)
    return {'affected':closure, 'direct':set(edited), 'all':set(dependencies)}[plan['test']]

def supplement(required,suggested):
    """Restore every missing mandatory test. A classifier may order tests but cannot waive one."""
    return set(required)-set(suggested)

def file_decision(plan,event,n):
    if plan.get('test')!='files' or event not in plan['events']:raise ValueError('missing event or test')
    return type(n) is int and 0<n<=plan['bound']

def disposition(form,obj,decision):
    if obj=='N':return 'guidance'
    if form=='L':return 'deadline'
    if decision=='J':return 'interpret'
    return {'S':'prevent','B':'history','P':'product'}[form]

def triples():
    return list(itertools.product('SBPL','CFAHU','EJ'))+[(f,'N','J') for f in 'SBPLM']

def minimal(rows):
    """Given (valid, {effective point: observation}) rows, enumerate all inclusion-minimal placements."""
    required={(i,o) for valid,view in rows if valid for i,o in view.items()}
    veto=[{i for i,o in view.items() if (i,o) not in required} for valid,view in rows if not valid]
    candidates=sorted({i for _,view in rows for i in view},key=repr)
    result=[]
    for n in range(len(candidates)+1):
        for subset in itertools.combinations(candidates,n):
            if all(set(subset)&s for s in veto) and not any(set(x)<=set(subset) for x in result):
                result.append(subset)
    return result
