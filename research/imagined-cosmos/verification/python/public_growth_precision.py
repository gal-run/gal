"""Check the achievable first-order log-ratio precision for two named public estimates."""
from argparse import ArgumentParser
import json
from pathlib import Path
import math

p=ArgumentParser(description=__doc__);p.add_argument("consensus",type=Path);p.add_argument("output",type=Path)
args=p.parse_args()
sample=json.loads(args.consensus.read_text())["consensus"]["LRG"]
i=next(i for i,(z,k) in enumerate(zip(sample["z"],sample["kinds"])) if z==.38 and k=="f_sigma8")
upper,sigma=sample["observed"][i],math.sqrt(sample["covariance"][i][i])
lower,lower_error=.423,.055
u,l=sigma/upper,lower_error/lower
out=dict(lower=dict(z=.067,f_sigma8=lower,sd=lower_error,source="https://academic.oup.com/mnras/article/423/4/3430/1747727"),
         upper=dict(z=.38,f_sigma8=upper,sd=sigma,source="https://doi.org/10.1103/PhysRevD.103.083533"),
         approximate_log_ratio_sd_at_correlation_plus_one=abs(u-l),
         approximate_log_ratio_sd_at_zero_correlation=math.hypot(u,l),
         approximate_log_ratio_sd_at_correlation_minus_one=u+l,
         ratio=upper/lower, cross_survey_correlation="unknown",
         scope="Two named estimates at their own redshifts. First-order uncertainty propagation only. No joint fit, no substitution for the target redshifts.")
args.output.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
print(json.dumps(out))
