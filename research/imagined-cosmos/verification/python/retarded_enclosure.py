"""Independent pole brackets from the compact-sphere mode sum and spectral positivity.

Only the complementary atom and the lower threshold of the continuum enter the
interior bound. The continuum density used by the direct spectral run is absent.
"""
from pathlib import Path
import argparse,json
import mpmath as mp
from retarded_response import Response, root_delta
from retarded_spectrum import discrete

def sphere_weight(d,N):
    vol=8*mp.pi**2/3
    D=d/(mp.mpf('1.5')+mp.sqrt(mp.mpf('2.25')-d))
    s,r=discrete(D)
    def term(n):
        a=n*(n+3)+d;b=(n+1)*(n+4)+d
        return mp.mpf((n+1)*(n+2)*(n+3)*(2*n+4)**2)/(6*a**2*b**2)
    # Subtract the atom in high precision before adding the finite remainder.
    low=term(0)/(4*vol)-r/(s*(s+4))+mp.fsum(term(n) for n in range(1,N))/(4*vol)
    return low, low+1/(12*vol*(N-1)**2)

def enclosed(R,W,L,zeta=0):
    t,c,k=R.t,R.c,R.k;L=mp.mpf(L);m=t+c*L
    assert L>=0 and m>=0
    weightlo,weighthi=W
    assert weightlo>0
    clo=-c*weightlo;chi=(-c+m/(mp.mpf('2.25')+L))*weighthi
    Q0=R.reg+R.R*R.s/(R.s+L)
    common=1+k*(R.a-m*Q0)-zeta*L
    return common+k*m*L*clo/3, common+k*m*L*chi/3

def bracket(R,W):
    a=mp.mpf(0);b=-R.t/R.c
    # Find endpoints whose upper/lower determinant bounds have opposite signs.
    def locate(side):
        lo,hi=a,b
        for _ in range(100):
            m=(lo+hi)/2
            if enclosed(R,W,m)[side]<0:lo=m
            else:hi=m
        return lo if side==1 else hi
    lo=locate(1);hi=locate(0)
    assert enclosed(R,W,lo)[1]<0<enclosed(R,W,hi)[0]
    H=lambda L:2*L/(3+mp.sqrt(9+4*L))
    return dict(L_interval=[mp.nstr(lo,24),mp.nstr(hi,24)],p_interval=[mp.nstr(H(lo),19),mp.nstr(H(hi),19)],
                width_p=mp.nstr(H(hi)-H(lo),14))

def run():
    v=Path(__file__).resolve().parents[1]
    old=json.loads((v/'results/massive-pole.json').read_text())['late_scale_comparison']
    examples=[]
    for mass_s,w_s in [('1','0'),('.01','0'),('1e-10','0'),('.01','.5'),('observed','0')]:
        with mp.workdps(320 if mass_s=='observed' else 96):
            mass=mp.mpf(old['required_mass_eV'])/mp.mpf(old['M_reduced_eV']) if mass_s=='observed' else mp.mpf(mass_s)
            w=mp.mpf(w_s);d=root_delta(mass**2,w);R=Response(d,mass**2/(12+d))
            W=sphere_weight(d,256);W2=sphere_weight(d,1024)
            assert 0<W[0]<W2[0]<W2[1]<W[1]
            b=bracket(R,W2);lo,hi=map(mp.mpf,b['p_interval'])
            approx=R.crossover()[1]
            assert float(lo)-1e-14<approx<float(hi)+1e-14
            examples.append(dict(mass=mass_s,w=w_s,continuum_weight=[mp.nstr(x,18) for x in W2],
                                 sphere_cutoff=1024,direct_spectral_root=approx,**b))
    return dict(continuum_support_minimum='9/4',positive_tail='sum n>=N E_n/(4 Vol(S4)) <=1/[12 Vol(S4) (N-1)^2]',
                precision='Analytic inequalities and positive tail; gamma/digamma endpoints evaluated with high-precision round-to-nearest, not formally directed rounding.',
                brackets=examples)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args();d=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(d)
    else:print(d,end='')
