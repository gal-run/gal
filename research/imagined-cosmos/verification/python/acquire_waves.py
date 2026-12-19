"""Retrieve exactly the pre-DESI WiggleZ survey likelihood inputs from their pinned distribution."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import gzip,hashlib,json,urllib.request
V=Path(__file__).resolve().parents[1]
COMMIT='83f00ac4742c7b48563204a22d7a7d3bb597a3e1'
def main():
    parent='https://raw.githubusercontent.com/cmbant/CosmoMC/'+COMMIT+'/data/'
    path=V/'inputs/finite-wigglez';path.mkdir(exist_ok=True,parents=True)
    names=['wigglez_nov11_common.dataset','wigglez_nov11_kbands.txt']
    for sub in 'abcd':
        n='wigglez_nov11'+sub
        names += [n+'.dataset',n+'_cov.txt',n+'_measurements.txt',n+'_windows.txt']
    def fetch(name):
        raw=urllib.request.urlopen(parent+name,timeout=30).read()
        assert len(raw)>200 and b'404: Not Found' not in raw[:70]
        (path/(name+'.gz')).write_bytes(gzip.compress(raw,mtime=0))
        return name,dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    with ThreadPoolExecutor(max_workers=5) as pool:pins=dict(pool.map(fetch,names))
    doc=dict(commit=COMMIT,base_url=parent,files=pins,primary=['10.1111/j.1365-2966.2010.16747.x','10.1103/PhysRevD.86.103518'])
    (path/'provenance.json').write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
