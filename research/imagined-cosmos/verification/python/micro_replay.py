"""Recompute every released numerical record from independent fresh input and source copies."""
from hashlib import sha256
from pathlib import Path
import json,os,platform,shutil,subprocess,sys,tempfile
import numpy,scipy,flint,mpmath
V=Path(__file__).resolve().parents[1]
RUN=[("thermal","thermal"),("wick","wick"),("roots","roots"),("neutrino","neutrino"),("inverse","inverse"),
     ("exact","exact"),("spin","spin"),("certificate","certificate"),("rankcert","rankbounds"),("corners","corners"),("observe","observe"),("moment","moment")]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        q=Path(tmp)/"verification";fixed={}
        scope={"inputs":["micro-inputs","micro-local-data","solar-inputs","holonomy-inputs","phase-inputs","weak-inputs"],
               "results":["weak-texture","holonomy-response"],"python":["phase_matrix"]+["micro_"+s for s,_ in RUN]}
        for sub,items in scope.items():
            (q/sub).mkdir(parents=True)
            for stem in items:
                fn=stem+(".py" if sub=="python" else ".json");src=V/sub/fn
                shutil.copy2(src,q/sub/fn);fixed[sub+"/"+fn]=sha256(src.read_bytes()).hexdigest()
        clean=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
        rows={}
        for script,key in RUN:
            subprocess.run([sys.executable,str(q/"python"/("micro_"+script+".py"))],check=True,env=clean,stdout=subprocess.DEVNULL)
            out="micro-"+key+".json";raw=(q/"results"/out).read_bytes()
            assert (V/"results"/out).read_bytes()==raw,key
            rows[key]=sha256(raw).hexdigest();print("fresh replay",key,flush=True)
        ver=dict(results=rows,source_inputs=fixed,python=platform.python_version(),scipy=scipy.__version__,
                 numpy=numpy.__version__,flint=flint.__version__,mpmath=mpmath.__version__)
        (V/"results/micro-replay.json").write_text(json.dumps(ver,sort_keys=True,indent=2)+"\n")
        print("REPLAY",len(rows),flush=True)


if __name__=="__main__":main()
