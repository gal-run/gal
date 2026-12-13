# Codebook: which configuration mechanisms an agent documents (M6, question 002)

The unit is one (agent, kind) pair: 27 agents × 19 kinds. The coder reads the snippets that `mechanisms.py` stored
for the pair and, where they do not settle it, searches the same documentation text (kept outside the repository with
`--keep-text`). The question for every pair is the same:

> Does this agent's documentation describe a mechanism of this kind that **a user or an organization writes** (a file,
> a folder, a setting, a definition) and **the agent's harness reads**?

## Codes

| Code | Meaning |
|---|---|
| `yes` | The documentation describes such a mechanism for this agent: where it is written, or how it is defined. |
| `built-in` | The documentation describes the capability, but only as something the agent ships with; nothing in it is written by the user (for example a fixed set of modes, or memory the agent writes itself with no file the user can edit). |
| `no` | Not found in the documentation read that day. Mentions in another sense (React hooks, a browser extension, "the rules of the game") are `no`. |

`yes` also needs three fields: **name**, the agent's own word for the mechanism (steering, rules, custom instructions,
workflows); **where**, the file, folder or settings key (`.kiro/steering/`, `permissions.allow`), or `-` if the page
gives none; and **evidence**, a verbatim stretch of at most 25 words from the documentation, Markdown marks aside.

## The kinds

Grouped by the harness part that consumes them (question 001, P5). A mechanism with two parts is coded under each:
a skill's body is `skill`, its `allowed-tools` field is `tool-selection` as well.

One file kind can serve two kinds by how it is started. A definition that the **user picks** to run the main
conversation (an agent picker or dropdown, a `--agent` flag, an `agent` setting) is `mode`; a definition that the **main
agent can hand work to** is `subagent`. Where the documentation describes both uses of the same file, code both. An agent
definition's own prompt, even one that replaces the default system prompt for that agent, belongs to `subagent` or
`mode`; `system-prompt` is a replacement for, or addition to, the default session's system prompt (a flag, a file, a
setting).

| Kind | Part | Code `yes` when the user can write | Not this kind |
|---|---|---|---|
| instruction-file | T3 | a file of text loaded into every session or every session under a folder (AGENTS.md, CLAUDE.md, copilot-instructions.md, `.goosehints`), or a settings field of free text for the same | a file loaded only on a path match or on request (scoped-rule, skill) |
| scoped-rule | T3 | text loaded only when a condition holds: the files touched match a glob or path (`applyTo`, `globs:`), or a rule set the user switches on | always-on files (instruction-file) |
| skill | T3 | a folder or file the agent loads on demand by its description (SKILL.md or the agent's own format) | a command the user must invoke by name |
| command | T3 | a named prompt the user invokes (`/name`): custom slash commands, prompt files, workflows | built-in commands only (`built-in`) |
| memory | T3 | a store of facts the agent writes and reads across sessions, which the user can read or edit | a chat history; an instruction file the docs call "memory" is instruction-file, and is coded there |
| system-prompt | T3 | a replacement for, or addition to, the harness's own system prompt or output style | an instruction file appended as ordinary context |
| mcp-server | T2 | an MCP server definition (command, URL, environment) | a mention that MCP exists without a way to add one |
| tool-selection | T2 | a list that enables, disables or restricts the agent's tools (`allowed-tools`, `excludeTools`, tool lists in an agent definition) | permission rules that decide whether a call may run (permission) |
| lsp-server | T2 | a language server the agent starts and queries for diagnostics or symbols | the editor's own language features |
| settings-file | T4 | a file of key-value settings the harness reads (settings.json, config.toml, opencode.json) | an instruction file |
| permission | T4 | rules or a mode that decide whether an action runs, asks or is refused (allow, ask, deny lists; approval modes; trusted folders) | a setting with no effect on whether an action runs |
| sandbox | T4 | a confinement of the agent's processes (file system, network) the user can switch or configure | a hosted environment the user cannot configure (`built-in`) |
| hook | T4 | a command or script the harness runs at a defined event (before or after a tool call, at session start) | a webhook or a CI integration outside the agent's loop |
| ignore-file | T4 | a file or setting that hides paths from the agent (`.geminiignore`, `.cursorignore`, content exclusion) | `.gitignore` honoured as such, unless the docs say the agent uses it to hide files |
| managed-policy | T4 | settings an administrator sets that users cannot override (managed settings, enterprise or organization policy) | an account plan or a seat setting with no effect on the agent's behaviour |
| subagent | T1 | a definition of a further agent with its own prompt, tools or model (subagents, custom agents) | the agent's own built-in helpers only (`built-in`) |
| mode | T1 | a user-defined mode, profile or chat mode that changes the agent's prompt, tools or permissions | built-in modes only (`built-in`) |
| model-choice | T1 | a setting or flag that chooses the model or the reasoning effort | a model list with no way to choose |
| plugin | package | a package that installs several of the above as one unit (plugins, extensions, marketplaces) | an editor extension that is the agent itself |

## Output

Coder B answers one line per row, `row<TAB>code`. Coder A's file adds the three fields of a `yes` and a note:
`row<TAB>code<TAB>name<TAB>where<TAB>evidence<TAB>note`.

## Process

1. Coder A codes every pair from the snippets, searching the kept text before coding `no` for a pair with hits.
2. Coder B codes every pair from the same snippets alone, blind to coder A. Agreement is Cohen's kappa on
   `yes` against not `yes`.
3. Disagreements are settled by reading the vendor's page; the settled code and the reason go into the coded file.

## Rules added while settling disagreements (13 December 2026)

Settling the disagreements between the two coders needed five rules the codebook above did not state. They were
written after both coders had finished, and applied to every agent, not only to the rows in dispute:

1. A text file kind that the user can also start by name (a slash command, an `@` mention) is coded `command` as
   well as its own kind, as an agent definition the user picks is coded `mode` as well as `subagent`.
2. A choice of where the agent's commands run (a cloud sandbox, a container or virtual-machine backend) is `sandbox`
   when the user can select or set it; a hosted environment the documentation only mentions is `built-in`.
3. Configuration written as code through the agent's own SDK or plugin interface counts when it changes that agent (a
   system prompt section, a hook, a subagent composition). An SDK for building separate agents gives those agents'
   own prompts, which are agent definitions.
4. A list of paths that makes the agent ask before reading a file is `permission`; `ignore-file` hides the path.
5. A practice the model carries out by following an instruction file (a "memory bank" of files it is told to keep) is
   not `memory`: the harness reads only the instruction file.
