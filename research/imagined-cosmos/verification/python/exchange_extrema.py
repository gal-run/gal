"""Bound the free-fall clock response for every mass and verify both limiting geometries."""
from math import sqrt
import json
import numpy as np
import sympy as s
from scipy.optimize import minimize_scalar
from exchange_horizons import patch

def main():
    x=s.symbols('x', nonnegative=True);V=s.symbols('V',real=True)
    D=1+x+x*x;Z=(1+x*x)*(1+2*x)*(2+x)
    N=4*D**2*(D**2+D*V+V**2)
    assert s.factor(Z-2*D**2)==x*(x-1)**2
    lower=s.factor(N.subs(V,3*x)-Z**2)
    assert all(y>0 for y in s.Poly(s.cancel(lower/x),x).all_coeffs())
    assert s.factor(4*D**3-27*x*x*(1+x)**2)==(x-1)**2*(x+2)**2*(2*x+1)**2
    def dimensionless(t):
        d=1+t+t*t;z=(1+t*t)*(1+2*t)*(2+t)
        v=3*(t*(1+t)/2)**(2/3)
        return sqrt(4*d*d*(d*d+d*v+v*v)/(3*z*z))
    grid=np.unique(np.r_[np.linspace(0,1,3001),np.geomspace(1e-10,1,151),
                         1-np.geomspace(1e-10,1,151)])
    values=np.array([dimensionless(g) for g in grid])
    assert min(values)>=1/sqrt(3)-3e-15 and max(values)<=1+3e-15
    for t in (.0001,.1,.4,.6,.85,.999):
        row=patch(t)
        assert abs(dimensionless(t)-sqrt(row['metric_Lambda_times_rc2'])*row['proper_drift_over_minus_Vprime_rc'])<2e-12
    a=minimize_scalar(dimensionless,bounds=(0,1),method='bounded',options={'xatol':1e-14})
    b=minimize_scalar(lambda t:-dimensionless(t),bounds=(0,1),method='bounded')
    assert a.fun<.57736 and -b.fun>.99999
    return dict(physical_ratio='sqrt(Lambda) * abs(d_phi/d_tau) / abs(Vprime)',
                lower_bound=1/sqrt(3),upper_bound=1.,endpoint_massless=dimensionless(0),
                endpoint_degenerate=dimensionless(1),max_enhancement_at_fixed_Lambda=sqrt(3),
                lower_certificate=str(lower),upper_certificate=str(s.factor(Z-2*D**2)),
                checked_points=len(grid),min_sample=float(min(values)),max_sample=float(max(values)),
                inverse_interval='Vprime^2 /(3 * drift^2) <= Lambda <= Vprime^2 / drift^2',
                independent_product_geometry='In the dS2 times S2 product throat the unit-normalized geodesic observes dphi/dtau = -R Vprime, R=1/sqrt(Lambda).')

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
