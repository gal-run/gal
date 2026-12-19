"""Laboratory phase-circle positivity, renormalized vacuum energy, clock invariant and independent checks."""
import mpmath as mp
import numpy as np
from scipy.integrate import quad
from phase_matrix import Phase,INPUT,reference,save
mp.mp.dps=65

def spectral(model,theta,shift,mu,g=2):
    def value(angle):
        A=model.A(angle,shift)
        vals=mp.eighe(mp.matrix([[mp.mpc(x) for x in row] for row in A]),eigvals_only=True)
        scale=mp.mpf(str(mu))**2
        return -g/(64*mp.pi**2)*sum(v*v*(mp.log(v/scale)-mp.mpf('1.5')) for v in vals if v>0)
    return float(value(theta)-value(0))

def analyze(order):
    model=Phase(order);x=model.cos;d=model.scale;offset=model.offset
    chunks=[]
    for s in [model.shift,model.shift+.0001,.0025,.01,.04,.16]:
        m=model.beta(s);g=model.gap(x,s)
        chunks.append(dict(shift_eV2=s,lightest_eV=np.sqrt(s),beta=m,local_ratio=g/reference(),
                           barrier_ratio=model.gap(-1,s)/reference(),slope_per_phase=model.derivative_x(x,s)*(-np.sin(model.theta))))
    inversions=[]
    for deg in [2,4]:
        for name,pos in [('laboratory_phase',x),('crest',-1.)]:
            root=model.match(pos,deg)
            inversions.append(dict(component=name,spin=deg,lightest_eV=None if root is None else np.sqrt(root),
                   beta_eV=None if root is None else model.beta(root),within_local_beta_bound=root is not None and model.beta(root)<INPUT["comparison_only"]["beta_limit_eV"]))
    # Finite-cutoff integral of the raw log determinant approaches its independently renormalized spectral value.
    s=model.shift+.0013;mu=[.001,1.,5e3];checks=[]
    for t in [model.theta,.6,1.65,3.05]:
        val=model.gap(np.cos(t),s);sp=[spectral(model,t,s,q) for q in mu]
        err=max(abs(z-val) for z in sp)/max(abs(val),1e-24)
        assert err<2e-8,(t,order,err)
        checks.append(dict(theta=t,integral=val,independent_spectral=sp,max_rel=err))
    shift=s;A=model.A(model.theta,shift);e=np.sort(offset+shift)
    assert max(abs(np.linalg.eigvalsh(A)-e))<3e-17
    dm21=offset[1]-offset[0];dm32=offset[2]-offset[1];vand=dm21*dm32*(dm21+dm32)
    assert abs(model.z.imag-model.J*vand)<1e-24
    prod=np.prod(offset+model.shift)
    assert abs(prod-(model.B+2*model.z.real))<3e-23
    pred=np.array([-2*model.J*dm32,2*model.J*(dm21+dm32),-2*model.J*dm21])
    step=1e-5;num=(model.labels(model.theta+step,shift)-model.labels(model.theta-step,shift))/(2*step)
    assert max(abs(num-pred))<3e-12
    invariant=dm21**2+dm21*dm32+dm32**2;track=[]
    for t in np.linspace(-np.pi,np.pi,81):
        e=model.labels(t,shift);a,b=np.diff(e)
        assert abs((a*a+a*b+b*b)/invariant-1)<1e-11
        track.append(dict(theta=t,d21=a,d32=b))
    small=model.shift+.00002
    curvature=-np.cos(model.theta)*model.derivative_x(x,small)+np.sin(model.theta)**2*model.derivative_x(x,small, n=2)
    tilt=-np.sin(model.theta)*model.derivative_x(x,small)
    resistant=curvature-tilt/np.tan(model.theta)
    assert resistant>0
    return dict(order=order,z_real=model.z.real,z_imag=model.z.imag,phase=model.theta,J_CP=model.J,
                critical_lightest_mass_eV=np.sqrt(model.shift),critical_beta_eV=model.beta(model.shift),
                gap_at_threshold=chunks[0],grid=chunks,inversions=inversions,spectral_checks=checks,
                clock_derivative=pred.tolist(),mass_clock_ratio=-(dm32+2*dm21)/(2*dm32+dm21),
                eV4_splitting_invariant=invariant,constant_beta_in_track=model.beta(shift),clock_curve=track,
                linear_counterterm_cancelled_curvature=resistant)
def main():
    data=[analyze(o) for o in ["normal","inverted"]]
    save("spectrum",dict(reference_eV4=reference(),cases=data))
    for x in data:print("SPECTRUM",x["order"],x["phase"],x["critical_lightest_mass_eV"],x["gap_at_threshold"],x["inversions"],x["mass_clock_ratio"])
if __name__=="__main__":main()
