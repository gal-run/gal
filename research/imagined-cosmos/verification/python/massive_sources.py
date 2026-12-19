"""Audit the two actual field equations and bibliographic origin of the scale inputs."""
import argparse,io,json,re,unicodedata,time
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import quote
from pypdf import PdfReader

def get(url,accept='*/*'):
    req=Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; ImaginedCosmos research reproducibility)', 'Accept':accept})
    with urlopen(req,timeout=45) as r:return r.read()

def verify(spec):
    doi,spec=spec
    quoted=quote(doi,safe='/')
    for path,header in [('https://doi.org/'+quoted,'application/vnd.citationstyles.csl+json'),('https://api.crossref.org/works/'+quoted+'?mailto=research%40gal.run','application/json'),('https://api.openalex.org/works/https://doi.org/'+quoted,'application/json')]:
        try:
            m=json.loads(get(path,header));m=m.get('message',m)
            if 'DOI' in m:
                assert m['DOI'].lower()==doi.lower() and m['type'] in ('article-journal','journal-article')
                txt=lambda t:t[0] if isinstance(t,list) else t
                res=dict(doi=doi,title=txt(m['title']),journal=txt(m['container-title']),date=m.get('published',m.get('issued'))['date-parts'][0])
            else:
                assert m['doi'].lower()=='https://doi.org/'+doi.lower()
                res=dict(doi=doi,title=m['display_name'],journal=m['primary_location']['source']['display_name'],date=m['publication_date'])
            break
        except Exception as err:
            print('retrying bibliography for',doi,type(err).__name__,flush=True);last=err
    else:raise RuntimeError(doi) from last
    if spec:
        urls,tokens=spec
        for url in urls:
            try:
                blob=get(url);reader=PdfReader(io.BytesIO(blob))
                text=[''.join(unicodedata.normalize('NFKC',p.extract_text()).lower().split()) for p in reader.pages]
                proof={key:[i+1 for i,t in enumerate(text) if key in t] for key in tokens}
                if all(proof.values()):break
            except Exception as e:
                last=e;continue
        else:raise RuntimeError((doi,tokens))
        res.update(pdf=url,sha256=sha256(blob).hexdigest(),pages=len(text),pages_with_terms=proof)
    return res
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args()
    specs={'10.1016/j.physletb.2019.134912':(['https://scoap3-prod-backend.s3.cern.ch/media/files/49576/10.1016/j.physletb.2019.134912.pdf','https://arxiv.org/pdf/1903.03924'],['4.89707','9.23706']),
           '10.1007/s00023-023-01315-z':(['https://arxiv.org/pdf/2206.07774'],['back-reaction','digamma']),
           '10.1103/PhysRevLett.131.251802':None,'10.1103/RevModPhys.97.025002':None,
           '10.1051/0004-6361/201833910':None,'10.1098/rspa.1978.0060':None,
           '10.1103/PhysRevD.70.044037':None,'10.1103/PhysRevLett.108.051101':None}
    with ThreadPoolExecutor(max_workers=2) as pool:papers=list(pool.map(verify,specs.items()))
    result=dict(papers=papers,identities=['https://dlmf.nist.gov/5.9','https://dlmf.nist.gov/5.11#ii'])
    body=json.dumps(result,indent=2)+'\n'
    if a.path:Path(a.path).write_text(body)
    else:print(body,end='')
