"""Independent Newtonian-gauge dust and dark-energy solver; no CAMB imports."""
import json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp

ROOT=Path(__file__).resolve().parents[1]
C_LIGHT=299792.458

def history(k,cs,zs,initial_z,rtol=1e-8):
    fit=json.loads((ROOT/"inputs/octic-fluid.json").read_text())["benchmark"]
    h0=fit["H0"]/C_LIGHT
    omega=fit["omega_bc"]/(fit["H0"]/100)**2
    frac=fit["octic_fraction_today"]
    def coefficients(N):
        a=np.exp(N); x=frac*a**3
        m=omega/a**3; e=(1-omega)*(1-x)/(1-frac); total=m+e
        om=m/total; oe=e/total; eps=x/(1-x)
        return om,oe,eps,-1.5*(om+oe*eps),(k/(a*h0*np.sqrt(total)))**2
    def metrics(coeff,y):
        om,oe,eps,q,K2=coeff; dm,um,de,ue=y
        dmc=dm+3*um/K2; dec=de+3*ue/K2
        phi=-1.5*(om*dmc+oe*eps*dec)/K2
        phin=-phi+1.5*(om*um+oe*eps*ue)/K2
        return phi,phin,dmc,dec
    def deriv(N,y):
        coeff=coefficients(N); om,oe,eps,q,K2=coeff
        phi,phin,_,_=metrics(coeff,y);dm,um,de,ue=y
        return [-um+3*phin,-(2+q)*um+K2*phi,
                -ue+3*phin-3*(cs+2)*(de+3*ue/K2),
                -(2+q-3*cs)*ue+K2*(cs*de+phi)]
    ai=1/(1+initial_z);ni=np.log(ai);K2=coefficients(ni)[-1]
    # Regular matter-era common velocity; decaying initial scalar transients are
    # tested by starting twice as early. Delta_m and Delta_e are comoving here.
    y0=[ai+3*ai/K2,-ai,ai/7+3*ai/K2,-ai]
    times=-np.log1p(zs)
    sol=solve_ivp(deriv,(ni,0.),y0,t_eval=times,method="DOP853",rtol=rtol,atol=rtol*1e-3)
    assert sol.success
    rows=[]
    for t,y in zip(times,sol.y.T):
        coef=coefficients(t); g=metrics(coef,y);om,oe,eps,q,K2=coef
        rows.append(dict(phi=g[0],matter=g[2],source_excess=oe*eps*g[3]/(om*g[2]),
                         velocity_growth=-y[1]/g[2],de_over_m=g[3]/g[2]))
    return rows

def test():
    camb=json.loads((ROOT/"results/octic-sound-spectra.json").read_text())["cases"]
    b0=camb["bench_s0"];b3=camb["bench_s3"]
    zs=np.array(b0["redshifts"]);ks=np.array(b0["k_Mpc"]);rows=[]
    for j,k in enumerate(ks):
        histories={cs:history(k,cs,zs,60) for cs in (0.,1e-6,1.)}
        cold=histories[1e-6];can=histories[1.];early=history(k,1e-6,zs,120)
        rr={}
        for field,key in (("matter","cdm_transfer"),("phi","weyl_transfer")):
            p=np.array([y[field] for y in cold])/np.array([y[field] for y in can])
            other=np.array(b3[key])[:,j]/np.array(b0[key])[:,j]
            rr[field]=dict(solver_double_ratio=(p/p[0]-1).tolist(),camb_double_ratio=(other/other[0]-1).tolist(),
                           max_absolute_disagreement=float(max(abs(p/p[0]-other/other[0]))))
        diff=np.array([v["source_excess"] for v in cold])-np.array([v["source_excess"] for v in can])
        rows.append(dict(k_Mpc=k,checks=rr,source_ratio_difference_by_z=diff.tolist(),
                 three_sigma_absolute_source_ratio_error_today=float(abs(diff[-1])/3),
                 cold_excess=[y["source_excess"] for y in cold],canonical_excess=[y["source_excess"] for y in can],
                 zero_sound_excess=[y["source_excess"] for y in histories[0.]],
                 zero_sound_delta_e_over_dm_today=histories[0.][-1]["de_over_m"],
                 starting_redshift_source_change=max(abs(a["source_excess"]-b["source_excess"]) for a,b in zip(early,cold))))
    return dict(z=zs.tolist(),initial_z=[60,120],omega_m=.30,H0=70,no_radiation_or_neutrino_perturbations=True,
                observable="total Weyl source / independently reconstructed comoving matter source, same gravity and geometry",
                rows=rows)
if __name__=="__main__":print(json.dumps(test(),indent=2))
