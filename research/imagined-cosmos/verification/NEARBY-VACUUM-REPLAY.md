# Reproduce the nearby lensing and vacuum-offset study

Start from `research/imagined-cosmos`. Use the existing science Python with NumPy, SciPy and CAMB. Use Healpy 1.19.0 and Astropy for the four sky maps and the two reconstruction coefficient files. Survey products can stay outside the checkout.

```bash
study=$(mktemp -d)
cd "$study"
curl -fL 'https://pla.esac.esa.int/pla/aio/product-action?COSMOLOGY.FILE_ID=COM_Lensing_4096_R3.00.tgz' -o pr3-release.tgz
tar -xzf pr3-release.tgz \
  COM_Lensing_4096_R3.00/MV/nlkk.dat COM_Lensing_4096_R3.00/MV/dat_klm.fits \
  COM_Lensing_4096_R3.00/mask.fits.gz
curl -fL 'https://github.com/carronj/planck_PR4_lensing/releases/download/Data/PR42018like_maps.tar' -o pr4-map.tar
tar -xf pr4-map.tar PR4_variations/mask.fits.gz PR4_variations/PR42018like_klm_dat_MV.fits
curl -fL 'https://zenodo.org/api/records/10257229/files/lss_random-0.dr72.dat/content' -o nyu-random.dat
curl -fL 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J%2FA%2BA%2F514%2FA102%2Ftable2f&-out.max=unlimited&-out.all' -o tago-all.tsv
cp /path/to/research/imagined-cosmos/verification/results/nearby-vacuum-sources.json .
```

The reference SHA-256 digests are recorded in the source audit. A VizieR result includes a query timestamp in its header. Compare the `data_rows_sha256` from the observed result to verify the numerical galaxy rows. The area and cross-spectra code uses the full sample, with an alternate pixel resolution, an all-sky identity check of the angular coupling, and actual PR3 and PR4-2018-like reconstruction harmonics. The registered survey matrix is a geometry diagnostic. It provides mode mixing and a convolved cross-spectrum before inference.

```bash
cd /path/to/research/imagined-cosmos
python verification/python/nearby_lensing_catalogue.py "$study" "$study/nearby-lensing-observed.json"
noise="$study/COM_Lensing_4096_R3.00/MV/nlkk.dat"
python verification/python/nearby_lensing.py "$noise" "$study/nearby-lensing-observed.json" "$study/nearby-lensing-forecast.json"
python verification/python/nearby_lensing.py "$noise" "$study/nearby-lensing-observed.json" "$study/nearby-lensing-forecast-fine.json" --fine
python verification/python/nearby_shear.py "$study/nearby-lensing-observed.json" "$study/nearby-shear-forecast.json"
python verification/python/vacuum_offset.py . "$study/vacuum-offset.json"
python verification/python/nearby_replay.py "$study"
```

Use the existing Mathlib environment and its pinned Lean version for `verification/lean/VacuumOffset.lean`. The normalized finite trace proof integrates the upper envelope for \(F\), then the algebra optimizes over the final \(F\). The numerical roots use two independent integration variables and adaptive algorithms. The paper states the physical assumptions for applying these results to a vacuum shift.
