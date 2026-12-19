"""Exact Fourier averages and independent staggered-grid fits in a measured subcube."""
from hashlib import file_digest
import json
from pathlib import Path

import numpy as np
from scipy.linalg import cho_factor, cho_solve, eigh

from staggered_alias import OFFSETS


def hash_file(path):
    with path.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()


def read_cube(path):
    receipt=json.loads((path/"receipt.json").read_text())
    assert hash_file(path/"selection.npz")==receipt["selected_sha256"]
    columns={k:[] for k in ("ids","native_indices","starts","center","positions","velocities","cached")}
    for row in receipt["files"]:
        name=path/row["file"]
        assert hash_file(name)==row["sha256"]
        with np.load(name,allow_pickle=False) as file:
            for k in columns:
                columns[k].append(file[k])
    data={k:np.concatenate(v) for k,v in columns.items()}
    xyz=data["native_indices"]
    side=receipt["cube_native_cells_per_side"]
    assert len(np.unique(xyz,axis=0))==side**3==receipt["site_count"]
    lower=receipt["cube_from_native_index"]
    assert xyz.min()==lower and xyz.max()==lower+side-1
    with np.load(path/"selection.npz",allow_pickle=False) as frozen:
        for key in ("ids","native_indices","starts"):
            np.testing.assert_array_equal(data[key],frozen[key])
    physical_spacing=receipt["full_box_hmpc"]/64
    L=physical_spacing*side
    np.testing.assert_allclose(data["center"],(xyz+.5)*physical_spacing,atol=1e-6,rtol=0)
    particles=data["positions"].astype(float)-lower*physical_spacing
    center=(xyz-lower+.5)*physical_spacing
    if side==64:
        # Archive positions use float32. An interior value can round up
        # to the periodic upper boundary while belonging to the last cell.
        fp32_unit=float(np.spacing(np.float32(L)))
        assert np.all((particles>=-fp32_unit)&(particles<=L+fp32_unit))
        adjusted=int(np.count_nonzero((particles<0)|(particles>=L)))
        receipt["rounded_box_boundary_coordinates"]=adjusted
        particles=np.clip(particles,0.,np.nextafter(L,0.))
    else:
        assert np.all((particles>=0)&(particles<L))
    parity=xyz[:,None,:]%2
    first=np.any(np.all(parity==OFFSETS[None],axis=-1),axis=-1)
    assert int(first.sum())==int((~first).sum())==receipt["sites_per_split"]
    return L,receipt,center,particles,data["velocities"].astype(float).mean(axis=1),(first,~first)


class Modes:
    def __init__(self, L, low, high):
        n=int(np.ceil(high*L/(2*np.pi)))
        grid=np.arange(-n,n+1)
        index=np.stack(np.meshgrid(grid,grid,grid,indexing="ij"),axis=-1).reshape(-1,3)
        k=np.linalg.norm(index,axis=1)*(2*np.pi/L)
        conjugate=(index[:,0]>0)|((index[:,0]==0)&(index[:,1]>0))|((index[:,0]==0)&(index[:,1]==0)&(index[:,2]>0))
        keep=conjugate&(k>low)&(k<=high)
        self.L=L
        self.index=index[keep]
        self.k=k[keep]
        self.wave=self.index*(2*np.pi/L)
        self.unit=self.wave/self.k[:,None]

    @property
    def coefficients(self):
        return 3+2*len(self.k)

    def scalars(self, positions):
        if positions.ndim==2:
            phase=positions@self.wave.T
            return np.cos(phase),np.sin(phase)
        assert positions.ndim==3
        n,w,_=positions.shape
        phase=(positions.reshape(-1,3)@self.wave.T).reshape(n,w,-1)
        return np.cos(phase).mean(axis=1),np.sin(phase).mean(axis=1)

    def matrix(self, positions):
        n=len(positions)
        m=len(self.k)
        output=np.zeros((n,3,self.coefficients))
        output[:,:,:3]=np.eye(3)
        for i in range(0,n,96):
            segment=slice(i,i+96)
            re,im=self.scalars(positions[segment])
            output[segment,:,3:3+m]=np.einsum("pm,mi->pim",re,self.unit)
            output[segment,:,3+m:]=np.einsum("pm,mi->pim",im,self.unit)
        return output.reshape(-1,self.coefficients)

    def at(self, positions, coefficients):
        c,d=coefficients[3:].reshape(2,-1)
        ac=self.unit*c[:,None]
        ad=self.unit*d[:,None]
        velocity=np.empty((len(positions),3))
        for i in range(0,len(positions),64):
            sel=slice(i,i+64)
            a,b=self.scalars(positions[sel])
            velocity[sel]=coefficients[:3]+a@ac+b@ad
        return velocity

    def grid(self, coeff, n):
        assert n>2*np.max(np.abs(self.index))
        pos=tuple((self.index % n).T)
        neg=tuple((-self.index % n).T)
        a,b=coeff[3:].reshape(2,-1)
        values=(a-1j*b)*.5
        field=np.empty((n,n,n,3))
        spectrum=np.zeros((n,n,n),dtype=np.complex128)
        for j in range(3):
            spectrum[pos]=values*self.unit[:,j]
            spectrum[neg]=spectrum[pos].conj()
            field[...,j]=np.fft.ifftn(spectrum).real*n**3+coeff[j]
        return field

    def random(self, rng, rms, smooth):
        if smooth:
            k=self.k
            factor=np.sqrt(np.maximum(k,.004)**-.98/(1+(k/.021)**2.4)**1.7)
        else:
            factor=np.ones_like(self.k)
        a=rng.normal(size=(2,len(self.k)))*factor
        a*=rms/np.sqrt(np.sum(a*a)/6)
        return np.r_[np.zeros(3),a.ravel()]


def condition(normal):
    diag=np.sqrt(normal.diagonal())
    normalized=normal/diag[:,None]/diag[None,:]
    dim=len(normalized)
    lo=float(eigh(normalized,subset_by_index=(0,0),eigvals_only=True)[0])
    hi=float(eigh(normalized,subset_by_index=(dim-1,dim-1),eigvals_only=True)[0])
    return dict(relative_min_singular=float(np.sqrt(max(lo,0)/hi)),full_numerical_rank=bool(lo>hi*1e-16),
                normalized_extreme_eigenvalues=[lo,hi],columns=dim)


def projects(model, places, halves, signals, independent_rhs=None):
    normal=[]
    rhs=[]
    coef=[]
    residual=[]
    conditions=[]
    independent=None
    for i,selection in enumerate(halves):
        x=model.matrix(places[selection])
        y=signals[selection].reshape(x.shape[0],-1)
        g=x.T@x
        r=x.T@y
        sol=cho_solve(cho_factor(g),r)
        cond=condition(g)
        assert cond["full_numerical_rank"]
        normal.append(g);rhs.append(r);coef.append(sol)
        residual.append(np.sqrt(np.mean((x@sol-y)**2,axis=0)).tolist())
        conditions.append(cond)
        if independent_rhs is not None and i==0:
            ref,_,rank,_=np.linalg.lstsq(x,y[:,independent_rhs],rcond=None)
            assert rank==x.shape[1]
            err=np.linalg.norm(ref-sol[:,independent_rhs])/np.linalg.norm(ref)
            assert err<2e-9
            independent=dict(relative_qr_svd_agreement=float(err),rank=int(rank),rows=len(x))
    coef.append(cho_solve(cho_factor(normal[0]+normal[1]),rhs[0]+rhs[1]))
    return np.asarray(coef),dict(rank=conditions,residual_rms_by_signal=residual,independent_solver=independent)


def coherence(modes,left,right):
    a=(left[3:].reshape(2,-1)[0]-1j*left[3:].reshape(2,-1)[1])
    b=(right[3:].reshape(2,-1)[0]-1j*right[3:].reshape(2,-1)[1])
    bands=(.03,.05,.07,.085,.10)
    out=[]
    for lo,hi in zip(bands[:-1],bands[1:]):
        use=(modes.k>=lo)&(modes.k<hi)
        k1,k2=a[use],b[use]
        out.append([int(use.sum()),float(np.real(np.vdot(k1,k2))/np.linalg.norm(k1)/np.linalg.norm(k2))])
    return out
