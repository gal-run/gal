"""Compare the atlas against the fitted source rows and independently sample its sky projection."""

import argparse
import base64
import json
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def verify_sky(p, sky):
    from astropy import units as u
    from astropy.io import fits
    from astropy.coordinates import SkyCoord
    from astropy_healpix import HEALPix
    from hashlib import file_digest

    with p.open("rb") as f:
        assert file_digest(f, "sha256").hexdigest() == sky["sha256"]
    projected = np.frombuffer(
        base64.b64decode(sky["values"], validate=True), dtype="<i2"
    ).reshape(180, 360)
    assert np.sum(projected != -32768) == sky["validCells"]
    coords = [(x, y) for x in range(4, 360, 37) for y in range(2, 180, 19)]
    hp = HEALPix(nside=128, order="nested")
    good = bad = 0
    with fits.open(p, memmap=True) as file:
        table = file[1].data
        temp = table["I_STOKES"]
        mask = table["TMASK"]
        for x, y in coords:
            g = SkyCoord((x + 0.5) * u.deg, (89.5 - y) * u.deg, frame="icrs").galactic
            parent = int(hp.lonlat_to_healpix(g.l, g.b))
            sl = slice(parent * 256, (parent + 1) * 256)
            values = temp[sl]
            take = (mask[sl] > 0.5) & np.isfinite(values) & (np.abs(values) < 0.1)
            if take.sum() < 128:
                assert projected[y, x] == -32768
                bad += 1
            else:
                assert (
                    abs(projected[y, x] - 1e6 * values[take].mean(dtype=float)) <= 0.501
                )
                good += 1
    assert good > 20 and bad > 2
    print("Independent Planck sky samples", good, "valid and", bad, "masked.")


def verify_vectors(data, raw):
    sys.path.insert(0, str(ROOT / "scripts"))
    from exact_rvm_reference import load_sn_full

    by = {g["key"]: g for g in data["groups"]}
    for key, n in [
        ("pantheonplus", 1590),
        ("desy5", 1829),
        ("desdovekie", 1820),
        ("union3", 22),
    ]:
        g = by[key]
        obs = g["rows"]
        assert len(obs) == len(g["rawRows"]) == n
        z, hel, mag, cov = load_sn_full(key, str(raw))
        if isinstance(cov, tuple):
            cov = np.linalg.inv(cov[1])
        np.testing.assert_allclose(
            [r["e"] for r in obs], np.sqrt(np.diag(cov)), rtol=1e-10
        )
        for col, src in (("z", z), ("zh", hel), ("v", mag)):
            np.testing.assert_array_equal([r[col] for r in obs], src)
        if key == "pantheonplus":
            ira = g["columns"].index("RA")
            idec = g["columns"].index("DEC")
            for r, row in zip(obs, g["rawRows"]):
                if "ra" in r:
                    assert r["ra"] == float(row[ira]) and r["dec"] == float(row[idec])
        else:
            assert all("ra" not in r and "dec" not in r for r in obs)
    bao = by["bao"]
    reference = json.loads((ROOT / "data/dr2-exact/bao.json").read_text())
    assert len(bao["rows"]) == 13 and len(set(reference["z"])) == 7
    np.testing.assert_array_equal(reference["cov"], bao["cov"])
    folds = json.loads(
        (ROOT / "verification/results/survey-prediction.json").read_text()
    )
    for i, r in enumerate(bao["rows"]):
        assert r["v"] == reference["value"][i] and r["z"] == reference["z"][i]
        assert r["e"] == np.sqrt(reference["cov"][i][i])
        for name, seq in (
            ("constant", folds["constant"]),
            ("octic", folds["variants"]["0.5"]["folds"]),
        ):
            f = next(v for v in seq if i in v["rows"])
            j = f["rows"].index(i)
            assert r["models"][name] == [f["mean"][j], f["predictive_sd"][j]]
    assert len(by["shear"]["rows"]) == 227 and {
        r["component"] for r in by["shear"]["rows"]
    } == {"xip", "xim"}
    assert (
        sum(len(g["rows"]) for g in data["groups"] if g["key"].startswith("cam"))
        == 9915
    )
    assert len(by["lowT"]["rows"]) == len(by["lowE"]["rows"]) == 28
    assert len(by["lens3"]["rows"]) == len(by["lens4"]["rows"]) == 9
    assert len(by["growthModel"]["rows"]) == 12
    assert by["growthModel"]["rows"][5]["v"] != by["growthModel"]["rows"][-1]["v"]
    for g in data["groups"]:
        assert g["source"].startswith("https://") and len(g["notes"]) > 30 and g["rows"]
        for r in g["rows"]:
            assert np.isfinite(r["v"]) and (
                "e" not in r or np.isfinite(r["e"]) and r["e"] >= 0
            )
    print(
        "Published BAO, all four supernova tables, 9,915 high-multipole inputs, low-ℓ products, both lensing reconstructions, 227 shear correlations, growth and model predictions verified."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["sky", "inputs"])
    p.add_argument("data", type=Path)
    p.add_argument("source", type=Path)
    a = p.parse_args()
    d = json.loads(a.data.read_text())
    if a.mode == "sky":
        verify_sky(a.source, d["sky"])
    else:
        verify_vectors(d, a.source)
