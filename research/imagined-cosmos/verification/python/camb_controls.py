"""Cross-check the linear growth ratio against the paper's independent CAMB solver."""
import argparse
import json
from pathlib import Path

import numpy as np
import camb

from survey_growth_forecast import log_growth_ratio
from gft_stabilized_growth import linear_matter


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("output",type=Path);args=p.parse_args()
    z=np.array([.35,.10])
    rows=[]
    for om in (.27,.31,.35):
        for beta in (0.,.25,.50):
            h=.69
            fit={"H0":100*h,"omega_b":.0223,"omega_bc":om*h*h-.000644,
                 "octic_fraction_today":beta/(1+beta)}
            _,fs,_=linear_matter(fit,z)
            boltzmann=float(fs[0]/fs[1])
            fluid=float(np.exp(log_growth_ratio(np.array([om]),np.array([beta]),targets=z[:1])[0,0]))
            rows.append(dict(omega_m=om,beta=beta,boltzmann=boltzmann,fluid=fluid,relative_difference=fluid/boltzmann-1))
    maximum=max(abs(row["relative_difference"]) for row in rows)
    result=dict(camb_version=camb.__version__,rows=rows,max_absolute_relative_difference=maximum,
                checked_redshifts=z.tolist(),assumptions="H0=69, omega_b=0.0223, omega_nu=0.000644 in matter accounting, 0.06 eV massive neutrino and smooth canonical scalar in CAMB. Fixed parameter spot check.")
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print("CAMB",len(rows), maximum)


if __name__=="__main__":
    main()
