"""Recompute the twelve numerical records in a fresh directory and compare every byte."""
from hashlib import sha256
from pathlib import Path
import json, os, platform, shutil, subprocess, sys, tempfile
import flint, mpmath, numpy, scipy
V=Path(__file__).resolve().parents[1]
RUN=[("counts","counts"),("trace","spin"),("lapse","lapse"),("cone","cone"),("interval","interval"),
     ("interior","interior"),("spectrum","spectrum"),("tower","tower"),("matching","matching"),("domain","domain"),("tuned","tuned"),("scaling","scaling")]


def main():
    with tempfile.TemporaryDirectory() as directory:
        target=Path(directory)/"verification"
        inherited={
          "inputs":("solar-inputs.json","solar-primary.json","phase-inputs.json","weak-inputs.json","holonomy-inputs.json"),
          "results":tuple(n+".json" for n in ["weak-texture","weak-joint","holonomy-circle","holonomy-pion","holonomy-center","holonomy-response"]),
          "python":tuple(n+".py" for n in [*["solar_"+k for k,_ in RUN],"holonomy_qed","holonomy_circle","holonomy_decay","holonomy_shoot",
                      "holonomy_match","holonomy_center","weak_joint","weak_heavy","weak_circle","weak_texture","phase_matrix"])
        }
        for folder,names in inherited.items():
            (target/folder).mkdir(parents=True)
            for name in names:shutil.copy2(V/folder/name,target/folder/name)
        env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
        checked={}
        for script,key in RUN:
            subprocess.run([sys.executable,str(target/"python"/("solar_"+script+".py"))],check=True,env=env,stdout=subprocess.DEVNULL)
            name="solar-"+key+".json";data=(target/"results"/name).read_bytes()
            assert data==(V/"results"/name).read_bytes(),name
            checked[key]=sha256(data).hexdigest();print("fresh replay",key,flush=True)
        receipt=dict(replayed=checked,python=platform.python_version(),numpy=numpy.__version__,scipy=scipy.__version__,
            mpmath=mpmath.__version__,flint=flint.__version__,environment="New directory; five explicit inputs, six previous published records and pinned source programs. Source extraction is hash-checked separately by solar_primary.py.")
        (V/"results/solar-replay.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
        print("REPLAY",len(checked),flush=True)


if __name__=="__main__":main()
