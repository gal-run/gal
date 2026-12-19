"""Recover the KiDS, 2dFLenS and BOSS joint measurements with their simulation covariance."""

import argparse
import hashlib
import io
import json
import tarfile
import urllib.request
from pathlib import Path
import numpy as np

BASE = "https://kids.strw.leidenuniv.nl/sci_data/"
RAW = "kids2dflensdata.tar.gz"
DIGEST = "3e804567543047bdf1b5c01c360c41ee19668bdbea8b0932f16f0407b9969fc6"
LENSES = ("2dfloz", "2dfhiz", "cmass", "lowz")
RSD_NAMES = ("2dflensloz", "2dflenshiz", "cmass", "lowz")
K = np.arange(10) * 0.05 + 0.025
THETA = np.array([12.25, 24.93, 50.75, 103.3])


def fetch(file, url, digest):
    if not file.exists():
        from tempfile import NamedTemporaryFile

        with (
            urllib.request.urlopen(url, timeout=95) as src,
            NamedTemporaryFile(dir=file.parent, delete=False) as tmp,
        ):
            temp = Path(tmp.name)
            tmp.write(src.read())
        if hashlib.sha256(temp.read_bytes()).hexdigest() != digest:
            raise ValueError(("source changed", url))
        temp.replace(file)
    if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(("fingerprint mismatch", file))


def matrix(a, n):
    ix = a[:, :2].astype(int) - 1
    assert (
        np.unique(ix, axis=0).shape == (n * n, 2)
        and ix.min() == 0
        and ix.max() == n - 1
    )
    c = np.empty((n, n))
    c[ix[:, 0], ix[:, 1]] = a[:, 2]
    return c


def run(root, folder):
    folder.mkdir(parents=True, exist_ok=True)
    fetch(folder / RAW, BASE + RAW, DIGEST)
    fetch(
        folder / "author-readme.rtf",
        BASE + "joudaki2018_data_readme.rtf",
        "364194bdbf7e51d792fca1384ae1ad90f40224372540f83ce9471d0dfb655ce6",
    )
    entries = {}
    a = {}
    survey = {}
    with tarfile.open(folder / RAW) as src:

        def read(name):
            blob = src.extractfile(name).read()
            entries[name] = hashlib.sha256(blob).hexdigest()
            return np.loadtxt(io.BytesIO(blob))

        def obs(name):
            return read("lensingrsdfiles/" + name)

        for name, tag, n, nt, nk in (
            ("fiducial", "4", 210, 4, 2),
            ("conservative", "7", 186, 3, 1),
        ):
            stem = "xipmgtpllarge" + tag
            d = obs(stem + "_kids_regcomb_blind2sj.dat")
            cov = matrix(obs(stem + "cov_kids_regcomb_blind2sj.dat"), n)
            mask = obs(stem + "_kids4tom_selectsj.dat")
            assert (
                d.shape == (n, 4)
                and np.all(d[:, 0] == np.arange(1, n + 1))
                and int(mask[:, 1].sum()) == n
            )
            yy = d[130:, 1]
            cc = cov[130:, 130:]
            std = np.sqrt(cc.diagonal())
            np.linalg.cholesky(cc / std[:, None] / std[None, :])
            np.testing.assert_allclose(cc, cc.T, rtol=1e-12, atol=1e-23)
            a[name + "_y"] = yy
            a[name + "_cov"] = cc
            a[name + "_reported_errors"] = d[130:, 3]
            survey[name] = dict(
                lensing=16 * nt,
                clustering=8 * nk,
                source_cut=nt,
                k=K[1 : 1 + nk].tolist(),
                theta_arcmin=THETA[-nt:].tolist(),
            )
        # The primary and wider reductions have independent files in the release.
        take = [i for i in range(64) if i % 4 >= 1] + [
            64 + i for i in range(16) if i % 2 == 0
        ]
        np.testing.assert_allclose(
            a["conservative_y"], a["fiducial_y"][take], rtol=0, atol=0
        )
        np.testing.assert_allclose(
            a["conservative_cov"],
            a["fiducial_cov"][np.ix_(take, take)],
            rtol=0.001,
            atol=1e-22,
        )
        boot = []
        for i in range(1, 5):
            srcz = obs(f"nz_z{i}_kids_binned.dat")
            a["source_" + str(i)] = srcz
            ns = []
            for b in range(1000):
                member = f"lensingrsdfiles/hendriknz/nz_z{i}_kids_boot{b}.dat"
                raw = src.extractfile(member).read()
                xx = np.loadtxt(io.BytesIO(raw))
                assert np.allclose(xx[:, 0], srcz[:, 0])
                ns.append(xx[:, 1])
            boot.append(ns)
        a["source_bootstrap"] = np.array(boot)
        for label, name in zip(LENSES, RSD_NAMES):
            a["lens_" + label] = obs("nz_" + label + "_modelsj.dat")
            # File rows are observed multipoles and columns theory multipoles per the release.
            a["window_" + label] = matrix(
                read("Multipole_overlap/plconv_kids_regcomb_" + name + "_dk0pt05.dat"),
                30,
            )
    asset = root / "verification/assets/common-volume-inputs.npz"
    np.savez_compressed(asset, **a)
    manifest = dict(
        source=BASE + RAW,
        sha256=DIGEST,
        bytes=(folder / RAW).stat().st_size,
        doi="10.1093/mnras/stx2820",
        catalogue="Joint final blind2 release. Column 2 is the measurement. Marginalize over unused cosmic shear by subselecting covariance. 930 SLICS common simulations. Public files contain their computed covariance and source-redshift bootstraps.",
        ordering=list(LENSES),
        samples=survey,
        files=entries,
        source_bootstrap_count=1000,
        provenance="https://kids.strw.leidenuniv.nl/sciencedata.php",
        readme=BASE + "joudaki2018_data_readme.rtf",
    )
    (root / "verification/results/common-inputs.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n"
    )
    print("Retrieved release", manifest["bytes"], asset.stat().st_size, survey)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("folder", type=Path)
    a = p.parse_args()
    run(a.root, a.folder)
