"""All Majorana-phase branches at one exact effective electron mass, including a ball certificate."""
from fractions import Fraction
from itertools import product
import json
import numpy as np
from scipy.optimize import minimize_scalar
from flint import arb, acb, ctx
from phase_matrix import Phase, V
from weak_heavy import INPUT, save

CFG=INPUT["flavour"]


def real(x):
    q=Fraction(str(x))
    return arb(q.numerator)/q.denominator


def complex_ball(z):
    return acb(real(z.real),real(z.imag))


def setup():
    model=Phase("inverted")
    s=model.match(model.cos,2)
    masses=np.sqrt(s+model.offset)
    u=model.U*np.exp(-1j*np.angle(model.U[0,:]))
    u[0,:]=abs(u[0,:])
    terms=np.einsum("ai,bi,i->abi",u,u,masses)
    b=terms[0,0,:].real
    weights=(np.array([float(CFG[k]) for k in ("electron_MeV","muon_MeV","tau_MeV")])/float(CFG["tau_MeV"]))**2
    rates=(abs(u)**2)@(masses**2)
    return b,weights,terms,rates


def direct(t, signs, b, w, terms, obs):
    low=max(abs(b[0]-b[1]),abs(obs-b[2]));high=min(b[0]+b[1],obs+b[2])
    r=low+(high-low)*t
    ca=np.clip((r*r-b[0]**2-b[1]**2)/(2*b[0]*b[1]),-1,1)
    z=complex(ca,signs[0]*np.sqrt(max(0,1-ca**2)))
    cg=np.clip((obs**2-r*r-b[2]**2)/(2*r*b[2]),-1,1)
    v=(b[0]+b[1]*z)/r*complex(cg,signs[1]*np.sqrt(max(0,1-cg**2)))
    M=terms@np.array([1,z,v])
    assert abs(abs(M[0,0])-obs)<1e-13
    value=float(w @ (abs(M)**2) @ w)
    return dict(t=float(t),signs=list(signs),value=value,diagonal_eV=abs(M.diagonal()).tolist(),
                phases_rad=[float(np.angle(z)),float(np.angle(v))])


def interval_setup(b,w,terms,obs):
    bb=list(map(real,b));dd=list(map(real,w));observed=real(obs)
    low=(bb[0]-bb[1]).abs_upper().max(abs(observed-bb[2]))
    high=(bb[0]+bb[1]).min(observed+bb[2])
    # Here the electron mass constraint sets both endpoints, with a strict margin.
    assert abs(observed-bb[2])>abs(bb[0]-bb[1]) and observed+bb[2]<bb[0]+bb[1]
    low=observed-bb[2];high=observed+bb[2]
    # Expand I into constant plus three pairwise interference terms.
    coeff=[[sum(dd[a]*dd[c]*complex_ball(terms[a,c,i])*complex_ball(terms[a,c,j]).conjugate()
                for a in range(3) for c in range(3)) for j in range(3)] for i in range(3)]
    return bb,observed,low,high,coeff


def radial_component(x):
    s=1-x*x
    lo,hi=s.lower(),s.upper()
    return (lo.sqrt() if lo>0 else arb(0)).union(hi.sqrt() if hi>0 else arb(0))


def enclose(t,signs,context):
    (b0,b1,b2),obs,low,high,c=context
    r=low+(high-low)*t
    ca=((r*r-b0*b0-b1*b1)/(2*b0*b1)).max(-1).min(1)
    cg=((obs*obs-r*r-b2*b2)/(2*r*b2)).max(-1).min(1)
    z=acb(ca,signs[0]*radial_component(ca))
    v=(b0+b1*z)/r*acb(cg,signs[1]*radial_component(cg))
    return sum(c[i][i].real for i in range(3))+2*(c[1][0]*z+c[2][0]*v+c[2][1]*v*z.conjugate()).real


def main():
    ctx.prec=128
    b,w,terms,rows=setup();obs=float(CFG["hypothetical_Mee_eV"])
    context=interval_setup(b,w,terms,obs)
    signs=list(product((-1,1),repeat=2))
    extrema=[]
    for branch in signs:
        f=lambda angle:direct(np.sin(np.pi*angle/2)**2,branch,b,w,terms,obs)
        grid=np.linspace(0,1,401);vals=[f(t)["value"] for t in grid]
        extrema.extend([f(0),f(1)])
        for orientation in (-1,1):
            for j in range(1,len(grid)-1):
                if orientation*vals[j]<=min(orientation*vals[j-1],orientation*vals[j+1]):
                    q=minimize_scalar(lambda t:orientation*f(t)["value"],bounds=(grid[j-1],grid[j+1]),method="bounded",options={"xatol":1e-14})
                    extrema.append(f(q.x))
    left=min(extrema,key=lambda a:a["value"]);right=max(extrema,key=lambda a:a["value"])
    lower_w=enclose(real(left["t"]),left["signs"],context).upper()
    upper_w=enclose(real(right["t"]),right["signs"],context).lower()
    tol=real(CFG["certificate_tol_eV2"])
    count=0;max_depth=0
    for branch in signs:
        stack=[(0,0)]
        while stack:
            j,depth=stack.pop()
            t=arb(j).union(arb(j+1))/2**depth
            value=enclose(t,branch,context);count+=1
            if value>lower_w-tol and value<upper_w+tol:
                max_depth=max(max_depth,depth);continue
            if depth>54:raise ArithmeticError((j,depth,branch,str(value),str(lower_w),str(upper_w),left,right))
            stack.extend([(2*j,depth+1),(2*j+1,depth+1)])
    floor=float(max(0,2*max(b)-sum(b))); ceiling=float(sum(b))
    c=[];v=[]
    for i in range(3):
        j,k=(i+1)%3,(i+2)%3
        c.append(w[i]*w[j]+w[i]*w[k]-w[j]*w[k])
        v.append((w[i]-w[j])*(w[i]-w[k]))
    reconstruction_error=max(abs(np.dot(c,rows)+np.dot(v,np.array(e["diagonal_eV"])**2)-e["value"]) for e in extrema)
    assert reconstruction_error<1e-14
    sensitivity=[abs(a-b) for a,b in zip(left["diagonal_eV"],right["diagonal_eV"])]
    out=dict(hypothetical_Mee_eV=obs,allowed_Mee_eV=[floor,ceiling],xenon_limits_eV=CFG["xenon_mbb_upper_eV"],normalized_weights=w.tolist(),
             bounded_quantity="sum_ab (m_la/m_tau)^2 (m_lb/m_tau)^2 |M_ab|^2, eV^2",
             attained_min=left,attained_max=right,certified_outer_eV2=[float((lower_w-tol).lower())-1e-14,float((upper_w+tol).upper())+1e-14],
             tolerance_eV2=float(tol),Arb_bits=ctx.prec,checked_subintervals=count,maximum_depth=max_depth,
             diagonal_witness_difference_eV=sensitivity,one_obs_sigma_for_3sigma_simple_witnesses_eV=[d/3 for d in sensitivity],
             reconstruction_error_eV2=reconstruction_error,central_input_convention="decimal round-trips of stored mixing amplitudes and masses; enclosure is conditional on these fixed inputs")
    save("majorana",out)
    print("MAJORANA",floor,ceiling,out["certified_outer_eV2"],left,right,"Arb",count,max_depth,flush=True)


if __name__=="__main__":
    main()
