"""Stationary scalar-tensor response from two independent equations and a dynamical test."""
from pathlib import Path
import argparse
import json
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

def perturb(name,f,B):
    f=np.array(f,dtype=float);B=np.array(B,dtype=float);n=len(f);F0=1.;h0=.2
    A=B+6*h0*np.outer(f,f)/F0
    def physics(phi):
        F=F0+f@phi
        U=3*F0*h0+6*h0*(f@phi)+.5*phi@A@phi
        g=6*h0*f+A@phi
        return F,U,g
    def both(dV):
        def jordan(y):
            F,U,g=physics(y[:-1]);h=y[-1]
            return np.r_[3*F*h-U-dV,g-6*h*f]
        j=root(jordan,np.r_[np.zeros(n),h0],tol=1e-11)
        def einstein(phi):
            F,U,g=physics(phi)
            return (g*F-2*(U+dV)*f)/F**3
        e=root(einstein,np.zeros(n),tol=1e-11)
        assert np.linalg.norm(jordan(j.x))<3e-13 and np.linalg.norm(einstein(e.x))<3e-13
        F,U,_=physics(e.x)
        assert np.max(abs(e.x-j.x[:-1]))<2e-12
        return j.x[-1],(U+dV)/(3*F),e.x
    pred=1/(3*F0)+2*h0/F0**2*f@np.linalg.solve(B,f)
    vals=[]
    for step in (.001,.0001,.00001):
        p=both(step);m=both(-step)
        vals.append(dict(shift=step,jordan=float((p[0]-m[0])/(2*step)),
                         einstein=float((p[1]-m[1])/(2*step)),
                         quadratic_reconstruction=float(1/(3*F0)+h0/2*((p[2]-m[2])/(2*step))@B@((p[2]-m[2])/(2*step)))))
    assert max(abs(vals[-1][v]-pred) for v in ('jordan','einstein','quadratic_reconstruction'))<2e-8
    return dict(name=name,planck_coupling=f.tolist(),energy_hessian=B.tolist(),eigenvalues=np.linalg.eigvalsh(B).tolist(),
                susceptibility=pred,relative_to_Einstein=3*F0*pred,finite_sources=vals)

def condensate(b,w):
    s=1-w;phi0=np.sqrt(s/b);eta=-24*b*s/(1+(1+6*b)*s)
    lam=(np.sqrt(9-4*eta)-3)/2
    a=b*b*phi0**2/(1+b*phi0**2)
    alt=np.max(np.roots([1+6*a,3*(1+6*a),-24*a]))
    assert abs(alt-lam)<1e-13
    def equations(_,y):
        phi,v=y;F=1+b*phi**2;Fp=2*b*phi;K=(F+6*b*b*phi**2)/F**2
        Kp=(Fp+12*b*b*phi)/F**2-2*K*Fp/F
        U=3*w+6*b*phi**2;W=U/F**2
        # Factored derivative keeps the perturbation accurate near stationarity.
        Wp=12*b*b*phi*(phi0-phi)*(phi0+phi)/F**3
        eps=K*v*v/2;H2=W/(3-eps)
        return (v,-(3-eps)*v-Kp*v*v/(2*K)-Wp/(K*H2))
    runs=[]
    for dx in (1e-7,-1e-7):
        sol=solve_ivp(equations,(0.,4.),[phi0+dx,lam*dx],rtol=2e-12,atol=1e-14,method='DOP853')
        assert sol.success
        measured=np.log(abs((sol.y[0,-1]-phi0)/dx))/4
        assert abs(measured-lam)<3e-5
        runs.append(dict(displacement=dx,measured_growth_exponent=measured))
    return dict(b=b,w=w,field=phi0,energy_hessian_over_H_E_squared=eta,jordan_growth=alt,
                einstein_growth=lam,growing_mode_efolds=1/lam,nonlinear_trajectories=runs)
def run():
    cases=[
        ('constant tensor Planck mass',[0],[[1]]),('stable single field',[.5],[[.6]]),
        ('unstable partial screening',[.5],[[-.6]]),('exact screening',[.5],[[-.3]]),
        ('stable three-field mixing',[.5,-.2,.3],[[2,.3,-.1],[.3,.8,.2],[-.1,.2,1.5]]),
        ('indefinite two-field mixing',[.45,.2],[[-.6,.2],[.2,1.2]])]
    rows=[perturb(*cfg) for cfg in cases]
    assert rows[1]['relative_to_Einstein']>1 and 0<rows[2]['relative_to_Einstein']<1 and abs(rows[3]['relative_to_Einstein'])<1e-14
    return dict(convention='h=H_J^2, chi=dh/dV; the benchmark holds instantaneous tensor F fixed. Finite-source shifts keep action potentials fixed.',
                tests=rows,condensates=[condensate(1.,w) for w in (-9.,0.,.5,.9)],
                scope='Classical constant-field, positive kinetic metric and positive tensor Planck mass. Quantum-state response, derivative couplings and rolling backgrounds require separate analysis.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args()
    s=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(s)
    else:print(s,end='')
