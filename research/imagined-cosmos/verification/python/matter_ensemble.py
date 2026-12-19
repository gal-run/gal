"""Evaluate the dynamical scalar, gravitational action, ruler and move estimator on four-spheres."""
from collections import Counter, defaultdict
from itertools import combinations
from math import acosh, acos, exp, log, perm, pi, sqrt
from pathlib import Path
import json
import numpy as np
from scipy.linalg import eigh
from scipy.sparse.csgraph import shortest_path
from scipy.special import logsumexp
from matter_complexes import triangles

ROOT=Path(__file__).resolve().parents[1]
def adjacency(facets):
    A=np.array([[(a&b).bit_count()==4 for a in facets] for b in facets],dtype=int)
    assert np.all(A.sum(axis=1)==5)
    return A
def ruler(m2):
    # A4 hyperdiamond, bond length = ell, chosen axis is one bond direction.
    pole=4/5*acosh(((5+m2)**2-17)/8)
    theta=2*pi*np.arange(65536)/65536
    corr=np.fft.ifft((5+m2)/((5+m2)**2-17-8*np.cos(theta))).real
    measured=4/5*log(corr[3]/corr[4])
    assert abs(measured-pole)<1e-10
    return dict(m2=m2,flat_mass_times_dual_edge=pole,flat_mass_times_simplex_edge=sqrt(10)*pole,
                correlator_mass_times_dual_edge=measured)
def geometry(row,m2):
    facets=row["facets"];n=len(facets);A=adjacency(facets)
    L=5*np.eye(n)-A;Q=L+m2*np.eye(n);vals=eigh(L,eigvals_only=True)
    G=np.linalg.solve(Q,np.eye(n));ell=np.asarray(shortest_path(A,directed=False),dtype=int)
    assert np.max(abs(G.sum(axis=1)-1/m2))<1e-10
    logdet=float(np.log(vals+m2).sum())
    assert abs(np.linalg.slogdet(Q)[1]-logdet)<1e-10
    order=triangles(facets);N2=len(order)
    curvature=2*(sqrt(3)/4)*(2*pi*N2/n-10*acos(.25))/(sqrt(5)/96)
    grav=2*(sqrt(3)/4)*sum(2*pi-o*acos(.25) for o in order.values())/(sqrt(5)/96*n)
    assert abs(grav-curvature)<1e-11
    return dict(V=n,N2=N2,nv=row["f"][0],logdet=logdet,regge_Ra2=curvature,
                R_over_reference_mass2=curvature/ruler(m2)["flat_mass_times_simplex_edge"]**2,
                shell_G=[float(G[ell==r].mean()) for r in range(int(ell.max())+1)],
                zero_mode_susceptibility=float(G.sum()/n),triangle_orders=sorted(Counter(order.values()).items()))
def run():
    catalogue=json.loads((ROOT/"inputs/matter-complexes.json").read_text())
    cs=catalogue["classes"];geos=[geometry(q,1.) for q in cs]
    nv=np.array([x["nv"] for x in geos]);V=np.array([x["V"] for x in geos]);N2=np.array([x["N2"] for x in geos])
    ld=np.array([x["logdet"] for x in geos]);aut=np.array([x["automorphisms"] for x in cs]);orb=np.array([x["labelled_orbit"] for x in cs]);R=np.array([x["R_over_reference_mass2"] for x in geos]);k2=.3
    def prob(k4,site=0):
        bare=k2*N2-k4*V+site*V-ld/2
        logw=bare-np.log(aut)
        return np.exp(logw-logsumexp(logw)),bare
    points=[]
    for k in (-1.,-.5,0.,.5):
        p,lw=prob(k)
        h=1e-5
        d=((prob(k+h)[0]-prob(k-h)[0])/(2*h))@R
        exact=-(p@(V*R)-(p@V)*(p@R))
        assert abs(d-exact)<1e-7
        points.append(dict(kappa4=k,mean_V=float(p@V),R_over_reference_mass2=float(p@R),curvature_derivative=exact))
    p,lw=prob(-.5)
    assert np.max(abs(p-prob(-.13,.37)[0]))<1e-14
    lp=lw-np.log([perm(catalogue["label_pool"],int(n)) for n in nv])
    volumes=sorted(set(V.tolist()))
    cross=[]
    for v,u in combinations(volumes,2):
        up=down=0.
        for i,c in enumerate(cs):
            for _,j,count in c['moves']:
                if V[i]==v and V[j]==u:up+=p[i]*count*exp(lp[j]-lp[i])
                if V[i]==u and V[j]==v:down+=p[i]*count
        if not down:continue
        a,b=p[V==v].sum(),p[V==u].sum()
        est=(up/a)/(down/b)
        assert abs(est/(b/a)-1)<1e-11
        cross.append(dict(v=v,u=u,estimated_ratio=est,partition_ratio=b/a))
    # Unweighted event counts oversample states with high exit rates in a rejection-free process.
    rates=np.zeros((len(cs),len(cs)))
    for i,c in enumerate(cs):
        for _,j,count in c["moves"]:
            rates[i,j]+=count*exp((lp[j]-lp[i])/2)
    flow=p[:,None]*rates
    assert np.max(abs(flow-flow.T))<1e-13
    exits=rates.sum(axis=1);event=p*exits;event/=event.sum()
    recovered=event/exits;recovered/=recovered.sum()
    assert np.max(abs(recovered-p))<2e-14
    pairs=[]
    for i,j in combinations(range(len(cs)),2):
        if V[i]==V[j] and N2[i]==N2[j]:
            pairs.append(dict(i=i,j=j,V=int(V[i]),N2=int(N2[i]),odds_multiplier=exp((ld[j]-ld[i])/2)))
    return dict(mass_squared=1.,kappa2=k2,kappa4_for_moves=-.5,classes=len(cs),labelled_states=catalogue["labelled_states"],
                geometry=geos,rulers=[ruler(s) for s in (.01,.1,1.,4.)],vacuum_scan=points,
                comparable_pairs=pairs,moves=cross,mean_volume_time_sampled=p@V,mean_volume_event_sampled=event@V,
                absolute_variation_event_vs_time=float(abs(event-p).sum()/2),
                change_under_convention_shift=float(np.max(abs(p-prob(-.13,.37)[0]))))
if __name__=="__main__":print(json.dumps(run(),indent=2))
