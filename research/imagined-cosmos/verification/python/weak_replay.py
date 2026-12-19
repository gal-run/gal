"""Replay the frozen inputs in a fresh directory. Check every value in each generated scientific output."""
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import flint,mpmath,numpy,scipy,sympy

V=Path(__file__).resolve().parents[1]
PROGRAMS=["heavy","flavour","majorana","threshold","texture","projector","xenon","circle","boundary","light","joint"]


def main():
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"verification"
        (p/"results").mkdir(parents=True)
        (p/"inputs").mkdir()
        (p/"python").mkdir()
        for name in ("phase-inputs.json","weak-inputs.json","weak-xenon.json"):
            shutil.copy2(V/"inputs"/name,p/"inputs"/name)
        for file in ["phase_matrix.py",*[f"weak_{name}.py" for name in PROGRAMS]]:
            shutil.copy2(V/"python"/file,p/"python"/file)
        checked={}
        for name in PROGRAMS:
            subprocess.run([sys.executable,str(p/"python"/f"weak_{name}.py")],check=True,stdout=subprocess.DEVNULL)
            output=p/"results"/f"weak-{name}.json"
            target=V/"results"/output.name
            # Numerical tolerances and independent algorithms are also checked inside each experiment.
            assert output.read_bytes()==target.read_bytes(),name
            checked[name]=hashlib.sha256(output.read_bytes()).hexdigest()
        result=dict(replayed=checked,Python=platform.python_version(),scipy=scipy.__version__,
                    numpy=numpy.__version__,mpmath=mpmath.__version__,sympy=sympy.__version__,flint=flint.__version__,
                    implementation="fresh directory, three input files and source only; byte-identical outputs on this software stack")
        (V/"results/weak-replay.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
        print("REPLAY",len(checked),list(checked),flush=True)


if __name__=="__main__":
    main()
