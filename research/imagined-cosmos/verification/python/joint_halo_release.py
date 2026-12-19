"""Assemble the independent-phase joint velocity calibration and replayable evidence."""
import argparse
import json
from pathlib import Path
from shutil import copyfile

from joint_halo_study import as_json
from staggered_operator import hash_file


def load(path):
    return json.loads(path.read_text())


def known(f,truth):
    result=dict(valid=f["valid"],node_error=f["node_B"]-truth)
    if f["valid"]:
        result["upper_abs_approx95"]=abs(result["node_error"])+1.96*f["internal_sigma"]
    return result


def release(root,out):
    result=root/"verification/results"
    assets=root/"verification/assets"
    doc=load(out/"joint-result.json")
    truth=doc["known_response"]["expected_node_B"]
    doc["phase_audit"]=load(out/"phase-audit.json")
    doc["archive_check"]=load(out/"source-probe.json")
    doc["dense_check"]=load(out/"proof.json")
    doc["sahyadri_spectrum"]=load(out/"sahyadri-shortwave.json")
    doc["sahyadri_transfer"]=load(out/"sahyadri-result.json")
    doc["higher_mass"]={}
    doc["refinement"]={}
    for phase in ("large","independent"):
        p=out/f"{phase}-upper-sealed.json"
        assert hash_file(p)==(out/f"{phase}-upper-sha.txt").read_text().strip()
        record=load(p)
        record["known_check"]=known(record["known"],truth)
        doc["higher_mass"][phase]=record
        d=load(out/f"{phase}-refinement.json")
        d["known_checks"]={k:known(v,truth) for k,v in d["known"].items()}
        doc["refinement"][phase]=d
    files={}
    for name in ("large","independent","large-upper","independent-upper"):
        path=assets/f"joint-halo-{name}-inputs.npz"
        raw=out/f"{name}-inputs.npz"
        copyfile(raw,path)
        sha=hash_file(path)
        ds=load(out/f"{name}-inputs.json")["input_sha256"]
        assert ds==sha
        files[path.name]=sha
    doc["asset_sha256"]=files
    as_json(result/"joint-halo-calibration.json",doc)
    matched=doc["phases"]["independent"]["decision"]["shared"]["known"]["shared_shortwave"]
    baseline=doc["phases"]["independent"]["decision"]["band"]["known"]["shared_shortwave"]
    threshold=doc["signed_accuracy_budget"]
    first=matched.get("upper_abs_approx95")
    before=baseline.get("upper_abs_approx95")
    note=f"The joint particle–halo model used physically measured apertures and two distinct redshift-two FLAMINGO realizations. The independent cube supplied {doc['phases']['independent']['evidence']['provenance']['matter_sites']:,} particle sites. "
    if first is not None and before is not None:
        note+=f"On the independent geometry, the shared field changed the controlled short-wave error bound from {100*before:.4f}% to {100*first:.8f}%. "
    p=doc["refinement"]["independent"]["pairs"].get("particle_split",{})
    v=p.get("upper_abs_approx95")
    if v is not None:
        note+=f"The independently phased physical split gives a {100*v:.4f}% bound under the solver-refined shared fit. "
    note+=f"{len(doc['passed_both'])} of three registered models cleared the complete {100*threshold:.6f}% test in both boxes."
    print("SUMMARY",note,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path);p.add_argument("out",type=Path)
    a=p.parse_args();release(a.root,a.out)
