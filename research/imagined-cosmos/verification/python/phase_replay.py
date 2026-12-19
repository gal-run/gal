"""Re-run the scientific outputs and compare the bytes to the first archived reductions."""
from pathlib import Path
from hashlib import sha256
from importlib.metadata import version
import json,os,subprocess,sys,platform
V=Path(__file__).resolve().parents[1]
def main():
    rows=[]
    for name in ("spectrum","cutoff","mass","region","uniform","rival","harmonics","lift","dynamics"):
        p=V/"results"/("phase-"+name+".json");before=p.read_bytes()
        proc=subprocess.run([sys.executable,str(V/"python"/("phase_"+name+".py"))],capture_output=True,text=True,
                            env={**os.environ,"OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1"})
        if proc.returncode:raise RuntimeError((name,proc.stdout[-300:],proc.stderr[-1000:]))
        after=p.read_bytes();assert before==after,name
        rows.append(dict(script=name,sha256=sha256(after).hexdigest(),bytes=len(after),identical_bytes=True))
    record=dict(cases=rows,inputs={p.name:sha256(p.read_bytes()).hexdigest() for p in sorted((V/"inputs").glob("phase-*.json"))},
                versions={k:version(k) for k in ("numpy","scipy","mpmath","python-flint")},python=platform.python_version())
    (V/"results/phase-replay.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
    print("REPLAY",len(rows),record["inputs"],record["versions"])
if __name__=="__main__":main()
