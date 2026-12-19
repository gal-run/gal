"""Rerun the numerical experiments in a fresh tree from the archived small inputs."""
import importlib.metadata as meta
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
JOBS=[("octic_branch.py","octic-branch.json"),("octic_rods.py","octic-rods.json"),
      ("octic_spectra.py","octic-sound-spectra.json"),("octic_act.py","octic-act.json"),
      ("octic_perturbations.py","octic-independent.json"),("octic_annuli.py","octic-annuli.json"),
      ("octic_tomography.py","octic-tomography.json")]
def check(x,y):
    if isinstance(x,dict):
        assert x.keys()==y.keys()
        for k in x:check(x[k],y[k])
    elif isinstance(x,list):
        assert len(x)==len(y)
        for a,b in zip(x,y):check(a,b)
    elif isinstance(x,float):np.testing.assert_allclose(x,y,rtol=2e-8,atol=2e-12)
    else:assert x==y
def main():
    env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
    with TemporaryDirectory() as d:
        fresh=Path(d)/"verification"
        for p in ["python","inputs","results"]:(fresh/p).mkdir(parents=True)
        for src in ["octic-fluid.json","octic-act-baseline.zip","octic-act-code.zip","octic-act-source.json","octic-rcslens.json"]:
            shutil.copyfile(ROOT/"inputs"/src,fresh/"inputs"/src)
        for script in [s for s,_ in JOBS]+["act_octic_inputs.py"]:
            shutil.copyfile(ROOT/"python"/script,fresh/"python"/script)
        for script,target in JOBS:
            command=[sys.executable,str(fresh/"python"/script)]
            if script=="octic_act.py":command.append(str(Path(d)/"official-act"))
            outfile=fresh/"results"/target
            with outfile.open("w") as f:subprocess.run(command,env=env,stdout=f,check=True)
            check(json.loads(outfile.read_text()),json.loads((ROOT/"results"/target).read_text()))
        saved=np.load(ROOT/"results/octic-boltzmann.npz");rerun=np.load(fresh/"results/octic-boltzmann.npz")
        assert set(saved.files)==set(rerun.files)
        for key in saved.files:np.testing.assert_allclose(rerun[key],saved[key],rtol=2e-8,atol=2e-22)
    return dict(python=sys.version.split()[0],versions={p:meta.version(p) for p in ("numpy","scipy","sympy","camb","cobaya")},
                results_recomputed=[t for _,t in JOBS],spectral_arrays=len(saved.files),numeric_rtol=2e-8,numeric_atol=2e-12,
                archive_spectrum_atol=2e-22,network_required_for_replay=False)
if __name__=="__main__":print(json.dumps(main(),indent=2))
