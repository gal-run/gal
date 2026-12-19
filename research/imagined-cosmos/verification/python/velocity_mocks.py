"""Reconstruct the published score variance and split the mocks for noise calibration."""

from pathlib import Path
import sys, json, tarfile, hashlib, re, shutil
import urllib.request
import numpy as np
from velocity_inputs import BASE, SAMPLES
from velocity_release import read_power
from velocity_assay import assay

SOURCES = {
    "6dF": (
        "COLA_6dFGS_DR3.tar.gz",
        "b87abeffe110d2af36aaf461875dfbcc83514b02a1640d5739a7148a92ef11bc",
    ),
    "QSO_N": (
        "EZmocks_eBOSS_DR16_QSO_NGC.tar.gz",
        "7cf32a5f7ad6524f40721ed114bb6a3236530de90d3db4dcc658202df3e332fd",
    ),
    "QSO_S": (
        "EZmocks_eBOSS_DR16_QSO_SGC.tar.gz",
        "b2127a9ef78b38ce073977ffe5ef2f257ec53e06350bfac80de7d458e419ff38",
    ),
}


def catalog(folder, s):
    name, digest = SOURCES[s]
    p = folder / name
    if not p.exists():
        tmp = p.with_suffix(".part")
        with (
            urllib.request.urlopen(BASE + name, timeout=100) as src,
            tmp.open("wb") as f,
        ):
            shutil.copyfileobj(src, f)
        tmp.replace(p)
    with p.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == digest
    pattern = r"_TSC_(\d+)_" if s == "6dF" else r"_v7_(\d+)_"
    rows = {}
    with tarfile.open(p, "r|gz") as t:
        for member in t:
            if not member.isfile():
                continue
            m = re.search(pattern, member.name)
            if not m:
                raise ValueError(member.name)
            ix = int(m.group(1))
            assert ix not in rows
            rows[ix] = read_power(t.extractfile(member).read().decode())[1]
    assert len(rows) == SAMPLES[s][1]
    ids = np.array(sorted(rows))
    return ids, np.array([rows[i] for i in ids])


def run(root, folder):
    dest = root / "verification/results"
    report, th, nu = [
        json.loads((dest / f).read_text())
        for f in (
            "velocity-survey.json",
            "velocity-theory.json",
            "velocity-neutrinos.json",
        )
    ]
    primary = report["cases"]["primary"]
    w = primary["channels"]["free_k2"]["weights"]
    source = {s: catalog(folder, s) for s in SAMPLES}
    samples = {}
    offset = 0
    emp = 0.0
    with np.load(
        root / "verification/assets/velocity-spectrum-inputs.npz", allow_pickle=False
    ) as asset:
        comp = dict(asset)
    for s, (_, data) in source.items():
        entry = primary["samples"][s]
        idx = entry["indices"]
        N = len(idx)
        data = data[:, idx]
        weights = w[offset : offset + N]
        offset += N
        cov = np.cov(data, rowvar=False)
        released = comp[s + "_cov"][np.ix_(idx, idx)]
        diff = np.linalg.norm(cov - released) / np.linalg.norm(released)
        var = float(np.var(data @ weights, ddof=1))
        emp += var
        samples[s] = dict(
            count=len(data),
            release_cov_fractional_Frobenius=float(diff),
            empirical_variance=var,
            release_variance=entry["raw_cov_score_variance"],
            source=BASE + SOURCES[s][0],
            sha256=SOURCES[s][1],
        )
    splits = []
    for which in (0, 1):
        trained = comp.copy()
        counts = {}
        for s, (ids, data) in source.items():
            idx = primary["samples"][s]["indices"]
            sl = ids % 2 == which
            counts[s] = int(sum(sl))
            c = trained[s + "_cov"].copy()
            c[np.ix_(idx, idx)] = np.cov(data[sl][:, idx], rowvar=False)
            trained[s + "_cov"] = c
        fit = assay(trained, th, nu, 0.12, 0.02, "survey", True, counts)
        f = fit["channels"]["free_k2"]
        offset = 0
        var = 0.0
        by = {}
        for s, (ids, allrows) in source.items():
            idx = fit["samples"][s]["indices"]
            n = len(idx)
            z = allrows[ids % 2 != which][:, idx] @ f["weights"][offset : offset + n]
            offset += n
            by[s] = dict(
                training=counts[s], testing=len(z), variance=float(np.var(z, ddof=1))
            )
            var += by[s]["variance"]
        splits.append(
            dict(
                training_parity=which,
                held_out_sigma=float(np.sqrt(var)),
                D=f["D"],
                data_score=f["score"],
                samples=by,
            )
        )
    result = dict(
        samples=samples,
        empirical_total_sigma=float(np.sqrt(emp)),
        split_calibration=splits,
        note="Independent variance sums assume independent survey blocks. Full mocks underlie the release covariance. Split-covariance weights are refitted on training parity and scored on the disjoint remaining realizations, with no survey-central-value tuning.",
    )
    (dest / "velocity-mocks.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print("FULL CATALOGUES", samples, "SIGMA", result["empirical_total_sigma"])
    print("HELD OUT", splits)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
