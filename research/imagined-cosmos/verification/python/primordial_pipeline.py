"""Build pinned hi_class and regenerate all published temporal and observational products."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,hashlib,json,os,subprocess,sys,tarfile
from urllib.request import urlopen
BASE=Path(__file__).resolve().parent;V=BASE.parent
def execute(script,*args):
    subprocess.run([sys.executable,str(BASE/(script+'.py')),*map(str,args)],check=True)
def build(dest):
    pin=json.loads((V/'inputs/finite-solver.json').read_text());dest=dest.resolve();dest.parent.mkdir(exist_ok=True,parents=True)
    if dest.exists():raise ValueError('Choose a new build directory.')
    with TemporaryDirectory(dir=dest.parent) as name:
        stage=Path(name);url='https://codeload.github.com/hiclass-code/hi_class_public/tar.gz/'+pin['commit']
        with urlopen(url,timeout=90) as stream:b=stream.read()
        assert len(b)==pin['bytes'] and hashlib.sha256(b).hexdigest()==pin['sha256']
        pack=stage/'source.tar.gz';pack.write_bytes(b)
        with tarfile.open(pack) as tg:tg.extractall(stage,filter='data')
        src=next(p for p in stage.iterdir() if p.is_dir());src.rename(dest)
    for code in ['finite_hiclass','primordial_patch','primordial_export']:execute(code,dest)
    subprocess.run(['make','-j2','class','OPTFLAG=-O2'],cwd=dest,check=True)
def solve(vendor,scratch):
    vendor=vendor.resolve();scratch=scratch.resolve();scratch.mkdir(exist_ok=True,parents=True)
    execute('primordial_inputs')
    for m in ['regular','correlated','anticorrelated','external','zero','photon']:
        for s in [1.,.025]:execute('primordial_runs',vendor,scratch,m,'history',s)
    grid=V/'inputs/primordial-grids'
    core=['gr','regular','cold','external','correlated','anticorrelated','bridge']
    early=['regular-early','cold-early','external-early','correlated-early','anticorrelated-early','bridge-early']
    refined=['regular-earlier','correlated-earlier','anticorrelated-earlier']
    fine=['gr','regular-early','correlated-early']
    execute('primordial_grid',vendor,grid,*core,*early,*refined);execute('primordial_grid',vendor,grid,*fine,'--fine')
    for m in [*core,*early,*refined,*[q+'-fine' for q in fine]]:
        execute('primordial_project',m,4096)
        if m in core:execute('primordial_project',m,2048)
    for m in ['gr','regular','cold']:
        execute('primordial_runs',vendor,scratch,m,'survey','wisc')
        if m!='cold':execute('primordial_runs',vendor,scratch,m,'survey','wisc','--mesh','fine')
    for m in ['gr','regular-early']:
        for sample in ['qso','wisc']:execute('primordial_runs',vendor,scratch,m,'survey',sample,'--mesh','matched')
        for mesh in ['standard','fine']:execute('primordial_bessel',m,mesh)
    execute('primordial_archive','pack',scratch);execute('primordial_current',scratch/'modes')
    for code in ['primordial_micro','primordial_fit','primordial_controls','primordial_native']:execute(code)
    execute('primordial_replay',vendor)
if __name__=='__main__':
    for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[key]='1'
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='task',required=True)
    b=sub.add_parser('build');b.add_argument('vendor',type=Path)
    s=sub.add_parser('solve');s.add_argument('vendor',type=Path);s.add_argument('scratch',type=Path);o=p.parse_args()
    if o.task=='build':build(o.vendor)
    else:solve(o.vendor,o.scratch)
