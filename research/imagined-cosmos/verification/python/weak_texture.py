"""Fixed-entry Majorana texture, exact six-mass calibration and both branches of its barrier inverse."""
from functools import lru_cache
from math import log
import mpmath as mp
import numpy as np
import sympy as sp
from scipy.integrate import quad
from scipy.optimize import brentq
from phase_matrix import Phase, reference
from weak_heavy import INPUT, save


def orientation(t, roots):
    l,m,n=roots
    d=m+(n-m)*t
    a=l+m+n-d
    b2=(a-l)*(a-m)*(a-n)/(d-a)
    c2=(d-l)*(d-m)*(d-n)/(a-d)
    return a,b2,c2,d


def amplitude(t, eig):
    a,b2,c2,d=orientation(t,eig)
    return -4*a*d*b2*c2


def stationary(roots):
    v=sp.Symbol("v")
    # Restrict the input convention to the stored decimal eigenvalues. Then all stationary points are isolated exactly.
    exact=[sp.Rational(mp.nstr(x,65)) for x in roots]
    k=sp.cancel(amplitude(v,exact))
    p=sp.Poly(sp.fraction(sp.cancel(sp.diff(k,v)))[0],v)
    ivals=p.intervals(eps=sp.Rational(1,10**37),inf=0,sup=1)
    assert all(mult==1 and 0<a<b<1 for (a,b),mult in ivals),ivals
    cuts=[(mp.mpf(str(sp.N(a,73))),mp.mpf(str(sp.N(b,73)))) for (a,b),_ in ivals]
    assert len(cuts)==1,cuts
    return (cuts[0][0]+cuts[0][1])/2,[[mp.nstr(z,40) for z in b] for b in cuts]


def radial(k, masses, heavy,scale):
    # x=q/(q+scale^2) compactifies the Euclidean radial integral. Factor out k before integrating.
    poles=np.array([(float(z/scale))**2 for z in [*masses,*heavy]])
    def f(x):
        t=x/(1-x);qratio=t**3/np.prod(t+poles);z=k*qratio
        return t*qratio/(1-x)**2*(np.log1p(z)/z if z else 1.)
    points=sorted(set(a/(1+a) for a in poles))
    return quad(f,0,1,points=points,epsabs=5e-14,epsrel=2e-12,limit=220)[0]*2/(32*np.pi**2)


def momentum_mp(k,masses,heavy,scale):
    poles=[(a/scale)**2 for a in [*masses,*heavy]]
    def f(q):
        if q==0:return 0
        u=q**3/mp.fprod(q+a for a in poles);z=k*u
        return q*u*(mp.log1p(z)/z if z else 1)
    return 2/(32*mp.pi**2)*mp.quad(f,sorted(set([0,*poles,1,mp.inf])))


def exact_root(f,lo,hi):
    left=f(lo)
    assert left*f(hi)<=0
    for _ in range(280):
        mid=(lo+hi)/2;val=f(mid)
        if val==0:return mid
        if val*left<=0:hi=mid
        else:lo=mid
    return (lo+hi)/2


def full_matrix_check(eig,mass,D):
    rng=np.random.default_rng(9182)
    unitary=np.linalg.qr(rng.normal(size=(3,3))+1j*rng.normal(size=(3,3)))[0]
    base=None;maxlab=0.;maxdet=0.;maxosc=0.;maxtrace=0.
    for f in (.123,.5,.943):
        a,b2,c2,d=[float(z) for z in orientation(f,eig)];b,c=np.sqrt([b2,c2])
        R=np.array([[a,b,0],[b,0,c],[0,c,d]],complex)
        val,O=np.linalg.eigh(R.real);G=D*unitary@O.T
        block=np.block([[np.zeros((3,3)),G],[G.T,R]])
        transform=np.block([[np.eye(3),np.zeros((3,3))],[np.zeros((3,3)),O]])
        canonical=transform.T@block@transform
        if base is None:base=canonical
        maxlab=max(maxlab,float(np.max(abs(canonical-base))))
        light=np.sort(np.linalg.svd(block,compute_uv=False))[:3]
        maxosc=max(maxosc,float(np.max(abs(light-np.sort(np.array(mass,dtype=float))))))
        for angle in (.4,1.3,np.pi):
            R1=R.copy();R1[2,2]*=np.exp(1j*angle)
            full=block.copy();full[3:,3:]=R1
            L=block@block.conj().T;L1=full@full.conj().T
            maxtrace=max(maxtrace,abs(float(np.trace(L@L-L1@L1).real)))
            for q in (.05,.24,.9):
                ratio=1+float(amplitude(f,eig))*(1-np.cos(angle))/2*q**3/np.linalg.det(q*np.eye(6)+L).real
                numeric=np.exp(np.linalg.slogdet(q*np.eye(6)+L1)[1]-np.linalg.slogdet(q*np.eye(6)+L)[1])
                maxdet=max(maxdet,abs(ratio-numeric))
    assert max(maxlab,maxdet,maxosc,maxtrace)<1e-13
    return dict(common_lab_matrix_residual=maxlab,determinant_ratio_residual=maxdet,
                light_mass_residual=maxosc,fourth_mass_sum_residual=maxtrace)


def case(D,masses):
    rho=mp.mpf(str(reference()));Hs=[D**2/m for m in masses];scale=max(Hs)
    singlets=sorted((h-m)/scale for m,h in zip(masses,Hs))
    roots=[-singlets[2],singlets[0],singlets[1]]
    tmax,cuts=stationary(roots);kmax=amplitude(tmax,roots)
    f0=radial(0.,masses,Hs,scale);fmax=radial(float(kmax),masses,Hs,scale)
    mcheck=momentum_mp(kmax,masses,Hs,scale);derivative=momentum_mp(mp.mpf(0),masses,Hs,scale)
    assert abs(float(mcheck)/fmax-1)<3e-11 and abs(float(derivative)/f0-1)<3e-11
    maxgap=scale**4*kmax*mcheck
    sol=[]
    if maxgap>=rho:
        get_k=lambda logk:log(float(scale)**4)+logk+log(radial(np.exp(logk),masses,Hs,scale))-log(float(rho))
        k=mp.exp(mp.mpf(str(brentq(get_k,-600,log(float(kmax)),xtol=9e-14))))
        for lo,hi in [(mp.mpf(0),tmax),(tmax,mp.mpf(1))]:
            t=exact_root(lambda x:amplitude(x,roots)-k,lo,hi)
            bar=scale**4*amplitude(t,roots)*momentum_mp(k,masses,Hs,scale)
            assert abs(bar/rho-1)<mp.mpf("3e-12")
            sol.append(dict(t=mp.nstr(t,60),one_minus_t=mp.nstr(1-t,60),
                            reference_ratio=float(bar/rho)))
    profile=[dict(t=i/100,K_over_max=float(amplitude(mp.mpf(i)/100,roots)/kmax)) for i in range(101)]
    # Independent six-dimensional eigensystem after scaling masses by max(H_i).
    residual=full_matrix_check(roots,[m/scale for m in masses],float(D/scale)) if D<10 else None
    return dict(Dirac_mass_eV=float(D),sterile_masses_eV=list(map(float,Hs)),
        max_light_heavy_mixing_probability=float(max(m/(m+h) for m,h in zip(masses,Hs))),
        calibrated_signed_singlet_eigenvalues_over_scale=list(map(float,roots)),calibration_scale_eV=float(scale),
        stationary_enclosure_decimal=cuts,stationary_t=float(tmax),Kmax_over_scale6=float(kmax),
        maximum_barrier_eV4=float(maxgap),maximum_over_reference=float(maxgap/rho),zero_attainable_at_endpoints=True,
        matched_orientations=sol,profile=profile,independent_quadrature_ratio=float(mcheck)/fmax,
        six_by_six=residual)


def main():
    mp.mp.dps=90
    m=Phase("inverted");shift=m.match(m.cos,2)
    masses=[mp.mpf(str(z)) for z in np.sqrt(shift+m.offset)]
    electron=mp.mpf(INPUT["flavour"]["electron_MeV"])*1_000_000
    results={}
    for key,D in [("one_eV",mp.mpf(1)),("one_keV",mp.mpf(1000)),("electron_yukawa",electron)]:
        results[key]=case(D,masses)
        r=results[key]
        print("TEXTURE",key,r["maximum_over_reference"],r["stationary_t"],r["matched_orientations"],r["six_by_six"],flush=True)
    save("texture",dict(cases=results,masses_eV=list(map(float,masses)),
          reference_eV4=reference(),lab_phase="real matrix, negative first and positive third diagonal; largest potential at calibration",
          scope="One-loop relative energy, fixed-entry support and Dirac alignment; equality to electron Yukawa is an illustrative hypothesis. Absolute vacuum counterterm is independent."))


if __name__=="__main__":
    main()
