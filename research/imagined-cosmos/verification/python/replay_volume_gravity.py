"""Restore the data tables and repeat every numerical calculation without network access."""
import argparse
from importlib import metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
CASES={"transfer":"gravity_transfer","sphere":"gravity_sphere","lattice":"gravity_lattice",
       "running":"gravity_running","supernova":"gravity_supernova","critical":"gravity_critical","moves":"gravity_moves"}
def compare(a,b):
    if isinstance(b,dict):
        assert a.keys()==b.keys()
        for k in b:compare(a[k],b[k])
    elif isinstance(b,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):compare(x,y)
    elif isinstance(b,int):assert a==b
    elif isinstance(b,float):
        np.testing.assert_allclose(a,b,rtol=2e-7,atol=2e-12)
    else:assert a==b
def run(pdf_python):
    def output(python,script):
        return json.loads(subprocess.check_output([python,str(script)],env=env))
    env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
    read=lambda p:json.loads(p.read_text())
    with TemporaryDirectory() as tmp:
        v=Path(tmp)/"verification";inputs=v/"inputs";scripts=v/"python"
        inputs.mkdir(parents=True);scripts.mkdir()
        shutil.copy2(ROOT/"inputs/volume-gravity-data.zip",inputs)
        for name in ["gravity_inputs",*CASES.values()]:shutil.copy2(ROOT/"python"/(name+".py"),scripts)
        measurements=output(pdf_python,scripts/"gravity_inputs.py")
        assert measurements==read(ROOT/"inputs/volume-gravity.json")
        (inputs/"volume-gravity.json").write_text(json.dumps(measurements))
        for case,script in CASES.items():
            x=output(sys.executable,scripts/(script+".py"))
            compare(x,read(ROOT/"results"/("volume-gravity-"+case+".json")))
        return dict(rerun=list(CASES),published_fugacity_ensembles=len(measurements["bare_ensembles"]),
                    published_vacuum_slopes=len(measurements["euclidean_tab21"]),selected=sum(r["fig14"] for r in measurements["euclidean_tab21"]),
                    causal_panels=2,pantheon_bins=40,source_members=len(measurements["source"]["members"]),
                    python=sys.version.split()[0],packages={n:metadata.version(n) for n in ["scipy","numpy","sympy","mpmath"]},
                    pypdf=subprocess.check_output([pdf_python,"-c","import pypdf;print(pypdf.__version__)"],text=True).strip(),
                    rtol=2e-7,atol=2e-12,network_used=False)
if __name__=="__main__":
    cli=argparse.ArgumentParser();cli.add_argument("--pdf-python",default=sys.executable)
    print(json.dumps(run(cli.parse_args().pdf_python),indent=2))
