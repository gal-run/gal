"""Build the series draft offline using the inherited template and fonts."""
from pathlib import Path
import runpy,subprocess,sys,tempfile,os

here=Path(__file__).resolve().parent
tpl=runpy.run_path(str(here.parents[1]/'agent-configuration/papers/full.py'))
name='GAL-Software-Delivery-010-0.1.0'
dest=Path(sys.argv[1]).resolve()
tex='\n'.join([tpl['HEAD'].replace('10pt,openany','10pt'),r'\newcommand{\galmark}{'+tpl['mark']()+'}',(here/'paper.tex').read_text(),r'\end{document}'])
with tempfile.TemporaryDirectory() as folder:
    src=Path(folder)/(name+'.tex')
    src.write_text(tex)
    subprocess.run(['tectonic','-X','compile','--untrusted','--only-cached','--keep-logs',src.name],
                   cwd=folder,check=True,env=dict(os.environ,SOURCE_DATE_EPOCH='1798761600',TZ='UTC'))
    log=src.with_suffix('.log').read_text()
    for ext in ('.tex','.log','.pdf'):
        (dest/(name+ext)).write_bytes(src.with_suffix(ext).read_bytes())
    if any(x in log for x in ['Overfull','Missing character:', 'undefined references']):
        raise RuntimeError('Inspect the TeX log')
