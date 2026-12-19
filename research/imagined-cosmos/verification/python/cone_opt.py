"""Positive two-mode covariance, exact finite-grid support functions and conic least squares."""
import numpy as np
from scipy import sparse
from scipy.linalg import solve_triangular
import clarabel
SCALE=4.
def nodes(n):return np.geomspace(3e-5,.4,n) if n>1 else np.array([.025])
def hats(k,n):
    if n==1:return np.ones((len(k),1))
    u=np.interp(np.log(k),np.log(nodes(n)),np.arange(n))
    a=np.minimum(u.astype(int),n-2);f=u-a;out=np.zeros((len(k),n));i=np.arange(len(k))
    out[i,a]=1-f;out[i,a+1]=f
    return out
def aggregate(K,k,n):
    return (K@hats(k,n)).transpose(0,2,1).reshape(len(K),3*n)
def whiten(cov,E,y):
    L=np.linalg.cholesky(cov)
    return solve_triangular(L,E,lower=True),solve_triangular(L,y,lower=True)
def repair(X,fixed,cap):
    Y=np.array(X).reshape(-1,3).copy()
    for row in Y:
        a,b,c=row
        if fixed:
            c=max(0.,c)
            if cap is not None:c=min(c,cap-1)
            row[:]=1,np.clip(b,-np.sqrt(c),np.sqrt(c)),c
        else:
            s,U=np.linalg.eigh([[a,b],[b,c]]);s=np.maximum(0,s)
            if cap is not None and sum(s)>cap:s*=cap/sum(s)
            M=(U*s)@U.T;row[:]=M[0,0],M[0,1],M[1,1]
    return Y.ravel()
def support(q,fixed,cap):
    A,B,C=q.reshape(-1,3).T
    if fixed:
        if cap is None:
            if np.any(C>=0):return float('inf')
            return float(sum(A-B**2/(4*C)))
        h=np.sqrt(cap-1)
        z=np.full(len(C),h);neg=C<0;z[neg]=np.minimum(h,abs(B[neg])/(-2*C[neg]))
        return float(np.sum(A+abs(B)*z+C*z*z))
    ev=(A+C+np.hypot(A-C,B))/2
    if cap is None:return 0. if np.all(ev<=0) else float('inf')
    return float(cap*np.sum(np.maximum(ev,0)))
def certificate(E,y,x,fixed,cap):
    delta=y-E@x;D=float(np.linalg.norm(delta))
    if D<1e-14:return dict(upper=D,lower=0.)
    u=delta/D
    v=support(E.T@u,fixed,cap)
    return dict(upper=D,lower=max(0.,float(u@y-v)) if np.isfinite(v) else 0.)
def solve(E,y,fixed=True,cap=65.,smooth=0.):
    """E uses physical RR,RS,SS. Variables scale the charge by SCALE for conditioning."""
    n=E.shape[1]//3;m=len(y);scale=np.tile([1.,SCALE,SCALE*SCALE],n)
    H=E*scale
    pieces=[];rhs=[];cones=[]
    def add(mat,b,cone):
        pieces.append(mat);rhs.append(np.array(b));cones.append(cone)
    add(sparse.hstack([sparse.csc_matrix(H),sparse.eye(m)]),y,clarabel.ZeroConeT(m))
    def constraint(block):
        return sparse.hstack([sparse.kron(sparse.eye(n),block),sparse.csc_matrix((n*len(block),m))])
    if fixed:add(constraint([[1.,0.,0.]]),np.ones(n),clarabel.ZeroConeT(n))
    if cap is not None:add(constraint([[1.,0.,1.]]),np.full(n,cap),clarabel.NonnegativeConeT(n))
    pieces.append(constraint([[-1.,0.,-1.],[-1.,0.,1.],[0.,-2.,0.]]));rhs.append(np.zeros(3*n))
    cones.extend([clarabel.SecondOrderConeT(3) for _ in range(n)])
    pen=sparse.csc_matrix((3*n,3*n))
    if n>1 and smooth:
        L=sparse.kron(sparse.diags([-np.ones(n-1),np.ones(n-1)],[0,1],shape=(n-1,n)),sparse.eye(3))
        pen=smooth**2*(L.T@L)
    P=sparse.block_diag([pen,sparse.eye(m)],format='csc');A=sparse.vstack(pieces,format='csc')
    settings=clarabel.DefaultSettings();settings.verbose=False;settings.max_iter=220
    settings.tol_gap_abs=2e-8;settings.tol_gap_rel=1e-9;settings.tol_feas=3e-9
    solution=clarabel.DefaultSolver(sparse.triu(P,format='csc'),np.zeros(3*n+m),A,np.concatenate(rhs),cones,settings).solve()
    if solution.x is None:raise ArithmeticError(str(solution.status))
    xx=repair(solution.x[:3*n],fixed,cap)
    bound=certificate(H,y,xx,fixed,cap)
    # All reported model predictions use the repaired positive matrix at every knot.
    return xx*scale,dict(status=str(solution.status),iterations=solution.iterations,**bound,
        max_repair=float(np.max(abs(xx-np.array(solution.x[:3*n])))),normalized_trace_cap=cap,smoothing=smooth)
