# gal scan

Lists the agent configuration files in a folder and, for each one, the half that [question 001](../../../research/agent-configuration/001-what-is-it-called/README.md) gives it:

- **guidance**: the model reads it and can ignore it (for example `CLAUDE.md`, `AGENTS.md`);
- **controls**: the harness enforces it (for example `.claude/settings.json`).

```
$ gal scan path/to/project
GAL agent configuration of path/to/project

Files: 9. Guidance: 4, controls: 2, not sorted by the study: 3

Which files reach an agent started here? (six agents that the study ran; Claude Code wasn't one)
  AGENTS.md          5 of 6
  CLAUDE.md          1 of 6
  Gemini CLI 0.73.0  only if its settings name AGENTS.md; by default it read none of these files

How many other agents use them as they are? (their documentation)
  AGENTS.md              26 of 26 (5 with a limit)
  CLAUDE.md              15 of 25 (8 with a limit)
  another agent's rules  8 of 26 (5 with a limit)
  tool servers           9 of 26 (9 once the entry is copied)
  hooks for Claude Code  7 of 24 (4 with a limit)

Does a deny hold when someone adds an allow? (as each one documents it)
  Claude Code   the strictest wins, so a deny holds
  OpenAI Codex  the strictest wins, so a deny holds
  Gemini CLI    their order decides, so an added rule can undo a deny

Does a rule about a file hold when a shell command opens it? (as each one documents it)
  Claude Code   some commands only
  OpenAI Codex  some commands only
  Gemini CLI    not found in the documentation read

Every file, its limits and its standards: gal scan --all
```

That is the short report. `--all` prints the full one, with every file, every limit and the standards:

```
$ gal scan path/to/project --all
GAL agent configuration — the view of questions 001 to 006 and 008 to 012 of path/to/project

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

Does a deny hold when someone else adds a rule? (question 003: what the documentation says; nothing was run)
  Claude Code: .claude/settings.json
    an allow and a deny rule both match: the strictest wins, so a deny holds (deny, then ask, then allow)
    a list is set at several scopes: the lists are combined, so a deny in one stays
    several hooks match one event: all run and any block wins, so a block holds (run in parallel; most restrictive permission result applies)
  Gemini CLI: .gemini/settings.json
    an allow and a deny rule both match: their order decides, so an added rule can undo a deny (highest-priority matching rule; tiers admin > user > workspace/extension > default)
    ...

What does another agent do with these files? (question 004: what the documentation says; nothing was run)
  AGENTS.md
    of the 26 agents that have such files: read as written by 21, with a limit by 5
  CLAUDE.md or .claude/rules: CLAUDE.md
    of the 25 other agents that have such files: read as written by 7, with a limit by 8, imported or converted by 4, not mentioned by 6
  another agent's rule file: .cursor/rules/style.mdc, .github/copilot-instructions.md, GEMINI.md
    of the 26 agents that have such files: read as written by 3, with a limit by 5, imported or converted by 4, not mentioned by 14
  tool servers written for another agent: .mcp.json
    of the 26 agents that have such files: the same shape in 9, another shape in 3, imported or converted by 13, not mentioned by 1
  ...
```

In the full report, the second part comes from [question 002](../../../research/agent-configuration/002-what-are-the-parts/README.md): what a file does to the agent (its **effect**) and when it reaches the agent (its **trigger**).

The third comes from [question 003](../../../research/agent-configuration/003-how-do-the-parts-compose/README.md): for each agent whose settings, permission or hook file is in the folder, whether a deny survives a rule that someone else adds. It is what the agent's documentation says. Nothing was run, and the scanner does not look for a rule in your files.

The fourth comes from [question 004](../../../research/agent-configuration/004-what-is-portable/README.md): what other agents do with the files here. For one agent, ask for it by id or by name:

```
$ gal scan path/to/project --for "GitHub Copilot"
```

An answer is about a family of files, such as another agent's rule file, and agents differ in which of them they read. So with `--all`, the answer for one agent carries the study's list of which files, and under which limit.

The full report also says, for each agent whose rules are here, whether a rule about a file holds when a shell command opens the file ([question 006](../../../research/agent-configuration/006-what-must-a-standard-guarantee/README.md)), and for each kind of file, which published specification defines it and how many agents support that ([question 005](../../../research/agent-configuration/005-who-standardizes-what/README.md)).

For `AGENTS.md`, `AGENTS.override.md` and `CLAUDE.md`, the full report says which of them reach six clients when they are started in each folder ([question 008](../../../research/agent-configuration/008-behavioral-conformance/README.md)), where a client's limit cuts the text, which file is hidden behind another, and which one Codex followed when two disagreed ([question 010](../../../research/agent-configuration/010-configuration-effectiveness/README.md)). Question 008 started and observed those six clients. Claude Code was not one of them.

`gal scan --json [FOLDER]` prints the same facts as JSON (`schema` 1, with a `truncated` flag).

## What it does, and what it does not

- It reads **names and sizes only**. It never opens a file, so nothing inside a file can be read, printed or sent anywhere. There is no network code and it writes nothing.
- The walk is bounded: depth 8, 5,000 files, and `node_modules`, `.git`, `dist` and `target` are not entered. A symlink to a file inside the folder is listed; a symlink to anything outside it, to a directory, or that does not resolve is skipped. When the file limit ends a walk, the report says the list may be incomplete.
- The half of a file comes **only** from the registry in `../../../research/agent-configuration/001-what-is-it-called/data/registry-20261210.json`, the study's own file, read at build time (27 agents, 54 files, documentation read 2026-12-10; sha256 `d586fd46fc40e5d9e81358e71dc9d08c755994c4ac824a6f5a4d725262f740f5`, checked by a test). A file the scanner recognises that the registry does not name is reported as *not coded in 001*; it is never given a half.
- The kind, effect and trigger come **only** from question 002's table, `../../../research/agent-configuration/002-what-are-the-parts/data/parts-20261213.json`, which the study's own script writes from its coded data (sha256 checked by a test). A trigger the study does not state is reported as not stated. A path that fits several kinds is listed with all of them, because the scanner opens no file.
- How an agent combines rules comes **only** from question 003's table, `../../../research/agent-configuration/003-how-do-the-parts-compose/data/compose-20261214.json`, written and checked the same way. What the documentation does not say is reported as not found, never guessed. A rule that the documentation states for one part only says so: Devin Desktop's deny is stated against the default allow, not against an explicit one.
- Which files reach a client comes **only** from the rules in `../../../research/agent-configuration/008-behavioral-conformance/data/loading-20261215.json`, written by `scripts/loading.py`. One rule per client gives every observation of the study, and a test here checks all 6,144 of them again.
- How far a rule reaches, and which specification defines a kind, come **only** from the tables of questions 006 and 005, `../../../research/agent-configuration/006-what-must-a-standard-guarantee/data/reach-20261214.json` and `../../../research/agent-configuration/005-who-standardizes-what/data/standard-table-20261214.json`, written and checked the same way.
- What an agent does with another agent's files comes **only** from question 004's table, `../../../research/agent-configuration/004-what-is-portable/data/portable-20261214.json`, written and checked the same way. The scanner opens no file, so `.claude/settings.json` is listed for its hooks whether or not it holds one.
- A file listed here is a file an agent's documentation names. It does not show that the agent loaded or followed it, and no rule reads it.

## Why this much and no more

Question 001 needs one thing from a scanner: which of a folder's files are guidance and which are controls. Question 002 needs one more: what each file does and when. Questions 003 to 006 and 008 add what becomes of a file when other rules, another agent or a shell command meet it, and which standard it follows. So this is that, and nothing else: no risk rules, no scoring, no parsing of file contents. When a later study needs more, it will be opened with that study's post, not before.

The command is the one in question 001's demo video (`--halves-only` prints exactly what that video shows). Its name is not settled: that is a study of its own. What the short report leaves out is our choice too: no study asked how much a report should print.

## Build and test

```
cargo test        # unit tests, plus integration tests that run the real binary
cargo run -- scan path/to/project
```

The tests include a golden file for the demo folder used in question 001's demo, and every behaviour above has a test that fails when the behaviour is broken on purpose.

## Licence

Code: Apache-2.0 ([`LICENSE`](../../../LICENSE)). Text: CC BY 4.0 ([`LICENSE-TEXT`](../../../LICENSE-TEXT)).
