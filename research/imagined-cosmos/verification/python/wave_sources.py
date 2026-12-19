"""Source and convergence controls for temperature anisotropy, using the same likelihood."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse,json,os,subprocess
import numpy as np
from wave_boltzmann import configuration
from wave_likelihood import cmb
V=Path(__file__).resolve().parents[1]
def main(vendor,runs,out):
    cases=[(g,typ) for g in ('gr','zero','ext_field_attr') for typ in ('refined','earlier-mesh','early-start','no-late-isw')]
    cases.append(('gr','planck-reference'))
    plik=json.loads((V/'inputs/finite-plik-tt.json').read_text())
    def one(case):
        g,typ=case;name=g+'-'+typ;prefix=runs/name
        c=configuration(prefix,g,tight=True)
        c.update({'output':'tCl,pCl,lCl','write background':'no','write thermodynamics':'no',
            'perturbations_sampling_stepsize':.0125,'tol_perturbations_integration':1e-6,'background_Nloga':16000,
            'k_step_sub':.025,'k_step_super':.001,'k_per_decade_for_pk':24})
        if typ=='early-start':c.update({'start_small_k_at_tau_c_over_tau_h':.000375,'start_large_k_at_tau_h_over_tau_k':.0175})
        if typ=='earlier-mesh':
            c.update({'perturbations_sampling_stepsize':.00625,'k_step_sub':.0125,'k_step_super':.0005,
                      'tol_perturbations_integration':3e-7,'background_Nloga':24000,'l_max_scalars':1400})
        if typ=='no-late-isw':c.update({'temperature_contributions':'tsw,eisw,dop,pol','early_late_isw_redshift':30})
        if typ=='planck-reference':
            for par in ('Omega_b','Omega_cdm','h'):c.pop(par)
            c.update(H0=67.32117,omega_b=.0223828,omega_cdm=.1201075,N_ur=2.046,N_ncdm=1,m_ncdm=.06,T_ncdm=.7137658555036082,
                     YHe=.2454006,tau_reio=.05430842,n_s=.9660499,A_s=2.100549e-9)
        p=runs/(name+'.ini');p.write_text('\n'.join(str(k)+' = '+str(v) for k,v in c.items())+'\n')
        log=runs/(name+'.log')
        with log.open('w') as f:
            pr=subprocess.run([str(vendor/'class'),str(p)],cwd=vendor,env=dict(os.environ,OMP_NUM_THREADS='1'),stdout=f,stderr=subprocess.STDOUT)
        if pr.returncode:raise ValueError(name+' '+log.read_text()[-1700:])
        arrays={name+'__'+key:np.loadtxt(runs/(name+'__'+key+'.dat')) for key in ('cl','cl_lensed')}
        likelihood=cmb(arrays,name,plik);c['root']='<output>_'
        print('SOURCE',name,likelihood['cl_lensed'].get('chi2'),likelihood['cl_lensed']['nonpositive_ell'],flush=True)
        return name,(dict(config=c,planck=likelihood),arrays)
    with ThreadPoolExecutor(max_workers=2) as pool:rows=dict(pool.map(one,cases))
    total={k:a for row,arr in rows.values() for k,a in arr.items()}
    np.savez_compressed(out/'finite-source-cl.npz',**total)
    (out/'finite-sources.json').write_text(json.dumps({k:v[0] for k,v in rows.items()},sort_keys=True,separators=(',',':'))+'\n')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('vendor',type=Path);ap.add_argument('output',type=Path);a=ap.parse_args()
    main(a.vendor,a.output,V/'results')
