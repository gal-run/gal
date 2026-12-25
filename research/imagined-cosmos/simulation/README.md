# The film of the paper

Three and a half minutes, in 3840 × 2160 and 60 frames a second, about [On the Energy of Empty Space](../whitepaper/energy-of-empty-space.md). This folder makes the film from nothing: the two universes, their tests, the measurements, the music and every frame.

**The film that is online belongs to version 0.1.0 of the paper.** Its second universe had a larger change, by one half, which the exploding stars speak against, and its clumping differs by 5 percent, not by the 12 that the film says. `gravity.py` and `facts.py` here belong to version 0.2.0. The words and the drawings follow with the new film.

It can be watched at [gal.run/research/dark-energy](https://gal.run/research/dark-energy). The files, in 3840 × 2160, 1920 × 1080 and 1080 × 1350, are in the [release `dark-energy-v0.1.0`](https://github.com/gal-run/gal/releases/tag/dark-energy-v0.1.0).

```sh
python3.12 -m venv venv && venv/bin/pip install -r requirements.txt
PYTHON=venv/bin/python ./render.sh WORK_DIR
```

It needs a Rust toolchain, ffmpeg, JetBrains Mono, 16 GB of memory and 13 GB of disk, and no graphics card. It downloads the measurements from their owners and refuses a file whose SHA-256 is wrong.

## What you see is one of three things

A line at the lower edge of the picture says which.

| | What |
|---|---|
| **Measured** | 1543 exploding stars of Pantheon+ in their true directions. 13 distances of DESI's second release. The microwave sky of WMAP, nine years. |
| **Computed** | The two universes, 16,777,216 points each, moved by gravity alone. The expansion with and without dark energy. The growth of structure. The paper's own example. |
| **Drawn** | The two stones, the rings of sound, the 123 rings, the net of quanta, the lights that stand for ideas and studies. |

## The universes

`gravity.py` moves the points in an expanding box that is 1134 million light-years wide today, from redshift 49 to today, in 80 steps. Gravity is calculated on a mesh of 512³ cells. Both universes have the same matter and the same random start. In one, the dark energy is a constant. In the other it was stronger in the past, $\rho_0[1+\tfrac1{10}(1-a^3)]$. [Why a tenth, and the rule that was written before the run](../verification/SECOND-UNIVERSE.md).

Nothing is drawn unless all nine tests pass:

| Test | Result | Allowed |
|---|---:|---:|
| Constant: the largest waves grow from redshift 20 to 3 as linear theory says | 0.995 | 0.98 to 1.02 |
| Constant: the same, from redshift 20 to today | 0.971 | 0.94 to 1.06 |
| Constant: the box as a whole doesn't drift | 0.00001 | below 0.001 |
| Stronger in the past: redshift 20 to 3 | 0.995 | 0.98 to 1.02 |
| Stronger in the past: redshift 20 to today | 0.971 | 0.94 to 1.06 |
| Stronger in the past: no drift | 0.00001 | below 0.001 |
| Constant: clumping today against HMcode, waves of k = 0.1 to 0.3 h/Mpc | 1.000 | 0.85 to 1.15 |
| Constant: the same, k = 0.3 to 1.0 h/Mpc | 1.042 | 0.85 to 1.15 |
| The two universes against each other, largest waves, simulation against linear theory | 1.001 | 0.98 to 1.02 |

HMcode is a formula fitted to much larger calculations of others. We also tried the tests on a small universe with gravity 10% too strong: six of the nine refused it. The same small universe with right gravity passed all nine.

## What isn't in it

- **Gas, stars and light.** The universes hold one kind of matter that feels only gravity. The colours show how dense it is. Dark matter has none.
- **The stretching of space.** The box is drawn at one size, so that the web can be seen forming. In truth it grew by a factor of 21 during that scene.
- **Small things.** One point weighs about 100 billion suns, and one cell of the mesh is about two million light-years wide. No single galaxy is resolved.
- **The grid.** The points start on a regular grid, and an eye would see it. A small random shift hides it at the beginning and fades away.
- **The moments between.** The universe is stored at certain times. Between two of them the points are moved smoothly.

The sorting of the 48 ideas into four groups ([`ideas.json`](ideas.json)) is ours. "We only sorted" means that we asked where the number sits in the idea, and tested nothing.

## The music

`music.py` writes the score from the same numbers: the distances, the sky, the growth of the web and the 48 results play the notes. The recordings of the instruments are VSCO 2 Community Edition and VCSL by Versilian Studios, both CC0. They are downloaded by `samples.py` of the [line lab](../../agent-configuration/papers/simulation/line-lab).

## Files

| File | |
|---|---|
| `gravity.py` | The two universes and their nine tests |
| `facts.py` | Every number that the film shows, from the measurements and the paper's own code |
| `facts.json` | The part of those numbers that the paper quotes |
| `words.py` | The texts, with their times |
| `film/` | The renderer, in Rust |
| `music.py` | The score |
| `render.sh` | All of it in order |
