"""Finite compact Euclidean pressure, coincident Dirac propagator and source derivatives."""
from functools import lru_cache
from pathlib import Path
from math import pi
import json
import numpy as np
from scipy.integrate import quad
from scipy.special import kv,zeta
V=Path(__file__).resolve().parents[1]
def read(sub,key):return json.loads((V/sub/(key+".json")).read_text())
def save(key,data):
    (V/"results"/("micro-"+key+".json")).write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+"\n")
EW=read("inputs","micro-inputs");SOL=read("inputs","solar-inputs");SM=read("inputs","holonomy-inputs")
WEAK=read("results","weak-texture")
M=np.array(WEAK["masses_eV"]);HEAVY=np.array(WEAK["cases"]["one_keV"]["sterile_masses_eV"])
GF=SOL["GF_MeVm2"]*1e-12
MZ=EW["MZ_GeV"]*1e9;MW=EW["MW_GeV"]*1e9
B0=pi*pi/90
C8=-22*pi**4*SM["alpha_inverse"]**-2/(3**5*5**3*(SM["electron_MeV"]*1e6)**4)
GL=SOL["sin2_thetaW"]-.5;GR=SOL["sin2_thetaW"]


@lru_cache(None)
def nodes(size=52):
    t,w=np.polynomial.legendre.leggauss(size)
    edges=[0,.00001,.0005,.02,.2,1,5,16,45,100]
    p=np.concatenate([(u+l)/2+(u-l)*t/2 for l,u in zip(edges,edges[1:])])
    wt=np.concatenate([(u-l)*w/2 for l,u in zip(edges,edges[1:])])*p**2/(2*pi*pi)
    return p,wt


def kernels(y,angle=0.,size=52):
    """Return B, DB, D²B, scalar S/h³, real v in i*gamma_4*v/h^-3, D(S)/h³. D=∂log h."""
    if y>110:return np.zeros(6)
    p,wt=nodes(size);E=np.hypot(p,y)
    sym=angle in (0.,pi)
    sign=1 if angle==0. else -1
    if sym:
        Q=sign*np.exp(-E)
        minus=-np.expm1(-E) if sign==1 else 1-Q
        b=Q/minus
        log=np.log(minus)
    else:
        Q=np.exp(-E+1j*angle)
        b=Q/(1-Q);log=np.log1p(-Q)
    var=(b*(1+b)).real
    B=-wt@log.real
    s=y*(wt@(b.real/E))
    j=0. if sym else wt@b.imag
    d=y*s;d2=-2*d+y**4*(wt@(b.real/E**3+var/E**2))
    ds=y*(wt@var)
    return np.array([B,d,d2,s,j,ds])


def images(y,angle,N=2048):
    n=np.arange(1,N+1,dtype=float);t=n*y
    sel=t<720;n=n[sel];t=t[sel];cs=np.cos(n*angle);ss=np.sin(n*angle)
    k0,k1,k2=kv(0,t),kv(1,t),kv(2,t)
    fac=1/(2*pi*pi)
    B=fac*np.sum(cs*t*t*k2/n**4)
    d=fac*np.sum(cs*t**3*k1/n**4)
    d2=fac*np.sum(cs*(t**4*k0-2*t**3*k1)/n**4)
    s=d/y;v=fac*np.sum(ss*t**2*k2/n**3)
    ds=fac*np.sum(cs*y**3*k2)
    return np.array([B,d,d2,s,v,ds])


def species():
    return [(m,2,0.) for m in [*M,*HEAVY]]+[(SM["electron_MeV"]*1e6,4,pi),(SM["muon_MeV"]*1e6,4,pi),
        (SM["pion_charged_MeV"]*1e6,-2,pi),(SM["pion_neutral_MeV"]*1e6,-1,0.)]


def therm(h,size=52):
    c,l1,l2=-SM["neutral_bosons"]*B0,0.,0.
    for m,g,t in species():
        b,d,dd=kernels(m/h,t,size)[:3]
        c+=g*b;l1+=g*d;l2+=g*dd
    return np.array([c,4*c+l1,16*c+8*l1+l2,l2-2*l1])


def contact(h,size=52):
    def tad(m,t):
        q=kernels(m/h,t,size)
        return np.array([q[3],q[5]])
    light=np.array([tad(m,0.) for m in M])
    heavy=np.array([tad(m,0.) for m in HEAVY])
    f=(M/(M+HEAVY))[:,None]
    A=(1-f)*light-f*heavy
    # Frobenius norm of the anomalous active Majorana contractions is invariant
    # under the three-flavour mixing matrix. Opposite Takagi phases enter explicitly.
    nu=8*.5**2*sum(A[:,0]**2)
    dn=16*.5**2*(A[:,0]@A[:,1])
    lept=np.array([tad(m*1e6,pi) for m in [SM["electron_MeV"],SM["muon_MeV"],EW["tau_MeV"]]])
    el=-16*GL*GR*sum(lept[:,0]**2)
    de=-32*GL*GR*(lept[:,0]@lept[:,1])
    unit=2*np.sqrt(2)*GF*h**6
    return dict(neutral=unit*nu,charged=unit*el,value=unit*(nu+el),log_derivative=unit*(dn+de),
                massless_sixth=0.,charged_current_at_physical_phases=0.)


def main():
    tests=[]
    for y in [.019,.075,.5,2,12,70]:
        for phase in [0.,.37,pi,5.4]:
            q=kernels(y,phase);a=images(y,phase)
            err=max(abs(a-q));assert err<2e-13,(y,phase,err,a,q)
            tests.append(dict(y=y,phase=phase,max_absolute_error=err))
    for angle in [.3,pi/3,pi*.91,pi*1.8]:
        val=kernels(0,angle)[4]
        assert abs(val-angle*(pi-angle)*(2*pi-angle)/(12*pi*pi))<3e-14
    rows=[]
    for h in [.05,.19,.25,1,10,100,185,1e4,5e5,1.94e6,5e6]:
        ob=contact(h);rho=therm(h)[0]*h**4
        d=(contact(h*np.exp(1e-5))["value"]-contact(h*np.exp(-1e-5))["value"])/(2e-5)
        assert abs(d/ob["log_derivative"]-1)<4e-8,(h,d,ob)
        rows.append(dict(h_eV=h,free=rho,**ob))
    save("thermal",dict(tests=tests,pressure_cases=rows,kernel_max_error=max(r["max_absolute_error"] for r in tests),
        weak_constant_eVminus2=GF,scheme="Subtract decompactified vacuum and use fixed, measured pole masses. The finite double-winding term is the one-insertion weak energy; a single vacuum line renormalizes poles. Periodic neutral Majorana fields, antiperiodic charged sector, no background chemical potential."))
    print("THERMAL",rows[6],max(r["max_absolute_error"] for r in tests),flush=True)


if __name__=="__main__":main()
