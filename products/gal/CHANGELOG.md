# Changelog

What changed in [GAL](README.md), newest first, in the [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) layout. Versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html): the command, the service and the web app share one number, and the tag is `v` plus that number. Before 1.0.0, a minor version may change a command, its JSON or an endpoint; the entry says so.

## [0.3.0](https://github.com/gal-run/gal/releases/tag/v0.3.0) - 2026-12-23

What [question 003](../../research/agent-configuration/003-how-do-the-parts-compose/README.md) changed in the product. The study asks what happens when several parts of agent configuration apply at once. It finds two laws. Under a join, an added item can only make the outcome stricter, so a control holds. Under a rank or an order, an added item can undo it.

What [question 004](../../research/agent-configuration/004-what-is-portable/README.md) changed: the study asks what each agent does with files written for another. What the model reads moves almost everywhere. What the harness runs mostly does not, and where a hook moves, the rule that made its block hold can stay behind.

What [question 005](../../research/agent-configuration/005-who-standardizes-what/README.md) and [question 006](../../research/agent-configuration/006-what-must-a-standard-guarantee/README.md) changed: what the model reads has standards that nearly every agent supports, and the rules of a control have proposals only. A rule about a file holds only where the harness asks before every action that opens the file, and a shell command is the usual way around it.

What [question 008](../../research/agent-configuration/008-behavioral-conformance/README.md) and three studies of the same observations changed: an instruction file in the folder may never reach the agent. Two clients given the same files often read different ones: in 1,352 of 3,840 cases they read the same ([009](../../research/agent-configuration/009-configuration-equivalence/README.md)), a chain of short files can be longer than a client reads ([011](../../research/agent-configuration/011-configuration-evolution/README.md)), and a file that a client skips today is read again once the file that hides it is deleted ([012](../../research/agent-configuration/012-minimal-configuration/README.md)).

What [question 010](../../research/agent-configuration/010-configuration-effectiveness/README.md) changed: when two instruction files disagreed, the one client it measured followed the one closer to the work every time.

What [question 007](../../research/agent-configuration/007-the-foundation/README.md) changed: a rule about a file needs two places, the agent's file tools and everything a shell command starts.

### Added

- **Command line**: for each agent whose settings, permission or hook file is in the folder, `gal scan` says whether its documentation lets a deny hold when someone else adds a rule. `--json` carries the same under `combinations`.
- **Command line**: for each file another agent might read, `gal scan` says how many agents read it as written, read it with a limit, convert it or do not mention it. `--for AGENT` says what one agent does, and with `--all` the study's own list of which files and which limit. `--json` carries the same under `portability`.
- **Command line**: for each agent whose rules are in the folder, whether a rule about a file also holds when a shell command opens the file; and for each kind of file, which published specification defines it and how many agents support that. `--json` carries the same under `reach` and `standards`.
- **Command line**: which instruction files reach six clients from each folder, and which clients see the same; where a client's limit cuts a chain of files; and which file is hidden, by what, and from whom. `--json` carries the same under `loading`.
- **Command line**: where Codex reads more than one of those files, which one it followed when two disagreed.
- **Enforcement library**: one rule for a file or folder nobody may read, or nobody may change (`deny-access`). It is written into Claude Code's own rules and sandbox, or into a permission profile for Codex. The study's test was run again with it: nothing was read, through five ways in Claude Code and three in Codex. A file that git already has is refused, because git would still print it. Its [README](enforcement/README.md) says what it changes for shell commands and what it doesn't cover.
- **Registry service**: `/v1/compose` serves the study's table: eight questions, the ways of combining found for each, and the answers of 27 agents. Each agent of `/v1/agents` carries its `rules`, and `rules_not_documented`.
- **Registry service**: `/v1/portable` serves the study's table: ten items, the project paths that hold each, and the answers of 27 agents. Each agent of `/v1/agents` carries its `takes`.
- **Registry service**: `/v1/standards` serves 17 specifications and what each defines, and `/v1/reach` how far a rule reaches in 27 agents. Each agent carries its `reach`, and each section of `/v1/configurations/sample` its `standards`.
- **Registry service**: `/v1/loading` serves question 008's rule for six clients, and each of those agents carries its `loads`. The Agents screen says it in words.
- **Registry service**: `/v1/followed` serves question 010's counts, and the one agent it measured carries them as `followed`. The Agents screen says them in words.
- **Web app**: the Agents screen says, for each agent, which rule decides when an allow and a deny both match. Each agent opens to what happens when several items apply, to how far a rule about a file reaches, and to what it does with files written for another agent. The Configurations screen says which standard defines each part.

### Changed

- **Command line**: `gal scan` now prints a short report, with one short answer to each question. `--all` prints the full one, which is what 0.2.0 printed and the sections above. `--json` always carries everything.
- **Web app**: an agent's file paths moved from its closed row into the table inside.

### Known limits

- This is what each agent's documentation said on 14 December 2026. Nothing was run: an agent can document one rule and follow another.
- 48 of the 216 answers were not found in the documentation. The product says so and does not guess.
- Seven rules are stated for one part only: VS Code's and Amp's rule for allow against deny covers MCP servers only. The full report and the screen say so beside the rule, and the short report does for allow against deny.
- The laws are the study's own construction. Two coders agreed moderately on whether a rule is documented (Cohen's kappa 0.589).
- `gal scan` opens no file, so it does not know whether you have a rule to undo, or whether a settings file holds a hook.
- A specification often defines a part of a kind only, so the full report and the web app always say which part. Of the 11 agents counted for Agent Plugins, 2 are on the standard's own list and not in their own documentation.
- The six clients are one version each, observed on 15 December 2026 on Linux with folders two levels deep. Claude Code was not one of them. The command applies the same rule to deeper folders, which the study did not observe.
- The command takes the scanned folder as the project's root, and looks only at `AGENTS.md`, `AGENTS.override.md` and `CLAUDE.md`. It doesn't open them, so it cannot see an empty line or an import.
- Question 009 also looked for new file names that make two clients agree. The command does not suggest them.
- Question 010 measured one version of Codex with one model and one kind of convention. The closer file was also the later one in the request, so it can't tell which of the two decided.
- The enforcement library is not a `gal` command yet. A rule about access was tested for reading only, on Linux.
- "Some commands" does not say which: for that, read the agent's documentation. Nothing was run.
- What the short report leaves out is an assumption: no study asked how much a report should print.
- The name and the form of `--for AGENT` are an assumption: no study chose them yet, as none chose the command's own name.
- An answer from question 004 is about a family of files, such as "another agent's rule file". Agents differ in which of them they read, so with `--all` the answer for one agent lists them. Two coders agreed on 206 of the 270 answers (Cohen's kappa 0.695).

## [0.2.0](https://github.com/gal-run/gal/releases/tag/v0.2.0) - 2026-12-22

What [question 002](../../research/agent-configuration/002-what-are-the-parts/README.md) changed in the product. The study proposes that every part of agent configuration has an **effect** (what it does to the agent) and a **trigger** (when it reaches the agent).

### Added

- **Command line**: `gal scan` now also says, for each file the study's table names, what kind it is, its effect and its trigger. `--json` carries the same under `parts`. `--halves-only` prints what 0.1.0 printed.
- **Registry service**: `/v1/parts` serves the study's table: 19 kinds, and the 77 project paths that the documentation of 26 agents names. Each section of `/v1/configurations/sample` carries its `effects` and `trigger`. Each agent of `/v1/agents` carries its `parts`: the kinds its documentation describes, under the agent's own names.
- **Web app**: the Configurations screen shows the effect and the trigger beside each part. The Agents screen opens each agent to its parts: its own name for each, what the part does and when it reaches the agent.

### Known limits

- Effects and triggers are a proposal that one coder applied. The study asks for an independent coding of them, and there is none yet.
- An effect and a trigger belong to the kind. They were not checked agent by agent, and some agents start the same file in more than one way.
- For 9 of the 19 kinds the study states no trigger. The product says so and does not guess.
- A path can fit several kinds. The scanner opens no file, so it lists every kind the path can be.

## [0.1.0](https://github.com/gal-run/gal/releases/tag/v0.1.0) - 2026-12-22

The first release: what [question 001](../../research/agent-configuration/001-what-is-it-called/README.md) changed in the product.

### Added

- **Command line** (Rust): `gal scan [FOLDER]` lists the agent configuration files in a folder and says how many are guidance and how many are controls; `--json` prints the same facts as JSON. A file the study did not code gets no half.
- **Registry service** (Go): `/v1/agents` serves the study's 27 agents, and `/v1/configurations/sample` a sample configuration grouped into the two halves. Subagents belong to neither half, so they stand apart.
- **Web app** (Next.js): the Configurations and Agents screens, reading from the service.
- `make run` starts the service and the web app on your machine; `make test` tests all three parts.

### Known limits

- Source only: there are no built downloads. Tested on Linux x86_64 only.
- The configuration on screen is sample data, there are no accounts and no database, and it is not deployed anywhere.
- *Agent configuration* and the command's name are proposals, and either may change.
