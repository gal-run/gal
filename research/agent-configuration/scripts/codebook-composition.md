# Codebook: how an agent's configuration composes (M7, question 003)

The unit is one (agent, dimension) pair: 27 agents × 8 dimensions. The coder reads the windows that `composition.py`
stored for the pair and, where they do not settle it, searches the same documentation text (kept outside the repository
with `--keep-text`). Each row also shows what question 002 coded for the kinds it concerns, so that an agent without the
mechanism is coded `no-…` rather than `not-documented`. The question for every pair is the same:

> When several parts of this kind apply at the same time, what does this agent's documentation say the harness does
> with them?

Code what the documentation **says**, not what the harness may do. A rule the documentation states only for one scope
pair (user over project) still counts; a rule given only as an example of a third-party tool does not.

## Codes

| Dimension | Parts it concerns (002) | Codes |
|---|---|---|
| instruction-load | instruction-file, scoped-rule | `concatenated`: all applicable files are given to the model together (combined, appended, merged into one context). `one-wins`: only one of them is used (the nearest, the first found, or one scope replaces another). `not-documented`. `no-files`. |
| instruction-conflict | instruction-file, scoped-rule | `model-settles`: the documentation says the harness does not resolve conflicting text, the model may follow either. `position`: text placed later or closer in the prompt takes precedence because of where it sits. `stated-precedence`: one source is said to take precedence over another on conflict, with no mechanism given. `not-documented`. `no-files`. |
| settings-precedence | settings-file | `ordered`: an order of three or more scopes is given; the highest scope that sets a key wins. `partial`: one scope is said to override another (two scopes), no fuller order. `one-scope`: one settings location only. `not-documented`. `no-settings`. |
| list-merge | settings-file, permission, tool-selection, mcp-server | `merged`: a list set at several scopes (permission rules, tools, MCP servers) is combined across them. `replaced`: the higher scope's list replaces the lower one. `not-documented`. `no-settings`. |
| permission-conflict | permission | `deny-wins`: a deny (or block) rule beats allow and ask whatever its scope or position. `ordered-match`: rules are checked in an order and the first (or last) match decides. `most-specific`: the most specific rule decides. `scope-wins`: the rule from the higher scope decides. `not-documented`. `no-rules`: the agent documents approval modes or prompts but no allow/deny rule lists. |
| managed-precedence | managed-policy | `absolute`: settings an administrator sets override user and project settings, which cannot override them. `with-exceptions`: they override, with exceptions the documentation states (a stricter lower value honoured, keys a user may still set). `not-documented`: managed settings exist, their precedence is not stated. `no-managed`. |
| hook-combination | hook | `all-run-any-blocks`: every hook matching an event runs, and any one that blocks blocks the action. `all-run`: every matching hook runs; how their results combine is not stated. `chain`: hooks run in an order and a block or a failure stops the rest. `not-documented`. `no-hooks`. |
| name-collision | skill, command, subagent, mcp-server, plugin | `scope-precedence`: when two definitions at different scopes share a name, one scope's wins (detail: which). `namespaced`: both are kept under distinct names (`plugin:name`, a prefix). `error-or-both`: both are shown, or the harness reports an error. `not-documented`. `no-definitions`. |

`no-…` is for an agent that question 002 coded `no` (or only `built-in`) for every kind the dimension concerns.

## Fields

Coder B answers one line per row, `row<TAB>code`. Coder A's file adds three fields: **detail**, the order of scopes or
the scope that wins, in the documentation's words where short (`managed > CLI > local > project > user`), or `-`;
**evidence**, a verbatim stretch of at most 25 words from the documentation, Markdown marks aside, for every code but
`not-documented` and `no-…`; and a **note**: `row<TAB>code<TAB>detail<TAB>evidence<TAB>note`.

## Process

1. Coder A codes every pair from the windows, searching the kept text before coding `not-documented`.
2. Coder B codes every pair from the same windows alone, blind to coder A. Agreement is Cohen's kappa on the codes, and
   on documented (any code but `not-documented` and `no-…`) against not.
3. Disagreements are settled by reading the vendor's text; the settled code and the reason go into the coded file.
