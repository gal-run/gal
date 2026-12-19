"""Fit the released zero-momentum CalLat proton correlator with shared configuration resampling."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular
from scipy.optimize import least_squares, minimize_scalar
from scipy.stats import chi2

INPUT_SHA="7256d97b63a601ab65164d24d8f7555bae00779d202977adb31dbc0d20b18039"
ENSEMBLES=("a09m130","a12m130","a15m130")
SEED=11282026
NBOOT=800


def extract(source, target):
    import h5py
    assert sha256(Path(source).read_bytes()).hexdigest()==INPUT_SHA
    with h5py.File(source) as f:
        group=f["proton"]
        ensemble=next(name for name in ENSEMBLES if name in group)
        assert ensemble=="a12m130"
        array=group[ensemble][:]
    assert array.shape==(1000,64,2) and np.isfinite(array).all()
    np.save(target, np.asarray(array, dtype="<f8"), allow_pickle=False)


def analyze_window(array, start, end, block, rng):
    # Both smearings and all times retain the same configuration indices.
    times=np.arange(end-start+1)
    segment=array[:,start:end+1,:]
    norm=segment[:,0,:].mean(axis=0)
    scaled=segment/norm
    blocks=scaled.reshape(-1,block,len(times),2).mean(axis=1)
    n=len(blocks)
    rows=blocks.reshape(n,-1)
    cov=np.cov(rows,rowvar=False)/n
    chol=np.linalg.cholesky(cov)
    whitener=solve_triangular(chol,np.eye(len(cov)),lower=True)
    counts=rng.multinomial(n,np.full(n,1/n),size=NBOOT)
    boot=counts@rows/n
    avg=rows.mean(axis=0)
    def design(e):
        return np.kron(np.exp(-e*times)[:,None],np.eye(2))
    def fit(y):
        wy=whitener@y
        def solve(e, params=False):
            d=whitener@design(e)
            amp=np.linalg.lstsq(d,wy,rcond=None)[0]
            err=wy-d@amp
            return amp if params else float(err@err)
        res=minimize_scalar(solve,bounds=(.05,1.5),method="bounded",options={"xatol":3e-12})
        assert res.success and .05001<res.x<1.4999
        return res.x,res.fun,solve(res.x,True)
    energy,chi,amps=fit(avg)
    # Unprofiled check in (E, positive source overlap product for each sink).
    joint=least_squares(lambda x:whitener@(avg-design(x[0])@x[1:]),[.5,1,1],
                        xtol=2e-13,ftol=2e-13,gtol=2e-13)
    assert joint.success and abs(joint.x[0]-energy)<1e-8
    energies=np.array([fit(y)[0] for y in boot])
    shaped=boot.reshape(-1,len(times),2)
    assert np.all(shaped>0) and np.all(avg>0)
    eff=np.log(shaped[:,:-1]/shaped[:,1:])
    central=avg.reshape(-1,2)
    lograt=np.log(central[:-1]/central[1:])
    dof=len(avg)-3
    return {"t_inclusive":[start,end],"block_size":block,"blocks":n,"joint_energy_aE":energy,
            "energy_bootstrap_se":float(energies.std(ddof=1)),
            "bootstrap_95pct":np.quantile(energies,[.025,.975]).tolist(),
            "direct_nonlinear_energy":float(joint.x[0]),"chi2":chi,"dof":dof,
            "chi2_reference_p":float(chi2.sf(chi,dof)),
            "covariance_condition_scaled":float(np.linalg.cond(cov)),
            "sink_order":["SS","PS"],"effective_energy_aE":lograt.tolist(),
            "effective_energy_bootstrap_se":eff.std(axis=0,ddof=1).tolist()}


def main(source, dest):
    array=np.load(source,allow_pickle=False)
    assert array.shape==(1000,64,2)
    spacing=.12
    low,high=(int(np.floor(t/spacing+.5)) for t in (.9,1.4))
    rng=np.random.default_rng(SEED)
    result={"source_dataset":"/proton/a12m130","source_hdf5_sha256":INPUT_SHA,
            "input_npy_sha256":sha256(Path(source).read_bytes()).hexdigest(),"shape":list(array.shape),
            "spacing_for_window_choice_fm_nominal":spacing,"seed":SEED,"bootstrap_draws":NBOOT,
            "physical_scope":"Lattice-unit energy diagnostic, no continuum extrapolation or transfer of a baryon boundary phase.",
            "windows":[analyze_window(array,low+i,high+i,block,rng)
                       for block in (1,5) for i in (0,-1,1)]}
    Path(dest).write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    for row in result["windows"]:
        print(row["t_inclusive"],row["block_size"],row["joint_energy_aE"],row["energy_bootstrap_se"],row["chi2"],row["dof"])


if __name__=="__main__":
    if sys.argv[1]=="extract":
        extract(*sys.argv[2:])
    else:
        main(*sys.argv[1:])
