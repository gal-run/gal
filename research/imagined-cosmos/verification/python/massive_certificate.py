"""Rational interval proof for the undivided minimally coupled de Sitter stress.

No floating-point number is used in the enclosure. Transcendental inputs are the
digamma recurrence, the sector error in DLMF 5.11.2, and the atanh power series.
"""
from fractions import Fraction as F
import argparse
import json
from pathlib import Path

class Interval:
    def __init__(self,lo,hi=None):
        self.lo=F(lo);self.hi=self.lo if hi is None else F(hi)
        assert self.lo<=self.hi
    def __add__(self,other):
        q=interval(other)
        return Interval(self.lo+q.lo,self.hi+q.hi)
    __radd__=__add__
    def __neg__(self):return Interval(-self.hi,-self.lo)
    def __sub__(self,other):return self+-interval(other)
    def __rsub__(self,other):return interval(other)+-self
    def __mul__(self,other):
        q=interval(other)
        v=[a*b for a in (self.lo,self.hi) for b in (q.lo,q.hi)]
        return Interval(min(v),max(v))
    __rmul__=__mul__
    def reciprocal(self):
        assert self.lo*self.hi>0
        return Interval(1/self.hi,1/self.lo)
    def __truediv__(self,other):return self*interval(other).reciprocal()
    def __rtruediv__(self,other):return interval(other)*self.reciprocal()

def interval(x):
    return x if isinstance(x,Interval) else Interval(x)

def log_unit(x):
    assert 1<=x<=2
    y=(x-1)/(x+1)
    n=12
    l=2*sum(y**(2*k+1)/(2*k+1) for k in range(n))
    return Interval(l,l+2*y**(2*n+1)/((2*n+1)*(1-y*y)))

def log_point(x):
    assert x>=1
    exponent=0
    while x>2:
        x/=2;exponent+=1
    return log_unit(x)+exponent*log_unit(F(2))

def shifted_stress(lo,hi):
    t=Interval(lo,hi); b=t+28
    logs=Interval(log_point(1+28/hi).lo,log_point(1+28/lo).hi)
    correction=-11/(2*b)-(121-2*b)/(12*b*b)-5/(t+4)-7/(t+10)-9/(t+18)
    # Complex |arg| < π/2, first omitted term |B4|/(4 |z+4|^4),
    # sec(arg/2)^5 <= 4 sqrt(2) < 6. The two shifted arguments have modulus >=4.
    return t*(t-2)*(logs+correction+Interval(-F(1,2500),F(1,2500)))+F(61,15)-F(5,3)*t

def middle():
    stack=[(F(1,16),F(4))];cert=[]
    while stack:
        l,r=stack.pop();box=shifted_stress(l,r)
        if box.lo>=F(1,8) and box.hi<F(61,15):
            cert.append((l,r,box));continue
        assert r-l>F(1,100000)
        mid=(l+r)/2
        stack.extend([(mid,r),(l,mid)])
    cert.sort(key=lambda q:q[0])
    assert cert[0][0]==F(1,16) and cert[-1][1]==4
    assert all(a[1]==b[0] for a,b in zip(cert,cert[1:]))
    return cert

def powers(u,n):
    p=[F(2),3*u]
    for _ in range(n-1):p.append(u*(3*p[-1]-p[-2]))
    return p

def large_interval(t):
    u=1/t
    p=powers(u,6)
    approx=-p[1]/2-p[2]/12+p[4]/120-p[6]/252
    factor=t*(t-2)
    raw=t*(factor*approx+F(4,3)*t-F(29,15))
    # The next digamma remainder times two is <(1/5)t^(-4).
    err=u*(1-2*u)/5
    return Interval(raw-err,raw+err)

def output():
    cells=middle();t=F(14691200000002*4+1,4)
    q=large_interval(t);g=q/(t*t*(t-2))
    linearized=[F(74,63), F(99,280)+F(184,315),F(27,14)-F(99,140),-F(27,4),F(81,14)]
    for tt in [F(4),F(16),F(10**12)]:
        v=large_interval(tt)
        assert (v.lo+v.hi)/2==sum(a/tt**i for i,a in enumerate(linearized))
    lower=F(74,63)-F(27,4)/64-F(1,20);assert lower>1
    upper=F(74,63)+F(2363,2520)/4+F(171,140)/16+F(81,14)/256+F(1,20);assert upper<2
    return dict(uniform_upper='61/15',method='Exact rational endpoints. DLMF sector remainder and digamma recurrence.',
                small=dict(interval='0 < t <= 1/16',lower=str(F(31,16)*2-F(29,15)),upper='61/15',upper_ingredient='psi(1+z) >= psi(1) > -1; -log t > 2',ingredient='psi(x) < ln(x) for real x>0, log(1+4/t)<=4/sqrt(t)'),
                middle=dict(interval='1/16 <= t <= 4',cells=len(cells),lower='1/8',smallest_lower=float(min(q[2].lo for q in cells)),largest_upper=float(max(q[2].hi for q in cells)),
                            certificate=[[str(l),str(r),str(q.lo),str(q.hi)] for l,r,q in cells]),
                large=dict(interval='4 <= t',quantity='t times stress',rational_lower=str(lower),rational_upper=str(upper),polynomial=[str(v) for v in linearized],
                           remainder='at most (1-2/t)/(5t)',limiting_coefficient='74/63'),
                reported=dict(t=str(t),scaled_lower=str(q.lo),scaled_upper=str(q.hi),g_lower=str(g.lo),g_upper=str(g.hi),
                              g_decimal=[float(g.lo),float(g.hi)]))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('path',nargs='?');arg=parser.parse_args()
    body=json.dumps(output(),indent=2)+'\n'
    if arg.path:Path(arg.path).write_text(body)
    else:print(body,end='')
