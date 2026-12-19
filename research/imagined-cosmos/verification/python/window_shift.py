"""Re-minimize a published compactification in matter rods after an additive vacuum shift."""
from math import pi,sqrt
import numpy as np
import mpmath as mp
from scipy.optimize import brentq
from micro_thermal import read,save
from window_radion import BASE,MP,HC,jet,potential,stationary_parameters


def polylog_density(R,ms):
    z=mp.zeta(5);total=-24*z
    for m in ms:
        if m==0:total+=12*z;continue
        y=2*mp.pi*R*m;q=mp.exp(-y)
        total+=4*(3*mp.polylog(5,q)+3*y*mp.polylog(4,q)+y*y*mp.polylog(3,q))
    return total/(4*mp.pi**2*(2*mp.pi*R)**5)


def main():
    mp.mp.dps=52
    ra=read("results","micro-window-radion")
    jr=BASE["journal"];ms=np.array(jr["printed_masses_eV"])
    original=ra["cases"]["printed"]["bulk_scan"][1];bulk=original["bulk_eV5"];fixed=sqrt(jr["printed_r2_eVminus2"])
    R0=original["extrema"][0]["R"];r=R0
    # Restart with Einstein reference equal to the settled radius. All masses and
    # the five-dimensional gravitational coefficient are fixed during each shift.
    U=potential(R0,ms,bulk,r,0,3);rho=U[0];u2=U[2]
    def observed(T):
        RR=brentq(lambda rr:potential(rr,ms,bulk,r,T,1)[1],.85*r,1.22*r,xtol=1e-13)
        v=potential(RR,ms,bulk,r,T,3);f=RR/r
        assert v[2]>0 and v[0]>0
        return dict(delta_T_eV4=T,radius_um=RR*HC,Einstein_eV4=v[0],matter_rod_eV4=f*f*v[0],
                    tidal_times_3MP0sq_eV4=f*v[0],MPJ_squared_ratio=f,log_radius=np.log(f))
    rows=[observed(rho*a) for a in [-.1,-.01,-.001,-.0001,0,.0001,.001,.01,.1]]
    target=np.array([2/u2,1.,1+4*rho/u2,1+2*rho/u2]);keys=["log_radius","Einstein_eV4","matter_rod_eV4","tidal_times_3MP0sq_eV4"]
    diffs=[]
    for k in range(4):
        lo,hi=rows[k],rows[-1-k];eps=(hi["delta_T_eV4"]-lo["delta_T_eV4"])
        out=np.array([(hi[f]-lo[f])/eps for f in keys])
        diffs.append((out/target-1).tolist())
    assert np.max(np.abs(diffs[-1]))<1e-7
    mm=list(map(lambda v:mp.mpf(str(v)),ms));bb=mp.mpf(str(bulk));R=mp.mpf(str(r))
    def energy(s,T):
        x=R*mp.exp(s)
        return 2*mp.pi*R**2*(bb+polylog_density(x,mm))/x+T*mp.exp(-2*s)
    def at(T):
        s=mp.findroot(lambda s:mp.diff(lambda v:energy(v,T),s),0)
        e=energy(s,T)
        return [s,e,e*mp.exp(2*s),e*mp.exp(s)]
    e=mp.mpf(str(rho))*mp.mpf("2e-8");am,ap=at(-e),at(e)
    numeric=np.array([float((b-a)/(2*e)) for a,b in zip(am,ap)])
    err=max(abs(numeric/target-1));assert err<1e-11
    checks=[]
    for k in ["measured_normal","measured_inverted"]:
        mm=list(map(lambda v:mp.mpf(str(v)),ra["cases"][k]["masses"]));ref=mp.mpf(str(ra["late_reference"]))
        def I(s):
            fd=mp.diff(lambda u:polylog_density(mp.exp(u),mm),s,1)
            fdd=mp.diff(lambda u:polylog_density(mp.exp(u),mm),s,2)
            return mp.pi*mp.exp(s)*(fd+fdd)
        crit=mp.exp(mp.findroot(lambda s:I(s)-ref,mp.log(ra["radius_precision"][k]["critical_R_eVinverse"])))
        delta=abs(float(crit)/ra["radius_precision"][k]["critical_R_eVinverse"]-1)
        assert delta<2e-13
        checks.append(dict(spectrum=k,critical_radius_um=float(crit)*HC,relative_error=delta))
    j=jet(r,ms,3);lhs=U[3]+3*U[2];rhs=2*pi*r*(j[3]-j[1]);assert abs(lhs/rhs-1)<1e-13
    cubic=U[3]/((3/2)**1.5*MP**3)
    mu2=2*U[2]/(3*MP**2); tidal=rho/(3*MP**2)
    save("window-shift",dict(reference_radius_um=r*HC,rho_eV4=rho,radion_mass_eV=sqrt(mu2),tidal_eV2=tidal,
         units="Geodesic deviation in de Sitter: D²xi/dtau²=H_J² xi with H_J²=V_J/(3MPJ²), in induced rods at the stationary radius.",
         response=dict(zip(keys,target)),density_step_ratios=[.1,.01,.001,.0001],central_difference_relative_errors=diffs,
         direct_mpf_polylog_derivatives=numeric.tolist(),max_relative_mpf_error=err,independent_critical_radii=checks,
         cubic_coupling_eV=cubic,third_identity_eV4=[lhs,rhs],shifted=rows))
    print("SHIFT",r*HC,rho,u2,target,cubic,err,checks,flush=True)


if __name__=="__main__":main()
