# Simulations of question 001

Short videos rendered from question 001's data, one folder each, each reproducible with one command.

| Video | What it shows | Folder |
|---|---|---|
| Layer lab (18 s, 4:5 and a 16:9 cut, with music) | measurements M2, M4 and M5 and the formal model as one instrument: the 27 agents on a ring, the guidance they share converging on the four open standards, the controls each enforces scattering to 25 settings paths; the music is made from the same data | [`layer-lab/`](layer-lab/) |
| 27 agents, one layer (49 s, 16:9) | measurements M4 and M5: the files people write for the 27 coding agents, the two halves they fall into, what the open standards cover, and the one layer they make | [`one-layer/`](one-layer/) |
| One phrase, four meanings (26 s) | measurement M2: the 329 uses of "agent configuration" and five phrases like it in arXiv abstracts, gathering into the four senses the two coders found | [`four-meanings/`](four-meanings/) |

## Tools

[`tools.sh`](tools.sh) installs what the videos need in user space, pinned and checked before use: Blender 5.3.0
against its published SHA-256, and numpy, Pillow and imageio-ffmpeg against the SHA-256 hashes in
[`requirements.txt`](requirements.txt). Blender runs without the user's preferences, add-ons or startup file, and never
runs scripts embedded in `.blend` files. The videos that are edited use MLT, the engine Kdenlive edits with, unpacked
from KDE's Kdenlive 26.08.3 AppImage after checking its published SHA-256, without running anything in it. Layer lab's panels are set in JetBrains Mono (SIL OFL), which its `render.sh` checks for.

## License

Code: [Apache-2.0](../../LICENSE). Data files, poster frames and rendered videos: [CC BY 4.0](../../LICENSE-TEXT).
