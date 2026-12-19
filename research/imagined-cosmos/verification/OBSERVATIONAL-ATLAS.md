# The observed universe

Open the interactive light cone (not in this repository; see README). In either of the project's 3D simulations, choose **Explore the observations in 3D** to enter the light cone. Drag to orbit, use the arrow keys to rotate, and select a sightline, shell, survey, or row. The redshift interval and the radial scale apply to the observation geometry. The inspector remains usable with a keyboard. The downloadable catalog includes row values, original supernova columns, dataset roles, uncertainty and source information.

## Observations and geometry

| Probe | Visible data and research use |
| --- | --- |
| Baryon acoustic oscillations | 13 DESI DR2 distance combinations in seven effective-redshift shells, their joint covariance, and leave-one-redshift-out predictions from the constant and positive-octic examples. The reported distance statistic and its redshift are independent coordinates of each row. [DESI](https://doi.org/10.1103/tr6y-kpc6) |
| Type Ia supernovae | 1,590 Pantheon+ light-curve entries after the research cut, 1,829 DES-SN5YR entries, 1,820 DES-Dovekie entries, and 22 Union3 distance bins. Each selection opens the original release columns as well as the plotted quantity. Only Pantheon+ provides usable sky positions in these Hubble tables. DES and Union3 use radial geometry. Alternative compilations overlap. The atlas reads the same Hubble-diagram magnitudes, redshifts and covariance as the fit. [Pantheon+](https://doi.org/10.3847/1538-4357/ac8e04) · [DES-SN5YR](https://doi.org/10.3847/2041-8213/ad6f9f) · [DES-Dovekie](https://doi.org/10.1093/mnras/stag632) · [Union3](https://doi.org/10.3847/1538-4357/adc0a5) |
| Microwave background | The released temperature map supplies an angular reference. The likelihood entries expose the five active PR4 CamSpec temperature/polarization channels (9,915 multipoles across those channels), the low-temperature Gaussianized inputs, the low-polarization likelihood modes and curves, and the alternative correlated three-parameter compression. Frequency channels at the same multipole remain distinct. [CamSpec](https://doi.org/10.1093/mnras/stac2744) · [Planck](https://doi.org/10.1051/0004-6361/201936386) · [SRoll2](https://doi.org/10.1051/0004-6361/201936630) |
| Lensing | 227 DES Year 1 shear correlations surviving the study's angular cuts, their covariance, the four tabulated source redshift distributions, and nine angular bandpowers from each of the Planck PR3 and PR4 lensing reconstructions used in different studies. The line of sight represents integration to last scattering. The shear curves show source distributions, which differ from lensing efficiency kernels. [DES Y1](https://doi.org/10.1103/PhysRevD.98.043528) · [Planck PR4](https://doi.org/10.1088/1475-7516/2022/09/039) |
| Growth and derived summaries | Measured SDSS distance/growth vectors and 6dFGS peculiar velocities, plus the paper's separately labeled normalized growth forecasts. The inspector also includes Hubble-constant, S₈, reference-density, and DESI equation-of-state summaries with their research roles. These derived constraints have no individual sightline. [SDSS](https://doi.org/10.1103/PhysRevD.103.083533) · [6dFGS](https://academic.oup.com/mnras/article/423/4/3430/1747727) |

The observer is at the origin. An object's measured direction uses the equatorial frame. Radial position is fiducial comoving distance, integrated with H₀ = 67.4 km/s/Mpc, Ωm = 0.315 and Ωr = 0.000092. The expanded radial scale preserves depth ordering with log(1 + χ/550 Mpc). A shell identifies a survey statistic at its effective redshift. Its angular extent has no survey-footprint meaning. Global constraints and angular projections retain their own coordinate systems. The periodic 240 Mpc/h simulation has no measured sky registration. The atlas compares the corresponding observables directly, without placing catalog objects into synthetic filaments.

The temperature surface uses I_STOKES and TMASK from Planck PR3 SMICA, in K relative to the mean CMB. The 2,013,312,960-byte file has SHA-256 `60952c645eb33d151905ddf5837477e15ca02a3261feca4ceca3c3feece4f9ac`. Each nested Nside 128 pixel averages valid temperature samples from its 256 Nside 2048 children. A majority threshold of at least 128 valid children defines the displayed mask. The equatorial grid stores 55,052 valid cells out of 64,800 one-degree angular samples in integer µK. The display saturates at ±220 µK; clicking the sky returns the sampled temperature. The full-sky image gives visual context for the separate primary and lensing likelihoods. [Planck PR3 component maps](https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/matrix_cmb.html)

## Reproduction

The Python tools use NumPy, SciPy, Astropy and astropy-healpix. Supply the supernova release tree pinned in `data/dr2-exact/manifest.json`, the Cobaya packages data directory used for the matched Planck and DES runs, and the PR4 lensing package's `data_pr4` directory. The generated catalog records the component filenames and SHA-256 digests. The original full covariances are available from their named releases. The atlas displays marginal errors and includes the smaller correlated blocks directly.

```bash
python verification/python/atlas_planck_fetch.py /data/COM_CMB_IQU-smica_2048_R3.00_full.fits
python verification/python/sky_grid.py /data/COM_CMB_IQU-smica_2048_R3.00_full.fits /data/sky.json
python verification/python/atlas_catalog.py /data/desi-dr2-raw /data/cobaya-packages/data /data/planckpr4lensing/data_pr4 /data/sky.json public/observational-data.json
python verification/python/atlas_build.py public/observational-data.json public/observational-atlas.html
python verification/tests/verify_observational_atlas.py inputs public/observational-data.json /data/desi-dr2-raw
python verification/tests/verify_observational_atlas.py sky public/observational-data.json /data/COM_CMB_IQU-smica_2048_R3.00_full.fits
python verification/tests/test_observational_atlas.py public
```

The browser check exercises WebGL drawing, sky picking, radial filters, search, predicted values, keyboard controls, mobile layout and both embedded entry points. The sky verification independently compares selected displayed cells, including masked samples, with the source FITS. The observational comparison remains conditional on the fitted models and their errors.
