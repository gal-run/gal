"""Cross-implementation prototype: Union3 binned SNe chi2, offset-profiled.

Committed as the cross-check artifact for src/lib/physics/sne.ts.
Executed in the regression suite against proto-union3.expected.txt
(offline fixtures). It keeps its OWN fixture parser by design — the
JS side shares scripts/union3-parse.cjs, and the point of this file
is that two independent transcriptions agree. Manual runs read the
committed tests/fixtures by default; --online re-downloads from the
pinned CobayaSampler/sn_data commit:

    python3 tests/prototypes/proto-union3.py [--online]

Runtime measurement: 27.8 s standalone on a GAL Runtime workstation with
Python 3.12.3 on 2026-11-10 IST (UTC+02:00), using the command
above without --online. This is a host-dependent budget check, not
part of the golden output.

Expected (excerpt):
    chi2(0, 0.315) = (26.411..., 43.083...)
    LCDM best: (23.959..., 0.0, 0.355)
    exchange nu=+0.10 slice best: (22.934..., 0.1, 0.39)

q_i = 5 log10((1+z_i) chi(z_i)); mu_th = q + c with c profiled analytically:
c_hat = (1^T C^-1 r0)/(1^T C^-1 1), chi2 = r0^T C^-1 r0 - (1^T C^-1 r0)^2/(1^T C^-1 1),
r0 = mu_obs - q.
Backgrounds: conserved E^2 = [Om(1+z)^3 + OL - nu]/(1-nu);
exchange E^2 = [Om(1+z)^{3(1-nu)} + OL - nu]/(1-nu).
"""
import hashlib
import math
import os
import urllib.request

# Pinned upstream commit (master HEAD at retrieval, 2026-11-08).
# Parse mapping: lcparam_full.txt fields 1 (zcmb) -> z, 4 (mb) -> mu;
# mag_covmat.txt: first token N, then N^2 row-major entries.
BASE = "https://raw.githubusercontent.com/CobayaSampler/sn_data/61d96434cafc2770928322c38e5a750e686368ae/Union3"
SHA256 = {
    "lcparam_full.txt": "a840fe71c606bda11b869dbfcacc21c0199a5dc393f3790d10a7b58de97deae7",
    "mag_covmat.txt": "64c79abd24bf5154bc1e38ad0c031e31dd6247cdcc5ca930829698169809a146",
}



FIXTURES = {
    "lcparam_full.txt": os.path.join(os.path.dirname(__file__), "..", "fixtures", "union3_lcparam_full.txt"),
    "mag_covmat.txt": os.path.join(os.path.dirname(__file__), "..", "fixtures", "union3_mag_covmat.txt"),
}
ONLINE = "--online" in os.sys.argv


def fetch(name):
    # Default: the committed fixtures (single source of truth, no
    # network). --online re-downloads from the pinned upstream commit
    # and verifies the same digests.
    if ONLINE:
        if not BASE.startswith("https://raw.githubusercontent.com/"):
            raise SystemExit(f"unexpected BASE host: {BASE}")
        # Redirect-safe opener: refuse any redirect that leaves the
        # pinned https host (sha256 protects integrity, but the
        # request must not land on an unintended host at all).
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                if not newurl.startswith("https://raw.githubusercontent.com/"):
                    raise SystemExit(f"refusing redirect to {newurl}")
                return super().redirect_request(req, fp, code, msg, headers, newurl)
        opener = urllib.request.build_opener(NoRedirect)
        with opener.open(f"{BASE}/{name}", timeout=60) as resp:
            final = resp.geturl()
            if not final.startswith("https://raw.githubusercontent.com/"):
                raise SystemExit(f"unexpected final URL: {final}")
            data = resp.read(10_000_001)
        if len(data) > 10_000_000:
            raise SystemExit(f"{name} exceeds size cap")
    else:
        with open(FIXTURES[name], "rb") as fh:
            data = fh.read()
    if hashlib.sha256(data).hexdigest() != SHA256[name]:
        raise SystemExit(f"sha256 mismatch for {name}")
    return data.decode()


pts = []
for line in fetch("lcparam_full.txt").splitlines():
    if line.startswith("#") or not line.strip():
        continue
    f = line.split()
    pts.append((float(f[1]), float(f[4])))  # zcmb, mb

vals = [float(x) for x in fetch("mag_covmat.txt").split()]
n = int(vals[0])
cov = [vals[1 + i * n : 1 + (i + 1) * n] for i in range(n)]
if not (n == len(pts) == 22):
    raise SystemExit(f"shape mismatch: n={n}, points={len(pts)}")
# symmetry check
mx = max(abs(cov[i][j] - cov[j][i]) for i in range(n) for j in range(n))
print(f"n={n} cov asymmetry max={mx:.2e} cov00={cov[0][0]}")


def chol(A):
    L = [[0.0] * len(A) for _ in A]
    for i in range(len(A)):
        for j in range(i + 1):
            s = A[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = math.sqrt(s) if i == j else s / L[j][j]
    return L


def solve(L, b):
    y = [0.0] * len(b)
    for i in range(len(b)):
        y[i] = (b[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    x = [0.0] * len(b)
    for i in range(len(b) - 1, -1, -1):
        x[i] = (y[i] - sum(L[k][i] * x[k] for k in range(i + 1, len(b)))) / L[i][i]
    return x


L = chol(cov)


def simpson(f, a, b, m=2000):
    h = (b - a) / m
    s = f(a) + f(b) + 4 * sum(f(a + h * i) for i in range(1, m, 2)) + 2 * sum(f(a + h * i) for i in range(2, m, 2))
    return s * h / 3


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


def Ez(z, nu, om, variant):
    ol = 1 - om
    pw = 3 * (1 - nu) if variant == "exchange" else 3
    e2 = (om * (1 + z) ** pw + ol - nu) / (1 - nu)  # both variants (conserved RVM closed form; exchange pw differs)
    # Fail loud (mirror ExchangeBackgroundError / TS domain errors):
    # clamping E2 at 0 would silently integrate through a singularity.
    if not (e2 > 0) or not math.isfinite(e2):
        raise SystemExit(f"E^2 <= 0 or non-finite in prototype Ez (z={z}, nu={nu}, om={om}, variant={variant})")
    return math.sqrt(e2)


def chi2_profiled(nu, om, variant="conserved", integrator=None):
    # Fixed Simpson remains the pin for the few single-point values;
    # grid scans pass adaptive Simpson to avoid 2000 panels per point
    # per cell. Both target the same integrals at ~1e-12 accuracy.
    integrate = integrator or simpson
    q = [5 * math.log10((1 + z) * integrate(lambda zp: 1 / Ez(zp, nu, om, variant), 0, z)) for z, _ in pts]
    r0 = [mu - qi for (_, mu), qi in zip(pts, q)]
    cinv_r = solve(L, r0)
    cinv_1 = solve(L, [1.0] * n)
    num = sum(cinv_r)
    den = sum(cinv_1)
    c_hat = num / den
    chi2 = sum(r0[i] * cinv_r[i] for i in range(n)) - num * num / den
    return chi2, c_hat


def scan(nu_list, om_list, variant):
    best = (1e18, None, None)
    for nu in nu_list:
        for om in om_list:
            c2, _ = chi2_profiled(nu, om, variant, integrator=adaptive_simpson)
            if c2 < best[0]:
                best = (c2, nu, om)
    return best


print("chi2(0, 0.315) =", chi2_profiled(0, 0.315))
print("chi2(0, 0.30)  =", chi2_profiled(0, 0.30))
# degeneracy: conserved
for nu, om in [(0.05, 0.30), (-0.08, 0.33), (0.1, 0.27)]:
    a, ca = chi2_profiled(nu, om)
    b, cb = chi2_profiled(0, om / (1 - nu))
    print(f"degeneracy nu={nu} om={om}: dChi2={a-b:+.2e} dOffset={ca-cb:+.2e}")
# Om range widened to 0.60: at nu=+0.30 the slice argmin sat ON the
# old 0.45 bound (clipped); the widened range keeps every quoted
# slice minimum interior.
oms = [0.20 + 0.005 * i for i in range(81)]
print("LCDM best:", scan([0.0], oms, "conserved"))
# Full headline range: the previous -0.05..+0.10 scan put its
# argmin on the +0.10 endpoint even though the +0.20 slice below was
# lower, so it was not a global minimum over the quoted slices.
nus = [-0.10 + 0.005 * i for i in range(81)]
print("exchange best:", scan(nus, oms, "exchange"))
# All nine headline slices (the TS suite pins the same vector):
for nu in (-0.10, -0.05, 0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30):
    print(f"exchange nu={nu:+.2f} slice best:", scan([nu], oms, "exchange"))
print("conserved nu profile (flat expected):", [round(scan([nu], oms, 'conserved')[0], 3) for nu in (-0.05, 0.0, 0.05)])
