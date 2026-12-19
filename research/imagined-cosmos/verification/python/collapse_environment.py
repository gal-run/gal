"""First finite-core control: causal size and band-limited primordial curvature contrast, conditional on the growing-mode clock background."""
import json
import numpy as np
from scipy.integrate import quad
from scipy.special import spherical_jn
from collapse_background import V,write
from collapse_harmonics import background

def main():
    witness=json.loads((V/'results/collapse-return.json').read_text())['witnesses']
    fit=json.loads((V/'results/clock-sky.json').read_text())
    output={}
    for n,model in [('0.002','bridge'),('2e-08','cold')]:
        q=witness[n];e=q['eps'];K=q['curvature_over_Hstar2'];hs=q['reference_Hstar_per_Mpc'];mu=q['mu'];end=q['negative_interval_a'][0];rows=[]
        amplitudes=np.asarray(fit[model]['smooth']['state']);knots=np.geomspace(3e-5,.4,len(amplitudes))
        for start in (.004,.01,.02):
            def distance(a,which):
                p,m,h,t,v,f,fp,ft,fm,c=background(a,e,mu,K)
                signal=np.sqrt(max(0,c));speed=signal if which=='scalar' else max(1.,signal)
                return speed/(a*a*h)
            item={'initial_a':start,'until_first_negative_a':end}
            for which in ('scalar','full'):
                chi=quad(lambda x:distance(x,which),start,end,epsabs=1e-11,epsrel=2e-11,limit=200)[0]
                # Isotropic radial coordinate and exact central-to-edge conformal contrast of uniform positive curvature.
                angle=chi*np.sqrt(K)
                if angle>=np.pi:
                    item[which]=dict(chiH=chi,angular_radius=angle,global_cover_required=True);continue
                R=2*np.tan(angle/2)/(np.sqrt(K)*hs);contrast=-2*np.log1p(-2*np.sin(angle/4)**2)
                def smooth_signal(nodes):
                    x,w=np.polynomial.hermite.hermgauss(nodes);u=np.sqrt(2)*x
                    weight=(w[:,None,None]*w[None,:,None]*w[None,None,:])/np.pi**1.5
                    rr=u[:,None,None]**2+u[None,:,None]**2+u[None,None,:]**2
                    q0=np.tan(angle/2)**2
                    return np.sum(weight*(np.log1p(q0*(rr+2*u[:,None,None]+1))-np.log1p(q0*rr)))
                smooth=smooth_signal(32);check=smooth_signal(48);inside=.001<=1/R<=.084
                def rms(points):
                    k=np.geomspace(.001,.084,points);kr=k*R
                    window=(1-spherical_jn(0,kr))*np.exp(-.5*kr*kr)
                    arr=np.array([np.interp(np.log(k),np.log(knots),col) for col in amplitudes.T])
                    rr,rs,ss=arr
                    conditional=np.maximum(0,rr-np.divide(rs*rs,ss,out=np.zeros_like(ss),where=ss>1e-12))
                    P=2.1e-9*(k/.05)**(-.035)
                    return [np.sqrt(np.trapezoid(P*window**2*X,np.log(k))) for X in (np.ones_like(k),rr,conditional)]
                base=np.array(rms(1201));fine=np.array(rms(4801))
                item[which]=dict(chiH=chi,angular_radius=angle,monotone_areal_core_possible=bool(angle<np.pi/2),
                    isotropic_R_Mpc=R,required_zeta_contrast=contrast,
                    smoothed_template_contrast=check,template_quadrature_change=abs(check-smooth),smoothed_band_RMS=fine.tolist(),ratios=[float(check/y) if inside and y>1e-90 else None for y in fine],
                    mesh_abs_difference=float(max(abs(fine-base))),inverse_radius_within_band=bool(.001<=1/R<=.084))
            print('ENV',model,start,item['scalar'],item['full'],flush=True);rows.append(item)
        output[model]=rows
    write('environment',dict(models=output,window='difference between central and shell average after Gaussian smoothing on the same isotropic radius; modes .001 to .084/Mpc only',seed_forms=['fixed adiabatic','marginal curvature spectrum','Gaussian curvature conditional on zero relative-entropy amplitude by mode']))
if __name__=='__main__':main()
