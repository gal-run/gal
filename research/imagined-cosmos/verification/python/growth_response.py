"""Ask whether the proposed growth ratio uniquely identifies an expansion history."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import logsumexp

from survey_growth_forecast import ANCHOR, TARGETS, log_growth_ratio
from survey_prediction import OMEGA_LIMITS, distance_shapes, scale_posterior, uniform_rule


def matched_means(data, order, gamma):
    om, prior = uniform_rule(*OMEGA_LIMITS,order)
    templates = distance_shapes(np.array(data["z"]),data["kind"],om,np.zeros_like(om))
    ll,_,_ = scale_posterior(templates,np.array(data["value"]),np.array(data["cov"]))
    log_weights = ll + np.log(prior)
    weights = np.exp(log_weights - logsumexp(log_weights))
    return weights @ np.exp(log_growth_ratio(om,np.zeros_like(om),gravity_response=gamma))


def match(data, forecast, order):
    rows={}
    for key,points in forecast["variants"].items():
        targets=np.array([row["octic_mean_ratio"] for row in points])
        target_index=int(np.flatnonzero(TARGETS==.35)[0])
        def residual(gamma):
            return matched_means(data,order,gamma)[target_index]-targets[target_index]
        endpoints=[residual(-.5),residual(.5)]
        if endpoints[0]*endpoints[1]>=0: raise ArithmeticError(("No bracket in specified interval",endpoints))
        gamma=brentq(residual,-.5,.5,xtol=2e-10)
        alt=matched_means(data,order,gamma)
        gaps=np.log(alt/targets)
        j=int(np.argmax(abs(gaps)))
        rows[key]=dict(gamma=gamma,anchor_mean=float(targets[target_index]),endpoint_residuals=endpoints,
                       highest_remaining_mean_gap_z=float(TARGETS[j]),max_abs_log_mean_ratio_gap=float(abs(gaps[j])),
                       reference_with_response=alt.tolist(),octic_GR=targets.tolist(),log_mean_ratio_gaps=gaps.tolist())
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("bao","forecast","output"):parser.add_argument(name,type=Path)
    a=parser.parse_args();d=json.loads(a.bao.read_text());f=json.loads(a.forecast.read_text())
    coarse=match(d,f,64);fine=match(d,f,100)
    refined=max(abs(coarse[k]["gamma"]-fine[k]["gamma"]) for k in fine)
    zero=matched_means(d,100,0)
    zero_err=float(max(abs(z-p["constant_mean_ratio"]) for z,p in zip(zero,f["variants"]["0.5"])))
    if refined>2e-5 or zero_err>2e-6:raise ArithmeticError((refined,zero_err))
    for row in fine.values():
        if abs(row["log_mean_ratio_gaps"][0])>1e-8:raise ArithmeticError("Unmatched anchor")
    out=dict(reference_z=ANCHOR,targets=TARGETS.tolist(),formula="mu(a)=1+gamma*a^3 in the clustering source only",
             fixed_background="constant dark density",range=[-.5,.5],variants=fine,zero_response_error=zero_err,
             gamma_quadrature_change=refined,
             interpretation="One matched posterior mean. No equality of predictive distributions or covariant gravity model is assumed.")
    a.output.write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print(json.dumps({k:[v["gamma"],v["highest_remaining_mean_gap_z"],v["max_abs_log_mean_ratio_gap"]] for k,v in fine.items()}))
    print("benchmark",json.dumps(fine["0.5"]))
    print("refinement",refined,zero_err)


if __name__=="__main__":
    main()
