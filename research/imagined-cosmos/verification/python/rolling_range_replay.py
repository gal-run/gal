"""Validate the rolling theorem against fresh input copies, direct dynamics and original survey grids."""
from hashlib import sha256
from pathlib import Path
import json,os,platform,shutil,subprocess,sys,tempfile
import numpy,scipy
V=Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory() as tmp:
        q=Path(tmp);fixed={};checks={}
        for d in ["inputs","results","python"]:(q/d).mkdir()
        for n in ["inputs/rolling-ap-inputs.json","inputs/rolling-LYAUTO.txt.gz","inputs/rolling-LYxQSO.txt.gz","results/holonomy-response.json","python/rolling_range.py","python/rolling_ap.py"]:
            raw=(V/n).read_bytes();(q/n).write_bytes(raw);fixed[n]=sha256(raw).hexdigest()
        for name,stem in [("rolling_range","rolling-range"),("rolling_ap","rolling-ap")]:
            subprocess.run([sys.executable,str(q/"python"/(name+".py"))],check=True,stdout=subprocess.DEVNULL)
            p="results/"+stem+".json";blob=(q/p).read_bytes();assert blob==(V/p).read_bytes();checks[p]=sha256(blob).hexdigest()
        out=dict(inputs=fixed,outputs=checks,python=platform.python_version(),numpy=numpy.__version__,scipy=scipy.__version__)
        (V/"results/rolling-range-replay.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
        print('REPLAY',checks)
if __name__=="__main__":main()
