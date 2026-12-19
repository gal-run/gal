"""Physical SU(2) vacuum, analytic harmonics and independent real-angle verification."""
from pathlib import Path
import json
import mpmath as mp

ROOT=Path(__file__).resolve().parents[1]
def inputs():
    raw=json.loads((ROOT/'inputs/chiral-inputs.json').read_text())
    return {k:mp.mpf(str(v)) for k,v in raw.items() if isinstance(v,(int,float))}

def direct(t,z,e,p,mu):
    # Eq. (29), with physical m_pi, f_pi in MeV. Both outputs are in MeV^4.
    m=p['m_pi_MeV']; f=p['f_pi_MeV']; g=3/(64*mp.pi**2)
    L=mp.log(m**2/mu**2)
    l3=-(p['lbar3']+L)/(64*mp.pi**2)
    l4=(p['lbar4']+L)/(16*mp.pi**2)
    h13=p['h1_minus_h3_minus_l4']+l4
    pion2=m*m*mp.sqrt(1-4*z/(1+z)**2*mp.sin(t/2)**2)
    lo=-pion2*f*f
    first=-2*m*m/f**2*(l3+l4-((1-z)/(1+z))**2*e-g*L)
    second=pion2/f**2*(h13+l3+4*z*z/(1+z)**4*(m*m/pion2)**4*mp.sin(t)**2*e
                          -g*(mp.log(pion2/mu**2)-mp.mpf('.5')))
    return lo,lo*(1+first+second)

def parts(n,z,e,p):
    if n<2:raise ValueError('The simplified formula requires n >= 2.')
    m=p['m_pi_MeV']; f=p['f_pi_MeV']; d=(1-z)/(1+z); h=m*m/(f*f)
    norm=2*z**n*mp.binomial(mp.mpf('.5'),n)*mp.hyp2f1(-mp.mpf('.5'),n-mp.mpf('.5'),n+1,z*z)/(1+z)
    lo=-m*m*f*f*norm
    T=(4*p['lbar4']-p['lbar3'])/(64*mp.pi**2)-d*d*e
    ren=-2*h*T*lo
    pole=2*m**4*d*e*(-z)**n
    n=mp.mpf(n)
    loop=m**4*3/(64*mp.pi**2)*(-z)**int(n)/(1+z)**2*(1/(n*(n-1))-z*z/(n*(n+1)))
    return lo,ren,pole,loop

def direct_replica(n,z,e,p,dps):
    with mp.workdps(dps):
        def sector(x):
            return direct(x,z,e,p,p['mu_MeV'])[1]
        energy=lambda t:mp.fsum(sector((2*k*mp.pi+t)/n) for k in range(n))
        return mp.mpf(10)**24*(energy(0)-energy(mp.pi))

def spectral(n,z,e,p):
    harmonics=[parts(j*n,z,e,p) for j in range(1,11)]
    # Signed V(0)-V(pi/N); independent of any additive constant.
    F=mp.mpf(10)**24
    lo=2*n*F*mp.fsum(v[0] for v in harmonics[::2])
    full=2*n*F*mp.fsum(sum(v) for v in harmonics[::2])
    cur=-n*F*mp.fsum((j*n)**2*sum(v) for j,v in enumerate(harmonics,1))
    # Absolute tail derivative bound. For ell7>=0, n>=2 and positive prefactor,
    # all pieces of the full cosine coefficient after combining renormalization have
    # common sign. The binomial estimate bounds the LO factors. For the logarithm
    # bound the decreasing rational numerator and use an upper factor 1/(1-z^2).
    zcap=z**n; C=max((2-mp.sqrt(1-z*z))/mp.sqrt(1-z*z),1/(1-z*z))
    bound=C*zcap*(4-3*zcap+zcap*zcap)/(1-zcap)**3
    lo1,r1,pole,log=harmonics[0]
    assert lo1*(lo1+r1)>0 and lo1*pole>=0 and lo1*log>=0
    return dict(N=n,lo_eV4=float(lo),nlo_eV4=float(full),lo_over_observed=float(abs(lo)/p['observed_density_eV4']),
                nlo_over_observed=float(abs(full)/p['observed_density_eV4']),curvature_at_zero_eV4=float(cur),
                correction_over_lo=float(full/lo-1),first_renorm_over_lo=float(r1/lo1),
                first_pole_over_lo=float(pole/lo1),first_loop_over_lo=float(log/lo1),higher_derivative_tail_cap=float(bound))

def main():
    mp.mp.dps=155;p=inputs();z=p['quark_ratio'];e=p['ell7_published'];m=p['m_pi_MeV'];f=p['f_pi_MeV']
    cases=[]
    for label,zz,ee in [('2016_paper',p['quark_ratio_paper'],p['ell7_2016']),
                        ('2021_lattice',z,p['ell7_2021']),('2026_published',z,e),
                        ('2026_minus_one_sigma',z,e-p['ell7_published_sigma']),
                        ('2026_plus_one_sigma',z,e+p['ell7_published_sigma'])]:
        rows=[spectral(n,zz,ee,p) for n in range(5,171)]
        keys=(120,121);selected=[rows[n-5] for n in keys]
        closest=sorted(rows,key=lambda v:abs(mp.log(v['nlo_over_observed'])))[:2]
        l0,v0=direct(0,zz,ee,p,p['mu_MeV']);lp,vp=direct(mp.pi,zz,ee,p,p['mu_MeV'])
        chi=mp.diff(lambda t:direct(t,zz,ee,p,p['mu_MeV'])[1],0,2)
        chiref=zz/(1+zz)**2*m*m*f*f*(1+2*m*m/(f*f)*(p['h1_minus_h3_minus_l4']+
            (zz*zz-6*zz+1)/(1+zz)**2*ee))
        assert abs(chi/chiref-1)<mp.mpf('1e-130')
        cases.append(dict(name=label,z=float(zz),ell7=float(ee),single_width_correction=float((vp-v0)/(lp-l0)-1),
                         susceptibility_MeV_4throot=float(chi**mp.mpf('.25')),
                         first_order_uncontrolled_N=next(v['N'] for v in rows if abs(v['correction_over_lo'])>=1),
                         nearest_two=[(v['N'],v['nlo_over_observed']) for v in closest],selected=selected,
                         sweep=rows if label=='2026_published' else []))
    checks=[]
    for n in (5,9,24,60,120,121,125,170):
        v=spectral(n,z,e,p)
        a=direct_replica(n,z,e,p,135); b=direct_replica(n,z,e,p,167)
        ref=2*n*mp.mpf(10)**24*sum(sum(parts(j*n,z,e,p)) for j in range(1,51,2))
        err=abs(b/ref-1);stable=abs(a/b-1)
        assert err<mp.mpf('1e-54') and stable<mp.mpf('1e-65'), (n,float(err),float(stable))
        checks.append(dict(N=n,direct_signed_eV4=float(b),relative_vs_50_harmonics=float(err),precision_change=float(stable)))
    for mu in (500,1000):
        for t in (mp.mpf('.31'),mp.mpf('2.91')):
            assert abs(direct(t,z,e,p,mu)[1]/direct(t,z,e,p,770)[1]-1)<mp.mpf('1e-141')
    # Grid Fourier transform samples the single-sector function; it uses neither a replica difference nor the coefficient formula.
    n=120; L=512
    projection=2*mp.fsum(direct(2*mp.pi*j/L,z,e,p,770)[1]*mp.cos(2*mp.pi*n*j/L) for j in range(L))/L
    cerr=abs(projection/sum(parts(n,z,e,p))-1);assert cerr<mp.mpf('1e-80')
    lead=2*mp.sqrt(mp.pi)*(m/f)**2*e*mp.sqrt((1-z)/(1+z))
    ratios=[]
    for n in (60,120,240,1000,5000):
        lo,_,pole,_=parts(n,z,e,p);ratios.append([n,float((pole/lo)/(lead*n**mp.mpf('1.5')))])
    print(json.dumps(dict(cases=cases,replica_checks=checks,grid_project_relative_error=float(cerr),
                          pole_asymptotic_prefactor=float(lead),asymptotic_ratio_checks=ratios),indent=2))
if __name__=='__main__':main()
