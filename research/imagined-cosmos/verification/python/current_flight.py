"""Integrate the two physical characteristics, including an independent clock-domain ray solve."""
import json
from pathlib import Path
import mpmath as mp
import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.optimize import brentq
ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/"inputs/current-cones.json").read_text())
MPC_KM=3.0856775814913673e19
MYR_S=365.25*86400*1e6

def rate(z,om,background):
    if background=="Octic":return np.sqrt(om*(1+z)**3+(1-om)*(1-(1/11)/(1+z)**3)/(1-1/11))
    return np.sqrt(om*(1+z)**3+1-om)
def ray(zs,v,H0,om,background="Lambda"):
    def I(x,y,n):return quad(lambda z:(1+z)**n/rate(z,om,background),x,y,epsabs=3e-16,epsrel=3e-13)[0]
    path=I(0,zs,0);fit=path/I(0,zs,2)
    za=brentq(lambda z:v*I(z,zs,2)-path,-.15,zs,xtol=1e-17,rtol=1e-14)
    lag=I(0,za,-1)*MPC_KM/H0/MYR_S
    # Independent initial-value calculation in scalar-clock time. Integrate
    # a'=a^4 H (E_clock=1), x_light'=a² and x_wave'=v to the photon today.
    def rhs(t,y):
        a=y[0];return [a**4*rate(1/a-1,om,background),a*a,v,a**3]
    def today(t,y):return y[0]-1
    today.terminal=True;today.direction=1
    sol=solve_ivp(rhs,[0,1.4],[1/(1+zs),0,0,0],events=today,method="DOP853",rtol=3e-13,atol=1e-15,dense_output=True,max_step=.01)
    assert sol.success and len(sol.t_events[0])==1
    clock=sol.t_events[0][0];dist=sol.y_events[0][0,1];tw=dist/v
    if tw<=clock:
        at=sol.sol(tw);dt=sol.y_events[0][0,3]-at[3]
    else:
        ext=solve_ivp(rhs,[clock,tw],sol.y_events[0][0],rtol=3e-13,atol=1e-15,method="DOP853")
        dt=sol.y_events[0][0,3]-ext.y[3,-1]
    other=dt*MPC_KM/H0/MYR_S
    return dict(z=zs,C=v,matched_C=fit,arrival_redshift=za,lag_Myr=lag,clock_ode_lag_Myr=other,
                solver_error_Myr=abs(other-lag),light_comoving_Mpc=path*299792.458/H0)
def precision(zs,H0,om,intrinsic,observed,power=2):
    mp.mp.dps=52
    z,h,m,L,T=map(lambda x:mp.mpf(str(x)),[zs,H0,om,intrinsic,observed]);h/=mp.mpf(str(MPC_KM))
    def I(lo,hi,n):
        return mp.quad(lambda zz:(1+zz)**n/mp.sqrt(m*(1+zz)**3+1-m),[lo,hi])
    # Use the measured photon arrival as epoch 0. Gamma emission follows the merger by L on its local clock.
    za=mp.findroot(lambda zz:I(0,zz,-1)-h*T,h*T)
    ze=mp.findroot(lambda zz:I(z,zz,-1)-h*L,z+h*L)
    return I(0,z,0)/I(za,ze,power)
def run():
    s=CFG["source"];z=s["cosmological_z"];sig=s["z_error"];ref=CFG["background"];h=ref["H0"];om=ref["Omega_m"]
    nominal=ray(z,1.,h,om);c=nominal["matched_C"]
    varied=[dict(H0=H,Omega_m=m,background=b,**ray(zz,1.,H,m,b)) for zz in (z-2*sig,z,z+2*sig)
            for H in ref["H0_grid"] for m in ref["Omega_m_grid"] for b in ("Lambda","Octic")]
    cp=precision(z,h,om,0,0);lows=[precision(z,h,om,i,t) for i in s["intrinsic_s"] for t in (s["lag_s"]-2*s["lag_sigma_s"],s["lag_s"]+2*s["lag_sigma_s"])]
    future=[]
    for zz in CFG["future_z"]:
        row=ray(zz,c,h,om)
        range_=[ray(zz,v["matched_C"],v["H0"],v["Omega_m"],v["background"])["lag_Myr"] for v in varied]
        future.append({**row,"calibration_and_geometry_range_Myr":[min(range_),max(range_)]})
    dp=CFG["double_pulsar"];R=dp["damping_ratio"];dc=dp["ratio_1sigma"]
    radiative=dict(measured=R,one_sigma=dc,spatial_G_equal_GN_predicted=1/c,temporal_G_equal_GN_predicted=1/c**3,
        spatial_G_over_GN_required=c*R,temporal_G_over_GN_required=c**3*R,
        spatial_required_envelope=[min(v["matched_C"] for v in varied)*(R-2*dc),max(v["matched_C"] for v in varied)*(R+2*dc)])
    # Exponent s=0 is metric-luminal after local anchoring. Derivative of
    # C at s=0 constrains redshift scaling rather than a constant-speed error.
    with mp.workdps(50):
        zs=mp.mpf(str(z));hh=mp.mpf(str(h))/mp.mpf(str(MPC_KM))
        q=mp.quad(lambda x:mp.log1p(x)/mp.sqrt(mp.mpf(".3")*(1+x)**3+mp.mpf(".7")),[0,zs])/hh
        def fixed_exponent(L,T):
            # Exact ppm-scale solution with fixed C=1 and both source/observer clocks.
            center=(mp.mpf(str(T))-(1+zs)*mp.mpf(str(L)))/q
            return mp.findroot(lambda b:precision(z,h,om,L,T,b)-1,(center-mp.mpf('1e-12'),center+mp.mpf('1e-12')))
        betas=[fixed_exponent(i,t) for i in s["intrinsic_s"] for t in (s["lag_s"]-2*s["lag_sigma_s"],s["lag_s"]+2*s["lag_sigma_s"])]
    return dict(nominal=nominal,geometry_grid=varied,fit_C_52digit=mp.nstr(cp,38),second_limited_C_minus_zero_lag=[mp.nstr(min(lows)-cp,15),mp.nstr(max(lows)-cp,15)],
        locally_anchored_speed_exponent_2sigma_lag_source_range=[mp.nstr(min(betas),15),mp.nstr(max(betas),15)],
        future=future,double_pulsar=radiative,max_clock_domain_error_Myr=max(v["solver_error_Myr"] for v in varied+future),
        constant_H_exact_C=1/(1+z+z*z/3),constant_H_quad_C=ray(z,1.,h,0.)["matched_C"])
if __name__=="__main__":print(json.dumps(run(),indent=2))
