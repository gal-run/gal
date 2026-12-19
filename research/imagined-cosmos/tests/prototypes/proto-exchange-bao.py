"""Cross-implementation prototype: exchange-variant DESI DR2 BAO profile.

SCOPE: same scope as proto-fsigma8.py — a TRANSCRIPTION check. The
exchange E(z) below is the identical closed form as theory.ts's
exchangeE2, re-implemented in Python, so agreement with the golden
pins validates coding fidelity across languages, not the exchange
closure itself. (No published-value validation of the closure is
claimed anywhere in this stack at this level.)

Committed as the cross-check artifact for the exchange BAO results in
tests/physics-regression.test.cjs (global best chi2 ~ 9.71 at nu ~ +0.02).

Executed in the default regression suite (python-golden policy).
Inputs are the COMMITTED fixtures (tests/fixtures/, sha256-checked
below on every run, fully offline); --online re-downloads from the
pinned upstream commit instead:

    python3 tests/prototypes/proto-exchange-bao.py [--online]
"""
import hashlib
import math
import os
import urllib.request

BASE = "https://raw.githubusercontent.com/CobayaSampler/bao_data/bb0c1c9009dc76d1391300e169e8df38fd1096db/desi_bao_dr2"
SHA256 = {
    "desi_gaussian_bao_ALL_GCcomb_mean.txt": "9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585",
    "desi_gaussian_bao_ALL_GCcomb_cov.txt": "252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509",
}


import sys

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fixtures")


def fetch(name):
    # Default: committed fixture (offline). --online: fresh download
    # from the pinned commit. Hash verified either way before parsing.
    if "--online" in sys.argv:
        with urllib.request.urlopen(f"{BASE}/{name}", timeout=60) as resp:
            data = resp.read(10_000_001)
        if len(data) > 10_000_000:
            raise SystemExit(f"{name} exceeds size cap")
    else:
        with open(os.path.join(FIXTURES, name), "rb") as fh:
            data = fh.read()
    if hashlib.sha256(data).hexdigest() != SHA256[name]:
        raise SystemExit(f"sha256 mismatch for {name}")
    return data.decode()


pts=[]
for line in fetch('desi_gaussian_bao_ALL_GCcomb_mean.txt').splitlines():
    if line.startswith('#') or not line.strip(): continue
    z,v,q=line.split(); pts.append((float(z),float(v),q))
C=[[float(x) for x in line.split()] for line in fetch('desi_gaussian_bao_ALL_GCcomb_cov.txt').splitlines() if line.strip() and not line.startswith('#')]
d=[p[1] for p in pts]
def chol(A):
    n=len(A); L=[[0.0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1):
            s=A[i][j]-sum(L[i][k]*L[j][k] for k in range(j))
            L[i][j]=math.sqrt(s) if i==j else s/L[j][j]
    return L
def solve(L,b):
    n=len(b); y=[0.0]*n; x=[0.0]*n
    for i in range(n): y[i]=(b[i]-sum(L[i][k]*y[k] for k in range(i)))/L[i][i]
    for i in range(n-1,-1,-1): x[i]=(y[i]-sum(L[k][i]*x[k] for k in range(i+1,n)))/L[i][i]
    return x
L=chol(C)
def E(z,nu,Om,ex):
    OL=1-Om
    m=Om*(1+z)**(3*(1-nu)) if ex else Om*(1+z)**3
    e2 = (m + OL - nu) / (1 - nu)
    if e2 <= 0:
        raise SystemExit(f"exchange E^2 <= 0 (mirror of ExchangeBackgroundError)")
    return math.sqrt(e2)
def adaptive_simpson(f, a, b, tol=1e-12, max_depth=20):
    def panel(left, right, f_left, f_mid, f_right):
        return (right - left) * (f_left + 4 * f_mid + f_right) / 6

    def recurse(left, right, epsilon, whole, f_left, f_right, f_mid, depth):
        mid = (left + right) / 2
        left_mid = (left + mid) / 2
        right_mid = (mid + right) / 2
        f_left_mid = f(left_mid)
        f_right_mid = f(right_mid)
        left_panel = panel(left, mid, f_left, f_left_mid, f_mid)
        right_panel = panel(mid, right, f_mid, f_right_mid, f_right)
        delta = left_panel + right_panel - whole
        if abs(delta) <= 15 * epsilon:
            return left_panel + right_panel + delta / 15
        if depth <= 0:
            raise SystemExit(
                f"adaptive Simpson depth exhausted on [{left}, {right}] "
                f"with error estimate {abs(delta) / 15:.3e} > {epsilon:.3e}"
            )
        return (
            recurse(left, mid, epsilon / 2, left_panel, f_left, f_mid, f_left_mid, depth - 1)
            + recurse(mid, right, epsilon / 2, right_panel, f_mid, f_right, f_right_mid, depth - 1)
        )

    mid = (a + b) / 2
    f_a, f_b, f_mid = f(a), f(b), f(mid)
    whole = panel(a, b, f_a, f_mid, f_b)
    return recurse(a, b, tol, whole, f_a, f_b, f_mid, max_depth)


def chi(z,nu,Om,ex):
    return adaptive_simpson(lambda zp: 1 / E(zp, nu, Om, ex), 0, z)
def profiled(nu,Om,ex):
    q=[]
    for z,v,k in pts:
        if k=='DM_over_rs': q.append(chi(z,nu,Om,ex))
        elif k=='DH_over_rs': q.append(1/E(z,nu,Om,ex))
        else: q.append((z*chi(z,nu,Om,ex)**2/E(z,nu,Om,ex))**(1/3))
    cq=solve(L,q)
    beta=sum(a*b for a,b in zip(cq,d))/sum(a*b for a,b in zip(q,cq))
    r=[di-beta*qi for di,qi in zip(d,q)]; cr=solve(L,r)
    return sum(a*b for a,b in zip(r,cr)),beta
def best_over_om(nu,ex):
    # Integer-indexed grid (no float accumulation in the loop
    # variable; endpoint decisions are exact by construction).
    bb=(1e18,None,None)
    for j in range(351):
        Om=0.15+0.001*j
        c2,b=profiled(nu,Om,ex)
        if c2<bb[0]: bb=(c2,Om,b)
    return bb
# Compute the full exchange nu grid ONCE; the printed slices and
# the global best both come from it (no duplicated scans).
def main():
    exchange_grid = {}
    for i in range(41):
        nu = round(-0.1 + 0.005 * i, 3)
        exchange_grid[nu] = best_over_om(nu, True)
    print("Exchange variant BAO-only profile (Om,beta profiled):")
    for nu in [-0.05,-0.02,-0.01,0.0,0.01,0.02,0.05,0.1]:
        c2,Om,b=exchange_grid[nu]
        print(f"  nu={nu:+.2f} chi2={c2:.3f} Om={Om:.3f} beta={b:.3f}")
    print("Conserved (control):")
    for nu in [-0.05,0.0,0.05]:
        c2,Om,b=best_over_om(nu,False)
        print(f"  nu={nu:+.2f} chi2={c2:.3f} Om={Om:.3f} beta={b:.3f}")
    bb=min((c2,nu,Om,b) for nu,(c2,Om,b) in exchange_grid.items())
    print(f"Exchange global best: chi2={bb[0]:.3f} nu={bb[1]:.3f} Om={bb[2]:.3f} beta={bb[3]:.3f} (dof=10)")


if __name__ == "__main__":
    main()