# The Unstruck Bell

“I want to solve dark energy from a software perspective.”

The Unstruck Bell is a 140-second film and a playable, blind comparison of two model universes. The audience makes a choice from distance evidence, hears a growth prediction and can revise that choice. The closing experiment lets the viewer try a future measurement with a specified uncertainty. Open the screening (not in this repository; see README).

## What the two needles measure

The withheld DESI DR2 transverse BAO distance at effective redshift 0.706 is 17.35069 ± 0.17993 in units of the sound horizon. Both fits omit this redshift group. Octic predicts 17.47940 and the constant-background comparator predicts 17.46724. The distance between the predictions is 0.0676 of one published marginal observational standard error. The fits use the archived covariance. [Distance scoring code](../verification/python/survey_prediction.py) · [DESI DR2, Physical Review D](https://doi.org/10.1103/tr6y-kpc6).

Model A assigns the expansion history to the Octic hypothesis and uses general relativity for growth. Its BAO-conditioned prior allows 0 ≤ β ≤ 0.5. Model B has a constant dark density in the background and a phenomenological clustering response μ(a) = 1 + γa³. Fitting γ = 0.2329036893 matches the **posterior mean** growth ratio at redshift 0.35. The distributions still have width at that redshift and shared assumptions across redshifts. [Response fit](../verification/results/growth-response.json).

## What observation could challenge the Octic fit?

Measure R = fσ₈(2) / fσ₈(0.10) with independent growth observations. Here f is the logarithmic growth rate, and σ₈ describes the amplitude of clustering on a scale of 8 h⁻¹ Mpc. Model A forecasts a mean of 0.75018 and B a mean of 0.71255. Equal-tailed central 95% ranges for the latent ratio are 0.72339–0.77763 and 0.68543–0.74081. Nothing in the film measures this redshift-two ratio. The observed SDSS quasar value at z = 1.48 is an absolute fσ₈, so it cannot simply be plotted as the ratio.

For the interactive experiment we convolve each full weighted latent distribution with a Gaussian measurement error. With a standard error of 0.010 on R, the central predictive ranges are 0.71695–0.78382 for A and 0.68018–0.74531 for B. A replicated value of 0.690 ± 0.010 would put this Octic version under pressure. A real inference would model tracer bias, survey selection, the redshift windows and the covariance of both measurements including the shared denominator. The central interval tests compatibility. Model odds require full likelihoods and prior odds. [Calculated distributions](../verification/results/unstruck-intervals.json) · [Full calculation](../verification/python/bell_intervals.py).

## Picture and sound

The Hubble light curve is a retimed excerpt from the one-year observing campaign of SN 2018gv in NGC 2525. ESA/Hubble & NASA, M. Kornmesser, M. Zamani, A. Riess and the SH0ES team. The stars in the next exposure are catalogued Pantheon+ positions and use fiducial radial distances. The DES and Union3 records are alternative supernova reductions with overlap. [Hubble source and usage terms](https://esahubble.org/videos/heic2018a/).

The metal pressure relief illustrates early acoustic propagation. Seven effective DESI redshifts control the seven strikes. Thirteen released distances have separate transverse, radial and isotropic marks. The thermal map projects Planck PR3 SMICA with its confidence mask at native 4096 × 2048. The plotted marker is sampled from the map. The Webb image is a cropped, panning view of SMACS 0723 credited to NASA, ESA, CSA, and STScI. The weak-lensing correlations and band powers are separate quantitative observables. [Planck archive](https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/matrix_cmb.html) · [Webb source and usage terms](https://esawebb.org/images/weic2209a/) · Full observation atlas (not in this repository; see README).

All six fixed-parameter volume exposures use the same 96³ initial phases, 240 Mpc/h box, camera, transfer function and lighting. First-order Zel’dovich displacements and cloud-in-cell deposition give real density snapshots at z = 2, 0.35 and 0.10. Dissolves connect the snapshots. The matched z = 0.35 grids were checked cell by cell against the earlier release. The film's posterior mean growth tracks and its fixed-parameter density cubes describe different quantities. [Volume computation](../verification/python/bell_fields.py).

The stereo score is synthesized from scratch in the project. A single 220 Hz bronze strike opens the film. Exposures introduce shutter transients, measured BAO redshifts tune successive strikes and actual Planck powers excite glass reeds. Late in the film the 220 Hz reference and the high-redshift forecast ratio produce approximately 220 and 231.62 Hz. The sound stops before the expected final blow. All frequencies are editorial sonification. [Score](../verification/python/bell_score.py).

## Reproduction

Use Python with NumPy, SciPy and CAMB 1.6.5 for the science. The render environment uses Pillow, NumPy, ModernGL/EGL and imageio-ffmpeg. The temperature map uses Astropy and astropy-healpix. The native geometric exposures use Blender Cycles and Open Image Denoise. The casting, striker trajectory, pressure relief, projection camera, instruments and interface all have editable sources. Set RENDER_PY, SCIENCE_PY, SKY_PY, BLENDER and OIDN to the installed tools where needed. The original release uses STIXGeneral.ttf for display type via FILM_SERIF, with DejaVu for captions and figures. REFERENCE_GRID optionally supplies the earlier paired density grid to the cellwise regression check.

    verification/bin/render-unstruck-bell.sh /data/unstruck /data/COM_CMB_IQU-smica_2048_R3.00_full.fits
    python verification/python/bell_player.py --check
    python verification/python/bell_player.py --bundle /data/unstruck/unstruck-bell-screening.zip
    python verification/tests/test_unstruck_browser.py public /data/unstruck

The native master, mobile edition, caption file, two comparison plates and screening HTML are in public/. The bundle uses relative links for local playback. [Decoded release checks](../verification/results/unstruck-film.json).
