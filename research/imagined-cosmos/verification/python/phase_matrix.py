"""Measured charged-lepton-basis neutrino matrix and a fixed-magnitude phase circle. Squared masses in eV²."""
from pathlib import Path
import json
import numpy as np
from scipy.integrate import quad
from scipy.linalg import eigvalsh
from scipy.optimize import brentq

V=Path(__file__).resolve().parents[1]
INPUT=json.loads((V/"inputs/phase-inputs.json").read_text())

def save(name,payload):
    (V/"results"/("phase-"+name+".json")).write_text(json.dumps(payload,indent=2,sort_keys=True,allow_nan=False,default=lambda x:x.item())+"\n")

def reference():
    d=INPUT["comparison_only"]
    return 3*(d["Mbar_eV"]*d["reference_H0"]*d["hbar_eVs"]/d["Mpc_km"])**2*d["Omega_Lambda"]

def mixing(order,s23=None,delta=None,s12=None,s13=None,d21=None,d32=None):
    a=INPUT[order];solar=INPUT["solar"]
    d21=solar["d21"] if d21 is None else d21;d32=a["d32"] if d32 is None else d32
    s12=solar["s12"] if s12 is None else s12
    s13=(1-np.sqrt(1-a["sin2_2theta13"]))/2 if s13 is None else s13
    s23=a["s23"] if s23 is None else s23
    delta=a["delta_pi"]*np.pi if delta is None else delta
    S1,S2,S3=np.sqrt([s12,s23,s13]);C1,C2,C3=np.sqrt(1-np.array([s12,s23,s13]));z=np.exp(1j*delta)
    U=np.array([[C1*C3,S1*C3,S3*z.conjugate()],
                [-S1*C2-C1*S2*S3*z,C1*C2-S1*S2*S3*z,S2*C3],
                [S1*S2-C1*C2*S3*z,-C1*S2-S1*C2*S3*z,C2*C3]])
    offsets=np.array([0.,d21,d21+d32]);offsets-=min(offsets)
    return U,offsets

class Phase:
    def __init__(self,order,**data):
        self.order=order;self.U,self.offset=mixing(order,**data)
        A=(self.U*self.offset)@self.U.conj().T
        self.diag=np.diag(A).real.copy()
        self.a,self.b,self.c=[abs(A[i,j]) for i,j in [(0,1),(1,2),(2,0)]]
        self.z=A[0,1]*A[1,2]*A[2,0];self.theta=np.angle(self.z)
        self.B=2*abs(self.z);self.cos=self.z.real/abs(self.z)
        self.scale=float(np.ptp(self.offset))
        self.shift=max(0.,-self.eigen(np.pi,0.)[0])
        self.J=(self.U[0,0]*self.U[1,1]*self.U[0,1].conjugate()*self.U[1,0].conjugate()).imag
    def A(self,theta,shift):
        a,b,c=self.a,self.b,self.c*np.exp(1j*theta)
        return np.diag(self.diag+shift)+np.array([[0,a,c.conjugate()],[a,0,b],[c,b,0]])
    def eigen(self,theta,shift):
        return eigvalsh(self.A(theta,shift))
    def labels(self,theta,shift):
        e=self.eigen(theta,shift)
        return e if self.order=="normal" else e[[1,2,0]]
    def beta(self,shift):
        return np.sqrt(self.diag[0]+shift)
    def roots(self,x,s):
        e=self.eigen(np.arccos(np.clip(x,-1,1)),s)/self.scale
        if min(e)<-2e-10:raise ValueError("nonpositive phase point")
        return np.maximum(e,0.)
    def gap(self,x,s,g=2,xref=1.):
        """V(x)-V(xref), with adaptive Euclidean radial integration and no counterterm."""
        if x==xref:return 0.
        if x>xref:return -self.gap(xref,s,g,x)
        d=self.scale;B=self.B*(xref-x)/d**3
        e=self.roots(x,s)
        def integrand(t):return t*np.log1p(B/((t+e[0])*(t+e[1])*(t+e[2])))
        val=quad(integrand,0,np.inf,epsrel=1.5e-11,epsabs=1e-26,limit=200)[0]
        return g*d*d*val/(32*np.pi**2)
    def derivative_x(self,x,s,g=2,n=1):
        e=self.roots(x,s);d=self.scale
        def f(t):return t/((t+e[0])*(t+e[1])*(t+e[2]))**n
        val=quad(f,0,np.inf,epsrel=3e-11,epsabs=2e-18,limit=200)[0]
        from math import factorial
        return g*d*d*(-1)**n*factorial(n-1)*(self.B/d**3)**n*val/(32*np.pi**2)
    def match(self,x,g=2,ratio=1.):
        target=reference()*ratio
        if self.gap(x,self.shift,g)<target:return None
        high=max(self.shift+.1,1.)
        while self.gap(x,high,g)>target:high*=4
        return brentq(lambda s:self.gap(x,s,g)/target-1,self.shift,high,xtol=1e-16,rtol=1e-13)
