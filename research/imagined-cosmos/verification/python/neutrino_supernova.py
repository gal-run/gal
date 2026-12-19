"""Uncalibrated distances from the Riess et al. 1998 journal tables. No held-out survey is read."""
from pathlib import Path
import argparse,hashlib,io,json,re
import numpy as np
V=Path(__file__).resolve().parents[1]
SRC="https://www.physics.rutgers.edu/~saurabh/physics690.spring08/Riess-etal-1998.pdf"
HASH="c74486cbef5443c6e86d9f600b4a4709c3a83a2a65ccfc9a602f5af11bef9e9b"
C=299792.458

def extract(path):
    from pypdf import PdfReader
    if path:blob=Path(path).read_bytes()
    else:
        from urllib.request import urlopen
        with urlopen(SRC,timeout=45) as r:blob=r.read()
    assert hashlib.sha256(blob).hexdigest()==HASH
    doc=PdfReader(io.BytesIO(blob));rows=[]
    for page,table in [(12,5),(27,10)]:
        text=doc.pages[page-1].extract_text(extraction_mode="layout",layout_mode_strip_rotated=False)
        assert "TABLE "+str(table) in " ".join(text.split())
        for line in text.splitlines():
            q=re.match(r"^\s*(19\d\d[A-Za-z]{1,2})\s+\.+\s+(\d+\.\d+)\s+(.+)$",line)
            if not q:continue
            name,x,other=q.groups()
            obs=re.findall(r"(\d{2}\.\d+)\((0\.\d+)\)",other)
            mu,sigma=obs[-1] if table==5 else obs[0]
            z=float(x) if table==5 else 10**float(x)/C
            rows.append(dict(sn=name,z=z,table=table,distance_modulus=float(mu),sigma=float(sigma),
                             published_redshift_column=float(x),page=page))
    assert len(rows)==37 and len({q["sn"] for q in rows})==37
    out=dict(source=SRC,doi="10.1086/300499",journal_pdf_sha256=HASH,rows=rows,
             redshift_columns="Table 5 z (two decimal places); Table 10 log10(cz / km s^-1). All entries retained.")
    (V/"inputs/neutrino-supernovae.json").write_text(json.dumps(out,indent=2)+"\n")
    return out

def analyze(rows,ref,pec=300.,systematic=0):
    z=np.array([r["z"] for r in rows]);hi=z>.2
    y=np.array([r["distance_modulus"] for r in rows])
    sig=np.array([r["sigma"] for r in rows])
    d=(1+z)*np.log1p(z) if ref=="flat" else z*(1+z/2)
    dp=1+np.log1p(z) if ref=="flat" else 1+z
    err=np.hypot(sig,5/np.log(10)*dp/d*(1+z)*pec/C)
    r=y-5*np.log10(d);w=1/err**2
    low=np.average(r[~hi],weights=w[~hi]);high=np.average(r[hi],weights=w[hi])
    se=np.sqrt(1/sum(w[~hi])+1/sum(w[hi])+systematic**2)
    X=np.stack([np.ones(len(z)),hi],axis=1)
    cov=np.diag(err**2)+systematic**2*np.outer(hi.astype(float),hi.astype(float))
    W=np.linalg.solve(cov,X); covtheta=np.linalg.inv(X.T@W)
    theta=covtheta@(W.T@r)
    assert abs(theta[1]-(high-low))<1e-11 and abs(covtheta[1,1]**.5/se-1)<1e-12
    return dict(delta_mag=high-low,se_mag=se,z_stat=(high-low)/se,near_intercept=low,pec_km_s=pec,
                diff_systematic_mag=systematic,reference=ref)
def main():
    p=argparse.ArgumentParser();p.add_argument("--extract",action="store_true");p.add_argument("--pdf");args=p.parse_args()
    inputs=extract(args.pdf) if args.extract else json.loads((V/"inputs/neutrino-supernovae.json").read_text())
    rows=[q for q in inputs["rows"] if (q["table"]==10 and .01<=q["z"]<.15) or (q["table"]==5 and q["z"]>.2)]
    cases=[analyze(rows,ref,pec,s) for ref in ["flat","milne"] for pec in [0.,300.] for s in [0.,.02,.05,.10]]
    leave=[analyze([t for t in rows if t!=q],"flat")["delta_mag"] for q in rows]
    result=dict(near=sum(q["table"]==10 for q in rows),far=sum(q["table"]==5 for q in rows),
                excluded=[q["sn"] for q in inputs["rows"] if q not in rows],cases=cases,loo_delta_minmax=[min(leave),max(leave)],
                unconfirmed_redshift_note="Table 5 includes SN 1997ck. The leave-one-out check removes it explicitly.",
                without_1997ck=analyze([q for q in rows if q["sn"]!="1997ck"],"flat"),
                conventions="Quoted two-decimal high-z redshifts; published diagonal MLCS errors, supplemental coherent high-minus-low magnitude uncertainty. No full historical covariance supplied.")
    (V/"results/neutrino-supernova.json").write_text(json.dumps(result,indent=2)+"\n")
    print("SUPERNOVA",result["near"],result["far"],cases[4],cases[6],cases[12],result["loo_delta_minmax"],result["excluded"])
if __name__=="__main__":main()
