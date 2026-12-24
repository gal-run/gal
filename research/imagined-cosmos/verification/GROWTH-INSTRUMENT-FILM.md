# One Ring, Two Histories

[Play the 45-second film and inspect the rails](../public/growth-instrument.html). The longer research cut (`public/cosmic-flight-research-cut.mp4`; `scripts/fetch_data.py films`) and interactive science edition (`public/cosmic-flight.html`; `scripts/fetch_data.py films`) accompany the same paper.

The camera travels toward larger redshift and therefore farther into the past. The two rail heights above the faceplate are fixed. Their lateral coordinates encode the conditional means of normalized growth on a common linear scale. The six machined stations correspond to the six redshifts in `results/growth-response.json`. Straight rail segments interpolate the values between stations. The caliper tips mark the two far-end forecasts for the β maximum of 0.5. The desk, jaws and engraved faceplate are a visual model. The circular sky aperture illustrates the same angular separation around several synthetic galaxy positions. The DESI distance card uses a reported measurement from `results/survey-prediction.json`. A distance and a growth ratio are separate observables.

The stage uses original OpenGL meshes, depth-tested projection, a shadow map and depth-dependent lens blur. The original stereo score includes synthesized strings, paper friction and metal contacts. The contact sounds and musical interval are editorial cues. The opening and the photographic print on the desk use Webb’s M74 image. [Image record and credit](https://esawebb.org/images/potm2208a/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [DESI DR2 paper](https://journals.aps.org/prd/abstract/10.1103/tr6y-kpc6).

## Rendering

From `research/imagined-cosmos`, use Python 3, an EGL/OpenGL 3.3 implementation, DejaVu fonts and the packages below. The GAL Cloud master used Mesa llvmpipe. Set `FILM_SERIF` to the STIX General regular TrueType file to match the title typography. The renderer can also use the installed DejaVu Serif.

```sh
python -m pip install -r verification/film-requirements.txt
python verification/python/growth_instrument_film.py --movie public/cosmic-flight-preview.mp4 --screening public/growth-instrument.html
python verification/tests/verify_instrument_media.py public/cosmic-flight-preview.mp4
```

The Chromium playback check uses Playwright and exercises native H.264 decoding, the six redshift stations and mobile inspection. Run `python verification/tests/check_growth_instrument.py public` in an environment with Playwright and an AVC/AAC-capable Chromium build. Set `FILM_CHROMIUM` to the Chrome executable when the Playwright-supplied browser omits proprietary codecs.
