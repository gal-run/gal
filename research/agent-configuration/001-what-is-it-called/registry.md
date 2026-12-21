# The registry: 001 as a file a program can read

Question 001 [named the layer](README.md#33-answer) **agent configuration** and split it into two halves: **guidance**, what the
model reads, and **controls**, what the harness enforces. Its measurements M4 and M5 coded, for 27 coding agents, which
instruction and settings files each one's documentation names and which of four open standards it reads. This page is the
same evidence as one file a program can use: [`data/registry-20261210.json`](data/registry-20261210.json), written by
[`scripts/registry.py`](../scripts/registry.py) from the two coded tables and nothing else.

## What is in it

For each agent (27, from `V1` Claude Code to `V27` OpenHands):

| Field | Meaning |
|---|---|
| `files[]` | the instruction file and the settings file the documentation names as the agent's own, each with its `path` as written there, `base` (`home` for a `~/` path, else `project`), `is_dir`, `generic` (a name many tools use, such as `settings.json`), `mentions` (how often the documentation read mentions it) |
| `files[].half` | `guidance` for an instruction file, `controls` for a settings file: 001, section 3.3 |
| `no_file_of_kind` | a kind for which the documentation names no file. This says what was not found on that day, not that the agent has none |
| `standards` | the agent's code for AGENTS.md, Agent Skills, MCP and Agent Plugins: `S` reads it, `P` only when a setting names it, `M` mentioned but not read, `N` not found |

54 files (28 guidance, 26 controls); AGENTS.md is read by 25 agents and, when a setting names it, by one more.

## Use it

```
python3 scripts/registry.py scan path/to/repository            # which of these files are there, and for which agents
python3 scripts/registry.py scan . --home ~ --json             # also the ~/ files; machine-readable
python3 scripts/registry.py check                              # the file still equals what the coded tables give
python3 scripts/registry.py build                              # rewrite it after a new dated coding (pass --date)
python3 scripts/test_registry.py
```

`scan` lists names and sizes. **It never opens a file**, so what a file says cannot steer it, and the test for that makes a
file unreadable and requires it to be found anyway. A file it reports is a file the documentation names for that agent. It
does not show that the agent loaded the file or followed it: 001 measures what documentation says, and
[008](../008-behavioral-conformance/) and [009](../009-configuration-equivalence/) measure what agents did.

## What it does not cover

- The documentation was read on 10 December 2026 and vendors change it monthly; "none" and `N` mean not found that day.
- One instruction file and one settings file per agent, as named. Skills, subagents, commands, hooks and permission files
  are the kinds of [002](../002-what-are-the-parts/); their paths are not in this registry.
- `generic` names (`settings.json`, `config.toml`) are skipped by `scan` unless asked for, because they would match files
  that belong to other tools.
- The registry carries the coding of one coder (an AI assistant) from snippets of the documentation; see the limitations in
  [001](README.md#limitations).

## Why it is here

The registry is the product side of 001: a tool that finds, syncs or checks agent configuration across agents needs to know
which files exist, which half they belong to and which standards the agent reads. It is published here under the same
licences as the study (code Apache-2.0, text CC BY 4.0) so that anyone, GAL Runtime's products included, can use it and
check it against the evidence instead of keeping a private list.
