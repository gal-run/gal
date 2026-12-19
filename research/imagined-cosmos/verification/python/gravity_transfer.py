"""Exact and independently truncated transfer matrix for marked-loop 2D CDT."""
from math import acosh, comb, cosh, exp, expm1, log, sqrt, tanh
import json
import numpy as np
from scipy.special import gammaln
from scipy.sparse.linalg import eigsh

def low_eigenvalues(coupling, size):
    m=np.arange(1,size+1,dtype=float)[:,None]
    n=m.T
    # sqrt(n/m) converts the marked entrance transfer matrix to a symmetric matrix.
    logs=gammaln(m+n)-gammaln(m)-gammaln(n+1)-(m+n)*coupling+0.5*np.log(n/m)
    matrix=np.exp(logs)
    return np.sort(eigsh(matrix,k=3,which="LA",return_eigenvectors=False,tol=1e-12,
                         v0=np.ones(size)))[::-1]

def exact_shape(n):
    weights=[comb(n-1,m-1) for m in range(1,n)]
    assert sum(weights)==2**(n-1)-1
    return sum((m*m)*x for m,x in enumerate(weights,1))/sum(weights)

def histories(t,max_volume):
    # Sum over closed labeled sequences by polynomial dynamic programming.
    # Each strip with lengths m,n has m+n triangles; every slice length is positive.
    sums=[0]*(max_volume+1)
    for first in range(1,max_volume//2+1):
        paths={(first,0):1}
        for step in range(t):
            nxt={}
            for (m,v),count in paths.items():
                lengths=[first] if step==t-1 else range(1,max_volume-v-m+1)
                for n in lengths:
                    nv=v+m+n
                    if nv>max_volume:continue
                    k=(n,nv);nxt[k]=nxt.get(k,0)+count*comb(m+n-1,n)
            paths=nxt
        for (_,v),count in paths.items():sums[v]+=count
    return sums

def run():
    spectra=[]
    for lam in (.25,1.,4.):
        for a in (.25,.125,.0625,.03125):
            delta=lam*a*a/2;kappa=log(2)+delta
            u=acosh(exp(delta));size=int(np.ceil(24/u))
            vals=low_eigenvalues(kappa,size);direct=-np.log(vals)/a
            expected=2*u/a*np.arange(1,4)
            assert np.max(abs(direct/expected-1))<1e-6
            spectra.append(dict(lambda_input=lam,spacing=a,max_length=size,levels=direct.tolist(),
                analytic_levels=expected.tolist(),continuum_gap=2*sqrt(lam),
                continuum_relative_error=float(direct[0]/(2*sqrt(lam))-1),
                max_spectral_relative_error=float(np.max(abs(direct/expected-1)))))
    traces=[]
    for t in (2,3,4):
        counts=histories(t,70)
        for g in (.24,.32):
            u=acosh(1/(2*g));q=exp(-2*t*u);z=q/(1-q)
            weights=np.array([float(c)*g**v for v,c in enumerate(counts)])
            numerical=weights.sum();mean=weights@np.arange(len(counts))/numerical
            analytic=2*t/tanh(u)/(1-q)
            assert abs(numerical/z-1)<1e-10 and abs(mean/analytic-1)<1e-9
            traces.append(dict(time_steps=t,fugacity=g,enumeration_ceiling=70,histories=sum(counts),enumerated_trace=numerical,
                spectral_trace=z,enumerated_mean_volume=mean,spectral_mean_volume=analytic))
    return dict(spectra=spectra,traces=traces,critical_fugacity=.5,
                normalization="kappa = ln(2) + a^2 * Lambda / 2; continuum energies are 2 k sqrt(Lambda)",
                fixed_volume_mean_entrance_length_squared=exact_shape(480),
                uncalibrated_dimensionless_gap_ratio=2)
if __name__=="__main__":print(json.dumps(run(),indent=2))
