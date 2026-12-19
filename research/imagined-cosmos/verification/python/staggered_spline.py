"""Periodic high-order Fourier sampling of measured FLAMINGO particle apertures."""
from time import monotonic

import numpy as np
from numba import njit
from scipy.fft import fftn, ifftn
from scipy.interpolate import BSpline
from scipy.sparse.linalg import LinearOperator, cg


# Oversample the 64 native cells by two. The centered cardinal degree-nine
# basis has support [-5,5] and frequency response sinc(t)^10.
NATIVE=64
UPSAMPLE=2
GRID=NATIVE*UPSAMPLE
DEGREE=9
BEFORE=DEGREE//2
SUPPORT=DEGREE+UPSAMPLE


@njit
def gather_product(weights):
    m,width,_,s=weights.shape
    spatial=np.zeros((m,s,s,s),np.float32)
    for i in range(m):
        for j in range(width):
            for a in range(s):
                for b in range(s):
                    f=weights[i,j,0,a]*weights[i,j,1,b]/width
                    for c in range(s):
                        spatial[i,a,b,c]+=f*weights[i,j,2,c]
    return spatial


@njit
def packed_grid(weights,origin,n):
    m,z,_,_=weights.shape
    active=np.count_nonzero(weights>1e-9)
    ix=np.empty(active,np.int32)
    raw=np.empty(active,np.float32)
    counts=np.zeros(m,np.int32)
    where=0
    for i in range(m):
        x,y,z0=origin[i]
        begin=where
        total=0.
        for a in range(z):
            for b in range(z):
                prefix=(((x+a)%n)*n+((y+b)%n))*n
                for c in range(z):
                    value=weights[i,a,b,c]
                    if value>1e-9:
                        ix[where]=prefix+((z0+c)%n)
                        raw[where]=value
                        total+=value
                        where+=1
        for j in range(begin,where):
            raw[j]/=total
        counts[i]=where-begin
    return ix,raw,counts


@njit
def gather_at(grid, values, index, pointer):
    n=len(pointer)-1
    result=np.zeros((n,3))
    for i in range(n):
        u,v,w=0.,0.,0.
        for j in range(pointer[i],pointer[i+1]):
            k=values[j]
            col=index[j]
            u+=k*grid[col,0]
            v+=k*grid[col,1]
            w+=k*grid[col,2]
        result[i,0]=u
        result[i,1]=v
        result[i,2]=w
    return result


@njit
def scatter_at(samples, values, index, pointer, n):
    result=np.zeros((n*n*n,3))
    for i in range(len(samples)):
        u,v,w=samples[i]
        for j in range(pointer[i],pointer[i+1]):
            k=values[j]
            col=index[j]
            result[col,0]+=k*u
            result[col,1]+=k*v
            result[col,2]+=k*w
    return result.reshape((n,n,n,3))


class FourierSampling:
    def __init__(self, modes):
        self.modes=modes
        self.pos=tuple((modes.index%GRID).T)
        self.neg=tuple((-modes.index%GRID).T)
        envelope=np.prod(np.sinc(modes.index/GRID)**(DEGREE+1),axis=1)
        assert envelope.min()>.15
        self.unit=modes.unit/envelope[:,None]

    def grid(self, c):
        x,y=c[3:].reshape(2,-1)
        center=(x-1j*y)*.5
        payload=np.empty((GRID,GRID,GRID,3))
        f=np.zeros((GRID,GRID,GRID),complex)
        for k in range(3):
            f[self.pos]=center*self.unit[:,k]
            f[self.neg]=f[self.pos].conj()
            payload[...,k]=ifftn(f,overwrite_x=False).real*(GRID**3)
        return payload

    def adjoint(self, field):
        q=np.zeros(len(self.modes.k),complex)
        for k in range(3):
            s=fftn(field[...,k])
            q+=s[self.pos]*self.unit[:,k]
        return np.r_[np.zeros(3),q.real,-q.imag]


class Apertures:
    def __init__(self, indices, positions, box, transform):
        stamp=monotonic()
        self.model=transform
        origin=indices*UPSAMPLE-BEFORE
        self.samples=len(indices)
        core=BSpline.basis_element(np.arange(DEGREE+2)-(DEGREE+1)/2,extrapolate=False)
        slots=np.arange(SUPPORT)
        pos,w,count=[],[],[]
        for i in range(0,len(indices),384):
            span=slice(i,i+384)
            p=positions[span]*GRID/box-origin[span,None,:]
            q=p[:,:,:,None]-slots[None,None,None,:]
            v=np.nan_to_num(core(q),nan=0.0)
            dense=gather_product(v)
            z,y,x=packed_grid(dense,origin[span],GRID)
            pos.append(z);w.append(y);count.append(x)
        self.indices=np.concatenate(pos)
        self.weights=np.concatenate(w)
        self.pointer=np.r_[0,np.cumsum(np.concatenate(count))]
        assert len(self.indices)==len(self.weights)==self.pointer[-1]
        self.prepare_seconds=monotonic()-stamp
        self.mean_stencil=len(self.weights)/self.samples

    @property
    def count(self):
        return self.samples

    def project_grid(self, grid):
        return gather_at(grid.reshape(-1,3),self.weights,self.indices,self.pointer)

    def push_grid(self, values):
        return scatter_at(values,self.weights,self.indices,self.pointer,GRID)

    def forward(self, coefficients):
        return self.project_grid(self.model.grid(coefficients))+coefficients[:3]

    def transpose(self, values):
        q=self.model.adjoint(self.push_grid(values))
        q[:3]=values.sum(axis=0)
        return q


def combined(first,second,rhs,initial=None,limit=95,relative_target=2e-7):
    operators=(first,) if second is None else (first,second)
    fields=(rhs[0],) if second is None else rhs
    transform=first.model
    m=transform.modes.coefficients
    total=sum(d.count for d in operators)
    def product(coeff):
        grid=transform.grid(coeff)
        spread=np.zeros_like(grid)
        moment=np.zeros(3)
        for op in operators:
            sampled=op.project_grid(grid)+coeff[:3]
            spread+=op.push_grid(sampled)
            moment+=sampled.sum(axis=0)
        ans=transform.adjoint(spread)
        ans[:3]=moment
        return ans/(total/2)
    accum=None
    for op,y in zip(operators,fields):
        q=op.push_grid(y)
        if accum is None:
            accum=q
        else:
            accum+=q
    right=transform.adjoint(accum)
    right[:3]=sum(y.sum(axis=0) for y in fields)
    right/=total/2
    del accum
    model=LinearOperator((m,m),matvec=product,dtype=float)
    cycles=[]
    t=monotonic()
    c,flag=cg(model,right,x0=initial,rtol=relative_target,atol=0,maxiter=limit,callback=lambda _:cycles.append(1))
    rel=np.linalg.norm(product(c)-right)/np.linalg.norm(right)
    if flag<0 or not np.isfinite(rel):
        raise ArithmeticError("Fourier normal equations did not give a finite iterate")
    return c,dict(converged=bool(flag==0),iterations=len(cycles),relative_normal_residual=float(rel),
                  relative_target=relative_target,solve_seconds=monotonic()-t,
                  support_sites=total,iteration_cap=limit)
