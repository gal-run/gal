"""Verify original authors' measurements against the peer-reviewed bibliography."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
from tensor_sources import verify
V=Path(__file__).resolve().parents[1]
d=json.loads((V/"inputs/neutrino-inputs.json").read_text())["references"]
papers={k:None for k in d.values()}
papers["10.1103/PhysRevLett.42.407"]=None
def source(key,article,tokens):
    papers[d[key]]=(["https://arxiv.org/pdf/"+article],tokens)
source("CMB_baseline","1807.06209",["67.36","0.6847","2.89"])
source("solar","2511.14593",["0.3092","7.50","59.1"])
source("atmospheric","2211.14988",["0.0851","2.466","2.571"])
source("beta","2406.13516",["0.45","259"])
source("temperature","0911.1955",["2.72548","0.00057"])
source("kinetic","astro-ph/0506663",["(10)","(63)","(64)"])
source("supernovae","astro-ph/9805201",["acceleration","deceleration"])
with ThreadPoolExecutor(max_workers=4) as pool:
    checked=list(pool.map(verify,papers.items()))
(V/"results/neutrino-sources.json").write_text(json.dumps(dict(papers=checked),indent=2)+"\n")
print("SOURCE",len(checked),[(p.get("pages"),p["doi"]) for p in checked])
