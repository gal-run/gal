# gal scan

Shows what you wrote for your agents, whether it arrives and whether it holds.

```
gal scan                      this folder
gal scan path/to/project      another one
gal scan --for "Gemini CLI"   add an agent that you may move to
gal scan --all                every file and everything to fix
gal scan --check              for a pipeline: exit code 1 when there is something to fix
gal scan --json               for a program
```

## What the answers mean

| Answer | Does it arrive? | Does it hold? |
|---|---|---|
| **yes** | the agent reads this file | the settings close it to the agent's tools and to every command |
| **partly** | it reads it with a limit, or some of the files | there is a rule, and a way around it |
| **no** | it doesn't read it | there is no lock |
| **not known** | the agent's documentation doesn't say | `gal` doesn't read this agent's settings yet |

`--all` says why an answer is *partly*. A limit that you can't change, such as one that the agent's maker set, isn't counted among the things to fix.

The answers come from your files and from each agent's documentation. For Claude Code and Codex we also started both agents and corrected what the documentation leaves out. To see it happen on your computer, use [gal try](try.md).

## Which agents are yours

Those that have files in the project, those that are installed on your computer, and those you name with `--for`. It knows 27 agents.

## What it looks for

- A settings file that can't be read. Then nothing in it counts, and most agents say little about it.
- A skill without a name or a description, which an agent can't choose.
- A file that another file pulls in, and a program that a hook starts, when they aren't there.
- Instructions that one of your agents never gets.
- A `CLAUDE.md` in a folder above your project. Claude Code then doesn't read your `AGENTS.md`, and doesn't tell you.
- A file that is too long for an agent, and a file that hides another one.
- A rule on a file that a script gets past, and a file with keys that has no lock.

## In a pipeline

```
gal scan --check
```

A pipeline has no agents installed. Name them, so that the answer is the same everywhere: `gal scan --check --for claude --for codex`.
