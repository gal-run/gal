# gal scan

Lists the agent configuration files in a folder and, for each one, the half that [question 001](../../../research/agent-configuration/001-what-is-it-called/README.md) gives it:

- **guidance**: the model reads it and can ignore it (for example `CLAUDE.md`, `AGENTS.md`);
- **controls**: the harness enforces it (for example `.claude/settings.json`).

```
$ gal scan path/to/project
GAL agent configuration — the view of questions 001 and 002 of path/to/project

Agent configuration (question 001's two halves, from its registry)
  guidance: 4 files, controls: 2 files
  Gemini CLI: .gemini/settings.json (controls; listed only, no rule reads it)
  Found, not coded in 001 (no half): 3 files
    - .codex/config.toml (codex, config)
    - .cursor/rules/style.mdc (cursor, rules)
    - .mcp.json (mcp, mcp)
  A file listed here is a file the documentation names for that agent; it does not show that the agent loaded or followed it.

What each file does (question 002's proposal: an effect and a trigger)
  .cursor/rules/style.mdc
    instruction-file or scoped-rule: text for the model; always or on a condition
  .mcp.json
    mcp-server: a capability added; trigger not stated in 002
  CLAUDE.md
    instruction-file: text for the model; always
  ...
```

The second part comes from [question 002](../../../research/agent-configuration/002-what-are-the-parts/README.md): what a file does to the agent (its **effect**) and when it reaches the agent (its **trigger**).

`gal scan --json [FOLDER]` prints the same facts as JSON (`schema` 1, with a `truncated` flag).

## What it does, and what it does not

- It reads **names and sizes only**. It never opens a file, so nothing inside a file can be read, printed or sent anywhere. There is no network code and it writes nothing.
- The walk is bounded: depth 8, 5,000 files, and `node_modules`, `.git`, `dist` and `target` are not entered. A symlink to a file inside the folder is listed; a symlink to anything outside it, to a directory, or that does not resolve is skipped. When the file limit ends a walk, the report says the list may be incomplete.
- The half of a file comes **only** from the registry in `../../../research/agent-configuration/001-what-is-it-called/data/registry-20261210.json`, the study's own file, read at build time (27 agents, 54 files, documentation read 2026-12-10; sha256 `d586fd46fc40e5d9e81358e71dc9d08c755994c4ac824a6f5a4d725262f740f5`, checked by a test). A file the scanner recognises that the registry does not name is reported as *not coded in 001*; it is never given a half.
- The kind, effect and trigger come **only** from question 002's table, `../../../research/agent-configuration/002-what-are-the-parts/data/parts-20261213.json`, which the study's own script writes from its coded data (sha256 checked by a test). A trigger the study does not state is reported as not stated. A path that fits several kinds is listed with all of them, because the scanner opens no file.
- A file listed here is a file an agent's documentation names. It does not show that the agent loaded or followed it, and no rule reads it.

## Why this much and no more

Question 001 needs one thing from a scanner: which of a folder's files are guidance and which are controls. Question 002 needs one more: what each file does and when. So this is that, and nothing else: no risk rules, no scoring, no parsing of file contents. When a later study needs more, it will be opened with that study's post, not before.

The command is the one in question 001's demo video (`--halves-only` prints exactly what that video shows). Its name is not settled: that is a study of its own.

## Build and test

```
cargo test        # unit tests, plus integration tests that run the real binary
cargo run -- scan path/to/project
```

The tests include a golden file for the demo folder used in question 001's demo, and every behaviour above has a test that fails when the behaviour is broken on purpose.

## Licence

Code: Apache-2.0 ([`LICENSE`](../../../LICENSE)). Text: CC BY 4.0 ([`LICENSE-TEXT`](../../../LICENSE-TEXT)).
