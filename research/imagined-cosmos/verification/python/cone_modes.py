"""Generate pure curvature and independent pure Noether-charge transfers in the pinned solver."""
from pathlib import Path
import argparse,os
import primordial_grid as grid
from primordial_runs import conf as previous
V=Path(__file__).resolve().parents[1]
def patch(vendor):
    src=vendor/'gravity_smg';p=vendor/'include/perturbations.h'
    def insert(path,old,new):
        s=path.read_text()
        if new in s:return
        assert s.count(old)==1,old
        path.write_text(s.replace(old,new))
    insert(p,'double primordial_charge_entropy_smg;','double primordial_charge_entropy_smg;\n  double standalone_charge_smg;')
    expr='    class_read_double("primordial_charge_entropy_smg",ppt->primordial_charge_entropy_smg);'
    insert(src/'input_smg.c',expr,expr+'\n    class_read_double("standalone_charge_smg",ppt->standalone_charge_smg);')
    init='  ppt->primordial_charge_entropy_smg=0.;'
    insert(src/'input_smg.c',init,init+'\n  ppt->standalone_charge_smg=0.;')
    insert(src/'perturbations_smg.c','const double charge=ppt->primordial_charge_entropy_smg*ppr->curvature_ini;',
        'const double charge=ppt->primordial_charge_entropy_smg*ppr->curvature_ini+ppt->standalone_charge_smg;')
def config(root,name):
    base={'pure':'regular','bridgepure':'bridge','coldpure':'cold','quarter':'regular','bridgequarter':'bridge','coldquarter':'cold'}.get(name,name)
    c=previous(root,base)
    if name.endswith('pure'):
        c.update({'curvature_ini':0,'standalone_charge_smg':1,'primordial_charge_entropy_smg':0})
    if name.endswith('quarter'):c.update({'standalone_charge_smg':.25,'primordial_charge_entropy_smg':0})
    if name in ('coldpure','coldquarter'):c['evolver']=0
    return c
def generate(vendor,names,fine):
    grid.conf=config
    for name in names:grid.generate(vendor,V/'inputs/cone-grids',name,fine)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['patch','grid']);p.add_argument('vendor',type=Path)
    p.add_argument('model',nargs='*');p.add_argument('--fine',action='store_true');o=p.parse_args()
    if o.action=='patch':patch(o.vendor)
    else:generate(o.vendor,o.model,o.fine)
