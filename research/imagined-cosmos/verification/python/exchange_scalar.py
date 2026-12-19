"""Conserved cosmological exchange and regular horizon response in Einstein gravity."""
import json
from math import sqrt, pi
import numpy as np
import sympy as s
from scipy.integrate import solve_ivp
from scipy.optimize import approx_fprime

def donors():
    bh, ordinary, x0 = .1, .2, .7
    out={}
    for w in (0, -1):
        def eq(n,y):return [-3*(1+w)*y[0]-3*bh]
        grid=np.linspace(0,np.log(.2),101)
        trajectory=solve_ivp(eq,(0,grid[-1]),[x0],t_eval=grid,rtol=1e-12,atol=1e-13)
        analytic=(x0+bh)*np.exp(-3*grid)-bh if w==0 else x0-3*bh*grid
        assert min(analytic)>0 and np.allclose(trajectory.y[0],analytic,rtol=2e-11)
        out[str(w)]=dict(q0=(1+3*w*x0)/2, donor_at_a_0p2=float(analytic[-1]),
                         max_ODE_abs_error=float(max(abs(analytic-trajectory.y[0]))))
    return dict(omega_BH=bh,omega_other_dust=ordinary,omega_donor=x0,k=3,cases=out)

def coupled(alpha=6.,slope=1.):
    total=alpha+slope;x=3/total
    k=alpha*x
    u=x/sqrt(6);b=slope/total-3/total**2;v=sqrt(1-b-u*u)
    def flow(n,y):
        u,v=y
        eps=1.5*(1+u*u-v*v)
        return [-3*u+sqrt(1.5)*(slope*v*v-alpha*(1-u*u-v*v))+eps*u,
                v*(eps-sqrt(1.5)*slope*u)]
    point=np.array([u,v]);assert max(abs(np.array(flow(0,point))))<1e-14
    jac=approx_fprime(point,lambda z: flow(0,z),1e-7)
    eig=np.linalg.eigvals(jac);assert max(eig.real)<0
    perturbed=solve_ivp(flow,(0,15),point+[.001,-.001],rtol=1e-12,atol=1e-13)
    assert np.linalg.norm(perturbed.y[:,-1]-point)<1e-9
    # A distinct integration evolves the dimensionful field, velocity, coupled rest mass and scale factor.
    # Natural units set M_Pl=1 and take today's H=1 for this normalization check.
    def physical(t,y):
        a,phi,dphi,rho=y;V=3*v*v*np.exp(-slope*phi)
        H=np.sqrt((rho+.5*dphi*dphi+V)/3)
        return [a*H,dphi,-3*H*dphi+slope*V-alpha*rho,(-3*H+alpha*dphi)*rho]
    sol=solve_ivp(physical,(0,3),[1.,0.,x,3*b],rtol=1e-12,atol=1e-13)
    a,phi,vel,rho=sol.y
    err=np.max(abs(np.exp(alpha*phi)/a**k-1))
    assert err<2e-9 and np.allclose(rho,3*b*a**(k-3),rtol=1e-9)
    return dict(alpha=alpha,lambda_slope=slope,k=k,Omega_BH=b,phi_prime=x,
                w_total=-alpha/total,q=(1-3*alpha/total)/2,
                eigenvalues=[[float(z.real),float(z.imag)] for z in eig],
                physical_integration_relative_error=float(err),
                final_perturbed_distance=float(np.linalg.norm(perturbed.y[:,-1]-point)),
                alpha_required_for_k3_at_w_minus_0p95_Omega_0p7=3/sqrt(3*.7*.05),
                scale_input='Multiplying all physical densities by a common factor preserves the fixed point and scales H squared.')

def horizon(mass):
    r,m,mu,v=s.symbols('r m mu v',positive=True)
    f=1-2*m/r
    phi=mu*(v-r-2*m*s.log(r/(2*m)))
    d=s.Matrix([s.diff(phi,v),s.diff(phi,r)])
    g=s.Matrix([[-f,1],[1,0]]); inv=g.inv();raised=inv*d
    current=s.factor(r*r*raised[1]);kg=s.factor(s.diff(r*r*raised[0],v)+s.diff(current,r))
    stress=d*d.T-g*((d.T*inv*d)[0]/2)
    flux=s.factor(4*s.pi*r*r*(inv*stress)[1,0])
    assert kg==0 and s.simplify(current-4*m*m*mu)==0 and flux==16*s.pi*m*m*mu**2
    # Integrate the second-order KG equation as an IVP in the advanced chart.
    # r -> 2m is regular for the physical field derivative. Units m=mu=1.
    r0=2+1e-5
    def ode(r,y):return [y[1],-(2*r+(2*r-2)*y[1])/(r*(r-2))]
    sol=solve_ivp(ode,(r0,80),[-r0-2*np.log(r0/2),-1-2/r0],
                  rtol=1e-12,atol=1e-13,dense_output=True)
    rs=np.geomspace(r0,80,201);val,grad=sol.sol(rs)
    num=rs**2*(1+(1-2/rs)*grad)
    flux_res=float(np.max(abs(num-4)))
    assert flux_res<1e-7 and np.allclose(val,-rs-2*np.log(rs/2),rtol=1e-10)
    H=67.4*1000/3.085677581491367e22
    solar_time=4.925490947641267e-6
    omega,wp1=.7,.05
    rows=[]
    for M in (mass,6.5e9,1e11):
        k=6*solar_time*M*H*omega*wp1
        rows.append(dict(mass_solar=M,k=k,required_flux_multiplier=3/k,
                         light_crossing_times_Hubble=2*solar_time*M*H))
    critical=1/(2*omega*wp1*solar_time*H)
    return dict(mixed_positive_inward_flux=str(flux), conserved_shift_current=str(current),
                KG_IVP_current_max_absolute_residual=flux_res,
                benchmark_h0=67.4,benchmark_omega_phi=omega,benchmark_w=-1+wp1,
                rows=rows,mass_solar_formal_for_k3=critical,
                schwarzschild_radius_over_hubble_radius_at_k3=2*solar_time*critical*H,
                assumptions='Leading test-field response, slow rolling at infinity, nonrotating horizon, minimal canonical coupling. Formal extrapolation at H*r_s/c >= 1 lies outside the solution.')

if __name__=='__main__':
    from pathlib import Path
    from sys import argv
    inputs=json.loads(Path(argv[1]).read_text())
    print(json.dumps(dict(donors=donors(),effective_particles=coupled(),
                          horizon=horizon(inputs['gaia']['Gaia BH3']['mass'])),indent=2))
