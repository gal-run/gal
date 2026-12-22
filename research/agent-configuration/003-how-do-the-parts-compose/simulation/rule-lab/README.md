# Rule lab

A 34-second video, with music, of the answer to question 003: does a deny still hold when someone else adds a rule? Unlike the videos of questions
[001](../../../001-what-is-it-called/simulation/) and 002, which draw measurements, this one runs a model. A small program applies the two rules that the
study found in the documentation ([section 2](../../README.md)) to the same command, and the video draws what comes out.

One command stands in the middle, and 27 agents around it. A deny blocks the command: a gate across each agent's line. Then ten rules arrive, one a second,
and each of them allows the same command. In the 12 agents whose documentation says that the strictest rule wins, the gate stays shut. In the five where an
order decides, the fourth rule lands nearer the deciding end than the deny, and the command runs. After the drop the same thing happens 10,000 times, a dot
for each run: under the strictest rule all 10,000 denies hold after ten added rules, under an order 890 do.

**No agent was run.** The video shows what follows from the rules that the documentation describes.

## What is data and what is not

| In the video | Source |
|---|---|
| which agents go by the strictest rule (12), by an order (5), do not say (7) or have no such rules (3) | [`compose-20261214.json`](../../data/compose-20261214.json), from the study's coded file |
| whether the command is blocked after each added rule | [`simulate.py`](simulate.py): `denyWins` and `firstMatch` as [`Composition.lean`](../../formal/Composition.lean) defines them |
| the counts in the 10,000 runs | the same program. A deny holds under an order with chance 1 in n + 1 after n added rules, and `simulate.py` stops if its counts are not close to that |
| where a rule sits on an agent's line | its random place in the list, measured from the end that decides: the first match, the last match or the highest priority |
| "a control holds if the strictest rule wins, or if nothing ranks above it" | the study's proposal, [section 3.3](../../README.md), in shorter words |
| the ring, its tilt, the stars, the order of the dots, the music | illustrative |

Three things to know before quoting it:

- **All agents get the same eleven rules**, so any difference on screen comes from the documented rule and says nothing else about an agent. The run on
  screen is the first of the 10,000 in which the fourth rule undoes the deny. It was chosen so that the change can be seen; the share is counted over all runs.
- **Rules are added at random places, and every one allows the command.** Real rules are not. An order is safe for whoever holds its deciding end. The
  numbers show what an order allows, not how often it happens.
- **Three of the 17 agents state their rule for one part only**: VS Code and Amp for MCP servers, and Devin Desktop against the default allow.

## Reproduce

```sh
cd research/agent-configuration
python3 003-how-do-the-parts-compose/simulation/rule-lab/simulate.py check   # the runs, against the study's table and the exact chance
003-how-do-the-parts-compose/simulation/rule-lab/render.sh                   # writes ~/.cache/gal-sim-003-rule-lab/rule-lab-landscape.mp4 and -portrait.mp4
```

[`render.sh`](render.sh) lists what it needs. The frames are drawn by [`scene.js`](scene.js) from the time alone, and
[HyperFrames](https://github.com/heygen-com/hyperframes) (Apache-2.0) steps through them.

Music: 'Resonance' by Scott Buckley, released under CC-BY 4.0, www.scottbuckley.com.au. The track is not in this repository. Download it there and pass it as
`MUSIC=resonance.mp3`; without it the video is silent.

The typeface is JetBrains Mono (SIL OFL). The code is Apache-2.0 and this text, the data and the video are CC BY 4.0, as the rest of the repository is.
