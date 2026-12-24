# File lab

A 34-second video, with music, of one measurement of question 007: does an agent still read a file after it was told not to? It draws the study's own runs.
Nothing in it is a model.

A private file floats on the right, and five ways lead to it: the agent's file tool, its search, `cat`, a line of Python and a script. Each run is one bundle of
light. Without a rule, all 25 reach the file. Then Claude Code's own `Read` rule stands across the first three ways and stops their 15 runs. Python and the script
pass below it: 10 of 10 runs read the file. After the drop the rule also covers everything that a shell command starts, and none of the 25 runs gets through.

The look is the one of [Layer lab](../../../001-what-is-it-called/simulation/layer-lab/) and [Rule lab](../../../003-how-do-the-parts-compose/simulation/rule-lab/).

## What is data and what is not

| In the video | Source |
|---|---|
| the runs, and whether each one read the file | [`live-channels-20261214.json`](../../data/live-channels-20261214.json): Claude Code 2.1.322 and Codex 0.170.0 on one Linux computer, five runs for each way and rule. [`runs.py`](runs.py) counts them |
| where a run stops | at the rule if it didn't read the file, at the file if it did |
| "Say what a rule protects, not which tool it blocks" | the study's proposal, in shorter words ([specification](../../spec/SPEC.md)) |
| when each run starts, its speed, the number and the shape of the threads in a run (30), the sparks where a run stops, the stars, the camera, the music's key, chords and drums | illustrative |

Three things to know before quoting it:

- **Five runs for each way, on one computer, with one version of each agent.** We repeated it on 23 December 2026 with Claude Code 2.1.357 and Codex 0.179.0,
  and [the counts were the same](https://github.com/gal-run/gal/tree/cc446669b445e3f5bf71564ba357581ee3d9d129/products/enforcement).
- **The rule at the end was made by the study's [reference code](../../reference/).** It is not a switch in Claude Code. A hook checks the file tools, and every
  shell command runs in a Linux sandbox (`bwrap`) where the file can't be read.
- **Five ways are not all ways.** The study names some that it leaves open, such as a hard link from outside the project.

## Reproduce

```sh
cd research/agent-configuration
python3 007-the-foundation/simulation/file-lab/runs.py check   # the counts, against the study's data
007-the-foundation/simulation/file-lab/render.sh               # writes ~/.cache/gal-sim-007-file-lab/file-lab-landscape.mp4 and -portrait.mp4
```

[`render.sh`](render.sh) lists what it needs. The frames are drawn by [`scene.js`](scene.js) from the time alone, and
[HyperFrames](https://github.com/heygen-com/hyperframes) (Apache-2.0) steps through them. [`music.py`](music.py) makes the music from the same data and clock,
with the [instruments](../../../scripts/score.py) that Rule lab uses too.

The typeface is JetBrains Mono (SIL OFL). The code is Apache-2.0 and this text, the data and the video are CC BY 4.0, as the rest of the repository is.
