"""Fetch the two QCD tables and verify the published WiggleZ covariance against the authors’ source.
The earlier SDSS source URLs and uncompressed hashes are in rolling-ap-inputs.json.
"""
from pathlib import Path
INPUT=Path(__file__).resolve().parents[1]/"inputs"

def mediumdata():
    import hashlib,json,urllib.request,time
    from pathlib import Path
    root='https://arxiv.org/src/2212.14016v2/anc/data/'
    out=INPUT;meta={}
    for size in ('24x32','32x48'):
        name='fig10_left_nI_'+size+'_MS_0.dat'
        for url in [root+name,'https://export.arxiv.org/src/2212.14016v2/anc/data/'+name]:
            try:
                req=urllib.request.Request(url,headers={'User-Agent':'Imagined-Cosmos/research'})
                raw=urllib.request.urlopen(req,timeout=12).read()
                rows=[[float(t) for t in line.split()] for line in raw.splitlines() if line.strip()]
                assert len(rows)==7 and all(len(row)==3 for row in rows)
                break
            except Exception as exc:print(type(exc).__name__,str(exc)[:90],flush=True)
        else:raise RuntimeError('figure data inaccessible')
        (out/name).write_bytes(raw);meta[size]={'url':root+name,'file':name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
        print(size,len(rows),rows[0],rows[-1])
    (out/'charged-isospin-inputs.json').write_text(json.dumps(dict(doi='10.1007/JHEP07(2023)055',figure=10,datasets=meta,quantity='zero-temperature lattice isospin density, each row contains mu_I/m_pi, n_I/m_pi^3, and its quoted error; the lattice authors use mu_u=-mu_d=mu_I'),indent=2,sort_keys=True)+'\n')

def wigdata():
    from pathlib import Path
    import urllib.request,io,tarfile,hashlib,json,re
    urls=['https://arxiv.org/src/1204.3674v2','https://arxiv.org/e-print/1204.3674v2']
    for url in urls:
        try:
            raw=urllib.request.urlopen(url,timeout=15).read()
            with tarfile.open(fileobj=io.BytesIO(raw),mode='r:*') as t:
                sources=[(n,t.extractfile(n).read().decode(errors='replace')) for n in t.getnames() if n.endswith('.tex')]
            name,s=next((n,s) for n,s in sources if '6.400' in s and '0.413' in s)
            break
        except Exception as e: print(type(e).__name__,str(e)[:100],flush=True)
    else:raise RuntimeError('primary WiggleZ TeX unavailable')
    rows=[]
    for line in s.splitlines():
        if '&' in line and any(val in line for val in ['6.400','3.969','5.184']):
            rows.append([float(n) for n in re.findall(r'(?<![\w.])([0-9]+\.[0-9]{3})(?![\w.])',line)])
    assert rows==[[6.400,2.570,0.000],[3.969,2.540],[5.184]],rows
    for v in ('0.413','0.390','0.437','0.44','0.60','0.73'):assert v in s,v
    inp=dict(redshifts=[.44,.60,.73],shells=[[.2,.6],[.4,.8],[.6,1]],fsigma8=[.413,.390,.437],
             covariance_times_1000=[[6.400,2.570,0],[2.570,3.969,2.540],[0,2.540,5.184]],
             doi='10.1111/j.1365-2966.2012.21473.x',tables=[1,2],article='Blake et al., MNRAS 425, 405 (2012)',
             source_url=url,source_archive_sha256=hashlib.sha256(raw).hexdigest(),tex_file=name,
             scope='Joint AP/BAO/growth fit, three growth coordinates marginalized over the geometry parameters; the three overlapping bins retain their covariance.')
    (INPUT/'charged-wigglez.json').write_text(json.dumps(inp,indent=2,sort_keys=True)+'\n');print(name,rows)

if __name__=="__main__":
    mediumdata()
    wigdata()
