"""Test the nearly massless infrared pole against a change in the constant source.

The main trace uses the exact digamma function. The independent trace shifts its
arguments and computes its asymptotic series by a recurrence for symmetric powers.
"""
from pathlib import Path
import argparse
import json
import mpmath as mp
from massive_ratio import independent_d

def exact(t0, delta):
    t=t0+delta
    z=mp.mpf('1.5')+mp.sqrt(mp.mpf('2.25')-delta)
    D=mp.re(mp.digamma(delta/z)+mp.digamma(z))-mp.log(t)
    return t*(delta-2)*D+(mp.mpf(4)/3+t0)*t+mp.mpf(1)/15-(t0+2)**2/2

def bisect(fun,lo,hi):
    fl=fun(lo)
    assert fl*fun(hi)<0
    for _ in range(112):
        mid=(lo+hi)/2
        fm=fun(mid)
        if fl*fm>0:lo,fl=mid,fm
        else:hi=mid
    return (lo+hi)/2, [mp.nstr(lo,36),mp.nstr(hi,36)]

def grid_case(mu,ws,top):
    t0=mp.mpf(12);e=mu**2
    def vacuum(d):
        return e*exact(t0,d)/(192*mp.pi**2*(t0+d))
    low=e*mp.mpf('1e-6')
    loglo,loghi=mp.log10(low),mp.log10(top)
    points=sorted(set([10**(loglo+(loghi-loglo)*i/120) for i in range(121)]+[mp.mpf(x) for x in (1,6,12,25,100) if low<x<top]))
    cached=[vacuum(d) for d in points]
    cases=[]
    for w0 in ws:
        w=mp.mpf(w0)
        def B(d):
            return 1-w*(1+d/t0)-vacuum(d)
        b=[1-w*(1+d/t0)-s for d,s in zip(points,cached)]
        roots=[]
        for i in range(len(points)-1):
            if b[i]*b[i+1]>=0:continue
            d,bracket=bisect(B,points[i],points[i+1])
            t=t0+d
            D2=independent_d(t,-1,n=48,order=16)
            S2=t*(d-2)*D2+(mp.mpf(4)/3+t0)*t+mp.mpf(1)/15-(t0+2)**2/2
            residual=abs(1-w*t/t0-e*S2/(192*mp.pi**2*t))
            assert residual<mp.mpf('1e-30')
            root=dict(delta=mp.nstr(d,25),bracket=[mp.nstr(points[i],12),mp.nstr(points[i+1],12)],
                      refined_bracket=bracket,H_over_Hcritical=mp.nstr(mp.sqrt(t0/t),26),
                      fractional_H_decrement=mp.nstr((d/t)/(1+mp.sqrt(t0/t)),20),
                      independently_derived_normalized_residual=mp.nstr(residual,10))
            if d<1:
                weight=d/(mp.mpf('1.5')+mp.sqrt(mp.mpf('2.25')-d))
                root.update(width_over_zero_mode=mp.nstr(d*32*mp.pi**2*(1-w)/e,18),
                            homogeneous_amplitude_efolds=mp.nstr(1/weight,14),
                            homogeneous_variance_efolds=mp.nstr(1/(2*weight),14))
            roots.append(root)
        cases.append(dict(w=w0,roots=roots))
    return dict(m_over_M=mp.nstr(mu,10),min_delta=mp.nstr(low,12),max_delta=mp.nstr(top,12),nodes=len(points),shifts=cases)

def run(inp,cal):
    mp.mp.dps=100
    cases=[grid_case(mp.mpf(v),inp['vacuum_fractions'],mp.mpf(inp['log_grid_upper_delta'])) for v in inp['m_over_M']]
    for c in cases:
        by={a['w']:a['roots'] for a in c['shifts']}
        assert len(by['0'])>=1 and len(by['0.5'])==2 and all(not by[v] for v in ('1','1.5','9'))
    with mp.workdps(190):
        M=mp.sqrt(mp.mpf(inp['h_SI'])/(2*mp.pi)*mp.mpf(inp['c_SI'])**5/(8*mp.pi*mp.mpf(inp['G_SI'])))/mp.mpf(inp['joule_per_eV'])
        H=mp.sqrt(mp.mpf(str(cal['observed_density_eV4']))/(3*M**2))
        e=12*(H/M)**2;leading=e/(32*mp.pi**2)
        def obsB(d):return 1-e*exact(12,d)/(192*mp.pi**2*(12+d))
        d,_=bisect(obsB,leading/2,2*leading)
        slow=d/(mp.mpf('1.5')+mp.sqrt(mp.mpf('2.25')-d))
        assert abs(d/leading-1)<mp.mpf('1e-32')
        target=dict(H_lambda_eV=mp.nstr(H,12),M_reduced_eV=mp.nstr(M,12),required_mass_eV=mp.nstr(mp.sqrt(12)*H,12),
                    delta=mp.nstr(d,12),amplitude_efolds=mp.nstr(1/slow,12),variance_efolds=mp.nstr(1/(2*slow),12),
                    homogeneous_variance_loss_in_60_efolds=mp.nstr(-mp.expm1(-120*slow),12),
                    mass_from_quoted_zero_ratio_eV=mp.nstr(mp.sqrt(3*mp.mpf('4.89707e12'))*H,12),
                    quoted_ratio_H_for_ATLAS_mass_eV=mp.nstr(mp.mpf(inp['higgs_mass_GeV'])*1e9/mp.sqrt(3*mp.mpf('4.89707e12')),13),
                    minimum_N_minimal=mp.nstr(192*mp.pi**2*M**2/(mp.mpf(61)/15*H**2),12),
                    minimal_H_over_M_times_sqrt_N_lower=mp.nstr(mp.sqrt(2880*mp.pi**2/61),12))
    ref={'control_x':2,'e1':1,'e2':-2.5,'h_squared':[.5,2]}
    for h2 in ref['h_squared']:
        assert abs(h2*h2+ref['e2']*h2+ref['e1'])<1e-15
    return dict(physical_convention='2023 F=0, with the H^0 and H^2 counterterms fixed by low-curvature matching.',grid=cases,late_scale_comparison=target,independent_published_control=ref,
                scope='Lists sign changes on a finite positive-mass grid. An even or closer pair could be missed. The homogeneous decay rate concerns field preparation at fixed H, not the stability of the metric.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args();root=Path(__file__).resolve().parents[1]/'inputs'
    body=json.dumps(run(json.loads((root/'massive-inputs.json').read_text()),json.loads((root/'axion-calibration.json').read_text())),indent=2)+'\n'
    if a.path:Path(a.path).write_text(body)
    else:print(body,end='')
