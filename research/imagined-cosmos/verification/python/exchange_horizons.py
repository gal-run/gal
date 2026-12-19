"""Independent future-horizon boundary problems on Kerr, Schwarzschild–de Sitter and its Nariai limit."""
import json
from math import pi, sqrt, sin
import mpmath as mp
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

def spin():
    rows=[]
    for chi in (0,.5,.9,.99,.9999,.999999):
        mu=1.
        plus=1+sqrt(1-chi**2);minus=2-plus
        def current(r):
            dr=-mu*(r+plus)/(r-minus)
            delta=(r-plus)*(r-minus)
            return delta*dr+mu*(r*r+chi*chi)
        C=mu*(plus**2+chi**2)
        for r in [plus,plus*1.001,plus+1,12]:
            assert abs(current(r)-C)<1e-11
        # Boyer-Lindquist flux density sqrt(-g)*T^r_t = sin(theta)*mu*Delta*d_r phi.
        flux=quad(lambda th:2*pi*sin(th)*current(2*plus)*mu,0,pi)[0]
        ratio=flux/(16*pi*mu**2);analytic=(1+sqrt(1-chi*chi))/2
        assert abs(ratio-analytic)<5e-13
        rows.append(dict(spin=chi,flux_ratio_at_fixed_mass=ratio,
                    regular_chart_radial_gradient_at_horizon=-2*plus*mu/(plus-minus),
                    surface_gravity_times_M=(plus-minus)/(2*(plus*plus+chi*chi))))
    return rows

def patch(x):
    # Set r_cosmological=1, V'=1. In units G=c=1, b=x.
    d=1+x+x*x
    m=x*(1+x)/(2*d);lam=3/d
    s=(x*(1+x)/2)**(1/3)
    V=3*s*s
    lapse_sqrt=(1-x)*(1+2*x)*(2+x)/(2*sqrt(d*(d*d+d*V+V*V)))
    mu=-(1-x)*d/(3*(1+x*x))
    observed=-mu/lapse_sqrt
    # Independently shoot radial current from inner future horizon to the outer future horizon.
    def solve(drift):
        # Integrate in u=(r-b)/(c-b). ODE evolves a rescaled current.
        gap=1-x
        def ode(u,q): return [(x+gap*u)**2]
        endpoint=solve_ivp(ode,(0,1),[drift*x*x/gap],rtol=2e-12,atol=1e-14).y[0,-1]
        return endpoint+drift/gap
    numerical=brentq(lambda t:solve((1-x)*t),-2,1)*(1-x)
    assert abs(numerical-mu)<2e-12*(1-x)
    # Direct evaluation of the free-fall static lapse with 65 decimal digits.
    with mp.workdps(65):
        xh=mp.mpf(str(x));dh=1+xh+xh*xh;m0=xh*(1+xh)/(2*dh)
        r0=(m0*dh)**(mp.mpf(1)/3)
        proper=mp.sqrt(1-2*m0/r0-r0*r0/dh)
        direct=(1-xh**3)/(3*(1+xh*xh)*proper)
    assert abs(float(direct)-observed)<2e-12
    return dict(rb_over_rc=x,metric_Lambda_times_rc2=lam,mass_over_rc=m,
                static_geodesic_radius_over_rc=s,coordinate_drift_over_minus_Vprime_rc=-mu,
                proper_drift_over_minus_Vprime_rc=observed,
                independent_shooting_relative_error=abs(numerical/mu-1),
                horizon_energy_fraction_inner=x*x/(1+x*x))

def product():
    # dS2 x S2: integrate ((1-X^2) psi')'=R^2 V' on [-1,1].
    output=[]
    for R in (.5,1.,2.):
        slope=.7
        def residual(m):
            sol=solve_ivp(lambda x,y:[R*R*slope],(-1,1),[m],rtol=1e-12,atol=1e-14)
            return sol.y[0,-1]+m
        result=brentq(residual,-10,10)
        assert abs(result/R+R*slope)<2e-13
        output.append(dict(R=R,slope=slope,geodesic_observer_drift=result/R))
    return output

def analyze():
    xgrid=[.00001,.01,.1,.3,.5,.8,.99,.9999,.99999999]
    rows=[patch(x) for x in xgrid]
    assert rows[-1]['coordinate_drift_over_minus_Vprime_rc']<1e-8
    assert abs(rows[-1]['proper_drift_over_minus_Vprime_rc']-1)<1e-7
    return dict(kerr=spin(),two_horizons=rows,nariai_direct=product(),
                physical_domain='Axisymmetric leading stationary scalar response on subextremal Kerr with a uniform distant drift; the strict extremal solution is singular in this ansatz. Slow variation also requires time resolution relative to surface gravity. Schwarzschild-de Sitter is a fixed background and the physical clock is the geodesic observer between the horizons. The product-throat calculation is independent.',
                scale_result='Future boundary conditions fix the scalar drift for each chosen potential slope and background curvature. A constant offset is absent from the fixed-background scalar equation and affects the gravitating curvature through Einstein equations.')

if __name__=='__main__':
    print(json.dumps(analyze(),indent=2))
