"""Exact hidden-dust reconstruction and late-time velocity test.

The matter ratio of 3/7 and the design normalization are explicit examples.
The growth observable uses the extreme quasi-static linear matter equation.
"""
from pathlib import Path
import json, math
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.linalg import solve_triangular
from charged_dust import material, M0

V=Path(__file__).resolve().parents[1]
S, ZF = .30, .25
C_LIGHT=299792.458

def target(h,s,zf):
    C=2*(zf-s);b=s/2
    z=b*(h+1)+C/(h+1)
    P=z*z*(1-(h*h-1)/(2*C))
    F=z*((5*h-3)/2-z)
    return dict(h=h,z=z,velocity=4*z/(h+1),P=P,Q=3*P/(h-z)**2,F=F/(h-z)**2,
                cs2=F/(3*P),mu=1+z*z/F)

def shifted(N,scenario):
    m,r,T=material(N,scenario)
    C=2*(ZF-S);b=S/2
    u=1+(T-1+r)/(m-2*C)
    t=u/(1+math.sqrt(1+m*u))
    w=b+C*t*t;h=1+m*t; z=w/t; k=2*C-4*C*t
    assert 0<w<b and h>z
    Y=m*t*t+2*t-1;tp=(-4*r+3*m*(Y+(m-2*C)*t*t))/(2*(m-2*C)*h)
    F=z*(h-z-3+h*(3-tp/t))
    P=z*z*(1-m/(2*C))
    assert abs(h*h-((1-S)*m+r+T+2*z*(h-1)-k))<4e-12*max(1,h*h)
    assert abs(math.exp(3*N)*z*(h-1)/(4*w)/(M0/4)-1)<2e-8
    return dict(h=h,z=z,Q=3*P/(h-z)**2,F=F/(h-z)**2,cs2=F/(3*P),T=T,r=r)

def background(N):
    m=M0*math.exp(-3*N)
    return math.sqrt(1+m),m/(1+m)

def growth_matrix(zs,model):
    N=-np.log1p(zs);start=N.min();end=N.max()
    def rhs(n,y):
        h,om=background(n)
        factor=1.0 if model=='GR' else (1-S)*target(h,S,ZF)['mu']
        return np.array([[0,1],[1.5*om*factor,-2+1.5*om]])@y
    def integrate(col):
        f=solve_ivp(rhs,(start,end),col,method='DOP853',rtol=2e-12,atol=1e-14,dense_output=True)
        assert f.success
        return f.sol(N)[1]
    return np.column_stack([integrate([1.,0]),integrate([0.,1.])])

def profile(matrix,obs,cov):
    chol=np.linalg.cholesky(cov)
    design=solve_triangular(chol,matrix,lower=True)
    data=solve_triangular(chol,obs,lower=True)
    coef,_,rank,_=np.linalg.lstsq(design,data,rcond=None)
    assert rank==2
    contrast=np.cross(matrix[:,0],matrix[:,1]);contrast/=np.linalg.norm(contrast)
    if contrast[0]<0:contrast=-contrast
    return dict(chi2=float(np.sum((data-design@coef)**2)),initial_conditions=coef.tolist(),
                normalized_contrast=contrast.tolist(),observed_contrast=float(contrast@obs),
                contrast_error=float(math.sqrt(contrast@cov@contrast)),
                condition_number=float(np.linalg.cond(design)))

def gr_reference(zs):
    # Exact growing GR dust solution D(a) proportional to E(a) integral da/[aE(a)]^3.
    def DandV(a):
        h=math.sqrt(1+M0/a**3);om=(M0/a**3)/h**2
        I=quad(lambda u:u**1.5/(u**3+M0)**1.5,0,a,epsabs=1e-13)[0]
        return h*I,-1.5*om*h*I+1/(a*h)**2
    return np.array([.8*DandV(1/(1+z))[1]/DandV(1)[0] for z in zs])

def main():
    C=2*(ZF-S);b=S/2
    z_at_one_t=2*b/(1+math.sqrt(1-4*C*b))
    histories={}
    for event in ('dust','radiation','shift','transfer'):
        points=[{'N':float(n),**shifted(float(n),event)} for n in np.unique(np.r_[np.linspace(-4,4,129),-.4,-.2,0])]
        histories[event]=dict(min_Q=min(i['Q'] for i in points),min_F=min(i['F'] for i in points),
                              final=points[-1],points=points)
    wig=json.loads((V/'inputs/charged-wigglez.json').read_text());zs=np.asarray(wig['redshifts'])
    obs=np.asarray(wig['fsigma8']);cov=np.asarray(wig['covariance_times_1000'])*.001
    fits={};reference=gr_reference(zs);design={}
    for model in ('GR','scalar'):
        matrix=growth_matrix(zs,model)
        fits[model]=profile(matrix,obs,cov);design[model]=profile(matrix,reference,cov)
    factor=math.sqrt(design['scalar']['chi2'])/3
    sound=[]
    for redshift in zs:
        a=1/(1+redshift);h,_=background(math.log(a));row=target(h,S,ZF)
        sound.append(a*h/math.sqrt(1+M0)*100/C_LIGHT/math.sqrt(row['cs2']))
    samples=[target(h,S,ZF) for h in np.geomspace(1,10000,100)]
    clocks=dict(s=S,final_slope=ZF,C=C,velocity_pole=4*b,late_velocity=2*ZF,
      max_downshift_to_pole=-2*C,max_downshift_healthy_vacuum=-2*C*(1-2*z_at_one_t),
      full_radical_pressure_span=4*math.sqrt(-C*b),early_effective_growth_source=5*(1-S)/(5-S),
      high_k_growing_index=(math.sqrt(1+24*5*(1-S)/(5-S))-1)/4,
      all_subluminal_source_supremum=15/19,reference=reference.tolist(),
      histories=histories,samples=samples,fits=fits,design=design,
      covariance_error_multiplier_for_3sigma=factor,required_bin_errors=(factor*np.sqrt(cov.diagonal())).tolist(),
      comoving_aH_over_cs_h_per_Mpc=sound,negative_control=[target(h,.1,.25) for h in [1.01,1.2,1.3,2,8]])
    dest=V/'results/charged-fraction.json';dest.write_text(json.dumps(clocks,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print('FRACTION',[(k,v) for k,v in clocks.items() if k not in ('histories','samples','negative_control','design')]);print('TRANSFER',[(key,v['min_Q'],v['min_F']) for key,v in histories.items()])
if __name__=='__main__':main()
