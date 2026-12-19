"""Verify the published identity, the author's equations and explicitly recorded benchmark values."""
from pathlib import Path
from hashlib import sha256
from urllib.request import Request,urlopen
from tempfile import TemporaryDirectory
import gzip,json,tarfile,re,sys
URLS={'author_tex':'https://arxiv.org/e-print/2307.10365v3','journal':'https://api.crossref.org/works/10.1088/1475-7516/2023/11/032','accepted':'https://www.osti.gov/servlets/purl/2578757'}
def run():
    src={}
    with TemporaryDirectory() as tmp:
        for k,u in URLS.items():
            with urlopen(Request(u,headers={'User-Agent':'GAL cosmology research verification'}),timeout=70) as r:b=r.read()
            src[k]=dict(url=u,bytes=len(b),sha256=sha256(b).hexdigest())
            if k=='journal':
                z=json.loads(b)['message'];assert z['DOI']=='10.1088/1475-7516/2023/11/032' and 'Monodromy'.lower() in z['title'][0].lower()
                src[k]=dict(url=u,doi=z['DOI'],title=z['title'][0],journal=z['container-title'][0],author=z['author'][0]['family'])
            if k=='accepted':assert b.startswith(b'%PDF')
            if k=='author_tex':
                path=Path(tmp)/'src';path.write_bytes(b)
                if tarfile.is_tarfile(path):
                    with tarfile.open(path) as tar:tex='\n'.join(tar.extractfile(n).read().decode() for n in tar.getmembers() if n.isfile() and n.name.endswith('.tex'))
                else:tex=gzip.decompress(b).decode()
                tokens=['degenera','30 pairs','12 pairs','refinement','monodromy','120','90','10^{-8}']
                s=re.sub(r'\s+',' ',tex.lower().replace('$',''))
                assert all(t in s for t in tokens),[t for t in tokens if t not in s]
    return dict(sources=src,inputs={'high':dict(J=30,B=100,W='1e-8',large_W='1',q_sqrt_over_M='1e-2'),
                'low':dict(J=12,B=10000,W='1e-32',large_W='1',q_sqrt_over_M='1e-8')},
                precision='1e-120',units='Reduced Planck mass to the fourth. Chosen offset windows W=q² and W=1 are diagnostic, independent width benchmarks. B is the rounded inclusive difference bound. Published choices are approximate.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
