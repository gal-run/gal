"""Generate the real-interval proof in Lean with independent dyadic bounds on log."""
from fractions import Fraction as Q
import argparse,json
from pathlib import Path

def lower_power(x):
    q=x**64
    k=q.numerator.bit_length()-q.denominator.bit_length()
    if 2**k>q:k-=1
    assert 2**k<=q<2**(k+1)
    return k

def neg(t):
    return 11/(2*(t+28))+121/(12*(t+28)**2)+5/(t+4)+7/(t+10)+9/(t+18)

def certificate():
    pending=[(Q(1,16),Q(4))];out=[]
    while pending:
        l,r=pending.pop()
        i=lower_power(1+28/r);j=lower_power(1+28/l)+1
        lo=Q(i,64)*Q(693,1000)-neg(l)+1/(6*(r+28))-Q(1,2500)
        hi=Q(j,64)*Q(694,1000)-neg(r)+1/(6*(l+28))+Q(1,2500)
        floor=(l-2)*(r*hi if l<=2 else l*lo)+Q(61,15)-5*r/3
        top=max(Q(0),(r-2)*(r*hi))+Q(61,15)-5*l/3
        if lo>=0 and floor>=Q(1,16) and top<Q(61,15):
            out.append((l,r,i,j,floor));continue
        assert r-l>Q(1,10000)
        m=(l+r)/2;pending.extend([(m,r),(l,m)])
    return sorted(out)

def lean_code(cells):
    s=['','theorem middle_stress (t D : ℝ) (lower : 1/16≤t) (upper : t≤4)',
       '    (err : |D+3/t-midCenter t|≤1/2500) : 1/16≤ stress t D ∧ stress t D<61/15 := by']
    for k,(l,r,i,j,floor) in enumerate(cells):
        last=k==len(cells)-1
        if not last:s.append(f'  by_cases cap{k} : t≤({r})')
        prefix='  ' if last else '  · '
        low='lower' if k==0 else f'floor{k}'
        high='upper' if last else f'cap{k}'
        s.append(prefix+f'apply mid_cell t D ({l}) ({r}) {i} {j} (by norm_num) {low} {high} (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]')
        if not last:s.append(f'  have floor{k+1} : ({r}:ℝ)≤t := le_of_lt (lt_of_not_ge cap{k})')
    return '\n'.join(s)+'\n'

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--lean');p.add_argument('--output');arg=p.parse_args()
    q=certificate();data=dict(cells=len(q),certified_floor='1/16',minimum_exact=str(min(v[-1] for v in q)),tiles=[[str(l),str(r),i,j] for l,r,i,j,_ in q])
    if arg.lean:Path(arg.lean).write_text(lean_code(q))
    result=json.dumps(data,indent=2)+'\n'
    if arg.output:Path(arg.output).write_text(result)
    else:print(result,end='')
