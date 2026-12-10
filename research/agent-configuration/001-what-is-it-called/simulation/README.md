# Simulations of question 001

Short videos rendered from question 001's data, one folder each, each reproducible with one command.

| Video | What it shows | Folder |
|---|---|---|
| One phrase, four meanings (26 s) | measurement M2: the 329 uses of "agent configuration" and five phrases like it in arXiv abstracts, gathering into the four senses the two coders found | [`four-meanings/`](four-meanings/) |

## Tools

[`tools.sh`](tools.sh) installs what the videos need in user space, pinned and checked before use: Blender 5.3.0
against its published SHA-256, and numpy, Pillow and imageio-ffmpeg against the SHA-256 hashes in
[`requirements.txt`](requirements.txt). Blender runs without the user's preferences, add-ons or startup file, and never
runs scripts embedded in `.blend` files.

## License

Code: [Apache-2.0](../../LICENSE). Data files, poster frames and rendered videos: [CC BY 4.0](../../LICENSE-TEXT).
