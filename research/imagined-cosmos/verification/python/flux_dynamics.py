"""Independent cap integration, detailed balance and finite-time reachability on a flux graph."""
from itertools import product
from math import acos,exp,pi,sin,sqrt
import json
import numpy as np
from scipy.integrate import quad
from scipy.linalg import expm
from scipy.linalg import eigh_tridiagonal

def cap(E,r,sign):
    h=sqrt(E/3);u=sign*sqrt(max(0.,1-(h*r)**2))
    closed=-12*pi*pi/E*(1-u**3)
    chi=acos(u)
    V=2*pi*pi*quad(lambda t:sin(t)**3,0,chi,epsabs=8e-14,epsrel=8e-14)[0]/h**4
    integrated=-E*V-6*pi*pi*r*r*u
    return closed,integrated
def bounce(Eo,Ei,tension):
    T=tension;Q=4*(Eo-Ei)/(3*T*T)
    r=(Eo/3+T*T*(1-Q)**2/16)**-.5
    so=np.sign(Q-1);si=np.sign(Q+1)
    co,io=cap(Eo,r,so);ci,ii=cap(Ei,r,si)
    A=2*pi*pi*T*r**3
    B=A+ci-co;ind=A+ii-io
    err=max(abs(so*sqrt(max(0.,1-Eo*r*r/3))+T*r*(1-Q)/4),
            abs(si*sqrt(max(0.,1-Ei*r*r/3))-T*r*(1+Q)/4))
    assert abs(B-ind)<3e-10 and err<2e-12
    return B,abs(B-ind),err,Q
def propagate(Q,t,start):
    initial=np.zeros(len(Q));initial[start]=1
    exact=initial@expm(t*Q)
    # Uniformization of the continuous-time generator uses only nonnegative probabilities.
    rate=np.max(-Q.diagonal())
    if not rate:return exact,exact
    P=np.eye(len(Q))+Q/rate;p=initial.copy();w=exp(-rate*t);v=w*p
    for n in range(1,450):
        p=p@P;w*=rate*t/n;v+=w*p
        if n>rate*t+15 and w<3e-18:break
    assert np.max(abs(exact-v))<3e-13
    return exact,v
def network():
    R=4;states=list(product(range(R+1),repeat=2));where={x:i for i,x in enumerate(states)}
    ds=np.array([m-n for n,m in states])
    # An exact equation-22 branch with positive linear and quadratic coefficients.
    E=.32+.0016*ds+.00006*ds**2
    edges=[];err=bal=caperr=0.;qs=[]
    for i,(n,m) in enumerate(states):
        for neighbor in [(n+1,m),(n,m+1)]:
            if neighbor not in where:continue
            j=where[neighbor]
            b,e,g,q=bounce(E[i],E[j],.09);br,e2,g2,qr=bounce(E[j],E[i],.09)
            dsG=24*pi*pi*(1/E[i]-1/E[j])
            bal=max(bal,abs((b-br)-dsG));caperr=max(caperr,e,e2);err=max(err,g,g2);qs.append(abs(q))
            edges.extend([(i,j,b),(j,i,br)])
    assert bal<2e-10 and max(qs)<1
    bmin=min(b for _,_,b in edges);G=np.zeros((len(E),len(E)))
    for i,j,B in edges:G[i,j]=exp(-(B-bmin))
    G-=np.diag(G.sum(axis=1))
    target=ds==-2
    killing=G.copy();killing[target,:]=0
    start=where[(2,2)];stats=[]
    for t in (.1,.5,2.,8.,30.):
        occupancy,_=propagate(G,t,start);hit,_=propagate(killing,t,start)
        stats.append(dict(time_in_fastest_rate_units=t,at_target=float(sum(occupancy[target])),ever_hit_target=float(sum(hit[target]))))
    # How many channels lead from equivalent energies to each adjacent energy?
    i,j=where[(0,0)],where[(2,2)]
    lost_lumping=abs(sum(G[i,ds==-1])-sum(G[j,ds==-1]))
    assert lost_lumping>1e-7
    return dict(states=len(states),energies=len(set(E)),undirected_edges=len(edges)//2,
                fastest_bounce_exponent=bmin,largest_abs_Q=max(qs),largest_action_disagreement=caperr,
                largest_junction_residual=err,largest_detailed_balance_error=bal,
                equal_energy_outflow_difference=float(lost_lumping),target_difference=-2,finite_time=stats,
                time_scale='Equal prefactors assumed on each oriented edge; time measured in units of the fastest rate. This is a finite de Sitter diagnostic network. The absolute membrane tension, boundary law and cosmic transition time are unmeasured.')
def oscillator():
    # Translated oscillator wells have identical eigenvalues; compare with independent
    # continuum levels and with a perturbation that really mixes copies.
    a=1.4;z=.36;b=.91;q=.16;rows=[]
    for n,m in [(1,2),(4,5),(7,8)]:
        Q=q*n;P=q*m;x0=(a-z*Q-b*P)/(z+b)
        grid=np.linspace(x0-10,x0+10,1001);x=grid[1:-1];dx=grid[1]-grid[0]
        V=-a*(x+Q)+.5*z*(x+Q)**2+.5*b*(x+P)**2
        vals=eigh_tridiagonal(1/dx**2+V,np.full(len(x)-1,-.5/dx**2),select='i',select_range=(0,2),eigvals_only=True)
        base=-a*(x0+Q)+.5*z*(x0+Q)**2+.5*b*(x0+P)**2
        ref=base+sqrt(z+b)*(np.arange(3)+.5)
        rows.append(dict(labels=[n,m],lowest=vals.tolist(),continuum_error=float(max(abs(vals-ref)))))
    assert np.ptp(np.array([r['lowest'] for r in rows]),axis=0).max()<3e-11
    eta=.02;copies=12
    split=eigh_tridiagonal(np.full(copies,rows[0]['lowest'][0]),np.full(copies-1,eta/2),eigvals_only=True)
    ex=rows[0]['lowest'][0]+eta*np.cos(np.arange(1,copies+1)*pi/(copies+1))
    assert max(abs(split-np.sort(ex)))<1e-13 and max(abs(split-rows[0]['lowest'][0]))<eta
    return dict(translated_wells=rows,coherent_mixing=dict(copies=copies,nearest_neighbor_hopping=eta/2,operator_bound=eta,
                width=float(max(split)-min(split)),analytic_agreement=float(max(abs(split-np.sort(ex))))))
if __name__=='__main__':print(json.dumps(dict(network=network(),quantum=oscillator()),indent=2))
