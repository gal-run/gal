"""Measure the common SDSS DR7 and Planck lensing footprint and angular windows."""

import argparse
from hashlib import file_digest, sha256
from pathlib import Path
import json

import healpy as hp
import numpy as np
from scipy.integrate import cumulative_trapezoid
from scipy.special import gammaln

SHELLS = ((.07, .13), (.02, .22), (.02, .30))
L_MAIN = 128
M_BRIGHT = -20.5


def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def galaxy_catalogue(path):
    # Header changes at each query. Units and ordered rows do not.
    def data_rows():
        with path.open() as f:
            for line in f:
                if line.strip()[:1].isdigit():
                    yield line

    rows = np.loadtxt(data_rows(), delimiter="\t", usecols=(0, 3, 4, 5, 8))
    np.testing.assert_array_equal(rows[:, 0], np.arange(1, 583363))
    native_z = np.linspace(0., .55, 20001)
    chi = 2997.92458 * cumulative_trapezoid(1 / np.sqrt(.27*(1+native_z)**3 + .73), native_z, initial=0)
    assert np.min(rows[:, 3]) > 0 and np.max(rows[:, 3]) < chi[-1]
    # The published table lists rounded comoving distances in Mpc/h.
    return rows[:, 1:3].T, np.interp(rows[:, 3], chi, native_z), rows[:, 4], rows


def galactic_pixels(nside, ra_dec):
    theta, phi = hp.Rotator(coord=["C", "G"])(np.radians(90-ra_dec[1]), np.radians(ra_dec[0]))
    return hp.ang2pix(nside, theta, phi)


def histogram_pixels(nside, ra_dec):
    return np.bincount(galactic_pixels(nside, ra_dec), minlength=hp.nside2npix(nside))


def resample_mask(path, nside_values):
    mask, header = hp.read_map(path, h=True, dtype=np.float32)
    meta = {k: v for k, v in header}
    assert meta.get("COORDSYS", "G").strip() == "G"
    assert np.all((mask >= 0) & (mask <= 1))
    result = {n: hp.ud_grade(mask, n) for n in nside_values}
    return result, {k: meta[k] for k in ("COORDSYS", "ORDERING", "NSIDE") if k in meta}


def reconstruct(path, nside):
    raw = hp.read_alm(path)
    lo = 2*nside-1
    hi = hp.Alm.getlmax(raw.size)
    ls, ms = hp.Alm.getlm(lo)
    signal = raw[hp.Alm.getidx(hi, ls, ms)]
    signal[ls<8] = 0
    return hp.alm2map(signal, nside, lmax=lo), int(hi)


def mask_coupling(power, ellmax):
    """MASTER mixing through the squared zero-m Wigner 3j symbol."""
    mixer = np.zeros((ellmax+1, ellmax+1))
    for ell in range(ellmax+1):
        for partner in range(ellmax+1):
            order = np.arange(abs(ell-partner), min(ell+partner+1, len(power)), 2)
            half = (ell+partner+order)//2
            others = np.array([half-ell,half-partner,half-order])
            value = 2*(gammaln(half+1)-gammaln(others+1).sum(axis=0))
            value += gammaln(2*others+1).sum(axis=0)-gammaln(2*half+2)
            mixer[ell,partner] = (2*partner+1)/(4*np.pi)*np.sum(
                (2*order+1)*power[order]*np.exp(value)
            )
    return mixer


def observe(catalog, random, releases):
    pos, z, magnitude, raw = galaxy_catalogue(catalog)
    rnd = np.loadtxt(random, usecols=(0,1)).T
    n_choices = (64, 128)
    sky_source = {}
    for nside in n_choices:
        simulated = histogram_pixels(nside, rnd)
        valid_count = simulated[simulated>0]
        # The finite random catalogue is an estimate of fractional pixel coverage.
        normalizer = np.percentile(valid_count, 75)
        coverage = np.clip(simulated/normalizer, 0, 1)
        sky_source[nside] = dict(randoms=simulated, mask=coverage,
                                 minimum_randoms=max(2, int(normalizer*.05)),
                                 area_fraction=float(coverage.mean()))
    black = np.zeros(2*L_MAIN+1)
    black[0] = 4*np.pi
    np.testing.assert_allclose(mask_coupling(black, L_MAIN), np.eye(L_MAIN+1), atol=5e-13)
    results = {}
    nside = 128
    src = sky_source[nside]
    gpix = galactic_pixels(nside, pos)
    random_visible = src["randoms"] >= src["minimum_randoms"]

    for name, (maskpath, almpath) in releases.items():
        masks, meta = resample_mask(maskpath, n_choices)
        stability = {
            str(n): dict(lens_fraction=float(masks[n].mean()),
                         overlap_fraction=float(np.mean(sky_source[n]["mask"]*masks[n])))
            for n in n_choices
        }
        plausible = random_visible & (masks[nside] >= .90)
        weights = np.where(plausible, src["mask"]*masks[nside], 0)
        mask_power = hp.anafast(weights, lmax=2*L_MAIN, iter=2)
        coupling = mask_coupling(mask_power, L_MAIN)
        low = coupling[9:29]
        row_weight = low.sum()
        fraction_out = 1-low[:,9:29].sum()/row_weight
        kappa, input_ell = reconstruct(almpath, nside)
        kappa -= np.average(kappa, weights=weights)
        rows = []
        for lz, hz in SHELLS:
            select = (z >= lz) & (z < hz)
            selected = select & plausible[gpix]
            bright = (magnitude < M_BRIGHT) & selected
            faint = (magnitude >= M_BRIGHT) & selected
            counts = np.bincount(gpix[select], minlength=weights.size)
            ratio = counts[plausible].sum() / src["randoms"][plausible].sum()
            tracer = np.zeros_like(weights)
            tracer[plausible] = counts[plausible]/(ratio*src["randoms"][plausible])-1
            tracer -= np.average(tracer, weights=weights)
            xl = hp.anafast(weights*tracer, weights*kappa, lmax=L_MAIN, iter=2)
            redshift_edges = np.linspace(lz, hz, 17)
            rows.append(dict(z_range=[lz,hz], total=int(np.sum(select)), shared=int(np.sum(selected)),
                             bright=int(np.sum(bright)), faint=int(np.sum(faint)),
                             bright_median_z=float(np.median(z[bright])), faint_median_z=float(np.median(z[faint])),
                             redshift_edges=redshift_edges.tolist(),
                             bright_counts=np.histogram(z[bright],redshift_edges)[0].tolist(),
                             faint_counts=np.histogram(z[faint],redshift_edges)[0].tolist(),
                             raw_pseudo_cross_diagnostic=xl.tolist()))
        results[name] = dict(mask_header=meta,map_input_lmax=input_ell,pixel_resolution_stability=stability,
                             weighted_overlap=float(np.mean(weights)),binary_overlap=float(np.mean(plausible)),
                             raw_weight_squared=float(np.mean(weights**2)), mask_mixing_fraction_in_from_other_ell=float(fraction_out),
                             mask_coupling_validated_all_sky=True,
                             mask_spectrum=mask_power.tolist(), slices=rows)
    # Hash the reproducible numeric content independently of VizieR's date header.
    rows_sha = sha256(raw.astype("<f8").tobytes()).hexdigest()
    return dict(
        input_count=int(z.size), parent_randoms=int(rnd.shape[-1]), data_rows_sha256=rows_sha,
        table_raw_sha256=digest(catalog), random_sha256=digest(random),
        angular_resolution=nside, galaxy_absolute_magnitude_split=M_BRIGHT, releases=results,
        scope="Tago et al. v2010 flux-limited sample. Angular randoms trace the NYU DR72 parent footprint; the intersection is approximate. Raw convolved cross-spectra use no mask deconvolution, model fit, or detection significance. The absolute luminosity split measures selection exposure. Apparent selection calibration and independent odd and joint covariance are absent."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("output", type=Path)
    a=p.parse_args()
    pr3=a.data/"COM_Lensing_4096_R3.00"
    pr4=a.data/"PR4_variations"
    r=observe(a.data/"tago-all.tsv", a.data/"nyu-random.dat",
              {"PR3":(pr3/"mask.fits.gz",pr3/"MV/dat_klm.fits"),
               "PR4_2018like":(pr4/"mask.fits.gz",pr4/"PR42018like_klm_dat_MV.fits")})
    a.output.write_text(json.dumps(r, indent=2, allow_nan=False)+"\n")
    print("FOOTPRINT",json.dumps({target:{f:x[f] for f in ("weighted_overlap","binary_overlap","mask_mixing_fraction_in_from_other_ell")}
                                 | {"shells":[{k:v[k] for k in ("z_range","shared","bright_median_z","faint_median_z")} for v in x["slices"]]}
                                 for target,x in r["releases"].items()}))
