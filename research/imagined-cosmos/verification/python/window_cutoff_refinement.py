"""Check optimizer stationarity on the unresolved sparse-volume combined challenge."""
import argparse
import json
from pathlib import Path

import numpy as np

from joint_halo_study import as_json, scene
from large_z2_blind import design_for
from large_z2_modes import projection
from staggered_operator import hash_file
from window_cutoff_study import lineage, run_case, signals
from window_velocity import VelocityBasis, WindowFit


def run(root, output, hidden):
    stamp=json.loads((root/"verification/results/window-cutoff-commitment.json").read_text())
    assert stamp["answer_sha256"]==hash_file(hidden/"answer.json")
    answer=json.loads((hidden/"answer.json").read_text())
    path,source=lineage(root,"large")
    d=scene(path)
    p=np.ones(len(d["particles"]),bool)
    h=d["main"]
    held=d["held"]
    basis=VelocityBasis(float(d["box"]),d["particles"],d["halo"][:,:3],.182)
    w=projection(design_for(root))
    model=WindowFit(basis,basis.views(p,h,held),"periodic",w,mix_steps=True)
    obs=signals(d,"large",np.array(answer["coefficients"]))[0]["combined"]
    fit=run_case(model,*obs,(p,h),held)
    assert len(fit["history"])<=24
    as_json(output,fit)
    print("WINDOW_REFINEMENT",source["phase_label"],fit["valid"],len(fit["history"]),
          sum(x.get("accepted_mixing",False) for x in fit["history"]),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("output",type=Path)
    p.add_argument("hidden",type=Path)
    a=p.parse_args();run(a.root,a.output,a.hidden)
