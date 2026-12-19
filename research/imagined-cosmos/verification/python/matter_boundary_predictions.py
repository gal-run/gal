"""Freeze the age-calibrated geometric predictions before survey scoring."""
import json
from math import hypot
from pathlib import Path
import sys

from causal_past import units
from causal_past_clock import age_to_history, ap_vector


def predict(config, early, clock, redshift=2.334):
    age_data=clock["globular_cluster_clock"]
    age=age_data["stellar_age_Gyr"]
    sigma=hypot(age_data["stellar_age_statistical_std_Gyr"],age_data["stellar_age_systematic_std_Gyr"])
    formation=age_data["formation_redshift_center"]
    h_unit,_=units(early["gravity_and_units"])
    def run(zeta,age_gyr,z_f):
        h=age_to_history(config["baryons"],config["matter"],config["radiation"],zeta,z_f,age_gyr,h_unit)
        return {"stellar_age_Gyr":age_gyr,"formation_redshift":z_f,"curvature":h.curvature,
                "vacuum":h.vacuum,"Omega_k":-h.curvature/h.friedmann(1),
                "F":ap_vector(h,[redshift])[0],"H0_km_s_Mpc":100*h.hubble(1)}
    rows=[]
    for zeta in config["baryon_coefficients"]:
        rows.append({"zeta":zeta,"central":run(zeta,age,formation),
                     "stellar_age_sensitivity":[run(zeta,age+sign*sigma,formation) for sign in [-1,1]],
                     "formation_sensitivity":[run(zeta,age,z) for z in age_data["formation_redshift_sensitivity"] if z!=formation]})
    return {"redshift":redshift,"quantity":"F = D_M / D_H", "models":rows}


if __name__=="__main__":
    config,early,clock,dest=map(Path,sys.argv[1:])
    dest.write_text(json.dumps(predict(*[json.loads(p.read_text()) for p in (config,early,clock)]),indent=2,allow_nan=False)+"\n")
