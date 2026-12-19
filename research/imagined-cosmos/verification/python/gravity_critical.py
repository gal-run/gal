"""Can a normalizable critical volume distribution itself select a large positive curvature scale?"""
from math import exp,log,pi,sqrt
import json
import numpy as np
from scipy.integrate import quad
from scipy.special import gammaln
from gravity_lattice import bare
from gravity_running import CONFIG
def run():
    rows=[]
    for fit in bare():
        s=-fit["finite_volume_slope"];c=2*s;assert c>0
        group=fit["kappa2"];beta=fit["beta"]
        ns=[q["N"] for q in CONFIG["bare_ensembles"] if q["group"]==group and q["beta"]==beta and not q["flag"]]
        def moment(p,n):return exp(gammaln(2*p+2*n+2)-gammaln(2*p+2)-2*n*log(c))
        # N is the total number of simplices. This provides a diagnostic against replacing the sum by an integral.
        n=np.arange(1,200002,dtype=float);w=np.exp(-c*np.sqrt(n));average=n@w/w.sum()
        cont=moment(0,1);quadrature=quad(lambda u:2*u**3*exp(-c*u),0,np.inf)[0]/quad(lambda u:2*u*exp(-c*u),0,np.inf)[0]
        assert abs(quadrature/cont-1)<1e-11
        cutoff=min(ns);u=c*sqrt(cutoff)
        log_tail=-u+log(1+u)
        cond=(u**3+3*u*u+6*u+6)/(c*c*(u+1))
        physical=CONFIG["newton"][str(group)]["G"][0]*sqrt(24)*pi/sqrt(CONFIG["eta_infinite"][str(group)][0]*sqrt(5)/96)
        N_target=(physical/1e-122)**2
        rows.append(dict(kappa2=group,beta=beta,c=c,continuous_mean=cont,integer_mean=average,
            mean_for_power1=moment(1,1),measured_min=cutoff,measured_max=max(ns),log_tail_above_min=log_tail,
            conditional_mean_on_measured_lower_cut=cond,required_N_at_LambdaG_1e_minus_122=N_target,
            exponent_needed_for_mode_at_target=c*sqrt(N_target)/2,
            inverse_sqrt_response_target=s/sqrt(N_target)))
    return dict(conditional_assumption="The tuned bare coupling is the derivative of the fixed-volume log weight, k_c+s_G/sqrt(N). "
       "The critical grand sum extrapolates this form to N>=1 and continues one fixed action. Normalization and small N are unmeasured.",
       results=rows,min_continuous_mean=min(r["continuous_mean"] for r in rows),max_continuous_mean=max(r["continuous_mean"] for r in rows),
       max_mean_over_measured_min=max(r["continuous_mean"]/r["measured_min"] for r in rows),
       max_integer_relative_correction=max(abs(r["integer_mean"]/r["continuous_mean"]-1) for r in rows),
       target_N_range=[min(r["required_N_at_LambdaG_1e_minus_122"] for r in rows),max(r["required_N_at_LambdaG_1e_minus_122"] for r in rows)])
if __name__=="__main__":print(json.dumps(run(),indent=2))
