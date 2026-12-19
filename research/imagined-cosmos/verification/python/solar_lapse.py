"""Positive-lapse contour and Airy Green function for closed homogeneous gravity, with a volume insertion."""
from pathlib import Path
import json
import mpmath as mp

V=Path(__file__).resolve().parents[1]
mp.mp.dps=45
I=mp.j
pi=mp.pi
H=2*pi**2


def action(n,a,b,lam):
    return lam**2*n**3/36+n*(3-lam*(a+b)/2)-3*(b-a)**2/(4*n)


def volume(n,a,b,lam):
    return 2*pi**2*(n*(a+b)/2-lam*n**3/18)


def fixed_q(lam,a,b,h=H):
    lam,a,b,h=map(mp.mpf,(lam,a,b,h))
    z=lambda q:mp.exp(I*pi/3)*(12*pi**4)**(mp.mpf(1)/3)*(lam*q-3)/(h*lam)**(mp.mpf(2)/3)
    C=2**(mp.mpf(1)/3)*3**(mp.mpf(2)/3)*mp.exp(I*2*pi/3)*pi**(mp.mpf(5)/3)/(h*lam)**(mp.mpf(1)/3)
    l,r=sorted([a,b])
    return C*(mp.airyai(z(l))-I*mp.airybi(z(l)))*mp.airyai(z(r))


def contour(lam,a,b,angle,h=H):
    lam,a,b,h=map(mp.mpf,(lam,a,b,h));rot=mp.exp(I*angle)
    pref=mp.sqrt(3*pi*I/(2*h))
    def base(t):
        n=rot*t
        return pref*rot*mp.exp(I*2*pi**2/h*action(n,a,b,lam))/mp.sqrt(n)
    def val(t,index):
        if t==0 or t==mp.inf:return 0
        n=rot*t;z=base(t)
        if index==0:return z
        u=-I*volume(n,a,b,lam)/h
        if index==1:return z*u
        if index==2:return z*(u*u+I*2*pi**2*n**3/(18*h))
        return z*u*u
    nodes=[0,mp.mpf(".15"),1,3,7,mp.inf]
    return [mp.quad(lambda t:val(t,index),nodes) for index in range(4)]


def pair(z):
    return [float(mp.re(z)),float(mp.im(z))]


def main():
    checks=[]
    a=mp.mpf(".35");b=mp.mpf("1.9")
    for lam0 in [1,2,3,4]:
        lam=mp.mpf(lam0)
        exact=lambda L:fixed_q(L,a,b)
        truth=[exact(lam),mp.diff(exact,lam),mp.diff(exact,lam,2)]
        for angle in ([pi/8,pi/6] if lam0==2 else [pi/6]):
            vals=contour(lam,a,b,angle)
            errors=[float(abs(v/t-1)) for v,t in zip(vals,truth)]
            assert max(errors)<1e-25,errors
            W=mp.diff(lambda q:fixed_q(lam,a,q),b,2)/truth[0]
            inferred=(3-H**2*W/(12*pi**4))/b
            assert abs(inferred-lam)<mp.mpf("1e-30")
            checks.append(dict(lambda_input=lam0,angle_degrees=float(angle*180/pi),green=pair(vals[0]),
                               connected_volume=pair(I*H*vals[1]/vals[0]),relative_errors=errors,
                               inverse_lambda_from_WDW=pair(inferred),wrong_second_derivative_fraction=float(abs(vals[3]/truth[2]-1))))
    ref=mp.mpf(2);den=lambda L:fixed_q(L,a,mp.mpf("1.1"));amp=lambda L:fixed_q(L,a,b)/den(L)
    contrast=mp.diff(amp,ref)/amp(ref)
    jump=mp.diff(lambda q:fixed_q(ref,q,a),a,direction=1)-mp.diff(lambda q:fixed_q(ref,q,a),a,direction=-1)
    assert abs(jump/(-6*pi**2*I/H)-1)<mp.mpf("1e-25")
    # Suppressed and enhanced conjugate saddles have opposite absolute Morse heights
    # in the classically forbidden mixed-boundary example, on the unshifted real-lapse cycle.
    roots=mp.polyroots([ref**2,0,36-6*ref*(a+b),0,9*(b-a)**2])
    saddles=[dict(n=pair(n),height=float(mp.re(I*2*pi**2*action(n,a,b,ref)/H))) for n in roots]
    assert sum(r["height"]>0 for r in saddles)==sum(r["height"]<0 for r in saddles)==2
    out=dict(checks=checks,jump=pair(jump),boundary_ratio_log_derivative=pair(contrast),saddles=saddles,
             units="k=1, 8 pi G=1 and hbar=2 pi^2. q is a squared scale factor in the source's rescaled variables; numbers test the contour, not late-universe data.",
             interpretation="The positive-lapse contour gives a causal Green function at each input lambda. Its parameter can be reconstructed from its curvature if the Green function is known. The contour supplies no measured value of that curvature.")
    (V/"results/solar-lapse.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print("LAPSE",max(max(v["relative_errors"]) for v in checks),out["jump"],out["boundary_ratio_log_derivative"],flush=True)


if __name__=="__main__":main()
