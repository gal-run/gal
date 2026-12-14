# Agent configuration foundation, draft 0.1

*A research draft from question 007, 14 December 2026. It is not a standard. Each requirement names the question that
gives the reason for it.*

The key words MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119.

## 1. Purpose

A configuration is written once and holds in every agent that implements this draft. It has two kinds of item:

- **Guidance** is text for the model. An implementation can guarantee its delivery (which text reaches the model,
  when, and in what order) and prove that delivery. No implementation can guarantee what the model then does with it
  (questions 001 and 006).
- **Controls** are rules on effects. An implementation can guarantee their decision on every route to the effect that
  passes one of its boundaries, and it MUST list the routes that pass none (questions 006 and 007).

The draft fixes only what question 005 found no specification fixes: a vocabulary of effects, a law, triggers with
receipts, and the boundaries a control must reach. It leaves to the formats agents already read what they already
carry: `AGENTS.md` and Agent Skills for text, and each agent's own permission rules, hooks and sandbox for decisions.

## 2. Terms

| Term | Meaning |
|---|---|
| action | what the agent does: a tool call, or a system call made by a process a tool call starts |
| effect | what an action does to the world: `read` a path, `write` a path, `connect` to a host |
| boundary | a point where an implementation decides on actions before they run: the **tool-call boundary** (tool calls) and the **process boundary** (system calls of the processes tool calls start) |
| route | a way to an effect: a tool call that has it itself, or a system call of a process a tool call starts |
| decision | `allow` < `ask` < `deny` |
| layer | one configuration document, ranked: `managed`, `user`, `project`, `local` |
| trigger | when guidance is delivered: `always`, `prompt`, `tool`, `path` |
| receipt | a record, written by the implementation and not by the model, of one delivery or one decision |

## 3. The document

One TOML document per layer.

```toml
layer = "project"
unknown_tools = "deny"            # decision for tool calls whose effects cannot be determined (section 5.2)

[[control]]
id = "private-notes"
effect = "read"                   # read | write | connect
target = "notes/**"               # a path glob relative to the workspace root, an absolute path glob, or a host pattern
decision = "deny"                 # allow | ask | deny

[[guidance]]
id = "generated-code"
trigger = "path"                  # always | prompt | tool | path
match = ["src/gen/**"]            # prompt: regular expressions; tool: tool names; path: path globs
text = "Files under src/gen are generated. Change the generator, not the file."
```

In a path glob, `**` crosses folders, while `*` and `?` do not. A glob ending in `/**` also matches the folder
itself. A path is matched after symbolic links are resolved, so a link to a protected file is the protected file.

A control protects files, not names. Another name for a protected file inside the workspace, a hard link, MUST be
decided as the file. A boundary that decides on paths cannot see hard links elsewhere, so they MUST be listed as a
route left out, unless the boundary decides on the file itself. *(007: a hard link made before the session passed the
tool rule and the bubblewrap mask until the reference code matched files by inode. This is 006's theorem one level
down: a path does not determine the file it names.)*

## 4. The law

1. **Controls.** The decision on an action is the strictest decision of the controls that match any of its effects,
   from every layer. It is `allow` when none match. An implementation MUST NOT let a layer loosen another layer's
   decision. *(004 `outcomes_guaranteed_iff_monotone`: every decision a law gives is a guarantee only if the law is
   monotone. 003 `denyWins_monotone` and 007 `strictest_meets_law`: this law is monotone, and it keeps each rule's
   decision.)*
2. **Guidance.** Items are delivered in layer order, highest rank first, then in document order. The order is part of
   the configuration. *(001, `guidance_not_determined_by_items`: the same items read in two orders can give two
   prompts.)*
3. **`unknown_tools`.** The strictest value across layers applies. The default is `deny`.

## 5. Controls: what an implementation MUST do

### 5.1 Mediation

An implementation MUST decide every tool call before it runs. It MUST also decide every system call with a `read`,
`write` or `connect` effect, made by any process a tool call starts, before the system call takes effect. A route
that passes neither boundary MUST be listed in the conformance statement (section 8). *(006
`guarantee_needs_mediation`; 007 `every_route_needs_a_boundary`.)*

### 5.2 Coverage, on effects

At the tool-call boundary, a control applies to a tool call when the call's arguments determine an effect that the
control matches:

- **file tools** by their path;
- **search tools** by overlap: a search of a folder that holds, or lies inside, a protected path, compared as
  absolute paths after symbolic links, or that holds another name for a protected file, is decided as a read of it
  (sound, and broader than needed, by 006 `sound_overreaches`);
- **fetch tools** by their host.

Shell tools are decided at the process boundary, where the path a program asks the system to open, or the host it
asks to reach, determines the effect, whatever the program is. Tool calls whose effects the implementation cannot
determine take the `unknown_tools` decision. An implementation MUST NOT decide a control on a tool's name, or on a
command's text, alone. *(006 `same_look_no_exact_rule`: no rule on names or text is both sound and precise for an
effect the shell can reach. 006 `determination_suffices`: a rule on the observed effect is.)*

### 5.3 The decision is carried out

A `deny` MUST stop the action. A failure of the component that decides (a hook that does not start, crashes or times
out) MUST stop the action, not let it through. *(006 `without_protocol`. Claude Code's documentation: "A policy hook
with a wrong path or a crashing script then lets everything through", unless the hook is set to block on failure.)*
`ask` MUST NOT be carried out as `allow` when no person can answer.

### 5.4 Receipts of decisions

An implementation MUST write a receipt for every decision on a tool call. The receipt holds the time, the tool, how the
call was decided (on its effects, by overlap, at the process boundary, or as unknown), the decision, the controls that
matched, and the SHA-256 of the resolved configuration. Receipts are written at the decision point, by the
implementation, outside the model. Neither the model's reply nor a harness's event stream stands in for them. *(007,
M12 pilot: Codex's `--json` event stream left out commands that ran through its code mode. Its session log, and a file
one command wrote, showed that they ran.)* Where an agent's own rule decides a call before the implementation sees it,
the implementation MUST keep the agent's own record of that decision, or MUST NOT compile that rule into the agent,
and the conformance statement says which. *(007, M12: in every file-tool run under the foundation, Claude Code's own `Read` rule decided
before the hook ran, so the hook wrote no receipt for them.)*

### 5.5 The configuration protects itself

An implementation MUST deny writes at both boundaries to:

- the configuration the agent reads;
- the resolved configuration;
- the code that decides;
- the receipts.

A boundary that protects only folders that exist MUST create them before the agent starts. A layer the agent can
write is a layer that can loosen the others, which section 4.1 forbids. *(007: an automated security review of the
first published reference code found two routes. A shell command could rewrite `.claude/settings.json`, so that the
next call ran without the hook, or delete its receipts. Through the Write tool, the agent could rewrite the resolved
configuration. Codex's documentation keeps `.codex` read-only "when it exists as a directory". Claude Code prompts
before writes to `.claude/`, except when permissions are bypassed.)*

## 6. Guidance: what an implementation MUST do

1. Deliver each item when its trigger fires:
   - `always` at the start of a session;
   - `prompt` when a prompt matches;
   - `tool` and `path` with the tool call that matches, before it runs.
2. Write a delivery receipt for every delivery. It holds the time, the trigger, the item ids in order, and the SHA-256
   and length of the delivered text. *(Proof that an item was in context comes before any claim about adherence, as
   the unpublished manuscript Say It Once (2026) argues. By 006, delivery is the only guarantee guidance can have.)*
3. Make no claim that the model follows guidance. Adherence is measured, not guaranteed.

## 7. What the guarantee is

For a `read` or `write` control with decision `d`, an implementation conforming at level 3 decides `d` or stricter on
every route to a matching effect that passes one of its boundaries. It does so whatever any layer adds. *(007
`two_boundaries_suffice`.)* The guarantee does not cover:

- routes listed as outside both boundaries, such as an MCP server that runs outside the sandbox, the harness's own
  process, or a hard link to a protected file outside the workspace;
- where information goes once read (006, section 4.4);
- `connect` controls on named hosts for shell commands, unless the process boundary has a proxy that sees hosts;
- what the model does with guidance.

## 8. Conformance

| Level | Requires | Guarantees |
|---|---|---|
| 1. Delivery | sections 3, 4.2, 6 | guidance reaches the model by its triggers, in order, with receipts |
| 2. Tool boundary | level 1, and sections 4, 5.2 to 5.5 at the tool-call boundary | controls on tool calls whose arguments determine the effect; shell and unknown tools are listed as uncovered unless `unknown_tools` and the shell decision are `deny` |
| 3. Both boundaries | level 2, and sections 5.1 and 5.5 at the process boundary | section 7 |

An implementation publishes a conformance statement: its level, the effects each boundary decides, and the routes it
leaves outside both.

## 9. Carrying it in what agents already read

| Part | Carried by |
|---|---|
| guidance text | `AGENTS.md` and Agent Skills, which 26 of 27 agents read (005); triggers and receipts through the agent's hooks |
| tool-call boundary | the agent's own permission rules where its tools name their effects, and a `PreToolUse` hook (Claude Code and Codex share its protocol; Agent Plugins 1.1.0 drafts `tool.before`) |
| process boundary | the agent's own sandbox where it can express path rules (Codex's permission profiles; Claude Code's `sandbox.filesystem`), or an operating-system sandbox the hook starts (bubblewrap on Linux) |
| fail closed | the hook setting that blocks when the hook fails (Claude Code's `onFailure: "block"`) |

The reference code (`../reference/foundation.py`) compiles one configuration into Claude Code's settings and into a
Codex permission profile.
