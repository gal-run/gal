"""Test two fixed shape predictions against the public Pantheon+ covariance."""
import argparse
from hashlib import sha1, sha256
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from scipy.integrate import quad
from scipy.linalg import cho_factor, cho_solve, solve_triangular
from matter_clock import CONFIG, MODEL, S, j, y, om
import sympy as sp

BASE=Path(__file__).resolve().parents[1]
ARCHIVE=BASE/"inputs/matter-clock-pantheon.npz"
MANIFEST=BASE/"inputs/matter-clock-pantheon-sources.json"
COMMIT="c447f0fea703fcd0fff57de5000947b5ca81286b"
DIRECTORY="Pantheon%2B_Data/4_DISTANCES_AND_COVAR/"
NAMES=("Pantheon+SH0ES.dat","Pantheon+SH0ES_STAT+SYS.cov")


def prepare(folder):
    import csv
    import urllib.parse
    folder.mkdir(exist_ok=True,parents=True)
    sources={}
    for name in NAMES:
        path=folder/name
        url=f"https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/{COMMIT}/{DIRECTORY}{urllib.parse.quote(name)}"
        if not path.exists():
            with urlopen(url,timeout=65) as response:
                path.write_bytes(response.read())
        raw=path.read_bytes()
        actual=sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        meta_url=f"https://api.github.com/repos/PantheonPlusSH0ES/DataRelease/contents/{DIRECTORY}{urllib.parse.quote(name)}?ref={COMMIT}"
        with urlopen(meta_url,timeout=45) as response: upstream=json.load(response)["sha"]
        assert actual==upstream
        sources[name]={"url":url,"bytes":len(raw),"git_blob":actual,"sha256":sha256(raw).hexdigest()}
    with (folder/NAMES[0]).open() as stream:
        rows=list(csv.DictReader(stream,delimiter=" ",skipinitialspace=True))
    indices=[i for i,r in enumerate(rows) if .01<float(r["zHD"])<=float(S) and int(r["IS_CALIBRATOR"])==0]
    n=len(rows)
    raw=np.loadtxt(folder/NAMES[1])
    assert raw[0]==n and raw.size==1+n*n
    c=raw[1:].reshape(n,n)[np.ix_(indices,indices)]
    assert np.max(abs(c-c.T))<1e-10
    sel=[rows[i] for i in indices]
    np.savez_compressed(ARCHIVE,indices=indices,cid=np.array([r["CID"] for r in sel]),
        z=np.array([float(r["zHD"]) for r in sel]),zhel=np.array([float(r["zHEL"]) for r in sel]),
        m=np.array([float(r["m_b_corr"]) for r in sel]),cov=c)
    MANIFEST.write_text(json.dumps(dict(commit=COMMIT,files=sources,total=n,
        selection="0.01 < zHD <= 0.3365 and IS_CALIBRATOR=0; include repeated light curves"),indent=2)+"\n")


def run():
    src=np.load(ARCHIVE,allow_pickle=False)
    z,zhel,m,c=(src[k] for k in ("z","zhel","m","cov"))
    n=len(z); one=np.ones(n)
    l=np.linalg.cholesky(c)
    whiten=lambda v:solve_triangular(l,v,lower=True,check_finite=True)
    v=whiten(one)
    def fit(pred):
        resid=m-pred
        b=whiten(resid)
        intercept=np.dot(v,b)/np.dot(v,v)
        chi=np.dot(b-intercept*v,b-intercept*v)
        # Independent likelihood evaluation by solving the GLS normal equations
        # directly against the full covariance, without using the whitening factor.
        from scipy.linalg import solve
        sol=solve(c,np.column_stack((one,resid)),assume_a="sym")
        intercept2=one @ sol[:,1]/(one @ sol[:,0])
        d=resid-intercept2
        chi2=d @ solve(c,d,assume_a="sym")
        assert abs(chi-chi2)<1e-7 and abs(intercept-intercept2)<1e-11
        return dict(chi2=chi,profiled_absolute_magnitude=intercept,GLS_difference=abs(chi-chi2))
    def mags(distance):
        return 25+5*np.log10((1+zhel)*distance*CONFIG["units"]["c_m_s"]/1000/MODEL["H0_km_s_Mpc"])
    photon_primitive=sp.lambdify(y,j,"numpy")
    first=z-.4*z*z
    ref=mags(first)
    rival=mags(first-.09*float(S)*photon_primitive(z/float(S)))
    lcdm=mags(np.array([quad(lambda x:1/np.sqrt(om*(1+x)**3+1-om),0,a,epsabs=1e-12)[0] for a in z]))
    diff=whiten(rival-ref);diff-=v*(v@diff)/(v@v)
    scores={key:fit(val) for key,val in (("accelerating_now",ref),("decelerating_now",rival),("flat_Lambda_comparator",lcdm))}
    return dict(rows=n,distinct_cid=len(set(src["cid"])),redshifts=[min(z),max(z)],degrees_of_freedom=n-1,
        fits=scores,observed_delta_chi2_rival_minus_reference=scores["decelerating_now"]["chi2"]-scores["accelerating_now"]["chi2"],
        projected_pair_distance_sigma=float(np.linalg.norm(diff)),largest_model_magnitude_difference=float(np.max(abs(rival-ref))),
        scope="Fixed two histories on the specified low-redshift subset, independent intercept per fit; covariance includes systematics.")
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--prepare-inputs",type=Path)
    a=ap.parse_args()
    if a.prepare_inputs: prepare(a.prepare_inputs)
    print(json.dumps(run(),indent=2))
