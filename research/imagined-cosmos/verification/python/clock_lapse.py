"""Compare the scalar-clock lapse with the physical branch radius, including actual Planck windows."""
from pathlib import Path
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.special import ndtr,log_ndtr
from cone_opt import hats
from clock_native import V
PAIRS={'regular':'pure','bridge':'bridgepure','cold':'coldpure'}
def grid(m,res='usual'):
    z=np.load(V/'inputs/clock-grids'/(m+'-'+res+'.npz'));st=json.loads(str(z['stats']))
    return z,st,dict(zip(z['field_names'],z['fields'].transpose(1,0,2))),dict(zip(z['bg_names'],z['background'].T))
def transfer(model,res):
    q,st,f,b=grid(model,res);a=1/(1+q['z']);hs=st['H0']*np.sqrt(st['L']);h=b['H']/hs;j=st['j0']/a**3
    eps=st['eps'];s=st['s'];hc=a*b['H'];E=h*h;T=f['hprime']/(2*hc[:,None]);K=(q['k']/hc[:,None])**2
    t=(h-1)/j;r=2*eps*t*t/s;v=2*s*(1-r);J=v*j/2
    A=(1-r)/(2*r);B=h/(3*(h-1));eh=b['Hprime']/(a*b['H']**2);xi=(-3-3*B*eh)/A
    p=-hc[:,None]*f['vx'];l=f['vxp']-p
    # All density and momentum amplitudes are in the synchronous matter-comoving slicing.
    dm=sum(b[n][:,None]*f[z] for n,z in [('rg','dg'),('rur','dur'),('rb','db'),('rc','dc')])/hs**2
    mom=(4*(b['rg'][:,None]*f['tg']+b['rur'][:,None]*f['tur'])/3+b['rb'][:,None]*f['tb'])/(hs**2*hc[:,None])
    normal=lambda x:x[:,None]
    lh=normal(xi)*p-((2*normal(E)*(T-K*f['eta'])/3-dm)/normal(J)-normal(B)*(T+K*p))/normal(A+3*B)
    lm=(2*normal(E)*f['etaprime']/normal(hc)/3-mom/K)/(normal(J*B))-(1/B-xi)[:,None]*p
    return q['z'],q['k'],np.stack((l,lh,lm)),r,b
def state(model,k,kind):
    if kind=='adiabatic':return np.column_stack((np.ones_like(k),np.zeros_like(k),np.zeros_like(k)))
    S=np.array(json.loads((V/'results'/('cone-sky-'+model+'.json')).read_text())['12-free-smooth']['state'])
    return hats(k,len(S))@S
def power(r,s,P):
    a,b,c=P.T
    # At every k this is a physical positive quadratic form. Tiny negatives may arise only at roundoff.
    raw=a*r*r+2*b*r*s+c*s*s
    if np.min(raw)<-2e-14*max(np.max(abs(raw)),1e-200):raise ValueError('nonpositive covariance')
    return np.maximum(raw,0.)
def interp(k,y,kout):return PchipInterpolator(np.log(k),y,axis=-1)(np.log(kout))
def targets(z,zstar):return [int(abs(z-zz).argmin()) for zz in (0.,.55,1.5,10.,100.,zstar)]
def main():
    out={};gr,gs,gf,_=grid('gr');gk=gr['k'];qg=np.geomspace(.001,.084,421);a0=2.1e-9*(qg/.05)**-.035
    grctrl=[]
    for i in targets(gr['z'],gs['zstar']):
        dg=interp(gk,gf['dm'][i],qg);grctrl.append([float(gr['z'][i]),float(np.sqrt(np.trapezoid(a0*dg*dg,np.log(qg))))])
    for m,ch in PAIRS.items():
        d={}
        for resolution in ('usual','fine'):
            z,k,U,rad,bg=transfer(m,resolution);zs,ks,Q,r2,_=transfer(ch,resolution)
            np.testing.assert_array_equal(z,zs);np.testing.assert_array_equal(k,ks);np.testing.assert_allclose(rad,r2)
            _,st,_,_=grid(m,resolution);idx=targets(z,st['zstar']);win=np.load(V/'inputs/clock-windows'/(m+'.npz'))
            kw=win['k'];inside=(kw>=k[0])&(kw<=k[-1]);kw=kw[inside];raw=win['kernel'][:,:,:,inside];ln=np.log(kw)
            for kind in ('adiabatic','smooth'):
                pp=state(m,qg,kind);pw=state(m,kw,kind)
                # Actual unsigned primary T and E windows. TE is signed; its absolute-k envelope is labeled.
                wk=np.einsum('obtk,kt->obk',raw,pw)*(kw/.05)**-.035
                if wk[:2].min()<-1e-12*np.max(abs(wk[:2])):raise ValueError('invalid auto-window')
                wk[:2]=np.maximum(wk[:2],0.);wk[2]=abs(wk[2]);den=np.trapezoid(wk,ln,axis=-1)
                records=[]
                for i in idx:
                    rr=interp(k,U[:,i],qg);ss=interp(k,Q[:,i],qg)
                    p=a0*power(rr[0],ss[0],pp)/rad[i]**2
                    rms=float(np.sqrt(np.trapezoid(p,np.log(qg))));errors=[]
                    for j in (1,2):
                        e=a0*power(rr[j]-rr[0],ss[j]-ss[0],pp)/rad[i]**2
                        errors.append(float(np.sqrt(np.trapezoid(e,np.log(qg)))))
                    aw=(2.1e-9*(kw/.05)**-.035)*power(interp(k,U[0,i],kw),interp(k,Q[0,i],kw),pw)/rad[i]**2
                    band=np.sqrt(np.maximum(0,np.trapezoid(wk*aw,ln,axis=-1)/den))
                    records.append(dict(z=float(z[i]),radius=float(rad[i]),sigma_lapse=rms*float(rad[i]),rms_over_radius=rms,
                        hamiltonian_rms_error_over_radius=errors[0],momentum_rms_error_over_radius=errors[1],
                        one_sided_gaussian_probability=float(ndtr(-1/rms)) if rms>0 else 0.,
                        log10_probability=float(log_ndtr(-1/rms)/np.log(10)) if rms>0 else None,
                        peak_per_log=float(np.sqrt(p.max())),peak_k=float(qg[np.argmax(p)]),
                        cs2=float(bg['cs2'][i]),D=float(bg['D'][i]),braiding=float(bg['braiding'][i]),
                        TT_per_log=band[0].tolist(),EE_per_log=band[1].tolist(),absolute_TE_per_log=band[2].tolist(),
                        native_window_k=[float(kw.min()),float(kw.max())]))
                d[resolution+'-'+kind]=records
            print('LAPSE',m,resolution,[(round(v['z'],1),round(v['rms_over_radius'],5),round(v['hamiltonian_rms_error_over_radius'],7),round(v['momentum_rms_error_over_radius'],4)) for v in d[resolution+'-smooth']],flush=True)
        out[m]=d
    (V/'results/clock-lapse.json').write_text(json.dumps(dict(models=out,gr_density_control=grctrl,k_interval_Mpc=[.001,.084],
        diagnostic='Fixed-time Gaussian linear amplitude in scalar-clock coordinates. Primary windows are normalized per-log response weights; absolute TE is a signed-kernel envelope.'),allow_nan=False,separators=(',',':'))+'\n')
if __name__=='__main__':main()
