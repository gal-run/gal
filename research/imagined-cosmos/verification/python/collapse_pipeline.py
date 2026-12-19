"""Reproduce the signed-clock equations and principal-cone tests from the two pinned parent cosmologies."""
from pathlib import Path
import argparse,os,subprocess,sys
V=Path(__file__).resolve().parents[1]
def run():
    os.environ['OPENBLAS_NUM_THREADS']=os.environ['OMP_NUM_THREADS']='1'
    for unit in ('background','return','onset','harmonics','environment','family','scale','ensemble','checks','archive','replay'):
        subprocess.run([sys.executable,str(V/'python'/('collapse_'+unit+'.py'))],check=True)
    proof=V/'lean/CollapseChart.lean';out=V/'results/collapse-chart-lean-audit.txt'
    cmd=['lake','env','lean',proof.name]
    first=subprocess.check_output(cmd,cwd=proof.parent);second=subprocess.check_output(cmd,cwd=proof.parent)
    if first!=second:raise RuntimeError('Lean audit changed on repeat')
    out.write_bytes(first);subprocess.run([sys.executable,str(V/'python/collapse_verify.py')],check=True)
if __name__=='__main__':run()
