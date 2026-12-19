"""Independently retrieve archived inputs and rebuild the numerical measurement table."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import json
from urllib.request import Request,urlopen
from rolling_inputs import build
if __name__=='__main__':
    sources=json.loads(Path('inputs/rolling-sources.json').read_text())
    with TemporaryDirectory() as cwd:
        p=Path(cwd);measurements=build(p,sources)
        assert measurements==json.loads(Path('inputs/rolling-measurements.json').read_text())
        hashes={k:sha256((p/k).read_bytes()).hexdigest() for k in sources}
    catalog={}
    for folder in ('rolling-pantheon','rolling-pantheon-full'):
        for name,rec in json.loads((Path('inputs')/folder/'provenance.json').read_text())['sources'].items():
            digest=sha256(urlopen(Request(rec['url'],headers={'User-Agent':'Imagined Cosmos verification'}),timeout=80).read()).hexdigest()
            assert digest==rec['sha256'];catalog[folder+'/'+name]=digest
    print(json.dumps(dict(inputs_identical=True,pantheon_source_readback=catalog,original_count=len(sources),fresh_sha256=hashes,
        same_source_bytes={k:v==sources[k]['sha256'] for k,v in hashes.items()},
        method='Fresh publisher or author-source retrieval, primary numerical rows parsed; journal PDF checksum verified. Cassini HTML shell may change, measured coefficient and its uncertainty must reproduce.'),indent=2))
