# The Unstruck Bell · The Same Note

The native 3840 × 2160 film runs 2 minutes 47 seconds, with twelve chapters, an original stereo score, locally synthesized narration and English captions. The screening pauses twice. Its first instrument lets the viewer place a cursor on the distance measured at redshift 0.706 and at either model’s prediction. The second vote follows the gravity-response experiment. Extract the complete screening ZIP to play both editions and read the research paper offline. Interactive screening (not in this repository; see README) · Offline edition (not in this repository; see README)

## The two briefs

### Film

> Remake The Unstruck Bell around the question I’ve chosen to spend my life on: “I want to solve dark energy from a software perspective.” Give it the ambition of The Last Boring Slide and a visual language someone could recognize from a single frame. You have creative control.
>
> Put me inside the moment when a good measurement fails to answer a good question. Let me watch a real supernova fade. Let me see how ancient sound left a ruler in the spacing of galaxies. Give me two universes, let me use that ruler, and give me enough time to choose. Then use the microwave sky and the growth of structure to give me an honest reason to reconsider.
>
> Compose an original score. Introduce one sound whose meaning changes when it returns. Be ruthless in the edit. Watch the finished cut once muted and once with your eyes closed. Where a transition loses the argument, a label arrives too late, or the music promises more certainty than the data support, remake that moment.
>
> End so I can tell a friend, in my own words, why both universes are still possible and what we could measure to tell them apart.

### Research

> I want to solve dark energy from a software perspective. Find the calculation or observation most likely to force us to change our own paper. Take creative ownership of the route. Our Octic hypothesis is worth pursuing precisely because we can put it at risk.
>
> Start with the strongest rival explanation you can construct. Make it reproduce what ours already fits. Then find where the two are forced to disagree. Our present opening is particularly sharp: two models can fit nearly the same distances and can even be tuned to agree on growth at one redshift. Does their predicted separation at higher redshift survive realistic survey windows, shared calibration uncertainty, and reasonable freedom in how gravity affects clustering? If another test has greater power to distinguish the physics, show why and pursue it.
>
> Before looking at the test result, write down what would count against each model. Use available, permitted observations and peer-reviewed primary sources. Preserve the reserved Euclid and DESI holdouts. Build and run the smallest reproducible calculation that can answer the question, then check it independently. Keep measurements, assumptions, and forecasts explicit.
>
> Tell me what we learned that we did not know yesterday. If the signal disappears, identify exactly which assumption created it. If it survives, give me a quantitative prediction another group can try to break. Keep the deepest question in view: can the physics itself predict the observed scale of cosmic acceleration, or are we still supplying that scale as an input?

## Picture, sound and evidence

Hubble’s images follow SN 2018gv for a year. The fly-through draws 6,200 sampled northern luminous red galaxies in three-dimensional coordinates built from real sky positions and redshifts. The rings illustrate sound propagation. The Planck disc projects the released masked temperature map. The empirical redshift curves use all four selected SDSS catalogues. Paired 96³ first-order matter simulations share a camera, exposure and initial phases. The projected growth curves and uncertainty intervals are forecasts. The possible growth result of 0.690 ± 0.010 is hypothetical. The full paper describes the dependence on the perturbation law and the external absolute scale. Collected paper (not in this repository; see README) · [Registered experiment](../verification/SAME-NOTE-PROTOCOL.md) · [Released covariance test](../verification/results/same-note-joint.json)

One source plays the three-note glass figure at the start. At the return two spatially separated sources play the same pitches. The two sustained tones in each growth comparison map the predicted model means to pitch with the same linear normalization. The voice uses Piper and Bryce Beattie's US English LJ Speech model. The original sound recordings behind that model are public domain. The narration represents the film's narrator. [Voice and model card](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/ljspeech/high) · [Source recordings](https://keithito.com/LJ-Speech-Dataset/)

Supernova timelapse courtesy of ESA/Hubble & NASA, M. Kornmesser, M. Zamani, A. Riess and the SH0ES team. Microwave temperature data courtesy of ESA and the Planck Collaboration. Galaxy positions and weights come from the Sloan Digital Sky Survey IV, and the measured transverse distance from the DESI Collaboration. [Hubble sequence](https://esahubble.org/videos/heic2018a/) · [Planck Legacy Archive](https://pla.esac.esa.int/) · [SDSS DR16 catalogues](https://www.sdss4.org/dr16/spectro/lss/) · [DESI measurements](https://doi.org/10.1103/tr6y-kpc6)

## Reproduction

From the Imagined Cosmos project directory, the science command checks the official catalogue SHA-1 digests, records the source SHA-256 digests, counts pairs and runs the registered experiment and independent controls. The film command uses the earlier optical master’s Hubble and Planck inputs, optical plates and three paired matter snapshots. The render script exposes the original preparation path. Science requires NumPy and SciPy, catalogues require Astropy, image rendering requires Pillow, NumPy and imageio-ffmpeg, and the 23 original narration takes are archived. Set SYNTHESIZE_NARRATION=1 to generate a fresh voice performance with piper-tts 1.8.0 and onnxruntime 1.32.0. A fresh synthesis may differ from the recorded takes. The film environment uses its configured serif font when available. The manuscript figure uses Matplotlib. [First optical master and archive preparation](unstruck-bell.md) · [Media verification](../verification/results/same-note-film.json)

```sh
bash verification/bin/reproduce-same-note.sh science /data/same-note
bash verification/bin/reproduce-same-note.sh film /data/same-note /data/unstruck/archive-inputs /data/unstruck
```

The raw spectroscopic tables and voice model are retrievable from the named public archives. Derived pair bins, every model result, figure and source are in the repository. The portable download contains both features in 4K and 720p, their captions and posters, the interactive player and the full research PDF.


## The Weight of Light

A 48-second afterword starts when the original feature ends. The viewer can also jump to it directly. The light in Webb’s SMACS 0723 image has been bent by a galaxy cluster. A radial wedge of 31,865 measured northern BOSS LOWZ galaxy positions appears behind two schematic trajectories. The microwave texture is the previously archived Planck temperature sky. The gold intervals come from ACT lensing combined with BOSS galaxy measurements. [Webb image and credit](https://esawebb.org/images/weic2209a/) · [ACT and BOSS measurements](https://doi.org/10.1103/PhysRevD.111.043535)

The returning three-stroke motif splits on its final note. In the tuning experiment, each ear initially receives a 246 Hz tone. The shorter-wavelength prediction then lowers the rival tone to approximately 232 Hz. The viewer can select four scales and sound each model separately. The score uses the ratio of the two posterior means for sonification. The paper reports the mean of the ratio within paired draws. Both round to 0.942. [Registered test](../verification/GRAVITY-BENCH-PROTOCOL.md) · [Decoded screening measurements](../verification/results/gravity-screen.json)

Run the science entry point with NumPy and SciPy. The committed redshift histograms make that path independent of network access. The catalogue mode downloads four original FITS files from SDSS and verifies their released SHA-1 values and the archived SHA-256 fingerprints. The figure uses Matplotlib. The film route uses the earlier project's documented archive preparation, the released northern LOWZ catalogue, Pillow, NumPy, SciPy and imageio-ffmpeg. The five exact spoken takes are included. The score can be reproduced without voice synthesis. The script names its interpreter and input-directory environment variables. [Original archive preparation](unstruck-bell.md) · [Reproduction entry point](../verification/bin/reproduce-gravity-bench.sh)

```sh
bash verification/bin/reproduce-gravity-bench.sh science
bash verification/bin/reproduce-gravity-bench.sh catalogues
bash verification/bin/reproduce-gravity-bench.sh figure
bash verification/bin/reproduce-gravity-bench.sh film
```
