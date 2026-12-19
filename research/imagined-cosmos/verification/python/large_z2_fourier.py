"""Matrix-free reconstruction of a band-limited periodic longitudinal velocity field."""
import numpy as np
from scipy.fft import rfftn, irfftn
from scipy.ndimage import map_coordinates
from scipy.signal import resample
from scipy.sparse.linalg import LinearOperator, cg

from flamingo_modes import cic

def solve_field(x,velocity,L,out_n,penalty):
    n=64
    shape=(n,)*3
    point=(x*n/L).T
    axis=np.fft.fftfreq(n)*n*(2*np.pi/L)
    r=np.fft.rfftfreq(n)*n*(2*np.pi/L)
    qq=[axis[:,None,None],axis[None,:,None],r[None,None,:]]
    k=np.sqrt(sum(a*a for a in qq))
    support=(k>0)&(k<=.10)
    denominator=np.where(support,k,1.)
    vector=[(1j*q/denominator)*support for q in qq]
    density=len(x)/n**3
    reg=density*penalty*(1.+(k/.07)**4)
    # Modes outside the fitted ball have no predicted signal. Constrain them
    # independently with a penalty to make the full real-grid operator nonsingular.
    reg=np.where(support,reg,density)
    def forward(u):
        f=rfftn(u,workers=2)
        return np.column_stack([map_coordinates(irfftn(a*f,s=shape,workers=2),point,
                               order=1,mode="grid-wrap",prefilter=False) for a in vector])
    def adjoint(samples):
        g=np.zeros((*shape,3))
        cic(g,np.ascontiguousarray(samples),x,L)
        transformed=sum(np.conj(a)*rfftn(g[...,j],workers=2) for j,a in enumerate(vector))
        return irfftn(transformed,s=shape,workers=2)
    def multiply(q):
        u=q.reshape(shape)
        return (adjoint(forward(u))+irfftn(reg*rfftn(u,workers=2),s=shape,workers=2)).ravel()
    def precondition(q):
        return irfftn(rfftn(q.reshape(shape),workers=2)/(reg+density*support),s=shape,workers=2).ravel()
    # Use a deterministic test independent of the velocity data.
    rng=np.random.default_rng(710661)
    q=rng.normal(size=shape)
    p=rng.normal(size=velocity.shape)
    lhs=np.sum(forward(q)*p)
    rhs=np.sum(q*adjoint(p))
    np.testing.assert_allclose(lhs,rhs,atol=1e-8,rtol=1e-10)
    np.testing.assert_allclose(np.sum(forward(np.ones(shape))**2),0.,atol=1e-15)
    dimensions=int(np.prod(shape))
    A=LinearOperator((dimensions,dimensions),matvec=multiply,dtype=float)
    P=LinearOperator(A.shape,matvec=precondition,dtype=float)
    center=velocity.mean(axis=0)
    d=adjoint(velocity-center).ravel()
    it=[]
    u,code=cg(A,d,M=P,rtol=1e-4,atol=0.,maxiter=72,callback=lambda _:it.append(1))
    rel=np.linalg.norm(multiply(u)-d)/np.linalg.norm(d)
    assert np.isfinite(rel) and code>=0
    freq=rfftn(u.reshape(shape),workers=2)
    ans=[]
    for j,a in enumerate(vector):
        col=irfftn(a*freq,s=shape,workers=2)
        for ax in range(3):
            col=resample(col,out_n,axis=ax)
        ans.append(col+center[j])
    vel=np.stack(ans,axis=-1)
    r=np.sqrt(np.mean((forward(u.reshape(shape))+center-velocity)**2))
    return vel,dict(relative_normal_equation_residual=float(rel),iterations=len(it),
        converged=(code==0),adjoint_absolute_error=float(abs(lhs-rhs)),residual_rms_kms=float(r),
        ridge=penalty,solver_mesh=n,field_bandlimit_hmpc_inverse=.10)
