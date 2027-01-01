# gal

The command. How to use it: [Start here](../docs/start.md).

## What it reads, writes and sends

- `gal scan` opens the agents' own settings, instruction files and skills, and looks at the names and sizes of the others. It writes nothing and sends nothing.
- `gal send` sends what `gal scan --json` prints: names and answers.
- [`gal eval`](../docs/eval.md) previews selected paths. With explicit consent it sends the rule and selected before and after text to one account and keeps an advisory result in private state. `gal review` reads an existing record locally.

The walk is bounded: 8 folders deep, 5,000 files, and `node_modules`, `.git`, `dist` and `target` are not entered. When a limit ends it, the report says so.

## Where the answers come from

| Answer | Source |
|---|---|
| whether a file arrives at an agent | [question 004](../../../research/agent-configuration/004-what-is-portable/README.md): the documentation of 27 agents, read on 14 December 2026 |
| which file hides another, and where a long one is cut | [question 008](../../../research/agent-configuration/008-behavioral-conformance/README.md): six agents, started and observed. [Question 014](../../../research/agent-configuration/014-how-does-it-reach-everyone/README.md): two agents on the files of 782 public projects |
| the commands, the table, and what a report leaves out | [question 015](../../../research/agent-configuration/015-how-should-a-person-meet-it/) |

`gal scan --studies` prints everything that questions 001 to 012 say about the files in a folder, in the words of the studies, with their limits.

The tables are the studies' own files. They are read when the command is built, and a test checks their sha256.

## Build and test

```
cargo build --release --locked
cargo test --locked
```

The tests use made-up projects and need no agent. `cargo test --locked -- --ignored` also starts the agents on your computer, without a model.
