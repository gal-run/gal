"""Check the historic trace, a homogeneous Octic comparator, and a canonical cyclic solution."""
import json,math
import numpy as np
import scipy.integrate as si
import sympy as sp

def even_ratio(e):
    return ((3*e+1)*(2*e+1)*(1-e)*(3*e-2)/
            ((3*e-1)*(2*e-1)*(1+e)*(3*e+2)))

def closed(e,a0,M=1.):
    omega=math.sqrt(2)/(a0*e)
    def point(s):
        u=math.cos(s);a=a0*(1+e*u);v=-a0*e*omega*math.sin(s)
        acc=-a0*e*omega*omega*u
        rho=3*M*M*(v*v+1)/a**2
        p=-M*M*(2*a*acc+v*v+1)/a**2
        return a,v,acc,rho,p
    def norm(s):
        u=math.cos(s);return M*e*math.sqrt(3+2*u/e)/(1+e*u)
    def V(s):
        a,v,ac,r,p=point(s);return (r-p)/2
    period=2*math.pi
    quadr=lambda f:si.quad(f,-math.pi,math.pi,epsabs=2e-11,epsrel=5e-13,limit=200)[0]
    vol=quadr(lambda s:point(s)[0]**3)
    trace=quadr(lambda s:point(s)[0]**3*(-point(s)[3]+3*point(s)[4]))/vol
    delta_phi=quadr(norm)
    # Check the Klein-Gordon equation without dividing by a field velocity at a turning point.
    def state(t,y):
        a,v,angle,ph,kin=y;s=angle
        u=math.cos(s)
        dc=-math.sin(s)
        slope=-(10*u+2/e+12*e)/(1+e*u)**3*dc*M*M/(a0*a0*norm(s))
        return [v,-a*(kin*kin-V(s))/(3*M*M),kin/norm(s),kin,-3*(v/a)*kin-slope]
    y0=[point(0)[0],0.,0.,0.,norm(0)*omega]
    sol=si.solve_ivp(state,[0,period/omega],y0,method='DOP853',rtol=8e-14,atol=3e-15,max_step=period/(1000*omega),dense_output=True)
    assert sol.success
    grid=np.linspace(0,period,75)
    val=sol.sol(grid/omega)
    ode_error=max(float(np.max(abs(val[0]-[point(s)[0] for s in grid]))/a0),
                  abs(val[3,-1]/delta_phi-1))
    assert abs(trace)<2e-11/a0**2 and ode_error<3e-7,(e,trace,ode_error)
    # Finite differences in canonical field coordinates at each extremum, with two spacings.
    checks=[]
    for h in (.001,.0005):
        cur=[]
        for s in (0.,math.pi):
            ds=si.quad(norm,s,s+h,epsabs=1e-14)[0]
            cur.append(2*(V(s+h)-V(s))/ds**2)
        checks.append(cur[0]/abs(cur[1]))
    assert abs(checks[-1]/even_ratio(e)-1)<1e-5
    return dict(e=e,scale=a0,canonical_phi_winding_over_M=delta_phi/M,numeric_average_trace=trace,
                ode_error=ode_error,curvature_ratio=even_ratio(e),finite_curvature_ratios=checks,
                field_nec_min_numerator=3-2/e,potential_width=V(math.pi)-V(0),period=period/omega)

def octic():
    cases=[]
    for R,B,M in [(1.,1.,1.),(4.,.7,1.),(.25,2.,1.8)]:
        nu=math.sqrt(3*R)/(2*M)
        x=lambda t:R/B/math.cosh(nu*t)**2
        vol=si.quad(lambda t:x(t),-48/nu,48/nu,epsabs=1e-12)[0]
        avg=si.quad(lambda t:x(t)**2,-48/nu,48/nu,epsabs=1e-12)[0]/vol
        h2=si.quad(lambda t:x(t)*R/(3*M*M)*math.tanh(nu*t)**2,-48/nu,48/nu,epsabs=1e-12)[0]/vol
        delta=R-7*B*avg/4
        assert abs(delta+R/6)<2e-13 and abs(delta+1.5*M*M*h2)<1e-13
        cases.append(dict(R=R,B=B,M=M,volume_weighted_a3=avg,residual_flux_energy=delta,
                          inferred_by_mean_H2=-1.5*M*M*h2,peak_a3=R/B))
    return cases

def virial():
    rows=[]
    for amp in (.25,1.6,2.8):
        # Periodic flat-space oscillator as independent check of the endpoint identity; geometry is a prescribed control.
        sol=si.solve_ivp(lambda t,y:[y[1],-math.sin(y[0]),y[1]**2,1-math.cos(y[0]),y[0]*math.sin(y[0])],
                         (0,26),[amp,0,0,0,0],method='DOP853',rtol=5e-13,atol=1e-14,dense_output=True)
        from scipy.special import ellipk
        T=4*ellipk(math.sin(amp/2)**2);phi,v,Ivv,IU,Iforce=sol.sol(T)
        assert max(abs(phi-amp),abs(v),abs(Ivv-Iforce-phi*v))<1e-10
        eff=(Ivv/4-IU)/T
        assert eff<=-.5*IU/T
        rows.append(dict(amplitude=amp,period=T,mean_excess=IU/T,settled_vacuum_trace_contribution=eff))
    return rows

def main():
    e=sp.symbols('e',real=True)
    num=(3*e+1)*(2*e+1)*(1-e)*(3*e-2)
    den=(3*e-1)*(2*e-1)*(1+e)*(3*e+2)
    critical=sp.Poly(sp.diff(num,e)*den-num*sp.diff(den,e),e)
    candidates=[(float(r[0]),float(r[1])) for r,k in critical.intervals(eps=sp.Rational(1,10**12))
                if sp.Rational(2,3)<r[0]<1]
    ratios=[even_ratio((a+b)/2) for a,b in candidates]
    assert sp.expand(den-9*num-20*(3*e**2-e-1)**2)==0
    assert len(ratios)==1 and abs(ratios[0]-1/9)<1e-14
    curves=[closed(v,a) for v,a in ((.72,1.),(.8,1.),(.9,1.),(.8,3.))]
    assert abs(curves[1]['potential_width']/curves[3]['potential_width']-9)<1e-11
    print(json.dumps(dict(closed=curves,critical_e_brackets=candidates,max_curvature_ratio=ratios[0],
                          sharp_certificate="den-9*num = 20*(3*e^2-e-1)^2",flat_octic=octic(),cosine_virial=virial(),
                          cycle_memory=dict(retention=.9,index=83,next_separation=.9**83,
                                            max_absolute_error_for_disjoint_intervals=.9**83/2)),indent=2))
if __name__=='__main__':main()
