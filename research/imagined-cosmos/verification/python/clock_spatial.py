"""A regular relative clock, physical light-cone growth, and large-scale spatial fluctuations."""
from math import expm1,log1p,sqrt
import json

import numpy as np
from scipy.integrate import solve_ivp, trapezoid
from scipy.special import spherical_jn
from transient_response import BASE,B,CFG,M,background,growing_seed,local

Z0=CFG["growth"]["initial_z"][0]
ZOBS=CFG["growth"]["redshift"]
# The extra nodes bracket the horizon, acoustic scale, growth measurement and top-hat weight.
K=np.unique(np.r_[np.geomspace(.015,960,115),CFG["long_modes"],CFG["growth"]["band_hubble"]])
RADII=[100,300,1000]


def clock_solution(d,ks=K,epochs_z=None):
    i=background(Z0,d)
    f2=i.f*i.f
    scale=(ks/i.a/i.H)**2
    D=np.full(ks.shape,i.a)
    P=i.H*D
    if d:
        T=D/(i.H*(17+scale))
        L=(1+Z0)/(d+Z0)-.5
        Z=i.H*T*(3-scale/(17+scale)-L)
    else:T=np.zeros_like(ks);Z=np.zeros_like(ks)
    y0=np.array([D,P-1.5*f2*T,T,Z]).ravel()
    def rhs(n,flat):
        z=expm1(-n);b=background(z,d)
        D,J,T,Z=flat.reshape((4,len(ks)))
        f2=b.f*b.f
        if d:
            gamma=2*b.H*(1+(1+z)/(d+z))
        else:gamma=0.
        # At d=0 the field is absent. Its independent clock is undefined.
        zDOT=(J-((ks/b.a)**2+1.5*b.rho)*T-gamma*Z)/b.H if d else np.zeros_like(J)
        return np.array([(J+1.5*f2*T)/b.H,
            -2*J+.5*(b.rho*D+f2*Z)/b.H,Z/b.H,zDOT]).ravel()
    epochs_z=[ZOBS,0.] if epochs_z is None else epochs_z
    epochs=-np.log1p(epochs_z)
    sol=solve_ivp(rhs,(-log1p(Z0),0.),y0,t_eval=epochs,method="DOP853",rtol=8e-9,
                  atol=3e-14,max_step=.10)
    if not sol.success:raise RuntimeError(sol.message)
    out=[]
    for z,y in zip(epochs_z,sol.y.T):
        b=background(z,d);D,J,T,Z=y.reshape((4,len(ks)));f2=b.f**2
        P=J+1.5*f2*T
        fieldpart=(2/3)*f2/b.H**2*Z+f2/b.H*(.5+(1+z)/(d+z))*T if d else np.zeros_like(D)
        dq=b.rho*D/(6*b.H**2)+2*b.q*P/(3*b.H)+fieldpart
        out.append(dict(D=D,P=P/b.H,V=J/b.H,T=T,Z=Z,field_q=fieldpart,q=dq,
                        field_over_feature=(-np.sqrt(B)*T)/(d*np.sqrt(B)) if d and z==0 else np.zeros_like(D)))
    return out


def W8(x):
    return 3*spherical_jn(1,x)/x


def integrate(x,y):
    return trapezoid(y,x=np.log(x))


def run():
    p=np.load(BASE/"inputs/transient-camb-spectrum.npz")
    k=p["k_h_Mpc"];P0=p["P0"];P30=p["P30"]
    kh_H0=CFG["c_km_s"]/100
    Delta0=k**3*P0/(2*np.pi**2);Delta30=k**3*P30/(2*np.pi**2)
    window=Delta0*W8(8*k)**2
    denom=integrate(k,window)
    sigma=CFG["planck"]["reference_sigma8"]
    mono=clock_solution(0)
    ref=mono[1]["D"][0]
    def on_grid(values,nodes=K):
        return np.interp(np.log(k*kh_H0),np.log(nodes),values)
    outside=(k*kh_H0<K[0])|(k*kh_H0>K[-1])
    tailweight=integrate(k,window*outside)/denom
    dqref=[]
    rows=[]
    for d in [0.,*CFG["background"]["widths"]]:
        obs,now=mono if d==0 else clock_solution(d)
        obsG=on_grid(obs["D"]/ref);vel=on_grid(obs["V"]/ref);deriv=on_grid(obs["P"]/ref)
        av=lambda v:integrate(k,window*v)/denom
        sd=sqrt(av(obsG**2))
        prediction=sigma*av(obsG*vel)/sd
        d_sigma=sigma*av(obsG*deriv)/sd
        band=np.array(CFG["growth"]["band_hubble"]);bandv=np.interp(np.log(band),np.log(K),obs["V"]/ref)
        early=1/(1+Z0)
        # Smooth dust-proper-time scalar, matter and Raychaudhuri perturbations.
        fields={}
        for radius in RADII:
            gauss=np.exp(-(radius*k)**2)
            rms=lambda v,nodes=K:sqrt(integrate(k,Delta30*gauss*(on_grid(v,nodes)/early)**2))
            coarse=K[::2]
            total=rms(now["q"])
            fields[str(radius)]=dict(rms_delta_q=total,rms_field_term=rms(now["field_q"]),
                rms_dust=rms(now["D"]),rms_field_shift_over_d_sqrt_B=rms(now["field_over_feature"]),
                clock_rms_Myr=rms(now["T"])*13968.4603,
                coarser_q=rms(now["q"][::2],coarse),coarser_fraction=abs(rms(now["q"][::2],coarse)/total-1))
        c0=[float(np.interp(np.log(v),np.log(K),now["q"])) for v in CFG["long_modes"]]
        rows.append(dict(width=d,fsigma8_velocity=prediction,dsigma8_dln_a=d_sigma,sigma8_z=sigma*sd,
            observed_residual_sigma=(prediction-CFG["growth"]["fsigma8"])/CFG["growth"]["standard_error"],
            velocity_per_band_mode=(sigma*bandv).tolist(),spatial=fields,
            normalized_today_q_at_long_k=c0,
            conditional_tail_sensitivity=sigma*tailweight*(max(bandv)-min(bandv))))
    tab=json.loads((BASE/"results/transient-response.json").read_text())
    for row in rows:
        for j,k0 in enumerate(CFG["long_modes"]):
            y=next(x for x in tab["rows"] if x["width"]==row["width"] and x["k_H0"]==k0 and x["z_initial"]==Z0)
            norm=2*k0**2*y["curvature_rms_per_logk"]/(5*M)
            assert abs(row["normalized_today_q_at_long_k"][j]*norm-y["today"]["q_perturbation"])<2e-7
    # Independent CAMB growth on scales well inside the early horizon; radiation
    # and baryons in CAMB make this a physical comparison with the dust approximation.
    used=(k>.01)&(k<.2)
    ratio=np.sqrt(P0[used]/P30[used])/(ref*(1+Z0))
    return dict(rows=rows,band_K=CFG["growth"]["band_hubble"],sampled_k_H0=[float(K[0]),float(K[-1])],
       integrated_CAMB_sigma8=sqrt(denom),weight_outside_sampled_k=tailweight,
       camb_relative_to_dust_growth_range=[float(min(ratio)),float(max(ratio))],
       maximum_spatial_coarse_difference=max(x['coarser_fraction'] for r in rows for x in r['spatial'].values()),
       tail_model="For the top-hat only, ratios outside the stated nodes are continued at their endpoint values. Tail sensitivity assumes the range across fitted linear-band velocities. The spatial Gaussian has negligible high-k tail.",
       reference="Common early CAMB spectrum. Growth statistic normalized to reference sigma8=0.8111. Spatial rms uses absolute CAMB primordial amplitude.")
if __name__=="__main__":
    print(json.dumps(run(),indent=2))
