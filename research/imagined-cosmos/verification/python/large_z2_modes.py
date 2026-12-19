"""Calibrate same-location velocity transfers and test a two-reference estimator."""
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

from flamingo_modes import cic, divide_and_fill, lattice, longitudinal, spectrum
from flamingo_fit import quadrants
from sahyadri_projection import archived_weight, jackknife

MASS_BINS=((5e11,1e12),(1e12,2e12))
POLY_ORDERS=(0,2,4)

def deposit_points(points,vel,n,L,weights=None):
    grid=np.zeros((n,n,n,4))
    wt=np.ones(len(points)) if weights is None else weights
    for i in range(0,len(points),65536):
        s=slice(i,i+65536)
        a=np.empty((len(points[s]),4))
        a[:,0]=wt[s]
        a[:,1:]=wt[s,None]*vel[s]
        cic(grid,a,points[s],L)
    np.testing.assert_allclose(grid[...,0].sum(),wt.sum(),rtol=2e-13)
    return grid

def gather(directory,rounds):
    """Materialize one mean per acquired block and audit every archived chunk."""
    from hashlib import file_digest
    plan=np.load(directory/"matter-plan.npz",allow_pickle=False)
    L=float(plan["box"])
    centers=plan["cells"]
    rows=[]
    for r in range(2*rounds):
        doc=json.loads((directory/f"matter-{r:02d}.json").read_text())
        assert doc["split"]==r%2
        xx=[];vv=[];ii=[];radii=[]
        for info in doc["files"]:
            f=directory/info["file"]
            with f.open("rb") as stream:
                assert file_digest(stream,"sha256").hexdigest()==info["sha256"]
            with np.load(f,allow_pickle=False) as t:
                a=t["positions"]
                v=t["velocities"]
                j=t["cell_id"]
                off=(a-centers[j,None]+L/2)%L-L/2
                x=(centers[j]+off.mean(axis=1))%L
                delta=off-off.mean(axis=1,keepdims=True)
                radii.append(np.max(np.linalg.norm(delta,axis=2),axis=1))
                xx.append(x)
                vv.append(v.mean(axis=1,dtype=float))
                ii.append(j)
        rows.append((np.concatenate(xx),np.concatenate(vv),np.concatenate(ii),np.concatenate(radii)))
    all_ids=np.concatenate([row[2] for row in rows])
    assert len(np.unique(all_ids))==len(all_ids)
    halves=[]
    for i in (0,1):
        halves.append(tuple(np.concatenate([x[j] for x in rows[i::2]]) for j in range(4)))
    return L,halves

def cuts(directory):
    position=[];velocity=[];mass=[];ids=[];block=[]
    doc=json.loads((directory/"halo-receipt.json").read_text())
    from hashlib import file_digest
    for j,row in enumerate(doc["files"]):
        file=directory/row["file"]
        with file.open("rb") as stream:
            assert file_digest(stream,"sha256").hexdigest()==row["sha256"]
        with np.load(file,allow_pickle=False) as t:
            position.append(t["positions"]);velocity.append(t["velocities"]);mass.append(t["mass"]);ids.append(t["index"])
            block.append(np.full(len(t["mass"]),j))
    arr=np.column_stack([np.vstack(position),np.vstack(velocity),np.concatenate(mass),np.concatenate(block)])
    rows=np.concatenate(ids)
    assert len(np.unique(rows))==len(rows)
    return arr,doc

def sample_grid(v,p,L):
    n=v.shape[0]
    where=(p*(n/L)).T
    return np.stack([map_coordinates(v[...,i],where,order=1,mode="grid-wrap",prefilter=False) for i in range(3)],axis=1)

def midpoint_grid(x,v,n,L):
    # Periodic interpolation of per-site means. Distances, never velocities,
    # set the weights. Track the gaps physically as well as integer occupancy.
    tree=cKDTree(x%L,boxsize=L)
    out=np.empty((n,n,n,3))
    closest=np.empty((n,n,n))
    y,z=np.meshgrid(np.arange(n),np.arange(n),indexing="ij")
    plane=np.column_stack([np.zeros(n*n),y.ravel(),z.ravel()])
    for i in range(n):
        plane[:,0]=i
        dist,j=tree.query(plane*(L/n),k=8,workers=2)
        w=1/np.maximum(dist,1.)**2
        weights=w/w.sum(axis=1,keepdims=True)
        out[i]=np.einsum("nk,nki->ni",weights,v[j]).reshape(n,n,3)
        closest[i]=dist[:,0].reshape(n,n)
    return out,np.percentile(closest,[50,90,99]).tolist()

def reconstruct(halves,n,L,kind):
    rows=[]
    aux=[]
    for x,v,ids,radii in [*halves,tuple(np.concatenate([a[j] for a in halves]) for j in range(4))]:
        g=deposit_points(x,v,n,L)
        empty=float((g[...,0]==0).mean())
        if kind=="cic":
            arr,_=divide_and_fill(g)
            gaps=None
        elif kind=="distance":
            arr,gaps=midpoint_grid(x,v,n,L)
        elif kind in ("fourier_low","fourier_high"):
            from large_z2_fourier import solve_field
            arr,solver=solve_field(x,v,L,n,.002 if kind=="fourier_low" else .02)
            gaps=None
        else:
            raise ValueError(kind)
        rows.append(arr)
        aux.append(dict(empty_before_interpolation=empty,nearest_site_distance_hmpc=gaps,
                        sites=len(x),median_site_radius_hmpc=float(np.median(radii)),
                        solver=solver if kind.startswith("fourier") else None))
    return rows,aux

def templates(grid,xyz,L):
    n=grid.shape[0]
    sf=np.fft.fftfreq(n)*n*(2*np.pi/L)
    sr=np.fft.rfftfreq(n)*n*(2*np.pi/L)
    k2=sf[:,None,None]**2+sf[None,:,None]**2+sr[None,None,:]**2
    accept=(k2>=.03**2)&(k2<=.10**2)
    result=np.empty((len(xyz),4,3))
    result[:,0]=sample_grid(grid,xyz,L)
    for d in range(3):
        v=grid[...,d]
        src=np.fft.rfftn(v)
        for j in range(3):
            f=np.fft.irfftn(src*accept*(k2/.10**2)**j,s=v.shape,axes=(0,1,2))
            result[:,1+j,d]=map_coordinates(f,(xyz*(n/L)).T,order=1,mode="grid-wrap",prefilter=False)
    return result

def summarize_templates(fields,haloes,L,modes,mass_bins=MASS_BINS):
    n=fields[0].shape[0]
    xyz=haloes[:,:3]%L
    estimates=[]
    matter=[]
    masks=[(haloes[:,6]>=lo)&(haloes[:,6]<hi) for lo,hi in mass_bins]
    for field in fields:
        t=templates(field,xyz,L)
        t[:,0]=haloes[:,3:6]-t[:,0]
        measured=[]
        for m in masks:
            assert m.sum()>100
            band=[]
            for j in range(4):
                g=np.zeros((n,n,n,3))
                cic(g,t[m,j,:].copy(),xyz[m],L)
                band.append(longitudinal(spectrum(g,modes),modes)/m.sum())
            measured.append(np.asarray(band).T)
        estimates.append(measured)
        matter.append(longitudinal(spectrum(field,modes),modes)/n**3)
    return np.asarray(estimates),np.asarray(matter)

def normal(x,y,instrument=None):
    if instrument is None:
        instrument=x
    h=np.real(instrument.conj().T@x)
    g=np.real(instrument.conj().T@y)
    return h,g

def by_block(modes,estimates,matter,L):
    """Keep exact per-direction normal equations, cross equations and matter powers."""
    group=quadrants(modes)
    k=2*np.pi*np.linalg.norm(modes,axis=1)/L
    bands=np.digitize(k,[.05,.07,.085])
    out=np.zeros((2,4,32,4,3))
    # each estimator: three Gram columns and one right-hand side row
    for pop in (0,1):
        q=estimates[:,pop]
        for j in range(32):
            idx=group==j
            for method,(a,b) in enumerate([(0,0),(1,1),(2,2)]):
                H,g=normal(q[a,idx,1:],q[a,idx,0],q[b,idx,1:])
                out[pop,method,j]=np.vstack([H,g])
            h1,g1=normal(q[0,idx,1:],q[0,idx,0],q[1,idx,1:])
            h2,g2=normal(q[1,idx,1:],q[1,idx,0],q[0,idx,1:])
            out[pop,3,j]=np.vstack([(h1+h2)/2,(g1+g2)/2])
    coherence=[]
    for b in range(4):
        idx=bands==b
        a,c=matter[:2,idx]
        coherence.append([int(idx.sum()),float(np.vdot(a,c).real/np.linalg.norm(a)/np.linalg.norm(c))])
    return out,coherence

def fit(stats):
    H=stats[:3]
    rhs=stats[3]
    sv=np.linalg.svd(H,compute_uv=False)
    ratio=float(sv[-1]/sv[0])
    a,v=np.linalg.eigh(H)
    valid=(ratio>1e-9 and a.min()>0)
    return (np.linalg.solve(H,rhs) if valid else np.full(3,np.nan)),ratio

def projection(design):
    epochs=np.array([0.,.5,1.,1.5,2.,2.2559480881413783])
    x,exact,first=archived_weight(design,epochs)
    assert epochs[4]==2.
    return x,exact[:,4],first[4],epochs

def endpoint(beta,x,weight):
    y=1+beta@np.stack([np.ones(len(x)),x**2,x**4])
    if np.min(y)<=0 or not np.isfinite(y).all():
        return np.nan
    return float(np.log(y)@weight)

def analyze(blocks,weights,inverse=False):
    x,w,_,_=weights
    summed=blocks.sum(axis=0)
    beta,condition=fit(summed)
    sign=-1 if inverse else 1
    point=sign*endpoint(beta,x,w)
    states=sign*np.array([endpoint(fit(summed-b)[0],x,w) for b in blocks])
    if not np.isfinite(point) or not np.isfinite(states).all():
        return dict(valid=False,relative_min_singular_value=condition),states
    return dict(valid=True,node_B=point,sigma_node_B=jackknife(states),
                transfer_coefficients=beta.tolist(),relative_min_singular_value=condition),states

def compare_shapes(a,b):
    ea,ej=a
    eb,bj=b
    if not ea.get("valid") or not eb.get("valid"):
        return dict(valid=False)
    dist=float(ea["node_B"]-eb["node_B"])
    err=jackknife(ej-bj)
    return dict(valid=True,node_difference=dist,paired_sigma=err,upper_abs_approx95=abs(dist)+1.96*err)
