# What it can't do

- **"Arrives" isn't "is followed".** An agent can read your advice and do something else. `gal` doesn't say whether a rule holds.
- **`gal scan` starts nothing.** It knows the agents' documentation of 14 December 2026, and what we saw in Claude Code 2.1.357 and Codex 0.179.0. Agents change every week.
- **It misses a misspelled setting.** `codex doctor` finds those for Codex.
- **It reads the project, not your own settings.** If you raised Codex's limit for yourself, the scan still says that a long file is cut. It is, for everybody else.
- **It looks at the start of a session, in the project's main folder.** Some agents read more files later, when they work in a subfolder.
- **Tested on Linux (x86_64) and on a Mac with Apple silicon.** Not on Windows.

## Why we built it this way

Each part comes from a study with its own protocol, data and limits. The [main paper](https://github.com/gal-run/gal/blob/main/research/agent-configuration/papers/agent-configuration.md) puts them together.
