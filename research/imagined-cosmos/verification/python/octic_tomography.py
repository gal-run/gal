"""Fisher information in an illustrative co-spatial mass and Weyl reconstruction."""
import json
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from octic_perturbations import history,C_LIGHT

def information(nm,nl,r):
    # Profile the independent underlying signal amplitude P in this cell.
    C=np.array([[1+nm,r],[r,r*r+nl]])
    Ci=np.linalg.inv(C)
    dr=np.array([[0.,1.],[1.,2*r]])
    dp=np.array([[1.,r],[r,r*r]])
    def inner(x,y):return np.trace(Ci@x@Ci@y)/2.
    return inner(dr,dr)-inner(dp,dr)**2/inner(dp,dp)
def run():
    # Half sky, linear comoving modes. The two maps live in the same volume.
    ze=np.array([.03,.05,.075,.10,.14,.18,.23,.30])
    ke=np.geomspace(.01,.10,11)
    zs=.5*(ze[1:]+ze[:-1]);ks=np.sqrt(ke[1:]*ke[:-1])
    F=1/11
    def invE(z):
        a=1/(1+z);return 1/np.sqrt(.3/a**3+.7*(1-F*a**3)/(1-F))
    chi=np.array([C_LIGHT/70*quad(invE,0,z,epsrel=2e-12)[0] for z in ze])
    volumes=.5*(4*np.pi/3)*np.diff(chi**3)
    N=volumes[:,None]*np.diff(ke**3)[None,:]/(6*np.pi**2)
    r=np.empty_like(N); alt=np.empty_like(N)
    for j,k in enumerate(ks):
        for dest,cs in [(r,1.),(alt,1e-6)]:
            h=history(k,cs,zs[::-1],60)
            dest[:,j]=[1+row["source_excess"] for row in h[::-1]]
    signal=(alt-r).ravel();r=r.ravel()
    # N_i is independent effective real Fourier count, with both signs included.
    def significance(noise,kind):
        weight=N.ravel()/(noise+noise*r*r+noise**2)
        x=(np.broadcast_to(zs[:,None],N.shape)).ravel()
        cols={"fixed":[], "one_relative_gain":[r], "gain_and_linear_redshift":[r,r*x],
              "one_gain_per_shell":[r*np.repeat(np.arange(len(zs))==i,len(ks)) for i in range(len(zs))]}[kind]
        d=signal*np.sqrt(weight)
        if cols:
            design=np.asarray(cols).T*np.sqrt(weight[:,None])
            d=d-design@np.linalg.lstsq(design,d,rcond=None)[0]
        return float(np.linalg.norm(d))
    kinds=["fixed","one_relative_gain","gain_and_linear_redshift","one_gain_per_shell"]
    tests=[]
    for nm,nl,ratio in [(.01,.3,1.02),(.3,1.2,.98),(.65,.5,1.2)]:
        a=information(nm,nl,ratio);b=1/(nl+ratio*ratio*nm+nm*nl)
        assert abs(a/b-1)<2e-13
        tests.append(abs(a/b-1))
    return dict(z_edges=ze.tolist(),k_edges_Mpc=ke.tolist(),f_sky=.5,independent_modes=float(N.sum()),
      relative_signal=(alt.ravel()/r-1).reshape(N.shape).tolist(),mid_z=zs.tolist(),
      assumptions="Gaussian, linear, shared volume, two unbiased reconstructed 3D fields, uncorrelated white noise as a fixed fraction of local matter power in each tracer. Arbitrary underlying matter amplitude profiled per cell. No real survey selection, projection or reconstruction noise is assumed.",
      significance={str(noise):{key:significance(noise,key) for key in kinds} for noise in [.01,.1,1.]},
      maximum_noise_to_signal_power_per_tracer_for_3sigma={key:brentq(lambda n:significance(n,key)-3,1e-10,100.) for key in kinds},
      fisher_matrix_check=max(tests))
if __name__=="__main__":print(json.dumps(run(),indent=2))
