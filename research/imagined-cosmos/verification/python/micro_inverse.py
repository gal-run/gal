"""Absolute-neutrino-mass inversion and a minimal two-singlet Dirac rival."""
from functools import lru_cache
import numpy as np
from scipy.optimize import brentq
from micro_thermal import B0,kernels,read,save
from micro_neutrino import masses,osc


def sectors(m,dof,h,order=44):
    a=-4*B0;b=c=0.
    for mass,g in zip(m,dof):
        f,p,q=kernels(mass/h,0.,order)[:3] if mass else (B0,0,0)
        a+=g*f;b+=g*p;c+=g*q
    return np.array([a,4*a+b,16*a+8*b+c])


def near(m,g,n):
    lo=.012*max(m);hi=4*max(m)
    hs=np.geomspace(lo,hi,100);values=np.array([sectors(m,g,h) for h in hs])
    gaps=values[:,2]+(3-n*n)*values[:,1]
    rows=[]
    for i in np.where(gaps[:-1]*gaps[1:]<0)[0]:
        def gap(l):
            f,d,dd=sectors(m,g,np.exp(l))
            return dd+(3-n*n)*d
        h=np.exp(brentq(gap,np.log(hs[i]),np.log(hs[i+1]),xtol=5e-15))
        f,d,dd=sectors(m,g,h)
        if d>1e-13:
            rows.append(dict(h_eV=h,rho_eV4=-(f+d/2)*h**4,DF=d*h**4))
    return rows


def laboratory(m,o):
    a=osc[o];s12=osc["solar"]["s12"];s13=(1-np.sqrt(1-a["sin2_2theta13"]))/2
    p=np.array([(1-s12)*(1-s13),s12*(1-s13),s13])
    mee=p*m
    return dict(sum_eV=float(sum(m)),m_beta_eV=np.sqrt(p@m**2),m_bb_eV=[max(0,2*max(mee)-sum(mee)),sum(mee)])


def main():
    ref=read("results","holonomy-response")["reference_eV4"];out={};minimal={}
    for o in ["normal","inverted"]:
        ds=osc["solar"]["d21"];atm=abs(osc[o]["d32"])
        g=np.full(3,2);gs=np.full(3,4);gs[0 if o=="normal" else 2]=2
        minimal[o]={}
        for variant,sp in [("rank_two_majorana",g),("minimal_dirac_two_singlets",gs),("extra_massless_dirac_partner",np.full(3,4))]:
            m=masses(o,ds,atm)
            levels={str(n):near(m,sp,n) for n in [4,5,6]}
            band=[]
            for d in [-osc["solar"]["d21_sigma"],osc["solar"]["d21_sigma"]]:
                for a in [-.00003,.00004]:
                    band+=near(masses(o,ds+d,atm+a),sp,5)
            minimal[o][variant]=dict(spin_dof=sp.tolist(),levels=levels,lab=laboratory(m,o),
                fifth_variations_eV4=[min(q["rho_eV4"] for q in band),max(q["rho_eV4"] for q in band)] if band else None)
        @lru_cache(None)
        def at(m0):
            m=masses(o,ds,atm,m0)
            # Select the high-h, negative-potential stationary minimum. Find every
            # sign change on the bracket to keep topology distinct from a root guess.
            hh=np.geomspace(max(4e-5,.006*max(m)),max(m)*3,90)
            def f(h):
                a,b,_=sectors(m,g,h)
                return (2*a+b)*h**4+2*ref
            ff=[f(q) for q in hh]
            cand=[]
            for i in np.where(np.array(ff[:-1])*ff[1:]<0)[0]:
                root=np.exp(brentq(lambda l:f(np.exp(l)),np.log(hh[i]),np.log(hh[i+1]),xtol=5e-15))
                a,b,c=sectors(m,g,root)
                if b>0:cand.append((root,np.sqrt(3+c/b)))
            assert len(cand)==1,(o,m0,cand)
            return cand[0]
        ms=np.r_[0,np.geomspace(1e-6,.45,145)];rows=[[mm,*at(mm)] for mm in ms];ws=np.array(rows)[:,2]
        fitted=[]
        for n in range(2,12):
            for i in np.where((ws[:-1]-n)*(ws[1:]-n)<0)[0]:
                root=brentq(lambda m:at(m)[1]-n,ms[i],ms[i+1],xtol=5e-16)
                h,om=at(root);m=masses(o,ds,atm,root);r=near(m,g,n)
                assert min(abs(q["rho_eV4"]/ref-1) for q in r)<3e-7
                fitted.append(dict(n=n,m0_eV=root,h_eV=h,omega=om,**laboratory(m,o)))
        base=near(masses(o,ds,atm),g,5)[0]["rho_eV4"]
        slope=[(near(masses(o,ds,atm,shift),g,5)[0]["rho_eV4"]-base)/shift**2 for shift in [1e-5,3e-6,1e-6]]
        out[o]=dict(fixed_density_frequency=rows,omega_range_sampled=[min(ws),max(ws)],mass_intersections=fitted,
                    d_rho5_d_lightest_squared_at_zero=slope,endpoint_mbeta_eV=laboratory(masses(o,ds,atm),o)["m_beta_eV"])
    doc=dict(majorana=out,discrete_spectra=minimal,reference_eV4=ref,
        scheme="Massless Weyl field is two polarizations. A massive Dirac field is four. The two-singlet Dirac model has one massless active Weyl field and two massive Dirac pairs. Only the absolute mass inversion uses the measured cosmological density as a target; any resulting lightest mass is fitted.")
    save("inverse",doc)
    print("SPECTRA",[(o,k,[x["rho_eV4"]/ref for x in v["levels"]["5"]]) for o,c in minimal.items() for k,v in c.items()],flush=True)
    print("INVERSE",[(o,r["omega_range_sampled"],r["mass_intersections"],r["d_rho5_d_lightest_squared_at_zero"]) for o,r in out.items()],flush=True)


if __name__=="__main__":main()
