"""Joint separation of an interior trajectory and its only unresolved endpoint case."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq,minimize_scalar,minimize
from local_horizon_pantheon import read_data
from optical_geometry import compute as geometry
ROOT=Path(__file__).resolve().parents[1]
def calculate():
    g=geometry();d,C=read_data();z,zh,m=(d[k] for k in ('zcmb','zhel','mb'))
    covroot=np.linalg.cholesky(C);S=g['simultaneous_radius']
    lo=(z>=.25)&(z<=.5);hi=np.flatnonzero((z>=.82)&(z<=.96));j0,j1=hi
    v=lo.astype(float)/lo.sum();v[j0]=-1
    w=np.zeros(len(z));w[-2:]=[.4,.6];w[j1]=-1.
    T=v@(m-5*np.log10(z*(1+zh)));G=w@(m-5*np.log10(1+zh))
    cov=np.array([[v@C@v,v@C@w],[w@C@v,w@C@w]])
    assert np.allclose(cov,np.stack([v@covroot,w@covroot])@np.stack([v@covroot,w@covroot]).T)
    W=g['kernel_width_m'];tol=g['total_distance_error_m'];zl=z[lo].min()
    # In the endpoint case only the earlier high source is guaranteed to be interior.
    # Its right window gives a weaker dust bound than the two-interior-source case.
    ae=g['scale_factor_min'];al=1/(1+max(z[lo]));ah=1/(1+z[j0])
    eta=g['uniform_eta'];lam=g['minorant_inflation']
    edge_floor=al**2-(ah**3+ah*eta)/al-eta
    assert edge_floor>0
    edge_tol=2*W+g['Hstar_radius_m']*(eta+lam)/(2*edge_floor**1.5)
    magfactor=5/np.log(10)
    def margins(D):
        upperG=magfactor*np.log1p(W/D)
        upperT=magfactor*np.log1p(edge_tol*z[j0]/(D*zl))
        upperboth=magfactor*np.log1p(tol*z[j1]/(D*zl))
        def support(k):
            vec=np.array([1.,k]);return T-upperT+k*(G-upperG)-S*np.sqrt(vec@cov@vec)
        op=minimize_scalar(lambda k:-support(k),bounds=(0.,50.),method='bounded')
        val,k=max((support(x),x) for x in (0.,op.x,50.))
        return float(g['lower_simultaneous_mag']-upperboth),float(val),float(k),float(upperG),float(upperT)
    D=3.085677581491367e16
    interior,edge,k,Gmax,Tmax=margins(D)
    direction=v+k*w
    independent_sd=float(np.linalg.norm(covroot.T@direction))
    alternate=float(T-Tmax+k*(G-Gmax)-S*independent_sd)
    assert abs(edge-alternate)<1e-12
    inv=np.linalg.inv(cov);mu=np.array([T,G])
    def dist(x):return (x-mu)@inv@(x-mu)
    opt=minimize(dist,[Tmax,Gmax],jac=lambda x:2*inv@(x-mu),bounds=[(None,Tmax),(None,Gmax)],method='L-BFGS-B')
    assert opt.success
    # Evaluate both faces of the rectangle and the corner in closed form.
    candidates=[np.array([Tmax,min(Gmax,G+cov[1,0]/cov[0,0]*(Tmax-T))]),
                np.array([min(Tmax,T+cov[0,1]/cov[1,1]*(Gmax-G)),Gmax]),np.array([Tmax,Gmax])]
    if T<=Tmax and G<=Gmax:candidates.append(mu)
    best=min(map(dist,candidates));assert abs(best-opt.fun)<1e-7
    assert (best>S*S)==(edge>0)
    earlier=g['outer_gap'][0]['min_outer_to_high']-1
    def all_cases(logD):
        D=np.exp(logD);a,b,*_=margins(D);return min(a,b,earlier-W/D)
    good=interior>0 and edge>0 and earlier*D>W
    root=np.exp(brentq(all_cases,np.log(W),np.log(D))) if good else None
    return dict(foreground_floor_m=D,first_high_redshift=z[j0],last_high_redshift=z[j1],
        mean_early_contrast=T,mean_guard_contrast=G,covariance=cov.tolist(),outer_weights=[.4,.6],
        interior_margin_mag=interior,boundary_low_denominator=edge_floor,boundary_tol_m=edge_tol,boundary_margin_mag=edge,certificate_k=k,independent_margin_mag=alternate,
        outer_threshold_mag=Gmax,early_threshold_mag=Tmax,rectangle_d2=float(best),ellipsoid_d2=S*S,
        numerical_rectangle_d2=float(opt.fun),first_high_min_guaranteed_gap_m=earlier*D,
        minimum_sufficient_foreground_m=root,all_cases_excluded_at_foreground_floor=bool(good),
        scope='All monotone flat trajectories for the supplied negative-vacuum benchmark; Gaussian published 40-bin representative-redshift likelihood and independent absolute foreground floor. The support direction was derived after earlier projections within the same simultaneous ellipsoid.')
if __name__=='__main__':
    q=calculate();(ROOT/'results/optical-boundary.json').write_text(json.dumps(q,indent=2)+'\n')
    print('BOUNDARY',json.dumps(q))
