"""Interval bounds on the second-cone eigenfrequency near the MeV vacuum. No light-mass expansion."""
from functools import lru_cache
from math import factorial
from flint import arb,ctx
from solar_cone import LIGHT,NEUTRALS,PARTICLES,derivatives
from solar_counts import write_result

ctx.prec=112
Q=arb
N=160
B0=Q.pi()**2/90
SPECIES=[(str(k),2,False) for k in NEUTRALS]
SPECIES += [(str(PARTICLES["electron_MeV"]),4,True),(str(PARTICLES["muon_MeV"]),4,True),
            (str(PARTICLES["pion_charged_MeV"]),-2,True),(str(PARTICLES["pion_neutral_MeV"]),-1,False)]


@lru_cache(None)
def bessel_at(mass,n,endpoint,order):
    return (Q(n)*Q(mass)/Q(endpoint)).bessel_k(order)


def bounds(a,b):
    # Derivative order <=3 has t^p K_v(t), v<=p. Monotonicity in order and
    # d(t^p K_p)/dt=-t^p K_(p-1) bound it by 2^(p-1)(p-1)! for every t>0.
    low,high=Q(a),Q(b);H=low.union(high)
    result=[-PARTICLES["neutral_bosons"]*B0*4**k*H**4 for k in range(4)]
    for mass,count,twisted in SPECIES:
        y=Q(mass)/H
        orders=sorted(set(v for k in range(4) for p,j,v in derivatives(k)))
        totals={key:Q(0) for k in range(4) for key in derivatives(k)}
        for n in range(1,N+1):
            x=n*y

            # Evaluate at point endpoints; K_n decreases for positive argument.
            kvs={v:bessel_at(mass,n,a,v).union(bessel_at(mass,n,b,v)) for v in orders}
            sign=-1 if twisted and n%2 else 1
            for p,j,v in totals:
                totals[(p,j,v)]+=sign*x**p*kvs[v]/Q(n)**4
        for k in range(4):
            terms=derivatives(k)
            mid=sum(Q(str(c))*totals[t] for t,c in terms.items())
            tail=sum(Q(str(abs(c)))*2**(p-1)*factorial(p-1) for (p,j,v),c in terms.items())/(3*Q(N)**3)
            result[k]+=count*H**4/(2*Q.pi()**2)*(mid-tail).union(mid+tail)
    return result


def stationary(f):
    x,dx,d2,_=f
    return -x-dx/2,3+d2/dx


def main():
    # The interval tail above is deliberately universal including relativistic light species.
    left,right="1.93430","1.93444"
    flo,fhi=bounds(left,left),bounds(right,right)
    rl,_=stationary(flo);rh,_=stationary(fhi)
    assert rl>Q("0.0001") and rh<Q("-0.0001"),(rl,rh)
    from decimal import Decimal
    xs=[str(Decimal(left)+(Decimal(right)-Decimal(left))*i/16) for i in range(17)]
    boxes=[bounds(a,b) for a,b in zip(xs,xs[1:])]
    def hull(values):
        result=values[0]
        for v in values[1:]:result=result.union(v)
        return result
    f=[hull([q[k] for q in boxes]) for k in range(4)]
    omega=hull([stationary(q)[1].sqrt() for q in boxes])
    assert f[1]>0 and -f[1]-f[2]/2<0
    assert omega>Q("4.47") and omega<Q("4.52"),omega
    slope=hull([(q[3]*q[1]-q[2]**2)/(2*stationary(q)[1].sqrt()*q[1]**2*(-q[1]-q[2]/2)) for q in boxes])
    assert slope>0 and slope<2,slope
    cert=dict(h_MeV=[left,right],uniform_external_MeV4=["-0.0001","0.0001"],rho_at_left=str(rl),rho_at_right=str(rh),
              omega=str(omega),omega_conservative=[4.47,4.52],sensitivity_per_MeV4=str(slope),jets=[str(q) for q in f],
              signed_residue=(omega*Q.pi()).sin().__truediv__(omega).__str__(),N=N,precision=ctx.prec,
              method="Bessel integral monotonicity at both endpoints and a uniform n^-4 tail from t^p K_v(t)<=2^(p-1)(p-1)! for v<=p. All masses are decimal-input enclosures with fixed multiplicities. The density is strictly decreasing over the root bracket.")
    write_result("solar-interval",cert)
    print("CERT",rl,rh,omega,slope,flush=True)


if __name__=="__main__":main()
