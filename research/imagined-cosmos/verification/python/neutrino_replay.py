"""Rerun the sealed calculations on hashed inputs with single-threaded BLAS and compare outputs."""
from hashlib import sha256
from pathlib import Path
from importlib.metadata import version
import json,os,platform,subprocess,sys
V=Path(__file__).resolve().parents[1]
def main():
    cases=[]
    for k,script in [("laboratory","laboratory"),("kinetic","kinetic"),("pressure","pressure"),
                     ("log","log"),("expansion","expansion"),("envelope","envelope"),("trial","trial"),
                     ("pauli","pauli"),("supernova","supernova")]:
        out=V/"results"/("neutrino-"+k+".json");before=out.read_bytes()
        run=subprocess.run([sys.executable,str(V/"python"/("neutrino_"+script+".py"))],
                   env={**os.environ,"OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1"},capture_output=True,text=True)
        if run.returncode:raise RuntimeError(run.stderr[-1000:])
        after=out.read_bytes()
        assert before==after,script
        cases.append(dict(script=script,bytes=len(after),sha256=sha256(after).hexdigest(),identical_bytes=True))
    manifest=dict(cases=cases,python=platform.python_version(),numpy=version("numpy"),scipy=version("scipy"),
                  inputs={f.name:sha256(f.read_bytes()).hexdigest() for f in (V/"inputs").glob("neutrino-*.json")})
    (V/"results/neutrino-replay.json").write_text(json.dumps(manifest,indent=2)+"\n");print("REPLAY",len(cases),manifest["inputs"])
if __name__=="__main__":main()
