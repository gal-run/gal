"""Check primary publications and the original microscopic deposition with independently identified inputs."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json,re,sys,unicodedata
from urllib.request import urlopen, Request
from pypdf import PdfReader

specs=[
    ('cmb','10.1088/0004-637X/707/2/916','https://arxiv.org/pdf/0911.1955',['272548','firas'],[0,3,4,-1]),
    ('maser','10.3847/2041-8213/ab552d','https://arxiv.org/pdf/1908.05625v2',['7576','0082','0076'],[0,1,2]),
    ('tracking','10.1093/mnras/stag1327','https://arxiv.org/pdf/2601.14374',['67','81','tracking','maser'],[0,1,-3]),
    ('distinct_hosts','10.3847/2041-8213/ab75f0','https://arxiv.org/pdf/2001.09213v2',['1122','1321','ngc5765b'],[0,1,3,-2]),
    ('deuterium','10.1038/s41586-020-2878-4','https://www.pure.ed.ac.uk/ws/portalfiles/portal/166986970/mossa_nature_R2.pdf',['002233','000036','baryon'],[0,1,2,3]),
    ('eboss','10.3847/1538-4357/abb085','https://arxiv.org/pdf/2007.08995',['2334','correlation'],[0,1,2,19]),
    ('jades','10.3847/1538-4357/adbf1b','https://arxiv.org/pdf/2409.20549',['141793','alma'],[0,1,2]),
    ('ruler','10.1051/0004-6361/201833910','https://arxiv.org/pdf/1807.06209v4',['14709','026','rdrag'],[0,11,12,13,14,15]),
    ('radiation','10.1103/PhysRevD.84.104025','https://arxiv.org/pdf/1110.4504',['120','electromagnetic','entropy'],[0,1,2,3,4,5,6,7]),
    ('backreaction','10.1103/PhysRevD.65.044028','https://arxiv.org/pdf/gr-qc/0104100',['photon','radius','temperature'],[0,1,2,3,4,5,6]),
    ('emergent','10.1088/0264-9381/21/1/015','https://arxiv.org/pdf/gr-qc/0211082',['einstein','static','curvature'],[0,1,2,3]),
    ('covariant','10.1088/1126-6708/1999/07/004','https://arxiv.org/pdf/hep-th/9905177',['entropy','surface','area'],[0,1,2]),
    ('apparent','10.1088/1126-6708/2005/02/050','https://arxiv.org/pdf/hep-th/0501055',['apparent','horizon','entropy'],[0,1,2,3]),
    ('modular','10.1007/JHEP05(2011)036','https://arxiv.org/pdf/1102.0440',['modular','sphere','entropy'],[0,1,7,8,9]),
    ('scalar_thermal','10.1007/JHEP10(2014)028','https://arxiv.org/pdf/1407.1358',['thermal','sphere','boundary'],[0,1,2,3,4]),
    ('scalar_edge','10.1007/JHEP12(2016)138','https://arxiv.org/pdf/1610.02261',['scalar','boundary','modular'],[0,1,2,3,4]),
    ('ads_casimir','10.1007/s002200050764','https://arxiv.org/pdf/hep-th/9902121',['casimir','mass','ads'],[0,1,10,11,12]),
    ('ads_thermal','10.4310/ATMP.1998.v2.n3.a3','https://arxiv.org/pdf/hep-th/9803131',['temperature','horizon','entropy'],[0,1,3,4,5,6]),
    ('finite_volume','10.1088/1126-6708/2001/01/001','https://arxiv.org/pdf/hep-th/0009244',['partition','vector','entropy'],[0,1,2,3,4,5]),
]
def check(row):
    key,doi,url,tokens,pages=row
    req=Request(url,headers={'User-Agent':'GAL scientific reproducibility / thermal gravity primary sources'})
    try:
        with urlopen(req,timeout=85) as f:b=f.read()
    except Exception as exc:
        raise RuntimeError("Primary source download failed: "+url) from exc
    if not b.startswith(b"%PDF"):
        raise ValueError("Non-PDF response for "+key+" from "+url)
    r=PdfReader(BytesIO(b))
    text=''.join(''.join(r.pages[i].extract_text().split()) for i in pages if -len(r.pages)<=i<len(r.pages))
    clean=re.sub('[^a-z0-9]','',unicodedata.normalize('NFKC',text).lower())
    if not all(t in clean for t in tokens):
        clean=re.sub('[^a-z0-9]','',unicodedata.normalize('NFKC',' '.join(x.extract_text() for x in r.pages)).lower())
    assert all(t in clean for t in tokens),(key,tokens,{t:t in clean for t in tokens})
    return dict(key=key,doi=doi,url=url,sha256=sha256(b).hexdigest(),pages=len(r.pages),verified_tokens=tokens)
def main():
    with ThreadPoolExecutor(max_workers=3) as pool:papers=list(pool.map(check,specs))
    print(json.dumps(dict(papers=papers,calibrated_ruler="Planck TT,TE,EE+lowE+lensing baseline",same_host_alternatives=["maser","tracking"]),indent=2))
if __name__=='__main__':main()
