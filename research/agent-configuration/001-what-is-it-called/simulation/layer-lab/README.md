# Layer lab

<p align="center"><img src="poster.jpg" alt="A frame of the video at 8 seconds: a ring of the 27 coding agents; fine white strands run from the agents inward to four hubs labelled AGENTS.md, Agent Skills, MCP and Agent Plugins, amber strands run outward to 25 separate settings paths; a two-line headline and counters along the top, two panels along the bottom: the agent being scanned, and the arXiv uses as dots with the 52 of 329 that mean the layer" width="540"></p>

An 18-second video (4:5, with music) of the answer to question 001, drawn as one instrument from its measurements of the
27 coding agents people use ([section 2.1](../../README.md#21-vendors) and
[section 2.6](../../README.md#26-what-the-open-standards-cover)). The agents sit on a ring. What they share runs inward
and converges on the four open standards; what each agent enforces runs outward and scatters to 25 settings paths, one
for almost every agent, with no stable standard among them. The agents are scanned one by one on the beat while the
counters count them, then every controls bundle lights amber and stays lit: the half of the layer no open standard
covers. A two-line headline states the finding from the first frame and turns to the answer during the closing wave;
the type is sized for a phone, where the frame shows at about a third of its size.

A 16:9 cut (1920 × 1080) is made from the same code for feeds that play landscape video: the same headline across the
top, the stage rendered 10% larger on the left with the same labels, and a column on the right with the counters, the
findings and the scan panel. It leaves out the arXiv panel, which a phone shows at a fifth of the frame's width, too
small to read.

## What is data and what is not

| In the video | Source |
|---|---|
| the 27 agents on the ring, their order, names and own instruction files | [`../one-layer/agents-20261210.json`](../one-layer/agents-20261210.json), built by [`../one-layer/prepare.py`](../one-layer/prepare.py) from measurement M5 |
| a bundle to a standard's hub only from the agents that support it (on the standard's own list or described in the agent's documentation); a stub only for the 15 that name an instruction file of their own besides AGENTS.md | measurement M4 (section 2.6) and M5 |
| a bundle out to a settings path only from the agents whose documentation names it; one end point per distinct path, so the two agents that give just the bare name `config.toml` (Grok Build and OpenHands) meet at one point, labelled "2, bare name" | measurement M5 |
| the headline's first line ("27 coding agents share 4 open standards."), the counters, the line of findings and the scan panel (each agent's name, the files it reads and the settings it sets) | the agents file, at render time. The counters, the count under each hub and the strip of cells in the scan panel count only the agents scanned so far and reach their totals when the scan ends, among them the 25 different settings paths of the 26 agents that name a settings file |
| the statements that restate the paper: the headline's "What they enforce has no stable standard.", STABLE CONTROL STANDARDS 0 and "NO STABLE STANDARD" in the line of findings | section 2.6 ("No open standard defines the settings") and the theorems `standards_define_no_stable_control` and `only_control_is_allowed_tools`: no stable kind of an open standard is a control, and Agent Skills' experimental `allowed-tools` is the only control any of them defines; the text is fixed in [`finish.py`](finish.py) |
| the headline from 15 s: "Name the layer: agent configuration = guidance + controls" | the answer of question 001, [section 3.3](../../README.md#33-answer); the text is fixed in [`finish.py`](finish.py) |
| the top line's "LEAN 4 ✓" and the first 7 hex digits of the Lean file's SHA-256 | [`../../formal/AgentConfiguration.lean`](../../formal/AgentConfiguration.lean), read at render time; `lake build` in [`../../formal/`](../../formal/) checks that file, and the tick is a readout of that check, not a build run during the render |
| the arXiv panel: the 329 coded uses, their adjudicated senses (52 the layer, 177 an experimental setup, 76 a multi-agent structure, 24 something else), the six phrases, the years of the first and last use, and the two coders' agreement before adjudication (κ) | measurement M2, [`../four-meanings/particles-20261210.json`](../four-meanings/particles-20261210.json) |
| the music: one pluck per agent as it is scanned (its pitch the tone of the chord sounding then, numbered by how many standards the agent supports, an octave up if it names a file of its own); a bell for the settings path it names, where each of the 25 paths has a note of its own among the 25 notes of A minor pentatonic over five octaves | [`music.py`](music.py), from the agents file and the scene's timing |
| the number of strands in a bundle, every position, height, depth, curve, colour and brightness (the controls glow dimly until the closing wave), the ring's wall and the grid beneath it, the packets along the strands, the camera, the beat, the timing, the sweep across the arXiv panel's dots, and the rest of the music: the chords (A minor, F, C, G), the kick, hats and pad building through the scan, the 1.5-second break before the wave and the low hit and cymbal that open it | illustrative |

## Reproduce

```sh
cd research/agent-configuration
001-what-is-it-called/simulation/layer-lab/render.sh   # writes ~/.cache/gal-sim-001-layer-lab/layer-lab.mp4
# the 16:9 cut: writes ~/.cache/gal-sim-001-layer-lab-landscape/layer-lab.mp4
001-what-is-it-called/simulation/layer-lab/render.sh "" "" landscape
```

It needs curl, sha256sum, tar, xz, [uv](https://docs.astral.sh/uv/), the Inter typeface (for
[`../tools.sh`](../tools.sh)) and JetBrains Mono; [`render.sh`](render.sh) checks for them, installs Blender 5.3.0
(checked against its published SHA-256) and numpy, Pillow and imageio-ffmpeg (pinned by hash in
[`../requirements.txt`](../requirements.txt)) in user space, and runs four steps:

1. [`../one-layer/prepare.py`](../one-layer/prepare.py) turns the coded measurements into the agents file.
2. [`scene.py`](scene.py) builds the stage in Blender and renders its 540 frames with Cycles on the CPU, 30 frames a
   second. Each frame is rendered at 2160 × 1600 and averaged down to 1080 × 800 in linear light, so the hairlines stay
   fine and steady; that takes about 6 seconds a frame on 16 cores, about 52 minutes in all. An interrupted render
   resumes where it stopped, and a changed scene or agents file starts it afresh.
3. [`music.py`](music.py) synthesizes the music from the agents file and the stage's timing (48 kHz stereo).
4. [`finish.py`](finish.py) puts the stage in the 1080 × 1350 frame, draws the headline, counters, labels, line of
   findings and two panels (JetBrains Mono, sized for a phone), and encodes H.264 with the music. For the 16:9 cut
   (`--layout landscape`) the stage is rendered at 2376 × 1760 and averaged down to 1188 × 880, and the frame is
   1920 × 1080.

To look at a few frames before a full render (from `research/agent-configuration`):

```bash
SIM=001-what-is-it-called/simulation/layer-lab WORK=/tmp/sim
source $SIM/../tools.sh && setup
# add --supersample 2 for the final look, at four times the time
run_blender -P $SIM/scene.py -- $SIM/../one-layer/agents-20261210.json $WORK --frames 1,241,481
"$VENV/bin/python" $SIM/finish.py $SIM/../one-layer/agents-20261210.json $SIM/../four-meanings/particles-20261210.json \
  001-what-is-it-called/formal/AgentConfiguration.lean $WORK --frames 1,241,481   # stills in $WORK/review/final-*.png
```

The poster is frame 241 (8 s), scaled down:

```bash
"$VENV/bin/python" -c "from PIL import Image; Image.open('$WORK/review/final-0241.png').resize((720, 900),
Image.LANCZOS).save('$SIM/poster.jpg', quality=86, optimize=True, progressive=True)"
```

## License

Code: [Apache-2.0](../../../LICENSE). Poster frame, rendered video and its music: [CC BY 4.0](../../../LICENSE-TEXT).
