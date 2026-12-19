"""Rerun every numerical result in a new directory and compare the recorded bytes."""
from hashlib import sha256
from pathlib import Path
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import flint, mpmath, numpy, scipy, sympy
V=Path(__file__).resolve().parents[1]
RUN=[("circle","circle"),("wilson","wilson"),("spin","spin"),("scan","scan"),("match","bounce"),
     ("center","center"),("modes","modes"),("jacobi","jacobi"),("threshold","threshold"),("certificate","certificate"),
     ("response","response"),("qed","qed"),("pion","pion")]


def main():
    with tempfile.TemporaryDirectory() as directory:
        project=Path(directory)/"verification"
        for sub in ("results","python","inputs"):(project/sub).mkdir(parents=True)
        for name in ("phase-inputs.json","weak-inputs.json","holonomy-inputs.json","holonomy-pion-inputs.json"):
            shutil.copy2(V/"inputs"/name,project/"inputs"/name)
        for name in ("weak-joint.json","weak-texture.json"):
            shutil.copy2(V/"results"/name,project/"results"/name)
        inherited=["phase_matrix","weak_heavy","weak_circle","weak_joint","weak_texture"]
        programs=sorted(set(name for name,_ in RUN) | {"decay","shoot"})
        for stem in inherited+["holonomy_"+p for p in programs]:
            shutil.copy2(V/"python"/(stem+".py"),project/"python"/(stem+".py"))
        checked={}
        env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
        for script,out in RUN:
            subprocess.run([sys.executable,str(project/"python"/("holonomy_"+script+".py"))],check=True,env=env,stdout=subprocess.DEVNULL)
            name="holonomy-"+out+".json"
            got=(project/"results"/name).read_bytes()
            assert (V/"results"/name).read_bytes()==got,name
            checked[out]=sha256(got).hexdigest()
            print("fresh replay",out,flush=True)
        receipt=dict(replayed=checked,python=platform.python_version(),numpy=numpy.__version__,scipy=scipy.__version__,
            mpmath=mpmath.__version__,flint=flint.__version__,sympy=sympy.__version__,
            environment="Clean directory with four input JSONs, two specified parent mass/vacuum records and source only. Independent numerical methods are recorded in the individual outputs.")
        (V/"results/holonomy-replay.json").write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n")
        print("REPLAY",len(checked))
if __name__=="__main__":main()
