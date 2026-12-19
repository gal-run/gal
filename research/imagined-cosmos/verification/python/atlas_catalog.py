"""Assemble the observational light cone from the pinned likelihood inputs used in our analyses."""

import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from exact_rvm_reference import load_sn_full
from atlas_angular import angular_groups

BAO_LINK = "https://doi.org/10.1103/tr6y-kpc6"
ZENODO = "https://doi.org/10.5281/zenodo.16644577"
SN_ROOT = "https://github.com/CobayaSampler/sn_data/tree/61d96434cafc2770928322c38e5a750e686368ae/"
SN_INFO = {
    "pantheonplus": ("Pantheon+", "https://doi.org/10.3847/1538-4357/ac8e04"),
    "desy5": ("DES-SN5YR", "https://doi.org/10.3847/2041-8213/ad6f9f"),
    "desdovekie": ("DES-Dovekie", "https://doi.org/10.1093/mnras/stag632"),
    "union3": ("Union3", "https://doi.org/10.3847/1538-4357/adc0a5"),
}


def load(path):
    return json.loads((ROOT / path).read_text())


def checksum(p):
    with p.open("rb") as f:
        import hashlib

        return hashlib.file_digest(f, "sha256").hexdigest()


def record(label, value, unit="", **fields):
    return {"label": str(label), "v": float(value), "unit": unit, **fields}


def group(key, family, title, use, geom, notes, link, rows, **extra):
    return dict(
        key=key,
        family=family,
        title=title,
        use=use,
        geometry=geom,
        notes=notes,
        source=link,
        rows=rows,
        **extra,
    )


def distances(snroot):
    bao = load("data/dr2-exact/bao.json")
    label = {
        "DM_over_rs": "D_M / r_d",
        "DH_over_rs": "D_H / r_d",
        "DV_over_rs": "D_V / r_d",
    }
    rows = [
        record(label[k], v, z=z, e=float(np.sqrt(bao["cov"][i][i])))
        for i, (k, v, z) in enumerate(zip(bao["kind"], bao["value"], bao["z"]))
    ]
    zs = sorted(set(bao["z"]))
    tracers = [
        "Bright Galaxy Sample",
        "LRG1",
        "LRG2",
        "LRG3 + ELG1",
        "ELG2",
        "Quasars",
        "Lyman-α forest",
    ]
    assert len(zs) == len(tracers)
    for r in rows:
        r["tracer"] = tracers[zs.index(r["z"])]
    groups = [
        group(
            "bao",
            "BAO",
            "DESI DR2 acoustic distances",
            "Distance likelihood",
            "shell",
            "Seven effective redshifts. Each shell marks the redshift of a survey statistic. Its all-sky shape is a diagram of distance, independent of the survey footprint. D_M is transverse comoving distance, D_H = c/H is radial Hubble distance, D_V is the volume-averaged distance and r_d is the sound horizon at baryon drag. The 13 values share the released covariance.",
            BAO_LINK,
            rows,
            cov=bao["cov"],
            hashes=bao["sha256"],
            release="https://github.com/CobayaSampler/bao_data/tree/bb0c1c9009dc76d1391300e169e8df38fd1096db/desi_bao_dr2",
        )
    ]
    for key, (title, paper) in SN_INFO.items():
        spec = load(f"data/dr2-exact/sn-{key}.json")
        for f, h in spec["sha256"].items():
            assert checksum(snroot / f) == h, (key, f)
        table = snroot / next(iter(spec["sha256"]))
        z, zh, mag, cov = load_sn_full(key, str(snroot))
        if isinstance(cov, tuple):
            cov = np.linalg.inv(cov[1])
        sigma = np.sqrt(np.diag(cov))
        if key == "pantheonplus":
            lines = table.read_text().splitlines()
            raw = [
                dict(zip(lines[0].split(), line.split()))
                for line in lines[1:]
                if line.strip()
            ]
            raw = [r for r in raw if float(r["zHD"]) > 0.01]
        elif key == "union3":
            lines = table.read_text().splitlines()
            columns = lines[0].lstrip("#").split()
            raw = [
                dict(zip(columns, line.split()))
                for line in lines[1:]
                if line.strip() and not line.startswith("#")
            ]
        else:
            with table.open() as f:
                raw = list(csv.DictReader(f))
        assert len(raw) == len(z) == spec["n_supernovae"]
        rows = []
        for i, r in enumerate(raw):
            ident = r.get("CID", r.get("Index", r.get("name", str(i))))
            kwargs = dict(z=float(z[i]), zh=float(zh[i]), e=float(sigma[i]))
            if r.get("zHDERR"):
                kwargs["ze"] = float(r["zHDERR"])
            if r.get("zCMB"):
                kwargs["zc"] = float(r["zCMB"])
            if key == "pantheonplus":
                ra, dec = float(r["RA"]), float(r["DEC"])
                if 0 <= ra < 360 and -90 <= dec <= 90:
                    kwargs.update(ra=ra, dec=dec)
                kwargs["survey"] = int(r["IDSURVEY"])
            if key == "desy5" or key == "desdovekie":
                kwargs["survey"] = int(r["IDSURVEY"])
            rows.append(record(ident, mag[i], "mag", **kwargs))
        detail = {
            "pantheonplus": "Corrected apparent B magnitude. Equatorial positions and both redshifts come from the Hubble diagram. A supernova can have more than one light-curve entry.",
            "desy5": "Distance modulus from the original DES five-year release. Its Hubble diagram supplies radial redshifts without sky coordinates.",
            "desdovekie": "Distance modulus from the recalibration of the DES five-year sample. The published row index identifies an entry. Its Hubble diagram supplies radial redshifts without sky coordinates.",
            "union3": "Distance-modulus nodes from the UNITY compression. Each row represents a redshift bin. The zero coordinates in the table are placeholders.",
        }[key]
        groups.append(
            group(
                key,
                "Supernovae",
                title,
                "Alternative distance likelihood",
                "sky" if key == "pantheonplus" else "radial",
                detail
                + " The displayed uncertainty is the square root of the diagonal of the covariance used in the fit. The fit marginalizes the common magnitude offset. The four compilations are alternative panels and overlap.",
                paper,
                rows,
                hashes=spec["sha256"],
                release=SN_ROOT + str(Path(next(iter(spec["sha256"]))).parent),
                quantity="mᴮ corrected"
                if key == "pantheonplus"
                else "Distance modulus μ",
                covariance="Full release covariance",
                columns=list(raw[0]),
                rawRows=[[row[key] for key in raw[0]] for row in raw],
            )
        )
    forecasts = load("verification/results/survey-prediction.json")
    for name, folds in (
        ("constant", forecasts["constant"]),
        ("octic", forecasts["variants"]["0.5"]["folds"]),
    ):
        for fold in folds:
            for row, mean, sd in zip(fold["rows"], fold["mean"], fold["predictive_sd"]):
                item = groups[0]["rows"][row]
                assert (
                    item["z"] == fold["z"]
                    and item["v"] == forecasts["observations"][row]["value"]
                )
                item.setdefault("models", {})[name] = [mean, sd]
    return groups


def growth_and_context():
    groups = []
    g = load("verification/results/gft-stabilized-growth.json")
    for sample, d in g["consensus"].items():
        names = {
            "dm_over_rs": "D_M / r_d",
            "dh_over_rs": "D_H / r_d",
            "f_sigma8": "fσ₈",
        }
        rows = [
            record(names[k], v, z=z, e=float(np.sqrt(d["covariance"][i][i])))
            for i, (k, z, v) in enumerate(zip(d["kinds"], d["z"], d["observed"]))
        ]
        groups.append(
            group(
                "rsd" + sample,
                "Growth",
                f"SDSS consensus · {sample}",
                "Observed growth cross-check",
                "shell",
                "Joint distance and redshift-space distortion measurements. The covariance couples distance and growth. LRG denotes luminous red galaxies and QSO denotes quasars.",
                "https://doi.org/10.1103/PhysRevD.103.083533",
                rows,
                cov=d["covariance"],
                release=g["pinned_consensus_source"],
            )
        )
    p = load("verification/results/public-growth-precision.json")["lower"]
    groups.append(
        group(
            "6df",
            "Growth",
            "6dFGS peculiar velocities",
            "Published precision benchmark",
            "shell",
            "Low-redshift growth measurement. The cross-survey covariance with the SDSS point is unknown.",
            p["source"],
            [record("fσ₈", p["f_sigma8"], z=p["z"], e=p["sd"])],
        )
    )
    c = load("data/dr2-exact/cmb-prior.json")
    groups.append(
        group(
            "cmbprior",
            "Microwave background",
            "Compressed acoustic prior",
            "Alternative CMB likelihood",
            "last",
            "Three correlated early-universe quantities. θ* is the acoustic angular scale. The other two measure physical baryon density and combined baryon plus cold-dark-matter density. This summary and the primary spectra enter different analysis panels.",
            ZENODO,
            [
                record(k, v, u, e=float(np.sqrt(c["cov"][i][i])))
                for i, (k, v, u) in enumerate(
                    zip(["θ*", "ω_b", "ω_b + ω_c"], c["mean"], ["rad", "", ""])
                )
            ],
            cov=c["cov"],
        )
    )
    groups.append(
        group(
            "hubble",
            "Global constraints",
            "Present expansion rate",
            "Published context",
            "global",
            "Local distance-ladder and early-universe-inferred Hubble constants. Planck uses flat ΛCDM for this derived number. Neither entry has a unique sky position or object redshift.",
            "https://doi.org/10.3847/2041-8213/ac5c5b",
            [
                record("SH0ES distance ladder", 73.04, "km s⁻¹ Mpc⁻¹", e=1.04),
                record(
                    "Planck 2018 · flat ΛCDM",
                    67.4,
                    "km s⁻¹ Mpc⁻¹",
                    e=0.5,
                    url="https://doi.org/10.1051/0004-6361/201833910",
                ),
            ],
        )
    )
    groups.append(
        group(
            "s8",
            "Global constraints",
            "Weak-lensing S₈ summaries",
            "Derived-parameter sensitivity",
            "global",
            "The original study compares ΛCDM-inferred S₈ values. The joint KiDS–DES result accounts for shared information. These summaries have broad redshift sensitivity.",
            "https://doi.org/10.21105/astro.2305.17173",
            [
                record("KiDS-1000", 0.759, lo=0.021, hi=0.024),
                record("DES Y3 3×2pt", 0.776, e=0.017),
                record("HSC Y3", 0.776, e=0.032),
                record("Joint KiDS + DES", 0.790, lo=0.014, hi=0.018),
            ],
        )
    )
    groups.append(
        group(
            "legacy",
            "Global constraints",
            "Earlier reference constraints",
            "Published context and teaching comparison",
            "global",
            "The project’s initial reference table uses Planck 2018 flat ΛCDM matter and dark-energy densities. Its earlier DESI DR1 + CMB + DES five-year CPL comparison uses the published asymmetric wₐ errors and the quoted w₀ error. The nearby objects and sky maps have separate records.",
            "https://doi.org/10.1051/0004-6361/201833910",
            [
                record("Planck Ωm", 0.315, e=0.007),
                record("Planck ΩΛ", 0.685),
                record(
                    "DESI DR1 w₀",
                    -0.727,
                    e=0.067,
                    url="https://doi.org/10.1088/1475-7516/2025/02/021",
                ),
                record(
                    "DESI DR1 wₐ",
                    -1.05,
                    lo=0.27,
                    hi=0.31,
                    url="https://doi.org/10.1088/1475-7516/2025/02/021",
                ),
            ],
        )
    )
    chain = load("data/desi-dr2-chain-moments.json")["combinations"]
    rows = []
    for v in chain.values():
        for k in ["w0", "wa"]:
            rows.append(
                record(
                    v["label"] + " · " + k, v[k]["mean"], e=v[k]["std"], rho=v["rho"]
                )
            )
    groups.append(
        group(
            "posteriors",
            "Global constraints",
            "DESI equation-of-state summaries",
            "Published posterior reproduction",
            "global",
            "Outputs of earlier analyses. The CPL parameters w₀ and wₐ are correlated. One entry describes a fitted parameter rather than an individual sky observation.",
            ZENODO,
            rows,
        )
    )
    design = load("verification/results/growth-response.json")
    candidate = design["variants"]["0.5"]
    predicted = [
        record(label, v, z=z)
        for label, k in (
            ("Octic / GR", "octic_GR"),
            ("Constant density / altered clustering", "reference_with_response"),
        )
        for z, v in zip(design["targets"], candidate[k])
    ]
    groups.append(
        group(
            "growthModel",
            "Predictions",
            "Paper’s two growth histories",
            "Model forecast",
            "shell",
            "Posterior means of fσ₈(z) / fσ₈(0.10) on six forecast stations. These normalized means have different units from the absolute measured fσ₈ entries. The matched example has the same mean at z = 0.35.",
            "private file research/imagined-cosmos/verification/results/growth-response.json at monorepo cosmos-refreeze-cc-20261124",
            predicted,
            quantity="Normalized growth",
        )
    )
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["supernova_root", "cobaya_data", "pr4_lensing", "sky", "output"]:
        parser.add_argument(name, type=Path)
    a = parser.parse_args()
    data = {
        "schema": 1,
        "groups": distances(a.supernova_root)
        + angular_groups(a.cobaya_data, a.pr4_lensing, group, record)
        + growth_and_context(),
        "sky": json.loads(a.sky.read_text()),
    }
    assert len({g["key"] for g in data["groups"]}) == len(data["groups"])
    a.output.write_text(
        json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        + "\n"
    )
    print([(g["key"], len(g["rows"])) for g in data["groups"]])


if __name__ == "__main__":
    main()
