"""Coupled Friedmann/Klein–Gordon experiment with a time-dependent null face."""
from concurrent.futures import ThreadPoolExecutor
import json
from math import ceil, sqrt
from pathlib import Path
import subprocess
import sys

FIELDS=("a xr xi yr yi za zxr zxi zyr zyi raw projected polar clock world metric face angular_face "
        "world_tangent clock_tangent angle clock_shell depth charge_error min_a_tangent initial_a").split()


def native(binary, mass, e, lam, cut, cfg, panels, york, offset=0, window=None):
    values=[mass,e,lam,cut,cfg["curvature"],cfg["baryons"],cfg["cold"],cfg["radiation"],panels,int(york),offset]
    if window is not None:
        values.append(window)
    raw=subprocess.check_output([str(binary.resolve()),*map(str,values)],text=True)
    numbers=[float(x) for x in raw.split()]
    if len(numbers)!=len(FIELDS):
        raise ValueError(("Unexpected integrator output",len(numbers)))
    return dict(zip(FIELDS,numbers))


def compute(args):
    binary,cfg,cut,ratio,e,lam,york,primary=args
    h=sqrt(cfg["radiation"]/cut**4+(cfg["cold"]+cfg["baryons"])/cut**3-cfg["curvature"]/cut**2+lam)
    m=ratio*h
    n=max(2400,ceil(120*m))
    def solution(order=n,delta=0):
        return native(binary,m,e,lam,cut,cfg,order,york,delta)
    fine=solution()
    coarse=solution(max(1000,n//2))
    d=fine["world_tangent"]
    def ratios(s):
        return (s["angular_face"]/s["world_tangent"],s["face"]/s["world_tangent"])
    charge,inc=ratios(fine)
    er=max(abs(x-y) for x,y in zip(ratios(fine),ratios(coarse)))
    # Derivatives are taken at fixed conformal observer, with new initial scale when York data are held.
    step=min(2e-4,.002/max(1,m))
    fdrows=[solution(delta=j*step) for j in (-2,-1,1,2)]
    def fd(key):
        x=[v[key] for v in fdrows]
        return (x[0]-8*x[1]+8*x[2]-x[3])/(12*step)
    errors={"raw_action_vs_metric_plus_face":abs(fd("raw")-fine["metric"]-fine["face"])/d,
            "projected_vs_metric_plus_residual_face":abs(fd("projected")-fine["metric"]-fine["face"]+fine["angular_face"])/d,
            "charge_phase_vs_face":abs(fd("clock")-fine["angular_face"])/d,
            "analytic_charge_tangent_vs_face":abs(fine["clock_tangent"]-fine["angular_face"])/d,
            "worldline_vs_variation":abs(fd("world")/d-1),
            "polar_vs_cartesian_action":abs(fine["polar"]-fine["projected"])/fine["world"],
            "endpoint_count_vs_volume":abs(fine["clock_shell"]-fine["clock"])/fine["world"]}
    if not (max(errors.values())<2e-5 and er<2e-4 and fine["charge_error"]<7e-6 and abs(fine["a"]-1)<1e-5):
        raise ValueError(("Failed numerical closure",cut,ratio,e,lam,york,errors,er,fine["charge_error"],fine["a"]))
    qi=(1-e*e)/(1+e*e)
    return {"primary":primary,"initial_scale_factor":cut,"mass_per_initial_H":ratio,"mass_in_Hunit":m,
            "initial_counterrotation_ratio":e,"net_charge_per_initial_particle_plus_antiparticle":qi,
            "vacuum":lam,"initial_gravity_condition":"fixed_York" if york else "fixed_scale_factor",
            "conformal_depth":fine["depth"],"RK4_panels":n,"vacuum_difference_step":step,
            "unprojected_pressure_minus_bulk_response":0.0,
            "net_charge_projected_response":charge,"inclusive_coherent_response":inc,
            "raw_field_action_gradient":fd("raw"),"metric_term":fine["metric"],"outgoing_field_flux":fine["face"],
            "charge_projected_action_gradient":fd("projected"),"outgoing_charge_flux":fine["angular_face"],
            "dust_reference_gradient":d,"minimum_scale_factor_tangent":fine["min_a_tangent"],
            "finite_cut_derivative_errors_per_dust":errors,"max_response_change_on_mesh_doubling":er,
            "charge_conservation_absolute":fine["charge_error"],"observer_scale_error":abs(fine["a"]-1)}


def main(inputs,binary,target):
    par=json.loads(inputs.read_text());cfg=par["background"];args=[]
    for lam in cfg["vacua"]:
        for e in par["amplitude_ratios"]:
            for ratio in par["mass_over_H_initial"]:
                args.append((binary,cfg,par["primary_cut"],ratio,e,lam,True,True))
            args.append((binary,cfg,par["primary_cut"],36,e,lam,False,False))
            for cut in par["cut_controls"]:
                args.append((binary,cfg,cut,36,e,lam,True,False))
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows=list(pool.map(compute,args))
    def bounds(sample,name):return [min(x[name] for x in sample),max(x[name] for x in sample)]
    grouped={}
    for ratio in par["mass_over_H_initial"]:
        s=[x for x in rows if x["primary"] and x["mass_per_initial_H"]==ratio]
        grouped[str(ratio)]={"count":len(s),"net_charge_range":bounds(s,"net_charge_projected_response"),
                "inclusive_range":bounds(s,"inclusive_coherent_response"),
                "max_charge_distance_to_abs_Q":max(abs(x["net_charge_projected_response"]-
                    x["net_charge_per_initial_particle_plus_antiparticle"]) for x in s),
                "max_inclusive_distance_to_one":max(abs(x["inclusive_coherent_response"]-1) for x in s)}
    out={"normalization":"Each variation is measured in units of the fixed-occupation dust response on its own geometry. Initial total comoving rest-energy proxy equals one, while net charge can be smaller.",
         "cases":rows,"primary_mass_groups":grouped,"count":len(rows),
         "max_convergence_change":max(x["max_response_change_on_mesh_doubling"] for x in rows),
         "max_normalized_variational_mismatch":max(max(x["finite_cut_derivative_errors_per_dust"].values()) for x in rows),
         "all_inclusive_range":bounds(rows,"inclusive_coherent_response"),
         "all_net_charge_range":bounds(rows,"net_charge_projected_response")}
    target.write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print("FIELD",json.dumps({k:v for k,v in out.items() if k not in ("cases","normalization")}),flush=True)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
