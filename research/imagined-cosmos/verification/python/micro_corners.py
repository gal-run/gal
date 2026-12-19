"""Sharper source ranges with interval derivatives and independently evaluated oscillation corners."""
from functools import lru_cache
from decimal import Decimal
from flint import arb
import numpy as np
from scipy.optimize import brentq
from micro_certificate import Q,PI,B,N,SCALE,node,ratios,enclosure
from micro_rankcert import root_range,s51
from micro_thermal import save,read
from micro_inverse import sectors,near
from micro_neutrino import masses


def moments(ylo,yhi):
    if yhi==0:return B,Q(0),Q(0),Q(0)
    values=[]
    for q in ([ylo] if ylo==yhi else [ylo,yhi]):
        y=q
        vals=[Q(0) for _ in range(4)]
        for n in range(1,41):
            x=n*y;k0=x.bessel_k(0);k1=x.bessel_k(1)
            for z,t in enumerate([x*x*k0+2*x*k1,x**3*k1,x**4*k0,x**5*k1]):
                vals[z]+=t/n**4
        # Exponential majorant using K_v(t)<=exp(-t/2)K_v(t/2).
        for z,(p,v) in enumerate([(2,2),(3,1),(4,0),(5,1)]):
            import math
            tail=2**(2*p-1)*math.factorial(p-1)*(-41*y/2).exp()/(3*40**3)
            vals[z]=vals[z].union(vals[z]+tail)/(2*PI**2)
        values.append((y,vals))
    a,v=values[0];b,u=values[-1]
    return [u[0].union(v[0]),(a**2*u[1]/b**2).union(b**2*v[1]/a**2),
            (a**4*u[2]/b**4).union(b**4*v[2]/a**4),(a**4*u[3]/b**4).union(b**4*v[3]/a**4)]


@lru_cache(None)
def exactpoint(i):
    z=Q(i)/16384
    return moments(z,z)


def strict_mom(y):
    if y==0:return (B,Q(0),Q(0),Q(0))
    # Rounding to an exact binary lattice is enclosed by explicit integer endpoints.
    g=16384;a=(y.lower()*g).floor().unique_fmpz();b=(y.upper()*g).ceil().unique_fmpz()
    ax,bx=Q(int(a))/g,Q(int(b))/g
    v=exactpoint(int(a));u=exactpoint(int(b))
    return [u[0].union(v[0]),(ax**2*u[1]/bx**2).union(bx**2*v[1]/ax**2),
            (ax**4*u[2]/bx**4).union(bx**4*v[2]/ax**4),(ax**4*u[3]/bx**4).union(bx**4*v[3]/ax**4)]


def local_bounds(order,weights,params,seed):
    m,top=ratios(order,0,0,*params)
    def eval_(t):
        rows=[(g,strict_mom(z/t)) for g,z in zip(weights,m)]
        c=-4*B+sum(g*u[0] for g,u in rows);L=sum(g*u[1] for g,u in rows);S=sum(g*u[2] for g,u in rows)
        return -72*c-16*L+S,rows,L,S
    low,high=Q(seed)*Q(".94"),Q(seed)*Q("1.06")
    assert eval_(low)[0]>0 and eval_(high)[0]<0
    endpoints=[]
    for pos in [True,False]:
        a,b=low,high
        # Fast enclosure using the already certified low-resolution moments.
        # Newton refinements at the centre are separated from parameter variation.
        for _ in range(16):
            t=(a+b)/2
            gap=eval_(t)[0]
            if (gap>0 if pos else not gap<0):a=t
            else:b=t
        endpoints.append(a if pos else b)
    t=endpoints[0].union(endpoints[1]);_,rows,L,S=eval_(t);h4=t**4*top**2
    P=[g*(40*v[1]+20*v[2]-v[3]) for g,v in rows];Psum=sum(P)
    assert Psum>0
    u=[h4*(g*(2*v[1]+v[2]/2)-Q(2)/3*(S+2*L)*d/Psum) for (g,v),d in zip(rows,P)]
    sq=[x*x*top for x in m]
    if order=="normal":ds=(u[1]/sq[1]+u[2]/sq[2])/2;da=u[2]/sq[2]/2
    else:ds=-u[0]/sq[0]/2;da=(u[0]/sq[0]+u[1]/sq[1])/2
    rho=h4*(4*L-S)/24
    return rho,ds,da


def main():
    broad=read("results","micro-rankbounds")["roots"]
    out={}
    for order,al,au in [("normal",.0024,.00247),("inverted",.00245,.00252)]:
        light=0 if order=="normal" else 2
        for name,w in [(tag,[2 if j=="M" else 4 for j in tag]) for tag in ["MMM","MMD","MDM","MDD","DMM","DMD","DDM","DDD"]]:
            if w[light]==4:continue
            para=(.0000738,.0000762,al,au)
            existing=(order+"_Majorana" if name=="MMM" else order+"_Dirac2" if sum(w)==10 else None)
            global_isolation=broad[existing] if existing else root_range(order,w,para)
            seed=near(masses(order,.000075,(al+au)/2),np.array(w),5)[0]["h_eV"]/max(masses(order,.000075,(al+au)/2))
            # The intervals of the source derivatives establish where extrema occur
            # or give a Lipschitz envelope around every sub-box centre.
            full=[];grads=[]
            for i in range(2):
                for j in range(2):
                    s,d=para[:2];a,b=para[2:]
                    sl,su=s+(d-s)*i/2,s+(d-s)*(i+1)/2
                    aa,ab=a+(b-a)*j/2,a+(b-a)*(j+1)/2
                    v,ds,da=local_bounds(order,w,[sl,su,aa,ab],seed)
                    grads.append([str(ds),str(da)])
                    if (ds>0 or ds<0) and (da>0 or da<0):
                        extrema=[]
                        for lower in (True,False):
                            sz=sl if (ds>0)==lower else su
                            az=aa if (da>0)==lower else ab
                            pt=local_bounds(order,w,[sz,sz,az,az],seed)[0]
                            extrema.append(pt)
                        v=extrema[0].union(extrema[1])
                    else:
                        mid=local_bounds(order,w,[(sl+su)/2]*2+[(aa+ab)/2]*2,seed)[0]
                        wide=abs(ds)*Q(str(su-sl))/2+abs(da)*Q(str(ab-aa))/2
                        v=(mid-wide).union(mid+wide)
                    full.append(v)
            band=full[0]
            for v in full[1:]:band=band.union(v)
            central=local_bounds(order,w,[.000075,.000075,(.00243 if order=="normal" else .00248)] + [(.00243 if order=="normal" else .00248)],seed)[0]
            out[order+"_"+name]=dict(density_eV4=str(band),lower=float(band.lower())-1e-22,upper=float(band.upper())+1e-22,
                 central=str(central),gradient_boxes=grads,global_isolation=global_isolation["ambiguous_t_bracket"])
            print("CORNER",order,name,out[order+"_"+name]["lower"],out[order+"_"+name]["upper"],flush=True)
    save("corners",dict(sectors=out,method="Monotonicity of B,L/y²,S/y⁴,J/y⁴ with outward-rounded finite images; interval derivative of the implicit fifth frequency and 2×2 subdivision of the splitting rectangle. Massless spectator sectors with four polarizations have C≥0 and no positive source. The analytic spectral tail additionally contains exp(−41y/2)."))


if __name__=="__main__":main()
