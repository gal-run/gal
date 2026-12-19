"""Separate halo-template interpolation and Fourier assignment in the physical full-box fit."""
import argparse
from copy import copy
import json
from pathlib import Path

import numpy as np
from numba import njit
from scipy.fft import fftn
from scipy.ndimage import map_coordinates

from flamingo_fit import quadrants
from flamingo_modes import cic, lattice
from large_z2_blind import design_for
from large_z2_modes import MASS_BINS, analyze, compare_shapes, normal, projection
from staggered_calibration import as_json
from staggered_halos import halo_table, merge, read_capture
from staggered_operator import Modes, hash_file, read_cube
from staggered_spline import Apertures, FourierSampling, combined


PROBE_MESH=192
MESHES=(96,128)


@njit
def weights(x):
    q=x*x
    return ((1-x)**3/6,(4-6*q+3*q*x)/6,(1+3*x+3*q-3*q*x)/6,q*x/6)


@njit
def deposit_pcs(grid, points, payload, L, shift):
    n=grid.shape[0]
    for i in range(len(points)):
        x,y,z=points[i]*n/L-shift
        ix,iy,iz=int(np.floor(x)),int(np.floor(y)),int(np.floor(z))
        px,py,pz=weights(x-ix),weights(y-iy),weights(z-iz)
        a=payload[i]
        for j in range(4):
            u=(ix+j-1)%n
            for k in range(4):
                v=(iy+k-1)%n
                pair=px[j]*py[k]
                for l in range(4):
                    w=(iz+l-1)%n
                    exposure=pair*pz[l]
                    for m in range(len(a)):
                        grid[u,v,w,m]+=exposure*a[m]


def evaluate_halo_points(field,xyz,L):
    coord=(xyz*(field.shape[0]/L)).T
    return np.column_stack([map_coordinates(field[...,i],coord,order=5,mode="grid-wrap",prefilter=True) for i in range(3)])


def templates(model,coeff,centroid):
    geographic=centroid[:,:3]
    L=model.L
    table=np.empty((len(centroid),4,3))
    table[:,0]=centroid[:,3:6]-evaluate_halo_points(model.grid(coeff,PROBE_MESH),geographic,L)
    scale=(model.k/.10)**2
    in_band=(model.k>=.03)&(model.k<=.10)
    for i in range(3):
        c=coeff.copy()
        c[:3]=0
        c[3:].reshape(2,-1)[:]*=(in_band*scale**i)
        table[:,i+1]=evaluate_halo_points(model.grid(c,PROBE_MESH),geographic,L)
    return table


def project_grid(g,modes):
    n=g.shape[0]
    index=tuple((modes%n).T)
    direction=modes/np.linalg.norm(modes,axis=1,keepdims=True)
    result=np.zeros((len(modes),4),complex)
    for k in range(4):
        for d in range(3):
            a=fftn(g[...,3*k+d])
            result[:,k]+=a[index]*direction[:,d]
    return result


def transform(p,v,modes,n,L,kind):
    g=np.zeros((n,n,n,12))
    if kind=="cic":
        cic(g,np.ascontiguousarray(v.reshape(-1,12)),p,L)
        return project_grid(g,modes)/len(p)
    deposit_pcs(g,p,np.ascontiguousarray(v.reshape(-1,12)),L,0.)
    first=project_grid(g,modes)
    g.fill(0)
    deposit_pcs(g,p,np.ascontiguousarray(v.reshape(-1,12)),L,.5)
    shifted=project_grid(g,modes)*np.exp(-1j*np.pi*modes.sum(axis=1)/n)[:,None]
    f=np.prod(np.sinc(modes/n)**4,axis=1)
    return (first+shifted)/(2*len(p)*f[:,None])


def equations(host,points,modes,L,n,kind):
    groups=quadrants(modes)
    stack=[]
    for lo,hi in MASS_BINS:
        used=(host[:,6]>=lo)&(host[:,6]<hi)
        table=transform(host[used,:3],points[used],modes,n,L,kind)
        records=[]
        for g in range(32):
            p=table[groups==g]
            gram,rhs=normal(p[:,1:],p[:,0])
            records.append(np.vstack((gram,rhs)))
        stack.append(records)
    return np.array(stack)


def replay(root,archive):
    weight=projection(design_for(root))
    result={}
    with np.load(archive,allow_pickle=False) as f:
        for label in ("cic","pcs_interlaced"):
            rows={}
            for i,n in enumerate(("lower_mass","higher_mass")):
                a,b,c=(analyze(f[f"{label}__{k}"][i],weight)
                       for k in ("union_128","union_96","fine_128"))
                rows[n]=dict(mesh_change=compare_shapes(a,b),halo_window=compare_shapes(a,c),
                    node_128=a[0],node_96=b[0])
            result[label]=rows
    return result


def numerical_control(model,host):
    rng=np.random.default_rng(661217)
    section=rng.choice(len(host),4096,replace=False)
    x=host[section,:3]
    top=np.flatnonzero(model.k>.085)
    use=rng.choice(top,48,replace=False)
    sub=copy(model)
    for key in ("index","k","wave","unit"):
        setattr(sub,key,getattr(model,key)[use])
    c=sub.random(rng,250,True)
    exact=sub.at(x,c)
    actual=evaluate_halo_points(sub.grid(c,PROBE_MESH),x,model.L)
    ratio=float(np.linalg.norm(actual-exact)/np.linalg.norm(exact))
    assert ratio<8e-5
    modes=lattice(model.L)
    subset=rng.choice(len(modes),72,replace=False)
    chosen=modes[subset]
    data=rng.normal(size=(len(x),4,3))
    rel=chosen/np.linalg.norm(chosen,axis=1,keepdims=True)
    result=np.einsum("mp,pjd,md->mj",np.exp(-2j*np.pi/model.L*(chosen@x.T)),data,rel)/len(x)
    measured=transform(x,data,chosen,96,model.L,"pcs_interlaced")
    error=float(np.linalg.norm(measured-result)/np.linalg.norm(result))
    assert error<.002
    return dict(interpolation_relative_rms=ratio,assignment_relative_rms_96=error,
                assignment_control_modes=len(chosen),direct_halo_positions=len(x))


def run(root,out,prior):
    L,receipt,center,positions,velocity,halves=read_cube(out/"full-downsample")
    model=Modes(L,0,.10)
    ff=FourierSampling(model)
    native=np.floor(center/L*64).astype(np.int64)
    op=[Apertures(native[cut],positions[cut],L,ff) for cut in halves]
    with np.load(out/"center-coefficients.npz",allow_pickle=False) as old:
        seed=old["physical"][2]
    fitted,info=combined(*op,[velocity[k] for k in halves],initial=seed)
    assert info["converged"]
    del op,positions,center,native,velocity
    np.save(out/"joint-physical-fit.npy",fitted)
    first,_=read_capture(prior/"data")
    second,_=read_capture(prior/"finer-halo")
    both,_=merge(first,second)
    hosts={"fine":halo_table(second),"union":halo_table(both)}
    del first,second,both
    numeric=numerical_control(model,hosts["union"])
    print("MESH_CONTROL",numeric,flush=True)
    mode=lattice(L)
    summary={}
    for name,rows in hosts.items():
        values=templates(model,fitted,rows)
        for mesh in (MESHES if name=="union" else (128,)):
            for method in ("cic","pcs_interlaced"):
                summary[f"{method}__{name}_{mesh}"]=equations(rows,values,mode,L,mesh,method)
                print("MESH_REDUCED",name,mesh,method,flush=True)
    path=out/"halo-mesh-equations.npz"
    np.savez_compressed(path,**summary)
    results=dict(measured=replay(root,path),numerical_control=numeric,particle_fit=info,
        fixed_interpolation_mesh=PROBE_MESH,signed_budget=design_for(root)["required_external_sigma"],
        equations_sha256=hash_file(path),
        scope="The measured velocity coefficients are held fixed. Trilinear template interpolation is replaced with a high-order periodic spline on one fixed mesh. The two halo assignment methods are separately compared on the original mesh pair.")
    as_json(out/"halo-mesh.json",results)
    for mode,check in results["measured"].items():
        print("MESH_RESULT",mode,check["lower_mass"],flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("out",type=Path);p.add_argument("prior",type=Path)
    a=p.parse_args();run(a.root,a.out,a.prior)
