"""Build a compact numerical source table from pinned journal and author artifacts."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import tarfile

SOURCES={
    "gff.tgz":("https://arxiv.org/src/2310.08484v3","63d3bf968d47f900cc26d44b8ec033280013bef4a396a7bf8d5f6e8332be1bdf"),
    "gff.pdf":("https://scoap3-prod-backend.s3.cern.ch/media/files/86455/10.1103/PhysRevLett.132.251904.pdf","c0ffedc47ba93e14bac288d5a921114a129ab7ee8b1f0e6ca1d5a91dad8a66e2"),
    "nist.txt":("https://physics.nist.gov/cuu/Constants/Table/allascii.txt","77fb90e66c40db3e6eb16630bc9c88e4c7c8beddbe5e71be406f2f26e3f67e67"),
    "callat_gA.h5":("https://raw.githubusercontent.com/callat-qcd/project_gA/9913f3615505ad760eccf2ba2f5e777b22d852e5/correlation_functions/callat_gA.h5","7256d97b63a601ab65164d24d8f7555bae00779d202977adb31dbc0d20b18039"),
}


def marginal(cell):
    m=re.fullmatch(r"(-?\d+\.\d+)\(([\d.]+)\)",cell.strip())
    value,error=m.groups()
    uncertainty=float(error) if "." in error else int(error)*10**(-len(value.split(".")[1]))
    return [float(value),uncertainty]


def main(folder, target):
    for name, (_,digest) in SOURCES.items():
        assert sha256((folder/name).read_bytes()).hexdigest()==digest,name
    with tarfile.open(folder/"gff.tgz") as archive:
        main=archive.extractfile("main.tex").read().decode()
        supplement=archive.extractfile("supplementary.tex").read().decode()
    total=next(row for row in main.splitlines() if row.startswith("{Total}"))
    numbers=[marginal(x) for x in total.split(r"\\")[0].split("&")[1:]]
    fit={}
    for line in supplement.splitlines():
        m=re.match(r"\{\$([AJD])_i\$\} & \{\$g\$\}",line)
        if m: channel=m.group(1)
        elif not line.startswith("&{$q$}"):continue
        pieces=line.split(r"\\")[0].split("&")
        comp="g" if m else "q"
        fit.setdefault(channel,{})[comp]={"dipole":[marginal(x) for x in pieces[2:4]],
                                          "z_expansion":[marginal(x) for x in pieces[5:8]]}
    assert all(set(fit[t])=={"q","g"} for t in ("A","J","D"))
    line=next(x for x in (folder/"nist.txt").read_text().splitlines()
              if x.startswith("proton mass energy equivalent in MeV"))
    vals=re.split(r"\s{2,}",line.strip())
    mass=[float(x.replace(" ","")) for x in vals[1:3]]
    assert "am=0.4169" in supplement and "0.091" in main and "170~" in main
    report={"sources":{k:{"url":v[0],"sha256":v[1]} for k,v in SOURCES.items()},
            "mass_MeV_value_and_standard_uncertainty":mass,"forward_total_fit_A_J_D":{
                "dipole":numbers[:3],"z_expansion":numbers[3:]},"quark_gluon_fit_parameters":fit,
            "gff_parameters":{"ensemble_am":.4169,"lattice_spacing_fm_approx":.091,"pion_mass_GeV_approx":.170,
                              "hbar_c_GeV_fm":.1973269804},
            "literature":{"GFF":"https://doi.org/10.1103/PhysRevLett.132.251904",
             "nucleon_propagator":"https://doi.org/10.1038/s41586-018-0161-8",
             "cosmological_action":"https://doi.org/10.1103/PhysRevD.83.043518",
             "CODATA_2022":"https://doi.org/10.1103/RevModPhys.97.025002",
             "Planck_2018":"https://doi.org/10.1051/0004-6361/201833910"},
            "scope":"PRL Table I reports fitted totals including correlations. Supplemental Table of dipole and z parameters gives marginal errors, with no joint parameter covariance in that table. Both are evaluated on the same finite lattice ensemble."}
    target.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")


def check_printed(pdf_path, sources_path, target):
    from pypdf import PdfReader
    inputs=json.loads(sources_path.read_text())
    assert sha256(pdf_path.read_bytes()).hexdigest()==SOURCES["gff.pdf"][1]
    wanted=sum((inputs["forward_total_fit_A_J_D"][key] for key in ("dipole","z_expansion")),[])
    candidates=[]
    for i,page in enumerate(PdfReader(pdf_path).pages):
        text=" ".join(page.extract_text().split()).replace("−","-").replace("ð","(").replace("Þ",")")
        for match in re.finditer(r"\bTotal\s+((?:-?\d+\.\d+\(\d+\)\s*){6})",text):
            values=[marginal(v) for v in re.findall(r"-?\d+\.\d+\(\d+\)",match.group(1))]
            candidates.append({"printed_page":i+1,"values_A_J_D_dipole_then_z":values})
    assert len(candidates)==1 and candidates[0]["values_A_J_D_dipole_then_z"]==wanted
    target.write_text(json.dumps({"published_tables":candidates,"source_pdf_sha256":SOURCES["gff.pdf"][1],
                     "six_central_values_and_errors_match_author_archive":True},indent=2,sort_keys=True)+"\n")


if __name__=="__main__":
    if sys.argv[1]=="check-printed":
        check_printed(*map(Path,sys.argv[2:]))
    else:
        main(*map(Path,sys.argv[1:]))
