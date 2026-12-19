"""Construct attainable drifts and certify a joint bound over every physical wavenumber."""
import numpy as np
from scipy.optimize import brentq
from neutrino_laboratory import finite_support
from neutrino_log import stationary
from neutrino_relic import INPUT,T0,Relic,directions,masses,result

def all_wave_numbers(m,scale,rate):
    species=[Relic(z) for z in m];b=np.array([z.b for z in species])
    l=directions(m)["heavy_dln_dln_a"]
    one=finite_support(m,scale,rate);k=one["k_over_H"]
    d=np.array([z.dynamic_s(rate/k) for z in species]);f=1+(k*k+rate*rate)/scale**2
    u=f*(b+l*np.sqrt(sum(b*b/d)/sum(l*l/d)))/(2*d)
    Q=b@u
    # The susceptibility grows with k while the finite-range denominator also grows.
    # Opposite bin endpoints bound the complete continuous interval, including the tails.
    nodes=np.geomspace(k*1e-5,k*1e5,8193)
    blocks=np.array([[z.dynamic_s(rate/p) for z in species] for p in nodes])
    upper=np.r_[blocks[:1]@(u*u)/(1+(rate/scale)**2),
                (blocks[1:]@(u*u))/(1+(nodes[:-1]**2+rate*rate)/scale**2),
                sum(z.s*a*a for z,a in zip(species,u))/(1+(nodes[-1]**2+rate*rate)/scale**2)]
    shrink=min(1.,Q/max(upper))*(1-3e-12)
    u*=shrink;Q=b@u
    q=u*scale/np.sqrt(Q)
    assert np.allclose(q*(q@b)/scale**2,u,atol=1e-18)
    lo=l@u;hi=one["necessary_upper"]
    assert 0<=1-lo/hi<.01
    return dict(meff_min_over_H=scale,gamma_over_H=rate,k_witness_over_H=k,
                attainable_lower=lo,necessary_upper=hi,relative_gap=1-lo/hi,
                bins=len(nodes)-1,positive_and_infinite_tails=True,realizing_charge_over_H=q.tolist())

def kernel_transition():
    rows=[]
    for alpha in [1.,1e3,1e16]:
        def ratios(x):
            m=T0*x;r=Relic(m);L,M,_=stationary(m,alpha*m)
            return r.s/M-1.,(r.K-r.b**2/M)/r.enthalpy
        a=brentq(lambda x:ratios(x)[0],.001,1e3)
        c=brentq(lambda x:ratios(x)[1],.001,1e3)
        assert a<c
        rows.append(dict(m0_over_m=alpha,kinetic_threshold_m_over_T=a,
                         fluid_threshold_m_over_T=c,relativistic_control=ratios(.1),
                         transition_meaning="stationary model ensemble at each mass; the numerical thresholds depend on local m0/m"))
    return rows

def realise():
    rng=np.random.default_rng(8748);errors=[];above=[]
    for _ in range(128):
        m=masses(10**rng.uniform(-4,-.4),"normal")
        r=[Relic(z) for z in m];b=np.array([z.b for z in r]);s=np.array([z.s for z in r])
        unit=rng.normal(size=3);unit/=np.linalg.norm(unit)
        if np.dot(unit,b/np.sqrt(s))<0:unit*=-1.
        v=unit/np.sqrt(s); edge=b@v/sum(s*v*v)
        u=rng.uniform(.01,.99)*edge*v
        Q=b@u;q=u/np.sqrt(Q)
        reco=q*(b@q)
        errors.append(np.linalg.norm(reco-u)/np.linalg.norm(u))
        outside=1.001*edge*v;outside_q=outside/np.sqrt(b@outside)
        above.append(np.sum(s*outside_q**2))
    assert max(errors)<1e-12 and min(above)>1
    return dict(constructed=128,max_drift_relative_error=max(errors),minimum_static_ratio_outside=min(above))

def main():
    m=masses(.001,"normal")
    rows=[all_wave_numbers(m,s,g) for s,g in [(10,10),(100,10),(1000,10),(10000,10),(1000,1),(1e6,10)]]
    payload=dict(joint=rows,thresholds=kernel_transition(),realizations=realise())
    result("envelope",payload)
    print("JOINT",[(r["meff_min_over_H"],r["gamma_over_H"],r["attainable_lower"],r["necessary_upper"]) for r in rows],
        payload["thresholds"],payload["realizations"])
if __name__=="__main__":main()
