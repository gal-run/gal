# What it can't do

- **"Arrives" isn't "is followed".** An agent can read your advice and do something else. That is true for all guidance.
- **A control isn't a wall.** `gal apply` carries your rules to the agent. A rule about files stops the agent's own tools and commands that name the file. A command can still open a file without naming it, such as a script that the agent wrote. What must never happen needs a sandbox, or a place where the agent can't go.
- **`gal apply` writes for Claude Code and Codex only.** The other agents get `AGENTS.md` and your skills.
- **It doesn't bring tool servers from one agent to the other.**
- **`gal scan` starts nothing.** It knows the agents' documentation of 14 December 2026, and what we saw in Claude Code 2.1.357 and Codex 0.179.0. Agents change every week.
- **It finds a misspelled setting only when the name is close to a documented one.** `codex doctor` finds all of them for Codex.
- **It reads the project, not your own settings.** If you raised Codex's limit for yourself, the scan still says that a long file is cut. It is, for everybody else.
- **It looks at the start of a session, in the project's main folder.** Some agents read more files later, when they work in a subfolder.
- **Tested on Linux (x86_64) and on a Mac with Apple silicon.** Not on Windows.

## Why we built it this way

Each part comes from a study with its own protocol, data and limits. The [main paper](https://github.com/gal-run/gal/blob/main/research/agent-configuration/papers/agent-configuration.md) puts them together.
