"""Fixed canonical transients approaching flat Lambda in distances with q(0)=+0.1."""
import json
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.linalg import solve_triangular, solve
from scipy.optimize import brentq
from matter_clock import CONFIG, MODEL, UNITS, OBS

root=Path(__file__).resolve().parents[1]
data=np.load(root/"inputs/matter-clock-pantheon.npz",allow_pickle=False)
z,zhel,m,c=(data[key] for key in ("z","zhel","m","cov"))
lower=np.linalg.cholesky(c)
white=lambda v:solve_triangular(lower,v,lower=True,check_finite=True)
unit=white(np.ones(len(z)))
def projected(v):
    v=white(v)
    return v-unit*(unit@v)/(unit@unit)
def E2(z,width):
    return .3*(1+z)**3+.7+(1.3*width*z/(width+z) if width else 0.)
def H(z,width):
    return np.sqrt(E2(z,width))
def magnitudes(width):
    d=np.array([quad(lambda v:1/H(v,width),0,t,epsabs=2e-14,epsrel=2e-13)[0] for t in z])
    return 25+5*np.log10((1+zhel)*d*UNITS["c_m_s"]/1000/MODEL["H0_km_s_Mpc"])
base=magnitudes(0)
reference=projected(m-base)
h0s=1000*MODEL["H0_km_s_Mpc"]/UNITS["mpc_m"]
time=MODEL["drift_years"]*UNITS["julian_year_s"]
def drift(z,width):
    # Stable small-z expression. Rationalize 1-H/(1+z).
    extra=1.3*width/(width+z) if width else 0.
    difference=-z*((.9-2)+(.9-1)*z+.3*z*z+extra)
    return 100*UNITS["c_m_s"]*time*h0s*difference/((1+z)*((1+z)+H(z,width)))
rows=[]
for width in (.1,.03,.01,.003,.001,.0003):
    mag=magnitudes(width)
    dm=mag-base
    r=projected(m-mag)
    delta=r@r-reference@reference
    v=projected(dm)
    assert np.max(abs(dm))<2.5*np.log10(1+1.3*width)
    # A second GLS computes the actual likelihood difference directly, avoiding subtraction of chi-squares.
    raw=m-base
    mat=solve(c,np.column_stack([np.ones(len(z)),raw,dm]),assume_a="sym")
    cent=dm-(np.ones(len(z))@mat[:,2])/(np.ones(len(z))@mat[:,0])
    altdelta=cent@(mat[:,2]-2*mat[:,1])
    assert abs(altdelta-delta)<1e-8
    zero=brentq(lambda v:-1.1-.1*v+.3*v*v+1.3*width/(width+v),0,width)
    def deceleration(z):
        derivative=.9*(1+z)**2+1.3*(width/(width+z))**2
        return -1+(1+z)*derivative/(2*E2(z,width))
    flip=brentq(deceleration,0,width,xtol=1e-16)
    since=quad(lambda v:1/((1+v)*H(v,width)),0,flip)[0]/h0s/UNITS["julian_year_s"]/1e6
    ztest=width/10
    dv0,dv1=drift(ztest,0),drift(ztest,width)
    # Independent quadrature of the clock interval to z=d
    age=quad(lambda v:1/((1+v)*H(v,width)),0,width)[0]/h0s/UNITS["julian_year_s"]/1e6
    rows.append(dict(width_z=width,age_to_width_Myr=age,present_q=.1,q_first_zero_z=flip,lookback_to_sign_change_Myr=since,delta_chi2_vs_Lambda=float(delta),
        pair_distance_sigma=float(np.linalg.norm(v)),max_absolute_delta_mag=float(np.max(abs(dm))),
        uniform_magnitude_bound=2.5*np.log10(1+1.3*width),drift_first_zero_z=zero,drift_test_z=ztest,
        reference_drift_cm_s=dv0,rival_drift_cm_s=dv1,three_sigma_drift_error_cm_s=abs(dv0-dv1)/3,
        chronometer_H=MODEL["H0_km_s_Mpc"]*H(OBS["chronometer"]["z"],width)))
assert rows[-1]["pair_distance_sigma"]<.1 and abs(rows[-1]["delta_chi2_vs_Lambda"])<1
print(json.dumps(dict(reference_chi2=float(reference@reference),reference_q=-.55,rows=rows),indent=2))
