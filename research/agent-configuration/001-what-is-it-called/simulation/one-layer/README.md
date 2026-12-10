# 27 agents, one layer

<p align="center"><img src="poster.jpg" alt="A frame of the video at 42.5 seconds: one long glowing layer, its upper half blue and crossed by green and violet lines, its lower half amber, under the title agent configuration and the labels guidance: what the model reads and controls: what the harness enforces" width="720"></p>

A 49-second video (16:9) of the answer to question 001, drawn from its measurements of the 27 coding agents people use
([section 2.1](../../README.md#21-vendors) and [section 2.6](../../README.md#26-what-the-open-standards-cover)). Every
agent is a card: its upper panel is its guidance (the instruction files the model reads), its lower panel its controls
(the settings file the harness enforces). The camera rides along the 27 and reads each agent's own files, the halves
part, the open standards light up the agents that support them, and the cards close into one layer: agent
configuration.

## What is data and what is not

| In the video | Source |
|---|---|
| the 27 agents, their order and their names | [`agents-20261210.json`](agents-20261210.json), built by [`prepare.py`](prepare.py) from [`../../data/`](../../data/) |
| the file names on each card, and a grey outline where an agent's documentation names no file of that kind | measurement M5, [`agent-files-coded-20261210.tsv`](../../data/agent-files-coded-20261210.tsv) |
| which agents each standard's line crosses (AGENTS.md, Agent Skills, MCP in green; Agent Plugins in violet) | measurement M4: on the standard's own list or described in the agent's documentation, as in section 2.6 |
| every number in a caption | read from the agents file at render time, never typed |
| the sizes and colours of the panels, the layout in one row, the camera, the timing | illustrative |

## Reproduce

```sh
cd research/agent-configuration
001-what-is-it-called/simulation/one-layer/render.sh   # writes ~/.cache/gal-sim-001-one-layer/27-agents-one-layer.mp4
```

It needs curl, sha256sum, tar, xz, unsquashfs, [uv](https://docs.astral.sh/uv/) and the Inter typeface;
[`render.sh`](render.sh) checks for them, then installs the rest in user space with [`../tools.sh`](../tools.sh)
(Blender 5.3.0 and MLT, each checked against its published SHA-256; numpy, Pillow and imageio-ffmpeg, pinned by hash in
[`../requirements.txt`](../requirements.txt)) and runs four steps:

1. [`prepare.py`](prepare.py) turns the coded measurements into the agents file.
2. [`scene.py`](scene.py) builds the scene in Blender and renders the 41-second main sequence, 1,230 frames (1920 ×
   1080, 30 frames a second), with Cycles on the CPU, about 2.5 seconds a frame on 16 cores. An interrupted render
   resumes where it stopped.
3. [`finish.py`](finish.py) adds the glow, the labels and the captions (Inter), encodes the main sequence and draws the
   title and end cards.
4. MLT 7.43, the engine Kdenlive edits and renders with, joins the title card, the main sequence and the end card with
   dissolves. The edit is written first as an MLT XML file (`edit.mlt` in the work folder, the format of Kdenlive's
   projects) and the video is rendered from it. MLT comes from KDE's Kdenlive 26.08.3 AppImage, checked against its
   published SHA-256 and unpacked with unsquashfs, so nothing in the download is run to install it.

To look at a few frames before a full render (from `research/agent-configuration`):

```bash
SIM=001-what-is-it-called/simulation/one-layer WORK=/tmp/sim
source $SIM/../tools.sh && setup
run_blender -P $SIM/scene.py -- $SIM/agents-20261210.json $WORK --frames 241,931,1186 --percent 50
"$VENV/bin/python" $SIM/finish.py $SIM/agents-20261210.json $WORK --frames 241,931,1186   # stills in $WORK/preview
```

The poster is frame 1186 of the main sequence (42.5 s into the video), scaled down:

```bash
"$VENV/bin/python" -c "from PIL import Image; Image.open('$WORK/preview/1186.png').convert('RGB').resize((960, 540),
Image.LANCZOS).save('$SIM/poster.jpg', quality=85, optimize=True, progressive=True)"
```

## License

Code: [Apache-2.0](../../../LICENSE). Data file, poster frame and rendered video: [CC BY 4.0](../../../LICENSE-TEXT).
