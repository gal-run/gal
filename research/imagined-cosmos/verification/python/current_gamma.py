"""Reconstruct the gamma pulse from Fermi time tags, keeping the catalog timing separate."""
from decimal import Decimal
import json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import erf,xlogy
ROOT=Path(__file__).resolve().parents[1]
def run():
    cfg=json.loads((ROOT/"inputs/current-cones.json").read_text())["source"]
    meta=json.loads((ROOT/"inputs/current-cones-photons.json").read_text())
    with np.load(ROOT/"inputs/current-cones-fermi.npz") as archive:d={k:archive[k] for k in archive.files}
    det=[r["detector"] for r in meta["fermi"]];row=meta["fermi"][0]
    G=lambda x:Decimal(str(x))
    # TT at the GPS origin is MJD 44244 plus 51.184 s; use split MJD to
    # preserve sub-millisecond timing. The catalog displays GW time to 0.1 s.
    trigger=G(row["trigger_MET_s"])+(G(row["mjdrefi"])-44244+G(row["mjdreff"]))*86400-G("51.184")
    gw=G("1187008882.430");assert abs(G(meta["gwosc"]["GPS"])-gw)<G(".051")
    offset=float(trigger-gw)+cfg["fermi_to_geocenter_s"]
    def counts(low,high,dt):
        times=[]
        for n in det:
            mid=np.sqrt(d[n+"_elo"]*d[n+"_ehi"])
            en=mid[d[n+"_ch"]];times.extend(d[n+"_t"][(en>=low)&(en<high)])
        edges=np.arange(-int(4.5/dt),int(4.5/dt)+1)*dt
        return edges,np.histogram(times,bins=edges)[0]
    def models(p,edges):
        b,m,A,t,r,f=p;lo,hi=edges[:-1],edges[1:]
        def integ(x):
            u=x-t;s=np.where(u<0,r,f)
            return s*np.sqrt(np.pi)/2*erf(u/s)
        return b*(hi-lo)+m*(hi*hi-lo*lo)/2+A*(integ(hi)-integ(lo))
    def fit(edges,y,start=None):
        dt=edges[1]-edges[0];b=np.median(y)/dt
        start=[b,0.,max(50.,(max(y)/dt-b)), -.12,.14,.3] if start is None else start
        scales=np.array([b,b/10,b,1.,1.,1.]);lo=[.5,-.8,0.,-.5,.012,.015];hi=[1.5,.8,20.,.25,.9,1.3]
        def objective(x):
            p=x*scales;back,sl,amp,t,r,f=p
            def terms(times):
                u=times-t;sg=np.where(u<0,r,f);v=u/sg;ex=np.exp(-v*v)
                er=np.sqrt(np.pi)/2*erf(v);ds=er-v*ex
                return np.array([sg*er,-ex,np.where(u<0,ds,0.),np.where(u>=0,ds,0.)])
            raw=terms(edges[1:])-terms(edges[:-1]);dx=np.diff(edges);x2=np.diff(edges**2)/2
            mu=back*dx+sl*x2+amp*raw[0]
            grad=np.vstack([dx,x2,raw[0],amp*raw[1:]])
            return float(np.sum(mu-y+xlogy(y,y/mu))),scales*(grad@(1-y/mu))
        sol=minimize(objective,np.clip(np.array(start)/scales,lo,hi),jac=True,method="L-BFGS-B",
                     bounds=list(zip(lo,hi)),options={"ftol":2e-13,"gtol":2e-6,"maxiter":500,"maxls":60})
        assert sol.success,sol.message
        return sol.x*scales
    def onset(p):return float(p[3]-np.sqrt(np.log(10))*p[4])
    cases=[]
    for low,high,dt in [(10,1000,.032),(10,300,.032),(50,300,.032),(10,1000,.016),(10,1000,.064)]:
        edges,co=counts(low,high,dt);p=fit(edges,co);t=onset(p)
        cases.append(dict(keV=[low,high],bin_seconds=dt,counts=int(co.sum()),pulse_peak=p[3],
            rise=p[4],decay=p[5],onset=t,geocentric_lag_s=offset+t))
    edges,observed=counts(10,1000,.032);p=fit(edges,observed);mu=models(p,edges)
    rng=np.random.default_rng(170817);lags=[offset+onset(fit(edges,rng.poisson(mu),p)) for i in range(160)]
    return dict(selected_all_channel_events=sum(r["selected_events"] for r in meta["fermi"]),trigger_gps=str(trigger),
        geocenter_trigger_minus_gw_s=offset,reference_GW_gps=str(gw),GWOSC_catalog_GPS=meta["gwosc"]["GPS"],
        cases=cases,bootstrap_percentiles=np.percentile(lags,[2.5,16,50,84,97.5]).tolist(),bootstrap_count=len(lags),
        observed_official=[cfg["lag_s"],cfg["lag_sigma_s"]],nominal_lag=cases[0]["geocentric_lag_s"],
        histogram=dict(edges=edges.tolist(),count=observed.tolist(),model=mu.tolist()))
if __name__=="__main__":print(json.dumps(run(),indent=2))
