"""Rebuild the selected sky and covariance from frozen public inputs."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen
from time import sleep
import gzip
import json
import numpy as np
from fourform_inputs import derive

def run():
    clean=Path('inputs/fourform')
    manifest=json.loads((clean/'sources.json').read_text())
    rows=manifest['sources']
    with TemporaryDirectory() as directory:
        raw=Path(directory)
        def fetch(item):
            key,r=item
            for attempt in range(3):
                try:
                    with urlopen(Request(r['url'],headers={'User-Agent':'GAL cosmology research archive check'}),timeout=80) as response:
                        b=response.read()
                    break
                except OSError:
                    if attempt==2: raise
                    sleep(attempt+1)
            h=sha256(b).hexdigest()
            dynamic=key.startswith(('ned-','sesame-')) or key=='sim'
            if not dynamic: assert h==r['sha256'],key
            (raw/key).write_bytes(b)
            return dict(key=key,original_hash_matches=h==r['sha256'],dynamic_catalogue=dynamic)
        checks=list(ThreadPoolExecutor(max_workers=4).map(fetch,sorted(rows.items())))
        new,c=derive(raw,rows)
        old=json.loads((clean/'measurements.json').read_text())
        assert new==old
        with gzip.open(clean/'sky-covariance.npy.gz','rb') as stream: saved=np.load(stream,allow_pickle=False)
        assert np.array_equal(c,saved)
        return dict(source_checks=checks,survey_revision=manifest['PantheonPlus_commit'],measured_rows_identical=True,
                    full_subcovariance_identical=True,selected_unique_supernovae=len(new['supernovae']),
                    parent_release_rows=new['release_size'],maser_directions_verified=len(new['masers']),
                    maximum_resolver_difference_deg=max(q['resolver_difference_deg'] for q in new['masers']))
if __name__=='__main__': print(json.dumps(run(),indent=2))
