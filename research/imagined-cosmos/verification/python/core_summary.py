"""Collect matched-mass runs and uniform, flat, charge, mesh and gauge controls."""
import json
from core_initial import V,write,read
def main():
    rows={}
    for f in sorted((V/'inputs/core-runs').glob('*.json')):
        o=json.loads(f.read_bytes());rows[f.stem]={k:o[k] for k in ('width','mu','K','L','n','ai','extent','scheme','profile','edge','entropy','max_log_step','status','steps','bracket','initial','last','curvature_multiple','acoustic_radius_multiple')}
    assert len(rows)==108
    write('simulations',rows)
    for key,x in rows.items():
        q=x['last']
        assert x['initial']['initial_mass_label_relative']<2e-14
        if key.startswith('fine-') and '-1-' in key:
            print('CORE-EVENT',key,q['a'],q['ct'],q['rad'],q['rct'],q['worst_angular_state']['density_over_floor'])
if __name__=='__main__':main()
