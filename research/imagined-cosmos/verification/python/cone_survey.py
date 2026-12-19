"""Profile positive primordial covariances on native redshift and multipole windows."""
from pathlib import Path
import argparse,json
import numpy as np
from scipy.linalg import block_diag
from cone_opt import aggregate,whiten,solve,SCALE,hats,support
V=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_text())
class Survey:
    def __init__(self,model,res=2048):
        z=np.load(V/'inputs/cone-windows'/(model+'-'+str(res)+'.npz'));self.k=z['q'];self.K=z['coeff'];self.model=model
        self.info=read(V/'inputs/primordial-isw-bands.json')['bins'];self.keys=list(self.info)
        expected=[];C=[];y=[];mask=[];groups=[];types=[]
        for i,(name,row) in enumerate(self.info.items()):
            for typ in ['auto','cross']:
                band=row['groups'][typ];C.append(band['covariance']);y.extend(band['data'])
                expected += [f'{name}:{typ}:{j}' for j in range(len(band['data']))]
                groups.extend([i]*len(band['data']));types.extend([typ]*len(band['data']))
                mask.extend((np.array(band['last'])+.5)/z['chi'][i]<=.12*.7)
        assert list(z['names'])==expected
        self.y=np.array(y);self.cov=block_diag(*C);self.linear=np.array(mask);self.group=np.array(groups);self.auto=np.array(types)=='auto'
    def bias(self,template):
        b=[];err=[]
        for i in range(len(self.keys)):
            ix=(self.group==i)&self.auto&self.linear
            g=template[ix];C=self.cov[np.ix_(ix,ix)];y=self.y[ix];u=np.linalg.solve(C,g)
            if not len(g) or g@u<=0:raise ValueError(i)
            b2=max(1e-15,y@u/(g@u));b.append(np.sqrt(b2));err.append(1/np.sqrt(g@u))
        return np.array(b),np.array(err)
    def factors(self,b):
        return np.where(self.auto,b[self.group]**2,b[self.group])
    def assess(self,template):
        b,err=self.bias(template);pred=template*self.factors(b);cc={};ccm={};ac={}
        for i,name in enumerate(self.keys):
            for typ,out in [(self.auto,ac),(~self.auto,cc)]:
                ix=self.linear&(self.group==i)&typ
                d=self.y[ix]-pred[ix];C=self.cov[np.ix_(ix,ix)];out[name]=float(d@np.linalg.solve(C,d))
                if out is cc:
                    u=template[ix]*err[i]/(2*b[i]);ccm[name]=float(d@np.linalg.solve(C+np.outer(u,u),d))
        return dict(bias=b.tolist(),auto=sum(ac.values()),cross=sum(cc.values()),cross_with_bias=sum(ccm.values()),
            quasar12=cc['qso1'],quasar23=cc['qso2'],quasar12_with_bias=ccm['qso1'],slices=cc)
    def fit(self,n,target,gr=None,fixed=True,cap=65.,iterations=1):
        E=aggregate(self.K,self.k,n);base=self.K[:,0,:].sum(axis=1);b,_=self.bias(base);bias=b.copy()
        if target=='gr':
            g=gr.K[:,0,:].sum(axis=1);bg,_=gr.bias(g);y=g*gr.factors(bg)
        else:y=self.y
        idx=self.linear.copy()
        if target=='autos':idx &=self.auto
        if target=='quasars':idx &=(self.group==self.keys.index('qso1'))
        history=[]
        for nstep in range(iterations):
            fac=self.factors(bias);M,Y=whiten(self.cov[np.ix_(idx,idx)],(fac[:,None]*E)[idx],y[idx])
            x,cert=solve(M,Y,fixed,cap)
            mean=E@x
            history.append(dict(chi2=float(np.sum((M@x-Y)**2)),**cert))
            if nstep+1<iterations:
                if target=='gr':raise ValueError('Bias refitting the synthetic target requires its own calibration.')
                # Conditional joint block minimum in each bias holding the primordial state fixed.
                for i in range(len(bias)):
                    ia=self.linear&self.auto&(self.group==i);it=self.linear&(~self.auto)&(self.group==i)
                    g=mean[ia];t=mean[it];Ca=self.cov[np.ix_(ia,ia)];Ct=self.cov[np.ix_(it,it)]
                    G=g@np.linalg.solve(Ca,g);Q=g@np.linalg.solve(Ca,y[ia]);T=t@np.linalg.solve(Ct,t);U=t@np.linalg.solve(Ct,y[it])
                    roots=np.roots([2*G,0,T-2*Q,-U]);choices=[0.]+[float(q.real) for q in roots if q.real>0 and abs(q.imag)<1e-8]
                    bias[i]=min(choices,key=lambda b:G*b**4+(T-2*Q)*b*b-2*U*b)
        result=dict(state=x.reshape(n,3).tolist(),conditional=history,auto_calibrated=self.assess(mean),bias_fitted=bias.tolist())
        # Validate every positive knot spectrum in an independent contraction before scoring.
        node=hats(self.k,n)@x.reshape(n,3);recon=np.einsum('rtk,kt->r',self.K,node)
        np.testing.assert_allclose(recon,mean,rtol=1e-8,atol=2e-16)
        result['least_determinant']=float(np.min(node[:,0]*node[:,2]-node[:,1]**2))
        return result
def main():
    gr=Survey('gr');q={}
    for name in ('regular','bridge','cold'):
        s=Survey(name);q[name]={}
        for target in ('gr','data','autos','quasars'):
            for n in ([1,4,12,32,80] if target in ('gr','data') else [4,12]):
                for fixed in ([True,False] if target in ('gr','data') else [True]):
                    key=f'{target}-{n}-'+('calibrated' if fixed else 'free')
                    q[name][key]=s.fit(n,target,gr,fixed,65.,1)
        for n in (4,12):
            q[name][f'joint-{n}']=s.fit(n,'data',gr,True,65.,6)
        for cap in (5.,257.,None):
            q[name]['cap-'+str(cap)]=s.fit(12,'gr',gr,True,cap,1)
        print(name,[(k,round(q[name][k]['conditional'][-1]['upper'],5),round(q[name][k]['auto_calibrated']['quasar12'],3)) for k in ('gr-1-calibrated','gr-12-calibrated','gr-80-free','data-12-calibrated','joint-12')],flush=True)
    (V/'results/cone-survey.json').write_text(json.dumps(q,allow_nan=False,separators=(',',':'))+'\n')
if __name__=='__main__':main()
