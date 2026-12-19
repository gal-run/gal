"""Read the native angular likelihood vectors, their scale cuts, and the lensing redshift distributions."""

from hashlib import file_digest
import numpy as np


def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def angular_groups(root, pr4, group, record):
    out = []
    cam = root / "planck_NPIPE_CamSpec/CamSpec_NPIPE"
    ranges = cam / "like_NPIPE_12.6_unified_data_ranges.txt"
    spectrum = cam / "like_NPIPE_12.6_unified_spectra.txt"
    rawcov = cam / "like_NPIPE_12.6_unified_cov.bin"
    rr = [l.split() for l in ranges.read_text().splitlines() if l.strip()]
    size = sum(int(hi) - int(lo) + 1 for _, lo, hi in rr)
    assert rawcov.stat().st_size == 4 * size**2
    cov = np.memmap(rawcov, dtype=np.float32, mode="r", shape=(size, size))
    spectra = np.loadtxt(spectrum)
    offset = 0
    digests = {f.name: sha(f) for f in (spectrum, ranges, rawcov)}
    for i, (channel, lo, hi) in enumerate(rr):
        lo, hi = int(lo), int(hi)
        if channel != "100x100":
            label = (
                "TT " + channel.replace("x", " × ") + " GHz"
                if "x" in channel
                else channel
            )
            rows = [
                record(
                    f"ℓ {ell}",
                    spectra[ell, i],
                    "µK²",
                    ell=ell,
                    e=float(np.sqrt(cov[offset + ell - lo, offset + ell - lo])),
                )
                for ell in range(lo, hi + 1)
            ]
            out.append(
                group(
                    "cam" + channel,
                    "Microwave background",
                    "Planck PR4 · " + label,
                    "Primary CMB likelihood",
                    "last",
                    "CamSpec observed angular power Dℓ, with the diagonal of its fiducial covariance. Each multipole describes an angular scale across the sky. The full fit couples channels and includes foregrounds and calibration.",
                    "https://doi.org/10.1093/mnras/stac2744",
                    rows,
                    hashes=digests,
                    release="https://github.com/CobayaSampler/planck_NPIPE_CamSpec",
                    quantity="Angular power Dℓ",
                )
            )
        offset += hi - lo + 1
    tt = root / "planck_2018_lowT_native"
    ees = root / "planck_sroll2_lowE_native/sroll2_prob_table.txt"
    mu = np.loadtxt(tt / "mu.txt")
    tc = np.loadtxt(tt / "cov.txt")
    raw = np.loadtxt(ees)
    assert raw.shape == (3000, 28)
    out.append(
        group(
            "lowT",
            "Microwave background",
            "Planck low-ℓ temperature",
            "Primary CMB likelihood",
            "last",
            "Native Gaussianized coordinates of the joint low-temperature likelihood. Values and errors below are in transformed coordinates. Its spline and Jacobian map physical Dℓ to these coordinates.",
            "https://doi.org/10.1051/0004-6361/201936386",
            [
                record(
                    f"ℓ {ell}",
                    mu[ell - 2],
                    "transformed",
                    ell=ell,
                    e=float(np.sqrt(tc[ell - 2, ell - 2])),
                )
                for ell in range(2, 30)
            ],
            cov=tc[:28, :28].tolist(),
            hashes={f.name: sha(f) for f in tt.glob("*.txt")},
        )
    )
    out.append(
        group(
            "lowE",
            "Microwave background",
            "Planck low-ℓ E polarization",
            "Primary CMB likelihood",
            "last",
            "Modes of the released SRoll2 tabulated log likelihood on its native 0.0001 µK² grid. The distributions can be asymmetric. Each row includes its sampled relative likelihood for inspection.",
            "https://doi.org/10.1051/0004-6361/201936630",
            [
                record(
                    f"ℓ {ell}", int(np.argmax(raw[:, ell - 2])) * 0.0001, "µK²", ell=ell
                )
                for ell in range(2, 30)
            ],
            hashes={ees.name: sha(ees)},
            curves=[
                [round(float(v), 7) for v in np.exp(raw[::15, i] - raw[:, i].max())]
                for i in range(28)
            ],
            curveStep=0.0015,
        )
    )
    d = root / "des_data"
    prefix = "DES_1YR_final_"
    selection = {}
    for line in (d / (prefix + "selection.dat")).read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        t, a, b, lo, hi = line.split()
        selection[(t, int(a), int(b))] = tuple(map(float, (lo, hi)))
    theta = np.loadtxt(d / (prefix + "theta_bins.dat"))
    cov = np.loadtxt(d / (prefix + "cov.dat"))
    offset = 0
    n = np.loadtxt(d / (prefix + "nz_source.dat"))
    rows = []
    keep = []
    for t in ["xip", "xim"]:
        vector = np.loadtxt(d / (prefix + t + ".dat"))
        for j, (ia, ib, angle, val) in enumerate(vector):
            a, b = int(ia), int(ib)
            ang = float(theta[int(angle) - 1])
            lo, hi = selection[t, a, b]
            if lo < ang < hi:
                ix = offset + j
                keep.append(ix)
                rows.append(
                    record(
                        ("ξ+" if t == "xip" else "ξ−") + f" · source bins {a}, {b}",
                        val,
                        e=float(np.sqrt(cov[ix, ix])),
                        theta=ang,
                        bins=[a, b],
                        component=t,
                    )
                )
        offset += len(vector)
    assert len(rows) == 227
    out.append(
        group(
            "shear",
            "Lensing",
            "DES Y1 galaxy shear",
            "CPL sensitivity likelihood",
            "kernel",
            "227 measured two-point shape correlations survive the analysis scale cuts. θ is angular separation in arcminutes. The redshift curves are measured source distributions for the two tomographic bins. Shear accumulates along these lines of sight.",
            "https://doi.org/10.1103/PhysRevD.98.043528",
            rows,
            distributions=n[:, [1, 3, 4, 5, 6]].tolist(),
            cov=cov[np.ix_(keep, keep)].tolist(),
            release="https://github.com/CobayaSampler/des_data",
            hashes={f.name: sha(f) for f in d.glob(prefix + "*.dat")},
        )
    )
    pr3 = root / "planck_supp_data_and_covmats/lensing/2018"
    for id, title, base, stem, paper, use in [
        (
            "lens4",
            "Planck PR4 lensing",
            pr4,
            "pp_consext8_npipe_smicaed_TiPi_jTP_pre30T_kfilt_rdn0cov_PS1",
            "https://doi.org/10.1088/1475-7516/2022/09/039",
            "CPL sensitivity likelihood",
        ),
        (
            "lens3",
            "Planck PR3 lensing",
            pr3,
            "smicadx12_Dec5_ftl_mv2_ndclpp_p_teb_consext8",
            "https://doi.org/10.1051/0004-6361/201833886",
            "Earlier RVM profile likelihood",
        ),
    ]:
        bands = base / (stem + "_bandpowers.dat")
        cv = base / (stem + "_cov.dat")
        vec = np.loadtxt(bands)
        matrix = np.loadtxt(cv)
        assert matrix.shape == (len(vec), len(vec))
        rows = [
            record(
                f"L {int(b[1])}–{int(b[2])}",
                b[4],
                "[L(L+1)]² Cᴸφφ / 2π",
                ell=float(b[3]),
                e=float(np.sqrt(matrix[i, i])),
                lmin=int(b[1]),
                lmax=int(b[2]),
            )
            for i, b in enumerate(vec)
        ]
        out.append(
            group(
                id,
                "Lensing",
                title,
                use,
                "integral",
                "Angular bandpowers of the lensing potential. The reconstruction integrates structure along the line of sight to last scattering. It has no single lens redshift.",
                paper,
                rows,
                cov=matrix.tolist(),
                hashes={bands.name: sha(bands), cv.name: sha(cv)},
            )
        )
    return out
