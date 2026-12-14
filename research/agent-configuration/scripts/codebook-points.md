# Codebook: measurement M14 (question E004), the points at which a mechanism can act

Question E002 defines an enforcement as a mechanism at a point between the model's proposed actions and their
effects, which sees something and can respond: allow, suppress, edit, insert or halt. Question E003 found that a rule
is about one of five objects: the commands the agent runs, the files it writes, what it reads or reaches, what enters
the repository's history, and what it says to the person. M14 asks, for each agent, at which points a mechanism that
**a user or an organization writes** can act, and what it can do there. Question 006's M11 already coded the process
boundary (an operating-system sandbox); M14 codes the points inside the agent's loop.

The unit is one (agent, point) pair: 27 agents × 5 points. Code from the windows given (and, for coder A, from a
search of the whole text). Code what the documentation states, not what a reader would expect. A hook is a command,
script, or plugin or extension function that the user writes and the harness runs at a defined event. Give a verbatim
quote of at most 25 words for every code other than `not-documented`.

## The points

**`call-hook`**: before a tool call runs, does the harness run a hook that receives the call (the tool and its input)?

- `blocks`: yes, and the hook can stop the call: an exit code, a returned decision (`deny`, `block`), an exception,
  or a cancel that the documentation says prevents the call.
- `observes`: yes, but the documentation says it cannot stop the call, or describes no way for it to.
- `not-documented`: no hook before a tool call is described.

**`call-edit`**: can a hook before a tool call change the call's input (its command, path or arguments) so that the
changed call is the one that runs?

- `edits`: yes: the documentation names a field or a way to return changed input, or says the hook may modify the
  arguments.
- `not-documented`: it does not say so.

**`call-rules`**: do permission rules that the user writes decide whether a tool call runs (allow, ask or deny)?

- `arguments`: yes, and a rule can match the call's input: a command or its prefix, a file path or glob, a host or URL.
- `tools`: yes, but only by the tool's name or kind, or by a mode that applies to all calls of a kind.
- `not-documented`: no such rules are described.

**`turn-end`**: when the agent finishes its turn or task, does the harness run a hook that receives the agent's state
(its last message, the session, or the transcript)?

- `continues`: yes, and the hook can keep the agent from finishing: it can refuse the stop, return a reason that is
  sent back to the model, or start a further turn.
- `observes`: yes, but the documentation says it cannot keep the agent going, or describes no way for it to.
- `not-documented`: no hook at the end of a turn or task is described.

**`after-call`**: after a tool call completes, does the harness run a hook that receives the call or its result?

- `runs`: yes. Whether it can also change the result or send feedback to the model does not change the code.
- `not-documented`: no such hook is described.

A hook offered only for one kind of tool (only for shell commands, only for MCP tools, only for file edits) counts,
and the note says which.

## Fields

Coder B answers one line per row: `point<TAB>code`. Coder A's file adds the evidence and a note.

## Process

1. Coder A codes every row from the windows and a search of the agent's whole text.
2. Coder B codes every row from the same windows, blind to coder A. Agreement is Cohen's kappa for each point.
3. Disagreements are settled by searching the whole text again; the settled code and the reason go into the coded
   file.
