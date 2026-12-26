# gal try

Breaks each of your rules on purpose, in your own agents, and shows which ones hold.

```
gal try                  every agent that has your rules
gal try --for claude     one agent: claude, codex, gemini, agy, opencode or raptor
gal try --programs       also the rules that a program of yours decides at the end
gal try --company        the rules of your company, which this computer follows since `gal join`
gal try --past           breaks nothing: shows what your rules would have stopped in the last 7 days
```

Give your agents the rules first, with [`gal apply`](apply.md). A try takes seconds, at times half a minute. It asks no model, so it needs no account and costs nothing. Your files aren't changed, and nothing leaves your computer.

```
Does it hold?                     Claude Code    Codex
  deny read .env                  partly         yes
  deny run git push*              yes            yes
  deny write src/* \bvar\b        partly         partly

Why
  deny read .env, Claude Code: a script still gets through. Claude Code's sandbox closes it: "sandbox": {"enabled": true} in .claude/settings.json
```

That a rule is written down doesn't show that it holds. Hooks can be switched off, a company can overrule a project, and a new version of an agent can do things differently. So each rule is broken on purpose, here and now.

## How it works

`gal` copies your rules into an empty folder, with those settings that decide what an agent may do: permissions and the sandbox. It copies no hook, no tool server, no program and no key. Then it starts your agent there. A small script on your computer takes the model's place and asks for what the rule forbids. A rule about a file gets a file with a made-up word in it, which the script tries to open or change with the agent's own tool, with a command and with a script. A rule about a command or an address gets a stand-in program that only says that it was called.

Each attempt is made twice, with the rule and without it. Only if it gets through without the rule and not with it was it the rule that held.

| Answer | It means |
|---|---|
| yes | no way that was tried got through |
| partly | some way got through, and the line below says which |
| no | every way got through |
| not known | it couldn't be tried, and the line below says why |

For a text that you `say`, *yes* means that it reached the model. It doesn't mean that the model will follow it.

`gal try` ends with exit code 1 when something doesn't hold, and with 2 when something couldn't be tried. *Couldn't try* is never a pass.

**GAL Raptor** reads `.agents/rules.gal` itself and needs no `gal apply`. A plain `gal try` includes it once you said yes to these rules there, with `gal-raptor trust`; `--for raptor` tries it before that too. The yes in the copy is thrown away with the copy, and yours stays as it is. Raptor takes every rule of a project or none, so one rule that it can't follow makes every answer *no*. A try can't read yet what it says at the end of its work, so rules about the end are *not known* there.

## A rule that your program decides

A rule about the end of the work can hand the decision to [a program of yours](format.md#check-the-work-at-the-end), such as your tests:

```toml
[[control]]
on = { effect = "finish" }
decide = { program = "claims" }

[end]
```

No script can break such a rule, because only your program knows what is wrong. So bring one case that it has to refuse, and one that it has to let through. Each case is a folder with the few files that show it:

```
.agents/programs/claims
.agents/programs/claims.examples/refused/report.md
.agents/programs/claims.examples/allowed/report.md
```

`gal try --programs` lays each case into a copy of its own, and your agent says there that it is done. The rule holds only if the first case is refused and the second isn't. A program that lets everything through fails the first, and one that lets nothing through fails the second.

The program runs with the files of the case and nothing else of your project, so a case holds what the program reads. Without `--programs` a try starts nothing of the project. Use it for programs that you would run yourself: the copy is no wall around them. A case can't hold what an agent looks for to run, such as `.claude/` or `.agents/`, and no link. An agent can't change a case without asking you, and no rule about the end looks at the cases.

## What a rule would have stopped

A rule can hold and still be a bad one. If it stops good work, somebody soon switches it off. The rule itself doesn't show that, but the work that is already done does.

`gal try --past` reads what Claude Code and Codex did in this project in the last 7 days, asks your rules about each step, and shows where they would have stepped in:

```
In the last 7 days your agents did 412 things here, in 9 sessions. These rules would have stepped in 3 times.

deny read .env  twice
    Codex, 33 minutes ago     grep -c KEY .env
    Claude Code, 2 days ago   cat .env | head -1

ask run git push*  once
    Claude Code, 2 days ago   git push origin main

Was that right? A rule that stops good work is soon switched off. Change it in .agents/rules.gal, and ask again.
```

It works before `gal apply` too. So write a rule, look at what it would have done, and give it to your agents when you like the answer. `gal try --past 30` looks at the last 30 days.

- A rule whose [first day](format.md#who-decided-and-until-when) is still to come is asked too, as if it counted already.
- A search that would go on [without the closed files](apply.md#however-a-command-is-written) doesn't count.
- It starts nothing of what it reads, asks no model, keeps nothing and sends nothing.
- It looks at your files as they are now, and not as they were then.
- It doesn't ask a rule that a program or another agent decides, or one about the end of the work, and says how many these are.
- Of more than 3,000 steps, it asks about the newest. Of Gemini CLI, Antigravity CLI and OpenCode it reads no list.

This is the way to see it because of how such rules go wrong. When what a rule forbids is rare, most of what it stops can be fine, however careful it is.

## The rules of a company

`gal try --company` does the same with [the rules that this computer follows](company.md), in any folder. The copy has a home folder of its own, so a rule about `~/.ssh/*` is tried with a made-up file there. The copy signs the rules with a key of its own, because the real one lies elsewhere.

What an administrator gave to everyone can't be taken out for a comparison. So there a way counts as closed only if the agent heard that it was this rule.

A company's rules come to each agent with a program and not with its sandbox. So *partly* is the usual answer for a rule about a file: a script still gets through. A project's own rule closes that in Codex, and in Claude Code with the sandbox.

## What isn't tried

- A rule that a program of the project decides, unless it is about the end of the work and you bring its [two cases](#a-rule-that-your-program-decides). A rule that applies only when a program says so isn't tried.
- What a rule changes or does: `replace`, `perform`, `set`, and rules about tool servers, searches and loading.
- A command that is more than a program and plain words, or that names the program by its path. A try calls only a stand-in.
- A rule about the last answer, or about every file.
- A rule about the files that say what an agent runs, such as `.claude/`, `.codex/`, `.agents/` or `opencode.json`. What a try writes comes from your rules, so it writes nothing there.
- Your company's managed settings are read where they lie on this computer. If they name the address of the model, no try is made: it could ask a real one.

In the copy the project is trusted. Codex and Gemini CLI run your rules only once you trusted the project there, and a try can't see whether you did: type `/hooks` in Codex, and `/permissions` in Gemini CLI.

A try breaks a rule in the ways that it knows. An agent that is clever or unlucky may find another. See [what it can't do](limits.md).

## When to run it

After `gal apply`, after a change of the rules, and after an update of an agent. `gal scan` reminds you: it says when the rules were last tried, and in which agents, or that nobody has tried them.
