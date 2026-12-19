"""Test each fixed Octic completion on the ACT-only lensing bandpowers."""
import argparse
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import numpy as np
from scipy.linalg import solve_triangular
from act_octic_inputs import ROOT, official_source

def compare(directory):
    module=official_source(directory)
    with redirect_stdout(sys.stderr):
        official=module.load_data("act_baseline",ddir=str(directory),lens_only=True,
                                  like_corrections=False, nsims_act=796)
    windows=np.loadtxt(directory/"binning_matrix_act.txt")[2:-6]
    data=np.loadtxt(directory/"clkk_bandpowers_act.txt")[2:-6]
    cov=np.loadtxt(directory/"covmat_act_cmbmarg.txt")[2:-6,2:-6]
    hartlap=(796-len(data)-2)/795
    chol=np.linalg.cholesky(cov)
    def whiten(x):return solve_triangular(chol,x,lower=True)*np.sqrt(hartlap)
    wm=whiten(data)
    spectra=np.load(ROOT/"results/octic-boltzmann.npz")
    summaries={};vectors={}
    err=0.
    for key in spectra.files:
        if key=="ell":continue
        # All weights of the retained bins vanish at uncomputed multipoles.
        cl=spectra[key]; assert np.all(windows[:,len(cl):]==0)
        b=windows[:,:len(cl)]@cl
        padded=np.pad(cl,(0,max(0,3000-len(cl))))
        ls=np.arange(len(padded));null=np.zeros_like(padded)
        ln,official_b=module.generic_lnlike(official,ls,padded,ls,null,null,null,null,return_theory=True)
        model=whiten(b);r=wm-model
        chi=float(r@r)
        scale=float((wm@model)/(model@model))
        delta=wm-scale*model
        err=max(err,abs(chi+2*ln))
        assert np.allclose(official_b,b,rtol=3e-14,atol=1e-25) and abs(chi+2*ln)<1e-10
        summaries[key]=dict(chi2=chi,profile_A=scale,profile_chi2=float(delta@delta),bandpowers=b.tolist())
        vectors[key]=b
    def separation(x,y):
        a,b=vectors[x],vectors[y];wa,wb=whiten(a),whiten(b)
        A=float((wa@wb)/(wa@wa)); shape=wb-A*wa
        total=float(np.linalg.norm(wb-wa));proj=float(np.linalg.norm(shape))
        return dict(sigma=total,amplitude_profiled_sigma=proj,best_relative_A=A,
                    fractional_shift=(b/a-1).tolist(),peak_fractional_change=float(max(abs(b/a-1))),
                    three_sigma_error_factor=total/3,three_sigma_shape_error_factor=proj/3)
    pairs={k:separation(x,y) for k,x,y in [
        ("calibrated","cal_s0","cal_s3"),("benchmark","bench_s0","bench_s3"),
        ("refined","cal_refined_s0","cal_refined_s3"),("linear","cal_linear_s0","cal_linear_s3"),
        ("distance_fitted_Lambda_vs_canonical","cal_lambda","cal_s0")]}
    pairs.update({f"cal_s{i}":separation("cal_s0",f"cal_s{i}") for i in (1,2)})
    soft=vectors["cal_s3"]-vectors["cal_s0"];fine=vectors["cal_refined_s3"]-vectors["cal_refined_s0"]
    return dict(measured_bandpowers=data.tolist(),marginal_errors=np.sqrt(np.diag(cov)).tolist(),
                effective_multipoles=official["bcents_act"].tolist(),n=len(data),hartlap=hartlap,
                max_independent_chi2_error=err,cases=summaries,pairs=pairs,
                refined_minus_default_pair_sigma=float(np.linalg.norm(whiten(fine-soft))),
                cobaya_792_over_generic_796_snr=float(np.sqrt(((792-len(data)-2)/791)/hartlap)))
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("working_directory",type=Path)
    print(json.dumps(compare(ap.parse_args().working_directory),indent=2))
