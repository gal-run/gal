"""Compile the ACT DR6 v1.2 lensing-only baseline, in the public likelihood convention."""

import hashlib, json, sys, tarfile, urllib.request, shutil
from pathlib import Path
from tempfile import NamedTemporaryFile
import numpy as np

URL = "https://lambda.gsfc.nasa.gov/data/suborbital/ACT/ACT_dr6/likelihood/data/ACT_dr6_likelihood_v1.2.tgz"
FILES = (
    "clkk_bandpowers_act.txt",
    "binning_matrix_act.txt",
    "covmat_act_cmbmarg.txt",
    "covmat_act.txt",
    "cosmo2017_10K_acc3_lenspotentialCls.dat",
)


def run(root, d):
    d.mkdir(parents=True, exist_ok=True)
    a = d / URL.split("/")[-1]
    if not a.exists():
        with (
            urllib.request.urlopen(URL, timeout=180) as h,
            NamedTemporaryFile(dir=d, delete=False) as f,
        ):
            temp = Path(f.name)
            shutil.copyfileobj(h, f)
        temp.replace(a)
    with a.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    target = root / "verification/results/velocity-act-inputs.json"
    if target.exists() and json.loads(target.read_text())["archive_sha256"] != digest:
        raise ValueError("ACT v1.2 fingerprint changed")
    checks = {}
    with tarfile.open(a, "r|gz") as tar:
        for m in tar:
            n = Path(m.name).name
            if m.isfile() and n in FILES:
                raw = tar.extractfile(m).read()
                checks[n] = hashlib.sha256(raw).hexdigest()
                (d / n).write_bytes(raw)
    if len(checks) != len(FILES):
        raise ValueError(checks)
    y, b, c, f = [np.loadtxt(d / n) for n in FILES if n != "covmat_act.txt"]
    band = slice(2, -6)
    # Official baseline starts at the third bin and stops before the final six.
    y, b, c = y[band], b[band, :3000], c[band, band]
    ell = np.arange(b.shape[1])
    ells = f[:, 0].astype(int)
    fid = np.zeros_like(ell, dtype=float)
    ix = ells < len(ell)
    fid[ells[ix]] = f[ix, 5] * (np.pi / 2)
    np.testing.assert_allclose(b.sum(axis=1), 1.0, atol=1e-8)
    np.linalg.cholesky(c)
    dest = root / "verification/assets/velocity-lensing-inputs.npz"
    np.savez_compressed(dest, ell=ell, binning=b, observed=y, cov=c, fiducial=fid)
    meta = dict(
        release=URL,
        archive_sha256=digest,
        files=checks,
        selection="ACT-only baseline, lens_only=true, multipole rows [2:-6], trim_lmax=2998, no primary-CMB correction matrices, CMB-marginalized covariance and Hartlap with 792 mocks.",
        nbins=len(y),
        centers=(b @ ell).tolist(),
    )
    target.write_text(json.dumps(meta, sort_keys=True, indent=2) + "\n")
    print("ACT", meta)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
