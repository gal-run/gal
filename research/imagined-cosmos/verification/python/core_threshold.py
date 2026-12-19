"""Bracket present-epoch termination of the original sheet in a one-parameter family."""
from pathlib import Path
from core_initial import read,write,witness
from core_sphere import Core
import argparse
def bracket(e,size,n,scheme,ai,dt,edge=1.):
    cal=witness(e);ref=read('collapse-environment.json')['models']['cold' if e<1e-6 else 'bridge'][1]['scalar']['chiH']
    def trial(amp):
        o=Core(n,size*ref,e,cal['mu'],amp*cal['curvature_over_Hstar2'],ai,4.,scheme,'core',edge,0.,dt).run(1.)
        z=o['last'];assert o['status'] in ('sheet','angular','radial','end'),o['status']
        return dict(multiple=amp,status=o['status'],a=z['a'],ct=z['ct'],rad=z['rad'],sheet=z['t'],radius=z['rmin_t'] if o['status']=='sheet' else z['rct'],angular=z['worst_angular_state'],H=z['max_Hsub'],M=z['max_M'],Mscale=z['max_Mscale'])
    lo,hi=(80.,320.) if e<1e-6 else (1.,5.)
    tip=trial(lo);event=trial(hi);assert tip['status']=='end' and event['status']!='end'
    for _ in range(13):
        a=(lo+hi)/2;z=trial(a)
        if z['status']=='end':lo=a;tip=z
        else:hi=a;event=z
    return dict(width=e,size=size,n=n,scheme=scheme,ai=ai,dt=dt,edge=edge,interval=[lo,hi],last_regular=tip,first_obstructed=event)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('tag');a=p.parse_args();opts={'base':[(n,'constrained',.01,.006) for n in (96,256)],'recheck':[(384,'free',.004,.003)],'shape':[(192,'constrained',.02,.004)]}
    rows=[]
    for e in (2e-8,.002):
        for size in ((.5,1.,2.) if a.tag!='shape' else (1.,)):
            for n,scheme,ai,dt in opts[a.tag]:
                for edge in ((.7,1.35) if a.tag=='shape' else (1.,)):
                    o=bracket(e,size,n,scheme,ai,dt,edge);rows.append(o)
                    print('BRACKET',e,size,n,scheme,edge,o['interval'],o['first_obstructed']['status'],flush=True)
    write('threshold-'+a.tag,rows)
