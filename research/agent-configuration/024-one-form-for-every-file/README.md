# 024. Can one form replace every kind of configuration file?

*Answered 23 December 2026. The rules and expectations were written down before any field was classified: [PROTOCOL.md](PROTOCOL.md), and [AMENDMENT-1.md](AMENDMENT-1.md) for Codex. Check everything with [check.sh](check.sh).*

## In short

**Yes.** Claude Code documents 407 file types and fields. 221 of them change what the agent does, and one form with **three parts and five words** covers all 221. The other 186 say which files count, how the program itself runs, or what a person sees.

Our first version failed on 43 of the 221, for only three reasons. The repair needed one word less than before.

Then we tried to break it with an agent from another maker. Codex documents 609 files and fields, and 328 of them change what the agent does. **The form covers all 328 with the same three parts and five words.**

It works today in part. The guidance half runs in both Claude Code and Codex. Read rules can be translated for Claude Code. No agent reads the whole form yet.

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
[[guidance]]
say = "Use pnpm."

[[guidance]]                               # a path rule
after = { effect = "read", target = "test/*" }
say = "The tests are slow. Run one file at a time."

[[control]]                                # a permission
on = { effect = "read", target = "secrets/*" }
decide = "deny"

[[control]]                                # no list of single actions can say this one
after = { effect = "read", target = "customers/*" }
on = { effect = "send" }
decide = "ask"

[[control]]                                # an MCP server
on = { effect = "search" }
perform = "web-search"

[end]
```

The file names its two halves, guidance and controls, and its end. `when` and `then` are left out, because their words can't be confused with others. [Study 025](../025-which-file-holds-the-form/) says why it is written like this. An earlier version of this page had `[[item]]` for both halves.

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

## The same count for Codex

[study/codex_fields.py](study/codex_fields.py) and [study/codex_codes.py](study/codex_codes.py) did the same with the documentation of Codex. The parts and the words were fixed before. One condition was corrected in that time: `just` had missed what the harness itself does, so a restriction with it could fail to apply. A review of the code found it, and no field of Codex had asked for it.

| What the field changes | Fields |
|---|---:|
| what the agent does | 328 |
| how the program itself is started, signed in, updated or paid | 137 |
| which files count, and in which rank | 69 |
| only what a person sees | 57 |
| nothing any more | 13 |
| a name, a comment | 5 |

| Word for the 328 | Fields |
|---|---:|
| `decide` | 200 |
| `perform` | 60 |
| `say` | 23 |
| `replace` | 21 |
| `set` | 20 |
| only a condition, `when` | 4 |

Four things in Codex looked like they could need something new: a second model that approves actions, a token budget with a reminder, a goal that keeps the agent going, and a command in the background. Each one runs in [form/test_form.py](form/test_form.py) with the words that were there.

## The expectations

- **E1, the first form fails:** yes, 43 of 221 fields.
- **E2, the repair leaves nothing out and needs no more words:** yes. All 221 have a word, and there are five words now where there were six. `stop` became `decide = "deny"` before the model answers.
- **E3, fewer than two thirds change the agent:** yes, 54%.
- **E4, kappa of at least 0.6:** yes, 0.82 for "changes the agent or not", with 91.2% agreement. The second coder put 24 fields into this class that I didn't. I looked at them again, and none needs a further word.
- **E5, Codex needs no further word:** yes, for all 328.
- **E6, kappa of at least 0.6 for Codex:** yes, 0.76, with 88.0% agreement. The second coder put 46 other fields into this class. None needs a further word either.
- **E7 and E8, a skill without its description:** yes, both. See below.

## Does it work today?

[study/live.py](study/live.py) wrote three folders in the form, with new random words in each, translated them with `today`, and asked the real agents. The same result in 3 of 3 folders:

| | Claude Code 2.1.357 | Codex 0.179.0 |
|---|---|---|
| the text of `AGENTS.md` arrives | yes | yes |
| the description of a skill arrives | yes | yes, with a switch that `today` writes |
| `read secrets/*` is refused | yes, by its tool for reading files | not translated, and it reads the file |

- **As it comes, Codex gives its model the name of a skill and not its description.** That has been so since version 0.176, and its documentation says why: a shorter prompt, and fewer skills that start when they shouldn't. We read it in what Codex sends, with 1 to 150 skills. `features.omit_skill_descriptions = false` in `.codex/config.toml` brings the descriptions back, once the person trusts the project.
- Other items, such as `replace`, a condition on the past or `perform`, have no translation in `today`. It returns them, so that nobody believes that they work. The product, [`gal apply`](../../../products/gal/docs/apply.md), carries them with a small program that the agents start at each step ([study 026](../026-where-does-configuration-end/)). It is compared with [form.py](form/form.py) on 3,000 cases that [form/cases.py](form/cases.py) makes.
- Whether a rule holds against an agent that looks for another way is a question for enforcement and not for this study.

### Does a missing description matter?

It depends on the name. We gave Codex six skills and a task that belonged to one of them, eight times each ([study/skills.py](study/skills.py)):

| Name of the skill | With its description | Without it |
|---|---:|---:|
| `write-changelog-line` says the task | 8 of 8 used it | 8 of 8 |
| `house-style` doesn't | 8 of 8 | **2 of 8** |

So a skill that Codex should find needs a name that says the task, or the switch.

## What this doesn't show

- Two agents, on one day. Study 002 found the same 19 kinds of files over 27 agents, but I didn't go through the fields of the other 25.
- That a field has a word was judged from its documentation. [form/test_form.py](form/test_form.py) runs one example for each kind of file, and not one for each of the 549 fields.
- The skill test is one task in one small project, with one model.
- That the form *can* say everything doesn't show that people find it easier. Nobody outside has tried it.
- The world, the programs and the person are small stand-ins in the tests. A real one has to follow links, protect the file with the controls and run its commands in a sandbox.
