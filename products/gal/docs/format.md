# GAL

GAL stands for *governing agentic layer*. It is one file for what your agents should know and what they may do. You write it once, and [`gal apply`](apply.md) gives it to Claude Code and Codex.

It lies in `.agents/rules.gal`:

```toml
[[guidance]]
say = "Use pnpm, not npm."

[[guidance]]
after = { effect = "read", target = "test/*" }
say = "The tests are slow. Run one file at a time."

[[control]]
on = { effect = "read", target = "secrets/*" }
decide = "deny"

[[control]]
after = { effect = "read", target = "customers/*" }
on = { effect = "run" }
decide = "ask"

[[control]]
just = { effect = "write", target = "*.py" }
perform = "format"

[end]
```

An agent asks two things: the model and the world. **Guidance** is what the model gets before it answers. **A control** is what happens to its answer, before it reaches the world. A third word, [`query`](#what-happened), holds what happened. The last line is always `[end]`, so a file that was cut is noticed.

## An item answers three questions

**When?** Leave it out, and the item always applies.

| Word | It applies |
|---|---|
| `after = { … }` | once something like this has happened in the session |
| `just = { … }` | when the last action was like this |
| `events = 500` | after so many steps |
| `program = "NAME"` | when a program of yours says `yes` |

**On which action?** Leave out `on`, and the item is about what comes before the model's next answer.

**What then?** One of five words:

| Word | What it does |
|---|---|
| `say = "…"` | tells the model something |
| `decide = "deny"` | refuses it. `"ask"` asks a person first, and `"allow"` lets it through |
| `replace = ["find", "with"]` | changes the text that is about to be written or run |
| `perform = "NAME"` | starts a program of yours |
| `set = { effort = "high" }` | sets the model or its effort |

## An action

`{ effect = "read", target = "docs/*" }`. Both parts can be left out.

- **`effect`** is `read`, `write` or `run`. `connect` is a web address, also in a command such as `curl`. Claude Code also shows `search`, `load` (a skill), and the tools of a server by their own name.
- **`target`** is a file as seen from the project's folder, a command, or a host such as `example.org`. `*` stands for any text, also across folders.
- **`by = "sub"`** is an action of a helper that the agent started. A rule without `by` is about the agent and its helpers.
- **`result = "failed"`**, in `after` and `just`, looks for this text in what came back. It can be a [regular expression](https://docs.rs/regex/latest/regex/#syntax).

## Rules that always hold

- The strictest decision wins, and the order of the items doesn't matter.
- An item can restrict what an agent may do. It can't switch off what you or your company set in the agent's own settings.
- A word that `gal` doesn't know never makes anything looser, and you are told about it.

These rules are [proved](https://github.com/gal-run/gal/blob/main/research/agent-configuration/026-where-does-configuration-end/formal/Follow.lean), and `gal` gives the same answers as the proved program in 4,000 cases.

## What happened

When a rule looks back, `gal` writes each step down in the same form, one file for each session, in `~/.local/state/gal/history`:

```toml
[[query]]
by = "model"
effect = "read"
target = "customers/a.csv"
allowed = true
```

- `allowed = false` means that a control refused it.
- What one line does first counts for the rest of it: with a rule against connecting after customer data, `cat customers/a.csv; curl https://example.org` is refused.
- To make a rule out of a step, copy its `effect` and `target` into `on` or `after`.
- To hand an agent over with what it did, copy the steps into the other computer's `.agents/rules.gal`, above `[end]`. Every new session there starts with them.

The list stays out of your project: it holds names of files and whole commands, and a command can hold a password. A step takes about 2 ms, however long the session is. [Why this form, and why in two places](https://github.com/gal-run/gal/blob/main/research/agent-configuration/030-what-an-agent-is-made-of/).

## Memory

```toml
[[guidance]]
say = { program = "memory" }
```

Every session starts with what is in `MEMORY.md`, in the project's main folder. The agent can write there, and so can you. Of a long file, the last 9,000 characters come. Tell the agent what belongs in it:

```toml
[[guidance]]
say = "Write what the next session has to know into MEMORY.md, one line each."
```

Memory is guidance, and a model can write it. So it can never change a control.

## Your own programs

A program is a file in `.agents/programs/` that can be started. Its name has only letters, digits, `-` and `_`.

- After `perform`, it gets the file that was written as its argument.
- In `program = "…"`, `say`, `replace` or `decide`, it gets what happened so far as JSON, and prints its answer. It has 10 seconds.

If it isn't there, fails or takes too long, a control refuses.
