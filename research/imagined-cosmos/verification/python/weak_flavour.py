"""Closed-walk neutrino spurions in the charged-lepton basis and the measured weak scale."""
import itertools
import numpy as np
from phase_matrix import Phase, reference
from weak_heavy import INPUT, save


def main():
    cfg=INPUT["flavour"]
    v=(np.sqrt(2)*float(cfg["G_F_GeV_minus2"]))**-.5*1e9
    weights=(np.array([float(cfg[key]) for key in ("electron_MeV","muon_MeV","tau_MeV")])/float(cfg["tau_MeV"]))**2
    L=np.diag(weights);m=Phase("inverted")
    s=m.match(m.cos,2)
    rows=[];err=0.;min_n=None;observed={}
    for n in range(1,9):
        possible=set();circuits=0
        for vertices in itertools.product(range(3),repeat=n):
            word=zip(vertices,vertices[1:]+vertices[:1])
            k=sum((i==2 and j==0)-(i==0 and j==2) for i,j in word)
            possible.add(k);circuits+=1
            assert 3*abs(k)<=n
        observed[n]=dict(windings=sorted(possible),circuits=circuits)
        if min_n is None and max(possible)>0:min_n=n
    for t in np.linspace(-np.pi,np.pi,65):
        A=m.A(t,s);z=A[0,1]*A[1,2]*A[2,0]
        comm=L@A-A@L
        oriented=np.prod([weights[0]-weights[1],weights[1]-weights[2],weights[2]-weights[0]])*(z-z.conjugate())
        err=max(err,float(abs(np.linalg.det(comm)-oriented)))
        assert abs(np.trace(comm@comm@comm)-3*oriented)<1e-23
        rows.append((float(np.cos(t)),float(np.trace(A@A@A).real)))
    norm=6*abs(m.z)
    residual=max(abs((tr-rows[0][1])-norm*(x-rows[0][0])) for x,tr in rows)
    assert residual<1e-18 and err<1e-23 and min_n==3
    # tr[(Y_nu Y_nu†)^3] = 8/v^6 tr[A^3], with pole inputs used as one low-energy convention.
    unit=48*abs(m.z)*(1-m.cos)/v**6
    cutoff=(reference()/unit)**.25
    # The smooth bump is exactly zero on a whole lab neighbourhood. Its maximum is at x=1.
    support=(1-m.cos)/3
    def bump(x):
        q=(x-1)/support
        return np.exp(-q*q/(1-q*q)) if abs(q)<1 else 0.
    displacement=[]
    for x in np.linspace(-1,1,301):
        g=m.gap(x,s,2)
        calibrated=(g-reference()*bump(x))+reference()
        assert calibrated>=-1e-22
        displacement.append([float(x),float(g/reference()),float(calibrated/reference()),float(bump(x))])
    assert bump(m.cos)==0 and bump(1)==1
    save("flavour",dict(walks=observed,electroweak_v_GeV=v/1e9,triangle_eV6=abs(m.z),lab_cos=m.cos,
          cubic_orbit_error_eV6=residual,commutator_error_eV6=err,unit_barrier_per_Lambda4=unit,
          unit_coefficient_matching_cutoff_GeV=cutoff/1e9,cutoff_is_conditional=True,
          smooth_local_counterexample=displacement,bump_support_width=support,
          identity="Every local matter Ward identity is invariant under adding C times the gravitational volume. This permits an absolute coefficient."))
    print("FLAVOUR",v/1e9,abs(m.z),unit,cutoff/1e9,err,residual)


if __name__=="__main__":
    main()
