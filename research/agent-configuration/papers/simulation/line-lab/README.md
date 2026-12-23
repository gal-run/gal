# Line lab

A 34-second video, with music, of an idea in [the configuration paper](../../agent-configuration.md) and [the one on enforcement](../../enforcement.md): what you write for an AI agent is made of advice and locks, and only the advice
moves easily to another agent.

An agent floats in space. You write a page for it: *Keep answers short. Write tests first. Never open passwords.* The first two lines are advice, and some of the light goes past the
agent. The third is a lock, and the agent's six tries end at it. Then the agent changes: 27 of them appear. The advice reaches 26. The lock closes around 7 of the 26 others. Two
questions are left. Does a line arrive? Does it hold?

The look is the one of [Layer lab](../../../001-what-is-it-called/simulation/layer-lab/) and [Rule lab](../../../003-how-do-the-parts-compose/simulation/rule-lab/).

## What is data and what is not

| In the video | Source |
|---|---|
| the 27 agents, and which of them light up | [question 004's table](../../../004-what-is-portable/data/portability-coded-20261214.tsv), from the makers' own pages on 14 December 2026. [`lines.py`](lines.py) counts them |
| "26 of 27 agents can read it" | agents that read `AGENTS.md`: 21 as written and 5 with limits, which are drawn fainter |
| "7 of 26 others can use them" | agents that run a hook written for Claude Code: 3 as written and 4 with limits |
| "some are advice", "some are locks" | [question 001](../../../001-what-is-it-called/): guidance, which the model reads and can ignore, and controls, which the program around it enforces |
| "It can't get past a good one" | [question 007](../../../007-the-foundation/): a rule in the right places held in every one of its runs; Claude Code's own rule alone did not |
| the three lines on the page, how much light goes past the agent, the six tries, the order of the agents and the times, the shape of the threads, the stars, the camera, the music's key, chords and drums | illustrative |

Three things to know before quoting it:

- **It shows what the makers write, not a test.** Nothing was run for the 27 agents.
- **One page is a simplification.** Most agents keep advice in a text file and locks in a settings file.
- **"Lock" means one kind, a hook.** Two more agents can convert such a hook with an import command. They aren't counted.

## How the picture is made

Every frame is a sum of light. [`film/`](film/) is a small renderer in Rust without other packages: an agent is 2,600 threads and 9,000 points in space, a camera with a lens looks at them,
what isn't in focus becomes a soft disc, and bright places glow. The video has 60 frames a second at 3840 by 2160. Each frame depends on its time alone, so the same second always gives the
same picture. [`words.py`](words.py) turns the words into points.

## How the music is made

[`music.py`](music.py) is the score, and [`orchestra.py`](orchestra.py) plays it with recordings of real instruments: a grand piano, a harp, violins, violas, cellos, a double bass, a glockenspiel and drums. The piece is ours. Some of
its notes are data:

- One note of the piano and the harp for each agent that the advice reaches, at the moment it lights up. It is softer for the five that read it with limits. One agent stays silent.
- One note of the glockenspiel and the piano for each of the seven agents around which the lock closes, and a dull short one for each of the others.
- The drum sounds at each of the six tries.

The recordings are from [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE) and [VCSL](https://github.com/sgossner/VCSL) by Versilian Studios, both CC0. [`samples.tsv`](samples.tsv)
lists the 111 files with their Git hashes, and [`samples.py`](samples.py) downloads and checks them. They aren't stored here.

## Reproduce

```sh
cd research/agent-configuration
python3 papers/simulation/line-lab/lines.py check   # the numbers, against the study's table
papers/simulation/line-lab/render.sh                # writes the videos to ~/.cache/gal-sim-line-lab
```

[`render.sh`](render.sh) lists what it needs. On 16 processor cores it takes about seven minutes, and it needs no graphics card.

The typeface is JetBrains Mono (SIL OFL). The code is Apache-2.0 and this text, the data and the video are CC BY 4.0, as the rest of the repository is.
