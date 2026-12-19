"""Recheck the published data against pinned primary sources and the author repository."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import Request,urlopen
from zipfile import ZipFile
import gzip,json,time
from inventory_inputs import reconstruct,text_source

def fetch(url):
    for trial in range(3):
        try:
            with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0 cosmology reproducibility'}),timeout=75) as resp:return resp.read()
        except OSError:
            if trial==2:raise
            time.sleep(trial+1)
def run():
    inputs=Path('inputs')
    manifest=json.loads((inputs/'inventory-sources.json').read_text());repo=manifest['cluster_repository'];rev=repo['revision']
    paper={};rows=[]
    with TemporaryDirectory() as temp:
        p=Path(temp)
        for key,record in manifest['papers'].items():
            b=fetch(record['url']);dig=sha256(b).hexdigest();(p/key).write_bytes(b)
            if key!='mossatable':assert dig==record['sha256'],key
            paper[key]={'hash_matches':dig==record['sha256'],'original_hash':record['sha256']}
        d=reconstruct(p,manifest);assert d==json.loads((inputs/'inventory-measurements.json').read_text())
        for key,url,doi,need in [
            ('combined_model','https://arxiv.org/e-print/1502.01156','10.1088/1475-7516/2015/08/012',['holographic','horizon']),
            ('future_boundary','https://arxiv.org/e-print/1208.3729','10.1209/0295-5075/102/29001',['horizon','boundary']),
            ('tensor_projection','https://arxiv.org/e-print/astro-ph/9609170','10.1103/PhysRevD.55.1830',['polarization','tensor'])]:
            b=fetch(url);f=p/key;f.write_bytes(b);t=text_source(f).lower()
            assert all(s in t for s in need)
            rows.append({'key':key,'url':url,'doi':doi,'sha256':sha256(b).hexdigest(),'bytes':len(b)})
    a=inputs/'inventory-fgas.zip'
    assert sha256(a.read_bytes()).hexdigest()==repo['archive_sha256']
    def check(item):
        name,hash_=item
        with ZipFile(a) as z:embedded=z.read(name)
        fresh=fetch('https://raw.githubusercontent.com/abmantz/fgas-cosmo/'+rev+'/'+name)
        assert sha256(fresh).hexdigest()==hash_ and fresh==embedded
        return name,hash_
    with ThreadPoolExecutor(max_workers=6) as pool:files=dict(pool.map(check,sorted(repo['files'].items())))
    prior=json.loads((inputs/'rolling-pantheon/provenance.json').read_text())
    for row in prior['sources'].values():
        raw=fetch(row['url']);stored=gzip.decompress((inputs/'rolling-pantheon'/row['filename']).read_bytes())
        assert raw==stored and sha256(raw).hexdigest()==row['sha256']
    return dict(cluster_revision=rev,checked_author_files=len(files),cluster_aggregate=sha256(json.dumps(files,sort_keys=True).encode()).hexdigest(),
       checked_source_manifest=paper,additional_primary_sources=rows,Pantheon_originals=len(prior['sources']),measured_inputs_identical=True,
       stable_table_rechecked='The live Nature Table 1 HTML can change. The exact deuterium row is parsed from the live table and compared to the verified input.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
