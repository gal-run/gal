# One Ring, Two Histories · The Evidence Cut

The film asks where two expansion histories that fit similar distances can be distinguished. It runs 1 minute 56 seconds at 3840 × 2160 and 24 frames per second. The 11 chapters and the English caption track are also embedded in the MP4. The measurements, uncertainty marks and narrative captions are composited into the moving picture. Play the film (not in this repository; see README) · Inspect the individual survey rows (not in this repository; see README)

## What appears on screen

| Time | Sequence | Scientific role |
| --- | --- | --- |
| 0:00 | A camera travels through a simulated cosmic web and finds a brass instrument. | Both models start from matched phases. The instrument introduces the acoustic-ruler question. |
| 0:08 | A Hubble time-lapse shows SN 2018gv fading in NGC 2525. The camera then finds SN 2013ex in Pantheon+. | The time-lapse is an observational reference. The separate catalog example has measured sky direction, redshift, corrected apparent magnitude and uncertainty. |
| 0:18 | The camera passes through the measured Pantheon+ sightlines and opens the alternative Hubble diagrams. | There are 1,590 fitted Pantheon+ entries, 1,829 DES-SN5YR entries, 1,820 DES-Dovekie entries and 22 Union3 compressed bins. The alternatives share objects. |
| 0:28 | Seven acoustic shells appear in sequence. The chart resolves all 13 DESI DR2 distance measurements. | The z = 0.51 transverse measurement gives D_M / r_d = 13.588 ± 0.168. The constant and octic examples were scored with that redshift held out. Shells indicate effective redshift. |
| 0:42 | The moving Planck sky opens into a globe with a marked temperature sample. | PR3 SMICA supplies the angular temperature reference. The temperature and mask come from the released FITS. The displayed redshift of last scattering is approximate. |
| 0:53 | The measured temperature acoustic peaks lead into TT, TE and EE spectra. | The five CamSpec channels contain 9,915 high-multipole entries. Low-temperature and low-polarization products cover ℓ = 2–29. The acoustic prior is an alternative compression. The two visualizations explicitly label their display averages. |
| 1:03 | Webb’s deep field resolves strong-lensing arcs. The film moves to cosmic shear and microwave lensing. | SMACS 0723 illustrates strong lensing. The quantitative panels show DES Y1 shear and the nine bandpowers of each Planck reconstruction. The fits retain their covariance and distinct research roles. |
| 1:14 | A flight through the simulated field gives way to independently observed galaxy velocities. | SDSS LRG, SDSS QSO and 6dFGS provide measurements of absolute fσ₈. |
| 1:24 | The joint contour changes with the choice of supernova sample. | Gaussian 68% w₀–wₐ contours use the archived means, marginal errors and correlations. H₀, S₈ and earlier reference values are marked as derived constraints. |
| 1:34 | Two calculated fields share initial phases. Their normalized growth histories separate. | At z = 2, the octic and altered-clustering forecasts give 0.7502 and 0.7126. Each normalizes fσ₈ by its value at z = 0.10 and the selected examples match at z = 0.35. |
| 1:46 | The film ends with the independent high-redshift growth test and Shay’s own words. | The physical cause of dark energy remains open. Resolving two conditional examples would be one test of the hypotheses. |

The sightline camera uses measured right ascension, declination and Hubble-diagram redshift with a fiducial flat expansion H₀ = 67.4 km/s/Mpc, Ωₘ = 0.315 and Ωᵣ = 0.000092. A logarithmic distance mapping expands the nearby region. The separate synthetic gravity flight uses a 96³ grid in a 240 Mpc/h periodic box at z = 0.35 and a first-order Zel’dovich displacement. Camera travel changes the point of view. [Survey provenance and fit details](OBSERVATIONAL-ATLAS.md) · [Paired simulation and instrument](OBSERVATORY-FILM.md)

## Telescope footage and credits

The excerpt from the Hubble time-lapse is retimed. The credit appears over the moving image. ESA/Hubble & NASA, M. Kornmesser, M. Zamani, A. Riess and the SH0ES team. The original release follows observations made between February 2018 and February 2019. [Original footage](https://esahubble.org/videos/heic2018a/) · [CC BY 4.0 terms](https://esahubble.org/copyright/)

The lensing sequence pans across the original 4537 × 4630 Webb NIRCam image of SMACS 0723. NASA, ESA, CSA, and STScI. The poster crops the same image. [Webb’s First Deep Field](https://esawebb.org/images/weic2209a/) · [CC BY 4.0 terms](https://esawebb.org/copyright/)

The temperature texture derives from the Planck PR3 SMICA intensity and confidence mask at HEALPix Nside 2048. At Nside 1024 we average the valid temperature of four nested children where at least two survive the mask. An equatorial 4096 × 2048 projection retains 7,123,394 valid texels. The fine-resolution temperature sample at RA 240.2°, Dec +6.7° is −156 μK. The companion interactive atlas averages to Nside 128 and has a different angular response. The relevant data are temperature anisotropies about the mean CMB. [Official Planck component maps](https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/matrix_cmb.html)

## Sound and picture

The score is an original 48 kHz stereo synthesis of resonant metal, bowed partials, percussion and low-frequency sweeps. The seven measured BAO redshifts control transposed pitch and stereo travel. The temperature spectrum controls three additional pitched transients. The two forecast values determine the frequency ratio of the closing strings. The score falls nearly silent before that interval. These mappings are artistic sonification. All moving scientific typography and plots are drawn at native UHD. Blender Cycles provides the 3840 × 2160 instrument exposures. The matched matter renderer produces 120 native UHD camera frames and two native comparison plates.

## Reproduction and verification

Install the project’s existing scientific and render environments described with the observatory edition. Use NumPy, Pillow, imageio-ffmpeg and ModernGL for picture and sound, Astropy and astropy-healpix for the temperature texture, and the paired-volume dependencies, Blender and Open Image Denoise for the model plates. The render accepts an optional STIX General font path through `FILM_SERIF`. It otherwise uses the installed DejaVu Serif face. Each original telescope input is checked by SHA-256 before use. The survey catalog is pinned to `2abc0dd9e497ba440e15907382ee1b16183cea954f64b7bd5b68b51d050099d1`.

```bash
python verification/python/atlas_planck_fetch.py /data/COM_CMB_IQU-smica_2048_R3.00_full.fits
verification/bin/render-observed-film.sh /data/observed-film /data/COM_CMB_IQU-smica_2048_R3.00_full.fits
python verification/tests/verify_observed_film.py sky /data/COM_CMB_IQU-smica_2048_R3.00_full.fits /data/observed-film/sky.npy
python verification/tests/test_observed_film_browser.py public
```

The media verifier counts all decoded frames, checks the chapter and caption tracks and compares two decoded frames per chapter with native source renders. It separately compares a Hubble exposure and the Webb crop with their archives, exercises the scientific values, and decodes the stereo signal to measure loudness, true peak, channel separation and the late dynamic break. The independent Planck check resamples the original FITS, including masked directions. The browser check plays, seeks and reaches the end of the final video using its normal links.
