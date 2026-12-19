"""Curvature in the Li–Miao background and in the observed supernova distances."""
from pathlib import Path
import json

import numpy as np
from scipy.optimize import brentq
from scipy.stats import chi2

from optical_catalog import load
from optical_coupling import HBARC, FOREGROUND

ROOT = Path(__file__).resolve().parents[1]
MAG = 5 / np.log(10)
EQUATOR = np.pi / 2


def read_design():
    sn, cov, *_ = load()
    return source_groups(sn["z"], sn["zh"], sn["m"], cov,
                         ((.25,.50), (.82,.96), (.97,1.10), (1.20,1.70)))


def source_groups(z, zhel, magnitudes, covariance, bins, precision=None):
    groups = [(lo <= z) & (z <= hi) for lo, hi in bins]
    assert all(g.any() for g in groups)
    assert all(max(z[a]) < min(z[b]) for a,b in zip(groups,groups[1:]))
    if precision is None:
        weights_by_group=[g/g.sum() for g in groups]
    else:
        assert np.all(np.isfinite(precision)) and np.all(precision>0)
        weights_by_group=[g*precision/np.sum(precision[g]) for g in groups]
    wl,wh,wg,wo=weights_by_group
    weights = np.stack([wl-wh, wo-wg])
    optical_m = magnitudes - 5*np.log10(1+zhel)
    means = np.array([weights[0] @ (optical_m-5*np.log10(z)), weights[1] @ optical_m])
    cov2 = weights @ covariance @ weights.T
    np.linalg.cholesky(cov2)
    l, h = z[groups[0]][:,None], z[groups[1]][None,:]
    return dict(zlo=l, zhi=h, pair_weights=None if precision is None else (wl[groups[0]][:,None]*wh[groups[1]][None,:]), al=1/(1+max(z[groups[0]])), ah=1/(1+max(z[groups[1]])),
                ae=1/(1+bins[-1][1]), means=means, cov=cov2,
                lower=means-np.sqrt(chi2.ppf(.99,2)*np.diag(cov2)),
                counts=[int(g.sum()) for g in groups])


def log_sinc(x, closed):
    x = np.asarray(x,dtype=float)
    # Integrating the series for cot(x)-1/x (or coth(x)-1/x) avoids subtracting
    # nearly equal values at zero curvature. The first omitted term is O(x^8).
    small = abs(x)<.001
    t = -1 if closed else 1
    poly = t*x*x/6 - x**4/180 + t*x**6/2835
    direct = np.empty_like(x)
    out = np.ones_like(x)
    np.divide((np.sin(x) if closed else np.sinh(x)), x, out=out, where=~small)
    np.log(out,out=direct)
    return np.where(small,poly,direct)


def envelope(abs_b, width, delta, sign, cfg, foreground=FOREGROUND):
    """Bounds for every 0 <= sqrt(|k|)*chi_survey <= delta for the given sign."""
    assert abs_b>0 and 0<width<foreground and 0<=delta<=EQUATOR and sign in ("closed","open")
    al,ah,ae=cfg["al"],cfg["ah"],cfg["ae"]
    w = width / foreground
    kernel = 10/np.sqrt(3)*HBARC**2/(2*abs_b*width**2*ae)
    curvature = (delta*HBARC/foreground)**2/(2*abs_b)
    eta = kernel + curvature
    lam = eta/ae**2
    floor = al**2-ah**3/al-eta*(1+ah/al)
    if floor<=0:
        return None
    error = (eta+lam)/(2*floor**1.5)
    lo,hi=cfg["zlo"],cfg["zhi"]
    slope=(hi-lo)/np.sqrt(1+lam)
    if np.min(slope)<=error:
        return None
    # Project the two simultaneous pair inequalities in x=chi_l/chi_h and L*/chi_h.
    # Retaining x in both gives x <= z_l/z_h + 2w + e sqrt(1+lambda)/z_h.
    ratio=lo/hi
    offset=2*w+error*np.sqrt(1+lam)/hi
    bound=np.minimum(1.,ratio+offset)
    log_radial = np.minimum(np.log1p(offset/ratio),-np.log(ratio))
    if sign=="closed":
        log_shape=log_radial+log_sinc(delta*bound,True)-log_sinc(delta,True)
        log_guard=np.log1p(w)
    else:
        log_shape=log_radial
        log_guard=np.log1p(w)+log_sinc(delta,False)-log_sinc(delta/(1+w),False)
    shape=np.mean(log_shape) if cfg["pair_weights"] is None else np.sum(cfg["pair_weights"]*log_shape)
    caps=MAG*np.array([shape,float(log_guard)])
    lower=cfg["lower"]
    zscore=(cfg["means"]-caps)/np.sqrt(np.diag(cfg["cov"]))
    return dict(caps_mag=caps.tolist(),margins_mag=(lower-caps).tolist(),
                nearest_union_d2=float(min(np.maximum(zscore,0)**2)),kernel_eta=float(kernel),
                curvature_eta=float(curvature),positive_dust_denominator=float(floor),
                minimum_pair_slope_margin=float(np.min(slope)-error),all_constraints_excluded=bool(np.all(lower>caps)))


def signed_margin(abs_b,width,delta,sign,cfg):
    row=envelope(abs_b,width,delta,sign,cfg)
    return min(row["margins_mag"]) if row is not None else -1.


def threshold(width,delta,sign,cfg):
    if signed_margin(1e5,width,delta,sign,cfg)<=0:
        return None
    root=brentq(lambda x:signed_margin(10**x,width,delta,sign,cfg),-85.,5.,xtol=2e-13)
    value=10**root
    assert signed_margin(.9999*value,width,delta,sign,cfg)<0<signed_margin(1.0001*value,width,delta,sign,cfg)
    return float(value)


def acceptance_limit(abs_b,width,sign,cfg):
    margin=lambda u:signed_margin(abs_b,width,u,sign,cfg)
    if margin(0)<=0:
        return dict(delta_supremum=None,entire_registered_domain=False,limiting_contrast="flat confidence region intersects the model")
    if margin(EQUATOR)>0:
        return dict(delta_supremum=float(EQUATOR),entire_registered_domain=True,
                    limiting_contrast="geometric domain")
    boundary=brentq(margin,0,EQUATOR,xtol=3e-14)
    row=envelope(abs_b,width,boundary,sign,cfg)
    assert margin(boundary-1e-7)>0>margin(boundary+1e-7)
    return dict(delta_supremum=float(boundary),entire_registered_domain=False,
                limiting_contrast=["distance shape","outer boundary"][int(np.argmin(row["margins_mag"]))])


def analyze(cfg,abs_b):
    rows=[]
    for width in [1e8,FOREGROUND/1000]:
        paths={}
        for sign in ["closed","open"]:
            paths[sign]=dict(at_delta_point_one=envelope(abs_b,width,.1,sign,cfg),
                             continuous_coverage=acceptance_limit(abs_b,width,sign,cfg),
                             sufficient_abs_b_at_delta_point_one_eV2=threshold(width,.1,sign,cfg),
                             at_zero_curvature=envelope(abs_b,width,0.,sign,cfg))
        assert np.allclose(paths['closed']['at_zero_curvature']['caps_mag'], paths['open']['at_zero_curvature']['caps_mag'],rtol=0,atol=1e-14)
        rows.append(dict(width_m=width,signs=paths,sufficient_flat_abs_b_eV2=threshold(width,0.,'closed',cfg)))
    covered=[];boundaries=[]
    for row in rows:
        limits=[g["continuous_coverage"]["delta_supremum"] for g in row["signs"].values()]
        if all(x is not None for x in limits):
            covered.append(min(limits))
        thresholds=[g["sufficient_abs_b_at_delta_point_one_eV2"] for g in row["signs"].values()]
        if all(x is not None for x in thresholds):
            boundaries.append(max(thresholds))
    return dict(counts=cfg["counts"],means_mag=cfg["means"].tolist(),covariance_mag2=cfg["cov"].tolist(),lower_supports_99_mag=cfg["lower"].tolist(),
                critical_distance2=float(chi2.ppf(.99,2)),foreground_radial_m=FOREGROUND,
                external_abs_b_eV2=abs_b,designs=rows,
                both_signs_delta_supremum=max(covered,default=None),
                both_signs_sufficient_abs_b_at_delta_point_one_eV2=min(boundaries,default=None),
                foreground_transverse_to_radial_factor_open_point_one=float(np.sinh(.1)/.1),
                scope="Necessary conditions for the curved homogeneous Li–Miao action with a negative external vacuum, conserved nonnegative dust and monotone expansion. Confidence is conditional on the supplied Gaussian covariance, source standardization, ordinary photons and the absolute foreground floor. The supremum refers to these sufficient inequalities.")


def run():
    cfg=read_design()
    ew=json.loads((ROOT/'results/constrained-ringing.json').read_text())['ew']['negative_vacuum_abs_H2_eV2']
    result=analyze(cfg,ew)
    flat=json.loads((ROOT/'results/optical-coupling.json').read_text())
    assert np.allclose(result['lower_supports_99_mag'],flat['simultaneous_99_lower_mag'],rtol=0,atol=5e-15)
    assert result['designs'][1]['sufficient_flat_abs_b_eV2']<=flat['sufficient_threshold_at_fractional_width']['abs_b_eV2']
    for row,prior in zip(result['designs'],flat['trials']):
        exact=row['signs']['closed']['at_zero_curvature']['caps_mag']
        assert exact[0]<=prior['at_electroweak']['shape_mag']+1e-12
        assert abs(exact[1]-prior['at_electroweak']['guard_mag'])<1e-14
    file=ROOT/'results/curved-optics.json'
    file.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print('RESULT', result['both_signs_delta_supremum'],result['both_signs_sufficient_abs_b_at_delta_point_one_eV2'])
    for row in result['designs']:
        print(row['width_m'],[(s,x['at_delta_point_one']['caps_mag'],x['continuous_coverage'],x['sufficient_abs_b_at_delta_point_one_eV2']) for s,x in row['signs'].items()])


if __name__=='__main__':
    run()
