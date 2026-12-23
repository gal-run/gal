# Bit lab

A film of 60 seconds about study 020's equation, **P = 2^(-m)**.

You know what you want. The agent sees 1,024 ways to do it. Each fact that arrives halves them, and after ten facts one is left. Then three facts are lost on the way. Eight ways are left, and the
agent has to guess. It is right once in eight, however clever it is.

## What is data and what is drawn

| In the film | Where it comes from |
|---|---|
| 1,024 points, halved by each fact, eight left when three are missing | the equation: 2^10 and 2^3 |
| 738 projects, 179 of them red | counted, [study 014](../../014-how-does-it-reach-everyone/data/arrives-20261223.json) |
| which projects are red, which facts are lost, which guess is the right one | drawn by lot or chosen, and without meaning |
| the ball, the stars, the colours | illustration |

The music follows the same rule. Ten strings hold ten notes, and each fact that arrives takes one away until a single note is left. The second time three facts are lost, so three notes stay and the chord
doesn't resolve.

## Make it

`./render.sh [FOLDER]` writes the film in 3840 x 2160, 1920 x 1080 and 1080 x 1350. It needs Rust, ffmpeg, and Python 3 with numpy and Pillow. The first run downloads 307 MB of recordings of real
instruments. Two parts are shared with [Line lab](../../papers/simulation/line-lab/): the renderer (`film/src/light.rs`) and the orchestra (`orchestra.py`). Its README names the recordings and their licences.
