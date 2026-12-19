"""Integrate an expanding FRW log acceleron and the linear collisionless perturbations.
Time in H_ref^-1, spatial lengths in H_ref^-1. The illustrative H_ref does not set the potential.
"""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import expit,roots_legendre
from neutrino_log import stationary
from neutrino_kinetic import growth
from neutrino_relic import INPUT,C,T0,Relic,energy_reference,masses,momentum_grid,result

def expanding(ratio=100.,order=6,nang=14):
    ms=masses(.001,"normal");ms0=ms[2];m0=510998.95
    R=energy_reference()/INPUT["normalization"]["Omega_Lambda"]
    L,M,r=stationary(ms0,m0)
    # m=m_ref+q phi. q/H_ref is determined by the trial scalar frequency ratio.
    q=ratio/np.sqrt(M)
    vprime=lambda m:-L/(m*(1+m/m0))
    vsecond=lambda m:L*(1/m**2-1/(m+m0)**2)
    V=lambda m:L*np.log1p(m0/m)
    y,dy=momentum_grid(order);f=expit(-y)
    D=C*T0**3*y*y*dy
    mu,weights=roots_legendre(nang);weights=weights/2
    nq=len(mu)*len(y); k=0.5*ratio
    mass_velocity=3*r.b/M # dm / d(H_ref t), initialized on the moving minimum at H=H_ref.
    scalar_kinetic=mass_velocity**2/(2*q*q)
    dust=R-sum(Relic(m).rho for m in ms)-V(ms0)-scalar_kinetic
    assert dust>0
    def state(a,m,mdot):
        p=T0*y/a
        E=np.hypot(p,m);v=p/E;chi=m/E
        J=np.sum(D*f*chi)/a**3
        Jmm=np.sum(D*f*p*p/E**3)/a**3
        nu=np.sum(D*f*(E+np.hypot(p,ms[0])+np.hypot(p,ms[1])))/a**3
        hubble=np.sqrt((dust/a**3+nu+V(m)+mdot*mdot/(2*q*q))/R)
        return hubble,v,chi,J,Jmm
    # Unpaired Fourier streams for h=delta f/f'_q, physical scalar perturbation represented by delta m.
    # f'_q means derivative w.r.t. physical comoving momentum. h is in eV.
    def rhs(t,Y):
        a,m,mdot=Y[:3].real; dm,dmv=Y[3:5]; h=Y[5:].reshape(len(y),len(mu))
        H,v,chi,J,Jmm=state(a,m,mdot)
        accel=-3*H*mdot-q*q*(vprime(m)+J)
        fn=-(f*(1-f))/T0
        Jpert=np.sum(D*fn*chi*(h@weights))/a**3
        dmacc=-3*H*dmv-((k/a)**2+q*q*(vsecond(m)+Jmm))*dm-q*q*Jpert
        hdot=-1j*(k/a)*(v[:,None]*mu)*h+1j*k*(chi[:,None]*mu)*dm
        return np.r_[H*a,mdot,accel,dmv,dmacc,hdot.ravel()]
    frozen=growth([r],np.array([[q]]),np.array([[ratio**2]]),k)[0]
    init=np.zeros(5+nq,dtype=complex);init[:5]=[1,ms0,mass_velocity,1e-10,0]
    time=np.linspace(0, min(.45,19/frozen),121)
    sol=solve_ivp(rhs,(0,time[-1]),init,t_eval=time,rtol=2e-9,atol=1e-16,method="DOP853")
    assert sol.success
    a,m,mdot=sol.y[:3].real
    tracks=[];rates=[];hvals=[]
    for t,ai,mi,mv in zip(time,a,m,mdot):
        root=brentq(lambda z:vprime(z)+Relic(z,T0/ai).J,ms0/4,ms0*6,xtol=1e-15)
        tracks.append(abs(mi/root-1));sp=Relic(mi,T0/ai)
        Mnow=q*q*(vsecond(mi)+sp.Jmm)
        rates.append(growth([sp],np.array([[q]]),np.array([[Mnow]]),k/ai)[0])
        hvals.append(state(ai,mi,mv)[0])
    amp=abs(sol.y[3]);i0=np.where(time>=.50*time[-1])[0][0]
    integrated=np.trapezoid(rates[i0:],time[i0:])
    measured=np.log(amp[-1]/amp[i0])
    # General phase-seed transient is made explicit by specifying measurement interval.
    return dict(meff_over_H=ratio,k_over_H=k,initial_frozen_growth_over_H=frozen,
                background_dust_fraction=dust/R,void_offset_eV4=0.,H_final_over_H0=hvals[-1],
                last_scale_factor=a[-1],max_fraction_from_moving_minimum=max(tracks),
                measured_linear_efolds=measured,integrated_frozen_efolds=integrated,
                measured_to_frozen_ratio=measured/integrated,time_interval_H0=[time[i0],time[-1]],
                normalization="positive dust chosen for H(0)=H_ref; conditions are illustrative, scalar potential has zero additive offset",
                trajectory=dict(t=time[::4].tolist(),a=a[::4].tolist(),
                    m=m[::4].tolist(),relative_amplitude=(amp[::4]/amp[0]).tolist()))

def main():
    rows=[expanding(r) for r in [100.,1000.]]
    refined=expanding(1000.,8,20)
    conv=abs(refined["measured_linear_efolds"]/rows[-1]["measured_linear_efolds"]-1)
    assert rows[-1]["measured_linear_efolds"]>6 and rows[-1]["max_fraction_from_moving_minimum"]<.001
    assert abs(rows[-1]["measured_to_frozen_ratio"]-1)<.035 and conv<.001
    payload=dict(rows=rows,refinement_relative_change=conv,
        limits="linear perturbations of the scalar and relic sector; homogeneous self-consistent expansion with positive dust; metric perturbations suppressed for fast subhorizon modes; no nonlinear nugget prediction")
    result("expansion",payload)
    print("EXPANDING",[(r["meff_over_H"],r["last_scale_factor"],r["measured_linear_efolds"],r["measured_to_frozen_ratio"],r["max_fraction_from_moving_minimum"]) for r in rows],conv)
if __name__=="__main__":main()
