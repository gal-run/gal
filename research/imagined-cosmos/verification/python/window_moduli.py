"""Independent Jordan-frame scalar and pure metric equilibrium tests of the tidal susceptibility."""
from math import sqrt
import numpy as np
from scipy.optimize import root,brentq
from micro_thermal import save


def model(H,alpha,rho,seed):
    # Fundamental Jordan action F R/2 - W - T, dimensionless local particle rods.
    # Initial M_EH²=F(0)=1 and R0=4rho. Choose W, F in the Jordan frame.
    n=len(alpha);rng=np.random.default_rng(seed)
    d=rng.normal(size=(n,n));d=(d+d.T)*.07;R0=4*rho
    g=-2*alpha
    hF=np.outer(g,g)+d;gW=R0*g/2
    hW=H+R0*hF/2+R0*np.outer(g,g)/2
    def metric(x):
        z=np.exp(g@x+x@d@x/2)
        return z,z*(g+d@x)
    def pot(x):
        return rho+gW@x+x@hW@x/2+.17*(x@x)**2, gW+hW@x+.68*(x@x)*x
    def equilibrium(T):
        def equations(y):
            x=y[:-1];R=y[-1];F,df=metric(x);W,dw=pot(x)
            return np.r_[dw-.5*R*df,R*F-4*(W+T)]
        sol=root(equations,np.r_[np.zeros(n),R0],tol=1e-12)
        assert max(abs(equations(sol.x)))<3e-13
        x=sol.x[:-1];R=sol.x[-1];F,_=metric(x);W,_=pot(x)
        return (R/4,W+T,x,F)
    s=-4*np.linalg.solve(H,alpha)
    tide=1+.5*rho*(s@H@s);rods=1+rho*(s@H@s)
    errors=[];rows=[]
    for e in (2e-4,4e-5,8e-6):
        lo=equilibrium(-e);hi=equilibrium(e)
        calc=[(hi[k]-lo[k])/(2*e) for k in (0,1)]
        errors.append(max(abs(np.array(calc)-[tide,rods])))
        rows.append(dict(shift=e,jordan_tide=calc[0],jordan_density=calc[1]))
    assert errors[-1]<1e-6,(rho,tide,rods,errors)
    return dict(fields=n,baseline_density=rho,eigenvalues=np.linalg.eigvalsh(H).tolist(),coupling=alpha.tolist(),
                H=H.tolist(),response_tide=tide,response_density=rods,jordan_reminimizations=rows,error=errors[-1])


def metric_control(a,b,c,R0):
    # f(R)=R+aR²+bR³-2c, Einstein coefficient normalized to one before multiplying f'.
    F=1+2*a*R0+3*b*R0**2;f2=2*a+6*b*R0;m2=(F-R0*f2)/(3*f2)
    def trace(R):return R-b*R**3-4*c
    t0=trace(R0)/4;e=2e-6
    def curvature(T):return brentq(lambda R:trace(R)-4*T,R0*.8,R0*1.2,xtol=2e-15)
    central=F*(curvature(t0+e)-curvature(t0-e))/(8*e)
    chi=1+R0/(3*m2)
    assert abs(central-chi)<1e-9 and F>0 and m2>0
    return dict(a=a,b=b,c=c,R0=R0,T0=t0,F=F,mass_squared=m2,trace_derivative=central,scalar_derivative=chi)


def main():
    rng=np.random.default_rng(73803);rows=[]
    for n in (1,2,3,6):
        for k in range(3):
            u=rng.normal(size=(n,n));H=.8*np.eye(n)+u.T@u
            alpha=rng.uniform(-.45,.45,n);rho=(.18,1.,2.5)[k]
            rows.append(model(H,alpha,rho,31+n+k))
    controls=[model(np.diag([1.,2.]),np.array([.3,.2]),0.,20),
              model(np.diag([1.,2.]),np.array([.3,.2]),-.5,21),
              model(np.diag([-1.,2.]),np.array([.5,0]),1.,22),
              model(np.eye(3),np.zeros(3),1.,23)]
    H=np.diag([0.,2.]);a=np.array([0.,.3]);ss=[]
    for null in [-9.,0.,14.]:
        s=np.array([null,-.6]);assert max(abs(H@s+4*a))<1e-13
        ss.append(1+.5*s@H@s)
    assert max(ss)==min(ss) and all(r["response_tide"]>=1 for r in rows)
    fr=[metric_control(.05,.04,.07,.5),metric_control(.17,-.01,.12,1.15),metric_control(.32,0.,.10,.8)]
    state=dict(stable=rows,controls=controls,singular=dict(compatible=ss,incompatible_null_residual=4*.1),
               metric_trace=fr,max_jordan_error=max(x["error"] for x in rows),random_seed=73803)
    save("window-moduli",state)
    print("MODULI",len(rows),min(x["response_tide"] for x in rows),max(x["response_tide"] for x in rows),
          state["max_jordan_error"],[x["response_tide"] for x in controls],ss,[x["trace_derivative"] for x in fr],flush=True)


if __name__=="__main__":main()
