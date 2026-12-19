"""Full-covariance likelihood for a zero-intercept vacuum prediction in the 40 Pantheon bins."""
from io import BytesIO
from math import log,sqrt
from pathlib import Path
import json
from zipfile import ZipFile
import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.optimize import minimize_scalar
from scipy.linalg import cho_factor,cho_solve
from gravity_running import expansion,ROOT,Y0

def run():
    with ZipFile(ROOT/"inputs/volume-gravity-data.zip") as src:
        rows=np.loadtxt(BytesIO(src.read("lcparam_DS17f.txt")))
        flat=np.loadtxt(BytesIO(src.read("sys_DS17f.txt")))
    z,zh,mag,err=rows[:,1],rows[:,2],rows[:,4],rows[:,5]
    n=len(z);assert n==int(flat[0])==40
    cov=flat[1:].reshape((n,n))+np.diag(err*err)
    assert np.max(abs(cov-cov.T))<1e-10 and np.linalg.eigvalsh(cov)[0]>0
    def curve(kind,om=.3,y0=Y0):
        if kind=="milne":return 5*np.log10((1+zh)*np.sinh(np.log1p(z)))
        if kind=="coast":return 5*np.log10((1+zh)*np.log1p(z))
        if kind=="matter":return 5*np.log10((1+zh)*2*(1-1/np.sqrt(1+z)))
        def ef(t):return expansion(t,om,y0=y0) if kind=="running" else sqrt(1+om*((1+t)**3-1))
        chi=np.array([quad(lambda t:1/ef(t),0,t,epsabs=1e-12,epsrel=4e-13)[0] for t in z])
        return 5*np.log10((1+zh)*chi)
    def evaluate(which):
        sel=np.where(which)[0];C=cov[np.ix_(sel,sel)];L=cho_factor(C);one=np.ones(len(sel));u=cho_solve(L,one)
        def fit(model):
            r=(mag-model)[sel];M=r@u/(one@u);d=r-M
            return dict(chi2=float(d@cho_solve(L,d)),M=float(M))
        def best(k):
            opt=minimize_scalar(lambda om:fit(curve(k,om))["chi2"],bounds=(.05,.65),method="bounded",options={"xatol":1e-10})
            return dict(omega_fit=opt.x,**fit(curve(k,opt.x)))
        rr={k:fit(curve(k)) for k in ("matter","coast","milne")}
        rr["running_zero"]=fit(curve("running",1.));rr["lambda_fit"]=best("lcdm");rr["running_with_intercept"]=best("running")
        rr["delta_zero_minus_fitted"]=rr["running_zero"]["chi2"]-rr["lambda_fit"]["chi2"]
        # Independent inverse-covariance normal equations including the nuisance dimension.
        inv=np.linalg.inv(C);r=(mag-curve("running",1.))[sel];direct=r@inv@r-(r@inv@one)**2/(one@inv@one)
        assert abs(direct-rr["running_zero"]["chi2"])<2e-7
        return dict(n=len(sel),models=rr,independent_chi2_error=abs(direct-rr["running_zero"]["chi2"]))
    E=lambda t:expansion(t,1.)
    sol=solve_ivp(lambda t,x:[1/E(t)],(0,float(max(z))),[0.],t_eval=z,rtol=2e-12,atol=2e-15,method="DOP853")
    other=5*np.log10((1+zh)*sol.y[0]);recheck=np.max(abs(other-curve("running",1.)));assert recheck<1e-9
    base=curve("running",.3153);one=np.ones(n);L=cho_factor(cov);u=cho_solve(L,one)
    def projection(om):
        d=base-curve("lcdm",om);d-=d@u/(one@u);return float(d@cho_solve(L,d))
    opt=minimize_scalar(projection,bounds=(.300,.330),method="bounded",options={"xatol":1e-13})
    delta=base-curve("lcdm",opt.x);delta-=delta@u/(one@u)
    return dict(full=evaluate(np.ones(n,dtype=bool)),below_z1=evaluate(z<1.),above_z0023=evaluate(z>.023),
        z=z.tolist(),magnitude=mag.tolist(),diagonal_total_sigma=np.sqrt(np.diag(cov)).tolist(),
        zero_model=curve("running",1.).tolist(),max_zero_minus_matter_mag=float(max(abs(curve("running",1.)-curve("matter")))),
        nuisance_projection=dict(matched_omega=opt.x,max_remaining_magnitude=float(max(abs(delta))),separation_in_current_covariance=sqrt(opt.fun)),
        ray_ode_max_mag_error=float(recheck),H0_normalization_sensitivity_mag=float(max(abs(curve("running",1.,Y0*(74/67.36)**2)-curve("running",1.,Y0*(64/67.36)**2)))))
if __name__=="__main__":print(json.dumps(run(),indent=2))
