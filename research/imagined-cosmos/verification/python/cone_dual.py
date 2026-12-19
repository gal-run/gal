"""Find and certify unbounded primordial-cone witnesses on the released finite quadrature."""
from fractions import Fraction
import json,math
import numpy as np
from scipy import sparse
from scipy.linalg import solve_triangular
import clarabel
from cone_survey import Survey,V
from cone_opt import SCALE,whiten
def integers(x):
    a=[float(q).as_integer_ratio() for q in x];e=max(v.bit_length()-1 for _,v in a)
    return [p<<(e-(v.bit_length()-1)) for p,v in a],e
def exact_signs(A,u):
    z,ez=integers(u);bad=0
    for a in A:
        dots=[];e=[]
        for row in a:
            t,k=integers(row);dots.append(sum(x*y for x,y in zip(z,t)));e.append(k)
        ee=max(e);v,b,w=[d<<(ee-k) for d,k in zip(dots,e)]
        if v>0 or w>0 or 4*v*w<b*b:bad+=1
    return bad
def quadratic(v):return np.stack((v[:,0],v[:,1]/2,v[:,1]/2,v[:,2]),axis=1).reshape(-1,2,2)
def design(m,res=2048):
    g=Survey('gr');gm=g.K[:,0].sum(1);bg,_=g.bias(gm)
    s=Survey(m,res);b,_=s.bias(s.K[:,0].sum(1));idx=s.linear
    # Fix the physical fiducial bias using the same procedure on each grid.
    E=s.K.transpose(0,2,1).reshape(len(s.K),-1)*s.factors(b)[:,None]*np.tile([1.,SCALE,SCALE**2],len(s.k))
    C=s.cov[np.ix_(idx,idx)];L=np.linalg.cholesky(C)
    A,y=whiten(C,E[idx],(gm*g.factors(bg))[idx])
    au=(s.auto[idx]/np.sqrt(np.diag(C)));base=L.T@au;base/=np.linalg.norm(base)
    return A.reshape(len(y),-1,3).transpose(1,2,0),y,base
def trial(A,y,base):
    M=quadratic(A@base);d,U=np.linalg.eigh(M);valid=d[:,0]>np.finfo(float).eps*d[:,1]*2
    scaling=np.maximum(d,1e-13*np.maximum(d[:,1:],1e-200))
    Q=(U* (1/np.sqrt(scaling))[:,None,:])@U.transpose(0,2,1)
    # Congruence at each physical k preserves the polar sign and treats both transfer columns on an equal scale.
    col=A.transpose(0,2,1);B=np.stack((col[:,:,0],col[:,:,1]/2,col[:,:,1]/2,col[:,:,2]),axis=-1).reshape(A.shape[0],-1,2,2)
    P=Q[:,None]@B@Q[:,None];F=np.stack((P[:,:,0,0]+P[:,:,1,1],P[:,:,0,0]-P[:,:,1,1],2*P[:,:,0,1]),axis=1)
    f=F.reshape(-1,len(y));norm=np.max(abs(F),axis=(1,2));f=(F/np.maximum(norm,1e-200)[:,None,None]).reshape(-1,len(y))
    opt=clarabel.DefaultSettings();opt.verbose=False;opt.max_iter=200;opt.tol_feas=5e-10
    sol=clarabel.DefaultSolver(sparse.eye(len(y),format='csc'),-y,sparse.csc_matrix(f),np.zeros(len(f)),
                        [clarabel.SecondOrderConeT(3) for _ in A],opt).solve()
    v=np.array(sol.x);v/=max(np.linalg.norm(v),1e-100)
    largest=np.linalg.eigvalsh(Q@quadratic(A@v)@Q)[:,-1];minbase=np.linalg.eigvalsh(Q@M@Q)[:,0]
    correction=max(1e-12,float(np.max(largest/np.maximum(minbase,1e-100)))*1.001+1e-12)
    attempts=[]
    for shift in sorted(set([0., 1e-11, 1e-8, 1e-6, 1e-4, .001, .01, .1, correction,correction*10,correction*100])):
        u=v-shift*base
        if u@y<=0:break
        nb=exact_signs(A,u);attempts.append([shift,nb])
        if nb==0:
            us=[Fraction(float(q)) for q in u];ys=[Fraction(float(q)) for q in y]
            dot=sum(a*b for a,b in zip(us,ys));square=sum(a*a for a in us)
            threshold=Fraction(math.floor((float(dot)/np.linalg.norm(u)-1e-10)*1e8),10**8)
            assert dot>0 and threshold>0 and dot**2>=threshold**2*square
            return dict(lower=float(threshold),dual=u.tolist(),attempts=attempts,checked_signs=len(A),
                        well_conditioned_nodes=int(sum(valid)),status=str(sol.status),all_nodes=len(A),normalized_candidate=float(v@y),auto_direction=float(base@y),worst_base_eigen=float(minbase.min()))
    return dict(lower=0.,dual=None,attempts=attempts,checked_signs=0,well_conditioned_nodes=int(sum(valid)),status=str(sol.status),all_nodes=len(A),normalized_candidate=float(v@y),auto_direction=float(base@y),worst_base_eigen=float(minbase.min()))
def main():
    out={}
    for m,res in [('regular',2048),('regular-fine',4096),('bridge',2048),('cold',2048)]:
        A,y,base=design(m,res);out[m]=trial(A,y,base)
        print('EXACT POLAR',m,{k:v for k,v in out[m].items() if k!='dual'},flush=True)
    (V/'results/cone-dual.json').write_text(json.dumps(out,allow_nan=False,separators=(',',':'))+'\n')
if __name__=='__main__':main()
