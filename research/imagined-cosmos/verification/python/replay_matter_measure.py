"""Reconstruct the primary release and the graph census, then repeat the eight physical calculations."""
import argparse
import json
import os
from importlib import metadata
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
CASES=["ensemble","shapes","binding","topology","horizon","horizons","anomaly","population"]
def compare(actual,expected,path="result"):
    if isinstance(expected,dict):
        assert actual.keys()==expected.keys(),path
        for k in expected:compare(actual[k],expected[k],path+"/"+k)
    elif isinstance(expected,list):
        assert len(actual)==len(expected),path
        for i,(a,b) in enumerate(zip(actual,expected)):compare(a,b,path+"/"+str(i))
    elif isinstance(expected,float):
        # Magnitudes include signals at 10^-125. A fixed absolute tolerance would be vacuous.
        if expected==0:assert abs(actual)<2e-15,path
        else:np.testing.assert_allclose(actual,expected,rtol=3e-7,atol=0,err_msg=path)
    else:assert actual==expected,path
def run(pdf_python):
    env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
    def read(p):return json.loads(p.read_text())
    def call(py,script):return json.loads(subprocess.check_output([py,str(script)],env=env))
    with TemporaryDirectory() as tmp:
        v=Path(tmp)/"verification";inputs=v/"inputs";scripts=v/"python"
        inputs.mkdir(parents=True);scripts.mkdir()
        for name in ["inputs","complexes",*CASES]:
            shutil.copy2(ROOT/"python"/("matter_"+name+".py"),scripts)
        shutil.copy2(ROOT/"inputs/matter-observations.zip",inputs)
        observed=call(pdf_python,scripts/"matter_inputs.py")
        census=call(sys.executable,scripts/"matter_complexes.py")
        for name,data in (("matter-observations.json",observed),("matter-complexes.json",census)):
            assert data==read(ROOT/"inputs"/name)
            (inputs/name).write_text(json.dumps(data))
        for key in CASES:
            compare(call(sys.executable,scripts/("matter_"+key+".py")),read(ROOT/"results"/("matter-"+key+".json")),key)
        return dict(reconstructed_inputs=2,cases=CASES,classes=len(census["classes"]),labelled_states=census["labelled_states"],
                    measured_mass_points=len(observed["quenched_mass_points"]),archived_source_members=len(observed["source"]["members"]),
                    packages={q:metadata.version(q) for q in ["numpy","scipy","sympy","mpmath"]},
                    pypdf=subprocess.check_output([pdf_python,"-c","import pypdf;print(pypdf.__version__)"],text=True).strip(),
                    relative_tolerance=3e-7,nonzero_absolute_tolerance=0,network_used=False)
if __name__=="__main__":
    cli=argparse.ArgumentParser();cli.add_argument("--pdf-python",default=sys.executable)
    print(json.dumps(run(cli.parse_args().pdf_python),indent=2))
