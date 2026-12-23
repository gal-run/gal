# What it can't do

- **It locks two agents.** `gal lock` and `gal try` work with Claude Code and Codex. For the other 25, `gal scan` tells you what arrives and says *not known* about locks.
- **"Arrives" isn't "is followed".** An agent can read your advice and do something else. That is why there are locks.
- **`gal scan` starts nothing.** It knows the agents' documentation of 14 December 2026, and what we saw in Claude Code 2.1.357 and Codex 0.179.0. Agents change every week. `gal try` tests the version that you have.
- **A lock keeps an agent out of a file.** It doesn't keep out a person, a program that you start yourself, or a copy of the file somewhere else.
- **A rule on a command's words can be walked around.** The same thing can be written in another way. Lock the file or the key that the command needs.
- **Whoever manages your computer can set your rules aside.** One managed setting of Claude Code makes it ignore the rules of every project. The sandbox still keeps commands out, and the agent's own file tool gets in. `gal lock` and `gal scan` say so when they find that setting on the computer. `gal try` also sees it when a server sends it.
- **An agent in its maker's cloud doesn't see what lies only on your computer.** A lock is a file in the project, so commit it. We haven't tested whether it holds there.
- **Tested on Linux (x86_64) and on a Mac with Apple silicon.** Not on Windows.

## Why we built it this way

Each part comes from a study with its own protocol, data and limits. The [main paper](https://github.com/gal-run/gal/blob/main/research/agent-configuration/papers/configuration.md) puts them together.
