"""Check peer-reviewed primary-source metadata and the original measurements used here."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
from tensor_sources import verify

v=Path(__file__).resolve().parents[1]
registry=json.loads((v/'inputs/aperture-inputs.json').read_text())
specs={k:None for k in registry['journal_dois']}
specs['10.1126/science.aao2469']=([registry['e325_original_pdf']],['figure4:','0.57','371','tables1:'])
specs['10.1093/mnras/stt1141']=(['https://durham-repository.worktribe.com/OutputFile/1434730','https://arxiv.org/pdf/1306.4983'],['288','1.50','s0740'])
with ThreadPoolExecutor(max_workers=4) as pool:
    papers=list(pool.map(verify,specs.items()))
assert any(p.get('sha256')==registry['e325_sha256'] for p in papers)
Path(sys.argv[1]).write_text(json.dumps(dict(papers=papers),indent=2)+'\n')
