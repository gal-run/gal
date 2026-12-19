"""Differentiate the original curved-space equilibria and perturb the constrained metric equations."""
import json
from math import sqrt
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq, root

SEED=270310
def symmetric(rng,n,scale):
    m=rng.normal(0,scale,(n,n))
    return (m+m.T)/2

def sample(rng,n,index):
    L=rng.uniform(.2,1.8);F0=rng.uniform(.7,2);H=sqrt(L/3);rho0=.27
    a=rng.normal(0,.3,n);b=rng.normal(0,.2,n)
    Af=symmetric(rng,n,.25);Bf=symmetric(rng,n,.2)
    q=a+8*L*b/3
    mixing=2*L*np.outer(q,q)/F0
    u=2*L*a+(8/3)*L*L*b
    base=2*L*Af+(8/3)*L*L*Bf
    if index%3==0:
        mat=rng.normal(0,.7,(n,n));U2=base+mixing+mat@mat.T+.13*np.eye(n)
    elif index%3==1:
        mat=rng.normal(0,.7,(n,n));U2=base+mixing-mat@mat.T-.16*np.eye(n)
    else:U2=symmetric(rng,n,.9)
    K=U2-base-mixing
    z=np.eye(n)+1.5*np.outer(q,q)/F0
    stable=bool(min(eigh(K,z,eigvals_only=True))>0)
    # Near an exactly singular Hessian the finite difference is poorly conditioned.
    # Keep the case, choose an offset scaled to the smallest singular value squared.
    least=min(np.linalg.svd(K,compute_uv=False))
    step=8e-6*min(1.,least)**2
    if step<2e-12:raise ArithmeticError('Random suite hit numerical resolution.')
    quad=lambda x,A: .5*x@A@x
    def functions(x):
        F=F0+a@x+quad(x,Af)
        pot=F0*L-rho0+u@x+quad(x,U2)+.05*np.sum(x**4)
        return F,pot,a+Af@x,b+Bf@x,u+U2@x+.2*x**3
    def constraint_roots(dr):
        def residual(y):
            x=y[:-1];l=y[-1];F,p,A,B,U=functions(x)
            return np.r_[U-2*l*A-(8/3)*l*l*B,F*l-rho0-dr-p]
        answer=root(residual,np.r_[np.zeros(n),L],tol=5e-13)
        assert max(abs(residual(answer.x)))<2e-13
        return answer.x
    pos,neg=constraint_roots(step),constraint_roots(-step)
    finite=(pos-neg)/(2*step)
    predicted=1+(2*L/F0)*q@np.linalg.solve(K,q)
    ferr=abs(F0*finite[-1]-predicted)/max(1,abs(predicted))
    assert ferr<1e-5,(n,index,least,step,ferr)
    if stable:assert predicted>=1-1e-12
    # Independent implementation: solve nonlinear Friedmann for H at every perturbed point.
    # Then solve the time-differentiated constraint and scalar EOM for Hdot and phiddot together.
    def flow(y):
        x=y[:n];v=y[n:];F,p,A,B,U=functions(x)
        def C(h):return 3*F*h*h-.5*v@v-p-rho0+3*h*(A@v)+24*h**3*(B@v)
        h=brentq(C,.8*H,1.2*H,xtol=7e-16)
        Cx=3*h*h*A-U+3*h*(Af@v)+24*h**3*(Bf@v)
        Cv=-v+3*h*A+24*h**3*B
        CH=6*F*h+3*A@v+72*h*h*(B@v)
        system=np.eye(n+1);system[0]=np.r_[CH,Cv];system[1:,0]=-3*A-24*h*h*B
        rhs=np.r_[-Cx@v,-3*h*v-U+6*h*h*A+24*h**4*B]
        return np.r_[v,np.linalg.solve(system,rhs)[1:]]
    eye=np.eye(2*n);delta=2e-6
    measured=np.column_stack([(flow(delta*d)-flow(-delta*d))/(2*delta) for d in eye])
    exact=np.block([[np.zeros((n,n)),np.eye(n)],[-np.linalg.solve(z,K),-3*H*np.eye(n)]])
    jerr=float(np.max(abs(measured-exact)))
    assert jerr<1e-7
    growing=bool(max(np.linalg.eigvals(measured).real)>0)
    assert growing!=stable
    direction=(2/F0)*np.linalg.solve(K,q)
    norm=float(direction@z@direction)
    mixing_share=1.5*(q@direction)**2/(F0*norm)
    quotient=float(direction@K@direction)/(norm*H*H)
    assert abs(quotient*(predicted-1)-4*mixing_share)<1e-9
    eigen=eigh(K,z,eigvals_only=True)[0]/(H*H)
    assert eigen<quotient+1e-9
    growth_bound=(sqrt(9+16*mixing_share/(1-predicted))-3)/2 if predicted<1 else None
    measured_fastest=float(max(np.linalg.eigvals(measured).real)/H)
    if growth_bound is not None:assert measured_fastest+1e-8>=growth_bound
    return dict(fields=n,case=index,stable=stable,susceptibility=float(predicted),
                tangent_metric_mixing_share=float(mixing_share),
                rayleigh_mass_squared_over_H2=quotient,
                predicted_min_growing_exponent_over_H=growth_bound,
                measured_fastest_exponent_over_H=measured_fastest,
                finite_difference=float(F0*finite[-1]),relative_fd_error=float(ferr),
                flow_jacobian_abs_error=jerr)

def published_seesaw():
    # Batra, Hinterbichler, Hui & Kabat (2008), their positive f appears with a minus sign.
    # Our conventions are F=1, U=-J*phi, f=-eta*phi^2/2. Parameters are test values.
    rho=1.;C=.01**2*(rho-.01);rows=[]
    for eta in (1e-8,1e-4,1.):
        J=sqrt(8*eta*C/3)
        for lo,hi in [(0,2*rho/3),(2*rho/3,rho)]:
            L=brentq(lambda x:x*x*(rho-x)-C,lo,hi,xtol=1e-15)
            phi=3*J/(8*eta*L*L)
            assert abs(L-(rho-J*phi))<2e-13
            q=-(8/3)*L*eta*phi;Z=1+1.5*q*q
            K=(8/3)*L*L*eta-2*L*q*q
            S=L/(3*L-2*rho)
            mixed=1.5*q*q/Z
            mass_ratio=K/(Z*L/3)
            assert abs(mass_ratio*(S-1)-4*mixed)<3e-11
            gamma=2*(-mass_ratio)/(sqrt(9-4*mass_ratio)+3) if mass_ratio<0 else None
            rows.append(dict(Lambda_value=L,eta=eta,J=J,fixed_rho=rho,
                             susceptibility=S,metric_mixing_share=mixed,
                             mass_squared_over_H2=mass_ratio,growth_over_H=gamma,
                             e_fold_time_in_Hubble_units=(1/gamma if gamma else None)))
    return rows

def run():
    rng=np.random.default_rng(SEED)
    results=[sample(rng,n,i) for n in (1,2,3,4,6) for i in range(30)]
    stable=[r for r in results if r['stable']]
    return dict(seed=SEED,cases=results,stable_cases=len(stable),published_seesaw=published_seesaw(),
        unstable_cases=len(results)-len(stable),
        stable_range=[min(r['susceptibility'] for r in stable),max(r['susceptibility'] for r in stable)],
        sub_Einstein_stable_count=sum(r['susceptibility']<1-1e-10 for r in stable),
        sub_Einstein_unstable_count=sum(r['susceptibility']<1 for r in results if not r['stable']),
        max_relative_finite_difference_error=max(r['relative_fd_error'] for r in results),
        max_dynamical_jacobian_error=max(r['flow_jacobian_abs_error'] for r in results),
        scope='A deterministic numerical cross-check of the analytic implication, not a prior or a population likelihood. One third planted positive Hessians, one third negative, one third freely sampled symmetric potential Hessians. No branch discarded.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
