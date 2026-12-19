"""From archived photons and frozen physical inputs, rebuild all six numeric experiments."""
import argparse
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
CASES=("tides","weyl","flight","gamma","matching","mixing")
def equal(x,y):
    if isinstance(x,dict):
        assert x.keys()==y.keys()
        for k in x:equal(x[k],y[k])
    elif isinstance(x,list):
        assert len(x)==len(y)
        for a,b in zip(x,y):equal(a,b)
    elif isinstance(x,float):np.testing.assert_allclose(x,y,rtol=1e-7,atol=3e-12)
    else:assert x==y
def rebuild(fits_python):
    env={**os.environ,"OMP_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","PYTHONDONTWRITEBYTECODE":"1"}
    with TemporaryDirectory() as temp:
        v=Path(temp)/"verification"
        for n in ("inputs","results","python"):(v/n).mkdir(parents=True)
        for n in ("current-cones.json","current-cones-fermi-originals.zip","current-cones-gwosc.json"):
            shutil.copy2(ROOT/"inputs"/n,v/"inputs"/n)
        for n in ["gamma_inputs"]+["current_"+c for c in CASES]:shutil.copy2(ROOT/"python"/(n+".py"),v/"python"/(n+".py"))
        subprocess.run([fits_python,str(v/"python/gamma_inputs.py"),"--from-archive"],env=env,stdout=subprocess.DEVNULL,check=True)
        equal(json.loads((v/"inputs/current-cones-photons.json").read_text()),json.loads((ROOT/"inputs/current-cones-photons.json").read_text()))
        with np.load(v/"inputs/current-cones-fermi.npz") as a,np.load(ROOT/"inputs/current-cones-fermi.npz") as b:
            assert set(a.files)==set(b.files)
            for key in a:np.testing.assert_array_equal(a[key],b[key])
        for c in CASES:
            target="current-cones-"+c+".json"
            with (v/"results"/target).open("w") as output:
                subprocess.run([sys.executable,str(v/"python"/("current_"+c+".py"))],env=env,stdout=output,check=True)
            equal(json.loads((v/"results"/target).read_text()),json.loads((ROOT/"results"/target).read_text()))
    astro=subprocess.check_output([fits_python,"-c","import astropy;print(astropy.__version__)"],text=True).strip()
    return dict(results=list(CASES),verified_original_FITS=3,verified_selection_arrays=12,python=sys.version.split()[0],
                packages={k:meta.version(k) for k in ("numpy","scipy","mpmath")},astropy=astro,rtol=1e-7,atol=3e-12,network_used=False)
if __name__=="__main__":
    cli=argparse.ArgumentParser();cli.add_argument("--fits-python",default=sys.executable)
    print(json.dumps(rebuild(cli.parse_args().fits_python),indent=2))
