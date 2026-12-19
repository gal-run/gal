"""Recreate all numerical evidence from bytes copied into a new, empty directory."""
import hashlib, json, os, platform, shutil, subprocess, sys, tempfile
from pathlib import Path
import flint,mpmath,numpy,scipy

V=Path(__file__).resolve().parents[1]
RUN={"cover":["cover","tree"],"check":["check"],"families":["families"],"finite":["finite"],"cap":["cap"],
     "radion":["radion"],"fivecert":["fivecert"],"shift":["shift"],"moduli":["moduli"],"gauss":["gauss"]}

def main():
    with tempfile.TemporaryDirectory() as tmp:
        q=Path(tmp)/"verification"
        copies={"inputs":["micro-inputs","solar-inputs","holonomy-inputs","phase-inputs","window-inputs"],
                "results":["weak-texture","holonomy-response","micro-spin"],
                "python":["micro_thermal","micro_neutrino","micro_spin","micro_moment","micro_inverse","window_moments"]+
                   ["window_"+k for k in RUN]}
        digest=lambda blob:hashlib.sha256(blob).hexdigest()
        pinned={}
        for sub,names in copies.items():
            (q/sub).mkdir(parents=True)
            for name in names:
                file=name+(".py" if sub=="python" else ".json")
                src=V/sub/file;shutil.copy2(src,q/sub/file);pinned[sub+"/"+file]=digest(src.read_bytes())
        fresh=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
        hashes={}
        for script,outs in RUN.items():
            subprocess.run([sys.executable,str(q/"python"/("window_"+script+".py"))],check=True,stdout=subprocess.DEVNULL,env=fresh)
            for key in outs:
                name="micro-window-"+key+".json";raw=(q/"results"/name).read_bytes()
                assert raw==(V/"results"/name).read_bytes(),key
                hashes[name]=digest(raw)
            print("replayed",script,flush=True)
        doc=dict(result_sha256=hashes,source_inputs=pinned,python=platform.python_version(),numpy=numpy.__version__,
                 scipy=scipy.__version__,mpmath=mpmath.__version__,flint=flint.__version__)
        (V/"results/micro-window-replay.json").write_text(json.dumps(doc,sort_keys=True,indent=2)+"\n")


if __name__=="__main__":main()
