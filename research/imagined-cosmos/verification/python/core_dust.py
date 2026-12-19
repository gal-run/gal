"""Independent cold dust phase, turnaround kinematics, and two identical observed pasts with different horizons."""
import numpy as np
import mpmath as mp
from scipy.integrate import quad,solve_ivp,cumulative_simpson
from scipy.optimize import brentq
from scipy.special import expit
from core_initial import V,write,read,witness,S,local
from core_sphere import Core
import json

def dust():
    cal=witness(2e-8);mp.mp.dps=55;mu=mp.mpf(str(cal['mu']));age=2*mp.asinh(1/mp.sqrt(mu))/3
    def age_hit(K):
        k=mu**2/K**3
        return mp.sqrt(k)*mp.quad(lambda y:mp.sqrt(y/(1-y+k*y**3)),[0,mp.mpf('.5'),1])
    K=mp.findroot(lambda K:age_hit(K)-age,(mp.mpf('.45'),mp.mpf('.65')))
    # Reconstruct a shell at independently specified proper dust age and use its measured velocity.
    def ht_now(k):
        m=float(mu);ai=.0001
        tm=2/3*np.arcsinh(ai**1.5/np.sqrt(m))
        def elapsed(b):return quad(lambda u:2*b**1.5*u*u/np.sqrt(m-k*b*u*u+b**3*u**6),0,1,epsabs=5e-16)[0]
        b=brentq(lambda b:elapsed(b)-tm,ai*.7,ai*1.3,xtol=5e-17)
        sol=solve_ivp(lambda _,y:[np.sqrt(1+m/y[0]**3-k/y[0]**2)*y[0]],(tm,float(age)),[b],rtol=2e-12,atol=1e-14,method='DOP853')
        bb=sol.y[0,-1];return np.sqrt(1+m/bb**3-k/bb**2)
    kcheck=brentq(lambda k:ht_now(k)-1,.48,.62,xtol=2e-13)
    assert abs(kcheck-float(K))<2e-9
    rates=[ht_now(float(K)*f) for f in (.99,1,1.01)];assert rates[0]>1>rates[2]
    out=dict(K=float(K),independent_K=kcheck,multiple=float(K)/cal['curvature_over_Hstar2'],b_at_contact=float(mu/K),exterior_age=float(age),relative_amplitudes=[.99,1.,1.01],h=rates,
             numerical=read('core-threshold-recheck.json'),finite_phase={})
    for e in (2e-8,.002):
        q=witness(e);m=(1-S)*float(mu);p=float(mu)/2;Kc=q['curvature_over_Hstar2']
        def phase(b,k):
            def f(x):
                h,t,v=local(np.exp(x),k,m,p,e);return v/h
            return quad(f,-45,np.log(b),epsabs=1e-12,limit=170)[0]
        hit=q['negative_interval_a'][0];target=phase(hit,Kc)
        a=brentq(lambda aa:phase(aa,0)-target,hit*.8,hit*1.4)
        run=json.loads((V/'inputs/core-runs'/f'control-{e:g}-uniform.json').read_bytes());sim=run['last']['a']
        out['finite_phase'][f'{e:g}']=dict(local_scale=hit,predicted_exterior=a,numerical_exterior=sim,relative_difference=abs(a/sim-1));assert abs(a/sim-1)<.0004
    return out
def constraints():
    rows=[]
    class Sample(Core):
        def rate(self,Y,diag=False):
            out=super().rate(Y,diag)
            if diag:self.final=out
            return out
    for e,model in [(2e-8,'cold'),(.002,'bridge')]:
        q=witness(e);L=read('collapse-environment.json')['models'][model][1]['scalar']['chiH'];mu=q['mu']
        for scheme in ('free','constrained'):
            g=Sample(1536,L,e,mu,q['curvature_over_Hstar2'],scheme=scheme,dt=.001);result=g.run(1.);assert result['status']=='end'
            v=g.final;r=np.r_[0.,g.r];R=np.r_[0.,v['R']]
            center=lambda a:np.r_[(9*a[0]-a[1])/8,a]
            numerator=3*cumulative_simpson(R*R*center(2*(v['p']+e)*v['t']),x=R,initial=0)[1:]
            # m W A is rest mass per proper angular area per coordinate radius.
            J=center(v['m']*np.hypot(1,v['tilt_u'])*v['A']);u=np.r_[0,v['tilt_u']]
            signed=1.5*cumulative_simpson(R**3*J*u,x=r,initial=0)[1:]
            absmom=1.5*cumulative_simpson(R**3*J*abs(u),x=r,initial=0)[1:]
            compact=1.5*cumulative_simpson(R**2*J,x=r,initial=0)[1:]/R[1:]
            h=1+(numerator+signed)/R[1:]**3-2*e*v['t']
            use=(r[1:]>.35*L)&(r[1:]<3*L);error=max(abs((h-v['hperp'])[use]));assert error<1e-5,error
            lhs=(absmom/R[1:]**2)[use];rhs=(compact*max(abs(u)))[use];assert max(lhs-rhs)<2e-10
            rows.append(dict(width=e,scheme=scheme,n=g.n,max_integrated_momentum_error=float(error),max_material_tilt=float(max(abs(u))),max_rim_density=float(max(v['m'][use]))))
    return rows
def turnaround():
    data=json.loads((V/'inputs/core-local-group.json').read_bytes());c=data['speed_of_light_km_s'];R=data['radius_Mpc'];sR=data['radius_sigma_Mpc']
    hs=witness(2e-8)['reference_Hstar_per_Mpc'];km=hs*c;result=[]
    for e in (2e-8,.002):
        for mass in (1e11,1e12,1e13):
            # G M_sun/c^2 is 1.4766 km; 1 Mpc = 3.08568e19 km. This is a compactness sensitivity scan.
            def speed(r):
                comp=1.4766250385/3.08567758149e19*mass/r
                return km*r*(1-np.sqrt(2*S*e))/(1+comp)
            v=speed(R);dv=(speed(R+sR)-speed(R-sR))/2
            result.append(dict(width=e,trial_rest_mass_Msun=mass,gamma=1.,minimum_supremum_km_s=v,published_radius_error_km_s=dv,
                independent_combined_velocity_sigma_km_s=np.sqrt((v/3)**2-dv**2),set_by='three-sigma null test assuming weak field, spherical regular single-stream dust and a separate scalar–matter velocity bound'))
    return dict(measurement=data,Hstar_km_s_Mpc=km,rows=result)
def horizons():
    mu=witness(2e-8)['mu'];threshold=.35;span=.65
    def transition(x):
        u=(x-threshold)/span
        if u<=0:return 0.
        if u>=1:return 1.
        return float(expit(1/(1-u)-1/u))
    def J(x):
        if x<=threshold:return 0.
        if x>=1:return span/2+x-1
        return quad(transition,threshold,x,epsabs=1e-14)[0]
    def H(x,mode):return np.sqrt(mu*np.exp(-3*x)+np.exp(-3*J(x)) if mode=='dust' else mu*np.exp(-3*x)+1)
    def distance(x,y,mode):return quad(lambda q:np.exp(-q)/H(q,mode),x,y,epsabs=3e-12,points=[v for v in (threshold,1.) if x<v<y])[0]
    past=[(z,distance(-np.log1p(z),0,'dust'),distance(-np.log1p(z),0,'vacuum')) for z in (.03,.4,1.,3.,1089.)];assert all(a==b for _,a,b in past)
    C=np.sqrt(mu+np.exp(3*(1-span/2)));base=distance(0,1,'dust')
    rows=[]
    for X in (1.,2.,3.,5.,10.):
        bd=base+2*(np.exp(X/2)-np.exp(.5))/C;dc=distance(0,X,'dust');assert abs(bd-dc)<3e-11
        rows.append(dict(log_a=X,dustlike=dc,vacuum=distance(0,X,'vacuum')))
    horizon=quad(lambda a:1/np.sqrt(1+mu*a**3),0,1,epsabs=1e-14)[0]
    return dict(mu=mu,past=past,future=rows,constant_vacuum_horizon_Hstar=horizon,transition_log_a=[threshold,1.],analytic_tail_C=C,
                topology='A flat three-torus with a fundamental side longer than twice the observed comoving radius has the same local past distances as its infinite flat cover; either spatial manifold has no edge.')
def main():
    d=dust();m=constraints();a=turnaround();h=horizons()
    write('dust',d);write('turnaround',dict(momentum=m,**a));write('reach',h)
    print('DUST',d['K'],d['multiple'],d['h'],d['finite_phase'])
    print('MOMENTUM',m,'LOCALGROUP',a['rows'][1],a['rows'][4])
    print('HORIZON',h['constant_vacuum_horizon_Hstar'],h['future'][-1])
if __name__=='__main__':main()
