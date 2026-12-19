"""Merge two published-in-index raw SOAP samples with exact original row identity."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

import numpy as np

from large_z2_study import coverage


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream,"sha256").hexdigest()


def read_capture(folder):
    manifest=json.loads((folder/"halo-receipt.json").read_text())
    columns={k:[] for k in ("positions","velocities","mass","index")}
    for entry in manifest["files"]:
        p=folder/entry["file"]
        assert digest(p)==entry["sha256"]
        with np.load(p,allow_pickle=False) as f:
            for k in columns:
                columns[k].append(f[k])
    return {k:np.concatenate(v) for k,v in columns.items()},manifest


def merge(first,second):
    x={k:np.concatenate((first[k],second[k]),axis=0) for k in first}
    order=np.argsort(x["index"],kind="stable")
    for key in x:
        x[key]=x[key][order]
    dups=np.flatnonzero(np.diff(x["index"])==0)
    for key in ("positions","velocities","mass"):
        np.testing.assert_array_equal(x[key][dups],x[key][dups+1])
    keep=np.r_[True,np.diff(x["index"])!=0]
    return {k:v[keep] for k,v in x.items()},len(dups)


def halo_table(q):
    return np.column_stack((q["positions"],q["velocities"],q["mass"]))


def run(root,out):
    first,a=read_capture(root/"data")
    second,b=read_capture(root/"finer-halo")
    assert a["source"]==b["source"] and a["redshift"]==b["redshift"] and a["box_hmpc"]==b["box_hmpc"]
    all_hosts, dup=merge(first,second)
    L=a["box_hmpc"]
    start=L/4
    box=L/4
    result={}
    for label,row in (("coarse",first),("fine",second),("union",all_hosts)):
        xyz=row["positions"]
        use=np.all((xyz>=start)&(xyz<start+box),axis=1)
        host=halo_table(row)
        local=host[use].copy()
        local[:,:3]-=start
        np.save(out/f"haloes-{label}.npy",local)
        result[label]=dict(all_box=coverage(host,L),subcube=coverage(local,box),
                           subcube_hosts=len(local),full_hosts=len(host))
    (out/"halo-window.json").write_text(json.dumps(dict(
        source=a["source"],box_hmpc=L,cube_box_hmpc=box,
        source_rows_by_window=[len(q["starts"])*q["rows_per_stratum"] for q in (a,b)],
        independent_halo_row_deduplication=dup,samples=result),indent=2,allow_nan=False)+"\n")
    for k,v in result.items():
        print("HALO_WINDOW",k,v["full_hosts"],v["all_box"][0]["empty_macro_cells"],v["subcube_hosts"],
              v["subcube"][0]["empty_macro_cells"],flush=True)
    print("HALO_OVERLAP",dup,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("prior",type=Path);p.add_argument("out",type=Path)
    a=p.parse_args();run(a.prior,a.out)
