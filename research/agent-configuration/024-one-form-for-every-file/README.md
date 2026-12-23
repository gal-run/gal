# 024. Can one form replace every kind of configuration file?

*Answered 23 December 2026. The rules and expectations were written down before any field was classified: [PROTOCOL.md](PROTOCOL.md). Check everything with [check.sh](check.sh).*

## In short

**Yes.** Claude Code documents 407 file types and fields. 221 of them change what the agent does, and one form with **three parts and five words** covers all 221. The other 186 say which files count, how the program itself runs, or what a person sees.

Our first version failed on 43 of the 221, for only three reasons. The repair needed one word less than before.

It works today in part. The guidance half runs unchanged in both Claude Code and Codex. Read rules can be translated for Claude Code. No agent reads the whole form yet.

## The form

An **item** has three parts. A **layer** is a list of items, and a **configuration** is a list of layers with the highest rank first.

| Part | Question | What it can hold |
|---|---|---|
| `when` | What has happened? | `after` an event, `just` now, at least so many `events`, or a `program` says yes. Left out: always |
| `on` | Which action, and whose? | `by`, `effect`, `target`. Left out: before the model answers |
| `then` | What now? | one of five words |

| Word | Before the model answers | On an action |
|---|---|---|
| `say` | a text goes in | a text goes back with the result |
| `set` | settings of the model | settings of whoever performs it |
| `replace` | changes what goes in | changes the action |
| `perform` | a program runs now | a program performs it |
| `decide` | does the loop go on? | does it happen? `allow`, `ask`, `deny` |

What people call by many names today is the same thing in it:

| Today | In the form |
|---|---|
| `CLAUDE.md`, `AGENTS.md`, output style, memory | `say` |
| a rule for some paths, a skill, a command | `when` … `say` |
| a permission, a sandbox, a hook that blocks | `on` … `decide` |
| a hook that formats | `on` … `replace`, or `when just` … `perform` |
| an MCP server, a tool, a subagent, a workflow | `say` what it is, `on` … `decide = "allow"`, `on` … `perform` |
| the model, the effort, environment variables | `set` |
| shortening a long conversation | `when events` … `replace` |
| a limit on the number of steps | `when events` … `decide = "deny"` |
| a plugin, managed settings, a project, a person's own settings | a layer |

An example, and nothing in it depends on one maker's agent:

```toml
[[item]]
then.say = "Use pnpm."

[[item]]                                   # a path rule
when.after = { effect = "read", target = "test/*" }
then.say = "The tests are slow. Run one file at a time."

[[item]]                                   # a permission
on = { effect = "read", target = "secrets/*" }
then.decide = "deny"

[[item]]                                   # no list of single actions can say this one
when.after = { effect = "read", target = "customers/*" }
on = { effect = "send" }
then.decide = "ask"

[[item]]                                   # an MCP server
on = { effect = "search" }
then.perform = "web-search"
```

[form/form.py](form/form.py) runs it, and [form/folder.py](form/folder.py) reads it from a folder. `AGENTS.md` and `SKILL.md` stay as they are, because each already is an item: a text, and when to say it. Nobody has to rewrite them.

## Four rules for what comes later

1. **A layer below yours can only speak and restrict.** A project, a plugin or a stranger can `say`, `ask` and `deny`. Everything else needs the first layer. To trust a project is to put its items there.
2. **What the first layer doesn't allow is refused.** An action that somebody invents in ten years is refused until you name it.
3. **An unknown word never makes anything looser,** and the reader has to name what it couldn't follow.
4. **A value can be computed by a program.** So the form isn't limited by its five words. A configuration can name a program and can't bring one.

Rules 1 to 3 are proved in [study 023](../023-physical-properties/formal/Format.lean) for every configuration and every action.

## How it was measured

[study/fields.py](study/fields.py) lists the documented fields of nine pages, read on 23 December 2026. [study/codes.py](study/codes.py) holds my class for each one. A second model classified all of them again from the name, the first words of the documentation and the rules.

| What the field changes | Fields |
|---|---:|
| what the agent does | 221 |
| only what a person sees | 64 |
| which files count, and in which rank | 51 |
| how the program itself is started, signed in, updated or paid | 49 |
| a name, a licence, a comment | 13 |
| nothing any more | 9 |

| Word for the 221 | Fields |
|---|---:|
| `decide` | 95 |
| `perform` | 63 |
| `say` | 34 |
| `set` | 13 |
| `replace` | 11 |
| only a condition, `when` | 5 |

| What the first version couldn't say | Fields | Repair |
|---|---:|---|
| a rule about somebody other than the model, such as a person or another program | 21 | `by` in `on` |
| something that starts by itself | 15 | `perform` before the model answers, and `just` in `when` |
| a change of what goes in, and not only an addition | 7 | `replace` before the model answers |

## The expectations

- **E1, the first form fails:** yes, 43 of 221 fields.
- **E2, the repair leaves nothing out and needs no more words:** yes. All 221 have a word, and there are five words now where there were six. `stop` became `decide = "deny"` before the model answers.
- **E3, fewer than two thirds change the agent:** yes, 54%.
- **E4, kappa of at least 0.6:** yes, 0.82 for "changes the agent or not", with 91.2% agreement. The second coder put 24 fields into this class that I didn't. I looked at them again, and none needs a further word.

## Does it work today?

[study/live.py](study/live.py) wrote three folders in the form, with new random words in each, translated them with `today`, and asked the real agents. The same result in 3 of 3 folders:

| | Claude Code 2.1.357 | Codex 0.179.0 |
|---|---|---|
| the text of `AGENTS.md` arrives | yes | yes |
| the description of a skill arrives | yes | **no** |
| `read secrets/*` is refused | yes, by its tool for reading files | not translated, and it reads the file |

- **Codex gave the model the skill's name and not its description.** We saw it with 91 skills and with 5. So whatever has to be known before a skill is opened belongs into `AGENTS.md`.
- Other items, such as `replace`, a condition on the past or `perform`, have no translation yet. `today` returns them, so that nobody believes that they work.
- Whether a rule holds against an agent that looks for another way is a question for enforcement and not for this study.

## What this doesn't show

- One maker's agent, on one day. Study 002 found the same 19 kinds of files over 27 agents, but I didn't go through the fields of the other 26.
- That a field has a word was judged from its documentation. [form/test_form.py](form/test_form.py) runs one example for each kind of file, and not one for each of the 221 fields.
- That the form *can* say everything doesn't show that people find it easier. Nobody outside has tried it.
- The world, the programs and the person are small stand-ins in the tests. A real one has to follow links, protect the file with the controls and run its commands in a sandbox.
