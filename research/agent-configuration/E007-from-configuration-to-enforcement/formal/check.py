"""Check proof terms and require mutations of the claimed laws to fail."""
from pathlib import Path
from subprocess import run,PIPE,STDOUT
from tempfile import TemporaryDirectory
def check(p):
 return run(['lean',str(p)],stdout=PIPE,stderr=STDOUT,text=True)
for name,mutations in {
'Dynamic':[
('drop supplement','pick i ∨ extra i','pick i'),
('change premise to any selected test','need i → pick i → valid i','pick i → valid i'),
('lose the scope restriction','possible w → passes need pick','passes need pick'),
('remove disagreement','hq : ¬q x','hq : q x'),
('reverse utility implication','(∀ w, safe w → useful w)','(∀ w, useful w → safe w)')],
'Placement':[
('ignore which outcome is valid', 'good v ∧ active v i ∧ see v i = o','active v i ∧ see v i = o'),
('treat a missing veto as evidence','∃ i, active w i ∧ ¬required good active see i (see w i)','∃ i, active w i ∧ required good active see i (see w i)'),
('drop the selected-point requirement','∃ i, s i ∧ active w i','∃ i, active w i'),
('discard shared context','fun w _ => w','fun w _ => (w.1,w.1)')],
'Observation':[
('forced release ignored','forced o ∨ gate o','gate o'),
('extra outcomes in refinement','fine f x → reach (forget f) x','reach (forget f) x → fine f x'),
('agreement vacuous','ok x → ok y','ok x → ok x')],
'Selection':[
('unilateral approval','gate o ∧ ¬veto o','gate o ∨ ¬veto o'),
('overlook competing readings','ok i x → ok j y','ok i x → ok i y'),
('forced release removed','forced o ∨ (gate o ∧ ¬veto o)','gate o ∧ ¬veto o')]
}.items():
 p=Path(__file__).with_name(name+'.lean')
 r=check(p)
 assert r.returncode==0 and 'sorry' not in r.stdout and 'axiom ' not in p.read_text(),r.stdout
 print(r.stdout.strip())
 with TemporaryDirectory() as tmp:
    for label,a,b in mutations:
        t=p.read_text()
        assert t.count(a)==1, a
        path=Path(tmp)/'Mutant.lean'
        path.write_text(t.replace(a,b))
        m=check(path)
        assert m.returncode!=0 and 'error' in m.stdout and 'unexpected token' not in m.stdout and 'failed to infer' not in m.stdout,label
        print(name, 'rejected:',label)
