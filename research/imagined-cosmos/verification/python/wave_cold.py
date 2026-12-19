"""Test the fixed finite-band cold limit and its vacuum range with independent scalar starts."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse,json,math,os,re,subprocess,tempfile
import numpy as np
from scipy.integrate import solve_ivp
from wave_boltzmann import configuration,REDS
from wave_likelihood import galaxy,cmb
V=Path(__file__).resolve().parents[1]
EPS=(.02,.002,.0002,.000002,.00000002)
def dust(eps,k):
    def ode(n,y):
        a=math.exp(n);g=(3/7)*a**-3;h=math.sqrt(1+g);eta=-1.5*g/h**2
        E=h*math.sqrt(.7);R=2.1*g/h**2;S=2*eta+R
        Z=(.15*(h+1)-eps/(h+1))/h;B=2*Z
        inv=eps/(3*Z*Z*(g+2*eps));k2=(k/(a*E))**2;P,v,ent,D=y
        w=inv*(k2*(2*P-B*(v+ent))+R*D-1.5*B*R*ent);vprime=eta*v-P
        return [vprime+(B*w+S*ent)/2,vprime,eta*ent+w,k2*v+1.5*(B*w+S*ent)]
    start=-18.;a=np.exp(start);g=(3/7)*a**-3;ic=[.6,-.4,0.,-.4*(k/(a*np.sqrt(.7*(1+g))))**2]
    t=-math.log1p(.555);ans=solve_ivp(ode,(start,t),ic,method='DOP853',rtol=2e-10,atol=5e-13)
    if not ans.success:raise ValueError(ans.message)
    return ans.y[:,-1]
def main(vendor,runs,reference_only=False):
    pl=json.loads((V/'inputs/finite-plik-tt.json').read_text());raw=np.load(V/'results/finite-native.npz')
    meta=json.loads(str(raw['metadata']));cols=meta['columns'];refs={}
    def one(case):
        mode,eps=case;tag='gr' if mode=='gr' else mode+'-eps-'+format(eps,'.0e')
        folder=runs/'matched-reference' if mode=='gr' else runs
        folder.mkdir(exist_ok=True);root=folder/tag;cfg=configuration(root,mode,tight=True)
        if mode!='gr':cfg['parameters_smg']='0,0,0,0,1,0.30,'+repr(.30-eps/2)
        cfg.update({'perturbations_sampling_stepsize':.0125,'tol_perturbations_integration':1e-6,'background_Nloga':16000,
                    'k_step_sub':.025,'k_step_super':.001,'k_per_decade_for_pk':24})
        f=folder/(tag+'.ini');f.write_text('\n'.join(str(k)+' = '+str(v) for k,v in cfg.items())+'\n')
        log=folder/(tag+'.log')
        with log.open('w') as l:p=subprocess.run(['stdbuf','-oL','-eL',str(vendor/'class'),str(f)],cwd=vendor,stdout=l,stderr=subprocess.STDOUT,
                                                  env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
        cfg['root']='<output>_'
        if p.returncode:
            print('COLD-SOLVER',tag,'exit',p.returncode,log.read_text()[-280:],flush=True)
            return tag,dict(epsilon=eps,mode=mode,config=cfg,solver_ok=False,returncode=p.returncode,error=log.read_text()[-1600:]),{}
        q={};pref=tag+'__';q[pref+'cl_lensed']=np.loadtxt(folder/(pref+'cl_lensed.dat'));q[pref+'cl']=np.loadtxt(folder/(pref+'cl.dat'))
        bg=np.loadtxt(folder/(pref+'background.dat'))[::-1]
        q[pref+'bg']=np.column_stack([REDS,*[np.interp(REDS,bg[:,0],bg[:,j]) for j in (3,4,7)]])
        # Include all native scalar fields needed to reproduce the reported window score.
        for p in folder.glob(pref+'z*_tk.dat'):
            with p.open() as st:
                z=float(st.readline().split('z=')[-1])
                if z not in [.22,.41,.60,.78]:continue
                for line in st:
                    if not line.startswith('#'):break
                    last=line
            keys=re.findall(r'\d+:(\S+)',last);ix=REDS.index(z);stem=pref+str(ix)
            q[stem+'_tk']=np.loadtxt(p)[:,[keys.index(c) for c in cols]]
            q[stem+'_pk']=np.loadtxt(p.with_name(p.name.replace('_tk','_pk')))
        cl=cmb(q,tag,pl);wig=galaxy(q,meta,tag,.1)
        ob=dict(epsilon=eps,mode=mode,config=cfg,solver_ok=True,endpoint_width=2*eps,
                wigglez=wig['chi2'],planck=cl['cl_lensed'].get('chi2'),cmb_shape=cl['cl_lensed']['bandpower'],nonpositive=cl['cl_lensed']['nonpositive_ell'])
        print('COLD',tag,ob['wigglez'],ob['planck'],flush=True)
        return tag,ob,q
    _,reference,gr_native=one(('gr',0.))
    assert reference['solver_ok']
    if reference_only:
        cold=V/'results/finite-cold.json';r=json.loads(cold.read_text());r['matched_gr']=reference
        with np.load(V/'results/finite-cold-native.npz') as old:products={key:old[key] for key in old.files}
        np.savez_compressed(V/'results/finite-cold-native.npz',**(products|gr_native))
        cold.write_text(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n');return
    cases=[(m,e) for e in EPS for m in ('zero','ext_field_attr')]
    answer=[one(case) for case in cases]
    products={k:a for _,_,data in answer for k,a in data.items()};np.savez_compressed(V/'results/finite-cold-native.npz',**(products|gr_native))
    samples=[]
    for k in (30.,100.,300.):
        gr=dust(0.,k)
        for ep in [0.1,*EPS,2e-10]:
            x=dust(ep,k);samples.append(dict(k=k,epsilon=ep,phi_frac=float(x[0]/gr[0]-1),
                velocity_frac=float(x[1]/gr[1]-1),density_frac=float(x[3]/gr[3]-1)))
    r=dict(samples=dict((key,row) for key,row,_ in answer),matched_gr=reference,dust=samples,positive_side='epsilon = -C; downshift to action endpoint = 2 epsilon times reference vacuum density')
    (V/'results/finite-cold.json').write_text(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
    print('DUST-LIMIT',samples[-1])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('vendor',type=Path);p.add_argument('runs',type=Path);p.add_argument('--reference-only',action='store_true');a=p.parse_args();main(a.vendor,a.runs,a.reference_only)
