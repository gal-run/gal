"""Reconstruct simulation measurements and observed supernova inputs from the archived sources."""
import argparse
import hashlib
import json
import re
from io import BytesIO
from pathlib import Path
import tarfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
INPUT=ROOT/"inputs"
FIGS=["Omega2GammaLogLogfit.pdf","Omega2GammaLogLogfit2.pdf"]
LABELS=["etaex","Gtabs","nupresults","lambdaH2","kappa4MF","kappa4F","kappa4RF","kappa4SF"]
def summ(b): return hashlib.sha256(b).hexdigest()
def archive_sources(s,receipts,tip):
    sources={}
    for kind,figures in (("causal",FIGS),("euclidean",["nupfit.pdf"])):
        with tarfile.open(s/"papers"/kind) as archive:
            for name in figures:
                actual=next(n for n in archive.getnames() if Path(n).name==name)
                sources[name]=archive.extractfile(actual).read()
    tex=(s/"papers/euclidean.tex").read_text()
    for label in LABELS:
        after=tex.split(r"\label{tab:"+label+"}",1)[1]
        table=after[after.index(r"\begin{tabular}"):after.index(r"\end{tabular}")+len(r"\end{tabular}")]
        sources[label+".tex"]=table.encode()
    for f in ("lcparam_DS17f.txt","sys_DS17f.txt"):sources[f]=(s/f).read_bytes()
    sources["SOURCES.txt"]=(
        "J. Ambjørn, J. Gizbert-Studnicki, A. Görlich and D. Németh, Is lattice quantum gravity asymptotically safe? "
        "Making contact between causal dynamical triangulations and the functional renormalization group, Phys. Rev. D 110, "
        "126006 (2024), https://doi.org/10.1103/PhysRevD.110.126006. Two original vector panels from Figure 5.\n"
        "M. Dai, W. Freeman, J. Laiho, M. Schiffer and J. Unmuth-Yockey, Dynamical dark energy from lattice quantum gravity, "
        "Phys. Rev. D 111, 034514 (2025), https://doi.org/10.1103/PhysRevD.111.034514. Original numerical tables and Figure 14. "
        "The two journal articles are provided under CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ .\n"
        "D. Scolnic et al., The Complete Light-curve Sample of Spectroscopically Confirmed SNe Ia from Pan-STARRS1 "
        "and Cosmological Constraints from the Combined Pantheon Sample, ApJ 859, 101 (2018), "
        "https://doi.org/10.3847/1538-4357/aab9bb . Original unaltered binned data from https://github.com/dscolnic/Pantheon/tree/"
        +tip+"/Binned_data .\n").encode()
    sources["source-hashes.json"]=(json.dumps(dict(original_downloads=receipts,pantheon_commit=tip,
        members={k:summ(v) for k,v in sources.items()}),indent=2)+"\n").encode()
    with ZipFile(INPUT/"volume-gravity-data.zip","w") as z:
        for name,b in sorted(sources.items()):
            q=ZipInfo(name,(2026,11,28,0,0,0));q.compress_type=ZIP_DEFLATED;z.writestr(q,b)

def rows(buf):
    group=None;sub=None
    for line in buf.decode().splitlines():
        line=re.sub(r"\\multirow\{[^}]+\}\{[^}]+\}\s*\{\\centering\s+([^}]+)\}",r"\1",line)
        if "&" not in line or r"\\" not in line:continue
        c=[x.replace("$","").strip() for x in line.split(r"\\")[0].split("&")]
        if c[0] and not re.fullmatch(r"[0-9.]+",c[0]):continue
        if c[0]:group=float(c[0])
        if group is not None: yield group,c
def number(cell):
    m=re.match(r"(-?\d+(?:\.\d+)?)(.*)",cell)
    v=m[1];places=len(v.split(".")[1]) if "." in v else 0
    return [float(v)]+[int(e)*10.**(-places) for e in re.findall(r"\((\d+)\)",m[2])]
def vector_panel(raw,blob):
    from math import log,exp
    page=PdfReader(BytesIO(raw)).pages[0];ops=page.get_contents().operations
    coords=[];ht=[];vt=[];stroke=None
    for i,(v,op) in enumerate(ops[:-1]):
        if op==b"RG":stroke=tuple(float(x) for x in v)
        if op!=b"m" or ops[i+1][1]!=b"l":continue
        x,y=map(float,v);X,Y=map(float,ops[i+1][0])
        if i+2<len(ops) and ops[i+2][1]==b"S" and x==X and stroke and stroke[0]>.98 and stroke[1]==0:coords.append((x,y,Y))
        if y==Y and 1.89<X-x<2.2:vt.append(y)
        if x==X and 1.89<y-Y<2.2 and y>155:ht.append(x)
    ht=sorted(set(ht));vt=sorted(set(vt),reverse=True)
    assert len(coords)==6 and len(ht)==4 and len(vt)==3
    xlo,xhi=(ht[1],ht[3]) if blob else (ht[0],ht[2])
    def vol(v):return 50000*exp(log(4)*(v-xlo)/(xhi-xlo))
    def prod(v):return 500*exp(log(4)*(v-vt[0])/(vt[-1]-vt[0]))
    return [[vol(x),prod((y+Y)/2),min(prod(y),prod(Y)),max(prod(y),prod(Y))] for x,y,Y in coords]
def extract():
    with ZipFile(INPUT/"volume-gravity-data.zip") as z:
        meta=json.loads(z.read("source-hashes.json"))
        assert all(summ(z.read(k))==v for k,v in meta["members"].items())
        panels={k:vector_panel(z.read(n),i==1) for i,(k,n) in enumerate(zip(("total","blob"),FIGS))}
        slopes=[];bare=[]
        for g,c in rows(z.read("lambdaH2.tex")):
            slopes.append(dict(group=g,N=int(c[1]),intercept=number(c[2]),nu=number(c[3])))
        for label in LABELS[4:]:
            for g,c in rows(z.read(label+".tex")):
                if c[1]:sub=float(c[1])
                bare.append(dict(group=g,beta=sub,N=int(c[2].replace(",","")),configurations=int(c[3].replace(",","")),
                                 kappa4=number(c[4]),flag=("*" in c[4] or "dagger" in c[4])))
        eta={str(g):number(c[1]) for g,c in rows(z.read("etaex.tex"))}
        newton={str(g):dict(G=number(c[1]),a_rel=number(c[2])) for g,c in rows(z.read("Gtabs.tex"))}
        colors={(1.,0.,0.):2.45,(1.,.64705,0.):3.,(0.,.5,0.):3.4,(0.,0.,1.):3.8}
        positions={g:[] for g in colors.values()};ops=PdfReader(BytesIO(z.read("nupfit.pdf"))).pages[0].get_contents().operations
        for i,(v,op) in enumerate(ops[:-4]):
            col=tuple(map(float,v)) if op==b"RG" else None
            if col not in colors or ops[i+1][1]!=b"d" or not ops[i+1][0][0]:continue
            if [x[1] for x in ops[i+2:i+5]]!=[b"m",b"l",b"S"]:continue
            a,b=[list(map(float,ops[t][0])) for t in (i+2,i+3)]
            if a[0]==b[0]:positions[colors[col]].append([a[0],(a[1]+b[1])/2])
        ticks=[[],[]]
        for i,(v,op) in enumerate(ops[:-1]):
            w,k=ops[i+1]
            if op!=b"m" or k!=b"l" or list(v)!=[0,0] or not 3.49<max(map(float,w))<3.51:continue
            axis=0 if float(w[0])==0 else 1
            m=next(a for a,cmd in reversed(ops[i-5:i]) if cmd==b"cm")
            ticks[axis].append(float(m[4+axis]))
        tx,ty=[sorted(set(t)) for t in ticks];assert len(tx)==4 and len(ty)==5
        for g,fig in positions.items():
            sample=[r for r in slopes if r["group"]==g];assert 1<len(fig)<=len(sample)
            for j,r in enumerate(sample):
                r["fig14"]=j<len(fig)
                if r["fig14"]:
                    px,py=sorted(fig)[j];r["figure_xy"]=[px,py]
                    r["figure_volume_sqrt"]=10+15*(px-tx[0])/(tx[-1]-tx[0])
                    r["figure_nu"]=.8*(py-ty[0])/(ty[-1]-ty[0])
                    assert abs(r["figure_nu"]-r["nu"][0])<.007
        return dict(causal_fig5=panels,euclidean_tab21=slopes,bare_ensembles=bare,eta_infinite=eta,newton=newton,
                    source=meta,log_fit={"A":[.146,.028,.027],"B":[.138,.010,.002]},
                    primordials={"source":"https://doi.org/10.1140/epjc/s10052-020-7727-y","BBN_only_central":.98,"halfwidth_95_4":.06})
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--source-dir",type=Path);ap.add_argument("--receipts",type=Path);ap.add_argument("--tip")
    args=ap.parse_args()
    if args.source_dir:archive_sources(args.source_dir,json.loads(args.receipts.read_text()),args.tip)
    print(json.dumps(extract(),indent=2))
