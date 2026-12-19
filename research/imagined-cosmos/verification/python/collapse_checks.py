"""Validate the spherical self-gravity calculation against dust shells, constraints and moving flux budgets."""
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.integrate import solve_ivp
from collapse_background import V,write

def ltb(q):
    r=np.array(q['r']);mu=np.array(q['initial_gr_mass']);a=q['start'];n=len(r);u=r/q['L']
    K=np.zeros(n);i=u<3;K[i]=q['K']*np.exp(-u[i]**2/(2*(1-(u[i]/3)**2)))
    ts=lambda a:2*np.arcsinh(a**1.5)/3
    scales=np.array([z['a'] for z in q['profiles']]);times=ts(scales);y0=np.r_[np.ones(n)*a,np.sqrt(a*a+mu/a-K)]
    def rhs(t,y):b,bt=np.split(y,2);return np.r_[bt,b-mu/(2*b*b)]
    sol=solve_ivp(rhs,(times[0],times[-1]),y0,t_eval=times,method='DOP853',rtol=1e-12,atol=2e-13)
    assert sol.success
    def grad(y):return CubicSpline(np.r_[-r[::-1],r],np.r_[y[::-1],y])(r,1)
    interior=r<2.8*q['L'];err_h=[];err_m=[]
    for k,row in enumerate(q['profiles']):
        b,bt=np.split(sol.y[:,k],2);Rp=b+r*grad(b);Rtp=bt+r*grad(bt)
        h=(2*bt/b+Rtp/Rp)/3;m=(3*mu+r*grad(mu))/(3*b*b*Rp)
        err_h.append(max((abs(h-row['h'])/(1+abs(h)))[interior]))
        err_m.append(max((abs(m-2*np.array(row['p']))/(1+m))[interior]))
    return dict(max_rel_expansion=float(max(err_h)),max_rel_mass_density=float(max(err_m)),last_rel_expansion=float(err_h[-1]))

def main():
    files=sorted((V/'inputs/collapse-radial').glob('*.json'));out={};dust={};shapes={}
    for path in files:
        q=json.loads(path.read_bytes());records=q['records'];last=records[-1];e=q['e'];a=np.array([r['a'] for r in records])
        def event(k,val):
            h=np.array([r[k] for r in records]);ix=np.flatnonzero((h[:-1]-val)*(h[1:]-val)<=0)
            return float(np.interp(val,h[ix[0]:ix[0]+2][::-1],a[ix[0]:ix[0]+2][::-1])) if len(ix) else None
        def magnitude(k):return max(float(np.max(abs(np.array(r[k])))) for r in records)
        result={'h1':event('central_scalar',1),'turn_dust':event('central_matter',0),'turn_scalar':event('central_scalar',0),
            'negative_angular_first':next((r['a'] for r in records if r['min_tangential_cs2']<0 and e>0),None),
            'negative_radial_first':next((r['a'] for r in records if r['min_radial_discriminant']<0 and e>0),None),
            'ham':magnitude('hamiltonian_linf'),'mom':magnitude('momentum_linf'),'angular_defect':magnitude('angular_integrated_linf'),
            'mass_error':magnitude('rest_mass_change'),'charge_error':magnitude('charge_balance'),
            'min_Rp':min(r['min_R_prime'] for r in records),'last':last}
        out[path.stem]=result
        if e==0 and q['K']==3 and q['profile']=='compact':dust[path.stem]=ltb(q)
        if q['n']==1024 and q['L']==.05 and q['start']==.035:
            print('FULL',e,*[result[k] for k in ['h1','turn_scalar','turn_dust','negative_angular_first','negative_radial_first','ham','mom','angular_defect','mass_error','charge_error']],flush=True)
            shapes[f'{e:g}']={'a':a.tolist(),'h':[r['central_scalar'] for r in records],'matter':[r['central_matter'] for r in records],
                'balances':[r['fraction_charge_exported'] for r in records],'radical':[r['min_radial_discriminant'] for r in records],'angular':[r['min_tangential_cs2'] for r in records]}
        if q['n']==1024 and q['L']==.018 and e==.002:
            print('BEFORE_NARROW_FAILURE',q['end'],result['negative_angular_first'],result['negative_radial_first'],result['ham'],result['mom'])
    print('LTB',[(k,v) for k,v in dust.items() if '512' in k])
    assert len(dust)>=8 and len(shapes)==2 and len(out)>=70
    write('spheres',dict(runs=out,exact_LTB=dust,profiles=shapes))
if __name__=='__main__':main()
