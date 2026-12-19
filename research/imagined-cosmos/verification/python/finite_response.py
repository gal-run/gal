"""Finite-wavelength Newtonian-gauge evolution in the exact dust background.

All k values supplied to integrate are in H0/c units. This dust-only ODE is
checked separately from the radiation, neutrino, baryon and photon solver.
"""
import json,math
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
V=Path(__file__).resolve().parents[1]
G0,S,ZF=3/7,.30,.25
def background(n,s=S,zf=ZF):
    a=math.exp(n);g=G0/a**3;h=math.sqrt(1+g);E=h/math.sqrt(1+G0)
    eta=-1.5*g/h**2;R=3*(1-s)*g/h**2;C=2*(zf-s)
    z=s*(h+1)/2+C/(h+1);B=2*z/h;K=-3*(z/h)**2*g/C;D=K+1.5*B**2
    return a,h,E,eta,R,2*eta+R,B,K,D,z
def rates(n,state,k):
    phi,v,entropy,density=state
    a,h,E,eta,R,S0,B,K,D,z=background(n)
    kn=(k/(a*E))**2
    # w = d(v_X)/dt + Psi, with U=H v_X, v=H v_m and entropy=U-v.
    w=(kn*(2*phi-B*(v+entropy))+R*density-1.5*B*R*entropy)/D
    relative=(B*w+S0*entropy)/2
    vp=eta*v-phi
    return np.array([vp+relative,vp,eta*entropy+w,kn*v+3*relative])
def initial(n,k):
    a,h,E,*_=background(n);kn=(k/(a*E))**2
    return [.6,-.4,0.,-.4*kn]
def integrate(k,start=-25.,end=0.,y0=None,rtol=3e-9):
    sol=solve_ivp(lambda n,y:rates(n,y,k),(start,end),initial(start,k) if y0 is None else y0,
                  method='DOP853',rtol=rtol,atol=rtol*1e-3,dense_output=True)
    if not sol.success:raise ValueError(sol.message)
    return sol
def quantities(n,state,k):
    a,h,E,eta,R,S0,B,K,D,z=background(n);phi,v,entropy,Delta=state
    k2=(k/(a*E))**2;f=k2*v/Delta
    mu=-2*k2*phi/(R*Delta)
    EG=-2*a**3*E**2*phi/(3*v)
    cs2=z*((5*h-3)/2-z)/(3*z*z*(1-(h*h-1)/(4*(ZF-S))))
    return dict(phi=float(phi),matter_velocity=float(v),scalar_relative_velocity=float(entropy),
                matter_comoving=float(Delta),growth_velocity=float(f),mu=float(mu),EG=float(EG),
                acoustic_ratio=float(math.sqrt(cs2*k2)),mu_qs=float(1+z/((5*h-3)/2-z)))
def initial_rank(k):
    start=-math.log(2);a,h,E,*_=background(start);k2=(k/(a*E))**2
    red=np.array([.44,.60,.73]);n=-np.log1p(red)
    cols=[]
    for row in np.diag([1/k2,1/k2,1/k2,1.]):
        sol=integrate(k,start,0,row,2e-10)
        cols.append([float((k/(math.exp(t)*background(t)[2]))**2*sol.sol(t)[1]) for t in n])
    mat=np.array(cols).T;u,sv,vh=np.linalg.svd(mat,full_matrices=False)
    return dict(k_over_H0=k,rank=int(np.linalg.matrix_rank(mat)),singular_values=sv.tolist(),
                matrix=mat.tolist(),relative_smallest=float(sv[-1]/sv[0]))
def main():
    saved={};red=[.22,.316,.44,.555,.6,.73,1.,2.334,10.,100.]
    for k in [.001,.1,1.,3.,10.,30.,100.,300.,1000.,3000.]:
        sol=integrate(k)
        saved[str(k)]=[dict(z=r,**quantities(-math.log1p(r),sol.sol(-math.log1p(r)),k)) for r in red]
    change=[]
    for k in [1,30,300,1000]:
        n=-math.log1p(.555);s=integrate(k,-28.,rtol=8e-11);base=saved[str(float(k))][3]
        obs=quantities(n,s.sol(n),k);change.append([k,abs(obs['EG']/base['EG']-1),abs(obs['phi']/base['phi']-1)])
    rows=[initial_rank(k) for k in [3.,30.,100.,300.]]
    data=dict(model='flat dust-only conserved-charge reference; regular growing adiabatic initial mode',
              q_unit='k/(H0/c); multiply h/Mpc by 2997.92458',observations=saved,
              initial_time_and_tolerance_checks=change,free_initial_mode_rank=rows)
    (V/'results/finite-response.json').write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print('FINITE',[(k,round(v[3]['acoustic_ratio'],4),v[3]['EG'],v[3]['mu']/v[3]['mu_qs']-1) for k,v in saved.items()])
    print('RECHECK',change,'RANK',[(r['k_over_H0'],r['rank'],r['relative_smallest']) for r in rows])
if __name__=='__main__':main()
