"""Predict the preselected Pantheon contrast with independent matter and expansion measurements."""
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.special import ndtr, ndtri, roots_hermitenorm, logsumexp
from scipy.stats import qmc, norm
from horizon_inventory import Survey, Clusters, Masers, source, E_D, COEFF, LIGHT

def quant(values,weights,probs=(.025,.5,.975)):
    order=np.argsort(values);v=values[order];w=weights[order]
    return np.interp(probs,(np.cumsum(w)-w/2)/sum(w),v).tolist()

def summary(m,t,w,sn):
    w=w/w.sum()
    p=float(w@ndtr((t-sn.measured)/sn.sigma))
    return dict(mean_matter=float(w@m),matter_interval=quant(m,w),contrast_mean=float(w@t),
        predicted_contrast_interval=quant(t,w),tail=p,equivalent_sigma=float(norm.isf(p)),
        rejects_at_frozen_tail=bool(p<.00135))

def compressed(data,sn,interp,n=21):
    x,w=roots_hermitenorm(n);w/=np.sqrt(2*np.pi)
    B,H,Q=np.meshgrid(.02233+.00036*x,.739+.030*x,.096+.013*x,indexing='ij')
    W=np.einsum('i,j,k->ijk',w,w,w)
    valid=(Q>0)&(H>0);m=B[valid]/(Q[valid]*np.sqrt(H[valid]));keep=(m>0)&(m<1)
    m=m[keep];weights=W[valid][keep]
    d=summary(m,interp(m),weights,sn)
    d['prior_physical_mass']=float(sum(weights))
    return d

def normal_proposal(u,lo,hi,mean,sd,weight):
    left=ndtr((lo-mean)/sd);right=ndtr((hi-mean)/sd)
    in_normal=u<weight
    prob=np.clip(left+np.minimum(u/weight,1)*(right-left),1e-14,1-1e-14)
    x=np.where(in_normal,mean+sd*ndtri(prob),lo+(hi-lo)*(u-weight)/(1-weight))
    normal=np.exp(-.5*((x-mean)/sd)**2)/(sd*np.sqrt(2*np.pi)*(right-left))
    return x,np.log((hi-lo)*weight*normal+1-weight)

def raw(sn,interp,c,cl,data,seed,power=18):
    """Sobol prior integration of raw fgas with geometric maser profile and BBN.
    Use a uniform total matter prior and published flat nuisance intervals. Tabulate the
    six-maser likelihood in two dimensions and verify it by independent direct evaluations."""
    from scipy.interpolate import RectBivariateSpline
    ma=Masers(data,order=544)
    mg=np.linspace(.025,.85,24);hg=np.linspace(.55,.94,97)
    ms=RectBivariateSpline(mg,hg,[[ma.deviance(m,h,c) for h in hg] for m in mg])
    verify=[abs(float(ms.ev(m,h))-ma.deviance(m,h,c)) for m,h in ((.263,.771),(.432,.656),(.09,.82),(.56,.73))]
    assert max(verify)<.0002,verify
    z=cl.z;mm=np.linspace(.025,.85,73)
    dc=PchipInterpolator(mm,np.array([np.stack(E_D(z,m,c),axis=-1) for m in mm]),axis=0)
    draws=qmc.Sobol(11,scramble=True,seed=seed).random_base2(power)
    store=[]
    for X in np.array_split(draws,32):
        # Truncated nuisance normals: the excluded probabilities are negligible at these limits.
        h,ph=normal_proposal(X[:,1],.55,.94,.736,.037,.90)
        b=.02233+.00036*ndtri(X[:,2]);U=.71+.16*X[:,3];K=.93+.11*ndtri(X[:,4])
        alpha,pa=normal_proposal(X[:,5],-1.,1.,.055,.105,.90)
        scale=.057;weight=.90;zmax=-np.expm1(-.5/scale)
        scat=np.where(X[:,6]<weight,-scale*np.log1p(-np.minimum(X[:,6]/weight,1)*zmax),.5*(X[:,6]-weight)/(1-weight))
        ps=np.log(.5*weight*np.exp(-scat/scale)/(scale*zmax)+1-weight)
        U1=.1*X[:,7]-.05;K1=.1*X[:,8]-.05
        ef=.390+.024*ndtri(X[:,9]);em=1.065+.016*ndtri(X[:,10])
        center=.272*(U/.79)*(K/.93)*(b/.02233)*np.sqrt(.739/h)
        m,pm=normal_proposal(X[:,0],.025,.85,center,.026,.92)
        col=lambda a:a[:,None];ev=dc(m);E=ev[:,:,0];line=ev[:,:,1]
        da=line*LIGHT/(100*col(h)*(1+z));dl=da*(1+z)**2
        rho=3*(100*col(h)*E)**2/(8*np.pi*4.30091e-9)
        mp=8.4089e-58;gp=5.340e43*mp*cl.mu
        mt=gp/(cl.rpp*da)
        mgas=(1+z)/(2e7*np.sqrt((3.0857e24)**5*np.pi*cl.ne*(cl.rpp*da)**3)*cl.nt*cl.mu*mp*dl)
        r2=da**2*gp*rho/(cl.da0**2*cl.rc0)
        f=np.maximum(col(U*b/(h*h*m))*(1+z*col(U1))*r2**(col(ef)/2),.001)
        pred=f*col(K)*(1+z*col(K1))*mgas/mt*(cl.mass/(mt*3e14*r2**(col(em)/2)))**col(alpha)
        var=col(scat)**2+cl.eg**2+(col(alpha)*cl.em)**2-2*col(alpha)*cl.corr*cl.eg*cl.em
        dev=np.sum(np.log(pred/cl.gas)**2/var+np.log(var),axis=1)
        lp=-.5*(dev+ms.ev(m,h))-pm-ph-pa-ps;lp[m<b/h**2]=-np.inf
        store.append((m,lp))
    m,lp=np.concatenate(store,axis=1);w=np.exp(lp-logsumexp(lp))
    ret=summary(m,interp(m),w,sn);ret['effective_samples']=float(1/sum(w*w))
    ret['samples']=len(m);ret['interpolation_max_deviance_error']=max(verify)
    assert ret["effective_samples"]>2000
    return ret

def run():
    data=source();sn=Survey();cl=Clusters(data);out={}
    rng=np.random.default_rng(221126)
    b=rng.normal(.02233,.00036,220000);h=rng.normal(.739,.030,len(b));q=rng.normal(.096,.013,len(b))
    m=b/(q*np.sqrt(h));m=m[(m>0)&(m<1)]
    for name,c in [('event',COEFF),('LCDM',0.)]:
        grid=np.linspace(.00001,.99999,215);T=np.array([sn.stats(x,c)[1] for x in grid])
        interp=PchipInterpolator(grid,T)
        check=max(abs(float(interp(x))-sn.stats(x,c)[1]) for x in (.091,.2446,.715,.985))
        assert check<2e-7
        a=compressed(data,sn,interp);u=raw(sn,interp,c,cl,data,6861)
        v=raw(sn,interp,c,cl,data,8867)
        t=interp(m);pred=ndtr((t-sn.measured)/sn.sigma)
        out[name]=dict(compressed=a,second_quadrature_tail=compressed(data,sn,interp,29)['tail'],
                       mc_tail=float(np.mean(pred)),mc_se=float(np.std(pred)/np.sqrt(len(m))),
                       raw=u,second_scramble=v,interpolator_max_mag_error=check)
    return dict(observation=sn.measured,observation_sigma=sn.sigma,models=out,
        threshold=.00135,raw_integration='Prior uniform in Omega_m in [0.025,0.85], h in [0.55,0.94], published fgas depletion, scatter, evolution and mass slopes. Independent BBN and weak-lensing calibration. Direct six-maser likelihood. Conditional symmetric log-distance approximation to the six released distance summaries. Two scrambled Sobol importance integrations with full mixture weights.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
