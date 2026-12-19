"""Euclidean spin traces and the two-derivative Proca insertion in a compact, neutral lepton gas."""
from functools import lru_cache
from math import pi
import numpy as np
from scipy.special import kv
from scipy.integrate import quad
from micro_thermal import GF,GL,GR,M,MZ,MW,HEAVY,SOL,SM,EW,C8,B0,kernels,contact,save,read
from phase_matrix import mixing
id2=np.eye(2);I=np.eye(4,dtype=complex);zero=np.zeros((2,2))
sigma=[np.array([[0,1],[1,0]]),np.array([[0,-1j],[1j,0]]),np.diag([1,-1])]
G=[np.block([[zero,-1j*s],[1j*s,zero]]) for s in sigma]+[np.block([[zero,id2],[id2,zero]])]
g5=G[0]@G[1]@G[2]@G[3];PL=(I-g5)/2;PR=(I+g5)/2


@lru_cache(None)
def tensors(gl,gr,bl,br):
    A=[x@(gl*PL+gr*PR) for x in G];B=[x@(bl*PL+br*PR) for x in G]
    base=np.array([[np.trace(a@b) for b in B] for a in A])
    quad4=np.array([[[[np.trace(a@x@b@y) for y in G] for x in G] for b in B] for a in A])
    return base,quad4


def local(y,phase):
    B,_,_,s,_,_=kernels(y,phase)
    v=np.array([B,B,B,-3*B-y*s])
    return y,s,v


def contract(i,j,gl,gr,bl,br):
    """K(r)=-tr Γ S_j(r) Γ' S_i(-r), and (δμν∂²−∂μ∂ν)Kμν at r=0."""
    yi,si,ti=i;yj,sj,tj=j
    base,T=tensors(gl,gr,bl,br)
    orig=-si*sj*np.trace(base)
    dx=yj*si*tj+yi*sj*ti
    x=np.diag(base)
    lap=np.sum(x)*sum(dx)+2*np.einsum("mmaa,a,a->",T,tj,ti)
    longitudinal=np.dot(x,dx)+np.einsum("mnmn,m,n->",T,tj,ti)+np.einsum("mnnm,n,m->",T,tj,ti)
    return np.real_if_close(np.array([orig,lap-longitudinal])).real


def examples(h):
    l=[local(x/h,0.) for x in M];heavy=[local(x/h,0.) for x in HEAVY]
    charge=[local(x*1e6/h,pi) for x in [SM["electron_MeV"],SM["muon_MeV"],EW["tau_MeV"]]]
    pmns=np.abs(mixing("inverted")[0])**2
    nc=sum((contract(a,a,GL,GR,GL,GR) for a in charge),start=np.zeros(2));cc=np.zeros(2)
    for idx,(li,hi) in enumerate(zip(l,heavy)):
        z=M[idx]/(M[idx]+HEAVY[idx])
        pair=np.array([1j*np.sqrt(1-z),np.sqrt(z)])
        P=np.outer(pair.conjugate(),pair)*.5
        for a,A in enumerate([li,hi]):
            for b,B in enumerate([li,hi]):
                c=P[a,b];e=P[b,a]
                nc+=.5*contract(A,B,c,-e,e,-c)
            for k,charged in enumerate(charge):
                cc+=pmns[k,idx]*abs(pair[a])**2*contract(charged,A,1,0,1,0)
    unit=2*np.sqrt(2)*GF
    value=unit*h**6*(nc[0]+cc[0])
    old=contact(h)["value"]
    assert abs(value-old)<max(abs(old)*3e-12,1e-70),(value,old,h)
    return dict(h_eV=h,neutral_contact_eV4=unit*h**6*nc[0],charged_current_contact_eV4=unit*h**6*cc[0],
                Z_derivative_eV4=unit*h**8*nc[1]/MZ**2,W_derivative_eV4=unit*h**8*cc[1]/MW**2,
                photon_eighth_eV4=C8*h**8,spin_crosscheck_relative=abs(value/old-1) if old else 0.)


def pointprop(r,y,phase):
    n=np.r_[np.arange(-80,0),np.arange(1,81)]
    X=np.tile(r[None,:],(len(n),1));X[:,3]+=n
    R=np.linalg.norm(X,axis=1);e=np.exp(1j*n*phase)
    scalar=sum(e*y*y*kv(1,y*R)/R)/(4*pi*pi)
    vec=np.sum((e*y*y*kv(2,y*R)/R**2)[:,None]*X,axis=0)/(4*pi*pi)
    return scalar*I+sum(z*g for z,g in zip(vec,G))


def finite_difference():
    a,b=.7,1.3;A=[g@(GL*PL+GR*PR) for g in G]
    @lru_cache(None)
    def pair(coords):
        x=np.array(coords);j=pointprop(x,b,pi);i=pointprop(-x,a,0.)
        return -np.array([[np.trace(v@j@w@i).real for w in A] for v in A])
    e=np.eye(4);z=pair((0.,)*4);vals=[]
    for h in [.006,.003,.0015]:
        lap=long=0.
        for i in range(4):
            sec=(pair(tuple(h*e[i]))+pair(tuple(-h*e[i]))-2*z)/h**2
            lap+=np.trace(sec);long+=sec[i,i]
            for j in range(4):
                if i==j:continue
                t=(pair(tuple(h*(e[i]+e[j])))-pair(tuple(h*(e[i]-e[j])))-pair(tuple(h*(-e[i]+e[j])))+pair(tuple(-h*(e[i]+e[j]))))/(4*h*h)
                long+=t[i,j]
        vals.append(lap-long)
    target=contract(local(a,0.),local(b,pi),GL,GR,GL,GR)[1]
    rich=(4*vals[-1]-vals[-2])/3
    assert abs(rich-target)<2e-8,(vals,target)
    return dict(values=vals,richardson=rich,trace_contraction=target)


def main():
    at=local(0,pi);at0=local(0,0.)
    # In a thermal gas e_nu=6|t| for one Weyl field incl. antiparticles;
    # e_e=12|t| for one Dirac field. Compare the forward-propagation coefficients
    # using independent energy-density integrals over Fermi-Dirac occupations.
    nu_energy=quad(lambda p:p**3/(np.exp(p)+1),0,60)[0]/pi**2
    ee=2*nu_energy
    nn=contract(at,at,.5,0,.5,0)[1]
    cc=contract(at,at,1,0,1,0)[1]
    nucleon=2*(2*np.sqrt(2))*nn/nu_energy**2
    charged=(2*np.sqrt(2))*cc/(ee*nu_energy)
    expected=-8*np.sqrt(2)/3
    assert abs(nucleon-expected)<2e-12 and abs(charged-expected)<2e-12
    # Spatial twists produce imaginary Euclidean vector tadpoles. A distinct
    # grand-canonical ensemble gives a real density and a different stress tensor.
    controls=[]
    for theta in [0.,.17,pi/3,pi,1.45*pi]:
        v=kernels(0.,theta)[4];S=1j*v*G[3]
        direct=sum((np.trace(g@(GL*PL+GR*PR)@S))**2-np.trace(g@(GL*PL+GR*PR)@S@g@(GL*PL+GR*PR)@S) for g in G).real
        pred=-4*((GL+GR)**2+GL**2+GR**2)*v*v
        assert abs(direct-pred)<8e-16
        controls.append(dict(theta=theta,tadpole=v,contact=direct))
    asym=[]
    for mu in [-1.,-.2,0.,.2,1.]:
        val=quad(lambda p:p*p*(1/(np.exp(p-mu)+1)-1/(np.exp(p+mu)+1)),0,60)[0]/pi**2
        expected_n=mu/3+mu**3/(3*pi*pi);assert abs(val-expected_n)<2e-14
        asym.append([mu,val])
    c=[examples(h) for h in [.1,.19,1.,100.,185.,1e4,5.11e5,1.93e6,5e6]]
    save("wick",dict(massive_leptonic=c,point_split=finite_difference(),real_holonomy=controls,thermal_chemical_potential=asym,
        forward_neutrino_coefficient=nucleon,forward_electron_coefficient=charged,forward_primary_value=expected,
        massless_neutrino_C8=-2*np.sqrt(2)*GF*96*.75*B0**2/MZ**2,photon_C8=C8,
        interpretation="One tree W or Z exchange through two derivatives; all finite winding factors use the same measured-mass subtraction. Finite-temperature index-of-refraction crosscheck uses thermal phases for both species. The physical vacuum uses periodic neutral fields and the charged symmetry angle. Terms with two Fermi vertices and full radiative matching are different perturbative orders and are not included."))
    print("WICK",nucleon,charged,expected,"POINT",finite_difference(),"AT 185",c[4],flush=True)


if __name__=="__main__":main()
