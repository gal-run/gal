"""Certified normal-ordering ceiling over continuous mixing angles; adversarial input sensitivity."""
import itertools
from fractions import Fraction as Q
from flint import arb, acb, ctx
import numpy as np
from scipy.optimize import differential_evolution
from phase_matrix import Phase,save,INPUT,reference
from phase_region import local

ctx.prec=96
def exact(q):
    q=Q(q);return arb(q.numerator)/q.denominator
def center(d):
    return Q(str(d))
def enclose(a,b):return exact(a).union(exact(b))
def bound(box):
    # Coordinates are multiples of pi, sin²(theta23), sin²(theta12), sin²(2theta13), d21, d32.
    delta,y,v,amp,a,k=[enclose(*s) if s[0]!=s[1] else exact(s[0]) for s in box]
    delta*=arb.pi();s=delta.sin();c=delta.cos();b=a+k
    h=(1-(1-amp).sqrt())/2
    t12=(v*(1-v)).sqrt();t23=(y*(1-y)).sqrt()
    U=(1-h).sqrt();V=h.sqrt()
    z=acb(c,s);zc=acb(c,-s)
    em=U*(a*t12*(1-y).sqrt()+V*y.sqrt()*(b-a*v)*zc)
    te=U*(-a*t12*y.sqrt()+V*(1-y).sqrt()*(b-a*v)*z)
    mt=acb(t23*(b*(1-h)-a*(1-v)+a*v*h)+a*t12*V*(2*y-1)*c,a*t12*V*s)
    R=(em*mt*te).real.lower()
    if not R>0:return None
    J=t12*t23*V*(1-h)*s
    I=(J*a*k*b).abs_upper()
    # Use the largest endpoint splittings to lower-bound the minimum common shift.
    au=a.upper();bu=b.upper();lo=arb(0);hi=arb(1)/64
    for _ in range(27):
        mid=(lo+hi)/2
        if mid*(mid+au)*(mid+bu)<4*R:lo=mid
        else:hi=mid
    if not lo>0:return None
    offsets=[lo,lo+a.lower(),lo+b.lower()]
    integral=arb(0)
    for i,lam in enumerate(offsets):
        others=[x for j,x in enumerate(offsets) if j!=i]
        integral+=lam*lam.log()/((others[0]-lam)*(others[1]-lam))
    u=INPUT["comparison_only"]
    rho=3*(exact(str(u["Mbar_eV"]))*exact(str(u["reference_H0"]))*exact(str(u["hbar_eVs"]))/exact(u["Mpc_km"]))**2*exact(str(u["Omega_Lambda"]))
    return (4/(32*arb.pi()**2)*I**2/R*integral/rho).upper()
def boxes(nuisance):
    s=INPUT["solar"];n=INPUT["normal"];z=Q(nuisance)
    def interval(value,minus,plus=None):
        return center(value)-z*center(minus),center(value)+z*center(plus if plus is not None else minus)
    return [(Q(-1),Q(1)),(Q(37,100),Q(63,100)),interval(s["s12"],s["s12_sigma"]),
            interval(n["sin2_2theta13"],.0027),interval(s["d21"],s["d21_sigma"]),interval(n["d32"],.00003,.00004)]
def certify():
    root=boxes(0);stack=[(root,0)];accepted=[];count=0;threshold=exact(Q(99,100))
    while stack:
        b,depth=stack.pop();r=bound(b);count+=1
        if r is not None and r<threshold:
            accepted.append(float(r));continue
        if depth>18:raise ArithmeticError("bounding subdivision exhausted")
        # Keep angular cells comparable in the natural parameter scales.
        i=0 if (b[0][1]-b[0][0])/2>(b[1][1]-b[1][0])/Q(26,100) else 1
        lo,hi=b[i];c=(lo+hi)/2
        for pair in ((lo,c),(c,hi)):
            child=b.copy();child[i]=pair;stack.append((child,depth+1))
    return dict(boxes=len(accepted),evaluations=count,certified_strict_Dirac_bound=.99,
                largest_leaf_upper_approx=max(accepted),domain=[[-1,1],[.37,.63]],arb_precision_bits=ctx.prec)
def stress(k):
    limits=[(float(a),float(b)) for a,b in boxes(k)]
    def model(v):
        dp,y,v12,a13,d21,d32=v
        return Phase("normal",delta=dp*np.pi,s23=y,s12=v12,s13=(1-np.sqrt(1-a13))/2,d21=d21,d32=d32)
    def objective(v):
        m=model(v);return -local(m,m.shift,4)/reference()
    opt=differential_evolution(objective,limits,seed=3821,popsize=7,maxiter=95,tol=6e-7,polish=True)
    m=model(opt.x);actual=m.gap(m.cos,m.shift,4)/reference()
    np.testing.assert_allclose(-opt.fun,actual,rtol=3e-8)
    return dict(sigma_box=k,numerically_attained_Dirac_ratio=actual,parameters=opt.x.tolist(),
                absolute_mass_floor_eV=np.sqrt(m.shift),independent_checks=["fixed Gauss quadrature","adaptive integral"])
def main():
    c=certify();print("CERTIFIED",c,flush=True)
    sts=[stress(k) for k in (0,1,2,3)]
    print("CHALLENGE",[(s["sigma_box"],s["numerically_attained_Dirac_ratio"]) for s in sts],flush=True)
    save("uniform",dict(nominal=c,stress=sts,parameter_order=["delta/pi","sin2theta23","sin2theta12","sin2_2theta13","d21_eV2","d32_eV2"],
         scope="Interval certificate only at central nuisance inputs; simultaneous nuisance envelopes are adversarial boxes, not joint credible regions. Attained lower bounds on the nuisance-box maxima."))
if __name__=="__main__":main()
