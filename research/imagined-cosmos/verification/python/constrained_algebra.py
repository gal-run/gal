"""Independent periodic metric variation and Fourier-mode Dirac matrix checks."""
from pathlib import Path
import json
import numpy as np

V=Path(__file__).resolve().parents[1]

def periodic(n):
    grid=np.arange(n)*2*np.pi/n
    x,y,z=np.meshgrid(grid,grid,grid,indexing='ij')
    waves=np.meshgrid(*(np.fft.fftfreq(n,d=1/n) for _ in range(3)),indexing='ij')
    def derivatives(f):
        ff=np.fft.fftn(f)
        return [np.fft.ifftn(1j*k*ff).real for k in waves],np.fft.ifftn(-sum(k*k for k in waves)*ff).real
    # Off-shell metric, two independent lapse smearings and the curvature test function.
    psi=.17*np.cos(x)+.06*np.sin(y+z)-.04*np.cos(2*x-y)
    u=.8+.33*np.sin(y+z)+.27*np.cos(x)
    lapse=1+.18*np.cos(x)+.12*np.sin(y+z);clock=.87+.18*np.cos(2*x-y)
    def density(v):
        dp,lp=derivatives(v)
        return np.exp(v)*(-4*lp-2*sum(g*g for g in dp))
    def C(v):return np.mean(u*density(v))
    gr,lp=derivatives(psi);gu,lu=derivatives(u)
    lap_h=np.exp(-2*psi)*(lu+sum(a*b for a,b in zip(gr,gu)))
    trace=density(psi)*u/2-2*np.exp(3*psi)*lap_h
    direction=lapse*clock/2
    expected=np.mean(lapse*clock*trace)
    fd=[(C(psi+h*direction)-C(psi-h*direction))/(2*h) for h in [1e-3,1e-4,1e-5]]
    flat_nonuniform=-2*np.mean(lapse*clock*lu)
    zero=-2*np.mean(lu)
    assert abs(fd[-1]-expected)<1e-8 and abs(flat_nonuniform)>.01 and abs(zero)<1e-12
    return dict(grid=n,curved_nested_bracket=float(expected),finite_differences=fd,
                absolute_error=float(abs(fd[-1]-expected)),flat_inhomogeneous=float(flat_nonuniform),
                flat_uniform=float(zero))


def run():
    rng=np.random.default_rng(4119);worst=0.;nonsingular=0;quadratic=0.
    for i in range(64):
        k=rng.normal(size=3);k2=k@k;A=k2*np.eye(3)-np.outer(k,k)
        null=np.sum(A*A)-.5*np.trace(A)**2
        worst=max(worst,abs(null))
        # Change the DeWitt trace coefficient as an independent negative control.
        g=.43;quad=np.sum(A*A)-g*np.trace(A)**2
        quadratic=max(quadratic,abs(quad-(2-4*g)*k2**2))
        p,a,b=rng.uniform(.1,1),*rng.normal(size=2);q=4*p*k2
        mat=np.array([[0,a,0,q],[-a,0,q,b],[0,-q,0,0],[-q,-b,0,0]])
        assert np.isclose(np.linalg.det(mat),q**4,rtol=1e-10) and np.linalg.matrix_rank(mat)==4
        nonsingular+=1
    zero=np.array([[0,1.2,0,0],[-1.2,0,0,.4],[0,0,0,0],[0,-.4,0,0]])
    cases=[periodic(n) for n in [12,20,32]]
    assert worst<2e-12 and quadratic<2e-12 and np.linalg.matrix_rank(zero)==2
    assert abs(cases[-1]['curved_nested_bracket']-cases[-2]['curved_nested_bracket'])<1e-10
    out=dict(fourier_modes=nonsingular,deformed_symbol_absolute_error=quadratic,adm_null_error=worst,
             illustrative_zero_block_rank=int(np.linalg.matrix_rank(zero)),periodic_cases=cases,
             conventions='M_Pl=1 and rho=1 in the numerical bracket; spatial mean is the coordinate volume average; finite differences vary the full conformal metric at fixed independent smearings.')
    (V/'results/constrained-algebra.json').write_text(json.dumps(out,indent=2)+'\n')
    print('BRACKET',json.dumps(out))
if __name__=='__main__':run()
