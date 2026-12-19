"""Independent tetrad evaluation of the covariant, de-braided principal tensor."""
import random
from hashlib import sha256
import mpmath as mp
from core_initial import V,write
def main():
    mp.mp.dps=65;rng=random.Random(771923);u=lambda a,b:mp.mpf(str(rng.uniform(a,b)))
    s=mp.mpf('.3');eta=mp.diag([1,-1,-1,-1]);errors=[mp.mpf(0)]*3;positive=negative=0;strict=0
    for i in range(240):
        e=u(.002,.08);p=u(.0001,2);t=u(.025,.98);T=u(.96,1.06);m=u(.001,2)
        v=2*s-4*e*t*t;h=1+2*p*t;g=mp.matrix([u(-2,2) for _ in range(3)]);U=mp.matrix([u(-.5,.5) for _ in range(3)])
        # Every third state is near the least-protected shear with a large transverse current.
        n=(g/mp.norm(g)) if i%3==0 else mp.matrix([u(-1,1) for _ in range(3)])
        n=n/mp.norm(n);a,b,j,k,l=[u(-2,2) for _ in range(5)]
        S=mp.matrix([[a,j,k],[j,b,l],[k,l,-a-b]])
        if i%3==1:
            S=6*(p+e)*t*(n*n.T-mp.eye(3)/3);g=16*(g-n*mp.fdot(n,g))
        S2=mp.fdot(S,S);x=mp.fdot(n,S*n);g2=mp.fdot(g,g);u2=mp.fdot(U,U)
        td=(p*t+4*p*p*t*t-s*p/2+e*p*t*t+e-2*e*t-m/4+(T-1)/2-S2/6-m*u2/2+4*e*g2/(3*v))/(p+e)
        # Differentiate the Lagrangian on this branch rather than its reduced 3+1 coefficients.
        clock=lambda q:mp.sqrt((2*s-q)/(4*e))
        kx=lambda q:-3/(2*clock(q)*q)
        gx=lambda q:1/(2*clock(q)*q*q)
        K=kx(v);G=gx(v);KK=mp.diff(kx,v)/v;GG=mp.diff(gx,v)/v
        f=mp.matrix([v,0,0,0]);H=mp.zeros(4);H[0,0]=-8*e*t*td
        for j in range(3):
            H[0,j+1]=H[j+1,0]=-8*e*t*g[j]
            for k in range(3):H[j+1,k+1]=-v*(h*int(j==k)+S[j,k])
        X=v*H[:,0];box=sum(eta[j,j]*H[j,j] for j in range(4))
        omega=K+2*G*box+GG*v*v*H[0,0]-v**4*G**2/2
        theta=KK+GG*box+2*v*v*G*G
        tensor=omega*eta+theta*f*f.T-2*G*H-GG*(X*f.T+f*X.T)
        time=mp.matrix([1,0,0,0]);spatial=mp.matrix([0,*n]);Z=tensor[0,0]
        D=(mp.fdot(time,tensor*spatial)/Z)**2-mp.fdot(spatial,tensor*spatial)/Z
        jperp=16*e*e/(9*v*v)*(g2-mp.fdot(g,n)**2);floor=2*(T-1+(2+s)*e)
        target=2*S2/3-x*x+(x-4*(p+e)*t)**2+m*(1+2*u2)+12*e*t*(1-e*t)-floor-3*v*jperp/e
        for j,err in enumerate([abs(Z-3*(p+e)/(8*e*t*t)),abs(3*v*(p+e)**2/e*D-target),abs(mp.fdot(time,tensor*spatial)/Z)**2-(4*e*mp.fdot(g,n)/(3*v*(p+e)))**2]):
            errors[j]=max(errors[j],abs(err))
        if D<=0:negative+=1
        else:positive+=1
        if m>=floor+3*v*jperp/e:assert D>0;strict+=1
    assert max(errors)<mp.mpf('1e-50') and min(positive,negative,strict)>20,(errors,positive,negative,strict)
    pins=['results/'+n+'.json' for n in ('collapse-environment','collapse-return','clock-sky','cone-sky-cold','cone-sky-bridge')]
    pins+=['inputs/clock-grids/'+n+'-fine.npz' for n in ('cold','coldpure','bridge','bridgepure')]
    pins+=['python/'+n+'.py' for n in ('collapse_radial','collapse_background','collapse_harmonics','collapse_return','collapse_environment')]
    pins+=['inputs/clock-background/'+n+'.npz' for n in ('cold','bridge')]
    result=dict(digits=65,seed=771923,cases=240,positive=positive,negative=negative,certified=strict,absolute_errors=[float(q) for q in errors],inputs={x:sha256((V/x).read_bytes()).hexdigest() for x in pins})
    write('replay',result);print('TENSOR',positive,negative,strict,result['absolute_errors'])
if __name__=='__main__':main()
