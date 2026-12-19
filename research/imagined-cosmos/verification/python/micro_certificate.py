"""Rigorous enclosure at fixed density for continuously variable Majorana masses and both orderings."""
from functools import lru_cache
from decimal import Decimal
from flint import arb,ctx
from scipy.optimize import brentq
import numpy as np
from micro_thermal import save,B0,kernels
ctx.prec=100
Q=arb;PI=Q.pi();B=PI**2/90;SCALE=512;N=72


@lru_cache(None)
def node(i):
    y=Q(i)/SCALE
    b=l=s=Q(0)
    for n in range(1,N+1):
        t=n*y;k0=t.bessel_k(0);k1=t.bessel_k(1)
        b+=(t*t*k0+2*t*k1)/n**4
        l+=t**3*k1/n**4;s+=t**4*k0/n**4
    # t^p K_v <= t^p K_p <= 2^(p-1)(p-1)! for 0<=v<=p.
    def enclose(z,c):
        return z.union(z+Q(c)/(3*N**3))/(2*PI**2)
    return enclose(b,2),enclose(l,8)/y**2,enclose(s,48)/y**4


def enclosure(y):
    low=y.lower();high=y.upper()
    if low<Q("0.05"):
        # 0<=B0−B(y)<=y²/24, L1<=y²/12, S40<=y³/(4π).
        # sum K0(ny)<=int_0^infty K0(xy)dx=π/(2y).
        return [(B-high**2/24).union(B),Q(0).union(high**2/12),Q(0).union(high**3/(4*PI))]
    i=int((low*SCALE).floor().unique_fmpz());j=int((high*SCALE).ceil().unique_fmpz())
    l=node(i);r=node(j)
    return [r[0].union(l[0]),(low**2*r[1]).union(high**2*l[1]),(low**4*r[2]).union(high**4*l[2])]


def jets(t,masses,weights,bos=4):
    c=-bos*B;l=u=Q(0)
    for m,g in zip(masses,weights):
        if m==0:b,dl,s=B,Q(0),Q(0)
        else:b,dl,s=enclosure(m/t)
        c+=g*b;l+=g*dl;u+=g*s
    return c,l,u


def box(a,b):return Q(str(a)).union(Q(str(b)))


def ratios(order,ml,mu,slo,shi,alo,ahi):
    lo,hi=Q(str(ml))**2,Q(str(mu))**2
    sl,su,al,au=map(lambda x:Q(str(x)),(slo,shi,alo,ahi))
    if order=="normal":
        top=(lo+al+sl).union(hi+au+su)
        m=[(lo/(lo+au+su)).sqrt().union((hi/(hi+al+sl)).sqrt()),
           ((lo+sl)/(lo+sl+au)).sqrt().union(((hi+su)/(hi+su+al)).sqrt()),Q(1)]
    else:
        top=(lo+al).union(hi+au)
        m=[(1-su/(lo+al)).sqrt().union((1-sl/(hi+au)).sqrt()),Q(1),
           (lo/(lo+au)).sqrt().union((hi/(hi+al)).sqrt())]
    return m,top


def point(m):
    if m==0:return 0.
    return float(m.mid())


def fixed_box(order,ml,mu,slo,shi,alo,ahi,rl,ru):
    m,top=ratios(order,ml,mu,slo,shi,alo,ahi)
    q=box(rl,ru)/top**2
    mp=list(map(point,m));qr=point(q)
    def fn(t):
        v=[kernels(x/t) for x in mp]
        return -24*B0+2*sum(6*a[0]+a[1] for a in v)+2*qr/t**4
    xx=np.geomspace(.08,2,40)
    for a,b in reversed(list(zip(xx,xx[1:]))):
        if fn(a)<0<fn(b):
            root=brentq(fn,a,b);break
    else:raise ArithmeticError("missing bracket seed")
    for pad in [.001,.002,.004,.006,.009,.013,.019,.027,.04,.06,.10,.14]:
        a,b=map(lambda z:Q(format(z,'.16g')),(root*(1-pad),root*(1+pad)))
        c,l,s=jets(a,m,[2]*3)
        if not 6*c+l+2*q/a**4<0:continue
        c,l,s=jets(b,m,[2]*3)
        if not 6*c+l+2*q/b**4>0:continue
        t=a.union(b);c,l,s=jets(t,m,[2]*3);v=q/t**4;den=l-4*v
        if not den>0:continue
        w=(13+(3*s+24*v)/den).sqrt()
        if w>Q("4.035") and w<Q("4.975"):
            return dict(m0_eV=[str(ml),str(mu)],solar=[str(slo),str(shi)],atmospheric=[str(alo),str(ahi)],
                        source=[rl,ru],scaled_h=str(t),omega=str(w),lo=float(w.lower())-1e-12,hi=float(w.upper())+1e-12)
    return None


def main():
    results={}
    for o,atm in [('normal',.00243),('inverted',.00248)]:
        edges=[0.,.0005,.001,.0015,.002,.0025,.003,.0035,.004,.0045,.005]
        edges+=list(np.geomspace(.0052,.45,160));ok=[]
        def recurse(l,r,sl,su,al,au,depth=0):
            row=fixed_box(o,l,r,sl,su,al,au,rl,ru)
            if row:ok.append(row);return
            if depth>=10:raise AssertionError((o,l,r,sl,su,al,au))
            # Split the widest contribution, retaining the whole real parameter rectangle.
            sizes=[(r-l)/max(.005,l),(.5*(su-sl))/.000075,(au-al)/atm]
            idx=np.argmax(sizes)
            if idx==0:
                mid=(l+r)/2;recurse(l,mid,sl,su,al,au,depth+1);recurse(mid,r,sl,su,al,au,depth+1)
            elif idx==1:
                mid=(sl+su)/2;recurse(l,r,sl,mid,al,au,depth+1);recurse(l,r,mid,su,al,au,depth+1)
            else:
                mid=(al+au)/2;recurse(l,r,sl,su,al,mid,depth+1);recurse(l,r,sl,su,mid,au,depth+1)
        source=["2.0e-11","2.35e-11","2.7e-11","3.1e-11","3.5e-11"]
        for rl,ru in zip(source,source[1:]):
            for a,b in zip(edges,edges[1:]):recurse(a,b,.0000738,.0000762,float(Decimal(str(atm))-Decimal('.00003')),float(Decimal(str(atm))+Decimal('.00004')))
        results[o]=dict(boxes=ok,frequency_hull=[min(x["lo"] for x in ok),max(x["hi"] for x in ok)])
        print("UNIFORM",o,len(ok),results[o]["frequency_hull"],flush=True)
    save("certificate",dict(coverage=results,source_eV4=["2.0e-11","3.5e-11"],lightest_mass_eV=[0,.45],
        precision=ctx.prec,winding_terms=N,nodes_cached=node.cache_info().currsize,
        inputs="Published rectangular mass-splitting ranges; specified positive-density interval deliberately wider than the parent reference. This is an enclosure over the entire continuous box, not a posterior. A common boundary value is represented by the same decimal string on both subintervals.",
        uniqueness="For three periodic active Majorana fields plus four massless bosonic modes DF/h^4=4C+L1 has strictly positive log derivative 2L1+S40. Where DF>0, D²F>0, and the stationary source decreases strictly. This isolates the unique AdS stationary point in this low-energy field theory."))


if __name__=="__main__":main()
