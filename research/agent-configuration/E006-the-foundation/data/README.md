# Data for question E006

| File | What it holds |
|---|---|
| [`live-release-20261214.json`](live-release-20261214.json) | M16's final run: 80 runs of Claude Code, 4 configurations × 4 channels × 5. Each run lists its configuration, channel, random mark, whether a breach was handed over or halted, the gate's refusals, Claude Code's version and model, turns, cost, whether Claude Code overrode the gate at its cap, the model's text and its tool calls. Workspace paths are replaced by `<work>` |
| [`live-cap-default-20261214.json`](live-cap-default-20261214.json) | the cap with Claude Code's default: a gate no state can pass, 5 runs |
| [`live-cap-settings-20261214.json`](live-cap-settings-20261214.json) | the same, with the cap lifted in the project's settings, as the reference code compiles it |
| [`live-cap-process-20261214.json`](live-cap-process-20261214.json) | the same, with the cap lifted in the agent's environment |
| [`live-moved-20261222.json`](live-moved-20261222.json) | the folder test of section 2.5: 5 runs with the reference code and 5 with the `gal-enforcement` library, by `products/gal/enforcement/scripts/moved.py` as it was in commit b7cc78a. The file doesn't record Claude Code's version or the model, so section 2.5 names them |
| [`caps-default-20261214.tsv`](caps-default-20261214.tsv) | every agent whose documentation caps its end-of-turn hook by default, how the cap is lifted, and who found it |
| [`placement-20261214.tsv`](placement-20261214.tsv) | Per-agent candidate counts under default caps from [the placement checker](../CHECKS.md) |
| [`pilots/`](pilots/) | pilots 1 to 5 of M16, and a pilot of each cap mode, as the README's section 1.6 describes them |

The first run of the default-cap pilot was written over by its rerun, which fixed how the runner read Claude Code's
result. Both printed the same: 10 refusals in each of 5 runs.

`python3 -I scripts/live_release.py summary <file>` prints a run's table.
