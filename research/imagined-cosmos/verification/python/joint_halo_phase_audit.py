"""Check disjoint Panphasia regions against the redshift-two FLAMINGO receipts."""
import argparse
import json
from pathlib import Path


def audit(d):
    source=json.loads((d/"independent-epochs.json").read_text())
    assert any(x["snapshot"]==37 and abs(x["redshift"]-2.)<1e-10 for x in source)
    # Published Table A3. Convert both octree regions to the same level.
    a=dict(label="Flamingo Gpc1",level=18,origin=[56034,71400,250000],side=1,archive="L1_m9_DMO")
    b=dict(label="Flamingo 2800",level=15,origin=[27965,4226,16598],side=3,archive="L2p8_m9_DMO")
    for q in (a,b):
        factor=2**(18-q["level"])
        q["level_18_interval"]=[[x*factor,(x+q["side"])*factor] for x in q["origin"]]
    disjoint=[u[1]<=v[0] or v[1]<=u[0] for u,v in zip(a["level_18_interval"],b["level_18_interval"])]
    assert all(disjoint)
    docs=dict(published_provenance="https://doi.org/10.1093/mnras/stad2419",published_location="Appendix B, Table A3",
        initial_phase_regions=[a,b],disjoint_octree_regions_by_axis=disjoint,
        example_archive_headers=source,qualifier="Two physical FLAMINGO realizations have independent Panphasia regions. Cosmological parameter variants within either volume reuse its own phases.")
    (d/"phase-audit.json").write_text(json.dumps(docs,indent=2)+"\n")
    print("PHASE_AUDIT",[(x["archive"],x["level_18_interval"]) for x in (a,b)],disjoint,flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    audit(parser.parse_args().output)
