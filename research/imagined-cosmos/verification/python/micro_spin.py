"""Enumerate the discrete Dirac/Majorana sectors, then test inversely fitted absolute masses."""
from itertools import product
from math import pi
import numpy as np
from scipy.optimize import brentq,root
from micro_thermal import B0,SM,kernels,read,save
from micro_neutrino import masses,osc
from micro_inverse import sectors,near


def laws(x,h,g):
    f,d,dd=sectors(x,g,h)
    return -(f+d/2)*h**4,(dd-22*d),f,d


def admissible(m,g,rho,mode=5):
    x=m[m>0];lo=min(x)*.015;hi=4*max(m)
    def grad(l):return sectors(m,g,np.exp(l))[1]
    a,b=np.log(lo),np.log(hi)
    if grad(a)>=0:return None
    c=brentq(grad,a,b,xtol=2e-13);h=np.exp(c)
    crit=-sectors(m,g,h)[0]*h**4
    if crit<=rho:return None
    def gap(l):return laws(m,np.exp(l),g)[0]-rho
    h=np.exp(brentq(gap,c,b,xtol=2e-13));f,d,dd=sectors(m,g,h)
    return h,dd+(3-mode**2)*d


def observables(o,ms,g):
    s=osc[o];p13=(1-np.sqrt(1-s["sin2_2theta13"]))/2;p12=osc["solar"]["s12"]
    p=np.array([(1-p12)*(1-p13),p12*(1-p13),p13])
    mee=p*ms*(np.asarray(g)==2)
    return dict(sum_eV=sum(ms),m_beta_eV=np.sqrt(p@ms**2),
                light_exchange_mbb_eV=[max(0,2*max(mee)-sum(mee)),sum(mee)])


def physical_solution(o,g,m0,h,ds,atm,rho):
    m=masses(o,ds,atm,m0);dt=.0002
    def j(t):return sectors(m,g,h*np.exp(t))
    f,d,d2=j(0)
    d3=4*d2+(j(dt)[2]-j(-dt)[2])/(2*dt)
    cubic=(8*d+6*d2+d3)/(np.sqrt(2)*d)
    slope=(d3*d-d2*d2)/(10*d*d*(-d-d2/2)*h**4)
    rr=-(f+d/2)*h**4;assert abs(rr/rho-1)<5e-6 and abs(3+d2/d-25)<2e-7
    ob=observables(o,m,g);kappa=np.sqrt(-f*h**4-rho)/SM["reduced_planck_eV"]
    return dict(m0_eV=m0,h_eV=h,circumference_um=SM["hbarc_eV_um"]/h,rho_eV4=rr,**ob,
                g_cubic=cubic,second_order_residue=-pi*cubic/500,retuning_eV4=-cubic/(100*slope),
                open_patch_comoving_turnaround_Gyr=pi*6.582119569e-16/(2*kappa*31557600e9))


def main():
    ref=read("results","holonomy-response")["reference_eV4"];out={}
    mgrid=np.r_[0.,np.geomspace(1e-6,.45,95)]
    for o in ["normal","inverted"]:
        ds=osc["solar"]["d21"];atm=abs(osc[o]["d32"]);rows=[]
        for spin in product([2,4],repeat=3):
            g=np.array(spin)
            key="".join("M" if j==2 else "D" for j in spin)
            def val(m,ds=ds,atm=atm,r=ref):
                a=admissible(masses(o,ds,atm,m),g,r)
                return a[1] if a else 1.
            ms0=masses(o,ds,atm);prior=near(ms0,g,5) if g[np.argmin(ms0)]==2 else []
            fs=[val(q) for q in mgrid];fitted=[]
            for i in np.where(np.array(fs[:-1])*fs[1:]<0)[0]:
                m0=brentq(val,mgrid[i],mgrid[i+1],xtol=1e-15)
                h,_=admissible(masses(o,ds,atm,m0),g,ref)
                r=physical_solution(o,g,m0,h,ds,atm,ref)
                tests=[]
                for solar,atm0,den in product([ds-.0000012,ds+.0000012],[atm-.00003,atm+.00004],[2e-11,3.5e-11]):
                    def eq(v):
                        mm,hh=np.exp(v);A,GG,_,_=laws(masses(o,solar,atm0,mm),hh,g)
                        return [(A-den)/(hh**4),GG]
                    sol=root(eq,np.log([m0,h]),tol=3e-13)
                    mm,hh=np.exp(sol.x)
                    assert max(abs(np.array(eq(sol.x))))<1e-11
                    ob=observables(o,masses(o,solar,atm0,mm),g)
                    tests.append(dict(solar=solar,atmospheric=atm0,density=den,m0_eV=mm,h_eV=hh,**ob))
                r["corner_sensitivity"]=tests;fitted.append(r)
            rows.append(dict(sector=key,spin=list(spin),massless_fifth=prior,fitted=fitted))
        out[o]=rows
    lab=read("inputs","weak-inputs")["flavour"]
    save("spin",dict(orderings=out,reference_eV4=ref,lab_beta_limit_eV=osc["comparison_only"]["beta_limit_eV"],
        lab_xenon_mbb_ceiling_eV=lab["xenon_mbb_upper_eV"],scope="M is a two-polarization Majorana eigenstate (one Weyl when massless), D a four-polarization Dirac eigenstate, in the conventional mass order 1,2,3. Only Majorana masses contribute to light-neutrino exchange. No extra short-range double-beta operator assumed. All spin choices are model hypotheses. The free absolute mass and spin are not independent scale predictions. Error corners are sensitivities, not joint confidence intervals."))
    for o,rows in out.items():
        print("SPINS",o,[(r["sector"],[x["rho_eV4"]/ref for x in r["massless_fifth"]],[(v["m0_eV"],v["m_beta_eV"],v["light_exchange_mbb_eV"],v["second_order_residue"]) for v in r["fitted"]]) for r in rows],flush=True)


if __name__=="__main__":main()
