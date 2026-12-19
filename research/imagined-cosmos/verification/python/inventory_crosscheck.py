"""Compile the authors' released fgas C++ evaluator and compare the likelihood on common data."""
import ctypes as ct
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json, os, subprocess
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
from horizon_inventory import source, Survey, Clusters, Masers, COEFF, E_D, LIGHT

def run():
    rng=np.random.default_rng(1145);data=source();cl=Clusters(data);sn=Survey();checks=[]
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        with ZipFile('inputs/inventory-fgas.zip') as archive:archive.extractall(root)
        src=root/'src';lib=root/'fgas.so'
        subprocess.run(['g++','-O2','-std=gnu++98','-shared','-fPIC',*[str(src/(s+'.cpp')) for s in ('ConfigFile','clusters','fgas','lensing','wrapper','xray')],'-o',str(lib)],check=True)
        try:
            api=ct.CDLL(str(lib))
        except OSError:
            # A read-only mapping from an anonymous file works on Linux workers with a noexec temp volume.
            with os.fdopen(os.memfd_create('fgas-author-library'),'w+b') as binary:
                binary.write(lib.read_bytes());binary.flush()
                api=ct.CDLL('/proc/self/fd/'+str(binary.fileno()))
        ptr=ct.c_void_p;arr=ct.POINTER(ct.c_double)
        defs={'newClWrapper':(ptr,[]),'freeClWrapper':(None,[ptr]),'ClWrapperInit':(ct.c_int,[ptr,ptr,ct.c_char_p]),
          'ClWrapperSetDataOptions':(None,[ptr,ct.c_int,ct.c_int]),'ClWrapperSetMassPivot':(None,[ptr,ct.c_double]),
          'ClWrapperLoadData':(ct.c_int,[ptr,ct.c_char_p]),'ClWrapperLoadParameters':(ct.c_int,[ptr,arr]),
          'ClWrapperGetRedshift':(ct.c_double,[ptr,ct.c_int,ct.c_int]),'ClWrapperNumClusters':(ct.c_int,[ptr]),
          'ClWrapperLnP':(ct.c_double,[ptr,arr])}
        for name,(rt,at) in defs.items():
            fn=getattr(api,name);fn.argtypes=at;fn.restype=rt
        W=api.newClWrapper();assert api.ClWrapperInit(W,None,b'')==1
        api.ClWrapperSetDataOptions(W,0,1);api.ClWrapperSetMassPivot(W,3e14)
        raw=(root/'data/fgas.dat').read_text().splitlines()
        selected=[line for line in raw[1:] if line.split() and line.split()[0] in cl.names]
        assert len(selected)==6
        dat=root/'lowz.dat';dat.write_text('6\n'+'\n'.join(selected)+'\n')
        assert api.ClWrapperLoadData(W,str(dat).encode())==1
        assert api.ClWrapperNumClusters(W)==6
        assert np.allclose(cl.z,[api.ClWrapperGetRedshift(W,0,i) for i in range(6)])
        def doubles(a):return np.ascontiguousarray(a,dtype=np.float64)
        for j in range(32):
            m,h,b=rng.uniform(.055,.66),rng.uniform(.60,.88),rng.uniform(.0201,.0245)
            c=[0,COEFF,.84,3.5][j%4]
            U,K,alpha,scat,U1,K1,ef,em=pars=rng.uniform([.68,.41,-.52,.015,-.05,-.05,.33,1.00],[.92,1.17,.52,.38,.05,.05,.48,1.13])
            p=doubles([U,U1,0.,0.,scat,ef,em,alpha,b/(h*h*m),cl.d['helium_mass_fraction'],-1.,-1.,-1.,1.,K,K1,.17,.96,-.09]+[0.]*12)
            assert api.ClWrapperLoadParameters(W,p.ctypes.data_as(arr))==1
            _,_,da,dl,rho=cl.components(m,h,b,c,pars)
            x=doubles(np.r_[da,dl,rho]);official=-2*api.ClWrapperLnP(W,x.ctypes.data_as(arr))
            own=cl.deviance(m,h,b,c,pars);checks.append(abs(own-official))
        api.freeClWrapper(W)
    assert max(checks)<2e-9,checks
    # An independent flat Lambda distance integral, and variable quadrature order in the maser velocity integral.
    z=sn.z;m=.296254;d=np.array([quad(lambda y:1/np.sqrt(m*(1+y)**3+1-m),0,t,epsabs=1e-12)[0] for t in z])
    ed=E_D(z,m,0)[1];dd=float(max(abs(d-ed)))
    assert dd<2e-8
    a=Masers(data,order=352);b=Masers(data,order=832)
    mas=[abs(a.deviance(m,h,c)-b.deviance(m,h,c)) for m,h,c in [(.27,.739,0),(.15,.749,COEFF),(.04,.741,COEFF)]]
    assert max(mas)<.0001,mas
    fit=json.loads(Path('results/inventory-fit.json').read_text())
    sf=[fit['fits'][n]['SN_only']['Omega_m'] for n in ('event','LCDM')]
    return dict(author_cpp_tests=len(checks),max_deviance_difference=max(checks),
         maser_max_quadrature_order_difference=max(mas),independent_distance_max_difference=dd,
         optimized_matter_fraction=sf,official_revision=json.loads(Path('inputs/inventory-sources.json').read_text())['cluster_repository']['revision'])
if __name__=='__main__':print(json.dumps(run(),indent=2))
