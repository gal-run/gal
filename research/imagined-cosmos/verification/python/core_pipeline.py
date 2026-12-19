"""Reproduce all archived cases and projections from the research tree's pinned inputs."""
import json,subprocess,sys
from pathlib import Path
from core_sphere import run
from core_initial import V
def archived(case,*args,legacy=False,**kwargs):
    o=run(case,*args,**kwargs)
    if legacy:
        # The first set predates the additional local-tensor fields. Restore the released on-disk schema.
        for row in [o['last'],*o['records']]:
            for name in ('worst_angular_state','worst_radial_state','sheet_state'):row.pop(name,None)
        (V/'inputs/core-runs'/(case+'.json')).write_text(json.dumps(o,allow_nan=False,separators=(',',':'))+'\n')
def main():
    for e in (2e-8,.002):
        for p in ('uniform','flat','core'):archived(f'pilot-{e:g}-{p}',e,1.,96,profile=p,legacy=True)
        for size in (.5,1.,2.,4.):
            for scheme,prefix in [('constrained','mesh'),('free','free')]:
                for n in (128,256,512):archived(f'{prefix}-{e:g}-{size:g}-{n}',e,size,n,scheme=scheme,dt=.004,legacy=True)
                archived(f'fine-{e:g}-{size:g}-{scheme}',e,size,1024,scheme=scheme,dt=.002)
        for a in (.02,.004):archived(f'start-{e:g}-{a:g}',e,1,256,ai=a,dt=.004,legacy=True)
        archived(f'domain-{e:g}',e,1,384,extent=6.,dt=.004,legacy=True)
        for p in ('uniform','flat'):archived(f'control-{e:g}-{p}',e,1,128,profile=p,dt=.002,legacy=True)
        for edge in (.5,2.):archived(f'edge-{e:g}-{edge:g}',e,1,320,extent=5.,edge=edge,dt=.004,legacy=True)
        for size in (.5,1.,2.):
            for amp in ([25.,80.,160.,320.] if e<1e-6 else [1.,2.,4.,8.]):
                archived(f'past-{e:g}-{size:g}-{amp:g}',e,size,192,gamma_scale=amp,end=1.,dt=.004)
    for script in ['core_archive','core_summary','core_replay','core_threshold base','core_threshold recheck','core_threshold shape','core_statistics','core_sky','core_lightcone','core_dust','core_optics','core_halo','core_nullcontrol','core_frame','core_sample','core_catalog','core_verify']:
        name,*args=script.split()
        subprocess.run([sys.executable,str(V/'python'/(name+'.py')),*args],check=True)
if __name__=='__main__':main()
