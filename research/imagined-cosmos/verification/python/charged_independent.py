"""Independent checks from the covariant action, numerical quadrature and galaxy covariance.

This program never imports the primary model implementation. Physical units are
chosen with the late Hubble rate and reference vacuum density equal to one.
"""
from pathlib import Path
from io import BytesIO
from hashlib import sha256
import gzip, json, math
import mpmath as mp
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import RegularGridInterpolator

V=Path(__file__).resolve().parents[1]
mp.mp.dps=65
D=mp.mpf(3)/7
def exact(h,s,zf):
    C=2*(zf-s);b=s/2;sign=mp.sign(C);absC=abs(C)
    def action(X):
        v=mp.sqrt(2*X);t=mp.sqrt(sign*(v/4-b))
        K=2*C-4*sign*mp.sqrt(absC)*t
        G=sign*mp.sqrt(absC)/(3*mp.sqrt(b))*(mp.atan(t/mp.sqrt(b)) if sign>0 else mp.atanh(t/mp.sqrt(b)))
        return K,G
    def Xof(n):
        H=mp.sqrt(1+D*mp.exp(-3*n));return (4*(b+C/(1+H)**2))**2/2
    n=-mp.log((h*h-1)/D)/3;X=Xof(n);v=mp.sqrt(2*X)
    K,G=action(X);k=lambda u:action(u)[0];g=lambda u:action(u)[1]
    kx=mp.diff(k,X);kxx=mp.diff(k,X,2);gx=mp.diff(g,X);gxx=mp.diff(g,X,2)
    J=v*kx+6*h*X*gx;energy=v*J-K
    z=-X*kx;M2=mp.mpf(1)/3
    B=2*v*X*gx/(M2*h)
    A=(2*X*(kx+2*X*kxx)+12*v*X*h*(gx+X*gxx))/(M2*h*h)
    DD=A+mp.mpf(3)/2*B*B
    def Bof(n):
        Y=Xof(n);H=mp.sqrt(1+D*mp.exp(-3*n))
        return 2*mp.sqrt(2*Y)*Y*mp.diff(g,Y)/(M2*H)
    Om=(1-s)*(h*h-1)/h**2
    Hp=-mp.mpf(3)/2*(h*h-1)/h
    Q=2*DD/(2-B)**2
    F=2*((2-B)*(-Hp/h+B/2)+mp.diff(Bof,n)-3*Om)/(2-B)**2
    Ceff=1+B**2/(2*DD*(F/Q))
    P=z*z*(1-(h*h-1)/(2*C))
    theory_Q=3*P/(h-z)**2;theory_F=z*((5*h-3)/2-z)/(h-z)**2
    kx_residual=kx+3*v*gx
    results=[z-(b*(h+1)+C/(h+1)),kx_residual,
             (h*h-1-(1-s)*(h*h-1)-energy)/h**2,
             mp.exp(3*n)*J/2-D/4,Q/theory_Q-1,F/theory_F-1,
             Ceff-(1+z/((5*h-3)/2-z))]
    return max(abs(v) for v in results),float(Q),float(F)

def power_audit(data):
    worst=0;count=0;closest_to_pole=1e6;crossings=[]
    for curve in data['curves']:
        factor=[]
        p=mp.mpf(curve['p'])
        for row in curve['points'][::3]:
            h=mp.mpf(row['h']);x=mp.mpf(row['x']);X=mp.exp(x);v=mp.sqrt(2*X);n=mp.mpf(row['N'])
            k=lambda u: -mp.log(u)/2 if p==0 else -(u**p-1)/(2*p)
            if p==mp.mpf('.5'):g=lambda u:mp.log(u)/(6*mp.sqrt(2))
            else:g=lambda u:u**(p-mp.mpf('.5'))/(6*mp.sqrt(2)*(p-mp.mpf('.5')))
            kx=mp.diff(k,X);gx=mp.diff(g,X);kxx=mp.diff(k,X,2);gxx=mp.diff(g,X,2)
            B=6*v*X*gx/h;A=3*(2*X*(kx+2*X*kxx)+12*v*X*h*(gx+X*gxx))/h**2
            Q=2*(A+mp.mpf('1.5')*B*B)/(2-B)**2
            hp=mp.mpf(row['hp']);xp=mp.mpf(row['xp'])
            dB=mp.diff(lambda u:6*mp.sqrt(2*u)*u*mp.diff(g,u)/h,X)*X*xp-B*hp/h
            W=3*D*mp.exp(-3*n)+4*row['radiation']
            F=2*((2-B)*(-hp/h+B/2)+dB-W/h**2)/(2-B)**2
            J=v*kx+6*h*X*gx
            vals=[(Q-row['kinetic'])/(1+abs(Q)),(F-row['gradient'])/(1+abs(F)),
                  mp.exp(3*n)*J/(mp.sqrt(2)*(D/4))-1,
                  (h*h-D*mp.exp(-3*n)-row['radiation']-row['T']-(v*J-k(X)))/(1+h*h)]
            worst=max(worst,float(max(map(abs,vals))));count+=1;factor.append(float(1-B/2))
        closest_to_pole=min(closest_to_pole,min(abs(v) for v in factor))
        if min(factor)<=0<=max(factor):crossings.append([float(p),curve['scenario']])
    assert worst<4e-9 and not crossings,(worst,crossings)
    return dict(samples=count,max_normalized_discrepancy=worst,smallest_sampled_abs_one_minus_half_braiding=closest_to_pole)

def geometry(y):
    ratio=float(mp.sqrt(1+D*(1+mp.mpf('2.334'))**3)*mp.quad(lambda zz:1/mp.sqrt(1+D*(1+zz)**3),[0,mp.mpf('2.334')]))
    assert abs(ratio-y['ap'])<2e-12
    results={};ins=json.loads((V/'inputs/rolling-ap-inputs.json').read_text())
    for key,rec in ins['samples'].items():
        points=np.loadtxt(BytesIO(gzip.decompress((V/'inputs'/rec['local']).read_bytes())))
        dx,dy=np.unique(points[:,0]),np.unique(points[:,1]);lookup={(x,y):l for x,y,l in points}
        vals=np.array([[-2*math.log(lookup[(x,y)]/points[:,2].max()) for y in dy] for x in dx])
        axis=np.linspace(max(dy.min(),dx.min()/ratio)+1e-10,min(dy.max(),dx.max()/ratio)-1e-10,200001)
        profile=float(min(RegularGridInterpolator((dx,dy),vals)(np.column_stack((axis*ratio,axis)))))
        delta=abs(profile-y['profiles'][key]['profile_dchi2']);assert delta<3e-5
        results[key]=delta
    return results

def growth(fraction):
    wig=json.loads((V/'inputs/charged-wigglez.json').read_text())
    a=np.reciprocal(1+np.array(wig['redshifts']));W=np.array(wig['covariance_times_1000'])*.001
    obs=np.array(wig['fsigma8']);r={}
    for mode in ['GR','scalar']:
        def rhs(a,u):
            H=math.sqrt(1+float(D)/a**3);om=1-1/H**2
            if mode=='GR':strength=1.
            else:
                z=.15*(H+1)-.1/(H+1)
                strength=.7*(5*H-3)/(5*H-3-2*z)
            return [u[1],-(3-1.5*om)*u[1]/a+1.5*strength*om*u[0]/a**2]
        # Set the basis at a third point; the projected contrast cannot depend on it.
        cols=[]
        for init in [[1.,0],[0.,1.]]:
            curve=solve_ivp(rhs,(.5,.8),init,method='RK45',rtol=9e-13,atol=2e-15,dense_output=True)
            assert curve.success
            cols.append(a*curve.sol(a)[1])
        g=np.cross(*cols);g/=np.linalg.norm(g)
        chi=float((g@obs)**2/(g@W@g))
        assert abs(chi-fraction['fits'][mode]['chi2'])<1e-9
        r[mode]=chi
    return r

def main():
    y=json.loads((V/'results/charged-dust.json').read_text())
    f=json.loads((V/'results/charged-fraction.json').read_text());err=mp.mpf(0);pairs=[]
    for s,zf in [('.30','.25'),('.10','.25'),('.05','.01')]:
        for ref in ('1.0001','1.2','1.4','2','10','100','10000'):
            e,q,grad=exact(mp.mpf(ref),mp.mpf(s),mp.mpf(zf));err=max(e,err)
            if float(s)>float(zf):assert q>0 and grad>0
            pairs.append([s,zf,ref,q>0,grad>0])
    assert err<mp.mpf('1e-38')
    pa=power_audit(y);ap=geometry(y['exact']);rsd=growth(f)
    # Direct energy conservation at the finite vacuum transfer, integrating the
    # radiation continuity equation independently of the source quadrature.
    curve=f['histories']['transfer']['points'];R0=float(D)*1e-4
    def deposit(n,y):
        u=(n+.4)/.2;return [(-4*y[0]+(.2*6*u*(1-u)/.2 if 0<u<1 else 0))]
    sol=solve_ivp(deposit,(-.4,-.2),[R0*math.exp(1.6)],method='DOP853',dense_output=True,rtol=2e-13,atol=1e-15)
    def radiation(n):
        if n<=-.4:return R0*math.exp(-4*n)
        if n<-.2:return float(sol.sol(n)[0])
        return float(sol.y[0,-1])*math.exp(-4*(n+.2))
    residual=max(abs(radiation(a['N'])-a['r'])/(1+abs(a['r'])) for a in curve);assert residual<1e-12
    out=dict(precision_decimal_digits=mp.mp.dps,mixed_action_cases=pairs,maximum_mixed_action_error=float(err),
             powers=pa,archived_profile_errors=ap,independent_growth_chi2=rsd,transfer_error=residual,
             checks='Direct K(X), G(X) differentiation, Noether current and Einstein constraint, original alpha-functions, distinct profile quadrature, independently based growth null and radiation initial-value problem.')
    (V/'results/charged-independent.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print('INDEPENDENT',len(pairs),float(err),pa,ap,rsd,residual)
if __name__=='__main__':main()
