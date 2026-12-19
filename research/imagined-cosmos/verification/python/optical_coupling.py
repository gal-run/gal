"""Eliminate the positive horizon coupling with two distances on the same light ray."""
import json
from pathlib import Path

import mpmath as mp
import numpy as np
from scipy.optimize import brentq, linprog
from scipy.stats import chi2

from optical_catalog import load

ROOT = Path(__file__).resolve().parents[1]
HBARC = 1.973269804e-7  # eV m
FOREGROUND = 3.085677581491367e16  # metres


def design():
    sources, covariance, *_ = load()
    z = sources["z"]
    low = (.25 <= z) & (z <= .50)
    high = (.82 <= z) & (z <= .96)
    guard = (.97 <= z) & (z <= 1.10)
    outer = (1.20 <= z) & (z <= 1.70)
    weights = np.stack((low / low.sum() - high / high.sum(),
                        outer / outer.sum() - guard / guard.sum()))
    mags = sources["m"] - 5 * np.log10(1 + sources["zh"])
    means = np.array((weights[0] @ (mags - 5*np.log10(z)), weights[1] @ mags))
    variances = np.diag(weights @ covariance @ weights.T)
    lower = means - np.sqrt(chi2.ppf(.99, 2) * variances)
    return dict(al=1/(1+max(z[low])), ah=1/(1+max(z[high])), ae=1/2.70,
                ratio=max(z[high])/min(z[low]), gap=min(z[high])-max(z[low]),
                lower=lower, means=means, variances=variances)


def interior(eta, cfg):
    al, ah, ae = (cfg[n] for n in ("al", "ah", "ae"))
    inflation = eta / ae**2
    floor = al**2 - (ah**3 + ah*eta)/al - eta
    if floor <= 0:
        return None
    error = (eta + inflation)/(2*floor**1.5)
    slope = cfg["gap"]/np.sqrt(1+inflation) - error
    if slope <= 0:
        return None
    return error, slope


def caps(abs_b, width, cfg):
    eta = 10/np.sqrt(3) * HBARC**2/(2*abs_b*width**2*cfg["ae"])
    pair = interior(eta, cfg)
    if pair is None:
        return None
    err, slope = pair
    w = width / FOREGROUND
    ratio = cfg["ratio"]
    shape = 5*np.log1p(ratio * (2*w + err*(1+2*w)/slope))/np.log(10)
    guard = 5*np.log1p(w)/np.log(10)
    # Direct optimization of the original projected pair inequalities, without dividing
    # by the unknown scale. x = chi_low / chi_high and s = Lstar / chi_high.
    lp = linprog([-ratio, 0], A_ub=[[ratio, -ratio*err], [1, slope]],
                 b_ub=[1+2*w*ratio, 1+2*w], bounds=[(0, 1), (0, None)], method="highs")
    if not lp.success:
        raise RuntimeError(lp.message)
    lp_mag = 5*np.log10(-lp.fun)
    assert lp_mag <= shape + 1e-9
    return dict(shape_mag=float(shape), guard_mag=float(guard), eta=float(eta),
                pair_slope=float(slope), error_fraction=float(err),
                independent_linear_program_mag=float(lp_mag))


def sufficient_threshold(width, cfg):
    def passing_margin(log_b):
        found = caps(10**log_b, width, cfg)
        if found is None:
            return -1.
        return min(cfg["lower"] - [found["shape_mag"], found["guard_mag"]])

    threshold = float(10**brentq(passing_margin, -85, 5, xtol=2e-13))
    assert passing_margin(np.log10(threshold*.99)) < 0 < passing_margin(np.log10(threshold*1.01))
    # Independent 70-decimal calculation. At the boundary the observational
    # lower support fixes e * sqrt(1+lambda); invert this monotone function of eta.
    with mp.workdps(70):
        al, ah, ae, gap, ratio = [mp.mpf(str(cfg[n])) for n in ("al","ah","ae","gap","ratio")]
        w = mp.mpf(str(width))/mp.mpf(str(FOREGROUND))
        available = mp.expm1(mp.log(10)*mp.mpf(str(cfg["lower"][0]))/5)
        beta = (available/ratio-2*w)/(1+2*w)
        assert beta > 0 and 5*mp.log10(1+w) < cfg["lower"][1]
        target = gap*beta/(1+beta)
        lo = mp.mpf(0)
        hi = (al**2-ah**3/al)/(1+ah/al)
        for _ in range(200):
            eta = (lo+hi)/2
            floor = al**2-ah**3/al-eta*(1+ah/al)
            loss = (eta+eta/ae**2)*mp.sqrt(1+eta/ae**2)/(2*floor**mp.mpf("1.5"))
            if loss < target:
                lo = eta
            else:
                hi = eta
        b = 10/mp.sqrt(3)*mp.mpf(str(HBARC))**2/(2*mp.mpf(str(width))**2*ae*((lo+hi)/2))
        independent = float(b)
    assert abs(threshold/independent-1) < 1e-10
    return dict(abs_b_eV2=threshold, independent_abs_b_eV2=independent,
                at_boundary=caps(threshold, width, cfg))


def run():
    cfg = design()
    guard = json.loads((ROOT/"results/optical-guard.json").read_text())
    assert np.allclose(cfg["lower"],guard["lower_99_mag"],rtol=0,atol=4e-15)
    ew = json.loads((ROOT/"results/constrained-ringing.json").read_text())["ew"]["negative_vacuum_abs_H2_eV2"]
    trials = []
    for width in [1e8, FOREGROUND/1000]:
        fit = caps(ew, width, cfg)
        measured = cfg["means"] - [fit["shape_mag"], fit["guard_mag"]]
        trials.append(dict(width_m=width, at_electroweak=fit,
                           nearest_halfplane_d2=float(min(measured**2/cfg["variances"])),
                           electroweak_excluded=bool(all(cfg["lower"]>[fit["shape_mag"],fit["guard_mag"]]))))
    result = dict(foreground_m=FOREGROUND, electroweak_abs_b_eV2=ew,
                  parameter="abs_b = abs(rho_ext)/(3 reduced_Planck_mass^2) in eV^2",
                  simultaneous_99_lower_mag=cfg["lower"].tolist(), trials=trials,
                  chi2_2d_99=float(chi2.ppf(.99,2)),
                  sufficient_threshold_at_fractional_width=sufficient_threshold(FOREGROUND/1000, cfg),
                  coverage="Every positive coupling for the flat homogeneous negative-external-vacuum optical equation. Above the sufficient threshold the distance certificate excludes monotone expansion with ordinary photons and nonnegative conserved dust under the stated foreground and Pantheon Gaussian assumptions.",
                  selection="Width and two estimators registered after earlier Pantheon work. This is an analytic follow-up on the same sample.")
    path = ROOT/"results/optical-coupling.json"
    path.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    run()
