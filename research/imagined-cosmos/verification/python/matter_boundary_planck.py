"""Transform two complete Planck nonflat posteriors to a causal matter coefficient."""
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import cumulative_simpson, simpson, solve_ivp
from scipy.special import roots_legendre

from causal_past import History, moments
from matter_boundary_geometry import weights as geometry_weights


GAMMA = 2.47282e-5
NEFF = 3.046
RADIATION = 4.18e-5
MASS_EV = 0.06
TNEUTRINO_EV = (4/11)**(1/3)*2.7255*8.617333262e-5*(NEFF/3)**0.25
Y = MASS_EV/TNEUTRINO_EV
RELATIVE_NU = (7/8)*(4/11)**(4/3)*NEFF


def neutrino_functions(a,degree=96):
    """Energy, pressure derivatives of a^4 times each density per present rho_nu."""
    a=np.asarray(a,dtype=float)
    q,w=roots_legendre(degree)
    q=24*(1+q)
    thermal=24*w*q**2/(np.exp(q)+1)
    root=np.sqrt(q**2+(np.expand_dims(a,-1)*Y)**2)
    normal=np.dot(thermal,np.sqrt(q*q+Y*Y))
    energy=np.sum(thermal*root,axis=-1)/normal
    energy_prime=np.sum(thermal/root,axis=-1)*a*Y**2/normal
    pressure_prime=-np.sum(thermal*q**2/root**3,axis=-1)*a*Y**2/(3*normal)
    return energy,energy_prime,pressure_prime


def transform(data,nodes,prescription="published"):
    x=np.linspace(0,1,nodes)
    a=x*x
    en,enp,pp=neutrino_functions(a)
    ans=[]
    for offset in range(0,len(data),96):
        d=data[offset:offset+96]
        _,_,b,cdm,ok,h0,ol,om,m,nuh=d.T
        h2=(h0/100)**2
        assert np.max(abs(m-om*h2))<8e-5
        assert np.max(abs(m-b-cdm-nuh))<8e-5
        assert np.all((nuh>0.0005)&(nuh<0.0008))
        k=(-ok*h2)[:,None]
        l=(ol*h2)[:,None]
        simple=RADIATION+m[:,None]*a-k*a**2+l*a**4
        early_other=GAMMA*(1+RELATIVE_NU)-nuh*en[0]
        thermal=early_other[:,None]+nuh[:,None]*en+(b+cdm)[:,None]*a-k*a**2+l*a**4
        rows=[]
        eps=None
        for name,f in (("dust",simple),("thermal",thermal)):
            if np.any(f<=0):
                raise ValueError("non-expanding background in posterior")
            u=cumulative_simpson(2*x/np.sqrt(f),x=x,initial=0,axis=-1)
            j=cumulative_simpson(2*x*a**4/f**1.5,x=x,initial=0,axis=-1)
            r=u[:,-1:]-u
            source_weight,geometry=geometry_weights(k,u,r,prescription)
            weight=j*x*source_weight
            norm=simpson(weight,x=x,axis=-1)
            geom=2*simpson(a*j*x*geometry,x=x,axis=-1)/norm
            if name=="dust":
                rows.append(geom/b)
            else:
                eps=k[:,0]*u[:,-1]**2
                rows.append(geom/b)
                for deriv in (pp,enp-2*pp):
                    sr=nuh*simpson(weight*deriv,x=x,axis=-1)/norm
                    rows.append((geom-sr)/b)
        ans.append(np.stack([*rows,eps],axis=1))
    return np.concatenate(ans)


def independent_thermal(row):
    """Conformal-time tangent ODE, with scalar quadrature and unshared kernels."""
    _,_,b,c,ok,h0,ol,_,_,nu=row
    k=-ok*(h0/100)**2
    l=ol*(h0/100)**2
    q,w=roots_legendre(72)
    q=24*(q+1)
    fac=24*w*q*q/(np.exp(q)+1)
    coeff=nu/(fac@np.sqrt(q*q+Y*Y))
    early=GAMMA*(1+RELATIVE_NU)-coeff*(fac@q)

    def functions(a):
        e=np.sqrt(q*q+(Y*a)**2)
        f=early+coeff*(fac@e)+(b+c)*a-k*a*a+l*a**4
        nu_prime=coeff*(fac@(1/e))*a*Y*Y
        press_prime=-coeff*(fac@(q*q/e**3))*a*Y*Y/3
        return f,nu_prime+b+c-2*k*a+4*l*a**3,nu_prime,press_prime
    def evolution(t,state):
        a,v=state
        f,fa,_,_=functions(a)
        return sqrt(f),(fa*v+a**4)/(2*sqrt(f))
    def observer(t,state):
        return state[0]-1
    observer.terminal=True
    observer.direction=1
    res=solve_ivp(evolution,(0,12),(0,0),rtol=1e-11,atol=2e-15,
                  method="DOP853",events=observer,dense_output=True)
    assert res.success and len(res.t_events[0])==1
    T=res.t_events[0][0]
    def integrals(t,state):
        a,v=res.sol(t)
        _,_,ep,pp=functions(a)
        r=T-t
        g=r**3*v
        return g,2*k*a*v*r**2*(2*r/3+t),g*pp,g*(ep-2*pp)
    sol=solve_ivp(integrals,(0,T),np.zeros(4),method="DOP853",rtol=1e-11,atol=2e-17)
    assert sol.success
    norm,geom,pressure,world=sol.y[:,-1]
    return np.array([geom,geom-pressure,geom-world])/(norm*b)


def quantiles(values,weights,qs):
    order=np.argsort(values)
    w=weights[order]
    return np.interp(qs,(np.cumsum(w)-w/2)/np.sum(w),values[order])


def weighted_mean(v,w):
    return float(np.average(v,weights=w))


def tail_blocks(v,w,chain,threshold):
    # Ratio-estimator block jackknife, contiguous segments respecting chain IDs.
    weights=[]
    events=[]
    above=v>=threshold
    for cid in np.unique(chain):
        for block in np.array_split(np.flatnonzero(chain==cid),12):
            weights.append(w[block].sum())
            events.append(w[block]@above[block])
    weights=np.array(weights)
    events=np.array(events)
    leave=(events.sum()-events)/(weights.sum()-weights)
    se=sqrt((len(leave)-1)*np.mean((leave-leave.mean())**2))
    return {"weighted_fraction":weighted_mean(above,w),"members":int(above.sum()),
            "contiguous_block_jackknife_std":se,"blocks_with_events":int(np.sum(events>0)),
            "total_blocks":len(leave)}


def summarize(v,w,cids,full=False):
    q=quantiles(v,w,[.005,.025,.05,.16,.5,.84,.95,.975,.995])
    r={"mean":weighted_mean(v,w),"weighted_std":sqrt(weighted_mean((v-weighted_mean(v,w))**2,w)),
       "median":float(q[4]),"equal_tail_68":[q[3],q[5]],"equal_tail_95":[q[1],q[7]],
       "equal_tail_99":[q[0],q[8]],"one_sided_95_upper":q[6],
       "chiral_bag_band_weight":weighted_mean((v>=.35)&(v<=.65),w),"sample_extrema":[v.min(),v.max()]}
    if full:
        r["upper_tails"]={str(t):tail_blocks(v,w,cids,t) for t in (0,.35,.5,.65,1)}
    return r


def weighted_corr(x,y,w):
    x=x-np.average(x,weights=w)
    y=y-np.average(y,weights=w)
    return float(np.sum(w*x*y)/sqrt(np.sum(w*x*x)*np.sum(w*y*y)))


def evaluate(path,manifest):
    assert sha256(path.read_bytes()).hexdigest()==manifest["selected_columns_sha256"]
    d=np.loadtxt(path)
    cid,w=d[:,:2].T
    assert np.all(w>0)
    vals=transform(d,513)
    coarse=transform(d,257)
    rows=np.unique(np.round(np.linspace(0,len(d)-1,13)).astype(int))
    sanity=[]
    for i in rows:
        row=d[i]
        hh=(row[5]/100)**2
        h=History(row[8],RADIATION,-row[4]*hh,row[6]*hh)
        z=moments(h)
        original=2*h.curvature*z["denominator"]/(z["numerator"]*row[2])
        err=abs(original-vals[i,0])
        thermal_error=float(np.max(abs(independent_thermal(row)-vals[i,1:4])))
        sanity.append({"row":int(i),"original_solver_absolute_error":float(err),
                       "thermal_tangent_absolute_error":thermal_error})
    convergence=np.max(abs(coarse-vals),axis=0)
    assert max(x["original_solver_absolute_error"] for x in sanity)<2e-6
    assert max(x["thermal_tangent_absolute_error"] for x in sanity)<2e-6
    assert np.max(convergence)<2e-5
    modes=["registered_dust_radiation","thermal_background_only","thermal_pressure_only","thermal_worldlines"]
    reports={name:summarize(vals[:,i],w,cid,full=True) for i,name in enumerate(modes)}
    keep=np.concatenate([ind[int(.3*len(ind)):] for ch in np.unique(cid) if len(ind:=np.flatnonzero(cid==ch))])
    # The primary draw transform uses the thermal pressure-only convention.
    v=vals[:,2]
    density,bins=np.histogram(v,bins=np.linspace(-1.8,3.2,126),weights=w)
    prob=density/w.sum()
    return {"samples":len(w),"chain_count":len(np.unique(cid)),"weight_sum":float(w.sum()),
            "Kish_weight_effective_count_ignores_autocorrelation":float(w.sum()**2/(w@w)),
            "native_burn_removed":manifest["properties"]["burn_removed"],"modes":reports,
            "additional_30pct_per_chain_discard":summarize(v[keep],w[keep],cid[keep]),
            "per_chain_pressure_only":[{"chain":int(ch),**summarize(v[cid==ch],w[cid==ch],cid[cid==ch])} for ch in np.unique(cid)],
            "Omega_k_summary":{"mean":weighted_mean(d[:,4],w),
                               "std":sqrt(weighted_mean((d[:,4]-weighted_mean(d[:,4],w))**2,w)),
                               "central95":quantiles(d[:,4],w,[.025,.975]).tolist()},
            "zeta_correlations":{"Omega_k":weighted_corr(v,d[:,4],w),"H0":weighted_corr(v,d[:,5],w),
                                 "physical_baryons":weighted_corr(v,d[:,2],w)},
            "absolute_curvature_expansion_parameter_q50_95_99":quantiles(abs(vals[:,-1]),w,[.5,.95,.99]).tolist(),
            "weighted_fraction_abs_curvature_expansion_parameter_above_0.1":weighted_mean(abs(vals[:,-1])>.1,w),
            "numerics":{"max_delta_257_513_by_column":convergence.tolist(),"independent_checks":sanity},
            "neutrino_matter_source_95pct_absolute_change_relative_to_zero_bulk":float(quantiles(abs(vals[:,3]-v),w,[.95])[0]),
            "figure_density":{"edges":bins.tolist(),"bin_probability":prob.tolist(),"probability_in_range":float(prob.sum())}}


def main(folder,dest):
    manifest=json.loads((folder/"provenance.json").read_text())
    result={"source":"Planck Collaboration VI, A&A 641 A6, Eq. 47b, PR3 R3.01",
            "conditional_model":"Posterior pushforward of nonflat Lambda-CDM; no evidence ratio or repeat likelihood.",
            "massive_neutrino_model":{"mass_eV":MASS_EV,"temperature_eV":TNEUTRINO_EV,
                "effective_species":NEFF,"present_mass_density":"draw's omeganuh2"},
            "datasets":{k:evaluate(folder/(k+".txt.gz"),v) for k,v in manifest["datasets"].items()}}
    expected=result["datasets"]["cmb_lensing_bao"]["Omega_k_summary"]
    assert abs(expected["mean"]-.0007)<.0003 and abs(expected["std"]-.0019)<.00025
    dest.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
