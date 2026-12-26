# GAL

GAL stands for *governing agentic layer*. It is one file for what your agents should know and what they may do. You write it once, and [`gal apply`](apply.md) gives it to Claude Code, Codex, Gemini CLI, Antigravity CLI and OpenCode.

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
on = { effect = "write", target = "src/*", text = '\bvar\b' }
decide = "deny"
say = "Use const, never var."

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
| `decide = "deny"` | refuses it. `"ask"` asks a person first, and `"allow"` lets it through [for a time](#who-decided-and-until-when) |
| `replace = ["find", "with"]` | changes the text that is about to be written or run |
| `perform = "NAME"` | starts a program of yours |
| `set = { effort = "high" }` | sets the model or its effort |

## An action

`{ effect = "read", target = "docs/*" }`. Both parts can be left out.

- **`effect`** is `read`, `write`, `run` or [`finish`](#check-the-work-at-the-end). `connect` is a web address, also in a command such as `curl`. Claude Code also shows `search`, `load` (a skill), and the tools of a server by their own name, such as `mcp__shop__read`. `mcp__shop` means all tools of this server.
- **`target`** is a file as seen from the project's folder, a command, or a host such as `example.org`. `*` stands for any text, also across folders. So `*/.env` is each `.env` in a folder, and leaves out the one in the project's own folder.
  A command can hold something that nobody knows before it runs, such as `$F`. If it could then be what the rule is about, it is refused, and the agent hears what to write out. Where the agent's own settings hold the rule, `gal` [lets it go on](apply.md#however-a-command-is-written). So begin with the name of the command: `git push*` leaves `ls "$F"` alone, and `*--force*` stops it.
- **`text`**, in `on`, looks into what is about to be written, or into the command. It is a [regular expression](https://docs.rs/regex/latest/regex/#syntax). In single quotes, a backslash stays as it is.
- **A request of yours** is the action `prompt`, and `result` looks for words in it. See [below](#told-with-your-request).
- **`by = "sub"`** is an action of a helper that the agent started. A rule without `by` is about the agent and its helpers.
- **`result = "failed"`**, in `after` and `just`, looks for this text in what came back. It can be a [regular expression](https://docs.rs/regex/latest/regex/#syntax).

## Say what you want instead

A control can have `say` beside `decide`. Then the agent hears what is wrong and what is wanted, and `gal` adds that the rest is right:

```
This is against the rules of this project (.agents/rules.gal):
Use const, never var.
Change only this. Nothing else in it is against a rule.
```

This matters more than it seems. We gave Claude Code up to five decisions that nobody had written down. After a bare "no" it got 7 of 40 right and gave up on the others. With `say` it got 40 of 40, mostly at the second try. [The study](https://github.com/gal-run/gal/blob/main/research/agent-configuration/031-an-agent-made-of-queries/).

## Told with your request

A line in the instruction file goes to the model with everything, always. A line can also come with the request that it is about:

```toml
[[guidance]]
just = { effect = "prompt", result = "(?i)release|publish" }
say = "Releases follow docs/release.md."

[[control]]
after = { effect = "prompt", result = "(?i)production" }
on = { effect = "run", target = "make deploy*" }
decide = "ask"
```

The first line reaches the model with your request, before it answers. The control holds from the first request about production until the session ends. For a rule that looks at requests, a request is a step: `just` holds until the model acts or you ask again, `after` for the rest of the session. All other rules don't see your requests, and mean what they meant without them.

Claude Code, Codex, Gemini CLI and Antigravity CLI tell `gal` what you ask for. OpenCode doesn't, and `gal apply` says so. `gal` keeps the words of a request only when a rule looks into them, and only in the list of that session on your computer. When a control looks at requests, a request that `gal` can't see is refused, as actions are. When only texts do, nothing holds up a request. `gal try --past` replays what your agents did and not what you asked for.

## Check the work at the end

There are many ways to write a file. An agent can use its own tool, a script, or a program that you have never heard of, and a rule about `write` sees only some of them. But there is one moment at which the agent says that it is done. `finish` is about that moment:

```toml
[[control]]
on = { effect = "finish", target = "src/*", text = 'DO-NOT-SHIP' }
decide = "deny"
say = "Take it out."

[[control]]
on = { effect = "finish" }
decide = { program = "tests" }
```

- **With a `target`**, the rule looks at the files as they are now, whatever wrote them. In a project with git, these are the files that git would take. What `.gitignore` names is left out. With a `text`, a file larger than 16 MB is refused, because it isn't read. So name the folders that you mean, and not all of them.
- **Without one**, it looks at the agent's last answer, or a program of yours decides. The program's last line has to be `allow`. The agent reads what the program wrote, so let your tests speak: `npm test 2>&1 && echo allow`. It has nine minutes.
- **The agent can't finish until the rule holds.** It hears what is wrong and goes on working. `gal` never gives way, because a guard that gives way after some tries holds nothing. If the agent can't repair it, stop it yourself. For an agent that works alone, set a limit on its turns or its money.

In [our test](https://github.com/gal-run/gal/blob/main/research/agent-configuration/E006-the-foundation/README.md), Claude Code worked under a rule that no file may hold a certain word. Without a check, it handed the word over in 20 of 20 runs. With a check on its file tool alone, it did in 15. With one at the end that never gives way, it did in none.

Claude Code, Codex, Gemini CLI and Antigravity CLI have such a moment, the last one [ten times a request](apply.md#what-doesnt-arrive). OpenCode doesn't, and `gal apply` tells you.

## When no pattern can say it

Some things that you want no program can see: whether a text is easy to read, whether a comment says why. Then let another agent look:

```toml
[[control]]
on = { effect = "finish", target = "docs/*" }
decide = { judge = "Somebody who has never programmed can understand it." }
```

Write a sentence that is true of good work. Claude Code or Codex, whichever you work with, looks at the work with your own sign-in, and without tools. At the end it sees only the files that are new or changed since the session began, all of them at once, also if your agent has committed them. If the sentence isn't true, your agent hears where and why, and goes on.

- **It can only refuse.** Its yes is no permission, and every other rule still counts. When it can't be asked, or the work is longer than 100,000 letters, that is a refusal too.
- **The same work gets the same answer**, so an agent can't ask again until it hears yes.
- **It can miss something.** The agent that is judged writes what the judge reads. So where a pattern or a program can say it, use that: it is faster, it costs nothing, and nobody can talk it round.
- **It takes some seconds and costs a little each time.** Prefer `finish` to `write`, where it would look at each single change. And where a command such as `cp` writes a file, it sees only the command, while at the end it sees the file.

## Who decided, and until when

A rule that refuses, asks or allows is somebody's decision. Write down whose it is, and when it ends:

```toml
[[control]]
on = { effect = "run", target = "npm publish*" }
decide = "allow"
owner = "Dana"
until = "2027-03-01"
```

- **`from`** is the first day on which the rule counts, for example `from = "2027-02-01"`. Until then it stops nothing, and [`gal try --past`](try.md#what-a-rule-would-have-stopped) shows what it would stop. So your team can see a new rule coming, and nobody has to remember to switch it on. Without `from`, it counts at once.
- **`until`** is a day, in quotes. The decision counts until the end of that day in Greenwich. After it, the agent asks a person, until somebody decides again. An agent that can't ask, and a check at the end, refuse instead. A refusal that is over asks too, at the latest from your next `gal apply` on.
- **`owner`** is a name. `gal send` shows it to your team, so take one that they know.
- **`allow` needs both.** Without an owner and a date, `gal apply` leaves a permission out and tells you.
- A refusal without them counts as before. Your team's page shows that it has no owner.
- **`ref`** is the number of the decision in [your risk register](register.md), if it comes from there: `ref = "R-12"`. It changes nothing about the rule. It lets your register ask whether the decision holds.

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
- To hand a session to another agent with what it did, `gal export > session.gal` writes the rules and the steps of the last session here into one file (`gal export SESSION` another one). Put it as `.agents/rules.gal` of the other project, or on the other computer, and run `gal apply` there. Every new session starts with these steps until you take the `[[query]]` parts out again. Don't commit the file while they are in it.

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

For what only one group should know, there is `say = { memory = "ADDRESS" }`, with a [repository of its own](remember.md).

## Your own programs

A program is a file in `.agents/programs/` that can be started. Its name has only letters, digits, `-` and `_`.

- After `perform`, it gets the file that was written as its argument.
- In `program = "…"`, `say`, `replace` or `decide`, it gets what happened so far as JSON, and what is about to happen with its text, and prints its answer. It has 10 seconds.

To see whether a program that decides at the end does its job, [`gal try --programs`](try.md#a-rule-that-your-program-decides) runs it on one case that it has to refuse and one that it has to let through.

If it isn't there, fails or takes too long, a control refuses.
