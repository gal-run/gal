"""A two-resolution fourth difference isolates the massless one-loop singularity."""
import mpmath as mp
from phase_matrix import Phase
from weak_heavy import spectral, save

WEIGHT={-4:-1/16,-2:1.25,-1:-4,0:45/8,1:-4,2:1.25,4:-1/16}


def main():
    mp.mp.dps=90
    result={};mpf=mp.mpf
    norm=mp.sqrt(sum(mpf(v)**2 for v in WEIGHT.values()))
    for order in ("normal","inverted"):
        model=Phase(order)
        lambdas=[mpf(float(x)) for x in model.eigen(float(mp.pi),model.shift)]
        b,c=lambdas[1:];T=b+c;S=b*c;B=mpf(float(model.B))
        tangent=B/(2*S);coef=-2*tangent**2/(64*mp.pi**2)
        prediction=-24*mp.log(4)*coef
        def roots(h):
            if not h:return [mpf(0),b,c]
            D=2*B*mp.sin(h/2)**2
            a=mp.findroot(lambda v:v*(v*v-T*v+S)-D,D/S)
            rem=T-a;diff=mp.sqrt(rem**2-4*(S-a*rem))
            return [a,(rem-diff)/2,(rem+diff)/2]
        def values(h):
            rr=roots(h)
            loop=lambda a: -2/(64*mp.pi**2)*sum(z*z*mp.log(z/mpf(".001")) for z in a if z)
            # Every hidden mass stays positive and is a smooth function of the phase.
            hidden=mpf(".12")**4*spectral(mpf(".07")*mp.sin(h)+mpf(".06")*(1-mp.cos(h)),mpf(".5"),2)
            val=loop(rr)
            return (val,val+hidden,loop([z+mpf(".0001") for z in rr])+hidden,
                    val+hidden+(2/(64*mp.pi**2)*rr[0]**2*mp.log(rr[0]/mpf(".001")) if rr[0] else 0))
        rows=[]
        for raw in ("0.1","0.03","0.01","0.003","0.001","0.0003","0.0001","0.00003","0.00001"):
            h=mpf(raw);points={j:values(h*j) for j in WEIGHT}
            observed=[mp.fsum(mpf(w)*points[j][i] for j,w in WEIGHT.items())/h**4 for i in range(4)]
            rows.append(dict(h_rad=float(h),ratios=[float(z/prediction) for z in observed],
                             three_sigma_independent_energy_sigma_eV4=float(abs(prediction)*h**4/(3*norm))))
        assert max(abs(a-b) for a,b in zip(rows[-1]["ratios"],[1,1,0,0]))<2e-3
        result[order]=dict(mass2_curvature_eV2=float(tangent),potential_log_coefficient_eV4=float(coef),
              two_resolution_limit_eV4=float(prediction),rows=rows)
        print("THRESHOLD",order,float(prediction),rows[4],rows[-1])
    save("threshold",dict(orders=result,stencil=WEIGHT,white_noise_weight_norm=float(norm),
          columns=["critical light trio","critical plus smooth singlets","gapped light trio plus singlets",
                   "critical plus smooth singlets and matching two bosonic real degrees of freedom"],
          scope="Ideal independently known phase and seven equal independent effective-potential errors; no present experiment scans this phase."))


if __name__=="__main__":
    main()
