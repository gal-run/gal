"""Two spatial curvature differences and a conserved-charge window of a Gaussian initial sky."""
import numpy as np
from scipy.integrate import cumulative_trapezoid,quad
from scipy.special import spherical_jn,log_ndtr,logsumexp
from scipy.optimize import minimize
from core_initial import read,witness,write,shape,V
from functools import lru_cache

@lru_cache(maxsize=256)
def template(e,size,amp,sig):
    cal=witness(e);K=cal['curvature_over_Hstar2']*amp
    L=read('collapse-environment.json')['models']['cold' if e<1e-6 else 'bridge'][1]['scalar']['chiH']*size
    radius=np.linspace(0,2*L,6001);field=K*shape(radius,L)
    gamma=np.sqrt(1-radius**2*field);q=radius*field/(gamma*(1+gamma))
    zeta=-cumulative_trapezoid(q[::-1],radius[::-1],initial=0)[::-1]
    rho=radius*np.exp(-zeta);R=np.interp(L,radius,rho);sigma=R*sig
    assert min(np.diff(rho))>0
    def kernel(r,d):
        if d==0:factor=1
        else:
            y=2*r*d/sigma**2
            factor=np.divide(-np.expm1(-y),y,out=np.ones_like(y),where=y!=0)
        return np.sqrt(2/np.pi)*r**2/sigma**3*np.exp(-.5*((r-d)/sigma)**2)*factor
    mean=lambda d:np.trapezoid(zeta*kernel(rho,d),rho)
    vals=np.array([mean(d*R) for d in (0,1,2)])
    # Independently integrate the underlying monotone map by Gauss-Legendre radial quadrature.
    from scipy.interpolate import CubicSpline
    zf=CubicSpline(rho,zeta)
    check=[quad(lambda r:float(zf(r)*kernel(np.asarray(r),d*R)),0,rho[-1],epsabs=4e-15,points=[R],limit=120)[0] for d in (0,1,2)]
    assert max(abs(vals-check))<max(1e-13,2e-7*max(vals))
    return R/cal['reference_Hstar_per_Mpc'],(vals[:-1]-vals[1:]),float(zeta[0]),float(max(abs(vals-check)))
def covariance(model,R,frac,modes=4801):
    raw=np.array(read('cone-sky-'+model+'.json')['12-free-smooth']['state']);nodes=np.geomspace(3e-5,.4,len(raw))
    k=np.geomspace(.001,.084,modes);ln=np.log(k);P=2.1e-9*(k/.05)**-.035
    rr,rs,ss=[np.interp(ln,np.log(nodes),col) for col in raw.T];j=spherical_jn(0,k*R);j2=spherical_jn(0,2*k*R)
    W=np.array([1-j,j-j2,np.ones_like(k)])*np.exp(-.5*(k*R*frac)**2)
    return np.array([[np.trapezoid(P*W[i]*W[j]*((rr if j<2 else rs) if i<2 else (rs if j<2 else ss)),ln) for j in range(3)] for i in range(3)])
def box(cov,target,tol,charge):
    sig=np.sqrt(np.diag(cov));C=cov/np.outer(sig,sig);a=target/sig[:2];width=abs(a)*tol
    low=a-width;high=a+width
    if charge:low=np.r_[low,-.1];high=np.r_[high,.1]
    else:C=C[:2,:2]
    assert np.min(np.linalg.eigvalsh(C))>1e-10 and min(high-low)>0
    d=len(low);A=np.linalg.inv(C);det=np.linalg.slogdet(C)[1]
    opt=minimize(lambda x:float(x@A@x/2),np.clip(np.zeros(d),low,high),jac=lambda x:A@x,bounds=list(zip(low,high)),method='L-BFGS-B')
    dual=A@opt.x
    # A global lower bound on x^T C^{-1} x from a feasible dual vector, even with imperfect minimization.
    q=max(0.,2*np.sum(np.where(dual>0,dual*low,dual*high))-dual@C@dual)
    const=-d/2*np.log(2*np.pi)-det/2
    upper=min(0.,const+np.log(high-low).sum()-q/2)
    for l,h in zip(low,high):
        outer=max(l,-h,0.);upper=min(upper,np.log(h-l)-.5*np.log(2*np.pi)-outer**2/2)
        if outer:upper=min(upper,float(log_ndtr(-outer)))
    def integ(n):
        z,w=np.polynomial.legendre.leggauss(n);axes=[(l+h)/2+z*(h-l)/2 for l,h in zip(low,high)]
        xyz=np.stack(np.meshgrid(*axes,indexing='ij'),axis=-1);wt=np.stack(np.meshgrid(*([w]*d),indexing='ij'),axis=-1)
        return const+np.log((high-low)/2).sum()+logsumexp(np.log(wt).sum(axis=-1)-np.einsum('...i,ij,...j->...',xyz,A,xyz)/2)
    exact=integ(28);coarse=integ(12)
    return dict(log10_analytic_upper=float(upper/np.log(10)),log10_quadrature=float(exact/np.log(10)) if abs(coarse-exact)<.02 else None,
                correlation=C.tolist(),center_sigma=a.tolist(),shape_given_center_sigma=float((a[1]-C[1,0]*a[0])/np.sqrt(1-C[1,0]**2)),
                log10_quadrature_refinement=float(abs(exact-coarse)/np.log(10)))
def main():
    rows=[]
    for e,model in [(2e-8,'cold'),(.002,'bridge')]:
        for size in (.5,1.,2.,4.):
            measured=read('core-threshold-base.json')
            found=[q['interval'] for q in measured if q['width']==e and q['size']==size and q['n']==256]
            for amp,tag in [(1.,'reference')]+([(sum(found[0])/2,'present')] if found else []):
                for frac in (1.,.5):
                    R,target,center,err=template(e,size,amp,frac);C=covariance(model,R,frac);C0=covariance(model,R,frac,1601)
                    cases={f'{tol:g}-{label}':box(C,target,tol,with_charge) for tol in (.05,.2,.5) for label,with_charge in [('joint',True),('marginal',False)]}
                    row=dict(model=model,size=size,tag=tag,amp=amp,gaussian_sigma_over_R=frac,R_Mpc=R,zeta0=center,smoothed=target.tolist(),sigma=np.sqrt(np.diag(C)).tolist(),covariance=C.tolist(),independent_mean_error=err,
                             fractional_covariance_quadrature_change=float(np.linalg.norm(C-C0)/np.linalg.norm(C)),band_contains_inverse_radius=bool(.001<1/R<.084),cases=cases)
                    rows.append(row)
                    if size==1 and frac==1:
                        n=cases['0.2-joint'];print('SHAPE',model,tag,R,n['center_sigma'],n['log10_analytic_upper'],n['log10_quadrature'],flush=True)
    write('statistics',dict(rows=rows,k_Mpc=[.001,.084],charge_center=0.,charge_halfwidth_in_rms=.1,scope='Random point, Gaussian band-limited curvature and relative-charge windows. A prescribed compensated profile only.'))
if __name__=='__main__':main()
