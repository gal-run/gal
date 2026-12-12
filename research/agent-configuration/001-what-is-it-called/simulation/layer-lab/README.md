# Layer lab

<p align="center"><img src="poster.jpg" alt="A frame of the video at 8 seconds: a ring of the 27 coding agents, half of them scanned; fine lavender strands have grown from the scanned agents inward to four hubs labelled AGENTS.md, Agent Skills, MCP and Agent Plugins, and pale cyan strands outward to their settings paths; above the ring the text: 26 of 27 support the same 3 open standards. No standard covers what they enforce: 9 different settings file names." width="540"></p>

An 18-second video (4:5, with music) of the answer to question 001, drawn as one instrument from its measurements of the
27 coding agents people use ([section 2.1](../../README.md#21-vendors) and
[section 2.6](../../README.md#26-what-the-open-standards-cover)). The agents sit on a ring and the stage starts empty.
They are scanned one by one on the beat, and as each is, what it shares grows inward and converges on the four open
standards, and what it enforces grows outward to a settings path of its own: 25 paths for the 26 agents that name one,
with no stable standard among them. On the drop the camera cuts in close and every controls bundle lights up, one
each sixteenth note, and stays lit: the half of the layer no open standard covers. The text asks the paper's question
for the first three seconds, states the finding over the scan, and gives the proposed name during the closing wave.
There is nothing else to read; the type is sized for a phone. The colours are the GAL mark's, as light tints, by what
each part of the mark stands for: the model's purple for guidance (text the model reads), the harness's cyan for
controls (values the harness enforces), and the layer's green for the layer's proposed name.

A 16:9 cut (1920 × 1080) is made from the same code for feeds that play landscape video: the stage rendered 10% larger
on the left and the headline in large type on the right.

The music is made from the same data. A clock ticks once for each agent as it is scanned. An organ chord has one voice
per open standard, each as loud as the share of the agents found documenting it so far, so the chord gathers through
the scan, and the Agent Plugins voice, at 11 of 27, stays faint. Each settings path plucks a note of its own, one of the
25 notes of the C major pentatonic scale over five octaves, so no two paths share one. On the drop a kick, a rolling bass and a
clap carry the closing wave, in which every path rings again: 25 different notes, scattered.

## What is data and what is not

| In the video | Source |
|---|---|
| the 27 agents on the ring, their order and names | [`agents-20261210.json`](agents-20261210.json), built by [`prepare.py`](prepare.py) from measurement M5 |
| a bundle to a standard's hub only from the agents that support it (on the standard's own list or described in the agent's documentation); a stub only for the 15 that name an instruction file of their own besides AGENTS.md | measurement M4 (section 2.6) and M5 |
| a bundle out to a settings path only from the agents whose documentation names it; one end point per distinct path, so the two agents that give just the bare name `config.toml` (Grok Build and OpenHands) meet at one point, labelled "config.toml · 2" | measurement M5 |
| nothing an agent sets up shows before its scan: its bundles grow out of the ring as it is scanned, and a settings path's end point and label appear when the first strand to it arrives; the count under each hub counts only the agents scanned so far | the agents file, at render time |
| the question for the first 3 s ("What shapes a coding agent, and what is it called?") | question 001, the paper's title; the text is fixed in [`finish.py`](finish.py) |
| the finding's numbers ("26 of 27 support the same 3 open standards." and "9 different settings file names.") | the agents file, at render time: the agents documented for all three standards the Agentic AI Foundation hosts (AGENTS.md, MCP, Agent Skills), and the different file names among the settings paths |
| the finding's "No standard covers what they enforce:" | section 2.6 ("No open standard defines the settings") and the theorems `standards_define_no_stable_control` and `only_control_is_allowed_tools`: no stable kind of an open standard is a control, and Agent Skills' experimental `allowed-tools` is the only control any of them defines; the text is fixed in [`finish.py`](finish.py) |
| the text from 14.94 s: "We propose: agent configuration = guidance + controls" | the proposal of question 001, [section 3.3](../../README.md#33-answer); the text is fixed in [`finish.py`](finish.py) |
| the music: a clock tick per agent as it is scanned; the organ's four voices, one per open standard on the tones of the chord sounding (AGENTS.md its root, Agent Skills its third, MCP its fifth, Agent Plugins its ninth), each as loud as the share of all 27 agents found documenting it so far; a piano note per agent (its pitch the chord tone numbered by how many of the four standards it documents, an octave up if it names a file of its own); a pluck for each settings path an agent names, each of the 25 paths with a note of its own among the 25 notes of the C major pentatonic scale over five octaves, rung again in the closing wave | [`music.py`](music.py), from the agents file and the scene's timing |
| the number of strands in a bundle, every position, height, depth, curve, thickness, tint and brightness (the controls glow dimly until the closing wave), the ring's wall and the grid beneath it, the packets along the strands, the camera (two shots, cut on the drop), the beat, the timing, the flash, ring and pulse on the drop, and the rest of the music: the tempo, the chords under the organ (C, G, A minor, F), the organ pedal and the low swell that open it, the break and riser before the wave, the kick, bass, clap and hats under it, the lead's closing phrase, the timbres and the hall | illustrative |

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

1. [`prepare.py`](prepare.py) turns the coded measurements into the agents file.
2. [`scene.py`](scene.py) builds the stage in Blender and renders its 540 frames with Cycles on the CPU, 30 frames a
   second. Each frame is rendered at 2160 × 1600 and averaged down to 1080 × 800 in linear light, so the hairlines stay
   fine and steady; that takes about 6 seconds a frame on 16 cores, about 52 minutes in all. An interrupted render
   resumes where it stopped, and a changed scene or agents file starts it afresh.
3. [`music.py`](music.py) synthesizes the music from the agents file and the stage's timing (48 kHz stereo).
4. [`finish.py`](finish.py) puts the stage in the 1080 × 1350 frame, draws the headline and the labels (JetBrains
   Mono, sized for a phone) and the drop's flash, ring and pulse, and encodes H.264 with the music. For the 16:9 cut
   (`--layout landscape`) the stage is rendered at 2376 × 1760 and averaged down to 1188 × 880, and the frame is
   1920 × 1080.

To look at a few frames before a full render (from `research/agent-configuration`):

```bash
SIM=001-what-is-it-called/simulation/layer-lab WORK=/tmp/sim
source $SIM/../tools.sh && setup
# add --supersample 2 for the final look, at four times the time
run_blender -P $SIM/scene.py -- $SIM/agents-20261210.json $WORK --frames 1,241,481
"$VENV/bin/python" $SIM/finish.py $SIM/agents-20261210.json $WORK --frames 1,241,481
# stills in $WORK/review/final-*.png
```

The poster is frame 241 (8 s), scaled down:

```bash
"$VENV/bin/python" -c "from PIL import Image; Image.open('$WORK/review/final-0241.png').resize((720, 900),
Image.LANCZOS).save('$SIM/poster.jpg', quality=86, optimize=True, progressive=True)"
```

## License

Code: [Apache-2.0](../../../LICENSE). Poster frame, rendered video and its music: [CC BY 4.0](../../../LICENSE-TEXT).
