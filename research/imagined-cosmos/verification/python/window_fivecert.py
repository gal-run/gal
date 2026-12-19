"""Certified radius bound and loss of the unscreened density-dependent minimum."""
from decimal import Decimal
from math import pi
from flint import arb,ctx
from micro_thermal import read,save
ctx.prec=144
Q=arb;PI=Q.pi();Z5=Q(5).zeta();C=1/(4*PI**2*(2*PI)**5)
J=read("inputs","window-inputs")["journal"]
HC=Q(str(read("inputs","window-inputs")["normalization"]["hbarc_eV_um"]))
POLY={"I":(60,60,27,7,1),"P":(18,18,7,1)}
# P=-(D-1)f per massive positive degree = (18+18t+7t²+t³) exp(-t).


def kernel(y,key):
    poly=POLY[key]
    if y==0:return Q(poly[0])*Z5
    def value(t):
        p=Q(0)
        for c in reversed(poly):p=c+t*p
        return (-t).exp()*p
    # Each positive kernel decreases. The infinite remainder is at most its
    # first omitted kernel times the elementary bound sum_{n>N} n^-5.
    N=36;total=sum(value(n*y)/n**5 for n in range(1,N+1))
    return total.union(total+value((N+1)*y)/(4*N**4))


def scaled(R,m,key):
    return -8*Q(POLY[key][0])*Z5+4*sum(kernel(2*PI*R*z,key) for z in m)


def bound_radius(m,rho):
    def residual(R):return PI*C*scaled(R,m,"I")-rho*R**4
    lo,hi=Q(1),Q(55)
    assert residual(lo)>0 and residual(hi)<0
    for _ in range(70):
        mid=(lo+hi)/2;q=residual(mid)
        if q>0:lo=mid
        elif q<0:hi=mid
        else:break
    assert residual(lo)>0 and residual(hi)<0 and hi-lo<Q("1e-10")
    return [float((lo*HC).lower())-1e-13,float((hi*HC).upper())+1e-13]


def dust_certificate(m,bulk,r):
    # sigma=2DU/A =4πr^(3/2)R^(-1/2)[-b + C R^-5*(8 P0 -sum gP(y))].
    # Each species' P decreases. The signed sum in parentheses increases.
    def at(a,b):
        a=Q(str(a));b=Q(str(b))
        pref=4*PI*r.sqrt()*r/(a.sqrt().union(b.sqrt()))
        z=(-scaled(a,m,"P")).union(-scaled(b,m,"P"))
        return pref*(-bulk+C*z/(a**5).union(b**5))
    # Below 10 the signed P sum is negative. Beyond 80 even eight unsuppressed
    # negative bosons cannot overcome the independently specified positive bulk term.
    assert scaled(Q(10),m,"P")>0
    assert 8*C*18*Z5/Q(80)**5 < bulk
    # Branch-and-bound: retain a genuine point lower bound, split any cell
    # that could beat it. Report both endpoints, including discarded cells.
    parts=[(Decimal(x),Decimal(x+1)) for x in range(10,80)]
    vals=[(at(a,b),a,b) for a,b in parts]
    lower=max(float(at((a+b)/2,(a+b)/2).lower()) for a,b in parts)
    if lower<=0:
        upper=max(float(z.upper()) for z,_,_ in vals)
        return dict(lower=0.,upper=max(0.,upper)+1e-23)
    for it in range(12):
        todo=[];done=[]
        for z,a,b in vals:
            if float(z.upper())<=lower*1.004:done.append((z,a,b));continue
            mid=(a+b)/2
            lower=max(lower,float(at(mid,mid).lower()))
            for l,h in ((a,mid),(mid,b)):todo.append((at(l,h),l,h))
        vals=done+todo
        if not todo:break
    upper=max(float(z.upper()) for z,_,_ in vals)
    assert 0<lower<=upper<1.006*lower
    return dict(lower=lower-1e-23,upper=upper+1e-23,cells=len(vals),relative_width=upper/lower-1)


def main():
    ref=Q(str(read("results","holonomy-response")["reference_eV4"]))
    out={};ds=Q(".000075")
    for o in ["normal","inverted"]:
        for variant in ["max_radius","central","min_at_rank_two"]:
            s=(Q(".0000738") if o=="normal" else Q(".0000762")) if variant=="max_radius" else (ds if variant=="central" else (Q(".0000762") if o=="normal" else Q(".0000738")))
            atm=(Q(".00240") if o=="normal" else Q(".00245")) if variant=="max_radius" else ((Q(".00243") if o=="normal" else Q(".00248")) if variant=="central" else (Q(".00247") if o=="normal" else Q(".00252")))
            m=[Q(0),s.sqrt(),(atm+s).sqrt()] if o=="normal" else [(atm-s).sqrt(),atm.sqrt(),Q(0)]
            out[o+"_"+variant]=dict(masses=[float(x) for x in m],threshold_um={k:bound_radius(m,rho) for k,rho in [
                ("positive",Q(0)),("lower_density",Q("2e-11")),("reference",ref),("upper_density",Q("3.5e-11"))]})
    m=[Q(str(x)) for x in J["printed_masses_eV"]];r=Q(107).sqrt();bulk=Q("3e-12")
    dust=dust_certificate(m,bulk,r)
    # Check reduced-vs-unreduced conventions without adjusting the potential or curvature.
    a=read("results","micro-window-radion");point=a["cases"]["printed"]["bulk_scan"][1]["extrema"][0]
    mass=point["published_frame_mrad_eV"];quoted=J["figure1"]["eq4_2_mass_eV"]
    save("window-fivecert",dict(radius=out,matter_density_critical_eV4=dust,
        reduced_mass_eV=mass,unreduced_convention_mass_eV=mass/(8*pi)**.5,published_mass_eV=quoted,
        reduced_to_published=mass/quoted,reference_eV4=float(ref),
        exclusions="The unique radius threshold follows from strict monotonicity of the scaled kernel and nonnegative source. All masses grow with the lightest mass and the kernel decreases in each mass, so the maximum permitted radius uses zero lightest mass. Bare 5D and brane vacuum energies cancel in this particular local observable."))
    print("RADII",[(k,v["threshold_um"]["lower_density"],v["threshold_um"]["positive"]) for k,v in out.items()],flush=True)
    print("DUST",dust,"MASS",mass,mass/(8*pi)**.5,quoted,flush=True)


if __name__=="__main__":main()
