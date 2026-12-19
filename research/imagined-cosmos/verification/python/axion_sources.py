"""Check primary publications and the original microscopic deposition with independently identified inputs."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json,re,sys
from urllib.request import urlopen, Request
from pypdf import PdfReader

specs=[
    ('microscopic','10.1103/PhysRevD.111.086015','https://arxiv.org/pdf/2406.13751',['compactification','condens','axion'],[0,2,3,4,5,6,7,8,9,10]),
    ('replica','10.1007/JHEP05(2021)184','https://arxiv.org/pdf/2102.00012v2',['axion','cos','quark'],[0,3,4,5,6,7]),
    ('thermal','10.1088/1475-7516/2021/10/001','https://arxiv.org/pdf/2102.01082v2',['trapped','temperature'],[0,3,4,5,6,7]),
    ('quark_ratio','10.1103/PhysRevD.99.034503','https://arxiv.org/pdf/1807.05556v2',['04529'],[0,1,2,-4,-5,-6,-7]),
    ('susceptibility','10.1007/JHEP01(2016)034','https://arxiv.org/pdf/1511.02867',['755','susceptibility'],[0,1,2,3,4,5,6,-1,-2]),
    ('edm','10.1103/PhysRevLett.124.081803','https://arxiv.org/pdf/2001.11966v1',['neutron','dipole','18'],[0,1,2,-2]),
    ('slope','10.1103/PhysRevLett.115.062001','https://arxiv.org/pdf/1502.02295v2',['39','dipole','neutron'],[0,1,2,-2]),
    ('reheating','10.1103/PhysRevD.92.123534','https://arxiv.org/pdf/1511.00672v1',['41mev','reheating'],[0,1,2,-2]),
    ('torsion','10.1103/PhysRevLett.124.101101','https://arxiv.org/pdf/2002.11761',['386','52','yukawa'],[0,1,2,-2]),
]
def check(row):
    key,doi,url,tokens,pages=row
    req=Request(url,headers={'User-Agent':'GAL scientific reproducibility / published axion sources'})
    try:
        with urlopen(req,timeout=85) as f:b=f.read()
    except Exception as exc:
        raise RuntimeError("Primary source download failed: "+url) from exc
    r=PdfReader(BytesIO(b))
    text=''.join(''.join(r.pages[i].extract_text().split()) for i in pages if -len(r.pages)<=i<len(r.pages))
    clean=re.sub('[^a-z0-9]','',text.lower())
    if not all(t in clean for t in tokens):
        clean=re.sub('[^a-z0-9]','',' '.join(x.extract_text() for x in r.pages).lower())
    assert all(t in clean for t in tokens),(key,tokens,{t:t in clean for t in tokens})
    return dict(key=key,doi=doi,url=url,sha256=sha256(b).hexdigest(),pages=len(r.pages),verified_tokens=tokens)
def main():
    with ThreadPoolExecutor(max_workers=3) as pool:papers=list(pool.map(check,specs))
    src=Path(__file__).resolve().parents[1]/'inputs/string-vacua'
    h=sha256((src/'data.p').read_bytes()).hexdigest();assert h=='2c1e8871bbcc6c2636599060b4ab11c1082b58a88d75db74633f1ea2c6632b84'
    print(json.dumps(dict(papers=papers,toric_deposition_sha256=h,toric_deposition_commit='83c2eb2e24fddad696424cf851fb130c67321ffa'),indent=2))
if __name__=='__main__':main()
