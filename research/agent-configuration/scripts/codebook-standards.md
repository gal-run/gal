# Codebook: what each candidate standard defines (M10, question 005)

The unit is one (candidate, item) pair: 17 candidate standards × 23 items. The items are question 002's 19 kinds of
configuration mechanism and four requirements that question 004 found a control needs in order to move between agents
with its effect. The coder reads the windows that `standards.py` stored for the pair from the candidate's normative text
and, where they do not settle it, searches the same text (kept outside the repository with `--keep-text`). The question
for every pair is the same:

> Does this specification define this item, leave it explicitly to the implementations, or say nothing about it?

Code what the **normative text** says: the specification, its schema and its own reference pages, read at the pinned
commit. A blog post, a roadmap or an SDK is not the specification. A draft is coded like a release; its status is
recorded once per candidate, not per item.

## Codes

- `defines`: the text defines the item, as a format (a file, its location or its fields), as protocol messages, or as
  behaviour that implementations must follow. Defining part of it counts; the detail field says which part (for MCP
  servers: "the server protocol, not the configuration that lists servers").
- `leaves-open`: the text says the item is left to the client, host, runtime or implementation, is client-specific, or is
  out of the specification's scope.
- `not-documented`: neither; the text does not define the item and does not say it leaves it open. A passing mention is
  `not-documented`.
- `no-text`: the specification's text could not be read.

## Items

The 19 kinds have question 002's meaning: `instruction-file`, `scoped-rule`, `skill`, `command`, `memory`,
`system-prompt` (text for the model); `mcp-server`, `tool-selection`, `lsp-server` (tools); `settings-file`,
`permission`, `sandbox`, `hook`, `ignore-file`, `managed-policy` (controls); `subagent`, `mode`, `model-choice` (the loop);
`plugin` (packaging). A kind is defined when the specification defines items of that kind for an agent, whatever it
calls them: a standard's "policy" that allows or denies tool calls is `permission`; its "interceptor" is `hook`.

The four requirements:

| Item | `defines` when the text fixes |
|---|---|
| `event-set` | a set of named points in the agent's run at which a control or hook is called (before a tool call, after a model call, at session start) |
| `action-vocabulary` | the names or a normalized shape for the actions a control matches (tool kinds, action and resource types), so that a rule written once matches the same actions in every implementation |
| `decision-protocol` | the form of a decision a control returns, or a host asks for and receives (allow, deny, ask, modify), and what the implementation must do with it |
| `combination-law` | how decisions or values from several sources combine (precedence, the strictest wins, order, merging) |

## Fields

Coder B answers one line per row, `item<TAB>code`. Coder A's file adds three fields: **detail**, what is defined, in the
specification's words where short, or `-`; **evidence**, a verbatim stretch of at most 25 words from the specification,
Markdown marks aside, for `defines` and `leaves-open`; and a **note**: `row<TAB>code<TAB>detail<TAB>evidence<TAB>note`.

## Process

1. Coder A codes every pair from the windows, searching the kept text before coding `not-documented`.
2. Coder B codes every pair from the same windows alone, blind to coder A. Agreement is Cohen's kappa on the codes, and
   on addressed (`defines` or `leaves-open`) against not.
3. Disagreements are settled by reading the specification; the settled code and the reason go into the coded file.
