"""Outward enclosures of five periodic Casimir moments in inverse-circumference units."""
from functools import lru_cache
from math import ceil,floor,log2,factorial
from flint import arb,ctx
ctx.prec=112
Q=arb
PI=Q.pi()
B0=PI**2/90
P=(2,3,4,5,6)
V=(2,1,0,1,0)
ZERO=Q(0)
ONE=Q(1)


def interval(a,b):
    return Q(str(a)).union(Q(str(b)))


@lru_cache(None)
def coefficients():
    coef=Q(1);out=[]
    for k in range(1,25):
        coef*=Q(1-2*k)/(2*k)
        out.append(coef*Q(2*k+1).zeta())
    return out


def small(y):
    if y==0:return (B0,ZERO,ZERO,ZERO,ZERO)
    a=y**4/(4*PI**2);s3=y**3/(4*PI);z=Q.const_euler()+(y/(4*PI)).log()
    b=B0-y*y/24+s3/3+a*(z/8-Q(3)/32)
    l=y*y/12-s3-a*(z/2-Q(1)/4)
    s=s3+a*z;j=s3-a;k=s3
    r=(y/(2*PI))**2;power=a
    cs=coefficients()
    for i,cf in enumerate(cs,1):
        p=4+2*i;power*=r;term=power*cf
        corrections=[term/(p*(p-2)),-term/(p-2),term,-2*i*term,4*i*i*term]
        if i==len(cs):
            corrections=[ZERO.union(v) for v in corrections]
        b+=corrections[0];l+=corrections[1];s+=corrections[2];j+=corrections[3];k+=corrections[4]
    # Each omitted alternating series decreases at y<=2 from term 24 onward.
    return b,l,s,j,k


def bessel(t,v):
    if t<10:return t.bessel_k(v)
    # Taylor's integral remainder for (1+s)^(v-1/2), averaged with
    # Gamma(v+1/2) in the Laplace representation, brackets K0 and K1.
    term=Q(1);value=Q(1)
    for k in range(1,13):
        term*=Q(4*v*v-(2*k-1)**2)/(8*k*t)
        if k==12:
            return (PI/(2*t)).sqrt()*(-t).exp()*value.union(value+term)
        value+=term


ACCESSED=set()


@lru_cache(None)
def node(i,exp):
    ACCESSED.add((i,exp))
    y=Q(i)*Q(2)**exp
    if y<=2:return small(y)
    limit=max(4,ceil(80/float(y)))
    values=[Q(0) for _ in P]
    for n in range(1,limit+1):
        t=n*y;k0=bessel(t,0);k1=bessel(t,1)
        for q,v in enumerate((t*t*k0+2*t*k1,t**3*k1,t**4*k0,t**5*k1,t**6*k0)):
            values[q]+=v/n**4
    for i,p in enumerate(P):
        tail=Q(2**(2*p-1)*factorial(p-1))*(-(limit+1)*y/2).exp()/(3*limit**3)
        values[i]=values[i].union(values[i]+tail)/(2*PI**2)
    return tuple(values)


def lattice(y,upper):
    if y==0:return ZERO,(0,0)
    exp=floor(log2(float(y)))-8
    v=y/Q(2)**exp
    i=int((v.ceil() if upper else v.floor()).unique_fmpz())
    z=Q(i)*Q(2)**exp
    assert (y<=z if upper else z<=y)
    return z,(i,exp)


def jets(y):
    if y==0:return (B0,ZERO,ZERO,ZERO,ZERO)
    # Arb endpoints carry directed rounding. Physical masses are nonnegative.
    yl=y.lower();yu=y.upper()
    if yl<0:yl=ZERO
    a,ia=lattice(yl,False);b,ib=lattice(yu,True)
    if a==0:
        return [(B0-b*b/24).union(B0),ZERO.union(b*b/12),ZERO.union(b**3/(4*PI)),
                ZERO.union(b**3/(4*PI)),ZERO.union(3*b**3/(4*PI))]
    high=node(*ib);low=node(*ia)
    return [high[0].union(low[0])]+[(a**p*high[i]/b**p).union(b**p*low[i]/a**p)
           for i,p in enumerate((2,4,4,6),1)]


def spectrum(a,q,order,t):
    a2=a*a
    if order=="normal":
        # The fraction inside each square root is monotone in both endpoints.
        yl=a.lower() if a.lower()>0 else ZERO;yu=a.upper()
        ql,qu=q.lower(),q.upper()
        lo=(ql+(1-ql)*yl**2).sqrt();hi=(qu+(1-qu)*yu**2).sqrt()
        masses=[a,lo.union(hi),ONE]
    else:
        yl=a.lower() if a.lower()>0 else ZERO;yu=a.upper()
        ql,qu=q.lower(),q.upper()
        lo=(1-qu*(1-yl**2)).sqrt();hi=(1-ql*(1-yu**2)).sqrt()
        masses=[lo.union(hi),ONE,a]
    return [jets(m/t) for m in masses],masses


def combine(rows,weights):
    return [sum(z*w for z,w in zip(col,weights))-(4*B0 if i==0 else 0)
            for i,col in enumerate(zip(*rows))]
