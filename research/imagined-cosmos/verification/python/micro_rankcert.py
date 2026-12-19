"""Isolate all positive fifth modes of the massless-lightest rivals over the measured splitting ranges."""
from functools import lru_cache
from decimal import Decimal
import numpy as np
from micro_certificate import Q,PI,B,SCALE,N,enclosure,jets,node,ratios
from micro_thermal import save,read


@lru_cache(None)
def moment5_node(i):
    y=Q(i)/SCALE
    total=sum((n*y)**5*(n*y).bessel_k(1)/n**4 for n in range(1,N+1))
    return (total+Q(384)/(3*N**3))/(2*PI**2*y**4)


def s51(y):
    if y.lower()<Q(".05"):return y.upper()**3/(4*PI)
    i=int((y.lower()*SCALE).floor().unique_fmpz())
    return y.upper()**4*moment5_node(i)


def condition(h,m,g):
    c,l,s=jets(h,m,g)
    return -72*c-16*l+s,4*c+l,c,l,s


def root_range(order,weights,params):
    sl,su,al,au=params
    m,top=ratios(order,0,0,sl,su,al,au)
    grid=[str(q) for q in np.geomspace(.01,4,260)]
    amb=[]
    for i,(lo,hi) in enumerate(zip(grid,grid[1:])):
        t=Q(lo).union(Q(hi));G,DF,c,l,s=condition(t,m,weights)
        if DF<0 or c>0 or G<0 or G>0:continue
        amb.append(i)
    assert amb and amb==list(range(amb[0],amb[-1]+1)),(order,weights,amb)
    low,high=Q(grid[amb[0]]),Q(grid[amb[-1]+1])
    t=low.union(high);G,df,c,l,s=condition(t,m,weights)
    upper=sum(w*s51(y/t) for w,y in zip(weights,m))
    assert upper-20*s-40*l<0,(upper,s,l)
    assert condition(low,m,weights)[0]>0 and condition(high,m,weights)[0]<0
    assert min(float(x.lower()) for x in m if x!=0)>.16
    low_mass=.16/.01
    # Uniform y>=16: |B| <= 8 exp(-y/2)/(pi²(1-exp(-y)));
    # L1 <= y times that bound. A Weyl zero mode leaves -2 massless units.
    y=Q(16);bb=8*(-y/2).exp()/(PI**2*(1-(-y).exp()))
    assert -8*B+8*(4+y)*bb<0
    # For t>=4 all y<=1/4, and C>0 for the stated rivals.
    assert (sum(weights)-4)*B-sum(weights)*Q(1)/16/24>0
    bands=[]
    for i in range(4):
        for j in range(4):
            def part(a,b,k):return str(Decimal(str(a))+(Decimal(str(b))-Decimal(str(a)))*k/4)
            lm,lt=ratios(order,0,0,part(sl,su,i),part(sl,su,i+1),part(al,au,j),part(al,au,j+1))
            roots=[]
            for left in [True,False]:
                a,b=low,high
                for _ in range(28):
                    t=(a+b)/2;gap=condition(t,lm,weights)[0]
                    if (gap>0 if left else not gap<0):a=t
                    else:b=t
                roots.append(a if left else b)
            box=roots[0].union(roots[1])
            _,d,_,L,S=condition(box,lm,weights)
            h=box*lt.sqrt()
            density=(4*L-S)/24*h**4
            assert density>0 and d>0
            bands.append(dict(h=str(h),rho_eV4=str(density),lo=float(density.lower())-1e-22,hi=float(density.upper())+1e-22))
    return dict(ambiguous_t_bracket=[str(low),str(high)],certified_log_slope_upper=str(upper-20*s-40*l),
                density_bounds=[min(v["lo"] for v in bands),max(v["hi"] for v in bands)],subboxes=bands,
                grid_cells=len(grid)-1,ambiguous_cells=amb)


def main():
    out={}
    for order,al,au in [("normal",.00240,.00247),("inverted",.00245,.00252)]:
        select=0 if order=="normal" else 2
        for name,w in [("Majorana",[2]*3),("Dirac2",[2 if i==select else 4 for i in range(3)])]:
            rr=root_range(order,w,[.0000738,.0000762,al,au]);out[order+"_"+name]=rr
            print("CERTIFIED FIFTH",order,name,rr["density_bounds"],flush=True)
    save("rankbounds",dict(roots=out,scope="Positive-source, negative compact minima in the low-energy periodic lepton model. Analytic exterior signs cover t<0.01 and t>4; monotone interval evaluation covers the intervening continuum. t=h divided by the largest neutrino mass. Three massive Dirac pairs with a massless Dirac partner have C>=0 at all positive h, forbidding any positive stationary source."))


if __name__=="__main__":main()
