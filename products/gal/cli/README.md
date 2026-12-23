# gal

The command. How to use it: [Start here](../docs/start.md).

## What it reads, writes and sends

- `gal scan` opens the agents' own settings, instruction files and skills, and looks at the names and sizes of the others. It writes nothing and sends nothing.
- `gal lock` writes `.claude/settings.json` and `.codex/config.toml`, and nothing else.
- `gal try` works in a copy under `~/.cache/gal`, which it removes. It starts your agents there. Claude Code talks to a small program on your own computer in place of a model.
- `gal send` sends what `gal scan --json` prints: names and answers.

The walk is bounded: 8 folders deep, 5,000 files, and `node_modules`, `.git`, `dist` and `target` are not entered. When a limit ends it, the report says so.

## Where the answers come from

| Answer | Source |
|---|---|
| whether a file arrives at an agent | [question 004](../../../research/agent-configuration/004-what-is-portable/README.md): the documentation of 27 agents, read on 14 December 2026 |
| what a lock needs in order to hold | [question 007](../../../research/agent-configuration/007-the-foundation/README.md): a rule on the agent's file tools and on every command it starts |
| which file hides another, and where a long one is cut | [question 008](../../../research/agent-configuration/008-behavioral-conformance/README.md): six agents, started and observed |
| the four commands, the two tables, and what a report leaves out | [question 015](../../../research/agent-configuration/015-how-should-a-person-meet-it/) |

`gal scan --studies` prints everything that questions 001 to 012 say about the files in a folder, in the words of the studies, with their limits.

The tables are the studies' own files. They are read when the command is built, and a test checks their sha256.

## Build and test

```
cargo build --release --locked
cargo test --locked
```

The tests use made-up projects and need no agent. `cargo test --locked -- --ignored` also starts the agents on your computer, without a model.
