"""Early radiation solution in conserved Noether-charge variables; no Boltzmann library."""
from pathlib import Path
import argparse,json,re
import numpy as np
from scipy.integrate import solve_ivp,cumulative_trapezoid
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
V=Path(__file__).resolve().parents[1]
SPLIT=.3;EPS=.1
def constants(background):
    tab=np.loadtxt(background)[-1];H0=tab[3];phot=tab[8]/H0**2;nu=tab[11]/H0**2
    lam=brentq(lambda y:y+.3+(phot+nu)*.3/(.3+.2*y)-1,.65,.75)
    return H0*np.sqrt(lam),.3/lam,phot/lam,nu/lam,.05/lam,.16/lam
def bg(a,params,k):
    Hs,j0,rp,rn,b0,c0=params;j=j0/a**3;r=(rp+rn)/a**4;W=2*EPS
    E=1+j+r*j/(j+W);h=np.sqrt(E);t=(1+r/(j+W))/(h+1);w=SPLIT/2-EPS*t*t
    L=h/(3*(h-1));A=w/(2*EPS*t*t)
    eta=(-3*j-4*r*j/(j+W)-3*W*j*r/(j+W)**2)/(2*E)
    xi=(-3-3*L*eta)/A
    Hc=a*Hs*h;K=(k/Hc)**2
    return E,L,A,eta,xi,2*w*j,Hc,K,rp/a**4,rn/a**4,b0/a**3,c0/a**3
def series(a,par,k,S):
    E,L,A,eta,xi,J,Hc,K,g,n,b,c=bg(a,par,k);hs=k*k*a*a/(par[0]**2*(par[2]+par[3]))/2
    R=n/(n+g);hs_iso=SPLIT*par[1]*a/(par[2]+par[3])*S;Q=2*hs
    eta0=1-(5+4*R)*Q/(12*(15+4*R))-hs_iso/6;h=hs+hs_iso
    dg=-2*h/3;dc=-h/2;ug=-Q**2/36-K*hs_iso/12
    un=-(23+4*R)*Q**2/(36*(15+4*R))-K*hs_iso/12
    sn=2*Q/(3*(15+4*R));p=(S/4-5*hs/36)/A
    return [p,S,dc,dc,dg,ug,dg,un,sn,eta0,0.,0.,0.,0.]
def ode(N,y,par,k):
    a=np.exp(N);p,S,dc,db,dg,ug,dn,un,sn,etas,*tail=y
    E,L,A,eta,xi,vj,Hc,K,g,n,b,c=bg(a,par,k);F=S+dc
    dm=g*dg+n*dn+b*db+c*dc
    T=(K*etas+1.5*(dm+vj*(F+3*L*(F-L*K*p)/A))/E)/(1+4.5*vj*L*L/(A*E))
    dot=(F-L*(T+K*p))/A-xi*p
    ep=1.5*((4*g*ug/3+4*n*un/3+b*ug)/K+vj*((1-L*xi)*p-L*dot))/E
    R=3*b/(4*g);ut=-(1+eta+R/(1+R))*ug+K*dg/(4*(1+R))
    out=[dot+eta*p,-K*(p-L*dot),-T,-ug-T,-4*(ug+T)/3,ut,
        -4*(un+T)/3,-(1+eta)*un+K*(dn/4-sn),
        4*un/15-3*np.sqrt(K)*tail[0]/10+2*(2*T+6*ep)/15,ep]
    moments=[2*sn,*tail,0.]
    return np.r_[out,[np.sqrt(K)*(l*moments[l-3]-(l+1)*moments[l-1])/(2*l+1) for l in range(3,7)]]
def integrate(start,par,k,S,points):
    y=series(start,par,k,S);ev=np.log(points)
    sol=solve_ivp(ode,(np.log(start),ev[-1]),y,t_eval=ev,args=(par,k),
        method='DOP853',atol=[1e-33,2e-15,*([2e-18]*7),2e-14,*([2e-20]*4)],rtol=3e-10)
    if not sol.success:raise ValueError(sol.message)
    return sol.y
def native(path,pars,k):
    tab=np.loadtxt(path);tau,a=tab[:,0],tab[:,1]
    with path.open() as f:next(f);labels=re.findall(r'\d+:([^ ]+)',next(f))
    get=lambda label:tab[:,labels.index(label)]
    pnts=bg(a,pars,k);E,L,A,eta,xi,vj,Hc,K,g,n,b,c=pnts
    T=get('h_prime')/(2*Hc);p=-Hc*get('V_x_smg');dot=p-get('V_x_prime_smg');dc=get('delta_cdm')
    S=A*(dot+xi*p)+L*(T+K*p)-dc
    momentum=(4*g*get('theta_g')/3+4*n*get('theta_ur')/3+b*get('theta_b')+c*get('theta_cdm'))/Hc
    native_eta=get('eta_prime')/Hc
    metric=1.5*(momentum/K+vj*((1-L*xi)*p-L*dot))/E
    material=g*get('delta_g')+n*get('delta_ur')+b*get('delta_b')+c*dc
    ham=K*get('eta')+1.5*(material+vj*(S+dc+3*L*(dot+xi*p)))/E
    def relative(a,b):return float(np.linalg.norm(a-b)/max(np.linalg.norm(a),1e-36))
    resid={}
    for zlo,zhi in ((0.,15.),(15.,1400.),(4000.,5e5)):
        mask=(a>=1/(1+zhi))&(a<1/(1+zlo));resid[str((zlo,zhi))]={'momentum':relative(native_eta[mask],metric[mask]),
            'hamiltonian':relative(T[mask],ham[mask])}
    # Change the normalization of the stored field velocity while keeping the independently
    # tabulated material momentum and metric fixed. Only the physical convention solves the constraint.
    check=(a>1/16)&(a<.95);scalar=(native_eta-1.5*momentum/(K*E))[check];x=get('V_x_smg');xp=get('V_x_prime_smg')
    conventions={}
    for power in (-1,0,1):
        for sign in (-1,1):
            P=sign*(Hc/a)*a**power*x;dP=sign*a**(power-1)*xp+power*P
            calc=1.5*vj/E*((1-L*xi)*P-L*dP)
            conventions[str((power,sign))]=relative(scalar,calc[check])
    Fint=cumulative_trapezoid(-K*(p-L*dot),np.log(a),initial=0)
    closure=Fint-(S-S[0]);resid['charge_flux']={'relative_l2':relative(S-S[0],Fint),
        'absolute_peak':float(max(abs(closure))),'physical_range':float(np.ptp(S))}
    resid['velocity_conventions']=conventions
    return a,{'p':p,'S':S,'delta_cdm':dc,'eta':get('eta'),'shear_ur':get('shear_ur')},resid
def main(runs):
    pars=constants(next(runs.glob('regular-1.0__background.dat')));samples=np.array([2e-6,5e-6,1e-5,3e-5,8e-5])
    report={'normalization':list(pars),'sample_scale_factors':list(samples),'matched':{},'start_convergence':{}}
    for i,k in enumerate((.0007,.007,.035)):
        for mode,S in [('regular',0.),('correlated',.5),('anticorrelated',-.5),('external',0.),('zero',0.),('photon',0.)]:
            prediction=integrate(1e-9,pars,k,S,samples)
            earlier=integrate(1e-10,pars,k,S,samples)
            lab=mode+'@'+str(k)
            report['start_convergence'][lab]=float(np.max(abs((prediction-earlier)[[0,2,8]])/np.maximum(abs(prediction[[0,2,8]]),1e-25)))
            target=dict(p=prediction[0],S=prediction[1],delta_cdm=prediction[2],shear_ur=prediction[8],eta=prediction[9])
            comp={}
            for start in ('1.0','0.025'):
                a,fields,err=native(runs/(mode+'-'+start+'__perturbations_k'+str(i)+'_s.dat'),pars,k)
                comp[start]=dict(min_a=float(a[0]),constraints=err)
                for label,Y in fields.items():
                    obs=PchipInterpolator(np.log(a),Y)(np.log(samples))
                    comp[start][label]=dict(native=obs.tolist(),ode=target[label].tolist(),
                        error_l2=float(np.linalg.norm(obs-target[label])/max(np.linalg.norm(target[label]),1e-35)))
            report['matched'][lab]=comp
            t=comp['0.025'];print(lab,'p,dc,shear fractional',*[round(t[x]['error_l2'],5) for x in ('p','delta_cdm','shear_ur')],'S',t['S']['native'][:2],flush=True)
    o=V/'results/primordial-current.json';o.write_text(json.dumps(report,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('runs',type=Path);main(p.parse_args().runs)
