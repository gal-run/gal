"""Cover all possible axes with observed Pantheon+ sky contrasts and the exact directional transfer."""
from pathlib import Path
import gzip,json
import numpy as np
from scipy.linalg import cho_factor,cho_solve
from scipy.optimize import differential_evolution,minimize
from scipy.special import log_ndtr
from fourform_optics import axis,angular,unit,TURN,LIGHT

def load():
    path=Path('inputs/fourform');r=json.loads((path/'measurements.json').read_text())['supernovae']
    def field(k):return np.array([o[k] for o in r])
    with gzip.open(path/'sky-covariance.npy.gz','rb') as io:C=np.load(io)
    return unit(field('ra'),field('dec')),field('z'),field('zh'),field('m'),field('survey'),C
def bounds(z,low,high):
    rmin=z/(z+high**2);rmax=z/(z+low**2)
    vmax=np.sqrt(np.maximum(0.,1-low**2))*rmax;X=np.arctanh(vmax)
    xp=np.divide(X,vmax,out=np.ones_like(X),where=vmax>0)
    A=np.divide(np.sinh(X),X,out=np.ones_like(X),where=X>0)
    # sin(X)/X >= 1-X²/6, and 1 <= sinh(X)/X <= sinh(Xmax)/Xmax.
    lo=rmin*np.sqrt(1-X**2/6);hi=rmax*xp*np.sqrt(A)
    assert np.all(np.isfinite(lo)) and np.all(X<np.pi/2)
    return lo,hi
def cover(N,M,sky,z,zh,mag,surv,C,thin=False):
    dt=np.pi/(2*N);df=2*np.pi/M;thetas=(np.arange(N)+.5)*dt;phis=(np.arange(M)+.5)*df
    th,ph=np.meshgrid(thetas,phis,indexing='ij');th=th.ravel();ph=ph.ravel()
    axes=np.column_stack([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)])
    # Sum of the two arc distances bounds the chord from any cell point to its centre.
    radius=dt/2+df/2+1e-12
    ms=mag-5*np.log10(z*(1+zh)/(1+z))
    calib=(surv[:,None]==surv[None,:])*.05**2
    P=C+np.diag((5/np.log(10)*250/(LIGHT*z))**2)
    variances=[C,P,P+calib];out=[None]*3;allz=[];minT=len(z);minP=len(z);maxerr=0.
    for begin in range(0,len(axes),128):
        sl=slice(begin,begin+128);mu=np.abs(axes[sl]@sky.T)
        L=np.maximum(0,mu-radius);U=np.minimum(1,mu+radius)
        tr=(L>=.25)&(U<=.55);po=(L>=.78)
        nt=tr.sum(axis=1);npole=po.sum(axis=1)
        if np.any(nt==0) or np.any(npole==0):raise ValueError((N,M,begin,min(nt),min(npole)))
        minT=min(int(min(nt)),minT);minP=min(int(min(npole)),minP)
        # Non-member columns receive benign placeholders and zero weights.
        lo,hi=bounds(z,np.where(tr|po,L,1.),np.where(tr|po,U,1.))
        t=tr/nt[:,None];p=po/npole[:,None];w=t-p
        obs=w@ms
        pred=(t*(5*np.log10(lo*(1+z)**2/z))).sum(axis=1)-(p*(5*np.log10(hi*(1+z)**2/z))).sum(axis=1)
        # Independent pointwise exact transfer check at centres (the interval proof covers all other points).
        exact,_=angular(z,np.where(tr|po,mu,1.));center=(w*5*np.log10(exact*(1+z)**2/z)).sum(axis=1)
        assert np.all(pred<=center+1e-10) and np.max(abs(w.sum(axis=1)))<2e-15
        for i,V in enumerate(variances):
            sig=np.sqrt(((w@V)*w).sum(axis=1));Z=(pred-obs)/sig
            j=np.argmin(Z);g=begin+j
            if out[i] is None or Z[j]<out[i]['weakest_sigma']:
                out[i]=dict(weakest_sigma=float(Z[j]),axis_center_ra_deg=float(np.degrees(ph[g])),
                    axis_center_dec_deg=float(90-np.degrees(th[g])),intermediate_count=int(nt[j]),polar_count=int(npole[j]),
                    measured_difference_mag=float(obs[j]),minimum_predicted_difference_mag=float(pred[j]),
                    exact_center_predicted_difference_mag=float(center[j]),standard_error_mag=float(sig[j]),
                    log10_one_sided_gaussian_tail=float(log_ndtr(-Z[j])/np.log(10)))
            if i==2 and not thin:allz.extend(Z.tolist())
    res=dict(cells=len(axes),theta_bins=N,phi_bins=M,angular_radius_upper_deg=float(np.degrees(radius)),minimum_counts=[minT,minP],
           published_covariance=out[0],extra_velocities=out[1],extra_velocities_and_survey_offsets=out[2])
    if not thin:res['stress_sigma_grid']=np.round(allz,3).tolist()
    return res
def fullshape(sky,z,zh,mag,C):
    L=cho_factor(C);g=cho_solve(L,np.ones(len(z)));g/=sum(g)
    def chisq(d):
        res=mag-5*np.log10((1+z)*(1+zh)*d);res-=res@g
        return float(res@cho_solve(L,res))
    iso=chisq(z/(1+z))
    def quantities(x):
        mu=np.abs(sky@axis(*x));return angular(z,mu)
    def score(x):
        d,X=quantities(x);bad=max(0.,float(np.max(X))-TURN)
        if bad or not np.all(np.isfinite(d)):return 1e7+1e4*bad
        return chisq(d)
    # Search the full first-distance-maximum branch; cover() does not rely on this search.
    results=[]
    for seed in (501,735,2511):
        b=[(0,np.pi/2),(0,2*np.pi)]
        cand=differential_evolution(score,b,seed=seed,popsize=26,maxiter=270,tol=1e-9,polish=False)
        res=minimize(score,cand.x,method='Nelder-Mead',options={'maxiter':480,'xatol':2e-9})
        d,X=quantities(res.x);ok=bool(np.isfinite(d).all() and np.max(X)<=TURN)
        results.append(dict(valid_branch=ok,objective=float(res.fun),chi2=chisq(d) if ok else None,
                  maximum_ray_angle=float(max(X)),axis_ra_deg=float(np.degrees(res.x[1])%360),
                  axis_dec_deg=float(90-np.degrees(res.x[0]))))
    return dict(isotropic_deSitter_chi2=iso,isotropic_dof=len(z)-1,product_searches=results)
def run():
    data=load();sky,z,zh,m,s,C=data
    base=cover(32,128,*data);second=cover(42,160,*data,thin=True)
    return dict(objects=len(z),surveys=len(set(s)),z_range=[min(z),max(z)],main=base,second=second,
        full_shape=fullshape(sky,z,zh,m,C),decision_threshold=3.,
        absolute_acceleration_calibration_used=False,
        assumptions='Deterministic covering of all unoriented axes on the prescribed planar comoving geometry. The absolute scale and magnitude intercept cancel. Within each cell the groups depend only on redshift and position. A joint rejection lies inside the event of rejection for the true cell. Tail levels assume the published approximately Gaussian distance errors and specified peculiar velocities or survey offsets. The calculated direction signature can also be compared directly in magnitudes.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
