"""Read measured particle inputs from the primary authors and the prior cosmological comparator."""
from hashlib import sha256
from pathlib import Path
from urllib.request import Request,urlopen
from html import unescape
import json,re,sys

def get(url):
    with urlopen(Request(url,headers={'User-Agent':'GAL scientific reproduction'}),timeout=65) as reply:return reply.read()
def build(scale_path):
    fields={}
    for k,url,needle,DOI in [
       ('ATLAS','https://arxiv.org/abs/2308.04775v2','125.11','10.1103/PhysRevLett.131.251802'),
       ('MuLan','https://arxiv.org/abs/1211.0960','1.1663787','10.1103/PhysRevD.87.052003')]:
        html=unescape(get(url).decode())
        assert needle in html and DOI.lower() in html.lower()
        fields[k]=dict(url=url,doi=DOI,contains_measurement=needle)
    scale=scale_path.read_bytes()
    return dict(provenance=fields,mH_GeV=125.11,mH_sigma_GeV=.11,GF_GeVm2=1.1663787e-5,
                reduced_Planck_GeV=2.435e18,observed_density_eV4=json.loads(scale)['rho_eV4'],
                comparator_sha256=sha256(scale).hexdigest(),
                comparator_path='research/imagined-cosmos/verification/results/rolling-scales.json')
if __name__=='__main__':print(json.dumps(build(Path(sys.argv[1])),indent=2))
