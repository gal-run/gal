"""Bounds for independent positive matrices at every quadrature node of the observed windows."""
import json
import numpy as np
from scipy import sparse
from scipy.linalg import solve_triangular
import clarabel
from cone_opt import aggregate,hats,whiten,SCALE,support
from cone_survey import V,Survey
def largest(q):
    a,b,c=q.reshape(-1,3).T
    return .5*(a+c+np.hypot(a-c,b))
def spectrum(x):
    return x.reshape(-1,3)*np.array([1,SCALE,SCALE*SCALE])
def constrained(E,y,seed,cap,steps):
    # Orthonormal coordinates (a,sqrt(2)b,c) in the symmetric matrix space.
    n=E.shape[1]//3;zscale=np.tile([1.,1/np.sqrt(2.),1.],n);A=E*zscale
    L=np.linalg.eigvalsh(A@A.T)[-1]
    x=(seed.ravel()/zscale).reshape(n,3);z=x.copy();t=1.;best=(np.inf,0.,None);low=0.;history=[]
    def project(V):
        a,b,c=V.T;d=np.hypot(a-c,np.sqrt(2.)*b);l=(a+c+d)/2;h=(a+c-d)/2
        ma=np.maximum(0.,l);mi=np.maximum(0.,h)
        mask=ma+mi>cap;ma[mask]=np.minimum(cap,(cap+d[mask])/2);mi[mask]=cap-ma[mask]
        fact=np.divide(ma-mi,d,out=np.zeros_like(d),where=d>0);center=(ma+mi)/2
        return np.column_stack([center+.5*(a-c)*fact,b*fact,center+.5*(c-a)*fact])
    for i in range(steps+1):
        if i in (0,50,200,1000,3000,steps) or i%400==0:
            r=y-A@x.ravel();norm=float(np.linalg.norm(r));unit=r/norm
            low=max(low,float(unit@y-cap*np.maximum(largest(E.T@unit),0).sum()))
            if norm<best[0]:best=(norm,low,x.copy())
            history.append([i,norm,low])
        if i<steps:
            w=project(z-((A.T@(A@z.ravel()-y))/L).reshape(n,3))
            tnew=(1+np.sqrt(1+4*t*t))/2;z=w+(t-1)/tnew*(w-x);x=w;t=tnew
    return best[0],max(0.,low),spectrum(best[2].ravel()*zscale),history
def polar(E,y):
    # Projection onto the polar of an UNBOUNDED product of PSD cones.
    A=E.reshape(len(y),-1,3).transpose(1,2,0);nz=np.max(abs(A),axis=(1,2));A=A[nz>0]/nz[nz>0,None,None]
    # -A^T u PSD means its minus trace exceeds the norm of its traceless part.
    F=np.stack((A[:,0]+A[:,2],A[:,0]-A[:,2],A[:,1]),axis=1).reshape(-1,len(y))
    opts=clarabel.DefaultSettings();opts.verbose=False;opts.max_iter=150;opts.tol_feas=1e-9
    out=clarabel.DefaultSolver(sparse.eye(len(y),format='csc'),-y,sparse.csc_matrix(F),np.zeros(len(F)),
          [clarabel.SecondOrderConeT(3) for _ in A],opts).solve()
    v=np.array(out.x);norm=np.linalg.norm(v);u=v/max(norm,1e-16)
    violation=float(np.max(largest((A@u).ravel())))
    return dict(status=str(out.status),norm=float(norm),nominal_lower=float(u@y),max_normalized_polar_violation=violation,
         certified_lower_without_cap=float(max(0.,u@y)) if violation<=0 else 0.)
def main():
    gr=Survey('gr');g=gr.K[:,0].sum(1);bg,_=gr.bias(g);target=g*gr.factors(bg)
    fits=json.loads((V/'results/cone-survey.json').read_text());out={}
    for name in ('regular','bridge','cold'):
        s=Survey(name);b,_=s.bias(s.K[:,0].sum(1));idx=s.linear
        E=s.K.transpose(0,2,1).reshape(len(s.K),-1)*np.tile([1.,SCALE,SCALE**2],len(s.k))
        A,y=whiten(s.cov[np.ix_(idx,idx)],(s.factors(b)[:,None]*E)[idx],target[idx])
        start=hats(s.k,80)@np.array(fits[name]['gr-80-free']['state'])/np.array([1.,SCALE,SCALE**2])
        hi,lo,state,hist=constrained(A,y,start,65.,6000)
        p=polar(A,y)
        # Evaluate the witness independently in physical covariance coordinates.
        pred=np.einsum('rtk,kt->r',s.K,state)*s.factors(b)
        C=s.cov[np.ix_(idx,idx)];e=(pred-target)[idx];err=float(np.sqrt(e@np.linalg.solve(C,e)))
        np.testing.assert_allclose(err,hi,rtol=2e-9)
        out[name]=dict(upper=hi,lower=lo,uncapped_polar=p,iterations=hist,nodes=len(s.k),direct_witness=err)
        np.savez_compressed(V/'inputs/cone-windows'/(name+'-mesh-witness.npz'),k=s.k,state=state)
        print('MESH',name,hi,lo,p,flush=True)
    (V/'results/cone-mesh.json').write_text(json.dumps(out,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':main()
