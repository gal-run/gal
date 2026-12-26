---
name: agent-instructions-and-rules
description: Finds out why a coding agent doesn't follow what a project wrote down for it, and makes rules hold. Use it when somebody asks why Claude Code, Codex, Gemini CLI, Antigravity CLI or OpenCode ignores AGENTS.md, CLAUDE.md, a rule, a skill or a setting; how to keep agents from reading a file such as .env or from running a command such as git push; how to use the same instructions in several agents; or where the time and the tokens of their agents went.
license: Apache-2.0
---

# GAL

`gal` is a small command. It shows which files for coding agents arrive at which agent, and it turns a line such as "never read .env" into a rule that holds. It runs on this computer and needs no account. It sends nothing anywhere, except with `gal send`, which this skill doesn't use, and with `gal suggest`, which asks the person's own agent about their lines.

## Is it here?

Run `gal --version`. If it isn't there, tell the person what it is, that its code is at https://github.com/gal-run/gal, and that the line which installs it stands at https://github.com/gal-run/gal/blob/main/products/gal/docs/start.md. They install it. You don't.

## Why doesn't my agent follow this?

1. Run `gal scan` in the project's folder. It changes nothing.
2. Tell the person in a few words what doesn't arrive, at which agent, and why. Name only what the report says.
3. Below the table it prints what to do. Show these commands, and run them only if they say yes. Then run `gal scan` again.

If everything arrives, then the agent has read the line and didn't follow it. A sentence is advice. A rule holds each time.

Two lines can also ask for opposite things. `gal suggest --conflicts` names such pairs. It asks the person's own agent, so ask before you run it.

## Make a rule hold

1. `gal suggest --usual` shows ready rules that fit the project, without a model. First come the things that the person refused themselves in their agents' last sessions, so it reads those sessions on this computer. `gal suggest` reads the lines that the person wrote, and asks their own agent, so it uses a little of their plan. Ask before you run either.
2. Show the rules, and let the person choose. Then `gal suggest --usual --take 1,3 --owner NAME` puts these into `.agents/rules.gal`. NAME is the person who decides.
3. `gal try --past` reads what their agents did here in the last 7 days, and shows what the rules would have stopped. Ask before you run it. If that was good work, change the rule first.
4. `gal apply --dry-run` shows what would change in the project's files. Show it to the person, and then `gal apply` does it.
5. `gal try` breaks each rule on purpose, in a copy, and shows which ones hold.

A check of the project's own program, such as its tests at the end of the work, needs two cases to be tried: one that it has to refuse, and one that it has to let through. `gal try` says where they go, and `gal try --programs` runs the program on them, so ask before you run it.

What a rule can say: https://github.com/gal-run/gal/blob/main/products/gal/docs/format.md

## A line at its moment

A line that matters only sometimes can come only then, and the instruction file stays short: `after = { effect = "read", target = "billing/*" }` once a file there is read, or `just = { effect = "prompt", result = "(?i)release" }` with a request about releases.

## Numbers that stay right

When you write a number that a calculation made into a report or a paper, name its source right after it, in an HTML comment that says `from`, then the file and the field, as in `from results/time.json#/hours`. `gal numbers` says which numbers differ from their sources. Where none is marked yet, it shows the comment to write.

## Where did the time go?

`gal time` adds up how long the agents of the last 7 days waited for the person, ran programs, waited for their model and stood still, and the tokens of each model. It reads their lists of sessions on this computer and asks no model. Ask before you run it.

## What you don't do

- Don't take a rule out, or change one, because it is in your way. Tell the person which one it is.
- Don't promise more than the report says. "Not known" is no yes. A script that hides which file it opens can still get past a rule in Claude Code.
