"""Periodic long-wave and short-wave observation operators at particle and halo sites."""
from copy import copy

import numpy as np
from scipy.fft import fftn, ifftn
from scipy.interpolate import BSpline

from staggered_operator import Modes
from staggered_spline import DEGREE, gather_at, gather_product, packed_grid, scatter_at


def restricted(modes, indices):
    out=copy(modes)
    for k in ("index","k","wave","unit"):
        setattr(out,k,getattr(modes,k)[indices])
    return out


def mode_multiplier(modes):
    k=modes.k
    accepted=(k>=.03)&(k<=.10)
    v=np.array([accepted*(k/.10)**p for p in (0,2,4)])
    return np.column_stack((np.zeros((3,3)),v,v))


class Fourier:
    def __init__(self,modes):
        self.modes=modes
        target=modes.L*modes.k.max()/1.39
        self.n=max(16,1<<int(np.ceil(np.log2(target))))
        n=self.n
        assert n>2*np.abs(modes.index).max()
        self.pos=tuple((modes.index%n).T)
        self.neg=tuple((-modes.index%n).T)
        envelope=np.prod(np.sinc(modes.index/n)**(DEGREE+1),axis=1)
        self.direction=modes.unit/envelope[:,None]

    def field(self,c):
        n=self.n
        a,b=c[3:].reshape(2,-1)
        amp=.5*(a-1j*b)
        out=np.empty((n,n,n,3))
        work=np.zeros((n,n,n),complex)
        for j in range(3):
            work[self.pos]=amp*self.direction[:,j]
            work[self.neg]=work[self.pos].conj()
            out[...,j]=ifftn(work).real*n**3
        return out

    def transpose(self,g):
        q=np.zeros(len(self.modes.k),complex)
        for j in range(3):
            v=fftn(g[...,j])
            q+=v[self.pos]*self.direction[:,j]
        return np.r_[np.zeros(3),q.real,-q.imag]


class Sample:
    def __init__(self,positions,transform):
        self.base=transform
        box=transform.modes.L
        if positions.ndim==2:
            positions=positions[:,None,:]
        self.centroid=positions.mean(axis=1)
        t=positions*(transform.n/box)
        base=np.floor(t.min(axis=1)).astype(np.int64)-DEGREE//2
        span=np.floor(t.max(axis=1)).astype(np.int64)-base
        width=int(span.max()+DEGREE//2+2)
        assert DEGREE+1<=width<=DEGREE+8,(width,transform.n)
        self.count=len(t)
        spline=BSpline.basis_element(np.arange(DEGREE+2)-(DEGREE+1)/2,extrapolate=False)
        slots=np.arange(width)
        idx=[];weights=[];counts=[]
        for i in range(0,len(t),384):
            sel=slice(i,i+384)
            u=t[sel]-base[sel,None]
            raw=np.nan_to_num(spline(u[:,:,:,None]-slots[None,None,None]),nan=0)
            dense=gather_product(raw)
            at,w,n=packed_grid(dense,base[sel],transform.n)
            idx.append(at);weights.append(w);counts.append(n)
        self.index=np.concatenate(idx)
        self.weights=np.concatenate(weights)
        self.pointer=np.r_[0,np.cumsum(np.concatenate(counts))]
        assert self.pointer[-1]==len(self.weights)==len(self.index)
        self.cells=np.ravel_multi_index(np.minimum((self.centroid/box*4).astype(np.int64),3).T,(4,)*3)

    def forward(self,c):
        g=self.base.field(c).reshape(-1,3)
        return gather_at(g,self.weights,self.index,self.pointer)+c[:3]

    def transpose(self,a):
        a=np.ascontiguousarray(a)
        back=scatter_at(a,self.weights,self.index,self.pointer,self.base.n)
        q=self.base.transpose(back)
        q[:3]=a.sum(axis=0)
        return q


def inspect(positions,L,upper=.182):
    rng=np.random.default_rng(7284)
    m=Modes(L,0,upper)
    use=np.flatnonzero(m.k>.89*upper)
    narrow=restricted(m,rng.choice(use,24,replace=False))
    c=narrow.random(rng,250,False)
    s=Sample(positions,Fourier(narrow))
    actual=s.forward(c)
    exact=narrow.at(positions,c)
    rng_out=rng.normal(size=actual.shape)
    t1=np.sum(rng_out*actual)
    t2=np.sum(c*s.transpose(rng_out))
    error=np.linalg.norm(actual-exact)/np.linalg.norm(exact)
    rel=abs(t1-t2)/max(abs(t1),abs(t2),1.)
    assert error<1e-5 and rel<3e-12
    return dict(relative_rms=float(error),adjoint_relative_error=float(rel),
                checked_sites=len(positions),grid=s.base.n)
