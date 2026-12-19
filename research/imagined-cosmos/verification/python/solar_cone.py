"""Stationary AdS vacua and the linear obstruction at a second open-universe light cone."""
from functools import lru_cache
from math import pi
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import kv
from solar_counts import V,DATA,MASS,load_json,write_result

PARTICLES=load_json("inputs","holonomy-inputs")
LIGHT=np.array(load_json("results","weak-texture")["masses_eV"])/1e6
NEUTRALS=np.r_[LIGHT,MASS["line_masses_MeV"]]
B0=pi*pi/90


@lru_cache(None)
def derivatives(order):
    # h^4 (m/h)^p n^j K_v(nm/h); differentiate with respect to log(h).
    terms={(2,-2,2):1.}
    for _ in range(order):
        new={}
        for (p,j,v),coef in terms.items():
            for key,value in [((p,j,v),(4-p)*coef),((p+1,j+1,abs(v-1)),coef/2),((p+1,j+1,v+1),coef/2)]:
                new[key]=new.get(key,0)+value
        terms=new
    return terms


def Fjet(h,order):
    out=-PARTICLES["neutral_bosons"]*B0*4**order*h**4
    # Three physical light masses, leading terms of the high-temperature expansion.
    # At the MeV minimum neglected O(m_light^4 log(m_light/h)) terms are below 1e-23 MeV^4.
    out+=sum(2*(4**order*B0*h**4-2**order*m*m*h*h/24+m**3*h/(12*pi)) for m in LIGHT)
    species=[(m,2,False) for m in NEUTRALS[3:]]
    species += [(PARTICLES["electron_MeV"],4,True),(PARTICLES["muon_MeV"],4,True),
                (PARTICLES["pion_charged_MeV"],-2,True),(PARTICLES["pion_neutral_MeV"],-1,False)]
    for mass,weight,twist in species:
        y=mass/h
        if y>100:continue
        n=np.arange(1,max(2,int(np.ceil(65/y))+1),dtype=float)
        signs=np.where((n%2)!=0,-1.,1.) if twist else np.ones_like(n)
        terms=derivatives(order)
        vals={v:kv(v,n*y) for _,_,v in terms}
        out+=h**4*weight/(2*pi*pi)*sum(c*y**p*np.dot(signs*n**j,vals[v]) for (p,j,v),c in terms.items())
    return out


def branch(h):
    f,d,d2=(Fjet(h,j) for j in range(3))
    rho=-f-d/2
    return dict(h_MeV=h,rho_MeV4=rho,ads_depth=h*h*d/2,omega_squared=3+d2/d if d else None)


def track(mref):
    from math import sin,cos,sqrt
    freq=mref;mass2=freq**2-1
    start=1e-5;end=pi-.002
    def rhs(t,y):return [y[1],-2/np.tan(t)*y[1]-mass2*y[0]]
    ts=np.linspace(.02,end,270)
    ode=solve_ivp(rhs,[start,end],[1-mass2*start**2/6,-mass2*start/3],rtol=2e-12,atol=2e-13,method="DOP853",dense_output=True)
    exact=np.sin(freq*ts)/(freq*np.sin(ts));actual=ode.sol(ts)[0]
    scaled=np.max(abs(np.sin(ts)*(exact-actual)))
    assert scaled<2e-10
    return dict(mass2=mass2,omega=freq,residue=sin(pi*freq)/freq,scaled_ode_error=scaled,
                near_endpoint=[dict(gap=float(z),linear_mode=float(sin(freq*(pi-z))/(freq*sin(z)))) for z in (.1,.01,.001,1e-4)],
                turnaround_mode=sin(freq*pi/2)/freq)


def main():
    root=brentq(lambda h:branch(h)["rho_MeV4"],1.75,2.15,xtol=1e-14)
    row=branch(root);omega=np.sqrt(row["omega_squared"]);tr=track(omega)
    d,d2,d3=[Fjet(root,k) for k in (1,2,3)]
    slope=(d3*d-d2*d2)/(d*d)/(2*omega)/(-d-d2/2)
    scales=load_json("results","holonomy-response")["reference_eV4"]
    rad=load_json("results","holonomy-center")["cases"][-1]["displacement"]
    # Sample along the full electron-scale family, isolating roots of the pole-free integer equation.
    grid=np.geomspace(.02,5,360)
    jets=np.array([[Fjet(h,k) for k in (1,2)] for h in grid]);roots=[]
    for n in range(2,15):
        r=(3-n*n)*jets[:,0]+jets[:,1]
        for i in np.where(r[:-1]*r[1:]<0)[0]:
            fun=lambda h:(3-n*n)*Fjet(h,1)+Fjet(h,2)
            h=brentq(fun,grid[i],grid[i+1]);br=branch(h)
            if br["ads_depth"]>0:
                roots.append(dict(n=n,**br,rho_over_reference=br["rho_MeV4"]*1e24/scales))
    history=[branch(h) for h in np.geomspace(max(.02,root*.66),root*1.3,100)]
    report=dict(zero_density_stationary=row,linear=tr,domega_drho_MeVminus4=slope,
                local_cosmological_shift=slope*scales*1e-24,nearest_integer_distance=abs(omega-round(omega)),
                initial_displacement=rad,linear_residue_actual_field=-rad*tr["residue"],
                tested_integer_roots=roots,scan_MeV=[.02,5],integers_scanned=[2,14],
                reference_eV4=scales,trajectory=history,control_integer_mode=track(3.),
                scope="One-loop lower minimum at fixed Wilson angle, three-dimensional Einstein theory. The linear pole is a perturbative failure of the exact AdS second cone and does not establish the nonlinear endpoint.")
    write_result("solar-cone",report)
    print("CONE",root,omega,tr["residue"],slope,report["local_cosmological_shift"],[(r["n"],round(r["rho_MeV4"],4)) for r in roots],flush=True)


if __name__=="__main__":main()
