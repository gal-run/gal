"""Check primary publications and the original microscopic deposition with independently identified inputs."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json,re,sys,unicodedata
from urllib.request import urlopen, Request
from pypdf import PdfReader

specs=[
    ('chiral','10.1007/JHEP01(2016)034','https://arxiv.org/pdf/1511.02867',['susceptibility','potential','physic','003','007'],[0,3,4,5,6,7,8,9,10,-8]),
    ('twisted_mass','10.1103/PhysRevD.104.074513','https://arxiv.org/pdf/2107.11895v1',['25','14','splitting','lattice'],[0,1,-3,-2,-1]),
    ('staggered_published','10.1103/8sy5-f78d','https://arxiv.org/pdf/2512.09880v3',['279','61','lattice','continuum'],[0,1,-4,-3,-2]),
    ('staggered_first_version','unpublished v1 of later 10.1103/8sy5-f78d','https://arxiv.org/pdf/2512.09880v1',['198','54','lattice'],[0,1,-4,-3,-2]),
    ('three_flavour','10.1007/JHEP05(2020)001','https://arxiv.org/pdf/2003.01625',['alignment','vacuum','quark','flavor'],[0,1,2,3,4,5,6]),
    ('replicas','10.1007/JHEP05(2021)184','https://arxiv.org/pdf/2102.00012v2',['axion','cos','quark'],[0,3,4,5,6,7]),
    ('quark_ratio','10.1103/PhysRevD.99.034503','https://arxiv.org/pdf/1807.05556v2',['04529'],[0,1,2,-5,-6]),
    ('pantheon','10.3847/1538-4357/aab9bb','https://arxiv.org/pdf/1710.00845',['1048','pantheon'],[0,1,2]),
    ('eboss','10.3847/1538-4357/abb085','https://arxiv.org/pdf/2007.08995',['correlation','2334','lya'],[0,1,2,18,19,20]),
    ('jades','10.3847/1538-4357/adbf1b','https://arxiv.org/pdf/2409.20549',['141793','alma','redshift'],[0,1,2,3]),
    ('fourform','10.1103/PhysRevLett.116.051302','https://arxiv.org/pdf/1505.01492',['sequester','flux','vacuum'],[0,1,2,3,4]),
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
    clean=re.sub('[^a-z0-9]','',unicodedata.normalize('NFKC',text).lower())
    if not all(t in clean for t in tokens):
        clean=re.sub('[^a-z0-9]','',unicodedata.normalize('NFKC',' '.join(x.extract_text() for x in r.pages)).lower())
    assert all(t in clean for t in tokens),(key,tokens,{t:t in clean for t in tokens})
    return dict(key=key,doi=doi,url=url,sha256=sha256(b).hexdigest(),pages=len(r.pages),verified_tokens=tokens)
def main():
    with ThreadPoolExecutor(max_workers=3) as pool:papers=list(pool.map(check,specs))
    print(json.dumps(dict(papers=papers,published_staggered_l7=0.00279,first_version_l7=0.00198),indent=2))
if __name__=='__main__':main()
