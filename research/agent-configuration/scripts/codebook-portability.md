# Codebook: what an agent reads that was written for another (M8, question 004)

The unit is one (agent, item) pair: 27 agents × 10 items. The coder reads the windows that `portability.py` stored for
the pair and, where they do not settle it, searches the same documentation text (kept outside the repository with
`--keep-text`). Each row also shows what question 002 coded for the kinds the item concerns, so that an agent without the
mechanism is coded `no-…` rather than `not-documented`. The question for every pair is the same:

> Configuration of this kind was written for another agent, or to an open format. What does this agent's documentation
> say it does with it?

Code what the documentation **says**. An agent's own file, folder or format is `own-format`, never `reads`: portability
is about what one agent takes from another. A file another agent also happens to use (AGENTS.md, `.agents/skills`) is
not anyone's own format; an agent that reads it is coded `reads`.

## Codes

| Item | Parts it concerns (002) | Codes |
|---|---|---|
| agents-md | instruction-file | `reads`: AGENTS.md is read as an instruction file. `reads-with-limits`: read with a stated limit (only as a fallback when the agent's own file is absent, only after a setting is turned on, only at the root). `not-documented`. `no-files`. |
| claude-md | instruction-file | `own-format` (Claude Code). `reads`: CLAUDE.md (or `.claude/rules`) is read as an instruction file. `reads-with-limits`. `imports`: converted or copied by a documented import step. `not-documented`. `no-files`. |
| other-instruction-files | instruction-file | Another agent's instruction file besides AGENTS.md and CLAUDE.md (`.cursorrules`, `.cursor/rules`, GEMINI.md, `.github/copilot-instructions.md`, `.windsurfrules`, `.clinerules`, CONVENTIONS.md). `reads`, `reads-with-limits`, `imports` (detail: which files). `not-documented`. `no-files`. An agent's own file is not counted here. |
| skill-format | skill | `reads`: skills are SKILL.md folders in the Agent Skills format (name and description in front matter). `reads-with-limits`: the format with stated differences (fields ignored or added, a different loading rule). `not-documented`: skills exist, the format is the agent's own or not stated. `no-skills`. |
| foreign-skill-paths | skill | `own-format`: only the agent's own skill folder is documented. `reads`: skills are also loaded from another agent's or a shared folder (`.claude/skills`, `.agents/skills`, `.codex/skills`). `reads-with-limits`. `imports`. `not-documented`. `no-skills`. |
| mcp-config | mcp-server | `same-shape`: MCP servers are configured as a JSON `mcpServers` object (name → command, args, env or url), the shape Claude Desktop introduced. `other-shape`: the agent's own shape (TOML tables, `context_servers`, `extensions`, a list). `imports`: another agent's MCP configuration is read or imported (detail: whose). `not-documented`. `no-mcp`. |
| plugin-format | plugin | `own-format` (Claude Code). `reads`: Claude Code or Agent Plugins plugins (`.claude-plugin/plugin.json`, marketplaces) are installed as written. `reads-with-limits`: installed with stated limits (some components only). `imports`. `not-documented`. `no-plugins`. |
| hook-format | hook | `own-format` (Claude Code). `reads`: hooks written for Claude Code (its events and JSON input and output) run as written, or Claude Code's hook settings are read. `reads-with-limits`. `imports`. `not-documented`: hooks exist, in the agent's own format. `no-hooks`. |
| command-agent-files | command, subagent | Another agent's command or subagent files (`.claude/commands`, `.claude/agents`, `.github/prompts`, `.cursor/commands`). `own-format`: only the agent's own folders are documented. `reads`, `reads-with-limits`, `imports`. `not-documented`. `no-definitions`. |
| import-tool | settings-file | `imports`: the documentation describes an import or migration of another agent's configuration (a command, a setup step, an automatic first-run import; detail: from which agents, which parts). `not-documented`. `no-settings`. |

`no-…` is for an agent that question 002 coded `no` (or only `built-in`) for every kind the item concerns.

## Fields

Coder B answers one line per row, `row<TAB>code`. Coder A's file adds three fields: **detail**, what is read and from
where, in the documentation's words where short (`.cursorrules, .windsurfrules; fallback`), or `-`; **evidence**, a
verbatim stretch of at most 25 words from the documentation, Markdown marks aside, for every code but `not-documented`
and `no-…`; and a **note**: `row<TAB>code<TAB>detail<TAB>evidence<TAB>note`.

## Process

1. Coder A codes every pair from the windows, searching the kept text before coding `not-documented`.
2. Coder B codes every pair from the same windows alone, blind to coder A. Agreement is Cohen's kappa on the codes, and
   on documented (any code but `not-documented` and `no-…`) against not.
3. Disagreements are settled by reading the vendor's text; the settled code and the reason go into the coded file.
