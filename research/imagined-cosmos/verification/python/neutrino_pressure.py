"""Independent improper quadrature, energy minimization, pressure cap and two-phase construction."""
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq,minimize_scalar
from scipy.special import expit
from neutrino_relic import C,T0,Relic,masses,radiation_pressure,result

def integrals(m,T):
    def scalar(y,mode):
        p=T*y;E=np.hypot(p,m);v=p/E;r=m/E;f=expit(-y);dp=C*p*p*T
        if mode=="rho":return dp*f*E
        if mode=="P":return dp*f*p*v/3
        if mode=="J":return dp*f*r
        if mode=="Jmm":return dp*f*p*p/E**3
        if y==0:return 0.
        measure=dp*f*(1-f)/(T*v)
        return measure*{"s":r*r,"b":r*p*v/3,"K":(p*v/3)**2}[mode]
    return {k:quad(scalar,0,np.inf,args=(k,),epsabs=1e-31,epsrel=3e-12,limit=180)[0]
            for k in ["rho","P","J","Jmm","s","b","K"]}

def stable_branch():
    # All derivatives at T0 are fixed before re-solving at other densities.
    m=masses(.001,"normal");r=[Relic(z) for z in m]
    c=np.array([.2,-.16,.22])/np.sqrt([z.s for z in r])
    H0=1.; bare=H0-sum(z.Jmm*q*q for z,q in zip(r,c))
    linear=-sum(z.J*q for z,q in zip(r,c))
    def values(field,T):
        spec=[Relic(v+q*field,T) for v,q in zip(m,c)]
        prime=linear+bare*field+sum(q*z.J for q,z in zip(c,spec))
        potential=linear*field+bare*field**2/2
        return spec,potential,prime
    unit=1e-8
    def equilibrate(t):
        fun=lambda z:values(unit*z,t)[2]/unit
        y=brentq(fun,-3.,3.,xtol=2e-14);phi=y*unit
        spec,V,_=values(phi,t)
        M=bare+sum(q*q*z.Jmm for q,z in zip(c,spec))
        Q=sum(q*z.b for q,z in zip(c,spec))**2/M
        K=sum(z.K for z in spec)
        return dict(phi=phi,P=sum(z.P for z in spec)-V,rho=V+sum(z.rho for z in spec),
                    h=sum(z.enthalpy for z in spec),Px=K-Q,margin=(M-sum(q*q*z.s for q,z in zip(c,spec)))/M)
    cold=equilibrate(T0*1e-5)
    base=equilibrate(T0)
    # Direct minimization of the energy, independent of the force root.
    def U(x):
        species,V,_=values(unit*x,T0*1.4)
        return (sum(z.rho for z in species)+V)/1e-14
    opt=minimize_scalar(U,bounds=(-3,3),method="bounded",options={"xatol":1e-10})
    dist=abs(unit*opt.x-equilibrate(1.4*T0)["phi"])/unit
    assert dist<2e-5 and opt.success
    branch=[equilibrate(T0*t) for t in np.geomspace(1e-5,1.8,40)]
    assert min(e["margin"] for e in branch)>0
    step=.003
    def derivative(label):
        f=lambda x:equilibrate(T0*np.exp(x/3))[label]
        return (f(-2*step)-8*f(-step)+8*f(step)-f(2*step))/(12*step)
    presserr=abs(derivative("P")/base["Px"]-1);energyerr=abs(derivative("rho")/base["h"]-1)
    assert presserr<3e-8 and energyerr<3e-8
    gain=(base["P"]-cold["P"])/radiation_pressure(T0)
    assert 0<gain<1
    return dict(direct_pressure_gain_over_cap=gain,positive_stability_margin=min(e["margin"] for e in branch),
                sampled_temperatures=len(branch),finite_difference_pressure_error=presserr,
                finite_difference_energy_error=energyerr,minimizer_scaled_distance=dist)

def coexistence():
    # E_A=2 n+0.5 n² and E_B=1+0.5 n²; pure branches cross at n=1/2.
    # Vacuum coexists with B up to n=sqrt(2), after which B is the lower convex envelope.
    n=np.linspace(0,3,6001);e=np.minimum(2*n+.5*n*n,1+.5*n*n)
    h=[]
    for i in range(len(n)):
        while len(h)>=2:
            a,b=h[-2:]
            if (e[b]-e[a])*(n[i]-n[b]) < (e[i]-e[b])*(n[b]-n[a]):break
            h.pop()
        h.append(i)
    grid=np.interp(n,n[h],e[h]);analytic=np.where(n<np.sqrt(2),np.sqrt(2)*n,1+.5*n*n)
    slopes=np.diff(e[h])/np.diff(n[h]);pressure=slopes*n[h[:-1]]-e[h[:-1]]
    error=max(abs(grid-analytic))
    assert error<1e-7 and min(pressure)>-1e-12
    return dict(pure_crossing_density=.5,pressure_left=.125,pressure_right=-.875,
                coexistence_endpoint=n[h[1]],exact_endpoint=np.sqrt(2),hull_max_abs_error=error,
                minimum_equilibrium_pressure=float(min(pressure)),grid_points=len(n))
def main():
    err=0.;ratios=[]
    for m in T0*np.array([.002,.1,1.,7.,100.,300.,2500.]):
        z=Relic(m);q=integrals(m,T0)
        err=max(err,max(abs(getattr(z,key)/v-1) for key,v in q.items()))
        ratios.append(z.K/(4*radiation_pressure(T0,1)/3))
    assert err<1e-9 and max(ratios)<=1.
    # The integrated budget saturates for three exactly massless, decoupled species.
    saturated=3*Relic(0.).P/radiation_pressure(T0)
    assert abs(saturated-1)<1e-12
    out=dict(moment_crosscheck_max_rel=err,mass_to_temperature_count=len(ratios),thermal_derivative_ratios=ratios,
             massless_saturation=saturated,stable_branch=stable_branch(),coexistence=coexistence())
    result("pressure",out);print("PRESSURE",out)
if __name__=="__main__":main()
