# One phrase, four meanings

<p align="center"><img src="poster.jpg" alt="A frame of the video at 15.5 seconds: four galaxies of lights, labelled 52 the configuration layer, 25 something else, 177 an experimental setup and 75 a multi-agent structure, under the caption: Two AI coders labelled what each use means" width="432"></p>

A 26-second video of the measurement in [section 2.5](../../README.md#25-what-the-phrases-actually-mean) of question
001. Every light is one coded use of "agent configuration" or one of five phrases like it in a 2025 or 2026 arXiv
     abstract (329 uses in 323 abstracts). The lights appear in the order the abstracts were submitted, rising up a time
     axis, then fly into four galaxies, one per meaning the two coders found: the configuration layer (green), an
     experimental setup, a multi-agent structure, and something else. The camera ends on the green one: 52 of the 329
     uses.

## What is data and what is not

| In the video | Source |
|---|---|
| one light per use, its phrase and its arXiv id | [`particles-20261210.json`](particles-20261210.json), built by [`prepare.py`](prepare.py) from [`../../data/`](../../data/) |
| when a light appears | the abstract's submission date |
| its final colour and galaxy | the adjudicated sense label |
| the size of each galaxy | area proportional to its count |
| the larger, pulsing lights at the end | the uses about coding agents (20 of the 52) |
| every number in a caption | read from the particle file at render time, never typed |
| where in the column a light appears, its flight path, the layout and spin of the galaxies, the camera | illustrative, from a fixed random seed |

## Reproduce

```sh
cd research/agent-configuration
001-what-is-it-called/simulation/four-meanings/render.sh   # writes ~/.cache/gal-sim-001-four-meanings/one-phrase-four-meanings.mp4
```

It needs curl, sha256sum, tar, xz, [uv](https://docs.astral.sh/uv/) and the Inter typeface; [`render.sh`](render.sh)
checks for them, then installs the rest in user space with [`../tools.sh`](../tools.sh) (Blender 5.3.0, checked against
its published SHA-256; numpy, Pillow and imageio-ffmpeg, pinned by hash in [`../requirements.txt`](../requirements.txt))
and runs the three steps:

1. [`prepare.py`](prepare.py) turns the coded labels into the particle file.
2. [`scene.py`](scene.py) builds the scene in Blender and renders 780 frames (1080 × 1350, 30 frames a second) with
   Cycles on the CPU, about 2 seconds a frame on 16 cores. An interrupted render resumes where it stopped.
3. [`finish.py`](finish.py) adds the glow and the captions (Inter) and encodes H.264.

To look at a few frames before a full render, with the same pinned tools (from `research/agent-configuration`):

```sh
SIM=001-what-is-it-called/simulation/four-meanings WORK=/tmp/sim
source $SIM/../tools.sh && setup
run_blender -P $SIM/scene.py -- $SIM/particles-20261210.json $WORK --frames 120,466
"$VENV/bin/python" $SIM/finish.py $SIM/particles-20261210.json $WORK $WORK/preview --frames 120,466
```

The poster is frame 466 (15.5 s), scaled down:

```sh
"$VENV/bin/python" -c "from PIL import Image; Image.open('$WORK/preview/0466.png').convert('RGB').resize((540, 675),
Image.LANCZOS).save('$SIM/poster.jpg', quality=85, optimize=True, progressive=True)"
```

## License

Code ([`prepare.py`](prepare.py), [`scene.py`](scene.py), [`finish.py`](finish.py), [`render.sh`](render.sh)):
[Apache-2.0](../../../LICENSE). The particle file, the poster frame and the rendered video:
[CC BY 4.0](../../../LICENSE-TEXT).
