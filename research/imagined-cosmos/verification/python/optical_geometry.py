"""Bound all monotone trajectories at an absolute distance, without fitting their initial state."""
from pathlib import Path
import json
import numpy as np
from scipy.stats import chi2
from scipy.optimize import minimize_scalar
from local_horizon_pantheon import read_data

ROOT=Path(__file__).resolve().parents[1]
def compute():
    d,C=read_data();z,zh,m=(d[k] for k in ('zcmb','zhel','mb'))
    radius=np.sqrt(chi2.ppf(.99,len(z)))
    low=(z>=.25)&(z<=.50); high=(z>=.82)&(z<=.96)
    w=low/low.sum()-high/high.sum()
    s=m-5*np.log10(z*(1+zh)); mag=float(w@s);sig=float(np.sqrt(w@C@w))
    assert abs(sig-np.linalg.norm(np.linalg.cholesky(C).T@w))<1e-12
    direction=C@w/sig
    assert abs(w@(s-radius*direction)-(mag-radius*sig))<1e-13
    logchi=m-5*np.log10(1+zh)
    def guard(j,f):
        v=np.zeros(len(m));v[-2:]=[f,1-f];v[j]-=1
        return float(v@logchi-radius*np.sqrt(v@C@v))
    g=[]
    for j in np.flatnonzero(high):
        opt=minimize_scalar(lambda f:-guard(j,f),bounds=(0.,1.),method='bounded')
        v,f=max((guard(j,k),k) for k in (0.,1.,opt.x))
        g.append(dict(z=z[j],outer_weight=f,lower_mag=v,min_outer_to_high=10**(v/5)))
    ew=json.loads((ROOT/'results/constrained-ringing.json').read_text())['ew']
    K=2*ew['negative_vacuum_abs_H2_eV2']; gamma=ew['required_c']/3
    hc=1.973269804e-7; W=1e8; amin=1/(1+z[-1])
    length=hc*np.sqrt(gamma/K)
    # For every sampled W window with a>=amin, a residual insertion satisfies
    # |F|/(K a) <= eta. One global upper bound on variation in a is one.
    eta=10/np.sqrt(3)*hc**2/(K*W**2*amin)
    inflation=eta/amin**2
    al=1/(1+z[low].max());ah=1/(1+z[high].max())
    # The right window at the highest test z implies theta <= ah^3 + eta*ah.
    maxtheta=ah**3+eta*ah
    floor=al**2-maxtheta/al-eta
    assert floor>.1
    # g_- is the largest possible low-radius curve; F is the common convex minorant.
    # In floating point the two nearly coincident denominators would cancel;
    # Lipschitz estimate for x^-1/2 is evaluated at the smaller endpoint.
    gap=length*(eta+inflation)/(2*floor**1.5)
    tolerance=2*W+gap
    lower=mag-radius*sig
    # For each low/high pair, T_l-T_h <= 5log10(1+tol z_h/(z_l chi_h)).
    # A dimensionful distance lower bound on every high source therefore suffices.
    if lower>0:
        required=tolerance*z[high].max()/(z[low].min()*np.expm1(np.log(10)*lower/5))
    else:required=None
    return dict(kernel_width_m=W,kernel_scale_m=hc/np.sqrt(K),Hstar_radius_m=length,
        scale_factor_min=amin,uniform_eta=eta,minorant_inflation=inflation,
        low_denominator_floor=floor,low_radius_error_m=gap,total_distance_error_m=tolerance,
        contrast_mag=mag,sigma_mag=sig,normal_z=mag/sig,simultaneous_radius=radius,
        lower_simultaneous_mag=lower,minimum_high_distance_m=required,
        outer_gap=g,low_z=z[low].tolist(),high_z=z[high].tolist(),
        hypotheses=['Literal distances at the tabulated redshifts; same absolute magnitude and distance duality',
                    'Spatial flatness, positive horizon radius, negative benchmark vacuum, fixed positive coupling, nonnegative dust, monotone expansion',
                    'One foreground absolute distance exceeding both W and the derived high-distance floor, and a right interval of W at each high point up to z=1.6123'],
        sigma_policy='Forty-dimensional Gaussian ellipsoid, directional support computed with all systematics. No Gaussian assumption for the separate foreground-distance citation.')
if __name__=='__main__':
    r=compute()
    (ROOT/'results/optical-geometry.json').write_text(json.dumps(r,indent=2,allow_nan=False)+'\n')
    print('GEOMETRY',json.dumps(r))
