"""Replay the staggered calibration decision and validate explicit alias witnesses."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import tempfile

import numpy as np

from sahyadri_replay import compare
from staggered_alias import COMPLEMENT, OFFSETS
from staggered_calibration import decide, reduce_archive
from staggered_joint import reduce as reduce_joint
from staggered_operator import hash_file
from staggered_sweep import table as verify_sweep
from staggered_wide import reduce as reduce_wide


def witness_check(v,offsets,native):
    mode=np.array(v["mode_indices"])
    c=np.array(v["coefficients_before_center_phase"])
    axis=mode/np.linalg.norm(mode,axis=1,keepdims=True)
    leading=v["low_modes"]
    assert np.linalg.norm(c[:leading])>.99
    assert v["low_science_rms"]>.65
    rng=np.random.default_rng(8192155)
    native_indices=np.vstack([2*rng.integers(0,native//2,size=(8,3))+offset for offset in offsets])
    phase=2*np.pi/native*(native_indices@mode.T)
    q=(np.cos(phase)+1j*np.sin(phase))
    speed=q@(c[:,None]*axis)
    low=q[:,:leading]@(c[:leading,None]*axis[:leading])
    rel=np.linalg.norm(speed)/np.linalg.norm(low)
    assert rel<3e-12
    return float(rel)


def verify(root):
    home=root/"verification"
    report=json.loads((home/"results/staggered-z2-calibration.json").read_text())
    a=report["physical"]
    ref=a["truth"]
    b=(json.dumps(ref,sort_keys=True)+"\n").encode()
    commitment=json.loads((home/"results/staggered-z2-blind-commitment.json").read_text())
    assert sha256(b).hexdigest()==commitment["answer_sha256"]==a["commitment"]["answer_sha256"]
    for path,digest in report["asset_sha256"].items():
        assert hash_file(home/"assets"/path)==digest
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        with np.load(home/"assets/staggered-z2-equations.npz",allow_pickle=False) as s:
            for label,reduction in (("physical",reduce_archive),("downsample",reduce_archive),("joint",reduce_joint)):
                p=d/f"{label}.npz"
                prefix=label+"__"
                np.savez(p,**{k[len(prefix):]:s[k] for k in s.files if k.startswith(prefix)})
                outcome=reduction(root,p,ref)
                if label=="joint":
                    compare(outcome,report["joint_ideal"]["comparison"])
                else:
                    compare(outcome,{k:report[label][k] for k in outcome})
                    compare(decide(outcome,report[label]["decision"]["accuracy_target"]),report[label]["decision"])
            wide_prefix="wider__"
            wide_file=d/"wider.npz"
            np.savez(wide_file,**{k[len(wide_prefix):]:s[k] for k in s.files if k.startswith(wide_prefix)})
            compare(reduce_wide(root,wide_file,ref),report["wide_mode_test"]["reduction"])
            medium={k[len("intermediate__"):]:s[k] for k in s.files if k.startswith("intermediate__")}
            compare(verify_sweep(root,d/"joint.npz",medium),report["shortwave_sweep"])
    options={"first":OFFSETS,"second":COMPLEMENT,"joint":np.vstack((OFFSETS,COMPLEMENT))}
    found=[]
    for item in report["alias"]["controls"]:
        for layout,row in item["comparison"].items():
            if row["cancellation"]:
                found.append(witness_check(row["cancellation"],options[layout],report["alias"]["native_grid_side"]))
    assert len(found)>=6
    for label in ("physical","downsample"):
        case=report[label]["diagnostics"]
        assert case["methods"]["exact_aperture"]["independent_solver"]["relative_qr_svd_agreement"]<2e-9
        for method in case["methods"].values():
            assert all(q["full_numerical_rank"] for q in method["rank"])
    print(f"REPLAY calibrated both physical subcubes and the ideal joint controls. Verified {len(found)} independent alias cancellations (max residual {max(found):.3g}).")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    verify(p.parse_args().root)
