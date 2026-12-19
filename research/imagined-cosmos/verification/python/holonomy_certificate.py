"""Outward-rounded enclosures over continuous electron-scale intervals using Arb and monotone thermal kernels."""
from functools import lru_cache
from math import ceil
from pathlib import Path
import json
from flint import arb,ctx
from holonomy_circle import DATA, save

ctx.prec=128
B0=arb.pi()**2/90
ME=arb(str(DATA["electron_MeV"]))*10**6
MU=arb(str(DATA["muon_MeV"]))*10**6
PC=arb(str(DATA["pion_charged_MeV"]))*10**6
PN=arb(str(DATA["pion_neutral_MeV"]))*10**6


def thermal_ball(y,antiperiodic):
    """Positive B or absolute antiperiodic B. Exponential tails are explicitly enclosed."""
    if y>50:
        upper=8*(-y/2).exp()/(arb.pi()**2*(1-(-y).exp()))
        return arb(0).union(upper)
    N=ceil(34/float(y))+1
    total=arb(0)
    for n in range(1,N+1):
        z=(n*y).bessel_k(2)/n**2
        total+= -z if antiperiodic and n%2==0 else z
    tail=B0*(-N*y).exp()/(1-(-y).exp())
    val=total*y*y/(2*arb.pi()**2)
    return (val-tail).union(val+tail)


@lru_cache(None)
def charged(h):
    return (thermal_ball(ME/h,True),thermal_ball(MU/h,True),thermal_ball(PC/h,True),thermal_ball(PN/h,False))


@lru_cache(None)
def sterile(h,m):
    return thermal_ball(arb(m)/h,False)


def bracket(lo,hi,masslo,masshi,bosons):
    """Masses in eV. Three light masses may vary independently between 0 and 1 eV.
    Increasing h grows both positive magnitudes. Increasing sterile mass decreases B."""
    le,lm,lc,ln=charged(lo);he,hm,hc,hn=charged(hi)
    lower=(6-bosons)*B0-arb(6)/(24*lo**2)+6*sterile(lo,masshi)-4*he-4*hm+2*lc-hn
    upper=(6-bosons)*B0+6*sterile(hi,masslo)-4*le-4*lm+2*hc-ln
    return lower,upper


def continuous(mlo,mhi,bosons,witness):
    pending=[(20000,5000000)];cells=[]
    while pending:
        l,h=pending.pop()
        low,_=bracket(l,h,mlo,mlo,bosons)
        if low>0:
            # Round downward to integral units of 10^-10 for a human-readable interval certificate.
            L=int((low.lower()*10**10).floor().unique_fmpz())-1
            assert L>0 and arb(L)/10**10<low
            cells.append([l,h,L]);continue
        mid=(l+h)//2
        assert l<mid<h,(l,h,str(low))
        pending.extend([(l,mid),(mid,h)])
    cells.sort()
    assert cells[0][0]==20000 and cells[-1][1]==5000000
    assert all(a[1]==b[0] for a,b in zip(cells,cells[1:]))
    _,high=bracket(witness,witness,mhi,mhi,bosons)
    assert high<0
    return dict(critical_mass_bracket_eV=[mlo,mhi],negative_witness_inverse_eV=witness,
                rigorous_upper_at_witness=str(high),strict_positive_cells=cells,
                min_certified_positive_margin=min(row[2] for row in cells)/1e10)


def main():
    boxes={str(n):continuous(a,b,n,h) for n,a,b,h in [(5,983620,983660,233841),(4,1700130,1700200,354487)]}
    h=1794000
    _,upper=bracket(h,h,5080000,5280000,5)
    density=-upper*h**4
    assert density>arb("8e23")
    # Independent conservative closed-form floor for the full one-eV benchmark over the band.
    # B(y)>=e^-y/pi^2 for m<=6 eV; |B_AP(e)|<=7 B0/8. The neutral pion costs at most B0.
    # The positive charged-pion contribution may be discarded for this bound.
    analytic=12*(-arb(6)/20000).exp()/arb.pi()**2-(6+arb(7)/2)*B0-4*8*(-MU/(2*5000000)).exp()/arb.pi()**2
    assert analytic>arb("0.16")
    save("certificate",dict(precision_bits=ctx.prec,critical_mass_boxes=boxes,one_keV_zero_interval=dict(
         inverse_length_eV=h,sterile_mass_box_eV=[5080000,5280000],light_mass_box_eV=[0,1],
         four_dimensional_floor_eV4=str(density),strict_lower_bound_eV4="8e23"),
         one_eV_positive_everywhere=dict(maximum_of_six_masses_eV=6,analytic_coefficient_lower_bound=str(analytic)),
         basis="B and |B_AP| grow monotonically with inverse circumference. Alternate and positive winding sums include a geometric tail from K2(ny)<=e^[-(n-1)y]K2(y). Continuous intervals are covered at fixed rounded mass endpoints. The active-mass correction follows from |dB/d(y^2)| <= 1/24. All bounds refer to the specified one-loop particle content."))
    print("CERT",[(k,len(r["strict_positive_cells"]),r["min_certified_positive_margin"],r["rigorous_upper_at_witness"]) for k,r in boxes.items()],str(density),str(analytic),flush=True)


if __name__=="__main__":main()
