"""Independent prototype: DESI DR2 BAO Gaussian chi2, beta-profiled.

Committed as the cross-check artifact for src/lib/physics/bao.ts (values
pinned in tests/physics-regression.test.cjs: chi2(0, 0.315) = 14.154,
LCDM best chi2 = 10.274 at Om = 0.297). The regression suite executes it
against the committed fixtures (offline) and diffs stdout against
tests/prototypes/proto-bao.expected.txt; run manually the same way:

    python3 tests/prototypes/proto-bao.py | diff - tests/prototypes/proto-bao.expected.txt
"""
import atexit
import hashlib
import math
import os
import shutil
import urllib.request

BASE = "https://raw.githubusercontent.com/CobayaSampler/bao_data/bb0c1c9009dc76d1391300e169e8df38fd1096db/desi_bao_dr2"
SHA256 = {
    "desi_gaussian_bao_ALL_GCcomb_mean.txt": "9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585",
    "desi_gaussian_bao_ALL_GCcomb_cov.txt": "252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509",
}


_CACHE_DIR = None


def fetch(name):
    # Prefer the committed fixtures (byte-identical to upstream at the
    # pinned commit; sha256 verified below either way) so the prototype
    # runs offline in the test suite. Under PROTO_OFFLINE=1 (set by the
    # test suite) a missing fixture fails closed — no network in tests.
    # The download path remains for manual provenance refresh only.
    fixture = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fixtures", name)
    if not os.path.exists(fixture) and os.environ.get("PROTO_OFFLINE") == "1":
        raise SystemExit(f"fixture {name} missing and PROTO_OFFLINE=1 (no network in test mode)")
    if os.path.exists(fixture):
        with open(fixture, "rb") as fh:
            data = fh.read()
        if hashlib.sha256(data).hexdigest() != SHA256[name]:
            raise SystemExit(f"sha256 mismatch for fixture {name}")
        return data.decode()
    global _CACHE_DIR
    if _CACHE_DIR is None:
        import tempfile

        _CACHE_DIR = tempfile.mkdtemp(prefix="proto-bao-")
        atexit.register(shutil.rmtree, _CACHE_DIR, ignore_errors=True)
    path = os.path.join(_CACHE_DIR, name)
    if not os.path.exists(path):
        # Timeout + size cap; verify hash before anything is parsed.
        # Explicit raises (not assert) so verification survives python -O.
        with urllib.request.urlopen(f"{BASE}/{name}", timeout=60) as resp:
            data = resp.read(10_000_001)
        if len(data) > 10_000_000:
            raise SystemExit(f"{name} exceeds size cap")
        if hashlib.sha256(data).hexdigest() != SHA256[name]:
            raise SystemExit(f"sha256 mismatch for {name}")
        with open(path, "wb") as fh:
            fh.write(data)
    with open(path, "rb") as fh:
        data = fh.read()
    if hashlib.sha256(data).hexdigest() != SHA256[name]:
        raise SystemExit(f"sha256 mismatch for {name}")
    return data.decode()


# parse official files
pts=[]
for line in fetch('desi_gaussian_bao_ALL_GCcomb_mean.txt').splitlines():
    if line.startswith('#') or not line.strip(): continue
    z,v,q=line.split(); pts.append((float(z),float(v),q))
C=[[float(x) for x in line.split()] for line in fetch('desi_gaussian_bao_ALL_GCcomb_cov.txt').splitlines() if line.strip() and not line.startswith('#')]
n=len(pts)
if not (len(C)==n and all(len(r)==n for r in C)):
    raise SystemExit(f"covariance shape mismatch: {len(C)} rows vs {n} points")
d=[p[1] for p in pts]
# tiny dense solve via Cholesky
def chol(A):
    n=len(A); L=[[0.0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1):
            s=A[i][j]-sum(L[i][k]*L[j][k] for k in range(j))
            if i==j:
                if not (s > 0):
                    raise SystemExit(f"chol: non-positive pivot at {i} (s={s}); matrix not SPD")
                L[i][j]=math.sqrt(s)
            else:
                if not (L[j][j] > 0):
                    raise SystemExit(f"chol: non-positive diagonal at {j}; matrix not SPD")
                L[i][j]=s/L[j][j]
    return L
def solve(L,b):
    n=len(b); y=[0.0]*n; x=[0.0]*n
    for i in range(n): y[i]=(b[i]-sum(L[i][k]*y[k] for k in range(i)))/L[i][i]
    for i in range(n-1,-1,-1): x[i]=(y[i]-sum(L[k][i]*x[k] for k in range(i+1,n)))/L[i][i]
    return x
L=chol(C); Cinv_d=solve(L,d)
# background
def E(z,nu,Om):
    OL=1-Om
    e2=(Om*(1+z)**3+OL-nu)/(1-nu)
    if not (e2>0) or not math.isfinite(e2):
        raise SystemExit(f"E^2 not finite positive at z={z} (nu={nu}, Om={Om})")
    return math.sqrt(e2)
def chi(z,nu,Om): # Simpson fixed fine grid; E inlined (identical fp ops)
    OL=1-Om; inv=1/(1-nu)
    N=2000; h=z/N; s=0.0
    for i in range(N+1):
        w=1 if i in (0,N) else (4 if i%2 else 2)
        zz=i*h
        e2=(Om*(1+zz)**3+OL-nu)*inv
        if not (e2>0) or not math.isfinite(e2):
            raise SystemExit(f"E^2 not finite positive at z={zz} (nu={nu}, Om={Om})")
        s+=w/math.sqrt(e2)
    return s*h/3
_qvec_cache={}
def qvec(nu,Om):
    # Memoized across the LCDM/RVM/profile scans (grids overlap); pure
    # function of (nu, Om), so caching cannot change any value.
    key=(nu,Om)
    q=_qvec_cache.get(key)
    if q is None:
        q=[]
        for z,v,kind in pts:
            if kind=='DM_over_rs': q.append(chi(z,nu,Om))
            elif kind=='DH_over_rs': q.append(1/E(z,nu,Om))
            elif kind=='DV_over_rs': q.append((z*chi(z,nu,Om)**2/E(z,nu,Om))**(1/3))
            else: raise SystemExit(f'unknown BAO kind {kind!r}')
        _qvec_cache[key]=q
    return q
def profiled(nu,Om):
    q=qvec(nu,Om); Cinv_q=solve(L,q)
    beta=sum(qi*di for qi,di in zip(Cinv_q,d))/sum(qi*ci for qi,ci in zip(q,Cinv_q))
    r=[di-beta*qi for di,qi in zip(d,q)]; Cinv_r=solve(L,r)
    return sum(ri*ci for ri,ci in zip(r,Cinv_r)), beta
# LCDM scan Om
best=(1e9,None,None,None)
Om=0.20
while Om<=0.4501:
    c2,b=profiled(0.0,Om)
    if c2<best[0]: best=(c2,0.0,Om,b)
    Om+=0.001
lcdm_best_chi2=best[0]
print(f"LCDM best: chi2={best[0]:.3f} Om={best[2]:.3f} beta={best[3]:.3f} (dof=11)")
# RVM scan
best=(1e9,None,None,None)
nu=-0.10
while nu<=0.1001:
    Om=0.20
    while Om<=0.4501:
        c2,b=profiled(nu,Om)
        if c2<best[0]: best=(c2,nu,Om,b)
        Om+=0.002
    nu+=0.002
print(f"RVM  best: chi2={best[0]:.3f} nu={best[1]:.3f} Om={best[2]:.3f} beta={best[3]:.3f} (dof=10)")
# Planck-ish point check
c2,b=profiled(0.0,0.315); print(f"LCDM Om=0.315: chi2={c2:.3f} beta={b:.3f}")

print("\nnu profile (Om,beta profiled):")
print("# sub-0.01 dChi2_vs_LCDMbest values below are Om-grid discretization noise on an")
print("# exactly flat profile (twin identity), not evidence for nu != 0.")
for nu in [-0.10,-0.05,-0.022,0.0,0.045,0.05,0.10]:
    bb=(1e9,None)
    Om=0.20
    while Om<=0.4501:
        c2,b=profiled(nu,Om)
        if c2<bb[0]: bb=(c2,Om)
        Om+=0.001
    print(f"  nu={nu:+.3f} chi2={bb[0]:.3f} at Om={bb[1]:.3f}  dChi2_vs_LCDMbest={bb[0]-lcdm_best_chi2:+.3f}")
