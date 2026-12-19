"""Separate Bessel and high-precision polylog evaluations; finite solar scalar charge."""
from pathlib import Path
from math import pi,sqrt,exp,log
import json
import mpmath as mp
import numpy as np
from scipy.integrate import solve_bvp
from scipy.optimize import minimize_scalar,brentq
from scipy.special import kv
from radion_radius import potential,stationary,spectrum,forecast,matched_radius

def bessel(R,ms,L,r2):
    # Literal massive five-dimensional stress from Cui & Ning, Eq. (2.23);
    # independent coefficients retain all 2 pi factors from the covering circle.
    density=-3*float(mp.zeta(5))/(4*pi*pi*(2*pi*R)**5)
    bulk=L+8*density
    for m in ms:
        if m==0:bulk-=4*density;continue
        y=2*pi*R*m*np.arange(1,max(2,int(55/(2*pi*R*m))+2))
        bulk+=4*np.sum(2*m**5/(2*pi)**2.5*kv(2.5,y)/y**2.5)
    return 2*pi*r2/R*bulk

def reference(R,ms,L,r2):
    # Resummed high precision potential, differentiated independently with mpmath.
    p=mp.pi;z=mp.zeta(5)
    def energy(logr):
        rr=mp.exp(logr);total=-8*z
        for m in ms:
            x=2*p*rr*m
            if not m:total+=4*z;continue
            y=mp.exp(-x)
            total+=4*(mp.polylog(5,y)+x*mp.polylog(4,y)+x*x*mp.polylog(3,y)/3)
        return r2*(2*p*L/rr+3*total/(64*p**6*rr**6))
    point=mp.findroot(lambda x:mp.diff(energy,x),mp.log(R),tol=mp.mpf('1e-36'))
    return tuple(map(float,(mp.exp(point),energy(point),mp.diff(energy,point,2))))

def solar_charge(R,ms,L,inp,obs):
    k=sqrt(2/3);beta=-1/sqrt(6);Ve=lambda rr:R**2*potential(rr,ms,L)
    v,_,dd=Ve(R)
    hc=inp['constants']['hbar_c_eV_m'];mp_ev=hc/inp['constants']['lP_m']/sqrt(8*pi)
    radius=inp['assumptions']['Solar_radius_m'];source_phi=inp['assumptions']['Solar_compactness']
    m_chi=sqrt(2*dd/3)/mp_ev;mass_radius=m_chi*radius/hc
    xmax=minimize_scalar(lambda x:-2*Ve(R*exp(x))[1]*exp(x/2),bounds=(0,log(2.7)),method='bounded',
                         options={'xatol':1e-13})
    peak=R*exp(xmax.x);rho=-xmax.fun
    # dimensionless exterior mass and regular interior. The source potential is
    # linearized about the ambient root; the nonlinear correction bound is checked below.
    def shoot(phi):
        s=6*phi*beta
        def f(z,y):return np.vstack([y[1],mass_radius**2*y[0]+np.exp(beta*s*y[0])])
        def bc(a,b):return [a[1],b[1]+(1+mass_radius)*b[0]]
        z=np.linspace(0,1,129);guess=np.vstack((z*z/6-.5,z/3))
        sol=solve_bvp(f,bc,z,guess,S=np.array([[0.,0.],[0.,-2.]]),tol=1e-10,max_nodes=16000)
        if not sol.success:raise RuntimeError(sol.message)
        y,yprime=sol.sol(z);center=s*y[0];dy=s*y[-1]
        integral=3*float(np.trapezoid(z*z*np.exp(beta*s*y),z)) if hasattr(np,'trapezoid') else 3*float(np.trapz(z*z*np.exp(beta*s*y),z))
        # Rigorous force-size diagnostic on the sampled range of this smooth branch.
        ratios=[]
        for x in np.linspace(min(center,dy)/2,max(center,dy)*2,41):
            if x==0:continue
            exact=k*Ve(R*exp(k*x))[1]
            ratios.append(abs(exact/(2*dd*x/3)-1))
        out=3*yprime[-1]
        assert abs(out-integral)<4e-5 and max(ratios)*mass_radius**2<1e-30
        return dict(Phi=phi,center_field_over_Mp=center,edge_field_over_Mp=dy,charge_over_bare=out,
                    integral_check=integral,mass_radius=mass_radius,potential_nonlinearity_relative=max(ratios))
    bodies=[shoot(f) for f in (1e-8,source_phi,1.e-4)]
    predicted=(1-1/3)/(1+1/3);lab=inp['lab']
    lower=1+lab['cassini_gamma_minus_one']-1.96*lab['cassini_sigma']
    allowed=(1-lower)/(1+lower);rho_sun=6*source_phi*mp_ev**2*(hc/radius)**2
    return dict(mchi_eV=m_chi,compton_m=hc/m_chi,peak_radius_ratio=peak/R,
         homogeneous_density_ceiling_eV4=rho,density_ceiling_over_cosmic=rho/obs,
         solar_mean_density_over_ceiling=rho_sun/rho,finite_bodies=bodies,bare_gamma=predicted,
         cassini_lower_95=lower,allowed_alpha_95=allowed,maximum_charge_product_over_bare=3*allowed,
         boundary_condition='isolated spherical constant density source in the cosmological stable vacuum; exterior Yukawa tail; minimal universal point-mass coupling')

def run(data,out):
    mp.mp.dps=48;p=data['published'];cons=data['constants'];hc=cons['hbar_c_eV_m']
    tests=[]
    for name,ms in out['neutrinos_eV'].items():
        for case in out['benchmark'][name]:
            for s in case['extrema']:
                R=s['R'];L=case['bulk_eV5'];r2=p['reference_r2_eVminus2']
                b=bessel(R,ms,L,r2);rp,v,dd=reference(R,ms,L,r2)
                analytic=potential(R,ms,L)*r2
                deltas=[abs(b/analytic[0]-1),abs(v/analytic[0]-1),abs(rp/R-1),abs(dd/analytic[2]-1)]
                assert max(deltas)<2e-11,(name,deltas)
                tests.append(dict(spectrum=name,R=R,bulk=L,max_fractional_error=max(deltas),
                    bessel_density=b,polylog_density=v,polylog_log_curvature=dd))
    ms=out['neutrinos_eV']['NuFIT6'];r=out['conditional_radius'][0];R=r['R'];L=r['required_bulk_eV5'];obs=out['observed_density_eV4']
    # Second, independent inverse problem, not initialized with the production roots.
    def equations(rad,ell):
        rad=mp.mpf(rad);ell=mp.mpf(ell)*mp.mpf('1e-12')
        def F(rr):
            z=mp.zeta(5);total=-4*z
            for m in ms[1:]:
                x=2*mp.pi*rr*m;t=mp.exp(-x)
                total+=4*(mp.polylog(5,t)+x*mp.polylog(4,t)+x*x*mp.polylog(3,t)/3)
            return 2*mp.pi*ell/rr+3*total/(64*mp.pi**6*rr**6)
        return rad*mp.diff(F,rad)*mp.mpf('1e12'), (rad**2*F(rad)-obs)*mp.mpf('1e10')
    rel=mp.findroot(equations,(18.,2.),tol=mp.mpf('1e-32'));assert abs(float(rel[0])-R)<2e-11
    j=data['juno'];n=data['nufit'];f=out['sigma_density_eV4']/obs
    ju=spectrum(j['d21_ev2'],n['d31_ev2'][0])
    jfc=forecast(ju,obs,f,hc)[0]
    jlo=matched_radius(spectrum(j['d21_ev2']-j['sigma_d21_ev2'],n['d31_ev2'][0]),obs)[0]*hc*1e6
    jhi=matched_radius(spectrum(j['d21_ev2']+j['sigma_d21_ev2'],n['d31_ev2'][0]),obs)[0]*hc*1e6
    # Required precision in each input with the others fixed, from central perturbations.
    def density(s,a):return stationary(R,spectrum(s,a))[1]
    a,b=n['d21_ev2'][0],n['d31_ev2'][0]
    ja=(density(a*(1+1e-5),b)-density(a*(1-1e-5),b))/(2e-5*a)
    jb=(density(a,b*(1+1e-5))-density(a,b*(1-1e-5)))/(2e-5*b)
    # Invert the full input sensitivity including arbitrary first-order covariance directions.
    sigma=out['sigma_density_eV4']
    return dict(independent_extrema=tests,independent_match=dict(R=float(rel[0]),bulk_eV5=float(rel[1])*1e-12),
        juno_substitution=dict(radius_um=jfc['radius_um'],solar_1sigma_only_range_um=sorted([jlo,jhi]),
              experiments='JUNO replaces the solar splitting only; the atmospheric input remains NuFIT6.'),
        needed_sigma_at_fixed_other_inputs=dict(d21_eV2=sigma/abs(ja),d31_eV2=sigma/abs(jb),
             relative_d21=sigma/abs(ja)/a,relative_d31=sigma/abs(jb)/b,
             d_rho_d21=ja,d_rho_d31=jb,brane_tension_eV4=sigma),
        solar=solar_charge(R,ms,L,data,obs))
if __name__=='__main__':
    data=json.loads(Path('inputs/rolling-measurements.json').read_text())
    out=json.loads(Path('results/rolling-radius.json').read_text())
    print(json.dumps(run(data,out),indent=2))
