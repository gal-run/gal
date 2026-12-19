"""Constant scalar de Sitter response under simultaneous Ricci and Euler curvature couplings."""
from math import exp,sqrt
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import eigvalsh
from scipy.optimize import root,brentq
from micro_thermal import save


class Theory:
    def __init__(self,G,F0,h,Fp,fp,F2,f2,W2):
        self.G=G;self.F0=F0;self.h=h;self.p=Fp;self.q=fp;self.P=F2;self.Q=f2;self.W=W2
        self.w=6*h*Fp+24*h*h*fp;self.n=len(fp)
    def jets(self,x):
        F=self.F0+self.p@x+.5*x@self.P@x
        W=3*self.F0*self.h+self.w@x+.5*x@self.W@x
        return F,self.p+self.P@x,self.q+self.Q@x,W,self.w+self.W@x
    def operators(self):
        b=self.p+8*self.h*self.q
        K=self.G+1.5*np.outer(b,b)/self.F0
        M=self.W-6*self.h*self.P-24*self.h**2*self.Q-6*self.h*np.outer(b,b)/self.F0
        return K,M,b
    def statics(self,T):
        def residual(y):
            x=y[:-1];h=y[-1];F,p,q,W,w=self.jets(x)
            return np.r_[3*F*h-W-T,w-6*h*p-24*h*h*q]
        sol=root(residual,np.r_[np.zeros(self.n),self.h],tol=1e-12)
        assert max(abs(residual(sol.x)))<4e-13
        return sol.x
    def constraint(self,x,v,H,T=0):
        F,p,q,W,w=self.jets(x)
        return 3*F*H**2-v@self.G@v/2-W-T+3*H*(p@v)+24*H**3*(q@v)
    def hubble(self,x,v,T=0):
        z=sqrt(self.h)
        return brentq(lambda H:self.constraint(x,v,H,T),.65*z,1.45*z,xtol=5e-15)
    def rhs(self,t,y,T=0):
        n=self.n;x=y[:n];v=y[n:2*n];H=y[-1];F,p,q,W,w=self.jets(x)
        ch=6*F*H+3*p@v+72*H*H*(q@v)
        cp=3*H*H*p-w+3*H*self.P@v+24*H**3*self.Q@v
        cv= -self.G@v+3*H*p+24*H**3*q
        b=p+8*H*H*q
        mat=np.block([[self.G,(-3*b)[:,None]],[cv[None,:],np.array([[ch]])]])
        rhs=np.r_[-3*H*self.G@v-w+6*H*H*p+24*H**4*q,-cp@v]
        return np.r_[v,np.linalg.solve(mat,rhs)]
    def constrained_jacobian(self,eps):
        n=self.n
        def f(y):return self.rhs(0,np.r_[y,self.hubble(y[:n],y[n:])])[:-1]
        return np.column_stack([(f(eps*u)-f(-eps*u))/(2*eps) for u in np.eye(2*n)])
    def follow(self,dx,Tend):
        n=self.n;v=np.zeros(n);y=np.r_[dx,v,self.hubble(dx,v)]
        sol=solve_ivp(self.rhs,(0,Tend),y,method="DOP853",rtol=4e-12,atol=2e-14,max_step=.17,
                      t_eval=np.linspace(0,Tend,101))
        assert sol.success
        c=max(abs(self.constraint(s[:n],s[n:2*n],s[-1])) for s in sol.y.T)
        assert c<5e-11
        return dict(time=sol.t.tolist(),relative_field_norm=(np.linalg.norm(sol.y[:n],axis=0)/np.linalg.norm(dx)).tolist(),
                    max_constraint=c)


def assess(theory,label):
    n=theory.n;K,M,b=theory.operators();s=np.linalg.solve(M,2*b/theory.F0)
    mass=eigvalsh(M,K);chi=1+1.5*theory.F0*theory.h*s@M@s
    eps=3e-6;pp=theory.statics(eps);mm=theory.statics(-eps)
    direct=3*theory.F0*(pp[-1]-mm[-1])/(2*eps)
    assert abs(direct-chi)<2e-7
    h=sqrt(theory.h)
    jac=theory.constrained_jacobian(1e-6)
    analytic=np.block([[np.zeros((n,n)),np.eye(n)],[-np.linalg.solve(K,M),-3*h*np.eye(n)]])
    err=np.max(abs(jac-analytic));assert err<2e-7
    ev=np.linalg.eigvals(jac);maxgrowth=max(x.real for x in ev)
    assert (min(mass)>0)==(maxgrowth<0)
    return dict(label=label,fields=n,h=theory.h,F=theory.F0,b_norm=np.linalg.norm(b),mass_squared=mass.tolist(),
                predicted_tidal_response=chi,finite_shift_tidal_response=direct,linearization_error=err,
                fastest_rate=maxgrowth,trajectory=theory.follow(np.ones(n)*1e-6,18/h))


def main():
    z=np.zeros((1,1));f1=.05;h=1.
    # V=24 h_*² f+C gives H²=h_* identically even as T varies.
    cancel=Theory(np.eye(1),1.,h,np.zeros(1),np.array([f1]),z,z,z)
    rows=[assess(cancel,"tuned constant curvature")]
    exact=[]
    for T in [-.4,-.1,0,.1,.4]:
        x=-T/(24*h*h*f1);s=cancel.statics(T)
        assert abs(s[-1]-h)<1e-14 and abs(s[0]-x)<1e-13
        exact.append(dict(T=T,field=x,h=s[-1]))
    rng=np.random.default_rng(371)
    for n in [1,2,3,5]:
        C=rng.normal(size=(n,n));G=np.eye(n)+.08*C.T@C
        P=rng.normal(size=(n,n))*.04;P=P+P.T;Q=rng.normal(size=(n,n))*.01;Q=Q+Q.T
        p=rng.normal(size=n)*.12;q=rng.normal(size=n)*.022
        h=.63+.05*n;F=1.2;b=p+8*h*q
        W=6*h*P+24*h*h*Q+6*h*np.outer(b,b)/F+1.5*np.eye(n)+.03*C.T@C
        rows.append(assess(Theory(G,F,h,p,q,P,Q,W),str(n)+" mixed"))
    q=np.array([.1,-.07]);p=-8*q
    rows.append(assess(Theory(np.eye(2),1.,1.,p,q,np.zeros((2,2)),np.zeros((2,2)),np.eye(2)),"couplings cancel"))
    m=rows[0];assert abs(m["predicted_tidal_response"])<1e-13 and m["trajectory"]["relative_field_norm"][-1]>20
    assert abs(rows[-1]["predicted_tidal_response"]-1)<1e-12
    save("window-gauss",dict(controls=rows,shifting_exact_saddle=exact,seed=371,
        scope="Dimensionless nonlinear controls. Full scalar evolution plus the time derivative of the gravitational constraint, with the initial constraint solved. Stability here refers to the homogeneous scalar modes. Exact cancellation is a saddle; h_star is supplied in V."))
    print("GAUSS",[(r["label"],r["predicted_tidal_response"],r["fastest_rate"],r["trajectory"]["relative_field_norm"][-1]) for r in rows],flush=True)


if __name__=="__main__":main()
