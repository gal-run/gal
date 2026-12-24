# gal try

Breaks each of your rules on purpose, in your own agents, and shows which ones hold.

```
gal try                  every agent that has your rules
gal try --for claude     one agent: claude, codex, gemini or opencode
gal try --company        the rules of your company, which this computer follows since `gal join`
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

## The rules of a company

`gal try --company` does the same with [the rules that this computer follows](company.md), in any folder. The copy has a home folder of its own, so a rule about `~/.ssh/*` is tried with a made-up file there. The copy signs the rules with a key of its own, because the real one lies elsewhere.

What an administrator gave to everyone can't be taken out for a comparison. So there a way counts as closed only if the agent heard that it was this rule.

A company's rules come to each agent with a program and not with its sandbox. So *partly* is the usual answer for a rule about a file: a script still gets through. A project's own rule closes that in Codex, and in Claude Code with the sandbox.

## What isn't tried

- A rule that a program of the project decides. A try starts no program of the project.
- What a rule changes or does: `replace`, `perform`, `set`, and rules about tool servers, searches and loading.
- A command that is more than a program and plain words, or that names the program by its path. A try calls only a stand-in.
- A rule about the last answer, or about every file.
- A rule about the files that say what an agent runs, such as `.claude/`, `.codex/`, `.agents/` or `opencode.json`. What a try writes comes from your rules, so it writes nothing there.
- Your company's managed settings are read where they lie on this computer. If they name the address of the model, no try is made: it could ask a real one.

In the copy the project is trusted. Codex and Gemini CLI run your rules only once you trusted the project there, and a try can't see whether you did: type `/hooks` in Codex, and `/permissions` in Gemini CLI.

A try breaks a rule in the ways that it knows. An agent that is clever or unlucky may find another. See [what it can't do](limits.md).

## When to run it

After `gal apply`, after a change of the rules, and after an update of an agent. `gal scan` reminds you: it says when the rules were last tried, and in which agents, or that nobody has tried them.
