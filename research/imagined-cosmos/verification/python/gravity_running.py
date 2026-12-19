"""Test the de Sitter branches, conservation law and differential scale response of the EDT fit."""
from math import exp,log,pi,sqrt
from pathlib import Path
import json
import numpy as np
from scipy.optimize import brentq
import mpmath as mp

ROOT=Path(__file__).resolve().parents[1]
CONFIG=json.loads((ROOT/"inputs/volume-gravity.json").read_text())
A=CONFIG["log_fit"]["A"][0]
B=CONFIG["log_fit"]["B"][0]
G=CONFIG["newton"]["3.0"]["G"][0]
K=sqrt(24)*pi*B*G
TP=5.391247e-44
H0=67.36*1000/3.085677581491367e22
Y0=(TP*H0)**2
def slope(y,A=A,K=K):return A/(log(K)-log(y))
def reduced(y,A=A,K=K):return y*(1-slope(y,A,K))
def expansion(z,om,rad=0.,y0=Y0,A=A,K=K):
    if z==0:return 1.
    s=1+om*((1+z)**3-1)+rad*((1+z)**4-1)
    nu0=slope(y0,A,K)
    def f(e2):return e2*(1-slope(y0*e2,A,K))-(1-nu0)*s
    return sqrt(brentq(f,s/2,s*2,xtol=1e-14,rtol=1e-15))
def run():
    ystar=K*exp(-A);fold=K*exp(-(A+sqrt(A*A+4*A))/2)
    deriv=lambda y:1-slope(y)-slope(y)**2/A
    mp.mp.dps=65
    mpK=mp.mpf(str(K));mpA=mp.mpf(str(A));x=mp.findroot(lambda u:1-mpA/mp.log(mpK/u),mp.mpf(str(ystar)))
    exact_derivative=mp.diff(lambda u:u*(1-mpA/mp.log(mpK/u)),x)
    assert abs(float(x)-ystar)<1e-13 and abs(float(exact_derivative)+1/A)<1e-12 and abs(deriv(fold))<1e-13
    corners=[]
    for a in [A-2*np.hypot(*CONFIG["log_fit"]["A"][1:]),A+2*np.hypot(*CONFIG["log_fit"]["A"][1:])]:
      for b in [B-2*np.hypot(*CONFIG["log_fit"]["B"][1:]),B+2*np.hypot(*CONFIG["log_fit"]["B"][1:])]:
       for g in [G-2*np.hypot(*CONFIG["newton"]["3.0"]["G"][1:]),G+2*np.hypot(*CONFIG["newton"]["3.0"]["G"][1:])]:
        corners.append(sqrt(24)*pi*b*g*exp(-a))
    epochs=[]
    for T,gs in ((.03,3.36),(.1,3.36),(1.,10.75)):
        y=(sqrt(8*pi**3*gs/90)*(T/1.22089e22)**2)**2
        n=slope(y);n0=slope(Y0);direct=1/(1-n);cal=(1-n0)/(1-n)
        epochs.append(dict(T_MeV=T,gstar=gs,H_seconds_inverse=sqrt(y)/TP,y=y,nu=n,
            fractional_increase=n/n0-1,Gcos_over_bare=direct,Gcos_over_local_if_matched_today=cal,
            sigmaG_3sigma_bare=(direct-1)/3,sigmaG_3sigma_present_match=(cal-1)/3))
    # Three-clock combination eliminates any offset and slope of H² in the dust density.
    zgrid=[.1,.8,2.]
    f=np.array([(1+z)**3-1 for z in zgrid]);coef=np.array([(f[2]-f[1])/(f[1]-f[0]),-(f[2]-f[0])/(f[1]-f[0]),1.])
    e2=np.array([expansion(z,.3153)**2 for z in zgrid]);comb=float(coef@e2)
    assert abs(coef@(1+.3153*f))<2e-14
    clock_sigma=abs(comb)/(3*np.linalg.norm(2*coef*e2))
    # Correct variable-coupling stress with separate conservation, c=1, 8πG=1.
    num_err=[]
    for y in [Y0,Y0*40,1e-80,.01]:
        ana=slope(y)+slope(y)**2/A
        num_err.append(abs(ana-float(mp.diff(lambda t:mpA*mp.exp(t)/(mp.log(mpK)-t),mp.log(mp.mpf(str(y))))/mp.mpf(str(y)))))
    p=CONFIG["primordials"]
    return dict(A=A,B=B,G_fid=G,K=K,reference_dict="y=mu^2/M_Pl^2; the running from an Euclidean volume to H^2 has an order-one matching ambiguity",
        author_input_1e_minus_123=slope(1e-123),today_y=Y0,today_nu=slope(Y0),zero_intercept_positive_root_y=ystar,
        positive_root_uncertainty_box=[min(corners),max(corners)],zero_intercept_response=deriv(ystar),
        fold_y=fold,fold_source=reduced(fold),root_over_Hubble_squared=ystar/Y0,independent_root=str(x),
        bbn=epochs,BBN_abundance_only=p,bbn_fixed_bare_range_95_4=[p["BBN_only_central"]-p["halfwidth_95_4"],p["BBN_only_central"]+p["halfwidth_95_4"]],
        clock_test=dict(redshifts=zgrid,coefficients=coef.tolist(),E2=e2.tolist(),combination=comb,
            fractional_H_sigma_equal_independent_for_3sigma=clock_sigma,assumptions="flat, dust, known redshifts, negligible radiation or independently removed"),
        one_decade_sigma_nu_for_3sigma=(slope(10*Y0)-slope(Y0))/3,
        derivative_max_error=max(num_err),differential_pressure_correction_over_frozen=slope(Y0)/A)
if __name__=="__main__":print(json.dumps(run(),indent=2))
