"""Physical scalar-current and dust-rest-density projections from the two original sky basis transfers."""
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.special import log_ndtr
from scipy.optimize import minimize_scalar
from core_initial import V,read,write
def fields(model):
    q=np.load(V/'inputs/clock-grids'/(model+'-fine.npz'))
    f=dict(zip(q['field_names'],q['fields'].transpose(1,0,2)));b=dict(zip(q['bg_names'],q['background'].T));st=json.loads(str(q['stats']))
    a=1/(1+q['z']);hs=st['H0']*np.sqrt(st['L']);hc=a*b['H'];t=(b['H']/hs-1)/(st['j0']/a**3)
    rest=(b['rc']+b['rb'])/hs**2
    lapse=f['vxp']+hc[:,None]*f['vx']
    density=(b['rc'][:,None]*f['dc']+b['rb'][:,None]*f['db'])/(b['rc']+b['rb'])[:,None]-3*hc[:,None]*f['vx']
    return q['k'],q['z'],a,hs,t,rest,lapse,density
def logmaxwell(y):
    if y==0:return 0.
    return float(np.logaddexp(np.log(2.)+log_ndtr(-y),.5*np.log(2/np.pi)+np.log(y)-y*y/2))
def calc(e,model,R,redshift,kind,nodes):
    k,z,a,hs,t,m,l,d=fields(model);kk,zz,_,h2,tt,_,l2,d2=fields(model+'pure')
    np.testing.assert_array_equal(z,zz);np.testing.assert_array_equal(k,kk);np.testing.assert_allclose(t,tt)
    i=abs(z-redshift).argmin();K=np.geomspace(.001,.084,nodes);log=np.log(K);filt=np.exp(-(R*K)**2)
    nod=np.array(read('cone-sky-'+model+'.json')['12-free-smooth']['state']);knots=np.geomspace(3e-5,.4,len(nod))
    rr,rs,ss=[np.interp(log,np.log(knots),x) for x in nod.T] if kind=='smooth' else (1.,0.,0.)
    def power(x,y):
        xx,yy=[PchipInterpolator(np.log(k),v[i])(log) for v in (x,y)]
        q=rr*xx*xx+2*rs*xx*yy+ss*yy*yy
        assert min(q)>=-1e-13*max(q)
        return np.maximum(q,0)*2.1e-9*(K/.05)**-.035*filt
    pn=power(l,l2);pd=power(d,d2);sigmaN=np.sqrt(np.trapezoid(pn,log))
    component=np.sqrt(np.trapezoid(pn*K*K,log)/3)/(6*a[i]*hs*t[i]);sigmaD=np.sqrt(np.trapezoid(pd,log))
    mean=m[i];mc=2*(2+.3)*e;threshold=lambda cut: np.sqrt(e*max(0,cut-mc)/(6*.3))
    def parts(cut):return [float(log_ndtr((cut/mean-1)/sigmaD)),logmaxwell(threshold(cut)/component)]
    def bound(cut):return float(np.logaddexp(*parts(cut)))
    opt=minimize_scalar(bound,method='bounded',bounds=(mc,mean),options={'xatol':(mean-mc)*1e-12});cut=opt.x
    floor=threshold(mean);return dict(z=float(z[i]),a=float(a[i]),R_Mpc=R,kind=kind,model=model,physical_density_mean=float(mean),density_floor=mc,
        sigma_fractional_dust=float(sigmaD),sigma_current_component=float(component),sigma_lapse_over_branch=float(sigmaN/(2*e*t[i]**2/.3)),
        current_required_at_mean=float(floor),current_to_rms_component=float(floor/component),conditional_3sigma_one_component_precision=float(floor/3),
        best_density_cut=float(cut),current_cut=float(threshold(cut)),log10_gaussian_union_upper=min(0.,bound(cut)/np.log(10.)),log10_terms=[v/np.log(10.) for v in parts(cut)])
def main():
    rows=[]
    for e,m in [(2e-8,'cold'),(.002,'bridge')]:
        for r in (0.,29.18,100.):
            for z in (0.,.55,1.5,10.):
                for tag in ('smooth','adiabatic'):
                    a=calc(e,m,r,z,tag,1501);b=calc(e,m,r,z,tag,451)
                    a['coarse_current_fractional_change']=abs(b['sigma_current_component']/a['sigma_current_component']-1);rows.append(a)
                    if z==0 and tag=='smooth':print('CURRENT',m,r,a['sigma_fractional_dust'],a['sigma_lapse_over_branch'],a['current_to_rms_component'],a['log10_gaussian_union_upper'],flush=True)
    write('sky',dict(rows=rows,assumed_band_per_Mpc=[.001,.084],interpretation='Gaussian eligibility of coarse density/current under linear transfer; smoothing and the nonlinear cone condition do not commute.'))
if __name__=='__main__':main()
