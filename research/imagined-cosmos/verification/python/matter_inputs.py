"""Recover numerical table columns and scalar masses from primary authors' release material."""
import argparse
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import tarfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
ARCHIVE=ROOT/"inputs/matter-observations.zip"
FIGURE="shift-sym_beta0_1source.pdf"
def digest(b):return sha256(b).hexdigest()
def bundle(src):
    parts={}
    with tarfile.open(src/"binding") as ar:
        parts[FIGURE]=ar.extractfile(next(n for n in ar.getnames() if n.endswith(FIGURE))).read()
    srcs={k:(src/(k+".tex")).read_text() for k in ["binding","gravity-s2","planck-topology","planck-parameters"]}
    s=srcs["binding"];parts["binding-ensembles.tex"]=re.search(r"\\begin\{tabular\}.*?\\end\{tabular\}",s,re.S).group().encode()
    s=srcs["gravity-s2"]
    table=next(t for t in re.findall(r"\\begin\{tabular\}.*?\\end\{tabular\}",s,re.S) if "8246.7" in t)
    parts["s2-orbit.tex"]=table.encode()
    s=srcs["planck-parameters"];rows=[]
    for key,match in [("H_0","67.36"),(r"\Omega_\Lambda","0.6847"),(r"r_\ast","144.43"),(r"100\theta_\ast","1.04110")]:
        row=next(l for l in s.splitlines() if l.strip().startswith(key) and l.count("&")==6 and match in l)
        rows.append(row)
    parts["planck-table2.tex"]=("\n".join(rows)+"\n").encode()
    t=srcs["planck-topology"]
    limits=list(re.finditer(r"0\{?[.,]\}?97",t));assert limits
    # Keep the numerical threshold and a short nearby mathematical expression for source audit.
    parts["topology-value.txt"]=("\n".join(t[m.start()-24:m.end()+26].replace("\n"," ") for m in limits[:3])+"\n").encode()
    eht=(src/"eht").read_text()
    match=re.search(r"black hole mass of M = ([0-9.]+) \+/- ([0-9.]+)\(stat\) \+/-\s*([0-9.]+)\(sys\) 10\^9 Msun",eht)
    assert match
    raw=(src/"binding.tex").read_text();assert "3.9" in raw and "0.7" in raw and "quenched" in raw
    parts["reported-calibrations.json"]=(json.dumps(dict(M87_mass_billion_solar=list(map(float,match.groups())),binding_Planck_length_in_fiducial_dual_links=[3.9,.7],torus_Ri_over_chirec=.97,
        notes="Mass, statistical error and systematic error from EHT 2019 VI. Quenched matter calibration from the published Newtonian binding analysis, 2021. Cubic-torus volume limit uses the Planck 2015 likelihood threshold delta log L of -5.",
        doi=dict(binding="10.1103/PhysRevD.103.114511",EHT="10.3847/2041-8213/ab1141",S2="10.1051/0004-6361/202037813",topology="10.1051/0004-6361/201525829",params="10.1051/0004-6361/201833910")),indent=2)+"\n").encode()
    papers=json.loads((src/"receipts.json").read_text())
    more=json.loads((src/"primary.json").read_text())
    more["eht"]=json.loads((src/"extra.json").read_text())["eht"]
    receipts={**{k:papers[k] for k in ("binding","binding-aps","moves")},**more}
    meta={"originals":receipts,"members":{name:digest(b) for name,b in parts.items()}}
    parts["source-hashes.json"]=(json.dumps(meta,indent=2)+"\n").encode()
    with ZipFile(ARCHIVE,"w") as z:
        for name,b in sorted(parts.items()):
            zi=ZipInfo(name,(2026,11,28,0,0,0));zi.compress_type=ZIP_DEFLATED;z.writestr(zi,b)
def panel(raw):
    page=PdfReader(BytesIO(raw)).pages[0]
    assert "0.00 0.01 0.02 0.03 0.04 0.05" in page.extract_text()
    groups={(.122,.467,.706):4000,(1.,.498,.055):8000,(.173,.627,.173):16000,(.839,.153,.157):32000}
    xs=[];ys=[];points=defaultdict(list);seq=[];color=None
    for v,op in page.get_contents().operations:
        if op in (b"RG",b"rg",b"G",b"g"):color=tuple(round(float(c),3) for c in v)
        if op in (b"m",b"l",b"c",b"h"):seq.append((op,tuple(map(float,v))))
        if op not in (b"S",b"B",b"n",b"s",b"f",b"f*"):continue
        if len(seq)==2 and [x[0] for x in seq]==[b"m",b"l"]:
            (x,y),(X,Y)=seq[0][1],seq[1][1]
            if op==b"B" and color==(0.,):
                if x==X and abs(y-Y-3.5)<1e-4:xs.append(x)
                if y==Y and abs(x-X-3.5)<1e-4:ys.append(y)
            if op==b"S" and color in groups and x==X and Y>=y:
                points[groups[color]].append((x,y,Y))
        seq=[]
    xs=sorted(set(xs));ys=sorted(set(ys));assert len(xs)==6 and len(ys)==6,(xs,ys)
    rows=[]
    for n,values in sorted(points.items()):
        for x,y,Y in sorted(values):
            mass=.05*(x-xs[0])/(xs[-1]-xs[0])
            if mass <= 0 or mass>.0501:continue
            rows.append(dict(N=n,bare=round(mass,5),renormalized=.25*((y+Y)/2-ys[0])/(ys[-1]-ys[0]),sigma=.125*(Y-y)/(ys[-1]-ys[0])))
    assert len(rows)>140 and all(0<r["renormalized"] and r["sigma"]>=0 for r in rows)
    return rows
def extract():
    with ZipFile(ARCHIVE) as z:
        meta=json.loads(z.read("source-hashes.json"))
        assert all(digest(z.read(k))==v for k,v in meta["members"].items())
        p=panel(z.read(FIGURE));table=z.read("s2-orbit.tex").decode()
        def val(key):
            line=next(l for l in table.splitlines() if l.strip().startswith(key));c=line.split("&")
            return [float(c[1]),float(c[2])]
        params={}
        for key,line in zip(["H0","OmegaLambda","rstar_Mpc","theta100"],z.read("planck-table2.tex").decode().splitlines()):
            params[key]=[float(x.strip()) for x in line.split("&")[5].split(r"\pm")]
        s2={k:val(c) for k,c in [("mass_million",r"$M_\bullet"),("R0_pc","$R_0"),("a_mas","$a$"),("e","$e$"),("f_SP",r"$f_\mathrm{SP}")]}
        samples=[]
        for line in z.read("binding-ensembles.tex").decode().splitlines():
            if line[:1].isdigit() and "&" in line:
                c=line.replace("$","").replace("\\","").replace(" ","").split("&")
                samples.append(dict(relative_spacing=c[0],beta=float(c[1]),kappa2=float(c[2]),N=int(c[3]),configs=int(c[4])))
        return dict(source=meta,calibrations=json.loads(z.read("reported-calibrations.json")),planck=params,s2=s2,quenched_mass_points=p,quenched_ensembles=samples)
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--source-dir",type=Path);args=parser.parse_args()
    if args.source_dir:bundle(args.source_dir)
    print(json.dumps(extract(),indent=2))
