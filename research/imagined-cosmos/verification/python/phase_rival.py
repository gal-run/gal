"""Optimal interior measurement against an affine-in-determinant rival and first-order clock error."""
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.integrate import quad
from phase_matrix import Phase,reference,save,INPUT

def residual(m,s,lo,hi,t):
    if t<=0 or t>=1:return 0.
    e=m.roots(lo,s);d=m.scale;B=m.B*(hi-lo)/d**3
    def f(q):
        v=B/np.prod(q+e)
        if v<.015:
            y=sum((-1)**(i+1)*(t**i-t)*v**i/i for i in range(2,9))
        else:y=np.log1p(t*v)-t*np.log1p(v)
        return q*y
    return 2*d*d/(32*np.pi**2)*quad(f,0,np.inf,epsabs=1e-25,epsrel=5e-10,limit=180)[0]
def design(m,s,lo,hi):
    def margin(t):return residual(m,s,lo,hi,t)/(3*np.sqrt((1-t)**2+1+t*t))
    opt=minimize_scalar(lambda t:-margin(t),bounds=(.00001,.99999),method="bounded",options={"xatol":3e-10})
    t=opt.x;mid=lo+(hi-lo)*t;w=np.array([1-t,-1,t])
    R=residual(m,s,lo,hi,t)
    direct=(1-t)*m.gap(lo,s)+t*m.gap(hi,s)-m.gap(mid,s)
    np.testing.assert_allclose(R,direct,rtol=6e-5,atol=2e-25)
    slopes=np.array([m.derivative_x(x,s) for x in (lo,mid,hi)])
    # Errors-in-variables: residual is evaluated about the calibrated chord.
    chord_slope=(m.gap(hi,s)-m.gap(lo,s))/(hi-lo)
    dx=w*(slopes-chord_slope)
    return dict(x=[lo,mid,hi],t=t,residual_ratio=R/reference(),sigma_independent_ratio=margin(t)/reference(),
                common_additive_response=sum(w),common_x_slope=sum(dx)/reference(),
                sigma_independent_x=R/(3*np.linalg.norm(dx)),
                affine_chord_slope=chord_slope/reference())
def main():
    result={}
    for o in ("normal","inverted"):
        m=Phase(o);ss={"threshold":m.shift}
        if o=="inverted":ss["matched"]=m.match(m.cos)
        rr={}
        for ty,s in ss.items():
            eps=min(.02,1-m.cos,1+m.cos)*.8
            rr[ty]={"whole":design(m,s,-1.,1.),"near_lab":design(m,s,m.cos-eps,m.cos+eps)}
            print("RIVAL",o,ty,[(k,v["residual_ratio"],v["t"],v["sigma_independent_ratio"]) for k,v in rr[ty].items()])
        a=INPUT["solar"]["d21"];b=INPUT[o]["d32"];k=-(b+2*a)/(2*b+a)
        da=.01*a;clock=dict(slope=k,example_solar_step_eV2=da,atmospheric_step_eV2=k*da,
            sigma_atmospheric_difference_for_3sigma_eV2=abs(k*da)/3,
            independent_perturbed_epoch_eV2=abs(k*da)/(3*np.sqrt(2)))
        result[o]=dict(design=rr,clock=clock)
    save("rival",result)
if __name__=="__main__":main()
