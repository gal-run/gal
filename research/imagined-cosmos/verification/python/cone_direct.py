"""Check a fitted nonconstant covariance by evolving its two Cholesky columns in CLASS."""
import argparse,json,os,tempfile
from pathlib import Path
import numpy as np
import cone_cmb
from cone_opt import nodes
from cone_sky import V,archive,operator,native,remap,Observations,L,OBS
HEADER=r'''
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
/* Scalar-only verification runs. Each ODE thread initializes its own read-only knot table. */
static inline double cosmos_initial_component(double k, int field) {
    const char *file=getenv("COSMOS_INITIAL_COVARIANCE");
    if (!file) return field==0 ? 1.0 : 0.0;
    static __thread int count=0;
    static __thread double table[256][4];
    if (!count) {
        FILE *fp=fopen(file,"r");if (!fp) abort();
        while(count<256 && fscanf(fp,"%lf %lf %lf %lf",&table[count][0],&table[count][1],&table[count][2],&table[count][3])==4){
            if(!(table[count][0]>0.) || (count && table[count][0]<=table[count-1][0])) abort();
            count++;
        }
        if(!count || !feof(fp)) abort();fclose(fp);
    }
    int lo=0,hi=count-1;
    while(hi-lo>1){int mid=(lo+hi)/2;if(k<table[mid][0]) hi=mid;else lo=mid;}
    double f=count==1 ? 0.:fmin(1.,fmax(0.,log(k/table[lo][0])/log(table[hi][0]/table[lo][0])));
    double a=(1-f)*table[lo][1]+f*table[hi][1],b=(1-f)*table[lo][2]+f*table[hi][2],c=(1-f)*table[lo][3]+f*table[hi][3];
    const char *col=getenv("COSMOS_INITIAL_COLUMN");if(!col || (col[0]!='0' && col[0]!='1')) abort();
    double r=sqrt(fmax(0.,a)),s=r>0.?b/r:0.;
    double v=sqrt(fmax(0.,c-s*s));
    return (field==0?r:s+(col[0]=='0'?v:-v))/sqrt(2.);
}
'''
ADD=r'''
    /* Add independent mode covariances at native multipoles BEFORE nonlinear lens remapping. */
    const char *load_cov=getenv("COSMOS_ADD_HARMONICS"), *save_cov=getenv("COSMOS_SAVE_HARMONICS");
    if(load_cov || save_cov){
      class_test(phr->ic_ic_size[index_md]!=1,phr->error_message,"Expected one independent column at a time");
      int nl=phr->l_size[index_md],nc=phr->ct_size;
      if(load_cov){
        FILE *f=fopen(load_cov,"rb");class_test(!f,phr->error_message,"Missing first harmonic column");
        int dims[2];class_test(fread(dims,sizeof(int),2,f)!=2 || dims[0]!=nl || dims[1]!=nc,phr->error_message,"Harmonic dimensions differ");
        for(int i=0;i<nl;i++){
          double ell;class_test(fread(&ell,sizeof(double),1,f)!=1 || ell!=phr->l[i],phr->error_message,"Harmonic multipoles differ");
          for(int j=0;j<nc;j++){double x;class_test(fread(&x,sizeof(double),1,f)!=1,phr->error_message,"Incomplete harmonic column");phr->cl[index_md][i*nc+j]+=x;}
        }
        class_test(fgetc(f)!=EOF || fclose(f),phr->error_message,"Invalid end of harmonic input");
      }
      if(save_cov){
        FILE *f=fopen(save_cov,"wb");class_test(!f,phr->error_message,"Cannot store first harmonic column");
        int dims[2]={nl,nc};class_test(fwrite(dims,sizeof(int),2,f)!=2,phr->error_message,"Harmonic header write");
        for(int i=0;i<nl;i++){
          class_test(fwrite(phr->l+i,sizeof(double),1,f)!=1 || fwrite(phr->cl[index_md]+i*nc,sizeof(double),nc,f)!=(size_t)nc,phr->error_message,"Short harmonic write");
        }
        class_test(fclose(f),phr->error_message,"Cannot close harmonics");
      }
    }
'''
def modify(p,old,new):
    s=p.read_text()
    if new in s:return
    assert s.count(old)==1,(p,old);p.write_text(s.replace(old,new))
def patch(vendor):
    h=vendor/'include/perturbations.h';tag='#include "thermodynamics.h"'
    modify(h,tag,tag+'\n'+HEADER)
    p=vendor/'source/perturbations.c';s=p.read_text()
    if 'cosmos_initial_component(k,0)' not in s:
        i=s.index('      /* photon density */',s.index('         set to ppr->curvature_ini at leading order.'))
        j=s.index('    /** - --> (b.2.) Cold dark matter Isocurvature',i)
        piece=s[i:j].replace('ppr->curvature_ini','cosmos_curvature')
        p.write_text(s[:i]+'      const double cosmos_curvature=ppr->curvature_ini*cosmos_initial_component(k,0);\n'+piece+s[j:])
    p=vendor/'gravity_smg/perturbations_smg.c';tag='ppt->primordial_charge_entropy_smg*ppr->curvature_ini+ppt->standalone_charge_smg;'
    modify(p,tag,'ppt->primordial_charge_entropy_smg*ppr->curvature_ini*cosmos_initial_component(k,0)+ppt->standalone_charge_smg+cosmos_initial_component(k,1);')
    p=vendor/'source/harmonic.c';tag='    class_call(array_spline_table_lines(phr->l,'
    modify(p,tag,ADD+'\n'+tag)
def run(vendor,model,key):
    s=json.loads((V/'results'/('cone-sky-'+model+'.json')).read_text())[key]
    state=np.array(s['state'])
    name=model+'-'+key
    evolve_columns(vendor,model,state,V/'inputs/cone-direct',name)
    return evaluate(name,model)

def evolve_columns(vendor,model,state,dest,name,extra=None):
    dest.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        tmp=Path(tmp).resolve();kn=tmp/'knots';np.savetxt(kn,np.column_stack((nodes(len(state)),state)),fmt='%.17g')
        os.environ['COSMOS_INITIAL_COVARIANCE']=str(kn);binary=tmp/'native.bin'
        original=cone_cmb.config
        def direct_config(root,name):
            settings=original(root,model);settings.update(extra or {});settings['evolver']=0
            return settings
        cone_cmb.config=direct_config
        for col in (0,1):
            os.environ['COSMOS_INITIAL_COLUMN']=str(col)
            if col==0:os.environ['COSMOS_SAVE_HARMONICS']=str(binary)
            else:
                del os.environ['COSMOS_SAVE_HARMONICS']
                os.environ['COSMOS_ADD_HARMONICS']=str(binary)
            cone_cmb.generate(vendor,tmp,'column'+str(col))
        z=np.load(tmp/'column1.npz')
        np.savez_compressed(dest/(name+'.npz'),knots=nodes(len(state)),state=state,unlensed=z['unlensed'],lensed=z['lensed'])
        os.environ.pop('COSMOS_ADD_HARMONICS');os.environ.pop('COSMOS_INITIAL_COLUMN');os.environ.pop('COSMOS_INITIAL_COVARIANCE')
    cone_cmb.config=original
def evaluate(name,model):
    z=np.load(V/'inputs/cone-direct'/(name+'.npz'));st=z['state'];o=Observations();A=operator(model,len(st))@st.ravel()
    d0=native(z,'unlensed')[:L+1];d1=native(z,'lensed')[:OBS+1];p=remap(A);est=o.evaluate(p);ref=o.evaluate(d1)
    diff=o.white(o.band(p-d1))
    out=dict(native=ref,operator=est,primary_band_distance=float(np.linalg.norm(diff)),worst_primary_band_sigma=float(max(abs(o.band(p-d1))/np.sqrt(np.diag(o.z['primary_cov'])))),
        unlensed_distance=float(np.linalg.norm(o.white(o.band(A-d0)))),native_remap_distance=float(np.linalg.norm(o.white(o.band(remap(d0)-d1)))),
        lens_relative_max=float(max(abs(np.array(ref['lens_band'])-est['lens_band'])/np.sqrt(np.diag(o.z['lens_cov'])))))
    print('DIRECT',name,*(round(out[k],5) for k in ('primary_band_distance','worst_primary_band_sigma','unlensed_distance','native_remap_distance','lens_relative_max')),round(ref['primary'],3),round(ref['lens'],3),flush=True)
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action');p.add_argument('vendor',type=Path);p.add_argument('pairs',nargs='*');a=p.parse_args()
    if a.action=='patch':patch(a.vendor)
    else:
        out={}
        for pair in a.pairs:
            model,key=pair.split(':');out[model+'-'+key]=run(a.vendor,model,key)
        (V/'results/cone-direct.json').write_text(json.dumps(out,separators=(',',':'),allow_nan=False)+'\n')
