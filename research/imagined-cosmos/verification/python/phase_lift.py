"""Periodic Dirac factors and symmetric Majorana lifts of the same infrared mass-squared orbit."""
import numpy as np
from phase_matrix import Phase,save

def data(m,s,critical):
    d1,d2,d3=m.diag+s;H=d1*d2-m.a**2
    # Compute the determinant at each endpoint from Hermitian eigenvalues.
    minimum=0. if critical else np.prod(m.eigen(np.pi,s))
    maximum=minimum+2*m.B
    p=(np.sqrt(maximum/H)+np.sqrt(minimum/H))/2
    q=(np.sqrt(maximum/H)-np.sqrt(minimum/H))/2
    return d1,d2,H,p,q
def dirac(m,s,z,parts,reverse=False):
    d1,d2,H,p,q=parts
    if reverse:p,q=q,p
    u=np.sqrt(d1);v=np.sqrt(H/d1)
    return np.array([[u,0,0],[m.a/u,v,0],[m.c*z/u,(m.b-m.a*m.c*z/d1)/v,p+q*z]])
def majorana(m,s,t,fac):
    lam,U=np.linalg.eigh(m.A(t,s))
    overlaps=abs(U[0,:])
    if min(overlaps)<1e-7:raise ValueError("periodic electron-anchored frame undefined")
    U=U*(U[0,:].conjugate()/overlaps)
    c=np.sqrt(lam[1:]);light=np.linalg.det(fac)/np.prod(c)
    M=(U*np.array([light,*c]))@U.T
    return M,float(min(overlaps)),min(np.diff(lam))
def case(order):
    m=Phase(order);out=[]
    for tag,s in [("critical",m.shift),("gapped",m.shift+.0001)]:
        info=data(m,s,tag=="critical");rows=[];det=[[],[]];mx=0;smx=0;overlap=1;gap=1
        for t in np.linspace(0,2*np.pi,801):
            z=np.exp(1j*t);A=m.A(t,s)
            for j in [0,1]:
                M=dirac(m,s,z,info,bool(j));det[j].append(np.linalg.det(M))
                mx=max(mx,float(np.max(abs(M@M.conj().T-A))))
            M=dirac(m,s,z,info);C,e,g=majorana(m,s,t,M)
            smx=max(smx,float(np.max(abs(C@C.conj().T-A))),float(np.max(abs(C-C.T))))
            overlap=min(overlap,e);gap=min(gap,g)
            if len(det[0])%80==1:rows.append([t,*[abs(v[-1]) for v in det],abs(C[0,0])])
        assert max(mx,smx)<1e-16
        wind=None if tag=="critical" else [float((np.unwrap(np.angle(v))[-1]-np.unwrap(np.angle(v))[0])/(2*np.pi)) for v in det]
        if wind is not None:np.testing.assert_allclose(wind,[0,1],atol=2e-14)
        # At threshold the analytic determinant crosses zero linearly as a complex number.
        derivatives=[]
        for h in [1e-2,1e-3,1e-4]:
            fn=lambda t:np.linalg.det(dirac(m,s,np.exp(1j*t),info))
            dh=(fn(np.pi+h)-fn(np.pi-h))/(2*h)
            derivatives.append(abs(dh))
        expected=np.sqrt(info[2])*info[-1]
        np.testing.assert_allclose(derivatives[-1],expected,rtol=1e-8)
        out.append(dict(branch=tag,p_eV=info[-2],q_eV=info[-1],winding=wind,min_electron_overlap_sampled=overlap,
                        min_eigen_gap_eV2_sampled=gap,max_abs_Dirac_residual=mx,max_abs_Majorana_residual=smx,
                        determinant_slope=expected,derivative_checks=derivatives,example_points=rows))
        print("LIFT",order,tag,wind,mx,smx,overlap,gap)
    return out
if __name__=="__main__":save("lift",{o:case(o) for o in ("normal","inverted")})
